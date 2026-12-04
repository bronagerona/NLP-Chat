"""Analisis relasi antargiliran berbasis frame semantik yang konservatif.

Status hanya menyatakan kecocokan struktur/evidence; bukan kepastian maksud pragmatis.
Modul ini tidak menghasilkan respons dan tidak menyimpan teks dialog.
"""
from collections.abc import Mapping

from src.dialog_knowledge import KATALOG_PENGETAHUAN_RELASI


_JENIS_UJI = (
    "answering",
    "denying",
    "confirming",
    "correcting",
    "topic_continuation",
    "refusing_or_denying",
    "social_response",
    "acknowledging",
    "clarification_request",
)


def frame_relasi_dari_semantik(hasil_semantik, parser_status, sentence_type=None):
    """Proyeksikan hasil parser/semantik menjadi fitur relasi tanpa teks ujaran."""
    semantic = hasil_semantik if isinstance(hasil_semantik, Mapping) else {}
    meaning = semantic.get("makna")
    meaning = meaning if isinstance(meaning, Mapping) else {}
    predicate = meaning.get("predikat")
    predicate = predicate if isinstance(predicate, Mapping) else {}
    subject = meaning.get("pelaku")
    subject = subject if isinstance(subject, Mapping) else {}
    obj = meaning.get("objek")
    obj = obj if isinstance(obj, Mapping) else {}
    return {
        "parse_status": parser_status,
        "semantic_status": semantic.get("status"),
        "sentence_type": sentence_type or semantic.get("jenis_kalimat"),
        "meaning_type": meaning.get("jenis"),
        "question_target": meaning.get("target_pertanyaan"),
        "subject": list(subject.get("lemma", [])),
        "predicate": list(predicate.get("lemma", [])),
        "object": list(obj.get("lemma", [])),
        "complement": list(
            meaning.get("pelengkap", {}).get("lemma", [])
            if isinstance(meaning.get("pelengkap"), Mapping) else []
        ),
        "adjuncts": [
            {
                "type": item.get("jenis"),
                "lemmas": list(item.get("lemma", [])),
            }
            for item in meaning.get("keterangan", [])
            if isinstance(item, Mapping) and item.get("jenis")
        ] if isinstance(meaning.get("keterangan", []), list) else [],
        "quantity": bool(meaning.get("kuantitas")),
        "polarity": predicate.get("polaritas", "positive"),
        "social_function": meaning.get("fungsi_sosial"),
    }


def _probe(kind, first, second):
    if kind == "clarification_request":
        if second["parse_status"] != "cocok" or second["meaning_type"] != "pertanyaan":
            return "insufficient_evidence", []
        shared = bool(set(first["predicate"]).intersection(second["predicate"]))
        missing_slot = second["question_target"] in {"pelengkap", "objek"}
        if first["semantic_status"] == "sebagian" and shared and missing_slot:
            return "context_dependent", ["incomplete_prior_frame", "shared_predicate", "targeted_missing_slot"]
        return "insufficient_evidence", []

    if first["parse_status"] != "cocok" or second["parse_status"] != "cocok":
        return "not_parseable", []

    p1, p2 = set(first["predicate"]), set(second["predicate"])
    s1, s2 = set(first["subject"]), set(second["subject"])
    o1, o2 = set(first["object"]), set(second["object"])
    same_predicate = bool(p1.intersection(p2))
    same_object = bool(o1.intersection(o2))

    if kind == "social_response":
        if second["meaning_type"] != "tindakan_sosial":
            return "rejected_structure", []
        social_cues = {
            "ungkapan_terima_kasih": {"bantu"},
            "ungkapan_permintaan_maaf": {"salah"},
            "ungkapan_perpisahan": {"pergi"},
        }
        cues = social_cues.get(second["social_function"], set())
        if cues.intersection(first["predicate"]):
            return "context_dependent", ["recognized_social_function", "matching_prior_context_cue"]
        return "insufficient_evidence", ["recognized_social_function"]

    if kind == "acknowledging":
        if "jelas" in first["predicate"] and "paham" in second["predicate"]:
            return "context_dependent", ["explanation_context", "understanding_act"]
        return "insufficient_evidence", []

    if kind == "answering":
        target = first.get("question_target")
        if first.get("meaning_type") != "pertanyaan":
            return "rejected_structure", []

        slot_roles = {
            "pelaku": ("subject",),
            "objek": ("object",),
            "predikat": ("predicate",),
            "pelengkap": ("complement",),
            "waktu": ("adjunct:waktu", "adjunct:waktu_atau_lokasi"),
            "lokasi": ("adjunct:tempat", "adjunct:waktu_atau_lokasi"),
            "alasan": ("adjunct:alasan",),
            "cara": ("adjunct:cara",),
            "tujuan": ("adjunct:tujuan",),
            "asal": ("adjunct:asal",),
            "jumlah": ("quantity",),
        }
        allowed = slot_roles.get(target, ())
        supplied = set()
        if second.get("subject"):
            supplied.add("subject")
        if second.get("predicate"):
            supplied.add("predicate")
        if second.get("object"):
            supplied.add("object")
        if second.get("complement"):
            supplied.add("complement")
        if second.get("quantity"):
            supplied.add("quantity")
        for adjunct in second.get("adjuncts", []):
            if isinstance(adjunct, Mapping) and adjunct.get("type"):
                supplied.add("adjunct:" + str(adjunct["type"]))

        matched = next((role for role in allowed if role in supplied), None)
        if matched is None:
            return "rejected_structure", []

        evidence = ["requested_slot_supplied"]
        if target == "predikat":
            if s1 and not s1.intersection(s2):
                return "rejected_structure", []
            if s1.intersection(s2):
                evidence.append("shared_subject")
        else:
            if p1 and not same_predicate:
                return "rejected_structure", []
            if same_predicate:
                evidence.append("shared_predicate")
            # If the question provides a non-target object, preserve it as
            # a contextual anchor (e.g. "Who read the book?").
            if target == "pelaku" and o1 and not o1.intersection(o2):
                return "rejected_structure", []
            if target == "pelaku" and o1.intersection(o2):
                evidence.append("shared_object")
            if target == "objek" and s1 and s1.intersection(s2):
                evidence.append("shared_subject")
        if not any(item in evidence for item in ("shared_predicate", "shared_subject", "shared_object")):
            return "rejected_structure", []
        evidence.append("supplied_" + matched.replace(":", "_"))
        return "candidate_structure", evidence

    if kind == "denying":
        if first["sentence_type"] == "pertanyaan_ya_tidak" and same_predicate and second["polarity"] == "negatif":
            return "candidate_structure", ["yes_no_question", "shared_predicate", "negative_stance"]
        return "rejected_structure", []

    if kind == "confirming":
        if first["sentence_type"] == "pertanyaan_ya_tidak" and same_predicate and same_object and second["polarity"] != "negatif":
            return "candidate_structure", ["yes_no_question", "shared_predicate", "matching_object", "non_negative_stance"]
        return "rejected_structure", []

    if kind == "correcting":
        if same_predicate and s1.intersection(s2) and o1 and o2 and not same_object:
            return "candidate_structure", ["shared_predicate", "shared_subject", "replacement_object"]
        return "rejected_structure", []

    if kind == "topic_continuation":
        if o1 and s2 and o1.intersection(s2):
            return "candidate_structure", ["prior_object_reused_as_current_subject"]
        return "rejected_structure", []

    if kind == "refusing_or_denying":
        request_like = first["sentence_type"] in {"permintaan", "perintah_langsung"}
        if request_like and same_predicate and same_object and second["polarity"] == "negatif":
            return "ambiguous_structure", ["prior_request", "matching_predicate", "matching_object", "negative_stance"]
        return "rejected_structure", []

    return "unknown", []


def uji_relasi_tertentu(kind, first, second):
    """Kembalikan status probe tunggal; dipakai evaluator dan tes runtime."""
    if not isinstance(first, Mapping) or not isinstance(second, Mapping):
        return "insufficient_evidence"
    status, _ = _probe(kind, first, second)
    return status


def analisis_relasi_antargiliran(first, second):
    """Hasilkan kandidat relasi dengan status ketidakpastian dan jenis bukti."""
    if not isinstance(first, Mapping) or not isinstance(second, Mapping):
        return {
            "status": "insufficient_evidence",
            "candidates": [],
            "evidence": [],
        }

    candidates = []
    for kind in _JENIS_UJI:
        status, evidence = _probe(kind, first, second)
        if status not in {"candidate_structure", "context_dependent", "ambiguous_structure"}:
            continue
        relation = "responding" if kind == "social_response" else kind
        if kind == "refusing_or_denying":
            relation = "refusing_or_denying"
        aturan = KATALOG_PENGETAHUAN_RELASI.get(relation)
        # Katalog aktif menjadi registri runtime: kandidat relasi yang
        # terdaftar membawa kontrak dan batas validasinya ke Answer Tool.
        # Probe refusal-vs-denial tetap dipertahankan sebagai ambiguitas
        # struktural, meski belum menjadi entri katalog tersendiri.
        if aturan is None and relation != "refusing_or_denying":
            continue
        candidates.append({
            "relation_type": relation,
            "status": status,
            "evidence_kinds": evidence,
            "scope": "narrow_structural_probe",
            "knowledge_source": "dialog_relation_catalog" if aturan else "runtime_probe_only",
            "knowledge_rule": dict(aturan) if aturan else None,
        })

    if len(candidates) > 1:
        status = "ambiguous_structure"
    elif candidates:
        status = candidates[0]["status"]
    elif (
        second.get("parse_status") != "cocok"
        or (
            second.get("meaning_type") == "tindakan_sosial"
            and first.get("parse_status") != "cocok"
        )
    ):
        status = "not_parseable"
    else:
        status = "insufficient_evidence"

    return {
        "status": status,
        "candidates": candidates,
        "evidence": [kind for item in candidates for kind in item["evidence_kinds"]],
    }
