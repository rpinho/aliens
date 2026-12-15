set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python test.py "$1" &
n=$!
python pairs.py "$1"
wait "$n"
python verify.py "$1"
shasum -a 256 -c SHA256SUMS
