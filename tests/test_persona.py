import unittest

from src.persona import (
    PERSONA_JONI,
    aktivitas_memerlukan_tubuh,
    fakta_batasan_fisik_joni,
)


class PersonaJoniTests(unittest.TestCase):
    def test_persona_menyatakan_identitas_kemampuan_dan_batasan_umum(self):
        self.assertEqual(PERSONA_JONI["nama"], "Joni")
        self.assertEqual(PERSONA_JONI["peran"], "Jagoan Parser")
        self.assertEqual(PERSONA_JONI["wujud"], "perangkat_lunak")
        self.assertFalse(PERSONA_JONI["memiliki_tubuh_fisik"])
        self.assertIn(
            "tidak_melakukan_aktivitas_yang_memerlukan_tubuh_fisik",
            PERSONA_JONI["batasan"],
        )

    def test_definisi_lemma_mengidentifikasi_aktivitas_berbasis_tubuh(self):
        for makna in (
            "Memasukkan makanan ke dalam tubuh melalui mulut.",
            "Beristirahat dengan mata terpejam.",
            "Menempatkan tubuh dengan bertumpu pada bagian pantat.",
        ):
            with self.subTest(makna=makna):
                self.assertTrue(aktivitas_memerlukan_tubuh({"makna": [makna]}))

    def test_definisi_yang_tidak_menyebut_ketergantungan_tubuh_tidak_ditebak(self):
        self.assertFalse(
            aktivitas_memerlukan_tubuh({
                "makna": ["Mengolah dan memahami informasi."],
            })
        )

    def test_fakta_batasan_dibangun_dari_predikat_bukan_kalimat_template(self):
        fakta = fakta_batasan_fisik_joni({
            "lemma": ["tidur"],
            "makna": ["Beristirahat dengan mata terpejam."],
        })
        self.assertEqual(fakta["fact_id"], "persona-joni-tidak-tidur")
        self.assertEqual(
            fakta["proposition"]["predicate"]["lemma"], ["tidur"]
        )
        self.assertEqual(
            fakta["proposition"]["predicate"]["negasi"], ["tidak"]
        )

    def test_batas_kemampuan_modal_menghasilkan_fakta_tidak_bisa(self):
        fakta = fakta_batasan_fisik_joni(
            {"lemma": ["lihat"], "kata": ["melihat"], "makna": ["Melihat dengan mata."]},
            modal={"lemma": ["bisa"], "kata": ["bisa"]},
        )
        self.assertEqual(fakta["fact_id"], "persona-joni-tidak-bisa-lihat")
        self.assertEqual(fakta["proposition"]["predicate"]["lemma"], ["bisa"])
        self.assertEqual(fakta["proposition"]["predicate"]["negasi"], ["tidak"])
        self.assertEqual(fakta["proposition"]["complement"]["lemma"], ["lihat"])
    def test_preferensi_makanan_diarahkan_ke_batas_sensorik_joni(self):
        from src.persona import fakta_batasan_selera_makanan_joni
        from main import muat_record_kamus

        lexicon = muat_record_kamus()
        fakta = fakta_batasan_selera_makanan_joni(
            {"lemma": ["suka"]},
            {
                "lemma": ["nasi"], "kata": ["nasi"],
                "jenis": "entitas_nominal",
            },
            lexicon,
        )
        self.assertEqual(
            fakta["proposition"]["predicate"]["negasi"], ["tidak"]
        )
        self.assertEqual(
            fakta["proposition"]["complement"]["lemma"], ["cicip"]
        )
        self.assertEqual(fakta["supports"], ["preferensi_sensorik_makanan"])

    def test_preferensi_non_makanan_tidak_diberi_fakta_sensorik(self):
        from src.persona import fakta_batasan_selera_makanan_joni

        fakta = fakta_batasan_selera_makanan_joni(
            {"lemma": ["suka"]},
            {"lemma": ["matematika"], "kata": ["matematika"]},
            {"matematika": {"makna": "Ilmu tentang bilangan."}, "cicip": {"makna": "Mencicipi."}},
        )
        self.assertIsNone(fakta)

    def test_predikat_tanpa_bukti_semantik_tidak_diberi_fakta_negatif(self):
        self.assertIsNone(
            fakta_batasan_fisik_joni({
                "lemma": ["berpikir"],
                "makna": ["Mengolah dan memahami informasi."],
            })
        )


if __name__ == "__main__":
    unittest.main()
