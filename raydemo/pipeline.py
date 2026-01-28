"""Data pipelines using Ray Tasks."""

from typing import Any

import ray


@ray.remote
def load_data(source: str) -> list[dict[str, Any]]:
    print(f"Loading data from: {source}")
    return [{"id": f"doc-{i}", "text": f"Sample text document {i}", "source": source} for i in range(10)]


@ray.remote
def validate_data(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    print(f"Validating {len(records)} records")
    valid = [{**r, "validated": True} for r in records if r.get("text")]
    print(f"Valid records: {len(valid)}")
    return valid


@ray.remote
def enrich_data(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    print(f"Enriching {len(records)} records")
    return [
        {**r, "word_count": len(r.get("text", "").split()), "char_count": len(r.get("text", ""))}
        for r in records
    ]


@ray.remote
def save_results(records: list[dict[str, Any]], destination: str) -> dict[str, Any]:
    print(f"Saving {len(records)} records to: {destination}")
    return {"destination": destination, "records_saved": len(records), "status": "success"}


def run_pipeline(source: str = "sample-data", destination: str = "output") -> dict[str, Any]:
    """Run the data pipeline: load -> validate -> enrich -> save."""
    raw_data = load_data.remote(source)
    validated = validate_data.remote(raw_data)
    enriched = enrich_data.remote(validated)
    result = save_results.remote(enriched, destination)
    return ray.get(result)
