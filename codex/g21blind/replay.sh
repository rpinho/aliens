set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 controls.py
python3 score.py "${1:-../radio_recovery/windows.npz}"
python3 stress.py "${1:-../radio_recovery/windows.npz}"
shasum -a 256 -c SHA256SUMS
