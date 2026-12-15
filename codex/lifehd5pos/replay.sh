#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python frames.py epsf
python frames.py gaussian
python gate.py
python open_joint.py
python referee.py
python verify.py
shasum -a 256 -c SHA256SUMS
