"""Response Generator berbasis template dan konteks dialog."""

from collections.abc import Mapping


_TEMPLATE = {
    "sapaan": "Halo! Ada yang bisa saya bantu?",
    "perkenalan": "Salam kenal! Senang berkenalan denganmu.",
    "pertanyaan": "Saya menangkap pertanyaanmu, tetapi belum memiliki informasi yang cukup untuk menjawabnya.",
    "permintaan": "Baik, saya akan mencoba membantu.",
    "ucapan_terima_kasih": "Sama-sama! Senang bisa membantu.",
    "permintaan_maaf": "Tidak apa-apa.",
    "perpisahan": "Sampai jumpa! Semoga harimu menyenangkan.",
}
_FALLBACK = "Maaf, saya belum memahami maksud pesanmu. Bisa disampaikan dengan cara lain?"
_KLARIFIKASI = "Saya belum memahami seluruh maksudnya. Bisa jelaskan sedikit lagi?"


def _validasi(hasil_intent, hasil_semantik, hasil_dialog, hasil_pengetahuan):
    if not isinstance(hasil_intent, Mapping):
        raise TypeError("Hasil intent harus berupa mapping.")
    if hasil_semantik is not None and not isinstance(hasil_semantik, Mapping):
        raise TypeError("Hasil semantik harus berupa mapping atau None.")
    if hasil_dialog is not None and not isinstance(hasil_dialog, Mapping):
        raise TypeError("Hasil dialog harus berupa mapping atau None.")
    if hasil_pengetahuan is not None and not isinstance(hasil_pengetahuan, Mapping):
        raise TypeError("Hasil pengetahuan harus berupa mapping atau None.")
    if hasil_pengetahuan is not None and hasil_pengetahuan.get("status") not in {
        "ditemukan", "tidak_ditemukan", "ambigu"
    }:
        raise ValueError("Status hasil pengetahuan tidak dikenal.")
    intent = hasil_intent.get("intent")
    if not isinstance(intent, str):
        raise ValueError("Label intent harus berupa string.")
    if hasil_semantik is not None and hasil_semantik.get("status") not in {
        "lengkap", "sebagian", "tidak_tersedia"
    }:
        raise ValueError("Status semantik tidak dikenal.")
    if hasil_dialog is not None and hasil_dialog.get("status") not in {
        "konteks_diperbarui", "konteks_diperbarui_tanpa_makna",
        "perlu_klarifikasi"
    }:
        raise ValueError("Status dialog tidak dikenal.")


def buat_respons(hasil_intent, hasil_semantik=None, hasil_dialog=None, hasil_pengetahuan=None):
    """Hasilkan satu balasan dari intent dan status konteks yang tersedia.

    Generator tidak menjawab fakta atau pertanyaan substantif tanpa sumber
    pengetahuan; ia hanya memberi respons percakapan yang aman dan terarah.
    """
    _validasi(hasil_intent, hasil_semantik, hasil_dialog, hasil_pengetahuan)
    intent = hasil_intent["intent"]

    if intent == "pertanyaan" and hasil_pengetahuan:
        status_pengetahuan = hasil_pengetahuan["status"]
        if status_pengetahuan == "ditemukan":
            record = hasil_pengetahuan["hasil"]
            teks = record["answer"] + "\nSumber: " + record["source"]["path"]
            return {
                "status": "terjawab_dari_pengetahuan",
                "intent": intent,
                "respons": teks,
                "alasan": "Jawaban diambil dari record Knowledge Base yang memiliki sumber.",
            }
        if status_pengetahuan == "tidak_ditemukan":
            return {
                "status": "pengetahuan_tidak_ditemukan",
                "intent": intent,
                "respons": _TEMPLATE["pertanyaan"],
                "alasan": "Tidak ada record Knowledge Base yang memenuhi ambang kecocokan.",
            }
        if status_pengetahuan == "ambigu":
            return {
                "status": "perlu_klarifikasi",
                "intent": intent,
                "respons": "Saya menemukan beberapa topik yang mungkin sesuai. Bisa perjelas pertanyaanmu?",
                "alasan": "Lebih dari satu record memiliki skor kecocokan tertinggi yang sama.",
            }

    if (
        (hasil_semantik and hasil_semantik.get("status") == "sebagian")
        or (hasil_dialog and hasil_dialog.get("status") == "perlu_klarifikasi")
    ):
        teks = _KLARIFIKASI
        alasan = "Informasi semantik belum lengkap."
        status = "perlu_klarifikasi"
    elif intent in _TEMPLATE:
        teks = _TEMPLATE[intent]
        alasan = "Template sesuai intent dikenali."
        status = "dihasilkan"
    else:
        teks = _FALLBACK
        alasan = "Intent tidak dikenali; menggunakan fallback."
        status = "fallback"

    return {
        "status": status,
        "intent": intent,
        "respons": teks,
        "alasan": alasan,
    }
