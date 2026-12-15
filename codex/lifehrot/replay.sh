#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
PY=${PY:-../env/bin/python}
shasum -a 256 -c SHA256SUMS >/dev/null
for p in design analyze tess year robust fresh field transit thermal; do
  "$PY" "$p.py"
done
"$PY" - <<'PY'
import csv
def rows(k):return list(csv.DictReader(open(k+'.csv')))
q=[r for r in rows('results')if r['span']=='future']
assert len(q)==3 and max(float(r['amp'])for r in q)<.0032
assert [int(r['passgate'])for r in rows('controls')]==[1,1,0]
field=[r for r in rows('field')if r['period']=='2026' and r['field']=='both' and r['method']=='relative']
assert len(field)==13 and float(field[0]['amp'])>.031 and max(float(r['amp'])for r in field[1:])<.0115
assert sum(1 for r in rows('forecast')if r['epoch']=='bright')==4
print("Rotation analysis checks passed")
PY
