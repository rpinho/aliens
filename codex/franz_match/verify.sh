#!/bin/sh
set -eu
shasum -a 256 -c SHA256SUMS
python3 -B analysis.py "$@"
python3 -B wide.py "$@"
shasum -a 256 -c SHA256SUMS
