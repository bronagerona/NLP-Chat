#!/usr/bin/env python3
"""Offline Gemma-teacher -> compact Joni-student training for Google Colab.

The raw corpus is streamed and never copied. Teacher outputs are capped at 300 MiB.
This script does not modify the NLP-Chat runtime.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
from pathlib import Path

TEACHER = "google/gemma-3-1b-it"
STUDENT = "Qwen/Qwen2.5-0.5B-Instruct"
MAX_OUTPUT_BYTES = 300 * 1024 * 1024
MAX_SOURCE_CHARS = 1800
MAX_NEW_TOKENS = 520

TEACHER_INSTRUCTION = """Anda adalah guru untuk melatih mesin percakapan Bahasa Indonesia.
Buat SATU percakapan alami berisi 2 sampai 4 giliran pengguna dan 2 sampai
4 balasan asisten secara bergantian. Percakapan harus terasa spontan dan
berkesinambungan, bukan latihan tata bahasa, bukan daftar pola, dan bukan
dialog dengan kalimat kaku. Gunakan cuplikan sebagai bahan/topik, tetapi jangan
memaksakan fakta yang tidak didukung sumber. Jangan mengarang pengalaman,
tubuh, selera, atau kehidupan pribadi asisten. Jika pengguna bertanya hal yang
tidak diketahui, asisten harus jujur atau bertanya balik secara wajar. Jangan
meniru atau menyebut identitas Gemma. Variasikan fungsi percakapan secara alami:
menanggapi, bertanya balik, mengklarifikasi, menyatakan ketidakpastian, atau
melanjutkan topik bila memang sesuai konteks. Semua pesan dalam Bahasa Indonesia.
Kembalikan tepat satu objek JSON:
{"messages":[{"role":"user","content":"..."},{"role":"assistant","content":"..."},{"role":"user","content":"..."},{"role":"assistant","content":"..."}]}
Jangan tambahkan markdown atau penjelasan."""

def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--source", required=True, help="Path clean TXT; dibaca streaming.")
    p.add_argument("--workdir", required=True)
    p.add_argument("--phase", choices=("teacher", "train", "all"), default="all")
    p.add_argument("--max-examples", type=int, default=2000)
    p.add_argument("--min-source-chars", type=int, default=80)
    p.add_argument("--epochs", type=int, default=1)
    p.add_argument("--max-length", type=int, default=512)
    p.add_argument("--seed", type=int, default=42)
    return p.parse_args()

def source_chunks(path: Path, minimum: int):
    """Yield bounded excerpts without materializing the source file."""
    buffer = []
    size = 0
    with path.open("r", encoding="utf-8", errors="replace") as stream:
        for line in stream:
            line = re.sub(r"\s+", " ", line).strip()
            if len(line) < 20:
                continue
            if size + len(line) > MAX_SOURCE_CHARS and buffer:
                chunk = " ".join(buffer)
                if len(chunk) >= minimum:
                    yield chunk
                buffer, size = [], 0
            take = line[:MAX_SOURCE_CHARS]
            buffer.append(take)
            size += len(take) + 1
            if size >= MAX_SOURCE_CHARS:
                chunk = " ".join(buffer)
                if len(chunk) >= minimum:
                    yield chunk
                buffer, size = [], 0
        if buffer:
            chunk = " ".join(buffer)
            if len(chunk) >= minimum:
                yield chunk

def parse_teacher_conversation(answer: str):
    """Accept only alternating, nonempty user/assistant turns from the teacher."""
    match = re.search(r"\{.*\}", answer, flags=re.S)
    if not match:
        return None
    try:
        payload = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    messages = payload.get("messages") if isinstance(payload, dict) else None
    if not isinstance(messages, list) or not 4 <= len(messages) <= 8 or len(messages) % 2:
        return None
    cleaned = []
    for index, message in enumerate(messages):
        expected_role = "user" if index % 2 == 0 else "assistant"
        if not isinstance(message, dict) or message.get("role") != expected_role:
            return None
        content = message.get("content")
        if not isinstance(content, str) or not content.strip() or len(content) > 1600:
            return None
        cleaned.append({"role": expected_role, "content": content.strip()})
    return cleaned

def load_teacher():
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    token = os.environ.get("HF_TOKEN")
    if not token:
        try:
            from google.colab import userdata
            token = userdata.get("HF_TOKEN")
        except Exception:
            token = None
    if not token:
        raise RuntimeError("HF_TOKEN tidak ditemukan. Simpan sebagai Colab Secret.")
    if not torch.cuda.is_available():
        raise RuntimeError(
            "GPU CUDA tidak tersedia. Tahap guru Gemma 1B tidak dijalankan pada CPU."
        )
    tokenizer = AutoTokenizer.from_pretrained(TEACHER, token=token)
    model = AutoModelForCausalLM.from_pretrained(
        TEACHER, token=token, torch_dtype=torch.float16,
        device_map="auto",
    )
    model.eval()
    return model, tokenizer

def generate_teacher_data(source: Path, output: Path, limit: int, minimum: int):
    import torch
    model, tokenizer = load_teacher()
    output.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    bytes_written = 0
    seen = set()
    # Start a clean dataset each run; repeated runs cannot silently duplicate rows.
    with output.open("w", encoding="utf-8") as dst:
        for excerpt in source_chunks(source, minimum):
            if written >= limit:
                break
            messages = [{
                "role": "user",
                "content": TEACHER_INSTRUCTION + "\n\nCuplikan sumber:\n" + excerpt,
            }]
            prompt = tokenizer.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
            inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
            with torch.inference_mode():
                generated = model.generate(
                    **inputs, max_new_tokens=MAX_NEW_TOKENS,
                    do_sample=True, temperature=0.75, top_p=0.9,
                    pad_token_id=tokenizer.eos_token_id,
                )
            answer = tokenizer.decode(
                generated[0][inputs["input_ids"].shape[1]:],
                skip_special_tokens=True,
            ).strip()
            conversation = parse_teacher_conversation(answer)
            if conversation is None:
                continue
            key = tuple((item["role"], item["content"].casefold()) for item in conversation)
            if key in seen:
                continue
            seen.add(key)
            row = json.dumps({"messages": conversation}, ensure_ascii=False) + "\n"
            encoded_size = len(row.encode("utf-8"))
            if bytes_written + encoded_size > MAX_OUTPUT_BYTES:
                print("Batas 300 MiB tercapai; proses dihentikan aman.")
                break
            dst.write(row)
            dst.flush()
            bytes_written += encoded_size
            written += 1
            if written % 25 == 0:
                print(f"Percakapan guru tersimpan: {written}; ukuran: {bytes_written:,} byte")
    print(f"Percakapan baru: {written}; ukuran: {bytes_written:,} byte")
    return written

def expand_training_turns(data_path: Path):
    """Group context -> response examples by conversation to prevent split leakage."""
    conversations = []
    with data_path.open("r", encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            messages = row.get("messages") if isinstance(row, dict) else None
            if not isinstance(messages, list) or len(messages) < 4:
                continue
            turns = []
            valid = True
            for index in range(1, len(messages), 2):
                history = messages[:index]
                target = messages[index]
                if (
                    not isinstance(target, dict)
                    or target.get("role") != "assistant"
                    or not isinstance(target.get("content"), str)
                    or not target["content"].strip()
                    or not all(
                        isinstance(item, dict)
                        and item.get("role") in ("user", "assistant")
                        and isinstance(item.get("content"), str)
                        for item in history
                    )
                ):
                    valid = False
                    break
                turns.append({"history": history, "answer": target["content"]})
            if valid and turns:
                conversations.append(turns)
    return conversations

def train_student(data_path: Path, workdir: Path, epochs: int, max_length: int, seed: int):
    import torch
    from datasets import Dataset
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import (
        AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig,
        DataCollatorForSeq2Seq, Trainer, TrainingArguments,
    )
    if not torch.cuda.is_available():
        raise RuntimeError(
            "Training QLoRA murid 0.5B memerlukan GPU CUDA. "
            "CPU dapat memvalidasi/menyiapkan data, tetapi bukan jalur training praktis."
        )
    conversations = expand_training_turns(data_path)
    total_turns = sum(len(group) for group in conversations)
    if total_turns < 200 or len(conversations) < 100:
        raise RuntimeError(
            f"Data supervisi terlalu sedikit: {len(conversations)} percakapan/"
            f"{total_turns} giliran; minimal 100 percakapan dan 200 giliran."
        )
    random.Random(seed).shuffle(conversations)
    split = max(1, int(len(conversations) * 0.95))
    train_rows = [turn for group in conversations[:split] for turn in group]
    eval_rows = [turn for group in conversations[split:] for turn in group]
    tokenizer = AutoTokenizer.from_pretrained(STUDENT)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    quant = BitsAndBytesConfig(
        load_in_4bit=True, bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
    )
    model = AutoModelForCausalLM.from_pretrained(
        STUDENT, quantization_config=quant, device_map="auto"
    )
    model = prepare_model_for_kbit_training(model)
    model = get_peft_model(model, LoraConfig(
        r=16, lora_alpha=32, lora_dropout=0.05,
        bias="none", task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                        "gate_proj", "up_proj", "down_proj"],
    ))
    def encode(row):
        prompt = tokenizer.apply_chat_template(
            row["history"], tokenize=False, add_generation_prompt=True
        )
        full = prompt + row["answer"] + (tokenizer.eos_token or "")
        prompt_ids = tokenizer(
            prompt, add_special_tokens=False, truncation=True,
            max_length=max_length,
        )["input_ids"]
        full_ids = tokenizer(
            full, add_special_tokens=False, truncation=True,
            max_length=max_length,
        )["input_ids"]
        labels = list(full_ids)
        masked = min(len(prompt_ids), len(labels))
        labels[:masked] = [-100] * masked
        return {"input_ids": full_ids, "attention_mask": [1] * len(full_ids),
                "labels": labels}
    train_ds = Dataset.from_list(train_rows).map(encode, remove_columns=["history", "answer"])
    eval_ds = Dataset.from_list(eval_rows).map(encode, remove_columns=["history", "answer"]) if eval_rows else None
    collator = DataCollatorForSeq2Seq(
        tokenizer=tokenizer, model=model, padding=True, label_pad_token_id=-100
    )
    args = TrainingArguments(
        output_dir=str(workdir / "student-checkpoints"),
        num_train_epochs=epochs, per_device_train_batch_size=2,
        per_device_eval_batch_size=2, gradient_accumulation_steps=8,
        learning_rate=2e-4, fp16=True, logging_steps=10,
        save_strategy="epoch", eval_strategy="epoch" if eval_ds else "no",
        report_to="none", optim="paged_adamw_8bit",
        gradient_checkpointing=True, seed=seed,
    )
    trainer = Trainer(
        model=model, args=args, train_dataset=train_ds,
        eval_dataset=eval_ds, data_collator=collator,
    )
    trainer.train()
    adapter_dir = workdir / "joni-student-adapter"
    trainer.model.save_pretrained(adapter_dir)
    tokenizer.save_pretrained(adapter_dir)
    print(f"Adapter murid tersimpan: {adapter_dir}")
    print("Belum menjadi GGUF dan belum diintegrasikan ke runtime Termux.")

def main():
    args = parse_args()
    source, workdir = Path(args.source), Path(args.workdir)
    if not source.is_file():
        raise SystemExit(f"Korpus tidak ditemukan: {source}")
    workdir.mkdir(parents=True, exist_ok=True)
    data_path = workdir / "teacher_supervision.jsonl"
    if args.phase in ("teacher", "all"):
        generate_teacher_data(
            source, data_path, args.max_examples, args.min_source_chars
        )
    if args.phase in ("train", "all"):
        if not data_path.is_file():
            raise SystemExit(f"Data guru tidak ditemukan: {data_path}")
        train_student(data_path, workdir, args.epochs, args.max_length, args.seed)

if __name__ == "__main__":
    main()
