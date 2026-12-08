#!/usr/bin/env python3
"""Summarize bounded SODDIAG D3D11-present and DXGI-present-return records.

Accepts one combined DXVK log or separate `d3d11.log`/`dxgi.log` sinks;
record families are kept distinct and rates use each record's measured
elapsed interval rather than an assumed one-second bucket.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


RECORD = re.compile(
    r"SODDIAG d3d11-present (?:elapsed_ns=(?P<elapsed_ns>\d+) )?calls=(?P<calls>\d+) "
    r"pre_acquire_flushes=(?P<flushes>\d+) ok=(?P<ok>\d+) "
    r"occluded=(?P<occluded>\d+) other=(?P<other>\d+) "
    r"last_hr=(?P<hr>-?\d+) target_fps=(?P<fps>[-+0-9.eE]+)"
)

RETURN_RECORD = re.compile(
    r"SODDIAG dxgi-present-return (?:elapsed_ns=(?P<elapsed_ns>\d+) )?calls=(?P<calls>\d+) "
    r"ok=(?P<ok>\d+) occluded=(?P<occluded>\d+) other=(?P<other>\d+) "
    r"(?:windowed=(?P<windowed>\d+) foreground=(?P<foreground>\d+) )?"
    r"wsi_occluded=(?P<wsi_occluded>\d+) minimized=(?P<minimized>\d+) "
    r"(?:last_windowed=(?P<last_windowed>[01]) last_foreground=(?P<last_foreground>[01]) "
    r"last_wsi_occluded=(?P<last_wsi_occluded>[01]) last_minimized=(?P<last_minimized>[01]) )?"
    r"last_hr=(?P<hr>-?\d+) frame_rate_option=(?P<fps>[-+0-9.eE]+)"
)


def rate_hz(count: int, elapsed_ns: int | None) -> str:
    if not elapsed_ns:
        return "n/a"
    return f"{count * 1_000_000_000 / elapsed_ns:.3f}"


def parse_log_files(paths) -> tuple[list[dict], dict, list[dict], dict]:
    """Parse SODDIAG records from every given log file.

    DXVK emits separate `d3d11.log` and `dxgi.log` sinks, so the summarizer
    accepts one or more files and merges their records in argument order while
    keeping each record family (inner D3D11-present vs outer DXGI-present-return)
    distinct. Rates are derived per record from its measured `elapsed_ns`, not
    assumed one-second buckets; older records without `elapsed_ns` remain supported.
    """
    totals = {key: 0 for key in ("calls", "flushes", "ok", "occluded", "other")}
    records = []
    return_totals = {key: 0 for key in (
        "calls", "ok", "occluded", "other", "windowed", "foreground",
        "wsi_occluded", "minimized",
    )}
    return_records = []
    missing = [str(path) for path in paths if not Path(path).is_file()]
    if missing:
        print(f"log file(s) not found: {', '.join(missing)}", file=sys.stderr)
        raise FileNotFoundError(", ".join(missing))
    for path_str in paths:
        path = Path(path_str)
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            match = RECORD.search(line)
            if match:
                record = {key: int(match.group(key)) for key in totals}
                record["elapsed_ns"] = int(match.group("elapsed_ns")) if match.group("elapsed_ns") else None
                record["hr"] = int(match.group("hr"))
                record["fps"] = float(match.group("fps"))
                records.append(record)
                for key in totals:
                    totals[key] += record[key]
                continue

            match = RETURN_RECORD.search(line)
            if match:
                record = {
                    key: int(match.group(key)) if match.groupdict().get(key) else 0
                    for key in return_totals
                }
                record["elapsed_ns"] = int(match.group("elapsed_ns")) if match.group("elapsed_ns") else None
                for key in ("last_windowed", "last_foreground", "last_wsi_occluded", "last_minimized"):
                    value = match.group(key)
                    record[key] = int(value) if value is not None else None
                record["hr"] = int(match.group("hr"))
                record["fps"] = float(match.group("fps"))
                return_records.append(record)
                for key in return_totals:
                    return_totals[key] += record[key]

    return records, totals, return_records, return_totals


def print_summary(records, totals, return_records, return_totals) -> int:
    """Print the merged D3D11/DXGI SODDIAG summary. Returns a process exit code."""
    if not records and not return_records:
        print("no SODDIAG present records found", file=sys.stderr)
        return 1

    if records:
        print(f"records={len(records)} calls={totals['calls']} flushes={totals['flushes']} "
              f"ok={totals['ok']} occluded={totals['occluded']} other={totals['other']}")
        for index, record in enumerate(records, 1):
            elapsed = record["elapsed_ns"]
            timing = ""
            if elapsed is not None:
                timing = (f" elapsed_s={elapsed / 1_000_000_000:.6f}"
                          f" call_rate_hz={rate_hz(record['calls'], elapsed)}"
                          f" flush_rate_hz={rate_hz(record['flushes'], elapsed)}")
            print("interval={index} calls={calls} flushes={flushes} ok={ok} "
                  "occluded={occluded} other={other} last_hr={hr} target_fps={fps:g}".format(
                      index=index, **record) + timing)

    if return_records:
        print(f"dxgi-return-records={len(return_records)} calls={return_totals['calls']} "
              f"ok={return_totals['ok']} occluded={return_totals['occluded']} "
              f"other={return_totals['other']} windowed={return_totals['windowed']} "
              f"foreground={return_totals['foreground']} wsi_occluded={return_totals['wsi_occluded']} "
              f"minimized={return_totals['minimized']}")
        for index, record in enumerate(return_records, 1):
            elapsed = record["elapsed_ns"]
            timing = ""
            if elapsed is not None:
                timing = (f" elapsed_s={elapsed / 1_000_000_000:.6f}"
                          f" call_rate_hz={rate_hz(record['calls'], elapsed)}")
            state = ""
            if record["last_windowed"] is not None:
                state = (f" last_windowed={record['last_windowed']}"
                         f" last_foreground={record['last_foreground']}"
                         f" last_wsi_occluded={record['last_wsi_occluded']}"
                         f" last_minimized={record['last_minimized']}")
            print("dxgi-return-interval={index} calls={calls} ok={ok} occluded={occluded} "
                  "other={other} windowed={windowed} foreground={foreground} "
                  "wsi_occluded={wsi_occluded} minimized={minimized} "
                  "last_hr={hr} frame_rate_option={fps:g}".format(index=index, **record)
                  + state + timing)
    return 0


def main() -> int:
    if len(sys.argv) < 2:
        print(f"usage: {Path(sys.argv[0]).name} <d3d11-log-or-combined-dxvk-log> [dxgi-log]", file=sys.stderr)
        return 2

    try:
        records, totals, return_records, return_totals = parse_log_files(sys.argv[1:])
    except FileNotFoundError:
        return 2
    return print_summary(records, totals, return_records, return_totals)


if __name__ == "__main__":
    raise SystemExit(main())
