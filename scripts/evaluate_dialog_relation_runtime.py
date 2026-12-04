"""Compare availability of relation evidence before/after runtime integration."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from main import muat_kamus, muat_record_kamus
from src.dialog_relation import (
    analisis_relasi_antargiliran,
    frame_relasi_dari_semantik,
)
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik

CASES_PATH = ROOT / "data/dialog/uji_relasi_bahasa_alami.json"


def _frame(teks: str, kamus: dict, records: dict[str, Any]) -> dict[str, Any]:
    parsed = parse_teks(teks, kamus)
    semantic = interpretasi_semantik(parsed, records)
    return frame_relasi_dari_semantik(
        semantic, parsed.get("status"), parsed.get("jenis_kalimat")
    )


def evaluate(cases_doc: dict[str, Any]) -> dict[str, Any]:
    kamus = muat_kamus()
    records = muat_record_kamus()
    results = []
    counts = Counter()
    matches = 0

    for case in cases_doc["cases"]:
        first = _frame(case["turn1"], kamus, records)
        second = _frame(case["turn2"], kamus, records)
        integrated = analisis_relasi_antargiliran(first, second)
        expected = case["expected"]
        expected_runtime = (
            "insufficient_evidence" if expected == "rejected_structure" else expected
        )
        passed = integrated["status"] == expected_runtime
        matches += int(passed)
        counts[integrated["status"]] += 1
        results.append({
            "case_id": case["case_id"],
            "baseline_relation_metadata": "not_available",
            "integrated_status": integrated["status"],
            "integrated_candidates": integrated["candidates"],
            "expected_runtime_status": expected_runtime,
            "passed": passed,
        })

    total = len(results)
    with_candidates = sum(bool(item["integrated_candidates"]) for item in results)
    return {
        "report_version": "1.0",
        "purpose": "before_after_dialog_relation_runtime_integration",
        "comparison": {
            "same_scenarios": total,
            "baseline": {
                "relation_metadata_available": False,
                "cases_with_relation_metadata": 0,
                "cases_without_relation_metadata": total,
            },
            "integrated": {
                "relation_metadata_available": True,
                "cases_with_relation_candidates": with_candidates,
                "status_counts": dict(sorted(counts.items())),
                "cases_matching_expected_conservative_status": matches,
                "cases_evaluated": total,
            },
        },
        "response_quality": {
            "response_text_improvement_measured": False,
            "reason": "C6 adds relation evidence to the existing Response Plan but deliberately does not change response content or realization.",
        },
        "results": results,
        "interpretation_limits": [
            "The baseline means the prior runtime had no explicit inter-turn relation metadata; it is not a measured naturalness score.",
            "Expected statuses are narrow structural/contextual probe outcomes, not gold labels for speaker intent.",
            "A relation candidate is evidence for a limited pattern, not proof of a pragmatic relation.",
            "No improvement in response naturalness is claimed; that requires a separate response-quality evaluation.",
            "The 18 synthetic cases are not copied from the source corpus and contain no response templates.",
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
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0 if report["comparison"]["integrated"]["cases_matching_expected_conservative_status"] == report["comparison"]["same_scenarios"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
