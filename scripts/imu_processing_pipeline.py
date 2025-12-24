import argparse
from pathlib import Path
import pandas as pd


def main():
    parser = argparse.ArgumentParser(
        description="Step4 pipeline: produce IMU_calibrated.csv (gyro bias removal only)"
    )
    parser.add_argument("--trial_dir", required=True)
    parser.add_argument("--bias_rows", type=int, default=200)
    args = parser.parse_args()

    trial_dir = Path(args.trial_dir).resolve()
    proc_dir = trial_dir / "proc"
    proc_dir.mkdir(parents=True, exist_ok=True)

    imu_path = proc_dir / "IMU_50Hz.csv"
    if not imu_path.exists():
        raise FileNotFoundError(f"Missing {imu_path} (run Step2 first)")

    df = pd.read_csv(imu_path)
    for c in ["gx", "gy", "gz"]:
        if c not in df.columns:
            raise RuntimeError(f"IMU_50Hz.csv missing column: {c}")

    n = min(args.bias_rows, len(df))
    gx_bias = df.loc[:n-1, "gx"].mean()
    gy_bias = df.loc[:n-1, "gy"].mean()
    gz_bias = df.loc[:n-1, "gz"].mean()

    out = df.copy()
    out["gx"] = out["gx"] - gx_bias
    out["gy"] = out["gy"] - gy_bias
    out["gz"] = out["gz"] - gz_bias

    out_path = proc_dir / "IMU_calibrated.csv"
    out.to_csv(out_path, index=False)

    print(f"[OK] IMU_calibrated -> {out_path}")
    print(f"[OK] gyro_bias=({gx_bias:.6f},{gy_bias:.6f},{gz_bias:.6f}) rows={len(out)}")


if __name__ == "__main__":
    main()
