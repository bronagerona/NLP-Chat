"""Lookup makna utama leksikal berdasarkan lemma dan POS kanonis."""

from collections.abc import Mapping
from typing import Any


def ambil_makna_utama(dataset: Mapping[str, Any], lemma: str, pos: str) -> dict[str, Any] | None:
    """Ambil satu makna utama; tidak melakukan disambiguasi antar-sense."""
    if not isinstance(dataset, Mapping):
        raise TypeError("Dataset semantik harus berupa mapping.")
    if not isinstance(lemma, str) or not lemma:
        raise ValueError("Lemma wajib berupa string nonkosong.")
    if not isinstance(pos, str) or not pos:
        raise ValueError("POS wajib berupa string nonkosong.")
    lexemes = dataset.get("lexemes")
    if not isinstance(lexemes, list):
        raise ValueError("Dataset lexemes harus berupa array.")
    matches = [item for item in lexemes if isinstance(item, Mapping) and item.get("lemma") == lemma and item.get("pos") == pos]
    if len(matches) > 1:
        raise ValueError(f"Dataset melanggar keunikan lemma: {lemma}/{pos}.")
    if not matches:
        return None
    sense = matches[0].get("sense")
    if not isinstance(sense, Mapping):
        raise ValueError(f"Makna utama tidak valid untuk {lemma}/{pos}.")
    return dict(sense)
