"""Parallel data processing using Ray Tasks."""

import time
from typing import Any

import ray


@ray.remote
def process_record(record: dict[str, Any]) -> dict[str, Any]:
    time.sleep(0.01)
    return {
        **record,
        "processed": True,
        "score": len(str(record.get("text", ""))) * 0.1,
    }


@ray.remote
def aggregate_results(results: list[dict[str, Any]]) -> dict[str, Any]:
    scores = [r.get("score", 0) for r in results]
    return {
        "total_records": len(results),
        "avg_score": sum(scores) / len(scores) if scores else 0,
        "max_score": max(scores) if scores else 0,
        "min_score": min(scores) if scores else 0,
    }


def process_batch(records: list[dict[str, Any]]) -> dict[str, Any]:
    futures = [process_record.remote(record) for record in records]
    processed = ray.get(futures)
    summary = ray.get(aggregate_results.remote(processed))
    return {"records": processed, "summary": summary}
