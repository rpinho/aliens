#!/bin/sh
set -eu
cd "$(dirname "$0")"
export LC_ALL=C
mkdir -p build results
for f in tests pos
do
    "${CXX:-c++}" -std=c++17 -O3 -ffp-contract=off -Wall -Wextra -Werror "$f.cpp" -o "build/$f"
done
build/tests
jobs=""
for s in 1409 4783 8209
do
    build/pos "$s" > "build/$s.csv" &
    jobs="$jobs $!"
done
for j in $jobs
do
    wait "$j"
done
echo 'seed,role,case,trials,matched,red,A,B,both,X,neither_A_X,visits' > results/by_seed.csv
cat build/1409.csv build/4783.csv build/8209.csv >> results/by_seed.csv

"${CXX:-c++}" -std=c++17 -O3 -ffp-contract=off -Wall -Wextra -Werror referee.cpp -o build/referee
jobs=""
for s in 9631 12421 16229
do
    build/referee "$s" > "build/$s.csv" &
    jobs="$jobs $!"
done
for j in $jobs
do
    wait "$j"
done
echo 'seed,role,case,trials,matched,red,C,Y,both' > results/referee_by_seed.csv
cat build/9631.csv build/12421.csv build/16229.csv >> results/referee_by_seed.csv
python3 -B referee.py
