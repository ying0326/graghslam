import argparse
from pathlib import Path
import pandas as pd
import re
import warnings
warnings.filterwarnings("ignore")


MAC_RE = re.compile(r"^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")


def main():
    parser = argparse.ArgumentParser(description="Step6: Expand WIFI_merged.csv to fixed wifi_rssi columns")
    parser.add_argument("--trial_dir", required=True)
    parser.add_argument("--feature_dir", default="data/global_features")
    parser.add_argument("--fill_rssi", type=float, default=-100.0)
    args = parser.parse_args()

    trial_dir = Path(args.trial_dir).resolve()
    proc_dir = trial_dir / "proc"
    feature_dir = Path(args.feature_dir).resolve()

    wifi_merged_path = proc_dir / "WIFI_merged.csv"
    unique_wifi_path = feature_dir / "unique_wifi_rssi.csv"

    if not wifi_merged_path.exists():
        raise FileNotFoundError(f"Missing {wifi_merged_path}")
    if not unique_wifi_path.exists():
        raise FileNotFoundError(f"Missing {unique_wifi_path} (run Step5 first)")

    # 讀取 fixed 維度欄位（254）
    selected = pd.read_csv(unique_wifi_path).iloc[:, 0].drop_duplicates().astype(str).tolist()
    print(f"[INFO] unique wifi rssi columns = {len(selected)}")

    df = pd.read_csv(wifi_merged_path)

    # 只保留第一欄作為時間欄（避免把 BSSID 欄當 original_columns）
    time_col = df.columns[0]
    out = df[[time_col]].copy()

    # 若欄名是 BSSID (MAC) 形式，改名成 wifi_rssi_<bssid>
    rename_map = {}
    for c in df.columns[1:]:
        c_str = str(c)
        if c_str.lower().startswith("wifi_rssi_"):
            continue
        # 常見：欄名直接是 "BE:AC:..." 之類
        if MAC_RE.match(c_str):
            rename_map[c] = f"wifi_rssi_{c_str}"

    if rename_map:
        df = df.rename(columns=rename_map)

    # 依照 selected 固定輸出（不存在就補 -100）
    for c in selected:
        if c in df.columns:
            out[c] = df[c]
        else:
            out[c] = args.fill_rssi

    # 固定欄位順序：time + selected（254）
    out = out[[time_col] + selected]

    out_path = proc_dir / "WIFI_merged2.csv"
    out.to_csv(out_path, index=False)

    print(f"[OK] saved: {out_path}")
    print(f"[OK] rows={len(out)} cols={out.shape[1]}")


if __name__ == "__main__":
    main()
