set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python verify.py > raw.txt
python fit.py > result.txt
shasum -a 256 -c SHA256SUMS
