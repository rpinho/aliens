set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 controls.py
python3 compare.py
python3 analyze.py
python3 ref.py
python3 time_controls.py
python3 stress.py
if test -f SHA256SUMS; then shasum -a 256 -c SHA256SUMS;fi
