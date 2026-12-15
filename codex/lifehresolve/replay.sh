#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python run.py
python run.py --local
python target.py
python window.py
python check.py
shasum -a 256 -c SHA256SUMS
