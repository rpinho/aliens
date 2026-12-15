set -e
export RAW="$(realpath ../../lifehvisir/raw)" PYTHONPATH="$(realpath ../../lifeviscal/src/.lib)" PATH="$(realpath ../../env/bin):$PATH"
git clone -q --no-local . "$1";cd "$1"
sh replay.sh
git status --short
