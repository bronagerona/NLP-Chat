"""Validator dataset semantik leksikal v2; tidak menilai kebenaran makna."""

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data" / "semantik_leksikal_v2.json"
DEFAULT_KAMUS = ROOT / "data" / "kamus.json"
STATUS = {"draft", "reviewed", "verified", "rejected", "deprecated"}
ROLES = {
    "agent", "experiencer", "theme", "patient", "stimulus", "recipient",
    "beneficiary", "goal", "source", "instrument", "content", "existent",
    "location", "time", "manner", "cause", "purpose", "duration",
    "frequency", "attribute", "identity", "result",
}


def validasi_dataset(data, kamus):
    errors = []
    if not isinstance(data, dict):
        return ["Dataset harus berupa object JSON."]
    if not isinstance(kamus, dict):
        return ["Kamus kanonis harus berupa object JSON."]
    if data.get("schema_version") != 1:
        errors.append("schema_version harus tepat 1.")
    lexemes = data.get("lexemes")
    sources = data.get("sources")
    if not isinstance(lexemes, list):
        errors.append("lexemes harus berupa array.")
        lexemes = []
    if not isinstance(sources, list):
        errors.append("sources harus berupa array.")
        sources = []

    source_ids = set()
    for i, source in enumerate(sources):
        p = f"sources[{i}]"
        if not isinstance(source, dict):
            errors.append(f"{p} harus berupa object.")
            continue
        sid = source.get("source_id")
        if not isinstance(sid, str) or not sid.strip():
            errors.append(f"{p}.source_id wajib nonkosong.")
        elif sid in source_ids:
            errors.append(f"source_id duplikat: {sid}.")
        else:
            source_ids.add(sid)
        for key in ("source_type", "title", "accessed_on", "locator"):
            if not isinstance(source.get(key), str) or not source[key].strip():
                errors.append(f"{p}.{key} wajib berupa string nonkosong.")
        for key in ("publisher", "url", "version_or_edition"):
            if source.get(key) is not None and not isinstance(source.get(key), str):
                errors.append(f"{p}.{key} harus string atau null.")
        if not source.get("url") and not source.get("locator"):
            errors.append(f"{p} harus memiliki URL atau locator bibliografis.")

    lexeme_ids, sense_ids = set(), set()
    for i, lexeme in enumerate(lexemes):
        p = f"lexemes[{i}]"
        if not isinstance(lexeme, dict):
            errors.append(f"{p} harus berupa object.")
            continue
        lid, lemma, pos = lexeme.get("lexeme_id"), lexeme.get("lemma"), lexeme.get("pos")
        if not isinstance(lid, str) or not re.fullmatch(r"[a-z]+#[a-z_]+#[1-9][0-9]*", lid):
            errors.append(f"{p}.lexeme_id harus mengikuti pola lemma#pos#nomor.")
        elif lid in lexeme_ids:
            errors.append(f"lexeme_id duplikat: {lid}.")
        else:
            lexeme_ids.add(lid)
            if isinstance(lemma, str) and isinstance(pos, str) and not lid.startswith(f"{lemma}#{pos}#"):
                errors.append(f"{p}.lexeme_id tidak konsisten dengan lemma/POS.")
        if not isinstance(lemma, str) or not lemma:
            errors.append(f"{p}.lemma wajib nonkosong.")
        elif lemma not in kamus:
            errors.append(f"{p}.lemma {lemma!r} tidak ada di kamus kanonis.")
        if not isinstance(pos, str) or not pos:
            errors.append(f"{p}.pos wajib nonkosong.")
        elif isinstance(lemma, str) and lemma in kamus and kamus[lemma] != pos:
            errors.append(f"{p}.pos tidak cocok dengan POS kamus untuk {lemma!r}.")

        senses = lexeme.get("senses")
        if not isinstance(senses, list) or not senses:
            errors.append(f"{p}.senses harus array berisi minimal satu sense.")
            continue
        for j, sense in enumerate(senses):
            sp = f"{p}.senses[{j}]"
            if not isinstance(sense, dict):
                errors.append(f"{sp} harus berupa object.")
                continue
            sid = sense.get("sense_id")
            if not isinstance(sid, str) or not re.fullmatch(r".+:s[1-9][0-9]*", sid):
                errors.append(f"{sp}.sense_id harus mengikuti pola lexeme_id:snomor.")
            elif sid in sense_ids:
                errors.append(f"sense_id duplikat: {sid}.")
            else:
                sense_ids.add(sid)
                if isinstance(lid, str) and not sid.startswith(lid + ":s"):
                    errors.append(f"{sp}.sense_id tidak merujuk lexeme induknya.")

            gloss = sense.get("gloss")
            if gloss is not None and not isinstance(gloss, str):
                errors.append(f"{sp}.gloss harus string atau null.")
            for key in ("semantic_class", "argument_frames", "usage_constraints", "lexical_relations", "examples"):
                if not isinstance(sense.get(key), list):
                    errors.append(f"{sp}.{key} harus berupa array.")
            for fi, frame in enumerate(sense.get("argument_frames", []) if isinstance(sense.get("argument_frames"), list) else []):
                fp = f"{sp}.argument_frames[{fi}]"
                if not isinstance(frame, dict):
                    errors.append(f"{fp} harus berupa object.")
                    continue
                if not isinstance(frame.get("frame_id"), str) or not frame["frame_id"].strip():
                    errors.append(f"{fp}.frame_id wajib nonkosong.")
                if not isinstance(frame.get("roles"), list) or not isinstance(frame.get("constraints"), list):
                    errors.append(f"{fp}.roles dan constraints harus berupa array.")
                    continue
                for ri, role in enumerate(frame["roles"]):
                    rp = f"{fp}.roles[{ri}]"
                    if not isinstance(role, dict):
                        errors.append(f"{rp} harus berupa object.")
                        continue
                    if role.get("role") not in ROLES:
                        errors.append(f"{rp}.role di luar taksonomi resmi.")
                    if role.get("required") not in (True, False, None):
                        errors.append(f"{rp}.required harus boolean atau null.")
                    if not isinstance(role.get("syntactic_realizations"), list) or any(
                        not isinstance(x, str) for x in role.get("syntactic_realizations", [])
                    ):
                        errors.append(f"{rp}.syntactic_realizations harus array string.")

            examples = sense.get("examples", [])
            if isinstance(examples, list):
                for ei, example in enumerate(examples):
                    ep = f"{sp}.examples[{ei}]"
                    if not isinstance(example, dict):
                        errors.append(f"{ep} harus berupa object.")
                        continue
                    for key in ("example_id", "text", "example_type"):
                        if not isinstance(example.get(key), str) or not example[key].strip():
                            errors.append(f"{ep}.{key} wajib nonkosong.")
                    kind, ref = example.get("example_type"), example.get("source_ref")
                    if kind not in {"corpus", "constructed", "reference"}:
                        errors.append(f"{ep}.example_type tidak dikenal.")
                    elif kind == "constructed" and ref is not None:
                        errors.append(f"{ep}: constructed harus memiliki source_ref null.")
                    elif kind != "constructed" and ref not in source_ids:
                        errors.append(f"{ep}: source_ref harus menunjuk sumber terdaftar.")
                    if "note" not in example or (example["note"] is not None and not isinstance(example["note"], str)):
                        errors.append(f"{ep}.note harus string atau null.")

            verification = sense.get("verification")
            if not isinstance(verification, dict):
                errors.append(f"{sp}.verification harus berupa object.")
                continue
            status = verification.get("status")
            if status not in STATUS:
                errors.append(f"{sp}.verification.status tidak dikenal.")
            evidence = verification.get("evidence_refs")
            if not isinstance(evidence, list) or any(
                not isinstance(ref, str) or ref not in source_ids for ref in evidence
            ):
                errors.append(f"{sp}.verification.evidence_refs harus menunjuk source_id terdaftar.")
            elif status == "verified" and not evidence:
                errors.append(f"{sp}: sense verified wajib memiliki evidence_refs.")
            note = verification.get("review_note")
            if note is not None and not isinstance(note, str):
                errors.append(f"{sp}.verification.review_note harus string atau null.")
            if status == "verified" and (not isinstance(gloss, str) or not gloss.strip()):
                errors.append(f"{sp}: sense verified wajib memiliki gloss nonkosong.")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Validasi dataset semantik leksikal v2.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--kamus", type=Path, default=DEFAULT_KAMUS)
    args = parser.parse_args()
    try:
        data = json.loads(args.data.read_text(encoding="utf-8"))
        kamus = json.loads(args.kamus.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"VALIDASI GAGAL: {error}")
        return 1
    errors = validasi_dataset(data, kamus)
    if errors:
        print("VALIDASI GAGAL:")
        for i, error in enumerate(errors, 1):
            print(f"{i}. {error}")
        return 1
    print("VALIDASI SEMANTIK LEKSIKAL BERHASIL")
    print(f"Lexeme: {len(data['lexemes'])}; sumber: {len(data['sources'])}")
    print("Validasi struktur dan referensi saja; bukan verifikasi kebenaran linguistik.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
