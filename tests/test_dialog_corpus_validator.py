import unittest

from scripts.validate_dialog_corpus import validate


def contoh_valid():
    return {
        "schema_version": "1.0",
        "purpose": "offline_dialog_capability_evaluation",
        "runtime_use": False,
        "records": [{
            "id": "uji-1",
            "capability": "konfirmasi",
            "source": {"type": "uji", "date": "2026-12-04", "license": "internal"},
            "turns": [
                {"turn": 1, "speaker": "pengguna", "text": "Kamu suka nasi?"},
                {"turn": 2, "speaker": "pengguna", "text": "Ya."}
            ],
            "expected": {
                "relation": "konfirmasi_terhadap_pertanyaan",
                "grounded_on": ["previous_turn:question"],
                "response_must_not_be_literal_template": True
            }
        }]
    }


class DialogCorpusValidatorTests(unittest.TestCase):
    def test_korpus_valid_diterima(self):
        self.assertEqual(validate(contoh_valid()), [])

    def test_korpus_runtime_dilarang(self):
        data = contoh_valid()
        data["runtime_use"] = True
        self.assertTrue(any("runtime_use" in item for item in validate(data)))

    def test_id_duplikat_ditolak(self):
        data = contoh_valid()
        data["records"].append(dict(data["records"][0]))
        self.assertTrue(any("ID duplikat" in item for item in validate(data)))

    def test_nomor_giliran_harus_berurutan(self):
        data = contoh_valid()
        data["records"][0]["turns"][1]["turn"] = 3
        self.assertTrue(any("berurutan" in item for item in validate(data)))

    def test_template_literal_tidak_boleh_dijadikan_kriteria(self):
        data = contoh_valid()
        data["records"][0]["expected"]["response_must_not_be_literal_template"] = False
        self.assertTrue(any("template literal" in item for item in validate(data)))


if __name__ == "__main__":
    unittest.main()
