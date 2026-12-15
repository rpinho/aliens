#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS
d=$(mktemp -d ./replay.XXXXXXXX)
trap 'rm -rf "$d"' EXIT
cp audit.py checks.py offset.py "$d"
ln -s "$PWD/bins.txt" "$d/bins.txt"
if [ -d ../mlc8 ];then mlc8=$(cd ../mlc8 && pwd);else mlc8=$(cd ../../../outputs/alien-life/mlc8 && pwd);fi
mkdir "$d/src"
ln -s "$mlc8" "$d/mlc8"
cd "$d/src"
ln -s ../bins.txt bins.txt
for job in audit checks offset;do
 python3 -B "../$job.py" > "$job.txt"
 diff -u "../../$job.txt" "$job.txt"
done
diff -u ../../sweep.csv sweep.csv
cd ../..
