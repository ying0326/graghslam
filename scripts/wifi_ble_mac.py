import argparse
from pathlib import Path
import pandas as pd


def pivot_signal(df: pd.DataFrame, ts_col: str, id_col: str, val_col: str) -> pd.DataFrame:
    """
    將 long-form 資料 pivot 成 wide-form：
    index=timestamp, columns=identifier(MAC/BSSID), values=RSSI
    """
    # 防呆：確保欄位存在
    for c in (ts_col, id_col, val_col):
        if c not in df.columns:
            raise ValueError(f"Missing column '{c}' in input CSV. Columns={list(df.columns)}")

    wide = df.pivot_table(index=ts_col, columns=id_col, values=val_col, aggfunc="first")
    wide = wide.sort_index()
    return wide


def main():
    parser = argparse.ArgumentParser(description="Merge/pivot WiFi and BLE CSV into proc outputs for a single trial.")
    parser.add_argument("--trial_dir", required=True, help="Path to a trial folder that contains csv/ and proc/")
    args = parser.parse_args()

    trial_dir = Path(args.trial_dir).resolve()
    if not trial_dir.exists():
        raise FileNotFoundError(f"trial_dir not found: {trial_dir}")

    csv_dir = trial_dir / "csv"
    proc_dir = trial_dir / "proc"
    proc_dir.mkdir(parents=True, exist_ok=True)

    # ---------- WiFi ----------
    wifi_path = csv_dir / "WIFI.csv"
    if wifi_path.exists():
        wifi_df = pd.read_csv(wifi_path)

        # 你註解中已指出欄位對應：AppTimestamp(s)->app_ts, MAC->bssid, RSSI->rssi
        # 這裡直接用 app_ts/bssid/rssi
        pivot_wifi_rssi = pivot_signal(wifi_df, ts_col="app_ts", id_col="bssid", val_col="rssi")

        wifi_merged_path = proc_dir / "WIFI_merged.csv"
        pivot_wifi_rssi.to_csv(wifi_merged_path, index=True)

        # 欄位清單
        wifi_cols_path = proc_dir / "WIFI_column_names.csv"
        pd.DataFrame({"WIFI_columns": list(pivot_wifi_rssi.columns)}).to_csv(wifi_cols_path, index=False)

        print(f"[OK] WIFI merged -> {wifi_merged_path}")
        print(f"[OK] WIFI columns -> {wifi_cols_path}")
    else:
        print(f"[SKIP] WIFI.csv not found: {wifi_path}")

    # ---------- BLE4 ----------
    ble_path = csv_dir / "BLE4.csv"
    if ble_path.exists():
        ble_df = pd.read_csv(ble_path)

        # 這裡假設 BLE4.csv 也有 app_ts / bssid(or mac) / rssi
        # 若你的 BLE4 欄位名不同，請告訴我 BLE4.csv 的表頭，我會幫你對齊
        # 常見可能是：mac, rssi, app_ts
        # 優先嘗試 bssid，沒有就用 mac
        id_col = "bssid" if "bssid" in ble_df.columns else ("mac" if "mac" in ble_df.columns else None)
        if id_col is None:
            raise ValueError(f"BLE4.csv missing identifier column (expected 'bssid' or 'mac'). Columns={list(ble_df.columns)}")

        pivot_ble_rssi = pivot_signal(ble_df, ts_col="app_ts", id_col=id_col, val_col="rssi")

        ble_merged_path = proc_dir / "BLE4_merged.csv"
        pivot_ble_rssi.to_csv(ble_merged_path, index=True)

        ble_cols_path = proc_dir / "BLE4_column_names.csv"
        pd.DataFrame({"BLE4_columns": list(pivot_ble_rssi.columns)}).to_csv(ble_cols_path, index=False)

        print(f"[OK] BLE4 merged -> {ble_merged_path}")
        print(f"[OK] BLE4 columns -> {ble_cols_path}")
    else:
        print(f"[SKIP] BLE4.csv not found: {ble_path}")


if __name__ == "__main__":
    main()
