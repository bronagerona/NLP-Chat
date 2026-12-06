"""Pencarian jawaban dari memori dialog Joni (tanpa model generatif)."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

_TOKEN_RE = re.compile(r"[\\w]+", re.UNICODE)


def _tokens(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.casefold())


class DialogRetriever:
    def __init__(self, memory_path="data/pengetahuan_dialog.json"):
        data = json.loads(Path(memory_path).read_text(encoding="utf-8"))
        if data.get("format") != "joni-dialog-memory" or data.get("version") != 1:
            raise ValueError("Format memori dialog Joni tidak dikenal.")
        self.idf = data["idf"]
        self.examples = data["examples"]

    def search(self, query: str, limit: int = 3) -> list[dict]:
        query_tokens = set(_tokens(query))
        if not query_tokens:
            return []
        scored = []
        for item in self.examples:
            doc = item["tokens"]
            common = query_tokens.intersection(doc)
            if not common:
                continue
            # Skor cosine pada bobot TF-IDF sederhana.
            q_weights = {t: self.idf.get(t, 0.0) for t in query_tokens}
            d_weights = {t: tf * self.idf.get(t, 0.0) for t, tf in doc.items()}
            dot = sum(q_weights[t] * d_weights.get(t, 0.0) for t in common)
            q_norm = math.sqrt(sum(v * v for v in q_weights.values()))
            d_norm = math.sqrt(sum(v * v for v in d_weights.values()))
            score = dot / (q_norm * d_norm) if q_norm and d_norm else 0.0
            scored.append({
                "score": round(score, 6),
                "instruction": item["instruction"],
                "response": item["response"],
            })
        scored.sort(key=lambda row: row["score"], reverse=True)
        return scored[:max(1, int(limit))]

    def answer(self, query: str, threshold: float = 0.12) -> str | None:
        results = self.search(query, limit=1)
        if not results or results[0]["score"] < threshold:
            return None
        return results[0]["response"]
