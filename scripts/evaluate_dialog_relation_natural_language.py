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
from src.dialog_relation import frame_relasi_dari_semantik, uji_relasi_tertentu
CASES_PATH = ROOT / "data/dialog/uji_relasi_bahasa_alami.json"


def _frame(text: str, kamus: dict, records: dict) -> dict[str, Any]:
    parsed = parse_teks(text, kamus)
    semantic = interpretasi_semantik(parsed, records)
    return frame_relasi_dari_semantik(
        semantic, parsed.get("status"), parsed.get("jenis_kalimat")
    )


def _probe(kind: str, first: dict, second: dict) -> str:
    return uji_relasi_tertentu(kind, first, second)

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
            "The relation classifier is shared with runtime; this evaluator only measures it on synthetic held-out pairs.",
        ],
        "runtime_use": False,\n        "classifier_shared_with_runtime": True,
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
