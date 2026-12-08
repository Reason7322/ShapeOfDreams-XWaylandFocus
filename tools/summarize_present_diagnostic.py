#!/usr/bin/env python3
"""Summarize bounded SODDIAG D3D11-present records from a DXVK log."""

from __future__ import annotations

import re
import sys
from pathlib import Path


RECORD = re.compile(
    r"SODDIAG d3d11-present calls=(?P<calls>\d+) "
    r"pre_acquire_flushes=(?P<flushes>\d+) ok=(?P<ok>\d+) "
    r"occluded=(?P<occluded>\d+) other=(?P<other>\d+) "
    r"last_hr=(?P<hr>-?\d+) target_fps=(?P<fps>[-+0-9.eE]+)"
)

RETURN_RECORD = re.compile(
    r"SODDIAG dxgi-present-return calls=(?P<calls>\d+) "
    r"ok=(?P<ok>\d+) occluded=(?P<occluded>\d+) other=(?P<other>\d+) "
    r"wsi_occluded=(?P<wsi_occluded>\d+) minimized=(?P<minimized>\d+) "
    r"last_hr=(?P<hr>-?\d+) frame_rate_option=(?P<fps>[-+0-9.eE]+)"
)


def main() -> int:
    if len(sys.argv) != 2:
        print(f"usage: {Path(sys.argv[0]).name} <dxvk-log>", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    totals = {key: 0 for key in ("calls", "flushes", "ok", "occluded", "other")}
    records = []
    return_totals = {key: 0 for key in ("calls", "ok", "occluded", "other", "wsi_occluded", "minimized")}
    return_records = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        match = RECORD.search(line)
        if match:
            record = {key: int(match.group(key)) for key in totals}
            record["hr"] = int(match.group("hr"))
            record["fps"] = float(match.group("fps"))
            records.append(record)
            for key in totals:
                totals[key] += record[key]
            continue

        match = RETURN_RECORD.search(line)
        if match:
            record = {key: int(match.group(key)) for key in return_totals}
            record["hr"] = int(match.group("hr"))
            record["fps"] = float(match.group("fps"))
            return_records.append(record)
            for key in return_totals:
                return_totals[key] += record[key]

    if not records and not return_records:
        print("no SODDIAG present records found", file=sys.stderr)
        return 1

    if records:
        print(f"records={len(records)} calls={totals['calls']} flushes={totals['flushes']} "
              f"ok={totals['ok']} occluded={totals['occluded']} other={totals['other']}")
        for index, record in enumerate(records, 1):
            print("interval={index} calls={calls} flushes={flushes} ok={ok} "
                  "occluded={occluded} other={other} last_hr={hr} target_fps={fps:g}".format(
                      index=index, **record))

    if return_records:
        print(f"dxgi-return-records={len(return_records)} calls={return_totals['calls']} "
              f"ok={return_totals['ok']} occluded={return_totals['occluded']} "
              f"other={return_totals['other']} wsi_occluded={return_totals['wsi_occluded']} "
              f"minimized={return_totals['minimized']}")
        for index, record in enumerate(return_records, 1):
            print("dxgi-return-interval={index} calls={calls} ok={ok} occluded={occluded} "
                  "other={other} wsi_occluded={wsi_occluded} minimized={minimized} "
                  "last_hr={hr} frame_rate_option={fps:g}".format(index=index, **record))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
