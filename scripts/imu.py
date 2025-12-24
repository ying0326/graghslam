import argparse
from pathlib import Path
import numpy as np
import pandas as pd


# ========== quaternion w 重建（選用） ==========
def reconstruct_quaternion_w(qx, qy, qz):
    temp = 1.0 - qx**2 - qy**2 - qz**2
    return np.sqrt(np.maximum(temp, 0.0))


# ========== 最近鄰對齊（學長邏輯，加速版） ==========
def align_nearest(target_df, source_df, t_col, s_col, value_cols):
    t = target_df[t_col].to_numpy(dtype=float)
    s = source_df[s_col].to_numpy(dtype=float)
    vals = source_df[value_cols].to_numpy()

    # 若 source time 非遞增，先排序
    if np.any(np.diff(s) < 0):
        order = np.argsort(s)
        s = s[order]
        vals = vals[order]

    idx = np.searchsorted(s, t, side="left")
    idx0 = np.clip(idx - 1, 0, len(s) - 1)
    idx1 = np.clip(idx,     0, len(s) - 1)

    d0 = np.abs(s[idx0] - t)
    d1 = np.abs(s[idx1] - t)
    choose = np.where(d1 < d0, idx1, idx0)

    aligned = vals[choose]
    aligned_df = pd.DataFrame(aligned, columns=value_cols)
    return pd.concat([target_df.reset_index(drop=True), aligned_df], axis=1)


def must_have_cols(df, cols, name):
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise RuntimeError(f"{name} 缺少欄位：{missing}")


def main():
    parser = argparse.ArgumentParser(
        description="Senior IMU Step2: align GYRO/MAGN/AHRS to ACCE timeline -> proc/IMU_50Hz.csv"
    )
    parser.add_argument("--trial_dir", required=True, help="Trial folder containing csv/ and proc/")
    parser.add_argument(
        "--reconstruct_qw",
        action="store_true",
        help="Only enable if quat2/3/4 are quaternion x/y/z"
    )
    args = parser.parse_args()

    trial_dir = Path(args.trial_dir).resolve()
    csv_dir = trial_dir / "csv"
    proc_dir = trial_dir / "proc"
    proc_dir.mkdir(parents=True, exist_ok=True)

    # 讀取 CSV
    acce = pd.read_csv(csv_dir / "ACCE.csv")
    gyro = pd.read_csv(csv_dir / "GYRO.csv")
    magn = pd.read_csv(csv_dir / "MAGN.csv")
    ahrs = pd.read_csv(csv_dir / "AHRS.csv")

    # 欄位檢查（依你目前資料）
    must_have_cols(acce, ["sensor_ts", "ax", "ay", "az"], "ACCE.csv")
    must_have_cols(gyro, ["sensor_ts", "gx", "gy", "gz"], "GYRO.csv")
    must_have_cols(magn, ["sensor_ts", "mx", "my", "mz"], "MAGN.csv")
    must_have_cols(ahrs, ["sensor_ts", "pitch", "roll", "yaw", "quat2", "quat3", "quat4"], "AHRS.csv")

    # sensor_ts 轉數值
    for df in (acce, gyro, magn, ahrs):
        df["sensor_ts"] = pd.to_numeric(df["sensor_ts"], errors="coerce")
        df.dropna(subset=["sensor_ts"], inplace=True)
        df.reset_index(drop=True, inplace=True)

    # 是否重建 quaternion w
    if args.reconstruct_qw:
        qw = reconstruct_quaternion_w(
            ahrs["quat2"].to_numpy(),
            ahrs["quat3"].to_numpy(),
            ahrs["quat4"].to_numpy(),
        )
        ahrs.insert(ahrs.columns.get_loc("quat2"), "quat_w", qw)
        ahrs_cols = ["pitch", "roll", "yaw", "quat_w", "quat2", "quat3", "quat4"]
    else:
        ahrs_cols = ["pitch", "roll", "yaw", "quat2", "quat3", "quat4"]

    # === 對齊流程（學長順序）===
    aligned = align_nearest(acce, gyro, "sensor_ts", "sensor_ts", ["gx", "gy", "gz"])
    aligned = align_nearest(aligned, magn, "sensor_ts", "sensor_ts", ["mx", "my", "mz"])
    aligned = align_nearest(aligned, ahrs, "sensor_ts", "sensor_ts", ahrs_cols)

    out_path = proc_dir / "IMU_50Hz.csv"
    aligned.to_csv(out_path, index=False)

    print(f"[OK] IMU_50Hz saved -> {out_path}")
    print(f"[OK] rows={len(aligned)} cols={len(aligned.columns)}")


if __name__ == "__main__":
    main()
