#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
f=$(mktemp ./log.XXXXXXXX)
trap 'rm -f "$f"' EXIT
flag=''
if [ "$#" -gt 0 ];then
 uv run --no-project --offline --with h5py --with hdf5plugin --with requests --with scipy python -B extract.py "$1" > "$f"
 diff -u extract.txt "$f"
 python3 -B independent.py "$1" > "$f"
 diff -u independent.txt "$f"
 flag='--full'
fi
for job in census stress;do
 python3 -B "$job.py" $flag > "$f"
 diff -u "$job.txt" "$f"
done
python3 -B nearby.py > "$f"
diff -u nearby.txt "$f"
shasum -a 256 -c SHA256SUMS
