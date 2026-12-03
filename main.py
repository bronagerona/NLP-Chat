from pathlib import Path

from src.dictionary_loader_v2 import muat_record_kamus as _muat_record_kamus, proyeksi_lemma_pos
from src.parser import _analisis_kamus_langsung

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
                **({"valensi": data["valensi"]} if "valensi" in data else {}),
                **({"suara": data["suara"]} if "suara" in data else {}),
            }
    return KamusLeksikal(proyeksi_lemma_pos(records), indeks_turunan)


def muat_kamus():
    """Muat lemma inti dan turunan terdaftar dari satu file kamus kanonis."""
    return proyeksi_kamus(muat_record_kamus())


def analisis(teks, kamus):
    """Tampilkan pengenalan kata yang dilakukan Parser melalui kamus langsung."""
    return _analisis_kamus_langsung(teks, kamus)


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
