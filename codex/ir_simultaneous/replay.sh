#!/bin/sh
set -eu
: "${PY:=python3}"
for script in 'near.py field' history.py witness.py consequence.py checks.py; do "$PY" -B $script; done
if test -d .git; then git diff --exit-code --stat; fi
