"""Pembaca dan penskor bukti asosiasi distribusional hasil belajar offline.

Skor mengukur kekuatan ko-kemunculan relatif terhadap frekuensi marginal.
Skor ini bukan label semantik, fakta, atau kepastian maksud percakapan.
"""
from __future__ import annotations

from collections.abc import Mapping
import hashlib
import json
import math
from pathlib import Path

DEFAULT_PATH = Path.home() / "indo_gru_learning" / "dialog_distributional_knowledge.json"
MAX_ARTIFACT_BYTES = 10 * 1024 * 1024


def token_id(token: str) -> str:
    if not isinstance(token, str):
        return ""
    normalized = token.casefold().strip()
    if not normalized:
        return ""
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def load_knowledge(path: Path = DEFAULT_PATH) -> dict | None:
    """Muat artefak versi baru yang menyimpan denominator statistik."""
    try:
        if not path.is_file() or path.stat().st_size > MAX_ARTIFACT_BYTES:
            return None
        with path.open("r", encoding="utf-8") as source:
            data = json.load(source)
    except (OSError, json.JSONDecodeError):
        return None
    if (
        not isinstance(data, Mapping)
        or data.get("artifact_type") != "hashed_distributional_associations"
        or data.get("schema_version") != "1.1"
        or data.get("contains_dialog_text") is not False
        or data.get("contains_raw_tokens") is not False
    ):
        return None
    required = (
        "within_token_turn_frequency",
        "cross_first_frequency",
        "cross_second_frequency",
    )
    if any(not isinstance(data.get(key), Mapping) for key in required):
        return None
    return dict(data)


def association_support(left_tokens, right_tokens, knowledge, relation="cross_turn") -> int:
    """Dukungan mentah maksimum; dipertahankan untuk kompatibilitas pemanggil."""
    if relation not in {"cross_turn", "within_turn"}:
        raise ValueError("relation harus cross_turn atau within_turn.")
    if not isinstance(knowledge, Mapping):
        return 0
    rows = knowledge.get(relation)
    if not isinstance(rows, list):
        return 0
    left = {token_id(item) for item in left_tokens if token_id(item)}
    right = {token_id(item) for item in right_tokens if token_id(item)}
    if not left or not right:
        return 0
    wanted = {":".join(sorted((a, b))) for a in left for b in right if a != b}
    best = 0
    for row in rows:
        if isinstance(row, Mapping) and row.get("token_pair") in wanted:
            support = row.get("support")
            if isinstance(support, int) and support > best:
                best = support
    return best


def score_association(left_tokens, right_tokens, knowledge, relation="cross_turn") -> dict:
    """Skor pasangan dengan lift dan PMI berbasis frekuensi training.

    Within-turn memakai jumlah giliran training sebagai denominator.
    Cross-turn memakai dua marginal sisi ujaran dan menjumlahkan dua
    orientasi yang mungkin karena pasangan tersimpan tanpa arah.
    """
    if relation not in {"cross_turn", "within_turn"}:
        raise ValueError("relation harus cross_turn atau within_turn.")
    empty = {
        "available": False,
        "support": 0,
        "expected_support": 0.0,
        "lift": 0.0,
        "pmi_bits": 0.0,
        "evidence_type": "statistical_cooccurrence_only",
    }
    if not isinstance(knowledge, Mapping):
        return empty
    left = {token_id(item) for item in left_tokens if token_id(item)}
    right = {token_id(item) for item in right_tokens if token_id(item)}
    if not left or not right:
        return empty
    wanted = {":".join(sorted((a, b))) for a in left for b in right if a != b}
    rows = knowledge.get(relation)
    if not isinstance(rows, list):
        return empty
    frequencies = []
    for row in rows:
        if isinstance(row, Mapping) and row.get("token_pair") in wanted:
            support = row.get("support")
            if isinstance(support, int) and support > 0:
                frequencies.append((support, row["token_pair"]))
    if not frequencies:
        return empty

    within = relation == "within_turn"
    if within:
        marginals = knowledge.get("within_token_turn_frequency", {})
        population = knowledge.get("training_turns", 0)
    else:
        first = knowledge.get("cross_first_frequency", {})
        second = knowledge.get("cross_second_frequency", {})
        population = knowledge.get("training_records", 0)
    if not isinstance(population, int) or population <= 0:
        return empty

    best = None
    for support, pair in frequencies:
        a, b = pair.split(":")
        if within:
            fa, fb = marginals.get(a, 0), marginals.get(b, 0)
            expected = (fa * fb) / population
        else:
            expected = (
                first.get(a, 0) * second.get(b, 0)
                + first.get(b, 0) * second.get(a, 0)
            ) / population
        if not isinstance(expected, (int, float)) or expected <= 0:
            continue
        lift = support / expected
        candidate = {
            "available": True,
            "support": support,
            "expected_support": round(expected, 6),
            "lift": round(lift, 6),
            "pmi_bits": round(math.log2(lift), 6),
            "evidence_type": "statistical_cooccurrence_only",
        }
        if best is None or (candidate["pmi_bits"], support) > (best["pmi_bits"], best["support"]):
            best = candidate
    return best if best is not None else empty
