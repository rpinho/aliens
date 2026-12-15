#!/bin/sh
set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ "$#" -eq 2 ];then
 python spacecraft.py "$1" "$2"
 python ground.py "$1" "$2" >ground.txt
fi
for x in phases neighbors pairs legacy rerank anchoring originalanchors control astrometry;do python "$x.py" >"$x.txt";done
