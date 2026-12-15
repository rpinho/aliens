set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python observe.py "$1"
python evaluate.py "$1" &
pid=$!
python stress.py "$1"
wait "$pid"
python short.py "$1"
python units.py "$1"
shasum -a 256 -c SHA256SUMS
