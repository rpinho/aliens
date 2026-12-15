set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python optical.py "$1"
python two.py
python joint.py
python verify.py
shasum -a 256 -c SHA256SUMS
