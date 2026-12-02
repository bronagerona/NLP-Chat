from pathlib import Path

from src.dictionary_loader_v2 import muat_record_kamus as _muat_record_kamus, proyeksi_lemma_pos
from src.morphological_analyzer import analisis_morfologi
from src.normalizer import normalisasi
from src.tokenizer import tokenisasi

KAMUS_PATH = Path(__file__).parent / "data" / "kamus.json"


def muat_record_kamus():
    """Muat record lemma/POS/makna melalui loader kamus bersama."""
    return _muat_record_kamus(KAMUS_PATH)


class KamusLeksikal(dict):
    """Mapping lemma -> POS dengan indeks bentuk turunan terdaftar."""

    def __init__(self, dasar, turunan):
        super().__init__(dasar)
        self.turunan = turunan


def muat_kamus():
    """Muat lemma inti dan indeks turunan dari satu file kamus kanonis."""
    records = muat_record_kamus()
    indeks_turunan = {}
    for lemma, record in records.items():
        for bentuk, pos in record.get("turunan", {}).items():
            indeks_turunan[bentuk] = {
                "lemma": lemma,
                "pos": pos["pos"],
                "pola": pos["pola"],
            }
    return KamusLeksikal(proyeksi_lemma_pos(records), indeks_turunan)


def analisis(teks, kamus):
    token_asli = tokenisasi(teks)
    token_normal = normalisasi(token_asli)
    return analisis_morfologi(token_asli, token_normal, kamus)


def main():
    kamus = muat_kamus()
    print("NLP-Chat — ketik 'keluar' untuk berhenti.")
    while True:
        teks = input("\nKamu: ").strip()
        if teks.lower() == "keluar":
            print("Sistem: Sampai jumpa!")
            break
        for item in analisis(teks, kamus):
            lemma = item["lemma"] or "-"
            print(f"{item['kata']} -> lemma: {lemma} | POS: {item['pos']}")


if __name__ == "__main__":
    main()
