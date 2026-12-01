"""Antarmuka terminal untuk NLP-Chat."""

from src.chatbot import Chatbot


def jalankan(chatbot=None, input_fn=input, output_fn=print):
    """Jalankan sesi interaktif; fungsi I/O dapat diganti saat pengujian."""
    bot = chatbot if chatbot is not None else Chatbot()
    output_fn("NLP-Chat — ketik 'keluar' untuk berhenti, 'reset' untuk sesi baru.")
    while True:
        try:
            teks = input_fn("Kamu: ")
        except (EOFError, KeyboardInterrupt):
            output_fn("\nSistem: Sampai jumpa!")
            break

        perintah = teks.strip().lower()
        if perintah == "keluar":
            output_fn("Sistem: Sampai jumpa!")
            break
        if perintah == "reset":
            bot.reset()
            output_fn("Sistem: Konteks percakapan sudah direset.")
            continue

        try:
            hasil = bot.kirim(teks)
            if hasil["respons"] is None:
                output_fn(f"Sistem: [fungsi ujaran dikenali: {hasil['fungsi_ujaran']}]")
            else:
                output_fn(f"Sistem: {hasil['respons']}")
        except (TypeError, ValueError, KeyError) as error:
            output_fn(f"Sistem: Pesan tidak dapat diproses ({error}).")


if __name__ == "__main__":
    jalankan()
