set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
if [ "$#" -gt 0 ];then python pack.py "$1";fi
python schedule.py >schedule.txt
python survey.py >survey.txt &
pid1=$!
python stress.py &
pid2=$!
(python surface.py >_surface.log && LC_ALL=C sort _surface.log >surface.txt && rm _surface.log) &
pid3=$!
python checkbias.py
python inject.py >inject.txt
wait $pid1
wait $pid2
wait $pid3
python pool.py
python checks.py
shasum -a256 -c SHA256SUMS
