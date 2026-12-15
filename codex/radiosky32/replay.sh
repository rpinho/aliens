#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
f=$(mktemp ./log.XXXXXXXX)
trap 'rm -f "$f"' EXIT
for job in geometry models frozen envelope;do
 python3 -B "$job.py" > "$f"
 diff -u "$job.txt" "$f"
done
