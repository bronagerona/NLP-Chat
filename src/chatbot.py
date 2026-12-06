"""Pipeline percakapan NLP-Chat yang menghubungkan seluruh modul inti."""

import re
from copy import deepcopy
from pathlib import Path

from src.dialog_retriever import DialogRetriever

from main import muat_record_kamus
from main import proyeksi_kamus
from src.answer_tool import hasilkan_respons
from src.dialog_manager import konteks_baru, kelola_dialog, reset_konteks
from src.intent_recognition import kenali_intent
from src.parser import parse_teks
from src.persona import (
    PERSONA_JONI,
    fakta_batasan_fisik_joni,
    fakta_batasan_selera_makanan_joni,
    fakta_status_operasional_joni,
    fakta_nama_joni,
)
from src.semantic_interpreter import interpretasi_semantik
from src.neural_generator import LocalNeuralGenerator


def _pecah_kalimat(teks):
    """Pisahkan kalimat mandiri dalam satu masukan tanpa mengubah tanda akhirnya."""
    bagian = [item.strip() for item in re.split(r"(?<=[.!?])\s+", teks.strip()) if item.strip()]
    return bagian


class Chatbot:
    """Satu sesi chatbot; antarmuka terminal berada di modul terpisah."""

    def __init__(self, kamus=None, speaker_id="pengguna", neural_endpoint=None, persistent_memory=None):
        if not isinstance(speaker_id, str) or not speaker_id.strip():
            raise ValueError("Identitas pembicara harus berupa string non-kosong.")
        self.record_kamus = muat_record_kamus()
        self.kamus = kamus if kamus is not None else proyeksi_kamus(self.record_kamus)
        self.speaker_id = speaker_id
        self.persona = deepcopy(PERSONA_JONI)
        self.konteks = konteks_baru()
        self.neural_generator = LocalNeuralGenerator(endpoint=neural_endpoint)
        self.persistent_memory = deepcopy(persistent_memory) if isinstance(persistent_memory, dict) else {}
        memory_path = Path(__file__).resolve().parents[1] / "data" / "pengetahuan_dialog.json"
        try:
            self.dialog_retriever = (
                DialogRetriever(memory_path) if memory_path.is_file() else None
            )
        except (OSError, ValueError, KeyError, TypeError):
            # Chat tetap dapat berjalan jika memori belum tersedia atau rusak.
            self.dialog_retriever = None

    def kirim(
        self, teks, variasi_realisasi=0, speaker_id=None, addressee_id=None,
        fakta_karakter=None,
    ):
        if not isinstance(teks, str):
            raise TypeError("Pesan harus berupa string.")
        if type(variasi_realisasi) is not int or variasi_realisasi not in (0, 1):
            raise ValueError("Variasi realisasi harus berupa integer 0 atau 1.")
        speaker = self.speaker_id if speaker_id is None else speaker_id
        if not isinstance(speaker, str) or not speaker.strip():
            raise ValueError("Identitas pembicara harus berupa string non-kosong.")
        if addressee_id is not None and (
            not isinstance(addressee_id, str) or not addressee_id.strip()
        ):
            raise ValueError("Identitas lawan bicara harus berupa string non-kosong atau None.")
        if addressee_id == speaker:
            raise ValueError("Identitas pembicara dan lawan bicara harus berbeda.")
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

        kalimat = _pecah_kalimat(teks)
        if len(kalimat) > 1:
            hasil_terakhir = None
            for bagian in kalimat:
                hasil_terakhir = self.kirim(
                    bagian,
                    variasi_realisasi=variasi_realisasi,
                    speaker_id=speaker,
                    addressee_id=addressee_id,
                    fakta_karakter=fakta_karakter,
                )
            hasil_terakhir = dict(hasil_terakhir)
            hasil_terakhir["jumlah_kalimat_diproses"] = len(kalimat)
            return hasil_terakhir

        pertanyaan_tertunda = self.konteks.get("pertanyaan_tertunda")
        hasil_parser = parse_teks(
            teks,
            self.kamus,
            allow_verbal_fragment=pertanyaan_tertunda == "tujuan",
        )
        hasil_semantik = interpretasi_semantik(hasil_parser, self.record_kamus)
        if (
            pertanyaan_tertunda == "tujuan"
            and hasil_parser.get("jenis_kalimat") == "fragmen_verbal"
            and isinstance(hasil_semantik.get("makna"), dict)
        ):
            # Fragmen verba dijawab sebagai tujuan karena giliran sebelumnya
            # meminta informasi tujuan, bukan karena tebakan leksikal.
            hasil_semantik["jenis_kalimat"] = "fragmen_tujuan"
            hasil_semantik["makna"]["jenis"] = "fragmen_tujuan"
        hasil_intent = kenali_intent(
            teks, hasil_parser, hasil_semantik, giliran=self.konteks["giliran"]
        )
        makna_saat_ini = hasil_semantik.get("makna") if isinstance(hasil_semantik, dict) else None
        pelaku_saat_ini = makna_saat_ini.get("pelaku") if isinstance(makna_saat_ini, dict) else None
        predikat_saat_ini = makna_saat_ini.get("predikat") if isinstance(makna_saat_ini, dict) else None
        modal_saat_ini = makna_saat_ini.get("modal") if isinstance(makna_saat_ini, dict) else None
        objek_saat_ini = makna_saat_ini.get("objek") if isinstance(makna_saat_ini, dict) else None
        fakta_karakter_efektif = fakta_karakter
        pertanyaan_kepada_joni = (
            isinstance(makna_saat_ini, dict)
            and makna_saat_ini.get("jenis") == "pertanyaan"
            and isinstance(pelaku_saat_ini, dict)
            and pelaku_saat_ini.get("lemma") in (
                ["kamu"], ["kau"], ["anda"], ["engkau"]
            )
            and addressee_id == "joni"
        )
        aksi_modal_saat_ini = makna_saat_ini.get("pelengkap") if isinstance(makna_saat_ini, dict) else None
        pertanyaan_konfirmasi = (
            isinstance(makna_saat_ini, dict)
            and makna_saat_ini.get("target_pertanyaan") == "konfirmasi"
        )
        fakta_persona_bawaan = (
            fakta_batasan_fisik_joni(aksi_modal_saat_ini, modal=predikat_saat_ini)
            if pertanyaan_kepada_joni and pertanyaan_konfirmasi
            else fakta_batasan_fisik_joni(predikat_saat_ini)
            if pertanyaan_kepada_joni else None
        )
        if fakta_persona_bawaan is None and pertanyaan_kepada_joni and pertanyaan_konfirmasi:
            fakta_persona_bawaan = fakta_batasan_selera_makanan_joni(
                predikat_saat_ini, objek_saat_ini, self.record_kamus
            )
        if fakta_persona_bawaan is None and pertanyaan_kepada_joni:
            jenis_khusus = hasil_parser.get("jenis_kalimat")
            if jenis_khusus == "pertanyaan_kabar":
                fakta_persona_bawaan = fakta_status_operasional_joni()
            elif jenis_khusus == "pertanyaan_identitas":
                fakta_persona_bawaan = fakta_nama_joni(self.persona)
        if fakta_persona_bawaan is not None:
            if fakta_karakter is None:
                fakta_karakter_efektif = [fakta_persona_bawaan]
            elif isinstance(fakta_karakter, list):
                fakta_karakter_efektif = list(fakta_karakter)
                ada_fakta_predikat_joni = any(
                    isinstance(item, dict)
                    and isinstance(item.get("provenance"), dict)
                    and item["provenance"].get("entity_id") == "joni"
                    and isinstance(item.get("proposition"), dict)
                    and isinstance(item["proposition"].get("predicate"), dict)
                    and item["proposition"]["predicate"].get("lemma")
                    == fakta_persona_bawaan["proposition"]["predicate"]["lemma"]
                    for item in fakta_karakter_efektif
                )
                if not ada_fakta_predikat_joni:
                    fakta_karakter_efektif.append(fakta_persona_bawaan)
        resposta_anterior = self.konteks.get("respons_terakhir")
        hasil_dialog = kelola_dialog(
            self.konteks, teks, hasil_semantik, hasil_intent["intent"],
            speaker_id=speaker,
            addressee_id=addressee_id,
            fakta_karakter=fakta_karakter_efektif,
            parser_status=hasil_parser.get("status"),
        )
        self.konteks = hasil_dialog["konteks"]
        snapshot_jawaban = {
            "turn": {
                "text": teks, "speaker": speaker, "addressee": addressee_id,
            },
            "lexicon": self.record_kamus,
            "semantic_interpretation": {
                **hasil_semantik,
                "makna": hasil_dialog["makna"],
            },
            "available_facts": hasil_dialog["fakta_tersedia"],
            "dialog_context": hasil_dialog,
            "persona": deepcopy(self.persona),
            "previous_assistant_response": deepcopy(resposta_anterior),
        }
        hasil_respons = hasilkan_respons(
            snapshot_jawaban, hasil_intent, hasil_semantik, hasil_dialog,
            variasi_realisasi=variasi_realisasi,
        )
        konteks_neural = {
            "persona": deepcopy(self.persona),
            "intent": hasil_intent.get("intent"),
            "semantic_interpretation": snapshot_jawaban["semantic_interpretation"],
            "available_facts": hasil_dialog.get("fakta_tersedia", []),
            "answer_tool": hasil_respons.get("jawaban"),
            "response_plan": hasil_respons.get("response_plan"),
            "dialog_history": self.konteks.get("riwayat", []),
            "persistent_memory": deepcopy(self.persistent_memory),
            "learned_dialog_context": (
                self.dialog_retriever.context_for(teks)
                if self.dialog_retriever is not None else {}
            ),
        }
        respons_neural = self.neural_generator.generate(
            teks,
            konteks_neural,
            fallback_response=hasil_respons.get("respons"),
        )
        if respons_neural is not None:
            hasil_respons["respons"] = respons_neural
            hasil_respons["status"] = "dihasilkan"
            hasil_respons["generator"] = "neural"
        else:
            hasil_respons["generator"] = "answer_tool"
        # Pertanyaan lanjutan dari Answer Tool menjadi konteks pragmatis
        # untuk satu balasan berikutnya. Konteks lama dikonsumsi satu kali.
        if pertanyaan_tertunda == "tujuan":
            self.konteks["pertanyaan_tertunda"] = None
        respons_teks = hasil_respons.get("respons")
        if (
            hasil_respons.get("fungsi_ujaran") == "pertanyaan"
            and hasil_respons.get("response_plan", {}).get("content_type")
            == "pertanyaan_tujuan"
        ):
            self.konteks["pertanyaan_tertunda"] = "tujuan"
        self.konteks["respons_terakhir"] = deepcopy(
            hasil_respons.get("response_plan")
        )
        hasil_jawaban = hasil_respons.get("jawaban")
        return {
            "respons": hasil_respons["respons"],
            "status": hasil_respons["status"],
            "generator": hasil_respons.get("generator", "answer_tool"),
            "jawaban": hasil_jawaban,
            "rencana_respons": hasil_respons.get("rencana_respons"),
            "response_plan": hasil_respons.get("response_plan"),
            "persona": dict(self.persona),
            "intent": hasil_intent["intent"],
            "fungsi_ujaran": hasil_respons["fungsi_ujaran"],
            "parser": hasil_parser["status"],
            "semantik": hasil_semantik["status"],
            "giliran": hasil_dialog["giliran"],
        }

    def reset(self):
        self.konteks = reset_konteks(self.konteks)
        self.neural_generator.reset()
