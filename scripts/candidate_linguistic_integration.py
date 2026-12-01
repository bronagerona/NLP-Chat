#!/usr/bin/env python3
"""Uji batch kandidat melalui lexical, morphological, dan parser pipeline."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.dictionary_loader_v2 import muat_record_kamus, proyeksi_lemma_pos
from src.lexical_analyzer import analisis_token
from src.morphological_analyzer import analisis_token_morfologi
from src.parser import parse_teks

DEFAULT_CALON = ROOT / "kamus" / "kandidat_lema.json"
DEFAULT_KAMUS = ROOT / "data" / "kamus.json"


def evaluasi_integrasi(data_calon: Any, kamus: Any) -> dict[str, Any]:
    if not isinstance(data_calon, dict) or not isinstance(kamus, dict):
        raise ValueError("Data calon dan kamus harus berupa object JSON.")
    daftar = data_calon.get("calon_lema")
    if not isinstance(daftar, list):
        raise ValueError("calon_lema harus berupa array.")

    kamus_uji = dict(kamus)
    for item in daftar:
        if not isinstance(item, dict):
            raise ValueError("Setiap calon harus berupa object.")
        lema, pos = item.get("lema"), item.get("pos")
        if not isinstance(lema, str) or not isinstance(pos, str):
            raise ValueError("Setiap calon harus memiliki lema dan POS berupa string.")
        if lema in kamus_uji:
            if kamus_uji[lema] != pos:
                raise ValueError(f"Lema {lema!r} sudah ada dengan POS berbeda.")
        else:
            kamus_uji[lema] = pos

    hasil = []
    for nomor, item in enumerate(daftar, start=1):
        lema, pos = item["lema"], item["pos"]
        leksikal = analisis_token(lema, lema, kamus_uji)
        morfologi = analisis_token_morfologi(lema, kamus_uji)

        if pos == "nomina":
            kalimat = f"{lema} makan."
            target_parser = "S"
        elif pos == "verba":
            kalimat = f"Aku {lema}."
            target_parser = "P"
        elif pos == "adjektiva":
            kalimat = f"Aku {lema}."
            target_parser = "P"
        elif pos == "adverbia":
            kalimat = f"Aku tidur {lema}."
            target_parser = "K"
        elif pos == "konjungsi":
            kalimat = f"Aku makan {lema} dia tidur."
            target_parser = "konjungsi"
        else:
            kalimat = None
            target_parser = "di luar cakupan parser dasar"

        if kalimat is None:
            parser_result = {
                "status": "TIDAK_DIUJI",
                "pola": None,
                "alasan": "POS ini belum memiliki template parser dasar dalam pengujian batch.",
            }
            status_parser = "TIDAK_DIUJI"
        else:
            parsed = parse_teks(kalimat, kamus_uji)
            parser_result = {
                "status": parsed["status"],
                "pola": parsed.get("pola"),
                "alasan": parsed.get("alasan"),
            }
            if pos == "konjungsi":
                # Melainkan/sekalipun sudah dikenali sebagai token konjungsi,
                # tetapi belum termasuk daftar penghubung yang didukung parser.
                status_parser = (
                    "DIKENALI_POLA_BELUM_DIDUKUNG"
                    if parsed["status"] == "sebagian"
                    and "Token tidak dikenal" not in (parsed.get("alasan") or "")
                    else "GAGAL"
                )
            else:
                ditemukan = any(
                    unsur.get("fungsi") == target_parser and lema in unsur.get("lemma", [])
                    for unsur in parsed.get("unsur", [])
                )
                status_parser = "LULUS" if parsed["status"] == "cocok" and ditemukan else "GAGAL"

        status_leksikal = (
            "LULUS" if leksikal["status"] == "ditemukan"
            and leksikal["lemma"] == lema and leksikal["pos"] == pos else "GAGAL"
        )
        status_morfologi = (
            "LULUS" if morfologi["status"] == "ditemukan"
            and morfologi["lemma"] == lema and morfologi["pos"] == pos
            and morfologi["jenis"] == "kata_dasar" else "GAGAL"
        )
        hasil.append({
            "nomor": nomor,
            "lema": lema,
            "pos": pos,
            "leksikal": status_leksikal,
            "morfologi": status_morfologi,
            "parser": status_parser,
            "kalimat_uji": kalimat,
            "detail_parser": parser_result,
        })

    gagal = [
        x["lema"] for x in hasil
        if x["leksikal"] != "LULUS"
        or x["morfologi"] != "LULUS"
        or x["parser"] == "GAGAL"
    ]
    return {
        "status": "LULUS" if not gagal else "GAGAL",
        "jumlah_diperiksa": len(hasil),
        "leksikal_lulus": sum(x["leksikal"] == "LULUS" for x in hasil),
        "morfologi_lulus": sum(x["morfologi"] == "LULUS" for x in hasil),
        "parser_lulus": sum(x["parser"] == "LULUS" for x in hasil),
        "parser_dikenali_pola_belum_didukung": sum(
            x["parser"] == "DIKENALI_POLA_BELUM_DIDUKUNG" for x in hasil
        ),
        "gagal": gagal,
        "hasil": hasil,
        "catatan": (
            "Lema yang sudah terintegrasi diuji langsung; kandidat yang belum ada digabungkan ke salinan kamus di memori. "
            "data/kamus.json tidak ditulis. Uji morfologi pada batch ini memastikan "
            "pengenalan lema persis; bentuk turunan hanya diuji jika memiliki kasus "
            "uji linguistik eksplisit. Parser tidak mengklaim mendukung konjungsi "
            "melainkan/sekalipun; keduanya harus dikenali, bukan dianggap unknown."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Uji batch kandidat pada alat linguistik.")
    parser.add_argument("--calon", type=Path, default=DEFAULT_CALON)
    parser.add_argument("--kamus", type=Path, default=DEFAULT_KAMUS)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with args.calon.open(encoding="utf-8") as file:
        calon = json.load(file)
    kamus_records = muat_record_kamus(args.kamus)
    kamus = proyeksi_lemma_pos(kamus_records)
    laporan = evaluasi_integrasi(calon, kamus)
    teks = json.dumps(laporan, ensure_ascii=False, indent=2)
    print(teks)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(teks + "\n", encoding="utf-8")
    return 1 if laporan["status"] != "LULUS" else 0


if __name__ == "__main__":
    raise SystemExit(main())
