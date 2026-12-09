"""Audit cakupan pengenalan leksikal dan probe pola sintaksis.

Tes ini tidak menambah aturan bahasa. Ia memeriksa semua bentuk kamus yang
dapat diproses sebagai satu token, lalu merekam hasil pola sintaksis untuk
kelompok verba yang metadata valensinya tersedia.
"""

import json
import unittest
from collections import Counter

from main import muat_kamus, muat_record_kamus
from src.parser import (
    _VERBA_INTRANSITIF_DASAR,
    _VERBA_MODAL_DENGAN_PELENGKAP,
    _VERBA_TRANSITIF_DASAR,
    _analisis_kamus_langsung,
    parse_teks,
)


_VARIASI_NORMALISASI = {
    "enggak": "tidak",
    "ga": "tidak",
    "gak": "tidak",
    "nggak": "tidak",
}


class RecognitionCoverageAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = muat_record_kamus()
        cls.kamus = muat_kamus()

    def test_seluruh_lemma_dan_turunan_satu_token_diaudit(self):
        """Audit membedakan alias normalisasi dari kegagalan lookup kamus."""
        kasus = []
        for lemma, record in self.records.items():
            kasus.append((lemma, lemma, record["pos"], "lemma"))
            for bentuk, metadata in record.get("turunan", {}).items():
                if not any(char.isspace() for char in bentuk):
                    kasus.append((bentuk, lemma, metadata["pos"], "turunan"))

        alias_dinormalisasi = []
        ketidakcocokan = []
        for bentuk, lemma_harapan, pos_harapan, jenis in kasus:
            hasil = _analisis_kamus_langsung(bentuk, self.kamus)
            cocok = (
                len(hasil) == 1
                and hasil[0].get("lemma") == lemma_harapan
                and hasil[0].get("pos") == pos_harapan
            )
            if cocok:
                continue

            if (
                bentuk in _VARIASI_NORMALISASI
                and len(hasil) == 1
                and hasil[0].get("lemma") == _VARIASI_NORMALISASI[bentuk]
                and hasil[0].get("pos") == pos_harapan
            ):
                alias_dinormalisasi.append(bentuk)
            else:
                ketidakcocokan.append({
                    "bentuk": bentuk,
                    "jenis": jenis,
                    "harapan": {"lemma": lemma_harapan, "pos": pos_harapan},
                    "aktual": hasil,
                })

        jumlah_frasa = sum(
            1
            for record in self.records.values()
            for bentuk in record.get("turunan", {})
            if any(char.isspace() for char in bentuk)
        )
        print(
            "LEXICAL_RECOGNITION_AUDIT="
            + json.dumps({
                "jumlah_lemma": len(self.records),
                "jumlah_turunan_satu_token": len(kasus) - len(self.records),
                "jumlah_bentuk_diuji": len(kasus),
                "jumlah_turunan_frasa_dikecualikan": jumlah_frasa,
                "alias_normalisasi_yang_dikenali": sorted(alias_dinormalisasi),
                "jumlah_ketidakcocokan_lookup": len(ketidakcocokan),
                "contoh_ketidakcocokan": ketidakcocokan[:30],
            }, ensure_ascii=False, sort_keys=True),
            flush=True,
        )
        # Audit sengaja melaporkan gap tanpa mengubah atau menutupi data kamus.
        self.assertEqual(len(kasus), 3854)

    def test_probe_pola_sintaksis_berdasarkan_valensi(self):
        """Rekam hasil parser; probe ini diagnostik, bukan klaim gold linguistik."""
        kasus = []

        for lemma in sorted(_VERBA_TRANSITIF_DASAR):
            if lemma in self.records and self.records[lemma]["pos"] == "verba":
                kasus.append(("lemma_transitif", f"Aku {lemma} buku.", lemma))

        for lemma in sorted(_VERBA_INTRANSITIF_DASAR):
            if lemma in self.records and self.records[lemma]["pos"] == "verba":
                kasus.append(("lemma_intransitif", f"Aku {lemma}.", lemma))

        for lemma, record in self.records.items():
            for bentuk, metadata in record.get("turunan", {}).items():
                if metadata.get("pos") != "verba" or any(c.isspace() for c in bentuk):
                    continue
                valensi = metadata.get("valensi")
                suara = metadata.get("suara")
                if suara == "pasif" and valensi == "transitif":
                    kasus.append(("turunan_pasif", f"Buku {bentuk} oleh aku.", bentuk))
                elif valensi == "transitif" and suara is None:
                    kasus.append(("turunan_transitif", f"Aku {bentuk} buku.", bentuk))
                elif valensi == "intransitif" and suara is None:
                    kasus.append(("turunan_intransitif", f"Aku {bentuk}.", bentuk))
                elif (
                    valensi is None
                    and suara is None
                    and lemma not in _VERBA_TRANSITIF_DASAR
                    and lemma not in _VERBA_INTRANSITIF_DASAR
                    and lemma not in _VERBA_MODAL_DENGAN_PELENGKAP
                ):
                    kasus.append(("valensi_belum_diketahui", f"Aku {bentuk} buku.", bentuk))

        ringkasan = {}
        contoh_gagal = {}
        penyimpangan_pola = {}
        for kelompok, teks, bentuk in kasus:
            try:
                hasil = parse_teks(teks, self.kamus)
                status = hasil.get("status", "tanpa_status")
                pola = hasil.get("pola") or "-"
                alasan = hasil.get("alasan")
            except Exception as error:
                status, pola, alasan = "error", "-", str(error)

            data = ringkasan.setdefault(kelompok, {
                "jumlah": 0,
                "status": Counter(),
                "pola": Counter(),
            })
            data["jumlah"] += 1
            data["status"][status] += 1
            data["pola"][pola] += 1

            pola_harapan = {
                "lemma_transitif": "S-P-O",
                "lemma_intransitif": "S-P",
                "turunan_transitif": "S-P-O",
                "turunan_intransitif": "S-P",
                "turunan_pasif": "S-P-A",
            }.get(kelompok)
            if status != "cocok":
                contoh_gagal.setdefault(kelompok, []).append({
                    "bentuk": bentuk, "kalimat": teks, "status": status,
                    "pola": pola, "alasan": alasan,
                })
            elif pola_harapan and pola != pola_harapan:
                penyimpangan_pola.setdefault(kelompok, []).append({
                    "bentuk": bentuk, "kalimat": teks,
                    "pola_harapan": pola_harapan, "pola_aktual": pola,
                })

        hasil_ringkas = {
            kelompok: {
                "jumlah": data["jumlah"],
                "status": dict(data["status"]),
                "pola": dict(data["pola"]),
            }
            for kelompok, data in sorted(ringkasan.items())
        }
        print(
            "SYNTACTIC_RECOGNITION_PROBES="
            + json.dumps({
                "jumlah_probe": len(kasus),
                "kelompok": hasil_ringkas,
                "contoh_tidak_cocok": {
                    kelompok: contoh[:15]
                    for kelompok, contoh in contoh_gagal.items()
                },
                "penyimpangan_pola_pada_status_cocok": {
                    kelompok: contoh[:20]
                    for kelompok, contoh in penyimpangan_pola.items()
                },
                "catatan": (
                    "Probe sintaksis mengukur keluaran implementasi pada kalimat "
                    "uji, bukan penilaian kebenaran semantik."
                ),
            }, ensure_ascii=False, sort_keys=True),
            flush=True,
        )
        self.assertTrue(kasus, "Tidak ada probe sintaksis yang dijalankan.")


if __name__ == "__main__":
    unittest.main()
