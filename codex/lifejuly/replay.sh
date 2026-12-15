set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python check.py "$1"
python coverage.py "$1"
python fit.py "$1" &
p=$!
python egress.py "$1"
wait "$p"
shasum -a 256 -c SHA256SUMS
