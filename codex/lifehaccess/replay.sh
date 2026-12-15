#!/bin/sh
set -eu
shasum -a 256 -c SHA256SUMS >/dev/null
python3 check.py >validation.txt
git diff --exit-code -- validation.txt
cat validation.txt
