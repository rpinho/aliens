set -eu
py=../env/bin/python
"$py" -B independent.py &
ind=$!
"$py" -B verify.py &
fits=$!
"$py" -B catalogue.py
wait "$ind"
wait "$fits"
git diff --exit-code -- '*.csv' '*.txt'
