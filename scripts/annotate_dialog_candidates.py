#!/usr/bin/env python3
"""Anotasi manual kandidat dialog secara lokal tanpa menyalin teks korpus."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

RELATIONS = {
    "1": "answer",
    "2": "follow_up_question",
    "3": "acknowledgement_or_acceptance",
    "4": "correction",
    "5": "refusal",
    "6": "social_exchange",
    "7": "other",
}


def load_annotated(path: Path) -> set[int]:
    done: set[int] = set()
    if not path.exists():
        return done
    with path.open("r", encoding="utf-8") as stream:
        for line in stream:
            try:
                row = json.loads(line)
                done.add(int(row["source_line"]))
            except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                continue
    return done


def sample_candidates(source: Path, excluded: set[int], per_group: int, seed: int):
    rng = random.Random(seed)
    buckets: dict[str, list[dict]] = {}
    counts: dict[str, int] = {}
    with source.open("r", encoding="utf-8") as stream:
        for line in stream:
            try:
                row = json.loads(line)
                line_no = int(row["source_line"])
                utterances = row["utterances"]
                group = row["candidate_group"]
                if line_no in excluded or len(utterances) != 2:
                    continue
                if not isinstance(group, str):
                    continue
            except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                continue
            counts[group] = counts.get(group, 0) + 1
            bucket = buckets.setdefault(group, [])
            item = {"source_line": line_no, "candidate_group": group, "utterances": utterances}
            if len(bucket) < per_group:
                bucket.append(item)
            else:
                pos = rng.randrange(counts[group])
                if pos < per_group:
                    bucket[pos] = item
    return [item for group in sorted(buckets) for item in buckets[group]]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Tinjau kandidat dialog; hanya label minimal yang disimpan."
    )
    parser.add_argument(
        "source", nargs="?", type=Path,
        default=Path.home() / "indo_gru_learning" / "dialog_pairs.jsonl",
    )
    parser.add_argument(
        "--output", type=Path,
        default=Path.home() / "indo_gru_learning" / "dialog_annotations.jsonl",
    )
    parser.add_argument("--per-group", type=int, default=3)
    parser.add_argument("--seed", type=int, default=43)
    parser.add_argument("--max-output-mib", type=float, default=5.0)
    args = parser.parse_args()
    if args.per_group < 1 or args.max_output_mib <= 0:
        parser.error("--per-group dan --max-output-mib harus lebih besar dari nol.")
    if not args.source.is_file():
        parser.error(f"File kandidat tidak ditemukan: {args.source}")
    args.output.parent.mkdir(parents=True, exist_ok=True)

    done = load_annotated(args.output)
    candidates = sample_candidates(args.source, done, args.per_group, args.seed)
    if not candidates:
        print("Tidak ada kandidat baru untuk ditinjau.")
        return 0

    cap = int(args.max_output_mib * 1024 * 1024)
    current_size = args.output.stat().st_size if args.output.exists() else 0
    if current_size >= cap:
        print(f"Batas anotasi tercapai ({current_size} byte dari {cap} byte).")
        return 0

    print("PENINJAUAN KANDIDAT DIALOG")
    print("1 = berkaitan, 2 = tidak berkaitan, 3 = belum dapat ditentukan")
    print("Tekan Enter untuk melewati kandidat; ketik q untuk berhenti.\n")
    saved = 0
    with args.output.open("a", encoding="utf-8") as target:
        for item in candidates:
            print(f"[baris sumber {item['source_line']} | {item['candidate_group']}]")
            print(f"A: {item['utterances'][0]}")
            print(f"B: {item['utterances'][1]}")
            choice = input("Penilaian (1/2/3, Enter lewati, q berhenti): ").strip().lower()
            if choice == "q":
                break
            if choice == "":
                continue
            if choice not in {"1", "2", "3"}:
                print("Pilihan tidak dikenal; kandidat dilewati.\n")
                continue

            judgment = {"1": "related", "2": "unrelated", "3": "uncertain"}[choice]
            relation = None
            if judgment == "related":
                print("Relasi: 1 jawaban, 2 pertanyaan lanjutan, 3 pengakuan/penerimaan,")
                print("        4 koreksi, 5 penolakan, 6 pertukaran sosial, 7 lainnya")
                rel_choice = input("Jenis relasi (1-7, Enter = lewati): ").strip()
                if rel_choice not in RELATIONS:
                    print("Jenis relasi belum dipilih; anotasi berkaitan tidak disimpan.\n")
                    continue
                relation = RELATIONS[rel_choice]

            record = {
                "source_line": item["source_line"],
                "candidate_group": item["candidate_group"],
                "judgment": judgment,
                "relation": relation,
            }
            encoded = json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
            size = len(encoded.encode("utf-8"))
            if current_size + size > cap:
                print(f"Batas {args.max_output_mib:g} MiB tercapai; penyimpanan dihentikan.")
                break
            target.write(encoded)
            target.flush()
            current_size += size
            saved += 1
            print("Anotasi tersimpan.\n")

    print(f"Selesai. Anotasi baru: {saved}; total ukuran file: {current_size} byte.")
    print(f"File anotasi: {args.output}")
    print("Teks kandidat tidak disalin ke file anotasi dan tidak dikirim ke GitHub.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
