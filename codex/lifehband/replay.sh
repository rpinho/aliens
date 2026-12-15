#!/bin/sh
set -eu
PY=${PY:-../env/bin/python}
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
"$PY" prep.py
"$PY" bound.py
"$PY" search.py >/dev/null
"$PY" independent.py
"$PY" adverse.py
"$PY" verify.py
"$PY" seasons.py
"$PY" within.py
"$PY" variable.py
"$PY" slope.py
"$PY" controls.py
"$PY" ratio.py
"$PY" energy.py
