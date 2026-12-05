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

_LEARN_SYSTEM = """Pelajari informasi yang berguna untuk percakapan Joni berikutnya.
Keluarkan hanya JSON valid dengan bentuk:
{"facts":[{"content":"...","category":"...","source":"user|assistant|accepted","confidence":"high|medium"}],"topics":["..."]}
Fakta: simpan pernyataan eksplisit pengguna tentang preferensi, tujuan,
keputusan, fakta proyek, atau konteks pribadi yang berguna lagi. Pernyataan
asisten hanya boleh disimpan sebagai fakta jika pengguna jelas menyetujuinya.
Jangan mengarang atau menyimpulkan fakta pribadi.
Topik: simpan tema atau konsep substantif yang benar-benar dibahas dan berguna
untuk menyambung percakapan, termasuk pertanyaan pengguna yang belum terjawab.
Topik bukan kalimat dialog, bukan jawaban template, dan bukan tebakan minat
pribadi. Gunakan label singkat, misalnya "pemahaman dalam percakapan".
Abaikan sapaan, instruksi tes, teks yang hanya ditempel ulang, dan basa-basi.
Hindari duplikasi. Jika tidak ada fakta atau topik yang layak, gunakan array
kosong. JSON saja."""

_MAX_MEMORY_BYTES = 90 * 1024 * 1024
_MAX_FACTS = 2000
_MAX_TOPICS = 500
_HISTORY_MESSAGES = 6          # tiga pertukaran terakhir untuk respons cepat
_LEARN_CHUNK_MESSAGES = 4      # dua pertukaran agar prompt ekstraksi tetap kecil
_LEARN_MESSAGE_CHARS = 320    # cegah jawaban panjang memenuhi konteks model
_DEFAULT_TIMEOUT = object()   # bedakan timeout bawaan dari permintaan tanpa batas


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
        self.last_learning_stats = {"facts": 0, "topics": 0}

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

    def _request(self, messages, max_tokens=256, temperature=0.7, timeout=_DEFAULT_TIMEOUT, json_mode=False):
        payload = {
            "model": "local-model",
            "messages": messages,
            "temperature": temperature,
            "top_p": 0.9,
            "max_tokens": max_tokens,
            "stream": False,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        request = Request(
            self.endpoint,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            request_timeout = self.timeout if timeout is _DEFAULT_TIMEOUT else timeout
            with urlopen(request, timeout=request_timeout) as response:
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
        facts_added = 0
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
            facts_added += 1

        known_topics = {topic.casefold() for topic in self.memory["topics"]}
        topics_added = 0
        for topic in topics:
            if isinstance(topic, str) and topic.strip():
                topic = topic.strip()[:160]
                if topic.casefold() not in known_topics:
                    self.memory["topics"].append(topic)
                    known_topics.add(topic.casefold())
                    topics_added += 1

        self.memory["facts"] = self.memory["facts"][-_MAX_FACTS:]
        self.memory["topics"] = self.memory["topics"][-_MAX_TOPICS:]
        return facts_added, topics_added

    def learn(self, progress_fn=None):
        """Ekstrak fakta dan topik per potongan kecil, lalu simpan bertahap."""
        def report(message):
            if progress_fn is not None:
                progress_fn(message)

        conversation = self.session_transcript or self.history
        self.last_learning_stats = {"facts": 0, "topics": 0}
        if not conversation:
            report("Tidak ada percakapan baru untuk dipelajari.")
            return 0

        def request_learning(messages, max_tokens):
            return self._request(
                messages, max_tokens=max_tokens, temperature=0.0,
                timeout=None, json_mode=True,
            )

        chunks = [conversation[i:i + _LEARN_CHUNK_MESSAGES] for i in range(0, len(conversation), _LEARN_CHUNK_MESSAGES)]
        report(f"Pembelajaran dimulai: {len(conversation) // 2} pertukaran, {len(chunks)} bagian.")
        for number, chunk in enumerate(chunks, start=1):
            report(f"Bagian {number}/{len(chunks)}: Gemma sedang mengekstrak fakta dan topik...")
            compact_chunk = [
                {"role": message["role"], "content": message["content"][:_LEARN_MESSAGE_CHARS]}
                for message in chunk
            ]
            prompt = (
                f"Bagian {number} dari {len(chunks)} percakapan. "
                "Ambil fakta eksplisit dan topik substantif sesuai aturan. "
                "Buat hasil sesingkat mungkin.\n"
                + json.dumps(compact_chunk, ensure_ascii=False, separators=(",", ":"))
            )
            messages = [
                {"role": "system", "content": _LEARN_SYSTEM},
                {"role": "user", "content": prompt},
            ]
            raw = request_learning(messages, max_tokens=256)
            try:
                facts, topics = self._parse_learning_result(raw)
            except ValueError:
                report(f"Bagian {number}: format hasil belum valid, mencoba ulang...")
                retry_messages = [
                    {
                        "role": "system",
                        "content": _LEARN_SYSTEM
                        + "\nPENTING: keluarkan satu objek JSON lengkap saja. "
                        "Batasi setiap fakta/topik menjadi frasa singkat. Jangan sertakan Markdown atau penjelasan.",
                    },
                    {"role": "user", "content": prompt},
                ]
                raw = request_learning(retry_messages, max_tokens=384)
                facts, topics = self._parse_learning_result(raw)
            fact_count, topic_count = self._merge_learning(facts, topics)
            self.last_learning_stats["facts"] += fact_count
            self.last_learning_stats["topics"] += topic_count
            self._save_memory()
            report(
                f"Bagian {number}/{len(chunks)} selesai — {fact_count} fakta baru, "
                f"{topic_count} topik baru; tersimpan."
            )

        self.history.clear()
        self.session_transcript.clear()
        total = sum(self.last_learning_stats.values())
        report(
            "Pembelajaran selesai — "
            f"{self.last_learning_stats['facts']} fakta baru dan "
            f"{self.last_learning_stats['topics']} topik baru ({total} entri)."
        )
        return total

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
    """CLI percakapan langsung; perintah belajar memulai pembelajaran secara eksplisit."""
    bot = chat if chat is not None else GemmaDirectChat()
    output_fn("Gemma langsung — ketik 'belajar' untuk mempelajari sesi; Ctrl+C untuk keluar.")
    while True:
        try:
            text = input_fn("Kamu: ")
        except (EOFError, KeyboardInterrupt):
            output_fn("")
            break

        command = text.strip().lower()
        if command == "reset":
            bot.reset_session()
            output_fn("Konteks sesi direset. Memori pembelajaran tetap disimpan.")
            continue
        if command == "belajar":
            if not bot.session_transcript:
                output_fn("Belum ada percakapan baru untuk dipelajari.")
                continue
            try:
                bot.learn(progress_fn=output_fn)
            except KeyboardInterrupt:
                output_fn("Pembelajaran dibatalkan. Bagian yang sudah selesai tetap tersimpan; percakapan yang tersisa dipertahankan.")
            except (URLError, TimeoutError, OSError, ValueError, KeyError, IndexError, TypeError) as error:
                output_fn("Pembelajaran belum selesai: " + str(error))
            continue
        if not text.strip():
            continue
        try:
            output_fn("Gemma: " + bot.chat(text))
        except (URLError, TimeoutError, OSError, ValueError, KeyError, IndexError, TypeError) as error:
            output_fn("Gemma tidak dapat menjawab: " + str(error))


if __name__ == "__main__":
    jalankan()
