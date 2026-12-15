set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 tests.py
python3 pixels.py
python3 analyze.py
python3 cross.py
if test -f SHA256SUMS;then shasum -a 256 -c SHA256SUMS;fi
