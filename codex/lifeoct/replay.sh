set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
shasum -a 256 -c SHA256SUMS
if [ "$#" -gt 0 ];then python -B verify.py "$1";fi
python -B test.py |diff - result.txt
python -B blocks.py |diff - blocks.txt
python -B exclusion.py |diff - exclusion.txt
shasum -a 256 -c SHA256SUMS
