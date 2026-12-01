from pathlib import Path

from src.dictionary_loader_v2 import muat_record_kamus as _muat_record_kamus, proyeksi_lemma_pos
from src.lexical_analyzer import analisis_leksikal
from src.morphological_analyzer import analisis_morfologi
from src.normalizer import normalisasi
from src.tokenizer import tokenisasi

KAMUS_PATH = Path(__file__).parent / "data" / "kamus.json"


def muat_record_kamus():
    """Muat record lemma/POS/makna melalui loader kamus bersama."""
    return _muat_record_kamus(KAMUS_PATH)


def muat_kamus():
    """Proyeksi kompatibilitas lemma -> POS untuk analyzer/parser lama."""
    return proyeksi_lemma_pos(muat_record_kamus())


def analisis(teks, kamus):
    token_asli = tokenisasi(teks)
    token_normal = normalisasi(token_asli)
    hasil_leksikal = analisis_leksikal(token_asli, token_normal, kamus)
    return analisis_morfologi(hasil_leksikal, kamus)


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
