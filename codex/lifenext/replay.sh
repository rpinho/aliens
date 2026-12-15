#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ "$#" -gt 0 ]; then
 python pack.py "$1" >pack.txt
 python ccd.py "$1"
fi
python times.py >times.txt
python color.py >color.txt
python block.py
python pixel.py
python challenge.py >challenge.txt
python splits.py >splits.txt
python check.py
shasum -a 256 -c SHA256SUMS
