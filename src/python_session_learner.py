"""Pembelajaran deterministik dari pernyataan pengguna melalui Parser NLP-Chat.

Tidak memakai model neural, prompt, atau keluaran JSON dari Gemma. Hanya klaim
yang lolos Parser dan Semantic Interpreter yang dapat menjadi fakta tersimpan.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
import re
from collections.abc import Mapping

from src.dialog_manager import konteks_baru, kelola_dialog
from src.parser import parse_teks
from src.semantic_interpreter import interpretasi_semantik


def _lemmas(peran):
    if not isinstance(peran, Mapping):
        return []
    nilai = peran.get("lemma")
    return [
        item.casefold() for item in nilai
        if isinstance(item, str) and item.strip()
    ] if isinstance(nilai, list) else []


def _topik(makna):
    """Bangun label topik dari unsur semantik yang benar-benar dikenali."""
    if not isinstance(makna, Mapping):
        return []
    if makna.get("jenis") == "hubungan_antarklausa":
        hasil = []
        for klausa in makna.get("hubungan", []):
            if isinstance(klausa, Mapping):
                hasil.extend(_topik(klausa.get("makna")))
        return hasil
    predikat = _lemmas(makna.get("predikat"))
    objek = _lemmas(makna.get("objek"))
    pelengkap = _lemmas(makna.get("pelengkap"))
    istilah = predikat + objek + pelengkap
    return [" ".join(istilah)[:160]] if istilah else []


def _identitas_fakta(fakta):
    proposition = fakta.get("proposition")
    encoded = json.dumps(
        proposition, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:24]
    return "python-" + digest


def _fakta_tanpa_transkrip(fakta):
    hasil = deepcopy(dict(fakta))
    hasil["fact_id"] = _identitas_fakta(hasil)
    provenance = hasil.get("provenance")
    if isinstance(provenance, dict):
        provenance.pop("text", None)
        provenance["source"] = "parser_semantik_pengguna"
    return hasil


def belajar_dari_sesi(messages, record_kamus, kamus):
    """Ekstrak fakta eksplisit dan topik dari pesan pengguna saja.

    Pesan asisten tidak pernah dijadikan fakta pengguna. Teks mentah hanya
    dipakai sementara untuk Parser dan tidak masuk ke hasil persisten.
    """
    if not isinstance(messages, list):
        raise TypeError("messages harus berupa list.")
    if not isinstance(record_kamus, Mapping) or not isinstance(kamus, Mapping):
        raise TypeError("Kamus harus berupa mapping.")

    konteks = konteks_baru()
    fakta = {}
    topik = []
    giliran_diproses = 0
    pesan_dikenali = 0

    for message in messages:
        if not isinstance(message, Mapping) or message.get("role") != "user":
            continue
        teks = message.get("content")
        if not isinstance(teks, str) or not teks.strip():
            continue

        giliran_diproses += 1
        kalimat = [
            bagian.strip()
            for bagian in re.split(r"(?<=[.!?])\\s+", teks.strip())
            if bagian.strip()
        ]
        for bagian in kalimat:
            hasil_parser = parse_teks(bagian, kamus)
            hasil_semantik = interpretasi_semantik(hasil_parser, record_kamus)
            if hasil_semantik.get("status") in {"lengkap", "sebagian"}:
                pesan_dikenali += 1
            for label_topik in _topik(hasil_semantik.get("makna")):
                if label_topik.casefold() not in {item.casefold() for item in topik}:
                    topik.append(label_topik)

            hasil_dialog = kelola_dialog(
                konteks,
                bagian,
                hasil_semantik,
                intent=None,
                speaker_id="pengguna",
                addressee_id="joni",
                parser_status=hasil_parser.get("status"),
            )
            konteks = hasil_dialog["konteks"]
            nomor = hasil_dialog["giliran"]
            for item in konteks.get("fakta", []):
                provenance = item.get("provenance")
                if (
                    isinstance(provenance, Mapping)
                    and provenance.get("turn") == nomor
                    and provenance.get("speaker_id") == "pengguna"
                ):
                    aman = _fakta_tanpa_transkrip(item)
                    fakta[aman["fact_id"]] = aman

    return {
        "facts": list(fakta.values()),
        "topics": topik,
        "stats": {
            "user_messages": giliran_diproses,
            "recognized_messages": pesan_dikenali,
            "facts": len(fakta),
            "topics": len(topik),
        },
    }
