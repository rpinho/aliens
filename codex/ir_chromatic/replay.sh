#!/bin/sh
set -eu
: "${PY:=python3}"
"$PY" -B injection.py
"$PY" -B gate.py field
"$PY" -B gate.py open
"$PY" -B tests.py
if test -d .git; then git diff --exit-code --stat; fi
