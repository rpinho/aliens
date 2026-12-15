#!/bin/sh
set -eu
shasum -a 256 -c SHA256SUMS
python3 -B replay.py
shasum -a 256 -c SHA256SUMS
