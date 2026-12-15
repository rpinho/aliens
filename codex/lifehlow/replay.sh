#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python catalog.py
python photo.py
python fallback.py
python baseline.py
python injection.py 0 &
first=$!
python injection.py 1
wait "$first"
python judge.py
python review.py
shasum -a 256 -c SHA256SUMS
