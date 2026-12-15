set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python times.py "$1"
python rates.py "$1"
python compare.py "$1"
python tests.py "$1" &
n=$!
python hull.py "$1"
python filters.py "$1"
python duty.py "$1"
wait "$n"
shasum -a 256 -c SHA256SUMS
