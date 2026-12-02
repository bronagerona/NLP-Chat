"""Pipeline percakapan NLP-Chat yang menghubungkan seluruh modul inti."""

from main import muat_kamus, muat_record_kamus
from src.answer_tool import bentuk_jawaban
from src.dialog_manager import konteks_baru, kelola_dialog, reset_konteks
from src.intent_recognition import kenali_intent
from src.parser import parse_teks
from src.response_generator import buat_respons, realisasikan_jawaban
from src.semantic_interpreter import interpretasi_semantik


class Chatbot:
    """Satu sesi chatbot; antarmuka terminal berada di modul terpisah."""

    def __init__(self, kamus=None, speaker_id="pengguna"):
        if not isinstance(speaker_id, str) or not speaker_id.strip():
            raise ValueError("Identitas pembicara harus berupa string non-kosong.")
        self.record_kamus = muat_record_kamus()
        self.kamus = kamus if kamus is not None else muat_kamus()
        self.speaker_id = speaker_id
        self.konteks = konteks_baru()

    def kirim(self, teks, variasi_realisasi=0):
        if not isinstance(teks, str):
            raise TypeError("Pesan harus berupa string.")
        if type(variasi_realisasi) is not int or variasi_realisasi not in (0, 1):
            raise ValueError("Variasi realisasi harus berupa integer 0 atau 1.")
        if not teks.strip():
            return {
                "respons": "Pesanmu masih kosong. Silakan ketik sesuatu.",
                "status": "input_kosong",
                "intent": None,
                "fungsi_ujaran": None,
                "jawaban": None,
                "parser": None,
                "semantik": None,
                "giliran": self.konteks["giliran"],
            }

        hasil_parser = parse_teks(teks, self.kamus)
        hasil_semantik = interpretasi_semantik(hasil_parser, self.record_kamus)
        hasil_intent = kenali_intent(
            teks, hasil_parser, hasil_semantik, giliran=self.konteks["giliran"]
        )
        hasil_dialog = kelola_dialog(
            self.konteks, teks, hasil_semantik, hasil_intent["intent"],
            speaker_id=self.speaker_id,
        )
        self.konteks = hasil_dialog["konteks"]
        hasil_jawaban = None
        if (
            hasil_intent["intent"] == "pertanyaan"
            and isinstance(hasil_semantik.get("makna"), dict)
            and hasil_semantik["makna"].get("jenis") == "pertanyaan"
        ):
            hasil_jawaban = bentuk_jawaban({
                "turn": {
                    "text": teks,
                    "speaker": self.speaker_id,
                },
                "semantic_interpretation": hasil_semantik,
                "available_facts": hasil_dialog["fakta_tersedia"],
                "dialog_context": hasil_dialog,
            })
            if hasil_jawaban["status"] == "jawaban_lengkap":
                hasil_respons = realisasikan_jawaban(hasil_jawaban)
            else:
                hasil_respons = buat_respons(
                    hasil_intent, hasil_semantik, hasil_dialog,
                    variasi_realisasi=variasi_realisasi,
                )
                hasil_respons["status"] = hasil_jawaban["status"]
        else:
            hasil_respons = buat_respons(
                hasil_intent, hasil_semantik, hasil_dialog,
                variasi_realisasi=variasi_realisasi,
            )
        return {
            "respons": hasil_respons["respons"],
            "status": hasil_respons["status"],
            "jawaban": hasil_jawaban,
            "intent": hasil_intent["intent"],
            "fungsi_ujaran": hasil_respons["fungsi_ujaran"],
            "parser": hasil_parser["status"],
            "semantik": hasil_semantik["status"],
            "giliran": hasil_dialog["giliran"],
        }

    def reset(self):
        self.konteks = reset_konteks(self.konteks)
