import json
import re
from pathlib import Path

KAMUS_PATH = Path(__file__).parent / "data" / "kamus.json"


def muat_kamus():
    """Muat kamus kata -> satu label POS dari file JSON."""
    with KAMUS_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def tokenisasi(teks):
    """Pisahkan teks menjadi token kata dan tanda baca."""
    return re.findall(r"[\w]+|[^\w\s]", teks.lower(), flags=re.UNICODE)


def analisis_leksikal(token, kamus):
    """Ambil satu POS tetap untuk setiap kata yang terdaftar."""
    return {
        "kata": token,
        "pos": kamus.get(token, "tidak_dikenal")
    }


def analisis(teks, kamus):
    hasil = []
    for token in tokenisasi(teks):
        if token.isalnum() or "_" in token:
            hasil.append(analisis_leksikal(token, kamus))
        else:
            hasil.append({"kata": token, "pos": "tanda_baca"})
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
