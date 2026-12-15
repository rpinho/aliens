#!/bin/sh
set -eu
shasum -a 256 -c SHA256SUMS
python3 -B robust.py "$@"
shasum -a 256 -c SHA256SUMS
