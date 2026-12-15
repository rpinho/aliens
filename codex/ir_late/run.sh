#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
py="${PYTHON:-python3}"
"$py" coverage.py
"$py" test.py
"$py" measure.py controls
"$py" gates.py
"$py" validation.py controls
"$py" validation.py open
"$py" audit.py
