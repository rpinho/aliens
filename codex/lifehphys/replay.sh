#!/bin/sh
set -eu
export PYTHONDONTWRITEBYTECODE=1
PY=${PY:-../env/bin/python}
shasum -a 256 -c SHA256SUMS >/dev/null
"$PY" controls.py
"$PY" kernel.py
"$PY" witness.py
"$PY" static.py > /dev/null
"$PY" integ.py > /dev/null
"$PY" line.py
"$PY" certificate.py
"$PY" - <<'PY'
from shared import *
r=read('cert_metrics.csv')
assert max(float(x['critical'])for x in r)<1.075
assert max(float(x[k])for x in r for k in ['ap','ps'])<1.167
assert len(read('offset.csv'))==324 and all(x['accepted_below_cap']=='0'for x in read('offset.csv'))
assert len(read('prediction.csv'))==156
assert len(read('integ.csv'))==8
assert len(read('witness.csv'))==9*156
assert [r['best_rotation_period']for r in read('catalogs/dr4_vari_rotation_modulation.csv')]==['23.60159223774307']
print('Verified. Rounded witness metrics')
print(Path('cert_metrics.csv').read_text())
PY
