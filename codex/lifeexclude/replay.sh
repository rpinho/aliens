#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ "$#" -eq 2 ];then
 python pack.py "$1" "$2"
 python ppack.py "$1"
fi
python metrics.py >metrics.txt
python recovery.py >recovery.txt
python second.py
shasum -a 256 -c SHA256SUMS
