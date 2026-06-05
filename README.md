# Event Replay Workbench

Event Replay Workbench is a local simulator for object-storage ingestion events. It models a common production problem: replaying events after a downstream failure without processing the same object twice.

The project does not depend on any employer system or cloud account. It uses simple JSON fixtures so the replay behavior can be inspected and tested locally.

## What It Demonstrates

- Idempotent event processing
- Replay windows
- Deterministic failure injection
- Processing ledger design
- Clear replay summaries for operations teams

## Quick Start

```bash
python -m event_replay_workbench.cli examples/events.jsonl --from-date 2024-07-01 --to-date 2024-07-02
```

## Event Format

```json
{"event_id":"evt-001","object_key":"raw/customer/file1.csv","event_time":"2024-07-01T08:00:00","size":1200}
```

## Why This Is Useful

Ingestion systems often need replay after a failed transform, missed trigger, or bad deployment. The hard part is not emitting events again. The hard part is replaying safely, proving what happened, and avoiding duplicates.

## Run Tests

```bash
python -m unittest discover -s tests
```

