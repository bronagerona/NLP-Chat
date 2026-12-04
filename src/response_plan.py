"""Kontrak netral untuk mengirim keputusan Answer Tool ke Response Generator."""

from collections.abc import Mapping
from copy import deepcopy


_ACTION_TO_CONTENT = {
    "realisasikan_proposisi": "jawaban_berdasarkan_fakta",
    "realisasikan_proposisi_kontekstual": "proposisi_kontekstual",
    "realisasikan_beberapa_proposisi_kontekstual": "kumpulan_proposisi",
    "realisasikan_frame_semantik": "frame_semantik",
    "realisasikan_pengakuan_fakta_pengguna": "pengakuan_fakta_pengguna",
    "realisasikan_alasan_batas_persona": "alasan_batas_persona",
    "realisasikan_fragmen_semantik": "fragmen_semantik",
    "realisasikan_pertanyaan_penilaian": "konsep_penilaian",
    "realisasikan_pertanyaan_preferensi": "frame_preferensi",
    "ajukan_pertanyaan_lanjutan": "pertanyaan_tujuan",
    "bentuk_respons_berdasarkan_batas_pengetahuan": "batas_pengetahuan",
    "tanpa_balasan_leksikal": "fungsi_sosial",
    "klarifikasi_frame_yang_belum_lengkap": "frame_belum_lengkap",
}

_ACTION_TO_SPEECH_ACT = {
    "realisasikan_pertanyaan_penilaian": "pertanyaan",
    "realisasikan_pertanyaan_preferensi": "pertanyaan",
    "ajukan_pertanyaan_lanjutan": "pertanyaan",
    "realisasikan_proposisi": "jawaban",
    "realisasikan_proposisi_kontekstual": "pernyataan",
    "realisasikan_beberapa_proposisi_kontekstual": "pernyataan",
    "realisasikan_frame_semantik": "mengikuti_jenis_frame",
    "realisasikan_pengakuan_fakta_pengguna": "pengakuan",
    "realisasikan_alasan_batas_persona": "jawaban_penjelasan",
    "realisasikan_fragmen_semantik": "jawaban_kontekstual",
    "bentuk_respons_berdasarkan_batas_pengetahuan": "klarifikasi_atau_abstensi",
    "tanpa_balasan_leksikal": "fungsi_sosial",
    "klarifikasi_frame_yang_belum_lengkap": "klarifikasi",
}


def buat_response_plan(kandidat, jumlah_kandidat=0):
    """Ubah kandidat terpilih menjadi kontrak makna, bukan kalimat siap pakai.

    Isi semantik dan bukti disalin apa adanya. Modul ini tidak memilih jawaban,
    menambah fakta, atau menyusun kalimat.
    """
    if kandidat is None:
        return {
            "version": 1,
            "status": "tidak_ada_rencana",
            "communicative_goal": None,
            "communicative_role": None,
            "contribution": None,
            "decision_basis": None,
            "speech_act": None,
            "content_type": None,
            "content": None,
            "evidence": [],
            "candidate_count": jumlah_kandidat,
        }
    if not isinstance(kandidat, Mapping):
        raise TypeError("Kandidat response plan harus berupa mapping.")

    aksi = kandidat.get("aksi")
    return {
        "version": 1,
        "status": "siap_direalisasikan",
        "communicative_goal": kandidat.get("tujuan_percakapan"),
        "communicative_role": kandidat.get("peran_kandidat"),
        "contribution": kandidat.get("contribution"),
        "decision_basis": deepcopy(kandidat.get("decision_basis")),
        "speech_act": _ACTION_TO_SPEECH_ACT.get(aksi, "belum_ditetapkan"),
        "content_type": _ACTION_TO_CONTENT.get(aksi, "konten_semantik"),
        "content": deepcopy(kandidat.get("isi")),
        "evidence": deepcopy(kandidat.get("bukti", [])),
        "persona": deepcopy(kandidat.get("persona")),
        "candidate_count": jumlah_kandidat,
    }
