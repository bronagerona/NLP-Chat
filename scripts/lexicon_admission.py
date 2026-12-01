#!/usr/bin/env python3
"""Batch Lexicon Admission: evaluasi satu daftar calon secara sekaligus."""
from __future__ import annotations
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.dictionary_loader_v2 import POS_VALID, muat_record_kamus, proyeksi_lemma_pos

DEFAULT_CALON = ROOT / "kamus" / "kandidat_lema.json"
DEFAULT_KAMUS = ROOT / "data" / "kamus.json"
LEMA_VALID = re.compile(r"^[a-z]+$")


def _muat_json(path: Path) -> tuple[Any | None, str | None]:
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file), None
    except (OSError, json.JSONDecodeError) as error:
        return None, str(error)



def evaluasi_calon(data_calon: Any, kamus: Any) -> dict[str, Any]:
    """Periksa seluruh batch. Status linguistik yang lolos tetap perlu tinjauan manusia."""
    if not isinstance(kamus, dict):
        return {"status":"DITOLAK","ringkasan":["Struktur kamus utama harus berupa object JSON."],"hasil":[]}
    if not isinstance(data_calon, dict):
        return {"status":"DITOLAK","ringkasan":["Struktur file calon harus berupa object JSON."],"hasil":[]}
    daftar = data_calon.get("calon_lema")
    if not isinstance(daftar, list):
        return {"status":"DITOLAK","ringkasan":["Field calon_lema harus berupa array."],"hasil":[]}

    masalah_umum = []
    if data_calon.get("jumlah") != len(daftar):
        masalah_umum.append("Nilai jumlah tidak sama dengan banyaknya item calon_lema.")
    if data_calon.get("status") not in {"calon", "diterima_terintegrasi"}:
        masalah_umum.append("Field status harus bernilai calon atau diterima_terintegrasi.")

    hasil, seen = [], set()
    for nomor, item in enumerate(daftar, start=1):
        alasan = []
        lema = item.get("lema") if isinstance(item, dict) else None
        pos = item.get("pos") if isinstance(item, dict) else None
        makna = item.get("makna") if isinstance(item, dict) else None
        if not isinstance(item, dict):
            alasan.append("Item harus berupa object.")
        sudah_terintegrasi = False
        if not isinstance(lema, str) or not LEMA_VALID.fullmatch(lema):
            alasan.append("Lema harus satu token huruf kecil a-z.")
        else:
            if lema in kamus:
                existing = kamus[lema]
                existing_pos = existing.get("pos") if isinstance(existing, dict) else existing
                existing_makna = existing.get("makna") if isinstance(existing, dict) else None
                if existing_pos == pos:
                    if makna is not None and existing_makna is not None and makna != existing_makna:
                        alasan.append("Makna calon berbeda dari makna yang sudah tersimpan untuk lemma ini.")
                    elif makna is not None and existing_makna is None:
                        alasan.append("Lemma sudah ada; pengisian maknanya bukan admisi lemma baru.")
                    else:
                        sudah_terintegrasi = True
                else:
                    alasan.append("Lema sudah ada di kamus utama dengan POS berbeda.")
            if lema in seen:
                alasan.append("Lema duplikat di dalam daftar calon.")
            seen.add(lema)
        if not isinstance(pos, str) or pos not in POS_VALID:
            alasan.append("POS harus tepat satu string dari 12 kategori proyek.")
        if not sudah_terintegrasi and (not isinstance(makna, str) or not makna.strip()):
            alasan.append("Makna utama wajib berupa string nonkosong untuk lemma baru.")

        status = "DITOLAK" if alasan else ("SUDAH_TERINTEGRASI" if sudah_terintegrasi else "PERLU_TINJAUAN")
        if not alasan:
            alasan.append("Sudah ada di kamus utama dengan POS yang sama." if sudah_terintegrasi else "Lolos pemeriksaan format dan konflik otomatis; menunggu tinjauan linguistik batch.")
        hasil.append({"nomor":nomor,"lema":lema,"pos":pos,"status":status,"alasan":alasan})

    if masalah_umum:
        for item in hasil:
            if item["status"] == "PERLU_TINJAUAN":
                item["alasan"].extend(masalah_umum)

    ditolak = sum(x["status"] == "DITOLAK" for x in hasil)
    perlu = sum(x["status"] == "PERLU_TINJAUAN" for x in hasil)
    terintegrasi = sum(x["status"] == "SUDAH_TERINTEGRASI" for x in hasil)
    distribusi = dict(sorted(Counter(x["pos"] for x in hasil if x["pos"] in POS_VALID).items()))
    status_total = "DITOLAK" if ditolak or masalah_umum else ("TERINTEGRASI" if terintegrasi == len(hasil) and hasil else ("PERLU_TINJAUAN" if perlu else "KOSONG"))
    return {
        "status":status_total,
        "jumlah_diperiksa":len(hasil),
        "jumlah_ditolak":ditolak,
        "jumlah_perlu_tinjauan":perlu,
        "jumlah_sudah_terintegrasi":terintegrasi,
        "distribusi_pos":distribusi,
        "ringkasan":masalah_umum or ["Tidak ada konflik struktural/duplikasi yang ditemukan."],
        "hasil":hasil,
        "catatan":"Laporan batch tidak menetapkan kelayakan linguistik final dan tidak menulis ke data/kamus.json. Peringatan pola imbuhan adalah sinyal tinjauan, bukan vonis otomatis."
    }


def buat_laporan_markdown(laporan: dict[str, Any]) -> str:
    baris = [
        "# Laporan Batch Lexicon Admission", "",
        f"- **Status batch:** {laporan.get('status','-')}",
        f"- **Diperiksa:** {laporan.get('jumlah_diperiksa',0)}",
        f"- **Ditolak otomatis:** {laporan.get('jumlah_ditolak',0)}",
        f"- **Perlu tinjauan manusia:** {laporan.get('jumlah_perlu_tinjauan',0)}",
        f"- **Sudah terintegrasi:** {laporan.get('jumlah_sudah_terintegrasi',0)}",
        "", "## Distribusi POS", "",
        "| POS | Jumlah |", "|---|---:|"
    ]
    for pos, jumlah in laporan.get("distribusi_pos", {}).items():
        baris.append(f"| {pos} | {jumlah} |")
    baris += ["", "## Daftar calon", "", "| No. | Lema | POS | Status | Alasan |", "|---:|---|---|---|---|"]
    for item in laporan.get("hasil", []):
        alasan = "; ".join(item.get("alasan", [])).replace("|", "\\|")
        baris.append(f"| {item.get('nomor')} | {item.get('lema')} | {item.get('pos')} | {item.get('status')} | {alasan} |")
    baris += ["", "## Batas keputusan", "", laporan.get("catatan", ""),
              "Persetujuan manusia wajib dilakukan sebelum calon dipindahkan ke kamus utama.", ""]
    return "\n".join(baris)


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluasi satu batch calon lema tanpa mengubah kamus utama.")
    parser.add_argument("--calon", type=Path, default=DEFAULT_CALON)
    parser.add_argument("--kamus", type=Path, default=DEFAULT_KAMUS)
    parser.add_argument("--output", type=Path, help="Simpan laporan JSON.")
    parser.add_argument("--markdown-output", type=Path, help="Simpan laporan Markdown.")
    args = parser.parse_args()
    calon, error_calon = _muat_json(args.calon)
    try:
        kamus = muat_record_kamus(args.kamus)
        error_kamus = None
    except (OSError, ValueError) as error:
        kamus, error_kamus = None, str(error)
    if error_calon or error_kamus:
        laporan = {"status":"DITOLAK","kesalahan":{"calon":error_calon,"kamus":error_kamus}}
        print(json.dumps(laporan,ensure_ascii=False,indent=2))
        return 1
    laporan = evaluasi_calon(calon,kamus)
    teks = json.dumps(laporan,ensure_ascii=False,indent=2)
    print(teks)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(teks+"\n",encoding="utf-8")
    if args.markdown_output:
        args.markdown_output.parent.mkdir(parents=True,exist_ok=True)
        args.markdown_output.write_text(buat_laporan_markdown(laporan),encoding="utf-8")
    return 1 if laporan["status"] == "DITOLAK" else 0


if __name__ == "__main__":
    sys.exit(main())
