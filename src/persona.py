"""Model pengetahuan identitas dan batas kemampuan persona Joni."""

from collections.abc import Mapping
from copy import deepcopy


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

def fakta_batasan_selera_makanan_joni(predikat, objek, lexicon):
    """Nyatakan batas sensorik Joni saat ditanya preferensi makanan/minuman."""
    if not isinstance(predikat, Mapping) or predikat.get("lemma") != ["suka"]:
        return None
    if not isinstance(objek, Mapping):
        return None
    lemmas_objek = objek.get("lemma")
    if not isinstance(lemmas_objek, list) or not lemmas_objek:
        return None
    if not isinstance(lexicon, Mapping):
        return None
    record = lexicon.get(lemmas_objek[0])
    definisi = record.get("makna", "") if isinstance(record, Mapping) else ""
    if not isinstance(definisi, str) or not any(
        petunjuk in definisi.casefold() for petunjuk in ("makanan", "minuman")
    ):
        return None
    record_cicip = lexicon.get("cicip")
    if not isinstance(record_cicip, Mapping):
        return None

    kata_objek = objek.get("kata") or lemmas_objek
    return {
        "fact_id": "persona-joni-tidak-bisa-mencicipi-" + str(lemmas_objek[0]),
        "proposition": {
            "subject": {"lemma": ["joni"], "kata": ["Joni"]},
            "predicate": {
                "lemma": ["bisa"], "kata": ["bisa"],
                "negasi": ["tidak"], "polaritas": "negatif",
            },
            "object": {
                "lemma": list(lemmas_objek),
                "kata": list(kata_objek),
                "jenis": objek.get("jenis", "entitas_nominal"),
                "makna": deepcopy(objek.get("makna", [])),
            },
            "complement": {
                "lemma": ["cicip"],
                "kata": ["mencicipi"],
                "jenis": "pelengkap_verbal",
                "makna": [record_cicip.get("makna")],
            },
            "adjuncts": [],
        },
        "provenance": {"source": "persona", "entity_id": "joni"},
        "certainty": "state",
        "supports": ["preferensi_sensorik_makanan"],
    }

 

def fakta_status_operasional_joni():
    """Fakta keadaan operasional Joni sebagai sistem perangkat lunak."""
    return {
        "fact_id": "persona-joni-berfungsi",
        "proposition": {
            "subject": {"lemma": ["joni"], "kata": ["Joni"]},
            "predicate": {
                "lemma": ["berfungsi"],
                "kata": ["berfungsi"],
                "polaritas": "positif",
            },
            "object": None,
            "complement": None,
            "adjuncts": [],
        },
        "provenance": {"source": "persona", "entity_id": "joni"},
        "certainty": "state",
    }


def fakta_nama_joni(persona=None):
    """Fakta identitas lengkap dari nama dan peran dalam model persona."""
    identitas = persona if isinstance(persona, Mapping) else PERSONA_JONI
    nama = identitas.get("nama")
    peran = identitas.get("peran")
    if not isinstance(nama, str) or not nama.strip():
        return None
    if not isinstance(peran, str) or not peran.strip():
        return None

    kata_nama = nama.split()
    kata_peran = peran.split()
    nilai_nama = {
        "lemma": [kata.casefold() for kata in kata_nama],
        "kata": kata_nama,
    }
    nilai_peran = {
        "lemma": [kata.casefold() for kata in kata_peran],
        "kata": kata_peran,
    }
    nilai_identitas = {
        "jenis": "identitas_persona",
        "lemma": nilai_nama["lemma"] + nilai_peran["lemma"],
        "kata": nilai_nama["kata"] + nilai_peran["kata"],
        "nama": nilai_nama,
        "peran": nilai_peran,
    }
    return {
        "fact_id": "persona-joni-identitas-lengkap",
        "proposition": {
            "subject": {"lemma": ["joni"], "kata": ["Joni"]},
            "predicate": {
                "lemma": ["bernama"],
                "kata": ["bernama"],
                "polaritas": "positif",
            },
            "object": nilai_identitas,
            "complement": None,
            "adjuncts": [],
        },
        "provenance": {"source": "persona", "entity_id": "joni"},
        "certainty": "state",
    }
