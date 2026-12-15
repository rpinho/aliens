#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
f=$(mktemp ./log.XXXXXXXX)
trap 'rm -f "$f"' EXIT
if [ "$#" -gt 0 ];then
 for job in stamps wcscheck;do
  python3 -B "$job.py" "$1" > "$f"
  diff -u "$job.txt" "$f"
 done
fi
for job in direction fit blindnoise coherent baseline;do
 python3 -B "$job.py" > "$f"
 diff -u "$job.txt" "$f"
done
shasum -a 256 -c SHA256SUMS
