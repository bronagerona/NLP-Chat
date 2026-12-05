"""Student bahasa mini yang dapat dilatih bertahap hanya dengan Python standar.

Model ini adalah language model kata sederhana (embedding + softmax), bukan
chatbot matang. Ia mempelajari prediksi token berikutnya dari aliran dialog.
"""
import json
import math
import random
import re
from pathlib import Path


_TOKEN_RE = re.compile(r"\w+|[^\w\s]", re.UNICODE)
_SPECIAL = ("<pad>", "<unk>", "<user>", "<assistant>", "<eos>")


class StudentModel:
    """Language model neural kecil untuk eksperimen pembelajaran CPU bertahap."""

    def __init__(self, path, dimension=16, context_size=4, seed=17):
        self.path = Path(path)
        self.dimension = dimension
        self.context_size = context_size
        self.vocab = list(_SPECIAL)
        self.token_to_id = {token: index for index, token in enumerate(self.vocab)}
        self.embeddings = []
        self.output_weights = []
        self.bias = []
        self.training_steps = 0
        self.trained_messages = 0
        self._rng = random.Random(seed)
        self._add_tokens(_SPECIAL)

    @staticmethod
    def tokenize(text):
        return _TOKEN_RE.findall(text.casefold())

    def _new_row(self):
        return [self._rng.uniform(-0.04, 0.04) for _ in range(self.dimension)]

    def _add_tokens(self, tokens):
        added = 0
        for token in tokens:
            if token not in self.token_to_id:
                self.token_to_id[token] = len(self.vocab)
                self.vocab.append(token)
                self.embeddings.append(self._new_row())
                self.output_weights.append(self._new_row())
                self.bias.append(0.0)
                added += 1
        return added

    def _context_vector(self, context_ids):
        ids = context_ids[-self.context_size:]
        if not ids:
            ids = [0]
        scale = 1.0 / len(ids)
        return [
            sum(self.embeddings[token_id][column] for token_id in ids) * scale
            for column in range(self.dimension)
        ], ids

    def _train_one(self, context_ids, target_id, learning_rate):
        hidden, used_ids = self._context_vector(context_ids)
        logits = [
            sum(weight * value for weight, value in zip(row, hidden)) + self.bias[index]
            for index, row in enumerate(self.output_weights)
        ]
        maximum = max(logits)
        exps = [math.exp(max(-30.0, value - maximum)) for value in logits]
        total = sum(exps)
        probabilities = [value / total for value in exps]

        hidden_gradient = [0.0] * self.dimension
        for index, probability in enumerate(probabilities):
            gradient = probability - (1.0 if index == target_id else 0.0)
            old_row = self.output_weights[index][:]
            for column in range(self.dimension):
                hidden_gradient[column] += gradient * old_row[column]
                self.output_weights[index][column] -= (
                    learning_rate * gradient * hidden[column]
                )
            self.bias[index] -= learning_rate * gradient

        scale = learning_rate / len(used_ids)
        for token_id in used_ids:
            for column in range(self.dimension):
                self.embeddings[token_id][column] -= (
                    scale * hidden_gradient[column]
                )
        self.training_steps += 1
        return -math.log(max(probabilities[target_id], 1e-12))

    def train(self, messages, epochs=2, learning_rate=0.04):
        """Latih prediksi token berikutnya dari paling banyak 10 pesan dialog."""
        if not isinstance(messages, list):
            raise TypeError("Pesan pelatihan harus berupa list.")
        clean = [
            item for item in messages
            if isinstance(item, dict)
            and item.get("role") in ("user", "assistant")
            and isinstance(item.get("content"), str)
            and item["content"].strip()
        ][-10:]
        if not clean:
            return {"messages": 0, "tokens": 0, "steps": 0, "loss": 0.0}

        tokenized = []
        all_tokens = []
        for item in clean:
            role_token = "<user>" if item["role"] == "user" else "<assistant>"
            tokens = [role_token] + self.tokenize(item["content"]) + ["<eos>"]
            tokenized.append(tokens)
            all_tokens.extend(tokens)
        self._add_tokens(all_tokens)

        sequence = [
            self.token_to_id[token]
            for message in tokenized
            for token in message
        ]
        if len(sequence) < 2:
            return {"messages": len(clean), "tokens": len(sequence), "steps": 0, "loss": 0.0}

        steps_before = self.training_steps
        total_loss = 0.0
        updates = 0
        for _ in range(max(1, int(epochs))):
            history = [0] * self.context_size
            for target_id in sequence:
                total_loss += self._train_one(history, target_id, learning_rate)
                updates += 1
                history.append(target_id)
                history = history[-self.context_size:]
        self.trained_messages += len(clean)
        self.save()
        return {
            "messages": len(clean),
            "tokens": len(sequence),
            "steps": self.training_steps - steps_before,
            "loss": total_loss / max(1, updates),
        }

    def generate(self, prompt_messages, max_tokens=48):
        """Hasilkan kelanjutan teks dari konteks dialog; eksperimental."""
        history = []
        for item in prompt_messages[-10:]:
            if not isinstance(item, dict) or item.get("role") not in ("user", "assistant"):
                continue
            role = "<user>" if item["role"] == "user" else "<assistant>"
            history.append(self.token_to_id.get(role, 1))
            history.extend(
                self.token_to_id.get(token, 1)
                for token in self.tokenize(str(item.get("content", "")))
            )
            history.append(self.token_to_id.get("<eos>", 4))
        history.append(self.token_to_id.get("<assistant>", 3))
        generated = []
        for _ in range(max(1, int(max_tokens))):
            hidden, _ = self._context_vector(history)
            logits = [
                sum(weight * value for weight, value in zip(row, hidden)) + self.bias[index]
                for index, row in enumerate(self.output_weights)
            ]
            next_id = max(range(len(logits)), key=logits.__getitem__)
            if next_id == self.token_to_id["<eos>"]:
                break
            if next_id in (0, 2, 3):
                break
            generated.append(self.vocab[next_id])
            history.append(next_id)
            history = history[-self.context_size:]
        text = ""
        for token in generated:
            if re.fullmatch(r"[^\w\s]", token, re.UNICODE):
                text += token
            else:
                text += (" " if text else "") + token
        return text.strip()

    def save(self):
        data = {
            "version": 1,
            "dimension": self.dimension,
            "context_size": self.context_size,
            "vocab": self.vocab,
            "embeddings": self.embeddings,
            "output_weights": self.output_weights,
            "bias": self.bias,
            "training_steps": self.training_steps,
            "trained_messages": self.trained_messages,
        }
        encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(encoded, encoding="utf-8")
        temporary.replace(self.path)

    def load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            return False
        if not isinstance(data, dict) or data.get("version") != 1:
            return False
        vocab = data.get("vocab")
        embeddings = data.get("embeddings")
        output_weights = data.get("output_weights")
        bias = data.get("bias")
        dimension = data.get("dimension")
        if (
            not isinstance(vocab, list) or not vocab
            or not all(isinstance(token, str) for token in vocab)
            or len(set(vocab)) != len(vocab)
            or not isinstance(dimension, int) or dimension < 1
            or not isinstance(embeddings, list) or len(embeddings) != len(vocab)
            or not isinstance(output_weights, list) or len(output_weights) != len(vocab)
            or not isinstance(bias, list) or len(bias) != len(vocab)
        ):
            return False
        if any(
            not isinstance(row, list) or len(row) != dimension
            or any(not isinstance(value, (int, float)) or not math.isfinite(value) for value in row)
            for row in embeddings + output_weights
        ):
            return False
        if any(not isinstance(value, (int, float)) or not math.isfinite(value) for value in bias):
            return False
        self.dimension = dimension
        self.context_size = max(1, int(data.get("context_size", 4)))
        self.vocab = vocab
        self.token_to_id = {token: index for index, token in enumerate(vocab)}
        self.embeddings = embeddings
        self.output_weights = output_weights
        self.bias = bias
        self.training_steps = max(0, int(data.get("training_steps", 0)))
        self.trained_messages = max(0, int(data.get("trained_messages", 0)))
        return True


class StudentTrainer:
    """Pengelola model student lokal; tidak memanggil Gemma atau jaringan."""

    def __init__(self, path):
        self.model = StudentModel(path)
        self.model.load()

    def learn(self, messages):
        return self.model.train(messages)

    def generate(self, messages, max_tokens=48):
        return self.model.generate(messages, max_tokens=max_tokens)
