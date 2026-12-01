"""Pipeline percakapan NLP-Chat yang menghubungkan seluruh modul inti."""

from main import muat_kamus
from src.dialog_manager import konteks_baru, kelola_dialog, reset_konteks
from src.intent_recognition import kenali_intent
from src.knowledge_base import muat_knowledge_base
from src.knowledge_retrieval import cari_pengetahuan
from src.parser import parse_teks
from src.response_generator import buat_respons
from src.semantic_interpreter import interpretasi_semantik


class Chatbot:
    """Satu sesi chatbot; antarmuka terminal berada di modul terpisah."""

    def __init__(self, kamus=None, knowledge_base=None):
        self.kamus = kamus if kamus is not None else muat_kamus()
        self.knowledge_base = (
            knowledge_base if knowledge_base is not None else muat_knowledge_base()
        )
        self.konteks = konteks_baru()

    def kirim(self, teks):
        if not isinstance(teks, str):
            raise TypeError("Pesan harus berupa string.")
        if not teks.strip():
            return {"respons": "Pesanmu masih kosong. Silakan ketik sesuatu.", "status": "input_kosong"}

        hasil_parser = parse_teks(teks, self.kamus)
        hasil_semantik = interpretasi_semantik(hasil_parser)
        hasil_intent = kenali_intent(teks, hasil_parser, hasil_semantik)
        hasil_dialog = kelola_dialog(
            self.konteks, teks, hasil_semantik, hasil_intent["intent"]
        )
        self.konteks = hasil_dialog["konteks"]
        hasil_pengetahuan = None
        if hasil_intent["intent"] == "pertanyaan":
            hasil_pengetahuan = cari_pengetahuan(teks, self.knowledge_base)
        hasil_respons = buat_respons(
            hasil_intent, hasil_semantik, hasil_dialog, hasil_pengetahuan
        )
        return {
            "respons": hasil_respons["respons"],
            "status": hasil_respons["status"],
            "intent": hasil_intent["intent"],
            "parser": hasil_parser["status"],
            "semantik": hasil_semantik["status"],
            "giliran": hasil_dialog["giliran"],
            "pengetahuan": (
                hasil_pengetahuan["status"] if hasil_pengetahuan else "tidak_dicari"
            ),
        }

    def reset(self):
        self.konteks = reset_konteks(self.konteks)
