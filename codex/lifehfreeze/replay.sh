#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
PY=${PY:-../env/bin/python}
shasum -a 256 -c SHA256SUMS >/dev/null
"$PY" forecast.py
"$PY" referee.py
