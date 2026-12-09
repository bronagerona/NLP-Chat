import unittest

from main import muat_kamus, muat_record_kamus
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik

from src.answer_tool import (
    bentuk_jawaban,
    realisasikan_proposisi,
)


def pertanyaan(target="lokasi", predikat=None, pelaku=None):
    return {
        "status": "lengkap",
        "makna": {
            "jenis": "pertanyaan",
            "target_pertanyaan": target,
            "pelaku": pelaku or {"lemma": ["aku"], "kata": ["aku"]},
            "predikat": {"lemma": predikat or ["duduk"]},
            "objek": None,
            "pelengkap": None,
            "keterangan": [],
        },
    }


def fakta(fact_id="f1", lokasi=("rumah",), predicate=("duduk",), subject=("aku",)):
    return {
        "fact_id": fact_id,
        "proposition": {
            "subject": {"lemma": list(subject), "kata": list(subject)},
            "predicate": {"lemma": list(predicate)},
            "object": None,
            "complement": None,
            "adjuncts": [
                {"relation": "lokasi", "value": {
                    "lemma": list(lokasi), "kata": ["di", *lokasi]
                }}
            ],
        },
        "provenance": {"source": "conversation", "turn_id": 1},
        "certainty": "asserted",
    }


class TestAnswerTool(unittest.TestCase):
    def snapshot(self, frame=None, facts=None, text="Di mana aku duduk?"):
        return {
            "turn": {"text": text, "speaker": "user"},
            "semantic_interpretation": frame or pertanyaan(),
            "available_facts": facts if facts is not None else [fakta()],
            "uncertainty": {},
        }

    def test_membentuk_proposisi_dari_fakta_yang_cocok(self):
        hasil = bentuk_jawaban(self.snapshot())
        self.assertEqual(hasil["status"], "jawaban_lengkap")
        self.assertEqual(hasil["proposition"]["relasi"], "lokasi")
        self.assertEqual(hasil["proposition"]["nilai"]["lemma"], ["rumah"])
        self.assertEqual(hasil["evidence"][0]["fact_id"], "f1")
        self.assertEqual(hasil["realization_status"], "belum_dilakukan")

    def test_variasi_redaksi_dengan_frame_setara_menghasilkan_proposisi_setara(self):
        pertama = bentuk_jawaban(self.snapshot(text="Di mana aku duduk?"))
        kedua = bentuk_jawaban(self.snapshot(text="Aku duduk di mana?"))
        self.assertEqual(pertama["proposition"], kedua["proposition"])
        self.assertEqual(pertama["evidence"], kedua["evidence"])

    def test_urutan_adjunct_tidak_mengubah_pencocokan_relasi(self):
        sumber = fakta()
        sumber["proposition"]["adjuncts"].insert(
            0, {"relation": "waktu", "value": {"lemma": ["kemarin"]}}
        )
        hasil = bentuk_jawaban(self.snapshot(facts=[sumber]))
        self.assertEqual(hasil["status"], "jawaban_lengkap")
        self.assertEqual(hasil["proposition"]["nilai"]["lemma"], ["rumah"])

    def test_predikat_berbeda_tidak_dianggap_fakta_pendukung(self):
        hasil = bentuk_jawaban(self.snapshot(facts=[fakta(predicate=("makan",))]))
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertIsNone(hasil["proposition"])

    def test_tanpa_fakta_tidak_mengarang_jawaban(self):
        hasil = bentuk_jawaban(self.snapshot(facts=[]))
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertIsNone(hasil["proposition"])
        self.assertEqual(hasil["unknown_slots"], ["lokasi"])

    def test_fakta_bertentangan_memerlukan_klarifikasi(self):
        hasil = bentuk_jawaban(self.snapshot(facts=[
            fakta("f1", lokasi=("rumah",)),
            fakta("f2", lokasi=("kantor",)),
        ]))
        self.assertEqual(hasil["status"], "perlu_klarifikasi")
        self.assertIsNone(hasil["proposition"])
        self.assertEqual(
            {item["fact_id"] for item in hasil["evidence"]}, {"f1", "f2"}
        )

    def test_predikat_unknown_tidak_ditebak_dari_fakta(self):
        frame = pertanyaan()
        frame["makna"]["predikat"] = None
        hasil = bentuk_jawaban(self.snapshot(frame=frame))
        self.assertEqual(hasil["status"], "belum_dipahami")
        self.assertIsNone(hasil["proposition"])

    def test_fakta_tanpa_provenance_ditolak(self):
        sumber = fakta()
        sumber["provenance"] = None
        hasil = bentuk_jawaban(self.snapshot(facts=[sumber]))
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")



    def test_tanpa_subjek_tidak_memilih_fakta_milik_peserta_secara_acak(self):
        frame = pertanyaan()
        frame["makna"]["pelaku"] = None
        hasil = bentuk_jawaban(self.snapshot(frame=frame))
        self.assertEqual(hasil["status"], "perlu_klarifikasi")
        self.assertIsNone(hasil["proposition"])
        self.assertEqual(hasil["unknown_slots"], ["pelaku"])
        self.assertEqual(hasil["evidence"], [])

    def test_fakta_tanpa_subjek_tidak_mendukung_pertanyaan_peserta_tertentu(self):
        sumber = fakta()
        sumber["proposition"]["subject"] = None
        hasil = bentuk_jawaban(self.snapshot(facts=[sumber]))
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertIsNone(hasil["proposition"])

    def test_target_pertanyaan_yang_tidak_dikenali_tidak_ditebak(self):
        frame = pertanyaan(target="lokasi_atau_tujuan")
        hasil = bentuk_jawaban(self.snapshot(frame=frame))
        self.assertEqual(hasil["status"], "belum_dipahami")
        self.assertIsNone(hasil["proposition"])
        self.assertEqual(hasil["unknown_slots"], ["lokasi_atau_tujuan"])

    def test_input_snapshot_harus_mapping(self):
        with self.assertRaises(TypeError):
            bentuk_jawaban("bukan snapshot")


    def test_pertanyaan_siapa_yang_mengambil_pelaku_dari_fakta(self):
        frame = interpretasi_semantik(
            parse_teks("Siapa yang baca buku?", muat_kamus()),
            muat_record_kamus(),
        )
        self.assertEqual(frame["status"], "lengkap")
        self.assertEqual(frame["makna"]["target_pertanyaan"], "pelaku")
        sumber = {
            "fact_id": "f-ibu-baca-buku",
            "proposition": {
                "subject": {
                    "lemma": ["ibu"], "kata": ["ibu"],
                    "participant_id": "participant-ibu",
                },
                "predicate": {"lemma": ["baca"]},
                "object": {"lemma": ["buku"], "kata": ["buku"]},
                "adjuncts": [],
            },
            "provenance": {"source": "conversation", "turn_id": 1},
            "certainty": "asserted",
        }
        fakta_tidak_cocok = {
            "fact_id": "f-ayah-baca-air",
            "proposition": {
                "subject": {"lemma": ["ayah"], "kata": ["ayah"]},
                "predicate": {"lemma": ["baca"]},
                "object": {"lemma": ["air"], "kata": ["air"]},
                "adjuncts": [],
            },
            "provenance": {"source": "conversation", "turn_id": 2},
            "certainty": "asserted",
        }
        hasil = bentuk_jawaban({
            "turn": {"text": "Siapa yang baca buku?", "speaker": "user"},
            "semantic_interpretation": frame,
            "available_facts": [sumber, fakta_tidak_cocok],
            "uncertainty": {},
        })
        self.assertEqual(hasil["status"], "jawaban_lengkap")
        self.assertEqual(hasil["proposition"]["relasi"], "subjek")
        self.assertEqual(hasil["proposition"]["nilai"]["lemma"], ["ibu"])
        self.assertEqual(hasil["evidence"][0]["fact_id"], "f-ibu-baca-buku")

    def test_pertanyaan_objek_depan_mengambil_objek_dari_fakta_yang_cocok(self):
        frame = interpretasi_semantik(
            parse_teks("Apa yang aku minum?", muat_kamus()),
            muat_record_kamus(),
        )
        self.assertEqual(frame["status"], "lengkap")
        self.assertEqual(frame["makna"]["target_pertanyaan"], "objek")
        sumber = {
            "fact_id": "f-minum-air",
            "proposition": {
                "subject": {"lemma": ["aku"], "kata": ["aku"]},
                "predicate": {"lemma": ["minum"]},
                "object": {"lemma": ["air"], "kata": ["air"]},
                "adjuncts": [],
            },
            "provenance": {"source": "conversation", "turn_id": 1},
            "certainty": "asserted",
        }
        snapshot = {
            "turn": {"text": "Apa yang aku minum?", "speaker": "user"},
            "semantic_interpretation": frame,
            "available_facts": [sumber],
            "uncertainty": {},
        }
        hasil = bentuk_jawaban(snapshot)
        self.assertEqual(hasil["status"], "jawaban_lengkap")
        self.assertEqual(hasil["proposition"]["relasi"], "objek")
        self.assertEqual(hasil["proposition"]["nilai"]["lemma"], ["air"])
        self.assertEqual(hasil["evidence"][0]["fact_id"], "f-minum-air")

    def test_pertanyaan_objek_depan_tanpa_fakta_tidak_mengarang_objek(self):
        frame = interpretasi_semantik(
            parse_teks("Apa yang aku minum?", muat_kamus()),
            muat_record_kamus(),
        )
        snapshot = {
            "turn": {"text": "Apa yang aku minum?", "speaker": "user"},
            "semantic_interpretation": frame,
            "available_facts": [],
            "uncertainty": {},
        }
        hasil = bentuk_jawaban(snapshot)
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertIsNone(hasil["proposition"])
        self.assertEqual(hasil["unknown_slots"], ["objek"])
        self.assertEqual(hasil["evidence"], [])

    def test_pertanyaan_predikat_mengabaikan_fakta_dengan_objek_berbeda(self):
        frame = {
            "status": "lengkap",
            "makna": {
                "jenis": "pertanyaan",
                "target_pertanyaan": "predikat",
                "pelaku": {"lemma": ["ibu"], "kata": ["Ibu"]},
                "predikat": {"lemma": ["baca"], "kata": ["baca"]},
                "objek": {"lemma": ["surat"], "kata": ["surat"]},
                "pelengkap": None,
                "keterangan": [],
            },
        }
        sumber = {
            "fact_id": "f-ibu-baca-buku",
            "proposition": {
                "subject": {"lemma": ["ibu"], "kata": ["Ibu"]},
                "predicate": {"lemma": ["baca"], "kata": ["baca"]},
                "object": {"lemma": ["buku"], "kata": ["buku"]},
                "complement": None,
                "adjuncts": [],
            },
            "provenance": {"source": "conversation", "turn_id": 1},
            "certainty": "asserted",
        }
        hasil = bentuk_jawaban(self.snapshot(frame=frame, facts=[sumber]))
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertIsNone(hasil["proposition"])

    def test_pertanyaan_predikat_mengabaikan_fakta_dengan_pelengkap_berbeda(self):
        frame = {
            "status": "lengkap",
            "makna": {
                "jenis": "pertanyaan",
                "target_pertanyaan": "predikat",
                "pelaku": {"lemma": ["joni"], "kata": ["Joni"]},
                "predikat": {"lemma": ["mau"], "kata": ["mau"]},
                "objek": None,
                "pelengkap": {"lemma": ["minum"], "kata": ["minum"]},
                "keterangan": [],
            },
        }
        sumber = {
            "fact_id": "f-joni-mau-makan",
            "proposition": {
                "subject": {"lemma": ["joni"], "kata": ["Joni"]},
                "predicate": {"lemma": ["mau"], "kata": ["mau"]},
                "object": None,
                "complement": {"lemma": ["makan"], "kata": ["makan"]},
                "adjuncts": [],
            },
            "provenance": {"source": "persona", "entity_id": "joni"},
            "certainty": "state",
        }
        hasil = bentuk_jawaban(self.snapshot(frame=frame, facts=[sumber]))
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertIsNone(hasil["proposition"])

    def test_pertanyaan_predikat_menerima_objek_yang_sesuai(self):
        frame = {
            "status": "lengkap",
            "makna": {
                "jenis": "pertanyaan",
                "target_pertanyaan": "predikat",
                "pelaku": {"lemma": ["ibu"], "kata": ["Ibu"]},
                "predikat": {"lemma": ["baca"], "kata": ["baca"]},
                "objek": {"lemma": ["buku"], "kata": ["buku"]},
                "pelengkap": None,
                "keterangan": [],
            },
        }
        sumber = {
            "fact_id": "f-ibu-baca-buku",
            "proposition": {
                "subject": {"lemma": ["ibu"], "kata": ["Ibu"]},
                "predicate": {"lemma": ["baca"], "kata": ["baca"]},
                "object": {"lemma": ["buku"], "kata": ["buku"]},
                "complement": None,
                "adjuncts": [],
            },
            "provenance": {"source": "conversation", "turn_id": 1},
            "certainty": "asserted",
        }
        hasil = bentuk_jawaban(self.snapshot(frame=frame, facts=[sumber]))
        self.assertEqual(hasil["status"], "jawaban_lengkap")
        self.assertEqual(hasil["proposition"]["nilai"]["lemma"], ["baca", "buku"])
        self.assertEqual(hasil["evidence"][0]["fact_id"], "f-ibu-baca-buku")

    def test_pertanyaan_predikat_mengambil_tindakan_dari_fakta_percakapan(self):
        from src.answer_tool import realisasikan_proposisi

        frame = interpretasi_semantik(
            parse_teks("Ibu sedang apa?", muat_kamus()),
            muat_record_kamus(),
        )
        self.assertEqual(frame["status"], "lengkap")
        self.assertEqual(frame["makna"]["target_pertanyaan"], "predikat")
        sumber = {
            "fact_id": "f-ibu-makan",
            "proposition": {
                "subject": {"lemma": ["ibu"], "kata": ["ibu"]},
                "predicate": {"lemma": ["makan"], "kata": ["makan"]},
                "object": None,
                "adjuncts": [],
            },
            "provenance": {"source": "conversation", "turn_id": 1},
            "certainty": "asserted",
        }
        snapshot = {
            "turn": {"text": "Ibu sedang apa?", "speaker": "user"},
            "semantic_interpretation": frame,
            "available_facts": [sumber],
            "uncertainty": {},
        }
        jawaban = bentuk_jawaban(snapshot)
        self.assertEqual(jawaban["status"], "jawaban_lengkap")
        self.assertEqual(jawaban["proposition"]["relasi"], "predikat")
        self.assertEqual(jawaban["proposition"]["nilai"]["lemma"], ["makan"])
        self.assertEqual(jawaban["evidence"][0]["fact_id"], "f-ibu-makan")
        realisasi = realisasikan_proposisi(jawaban)
        self.assertEqual(realisasi["status"], "dihasilkan")
        self.assertEqual(realisasi["respons"], "Makan.")

    def test_pertanyaan_predikat_tanpa_fakta_tidak_mengarang_tindakan(self):
        frame = interpretasi_semantik(
            parse_teks("Ibu sedang apa?", muat_kamus()),
            muat_record_kamus(),
        )
        snapshot = {
            "turn": {"text": "Ibu sedang apa?", "speaker": "user"},
            "semantic_interpretation": frame,
            "available_facts": [],
            "uncertainty": {},
        }
        hasil = bentuk_jawaban(snapshot)
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertIsNone(hasil["proposition"])
        self.assertEqual(hasil["unknown_slots"], ["predikat"])

    def test_pertanyaan_predikat_dengan_fakta_berbeda_memerlukan_klarifikasi(self):
        frame = interpretasi_semantik(
            parse_teks("Ibu sedang apa?", muat_kamus()),
            muat_record_kamus(),
        )
        fakta_ibu = []
        for fact_id, predicate in (("f-makan", "makan"), ("f-tidur", "tidur")):
            fakta_ibu.append({
                "fact_id": fact_id,
                "proposition": {
                    "subject": {"lemma": ["ibu"], "kata": ["ibu"]},
                    "predicate": {"lemma": [predicate], "kata": [predicate]},
                    "object": None,
                    "adjuncts": [],
                },
                "provenance": {"source": "conversation", "turn_id": 1},
                "certainty": "asserted",
            })
        hasil = bentuk_jawaban({
            "turn": {"text": "Ibu sedang apa?", "speaker": "user"},
            "semantic_interpretation": frame,
            "available_facts": fakta_ibu,
            "uncertainty": {},
        })
        self.assertEqual(hasil["status"], "perlu_klarifikasi")
        self.assertIsNone(hasil["proposition"])
        self.assertEqual(
            {item["fact_id"] for item in hasil["evidence"]},
            {"f-makan", "f-tidur"},
        )


    def test_pertanyaan_pelengkap_mengambil_nilai_dari_fakta(self):
        frame = interpretasi_semantik(
            parse_teks("Aku ingin apa?", muat_kamus()),
            muat_record_kamus(),
        )
        self.assertEqual(frame["status"], "lengkap")
        self.assertEqual(frame["makna"]["target_pertanyaan"], "pelengkap")
        sumber = {
            "fact_id": "f-ingin-makan",
            "proposition": {
                "subject": {"lemma": ["aku"], "kata": ["aku"]},
                "predicate": {"lemma": ["ingin"], "kata": ["ingin"]},
                "object": None,
                "complement": {"lemma": ["makan"], "kata": ["makan"]},
                "adjuncts": [],
            },
            "provenance": {"source": "conversation", "turn_id": 1},
            "certainty": "asserted",
        }
        snapshot = {
            "turn": {"text": "Aku ingin apa?", "speaker": "user"},
            "semantic_interpretation": frame,
            "available_facts": [sumber],
            "uncertainty": {},
        }
        jawaban = bentuk_jawaban(snapshot)
        self.assertEqual(jawaban["status"], "jawaban_lengkap")
        self.assertEqual(jawaban["proposition"]["relasi"], "pelengkap")
        self.assertEqual(jawaban["proposition"]["nilai"]["lemma"], ["makan"])
        self.assertEqual(jawaban["evidence"][0]["fact_id"], "f-ingin-makan")
        realisasi = realisasikan_proposisi(jawaban)
        self.assertEqual(realisasi["status"], "dihasilkan")
        self.assertEqual(realisasi["respons"], "Makan.")


    def test_realisasi_bahasa_menjadi_tanggung_jawab_answer_tool(self):
        from src.answer_tool import bentuk_respons, realisasikan_proposisi
        self.assertTrue(callable(bentuk_respons))
        self.assertTrue(callable(realisasikan_proposisi))

    def test_hasilkan_respons_memilih_jawaban_berdasarkan_tujuan(self):
        from src.answer_tool import hasilkan_respons
        snapshot = self.snapshot()
        hasil = hasilkan_respons(
            snapshot,
            {"intent": "pertanyaan"},
            snapshot["semantic_interpretation"],
            {"status": "konteks_diperbarui", "makna": snapshot["semantic_interpretation"]["makna"]},
        )
        self.assertEqual(hasil["status"], "dihasilkan")
        self.assertEqual(hasil["respons"], "Di rumah.")
        self.assertEqual(hasil["rencana_respons"]["arah"], "jawab_dengan_fakta")

    def test_answer_tool_memprioritaskan_fakta_persona_daripada_mirroring(self):
        from src.answer_tool import _pilih_rencana_respons
        kandidat = [
            {
                "arah": "tanggapi_berdasarkan_makna",
                "tujuan_percakapan": "menanggapi_pernyataan",
                "peran_kandidat": "menanggapi_pernyataan",
            },
            {
                "arah": "berbagi_fakta_persona_terkait",
                "tujuan_percakapan": "menanggapi_pernyataan",
                "peran_kandidat": "berbagi_fakta_persona",
            },
        ]
        terpilih = _pilih_rencana_respons(kandidat)
        self.assertEqual(terpilih["arah"], "berbagi_fakta_persona_terkait")

    def test_answer_tool_memprioritaskan_jawaban_faktual_dari_klarifikasi(self):
        from src.answer_tool import _pilih_rencana_respons
        kandidat = [
            {
                "arah": "klarifikasi_atau_abstain",
                "tujuan_percakapan": "memenuhi_kebutuhan_informasi",
                "peran_kandidat": "meminta_klarifikasi_atau_abstain",
            },
            {
                "arah": "jawab_dengan_fakta",
                "tujuan_percakapan": "memenuhi_kebutuhan_informasi",
                "peran_kandidat": "menjawab_informasi",
            },
        ]
        terpilih = _pilih_rencana_respons(kandidat)
        self.assertEqual(terpilih["arah"], "jawab_dengan_fakta")

    def test_kandidat_setara_dipilih_secara_deterministik(self):
        from src.answer_tool import _pilih_rencana_respons
        kandidat = [
            {
                "arah": "kandidat_pertama",
                "tujuan_percakapan": "menanggapi_pernyataan",
                "peran_kandidat": "menanggapi_pernyataan",
            },
            {
                "arah": "kandidat_kedua",
                "tujuan_percakapan": "menanggapi_pernyataan",
                "peran_kandidat": "menanggapi_pernyataan",
            },
        ]
        pertama = _pilih_rencana_respons(kandidat)
        kedua = _pilih_rencana_respons(kandidat)
        self.assertEqual(pertama["arah"], "kandidat_pertama")
        self.assertEqual(pertama, kedua)


    def test_kandidat_klarifikasi_dipilih_jika_fakta_tidak_tersedia(self):
        from src.answer_tool import hasilkan_respons
        snapshot = self.snapshot(facts=[])
        hasil = hasilkan_respons(
            snapshot,
            {"intent": "pertanyaan"},
            snapshot["semantic_interpretation"],
            {"status": "konteks_diperbarui", "makna": snapshot["semantic_interpretation"]["makna"]},
        )
        self.assertEqual(hasil["status"], "informasi_tidak_tersedia")
        self.assertEqual(hasil["rencana_respons"]["arah"], "klarifikasi_atau_abstain")

    def test_fakta_lengkap_membentuk_dua_arah_respons_yang_berbeda(self):
        from src.answer_tool import (
            _buat_kandidat_respons,
            _realisasikan_rencana_respons,
        )
        snapshot = self.snapshot()
        semantic = snapshot["semantic_interpretation"]
        dialog = {
            "status": "konteks_diperbarui",
            "makna": semantic["makna"],
        }
        jawaban = bentuk_jawaban(snapshot)
        kandidat = _buat_kandidat_respons(
            snapshot, {"intent": "pertanyaan"}, semantic, dialog, jawaban
        )

        self.assertEqual(
            [item["arah"] for item in kandidat],
            ["jawab_dengan_fakta", "jawab_dengan_proposisi_kontekstual"],
        )
        self.assertEqual(kandidat[0]["bukti"], kandidat[1]["bukti"])
        self.assertNotEqual(kandidat[0]["aksi"], kandidat[1]["aksi"])

        kontekstual = _realisasikan_rencana_respons(
            kandidat[1], jawaban, {"intent": "pertanyaan"}, semantic, dialog
        )
        self.assertEqual(kontekstual["status"], "dihasilkan")
        self.assertEqual(kontekstual["respons"], "Aku duduk di rumah.")

    def test_kandidat_kontekstual_tidak_dibuat_jika_fakta_tidak_lengkap(self):
        from src.answer_tool import _buat_kandidat_respons
        snapshot = self.snapshot()
        snapshot["available_facts"][0]["proposition"].pop("complement")
        jawaban = bentuk_jawaban(snapshot)
        kandidat = _buat_kandidat_respons(
            snapshot,
            {"intent": "pertanyaan"},
            snapshot["semantic_interpretation"],
            {"status": "konteks_diperbarui", "makna": snapshot["semantic_interpretation"]["makna"]},
            jawaban,
        )
        self.assertEqual(len(kandidat), 1)
        self.assertEqual(kandidat[0]["arah"], "jawab_dengan_fakta")


if __name__ == "__main__":
    unittest.main()
