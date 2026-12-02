import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_kamus import POS_VALID, muat_dan_validasi, validasi_data


class ValidasiKamusTests(unittest.TestCase):
    def kamus_lengkap(self):
        return {f"kata{i}": pos for i, pos in enumerate(sorted(POS_VALID))}

    def test_data_valid_dengan_batas_minimum_disetel(self):
        data = self.kamus_lengkap()
        self.assertEqual(validasi_data(data, minimal_kata=12, jumlah_kata=12), [])

    def test_mendeteksi_kategori_pos_yang_belum_ada(self):
        data = {"rumah": "nomina"}
        masalah = validasi_data(data, minimal_kata=1)
        self.assertTrue(any("belum terwakili" in pesan for pesan in masalah))

    def test_mendeteksi_jumlah_kata_kurang(self):
        masalah = validasi_data(self.kamus_lengkap(), minimal_kata=500)
        self.assertTrue(any("Jumlah kata kurang" in pesan for pesan in masalah))

    def test_mendeteksi_jumlah_kata_lebih_dari_target_tepat(self):
        data = self.kamus_lengkap()
        data["tambahan"] = "nomina"
        masalah = validasi_data(data, minimal_kata=12, jumlah_kata=12)
        self.assertTrue(any("harus tepat 12" in pesan for pesan in masalah))

    def test_membaca_format_kamus_kanonis_dengan_tiga_field(self):
        data = {"entries": [
            {"lemma": f"kata{i}", "pos": pos, "makna": None}
            for i, pos in enumerate(sorted(POS_VALID))
        ]}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "kamus.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            hasil, masalah = muat_dan_validasi(path, minimal_kata=12, jumlah_kata=12)
        self.assertEqual(len(hasil), 12)
        self.assertEqual(masalah, [])

    def test_membaca_file_json_valid(self):
        data = {"entries": [
            {"lemma": f"kata{i}", "pos": pos, "makna": None}
            for i, pos in enumerate(sorted(POS_VALID))
        ]}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "kamus.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            hasil, masalah = muat_dan_validasi(path, minimal_kata=12, jumlah_kata=12)
        self.assertEqual(len(hasil), 12)
        self.assertEqual(masalah, [])

    def test_struktur_dan_key_json_duplikat_ditangani_loader(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "kamus.json"
            path.write_text(
                '{"entries":[{"lemma":"aku","pos":"pronomina","makna":null},'
                '{"lemma":"aku","pos":"nomina","makna":null}]}',
                encoding="utf-8",
            )
            hasil, masalah = muat_dan_validasi(path, minimal_kata=1)
        self.assertEqual(hasil, {})
        self.assertTrue(any("duplikat" in pesan.lower() for pesan in masalah))


if __name__ == "__main__":
    unittest.main()
