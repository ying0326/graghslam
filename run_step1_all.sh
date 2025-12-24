#!/usr/bin/env bash
set -u

# 固定用 venv python（避免 pandas/numpy 問題）
PYTHON=/home/kenny/projects/graphslam/venv/bin/python3

# 原始 txt 資料夾（你目前的結構就是這兩個）
SRC_TRAIN="data/TrainingTrials/IPIN2023_T3_TrainingTrials"
SRC_TEST="data/TestingTrials/IPIN2023_T3_TestingTrials"

# 目標 Trials 資料夾
DST_TRAIN="data/TrainingTrials/Trials"
DST_TEST="data/TestingTrials/Trials"

LOG="batch_step1_$(date +%Y%m%d_%H%M%S).log"
echo "[INFO] log -> $LOG"
echo "" > "$LOG"

do_one () {
  local src_txt="$1"
  local dst_trial_dir="$2"

  mkdir -p "$dst_trial_dir/raw" "$dst_trial_dir/csv" "$dst_trial_dir/proc"

  # 1) copy raw/log.txt（如果已存在就不覆蓋）
  if [ ! -f "$dst_trial_dir/raw/log.txt" ]; then
    cp "$src_txt" "$dst_trial_dir/raw/log.txt"
  fi

  # 2) parse -> csv（如果 ACCE.csv 不存在才跑，避免重複）
  if [ ! -f "$dst_trial_dir/csv/ACCE.csv" ]; then
    echo "[STEP1] parse: $dst_trial_dir" | tee -a "$LOG"
    $PYTHON scripts/parse_ipin_log_to_csv.py \
      --log "$dst_trial_dir/raw/log.txt" \
      --outdir "$dst_trial_dir/csv" 2>&1 | tee -a "$LOG"
  else
    echo "[SKIP] already has ACCE.csv: $dst_trial_dir" | tee -a "$LOG"
  fi

  # 最基本驗收
  if [ ! -f "$dst_trial_dir/csv/ACCE.csv" ]; then
    echo "[FAIL] missing ACCE.csv after parse: $dst_trial_dir" | tee -a "$LOG"
    return 1
  fi

  return 0
}

# Training txt -> Trials
echo "[INFO] Start Training Step1" | tee -a "$LOG"
for f in "$SRC_TRAIN"/*.txt; do
  [ -f "$f" ] || continue
  base="$(basename "$f" .txt)"
  dst="$DST_TRAIN/$base"
  do_one "$f" "$dst" || { echo "[STOP] failed at $f" | tee -a "$LOG"; exit 1; }
done

# Testing txt -> Trials
echo "[INFO] Start Testing Step1" | tee -a "$LOG"
for f in "$SRC_TEST"/*.txt; do
  [ -f "$f" ] || continue
  base="$(basename "$f" .txt)"
  dst="$DST_TEST/$base"
  do_one "$f" "$dst" || { echo "[STOP] failed at $f" | tee -a "$LOG"; exit 1; }
done

echo "[DONE] Step1 all completed." | tee -a "$LOG"
