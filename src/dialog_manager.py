"""Dialog Manager untuk konteks percakapan sederhana per sesi."""

from collections.abc import Mapping


_BATAS_RIWAYAT = 10


def konteks_baru():
    """Buat konteks kosong untuk satu sesi percakapan."""
    return {
        "giliran": 0,
        "riwayat": [],
        "rujukan_aktif": None,
        "topik_aktif": None,
        "intent_terakhir": None,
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


def kelola_dialog(konteks, teks, hasil_semantik=None, intent=None):
    """Perbarui konteks dari satu giliran dan tautkan rujukan yang jelas.

    Fungsi ini tidak menghasilkan kalimat balasan dan tidak menebak referen.
    Rujukan pronominal hanya diselesaikan bila ada satu subjek nominal eksplisit
    dari giliran sebelumnya.
    """
    if not isinstance(teks, str):
        raise TypeError("Teks giliran harus berupa string.")
    _validasi(konteks, hasil_semantik, intent)

    baru = konteks_baru()
    baru["giliran"] = konteks["giliran"]
    baru["riwayat"] = list(konteks.get("riwayat", []))[-_BATAS_RIWAYAT:]
    baru["rujukan_aktif"] = konteks.get("rujukan_aktif")
    baru["topik_aktif"] = konteks.get("topik_aktif")
    baru["intent_terakhir"] = konteks.get("intent_terakhir")

    nomor = baru["giliran"] + 1
    konteks_terkait = None
    if intent == "pertanyaan" and (baru.get("topik_aktif") or baru.get("rujukan_aktif")):
        konteks_terkait = {
            "topik": list(baru["topik_aktif"]) if baru.get("topik_aktif") else None,
            "pelaku": dict(baru["rujukan_aktif"]["entitas"]) if baru.get("rujukan_aktif") else None,
            "dari_giliran": (
                baru["rujukan_aktif"]["giliran"] if baru.get("rujukan_aktif") else nomor - 1
            ),
        }
    makna = _salin_makna(hasil_semantik.get("makna") if hasil_semantik else None)
    status_semantik = hasil_semantik.get("status") if hasil_semantik else None
    rujukan_diselesaikan = []

    if isinstance(makna, dict):
        pelaku = makna.get("pelaku")
        if isinstance(pelaku, Mapping) and pelaku.get("jenis") == "rujukan_pronominal":
            pelaku.setdefault("status_rujukan", "belum_ditentukan")
            acuan = baru.get("rujukan_aktif")
            if acuan and acuan.get("giliran") < nomor:
                pelaku["rujukan"] = {
                    "lemma": list(acuan["entitas"]["lemma"]),
                    "kata": list(acuan["entitas"]["kata"]),
                    "dari_giliran": acuan["giliran"],
                }
                pelaku["status_rujukan"] = "terselesaikan_dari_konteks"
                rujukan_diselesaikan.append("pelaku")
        objek = makna.get("objek")
        if isinstance(objek, Mapping) and objek.get("jenis") == "rujukan_pronominal":
            # Objek pronominal tidak dipetakan ke subjek sebelumnya secara otomatis:
            # relasi tersebut belum cukup aman dalam cakupan awal.
            objek["status_rujukan"] = "belum_ditentukan"

        pelaku_eksplisit = _entitas_eksplisit(makna.get("pelaku"))
        objek_eksplisit = _entitas_eksplícito(makna.get("objek"))
        if pelaku_eksplisit:
            # Jika klausa menyebut subjek dan objek nominal, keduanya dapat
            # menjadi kandidat wacana. Tanpa informasi tambahan, "dia" tidak
            # boleh dipaksakan ke salah satunya.
            if objek_eksplisit:
                baru["rujukan_aktif"] = None
            else:
                baru["rujukan_aktif"] = {
                    "entitas": pelaku_eksplisit,
                    "giliran": nomor,
                }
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
    }
