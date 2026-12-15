set -eu
shasum -a 256 -c SHA256SUMS
python3 -B forecast.py | diff - scheduled.txt
python3 -B evaluate.py | diff - first.txt
python3 -B follow.py | diff - follow.txt
