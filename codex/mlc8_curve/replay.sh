set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python3 forecast.py
python3 evaluate.py
python3 rows.py
if test -f late.npz; then python3 late.py; fi
shasum -a 256 -c SHA256SUMS
