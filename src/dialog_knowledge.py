"""Pemuatan katalog pengetahuan relasi dialog untuk runtime Joni."""
import json
from pathlib import Path
from collections.abc import Mapping


_PATH_KATALOG = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "dialog"
    / "pengetahuan_relasi_dialog.json"
)
_FIELD_WAJIB = {
    "relation_type",
    "abstract_function",
    "decision_policy",
    "validation_status",
}


def muat_katalog_pengetahuan_relasi(path=None):
    """Muat katalog dan validasi bentuk minimumnya; gagal tertutup saat rusak/hilang."""
    sumber = Path(path) if path is not None else _PATH_KATALOG
    try:
        with sumber.open("r", encoding="utf-8") as berkas:
            data = json.load(berkas)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {}

    if not isinstance(data, Mapping):
        return {}
    aturan = data.get("relation_rules")
    if not isinstance(aturan, list):
        return {}

    hasil = {}
    for item in aturan:
        if not isinstance(item, Mapping):
            return {}
        if not _FIELD_WAJIB.issubset(item):
            return {}
        jenis = item.get("relation_type")
        if not isinstance(jenis, str) or not jenis or jenis in hasil:
            return {}
        if not isinstance(item.get("abstract_function"), str):
            return {}
        if not isinstance(item.get("decision_policy"), str):
            return {}
        if not isinstance(item.get("validation_status"), str):
            return {}
        hasil[jenis] = {
            "abstract_function": item["abstract_function"],
            "decision_policy": item["decision_policy"],
            "validation_status": item["validation_status"],
        }
    return hasil


KATALOG_PENGETAHUAN_RELASI = muat_katalog_pengetahuan_relasi()
