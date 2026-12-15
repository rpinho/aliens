#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
for script in core gates health bridge plates seasons verify; do python "$script.py"; done
shasum -a 256 -c SHA256SUMS
