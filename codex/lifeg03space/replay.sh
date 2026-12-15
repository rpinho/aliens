set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
python coverage.py "$@" > window.txt
python orbit.py > orbits.txt
shasum -a 256 -c SHA256SUMS
