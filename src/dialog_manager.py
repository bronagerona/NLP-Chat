"""Dialog Manager untuk konteks percakapan sederhana per sesi."""

from collections.abc import Mapping
from copy import deepcopy


_BATAS_RIWAYAT = 10


def konteks_baru():
    """Buat konteks kosong untuk satu sesi percakapan."""
    return {
        "giliran": 0,
        "riwayat": [],
        "rujukan_aktif": None,
        "topik_aktif": None,
        "intent_terakhir": None,
        "fakta": [],
    }


def reset_konteks(konteks=None):
    """Reset seluruh konteks sesi; menerima konteks lama secara opsional."""
    if konteks is not None and not isinstance(konteks, Mapping):
        raise TypeError("Konteks harus berupa mapping atau None.")
    return konteks_baru()


def _validasi(konteks, hasil_semantik, intent):
    if not isinstance(konteks, Mapping):
        raise TypeError("Konteks dialog harus berupa mapping.")
    if hasil_semantik is not None and not isinstance(hasil_semantik, Mapping):
        raise TypeError("Hasil semantik harus berupa mapping atau None.")
    if intent is not None and not isinstance(intent, str):
        raise TypeError("Intent harus berupa string atau None.")
    if not isinstance(konteks.get("giliran"), int) or konteks["giliran"] < 0:
        raise ValueError("Nomor giliran pada konteks tidak valid.")
    if not isinstance(konteks.get("riwayat", []), list):
        raise TypeError("Riwayat konteks harus berupa list.")


def _entitas_eksplisit(peran):
    if not isinstance(peran, Mapping):
        return None
    if peran.get("jenis") != "entitas_nominal":
        return None
    lemma = peran.get("lemma", [])
    kata = peran.get("kata", [])
    if not lemma or not kata:
        return None
    return {"lemma": list(lemma), "kata": list(kata)}


def _salin_makna(makna):
    if makna is None:
        return None
    # Frame semantik proyek hanya berisi struktur list/dict dan nilai primitif.
    if not isinstance(makna, Mapping):
        raise TypeError("Frame makna harus berupa mapping atau None.")
    hasil = {}
    for kunci, nilai in makna.items():
        if isinstance(nilai, dict):
            hasil[kunci] = dict(nilai)
        elif isinstance(nilai, list):
            hasil[kunci] = [dict(item) if isinstance(item, dict) else item for item in nilai]
        else:
            hasil[kunci] = nilai
    return hasil


def _fakta_dari_pernyataan(makna, status_semantik, teks, giliran, speaker_id):
    """Simpan klaim deklaratif yang aman sebagai fakta ber-provenance."""
    if status_semantik != "lengkap" or not isinstance(makna, Mapping):
        return None
    if makna.get("jenis") != "pernyataan":
        return None
    predikat = makna.get("predikat")
    if not isinstance(predikat, Mapping) or not predikat.get("lemma"):
        return None
    if predikat.get("polaritas") != "positif" or predikat.get("negasi"):
        return None
    for nama in ("pelaku", "objek", "pelengkap"):
        peran = makna.get(nama)
        if isinstance(peran, Mapping) and peran.get("jenis") == "rujukan_pronominal":
            lemmas = peran.get("lemma", [])
            deiktis_pembicara = (
                isinstance(lemmas, list)
                and len(lemmas) == 1
                and lemmas[0] in {"aku", "saya"}
                and isinstance(speaker_id, str)
                and bool(speaker_id.strip())
            )
            if (
                peran.get("status_rujukan") != "terselesaikan_dari_konteks"
                and not deiktis_pembicara
            ):
                return None
    adjuncts = []
    for unsur in makna.get("keterangan", []):
        if not isinstance(unsur, Mapping):
            continue
        jenis = unsur.get("jenis")
        relasi = {"tempat": "lokasi"}.get(jenis, jenis)
        adjuncts.append({"relation": relasi, "value": deepcopy(dict(unsur))})
    return {
        "fact_id": "turn-" + str(giliran),
        "proposition": {
            "subject": deepcopy(makna.get("pelaku")),
            "predicate": deepcopy(dict(predikat)),
            "object": deepcopy(makna.get("objek")),
            "complement": deepcopy(makna.get("pelengkap")),
            "adjuncts": adjuncts,
        },
        "provenance": {
            "source": "klaim_pembicara",
            "speaker_id": speaker_id,
            "turn": giliran,
            "text": teks,
        },
        "certainty": "dinyatakan_pembicara",
    }


def kelola_dialog(konteks, teks, hasil_semantik=None, intent=None, speaker_id="pengguna"):
    """Perbarui konteks dari satu giliran dan tautkan rujukan yang jelas.

    Fungsi ini tidak menghasilkan kalimat balasan dan tidak menebak referen.
    Rujukan pronominal hanya diselesaikan dari subjek tunggal pada giliran
    sebelumnya; kesinambungan rantai pronomina diperbarui per giliran.
    """
    if not isinstance(teks, str):
        raise TypeError("Teks giliran harus berupa string.")
    if not isinstance(speaker_id, str) or not speaker_id.strip():
        raise ValueError("Identitas pembicara harus berupa string non-kosong.")
    _validasi(konteks, hasil_semantik, intent)

    baru = konteks_baru()
    baru["giliran"] = konteks["giliran"]
    baru["riwayat"] = list(konteks.get("riwayat", []))[-_BATAS_RIWAYAT:]
    fakta_lama = list(konteks.get("fakta", []))
    rujukan_sebelumnya = konteks.get("rujukan_aktif")
    baru["rujukan_aktif"] = None
    topik_sebelumnya = konteks.get("topik_aktif")
    baru["topik_aktif"] = None
    baru["intent_terakhir"] = konteks.get("intent_terakhir")

    nomor = baru["giliran"] + 1
    makna = _salin_makna(hasil_semantik.get("makna") if hasil_semantik else None)
    status_semantik = hasil_semantik.get("status") if hasil_semantik else None
    rujukan_diselesaikan = []
    predikat_sekarang = makna.get("predikat") if isinstance(makna, Mapping) else None
    ada_predikat_sekarang = (
        isinstance(predikat_sekarang, Mapping)
        and bool(predikat_sekarang.get("lemma"))
    )
    pertanyaan_eliptis = (
        isinstance(makna, Mapping)
        and makna.get("jenis") == "pertanyaan"
        and not ada_predikat_sekarang
    )
    konteks_terkait = None
    if pertanyaan_eliptis and (topik_sebelumnya or rujukan_sebelumnya):
        konteks_terkait = {
            "topik": list(topik_sebelumnya) if topik_sebelumnya else None,
            "pelaku": dict(rujukan_sebelumnya["entitas"]) if rujukan_sebelumnya else None,
            "dari_giliran": (
                rujukan_sebelumnya["giliran"] if rujukan_sebelumnya else nomor - 1
            ),
        }

    if pertanyaan_eliptis:
        # Pertanyaan eliptis hanya mewarisi konteks dari giliran tepat sebelumnya.
        baru["rujukan_aktif"] = rujukan_sebelumnya
        baru["topik_aktif"] = list(topik_sebelumnya) if topik_sebelumnya else None

    if isinstance(makna, dict):
        pelaku = makna.get("pelaku")
        objek = makna.get("objek")
        peran_pronominal = [
            (nama, peran)
            for nama, peran in (("pelaku", pelaku), ("objek", objek))
            if isinstance(peran, Mapping) and peran.get("jenis") == "rujukan_pronominal"
        ]

        # Hanya satu pronomina per giliran yang boleh memakai satu kandidat
        # aktif dari giliran tepat sebelumnya. Dua pronomina sekaligus tidak
        # dapat dipasangkan dengan aman ke satu referen.
        if len(peran_pronominal) == 1 and rujukan_sebelumnya:
            nama, peran = peran_pronominal[0]
            if rujukan_sebelumnya.get("giliran") < nomor:
                acuan = rujukan_sebelumnya["entitas"]
                peran["rujukan"] = {
                    "lemma": list(acuan["lemma"]),
                    "kata": list(acuan["kata"]),
                    "dari_giliran": rujukan_sebelumnya["giliran"],
                }
                peran["status_rujukan"] = "terselesaikan_dari_konteks"
                rujukan_diselesaikan.append(nama)

        for _, peran in peran_pronominal:
            peran.setdefault("status_rujukan", "belum_ditentukan")

        # Simpan referen untuk giliran berikutnya hanya bila giliran ini
        # memuat tepat satu mention nominal/pronominal yang dapat ditentukan.
        mention = []
        for peran in (pelaku, objek):
            eksplisit = _entitas_eksplisit(peran)
            if eksplisit is not None:
                mention.append(eksplisit)
            elif isinstance(peran, Mapping) and peran.get("jenis") == "rujukan_pronominal":
                rujukan = peran.get("rujukan")
                if peran.get("status_rujukan") == "terselesaikan_dari_konteks" and isinstance(rujukan, Mapping):
                    mention.append({
                        "lemma": list(rujukan.get("lemma", [])),
                        "kata": list(rujukan.get("kata", [])),
                    })
                else:
                    mention.append(None)

        if len(mention) == 1 and mention[0] is not None:
            baru["rujukan_aktif"] = {
                "entitas": mention[0],
                "giliran": nomor,
            }
        # Semua kondisi lain memutus kandidat aktif. Referen tidak boleh
        # melompati giliran tanpa satu mention yang mendukung kesinambungannya.
        predikat = makna.get("predikat")
        if isinstance(predikat, Mapping) and predikat.get("lemma"):
            baru["topik_aktif"] = list(predikat["lemma"])

    baru["giliran"] = nomor
    baru["intent_terakhir"] = intent
    entri = {
        "giliran": nomor,
        "teks": teks,
        "intent": intent,
        "status_semantik": status_semantik,
    }
    baru["riwayat"].append(entri)
    baru["riwayat"] = baru["riwayat"][-_BATAS_RIWAYAT:]

    fakta_baru = _fakta_dari_pernyataan(makna, status_semantik, teks, nomor, speaker_id)
    fakta_aktif = [
        fakta for fakta in fakta_lama
        if isinstance(fakta, Mapping)
        and isinstance(fakta.get("provenance"), Mapping)
        and isinstance(fakta["provenance"].get("turn"), int)
        and fakta["provenance"]["turn"] >= nomor - _BATAS_RIWAYAT + 1
    ]
    if fakta_baru is not None:
        fakta_aktif.append(fakta_baru)
    baru["fakta"] = fakta_aktif

    if hasil_semantik is None or status_semantik == "tidak_tersedia":
        status_dialog = "konteks_diperbarui_tanpa_makna"
    elif status_semantik == "sebagian":
        status_dialog = "perlu_klarifikasi"
    else:
        status_dialog = "konteks_diperbarui"

    return {
        "konteks": baru,
        "giliran": nomor,
        "status": status_dialog,
        "makna": makna,
        "rujukan_diselesaikan": rujukan_diselesaikan,
        "topik_aktif": baru["topik_aktif"],
        "konteks_terkait": konteks_terkait,
        "fakta_tersedia": deepcopy(baru["fakta"]),
    }
