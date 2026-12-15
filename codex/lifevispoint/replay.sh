#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS >/dev/null
out=$(python check.py)
printf '%s\n' "$out" | diff -u result.txt -
cat result.txt
