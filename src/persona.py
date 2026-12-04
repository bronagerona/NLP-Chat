"""Model pengetahuan identitas dan batas kemampuan persona Joni."""

from collections.abc import Mapping


PERSONA_JONI = {
    "nama": "Joni",
    "peran": "Jagoan Parser",
    "jenis": "sistem_percakapan",
    "wujud": "perangkat_lunak",
    "memiliki_tubuh_fisik": False,
    "kemampuan": [
        "memproses_bahasa",
        "menganalisis_struktur_kalimat",
        "menafsirkan_makna",
        "menggunakan_konteks_percakapan",
        "menyusun_respons",
    ],
    "batasan": [
        "tidak_melakukan_aktivitas_yang_memerlukan_tubuh_fisik",
    ],
}


# Petunjuk semantik diambil dari definisi lemma dalam kamus, bukan daftar
# kata kerja atau daftar kalimat jawaban.
_PETUNJUK_KETERGANTUNGAN_TUBUH = (
    "tubuh",
    "mulut",
    "mata",
    "tangan",
    "kaki",
    "jari",
    "anggota badan",
    "bagian badan",
    "otot",
    "bernapas",
    "denyut",
)


def aktivitas_memerlukan_tubuh(predikat):
    """Kenali ketergantungan tubuh dari definisi semantik predikat di kamus."""
    if not isinstance(predikat, Mapping):
        return False
    makna = predikat.get("makna")
    if not isinstance(makna, list):
        return False
    definisi = " ".join(
        item.casefold() for item in makna
        if isinstance(item, str)
    )
    return any(petunjuk in definisi for petunjuk in _PETUNJUK_KETERGANTUNGAN_TUBUH)


def fakta_batasan_fisik_joni(predikat, modal=None):
    """Bangun fakta persona dari aktivitas bertubuh dan modal kemampuannya."""
    if not isinstance(predikat, Mapping) or not aktivitas_memerlukan_tubuh(predikat):
        return None
    lemmas = predikat.get("lemma")
    kata = predikat.get("kata") or lemmas
    if not isinstance(lemmas, list) or len(lemmas) != 1:
        return None
    verba = lemmas[0]
    if not isinstance(verba, str) or not verba.strip():
        return None

    # Untuk pertanyaan kemampuan, negasikan modalnya agar makna "tidak bisa
    # melakukan" tidak berubah menjadi sekadar "tidak melakukan".
    modal_lemmas = modal.get("lemma") if isinstance(modal, Mapping) else None
    modal_kata = modal.get("kata") if isinstance(modal, Mapping) else None
    gunakan_modal = modal_lemmas == ["bisa"]
    predikat_fakta = (
        {
            "lemma": ["bisa"],
            "kata": modal_kata if isinstance(modal_kata, list) and modal_kata else ["bisa"],
            "negasi": ["tidak"],
            "polaritas": "negatif",
        }
        if gunakan_modal else {
            "lemma": [verba],
            "kata": kata if isinstance(kata, list) and kata else [verba],
            "negasi": ["tidak"],
            "polaritas": "negatif",
        }
    )
    pelengkap = (
        {
            "lemma": [verba],
            "kata": kata if isinstance(kata, list) and kata else [verba],
            "jenis": "pelengkap_verbal",
            "makna": predikat.get("makna", []),
        }
        if gunakan_modal else None
    )
    identitas = f"bisa-{verba}" if gunakan_modal else verba
    return {
        "fact_id": f"persona-joni-tidak-{identitas}",
        "proposition": {
            "subject": {"lemma": ["joni"], "kata": ["Joni"]},
            "predicate": predikat_fakta,
            "object": None,
            "complement": pelengkap,
            "adjuncts": [],
        },
        "provenance": {"source": "persona", "entity_id": "joni"},
        "certainty": "state",
    }