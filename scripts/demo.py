#!/usr/bin/env python
"""Run all Ray features in one demo."""

import ray


def main() -> None:
    print("=" * 50)
    print("Ray Data Platform Demo")
    print("=" * 50)

    ray.init(ignore_reinit_error=True)

    print("\n[1/4] Data Processing")
    print("-" * 30)
    from raydemo.processing import process_batch

    records = [{"id": i, "text": f"Document {i}"} for i in range(20)]
    result = process_batch(records)
    print(f"Processed {len(result['records'])} records")

    print("\n[2/4] ML Inference")
    print("-" * 30)
    from raydemo.models import ModelPool

    pool = ModelPool(num_replicas=2)
    for text in ["Great product!", "Terrible service", "It's okay"]:
        pred = pool.predict(text)
        print(f"'{text}' -> {pred.label} ({pred.confidence:.2f})")

    print("\n[3/4] Chained Pipeline")
    print("-" * 30)
    from raydemo.pipeline import run_pipeline

    result = run_pipeline("demo-source", "demo-output")
    print(f"Status: {result['status']}, Records: {result['records_saved']}")

    print("\n[4/4] Ray Data")
    print("-" * 30)
    from raydemo.data import run_data_pipeline

    result = run_data_pipeline()
    print(f"Processed {result['total_records']} records, {result['categories']} categories")

    print("\n" + "=" * 50)
    print("Done! Try: make serve")
    print("=" * 50)


if __name__ == "__main__":
    main()
