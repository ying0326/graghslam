import argparse
import csv
from pathlib import Path


def write_csv(path: Path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def parse_log(log_path: Path):
    acce, gyro, magn, ahrs, wifi, ble4 = [], [], [], [], [], []

    with log_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("%"):
                continue

            parts = line.split(";")
            tag = parts[0].strip()

            if tag == "ACCE" and len(parts) >= 7:
                acce.append(parts[1:7])

            elif tag == "GYRO" and len(parts) >= 7:
                gyro.append(parts[1:7])

            elif tag == "MAGN" and len(parts) >= 7:
                magn.append(parts[1:7])

            elif tag == "AHRS" and len(parts) >= 7:
                row = parts[1:10] if len(parts) >= 10 else parts[1:] + [""] * (9 - len(parts[1:]))
                ahrs.append(row)

            elif tag == "WIFI" and len(parts) >= 7:
                wifi.append(parts[1:7])

            elif tag == "BLE4" and len(parts) >= 5:
                payload = ";".join(parts[5:]) if len(parts) > 5 else ""
                ble4.append([parts[1], parts[2], parts[3], parts[4], payload])

    return acce, gyro, magn, ahrs, wifi, ble4


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--log", required=True)
    parser.add_argument("--outdir", required=True)
    args = parser.parse_args()

    log_path = Path(args.log)
    outdir = Path(args.outdir)

    acce, gyro, magn, ahrs, wifi, ble4 = parse_log(log_path)

    write_csv(outdir / "ACCE.csv",
              ["app_ts", "sensor_ts", "ax", "ay", "az", "accuracy"],
              acce)

    write_csv(outdir / "GYRO.csv",
              ["app_ts", "sensor_ts", "gx", "gy", "gz", "accuracy"],
              gyro)

    write_csv(outdir / "MAGN.csv",
              ["app_ts", "sensor_ts", "mx", "my", "mz", "accuracy"],
              magn)

    write_csv(outdir / "AHRS.csv",
              ["app_ts", "sensor_ts", "pitch", "roll", "yaw",
               "quat2", "quat3", "quat4", "accuracy"],
              ahrs)

    write_csv(outdir / "WIFI.csv",
              ["app_ts", "sensor_ts", "ssid", "bssid", "freq", "rssi"],
              wifi)

    write_csv(outdir / "BLE4.csv",
              ["app_ts", "subtype", "mac", "rssi", "payload"],
              ble4)

    print("Done.")
    print(f"ACCE: {len(acce)}, GYRO: {len(gyro)}, MAGN: {len(magn)}")
    print(f"AHRS: {len(ahrs)}, WIFI: {len(wifi)}, BLE4: {len(ble4)}")
    print(f"Output dir: {outdir}")


if __name__ == "__main__":
    main()
