"""Evaluasi regresi awal yang digerakkan dataset anotasi gold v2.

Tes ini membedakan kecocokan Parser pada subset terverifikasi dari replay
status pipeline pada seluruh korpus. Tes ini tidak memberi skor kualitas
frame v2, resolusi konteks, atau kesetiaan respons.
"""

import json
import unittest
from collections import Counter
from pathlib import Path

from src.chatbot import Chatbot
from main import muat_kamus
from src.parser import parse_teks


ROOT = Path(__file__).resolve().parents[1]
KAMUS = muat_kamus()
with (ROOT / "tests" / "data" / "anotasi_gold_v2.json").open("r", encoding="utf-8") as file:
    GOLD = json.load(file)
with (ROOT / "tests" / "data" / "percakapan_bebas.json").open("r", encoding="utf-8") as file:
    KORPUS = json.load(file)


class GoldDrivenEvaluationTests(unittest.TestCase):
    def test_parser_gold_terverifikasi_dibandingkan_dengan_bukti_parser_aktual(self):
        records = [
            record for record in GOLD["records"]
            if record["parser_observation"].get("verified_by_parser_test")
        ]
        self.assertEqual(len(records), 6)

        for record in records:
            observation = record["parser_observation"]
            provenance = record["target_frame_v2"]["provenance"]
            with self.subTest(record=record["id"]):
                hasil = parse_teks(record["text"], KAMUS)
                fungsi_aktual = [item["fungsi"] for item in hasil.get("unsur", [])]
                self.assertEqual(hasil["status"], observation["status"])
                self.assertEqual(hasil.get("pola"), observation["pattern"])
                self.assertEqual(fungsi_aktual, observation["functions"])
                self.assertEqual(provenance["parser_status"], observation["status"])
                self.assertEqual(provenance["parser_pattern"], observation["pattern"])
                self.assertEqual(provenance["parser_functions"], observation["functions"])
                self.assertTrue(provenance["parser_function_set_verified_by_existing_test"])

    def test_replay_gold_seluruh_sesi_cocok_dengan_status_korpus_sumber(self):
        source_sessions = {session["id"]: session for session in KORPUS["sesi"]}
        records_by_session = {}
        for record in GOLD["records"]:
            records_by_session.setdefault(record["session_id"], []).append(record)

        total_turns = 0
        for session_id, records in records_by_session.items():
            records.sort(key=lambda item: item["turn_id"])
            source = source_sessions[session_id]
            bot = Chatbot()
            with self.subTest(session=session_id):
                self.assertEqual(len(records), len(source["giliran"]))
                for record in records:
                    turn_id = record["turn_id"]
                    expected_source = source["giliran"][turn_id - 1]
                    self.assertEqual(record["text"], expected_source["teks"])
                    hasil = bot.kirim(record["text"])
                    self.assertEqual(hasil["parser"], expected_source["parser"])
                    self.assertEqual(hasil["semantik"], expected_source["semantik"])
                    if record["text"] == "Terima kasih.":
                        self.assertIsNone(hasil["respons"])
                        self.assertEqual(hasil["fungsi_ujaran"], "ungkapan_terima_kasih")
                    else:
                        self.assertIsInstance(hasil["respons"], str)
                        self.assertTrue(hasil["respons"].strip())
                    total_turns += 1

        self.assertEqual(total_turns, 22)

    def test_inventaris_evaluasi_memisahkan_dimensi_yang_dapat_dinilai(self):
        records = GOLD["records"]
        parser_verified = [
            record for record in records
            if record["parser_observation"].get("verified_by_parser_test")
        ]
        reference_counts = Counter(
            record["context_target_v2"]["reference_expectation"]
            for record in records
        )
        response_criteria_count = sum(
            len(record["response_criteria"]) for record in records
        )

        self.assertEqual(len(records), 22)
        self.assertEqual(len(parser_verified), 6)
        self.assertEqual(reference_counts, {
            "not_required": 16,
            "resolved": 3,
            "ambiguous": 1,
            "unresolved": 2,
        })
        self.assertEqual(response_criteria_count, 68)
        self.assertTrue(all(
            record["target_frame_v2"]["schema_version"] == 2
            for record in records
        ))
        self.assertTrue(all(
            clause["predicate"]["sense_status"] == "undetermined"
            for record in records
            for clause in record["target_frame_v2"]["clauses"]
        ))
        # Kriteria respons tetap berupa anotasi editorial; tes ini tidak
        # mengubahnya menjadi skor pass/fail otomatis.
        self.assertTrue(all(record["response_criteria"] for record in records))


if __name__ == "__main__":
    unittest.main()
