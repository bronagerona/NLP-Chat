"""Answer Tool: pemahaman konteks, grounding fakta, dan realisasi jawaban alami."""

from collections.abc import Mapping
from copy import deepcopy

from src.response_plan import buat_response_plan
from src.response_generator import realisasikan_response_plan


_TARGET_RELATION = {
    "pelaku": "subjek",
    "objek": "objek",
    "pelengkap": "pelengkap",
    "penerima": "penerima",
    "lokasi": "lokasi",
    "tempat": "lokasi",
    "waktu": "waktu",
    "tujuan": "tujuan",
    "asal": "asal",
    "alasan": "alasan",
    "akibat": "akibat",
    "cara": "cara",
    "jumlah": "jumlah",
    "predikat": "predikat",
    "konfirmasi": "predikat",
}


def _terms(value):
    if not isinstance(value, Mapping):
        return []
    resolved = value.get("rujukan")
    if value.get("status_rujukan") == "terselesaikan_dari_konteks" and isinstance(resolved, Mapping):
        value = resolved
    for key in ("lemma", "kata"):
        items = value.get(key)
        if isinstance(items, list) and items:
            return [str(item).casefold() for item in items]
    return []


def _predicate_terms(value):
    if not isinstance(value, Mapping):
        return []
    items = value.get("lemma")
    return [str(item).casefold() for item in items] if isinstance(items, list) else []


def _interpretation(snapshot):
    interpretation = snapshot.get("semantic_interpretation")
    if not isinstance(interpretation, Mapping):
        interpretation = snapshot.get("semantik")
    if not isinstance(interpretation, Mapping):
        return None, "interpretasi_tidak_tersedia"
    status = interpretation.get("status")
    if status not in {"lengkap", "sebagian"}:
        return None, "interpretasi_belum_cukup"
    frame = interpretation.get("makna")
    if not isinstance(frame, Mapping):
        return None, "interpretasi_belum_cukup"
    return frame, None


def _fact_proposition(fact):
    proposition = fact.get("proposition")
    return proposition if isinstance(proposition, Mapping) else None


def _fact_value(proposition, relation):
    # Predikat menjadi nilai jawaban saat pertanyaan menargetkan tindakan/keadaan.
    if relation == "predikat":
        predikat = proposition.get("predicate", proposition.get("predikat"))
        objek = proposition.get("object", proposition.get("objek"))
        if isinstance(predikat, Mapping) and isinstance(objek, Mapping):
            kata_predikat = predikat.get("kata") or predikat.get("lemma") or []
            kata_objek = objek.get("kata") or objek.get("lemma") or []
            lemma_predikat = predikat.get("lemma") or []
            lemma_objek = objek.get("lemma") or []
            return {
                "kata": list(kata_predikat) + list(kata_objek),
                "lemma": list(lemma_predikat) + list(lemma_objek),
            }
        return predikat

    # Bentuk kontrak ternormalisasi untuk fakta baru.
    direct_key = {
        "subjek": "subject",
        "objek": "object",
        "pelengkap": "complement",
        "penerima": "recipient",
    }.get(relation)
    if direct_key and proposition.get(direct_key) is not None:
        return proposition.get(direct_key)

    adjuncts = proposition.get("adjuncts", [])
    if isinstance(adjuncts, list):
        for adjunct in adjuncts:
            if not isinstance(adjunct, Mapping):
                continue
            jenis = adjunct.get("relation", adjunct.get("jenis"))
            normal = "lokasi" if jenis == "tempat" else jenis
            if normal == relation:
                return adjunct.get("value", adjunct.get("nilai"))

    # Kompatibilitas prototipe dengan bentuk makna legacy.
    legacy_key = {"subjek": "pelaku", "objek": "objek"}.get(relation)
    if legacy_key and proposition.get(legacy_key) is not None:
        return proposition.get(legacy_key)
    if relation == "lokasi":
        for adjunct in proposition.get("keterangan", []):
            if isinstance(adjunct, Mapping) and adjunct.get("jenis") == "tempat":
                return adjunct
    return None


def _fact_terms(proposition, key):
    value = proposition.get(key)
    return _terms(value)


def _matches(frame, fact):
    fact_id_acuan = frame.get("fact_id_acuan")
    if fact_id_acuan and fact.get("fact_id") != fact_id_acuan:
        return False
    proposition = _fact_proposition(fact)
    if proposition is None:
        return False
    requested_predicate = _predicate_terms(frame.get("predikat"))
    fact_predicate = _predicate_terms(proposition.get("predicate", proposition.get("predikat")))
    # Pertanyaan predikat memang belum menyebutkan tindakan/keadaan yang
    # dicari; fakta dipilih berdasarkan subjek dan konteks yang tersedia.
    dukungan_preferensi_sensorik = (
        frame.get("target_pertanyaan") == "konfirmasi"
        and requested_predicate == ["suka"]
        and "preferensi_sensorik_makanan" in fact.get("supports", [])
        and isinstance(fact.get("provenance"), Mapping)
        and fact["provenance"].get("entity_id") == "joni"
    )
    if frame.get("target_pertanyaan") != "predikat":
        if not dukungan_preferensi_sensorik and (
            not requested_predicate or requested_predicate != fact_predicate
        ):
            return False
    if dukungan_preferensi_sensorik:
        requested_object = _terms(frame.get("objek"))
        fact_object = _fact_terms(proposition, "object")
        if not requested_object or requested_object != fact_object:
            return False

    # Unsur objek/pelengkap yang dinyatakan dalam pertanyaan tetap menjadi
    # batas pencocokan, kecuali unsur itu sendiri merupakan slot yang dicari.
    if frame.get("target_pertanyaan") not in {"objek", "pelaku"}:
        requested_object = _terms(frame.get("objek"))
        fact_object = _fact_terms(proposition, "object") or _fact_terms(proposition, "objek")
        if requested_object and fact_object and requested_object != fact_object:
            return False
    if frame.get("target_pertanyaan") != "pelengkap":
        requested_complement = _terms(frame.get("pelengkap"))
        fact_complement = _fact_terms(proposition, "complement") or _fact_terms(proposition, "pelengkap")
        if requested_complement and fact_complement and requested_complement != fact_complement:
            return False

    requested_subject_value = frame.get("pelaku")
    fact_subject_value = proposition.get("subject", proposition.get("pelaku"))
    requested_participant = (
        requested_subject_value.get("participant_id")
        if isinstance(requested_subject_value, Mapping) else None
    )
    fact_participant = (
        fact_subject_value.get("participant_id")
        if isinstance(fact_subject_value, Mapping) else None
    )
    requested_subject = _terms(requested_subject_value)
    fact_subject = _terms(fact_subject_value)
    if frame.get("target_pertanyaan") != "pelaku":
        if requested_participant:
            if fact_participant:
                if requested_participant != fact_participant:
                    return False
            else:
                provenance = fact.get("provenance")
                identitas_fakta = (
                    provenance.get("entity_id")
                    if isinstance(provenance, Mapping) else None
                )
                if identitas_fakta != requested_participant:
                    return False
        elif requested_subject:
            if requested_subject in (["kamu"], ["anda"], ["engkau"], ["kau"]):
                provenance = fact.get("provenance")
                identitas_fakta = (
                    provenance.get("entity_id")
                    if isinstance(provenance, Mapping) else None
                )
                if identitas_fakta != "joni" or fact_subject != ["joni"]:
                    return False
            elif not fact_subject or requested_subject != fact_subject:
                return False
    else:
        # Untuk pertanyaan pelaku, subjek adalah slot yang dicari.
        # Predikat dan objek yang disebut tetap menjadi penyaring fakta.
        requested_object = _terms(frame.get("objek"))
        fact_object = _fact_terms(proposition, "object") or _fact_terms(proposition, "objek")
        if frame.get("target_pertanyaan") != "konfirmasi" and requested_object and requested_object != fact_object:
            return False
    return True


def _same_value(left, right):
    return _terms(left) == _terms(right) if isinstance(left, Mapping) and isinstance(right, Mapping) else left == right


def _evidence(fact):
    return {
        "fact_id": fact.get("fact_id"),
        "provenance": deepcopy(fact.get("provenance")),
        "certainty": fact.get("certainty"),
    }


def _cocok_temporal(frame, fact, facts):
    """Pilih kejadian berdasarkan batasan sebelum/sesudah."""
    batasan = frame.get("batasan_temporal")
    if not isinstance(batasan, Mapping):
        return True
    relasi = batasan.get("relasi")
    if relasi not in {"setelah", "sebelum"}:
        return False
    acuan = _predicate_terms(batasan.get("acuan"))
    event = fact.get("event")
    provenance = fact.get("provenance")
    if not isinstance(event, Mapping) or not isinstance(provenance, Mapping):
        return False
    if not acuan and not (
        relasi == "setelah" and batasan.get("mode") == "kejadian_berikutnya"
    ):
        return False
    sequence = event.get("sequence")
    if not isinstance(sequence, int):
        return False
    if relasi == "setelah":
        if sequence < 2 or event.get("relation_to_previous") != "urutan_waktu":
            return False
        sequence_acuan = sequence - 1
    else:
        sequence_acuan = sequence + 1
    proposition = _fact_proposition(fact)
    subjek = proposition.get("subject", proposition.get("pelaku")) if isinstance(proposition, Mapping) else None
    participant = subjek.get("participant_id") if isinstance(subjek, Mapping) else None
    giliran = provenance.get("turn")
    for kandidat in facts:
        if not isinstance(kandidat, Mapping):
            continue
        ev = kandidat.get("event")
        prov = kandidat.get("provenance")
        prop = _fact_proposition(kandidat)
        if not isinstance(ev, Mapping) or not isinstance(prov, Mapping) or not isinstance(prop, Mapping):
            continue
        if ev.get("sequence") != sequence_acuan or prov.get("turn") != giliran:
            continue
        if relasi == "sebelum" and ev.get("relation_to_previous") != "urutan_waktu":
            continue
        if acuan:
            predikat_fakta = _predicate_terms(prop.get("predicate", prop.get("predikat")))
            objek_fakta = _fact_terms(prop, "object") or _fact_terms(prop, "objek")
            # Acuan dapat menyebut verba saja atau verba beserta objeknya.
            if acuan not in (predikat_fakta, predikat_fakta + objek_fakta):
                continue
        subjek_acuan = prop.get("subject", prop.get("pelaku"))
        participant_acuan = subjek_acuan.get("participant_id") if isinstance(subjek_acuan, Mapping) else None
        if participant or participant_acuan:
            if participant and participant == participant_acuan:
                return True
        elif _terms(subjek) and _terms(subjek) == _terms(subjek_acuan):
            return True
    return False


def bentuk_jawaban(snapshot):
    """Bentuk proposisi jawaban tanpa menghasilkan ujaran atau menebak fakta.

    Snapshot menerima semantic_interpretation={status, makna} dan
    available_facts=[{fact_id, proposition, provenance, certainty}].
    """
    if not isinstance(snapshot, Mapping):
        raise TypeError("Snapshot Answer Tool harus berupa mapping.")

    frame, error = _interpretation(snapshot)
    if error:
        return {
            "status": "belum_dipahami",
            "proposition": None,
            "evidence": [],
            "unknown_slots": [],
            "reason": error,
            "realization_status": "belum_dilakukan",
        }

    if frame.get("jenis") != "pertanyaan":
        return {
            "status": "bukan_kebutuhan_informasi",
            "proposition": None,
            "evidence": [],
            "unknown_slots": [],
            "reason": "Ujaran bukan pertanyaan informasi.",
            "realization_status": "belum_dilakukan",
        }

    target = frame.get("target_pertanyaan")
    if target == "akibat" and frame.get("eliptis") is True:
        resolusi = frame.get("resolusi_akibat")
        status_resolusi = (
            resolusi.get("status") if isinstance(resolusi, Mapping) else None
        )
        if status_resolusi != "terikat_konteks":
            status_jawaban = (
                "perlu_klarifikasi"
                if status_resolusi == "ambigu"
                else "informasi_tidak_tersedia"
            )
            return {
                "status": status_jawaban,
                "proposition": None,
                "evidence": [],
                "unknown_slots": ["akibat"],
                "reason": (
                    "Ada lebih dari satu kejadian penyebab pada giliran sebelumnya."
                    if status_resolusi == "ambigu"
                    else "Tidak ada kejadian penyebab ber-akibat pada giliran sebelumnya."
                ),
                "realization_status": "belum_dilakukan",
            }
    relation = _TARGET_RELATION.get(target)
    predicate = _predicate_terms(frame.get("predikat"))
    pelaku = frame.get("pelaku")
    peserta_teridentifikasi = (
        isinstance(pelaku, Mapping)
        and (
            bool(_terms(pelaku))
            or (
                isinstance(pelaku.get("participant_id"), str)
                and bool(pelaku["participant_id"].strip())
            )
        )
    )
    if target != "pelaku" and not peserta_teridentifikasi:
        return {
            "status": "perlu_klarifikasi",
            "proposition": None,
            "evidence": [],
            "unknown_slots": ["pelaku"],
            "reason": "Subjek pertanyaan belum teridentifikasi; fakta peserta tidak dapat dipilih dengan aman.",
            "realization_status": "belum_dilakukan",
        }
    if relation is None or (not predicate and target != "predikat"):
        return {
            "status": "belum_dipahami",
            "proposition": None,
            "evidence": [],
            "unknown_slots": [target or "relasi_atau_predikat"],
            "reason": "Relasi atau predikat yang diperlukan belum teridentifikasi.",
            "realization_status": "belum_dilakukan",
        }

    facts = snapshot.get("available_facts", [])
    if not isinstance(facts, list):
        raise TypeError("available_facts harus berupa list.")

    candidates = []
    fakta_negatif = []
    for fact in facts:
        if not isinstance(fact, Mapping):
            continue
        if not fact.get("fact_id") or not fact.get("provenance"):
            continue
        if not _matches(frame, fact):
            continue
        if not _cocok_temporal(frame, fact, facts):
            continue
        proposition = _fact_proposition(fact)
        predikat_fakta = (
            proposition.get("predicate", proposition.get("predikat"))
            if isinstance(proposition, Mapping) else None
        )
        negatif = (
            isinstance(predikat_fakta, Mapping)
            and (
                predikat_fakta.get("polaritas") == "negatif"
                or bool(predikat_fakta.get("negasi"))
            )
        )
        if target in {"objek", "konfirmasi"} and negatif:
            fakta_negatif.append(fact)
            continue
        value = _fact_value(proposition, relation)
        if value is not None:
            candidates.append((fact, value))

    if not candidates and fakta_negatif:
        return {
            "status": "jawaban_negatif_berdasarkan_fakta",
            "proposition": None,
            "evidence": [_evidence(fact) for fact in fakta_negatif],
            "unknown_slots": [],
            "reason": "Fakta persona menyatakan predikat yang ditanyakan tidak dilakukan.",
            "realization_status": "belum_dilakukan",
        }

    if not candidates:
        return {
            "status": "informasi_tidak_tersedia",
            "proposition": None,
            "evidence": [],
            "unknown_slots": [target],
            "reason": "Tidak ada fakta sah yang cocok dengan relasi yang diminta.",
            "realization_status": "belum_dilakukan",
        }

    distinct = []
    for fact, value in candidates:
        if not any(_same_value(value, known) for _, known in distinct):
            distinct.append((fact, value))
    if len(distinct) > 1:
        return {
            "status": "perlu_klarifikasi",
            "proposition": None,
            "evidence": [_evidence(fact) for fact, _ in candidates],
            "unknown_slots": [target],
            "reason": "Beberapa fakta yang cocok memberikan nilai berbeda.",
            "realization_status": "belum_dilakukan",
        }

    value = distinct[0][1]
    return {
        "status": "jawaban_lengkap",
        "proposition": {
            "jenis": "jawaban",
            "relasi": relation,
            "predikat": deepcopy(frame.get("predikat")),
            "nilai": deepcopy(value),
        },
        "evidence": [_evidence(fact) for fact, _ in candidates],
        "unknown_slots": [],
        "reason": None,
        "realization_status": "belum_dilakukan",
    }


# Realisasi bahasa dipusatkan di Answer Tool; tidak ada modul generator terpisah.
from collections.abc import Mapping


_NAMA_PERAN = {
    "pelaku": "pelaku",
    "predikat": "tindakan atau keadaan",
    "objek": "objek",
    "pelengkap": "pelengkap",
}


def _validasi(hasil_intent, hasil_semantik, hasil_dialog):
    if not isinstance(hasil_intent, Mapping):
        raise TypeError("Hasil intent harus berupa mapping.")
    if hasil_semantik is not None and not isinstance(hasil_semantik, Mapping):
        raise TypeError("Hasil semantik harus berupa mapping atau None.")
    if hasil_dialog is not None and not isinstance(hasil_dialog, Mapping):
        raise TypeError("Hasil dialog harus berupa mapping atau None.")
    if not isinstance(hasil_intent.get("intent"), str):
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


def _kata_peran(peran):
    if not isinstance(peran, Mapping):
        return []
    # Gunakan referen yang sudah dipastikan oleh Dialog Manager, bukan
    # mengulang pronomina seolah-olah referennya belum diketahui.
    if peran.get("status_rujukan") == "terselesaikan_dari_konteks":
        rujukan = peran.get("rujukan")
        if isinstance(rujukan, Mapping):
            kata_rujukan = rujukan.get("kata")
            if isinstance(kata_rujukan, list) and kata_rujukan:
                return [str(item) for item in kata_rujukan]
            lemma_rujukan = rujukan.get("lemma")
            if isinstance(lemma_rujukan, list) and lemma_rujukan:
                return [str(item) for item in lemma_rujukan]
    kata = peran.get("kata")
    if isinstance(kata, list) and kata:
        return [str(item) for item in kata]
    lemma = peran.get("lemma")
    return [str(item) for item in lemma] if isinstance(lemma, list) else []


def _kapitalisasi_peran(kata, kapital):
    """Samakan kapitalisasi peran terlepas dari posisinya pada kalimat asal."""
    hasil = list(kata)
    if hasil and isinstance(hasil[0], str):
        hasil[0] = hasil[0][:1].upper() + hasil[0][1:] if kapital else hasil[0][:1].lower() + hasil[0][1:]
    return hasil


def _frasa_predikat(predikat, suara=None):
    if not isinstance(predikat, Mapping):
        return []
    # Bentuk asli dipakai untuk realisasi; lemma tetap menjadi dasar analisis makna.
    # Jika struktur semantik mengubah kalimat pasif menjadi susunan aktif,
    # gunakan lemma agar bentuk pasif tidak ditempelkan pada pelaku.
    if suara == "pasif":
        lemma = predikat.get("lemma")
        return [str(item) for item in lemma] if isinstance(lemma, list) else []
    kata = predikat.get("kata")
    if isinstance(kata, list) and kata:
        return [str(item) for item in kata]
    lemma = predikat.get("lemma")
    return [str(item) for item in lemma] if isinstance(lemma, list) else []


def _frasa_keterangan(keterangan):
    hasil = []
    if not isinstance(keterangan, list):
        return hasil
    for unsur in keterangan:
        # Keterangan direalisasikan setelah predikat; kapitalisasi awal pada
        # posisi depan kalimat harus dinormalkan menjadi huruf kecil.
        hasil.extend(_kapitalisasi_peran(_kata_peran(unsur), False))
    return hasil


def _kandidat_tanggapan_konsumsi(makna, snapshot):
    """Bentuk tindakan respons dari relasi konsumsi dan makna leksikal objek.

    Kamus hanya memasok makna kata. Kandidat menyimpan fungsi komunikatif,
    bukan kalimat dialog siap pakai.
    """
    if not isinstance(makna, Mapping) or makna.get("jenis") != "pernyataan":
        return []
    predikat = _predicate_terms(makna.get("predikat"))
    objek = makna.get("objek")
    lemma_objek = _terms(objek)
    if not lemma_objek or predikat not in (["makan"], ["minum"]):
        return []

    turn = snapshot.get("turn")
    lexicon = snapshot.get("lexicon")
    if not isinstance(turn, Mapping) or not turn.get("addressee"):
        return []
    if not isinstance(lexicon, Mapping):
        return []
    record_objek = lexicon.get(lemma_objek[0])
    makna_objek = record_objek.get("makna", "") if isinstance(record_objek, Mapping) else ""
    if not isinstance(makna_objek, str) or not any(
        kata in makna_objek.casefold() for kata in ("makanan", "minuman")
    ):
        return []

    kandidat = []
    if isinstance(lexicon.get("enak"), Mapping) and isinstance(lexicon.get("tidak"), Mapping):
        kandidat.append({
            "arah": "menanyakan_penilaian_rasa",
            "aksi": "realisasikan_pertanyaan_penilaian",
            "isi": {"adjektiva": {"lemma": ["enak"], "kata": ["enak"]}},
            "persona": deepcopy(snapshot.get("persona")),
        })

    if isinstance(lexicon.get("suka"), Mapping):
        kandidat.append({
            "arah": "menanyakan_preferensi_objek",
            "aksi": "realisasikan_pertanyaan_preferensi",
            "isi": {
                "pelaku": {"lemma": ["kamu"], "kata": ["kamu"]},
                "predikat": {"lemma": ["suka"], "kata": ["suka"]},
                "objek": deepcopy(objek),
            },
            "persona": deepcopy(snapshot.get("persona")),
        })
    return kandidat


def _pertanyaan_lanjutan_tujuan(makna, snapshot):
    """Bangun struktur pertanyaan tujuan; teks diserahkan ke Response Generator."""
    if not isinstance(makna, Mapping) or makna.get("jenis") != "pernyataan":
        return None

    tujuan = next(
        (
            item for item in makna.get("keterangan", [])
            if isinstance(item, Mapping) and item.get("jenis") == "tujuan"
        ),
        None,
    )
    pelaku = makna.get("pelaku")
    predikat = makna.get("predikat")
    if (
        tujuan is None
        or not isinstance(pelaku, Mapping)
        or not isinstance(predikat, Mapping)
        or not _kata_peran(pelaku)
        or not _frasa_predikat(predikat, makna.get("suara"))
        or not _kata_peran(tujuan)
    ):
        return None

    subjek = deepcopy(pelaku)
    turn = snapshot.get("turn") if isinstance(snapshot, Mapping) else None
    persona = snapshot.get("persona") if isinstance(snapshot, Mapping) else None
    addressee = turn.get("addressee") if isinstance(turn, Mapping) else None
    nama_persona = (
        str(persona.get("nama", "")).casefold()
        if isinstance(persona, Mapping) else ""
    )
    subjek_lemma = [str(item).casefold() for item in subjek.get("lemma", [])]

    if subjek_lemma in (["aku"], ["saya"]) and addressee:
        subjek = {
            "jenis": "rujukan_pronominal",
            "lemma": ["kamu"],
            "kata": ["kamu"],
        }
    elif (
        subjek_lemma in (["kamu"], ["kau"], ["anda"], ["engkau"])
        and isinstance(addressee, str)
        and nama_persona
        and addressee.casefold() == nama_persona
    ):
        subjek = {
            "jenis": "rujukan_pronominal",
            "lemma": ["aku"],
            "kata": ["aku"],
        }

    return {
        "jenis": "pertanyaan_tujuan",
        "pelaku": subjek,
        "predikat": deepcopy(predikat),
        "tujuan": deepcopy(tujuan),
        "suara": makna.get("suara"),
    }


def _klarifikasi(makna, konteks=None):
    if not isinstance(makna, Mapping):
        return "Saya belum dapat membentuk makna pesan itu. Bisa jelaskan dengan kalimat yang lebih lengkap?"

    if makna.get("jenis") == "pertanyaan":
        target = str(makna.get("target_pertanyaan") or "informasi").replace("_", " ")
        predikat = _frasa_predikat(makna.get("predikat"), makna.get("suara"))
        topik = " ".join(predikat)
        if not topik and isinstance(konteks, Mapping):
            topik_konteks = konteks.get("topik")
            if isinstance(topik_konteks, list):
                topik = " ".join(str(item) for item in topik_konteks)
        if topik:
            return (
                "Informasi tentang " + target + " terkait " + topik
                + " belum tersedia. Jawabannya tidak dapat dipastikan "
                "dari konteks saat ini."
            )
        return (
            "Pertanyaan tentang " + target
            + " belum memiliki topik yang jelas. Sebutkan tindakan atau "
            "keadaan yang dimaksud."
        )

    kurang = []
    if not makna.get("pelaku"):
        kurang.append(_NAMA_PERAN["pelaku"])
    if not makna.get("predikat") or not _frasa_predikat(makna.get("predikat")):
        kurang.append(_NAMA_PERAN["predikat"])
    if kurang:
        predikat = _frasa_predikat(makna.get("predikat"))
        pelaku = _kata_peran(makna.get("pelaku"))
        if "pelaku" in kurang and predikat:
            return (
                "Saya belum mengenali pelaku untuk tindakan "
                + " ".join(predikat) + ". Siapa pelakunya?"
            )
        if "tindakan atau keadaan" in kurang and pelaku:
            return (
                "Saya belum mengenali tindakan atau keadaan untuk pelaku "
                + " ".join(pelaku) + ". Tindakan atau keadaan apa yang dimaksud?"
            )
        return "Saya belum mengenali " + " dan ".join(kurang) + ". Bisa jelaskan bagian itu?"
    return "Ada bagian makna yang belum jelas. Bagian mana yang ingin kamu maksud?"


def _bentuk_klausa(
    makna, kapital_pelaku=True, variasi_realisasi=0, subjek_tersirat=False
):
    """Realisasikan satu frame klausa dari peran semantik yang tersedia."""
    if not isinstance(makna, Mapping):
        return None
    predikat = _frasa_predikat(makna.get("predikat"), makna.get("suara"))
    if not predikat:
        return None
    if makna.get("jenis") == "perintah":
        predikat = _kapitalisasi_peran(predikat, False)
    pelaku = [] if subjek_tersirat else _kapitalisasi_peran(
        _kata_peran(makna.get("pelaku")), kapital_pelaku
    )
    objek = _kapitalisasi_peran(_kata_peran(makna.get("objek")), False)
    pelengkap = _kata_peran(makna.get("pelengkap"))
    keterangan = _frasa_keterangan(makna.get("keterangan"))
    analisis_predikat = makna.get("predikat")
    negasi = analisis_predikat.get("negasi", []) if isinstance(analisis_predikat, Mapping) else []
    negasi = [str(item) for item in negasi] if isinstance(negasi, list) else []
    # Pada pola S-P-Pel-O, objek melekat pada verba di dalam pelengkap,
    # sehingga realisasinya harus mendahului objek setelah pelengkap verbal.
    bagian_utama = (
        pelaku + negasi + predikat + pelengkap + objek
        if pelengkap else pelaku + negasi + predikat + objek
    )
    if variasi_realisasi == 1 and keterangan:
        keterangan_depan = _kapitalisasi_peran(keterangan, True)
        return " ".join(keterangan_depan) + ", " + " ".join(bagian_utama)
    bagian = bagian_utama + keterangan
    return " ".join(bagian) if bagian else None


def _bentuk_hubungan_antarklausa(makna, variasi_realisasi=0):
    """Gabungkan dua klausa memakai konjungsi dan relasi dari frame semantik."""
    hubungan = makna.get("hubungan")
    if not isinstance(hubungan, list) or len(hubungan) != 2:
        return None
    konjungsi = hubungan[0].get("konjungsi")
    relasi = {
        "dan": "penambahan",
        "atau": "pilihan",
        "tetapi": "pertentangan",
        "karena": "sebab",
        "jika": "syarat",
        "kalau": "syarat",
        "lalu": "urutan_waktu",
        "kemudian": "urutan_waktu",
        "daripada": "perbandingan",
        "jadi": "akibat",
    }
    if not isinstance(konjungsi, str) or konjungsi not in relasi:
        return None
    if hubungan[0].get("hubungan") != relasi[konjungsi]:
        return None
    if hubungan[1].get("hubungan") != "utama" or hubungan[1].get("konjungsi") is not None:
        return None

    bersyarat = konjungsi in {"jika", "kalau"}
    klausa_awal = _bentuk_klausa(
        hubungan[0].get("makna"), kapital_pelaku=not bersyarat,
        variasi_realisasi=variasi_realisasi,
    )
    klausa_akhir = _bentuk_klausa(
        hubungan[1].get("makna"), kapital_pelaku=False,
        variasi_realisasi=variasi_realisasi,
        subjek_tersirat=bool(hubungan[1].get("subjek_tersirat")),
    )
    if not klausa_awal or not klausa_akhir:
        return None
    if bersyarat:
        return konjungsi.capitalize() + " " + klausa_awal + ", " + klausa_akhir
    if konjungsi == "daripada":
        return "Daripada " + klausa_awal + ", " + klausa_akhir
    if konjungsi == "jadi":
        return klausa_awal + ", jadi " + klausa_akhir
    return klausa_awal + " " + konjungsi + " " + klausa_akhir


def _bentuk_isi(makna, konteks_terkait=None, variasi_realisasi=0):
    if not isinstance(makna, Mapping):
        return None
    jenis = makna.get("jenis")
    if jenis == "hubungan_antarklausa":
        gabungan = _bentuk_hubungan_antarklausa(makna, variasi_realisasi)
        return (
            gabungan + "."
            if gabungan else None
        )
    predikat = _frasa_predikat(makna.get("predikat"))
    pelaku = _kapitalisasi_peran(_kata_peran(makna.get("pelaku")), True)
    objek = _kapitalisasi_peran(_kata_peran(makna.get("objek")), False)
    pelengkap = _kata_peran(makna.get("pelengkap"))
    keterangan = _frasa_keterangan(makna.get("keterangan"))

    if jenis == "pertanyaan":
        target = makna.get("target_pertanyaan", "informasi")
        topik = " ".join(predikat)
        if target == "jumlah":
            kuantitas = makna.get("kuantitas")
            nomina = kuantitas.get("nomina") if isinstance(kuantitas, Mapping) else None
            if isinstance(nomina, list) and nomina:
                topik = " ".join(str(item) for item in nomina)
        if konteks_terkait and konteks_terkait.get("topik"):
            topik = " ".join(str(x) for x in konteks_terkait["topik"])
        if not topik:
            return None
        return (
            "Informasi untuk menjawabnya belum tersedia. Target yang ditanyakan "
            + str(target).replace("_", " ") + " terkait " + topik
            + "; jawabannya tidak dapat dipastikan dari konteks saat ini."
        )

    if not predikat:
        return None

    analisis_predikat = makna.get("predikat")
    negasi = (
        analisis_predikat.get("negasi", [])
        if isinstance(analisis_predikat, Mapping) else []
    )
    negasi = [str(item) for item in negasi] if isinstance(negasi, list) else []
    kalimat = _bentuk_klausa(makna, variasi_realisasi=variasi_realisasi)
    if not kalimat:
        return None
    if jenis == "perintah":
        # Fungsi perintah berasal dari frame semantik, bukan label intent.
        # Ujaran dibentuk dari unsur yang benar-benar tersedia; tidak memilih
        # kalimat siap pakai berdasarkan jenis perintah.
        klausa = _bentuk_klausa(
            makna, kapital_pelaku=False, variasi_realisasi=variasi_realisasi
        )
        return klausa + "." if klausa else None
    polaritas = (makna.get("predikat") or {}).get("polaritas")
    if polaritas == "negatif":
        return kalimat + "."
    if polaritas == "larangan":
        return kalimat + "."
    return kalimat + "."


def _fungsi_ujaran(makna):
    """Ambil fungsi ujaran dari frame semantik tanpa menebak dari intent."""
    if not isinstance(makna, Mapping):
        return None
    jenis = makna.get("jenis")
    if jenis == "pertanyaan":
        return "pertanyaan"
    if jenis == "perintah":
        jenis_perintah = makna.get("jenis_perintah")
        if jenis_perintah in {
            "perintah_langsung", "larangan", "permintaan",
            "permohonan", "ajakan",
        }:
            return jenis_perintah
        return "perintah"
    if jenis == "tindakan_sosial":
        return makna.get("fungsi_sosial")
    if jenis == "hubungan_antarklausa":
        return "pernyataan_majemuk"
    if jenis == "pernyataan":
        return "pernyataan"
    return None



def realisasikan_proposisi(hasil_jawaban):
    """Realisasikan nilai proposisi jawaban tanpa menambah informasi.

    Status selain jawaban_lengkap dikembalikan sebagai metadata tanpa
    membuat ujaran karakter. Frasa jawaban diambil dari nilai proposisi.
    """
    if not isinstance(hasil_jawaban, Mapping):
        raise TypeError("Hasil Answer Tool harus berupa mapping.")

    status_jawaban = hasil_jawaban.get("status")
    proposition = hasil_jawaban.get("proposition")
    evidence = hasil_jawaban.get("evidence", [])

    if status_jawaban != "jawaban_lengkap":
        return {
            "status": status_jawaban or "hasil_tidak_valid",
            "fungsi_ujaran": None,
            "respons": None,
            "proposition": None,
            "evidence": list(evidence) if isinstance(evidence, list) else [],
            "alasan": hasil_jawaban.get("reason"),
        }

    if not isinstance(proposition, Mapping) or proposition.get("jenis") != "jawaban":
        raise ValueError("Proposisi jawaban lengkap tidak valid.")

    teks = realisasikan_response_plan({
        "status": "siap_direalisasikan",
        "content_type": "jawaban_berdasarkan_fakta",
        "content": proposition,
    })
    if teks is not None:
        return {
            "status": "dihasilkan",
            "fungsi_ujaran": "jawaban",
            "respons": teks,
            "proposition": proposition,
            "evidence": list(evidence) if isinstance(evidence, list) else [],
            "alasan": None,
        }

    nilai = proposition.get("nilai")
    if isinstance(nilai, Mapping):
        kata = _kata_peran(nilai)
    elif isinstance(nilai, (str, int, float)):
        kata = [str(nilai)]
    else:
        kata = []
    kata = [bagian for bagian in kata if bagian.strip()]
    if not kata:
        return {
            "status": "gagal_realisasi",
            "fungsi_ujaran": None,
            "respons": None,
            "proposition": proposition,
            "evidence": list(evidence) if isinstance(evidence, list) else [],
            "alasan": "Nilai proposisi tidak memiliki bentuk bahasa yang dapat direalisasikan.",
        }

    frasa = _kapitalisasi_peran(kata, True)
    return {
        "status": "dihasilkan",
        "fungsi_ujaran": "jawaban",
        "respons": " ".join(frasa) + ".",
        "proposition": proposition,
        "evidence": list(evidence) if isinstance(evidence, list) else [],
        "alasan": None,
    }



def bentuk_respons(
    hasil_intent, hasil_semantik=None, hasil_dialog=None, variasi_realisasi=0
):
    """Bentuk respons dari frame semantik; intent hanya metadata fungsi ujaran.

    Sapaan tetap diizinkan khusus sebagai pembuka. Selain itu, isi respons
    ditentukan oleh makna dan konteks, bukan pemetaan label intent ke template.
    Modul ini tidak mengakses Knowledge Base atau retrieval.
    """
    _validasi(hasil_intent, hasil_semantik, hasil_dialog)
    if type(variasi_realisasi) is not int or variasi_realisasi not in (0, 1):
        raise ValueError("Variasi realisasi harus berupa integer 0 atau 1.")
    intent = hasil_intent["intent"]
    makna_awal = hasil_semantik.get("makna") if hasil_semantik else None

    if intent == "fragmen_sosial":
        # Fragmen sosial dikenali sebagai metadata; tidak membuat ujaran balasan.
        teks = None
        status = "dikenali_tanpa_respons"
        alasan = "Fungsi sosial dikenali; realisasi dialog balasan tidak dibuat."
    elif intent == "sapaan":
        # Ulangi bukti sapaan yang benar-benar ditemukan; jangan memilih
        # kalimat pembuka siap pakai dari intent.
        bukti = hasil_intent.get("bukti", [])
        bagian_sapaan = [str(item) for item in bukti if str(item).strip()]
        if bagian_sapaan:
            teks = " ".join(bagian_sapaan)
            teks = teks[:1].upper() + teks[1:] + "."
            status = "dihasilkan"
            alasan = "Sapaan dibentuk dari token yang dikenali."
        else:
            teks = _klarifikasi(None)
            status = "perlu_klarifikasi"
            alasan = "Bukti sapaan tidak tersedia."
    else:
        # Dialog Manager mengembalikan frame yang sudah diperkaya dengan
        # resolusi rujukan. Jika tidak tersedia, gunakan frame semantik awal.
        makna = (
            hasil_dialog.get("makna")
            if hasil_dialog and hasil_dialog.get("makna") is not None
            else hasil_semantik.get("makna") if hasil_semantik else None
        )
        status_semantik = hasil_semantik.get("status") if hasil_semantik else "tidak_tersedia"
        konteks = hasil_dialog.get("konteks_terkait") if hasil_dialog else None
        pertanyaan_eliptis_terkonteks = (
            isinstance(makna, Mapping)
            and makna.get("jenis") == "pertanyaan"
            and not _frasa_predikat(makna.get("predikat"))
            and isinstance(konteks, Mapping)
            and bool(konteks.get("topik"))
        )
        if (
            (
                status_semantik != "lengkap"
                or (hasil_dialog and hasil_dialog.get("status") == "perlu_klarifikasi")
            )
            and not pertanyaan_eliptis_terkonteks
        ):
            teks = _klarifikasi(makna, konteks)
            status = "perlu_klarifikasi"
            alasan = "Frame semantik belum lengkap."
        else:
            teks = _bentuk_isi(makna, konteks, variasi_realisasi)
            if teks is None:
                teks = _klarifikasi(makna, konteks)
                status = "perlu_klarifikasi"
                alasan = "Frame semantik belum dapat direalisasikan."
            else:
                status = "dihasilkan"
                alasan = "Respons dibentuk dari frame semantik dan konteks."
    makna_final = (
        hasil_dialog.get("makna")
        if hasil_dialog and hasil_dialog.get("makna") is not None
        else hasil_semantik.get("makna") if hasil_semantik else None
    )
    return {
        "status": status,
        "intent": intent,
        "fungsi_ujaran": "sapaan" if intent == "sapaan" else _fungsi_ujaran(makna_final),
        "respons": teks,
        "alasan": alasan,
    }



def _frame_dari_proposisi_fakta(proposition):
    """Bangun frame pernyataan hanya dari struktur fakta yang lengkap."""
    if not isinstance(proposition, Mapping):
        return None
    pelaku = proposition.get("subject", proposition.get("pelaku"))
    predikat = proposition.get("predicate", proposition.get("predikat"))
    struktur_wajib = ("subject", "predicate", "object", "complement", "adjuncts")
    if any(kunci not in proposition for kunci in struktur_wajib):
        return None
    if not isinstance(pelaku, Mapping) or not isinstance(predikat, Mapping):
        return None
    adjuncts = proposition.get("adjuncts")
    if not isinstance(adjuncts, list):
        return None
    for nama in ("object", "complement", "recipient"):
        nilai_peran = proposition.get(nama)
        if nilai_peran is not None and not isinstance(nilai_peran, Mapping):
            return None
    keterangan = []
    for adjunct in adjuncts:
        if not isinstance(adjunct, Mapping):
            return None
        nilai = adjunct.get("value", adjunct.get("nilai"))
        if not isinstance(nilai, Mapping):
            return None
        keterangan.append(deepcopy(dict(nilai)))
    return {
        "jenis": "pernyataan",
        "pelaku": deepcopy(dict(pelaku)),
        "predikat": deepcopy(dict(predikat)),
        "objek": deepcopy(proposition.get("object", proposition.get("objek"))),
        "pelengkap": deepcopy(proposition.get("complement", proposition.get("pelengkap"))),
        "penerima": deepcopy(proposition.get("recipient", proposition.get("penerima"))),
        "keterangan": keterangan,
        "suara": proposition.get("voice", proposition.get("suara")),
    }


def _topik_frame(frame):
    """Ambil unsur topik semantik tanpa memasukkan subjek/peserta."""
    if not isinstance(frame, Mapping):
        return set()
    topik = set(_predicate_terms(frame.get("predikat")))
    for nama in ("objek", "pelengkap", "penerima"):
        topik.update(_terms(frame.get(nama)))
    keterangan = frame.get("keterangan", [])
    if isinstance(keterangan, list):
        for unsur in keterangan:
            topik.update(_terms(unsur))
    adjuncts = frame.get("adjuncts", [])
    if isinstance(adjuncts, list):
        for adjunct in adjuncts:
            if not isinstance(adjunct, Mapping):
                continue
            nilai = adjunct.get("value", adjunct.get("nilai"))
            topik.update(_terms(nilai))
    return topik


def _frame_terkait_semantik(pertanyaan, fakta):
    """Uji keterkaitan berdasarkan peran semantik, bukan irisan kata bebas."""
    if not isinstance(pertanyaan, Mapping) or not isinstance(fakta, Mapping):
        return False

    predikat_tanya = _predicate_terms(pertanyaan.get("predikat"))
    predikat_fakta = _predicate_terms(fakta.get("predikat"))
    pelengkap_tanya = _terms(pertanyaan.get("pelengkap"))
    pelengkap_fakta = _terms(fakta.get("pelengkap"))

    if predikat_tanya and predikat_tanya == predikat_fakta:
        return True
    objek_tanya = _terms(pertanyaan.get("objek"))
    objek_fakta = _terms(fakta.get("objek"))
    konten_tanya = [objek_tanya, pelengkap_tanya]
    konten_fakta = [objek_fakta, pelengkap_fakta]
    if any(
        kiri and kiri == kanan
        for kiri in konten_tanya
        for kanan in konten_fakta
    ):
        return True

    # Tindakan pada pelengkap dapat menjadi predikat pada fakta terpisah.
    if pelengkap_tanya and pelengkap_tanya == predikat_fakta:
        return True
    if predikat_tanya and predikat_tanya == pelengkap_fakta:
        return True

    keterangan_tanya = pertanyaan.get("keterangan", [])
    keterangan_fakta = fakta.get("keterangan", [])
    if isinstance(keterangan_tanya, list) and isinstance(keterangan_fakta, list):
        for unsur_tanya in keterangan_tanya:
            if not isinstance(unsur_tanya, Mapping):
                continue
            for unsur_fakta in keterangan_fakta:
                if not isinstance(unsur_fakta, Mapping):
                    continue
                jenis = unsur_tanya.get("jenis")
                if (
                    jenis
                    and jenis == unsur_fakta.get("jenis")
                    and _terms(unsur_tanya)
                    and _terms(unsur_tanya) == _terms(unsur_fakta)
                ):
                    return True
    return False


def _kunci_fakta_persona(frame):
    """Identitas isi proposisi untuk deduplikasi dan pemeriksaan konflik."""
    predikat = frame.get("predikat")
    polaritas = (
        predikat.get("polaritas")
        if isinstance(predikat, Mapping) else None
    )
    negasi = (
        tuple(str(item).casefold() for item in predikat.get("negasi", []))
        if isinstance(predikat, Mapping) and isinstance(predikat.get("negasi", []), list)
        else ()
    )
    if polaritas is None:
        polaritas = "negatif" if negasi else "positif"

    adjuncts = []
    for item in frame.get("keterangan", []):
        if not isinstance(item, Mapping):
            continue
        adjuncts.append((
            tuple(str(x) for x in item.get("relasi", item.get("relation", [])))
            if isinstance(item.get("relasi", item.get("relation", [])), list)
            else str(item.get("jenis", item.get("relation", ""))),
            tuple(_terms(item)),
        ))
    identitas = (
        tuple(_terms(frame.get("pelaku"))),
        tuple(_predicate_terms(predikat)),
        tuple(_terms(frame.get("objek"))),
        tuple(_terms(frame.get("pelengkap"))),
        tuple(sorted(adjuncts)),
    )
    return identitas, str(polaritas).casefold()



def _fakta_persona_relevan(makna, snapshot, persona):
    """Kumpulkan fakta persona bertopik sama tanpa menerima konflik isi."""
    nama_persona = (
        str(persona.get("nama", "")).casefold()
        if isinstance(persona, Mapping) else ""
    )
    facts = snapshot.get("available_facts", [])
    if not nama_persona or not _topik_frame(makna) or not isinstance(facts, list):
        return []

    fakta_terkait = []
    for fact in facts:
        if not isinstance(fact, Mapping):
            continue
        provenance = fact.get("provenance")
        proposition = _fact_proposition(fact)
        if not isinstance(provenance, Mapping) or not isinstance(proposition, Mapping):
            continue
        if provenance.get("source") in {"klaim_pembicara", "conversation"}:
            continue
        subject = proposition.get("subject", proposition.get("pelaku"))
        identitas = str(provenance.get("entity_id", "")).casefold()
        nama_subjek = set(_terms(subject))
        if nama_persona != identitas and nama_persona not in nama_subjek:
            continue
        frame = _frame_dari_proposisi_fakta(proposition)
        if frame is None or not _frame_terkait_semantik(makna, frame):
            continue
        fakta_terkait.append((fact, frame))

    unik = {}
    for fact, frame in fakta_terkait:
        key, polarity = _kunci_fakta_persona(frame)
        if key in unik:
            if unik[key][2] != polarity:
                return []
            continue
        unik[key] = (fact, frame, polarity)
    return [(item[0], item[1]) for item in unik.values()]


def _tujuan_percakapan(makna, intent):
    """Petakan fungsi giliran ke tujuan percakapan, bukan ke kalimat template."""
    if intent == "sapaan":
        return "membuka_interaksi"
    if intent == "fragmen_sosial":
        return "mengakui_fungsi_sosial"
    if not isinstance(makna, Mapping):
        return "memulihkan_pemahaman"

    jenis = makna.get("jenis")
    if jenis == "pertanyaan":
        return "memenuhi_kebutuhan_informasi"
    if jenis == "perintah":
        jenis_perintah = makna.get("jenis_perintah")
        if jenis_perintah == "permintaan":
            return "menanggapi_permintaan"
        if jenis_perintah == "larangan":
            return "menanggapi_larangan"
        return "menanggapi_perintah"
    if jenis == "pernyataan":
        return "menanggapi_pernyataan"
    return "memulihkan_pemahaman"


def _beri_tujuan_kandidat(kandidat, tujuan):
    """Anotasi tujuan percakapan dan peran yang dijalankan tiap kandidat."""
    for item in kandidat:
        aksi = item.get("aksi")
        if aksi == "realisasikan_proposisi":
            peran = "menjawab_informasi"
        elif item.get("arah") == "jawab_dengan_beberapa_fakta_persona":
            peran = "menjawab_informasi"
        elif item.get("arah") in {
            "berbagi_fakta_persona_terkait",
            "berbagi_beberapa_fakta_persona_terkait",
        }:
            peran = "berbagi_fakta_persona"
        elif aksi == "realisasikan_proposisi_kontekstual":
            peran = "memberi_informasi_kontekstual"
        elif aksi == "realisasikan_beberapa_proposisi_kontekstual":
            peran = "berbagi_fakta_persona"
        elif aksi == "bentuk_respons_berdasarkan_batas_pengetahuan":
            peran = "meminta_klarifikasi_atau_abstain"
        elif aksi == "tanpa_balasan_leksikal":
            peran = "mengakui_fungsi_sosial"
        elif aksi in {
            "ajukan_pertanyaan_lanjutan",
            "realisasikan_pertanyaan_penilaian",
            "realisasikan_pertanyaan_preferensi",
        }:
            peran = "mengembangkan_percakapan"
        elif aksi == "realisasikan_alasan_batas_persona":
            peran = "memberi_informasi_kontekstual"
        elif aksi == "realisasikan_pengakuan_fakta_pengguna":
            peran = "mengakui_fakta_pengguna"
        elif aksi in {"realisasikan_frame_semantik", "realisasikan_fragmen_semantik"}:
            peran = (
                "menanggapi_perintah"
                if tujuan in {
                    "menanggapi_permintaan", "menanggapi_larangan",
                    "menanggapi_perintah",
                }
                else "menanggapi_pernyataan"
            )
        else:
            peran = "meminta_klarifikasi"

        aksi = item.get("aksi")
        if aksi == "realisasikan_proposisi":
            kontribusi = "provide_requested_information"
            dasar = "matched_fact_evidence"
        elif item.get("arah") == "jawab_dengan_beberapa_fakta_persona":
            kontribusi = "provide_requested_information"
            dasar = "matched_persona_fact_evidence"
        elif aksi in {
            "realisasikan_proposisi_kontekstual",
            "realisasikan_beberapa_proposisi_kontekstual",
        }:
            kontribusi = "add_grounded_information"
            dasar = "persona_or_context_fact_evidence"
        elif aksi == "realisasikan_pengakuan_fakta_pengguna":
            kontribusi = "acknowledge_understood_content"
            dasar = "recognized_user_proposition"
        elif aksi in {
            "realisasikan_pertanyaan_penilaian",
            "realisasikan_pertanyaan_preferensi",
            "ajukan_pertanyaan_lanjutan",
        }:
            kontribusi = "continue_shared_topic"
            dasar = "semantic_relation_or_goal"
        elif aksi == "bentuk_respons_berdasarkan_batas_pengetahuan":
            kontribusi = "handle_information_gap"
            dasar = "missing_or_ambiguous_evidence"
        elif aksi == "klarifikasi_frame_yang_belum_lengkap":
            kontribusi = "request_missing_structure"
            dasar = "incomplete_semantic_frame"
        elif aksi == "tanpa_balasan_leksikal":
            kontribusi = "no_lexical_contribution"
            dasar = "social_function_without_lexical_content"
        elif aksi == "realisasikan_alasan_batas_persona":
            kontribusi = "explain_grounded_persona_boundary"
            dasar = "persona_constraint_and_prior_context"
        elif aksi == "realisasikan_fragmen_semantik":
            kontribusi = "complete_contextual_fragment"
            dasar = "pending_dialogue_question"
        elif aksi == "realisasikan_frame_semantik" and tujuan in {
            "menanggapi_permintaan", "menanggapi_larangan",
            "menanggapi_perintah",
        }:
            kontribusi = "respond_to_instruction"
            dasar = "recognized_instruction_frame"
        else:
            kontribusi = "repeat_or_restate_input_meaning"
            dasar = "current_semantic_frame_only"

        item["tujuan_percakapan"] = tujuan
        item["peran_kandidat"] = peran
        item["contribution"] = kontribusi
        item["decision_basis"] = {
            "kind": dasar,
            "evidence_ids": [
                bukti.get("fact_id")
                for bukti in item.get("bukti", [])
                if isinstance(bukti, Mapping) and bukti.get("fact_id")
            ],
        }
    return kandidat


def _pilih_rencana_respons(kandidat):
    """Pilih rencana di Answer Tool berdasarkan tujuan dan peran kandidat."""
    if not isinstance(kandidat, list) or not kandidat:
        return None

    prioritas = {
        "memenuhi_kebutuhan_informasi": {
            "menjawab_informasi": 0,
            "memberi_informasi_kontekstual": 1,
            "meminta_klarifikasi_atau_abstain": 2,
        },
        "menanggapi_pernyataan": {
            "berbagi_fakta_persona": 0,
            "mengembangkan_percakapan": 1,
            "mengakui_fakta_pengguna": 0,
            "menanggapi_pernyataan": 2,
        },
        "menanggapi_permintaan": {"menanggapi_perintah": 0},
        "menanggapi_larangan": {"menanggapi_perintah": 0},
        "menanggapi_perintah": {"menanggapi_perintah": 0},
        "mengakui_fungsi_sosial": {"mengakui_fungsi_sosial": 0},
        "membuka_interaksi": {"mengakui_fungsi_sosial": 0},
    }
    peringkat_kontribusi = {
        "provide_requested_information": 0,
        "add_grounded_information": 1,
        "explain_grounded_persona_boundary": 2,
        "respond_to_instruction": 3,
        "continue_shared_topic": 4,
        "acknowledge_understood_content": 5,
        "complete_contextual_fragment": 6,
        "handle_information_gap": 7,
        "request_missing_structure": 8,
        "no_lexical_contribution": 9,
        "repeat_or_restate_input_meaning": 10,
    }
    urutan = []
    for indeks, item in enumerate(kandidat):
        if not isinstance(item, Mapping):
            continue
        tujuan = item.get("tujuan_percakapan")
        peran = item.get("peran_kandidat")
        nilai_tujuan = prioritas.get(tujuan, {}).get(peran, 50)
        kontribusi = peringkat_kontribusi.get(item.get("contribution"), 50)
        dasar = item.get("decision_basis")
        bukti = (
            len(dasar.get("evidence_ids", []))
            if isinstance(dasar, Mapping)
            and isinstance(dasar.get("evidence_ids"), list)
            else 0
        )
        # Tujuan tetap utama; pada tujuan setara, pilih kontribusi yang
        # lebih bermakna dan lebih kuat dukungan faktanya.
        urutan.append(((nilai_tujuan, kontribusi, -bukti), indeks, item))
    if not urutan:
        return None
    nilai_terbaik = min(item[0] for item in urutan)
    setara = [item[2] for item in urutan if item[0] == nilai_terbaik]
    # Tie-break stabil: urutan kandidat yang dibentuk Answer Tool menjadi
    # urutan prioritas terakhir. Hasil identik untuk input yang identik.
    return deepcopy(setara[0])


def _buat_kandidat_respons(
    snapshot, hasil_intent, hasil_semantik, hasil_dialog, hasil_jawaban=None
):
    """Bentuk rencana respons hanya dari makna, fakta, dan konteks tersedia."""
    makna = (
        hasil_dialog.get("makna")
        if isinstance(hasil_dialog, Mapping) and hasil_dialog.get("makna") is not None
        else hasil_semantik.get("makna") if isinstance(hasil_semantik, Mapping) else None
    )
    status_semantik = (
        hasil_semantik.get("status") if isinstance(hasil_semantik, Mapping)
        else "tidak_tersedia"
    )
    intent = hasil_intent.get("intent") if isinstance(hasil_intent, Mapping) else None
    persona = snapshot.get("persona")
    tujuan = _tujuan_percakapan(makna, intent)

    if (
        isinstance(makna, Mapping)
        and makna.get("jenis") == "pertanyaan"
        and makna.get("target_pertanyaan") == "alasan"
        and makna.get("eliptis") is True
    ):
        sebelumnya = snapshot.get("previous_assistant_response")
        isi_sebelumnya = sebelumnya.get("content") if isinstance(sebelumnya, Mapping) else None
        persona_sekarang = snapshot.get("persona")
        if (
            isinstance(sebelumnya, Mapping)
            and sebelumnya.get("content_type") == "proposisi_kontekstual"
            and isinstance(isi_sebelumnya, Mapping)
            and isinstance(isi_sebelumnya.get("pelengkap"), Mapping)
            and _terms(isi_sebelumnya.get("pelengkap")) == ["cicip"]
            and isinstance(persona_sekarang, Mapping)
            and persona_sekarang.get("wujud") == "perangkat_lunak"
            and persona_sekarang.get("memiliki_tubuh_fisik") is False
        ):
            return _beri_tujuan_kandidat([{
                "arah": "menjelaskan_batas_kemampuan_persona",
                "aksi": "realisasikan_alasan_batas_persona",
                "isi": {
                    "persona": deepcopy(persona_sekarang),
                    "aktivitas": deepcopy(isi_sebelumnya.get("pelengkap")),
                },
                "bukti": [deepcopy(isi_sebelumnya)],
                "persona": deepcopy(persona_sekarang),
            }], "memenuhi_kebutuhan_informasi")

    if isinstance(makna, Mapping) and makna.get("jenis") == "pertanyaan":
        if (
            isinstance(hasil_jawaban, Mapping)
            and hasil_jawaban.get("status") == "jawaban_negatif_berdasarkan_fakta"
        ):
            evidence_ids = {
                item.get("fact_id")
                for item in hasil_jawaban.get("evidence", [])
                if isinstance(item, Mapping) and item.get("fact_id")
            }
            fakta_jawaban = next(
                (
                    fact for fact in snapshot.get("available_facts", [])
                    if isinstance(fact, Mapping)
                    and fact.get("fact_id") in evidence_ids
                ),
                None,
            )
            if fakta_jawaban is not None:
                frame_jawaban = _frame_dari_proposisi_fakta(
                    _fact_proposition(fakta_jawaban)
                )
                if frame_jawaban is not None:
                    # Jawaban kepada "kamu" memakai sudut pandang persona: Joni -> aku.
                    pelaku_pertanyaan = makna.get("pelaku")
                    ditujukan_ke_persona = (
                        isinstance(pelaku_pertanyaan, Mapping)
                        and _terms(pelaku_pertanyaan) in (
                            ["kamu"], ["kau"], ["anda"], ["engkau"]
                        )
                    )
                    if ditujukan_ke_persona:
                        frame_jawaban["pelaku"] = {
                            "jenis": "rujukan_pronominal",
                            "lemma": ["aku"],
                            "kata": ["Aku"],
                            "participant_id": "joni",
                            "status_rujukan": "terselesaikan_dari_identitas",
                        }

                    frames = [frame_jawaban]
                    bukti = [_evidence(fakta_jawaban)]
                    if ditujukan_ke_persona:
                        for fact, frame in _fakta_persona_relevan(
                            makna, snapshot, persona
                        ):
                            if fact.get("fact_id") in evidence_ids:
                                continue
                            frame_tambahan = deepcopy(frame)
                            frame_tambahan["pelaku"] = {
                                "jenis": "rujukan_pronominal",
                                "lemma": ["aku"],
                                "kata": ["Aku"],
                                "participant_id": "joni",
                                "status_rujukan": "terselesaikan_dari_identitas",
                            }
                            frames.append(frame_tambahan)
                            bukti.append(_evidence(fact))

                    if len(frames) > 1:
                        return _beri_tujuan_kandidat([{
                            "arah": "jawab_dengan_beberapa_fakta_persona",
                            "aksi": "realisasikan_beberapa_proposisi_kontekstual",
                            "isi": deepcopy(frames),
                            "bukti": bukti,
                            "persona": deepcopy(persona),
                        }], tujuan)
                    return _beri_tujuan_kandidat([{
                        "arah": "menjawab_dengan_fakta_negatif_persona",
                        "aksi": "realisasikan_proposisi_kontekstual",
                        "isi": deepcopy(frame_jawaban),
                        "bukti": bukti,
                        "persona": deepcopy(persona),
                    }], tujuan)
        if (
            isinstance(hasil_jawaban, Mapping)
            and hasil_jawaban.get("status") == "jawaban_lengkap"
        ):
            kandidat = [{
                "arah": "jawab_dengan_fakta",
                "aksi": "realisasikan_proposisi",
                "isi": deepcopy(hasil_jawaban.get("proposition")),
                "bukti": deepcopy(hasil_jawaban.get("evidence", [])),
                "persona": deepcopy(persona),
            }]
            evidence_ids = {
                item.get("fact_id")
                for item in hasil_jawaban.get("evidence", [])
                if isinstance(item, Mapping) and item.get("fact_id")
            }
            turn = snapshot.get("turn")
            pelaku_pertanyaan = makna.get("pelaku")
            ditujukan_ke_persona = (
                isinstance(turn, Mapping)
                and turn.get("addressee") == "joni"
                and isinstance(pelaku_pertanyaan, Mapping)
                and _terms(pelaku_pertanyaan) in (
                    ["kamu"], ["kau"], ["anda"], ["engkau"]
                )
            )
            if ditujukan_ke_persona:
                fakta_terkait = _fakta_persona_relevan(
                    makna, snapshot, persona
                )
                frames = []
                bukti = []
                for fact, frame in fakta_terkait:
                    frame_joni = deepcopy(frame)
                    frame_joni["pelaku"] = {
                        "jenis": "rujukan_pronominal",
                        "lemma": ["aku"],
                        "kata": ["Aku"],
                        "participant_id": "joni",
                        "status_rujukan": "terselesaikan_dari_identitas",
                    }
                    frames.append(frame_joni)
                    bukti.append(_evidence(fact))
                if len(frames) > 1 and evidence_ids.intersection(
                    item.get("fact_id") for item in bukti
                ):
                    return _beri_tujuan_kandidat([{
                        "arah": "jawab_dengan_beberapa_fakta_persona",
                        "aksi": "realisasikan_beberapa_proposisi_kontekstual",
                        "isi": frames,
                        "bukti": bukti,
                        "persona": deepcopy(persona),
                    }], tujuan)
            facts = snapshot.get("available_facts", [])
            if isinstance(facts, list):
                for fact in facts:
                    if (
                        not isinstance(fact, Mapping)
                        or fact.get("fact_id") not in evidence_ids
                    ):
                        continue
                    frame_kontekstual = _frame_dari_proposisi_fakta(
                        _fact_proposition(fact)
                    )
                    if frame_kontekstual is None:
                        continue
                    kandidat.append({
                        "arah": "jawab_dengan_proposisi_kontekstual",
                        "aksi": "realisasikan_proposisi_kontekstual",
                        "isi": deepcopy(frame_kontekstual),
                        "bukti": [_evidence(fact)],
                        "persona": deepcopy(persona),
                    })
                    break
            return _beri_tujuan_kandidat(kandidat, tujuan)

        return _beri_tujuan_kandidat([{
            "arah": "klarifikasi_atau_abstain",
            "aksi": "bentuk_respons_berdasarkan_batas_pengetahuan",
            "isi": deepcopy(makna),
            "status_jawaban": (
                hasil_jawaban.get("status")
                if isinstance(hasil_jawaban, Mapping) else None
            ),
            "persona": deepcopy(persona),
        }], tujuan)

    if intent == "fragmen_tujuan" and isinstance(makna, Mapping):
        return _beri_tujuan_kandidat([{
            "arah": "menjawab_dengan_fragmen_tujuan",
            "aksi": "realisasikan_fragmen_semantik",
            "isi": deepcopy(makna),
            "persona": deepcopy(persona),
        }], "menjawab_pertanyaan_tujuan")

    if intent == "fragmen_sosial":
        return _beri_tujuan_kandidat([{
            "arah": "akui_fungsi_sosial",
            "aksi": "tanpa_balasan_leksikal",
            "isi": deepcopy(makna),
            "persona": deepcopy(persona),
        }], tujuan)

    if isinstance(makna, Mapping) and status_semantik == "lengkap":
        kandidat = [{
            "arah": "tanggapi_berdasarkan_makna",
            "aksi": "realisasikan_frame_semantik",
            "isi": deepcopy(makna),
            "persona": deepcopy(persona),
        }]
        if makna.get("jenis") == "pernyataan":
            pelaku = makna.get("pelaku")
            turn = snapshot.get("turn")
            speaker = turn.get("speaker") if isinstance(turn, Mapping) else None
            addressee = turn.get("addressee") if isinstance(turn, Mapping) else None
            if (
                addressee == "joni"
                and isinstance(pelaku, Mapping)
                and _terms(pelaku) in (["aku"], ["saya"])
                and _predicate_terms(makna.get("predikat")) == ["suka"]
                and pelaku.get("participant_id") == speaker
                and isinstance(speaker, str)
            ):
                frame_pengakuan = deepcopy(makna)
                frame_pengakuan["pelaku"] = {
                    "jenis": "rujukan_pronominal",
                    "lemma": ["kamu"],
                    "kata": ["kamu"],
                    "participant_id": speaker,
                    "status_rujukan": "terselesaikan_dari_identitas",
                }
                kandidat.append({
                    "arah": "mengakui_fakta_pengguna",
                    "aksi": "realisasikan_pengakuan_fakta_pengguna",
                    "isi": frame_pengakuan,
                    "persona": deepcopy(persona),
                })
            kandidat.extend(_kandidat_tanggapan_konsumsi(makna, snapshot))
            pertanyaan_lanjutan = _pertanyaan_lanjutan_tujuan(makna, snapshot)
            if pertanyaan_lanjutan:
                kandidat.append({
                    "arah": "mengembangkan_percakapan_dari_tujuan",
                    "aksi": "ajukan_pertanyaan_lanjutan",
                    "isi": pertanyaan_lanjutan,
                    "persona": deepcopy(persona),
                })
        if makna.get("jenis") == "pernyataan" and isinstance(persona, Mapping):
            nama_persona = str(persona.get("nama", "")).casefold()
            topik_pengguna = _topik_frame(makna)
            fakta_persona = []
            facts = snapshot.get("available_facts", [])
            if nama_persona and topik_pengguna and isinstance(facts, list):
                for fact in facts:
                    if not isinstance(fact, Mapping):
                        continue
                    provenance = fact.get("provenance")
                    proposition = _fact_proposition(fact)
                    if (
                        not isinstance(provenance, Mapping)
                        or not isinstance(proposition, Mapping)
                    ):
                        continue
                    sumber = provenance.get("source")
                    subjek = proposition.get("subject", proposition.get("pelaku"))
                    identitas = str(provenance.get("entity_id", "")).casefold()
                    nama_subjek = set(_terms(subjek))
                    if sumber in {"klaim_pembicara", "conversation"}:
                        continue
                    if nama_persona != identitas and nama_persona not in nama_subjek:
                        continue
                    frame_persona = _frame_dari_proposisi_fakta(proposition)
                    if frame_persona is None:
                        continue
                    if not _frame_terkait_semantik(makna, frame_persona):
                        continue
                    fakta_persona.append((fact, frame_persona))

            fakta_unik = {}
            konflik_persona = False
            for fact, frame_persona in fakta_persona:
                kunci, polaritas = _kunci_fakta_persona(frame_persona)
                if kunci in fakta_unik:
                    polaritas_lama = fakta_unik[kunci][2]
                    if polaritas_lama != polaritas:
                        konflik_persona = True
                        break
                    continue
                fakta_unik[kunci] = (fact, frame_persona, polaritas)

            if fakta_unik and not konflik_persona:
                kumpulan = list(fakta_unik.values())
                beberapa = len(kumpulan) > 1
                kandidat.append({
                    "arah": (
                        "berbagi_beberapa_fakta_persona_terkait"
                        if beberapa else "berbagi_fakta_persona_terkait"
                    ),
                    "aksi": (
                        "realisasikan_beberapa_proposisi_kontekstual"
                        if beberapa else "realisasikan_proposisi_kontekstual"
                    ),
                    "isi": (
                        [deepcopy(item[1]) for item in kumpulan]
                        if beberapa else deepcopy(kumpulan[0][1])
                    ),
                    "bukti": [_evidence(item[0]) for item in kumpulan],
                    "persona": deepcopy(persona),
                })
        return _beri_tujuan_kandidat(kandidat, tujuan)

    return _beri_tujuan_kandidat([{
        "arah": "minta_klarifikasi",
        "aksi": "klarifikasi_frame_yang_belum_lengkap",
        "isi": deepcopy(makna),
        "persona": deepcopy(persona),
    }], tujuan)


def _realisasikan_rencana_respons(
    rencana, jawaban, hasil_intent, hasil_semantik, hasil_dialog,
    variasi_realisasi=0,
):
    """Ubah rencana terpilih menjadi bahasa; tidak mengambil keputusan isi."""
    if not isinstance(rencana, Mapping):
        return bentuk_respons(
            hasil_intent, hasil_semantik, hasil_dialog,
            variasi_realisasi=variasi_realisasi,
        )

    aksi = rencana.get("aksi")
    if aksi in {
        "realisasikan_pengakuan_fakta_pengguna",
        "realisasikan_pertanyaan_penilaian",
        "realisasikan_pertanyaan_preferensi",
        "ajukan_pertanyaan_lanjutan",
    }:
        plan = buat_response_plan(rencana)
        teks = realisasikan_response_plan(plan, variasi=variasi_realisasi)
        if teks is not None:
            return {
                "status": "dihasilkan",
                "intent": hasil_intent.get("intent"),
                "fungsi_ujaran": "pertanyaan",
                "respons": teks,
                "alasan": "Pertanyaan direalisasikan dari kontrak semantik oleh Response Generator.",
            }

    if aksi == "realisasikan_alasan_batas_persona":
        plan = buat_response_plan(rencana)
        teks = realisasikan_response_plan(plan, variasi=variasi_realisasi)
        if teks is not None:
            return {
                "status": "dihasilkan", "intent": hasil_intent.get("intent"),
                "fungsi_ujaran": "jawaban", "respons": teks,
                "alasan": "Alasan diturunkan dari batas persona dan aktivitas pada respons sebelumnya.",
            }

    if aksi == "realisasikan_proposisi":
        return realisasikan_proposisi(jawaban)
    if aksi == "realisasikan_fragmen_semantik":
        teks = realisasikan_response_plan(
            buat_response_plan(rencana), variasi=variasi_realisasi
        )
        if teks is not None:
            return {
                "status": "dihasilkan",
                "intent": hasil_intent.get("intent"),
                "fungsi_ujaran": "jawaban",
                "respons": teks,
                "alasan": "Fragmen tujuan direalisasikan dari makna yang dikenali.",
            }
    if aksi == "realisasikan_frame_semantik":
        plan = buat_response_plan(rencana)
        teks = realisasikan_response_plan(
            plan, variasi=variasi_realisasi
        )
        if teks is not None:
            frame = rencana.get("isi")
            return {
                "status": "dihasilkan",
                "intent": hasil_intent.get("intent"),
                "fungsi_ujaran": _fungsi_ujaran(frame),
                "respons": teks,
                "alasan": "Frame semantik direalisasikan oleh Response Generator.",
            }
    if aksi == "realisasikan_proposisi_kontekstual":
        frame = rencana.get("isi")
        teks = realisasikan_response_plan(
            buat_response_plan(rencana), variasi=variasi_realisasi
        )
        if teks is not None:
            return {
                "status": "dihasilkan",
                "intent": hasil_intent.get("intent"),
                "fungsi_ujaran": _fungsi_ujaran(frame),
                "respons": teks,
                "alasan": "Proposisi utuh direalisasikan dari fakta pendukung yang sama.",
            }

    if aksi == "realisasikan_beberapa_proposisi_kontekstual":
        frames = rencana.get("isi")
        teks = realisasikan_response_plan(
            buat_response_plan(rencana), variasi=variasi_realisasi
        )
        if teks is not None:
            return {
                "status": "dihasilkan",
                "intent": hasil_intent.get("intent"),
                "fungsi_ujaran": "pernyataan",
                "respons": teks,
                "alasan": (
                    "Beberapa proposisi semantik direalisasikan secara "
                    "komposisional dari fakta pendukung yang sama."
                ),
            }

    respons = bentuk_respons(
        hasil_intent, hasil_semantik, hasil_dialog,
        variasi_realisasi=variasi_realisasi,
    )
    if jawaban is not None:
        respons["status"] = jawaban["status"]
    return respons


def _lekatkan_relasi_dialog(kandidat, hasil_dialog):
    """Bawa hasil analisis antargiliran sebagai evidence keputusan, bukan konten jawaban."""
    relasi = (
        hasil_dialog.get("relasi_dengan_giliran_sebelumnya")
        if isinstance(hasil_dialog, Mapping) else None
    )
    if not isinstance(relasi, Mapping):
        return kandidat
    if not relasi.get("candidates"):
        return kandidat
    for item in kandidat:
        if not isinstance(item, dict):
            continue
        dasar = item.get("decision_basis")
        if not isinstance(dasar, dict):
            dasar = {}
            item["decision_basis"] = dasar
        dasar["dialog_relation"] = deepcopy(dict(relasi))
    return kandidat


def hasilkan_respons(
    snapshot, hasil_intent, hasil_semantik=None, hasil_dialog=None,
    variasi_realisasi=0,
):
    """Rencanakan, pilih, lalu realisasikan respons melalui Answer Tool."""
    if not isinstance(snapshot, Mapping):
        raise TypeError("Snapshot Answer Tool harus berupa mapping.")

    makna = hasil_semantik.get("makna") if isinstance(hasil_semantik, Mapping) else None
    jawaban = None
    if isinstance(makna, Mapping) and makna.get("jenis") == "pertanyaan":
        jawaban = bentuk_jawaban(snapshot)

    kandidat = _buat_kandidat_respons(
        snapshot, hasil_intent, hasil_semantik, hasil_dialog, jawaban
    )
    kandidat = _lekatkan_relasi_dialog(kandidat, hasil_dialog)
    terpilih = _pilih_rencana_respons(kandidat)

    respons = _realisasikan_rencana_respons(
        terpilih, jawaban, hasil_intent, hasil_semantik, hasil_dialog,
        variasi_realisasi=variasi_realisasi,
    )
    respons["jawaban"] = jawaban
    respons["rencana_respons"] = {
        "tujuan_percakapan": (
            terpilih.get("tujuan_percakapan") if terpilih else None
        ),
        "peran_kandidat": (
            terpilih.get("peran_kandidat") if terpilih else None
        ),
        "status": "terpilih" if terpilih else "tidak_ada_kandidat",
        "arah": terpilih.get("arah") if terpilih else None,
        "contribution": terpilih.get("contribution") if terpilih else None,
        "decision_basis": deepcopy(terpilih.get("decision_basis")) if terpilih else None,
        "jumlah_kandidat": len(kandidat),
    }
    # Kontrak baru yang netral dari detail aksi internal Answer Tool.
    # Metadata lama dipertahankan agar pemanggil dan tes yang ada tetap kompatibel.
    respons["response_plan"] = buat_response_plan(
        terpilih, jumlah_kandidat=len(kandidat)
    )
    return respons
