set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python match.py >match.txt
python solve.py >synthetic.txt
python cadence.py >forecast.txt
python stress.py >stress.txt
shasum -a 256 -c SHA256SUMS
