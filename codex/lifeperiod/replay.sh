#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
if [ "$#" -gt 0 ];then python extract.py "$1";fi
python epoch.py
python gaps.py >gaps.txt
python independent.py
python alias.py
python empirical.py >empirical.txt
python challenge.py >challenge.txt
python evaluate.py >evaluate.txt
python rv.py >rv.txt
python check.py
shasum -a 256 -c SHA256SUMS
