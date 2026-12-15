set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python calibration.py
python checkstars.py
python certificate.py
shasum -a 256 -c SHA256SUMS
