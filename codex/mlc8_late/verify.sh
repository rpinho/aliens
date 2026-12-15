set -eu
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B tests.py
python3 -B regress.py
python3 -B run.py "$1"
