#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python prep.py
python calibrate.py
python analog.py
python paired.py
python mix.py
(
 cd motioncheck
 python baseline.py
 python injection.py 0 &
 first=$!
 python injection.py 1
 wait "$first"
 python judge.py
)
python adversary.py
shasum -a 256 -c SHA256SUMS
