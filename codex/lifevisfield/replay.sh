#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c SHA256SUMS
python detect.py
shasum -a 256 -c SHA256SUMS >/dev/null
python verify.py > verify.txt
python completeness.py > completeness.txt
python morphology.py > morphology.txt
python stress.py > stress.txt
python tests.py
shasum -a 256 -c SHA256SUMS
