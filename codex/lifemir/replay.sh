#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python coverage.py > coverage.txt
if [ "$#" -gt 0 ]; then
 python pack.py "$1"
 python blanks.py "$1"
 python qcheck.py "$1" > qcheck.txt
else
 python qcheck.py > qcheck.txt
fi
python astrometry.py &
pid=$!
python astrometry.py --loose
wait "$pid"
python injections.py
python extra.py > checks.txt
shasum -a 256 -c SHA256SUMS
