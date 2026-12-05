"""Adapter generasi percakapan ke server lokal yang kompatibel dengan OpenAI API."""

import json
import os
from urllib.error import URLError
from urllib.request import Request, urlopen


_SYSTEM_PROMPT = """Anda adalah Joni, Jagoan Parser, teman bicara berbahasa Indonesia.
Tanggapi pesan terbaru secara alami dan relevan, seperti percakapan sungguhan.
Gunakan riwayat percakapan untuk memahami rujukan dan pertanyaan lanjutan.
Informasi semantik dan fakta terstruktur dari NLP-Chat adalah bukti pendukung;
jangan mengubah dugaan menjadi fakta. Jika informasi memang belum tersedia,
katakan dengan jujur. Jangan mengaku sebagai Google atau menyebut diri model
bahasa Google. Jangan menyalin pesan pengguna hanya untuk mengisi jawaban.
Jangan memakai pola jawaban tetap; susun jawaban sesuai konteks percakapan.
Jawab ringkas kecuali pengguna meminta penjelasan lebih lanjut."""


class LocalNeuralGenerator:
    """Mengirim konteks percakapan ke llama-server tanpa dependensi tambahan."""

    def __init__(self, endpoint=None, timeout=90, max_history=12):
        self.endpoint = (
            endpoint if endpoint is not None
            else os.environ.get("JONI_NEURAL_ENDPOINT")
        )
        self.timeout = timeout
        self.max_history = max_history
        self._history = []

    def _context_message(self, context):
        if not isinstance(context, dict):
            return ""
        facts = context.get("available_facts", [])
        facts_ringkas = []
        if isinstance(facts, list):
            for fact in facts[-20:]:
                if not isinstance(fact, dict):
                    continue
                facts_ringkas.append({
                    "proposition": fact.get("proposition"),
                    "provenance": fact.get("provenance"),
                    "certainty": fact.get("certainty"),
                })
        dialog = context.get("dialog_history", [])
        dialog_ringkas = []
        if isinstance(dialog, list):
            for turn in dialog[-6:]:
                if isinstance(turn, dict):
                    dialog_ringkas.append({
                        "text": turn.get("teks"),
                        "speaker": turn.get("speaker_id"),
                        "intent": turn.get("intent"),
                    })
        data = {
            "persona": context.get("persona"),
            "intent": context.get("intent"),
            "semantic_interpretation": context.get("semantic_interpretation"),
            "verified_facts": facts_ringkas,
            "answer_tool": context.get("answer_tool"),
            "response_plan": context.get("response_plan"),
            "recent_dialog_turns": dialog_ringkas,
            "persistent_memory": context.get("persistent_memory", {}),
        }
        return (
            "Konteks terstruktur dari NLP-Chat (gunakan sebagai bukti, "
            "bukan sebagai teks untuk disalin):\n"
            + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        )

    def _simpan_giliran(self, user_text, assistant_text):
        self._history.extend([
            {"role": "user", "content": user_text},
            {"role": "assistant", "content": assistant_text or ""},
        ])
        self._history = self._history[-self.max_history:]

    def generate(self, user_text, context=None, fallback_response=None):
        """Hasilkan jawaban; None berarti adapter nonaktif atau gagal."""
        if not self.endpoint:
            return None
        # llama.cpp's Gemma template accepts one system message, then
        # strictly alternating user/assistant turns. Keep the system prompt
        # and structured context together so they are not parsed as two
        # consecutive system messages.
        system_content = _SYSTEM_PROMPT
        context_message = self._context_message(context)
        if context_message:
            system_content += "\n\n" + context_message
        messages = [{"role": "system", "content": system_content}]
        messages.extend(self._history)
        messages.append({"role": "user", "content": user_text})
        payload = {
            "model": "local-model",
            "messages": messages,
            "temperature": 0.7,
            "top_p": 0.9,
            "max_tokens": 160,
            "stream": False,
        }
        request = Request(
            self.endpoint,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
            content = result["choices"][0]["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                raise ValueError("Server neural mengembalikan jawaban kosong.")
        except (URLError, TimeoutError, OSError, ValueError, KeyError, IndexError, TypeError):
            self._simpan_giliran(user_text, fallback_response)
            return None
        content = content.strip()
        self._simpan_giliran(user_text, content)
        return content

    def reset(self):
        """Hapus riwayat neural saat sesi percakapan direset."""
        self._history.clear()
