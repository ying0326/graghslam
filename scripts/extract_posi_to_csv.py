import argparse
from pathlib import Path
import csv

# IPIN log: POSI;Timestamp(s);Counter;Latitude;Longitude;floor;building
# We'll export: app_ts,sensor_ts,lat,lon,floor,building
# - app_ts: same as Timestamp(s) (seconds)
# - sensor_ts: keep blank or same (to match your other csv style); here we store same as app_ts

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--log", required=True, help="path to raw/log.txt")
    parser.add_argument("--out", required=True, help="path to csv/POSI.csv")
    args = parser.parse_args()

    log_path = Path(args.log)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    with log_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line.startswith("POSI;"):
                continue
            parts = line.split(";")
            # POSI;ts;counter;lat;lon;floor;building
            if len(parts) < 7:
                continue
            _, ts, counter, lat, lon, floor, building = parts[:7]
            # Normalize commas / spaces
            ts = ts.strip()
            lat = lat.strip()
            lon = lon.strip()
            floor = floor.strip()
            building = building.strip()

            # Some files may have empty fields; keep as-is
            rows.append([ts, ts, lat, lon, floor, building])

    if not rows:
        # If no POSI found, do not create empty file (safer for downstream checks)
        print(f"[WARN] no POSI lines found in: {log_path}")
        return

    with out_path.open("w", newline="", encoding="utf-8") as fo:
        w = csv.writer(fo)
        w.writerow(["app_ts", "sensor_ts", "lat", "lon", "floor", "building"])
        w.writerows(rows)

    print(f"[OK] POSI -> {out_path}")
    print(f"[OK] rows={len(rows)} cols=6")


if __name__ == "__main__":
    main()
