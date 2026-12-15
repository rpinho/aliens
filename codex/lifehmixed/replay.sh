#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python inject.py epsf & a=$!
python inject.py gaussian & b=$!
wait "$a"
wait "$b"
python link.py
python checks.py
python extra.py
shasum -a 256 -c SHA256SUMS
