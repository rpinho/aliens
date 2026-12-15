set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 validation.py "$1" > validation.tmp
cmp validation.txt validation.tmp
rm validation.tmp
python3 forecast.py "$1" > late.tmp
cmp late.json late.tmp
rm late.tmp
python3 independent.py "$1" > latecheck.tmp
cmp late_check.txt latecheck.tmp
rm latecheck.tmp
shasum -a 256 -c LATE_SHA256SUMS
