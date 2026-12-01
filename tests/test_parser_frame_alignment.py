"""Verifikasi struktur Parser untuk record perluasan anotasi gold v2.

Target frame menjadi sumber ekspektasi sintaksis yang ditinjau; tes ini
membandingkan fungsi dan rentang permukaan, bukan hanya status Parser.
"""

import json
import unittest
from pathlib import Path

from main import muat_kamus
from src.parser import parse_teks


ROOT = Path(__file__).resolve().parents[1]
KAMUS = muat_kamus()
with (ROOT / "tests" / "data" / "anotasi_gold_v2.json").open("r", encoding="utf-8") as file:
    GOLD = json.load(file)


def _expected_clause(clause, text):
    items = [
        {
            "fungsi": "P",
            "surface": clause["predicate"]["surface"],
            "lemma": clause["predicate"].get("lemma"),
        }
    ]
    for mention in clause.get("arguments", []) + clause.get("adjuncts", []):
        items.append({
            "fungsi": mention["syntax_function"],
            "surface": mention["surface"],
            "lemma": mention.get("lemma"),
        })
    return sorted(items, key=lambda item: text.lower().find(item["surface"].lower()))


def _actual_clauses(result):
    if result.get("pola") == "MAJEMUK":
        return [clause.get("unsur", []) for clause in result.get("klausa", [])]
    if not result.get("unsur"):
        return []
    return [result.get("unsur", [])]


class ParserFrameAlignmentTests(unittest.TestCase):
    """Periksa record yang sebelumnya belum menjadi assertion struktur Parser."""

    def test_seluruh_record_perluasan_selaras_dengan_frame_sintaksis(self):
        records = [
            record for record in GOLD["records"]
            if not record["parser_observation"].get("verified_by_parser_test")
        ]
        self.assertEqual(len(records), 16)

        for record in records:
            with self.subTest(record=record["id"], text=record["text"]):
                actual = parse_teks(record["text"], KAMUS)
                expected_status = record["parser_observation"]["status"]
                if record["id"] == "gold_016":
                    # Perubahan 6.3.2 menambahkan pengenalan fragmen sosial;
                    # status historis audit tetap tersimpan sebagai baseline.
                    expected_status = "cocok"
                self.assertEqual(actual["status"], expected_status)

                expected_clauses = [
                    _expected_clause(clause, record["text"])
                    for clause in record["target_frame_v2"]["clauses"]
                ]
                actual_clauses = _actual_clauses(actual)
                self.assertEqual(len(actual_clauses), len(expected_clauses))

                for expected, actual_items in zip(expected_clauses, actual_clauses):
                    normalized_actual = [
                        {
                            "fungsi": item["fungsi"],
                            "surface": " ".join(item.get("kata", [])),
                            "lemma": [lemma for lemma in item.get("lemma", []) if lemma],
                        }
                        for item in actual_items
                    ]
                    self.assertEqual(
                        [item["fungsi"] for item in normalized_actual],
                        [item["fungsi"] for item in expected],
                    )
                    self.assertEqual(
                        [item["surface"].casefold() for item in normalized_actual],
                        [item["surface"].casefold() for item in expected],
                    )
                    for actual_item, expected_item in zip(normalized_actual, expected):
                        if expected_item["lemma"] is not None:
                            expected_lemmas = (
                                expected_item["lemma"]
                                if isinstance(expected_item["lemma"], list)
                                else [expected_item["lemma"]]
                            )
                            self.assertTrue(
                                all(lemma in actual_item["lemma"] for lemma in expected_lemmas),
                                msg=f"Lema frame {expected_lemmas} tidak ditemukan pada unsur Parser {actual_item['lemma']}",
                            )

                if record["id"] == "gold_016":
                    self.assertEqual(actual["status"], "cocok")
                    self.assertEqual(actual.get("jenis_kalimat"), "fragmen_sosial")
                    self.assertEqual(actual.get("unsur"), [])
                    self.assertNotIn("klausa", actual)
