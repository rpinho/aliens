#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ "$#" -gt 0 ]; then
 python pack.py "$1"
 python compare.py "$1" > mirror.txt
 python widepack.py "$1"
 python discrepancy.py "$1" > discrepancy.txt
else
 python discrepancy.py > discrepancy.txt
fi
python test.py > test.txt
python inject.py
python widecheck.py > widecheck.txt
python summary.py > summary.txt
python area.py > area.txt
shasum -a 256 -c SHA256SUMS
