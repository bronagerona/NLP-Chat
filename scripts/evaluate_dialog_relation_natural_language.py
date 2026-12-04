"""Probe Indonesian utterance pairs through the real parser and semantic interpreter.

Outcomes describe structural compatibility, never confirmed discourse truth.
The module is offline evaluation only and is not imported by chatbot runtime.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from main import muat_kamus, muat_record_kamus
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik
CASES_PATH = ROOT / "data/dialog/uji_relasi_bahasa_alami.json"


def _frame(text: str, kamus: dict, records: dict) -> dict[str, Any]:
    parsed = parse_teks(text, kamus)
    semantic = interpretasi_semantik(parsed, records)
    meaning = semantic.get("makna") or {}
    predicate = meaning.get("predikat") or {}
    subject = meaning.get("pelaku") or {}
    obj = meaning.get("objek") or {}
    return {
        "parse_status": parsed.get("status"),
        "semantic_status": semantic.get("status"),
        "sentence_type": parsed.get("jenis_kalimat"),
        "meaning_type": meaning.get("jenis"),
        "question_target": meaning.get("target_pertanyaan"),
        "subject": subject.get("lemma", []),
        "predicate": predicate.get("lemma", []),
        "object": obj.get("lemma", []),
        "polarity": predicate.get("polaritas", "positive"),
        "social_function": meaning.get("fungsi_sosial"),
        "predicate_category": predicate.get("kategori"),
    }


def _probe(kind: str, first: dict, second: dict) -> str:
    if kind == "clarification_request":
        if second["parse_status"] != "cocok" or second["meaning_type"] != "pertanyaan":
            return "insufficient_evidence"
        shared_predicate = bool(set(first["predicate"]).intersection(second["predicate"]))
        asks_missing_complement = second["question_target"] in {"pelengkap", "objek"}
        if first["semantic_status"] == "sebagian" and shared_predicate and asks_missing_complement:
            return "context_dependent"
        return "insufficient_evidence"
    if first["parse_status"] != "cocok" or second["parse_status"] != "cocok":
        return "not_parseable"
    p1, p2 = set(first["predicate"]), set(second["predicate"])
    s1, s2 = set(first["subject"]), set(second["subject"])
    o1, o2 = set(first["object"]), set(second["object"])
    same_predicate = bool(p1.intersection(p2))
    same_object = bool(o1.intersection(o2))
    if kind == "social_response":
        if second["meaning_type"] != "tindakan_sosial":
            return "rejected_structure"
        if first["parse_status"] != "cocok":
            return "insufficient_evidence"
        social_cues = {
            "ungkapan_terima_kasih": {"bantu"},
            "ungkapan_permintaan_maaf": {"salah"},
            "ungkapan_perpisahan": {"pergi"},
        }
        cues = social_cues.get(second["social_function"], set())
        if cues.intersection(first["predicate"]):
            return "context_dependent"
        return "insufficient_evidence"
    if kind == "acknowledging":
        if first["parse_status"] != "cocok" or second["parse_status"] != "cocok":
            return "insufficient_evidence"
        if "jelas" in first["predicate"] and "paham" in second["predicate"]:
            return "context_dependent"
        return "insufficient_evidence"
    if kind == "answering":
        if first["meaning_type"] == "pertanyaan" and first["question_target"] == "objek" and same_predicate and o2:
            return "candidate_structure"
        return "rejected_structure"
    if kind == "denying":
        if first["sentence_type"] == "pertanyaan_ya_tidak" and same_predicate and second["polarity"] == "negatif":
            return "candidate_structure"
        return "rejected_structure"
    if kind == "confirming":
        if first["sentence_type"] == "pertanyaan_ya_tidak" and same_predicate and same_object and second["polarity"] != "negatif":
            return "candidate_structure"
        return "rejected_structure"
    if kind == "correcting":
        if same_predicate and s1.intersection(s2) and o1 and o2 and not same_object:
            return "candidate_structure"
        return "rejected_structure"
    if kind == "topic_continuation":
        if o1 and s2 and o1.intersection(s2):
            return "candidate_structure"
        return "rejected_structure"
    if kind == "refusing_or_denying":
        request_like = first["sentence_type"] in {"permintaan", "perintah_langsung"}
        if request_like and same_predicate and same_object and second["polarity"] == "negatif":
            return "ambiguous_structure"
        return "rejected_structure"
    return "unknown"


def evaluate(cases_doc: dict[str, Any]) -> dict[str, Any]:
    kamus = muat_kamus()
    records = muat_record_kamus()
    results = []
    passed = 0
    for case in cases_doc["cases"]:
        first = _frame(case["turn1"], kamus, records)
        second = _frame(case["turn2"], kamus, records)
        predicted = _probe(case["probe"], first, second)
        ok = predicted == case["expected"]
        passed += int(ok)
        results.append({
            "case_id": case["case_id"],
            "probe": case["probe"],
            "turn1_parse_status": first["parse_status"],
            "turn2_parse_status": second["parse_status"],
            "turn1_semantic_status": first["semantic_status"],
            "turn2_semantic_status": second["semantic_status"],
            "predicted_structural_status": predicted,
            "expected_structural_status": case["expected"],
            "passed": ok,
        })
    total = len(results)
    return {
        "report_version": "1.0",
        "purpose": "natural_language_parser_semantic_relation_probe",
        "cases_evaluated": total,
        "cases_passed": passed,
        "cases_failed": total - passed,
        "pass_rate_percent": round(100 * passed / total, 2) if total else 0.0,
        "results": results,
        "interpretation_limits": [
            "Synthetic Indonesian test utterances are not source-corpus samples.",
            "Structural compatibility is not confirmation of a discourse relation or speaker intention.",
            "Parser and semantic-interpreter success does not itself prove the Answer Tool can classify the relation.",
            "The current probe suite covers six structural relation families, context-dependent thanks/apology/farewell and clarification probes, and controls; it does not cover all nine catalog relations.",
            "Thanks and farewells are probed with narrow prior-turn cues (bantu, pergi). The apology-context example currently remains not_parseable because its first turn is not parsed as a complete clause.",
            "Acknowledgement is probed narrowly through an explanation cue (jelas) followed by an understanding cue (paham); this is not a general pragmatic classifier.",
            "A clarification probe remains context-dependent only when the first turn is semantically partial and the second asks for a missing complement under the same predicate; ordinary questions are not automatically labeled as clarification.",
            "This evaluator is offline and is not imported by runtime chatbot modules.",
        ],
        "runtime_use": False,
        "contains_corpus_text": False,
        "contains_response_templates": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=Path, default=CASES_PATH)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    report = evaluate(json.loads(args.cases.read_text(encoding="utf-8")))
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0 if report["cases_failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
