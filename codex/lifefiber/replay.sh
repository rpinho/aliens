#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ -e ../desi/epochs.npz ]; then data=..; else data=../../../outputs/alien-life; fi
(cd "$data"; shasum -a 256 -c -) < INPUTS.sha256
if [ "$#" -gt 0 ]; then python header.py "$1" "$data/desi"; fi
python lines.py
python source.py
python power.py
shasum -a 256 -c SHA256SUMS
