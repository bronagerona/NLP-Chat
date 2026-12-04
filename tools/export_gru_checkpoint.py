#!/usr/bin/env python3
"""Export the verified NLP-Chat GRU epoch-2 state_dict to a simple FP32 binary.

This script runs in a one-off build environment (GitHub Actions), not on Android.
It deliberately exports model weights only; optimizer/training state is omitted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from pathlib import Path

import torch


MAGIC = b"NLPGRU01"
FORMAT_VERSION = 1
EXPECTED_BATCH = 160703

EXPECTED_SHAPES = {
    "embedding.weight": (16000, 128),
    "gru.weight_ih_l0": (768, 128),
    "gru.weight_hh_l0": (768, 256),
    "gru.bias_ih_l0": (768,),
    "gru.bias_hh_l0": (768,),
    "gru.weight_ih_l1": (768, 256),
    "gru.weight_hh_l1": (768, 256),
    "gru.bias_ih_l1": (768,),
    "gru.bias_hh_l1": (768,),
    "output.weight": (16000, 256),
    "output.bias": (16000,),
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def export_checkpoint(checkpoint_path: Path, output_dir: Path) -> None:
    checkpoint = torch.load(
        checkpoint_path,
        map_location="cpu",
        weights_only=False,
    )

    if not isinstance(checkpoint, dict):
        raise TypeError("Checkpoint root must be a dictionary.")
    if checkpoint.get("epoch_selesai") is not True:
        raise ValueError("Checkpoint is not marked as a completed epoch.")
    if checkpoint.get("batch") != EXPECTED_BATCH:
        raise ValueError(
            f"Unexpected final batch: {checkpoint.get('batch')!r}; "
            f"expected {EXPECTED_BATCH}."
        )

    state = checkpoint.get("model")
    if not isinstance(state, dict):
        raise TypeError("Checkpoint does not contain a 'model' state_dict.")

    actual_names = set(state)
    expected_names = set(EXPECTED_SHAPES)
    if actual_names != expected_names:
        missing = sorted(expected_names - actual_names)
        extra = sorted(actual_names - expected_names)
        raise ValueError(f"State-dict keys differ. Missing={missing}; extra={extra}")

    output_dir.mkdir(parents=True, exist_ok=True)
    binary_path = output_dir / "gru_epoch2_weights.bin"
    tensor_manifest = []

    with binary_path.open("wb") as handle:
        # Header: magic[8], format_version[u32 LE], tensor_count[u32 LE].
        handle.write(struct.pack("<8sII", MAGIC, FORMAT_VERSION, len(EXPECTED_SHAPES)))

        for name, expected_shape in EXPECTED_SHAPES.items():
            tensor = state[name]
            if tuple(tensor.shape) != expected_shape:
                raise ValueError(
                    f"{name} has shape {tuple(tensor.shape)}, expected {expected_shape}."
                )
            if tensor.dtype != torch.float32:
                raise TypeError(f"{name} must be float32, got {tensor.dtype}.")

            tensor = tensor.detach().cpu().contiguous()
            if not torch.isfinite(tensor).all().item():
                raise ValueError(f"{name} contains NaN or infinity.")

            # Explicit little-endian float32 payload for portable C++ reading.
            array = tensor.numpy().astype("<f4", copy=False)
            raw = array.tobytes(order="C")
            name_bytes = name.encode("utf-8")
            dimensions = tuple(int(value) for value in tensor.shape)

            # Tensor record:
            # name_length[u16], ndim[u8], name[bytes], dims[u32...],
            # dtype_code[u8=1 for float32], payload_size[u64], payload[bytes].
            handle.write(struct.pack("<HB", len(name_bytes), len(dimensions)))
            handle.write(name_bytes)
            for dimension in dimensions:
                handle.write(struct.pack("<I", dimension))
            handle.write(struct.pack("<BQ", 1, len(raw)))
            handle.write(raw)

            tensor_manifest.append({
                "name": name,
                "shape": list(dimensions),
                "dtype": "float32-le",
                "elements": int(tensor.numel()),
                "bytes": len(raw),
            })

    manifest = {
        "format": "NLPGRU01",
        "format_version": FORMAT_VERSION,
        "source_checkpoint": checkpoint_path.name,
        "source_checkpoint_sha256": sha256_file(checkpoint_path),
        "epoch_completed": checkpoint["epoch_selesai"],
        "final_batch": checkpoint["batch"],
        "architecture": {
            "vocabulary_size": 16000,
            "embedding_dim": 128,
            "hidden_size": 256,
            "gru_layers": 2,
            "batch_first": True,
            "output_size": 16000,
            "gru_gate_order": "PyTorch GRU order: reset, update, new",
        },
        "tensor_count": len(tensor_manifest),
        "tensors": tensor_manifest,
        "weights_file": binary_path.name,
        "weights_file_bytes": binary_path.stat().st_size,
        "weights_file_sha256": sha256_file(binary_path),
        "optimizer_state_exported": False,
    }

    manifest_path = output_dir / "gru_epoch2_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print("GRU epoch-2 weights exported successfully.")
    print(f"Weights: {binary_path} ({binary_path.stat().st_size:,} bytes)")
    print(f"Manifest: {manifest_path}")
    print(f"SHA-256: {manifest['weights_file_sha256']}")
    print("Tensors:", len(tensor_manifest))
    print("Optimizer state: excluded")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()

    if not args.checkpoint.is_file():
        raise FileNotFoundError(args.checkpoint)

    export_checkpoint(args.checkpoint, args.output_dir)


if __name__ == "__main__":
    main()
