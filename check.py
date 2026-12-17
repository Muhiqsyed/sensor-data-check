"""Inspect a fictional single-sensor CSV without using the network."""
import argparse
import csv
from datetime import datetime, timezone
import math
from pathlib import Path


def inspect(path, interval, low, high):
    observed = set()
    latest = None
    notices = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        if next(reader, None) != ["timestamp", "temperature_c"]:
            raise ValueError("expected header timestamp,temperature_c")
        for row in reader:
            line = reader.line_num
            try:
                stamp, raw = row
                instant = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
                temperature = float(raw)
                if instant.utcoffset() is None or not math.isfinite(temperature):
                    raise ValueError
                instant = instant.astimezone(timezone.utc)
            except (ValueError, OverflowError):
                raise ValueError(f"line {line}: expected an offset timestamp and finite temperature") from None
            if instant in observed:
                notices.append(f"line {line}: duplicate timestamp")
            elif latest is not None and instant < latest:
                notices.append(f"line {line}: out of order")
            observed.add(instant)
            latest = instant if latest is None else max(latest, instant)
            if not low <= temperature <= high:
                notices.append(f"line {line}: temperature outside configured range ({temperature:g} C)")
    timeline = sorted(observed)
    for left, right in zip(timeline, timeline[1:]):
        seconds = (right - left).total_seconds()
        if seconds > interval:
            notices.append(f"gap of {seconds:g}s after {left.isoformat()}")
    return len(timeline), notices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--interval", type=float, default=60, help="maximum acceptable gap in seconds")
    parser.add_argument("--low", type=float, default=0)
    parser.add_argument("--high", type=float, default=55)
    args = parser.parse_args()
    if not all(map(math.isfinite, [args.interval, args.low, args.high])) or args.interval <= 0 or args.low > args.high:
        parser.error("expected positive interval and finite ordered temperature bounds")
    try:
        count, notices = inspect(args.csv_file, args.interval, args.low, args.high)
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    print(f"Unique readings: {count}; notices: {len(notices)}")
    for notice in notices:
        print(notice)
    return 1 if notices else 0


if __name__ == "__main__":
    raise SystemExit(main())
