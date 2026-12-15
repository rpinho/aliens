#!/bin/sh
set -eu
python3 -B models.py
python3 -B same.py
shasum -a 256 -c SHA256SUMS
