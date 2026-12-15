#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
f=$(mktemp ./log.XXXXXXXX)
trap 'rm -f "$f"' EXIT
for job in measure stress third;do
 dest=$job
 if [ "$job" = measure ];then dest=diagnostic;fi
 python3 -B "$job.py" > "$f"
 diff -u "$dest.txt" "$f"
done
if [ "$#" -gt 0 ];then
 for job in independent independent3;do
  python3 -B "$job.py" "$1" > "$f"
  diff -u "$job.txt" "$f"
 done
fi
