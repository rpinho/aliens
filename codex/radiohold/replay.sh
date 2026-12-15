#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
for job in forecast test stress; do
 dest=$job
 if [ "$job" = test ]; then dest=results; fi
 output=$(mktemp ./run.XXXXXXXX)
 trap 'rm -f "$output"' EXIT
 python3 -B "$job.py" > "$output"
 diff -u "$dest.txt" "$output"
 rm -f "$output"
done
if [ "${FULL:-0}" = 1 ]; then
 output=$(mktemp ./run.XXXXXXXX)
 python3 -B census.py > "$output"
 diff -u census.txt "$output"
 rm -f "$output"
fi
