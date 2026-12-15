set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 run.py
python3 stress.py >STRESS.txt
shasum -a 256 -c SHA256SUMS
