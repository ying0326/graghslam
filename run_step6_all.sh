#!/usr/bin/env bash
set -u

PYTHON=/home/kenny/projects/graphslam/venv/bin/python3
LOG="batch_step6_$(date +%Y%m%d_%H%M%S).log"

run_one () {
  TRIAL_DIR="$1"
  OUT="$TRIAL_DIR/proc/WIFI_merged2.csv"

  if [ -f "$OUT" ]; then
    echo "[SKIP] exists: $OUT" | tee -a "$LOG"
    return 0
  fi

  echo "=== Step6 $TRIAL_DIR ===" | tee -a "$LOG"
  $PYTHON scripts/add_wifi_column.py \
    --trial_dir "$TRIAL_DIR" 2>&1 | tee -a "$LOG"

  if [ ! -f "$OUT" ]; then
    echo "[FAIL] missing $OUT" | tee -a "$LOG"
    return 1
  fi

  # 驗收欄位數（必須 255）
  COLS=$($PYTHON - <<PY
import pandas as pd
df=pd.read_csv("$OUT", nrows=1)
print(df.shape[1])
PY
)
  if [ "$COLS" != "255" ]; then
    echo "[FAIL] cols=$COLS (expected 255) : $OUT" | tee -a "$LOG"
    return 1
  fi

  echo "[OK] $TRIAL_DIR cols=255" | tee -a "$LOG"
  return 0
}

# Training
for d in data/TrainingTrials/Trials/*; do
  [ -d "$d" ] || continue
  run_one "$d" || exit 1
done

# Testing
for d in data/TestingTrials/Trials/*; do
  [ -d "$d" ] || continue
  run_one "$d" || exit 1
done

echo "[DONE] Step6 all trials completed." | tee -a "$LOG"
