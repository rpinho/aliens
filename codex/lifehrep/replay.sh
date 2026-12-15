set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python localtest.py "$1"
python blind.py "$1"
python far.py "$1"
python inspect_target.py "$1"
python replace.py "$1"
python bridgecheck.py "$1"
python checked.py "$1"
shasum -a 256 -c SHA256SUMS
