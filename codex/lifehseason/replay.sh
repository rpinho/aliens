set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python blind.py "$1"
python observe.py "$1"
python unmask.py "$1"
python season.py
python solve.py
python verify.py
python projection.py
shasum -a 256 -c SHA256SUMS
