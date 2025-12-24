#!/usr/bin/env bash
PYTHON=/home/kenny/projects/graphslam/venv/bin/python3
set -u  # 不用 set -e，避免一錯就整個 shell 結束

LOG="batch_step2_4_$(date +%Y%m%d_%H%M%S).log"
echo "[INFO] log -> $LOG"
echo "" > "$LOG"

run_one () {
  local TRIAL_DIR="$1"
  echo "=== $TRIAL_DIR ===" | tee -a "$LOG"

  $PYTHON scripts/imu.py --trial_dir "$TRIAL_DIR"      2>&1 | tee -a "$LOG" || return 1
  $PYTHON scripts/wifi_ble_mac.py --trial_dir "$TRIAL_DIR" 2>&1 | tee -a "$LOG" || return 1
  $PYTHON scripts/imu_processing_pipeline.py --trial_dir "$TRIAL_DIR" 2>&1 | tee -a "$LOG" || return 1

  for f in IMU_50Hz.csv IMU_calibrated.csv WIFI_merged.csv BLE4_merged.csv WIFI_column_names.csv BLE4_column_names.csv; do
    if [ ! -f "$TRIAL_DIR/proc/$f" ]; then
      echo "[MISSING] $TRIAL_DIR/proc/$f" | tee -a "$LOG"
      return 1
    fi
  done

  echo "[OK] done: $(basename "$TRIAL_DIR")" | tee -a "$LOG"
  return 0
}

FAIL=0

echo "[INFO] Start Training trials" | tee -a "$LOG"
for d in data/TrainingTrials/Trials/*; do
  [ -d "$d" ] || continue
  if ! run_one "$d"; then
    echo "[FAIL] $d" | tee -a "$LOG"
    FAIL=1
    break
  fi
done

if [ "$FAIL" -eq 0 ]; then
  echo "[INFO] Start Testing trials" | tee -a "$LOG"
  for d in data/TestingTrials/Trials/*; do
    [ -d "$d" ] || continue
    if ! run_one "$d"; then
      echo "[FAIL] $d" | tee -a "$LOG"
      FAIL=1
      break
    fi
  done
fi

if [ "$FAIL" -eq 0 ]; then
  echo "[DONE] All trials Step2~4 completed." | tee -a "$LOG"
else
  echo "[STOP] Failed. See log: $LOG" | tee -a "$LOG"
  echo "Press Enter to close..."
  read -r _
fi

