#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for m in synthetic judge target check; do python "$m.py"; done
shasum -a 256 -c SHA256SUMS
