from __future__ import annotations

import argparse
import json
from datetime import datetime, time

from .workbench import ReplayWorkbench, load_events


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Replay object-storage ingestion events safely.")
    parser.add_argument("events_file")
    parser.add_argument("--from-date", required=True, help="Inclusive date, for example 2024-07-01")
    parser.add_argument("--to-date", required=True, help="Inclusive date, for example 2024-07-02")
    parser.add_argument("--fail-key", action="append", default=[], help="Object key to fail intentionally")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    from_date = datetime.combine(datetime.fromisoformat(args.from_date).date(), time.min)
    to_date = datetime.combine(datetime.fromisoformat(args.to_date).date(), time.max)
    result = ReplayWorkbench().replay(
        load_events(args.events_file),
        from_date=from_date,
        to_date=to_date,
        fail_keys=set(args.fail_key),
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

