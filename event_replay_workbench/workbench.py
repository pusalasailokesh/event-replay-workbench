from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ReplayEvent:
    event_id: str
    object_key: str
    event_time: datetime
    size: int

    @property
    def fingerprint(self) -> str:
        raw = f"{self.object_key}:{self.size}".encode("utf-8")
        return hashlib.sha256(raw).hexdigest()[:16]


def parse_event(payload: dict[str, Any]) -> ReplayEvent:
    return ReplayEvent(
        event_id=payload["event_id"],
        object_key=payload["object_key"],
        event_time=datetime.fromisoformat(payload["event_time"]),
        size=int(payload["size"]),
    )


def load_events(path: str | Path) -> list[ReplayEvent]:
    with Path(path).open(encoding="utf-8") as handle:
        return [parse_event(json.loads(line)) for line in handle if line.strip()]


class ReplayWorkbench:
    def __init__(self, processed_fingerprints: set[str] | None = None) -> None:
        self.processed_fingerprints = processed_fingerprints or set()
        self.ledger: list[dict[str, Any]] = []

    def replay(
        self,
        events: list[ReplayEvent],
        from_date: datetime,
        to_date: datetime,
        fail_keys: set[str] | None = None,
    ) -> dict[str, Any]:
        fail_keys = fail_keys or set()
        summary = {"processed": 0, "skipped_duplicate": 0, "failed": 0}

        for event in sorted(events, key=lambda item: item.event_time):
            if not from_date <= event.event_time <= to_date:
                continue

            if event.fingerprint in self.processed_fingerprints:
                summary["skipped_duplicate"] += 1
                self._record(event, "skipped_duplicate")
                continue

            if event.object_key in fail_keys:
                summary["failed"] += 1
                self._record(event, "failed")
                continue

            self.processed_fingerprints.add(event.fingerprint)
            summary["processed"] += 1
            self._record(event, "processed")

        return {"summary": summary, "ledger": self.ledger}

    def _record(self, event: ReplayEvent, status: str) -> None:
        self.ledger.append(
            {
                "event_id": event.event_id,
                "object_key": event.object_key,
                "fingerprint": event.fingerprint,
                "status": status,
            }
        )

