#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c SHA256SUMS
python reduce.py
python transfer.py > results.txt
python controls.py
python tests.py >> results.txt
shasum -a 256 -c SHA256SUMS
cat results.txt
