#!/usr/bin/env bash
# The Succession — one-command verification (₨0 toolchain: Python 3 stdlib + cryptography)
set -euo pipefail
cd "$(dirname "$0")"
python3 tests/run_all.py
