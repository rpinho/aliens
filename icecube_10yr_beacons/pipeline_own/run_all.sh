#!/bin/zsh
# One command to rebuild everything in pipeline_own/ (fixed seeds): caches, tests, trials, report.
# Trials run ONE process at a time (lane concurrency cap). Each job writes checkpoints and skips
# finished blocks, so if a job is killed (shared-machine mem_guard), just rerun ./run_all.sh.
set -u
cd "${0:A:h}"
PY="${0:A:h}/../.venv/bin/python"
mkdir -p logs out
nice -n 15 $PY -I -c 'import sys; sys.path.insert(0, "."); import psllh; psllh.build_cache()' || exit 1
nice -n 15 $PY -I -u tests/test_pipeline.py > logs/tests.log 2>&1 || { tail logs/tests.log; exit 1; }
$PY -I run_trials.py positions
while read -r line; do
  [[ -z "$line" ]] && continue
  log="logs/$(echo $line | tr ' ' '_').log"
  echo "$(date +%T) start $line" | tee -a logs/run_all_progress.log
  nice -n 15 taskpolicy -c utility $PY -I -u run_trials.py ${=line} >> "$log" 2>&1 \
    || { echo "$(date +%T) FAILED $line (exit $?); see $log and ~/.local/state/mem-guard/kills.jsonl; rerun to resume" | tee -a logs/run_all_progress.log; exit 1; }
done < jobs.txt
nice -n 15 $PY -I -u analyze.py > logs/analyze.log 2>&1 || { tail logs/analyze.log; exit 1; }
echo "done: see REPORT.md, out/tables.md and out/summary.json"
