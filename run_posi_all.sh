#!/usr/bin/env bash
set -u

PYTHON="$(pwd)/venv/bin/python3"
LOG="batch_posi_$(date +%Y%m%d_%H%M%S).log"

run_one () {
  local d="$1"
  local logf="$d/raw/log.txt"
  local out="$d/csv/POSI.csv"

  if [ -f "$out" ]; then
    echo "[SKIP] exists: $out" | tee -a "$LOG"
    return 0
  fi

  if [ ! -f "$logf" ]; then
    echo "[SKIP] missing raw log: $logf" | tee -a "$LOG"
    return 0
  fi

  echo "=== POSI $d ===" | tee -a "$LOG"
  "$PYTHON" scripts/extract_posi_to_csv.py \
    --log "$logf" \
    --out "$out" 2>&1 | tee -a "$LOG"
}

# TrainingTrials
for d in data/TrainingTrials/Trials/*; do
  [ -d "$d" ] || continue
  run_one "$d"
done

# TestingTrials（有些可能沒有 POSI，正常）
for d in data/TestingTrials/Trials/*; do
  [ -d "$d" ] || continue
  run_one "$d"
done

echo "[DONE] POSI extraction finished." | tee -a "$LOG"
