set -eu
shasum -a 256 -c SHA256SUMS
python3 -B check.py | diff - results.txt
