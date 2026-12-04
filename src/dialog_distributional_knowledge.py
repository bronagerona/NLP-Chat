"""Pembaca aman untuk sinyal asosiasi distribusional hasil belajar offline.

Modul ini tidak mengubah asosiasi menjadi fakta atau makna. Pemanggil hanya
mendapat skor dukungan statistik untuk membandingkan dua himpunan token.
"""
from __future__ import annotations

from collections.abc import Mapping
import hashlib
import json
from pathlib import Path

DEFAULT_PATH = Path.home() / "indo_gru_learning" / "dialog_distributional_knowledge.json"


def token_id(token: str) -> str:
    if not isinstance(token, str):
        return ""
    normalized = token.casefold().strip()
    if not normalized:
        return ""
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def load_knowledge(path: Path = DEFAULT_PATH) -> dict | None:
    """Muat hanya artefak dengan skema dan batas ukuran yang dikenal."""
    try:
        if not path.is_file() or path.stat().st_size > 10 * 1024 * 1024:
            return None
        with path.open("r", encoding="utf-8") as source:
            data = json.load(source)
    except (OSError, json.JSONDecodeError):
        return None
    if (
        not isinstance(data, Mapping)
        or data.get("artifact_type") != "hashed_distributional_associations"
        or data.get("schema_version") != "1.0"
        or data.get("contains_dialog_text") is not False
        or data.get("contains_raw_tokens") is not False
    ):
        return None
    return dict(data)


def association_support(left_tokens, right_tokens, knowledge, relation="cross_turn") -> int:
    """Kembalikan dukungan maksimum antar-token; nol bila bukti tidak ada."""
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
    wanted = {
        ":".join(sorted((a, b)))
        for a in left for b in right if a != b
    }
    best = 0
    for row in rows:
        if not isinstance(row, Mapping) or row.get("token_pair") not in wanted:
            continue
        support = row.get("support")
        if isinstance(support, int) and support > best:
            best = support
    return best
