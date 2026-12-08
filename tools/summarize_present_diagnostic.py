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
    r"last_hr=(?P<hr>-?\d+) elapsed_ms=(?P<elapsed>[-+0-9.eE]+) target_fps=(?P<fps>[-+0-9.eE]+)"
)


def main() -> int:
    if len(sys.argv) != 2:
        print(f"usage: {Path(sys.argv[0]).name} <dxvk-log>", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    totals = {key: 0 for key in ("calls", "flushes", "ok", "occluded", "other")}
    records = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        match = RECORD.search(line)
        if not match:
            continue
        record = {key: int(match.group(key)) for key in totals}
        record["hr"] = int(match.group("hr"))
        record["fps"] = float(match.group("fps"))
        record["elapsed"] = float(match.group("elapsed"))
        records.append(record)
        for key in totals:
            totals[key] += record[key]

    if not records:
        print("no SODDIAG d3d11-present records found", file=sys.stderr)
        return 1

    print(f"records={len(records)} calls={totals['calls']} flushes={totals['flushes']} "
          f"ok={totals['ok']} occluded={totals['occluded']} other={totals['other']}")
    for index, record in enumerate(records, 1):
        print("interval={index} calls={calls} flushes={flushes} ok={ok} "
              "occluded={occluded} other={other} last_hr={hr} target_fps={fps:g} "
              "elapsed_ms={elapsed:g} calls_per_sec={rate}".format(
                  index=index, rate=(f"{record['calls'] * 1000 / record['elapsed']:.1f}" if record["elapsed"] > 0 else "n/a"), **record))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
