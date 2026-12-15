set -eu
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python sky.py >sky.txt
python sites.py >sites.txt
shasum -a 256 -c SHA256SUMS
