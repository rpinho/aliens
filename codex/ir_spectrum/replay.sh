#!/bin/sh
set -eu
: "${PY:=python3}"
"$PY" -B gates.py field
"$PY" -B tests.py
(
  cd outer
  "$PY" -B gates.py field
  "$PY" -B power.py
  if test -f object.npz; then "$PY" -B gates.py open; fi
  "$PY" -B ../tests.py
)
if test -d .git; then git diff --exit-code --stat; fi
