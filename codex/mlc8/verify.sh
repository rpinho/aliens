set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 tests.py
python3 calibration.py
python3 interim.py
python3 challenge.py
python3 aux.py
python3 analyze.py
python3 robustness.py
shasum -a 256 -c SHA256SUMS
