"""Dialog Manager untuk konteks percakapan sederhana per sesi."""

from collections.abc import Mapping
from copy import deepcopy

from src.dialog_relation import analisis_relasi_antargiliran, frame_relasi_dari_semantik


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


def _fakta_dari_pernyataan(
    makna, status_semantik, teks, giliran, speaker_id,
    fact_id=None, event=None,
):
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
    for nama in ("pelaku", "objek", "pelengkap", "penerima"):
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
            terikat_peserta = (
                isinstance(peran.get("participant_id"), str)
                and bool(peran["participant_id"].strip())
            )
            if (
                peran.get("status_rujukan") != "terselesaikan_dari_konteks"
                and not deiktis_pembicara
                and not terikat_peserta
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
        "fact_id": fact_id or ("turn-" + str(giliran)),
        "proposition": {
            "subject": deepcopy(makna.get("pelaku")),
            "predicate": deepcopy(dict(predikat)),
            "object": deepcopy(makna.get("objek")),
            "complement": deepcopy(makna.get("pelengkap")),
            "recipient": deepcopy(makna.get("penerima")),
            "adjuncts": adjuncts,
        },
        "provenance": {
            "source": "klaim_pembicara",
            "speaker_id": speaker_id,
            "turn": giliran,
            "text": teks,
        },
        "certainty": "dinyatakan_pembicara",
        **({"event": deepcopy(dict(event))} if isinstance(event, Mapping) else {}),
    }


def _validasi_fakta_karakter(fakta_karakter):
    """Validasi fakta eksternal yang disuplai pemanggil untuk giliran saat ini."""
    if fakta_karakter is None:
        return []
    if not isinstance(fakta_karakter, list):
        raise TypeError("fakta_karakter harus berupa list atau None.")
    hasil = []
    ids = set()
    for indeks, fakta in enumerate(fakta_karakter):
        if not isinstance(fakta, Mapping):
            raise TypeError("Setiap fakta karakter harus berupa mapping.")
        fact_id = fakta.get("fact_id")
        proposition = fakta.get("proposition")
        provenance = fakta.get("provenance")
        certainty = fakta.get("certainty")
        if not isinstance(fact_id, str) or not fact_id.strip():
            raise ValueError("Setiap fakta karakter wajib memiliki fact_id.")
        if fact_id in ids:
            raise ValueError("fact_id fakta karakter tidak boleh duplikat.")
        if not isinstance(proposition, Mapping):
            raise ValueError("Setiap fakta karakter wajib memiliki proposition.")
        if (
            not isinstance(provenance, Mapping)
            or not isinstance(provenance.get("source"), str)
            or not provenance["source"].strip()
        ):
            raise ValueError("Fakta karakter wajib memiliki provenance.source.")
        if not isinstance(certainty, str) or not certainty.strip():
            raise ValueError("Setiap fakta karakter wajib memiliki certainty.")
        salinan = deepcopy(dict(fakta))
        ids.add(fact_id)
        hasil.append(salinan)
    return hasil


def kelola_dialog(
    konteks, teks, hasil_semantik=None, intent=None, speaker_id="pengguna",
    addressee_id=None, fakta_karakter=None, parser_status=None,
):
    """Perbarui konteks dari satu giliran dan tautkan rujukan yang jelas.

    Fungsi ini tidak menghasilkan kalimat balasan dan tidak menebak referen.
    Rujukan pronominal hanya diselesaikan dari subjek tunggal pada giliran
    sebelumnya; kesinambungan rantai pronomina diperbarui per giliran.
    """
    if not isinstance(teks, str):
        raise TypeError("Teks giliran harus berupa string.")
    if not isinstance(speaker_id, str) or not speaker_id.strip():
        raise ValueError("Identitas pembicara harus berupa string non-kosong.")
    if addressee_id is not None and (
        not isinstance(addressee_id, str) or not addressee_id.strip()
    ):
        raise ValueError("Identitas lawan bicara harus berupa string non-kosong atau None.")
    if addressee_id == speaker_id:
        raise ValueError("Identitas pembicara dan lawan bicara harus berbeda.")
    fakta_eksternal = _validasi_fakta_karakter(fakta_karakter)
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
    frame_relasi = frame_relasi_dari_semantik(
        hasil_semantik, parser_status, 
        hasil_semantik.get("jenis_kalimat") if isinstance(hasil_semantik, Mapping) else None,
    )
    giliran_sebelumnya = baru["riwayat"][-1] if baru["riwayat"] else None
    relasi_sebelumnya = (
        analisis_relasi_antargiliran(
            giliran_sebelumnya.get("frame_relasi"), frame_relasi
        )
        if isinstance(giliran_sebelumnya, Mapping)
        and isinstance(giliran_sebelumnya.get("frame_relasi"), Mapping)
        else {
            "status": "insufficient_evidence",
            "candidates": [],
            "evidence": [],
        }
    )
    if isinstance(makna, dict):
        for nama in ("pelaku", "objek", "pelengkap", "penerima"):
            peran = makna.get(nama)
            if not isinstance(peran, dict):
                continue
            lemmas = peran.get("lemma", [])
            if lemmas in (["aku"], ["saya"]):
                peran["participant_id"] = speaker_id
                peran["status_rujukan"] = "terselesaikan_dari_identitas"
            elif lemmas in (["kamu"], ["anda"], ["engkau"], ["kau"]) and addressee_id is not None:
                peran["participant_id"] = addressee_id
                peran["status_rujukan"] = "terselesaikan_dari_identitas"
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
            if (
                isinstance(peran, Mapping)
                and peran.get("jenis") == "rujukan_pronominal"
                and not peran.get("participant_id")
            )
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
        "speaker_id": speaker_id,
        "addressee_id": addressee_id,
        "frame_relasi": frame_relasi,
    }
    baru["riwayat"].append(entri)
    baru["riwayat"] = baru["riwayat"][-_BATAS_RIWAYAT:]

    fakta_baru = []
    if (
        status_semantik == "lengkap"
        and isinstance(makna, Mapping)
        and makna.get("jenis") == "hubungan_antarklausa"
    ):
        hubungan = makna.get("hubungan", [])
        # Hanya klausa dalam hubungan urutan waktu yang dapat dipastikan
        # sebagai kejadian terpisah dan berurutan. Hubungan pilihan/syarat
        # tidak boleh diubah menjadi fakta yang seolah-olah semuanya terjadi.
        if (
            isinstance(hubungan, list)
            and len(hubungan) == 2
            and hubungan[0].get("hubungan") in {"sebab", "akibat"}
            and hubungan[1].get("hubungan") == "utama"
            and all(
                isinstance(klausa, Mapping)
                and isinstance(klausa.get("makna"), Mapping)
                for klausa in hubungan
            )
        ):
            # Ikat pronomina deiktis pada klausa utama ke identitas peserta
            # sebelum fakta disimpan. Tanpa participant_id, Answer Tool tidak
            # dapat mencocokkan "aku" pada pertanyaan dengan fakta pembicara.
            makna_utama = hubungan[0]["makna"]
            for nama_peran in ("pelaku", "objek", "pelengkap"):
                peran = makna_utama.get(nama_peran)
                if not isinstance(peran, dict):
                    continue
                lemmas = peran.get("lemma", [])
                if lemmas in (["aku"], ["saya"]) and speaker_id is not None:
                    peran["participant_id"] = speaker_id
                    peran["status_rujukan"] = "terselesaikan_dari_identitas"
                elif (
                    lemmas in (["kamu"], ["anda"], ["engkau"], ["kau"])
                    and addressee_id is not None
                ):
                    peran["participant_id"] = addressee_id
                    peran["status_rujukan"] = "terselesaikan_dari_identitas"

            # Relasi ditautkan ke klausa pertama: "karena" menyimpan
            # alasan bagi kejadian utama, sedangkan "jadi" menyimpan akibat
            # dari klausa sebab. Arah relasi tidak dibalik.
            fakta = _fakta_dari_pernyataan(
                makna_utama, "lengkap", teks, nomor, speaker_id
            )
            if fakta is not None:
                fakta["proposition"]["adjuncts"].append({
                    "relation": (
                        "alasan" if hubungan[0].get("hubungan") == "sebab"
                        else "akibat"
                    ),
                    "value": deepcopy(hubungan[1]["makna"]),
                })
                fakta_baru.append(fakta)
        elif (
            isinstance(hubungan, list)
            and len(hubungan) >= 2
            and hubungan[0].get("hubungan") == "urutan_waktu"
            and hubungan[1].get("hubungan") == "utama"
            and all(
                isinstance(klausa, Mapping)
                and isinstance(klausa.get("makna"), Mapping)
                for klausa in hubungan
            )
        ):
            for indeks, klausa in enumerate(hubungan, start=1):
                makna_klausa = klausa["makna"]
                for nama_peran in ("pelaku", "objek", "pelengkap"):
                    peran_klausa = makna_klausa.get(nama_peran)
                    if not isinstance(peran_klausa, dict):
                        continue
                    lemmas_klausa = peran_klausa.get("lemma", [])
                    if lemmas_klausa in (["aku"], ["saya"]):
                        peran_klausa["participant_id"] = speaker_id
                        peran_klausa["status_rujukan"] = "terselesaikan_dari_identitas"
                    elif (
                        lemmas_klausa in (["kamu"], ["anda"], ["engkau"], ["kau"])
                        and addressee_id is not None
                    ):
                        peran_klausa["participant_id"] = addressee_id
                        peran_klausa["status_rujukan"] = "terselesaikan_dari_identitas"
                fakta = _fakta_dari_pernyataan(
                    makna_klausa, "lengkap", teks, nomor, speaker_id,
                    fact_id=f"turn-{nomor}-event-{indeks}",
                    event={
                        "sequence": indeks,
                        "relation_to_previous": (
                            hubungan[0].get("hubungan") if indeks > 1 else None
                        ),
                        "conjunction": (
                            hubungan[0].get("konjungsi") if indeks > 1 else None
                        ),
                    },
                )
                if fakta is not None:
                    fakta_baru.append(fakta)
    else:
        fakta = _fakta_dari_pernyataan(
            makna, status_semantik, teks, nomor, speaker_id
        )
        if fakta is not None:
            fakta_baru.append(fakta)

    fakta_aktif = [
        fakta for fakta in fakta_lama
        if isinstance(fakta, Mapping)
        and isinstance(fakta.get("provenance"), Mapping)
        and isinstance(fakta["provenance"].get("turn"), int)
        and fakta["provenance"]["turn"] >= nomor - _BATAS_RIWAYAT + 1
    ]

    # "Apa akibatnya?" hanya boleh mengacu pada satu fakta ber-relasi
    # akibat dari giliran tepat sebelumnya. Tidak melompat ke topik lama.
    if (
        isinstance(makna, dict)
        and makna.get("jenis") == "pertanyaan"
        and makna.get("target_pertanyaan") == "akibat"
        and makna.get("eliptis") is True
    ):
        kandidat_akibat = []
        for fakta in fakta_lama:
            provenance = fakta.get("provenance") if isinstance(fakta, Mapping) else None
            proposition = fakta.get("proposition") if isinstance(fakta, Mapping) else None
            if (
                not isinstance(provenance, Mapping)
                or provenance.get("turn") != nomor - 1
                or not isinstance(proposition, Mapping)
            ):
                continue
            predikat_fakta = proposition.get("predicate")
            subjek_fakta = proposition.get("subject")
            adjuncts = proposition.get("adjuncts", [])
            punya_akibat = (
                isinstance(adjuncts, list)
                and any(
                    isinstance(adjunct, Mapping)
                    and adjunct.get("relation") == "akibat"
                    and isinstance(adjunct.get("value"), Mapping)
                    for adjunct in adjuncts
                )
            )
            if (
                punya_akibat
                and isinstance(predikat_fakta, Mapping)
                and predikat_fakta.get("lemma")
                and isinstance(subjek_fakta, Mapping)
            ):
                kandidat_akibat.append(fakta)

        if len(kandidat_akibat) == 1:
            fakta_acuan = kandidat_akibat[0]
            proposition = fakta_acuan["proposition"]
            makna["pelaku"] = deepcopy(proposition.get("subject"))
            makna["predikat"] = deepcopy(proposition.get("predicate"))
            makna["objek"] = deepcopy(proposition.get("object"))
            makna["pelengkap"] = deepcopy(proposition.get("complement"))
            makna["fact_id_acuan"] = fakta_acuan.get("fact_id")
            makna["resolusi_akibat"] = {
                "status": "terikat_konteks",
                "fact_id": fakta_acuan.get("fact_id"),
                "dari_giliran": nomor - 1,
            }
        else:
            makna["resolusi_akibat"] = {
                "status": "ambigu" if kandidat_akibat else "tidak_ditemukan",
                "candidate_fact_ids": [
                    fakta.get("fact_id") for fakta in kandidat_akibat
                ],
                "dari_giliran": nomor - 1,
            }

    fakta_aktif.extend(fakta_baru)
    baru["fakta"] = fakta_aktif

    if hasil_semantik is None or status_semantik == "tidak_tersedia":
        status_dialog = "konteks_diperbarui_tanpa_makna"
    elif status_semantik == "sebagian":
        status_dialog = "perlu_klarifikasi"
    else:
        status_dialog = "konteks_diperbarui"

    fakta_tersedia = deepcopy(baru["fakta"])
    id_fakta_percakapan = {fakta.get("fact_id") for fakta in fakta_tersedia}
    if any(fakta["fact_id"] in id_fakta_percakapan for fakta in fakta_eksternal):
        raise ValueError("fact_id fakta eksternal tidak boleh bertabrakan dengan fakta percakapan.")
    fakta_tersedia.extend(fakta_eksternal)

    return {
        "konteks": baru,
        "giliran": nomor,
        "status": status_dialog,
        "makna": makna,
        "rujukan_diselesaikan": rujukan_diselesaikan,
        "topik_aktif": baru["topik_aktif"],
        "konteks_terkait": konteks_terkait,
        "fakta_tersedia": fakta_tersedia,
        "relasi_dengan_giliran_sebelumnya": relasi_sebelumnya,
    }
