#!/bin/sh
set -eu
: "${PY:=python3}"
"$PY" -B - <<'PY'
from pathlib import Path
import hashlib
for row in Path('SOURCE_SHA256.txt').read_text().splitlines():
    sha,path=row.split('  ',1)
    if sha!=hashlib.sha256(Path(path).read_bytes()).hexdigest():raise RuntimeError(path)
PY
"$PY" -B physics.py field
"$PY" -B binary.py field
"$PY" -B physics.py open
"$PY" -B binary.py open
"$PY" -B audit.py
"$PY" -B tests.py
if test -d .git; then git diff --exit-code --stat; fi
