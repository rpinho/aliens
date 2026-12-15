set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python template.py
python solver.py
python explore.py
python tied.py
python verify.py
python stress.py
python forecast.py
python area.py
python fixedcheck.py
shasum -a 256 -c SHA256SUMS
