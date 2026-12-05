#!/usr/bin/env python3
"""Offline Gemma-teacher -> compact Joni-student training for Google Colab.

The raw corpus is streamed and never copied. Teacher outputs are capped at 90 MiB.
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
MAX_OUTPUT_BYTES = 90 * 1024 * 1024
MAX_SOURCE_CHARS = 1800
MAX_NEW_TOKENS = 320

TEACHER_INSTRUCTION = """Anda adalah guru untuk melatih mesin percakapan Bahasa Indonesia.
Buat SATU contoh percakapan alami berdasarkan cuplikan sumber. Percakapan harus
terasa seperti interaksi manusia sehari-hari, bukan latihan tata bahasa, bukan
daftar pola, dan bukan dialog dengan kalimat kaku. Buat satu pesan pengguna
dan satu balasan asisten yang relevan. Balasan hanya boleh memakai informasi
yang didukung cuplikan; jangan mengarang fakta. Bila cuplikan tidak cukup untuk
jawaban faktual, buat percakapan sosial yang wajar tanpa mengklaim fakta dari
cuplikan. Jangan meniru atau menyebut identitas Gemma. Balasan harus ringkas,
alami, dan dalam Bahasa Indonesia. Kembalikan tepat satu objek JSON:
{"user":"...","assistant":"..."}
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
    bytes_written = output.stat().st_size if output.exists() else 0
    seen = set()
    with output.open("a", encoding="utf-8") as dst:
        for excerpt in source_chunks(source, minimum):
            if written >= limit:
                break
            messages = [
                {"role": "user", "content": TEACHER_INSTRUCTION
                 + "\n\nCuplikan sumber:\n" + excerpt}
            ]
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
            match = re.search(r"\{.*\}", answer, flags=re.S)
            if not match:
                continue
            try:
                item = json.loads(match.group(0))
            except json.JSONDecodeError:
                continue
            user, assistant = item.get("user"), item.get("assistant")
            if not all(isinstance(x, str) and x.strip() for x in (user, assistant)):
                continue
            if len(user) > 1200 or len(assistant) > 1600:
                continue
            key = (user.casefold(), assistant.casefold())
            if key in seen:
                continue
            seen.add(key)
            row = json.dumps(
                {"user": user.strip(), "assistant": assistant.strip()},
                ensure_ascii=False,
            ) + "\n"
            encoded_size = len(row.encode("utf-8"))
            if bytes_written + encoded_size > MAX_OUTPUT_BYTES:
                print("Batas 90 MiB tercapai; proses dihentikan aman.")
                return written
            dst.write(row)
            dst.flush()
            bytes_written += encoded_size
            written += 1
            if written % 25 == 0:
                print(f"Contoh guru tersimpan: {written}; ukuran: {bytes_written:,} byte")
    print(f"Contoh baru: {written}; ukuran total: {bytes_written:,} byte")
    return written

def train_student(data_path: Path, workdir: Path, epochs: int, max_length: int):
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
    rows = []
    with data_path.open("r", encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(row.get("user"), str) and isinstance(row.get("assistant"), str):
                rows.append(row)
    if len(rows) < 100:
        raise RuntimeError(f"Data supervisi terlalu sedikit: {len(rows)}; minimal 100.")
    random.Random(42).shuffle(rows)
    split = max(1, int(len(rows) * 0.95))
    train_rows, eval_rows = rows[:split], rows[split:]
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
        prompt_messages = [{"role": "user", "content": row["user"]}]
        prompt = tokenizer.apply_chat_template(
            prompt_messages, tokenize=False, add_generation_prompt=True
        )
        full = prompt + row["assistant"] + (tokenizer.eos_token or "")
        prompt_ids = tokenizer(
            prompt, add_special_tokens=False, truncation=True,
            max_length=max_length,
        )["input_ids"]
        full_ids = tokenizer(
            full, add_special_tokens=False, truncation=True,
            max_length=max_length,
        )["input_ids"]
        labels = list(full_ids)
        labels[:min(len(prompt_ids), len(labels))] = [-100] * min(
            len(prompt_ids), len(labels)
        )
        return {"input_ids": full_ids, "attention_mask": [1] * len(full_ids),
                "labels": labels}
    train_ds = Dataset.from_list(train_rows).map(encode, remove_columns=["user", "assistant"])
    eval_ds = Dataset.from_list(eval_rows).map(encode, remove_columns=["user", "assistant"]) if eval_rows else None
    collator = DataCollatorForSeq2Seq(
        tokenizer=tokenizer, model=model, padding=True, label_pad_token_id=-100
    )
    args = TrainingArguments(
        output_dir=str(workdir / "student-checkpoints"),
        num_train_epochs=epochs, per_device_train_batch_size=2,
        per_device_eval_batch_size=2, gradient_accumulation_steps=8,
        learning_rate=2e-4, fp16=True, logging_steps=10,
        save_strategy="epoch", evaluation_strategy="epoch" if eval_ds else "no",
        report_to="none", optim="paged_adamw_8bit",
        gradient_checkpointing=True,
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
        train_student(data_path, workdir, args.epochs, args.max_length)

if __name__ == "__main__":
    main()
