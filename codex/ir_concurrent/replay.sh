#!/bin/sh
set -eu
: "${PY:=python3}"
"$PY" -B spectrum.py
"$PY" -B diagnose.py
"$PY" -B pair.py field
if test -f object.npz; then "$PY" -B pair.py open; fi
"$PY" -B secondary.py
"$PY" -B checks.py
if test -d .git; then git diff --exit-code --stat; fi
