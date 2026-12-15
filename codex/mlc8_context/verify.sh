set -eu
export PYTHONDONTWRITEBYTECODE=1
d=$(mktemp -d)
trap 'rm -f "$d/epoch" "$d/memo" "$d/round"; rmdir "$d"' EXIT
shasum -a 256 -c LOCAL_SHA
python3 -B epochs.py > "$d/epoch"
cmp EPOCHS.txt "$d/epoch"
python3 -B compare.py > "$d/memo"
cmp MEMO.txt "$d/memo"
if [ "$#" -gt 0 ];then
 python3 -B rounds.py "$1" > "$d/round"
 cmp ROUNDS.txt "$d/round"
fi
echo VERIFIED
