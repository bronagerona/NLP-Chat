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

POS_VALID = {"nomina","verba","adjektiva","adverbia","pronomina","penunjuk","konjungsi","preposisi","numeralia","interjeksi","partikel","tanya"}
ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CALON = ROOT / "kamus" / "kandidat_lema.json"
DEFAULT_KAMUS = ROOT / "data" / "kamus.json"
LEMA_VALID = re.compile(r"^[a-z]+$")


def _muat_json(path: Path) -> tuple[Any | None, str | None]:
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file), None
    except (OSError, json.JSONDecodeError) as error:
        return None, str(error)



def kandidat_dasar_dari_pola(lema: str) -> list[tuple[str, str]]:
    """Buat kandidat dasar dari pola imbuhan produktif; tidak menetapkan vonis."""
    hasil = []
    prefiks = (
        ("menge", ""), ("meny", "s"), ("meng", "k"), ("mem", "p"),
        ("men", "t"), ("penge", ""), ("peny", "s"), ("peng", "k"),
        ("pem", "p"), ("pen", "t"), ("ber", ""), ("ter", ""),
        ("per", ""), ("di", ""), ("ke", ""), ("se", ""),
        ("me", ""), ("pe", ""),
    )
    for awalan, pemulihan in prefiks:
        if lema.startswith(awalan) and len(lema) > len(awalan) + 1:
            sisa = lema[len(awalan):]
            hasil.append((sisa, f"prefiks {awalan}-"))
            if pemulihan:
                hasil.append((pemulihan + sisa, f"prefiks {awalan}- dengan dugaan peluluhan"))
    for akhiran in ("kan", "i", "an"):
        if lema.endswith(akhiran) and len(lema) > len(akhiran) + 1:
            hasil.append((lema[:-len(akhiran)], f"sufiks -{akhiran}"))
    for awalan, akhiran in (("ke", "an"), ("pe", "an"), ("per", "an"), ("ber", "an")):
        if lema.startswith(awalan) and lema.endswith(akhiran) and len(lema) > len(awalan) + len(akhiran) + 1:
            hasil.append((lema[len(awalan):-len(akhiran)], f"konfiks {awalan}-...-{akhiran}"))
    return hasil


_DUGAAN_TURUNAN_TERKONFIRMASI = {
    "melainkan": {
        "dasar": "lain",
        "pola": "konfiks me-...-kan",
        "alasan": "Kajian morfologi bahasa Indonesia menguraikan melainkan dari dasar lain dengan konfiks me-/-kan.",
    }
}


_LEKSIKALISASI_DIKECUALIKAN_DARI_HEURISTIK = {
    "sekalipun": {
        "alasan": "Dalam fungsi konjungsi konsesif, sekalipun merupakan bentuk padu dari sekali + pun; EYD V menetapkan bentuk konjungsi ini ditulis serangkai. Ini gabungan leksikal/partikel, bukan bukti kata dasar tunggal; perlu keputusan proyek apakah bentuk leksikal padu boleh menjadi satu lema.",
    }
}


def deteksi_bentuk_turunan_dicurigai(lema: str, kamus: dict[str, str]) -> list[dict[str, str]]:
    """Saring pola turunan yang diketahui dan kandidat dasar yang cocok ke kamus."""
    if lema in _DUGAAN_TURUNAN_TERKONFIRMASI:
        data = _DUGAAN_TURUNAN_TERKONFIRMASI[lema]
        return [{
            "pola": data["pola"],
            "dugaan_dasar": data["dasar"],
            "dasar_ada_di_kamus": "ya" if data["dasar"] in kamus else "tidak",
            "tingkat_bukti": "terkonfirmasi_dari_rujukan_linguistik",
            "alasan": data["alasan"],
            "rekomendasi": "keluarkan_dari_daftar_calon_kamus",
        }]
    if lema in _LEKSIKALISASI_DIKECUALIKAN_DARI_HEURISTIK:
        return [{
            "pola": "bentuk_leksikal_serangkai",
            "dugaan_dasar": None,
            "dasar_ada_di_kamus": "tidak_berlaku",
            "tingkat_bukti": "pengecualian_leksikal",
            "alasan": _LEKSIKALISASI_DIKECUALIKAN_DARI_HEURISTIK[lema]["alasan"],
            "rekomendasi": "tetap_perlu_tinjauan_POS_dan_kebutuhan",
        }]
    cocok = []
    for dasar, pola in kandidat_dasar_dari_pola(lema):
        if dasar in kamus:
            cocok.append({
                "pola": pola,
                "dugaan_dasar": dasar,
                "dasar_ada_di_kamus": "ya",
                "tingkat_bukti": "indikasi_otomatis_perlu_verifikasi",
                "alasan": f"Bentuk {lema!r} dapat dianalisis secara permukaan sebagai {pola} dari lema kamus {dasar!r}; perlu verifikasi agar tidak salah menandai kata mandiri.",
                "rekomendasi": "tinjau_manual_sebelum_admisi",
            })
    # Deduplicasi pasangan pola-dasar agar laporan stabil.
    unik = {}
    for item in cocok:
        unik[(item["pola"], item["dugaan_dasar"])] = item
    return list(unik.values())


def tinjau_status_lema(lema: str, kamus: dict[str, str]) -> dict[str, Any]:
    """Klasifikasikan sinyal screening; hasil negatif bukan bukti final lema dasar."""
    peringatan = deteksi_bentuk_turunan_dicurigai(lema, kamus)
    if lema in _DUGAAN_TURUNAN_TERKONFIRMASI:
        status = "INDIKASI_TURUNAN_TERKONFIRMASI"
    elif lema in _LEKSIKALISASI_DIKECUALIKAN_DARI_HEURISTIK:
        status = "LEKSIKALISASI_SERANGKAI_PERLU_TINJAUAN"
    elif peringatan:
        status = "INDIKASI_IMBUHAN_PERLU_VERIFIKASI"
    else:
        status = "TIDAK_ADA_INDIKASI_OTOMATIS"
    return {
        "status_screening": status,
        "peringatan": peringatan,
        "catatan": "Tidak ada indikasi otomatis bukan bukti final bahwa lema merupakan kata dasar; tetap perlu tinjauan ejaan, makna, POS, dan pemakaian.",
    }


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
    if data_calon.get("status") != "calon":
        masalah_umum.append("Field status harus bernilai calon.")

    hasil, seen = [], set()
    for nomor, item in enumerate(daftar, start=1):
        alasan = []
        lema = item.get("lema") if isinstance(item, dict) else None
        pos = item.get("pos") if isinstance(item, dict) else None
        if not isinstance(item, dict):
            alasan.append("Item harus berupa object.")
        if not isinstance(lema, str) or not LEMA_VALID.fullmatch(lema):
            alasan.append("Lema harus satu token huruf kecil a-z.")
        else:
            if lema in kamus:
                alasan.append("Lema sudah ada di kamus utama.")
            if lema in seen:
                alasan.append("Lema duplikat di dalam daftar calon.")
            seen.add(lema)
        if not isinstance(pos, str) or pos not in POS_VALID:
            alasan.append("POS harus tepat satu string dari 12 kategori proyek.")

        tinjauan_lema = (
            tinjau_status_lema(lema, kamus)
            if isinstance(lema, str) and LEMA_VALID.fullmatch(lema)
            else {"status_screening": "TIDAK_DAPAT_DIPERIKSA", "peringatan": [], "catatan": "Format lema tidak valid."}
        )
        peringatan_turunan = tinjauan_lema["peringatan"]
        status = "DITOLAK" if alasan else "PERLU_TINJAUAN"
        if not alasan:
            alasan.append("Lolos pemeriksaan format dan konflik otomatis; status lema dasar, makna, POS kanonis, frekuensi, kebutuhan uji, dan dampak modul perlu penilaian linguistik.")
        for peringatan in peringatan_turunan:
            alasan.append("PERINGATAN: " + peringatan["alasan"])
        hasil.append({"nomor":nomor,"lema":lema,"pos":pos,"status":status,"alasan":alasan,"tinjauan_lema_dasar":tinjauan_lema})

    if masalah_umum:
        for item in hasil:
            if item["status"] == "PERLU_TINJAUAN":
                item["alasan"].extend(masalah_umum)

    ditolak = sum(x["status"] == "DITOLAK" for x in hasil)
    perlu = sum(x["status"] == "PERLU_TINJAUAN" for x in hasil)
    distribusi = dict(sorted(Counter(x["pos"] for x in hasil if x["pos"] in POS_VALID).items()))
    status_total = "DITOLAK" if ditolak or masalah_umum else ("PERLU_TINJAUAN" if perlu else "KOSONG")
    return {
        "status":status_total,
        "jumlah_diperiksa":len(hasil),
        "jumlah_ditolak":ditolak,
        "jumlah_perlu_tinjauan":perlu,
        "distribusi_pos":distribusi,
        "ringkasan":masalah_umum or ["Tidak ada konflik struktural/duplikasi yang ditemukan."],
        "hasil":hasil,
        "jumlah_dengan_catatan_screening_lema":sum(bool(x.get("tinjauan_lema_dasar", {}).get("peringatan")) for x in hasil),
        "jumlah_indikasi_turunan_terkonfirmasi":sum(x.get("tinjauan_lema_dasar", {}).get("status_screening") == "INDIKASI_TURUNAN_TERKONFIRMASI" for x in hasil),
        "jumlah_leksikalisasi_serangkai_perlu_tinjauan":sum(x.get("tinjauan_lema_dasar", {}).get("status_screening") == "LEKSIKALISASI_SERANGKAI_PERLU_TINJAUAN" for x in hasil),
        "ringkasan_screening_lema":dict(sorted(Counter(x.get("tinjauan_lema_dasar", {}).get("status_screening", "TIDAK_DAPAT_DIPERIKSA") for x in hasil).items())),
        "catatan":"Laporan batch tidak menetapkan kelayakan linguistik final dan tidak menulis ke data/kamus.json. Peringatan pola imbuhan adalah sinyal tinjauan, bukan vonis otomatis."
    }


def buat_laporan_markdown(laporan: dict[str, Any]) -> str:
    baris = [
        "# Laporan Batch Lexicon Admission", "",
        f"- **Status batch:** {laporan.get('status','-')}",
        f"- **Diperiksa:** {laporan.get('jumlah_diperiksa',0)}",
        f"- **Ditolak otomatis:** {laporan.get('jumlah_ditolak',0)}",
        f"- **Perlu tinjauan linguistik:** {laporan.get('jumlah_perlu_tinjauan',0)}",
        f"- **Indikasi bentuk turunan terkonfirmasi:** {laporan.get('jumlah_indikasi_turunan_terkonfirmasi',0)}",
        f"- **Bentuk leksikal serangkai yang perlu keputusan:** {laporan.get('jumlah_leksikalisasi_serangkai_perlu_tinjauan',0)}",
        "", "## Distribusi POS", "",
        "| POS | Jumlah |", "|---|---:|"
    ]
    for pos, jumlah in laporan.get("distribusi_pos", {}).items():
        baris.append(f"| {pos} | {jumlah} |")
    baris += ["", "## Screening status lema dasar", "", "| No. | Lema | POS | Hasil screening | Catatan |", "|---:|---|---|---|---|"]
    for item in laporan.get("hasil", []):
        tinjauan = item.get("tinjauan_lema_dasar", {})
        catatan = tinjauan.get("catatan", "")
        peringatan = tinjauan.get("peringatan", [])
        if peringatan:
            catatan = "; ".join(x.get("alasan", "") for x in peringatan)
        catatan = catatan.replace("|", "\\\\|")
        baris.append(f"| {item.get('nomor')} | {item.get('lema')} | {item.get('pos')} | {tinjauan.get('status_screening', '-')} | {catatan} |")
    baris += ["", "## Hasil pemeriksaan struktural", "", "| No. | Lema | POS | Status | Alasan |", "|---:|---|---|---|---|"]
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
    kamus, error_kamus = _muat_json(args.kamus)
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
