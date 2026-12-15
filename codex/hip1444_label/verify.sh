set -eu
python3 -B register.py "${1:-../hip1444}"
if test -f SHA256SUMS;then shasum -a 256 -c SHA256SUMS;fi
