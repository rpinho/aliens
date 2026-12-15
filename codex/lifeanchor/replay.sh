set -eu
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ "$#" -gt 0 ];then
 python pack.py "$1"
 python rings.py "$1"
fi
python times.py >times.txt
python reconcile.py
python pre.py
python readring.py
python phot.py
python flank.py &
lab1=$!
python strictly.py >strict.txt
python local.py
python physical.py >phys.txt &
lab2=$!
python trials.py
python signed.py
python direct16.py "$@"
python challenge16.py
python counter.py
wait $lab1
wait $lab2
python tests.py
shasum -a256 -c SHA256SUMS
