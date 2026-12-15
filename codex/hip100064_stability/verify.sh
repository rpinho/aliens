set -eu
python3 -B stability.py "${1:-../hip100064}"
shasum -a 256 -c SHA256SUMS
