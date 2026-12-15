set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 clocks.py
python3 tests.py &
aa=$!
python3 fixed.py &
bb=$!
python3 pixels.py &
cc=$!
wait "$aa"; wait "$bb"; wait "$cc"
python3 edge.py
python3 replay.py
python3 check.py
if [ -f SHA256SUMS ]; then shasum -a 256 -c SHA256SUMS;fi
