"""Response Generator untuk respons berbasis intent, semantik, dan konteks dialog."""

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


def _validasi(hasil_intent, hasil_semantik, hasil_dialog):
    if not isinstance(hasil_intent, Mapping):
        raise TypeError("Hasil intent harus berupa mapping.")
    if hasil_semantik is not None and not isinstance(hasil_semantik, Mapping):
        raise TypeError("Hasil semantik harus berupa mapping atau None.")
    if hasil_dialog is not None and not isinstance(hasil_dialog, Mapping):
        raise TypeError("Hasil dialog harus berupa mapping atau None.")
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


def buat_respons(hasil_intent, hasil_semantik=None, hasil_dialog=None):
    """Hasilkan balasan dari intent, frame semantik, dan konteks dialog.

    Modul ini tidak mengakses Knowledge Base atau melakukan retrieval.
    Pengembangan respons komposisional dari frame semantik dan konteks
    dilakukan bertahap; template saat ini masih menjadi perilaku dasar.
    """
    _validasi(hasil_intent, hasil_semantik, hasil_dialog)
    intent = hasil_intent["intent"]

    if (
        (hasil_semantik and hasil_semantik.get("status") == "sebagian")
        or (hasil_dialog and hasil_dialog.get("status") == "perlu_klarifikasi")
    ):
        teks = _KLARIFIKASI
        alasan = "Informasi semantik belum lengkap."
        status = "perlu_klarifikasi"
    elif intent in _TEMPLATE:
        teks = _TEMPLATE[intent]
        alasan = "Template dasar sesuai intent dikenali."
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
