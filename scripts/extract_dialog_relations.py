#!/usr/bin/env python3
"""Extract conservative, text-free inter-turn relation hypotheses offline.

This is a surface-signal candidate generator, not a semantic classifier or
gold annotator. It never stores utterance text or assigns speaker identities.
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import re
from collections import Counter
from itertools import combinations
from pathlib import Path
from typing import TextIO

WORD_RE = re.compile(r"[^\W\d_]+", flags=re.UNICODE)
ACK = {"ya", "iya", "yap", "benar", "betul", "baik", "oke", "ok", "setuju", "tentu"}
NEG = {"tidak", "tak", "bukan", "belum", "enggak", "nggak", "gak", "ga"}
QUESTION_WORDS = {"apa", "siapa", "kapan", "mana", "mengapa", "kenapa", "bagaimana", "berapa", "apakah"}
REQUEST_CUES = {"tolong", "mohon", "silakan", "bisa", "maukah", "maukah", "ayo", "mari", "please"}
CORRECTION_CUES = {
    ("maksud", "saya"), ("maksud", "aku"), ("maksud", "ku"),
    ("yang", "benar"), ("lebih", "tepat"), ("tepatnya",),
    ("sebenarnya",), ("koreksi",), ("bukan", "begitu"),
}
REFUSAL_CUES = {
    ("tidak", "bisa"), ("tak", "bisa"), ("nggak", "bisa"),
    ("enggak", "bisa"), ("tidak", "mau"), ("tak", "mau"),
    ("nggak", "mau"), ("enggak", "mau"), ("menolak",),
}
STOPWORDS = {
    "aku", "saya", "kamu", "kau", "dia", "kami", "kita", "mereka",
    "ini", "itu", "yang", "dan", "atau", "di", "ke", "dari", "pada",
    "untuk", "dengan", "adalah", "ada", "akan", "sudah", "belum",
    "tidak", "tak", "bukan", "apa", "siapa", "mana", "bagaimana",
    "kenapa", "mengapa", "berapa", "apakah", "ya", "iya", "baik",
}


def words(text: str) -> list[str]:
    return WORD_RE.findall(text.casefold())


def starts_with_phrase(tokens: list[str], phrases: set[tuple[str, ...]]) -> bool:
    return any(tuple(tokens[:len(phrase)]) == phrase for phrase in phrases)


def contains_phrase(tokens: list[str], phrases: set[tuple[str, ...]]) -> bool:
    return any(
        tuple(tokens[index:index + len(phrase)]) == phrase
        for phrase in phrases
        for index in range(len(tokens) - len(phrase) + 1)
    )


def _relation(label: str, codes: list[tuple[int, str]], alternatives: list[str]) -> dict[str, object]:
    evidence = [
        {"turn_index": turn, "feature_code": code, "polarity": "supports", "observed": True}
        for turn, code in codes
    ]
    strength = "moderate" if len(evidence) >= 2 else "weak"
    return {
        "relation_type": label,
        "status": "candidate",
        "reliability": {
            "evidence_strength": strength,
            "calibration": "uncalibrated",
            "supporting_evidence_count": len(evidence),
            "contradicting_evidence_count": 0,
        },
        "evidence": evidence,
        "alternative_relation_types": alternatives,
    }


def classify_relation_pair(left: str, right: str, source_line: int) -> dict[str, object]:
    """Return relation hypotheses from transparent cues; never a final label."""
    left_tokens, right_tokens = words(left), words(right)
    left_q = left.rstrip().endswith(("?", "？"))
    right_q = right.rstrip().endswith(("?", "？"))
    right_first = right_tokens[0] if right_tokens else ""
    left_first = left_tokens[0] if left_tokens else ""
    right_ack = right_first in ACK
    right_neg = right_first in NEG
    right_interrogative = right_first in QUESTION_WORDS
    left_request = any(token in REQUEST_CUES for token in left_tokens[:5])
    correction = starts_with_phrase(right_tokens, CORRECTION_CUES)
    refusal = contains_phrase(right_tokens, REFUSAL_CUES)
    shared = (set(left_tokens) - STOPWORDS) & (set(right_tokens) - STOPWORDS)
    left_content = set(left_tokens) - STOPWORDS
    right_content = set(right_tokens) - STOPWORDS
    overlap = bool(shared) and (
        len(shared) >= 2 or len(shared) / max(1, len(left_content | right_content)) >= 0.25
    )

    candidates: list[dict[str, object]] = []
    if correction:
        candidates.append(_relation("correcting", [(2, "second_turn_starts_with_correction_marker")], []))
    if refusal and left_request:
        candidates.append(_relation("refusing", [
            (1, "first_turn_contains_possible_request_marker"),
            (2, "second_turn_starts_with_refusal_expression"),
        ], []))
    if right_ack and left_q:
        candidates.append(_relation("confirming", [
            (1, "first_turn_ends_with_question_mark"),
            (2, "second_turn_starts_with_affirmative_acknowledgement"),
        ], ["answering", "acknowledging"]))
    elif right_ack:
        candidates.append(_relation("acknowledging", [
            (2, "second_turn_starts_with_affirmative_acknowledgement"),
        ], ["confirming", "responding"]))
    if right_neg and not refusal:
        candidates.append(_relation("denying", [
            (2, "second_turn_starts_with_negation"),
        ], ["refusing", "responding"]))
    if left_q and not right_q and not right_ack and not right_neg and not refusal:
        candidates.append(_relation("answering", [
            (1, "first_turn_ends_with_question_mark"),
            (2, "second_turn_is_not_question_marked"),
        ], ["responding"]))
    if right_q and right_interrogative:
        candidates.append(_relation("clarification_request", [
            (2, "second_turn_question_starts_with_interrogative"),
        ], ["responding"]))
    elif right_q and not left_q:
        candidates.append(_relation("responding", [
            (1, "first_turn_is_not_question_marked"),
            (2, "second_turn_ends_with_question_mark"),
        ], ["clarification_request", "topic_continuation"]))
    if overlap:
        candidates.append(_relation("topic_continuation", [
            (1, "shared_content_lexemes_present"),
            (2, "shared_content_lexemes_present"),
        ], ["responding"]))

    # A broad response hypothesis is retained only when another observable
    # inter-turn cue exists; otherwise the pair remains explicitly unknown.
    if not candidates:
        candidates.append({
            "relation_type": "unknown",
            "status": "unknown",
            "reliability": {
                "evidence_strength": "insufficient",
                "calibration": "uncalibrated",
                "supporting_evidence_count": 0,
                "contradicting_evidence_count": 0,
            },
            "evidence": [],
            "alternative_relation_types": [],
        })

    labels = [str(item["relation_type"]) for item in candidates]
    for item in candidates:
        item["alternative_relation_types"] = sorted(
            set(item["alternative_relation_types"]) | (set(labels) - {str(item["relation_type"])})
        )

    return {
        "schema_version": "1.0",
        "purpose": "offline_inter_turn_relation_analysis",
        "runtime_use": False,
        "contains_dialog_text": False,
        "candidate_id": f"line-{source_line}",
        "source": {
            "corpus_line": source_line,
            "delimiter_basis": "single_dot_slash_separator",
            "source_record_id": None,
        },
        "turns": [
            {"index": 1, "utterance_present": True},
            {"index": 2, "utterance_present": True},
        ],
        "speaker_assignment": {
            "status": "unresolved",
            "first_turn_speaker": None,
            "second_turn_speaker": None,
        },
        "candidate_relations": candidates,
        "extraction": {
            "method_id": "surface_relation_hypothesis_extractor",
            "method_version": "0.1",
            "signals_only": True,
            "human_verified": False,
        },
    }


def _update_quality_metrics(record: dict[str, object], metrics: dict[str, object]) -> None:
    relations = record["candidate_relations"]
    assert isinstance(relations, list)
    count = len(relations)
    distribution = metrics["hypotheses_per_record"]
    distribution[str(count)] += 1
    labels = [str(item["relation_type"]) for item in relations]
    candidate_labels = [str(item["relation_type"]) for item in relations if item["status"] == "candidate"]
    statuses = [str(item["status"]) for item in relations]
    if labels and all(label == "unknown" for label in labels):
        metrics["unknown_only_records"] += 1
    if count > 1:
        metrics["multiple_hypothesis_records"] += 1
    else:
        metrics["single_hypothesis_records"] += 1
    if candidate_labels:
        metrics["records_with_candidate"] += 1
        metrics["candidate_hypotheses_per_record"][str(len(candidate_labels))] += 1
        if len(candidate_labels) > 1:
            metrics["multiple_candidate_records"] += 1
        else:
            metrics["single_candidate_records"] += 1
        for first, second in combinations(sorted(set(candidate_labels)), 2):
            metrics["relation_cooccurrence_counts"][f"{first}+{second}"] += 1
    for item in relations:
        reliability = item["reliability"]
        metrics["evidence_strength_counts"][str(reliability["evidence_strength"])] += 1
        for evidence in item["evidence"]:
            metrics["evidence_feature_counts"][str(evidence["feature_code"])] += 1


def _quality_summary(metrics: dict[str, object], records_analyzed: int) -> dict[str, object]:
    with_candidate = int(metrics["records_with_candidate"])
    return {
        "records_with_candidate": with_candidate,
        "candidate_record_rate_percent": round(100 * with_candidate / records_analyzed, 2) if records_analyzed else 0.0,
        "unknown_only_records": int(metrics["unknown_only_records"]),
        "multiple_hypothesis_records": int(metrics["multiple_hypothesis_records"]),
        "single_hypothesis_records_including_unknown": int(metrics["single_hypothesis_records"]),
        "hypotheses_per_record_including_unknown": dict(sorted(metrics["hypotheses_per_record"].items(), key=lambda item: int(item[0]))),
        "candidate_hypotheses_per_record": dict(sorted(metrics["candidate_hypotheses_per_record"].items(), key=lambda item: int(item[0]))),
        "single_candidate_records": int(metrics["single_candidate_records"]),
        "multiple_candidate_records": int(metrics["multiple_candidate_records"]),
        "relation_cooccurrence_counts": dict(sorted(metrics["relation_cooccurrence_counts"].items())),
        "evidence_strength_counts": dict(sorted(metrics["evidence_strength_counts"].items())),
        "evidence_feature_counts": dict(sorted(metrics["evidence_feature_counts"].items())),
        "reliability_assessment": "uncalibrated_surface_proxy_not_accuracy",
        "interpretation": "Candidate rate, ambiguity proxy, and evidence strength describe extractor signals only; they do not measure semantic correctness or calibrated confidence.",
    }


def _new_quality_metrics() -> dict[str, object]:
    return {
        "records_with_candidate": 0,
        "unknown_only_records": 0,
        "multiple_hypothesis_records": 0,
        "single_hypothesis_records": 0,
        "hypotheses_per_record": Counter(),
        "candidate_hypotheses_per_record": Counter(),
        "single_candidate_records": 0,
        "multiple_candidate_records": 0,
        "relation_cooccurrence_counts": Counter(),
        "evidence_strength_counts": Counter(),
        "evidence_feature_counts": Counter(),
    }


def extract_stream(stream: TextIO) -> tuple[list[dict[str, object]], dict[str, object]]:
    """Small-input helper for tests; production uses extract_file streaming."""
    records: list[dict[str, object]] = []
    relation_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    quality_metrics = _new_quality_metrics()
    invalid = 0
    for line_no, raw in enumerate(stream, start=1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
            utterances = row["utterances"]
            if not isinstance(utterances, list) or len(utterances) != 2:
                raise ValueError("utterances must contain exactly two strings")
            left, right = utterances
            if not isinstance(left, str) or not isinstance(right, str) or not left.strip() or not right.strip():
                raise ValueError("utterances must be non-empty strings")
            source_line = int(row.get("source_line", line_no))
            record = classify_relation_pair(left, right, source_line)
            records.append(record)
            _update_quality_metrics(record, quality_metrics)
            for candidate in record["candidate_relations"]:
                relation_counts[str(candidate["relation_type"])] += 1
                status_counts[str(candidate["status"])] += 1
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            invalid += 1
    return records, {
        "records_analyzed": len(records),
        "invalid_records": invalid,
        "relation_hypothesis_counts": dict(sorted(relation_counts.items())),
        "relation_status_counts": dict(sorted(status_counts.items())),
        "quality_diagnostics": _quality_summary(quality_metrics, len(records)),
    }


def _folder_bytes(folder: Path, excluded: set[Path]) -> int:
    total = 0
    for path in folder.rglob("*"):
        if path.is_file() and path not in excluded:
            total += path.stat().st_size
    return total


def extract_file(source: Path, output_dir: Path, max_total_bytes: int = 90 * 1024 * 1024) -> dict[str, object]:
    if not 1 <= max_total_bytes <= 90 * 1024 * 1024:
        raise ValueError("Batas total folder harus antara 1 dan 90 MiB.")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "dialog_relation_candidates.jsonl.gz"
    report_path = output_dir / "dialog_relation_report.json"
    temp_path = output_dir / ".dialog_relation_candidates.jsonl.gz.tmp"
    report_temp = output_dir / ".dialog_relation_report.json.tmp"
    excluded = {output_path, report_path, temp_path, report_temp}
    existing_bytes = _folder_bytes(output_dir, excluded)
    available = max_total_bytes - existing_bytes
    if available <= 0:
        raise ValueError("Folder pembelajaran sudah mencapai batas ukuran.")

    relation_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    quality_metrics = _new_quality_metrics()
    invalid = 0
    analyzed = 0
    written = 0
    try:
        with source.open("r", encoding="utf-8", errors="replace") as input_stream, gzip.open(temp_path, "wt", encoding="utf-8", compresslevel=9, newline="") as output_stream:
            for line_no, raw in enumerate(input_stream, start=1):
                if not raw.strip():
                    continue
                try:
                    row = json.loads(raw)
                    utterances = row["utterances"]
                    if not isinstance(utterances, list) or len(utterances) != 2:
                        raise ValueError("utterances must contain exactly two strings")
                    left, right = utterances
                    if not isinstance(left, str) or not isinstance(right, str) or not left.strip() or not right.strip():
                        raise ValueError("utterances must be non-empty strings")
                    source_line = int(row.get("source_line", line_no))
                    record = classify_relation_pair(left, right, source_line)
                except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                    invalid += 1
                    continue
                encoded = json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
                output_stream.write(encoded)
                written += len(encoded.encode("utf-8"))
                # Check the compressed temporary file, not its expanded JSON size.
                if temp_path.stat().st_size > available - 1024 * 1024:
                    raise ValueError("Batas total folder 90 MiB akan terlampaui; hasil baru dibatalkan.")
                analyzed += 1
                _update_quality_metrics(record, quality_metrics)
                for candidate in record["candidate_relations"]:
                    relation_counts[str(candidate["relation_type"])] += 1
                    status_counts[str(candidate["status"])] += 1

        report = {
            "report_version": "1.0",
            "purpose": "aggregate_inter_turn_relation_hypothesis_report",
            "records_analyzed": analyzed,
            "invalid_records": invalid,
            "relation_hypothesis_counts": dict(sorted(relation_counts.items())),
            "relation_status_counts": dict(sorted(status_counts.items())),
            "quality_diagnostics": _quality_summary(quality_metrics, analyzed),
            "interpretation_limits": [
                "Semua relasi otomatis adalah hipotesis berbasis sinyal permukaan, bukan label semantik gold.",
                "Status supported tidak dikeluarkan oleh extractor heuristik ini.",
                "Kekuatan bukti tidak terkalibrasi dan tidak sama dengan probabilitas kebenaran.",
                "Tanda tanya, negasi, kata pengakuan, penanda koreksi, dan overlap leksikal dapat memiliki fungsi lain.",
                "Identitas pembicara tidak ditebak; pemisah sumber bukan bukti dua pembicara.",
                "Teks dialog tidak disalin ke laporan; keluaran bukan data runtime atau bank jawaban.",
            ],
            "runtime_use": False,
            "contains_dialog_text": False,
        }
        compressed_bytes = temp_path.stat().st_size
        report["output_data_bytes_uncompressed"] = written
        report["output_data_bytes_compressed"] = compressed_bytes
        report["output_format"] = "gzip_jsonl"
        report_bytes = (json.dumps(report, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        if compressed_bytes + len(report_bytes) > available:
            raise ValueError("Laporan membuat batas total folder 90 MiB terlampaui.")
        report_temp.write_bytes(report_bytes)
        os.replace(temp_path, output_path)
        os.replace(report_temp, report_path)
        if _folder_bytes(output_dir, set()) > max_total_bytes:
            output_path.unlink(missing_ok=True)
            report_path.unlink(missing_ok=True)
            raise ValueError("Audit akhir menemukan folder melebihi batas 90 MiB.")
        report["output_data_bytes"] = compressed_bytes
        report["output_report_bytes"] = len(report_bytes)
        report["folder_total_bytes"] = _folder_bytes(output_dir, set())
        return report
    except Exception:
        temp_path.unlink(missing_ok=True)
        report_temp.unlink(missing_ok=True)
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description="Ekstrak hipotesis relasi antargiliran tanpa menyimpan teks dialog.")
    parser.add_argument("source", nargs="?", type=Path, default=Path.home() / "indo_gru_learning" / "dialog_pairs.jsonl")
    parser.add_argument("--output-dir", type=Path, default=Path.home() / "indo_gru_learning")
    parser.add_argument("--max-total-mb", type=int, default=90, help="Batas seluruh folder pembelajaran dalam MiB (maksimal 90).")
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error(f"File kandidat tidak ditemukan: {args.source}")
    try:
        report = extract_file(args.source, args.output_dir, args.max_total_mb * 1024 * 1024)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"GAGAL: {error}")
        return 1
    print("EKSTRAKSI HIPOTESIS RELASI DIALOG SELESAI")
    for key in ("records_analyzed", "invalid_records", "relation_hypothesis_counts", "relation_status_counts", "output_data_bytes", "folder_total_bytes"):
        print(f"{key}: {report[key]}")
    print(f"Hasil: {args.output_dir}")
    print("contains_dialog_text: false")
    print("runtime_use: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
