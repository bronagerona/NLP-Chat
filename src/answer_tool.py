"""Prototipe Answer Tool untuk membentuk proposisi dari fakta ter-grounding.

Modul ini sengaja tidak merealisasikan kalimat. Response Generator tetap menjadi
komponen realisasi bahasa pada tahap integrasi berikutnya.
"""

from collections.abc import Mapping
from copy import deepcopy


_TARGET_RELATION = {
    "pelaku": "subjek",
    "objek": "objek",
    "lokasi": "lokasi",
    "tempat": "lokasi",
    "waktu": "waktu",
    "tujuan": "tujuan",
    "asal": "asal",
    "alasan": "alasan",
    "cara": "cara",
    "jumlah": "jumlah",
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
    # Bentuk kontrak ternormalisasi untuk fakta baru.
    direct_key = {
        "subjek": "subject",
        "objek": "object",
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
    if not requested_predicate or requested_predicate != fact_predicate:
        return False

    requested_subject = _terms(frame.get("pelaku"))
    if requested_subject:
        fact_subject = _fact_terms(proposition, "subject") or _terms(proposition.get("pelaku"))
        # Rujukan yang belum terselesaikan tidak boleh dipakai untuk menolak
        # atau memilih fakta.
        if fact_subject and requested_subject != fact_subject:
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
    if relation is None or not predicate:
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
        "realization_status": "menunggu_response_generator",
    }
