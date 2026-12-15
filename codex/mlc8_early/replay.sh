set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 controls.py
python3 search.py
python3 audit.py
shasum -a 256 -c SHA256SUMS
