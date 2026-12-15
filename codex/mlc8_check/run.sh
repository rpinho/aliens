set -eu
uv run --offline --no-project --with h5py --with hdf5plugin --with requests python -B audit.py "$@"
