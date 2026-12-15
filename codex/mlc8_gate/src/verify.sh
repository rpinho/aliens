set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=$1
(cd "$p" && shasum -a 256 -c -) < SHA
python3 -B test.py "$p"
python3 -B early.py "$p"
