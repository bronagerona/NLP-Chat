#!/usr/bin/env python3
"""Batch Lexicon Admission: evaluasi satu daftar calon secara sekaligus."""
from __future__ import annotations
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.dictionary_loader_v2 import POS_VALID, muat_record_kamus, proyeksi_lemma_pos


