#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
shasum -a 256 -c SHA256SUMS
f=$(mktemp ./log.XXXXXXXX)
trap 'rm -f "$f"' EXIT
for path in rank test attack;do
 dest=$path
 if [ "$path" = rank ];then dest=preflight;fi
 python3 -B "$path.py" > "$f"
 diff -u "$dest.txt" "$f"
done
