import unittest

from src.parser import _analisis_kamus_langsung
from src.tokenizer import tokenisasi
from src.dictionary_loader_v2 import (
    KesalahanKamusKanonis,
    ambil_record_lemma,
    proyeksi_lemma_pos,
    validasi_data_kamus,
    validasi_data_kamus_kompatibel,
)


class DictionaryLoaderV2Tests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "entries": [
                {
                    "lemma": "makan",
                    "pos": "verba",
                    "makna": "Memasukkan makanan ke dalam mulut lalu menelannya.",
                },
                {"lemma": "saya", "pos": "pronomina", "makna": None},
            ]
        }

    def test_compatibilitas_membaca_format_lama_tanpa_mencampur_field(self):
        records = validasi_data_kamus_kompatibel({"makan": "verba", "saya": "pronomina"})
        self.assertEqual(records["makan"], {"lemma": "makan", "pos": "verba", "makna": None})
        self.assertEqual(proyeksi_lemma_pos(records), {"makan": "verba", "saya": "pronomina"})

    def test_compatibilitas_menolak_pos_lama_tidak_valid(self):
        with self.assertRaises(KesalahanKamusKanonis):
            validasi_data_kamus_kompatibel({"makan": {"pos": "verba", "makna": "teks"}})

    def test_validasi_menghasilkan_record_kanonis(self):
        records = validasi_data_kamus(self.data)
        self.assertEqual(records["makan"]["pos"], "verba")
        self.assertEqual(records["makan"]["makna"], self.data["entries"][0]["makna"])
        self.assertIsNone(records["saya"]["makna"])

    def test_proyeksi_hanya_memuat_lemma_dan_pos(self):
        records = validasi_data_kamus(self.data)
        self.assertEqual(
            proyeksi_lemma_pos(records),
            {"makan": "verba", "saya": "pronomina"},
        )
        self.assertNotIn("Memasukkan", proyeksi_lemma_pos(records))

    def test_perubahan_makna_tidak_mengubah_proyeksi(self):
        records_awal = validasi_data_kamus(self.data)
        data_ubah = {
            "entries": [
                {**self.data["entries"][0], "makna": "Arti yang berbeda."},
                self.data["entries"][1],
            ]
        }
        records_ubah = validasi_data_kamus(data_ubah)
        self.assertEqual(
            proyeksi_lemma_pos(records_awal),
            proyeksi_lemma_pos(records_ubah),
        )

    def test_perubahan_makna_tidak_mengubah_tokenisasi_pos_atau_jumlah_lemma(self):
        records_awal = validasi_data_kamus(self.data)
        data_ubah = {
            "entries": [
                {**self.data["entries"][0], "makna": "Keterangan baru yang memuat tunggal."},
                self.data["entries"][1],
            ]
        }
        records_ubah = validasi_data_kamus(data_ubah)
        kamus_awal = proyeksi_lemma_pos(records_awal)
        kamus_ubah = proyeksi_lemma_pos(records_ubah)
        teks = "makan tunggal"
        tokens_awal = tokenisasi(teks)
        tokens_ubah = tokenisasi(teks)
        self.assertEqual(tokens_awal, tokens_ubah)
        self.assertEqual(kamus_awal, kamus_ubah)
        self.assertEqual(len(kamus_awal), len(kamus_ubah))
        hasil_awal = _analisis_kamus_langsung(teks, kamus_awal)
        hasil_ubah = _analisis_kamus_langsung(teks, kamus_ubah)
        self.assertEqual(hasil_awal, hasil_ubah)
        self.assertNotIn("tunggal", kamus_ubah)

    def test_validasi_menerima_peta_turunan_dengan_pos_mandiri(self):
        data = {
            "entries": [{
                "lemma": "makan",
                "pos": "verba",
                "makna": "Arti.",
                "turunan": {
                    "memakan": {"pos": "verba", "pola": "me-"},
                    "makanan": {"pos": "nomina", "pola": "-an"},
                },
            }]
        }
        records = validasi_data_kamus(data)
        self.assertEqual(records["makan"]["turunan"]["makanan"]["pos"], "nomina")
        self.assertEqual(proyeksi_lemma_pos(records), {"makan": "verba"})

    def test_validasi_menerima_turunan_berbentuk_frasa_dengan_spasi_normal(self):
        data = {
            "entries": [{
                "lemma": "gotong",
                "pos": "verba",
                "makna": "Arti.",
                "turunan": {
                    "bergotong royong": {"pos": "verba", "pola": "ber-"},
                    "digotong": {"pos": "verba", "pola": "di-"},
                },
            }]
        }
        records = validasi_data_kamus(data)
        self.assertIn("bergotong royong", records["gotong"]["turunan"])
        self.assertEqual(records["gotong"]["turunan"]["digotong"]["pola"], "di-")

    def test_menolak_turunan_dengan_spasi_tidak_normal(self):
        for bentuk in (" bergotong royong", "bergotong royong ", "bergotong  royong", "bergotong\troyong"):
            data = {
                "entries": [{
                    "lemma": "gotong",
                    "pos": "verba",
                    "makna": "Arti.",
                    "turunan": {bentuk: {"pos": "verba", "pola": "ber-"}},
                }]
            }
            with self.subTest(bentuk=bentuk), self.assertRaises(KesalahanKamusKanonis):
                validasi_data_kamus(data)

    def test_menolak_turunan_bertabrakan_dengan_lemma_atau_pos_tidak_valid(self):
        data = {
            "entries": [
                {"lemma": "makan", "pos": "verba", "makna": "Arti.", "turunan": {"minum": {"pos": "verba", "pola": "me-"}}},
                {"lemma": "minum", "pos": "verba", "makna": "Arti.", "turunan": {}},
            ]
        }
        with self.assertRaisesRegex(KesalahanKamusKanonis, "bertabrakan"):
            validasi_data_kamus(data)
        data["entries"][0]["turunan"] = {"memakan": {"pos": "kata_benda", "pola": "me-"}}
        with self.assertRaises(KesalahanKamusKanonis):
            validasi_data_kamus(data)

    def test_record_dapat_diambil_berdasarkan_lemma(self):
        records = validasi_data_kamus(self.data)
        self.assertEqual(ambil_record_lemma(records, "makan")["pos"], "verba")
        self.assertIsNone(ambil_record_lemma(records, "tidak-ada"))

    def test_menolak_struktur_lama_atau_top_level_tambahan(self):
        with self.assertRaises(KesalahanKamusKanonis):
            validasi_data_kamus({"makan": "verba"})
        with self.assertRaises(KesalahanKamusKanonis):
            validasi_data_kamus({"entries": [], "metadata": {}})

    def test_menolak_field_record_tambahan_dan_field_hilang(self):
        for entry in (
            {"lemma": "makan", "pos": "verba", "makna": "Arti.", "contoh": []},
            {"lemma": "makan", "pos": "verba"},
        ):
            with self.subTest(entry=entry), self.assertRaises(KesalahanKamusKanonis):
                validasi_data_kamus({"entries": [entry]})

    def test_menolak_lemma_duplikat(self):
        entry = self.data["entries"][0]
        with self.assertRaisesRegex(KesalahanKamusKanonis, "duplikat"):
            validasi_data_kamus({"entries": [entry, dict(entry)]})

    def test_menolak_pos_di_luar_12_kategori(self):
        entry = {**self.data["entries"][0], "pos": "kata_benda"}
        with self.assertRaises(KesalahanKamusKanonis):
            validasi_data_kamus({"entries": [entry]})

    def test_makna_hanya_string_non_kosong_atau_null(self):
        for makna in ("", "   ", 42, [], {}):
            entry = {**self.data["entries"][0], "makna": makna}
            with self.subTest(makna=makna), self.assertRaises(KesalahanKamusKanonis):
                validasi_data_kamus({"entries": [entry]})

    def test_menolak_lemma_bukan_satu_token_atau_bukan_lowercase(self):
        for lemma in ("dua kata", "Makan", " makan"):
            entry = {**self.data["entries"][0], "lemma": lemma}
            with self.subTest(lemma=lemma), self.assertRaises(KesalahanKamusKanonis):
                validasi_data_kamus({"entries": [entry]})

    def test_validasi_menerima_metadata_sintaksis_turunan(self):
        data = {"entries": [{
            "lemma": "terbang", "pos": "verba", "makna": "Bergerak di udara.",
            "turunan": {
                "menerbangkan": {"pos": "verba", "pola": "me-kan", "valensi": "transitif"},
                "diterbangkan": {"pos": "verba", "pola": "di-kan", "valensi": "transitif", "suara": "pasif"},
                "berjumpa": {"pos": "verba", "pola": "ber-", "valensi": "intransitif"},
            },
        }]}
        records = validasi_data_kamus(data)
        self.assertEqual(records["terbang"]["turunan"]["menerbangkan"]["valensi"], "transitif")
        self.assertEqual(records["terbang"]["turunan"]["diterbangkan"]["suara"], "pasif")

    def test_validasi_menolak_metadata_sintaksis_tidak_valid(self):
        for metadata in (
            {"pos": "verba", "pola": "me-kan", "valensi": "ambitransitif"},
            {"pos": "nomina", "pola": "-an", "suara": "pasif"},
            {"pos": "verba", "pola": "di-", "suara": "aktif"},
        ):
            data = {"entries": [{"lemma": "makan", "pos": "verba", "makna": "Arti.", "turunan": {"bentuk": metadata}}]}
            with self.subTest(metadata=metadata), self.assertRaises(KesalahanKamusKanonis):
                validasi_data_kamus(data)


if __name__ == "__main__":
    unittest.main()
