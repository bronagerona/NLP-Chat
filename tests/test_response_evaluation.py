"""Replay korpus gold dan keluarkan jejak respons aktual untuk evaluasi 5.5."""

import json
import unittest
from pathlib import Path

from src.chatbot import Chatbot


ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "tests" / "data" / "percakapan_bebas.json").open("r", encoding="utf-8") as file:
    KORPUS = json.load(file)
with (ROOT / "tests" / "data" / "anotasi_gold_v2.json").open("r", encoding="utf-8") as file:
    GOLD = json.load(file)
with (ROOT / "tests" / "data" / "hasil_evaluasi_respons_v2.json").open("r", encoding="utf-8") as file:
    BASELINE_REPLAY = json.load(file)


class ResponseEvaluationReplayTests(unittest.TestCase):
    def test_replay_semua_sesi_merekam_respons_aktual(self):
        gold_by_pair = {
            (record["session_id"], record["turn_id"]): record
            for record in GOLD["records"]
        }
        hasil_replay = []
        for sesi in KORPUS["sesi"]:
            # Instance baru menjamin tidak ada konteks yang bocor antar-sesi.
            bot = Chatbot()
            for nomor, pesan in enumerate(sesi["giliran"], start=1):
                hasil = bot.kirim(pesan["teks"])
                gold = gold_by_pair[(sesi["id"], nomor)]
                hasil_replay.append({
                    "id": gold["id"],
                    "session_id": sesi["id"],
                    "turn_id": nomor,
                    "input": pesan["teks"],
                    "response": hasil["respons"],
                    "response_status": hasil["status"],
                    "parser_status": hasil["parser"],
                    "semantic_status": hasil["semantik"],
                    "intent": hasil["intent"],
                    "speech_function": hasil["fungsi_ujaran"],
                    "active_reference": bot.konteks.get("rujukan_aktif"),
                    "active_topic": bot.konteks.get("topik_aktif"),
                })
                if hasil["respons"] is None:
                    self.assertEqual(hasil["fungsi_ujaran"], "ungkapan_terima_kasih", gold["id"])
                else:
                    self.assertTrue(hasil["respons"].strip(), gold["id"])
                self.assertEqual(hasil["parser"], pesan["parser"], gold["id"])
                self.assertEqual(hasil["semantik"], pesan["semantik"], gold["id"])

        self.assertEqual(len(hasil_replay), 22)
        self.assertEqual(len(KORPUS["sesi"]), 9)
        print(
            "RESPONSE_EVALUATION_V2="
            + json.dumps(hasil_replay, ensure_ascii=False, sort_keys=True),
            flush=True,
        )


    def test_diff_baseline_hanya_memuat_perubahan_sosial_yang_disengaja(self):
        baseline_by_id = {
            record["id"]: record for record in BASELINE_REPLAY["records"]
        }
        aktual_by_id = {}
        for sesi in KORPUS["sesi"]:
            bot = Chatbot()
            for nomor, pesan in enumerate(sesi["giliran"], start=1):
                gold = next(
                    record for record in GOLD["records"]
                    if record["session_id"] == sesi["id"]
                    and record["turn_id"] == nomor
                )
                hasil = bot.kirim(pesan["teks"])
                aktual_by_id[gold["id"]] = {
                    "id": gold["id"],
                    "session_id": sesi["id"],
                    "turn_id": nomor,
                    "input": pesan["teks"],
                    "response": hasil["respons"],
                    "response_status": hasil["status"],
                    "parser_status": hasil["parser"],
                    "semantic_status": hasil["semantik"],
                    "intent": hasil["intent"],
                    "speech_function": hasil["fungsi_ujaran"],
                    "active_reference": bot.konteks.get("rujukan_aktif"),
                    "active_topic": bot.konteks.get("topik_aktif"),
                }

        self.assertEqual(set(aktual_by_id), set(baseline_by_id))
        for record_id, aktual in aktual_by_id.items():
            baseline = baseline_by_id[record_id]
            with self.subTest(record=record_id):
                if record_id not in {"gold_016", "gold_014"}:
                    self.assertEqual(aktual, baseline)
                    continue
                if record_id == "gold_014":
                    self.assertEqual(aktual["response"], "Anak melihat ibu.")
                    for field in baseline:
                        if field != "response":
                            self.assertEqual(aktual[field], baseline[field])
                    continue

                self.assertEqual(aktual["parser_status"], "cocok")
                self.assertEqual(aktual["semantic_status"], "lengkap")
                self.assertEqual(aktual["intent"], "fragmen_sosial")
                self.assertEqual(aktual["speech_function"], "ungkapan_terima_kasih")
                self.assertEqual(aktual["response_status"], "dikenali_tanpa_respons")
                self.assertIsNone(aktual["response"])
                perubahan_diizinkan = {
                    "parser_status", "semantic_status", "intent",
                    "speech_function", "response_status", "response",
                }
                for field in baseline:
                    if field not in perubahan_diizinkan:
                        self.assertEqual(aktual[field], baseline[field])

    def test_dimensi_evaluasi_mencakup_semua_kriteria_gold(self):
        dimensi = {"isi", "relevansi", "kesinambungan", "ketidakpastian"}
        for record in GOLD["records"]:
            with self.subTest(record=record["id"]):
                pemetaan = record["response_criteria_by_dimension"]
                self.assertTrue(set(pemetaan).issubset(dimensi))
                semua = [
                    item for daftar in pemetaan.values() for item in daftar
                ]
                self.assertEqual(len(semua), len(set(semua)))
                self.assertEqual(set(semua), set(record["response_criteria"]))


if __name__ == "__main__":
    unittest.main()
