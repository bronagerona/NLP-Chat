from pathlib import Path

from src.dictionary_loader_v2 import muat_record_kamus as _muat_record_kamus, proyeksi_lemma_pos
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


def proyeksi_kamus(records):
    """Bentuk indeks lemma dan turunan dari record kamus yang sama."""
    indeks_turunan = {}
    for lemma, record in records.items():
        for bentuk, data in record.get("turunan", {}).items():
            indeks_turunan[bentuk] = {
                "lemma": lemma,
                "pos": data["pos"],
                "pola": data["pola"],
            }
    return KamusLeksikal(proyeksi_lemma_pos(records), indeks_turunan)


def muat_kamus():
    """Muat lemma inti dan turunan terdaftar dari satu file kamus kanonis."""
    return proyeksi_kamus(muat_record_kamus())


def analisis(teks, kamus):
    # Analyzer lama hanya dipertahankan untuk antarmuka diagnostik mandiri,
    # bukan diimpor atau dipanggil oleh runtime percakapan.
    from src.morphological_analyzer import analisis_morfologi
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
