"""Pemuatan dan validasi Knowledge Base yang terpisah dari kamus linguistik."""

import json
from pathlib import Path
from collections.abc import Mapping

KNOWLEDGE_BASE_PATH = Path(__file__).resolve().parent.parent / "data" / "knowledge_base.json"


def muat_knowledge_base(path=KNOWLEDGE_BASE_PATH):
    """Muat basis pengetahuan dan validasi struktur minimumnya."""
    with Path(path).open("r", encoding="utf-8") as file:
        data = json.load(file)
    validasi_knowledge_base(data)
    return data


def validasi_knowledge_base(data):
    if not isinstance(data, Mapping):
        raise TypeError("Knowledge Base harus berupa mapping.")
    if data.get("version") != 1:
        raise ValueError("Versi Knowledge Base tidak didukung.")
    records = data.get("records")
    if not isinstance(records, list):
        raise TypeError("records harus berupa list.")

    ids = set()
    for record in records:
        if not isinstance(record, Mapping):
            raise TypeError("Setiap record harus berupa mapping.")
        record_id = record.get("id")
        if not isinstance(record_id, str) or not record_id.strip():
            raise ValueError("Setiap record harus memiliki id.")
        if record_id in ids:
            raise ValueError(f"ID record duplikat: {record_id}")
        ids.add(record_id)
        for field in ("title", "category", "answer"):
            if not isinstance(record.get(field), str) or not record[field].strip():
                raise ValueError(f"Field {field} wajib berupa string tidak kosong.")
        keywords = record.get("keywords")
        if not isinstance(keywords, list) or not keywords:
            raise ValueError("Setiap record harus memiliki daftar keywords.")
        if any(not isinstance(word, str) or not word.strip() for word in keywords):
            raise ValueError("Setiap keyword harus berupa string tidak kosong.")
        source = record.get("source")
        if not isinstance(source, Mapping):
            raise ValueError("Setiap record harus memiliki metadata source.")
        if not all(
            isinstance(source.get(field), str) and source[field].strip()
            for field in ("type", "path", "description")
        ):
            raise ValueError("Metadata source harus memuat type, path, dan description.")
    return True
