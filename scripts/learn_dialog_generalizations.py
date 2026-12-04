"""Pelajari generalisasi struktur dialog secara massal dengan weak supervision.

Sumber pasangan tetap berstatus kandidat: pemisah sumber tidak membuktikan
pergantian pembicara atau adjacency. Karena itu learner hanya menerima label
relasi struktural tunggal dari classifier konservatif, lalu mengagregasikan
fitur abstrak. Tidak ada teks, lemma, atau jawaban yang disimpan.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import sys
import tempfile
from typing import Callable, TextIO

DEFAULT_SOURCE = Path.home() / "indo_gru_learning" / "dialog_pairs.jsonl"
DEFAULT_OUTPUT = Path("data/dialog/hasil_belajar_dialog.json")
MAX_OUTPUT_BYTES = 10 * 1024 * 1024
MAX_FOLDER_BYTES = 90 * 1024 * 1024


def _shape(value):
    if not isinstance(value, dict):
        return "absent"
    return value.get("jenis", "present")


def _frame_features(first, second):
    """Buat fitur lintas giliran yang tidak mengandung kata/lemma."""
    def one(frame, prefix):
        return {
            prefix + "_parse": frame.get("parse_status", "unknown"),
            prefix + "_semantic": frame.get("semantic_status", "unknown"),
            prefix + "_sentence": frame.get("sentence_type", "unknown"),
            prefix + "_meaning": frame.get("meaning_type", "unknown"),
            prefix + "_question_target": frame.get("question_target") or "none",
            prefix + "_subject": "present" if frame.get("subject") else "absent",
            prefix + "_predicate": "present" if frame.get("predicate") else "absent",
            prefix + "_object": "present" if frame.get("object") else "absent",
            prefix + "_polarity": frame.get("polarity") or "none",
            prefix + "_social": frame.get("social_function") or "none",
        }

    p1, p2 = set(first.get("predicate", [])), set(second.get("predicate", []))
    s1, s2 = set(first.get("subject", [])), set(second.get("subject", []))
    o1, o2 = set(first.get("object", [])), set(second.get("object", []))
    features = {}
    features.update(one(first, "first"))
    features.update(one(second, "second"))
    features.update({
        "shared_predicate": bool(p1 & p2),
        "shared_subject": bool(s1 & s2),
        "shared_object": bool(o1 & o2),
        "object_reused_as_subject": bool(o1 & s2),
    })
    return features


def _pattern_key(features):
    return json.dumps(features, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def learn_stream(
    stream: TextIO,
    analyze: Callable[[str], tuple[dict, dict]],
    min_support: int = 5,
    min_purity: float = 0.90,
    relation_analyzer=None,
) -> dict:
    if min_support < 1:
        raise ValueError("min_support harus minimal 1.")
    if not 0.0 < min_purity <= 1.0:
        raise ValueError("min_purity harus berada pada rentang (0, 1].")

    from src.dialog_relation import (
        analisis_relasi_antargiliran,
        frame_relasi_dari_semantik,
    )
    classify = relation_analyzer or analisis_relasi_antargiliran
    counts = defaultdict(Counter)
    totals = Counter()
    invalid = 0

    for raw in stream:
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
            parsed1, semantic1 = analyze(turns[0])
            parsed2, semantic2 = analyze(turns[1])
            frame1 = frame_relasi_dari_semantik(
                semantic1, parsed1.get("status"),
                parsed1.get("jenis_kalimat"),
            )
            frame2 = frame_relasi_dari_semantik(
                semantic2, parsed2.get("status"),
                parsed2.get("jenis_kalimat"),
            )
            totals["records_analyzed"] += 1
            totals["turns_analyzed"] += 2
            totals["parseable_turns"] += int(parsed1.get("status") == "cocok")
            totals["parseable_turns"] += int(parsed2.get("status") == "cocok")
            totals["complete_semantic_turns"] += int(semantic1.get("status") == "lengkap")
            totals["complete_semantic_turns"] += int(semantic2.get("status") == "lengkap")

            result = classify(frame1, frame2)
            candidates = result.get("candidates", []) if isinstance(result, dict) else []
            # Weak labels are admitted only when the existing conservative
            # runtime classifier yields exactly one structural candidate.
            if len(candidates) != 1 or candidates[0].get("status") != "candidate_structure":
                totals["not_admitted"] += 1
                continue
            relation = candidates[0].get("relation_type")
            if not isinstance(relation, str) or not relation:
                totals["not_admitted"] += 1
                continue
            features = _frame_features(frame1, frame2)
            counts[_pattern_key(features)][relation] += 1
            totals["weakly_labeled_records"] += 1
        except (json.JSONDecodeError, KeyError, TypeError, ValueError, AttributeError):
            invalid += 1

    patterns = []
    suppressed = 0
    for encoded, relation_counts in counts.items():
        total = sum(relation_counts.values())
        relation, support = relation_counts.most_common(1)[0]
        purity = support / total
        if total < min_support or purity < min_purity:
            suppressed += 1
            continue
        patterns.append({
            "features": json.loads(encoded),
            "relation": relation,
            "support": support,
            "total_support": total,
            "purity": round(purity, 6),
        })
    patterns.sort(key=lambda item: (-item["support"], item["relation"], _pattern_key(item["features"])))
    return {
        "schema_version": "1.0",
        "artifact_type": "weakly_supervised_dialog_generalizations",
        "purpose": "compact structural generalizations distilled from high-precision runtime relation candidates",
        "source_records_analyzed": totals["records_analyzed"],
        "invalid_records": invalid,
        "weakly_labeled_records": totals["weakly_labeled_records"],
        "records_not_admitted": totals["not_admitted"],
        "unique_feature_patterns": len(counts),
        "patterns_retained": len(patterns),
        "patterns_suppressed_by_support_or_purity": suppressed,
        "min_support": min_support,
        "min_purity": min_purity,
        "coverage": {
            "turns": totals["turns_analyzed"],
            "parseable_turns": totals["parseable_turns"],
            "complete_semantic_turns": totals["complete_semantic_turns"],
        },
        "patterns": patterns,
        "supervision": "weak_labels_from_existing_conservative_structural_classifier",
        "runtime_use": False,
        "contains_dialog_text": False,
        "contains_lexical_items": False,
        "limitations": [
            "The source separator does not establish speaker identity or conversational adjacency.",
            "Relation labels are weak structural candidates, not verified pragmatic ground truth.",
            "Purity measures agreement among admitted weak labels, not real-world accuracy.",
            "The artifact must pass held-out generalization evaluation before runtime use.",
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
    encoded = (json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    if len(encoded) > MAX_OUTPUT_BYTES:
        raise ValueError("Artefak belajar melebihi batas 10 MiB.")
    output.parent.mkdir(parents=True, exist_ok=True)
    existing = _folder_size(output.parent, {output})
    if existing + len(encoded) > max_folder_bytes:
        raise ValueError("Penyimpanan akan melewati batas total folder 90 MiB.")
    fd, temp_name = tempfile.mkstemp(prefix=".dialog-generalization-", suffix=".tmp", dir=output.parent)
    try:
        with os.fdopen(fd, "wb") as target:
            target.write(encoded)
            target.flush()
        Path(temp_name).replace(output)
    except Exception:
        Path(temp_name).unlink(missing_ok=True)
        raise
    return len(encoded)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Pelajari generalisasi struktur dialog secara massal tanpa anotasi manual."
    )
    parser.add_argument("source", nargs="?", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--min-support", type=int, default=5)
    parser.add_argument("--min-purity", type=float, default=0.90)
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error(f"File kandidat tidak ditemukan: {args.source}")
    repo_root = Path(__file__).resolve().parents[1]
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))
    from main import muat_record_kamus, proyeksi_kamus
    from src.parser import parse_teks
    from src.semantic_interpreter import interpretasi_semantik

    records = muat_record_kamus()
    lexicon = proyeksi_kamus(records)

    def analyze(text: str):
        parsed = parse_teks(text, lexicon)
        semantic = interpretasi_semantik(parsed, records)
        return parsed, semantic

    try:
        with args.source.open("r", encoding="utf-8", errors="replace") as stream:
            report = learn_stream(stream, analyze, args.min_support, args.min_purity)
        size = write_artifact(report, args.output)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"GAGAL: {error}")
        return 1
    for key in (
        "source_records_analyzed", "invalid_records", "weakly_labeled_records",
        "records_not_admitted", "unique_feature_patterns", "patterns_retained",
        "patterns_suppressed_by_support_or_purity", "coverage",
    ):
        print(f"{key}: {report[key]}")
    print(f"artifact_bytes: {size}")
    print(f"artifact: {args.output}")
    print("runtime_use: false")
    print("contains_dialog_text: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
