"""Operasi sense leksikal v2 yang konservatif; belum dipanggil runtime."""

from collections.abc import Mapping, Sequence
from typing import Any


def pilih_sense(
    dataset: Mapping[str, Any],
    lexeme_id: str,
    candidate_sense_ids: Sequence[str],
    evidence_refs: Sequence[str] = (),
    bukti_membedakan: bool = False,
) -> dict[str, Any]:
    """Pilih sense dari kandidat verified dan bukti eksplisit.

    Kandidat harus sudah disaring oleh analisis konteks/konstruksi eksternal.
    Fungsi ini tidak melakukan pencocokan makna otomatis.
    """
    if not isinstance(dataset, Mapping):
        raise TypeError("Dataset harus berupa mapping.")
    if not isinstance(candidate_sense_ids, (list, tuple)):
        raise TypeError("candidate_sense_ids harus berupa sequence.")
    if len(set(candidate_sense_ids)) != len(candidate_sense_ids):
        raise ValueError("Daftar kandidat sense tidak boleh duplikat.")

    lexeme = next(
        (item for item in dataset.get("lexemes", [])
         if isinstance(item, Mapping) and item.get("lexeme_id") == lexeme_id),
        None,
    )
    if lexeme is None:
        raise ValueError(f"Lexeme tidak ditemukan: {lexeme_id}")

    senses = {
        sense.get("sense_id"): sense
        for sense in lexeme.get("senses", [])
        if isinstance(sense, Mapping) and isinstance(sense.get("sense_id"), str)
    }
    for sense_id in candidate_sense_ids:
        if sense_id not in senses:
            raise ValueError(f"Sense bukan milik lexeme {lexeme_id}: {sense_id}")

    sources = {
        source.get("source_id")
        for source in dataset.get("sources", [])
        if isinstance(source, Mapping)
    }
    if any(not isinstance(ref, str) or ref not in sources for ref in evidence_refs):
        raise ValueError("evidence_refs harus menunjuk source_id yang terdaftar.")

    if not evidence_refs:
        return {"sense_id": None, "sense_status": "undetermined",
                "sense_candidates": [], "evidence_refs": []}

    verified = [
        sense_id for sense_id in candidate_sense_ids
        if senses[sense_id].get("verification", {}).get("status") == "verified"
    ]
    if len(verified) > 1:
        return {"sense_id": None, "sense_status": "ambiguous",
                "sense_candidates": verified, "evidence_refs": list(evidence_refs)}
    if len(verified) == 1 and bukti_membedakan:
        return {"sense_id": verified[0], "sense_status": "selected",
                "sense_candidates": [], "evidence_refs": list(evidence_refs)}
    return {"sense_id": None, "sense_status": "undetermined",
            "sense_candidates": [], "evidence_refs": list(evidence_refs)}
