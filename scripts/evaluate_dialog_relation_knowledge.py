"""Evaluate abstract dialog-relation knowledge on synthetic held-out cases.

This is an offline contract evaluator, not a runtime classifier. Cases contain
semantic-role/evidence codes only; no utterance or response text is stored.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
KNOWLEDGE_PATH = ROOT / "data/dialog/pengetahuan_relasi_dialog.json"
CASES_PATH = ROOT / "data/dialog/uji_relasi_heldout.json"


def _load(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def evaluate_case(case: dict[str, Any], rules: dict[str, dict[str, Any]]) -> str:
    relation = case["target_relation"]
    rule = rules.get(relation)
    if rule is None:
        return "unknown"

    role_match = (
        case["turn1_role"] in rule["turn1_role"]
        and case["turn2_role"] in rule["turn2_role"]
    )
    evidence = set(case["evidence"])
    counter = set(case["counter_evidence"])

    if not role_match or counter.intersection(rule["counter_evidence_kinds"]):
        return "rejected"
    if case.get("competing_relation") in rule["ambiguity_with"]:
        return "ambiguous"

    supporting = evidence.intersection(rule["supporting_evidence_kinds"])
    if len(supporting) < 2:
        return "unknown"
    return "supported"


def evaluate(knowledge: dict[str, Any], cases_doc: dict[str, Any]) -> dict[str, Any]:
    rules = {item["relation_type"]: item for item in knowledge["relation_rules"]}
    results = []
    counts: Counter[str] = Counter()
    correct = 0

    for case in cases_doc["cases"]:
        predicted = evaluate_case(case, rules)
        expected = case["expected_status"]
        passed = predicted == expected
        correct += int(passed)
        counts[predicted] += 1
        results.append({
            "case_id": case["case_id"],
            "target_relation": case["target_relation"],
            "expected_status": expected,
            "predicted_status": predicted,
            "passed": passed,
        })

    total = len(results)
    return {
        "report_version": "1.0",
        "purpose": "held_out_abstract_relation_contract_evaluation",
        "cases_evaluated": total,
        "cases_passed": correct,
        "cases_failed": total - correct,
        "pass_rate_percent": round(100 * correct / total, 2) if total else 0.0,
        "predicted_status_counts": dict(sorted(counts.items())),
        "case_results": results,
        "interpretation_limits": [
            "Cases are synthetic abstract semantic structures, not held-out corpus conversations.",
            "This evaluates consistency of the knowledge contract and abstention policy, not real-world semantic accuracy.",
            "The evaluator is not imported by runtime chatbot modules.",
            "No utterance text, response text, or dialogue templates are present.",
        ],
        "runtime_use": False,
        "contains_dialog_text": False,
        "contains_response_text": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--knowledge", type=Path, default=KNOWLEDGE_PATH)
    parser.add_argument("--cases", type=Path, default=CASES_PATH)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    report = evaluate(_load(args.knowledge), _load(args.cases))
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0 if report["cases_failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
