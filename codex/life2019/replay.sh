#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python check.py "$@"
python assemble.py "$@"
python fit.py >fit.txt
python challenge.py >challenge.txt
python track.py >track.txt
shasum -a 256 -c SHA256SUMS
