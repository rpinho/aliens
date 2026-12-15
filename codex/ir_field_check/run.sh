#!/bin/sh
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p results
"${PYTHON:-python3}" model.py > results/preflight.txt
"${PYTHON:-python3}" adversary.py > results/field.txt
