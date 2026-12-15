set -eu
py=${PYTHON:-python3}
"$py" -B mirror.py > mirror.new
diff mirror.new mirror.txt
"$py" -B family.py > family.new
if [ -n "${1:-}" ]; then
  uv run --no-project --offline --with h5py --with hdf5plugin --with requests python -B extract.py "$1" > raw.new
  diff raw.new raw.txt
  "$py" -B check.py > result.new
  diff result.new result.txt
  "$py" -B family.py > family.new
  diff family.new family.txt
  rm raw.new result.new
else
  grep -v '^controls' family.txt > family.tmp
  grep -v '^controls' family.new | diff - family.tmp
  rm family.tmp
fi
rm mirror.new family.new
shasum -a 256 -c SHA256SUMS
