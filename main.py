import json
from pathlib import Path

from src.normalizer import normalisasi
from src.tokenizer import tokenisasi

KAMUS_PATH = Path(__file__).parent / "data" / "kamus.json"


def muat_kamus():
    """Muat kamus kata -> satu label POS dari file JSON."""
    with KAMUS_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def analisis_leksikal(token_asli, token_normal, kamus):
    """Ambil satu POS tetap berdasarkan token yang sudah dinormalisasi."""
    return {
        "kata": token_asli,
        "token_normal": token_normal,
        "pos": kamus.get(token_normal, "tidak_dikenal")
    }


def analisis(teks, kamus):
    token_asli = tokenisasi(teks)
    token_normal = normalisasi(token_asli)

    hasil = []
    for asli, normal in zip(token_asli, token_normal):
        if normal and normal[0].isalnum():
            hasil.append(analisis_leksikal(asli, normal, kamus))
        else:
            hasil.append({
                "kata": asli,
                "token_normal": normal,
                "pos": "tanda_baca"
            })
    return hasil


def main():
    kamus = muat_kamus()
    print("NLP-Chat — ketik 'keluar' untuk berhenti.")
    while True:
        teks = input("\nKamu: ").strip()
        if teks.lower() == "keluar":
            print("Sistem: Sampai jumpa!")
            break
        for item in analisis(teks, kamus):
            print(f"{item['kata']} -> {item['pos']}")


if __name__ == "__main__":
    main()
