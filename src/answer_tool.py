"""Answer Tool: pemahaman konteks, grounding fakta, dan realisasi jawaban alami."""

from collections.abc import Mapping
from copy import deepcopy
import math
import random


_TARGET_RELATION = {
    "pelaku": "subjek",
    "objek": "objek",
    "pelengkap": "pelengkap",
    "lokasi": "lokasi",
    "tempat": "lokasi",
    "waktu": "waktu",
    "tujuan": "tujuan",
    "asal": "asal",
    "alasan": "alasan",
    "cara": "cara",
    "jumlah": "jumlah",
    "predikat": "predikat",
}


# Matriks relevansi: menilai arah respons, bukan memilih kalimat siap pakai.
_DIMENSI_MATRIKS = (
    "kesesuaian_ujaran",
    "dukungan_fakta",
    "kesinambungan_topik",
    "tujuan_giliran",
    "kecocokan_konteks",
)
_BOBOT_MATRIKS_DEFAULT = {
    "kesesuaian_ujaran": 0.30,
    "dukungan_fakta": 0.30,
    "kesinambungan_topik": 0.15,
    "tujuan_giliran": 0.15,
    "kecocokan_konteks": 0.10,
}


def _bobot_matriks(bobot=None):
    if bobot is None:
        return dict(_BOBOT_MATRIKS_DEFAULT)
    if not isinstance(bobot, Mapping):
        raise TypeError("Bobot matriks harus berupa mapping.")
    if set(bobot) - set(_DIMENSI_MATRIKS):
        raise ValueError("Dimensi bobot matriks tidak dikenal.")
    hasil = dict(_BOBOT_MATRIKS_DEFAULT)
    hasil.update(bobot)
    for nilai in hasil.values():
        if isinstance(nilai, bool) or not isinstance(nilai, (int, float)):
            raise TypeError("Setiap bobot matriks harus berupa angka.")
        if not math.isfinite(nilai) or nilai < 0:
            raise ValueError("Bobot matriks harus terbatas dan tidak negatif.")
    if sum(hasil.values()) <= 0:
        raise ValueError("Jumlah bobot matriks harus lebih besar dari nol.")
    return hasil


def nilai_matriks_relevansi(kandidat, bobot=None):
    """Nilai satu arah respons; tidak membuat isi atau fakta baru."""
    if not isinstance(kandidat, Mapping):
        raise TypeError("Kandidat respons harus berupa mapping.")
    arah = kandidat.get("arah")
    if not isinstance(arah, str) or not arah.strip():
        raise ValueError("Kandidat harus memiliki arah respons yang jelas.")
    dimensi = kandidat.get("dimensi")
    if not isinstance(dimensi, Mapping):
        raise TypeError("Dimensi kandidat harus berupa mapping.")
    if set(dimensi) != set(_DIMENSI_MATRIKS):
        raise ValueError("Kandidat harus menyediakan tepat lima dimensi matriks.")

    nilai_dimensi = {}
    for nama in _DIMENSI_MATRIKS:
        nilai = dimensi[nama]
        if isinstance(nilai, bool) or not isinstance(nilai, (int, float)):
            raise TypeError("Skor setiap dimensi harus berupa angka.")
        if not math.isfinite(nilai) or not 0 <= nilai <= 1:
            raise ValueError("Skor dimensi harus berada pada rentang 0 sampai 1.")
        nilai_dimensi[nama] = float(nilai)

    bobot_aktif = _bobot_matriks(bobot)
    total_bobot = sum(bobot_aktif.values())
    skor = sum(
        nilai_dimensi[nama] * bobot_aktif[nama]
        for nama in _DIMENSI_MATRIKS
    ) / total_bobot

    pelanggaran = kandidat.get("pelanggaran", [])
    if not isinstance(pelanggaran, list):
        raise TypeError("Pelanggaran kandidat harus berupa list.")
    layak = kandidat.get("layak")
    if not isinstance(layak, bool):
        raise ValueError("Status kelayakan kandidat harus berupa boolean.")
    alasan = []
    if not layak:
        alasan.append("Kandidat tidak lolos pemeriksaan kelayakan.")
    if pelanggaran:
        alasan.extend(str(item) for item in pelanggaran)

    return {
        "arah": arah,
        "skor": skor,
        "rincian": {
            nama: {
                "nilai": nilai_dimensi[nama],
                "bobot": bobot_aktif[nama],
                "kontribusi": nilai_dimensi[nama] * bobot_aktif[nama] / total_bobot,
            }
            for nama in _DIMENSI_MATRIKS
        },
        "layak": layak and not pelanggaran,
        "alasan_penolakan": alasan,
    }


def pilih_arah_respons(
    kandidat, mode="deterministik", seed=None, bobot=None, ambang=0.5
):
    """Pilih hanya kandidat yang lolos batas keras dan ambang relevansi."""
    if not isinstance(kandidat, list):
        raise TypeError("Daftar kandidat respons harus berupa list.")
    if mode not in {"deterministik", "probabilistik"}:
        raise ValueError("Mode pemilihan harus deterministik atau probabilistik.")
    if seed is not None and type(seed) is not int:
        raise TypeError("Seed harus berupa integer atau None.")
    if isinstance(ambang, bool) or not isinstance(ambang, (int, float)):
        raise TypeError("Ambang relevansi harus berupa angka.")
    if not math.isfinite(ambang) or not 0 <= ambang <= 1:
        raise ValueError("Ambang relevansi harus berada pada rentang 0 sampai 1.")

    penilaian, lolos = [], []
    for indeks, item in enumerate(kandidat):
        hasil = nilai_matriks_relevansi(item, bobot=bobot)
        penilaian.append({"indeks": indeks, **hasil})
        if hasil["layak"] and hasil["skor"] >= ambang:
            lolos.append((indeks, item, hasil["skor"]))

    if not lolos:
        return {
            "status": "tidak_ada_kandidat_layak",
            "kandidat": None,
            "skor": None,
            "penilaian": penilaian,
            "mode": mode,
        }

    if mode == "deterministik":
        indeks, terpilih, skor = max(lolos, key=lambda item: item[2])
    else:
        indeks, terpilih, skor = random.Random(seed).choices(
            lolos, weights=[item[2] for item in lolos], k=1
        )[0]
    return {
        "status": "terpilih",
        "kandidat": deepcopy(terpilih),
        "indeks": indeks,
        "skor": skor,
        "penilaian": penilaian,
        "mode": mode,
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
    proposition = _fact_proposition(fact)
    if proposition is None:
        return False
    requested_predicate = _predicate_terms(frame.get("predikat"))
    fact_predicate = _predicate_terms(proposition.get("predicate", proposition.get("predikat")))
    # Pertanyaan predikat memang belum menyebutkan tindakan/keadaan yang
    # dicari; fakta dipilih berdasarkan subjek dan konteks yang tersedia.
    if frame.get("target_pertanyaan") != "predikat":
        if not requested_predicate or requested_predicate != fact_predicate:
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
        if requested_object and requested_object != fact_object:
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
    if not acuan or not isinstance(event, Mapping) or not isinstance(provenance, Mapping):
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
        predikat_acuan = _predicate_terms(prop.get("predicate", prop.get("predikat")))
        if predikat_acuan != acuan:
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
    for fact in facts:
        if not isinstance(fact, Mapping):
            continue
        if not fact.get("fact_id") or not fact.get("provenance"):
            continue
        if not _matches(frame, fact):
            continue
        if not _cocok_temporal(frame, fact, facts):
            continue
        value = _fact_value(_fact_proposition(fact), relation)
        if value is not None:
            candidates.append((fact, value))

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
    for nama in ("object", "complement"):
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
        "keterangan": keterangan,
        "suara": proposition.get("voice", proposition.get("suara")),
    }


def _skor_kesinambungan_topik(makna, topik_aktif, ada_konteks=False):
    """Nilai kesinambungan berdasarkan predikat aktif yang tersimpan Dialog Manager."""
    if not isinstance(topik_aktif, list) or not topik_aktif:
        return 0.6 if ada_konteks else 0.5
    predikat_sekarang = set(_predicate_terms(
        makna.get("predikat") if isinstance(makna, Mapping) else None
    ))
    topik_lama = {str(item).casefold() for item in topik_aktif}
    if not predikat_sekarang:
        return 0.6
    if predikat_sekarang.intersection(topik_lama):
        return 1.0
    return 0.25


def _topik_frame(frame):
    """Ambil unsur topik semantik tanpa memasukkan subjek/peserta."""
    if not isinstance(frame, Mapping):
        return set()
    topik = set(_predicate_terms(frame.get("predikat")))
    for nama in ("objek", "pelengkap"):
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
    """Anotasi peran kandidat dan nilai kecocokannya dengan tujuan giliran."""
    for item in kandidat:
        aksi = item.get("aksi")
        if aksi == "realisasikan_proposisi":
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
        elif aksi == "realisasikan_frame_semantik":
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

        kecocokan = {
            "memenuhi_kebutuhan_informasi": {
                "menjawab_informasi": 1.0,
                "memberi_informasi_kontekstual": 0.75,
                "meminta_klarifikasi_atau_abstain": 0.95,
            },
            "menanggapi_pernyataan": {
                "berbagi_fakta_persona": 1.0,
                "menanggapi_pernyataan": 0.55,
            },
            "menanggapi_permintaan": {"menanggapi_perintah": 0.85},
            "menanggapi_larangan": {"menanggapi_perintah": 0.85},
            "menanggapi_perintah": {"menanggapi_perintah": 0.85},
            "mengakui_fungsi_sosial": {"mengakui_fungsi_sosial": 1.0},
            "membuka_interaksi": {"mengakui_fungsi_sosial": 1.0},
        }
        item["tujuan_percakapan"] = tujuan
        item["peran_kandidat"] = peran
        item["dimensi"]["tujuan_giliran"] = kecocokan.get(
            tujuan, {}
        ).get(peran, 0.5)
    return kandidat


def _buat_kandidat_respons(
    snapshot, hasil_intent, hasil_semantik, hasil_dialog, hasil_jawaban=None
):
    """Bentuk rencana dari kemampuan yang benar-benar didukung pipeline."""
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
    konteks = snapshot.get("dialog_context")
    topik = (
        konteks.get("topik_aktif") or konteks.get("topik")
        if isinstance(konteks, Mapping) else None
    )
    ada_konteks = bool(topik or snapshot.get("available_facts"))
    persona = snapshot.get("persona")
    tujuan = _tujuan_percakapan(makna, intent)
    dimensi_dasar = {
        "kesesuaian_ujaran": 0.9,
        "dukungan_fakta": 0.9 if status_semantik == "lengkap" else 0.6,
        "kesinambungan_topik": _skor_kesinambungan_topik(
            makna, topik, ada_konteks=ada_konteks
        ),
        "tujuan_giliran": 0.9,
        "kecocokan_konteks": 0.9 if isinstance(persona, Mapping) else 0.7,
    }

    if isinstance(makna, Mapping) and makna.get("jenis") == "pertanyaan":
        if isinstance(hasil_jawaban, Mapping) and hasil_jawaban.get("status") == "jawaban_lengkap":
            dimensi = dict(dimensi_dasar)
            dimensi.update({"kesesuaian_ujaran": 1.0, "dukungan_fakta": 1.0})
            kandidat = [{
                "arah": "jawab_dengan_fakta",
                "aksi": "realisasikan_proposisi",
                "isi": deepcopy(hasil_jawaban.get("proposition")),
                "bukti": deepcopy(hasil_jawaban.get("evidence", [])),
                "persona": deepcopy(persona),
                "layak": True,
                "pelanggaran": [],
                "dimensi": dimensi,
            }]
            # Arah kedua hanya dibuat jika bukti jawaban juga memuat proposisi
            # lengkap yang dapat disampaikan sebagai pernyataan kontekstual.
            evidence_ids = {
                item.get("fact_id")
                for item in hasil_jawaban.get("evidence", [])
                if isinstance(item, Mapping) and item.get("fact_id")
            }
            facts = snapshot.get("available_facts", [])
            if isinstance(facts, list):
                for fact in facts:
                    if not isinstance(fact, Mapping) or fact.get("fact_id") not in evidence_ids:
                        continue
                    frame_kontekstual = _frame_dari_proposisi_fakta(
                        _fact_proposition(fact)
                    )
                    if frame_kontekstual is None:
                        continue
                    dimensi_kontekstual = dict(dimensi_dasar)
                    dimensi_kontekstual.update({
                        "kesesuaian_ujaran": 0.85,
                        "dukungan_fakta": 1.0,
                        "kesinambungan_topik": 0.95,
                        "tujuan_giliran": 0.7,
                    })
                    kandidat.append({
                        "arah": "jawab_dengan_proposisi_kontekstual",
                        "aksi": "realisasikan_proposisi_kontekstual",
                        "isi": deepcopy(frame_kontekstual),
                        "bukti": [_evidence(fact)],
                        "persona": deepcopy(persona),
                        "layak": True,
                        "pelanggaran": [],
                        "dimensi": dimensi_kontekstual,
                    })
                    break
            return _beri_tujuan_kandidat(kandidat, tujuan)
        dimensi = dict(dimensi_dasar)
        dimensi.update({
            "kesesuaian_ujaran": 1.0,
            "dukungan_fakta": 1.0 if hasil_jawaban and hasil_jawaban.get("status") in {
                "informasi_tidak_tersedia", "perlu_klarifikasi"
            } else 0.7,
            "tujuan_giliran": 0.95,
        })
        return _beri_tujuan_kandidat([{
            "arah": "klarifikasi_atau_abstain",
            "aksi": "bentuk_respons_berdasarkan_batas_pengetahuan",
            "isi": deepcopy(makna),
            "status_jawaban": hasil_jawaban.get("status") if isinstance(hasil_jawaban, Mapping) else None,
            "persona": deepcopy(persona),
            "layak": True,
            "pelanggaran": [],
            "dimensi": dimensi,
        }], tujuan)

    if intent == "fragmen_sosial":
        dimensi = dict(dimensi_dasar)
        dimensi.update({"kesesuaian_ujaran": 1.0, "tujuan_giliran": 0.8})
        return _beri_tujuan_kandidat([{
            "arah": "akui_fungsi_sosial",
            "aksi": "tanpa_balasan_leksikal",
            "isi": deepcopy(makna),
            "persona": deepcopy(persona),
            "layak": True,
            "pelanggaran": [],
            "dimensi": dimensi,
        }], tujuan)

    if isinstance(makna, Mapping) and status_semantik == "lengkap":
        dimensi = dict(dimensi_dasar)
        dimensi.update({"kesesuaian_ujaran": 1.0, "dukungan_fakta": 0.9})
        kandidat = [{
            "arah": "tanggapi_berdasarkan_makna",
            "aksi": "realisasikan_frame_semantik",
            "isi": deepcopy(makna),
            "persona": deepcopy(persona),
            "layak": True,
            "pelanggaran": [],
            "dimensi": dimensi,
        }]
        # Pernyataan dapat ditanggapi dengan fakta persona hanya bila fakta
        # eksternal secara eksplisit menunjuk Joni dan berbagi unsur topik
        # pada predikat, objek, pelengkap, atau keterangan.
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
                    if not isinstance(provenance, Mapping) or not isinstance(proposition, Mapping):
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
                    # Fakta persona dapat menanggapi pernyataan melalui
                    # kesamaan topik pada predikat, objek, pelengkap, atau
                    # keterangan; subjek tidak pernah menjadi dasar kecocokan.
                    if not _topik_frame(makna).intersection(
                        _topik_frame(frame_persona)
                    ):
                        continue
                    fakta_persona.append((fact, frame_persona))
            # Deduplikasi fakta yang sama dan tolak seluruh kelompok bila
            # proposisi dengan subjek/predikat/argumen sama memiliki polaritas
            # yang bertentangan. Fakta berbeda yang saling melengkapi dapat
            # disampaikan sebagai beberapa kalimat mandiri.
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
                dimensi_persona = dict(dimensi_dasar)
                dimensi_persona.update({
                    "kesesuaian_ujaran": 0.95,
                    "dukungan_fakta": 1.0,
                    "kesinambungan_topik": 1.0,
                    "tujuan_giliran": 1.0,
                    "kecocokan_konteks": 1.0,
                })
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
                    "layak": True,
                    "pelanggaran": [],
                    "dimensi": dimensi_persona,
                })
        return _beri_tujuan_kandidat(kandidat, tujuan)

    dimensi = dict(dimensi_dasar)
    dimensi.update({"kesesuaian_ujaran": 0.8, "tujuan_giliran": 0.85})
    return _beri_tujuan_kandidat([{
        "arah": "minta_klarifikasi",
        "aksi": "klarifikasi_frame_yang_belum_lengkap",
        "isi": deepcopy(makna),
        "persona": deepcopy(persona),
        "layak": True,
        "pelanggaran": [],
        "dimensi": dimensi,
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
    if aksi == "realisasikan_proposisi":
        return realisasikan_proposisi(jawaban)
    if aksi == "realisasikan_proposisi_kontekstual":
        frame = rencana.get("isi")
        teks = _bentuk_isi(frame)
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
        if isinstance(frames, list) and len(frames) > 1:
            kalimat = [_bentuk_isi(frame) for frame in frames]
            if all(isinstance(teks, str) and teks.strip() for teks in kalimat):
                return {
                    "status": "dihasilkan",
                    "intent": hasil_intent.get("intent"),
                    "fungsi_ujaran": "pernyataan",
                    "respons": " ".join(kalimat),
                    "alasan": (
                        "Beberapa proposisi persona yang lengkap dan tidak "
                        "bertentangan direalisasikan sebagai kalimat terpisah."
                    ),
                }

    respons = bentuk_respons(
        hasil_intent, hasil_semantik, hasil_dialog,
        variasi_realisasi=variasi_realisasi,
    )
    if jawaban is not None:
        respons["status"] = jawaban["status"]
    return respons


def hasilkan_respons(
    snapshot, hasil_intent, hasil_semantik=None, hasil_dialog=None,
    variasi_realisasi=0,
):
    """Rencanakan, nilai, pilih, lalu realisasikan respons melalui Answer Tool."""
    if not isinstance(snapshot, Mapping):
        raise TypeError("Snapshot Answer Tool harus berupa mapping.")

    makna = hasil_semantik.get("makna") if isinstance(hasil_semantik, Mapping) else None
    jawaban = None
    if isinstance(makna, Mapping) and makna.get("jenis") == "pertanyaan":
        jawaban = bentuk_jawaban(snapshot)

    kandidat = _buat_kandidat_respons(
        snapshot, hasil_intent, hasil_semantik, hasil_dialog, jawaban
    )
    pemilihan = pilih_arah_respons(kandidat, mode="deterministik", ambang=0.5)
    terpilih = pemilihan.get("kandidat")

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
        "status": pemilihan["status"],
        "arah": terpilih.get("arah") if terpilih else None,
        "skor": pemilihan.get("skor"),
        "penilaian": pemilihan["penilaian"],
        "mode": pemilihan["mode"],
    }
    return respons
