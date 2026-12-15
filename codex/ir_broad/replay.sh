#!/bin/sh
set -eu
: "${PY:=python3}"
"$PY" -B fixtures.py
"$PY" -B continuum.py field
"$PY" -B render.py
"$PY" -B tests.py
if test -f object.npz; then "$PY" -B continuum.py open; fi
"$PY" -B audit.py
"$PY" -B paired.py open
if test -d .git; then git diff --exit-code --stat; fi
