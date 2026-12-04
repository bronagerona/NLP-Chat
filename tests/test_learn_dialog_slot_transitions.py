import io
import json
import unittest

from scripts.learn_dialog_slot_transitions import learn_stream


class DialogSlotTransitionLearnerTests(unittest.TestCase):
    def _analyze(self, text):
        if text == "question":
            return (
                {"status": "cocok", "jenis_kalimat": "pertanyaan_objek"},
                {"status": "lengkap", "jenis_kalimat": "pertanyaan_objek", "makna": {
                    "jenis": "pertanyaan", "target_pertanyaan": "objek",
                    "pelaku": {"lemma": ["aku"], "jenis": "rujukan_pronominal"},
                    "predikat": {"lemma": ["makan"], "kategori": "tindakan", "polaritas": "positif"},
                }},
            )
        return (
            {"status": "cocok", "jenis_kalimat": "pernyataan"},
            {"status": "lengkap", "jenis_kalimat": "pernyataan", "makna": {
                "jenis": "pernyataan",
                "pelaku": {"lemma": ["aku"], "jenis": "rujukan_pronominal"},
                "predikat": {"lemma": ["makan"], "kategori": "tindakan", "polaritas": "positif"},
                "objek": {"lemma": ["nasi"], "jenis": "entitas_nominal"},
            }},
        )

    def test_mines_question_target_to_supplied_slot_without_relation_classifier(self):
        rows = [{"utterances": ["question", "answer"]} for _ in range(4)]
        stream = io.StringIO("\n".join(json.dumps(row) for row in rows))
        report = learn_stream(stream, self._analyze, min_support=3)
        self.assertEqual(report["source_records_analyzed"], 4)
        self.assertEqual(report["coverage"]["slot_compatible_pairs"], 4)
        self.assertEqual(report["slot_transitions_retained"][0]["question_target"], "objek")
        self.assertEqual(report["slot_transitions_retained"][0]["supplied_slot"], "objek")
        encoded = json.dumps(report, ensure_ascii=False)
        self.assertNotIn("makan", encoded)
        self.assertNotIn("nasi", encoded)
        self.assertFalse(report["contains_dialog_text"])
        self.assertFalse(report["contains_lexical_items"])
        self.assertFalse(report["runtime_use"])

    def test_unrelated_or_unparseable_second_turn_does_not_fill_slot(self):
        def analyze(text):
            if text == "question":
                return self._analyze("question")
            return ({"status": "tidak_cocok"}, {"status": "tidak_tersedia", "makna": None})
        stream = io.StringIO(json.dumps({"utterances": ["question", "bad"]}))
        report = learn_stream(stream, analyze)
        self.assertEqual(report["coverage"]["slot_compatible_pairs"], 0)
        self.assertEqual(report["slot_transitions_retained"], [])

    def test_temporal_and_adjunct_targets_are_role_specific(self):
        from scripts.learn_dialog_slot_transitions import _question_slot_matches
        meaning = {"keterangan": [{"jenis": "waktu", "lemma": ["besok"]}]}
        self.assertEqual(_question_slot_matches("waktu", meaning)[0]["supplied_slot"], "keterangan:waktu")
        self.assertEqual(_question_slot_matches("lokasi", meaning), [])

    def test_invalid_record_is_counted(self):
        report = learn_stream(io.StringIO("{broken json\n"), self._analyze)
        self.assertEqual(report["invalid_records"], 1)


if __name__ == "__main__":
    unittest.main()
