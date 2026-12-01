"""Diagnostic read-only replay Parser untuk audit korpus percakapan v2."""

import json
import unittest
from pathlib import Path

from main import muat_kamus
from src.parser import parse_teks


ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "tests" / "data" / "percakapan_bebas.json").open("r", encoding="utf-8") as file:
    KORPUS = json.load(file)
with (ROOT / "tests" / "data" / "anotasi_gold_v2.json").open("r", encoding="utf-8") as file:
    GOLD = json.load(file)


class ParserCorpusAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kamus = muat_kamus()

    def test_diagnostik_parser_seluruh_korpus(self):
        gold_by_pair = {
            (record["session_id"], record["turn_id"]): record
            for record in GOLD["records"]
        }
        hasil_audit = []
        for sesi in KORPUS["sesi"]:
            for nomor, giliran in enumerate(sesi["giliran"], start=1):
                gold = gold_by_pair[(sesi["id"], nomor)]
                aktual = parse_teks(giliran["teks"], self.kamus)
                hasil_audit.append({
                    "id": gold["id"],
                    "session_id": sesi["id"],
                    "turn_id": nomor,
                    "text": giliran["teks"],
                    "corpus_parser_status": giliran["parser"],
                    "gold_parser_verified": gold["parser_observation"].get("verified_by_parser_test", False),
                    "gold_parser_status": gold["parser_observation"].get("status"),
                    "actual_parser": aktual,
                })

        self.assertEqual(len(hasil_audit), 22)
        self.assertEqual(len(KORPUS["sesi"]), 9)
        print(
            "PARSER_CORPUS_AUDIT_V2="
            + json.dumps(hasil_audit, ensure_ascii=False, sort_keys=True),
            flush=True,
        )


if __name__ == "__main__":
    unittest.main()
