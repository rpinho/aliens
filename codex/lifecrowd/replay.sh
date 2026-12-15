#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
sh run.sh "$@"
python check.py
shasum -a 256 -c SHA256SUMS
