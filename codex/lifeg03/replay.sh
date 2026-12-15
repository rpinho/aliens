set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python check.py "$1"
python av.py "$1" &
n=$!
sh full.sh "$2"
wait "$n"
python verify.py
python shape.py
python chroma.py
shasum -a 256 -c SHA256SUMS
