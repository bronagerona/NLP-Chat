"""Mine weak semantic slot transitions from the offline dialog-pair corpus.

This learner deliberately bypasses the narrow runtime relation classifier. It
counts abstract compatibility between a question's requested semantic slot and
the slots present in the following candidate turn. Corpus pairs are not assumed
to be adjacent turns or true question-answer pairs. No utterance text or lemma
is written to the artifact; output remains offline and is not runtime knowledge.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import tempfile
from typing import Callable, TextIO

DEFAULT_SOURCE = Path.home() / "indo_gru_learning" / "dialog_pairs.jsonl"
DEFAULT_OUTPUT = Path("data/dialog/hasil_transisi_slot_semantik.json")
MAX_OUTPUT_BYTES = 10 * 1024 * 1024
MAX_FOLDER_BYTES = 90 * 1024 * 1024

# A question target can be structurally supplied by one or more semantic roles.
_TARGET_SLOTS = {
    "pelaku": ("pelaku",),
    "objek": ("objek",),
    "predikat": ("predikat",),
    "pelengkap": ("pelengkap",),
    "waktu": ("keterangan:waktu", "keterangan:waktu_atau_lokasi"),
    "lokasi": ("keterangan:tempat", "keterangan:waktu_atau_lokasi"),
    "alasan": ("keterangan:alasan",),
    "cara": ("keterangan:cara",),
    "tujuan": ("keterangan:tujuan",),
    "asal": ("keterangan:asal",),
    "jumlah": ("kuantitas",),
    "konfirmasi": ("polaritas_predikat",),
}


def _mapping(value):
    return value if isinstance(value, dict) else {}


def _slot_inventory(meaning):
    """Return present semantic slots as abstract role/type pairs."""
    meaning = _mapping(meaning)
    slots = []
    for role in ("pelaku", "predikat", "objek", "pelengkap"):
        value = meaning.get(role)
        if isinstance(value, dict) and (
            value.get("lemma") or value.get("kategori") or value.get("jenis")
        ):
            slots.append((role, value.get("jenis") or value.get("kategori") or "present"))
    for adjunct in meaning.get("keterangan", []):
        if isinstance(adjunct, dict) and adjunct.get("jenis"):
            slots.append(("keterangan:" + str(adjunct["jenis"]), "present"))
    if isinstance(meaning.get("kuantitas"), dict):
        slots.append(("kuantitas", "present"))
    predicate = _mapping(meaning.get("predikat"))
    if predicate.get("polaritas"):
        slots.append(("polaritas_predikat", str(predicate["polaritas"])))
    return slots


def _question_slot_matches(target, second_meaning):
    available = _slot_inventory(second_meaning)
    allowed = set(_TARGET_SLOTS.get(target, ()))
    return [
        {"requested_slot": target, "supplied_slot": role, "supplied_type": kind}
        for role, kind in available
        if role in allowed
    ]


def _turn_signature(parsed, semantic):
    meaning = _mapping(_mapping(semantic).get("makna"))
    predicate = _mapping(meaning.get("predikat"))
    return {
        "parse_status": _mapping(parsed).get("status", "unknown"),
        "semantic_status": _mapping(semantic).get("status", "unknown"),
        "sentence_type": _mapping(parsed).get("jenis_kalimat") or _mapping(semantic).get("jenis_kalimat") or "unknown",
        "meaning_type": meaning.get("jenis") or "unknown",
        "question_target": meaning.get("target_pertanyaan") or "none",
        "predicate_category": predicate.get("kategori") or "none",
        "predicate_polarity": predicate.get("polaritas") or "none",
        "slots": sorted(role for role, _ in _slot_inventory(meaning)),
    }


def learn_stream(stream: TextIO, analyze: Callable[[str], tuple[dict, dict]], min_support: int = 3) -> dict:
    if min_support < 1:
        raise ValueError("min_support harus minimal 1.")
    slot_counts = Counter()
    pair_counts = Counter()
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
            totals["records_analyzed"] += 1
            totals["turns_analyzed"] += 2
            totals["parseable_turns"] += int(_mapping(parsed1).get("status") == "cocok")
            totals["parseable_turns"] += int(_mapping(parsed2).get("status") == "cocok")
            totals["complete_semantic_turns"] += int(_mapping(semantic1).get("status") == "lengkap")
            totals["complete_semantic_turns"] += int(_mapping(semantic2).get("status") == "lengkap")

            first = _mapping(_mapping(semantic1).get("makna"))
            second = _mapping(_mapping(semantic2).get("makna"))
            sig1 = _turn_signature(parsed1, semantic1)
            sig2 = _turn_signature(parsed2, semantic2)
            if sig1["semantic_status"] == "lengkap" and sig2["semantic_status"] == "lengkap":
                pair_key = json.dumps({"first": sig1, "second": sig2}, sort_keys=True, separators=(",", ":"))
                pair_counts[pair_key] += 1
                totals["complete_frame_pairs"] += 1

            if first.get("jenis") == "pertanyaan":
                target = first.get("target_pertanyaan")
                if target in _TARGET_SLOTS and sig2["semantic_status"] == "lengkap":
                    totals["question_pairs_with_complete_second_turn"] += 1
                    matches = _question_slot_matches(target, second)
                    if matches:
                        totals["slot_compatible_pairs"] += 1
                        for match in matches:
                            key = json.dumps({
                                "question_target": target,
                                "response_meaning_type": second.get("jenis") or "unknown",
                                "supplied_slot": match["supplied_slot"],
                                "supplied_type": match["supplied_type"],
                            }, sort_keys=True, separators=(",", ":"))
                            slot_counts[key] += 1
        except (json.JSONDecodeError, KeyError, TypeError, ValueError, AttributeError):
            invalid += 1

    transitions = []
    for encoded, support in slot_counts.items():
        if support >= min_support:
            transitions.append({**json.loads(encoded), "support": support})
    transitions.sort(key=lambda item: (-item["support"], item["question_target"], item["supplied_slot"]))

    structural_pairs = []
    for encoded, support in pair_counts.items():
        if support >= min_support:
            structural_pairs.append({"signature": json.loads(encoded), "support": support})
    structural_pairs.sort(key=lambda item: -item["support"])

    return {
        "schema_version": "1.0",
        "artifact_type": "weak_semantic_slot_transition_mining",
        "purpose": "aggregate question-target and semantic-slot co-occurrence without the narrow runtime relation classifier",
        "source_records_analyzed": totals["records_analyzed"],
        "invalid_records": invalid,
        "coverage": {
            "turns": totals["turns_analyzed"],
            "parseable_turns": totals["parseable_turns"],
            "complete_semantic_turns": totals["complete_semantic_turns"],
            "complete_frame_pairs": totals["complete_frame_pairs"],
            "question_pairs_with_complete_second_turn": totals["question_pairs_with_complete_second_turn"],
            "slot_compatible_pairs": totals["slot_compatible_pairs"],
        },
        "min_support": min_support,
        "unique_slot_transitions": len(slot_counts),
        "slot_transitions_retained": len(transitions),
        "unique_complete_frame_pairs": len(pair_counts),
        "complete_frame_patterns_retained": len(structural_pairs),
        "slot_transitions": transitions,
        "structural_pairs": structural_pairs,
        "evidence_semantics": "weak_structural_cooccurrence",
        "runtime_use": False,
        "contains_dialog_text": False,
        "contains_lexical_items": False,
        "limitations": [
            "The corpus separator does not prove speaker identity, adjacency, or a question-answer relation.",
            "Slot compatibility is structural co-occurrence, not proof that the second turn answers the first.",
            "Support is frequency, not accuracy or confidence.",
            "No response text, template, lemma, or lexical item is learned or stored.",
            "Runtime integration is prohibited until independent held-out evaluation demonstrates benefit.",
        ],
    }


def _folder_size(folder: Path, exclude: set[Path]) -> int:
    if not folder.exists():
        return 0
    return sum(path.stat().st_size for path in folder.rglob("*") if path.is_file() and path not in exclude)


def write_artifact(report: dict, output: Path, max_folder_bytes: int = MAX_FOLDER_BYTES) -> int:
    encoded = (json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    if len(encoded) > MAX_OUTPUT_BYTES:
        raise ValueError("Artefak belajar melebihi batas 10 MiB.")
    output.parent.mkdir(parents=True, exist_ok=True)
    if _folder_size(output.parent, {output}) + len(encoded) > max_folder_bytes:
        raise ValueError("Penyimpanan akan melewati batas total folder 90 MiB.")
    fd, temp_name = tempfile.mkstemp(prefix=".slot-transition-", suffix=".tmp", dir=output.parent)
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
    parser = argparse.ArgumentParser(description="Pelajari transisi slot semantik dari pasangan kandidat dialog.")
    parser.add_argument("source", nargs="?", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--min-support", type=int, default=3)
    args = parser.parse_args()
    if not args.source.is_file():
        parser.error(f"File kandidat tidak ditemukan: {args.source}")
    root = Path(__file__).resolve().parents[1]
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from main import muat_record_kamus, proyeksi_kamus
    from src.parser import parse_teks
    from src.semantic_interpreter import interpretasi_semantik

    records = muat_record_kamus()
    lexicon = proyeksi_kamus(records)

    def analyze(text: str):
        parsed = parse_teks(text, lexicon)
        return parsed, interpretasi_semantik(parsed, records)

    try:
        with args.source.open("r", encoding="utf-8", errors="replace") as stream:
            report = learn_stream(stream, analyze, args.min_support)
        size = write_artifact(report, args.output)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"GAGAL: {error}")
        return 1
    for key in ("source_records_analyzed", "invalid_records", "coverage", "unique_slot_transitions", "slot_transitions_retained", "unique_complete_frame_pairs", "complete_frame_patterns_retained"):
        print(f"{key}: {report[key]}")
    print(f"artifact_bytes: {size}")
    print(f"artifact: {args.output}")
    print("runtime_use: false")
    print("contains_dialog_text: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
