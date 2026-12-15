#!/bin/sh
set -eu
shasum -a 256 -c SHA256SUMS
for f in register shifts width gate;do python3 -B "$f.py" "$@";done
shasum -a 256 -c SHA256SUMS
