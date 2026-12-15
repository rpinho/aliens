set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
shasum -a 256 -c SHA256SUMS
d=$(mktemp -d)
trap 'rm -f "$d/early" "$d/wide"; rmdir "$d"' EXIT
cd src
sh verify.sh .. > "$d/early"
cmp REPORT.txt "$d/early"
python3 -B recheck.py > "$d/wide"
cmp ../WIDE.txt "$d/wide"
echo REPLAY_OK
