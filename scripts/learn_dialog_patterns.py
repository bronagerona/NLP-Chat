#!/usr/bin/env python3
"""Mine compact, text-free turn-transition patterns from dialog-pair JSONL.

The output contains aggregate structural signatures only. It is not a response
bank, does not assign pragmatic relation labels, and is not loaded by runtime.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from typing import Callable, TextIO


DEFAULT_SOURCE = Path.home() / "indo_gru_learning" / "dialog_pairs.jsonl"
DEFAULT_OUTPUT = Path.home() / "indo_gru_learning" / "dialog_learned_patterns.json"
MAX_FOLDER_BYTES = 90 * 1024 * 1024
MAX_OUTPUT_BYTES = 10 * 1024 * 1024


def _lemmas(role: object) -> set[str]:
    if not isinstance(role, dict):
        return set()
    values = role.get("lemma")
    if not isinstance(values, list):
        return set()
    return {value for value in values if isinstance(value, str) and value}


def _role_shape(role: object) -> str:
    if not isinstance(role, dict):
        return "absent"
    kind = role.get("jenis")
    if isinstance(kind, str) and kind:
        return kind
    return "present_unclassified"


def semantic_signature(parser_result: dict, semantic_result: dict) -> dict:
    """Keep only grammatical/semantic shape; deliberately discard lexical text."""
    meaning = semantic_result.get("makna")
    if not isinstance(meaning, dict):
        meaning = {}

    predicate = meaning.get("predikat")
    predicate = predicate if isinstance(predicate, dict) else {}
    adjuncts = meaning.get("keterangan", [])
    adjunct_types = sorted({
        item.get("jenis", "unclassified")
        for item in adjuncts
        if isinstance(item, dict)
    }) if isinstance(adjuncts, list) else []

    clauses = meaning.get("hubungan", [])
    clause_relations = []
    if isinstance(clauses, list):
        clause_relations = [
            item.get("hubungan", "unclassified")
            for item in clauses if isinstance(item, dict)
        ]

    return {
        "parse_status": parser_result.get("status", "unknown"),
        "semantic_status": semantic_result.get("status", "unknown"),
        "sentence_type": semantic_result.get("jenis_kalimat") or parser_result.get("jenis_kalimat") or "unknown",
        "meaning_type": meaning.get("jenis", "unknown"),
        "question_target": meaning.get("target_pertanyaan", "none"),
        "subject_shape": _role_shape(meaning.get("pelaku")),
        "predicate_category": predicate.get("kategori", "absent"),
        "predicate_polarity": predicate.get("polaritas", "none"),
        "predicate_aspect_count": len(predicate.get("aspek", [])) if isinstance(predicate.get("aspek", []), list) else 0,
        "object_shape": _role_shape(meaning.get("objek")),
        "complement_shape": _role_shape(meaning.get("pelengkap")),
        "adjunct_types": adjunct_types,
        "clause_relations": clause_relations,
    }


def transition_signature(first: dict, second: dict) -> dict:
    """Describe recurring cross-turn structural changes without naming intent."""
    first_meaning = first.get("_meaning", {})
    second_meaning = second.get("_meaning", {})
    first_predicate = first_meaning.get("predikat")
    second_predicate = second_meaning.get("predikat")
    first_predicate = first_predicate if isinstance(first_predicate, dict) else {}
    second_predicate = second_predicate if isinstance(second_predicate, dict) else {}

    shared_predicate = bool(_lemmas(first_predicate) & _lemmas(second_predicate))
    shared_subject = bool(
        _lemmas(first_meaning.get("pelaku")) & _lemmas(second_meaning.get("pelaku"))
    )
    shared_object = bool(
        _lemmas(first_meaning.get("objek")) & _lemmas(second_meaning.get("objek"))
    )

    first_shape = {key: value for key, value in first.items() if key != "_meaning"}
    second_shape = {key: value for key, value in second.items() if key != "_meaning"}
    return {
        "first": first_shape,
        "second": second_shape,
        "cross_turn": {
            "shared_predicate_lemma": shared_predicate,
            "shared_subject_lemma": shared_subject,
            "shared_object_lemma": shared_object,
            "first_is_question": first_shape["meaning_type"] == "pertanyaan",
            "second_is_question": second_shape["meaning_type"] == "pertanyaan",
            "second_is_declarative": second_shape["meaning_type"] == "pernyataan",
            "polarity_unchanged": (
                first_shape["predicate_polarity"] == second_shape["predicate_polarity"]
                and first_shape["predicate_polarity"] != "none"
            ),
        },
    }


def _analyze_turn(text: str, lexicon_records: dict, lexicon: dict) -> tuple[dict, dict]:
    from src.parser import parse_teks
    from src.semantic_interpreter import interpretasi_semantik

    parsed = parse_teks(text, lexicon)
    semantic = interpretasi_semantik(parsed, lexicon_records)
    return parsed, semantic


def _pattern_key(signature: dict) -> str:
    return json.dumps(signature, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def learn_stream(
    stream: TextIO,
    analyze: Callable[[str], tuple[dict, dict]],
    min_support: int = 3,
) -> dict:
    if min_support < 1:
        raise ValueError("min_support harus minimal 1.")

    counts: Counter[str] = Counter()
    totals = Counter()
    invalid = 0
    for line_number, raw in enumerate(stream, start=1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
            turns = row["utterances"]
            if (
                not isinstance(turns, list) or len(turns) != 2
                or not all(isinstance(turn, str) and turn.strip() for turn in turns)
            ):
                raise ValueError("utterances harus berisi dua teks non-kosong.")
            parsed_first, semantic_first = analyze(turns[0])
            parsed_second, semantic_second = analyze(turns[1])
            first_sig = semantic_signature(parsed_first, semantic_first)
            second_sig = semantic_signature(parsed_second, semantic_second)
            # Private in-memory fields are used only to compute overlap flags.
            first_sig["_meaning"] = semantic_first.get("makna") or {}
            second_sig["_meaning"] = semantic_second.get("makna") or {}
            signature = transition_signature(first_sig, second_sig)
            counts[_pattern_key(signature)] += 1
            totals["analyzed"] += 1
            totals["parseable_turns"] += int(first_sig["parse_status"] == "cocok")
            totals["parseable_turns"] += int(second_sig["parse_status"] == "cocok")
            totals["complete_semantic_turns"] += int(first_sig["semantic_status"] == "lengkap")
            totals["complete_semantic_turns"] += int(second_sig["semantic_status"] == "lengkap")
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            invalid += 1

    patterns = []
    suppressed = 0
    for encoded, support in counts.items():
        if support < min_support:
            suppressed += support
            continue
        signature = json.loads(encoded)
        digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:16]
        patterns.append({
            "pattern_id": digest,
            "support": support,
            "signature": signature,
        })
    patterns.sort(key=lambda item: (-item["support"], item["pattern_id"]))

    analyzed = totals["analyzed"]
    turn_count = analyzed * 2
    return {
        "schema_version": "1.0",
        "artifact_type": "learned_structural_turn_transitions",
        "purpose": "aggregate recurring parser-grounded turn structures without assigning dialog-act truth",
        "source_records_analyzed": analyzed,
        "invalid_records": invalid,
        "unique_patterns_observed": len(counts),
        "patterns_retained": len(patterns),
        "patterns_below_min_support_records_suppressed": suppressed,
        "min_support": min_support,
        "parser_coverage": {
            "parseable_turns": totals["parseable_turns"],
            "turns": turn_count,
            "complete_semantic_turns": totals["complete_semantic_turns"],
            "coverage_is_not_semantic_accuracy": True,
        },
        "patterns": patterns,
        "runtime_use": False,
        "contains_dialog_text": False,
        "contains_lexical_items": False,
        "limitations": [
            "Patterns are structural co-occurrences, not verified pragmatic relations.",
            "The source delimiter does not establish speaker identity or conversational adjacency.",
            "No response text, utterance text, lemma, or lexical item is retained.",
            "This artifact is an offline learning result and is not consumed by runtime yet.",
        ],
    }


def _folder_size(folder: Path, exclude: set[Path]) -> int:
    if not folder.exists():
        return 0
    return sum(
        path.stat().st_size for path in folder.rglob("*")
        if path.is_file() and path not in exclude
    )


def write_artifact(report: dict, output: Path, max_folder_bytes: int = MAX_FOLDER_BYTES) -> int:
    output.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    if len(encoded) > MAX_OUTPUT_BYTES:
        raise ValueError("Artefak belajar melebihi batas 10 MiB.")
    existing = _folder_size(output.parent, {output})
    if existing + len(encoded) > max_folder_bytes:
        raise ValueError("Penyimpanan akan melewati batas total folder 90 MiB.")
    fd, temp_name = tempfile.mkstemp(prefix=".dialog-learn-", suffix=".tmp", dir=output.parent)
    try:
        with os.fdopen(fd, "wb") as target:
            target.write(encoded)
            target.flush()
            os.fsync(target.fileno())
        os.replace(temp_name, output)
    except Exception:
        Path(temp_name).unlink(missing_ok=True)
        raise
    return len(encoded)


def main() -> int:
    parser = argparse.ArgumentParser(description="Pelajari pola transisi struktur dialog secara massal tanpa menyimpan teks.")
    parser.add_argument("source", nargs="?", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--min-support", type=int, default=3)
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error(f"File kandidat tidak ditemukan: {args.source}")
    if args.min_support < 1:
        parser.error("--min-support harus minimal 1.")

    # Saat file dijalankan sebagai `python scripts/...py`, Python hanya
    # menaruh direktori scripts/ di sys.path. Tambahkan root repo agar
    # modul proyek (main.py dan src/) dapat diimpor secara konsisten.
    repo_root = Path(__file__).resolve().parents[1]
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))

    from main import muat_record_kamus, proyeksi_kamus

    records = muat_record_kamus()
    lexicon = proyeksi_kamus(records)

    def analyze(text: str) -> tuple[dict, dict]:
        return _analyze_turn(text, records, lexicon)

    try:
        with args.source.open("r", encoding="utf-8", errors="replace") as stream:
            report = learn_stream(stream, analyze, args.min_support)
        size = write_artifact(report, args.output)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"GAGAL: {error}")
        return 1

    print("PEMBELAJARAN POLA STRUKTUR DIALOG SELESAI")
    for key in (
        "source_records_analyzed", "invalid_records", "unique_patterns_observed",
        "patterns_retained", "patterns_below_min_support_records_suppressed",
        "parser_coverage",
    ):
        print(f"{key}: {report[key]}")
    print(f"artifact_bytes: {size}")
    print(f"artifact: {args.output}")
    print("runtime_use: false")
    print("contains_dialog_text: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
