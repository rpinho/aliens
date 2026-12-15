#!/bin/sh
set -eu
export LC_ALL=C
cd "$(dirname "$0")"
mkdir -p build results
for source in check test_ir
do
    "${CXX:-c++}" -std=c++17 -O3 -Wall -Wextra -Werror -ffp-contract=off "$source.cpp" -o "build/$source"
done
build/check
jobs=""
for m in A B
do
    for s in 1103 2707 6199
    do
        build/test_ir "$m" "$s" > "build/$m-$s.csv" &
        jobs="$jobs $!"
    done
done
for pid in $jobs
do
    wait "$pid"
done
printf 'model,seed,role,scenario,hits,trials\n' > results/by_seed.csv
for m in A B
do
    for s in 1103 2707 6199
    do
        cat "build/$m-$s.csv" >> results/by_seed.csv
    done
done
python3 judge.py
"${CXX:-c++}" -std=c++17 -O3 -Wall -Wextra -Werror -ffp-contract=off referee.cpp -o build/referee
build/referee > results/referee.csv
cat results/referee.csv
