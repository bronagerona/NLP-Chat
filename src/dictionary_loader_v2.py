"""Loader kanonis untuk kamus dengan satu record per lemma.

Kontrak setiap record hanya memuat lemma, pos, dan makna. Proyeksi untuk
pipeline lama dibuat secara eksplisit dari lemma/POS; teks makna tidak pernah
menjadi bagian dari inventaris kosakata.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping


POS_VALID = frozenset({
    "nomina",
    "verba",
    "adjektiva",
    "adverbia",
    "pronomina",
    "penunjuk",
    "konjungsi",
    "preposisi",
    "numeralia",
    "interjeksi",
    "partikel",
    "tanya",
})

DEFAULT_KAMUS = Path(__file__).resolve().parents[1] / "data" / "kamus.json"
_FIELD_RECORD = frozenset({"lemma", "pos", "makna"})


class KesalahanKamusKanonis(ValueError):
    """Dilempar ketika struktur kamus tidak memenuhi kontrak kanonis."""


def validasi_data_kamus(data: Any) -> dict[str, dict[str, Any]]:
    """Validasi dokumen kanonis dan kembalikan indeks lemma ke record.

    Makna boleh null selama migrasi data lama dan sebelum pengisian 3.5.8.
    Jika tersedia, makna wajib berupa string nonkosong. Tidak ada field
    metadata lain yang diizinkan.
    """
    if not isinstance(data, dict) or set(data) != {"entries"}:
        raise KesalahanKamusKanonis(
            "Struktur kamus harus berupa object dengan satu field 'entries'."
        )

    entries = data["entries"]
    if not isinstance(entries, list):
        raise KesalahanKamusKanonis("Field 'entries' harus berupa array.")

    records: dict[str, dict[str, Any]] = {}
    for index, entry in enumerate(entries):
        lokasi = f"entries[{index}]"
        if not isinstance(entry, dict):
            raise KesalahanKamusKanonis(f"{lokasi} harus berupa object.")
        field_wajib = _FIELD_RECORD
        field_dengan_turunan = _FIELD_RECORD | {"turunan"}
        if set(entry) not in (field_wajib, field_dengan_turunan):
            raise KesalahanKamusKanonis(
                f"{lokasi} wajib memiliki field lemma, pos, makna, dan opsional turunan."
            )

        lemma = entry["lemma"]
        pos = entry["pos"]
        makna = entry["makna"]

        if not isinstance(lemma, str) or not lemma:
            raise KesalahanKamusKanonis(f"{lokasi}.lemma harus berupa string nonkosong.")
        if lemma != lemma.strip() or any(char.isspace() for char in lemma):
            raise KesalahanKamusKanonis(
                f"{lokasi}.lemma harus berupa satu token tanpa whitespace."
            )
        if lemma != lemma.lower():
            raise KesalahanKamusKanonis(f"{lokasi}.lemma harus menggunakan huruf kecil.")
        if lemma in records:
            raise KesalahanKamusKanonis(f"Lemma duplikat: {lemma!r}.")

        if not isinstance(pos, str) or pos not in POS_VALID:
            raise KesalahanKamusKanonis(
                f"{lokasi}.pos harus salah satu dari 12 kategori POS kanonis."
            )

        if makna is not None and (
            not isinstance(makna, str) or not makna.strip()
        ):
            raise KesalahanKamusKanonis(
                f"{lokasi}.makna harus berupa string nonkosong atau null."
            )

        record = {"lemma": lemma, "pos": pos, "makna": makna}
        if "turunan" in entry:
            turunan = entry["turunan"]
            if not isinstance(turunan, dict):
                raise KesalahanKamusKanonis(f"{lokasi}.turunan harus berupa object.")
            for bentuk, pos_turunan in turunan.items():
                if (
                    not isinstance(bentuk, str)
                    or not bentuk
                    or bentuk != bentuk.lower()
                    or bentuk != " ".join(bentuk.split())
                ):
                    raise KesalahanKamusKanonis(
                        f"Bentuk turunan pada {lokasi} harus lowercase dengan pemisah spasi tunggal."
                    )
                field_turunan = set(pos_turunan) if isinstance(pos_turunan, dict) else set()
                field_diizinkan = {"pos", "pola", "valensi", "suara"}
                if (
                    not isinstance(pos_turunan, dict)
                    or not {"pos", "pola"}.issubset(field_turunan)
                    or not field_turunan.issubset(field_diizinkan)
                    or not isinstance(pos_turunan.get("pos"), str)
                    or pos_turunan["pos"] not in POS_VALID
                    or not isinstance(pos_turunan.get("pola"), str)
                    or not pos_turunan["pola"].strip()
                    or ("valensi" in pos_turunan and pos_turunan["valensi"] not in {"transitif", "intransitif"})
                    or ("suara" in pos_turunan and pos_turunan["suara"] != "pasif")
                    or (("valensi" in pos_turunan or "suara" in pos_turunan) and pos_turunan["pos"] != "verba")
                ):
                    raise KesalahanKamusKanonis(
                        f"Turunan {bentuk!r} pada {lokasi} wajib memiliki POS dan pola valid; metadata sintaksis opsional hanya untuk verba."
                    )
            record["turunan"] = dict(turunan)
        records[lemma] = record

    pemilik_bentuk = {}
    for lemma, record in records.items():
        for bentuk in record.get("turunan", {}):
            if bentuk in records:
                raise KesalahanKamusKanonis(
                    f"Bentuk turunan {bentuk!r} bertabrakan dengan lemma inti."
                )
            if bentuk in pemilik_bentuk:
                raise KesalahanKamusKanonis(
                    f"Bentuk turunan {bentuk!r} dimiliki lebih dari satu lemma."
                )
            pemilik_bentuk[bentuk] = lemma

    return records


def muat_kamus_kanonis(path: str | Path = DEFAULT_KAMUS) -> dict[str, dict[str, Any]]:
    """Muat dan validasi file kamus dalam format kanonis."""
    file_path = Path(path)
    try:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise KesalahanKamusKanonis(f"JSON kamus tidak valid: {error}") from error
    except OSError as error:
        raise KesalahanKamusKanonis(f"Tidak dapat membaca kamus: {error}") from error
    return validasi_data_kamus(data)


def validasi_data_kamus_kompatibel(data: Any) -> dict[str, dict[str, Any]]:
    """Baca format lama lemma->POS atau format kanonis tanpa meratakan field.

    Format lama dinormalisasi menjadi record dengan makna null untuk masa
    migrasi. Format kanonis tetap melewati validator ketat tiga field.
    """
    if isinstance(data, dict) and set(data) == {"entries"}:
        return validasi_data_kamus(data)
    if not isinstance(data, dict):
        raise KesalahanKamusKanonis("Kamus lama harus berupa object lemma ke POS.")
    records: dict[str, dict[str, Any]] = {}
    for lemma, pos in data.items():
        if not isinstance(lemma, str) or not lemma or lemma != lemma.lower():
            raise KesalahanKamusKanonis(f"Lemma lama tidak valid: {lemma!r}.")
        if lemma != lemma.strip() or any(char.isspace() for char in lemma):
            raise KesalahanKamusKanonis(f"Lemma lama harus satu token: {lemma!r}.")
        if not isinstance(pos, str) or pos not in POS_VALID:
            raise KesalahanKamusKanonis(f"POS lama untuk {lemma!r} tidak valid.")
        records[lemma] = {"lemma": lemma, "pos": pos, "makna": None}
    return records


def muat_record_kamus(path: str | Path = DEFAULT_KAMUS) -> dict[str, dict[str, Any]]:
    """Muat record kamus melalui kontrak tunggal, termasuk format transisi lama."""
    file_path = Path(path)
    try:
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file, object_pairs_hook=_object_tanpa_duplikat)
    except json.JSONDecodeError as error:
        raise KesalahanKamusKanonis(f"JSON kamus tidak valid: {error}") from error
    except OSError as error:
        raise KesalahanKamusKanonis(f"Tidak dapat membaca kamus: {error}") from error
    except KesalahanKamusKanonis:
        raise
    return validasi_data_kamus_kompatibel(data)


def _object_tanpa_duplikat(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise KesalahanKamusKanonis(f"Key JSON kamus duplikat: {key!r}.")
        result[key] = value
    return result


def proyeksi_lemma_pos(
    records: Mapping[str, Mapping[str, Any]],
) -> dict[str, str]:
    """Buat mapping kompatibilitas lemma -> POS tanpa membaca field makna."""
    proyeksi: dict[str, str] = {}
    for lemma, record in records.items():
        if not isinstance(record, Mapping):
            raise KesalahanKamusKanonis(f"Record untuk {lemma!r} harus berupa mapping.")
        record_lemma = record.get("lemma")
        pos = record.get("pos")
        if record_lemma != lemma or not isinstance(pos, str) or pos not in POS_VALID:
            raise KesalahanKamusKanonis(
                f"Record {lemma!r} tidak memiliki pasangan lemma/POS kanonis."
            )
        proyeksi[lemma] = pos
    return proyeksi


def ambil_record_lemma(
    records: Mapping[str, Mapping[str, Any]], lemma: str
) -> Mapping[str, Any] | None:
    """Ambil satu record kanonis; tidak melakukan pencarian berdasarkan makna."""
    return records.get(lemma)
