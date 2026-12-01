"""Validasi dataset makna utama: satu lemma, satu POS, satu sense."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.dictionary_loader_v2 import muat_record_kamus, proyeksi_lemma_pos
DEFAULT_DATA = ROOT / "data" / "semantik_leksikal_v2.json"
DEFAULT_KAMUS = ROOT / "data" / "kamus.json"


def validasi_dataset(data, kamus, require_complete=False):
    errors = []
    if not isinstance(data, dict):
        return ["Dataset harus berupa object JSON."]
    if not isinstance(kamus, dict):
        return ["Kamus kanonis harus berupa object JSON."]
    if data.get("schema_version") != 2:
        errors.append("schema_version harus tepat 2.")
    if set(data) != {"schema_version", "lexemes"}:
        errors.append("Dataset hanya boleh memiliki schema_version dan lexemes.")
    lexemes = data.get("lexemes")
    if not isinstance(lexemes, list):
        return errors + ["lexemes harus berupa array."]

    seen_lemmas = set()
    for i, item in enumerate(lexemes):
        path = f"lexemes[{i}]"
        if not isinstance(item, dict):
            errors.append(f"{path} harus berupa object.")
            continue
        if "senses" in item:
            errors.append(f"{path}.senses dilarang; gunakan tepat satu objek sense.")
        if set(item) != {"lexeme_id", "lemma", "pos", "sense"}:
            errors.append(f"{path} wajib hanya berisi lexeme_id, lemma, pos, dan sense.")
        lemma, pos, lexeme_id = item.get("lemma"), item.get("pos"), item.get("lexeme_id")
        if not isinstance(lemma, str) or not lemma:
            errors.append(f"{path}.lemma wajib nonkosong.")
            continue
        if lemma in seen_lemmas:
            errors.append(f"Lemma duplikat: {lemma}. Satu lemma hanya boleh memiliki satu record.")
        seen_lemmas.add(lemma)
        if lemma not in kamus:
            errors.append(f"{path}.lemma {lemma!r} tidak ada di kamus kanonis.")
        if not isinstance(pos, str) or not pos:
            errors.append(f"{path}.pos wajib nonkosong.")
        elif lemma in kamus and kamus[lemma] != pos:
            errors.append(f"{path}.pos tidak cocok dengan POS kamus untuk {lemma!r}.")
        expected_id = f"{lemma}#{pos}#1"
        if lexeme_id != expected_id:
            errors.append(f"{path}.lexeme_id harus tepat {expected_id!r}.")

        sense = item.get("sense")
        if not isinstance(sense, dict):
            errors.append(f"{path}.sense wajib berupa satu object.")
            continue
        required = {"sense_id", "gloss", "semantic_class", "argument_frames",
                    "usage_constraints", "lexical_relations", "examples"}
        if set(sense) != required:
            errors.append(f"{path}.sense memiliki field yang tidak sesuai kontrak.")
        if sense.get("sense_id") != f"{expected_id}:s1":
            errors.append(f"{path}.sense.sense_id harus tepat {expected_id}:s1.")
        if not isinstance(sense.get("gloss"), str) or not sense["gloss"].strip():
            errors.append(f"{path}.sense.gloss wajib berupa makna utama nonkosong.")
        for key in ("semantic_class", "argument_frames", "usage_constraints",
                    "lexical_relations", "examples"):
            if not isinstance(sense.get(key), list):
                errors.append(f"{path}.sense.{key} harus berupa array.")
        if isinstance(sense.get("semantic_class"), list) and any(
            not isinstance(value, str) for value in sense["semantic_class"]
        ):
            errors.append(f"{path}.sense.semantic_class hanya boleh berisi string.")
        if isinstance(sense.get("examples"), list) and any(
            not isinstance(value, str) or not value.strip() for value in sense["examples"]
        ):
            errors.append(f"{path}.sense.examples hanya boleh berisi string nonkosong.")

    if require_complete and seen_lemmas != set(kamus):
        missing = sorted(set(kamus) - seen_lemmas)
        extra = sorted(seen_lemmas - set(kamus))
        errors.append(
            f"Cakupan harus 100%: {len(seen_lemmas)}/{len(kamus)}; "
            f"lemma belum terisi={len(missing)}, lemma ekstra={len(extra)}."
        )
    return errors


def main():
    parser = argparse.ArgumentParser(description="Validasi satu makna utama per lemma.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--kamus", type=Path, default=DEFAULT_KAMUS)
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    try:
        data = json.loads(args.data.read_text(encoding="utf-8"))
        kamus = proyeksi_lemma_pos(muat_record_kamus(args.kamus))
    except (OSError, json.JSONDecodeError) as error:
        print(f"VALIDASI GAGAL: {error}")
        return 1
    errors = validasi_dataset(data, kamus, require_complete=args.require_complete)
    if errors:
        print("VALIDASI GAGAL:")
        for index, error in enumerate(errors, 1):
            print(f"{index}. {error}")
        return 1
    count = len(data["lexemes"])
    print("VALIDASI MAKNA UTAMA BERHASIL")
    print(f"Cakupan: {count}/{len(kamus)} lemma; POS kanonis dipertahankan.")
    if not args.require_complete:
        print("Mode bertahap: dataset boleh belum lengkap.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
