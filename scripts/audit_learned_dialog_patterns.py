#!/usr/bin/env python3
"""Audit fully parsed learned turn patterns without retaining dialog text.

This is an offline descriptive audit. It does not infer pragmatic truth and is
not consumed by the chatbot runtime.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


DEFAULT_ARTIFACT = Path.home() / "indo_gru_learning" / "dialog_learned_patterns.json"


def _value(mapping: dict, key: str, default: str = "unknown") -> str:
    value = mapping.get(key, default)
    return value if isinstance(value, str) and value else default


def audit_patterns(report: dict) -> dict:
    patterns = report.get("patterns")
    if not isinstance(patterns, list):
        raise ValueError("Artefak tidak memiliki daftar patterns yang valid.")

    complete = []
    for item in patterns:
        if not isinstance(item, dict) or not isinstance(item.get("signature"), dict):
            raise ValueError("Entri pola tidak memiliki signature yang valid.")
        signature = item["signature"]
        first = signature.get("first", {})
        second = signature.get("second", {})
        if not isinstance(first, dict) or not isinstance(second, dict):
            raise ValueError("Signature giliran tidak valid.")
        if first.get("semantic_status") == "lengkap" and second.get("semantic_status") == "lengkap":
            support = item.get("support")
            if not isinstance(support, int) or support < 1:
                raise ValueError("Support pola harus berupa integer positif.")
            complete.append(item)

    dimensions = {
        "meaning_type": ("meaning_type",),
        "sentence_type": ("sentence_type",),
        "predicate_category": ("predicate_category",),
        "subject_shape": ("subject_shape",),
        "object_shape": ("object_shape",),
        "complement_shape": ("complement_shape",),
        "predicate_polarity": ("predicate_polarity",),
        "question_target": ("question_target",),
    }
    by_turn = {"first": {}, "second": {}}
    weighted_by_turn = {"first": {}, "second": {}}
    for turn in ("first", "second"):
        for output_key, (source_key,) in dimensions.items():
            counts = Counter()
            weighted = Counter()
            for item in complete:
                signature = item["signature"][turn]
                value = _value(signature, source_key)
                counts[value] += 1
                weighted[value] += item["support"]
            by_turn[turn][output_key] = dict(sorted(counts.items()))
            weighted_by_turn[turn][output_key] = dict(sorted(weighted.items()))

    cross_counts = Counter()
    cross_support = Counter()
    for item in complete:
        cross = item["signature"].get("cross_turn", {})
        if not isinstance(cross, dict):
            cross = {}
        shared = [
            key for key in (
                "shared_subject_lemma",
                "shared_predicate_lemma",
                "shared_object_lemma",
            ) if cross.get(key) is True
        ]
        if shared:
            label = "+".join(shared)
        elif cross.get("first_is_question") and cross.get("second_is_declarative"):
            label = "pertanyaan_ke_pernyataan_tanpa_overlap_lemma"
        elif cross.get("first_is_question") and cross.get("second_is_question"):
            label = "pertanyaan_ke_pertanyaan_tanpa_overlap_lemma"
        else:
            label = "tidak_ada_overlap_atau_transisi_teridentifikasi"
        cross_counts[label] += 1
        cross_support[label] += item["support"]

    top = []
    for item in sorted(
        complete,
        key=lambda entry: (-entry["support"], str(entry.get("pattern_id", ""))),
    )[:10]:
        signature = item["signature"]
        cross = signature.get("cross_turn", {})
        top.append({
            "pattern_id": item.get("pattern_id", "unknown"),
            "support": item["support"],
            "first_meaning_type": _value(signature["first"], "meaning_type"),
            "second_meaning_type": _value(signature["second"], "meaning_type"),
            "first_predicate_category": _value(signature["first"], "predicate_category"),
            "second_predicate_category": _value(signature["second"], "predicate_category"),
            "shared_subject_lemma": bool(cross.get("shared_subject_lemma")),
            "shared_predicate_lemma": bool(cross.get("shared_predicate_lemma")),
            "shared_object_lemma": bool(cross.get("shared_object_lemma")),
        })

    return {
        "audit_type": "descriptive_audit_of_fully_semantic_patterns",
        "runtime_use": False,
        "contains_dialog_text": False,
        "patterns_total": len(patterns),
        "patterns_both_turns_semantically_complete": len(complete),
        "support_of_complete_patterns": sum(item["support"] for item in complete),
        "dimensions_by_turn_pattern_counts": by_turn,
        "dimensions_by_turn_support_weighted_counts": weighted_by_turn,
        "cross_turn_structure_pattern_counts": dict(sorted(cross_counts.items())),
        "cross_turn_structure_support_weighted_counts": dict(sorted(cross_support.items())),
        "top_complete_patterns_by_support": top,
        "limitations": [
            "Semantic completeness is the interpreter status, not proof of semantic correctness.",
            "Shared lemma flags are boolean overlaps, not proof of a valid dialog relation.",
            "Support counts source records per pattern; a source record may support multiple patterns.",
            "This audit is descriptive and does not validate pragmatic intent or runtime benefit.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit pola yang kedua giliran memiliki status semantik lengkap."
    )
    parser.add_argument("artifact", nargs="?", type=Path, default=DEFAULT_ARTIFACT)
    parser.add_argument("--output", type=Path, help="Opsional; simpan laporan audit JSON.")
    args = parser.parse_args()
    if not args.artifact.is_file():
        parser.error(f"Artefak tidak ditemukan: {args.artifact}")
    try:
        with args.artifact.open("r", encoding="utf-8") as source:
            report = audit_patterns(json.load(source))
        rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True)
        if args.output:
            args.output.write_text(rendered + "\\n", encoding="utf-8")
        print(rendered)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as error:
        print(f"GAGAL: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
