"""Replay the draft gold conversation corpus through the current Answer Tool pipeline.

This is an evidence report, not an automatic natural-language quality score.
"""

from collections import Counter
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.chatbot import Chatbot


CORPUS = ROOT / "tests" / "data" / "percakapan_bebas.json"
GOLD = ROOT / "tests" / "data" / "anotasi_gold_v2.json"


def _load(path):
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)



def _token_kunci(teks):
    """Normalisasi permukaan untuk diagnostik pengulangan, bukan analisis makna."""
    if not isinstance(teks, str):
        return []
    return re.findall(r"[^\\W_]+", teks.casefold(), flags=re.UNICODE)


def diagnostik_pengulangan(teks_masukan, teks_respons):
    """Ukur salinan persis dan proporsi token respons yang muncul pada masukan."""
    masukan = _token_kunci(teks_masukan)
    respons = _token_kunci(teks_respons)
    if not respons:
        return {
            "exact_echo": False,
            "response_token_overlap_ratio": 0.0,
            "high_overlap_surface_signal": False,
        }
    token_masukan = set(masukan)
    overlap = sum(token in token_masukan for token in respons) / len(respons)
    exact_echo = bool(masukan) and masukan == respons
    return {
        "exact_echo": exact_echo,
        "response_token_overlap_ratio": round(overlap, 4),
        "high_overlap_surface_signal": len(respons) >= 3 and overlap >= 0.8,
    }

def replay_gold_corpus():
    corpus = _load(CORPUS)
    gold = _load(GOLD)
    gold_by_turn = {
        (item["session_id"], item["turn_id"]): item
        for item in gold["records"]
    }
    records = []
    parser_matches = 0
    semantic_matches = 0
    answer_statuses = Counter()
    response_statuses = Counter()
    factual_answers = 0
    factual_answers_with_evidence = 0
    factual_answers_without_evidence = 0
    topic_checks = 0
    topic_matches = 0
    topic_mismatches = []
    exact_echo_count = 0
    high_overlap_count = 0
    empty_response_count = 0

    for session in corpus["sesi"]:
        bot = Chatbot()
        for turn_id, turn in enumerate(session["giliran"], start=1):
            result = bot.kirim(turn["teks"])
            annotation = gold_by_turn.get((session["id"], turn_id), {})
            parser_match = result["parser"] == turn["parser"]
            semantic_match = result["semantik"] == turn["semantik"]
            parser_matches += int(parser_match)
            semantic_matches += int(semantic_match)
            response_statuses[result["status"]] += 1

            answer = result.get("jawaban")
            answer_status = answer.get("status") if isinstance(answer, dict) else None
            if answer_status:
                answer_statuses[answer_status] += 1
            if answer_status == "jawaban_lengkap":
                factual_answers += 1
                if answer.get("proposition") is not None and answer.get("evidence"):
                    factual_answers_with_evidence += 1
                else:
                    factual_answers_without_evidence += 1

            expected_topic = annotation.get("context_target_v2", {}).get(
                "topic_predicate_lemma"
            )
            actual_topic = bot.konteks.get("topik_aktif")
            topic_match = None
            if expected_topic is not None:
                topic_checks += 1
                # [] dan None sama-sama menyatakan tidak ada topik aktif.
                expected_normalized = expected_topic or None
                actual_normalized = actual_topic or None
                topic_match = actual_normalized == expected_normalized
                topic_matches += int(topic_match)
                if not topic_match:
                    topic_mismatches.append({
                        "id": annotation.get("id"),
                        "expected": expected_topic,
                        "actual": actual_topic,
                    })

            evidence = answer.get("evidence", []) if isinstance(answer, dict) else []
            echo = diagnostik_pengulangan(turn["teks"], result.get("respons"))
            exact_echo_count += int(echo["exact_echo"])
            high_overlap_count += int(echo["high_overlap_surface_signal"])
            empty_response_count += int(not _token_kunci(result.get("respons")))
            records.append({
                "id": annotation.get("id", session["id"] + "_" + str(turn_id)),
                "session_id": session["id"],
                "turn_id": turn_id,
                "input": turn["teks"],
                "parser_status": result["parser"],
                "parser_status_matches_corpus": parser_match,
                "semantic_status": result["semantik"],
                "semantic_status_matches_corpus": semantic_match,
                "response_status": result["status"],
                "response": result["respons"],
                "surface_repetition_diagnostics": echo,
                "answer_status": answer_status,
                "evidence_fact_ids": [
                    item.get("fact_id") for item in evidence
                    if isinstance(item, dict)
                ],
                "expected_response_criteria": annotation.get("response_criteria", []),
                "expected_topic": expected_topic,
                "actual_topic": actual_topic,
                "topic_matches_gold": topic_match,
            })

    return {
        "evaluation": "replay_evidence_only_not_final_quality_score",
        "gold_status": gold.get("status"),
        "session_count": len(corpus["sesi"]),
        "turn_count": len(records),
        "parser_status": {
            "matches": parser_matches,
            "cases": len(records),
        },
        "semantic_status": {
            "matches": semantic_matches,
            "cases": len(records),
        },
        "response_status_counts": dict(sorted(response_statuses.items())),
        "answer_status_counts": dict(sorted(answer_statuses.items())),
        "grounding": {
            "complete_factual_answers": factual_answers,
            "complete_answers_with_proposition_and_evidence": factual_answers_with_evidence,
            "complete_answers_missing_proposition_or_evidence": factual_answers_without_evidence,
        },
        "surface_repetition": {
            "exact_echo_count": exact_echo_count,
            "high_overlap_surface_signal_count": high_overlap_count,
            "empty_response_count": empty_response_count,
            "cases": len(records),
            "interpretation": "Indikator permukaan saja; overlap tinggi bukan bukti respons tidak relevan dan bukan skor naturalness.",
        },
        "topic_continuity": {
            "cases_with_gold_topic_or_explicit_no_topic": topic_checks,
            "matches": topic_matches,
            "mismatches": topic_mismatches,
        },
        "not_automatically_scored": [
            "ketepatan isi terhadap semua kriteria anotasi",
            "grounding semantik pada pernyataan non-pertanyaan",
            "relevansi pragmatis",
            "kelengkapan jawaban terhadap kebutuhan pengguna",
            "kewajaran dan kealamian bahasa",
        ],
        "records": records,
    }


def supplemental_answer_scenarios():
    bot = Chatbot()
    bot.kirim(
        "Aku tidur di rumah.",
        speaker_id="pemain-a",
        addressee_id="pemain-b",
    )
    pergantian_peserta = bot.kirim(
        "Di mana kamu tidur?",
        speaker_id="pemain-b",
        addressee_id="pemain-a",
    )

    external = Chatbot().kirim(
        "Di mana anak tidur?",
        fakta_karakter=[{
            "fact_id": "world-anak-1",
            "proposition": {
                "subject": {"lemma": ["anak"], "kata": ["Anak"]},
                "predicate": {"lemma": ["tidur"]},
                "adjuncts": [{
                    "relation": "lokasi",
                    "value": {"lemma": ["di", "rumah"], "kata": ["di", "rumah"]},
                }],
            },
            "provenance": {"source": "simulasi", "entity_id": "anak"},
            "certainty": "state",
        }],
    )

    return {
        "participant_turn_exchange": {
            "response_status": pergantian_peserta["status"],
            "response": pergantian_peserta["respons"],
            "evidence_fact_ids": [
                item["fact_id"]
                for item in pergantian_peserta["jawaban"]["evidence"]
            ],
        },
        "external_world_fact": {
            "response_status": external["status"],
            "response": external["respons"],
            "evidence_fact_ids": [
                item["fact_id"]
                for item in external["jawaban"]["evidence"]
            ],
        },
    }


if __name__ == "__main__":
    report = replay_gold_corpus()
    report["supplemental_scenarios"] = supplemental_answer_scenarios()
    print(json.dumps(report, ensure_ascii=False, indent=2))
