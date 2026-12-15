# MLc8 independent 12-scan checkpoint

**Twelve of eighteen scans are in this bundle. The full late-sequence check remains pending.** The wider training criterion now passes for all three HIP62207 pointings. The central 1,024-channel search peaks reach 20.89, 39.13 and 41.88. The strongest of twelve other windows in each scan reaches 5.22, 4.94 and 5.15. Local drift rates of +0.14 and +0.15 Hz/s trace identical discrete pixels in scans 35 and 37.

The wider measurements reproduce all 393,216 compact pixels exactly. The fixed three-channel track across the three intervening OFF pointings scores 5.99996 with zero of 3,010 displaced controls as high. It scores 68.78283 across six earlier scans. These are scaled power statistics. The shifts overlap and the observations share data with the published cutout. No independent astronomical detection follows.

The earlier power appears 48–55° away from HIP62207. Its nearby peak track has a different fitted rate. The early fit alone scores only 2.21 on the intervening OFF pointings. Six nearby offsets beat the early prediction, and the time scramble produces 293 stronger or equal sums in 4,096 trials. Interference is a plausible concern. Common origin remains unresolved. The earlier frozen analysis and its caveats are in src/README.md. This checkpoint supersedes its pending training status.

Run from this folder with Python, NumPy, shasum and standard shell utilities available. No network or external data cache is required.

    sh check.sh

The replay checks SHA256SUMS, reproduces the frozen early experiment and verifies WIDE.txt including the complete on/off pixel comparison. Python 3.12.13 and NumPy 2.5.5 produced byte-identical results from a clean Git clone of fb61bc9. Last digits can differ across numerical libraries. The cache contains reduced spectra, headers and original range hashes for scans 27–38, plus the compact cutout and catalogue in deliver. The source data URLs are in deliver/times.json. Full raw archive bytes and the six remaining scans are excluded.
