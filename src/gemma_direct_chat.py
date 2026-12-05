"""Percakapan Gemma dan pengarsipan pengalaman dialog untuk pembelajaran Joni.

Perintah belajar mengarsipkan dialog lengkap sebagai data supervisi dan
mengekstrak fakta pengguna melalui Parser lokal. Arsip bukan model terlatih.
"""
import json
import os
from pathlib import Path
from collections.abc import Mapping
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from src.python_session_learner import belajar_dari_sesi
from src.chatbot import Chatbot
from src.student_model import StudentTrainer

_SYSTEM = """Kamu adalah Gemma, teman bicara berbahasa Indonesia.
Jawab pesan pengguna secara langsung, alami, dan relevan. Gunakan konteks
memori Joni bila membantu, tetapi jangan mengarang fakta. Jangan menyebut
dirimu Joni. Jangan gunakan dialog template atau mengulang pesan pengguna.
Jawab ringkas secara wajar."""

_MAX_MEMORY_BYTES = 90 * 1024 * 1024
_MAX_FACTS = 2000
_MAX_TOPICS = 500
_HISTORY_MESSAGES = 6
_MAX_SESSION_MESSAGES = 10
_MAX_LEARNED_CONVERSATIONS = 2000
_DEFAULT_TIMEOUT = object()


class GemmaDirectChat:
    """Klien chat lokal; pembelajaran sesi berjalan sepenuhnya di Python."""

    def __init__(self, endpoint=None, memory_path=None, timeout=120, student_path=None):
        self.endpoint = endpoint or os.environ.get("JONI_NEURAL_ENDPOINT")
        if not self.endpoint:
            raise ValueError("Atur JONI_NEURAL_ENDPOINT ke endpoint llama-server.")
        self.memory_path = Path(memory_path) if memory_path else (
            Path.home() / ".nlp-chat" / "conversation_memory.json"
        )
        self.timeout = timeout
        self.history = []
        self.session_transcript = []
        self.last_neural_error = None
        self.memory = self._load_memory()
        self.student_path = Path(student_path) if student_path else self.memory_path.with_name("student_model.json")
        self.student = StudentTrainer(self.student_path)
        self.last_learning_stats = {"facts": 0, "topics": 0, "conversations": 0}
        self.chatbot = Chatbot(
            neural_endpoint=self.endpoint,
            persistent_memory=self._neural_memory(),
        )

    def _load_memory(self):
        try:
            data = json.loads(self.memory_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            data = {}
        if not isinstance(data, dict) or data.get("version") != 1:
            data = {}
        facts = data.get("facts", [])
        topics = data.get("topics", [])
        semantic_facts = data.get("semantic_facts", [])
        return {
            "version": 1,
            "facts": [x for x in facts if isinstance(x, dict)][-_MAX_FACTS:]
            if isinstance(facts, list) else [],
            "semantic_facts": [
                x for x in semantic_facts if isinstance(x, dict)
            ][-_MAX_FACTS:] if isinstance(semantic_facts, list) else [],
            "topics": [x for x in topics if isinstance(x, str)][-_MAX_TOPICS:]
            if isinstance(topics, list) else [],
            "conversation_examples": [
                item for item in data.get("conversation_examples", [])
                if isinstance(item, dict)
                and isinstance(item.get("example_id"), str)
                and isinstance(item.get("messages"), list)
            ][-_MAX_LEARNED_CONVERSATIONS:]
            if isinstance(data.get("conversation_examples", []), list) else [],
        }

    def _request(self, messages, max_tokens=256, temperature=0.7, timeout=_DEFAULT_TIMEOUT):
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
            request_timeout = self.timeout if timeout is _DEFAULT_TIMEOUT else timeout
            with urlopen(request, timeout=request_timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace").strip()
            raise ValueError(
                f"llama-server menolak permintaan (HTTP {error.code}): {detail[:700]}"
            ) from error
        except URLError:
            raise
        content = result["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Gemma mengembalikan jawaban kosong.")
        return content.strip()

    def _memory_context(self):
        if not any(self.memory[key] for key in ("facts", "semantic_facts", "topics")):
            return ""
        compact = {
            "facts": self.memory["facts"][-12:],
            "semantic_facts": self.memory["semantic_facts"][-24:],
            "topics": self.memory["topics"][-20:],
        }
        return (
            "\n\nMemori terstruktur Joni (gunakan secara kritis):\n"
            + json.dumps(compact, ensure_ascii=False, separators=(",", ":"))
        )

    def _neural_memory(self):
        return {
            "facts": self.memory["facts"][-12:],
            "semantic_facts": self.memory["semantic_facts"][-24:],
            "topics": self.memory["topics"][-20:],
        }

    def chat(self, text):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Pesan tidak boleh kosong.")
        result = self.chatbot.kirim(
            text, speaker_id="pengguna", addressee_id="joni"
        )
        answer = result.get("respons")
        self.last_neural_error = self.chatbot.neural_generator.last_error
        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Pipeline Joni tidak menghasilkan jawaban.")
        pair = [
            {"role": "user", "content": text},
            {"role": "assistant", "content": answer},
        ]
        self.history.extend(pair)
        self.session_transcript.extend(pair)
        self.history = self.history[-_HISTORY_MESSAGES:]
        self.session_transcript = self.session_transcript[-_MAX_SESSION_MESSAGES:]
        return answer

    def learn(self, progress_fn=None):
        """Arsipkan dialog lengkap dan ekstrak klaim pengguna melalui Parser lokal."""
        def report(message):
            if progress_fn is not None:
                progress_fn(message)

        conversation = (self.session_transcript or self.history)[-_MAX_SESSION_MESSAGES:]
        self.last_learning_stats = {"facts": 0, "topics": 0, "conversations": 0}
        if not conversation:
            report("Tidak ada percakapan baru untuk dipelajari.")
            return 0

        report("Pembelajaran dimulai: Python memeriksa pesan pengguna melalui Parser...")
        from main import muat_record_kamus, proyeksi_kamus

        records = muat_record_kamus()
        dictionary = proyeksi_kamus(records)
        result = belajar_dari_sesi(conversation, records, dictionary)

        known_facts = {
            item.get("fact_id")
            for item in self.memory["semantic_facts"]
            if isinstance(item, dict)
        }
        facts_added = 0
        for fact in result["facts"]:
            fact_id = fact.get("fact_id")
            if isinstance(fact_id, str) and fact_id not in known_facts:
                self.memory["semantic_facts"].append(fact)
                known_facts.add(fact_id)
                facts_added += 1

        known_topics = {topic.casefold() for topic in self.memory["topics"]}
        topics_added = 0
        for topic in result["topics"]:
            if isinstance(topic, str) and topic.strip():
                normalized = topic.strip()[:160]
                if normalized.casefold() not in known_topics:
                    self.memory["topics"].append(normalized)
                    known_topics.add(normalized.casefold())
                    topics_added += 1

        valid_messages = [
            {"role": item["role"], "content": item["content"]}
            for item in conversation
            if isinstance(item, Mapping)
            and item.get("role") in {"user", "assistant"}
            and isinstance(item.get("content"), str)
            and item["content"].strip()
        ]
        conversation_added = 0
        if valid_messages:
            encoded = json.dumps(
                valid_messages, ensure_ascii=False, sort_keys=True,
                separators=(",", ":"),
            )
            import hashlib
            example_id = "dialog-" + hashlib.sha256(
                encoded.encode("utf-8")
            ).hexdigest()[:24]
            known_examples = {
                item["example_id"] for item in self.memory["conversation_examples"]
            }
            if example_id not in known_examples:
                self.memory["conversation_examples"].append({
                    "example_id": example_id,
                    "messages": valid_messages,
                })
                self.memory["conversation_examples"] = self.memory[
                    "conversation_examples"
                ][-_MAX_LEARNED_CONVERSATIONS:]
                conversation_added = 1

        self.memory["semantic_facts"] = self.memory["semantic_facts"][-_MAX_FACTS:]
        self.memory["topics"] = self.memory["topics"][-_MAX_TOPICS:]
        self.last_learning_stats = {
            "facts": facts_added, "topics": topics_added,
            "conversations": conversation_added,
        }
        student_stats = {"messages": 0, "tokens": 0, "steps": 0, "loss": 0.0}
        if conversation_added:
            student_stats = self.student.learn(valid_messages)

        self._save_memory()

        report(
            f"Analisis selesai — {result['stats']['user_messages']} pesan pengguna, "
            f"{result['stats']['recognized_messages']} dikenali Parser."
        )
        report(
            f"Tersimpan — {conversation_added} pengalaman percakapan lengkap, "
            f"{facts_added} fakta terstruktur, {topics_added} topik baru."
        )
        if conversation_added:
            report(
                "Student CPU diperbarui — "
                f"{student_stats['messages']} pesan, {student_stats['tokens']} token, "
                f"{student_stats['steps']} langkah pelatihan; "
                f"rata-rata loss {student_stats['loss']:.4f}. Checkpoint tersimpan."
            )
        else:
            report("Percakapan sudah pernah dipelajari; student tidak dilatih ulang.")
        self.history.clear()
        self.session_transcript.clear()
        self.chatbot.persistent_memory = self._neural_memory()
        self.chatbot.reset()
        return facts_added + topics_added + conversation_added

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
        self.chatbot.persistent_memory = self._neural_memory()
        self.chatbot.reset()


def jalankan(input_fn=input, output_fn=print, chat=None):
    """CLI percakapan langsung; belajar dipicu eksplisit oleh pengguna."""
    bot = chat if chat is not None else GemmaDirectChat()
    output_fn("Joni — ketik 'belajar' untuk menyimpan pengalaman percakapan; Ctrl+C untuk keluar.")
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
                output_fn("Pembelajaran dibatalkan; percakapan sesi tetap dipertahankan.")
            except (URLError, TimeoutError, OSError, ValueError, KeyError, IndexError, TypeError) as error:
                output_fn("Pembelajaran belum selesai: " + str(error))
            continue
        if not text.strip():
            continue
        try:
            answer = bot.chat(text)
            if getattr(bot, "last_neural_error", None):
                output_fn("Catatan: Gemma gagal — " + bot.last_neural_error)
                output_fn("Joni memakai fallback Answer Tool.")
            output_fn("Joni: " + answer)
        except (URLError, TimeoutError, OSError, ValueError, KeyError, IndexError, TypeError) as error:
            output_fn("Gemma tidak dapat menjawab: " + str(error))


if __name__ == "__main__":
    jalankan()
