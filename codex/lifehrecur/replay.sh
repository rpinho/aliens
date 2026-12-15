#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for script in test fixed check compare; do python "$script.py"; done
shasum -a 256 -c SHA256SUMS
