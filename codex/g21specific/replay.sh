set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 controls.py
python3 read.py "${1:-../radio_recovery}"
python3 proximity.py "${1:-../radio_recovery}"
shasum -a 256 -c SHA256SUMS
