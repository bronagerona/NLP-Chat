"""Percakapan langsung dengan Gemma dan pembelajaran memori Joni.

Jalur ini melewati parser/Answer Tool agar percakapan bebas tidak tertunda
oleh pipeline Joni. Transkrip hanya disimpan sementara di memori sesi;
yang persisten hanya hasil ekstraksi pengetahuan terstruktur.
"""
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

_SYSTEM = """Kamu adalah Gemma, teman bicara berbahasa Indonesia.
Jawab pesan pengguna secara langsung, alami, dan relevan. Gunakan konteks
memori Joni bila membantu, tetapi jangan mengarang fakta. Jangan menyebut
dirimu Joni. Jangan gunakan dialog template atau mengulang pesan pengguna.
Jawab ringkas secara wajar."""

_LEARN_SYSTEM = """Ekstrak pengetahuan jangka panjang dari potongan percakapan ini.
Keluarkan hanya JSON valid:
{"facts":[{"content":"...","category":"...","source":"user|assistant|accepted","confidence":"high|medium"}],"topics":["..."]}
Ambil pernyataan pengguna tentang preferensi, tujuan, keputusan, fakta proyek,
dan konteks yang berguna lagi. Prioritaskan pernyataan eksplisit pengguna.
Pernyataan asisten hanya boleh disimpan bila pengguna jelas menyetujuinya.
Jangan mengarang atau menyimpulkan fakta pribadi. Abaikan basa-basi, dugaan,
dan informasi sementara. Gabungkan duplikasi dalam potongan ini.
Jangan menyalin dialog atau membuat ringkasan transkrip. JSON saja."""

_MAX_MEMORY_BYTES = 90 * 1024 * 1024
_MAX_FACTS = 2000
_MAX_TOPICS = 500
_HISTORY_MESSAGES = 6          # tiga pertukaran terakhir untuk respons cepat
_LEARN_CHUNK_MESSAGES = 6      # tiga pertukaran per permintaan ekstraksi


class GemmaDirectChat:
    """Klien chat lokal dengan memori persisten hasil ekstraksi."""

    def __init__(self, endpoint=None, memory_path=None, timeout=120):
        self.endpoint = endpoint or os.environ.get("JONI_NEURAL_ENDPOINT")
        if not self.endpoint:
            raise ValueError("Atur JONI_NEURAL_ENDPOINT ke endpoint llama-server.")
        self.memory_path = Path(memory_path) if memory_path else (
            Path.home() / ".nlp-chat" / "conversation_memory.json"
        )
        self.timeout = timeout
        self.history = []
        self.session_transcript = []
        self.memory = self._load_memory()

    def _load_memory(self):
        try:
            raw = self.memory_path.read_text(encoding="utf-8")
            data = json.loads(raw)
        except (OSError, UnicodeError, json.JSONDecodeError):
            return {"version": 1, "facts": [], "topics": []}
        if not isinstance(data, dict) or data.get("version") != 1:
            return {"version": 1, "facts": [], "topics": []}
        facts = data.get("facts", [])
        topics = data.get("topics", [])
        if not isinstance(facts, list) or not isinstance(topics, list):
            return {"version": 1, "facts": [], "topics": []}
        return {
            "version": 1,
            "facts": [x for x in facts if isinstance(x, dict)][-_MAX_FACTS:],
            "topics": [x for x in topics if isinstance(x, str)][-_MAX_TOPICS:],
        }

    def _request(self, messages, max_tokens=256, temperature=0.7):
        payload = {
            "model": "local-model",
            "messages": messages,
            "temperature": temperature,
            "top_p": 0.9,
            "max_tokens": max_tokens,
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
        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace").strip()
            raise ValueError(
                f"llama-server menolak permintaan (HTTP {error.code}): {detail[:700]}"
            ) from error
        content = result["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Gemma mengembalikan jawaban kosong.")
        return content.strip()

    def _memory_context(self):
        if not self.memory["facts"] and not self.memory["topics"]:
            return ""
        compact = {
            "facts": self.memory["facts"][-24:],
            "topics": self.memory["topics"][-15:],
        }
        return (
            "\n\nMemori penting Joni (gunakan secara kritis):\n"
            + json.dumps(compact, ensure_ascii=False, separators=(",", ":"))
        )

    def chat(self, text):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Pesan tidak boleh kosong.")
        messages = [{"role": "system", "content": _SYSTEM + self._memory_context()}]
        messages.extend(self.history)
        messages.append({"role": "user", "content": text})
        answer = self._request(messages, max_tokens=192)
        pair = [
            {"role": "user", "content": text},
            {"role": "assistant", "content": answer},
        ]
        self.history.extend(pair)
        self.session_transcript.extend(pair)
        self.history = self.history[-_HISTORY_MESSAGES:]
        self.session_transcript = self.session_transcript[-80:]
        return answer

    @staticmethod
    def _parse_learning_result(raw):
        """Terima JSON langsung atau JSON yang dibungkus code fence."""
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[-1]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3].strip()
        try:
            result = json.loads(cleaned)
        except json.JSONDecodeError:
            start, end = cleaned.find("{"), cleaned.rfind("}")
            if start < 0 or end <= start:
                raise ValueError("Gemma tidak menghasilkan objek JSON pembelajaran.")
            try:
                result = json.loads(cleaned[start:end + 1])
            except json.JSONDecodeError as error:
                raise ValueError("JSON pembelajaran dari Gemma tidak valid.") from error
        if not isinstance(result, dict):
            raise ValueError("Hasil pembelajaran bukan objek JSON.")
        facts, topics = result.get("facts", []), result.get("topics", [])
        if not isinstance(facts, list) or not isinstance(topics, list):
            raise ValueError("Struktur memori hasil pembelajaran tidak valid.")
        return facts, topics

    def _merge_learning(self, facts, topics):
        known = {
            str(item.get("content", "")).casefold()
            for item in self.memory["facts"] if isinstance(item, dict)
        }
        added = 0
        for item in facts:
            if not isinstance(item, dict):
                continue
            content = item.get("content")
            source = item.get("source")
            confidence = item.get("confidence")
            category = item.get("category")
            if (
                not isinstance(content, str) or not content.strip()
                or source not in {"user", "assistant", "accepted"}
                or confidence not in {"high", "medium"}
                or not isinstance(category, str) or not category.strip()
            ):
                continue
            content = content.strip()[:500]
            key = content.casefold()
            if key in known:
                continue
            self.memory["facts"].append({
                "content": content,
                "category": category.strip()[:80],
                "source": source,
                "confidence": confidence,
            })
            known.add(key)
            added += 1

        known_topics = {topic.casefold() for topic in self.memory["topics"]}
        for topic in topics:
            if isinstance(topic, str) and topic.strip():
                topic = topic.strip()[:160]
                if topic.casefold() not in known_topics:
                    self.memory["topics"].append(topic)
                    known_topics.add(topic.casefold())

        self.memory["facts"] = self.memory["facts"][-_MAX_FACTS:]
        self.memory["topics"] = self.memory["topics"][-_MAX_TOPICS:]
        return added

    def learn(self):
        """Ekstrak per potongan kecil dan simpan bertahap agar tidak hilang."""
        conversation = self.session_transcript or self.history
        if not conversation:
            return 0

        added_total = 0
        chunks = [
            conversation[index:index + _LEARN_CHUNK_MESSAGES]
            for index in range(0, len(conversation), _LEARN_CHUNK_MESSAGES)
        ]
        for number, chunk in enumerate(chunks, start=1):
            prompt = (
                f"Bagian {number} dari {len(chunks)} percakapan. "
                "Ekstrak hanya pengetahuan yang memenuhi aturan.\n"
                + json.dumps(chunk, ensure_ascii=False, separators=(",", ":"))
            )
            raw = self._request(
                [
                    {"role": "system", "content": _LEARN_SYSTEM},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=384,
                temperature=0.1,
            )
            facts, topics = self._parse_learning_result(raw)
            added_total += self._merge_learning(facts, topics)
            # Simpan setiap bagian: kegagalan bagian berikutnya tidak menghapus hasil.
            self._save_memory()

        self.history.clear()
        self.session_transcript.clear()
        return added_total

    def _save_memory(self):
        payload = json.dumps(self.memory, ensure_ascii=False, indent=2) + "\n"
        encoded = payload.encode("utf-8")
        if len(encoded) > _MAX_MEMORY_BYTES:
            raise ValueError("Memori melewati batas penyimpanan 90 MiB.")
        self.memory_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.memory_path.with_suffix(self.memory_path.suffix + ".tmp")
        temporary.write_bytes(encoded)
        temporary.replace(self.memory_path)

    def reset_session(self):
        self.history.clear()
        self.session_transcript.clear()


def jalankan(input_fn=input, output_fn=print, chat=None):
    """CLI percakapan langsung; pembelajaran otomatis saat sesi ditutup."""
    bot = chat if chat is not None else GemmaDirectChat()
    output_fn("Gemma langsung — Joni akan mempelajari hasil percakapan saat sesi berakhir.")
    try:
        while True:
            try:
                text = input_fn("Kamu: ")
            except (EOFError, KeyboardInterrupt):
                output_fn("")
                break
            command = text.strip().lower()
            if command in {"keluar", "exit", "quit"}:
                break
            if command == "reset":
                bot.reset_session()
                output_fn("Konteks sesi direset. Memori pembelajaran tetap disimpan.")
                continue
            if not text.strip():
                continue
            try:
                output_fn("Gemma: " + bot.chat(text))
            except (URLError, TimeoutError, OSError, ValueError, KeyError, IndexError, TypeError) as error:
                output_fn("Gemma tidak dapat menjawab: " + str(error))
    finally:
        if bot.session_transcript:
            try:
                count = bot.learn()
                output_fn(f"Joni mempelajari {count} pengetahuan baru.")
            except (URLError, TimeoutError, OSError, ValueError, KeyError, IndexError, TypeError) as error:
                output_fn("Pembelajaran sesi ini belum sepenuhnya tersimpan: " + str(error))


if __name__ == "__main__":
    jalankan()
