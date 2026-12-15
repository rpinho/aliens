#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python run.py
for b in 2 1; do
 python score.py "$b"
 python injection.py "$b"
 python validate.py "$b"
 python alternate.py "$b"
 python offset.py "$b"
done
python independent.py
python pair.py
shasum -a 256 -c SHA256SUMS
