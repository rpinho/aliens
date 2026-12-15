set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python run.py
python verify.py
shasum -a 256 -c SHA256SUMS
