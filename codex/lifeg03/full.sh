set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python pack.py "$1"
python metric.py &
r=$!
python pair.py
wait "$r"
