set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 control.py
python3 ratio.py > ratio.tmp
cmp ratio.txt ratio.tmp
rm ratio.tmp
python3 forecast.py > forecast.tmp
cmp forecast.json forecast.tmp
rm forecast.tmp
python3 crosscheck.py
shasum -a 256 -c SHA256SUMS
for test in off:off integrity:locations window_overlap:overlap; do
  name=${test%:*}
  out=${test#*:}.txt
  if [ "$out" = locations.txt ]; then out=locations.json; fi
  python3 "$name.py" > check.tmp
  cmp "$out" check.tmp
  rm check.tmp
done
shasum -a 256 -c LATE_SHA256SUMS
if [ -n "${1:-}" ]; then
 sh late.sh "$1"
elif [ -f ../mlc8_curve/late.npz ]; then
 python3 adjacent.py ../mlc8_curve
else
 echo 'Pass cache directory or place ../mlc8_curve next to this folder for full replay.' >&2
 exit 1
fi
