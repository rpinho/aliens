set -eu
mkdir -p ../static ../raw
url=https://ftp.eso.org/pub/dfs/pipelines/instruments/visir/visir-kit-4.6.5-6.tar.gz
curl -fLsS "$url" -o ../static/kit.tar.gz
curl -fLsS "$url.cksum" -o ../static/kit.cksum
../env/bin/python -B download.py
../env/bin/python -B standard.py
sh replay.sh
