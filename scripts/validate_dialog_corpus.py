#!/usr/bin/env python3
"""Validate the offline dialog corpus without loading it in chatbot runtime."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS = ROOT / "data" / "dialog" / "korpus_awal.json"
ALLOWED_SPEAKERS = {"pengguna", "joni"}


def validate(data: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Akar korpus harus berupa objek JSON."]
    if data.get("schema_version") != "1.0":
        errors.append("schema_version harus 1.0.")
    if data.get("purpose") != "offline_dialog_capability_evaluation":
        errors.append("purpose tidak sesuai.")
    if data.get("runtime_use") is not False:
        errors.append("runtime_use wajib false; korpus hanya untuk offline.")
    records = data.get("records")
    if not isinstance(records, list) or not records:
        return errors + ["records harus berupa array yang tidak kosong."]

    seen_ids: set[str] = set()
    for index, record in enumerate(records, start=1):
        prefix = f"records[{index - 1}]"
        if not isinstance(record, dict):
            errors.append(f"{prefix} harus berupa objek.")
            continue
        record_id = record.get("id")
        if not isinstance(record_id, str) or not record_id.strip():
            errors.append(f"{prefix}.id wajib berupa string nonkosong.")
        elif record_id in seen_ids:
            errors.append(f"ID duplikat: {record_id}.")
        else:
            seen_ids.add(record_id)

        for field in ("capability",):
            if not isinstance(record.get(field), str) or not record[field].strip():
                errors.append(f"{prefix}.{field} wajib diisi.")

        source = record.get("source")
        if not isinstance(source, dict) or not all(
            isinstance(source.get(key), str) and source[key].strip()
            for key in ("type", "date", "license")
        ):
            errors.append(f"{prefix}.source wajib memuat type, date, dan license.")

        turns = record.get("turns")
        if not isinstance(turns, list) or len(turns) < 2:
            errors.append(f"{prefix}.turns minimal dua giliran.")
        else:
            expected_numbers = list(range(1, len(turns) + 1))
            actual_numbers = []
            for turn_index, turn in enumerate(turns, start=1):
                if not isinstance(turn, dict):
                    errors.append(f"{prefix}.turns[{turn_index - 1}] harus berupa objek.")
                    continue
                actual_numbers.append(turn.get("turn"))
                if turn.get("speaker") not in ALLOWED_SPEAKERS:
                    errors.append(f"{prefix}.turns[{turn_index - 1}].speaker tidak dikenal.")
                if not isinstance(turn.get("text"), str) or not turn["text"].strip():
                    errors.append(f"{prefix}.turns[{turn_index - 1}].text wajib diisi.")
            if actual_numbers != expected_numbers:
                errors.append(f"{prefix}.turns harus berurutan mulai dari 1.")

        expected = record.get("expected")
        if not isinstance(expected, dict):
            errors.append(f"{prefix}.expected wajib berupa objek.")
        else:
            if not isinstance(expected.get("relation"), str) or not expected["relation"].strip():
                errors.append(f"{prefix}.expected.relation wajib diisi.")
            if not isinstance(expected.get("grounded_on"), list) or not expected["grounded_on"]:
                errors.append(f"{prefix}.expected.grounded_on wajib berupa array tidak kosong.")
            if expected.get("response_must_not_be_literal_template") is not True:
                errors.append(f"{prefix} harus melarang ketergantungan pada template literal.")
    return errors


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CORPUS
    try:
        with path.open("r", encoding="utf-8") as stream:
            data = json.load(stream)
    except (OSError, json.JSONDecodeError) as error:
        print(f"GAGAL MEMUAT KORPUS: {error}")
        return 1

    errors = validate(data)
    if errors:
        print("VALIDASI KORPUS DIALOG GAGAL:")
        for number, error in enumerate(errors, start=1):
            print(f"{number}. {error}")
        return 1

    print("VALIDASI KORPUS DIALOG BERHASIL")
    print(f"Jumlah contoh: {len(data['records'])}")
    print("Runtime use: false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
