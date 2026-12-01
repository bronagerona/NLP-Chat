"""Adapter konservatif dari keluaran Parser v1 ke frame semantik v2.

Adapter ini aditif: kontrak interpretasi_semantik() v1 tidak diubah.
Informasi yang tidak disediakan Parser atau data sense terverifikasi tetap unknown.
"""

from collections.abc import Mapping



_JENIS_UJARAN = {
    "pertanyaan_subjek", "pertanyaan_objek", "pertanyaan_waktu",
    "pertanyaan_ya_tidak", "pertanyaan_alasan", "pertanyaan_cara",
    "pertanyaan_lokasi", "pertanyaan_tujuan", "pertanyaan_asal",
    "pertanyaan_jumlah",
}
_JENIS_PERINTAH = {
    "perintah_langsung", "larangan", "permintaan", "permohonan", "ajakan",
}
_TARGET_PERTANYAAN = {
    "pertanyaan_subjek": "subject",
    "pertanyaan_objek": "object",
    "pertanyaan_waktu": "time",
    "pertanyaan_ya_tidak": "confirmation",
    "pertanyaan_alasan": "reason",
    "pertanyaan_cara": "manner",
    "pertanyaan_lokasi": "location",
    "pertanyaan_tujuan": "goal",
    "pertanyaan_asal": "source",
    "pertanyaan_jumlah": "quantity",
}


def _validasi(hasil):
    if not isinstance(hasil, Mapping):
        raise TypeError("Hasil parser harus berupa mapping.")
    if hasil.get("status") not in {"cocok", "sebagian", "tidak_cocok"}:
        raise ValueError("Status Parser tidak dikenal.")
    if not isinstance(hasil.get("unsur", []), list):
        raise TypeError("Unsur Parser harus berupa list.")
    if "klausa" in hasil and not isinstance(hasil["klausa"], list):
        raise TypeError("Klausa Parser harus berupa list.")


def _surface(item):
    kata = item.get("kata", [])
    return " ".join(str(token) for token in kata) if kata else None


def _lemma(item):
    return list(item.get("lemma", [])) if item else []


def _pos(item):
    return list(item.get("pos", [])) if item else []


def _find(unsur, fungsi):
    return next((item for item in unsur if item.get("fungsi") == fungsi), None)


def _reference(item):
    if not item:
        return {"status": "unresolved", "entity_id": None}
    if "pronomina" in _pos(item):
        return {"status": "unresolved", "entity_id": None}
    return {"status": "explicit", "entity_id": None}


def _quantification(item):
    lemmas = _lemma(item)
    if "berapa" not in lemmas:
        return None
    return {
        "operator": "berapa",
        "kind": "interrogative_quantity",
        "value": None,
        "scope": "mention",
        "scope_status": "observed",
    }


def _makna_lemma(lemma, pos, kamus_records=None):
    if not isinstance(kamus_records, Mapping):
        return None
    record = kamus_records.get(lemma)
    if not isinstance(record, Mapping) or record.get("pos") != pos:
        return None
    makna = record.get("makna")
    return makna if isinstance(makna, str) and makna.strip() else None


def _mention(item, fungsi, mention_id, role=None, kamus_records=None):
    return {
        "mention_id": mention_id,
        "surface": _surface(item),
        "lemma": _lemma(item),
        "pos": _pos(item),
        "makna": [
            _makna_lemma(lemma, pos, kamus_records)
            for lemma, pos in zip(_lemma(item), _pos(item))
        ],
        "syntax_function": fungsi,
        "semantic_role": role,
        "semantic_role_status": "assigned" if role else "undetermined",
        "semantic_role_candidates": [],
        "reference": _reference(item),
        "quantification": _quantification(item),
        "source": {
            "parser_function": fungsi,
            "span": None,
            "token_index": None,
        },
    }


_MODALITAS = {
    "ingin": "volitional",
    "mau": "volitional",
    "hendak": "volitional",
    "bisa": "ability",
    "harus": "necessity",
    "perlu": "necessity",
    "boleh": "permission",
}


def _predicate(item, kamus_records=None):
    lemmas = _lemma(item)
    poses = _pos(item)
    operator_lemmas = {"tidak", "tak", "belum", "bukan", "jangan", "ingin", "mau", "hendak", "bisa", "harus", "perlu", "boleh"}
    makna_utama = None
    for index, lemma in enumerate(lemmas):
        if lemma in operator_lemmas:
            continue
        pos = poses[index] if index < len(poses) else None
        makna_utama = _makna_lemma(lemma, pos, kamus_records)
        if makna_utama is not None:
            break
    negators = [x for x in lemmas if x in {"tidak", "tak", "belum", "bukan", "jangan"}]
    modalities = [
        {
            "operator": lemma,
            "kind": _MODALITAS[lemma],
            "scope": None,
            "scope_status": "unknown",
            "source": "parser_predicate",
        }
        for lemma in lemmas if lemma in _MODALITAS
    ]
    if "jangan" in negators:
        polarity = "prohibitive"
    elif negators:
        polarity = "negative"
    elif item:
        polarity = "positive"
    else:
        polarity = "unknown"
    return {
        "surface": _surface(item) if item else None,
        "lemma": lemmas,
        "pos": _pos(item),
        "makna": makna_utama,
        "polarity": polarity,
        "negation": [
            {
                "operator": negator,
                "source": "parser_predicate",
                "scope": None,
                "scope_status": "unknown",
            }
            for negator in negators
        ],
        "modality": modalities,
        "aspect": [],
        "temporal": [],
        "source": {"parser_function": "P", "span": None, "token_index": None},
    }


def _clause_kind(jenis):
    if jenis in _JENIS_UJARAN:
        return "interrogative"
    if jenis in _JENIS_PERINTAH:
        return "imperative"
    if jenis in {"deklaratif", "eksistensial", "majemuk_setara", "majemuk_bertingkat"}:
        return "declarative"
    return "unknown"


def _build_clause(unsur, pola, suara, jenis, clause_id, kamus_records=None):
    predicate_item = _find(unsur, "P")
    mentions = []
    uncertain = []
    existential = jenis == "eksistensial"

    for fungsi in ("S", "O", "Pel", "A"):
        item = _find(unsur, fungsi)
        if item is None:
            continue
        role = "existent" if existential and fungsi == "S" else None
        mention = _mention(item, fungsi, f"{clause_id}_m{len(mentions) + 1}", role, kamus_records)
        mentions.append(mention)
        if role is None:
            uncertain.append({
                "scope": "mention",
                "mention_id": mention["mention_id"],
                "reason": "semantic_role_requires_verified_sense_or_construction_evidence",
                "candidates": [],
            })

    adjuncts = []
    item_k = _find(unsur, "K")
    if item_k is not None:
        mention = _mention(item_k, "K", f"{clause_id}_a1", kamus_records=kamus_records)
        adjuncts.append(mention)
        uncertain.append({
            "scope": "mention",
            "mention_id": mention["mention_id"],
            "reason": "adjunct_role_not_inferred_from_preposition_or_syntax_alone",
            "candidates": [],
        })

    if predicate_item is None:
        uncertain.append({
            "scope": "clause",
            "reason": "parser_did_not_supply_predicate",
            "candidates": [],
        })
    predicate = _predicate(predicate_item, kamus_records)
    if predicate_item is not None and predicate["sense_id"] is None:
        uncertain.append({
            "scope": "predicate",
            "reason": "no_primary_lexical_meaning_available",
            "candidates": [],
        })
    for operator in predicate["negation"]:
        uncertain.append({
            "scope": "predicate",
            "reason": "negation_scope_not_exposed_by_parser",
            "operator": operator["operator"],
            "candidates": [],
        })
    for operator in predicate["modality"]:
        uncertain.append({
            "scope": "predicate",
            "reason": "modality_scope_not_exposed_by_parser",
            "operator": operator["operator"],
            "candidates": [],
        })

    clause = {
        "clause_id": clause_id,
        "clause_kind": _clause_kind(jenis),
        "voice": "passive" if suara == "pasif" else (
            "active" if suara in (None, "aktif") else "unknown"
        ),
        "predicate": predicate,
        "arguments": mentions,
        "adjuncts": adjuncts,
        "features": {
            "modality": list(predicate["modality"]),
            "aspect": [],
            "temporal": [],
        },
        "source": {
            "parser_pattern": pola,
            "parser_status": "cocok",
            "parser_clause_index": None,
            "span": None,
        },
    }
    return clause, uncertain


def interpretasi_frame_v2(hasil_parser, kamus_records=None):
    """Bentuk frame v2 tanpa memodifikasi atau menggantikan keluaran legacy."""
    _validasi(hasil_parser)
    status = hasil_parser["status"]
    jenis = hasil_parser.get("jenis_kalimat")
    utterance = {
        "kind": (
            "interrogative" if jenis in _JENIS_UJARAN
            else "imperative" if jenis in _JENIS_PERINTAH
            else "declarative" if jenis in {
                "deklaratif", "eksistensial", "majemuk_setara", "majemuk_bertingkat"
            }
            else "unknown"
        ),
        "question_target": _TARGET_PERTANYAAN.get(jenis),
        "command_type": jenis if jenis in _JENIS_PERINTAH else None,
        "intent_label": None,
    }
    clauses = []
    relations = []
    uncertainty = []

    if status == "tidak_cocok":
        semantic_status = "unavailable"
    elif "klausa" in hasil_parser:
        for index, source_clause in enumerate(hasil_parser["klausa"], start=1):
            clause, clause_uncertainty = _build_clause(
                source_clause.get("unsur", []),
                source_clause.get("pola"),
                source_clause.get("suara", "unknown"),
                source_clause.get("jenis_kalimat"),
                f"c{index}",
                kamus_records,
            )
            clause["source"]["parser_status"] = status
            clause["source"]["parser_clause_index"] = index - 1
            clauses.append(clause)
            uncertainty.extend(clause_uncertainty)
        source_clauses = hasil_parser["klausa"]
        for index, source_clause in enumerate(source_clauses[:-1]):
            relation = source_clause.get("hubungan")
            if relation == "utama":
                relation = None
            edge = {
                "from_clause_id": f"c{index + 1}",
                "to_clause_id": f"c{index + 2}",
                "relation": relation,
                "conjunction": source_clause.get("konjungsi"),
                "status": "observed" if relation else "unknown",
                "evidence": "parser_clause_relation",
                "source_clause_index": index,
            }
            relations.append(edge)
            if relation is None:
                uncertainty.append({
                    "scope": "clause_relation",
                    "from_clause_id": edge["from_clause_id"],
                    "to_clause_id": edge["to_clause_id"],
                    "reason": "parser_did_not_expose_relation_label",
                    "candidates": [],
                })
        if status == "sebagian":
            uncertainty.append({
                "scope": "utterance",
                "reason": hasil_parser.get("alasan") or "parser_partial",
                "candidates": [],
            })
        semantic_status = "partial" if uncertainty or status == "sebagian" else "complete"
    elif hasil_parser.get("unsur"):
        clause, clause_uncertainty = _build_clause(
            hasil_parser.get("unsur", []),
            hasil_parser.get("pola"),
            hasil_parser.get("suara"),
            jenis,
            "c1",
            kamus_records,
        )
        clause["source"]["parser_status"] = status
        clauses.append(clause)
        uncertainty.extend(clause_uncertainty)
        if status == "sebagian":
            uncertainty.append({
                "scope": "utterance",
                "reason": hasil_parser.get("alasan") or "parser_partial",
                "candidates": [],
            })
        semantic_status = "partial" if uncertainty or status == "sebagian" else "complete"
    else:
        semantic_status = "unavailable"
        uncertainty.append({
            "scope": "utterance",
            "reason": hasil_parser.get("alasan") or "no_usable_parser_structure",
            "candidates": [],
        })

    return {
        "schema_version": 2,
        "parse_status": {
            "cocok": "complete",
            "sebagian": "partial",
            "tidak_cocok": "unavailable",
        }[status],
        "semantic_status": semantic_status,
        "utterance": utterance,
        "clauses": clauses,
        "clause_relations": relations,
        # Parser v1 belum menyediakan unknown token terstruktur; jangan
        # mengekstrak/mengarangnya dari teks alasan.
        "unknown_tokens": [],
        "uncertainty": uncertainty,
        "provenance": {
            "parser_contract": "v1",
            "parser_status": status,
            "parser_pattern": hasil_parser.get("pola"),
        },
    }
