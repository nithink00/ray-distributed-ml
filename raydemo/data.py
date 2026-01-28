"""Scalable data processing using Ray Data."""

import numpy as np
import pandas as pd
import ray.data


def load_sample_dataset() -> ray.data.Dataset:
    data = [{"id": i, "value": np.random.random(), "category": f"cat-{i % 3}"} for i in range(1000)]
    return ray.data.from_items(data)


def load_csv_dataset(path: str) -> ray.data.Dataset:
    return ray.data.read_csv(path)


def transform_dataset(dataset: ray.data.Dataset) -> ray.data.Dataset:
    def add_features(batch: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
        batch["normalized"] = batch["value"] / batch["value"].max()
        batch["squared"] = batch["value"] ** 2
        return batch

    return dataset.map_batches(add_features)


def aggregate_by_category(dataset: ray.data.Dataset) -> ray.data.Dataset:
    def compute_stats(group: pd.DataFrame) -> pd.DataFrame:
        return pd.DataFrame({
            "category": [group.iloc[0]["category"]],
            "count": [len(group)],
            "mean_value": [group["value"].mean()],
            "sum_value": [group["value"].sum()],
        })

    return dataset.groupby("category").map_groups(compute_stats)


def run_data_pipeline() -> dict:
    dataset = load_sample_dataset()
    print(f"Loaded {dataset.count()} records")

    transformed = transform_dataset(dataset)
    aggregated = aggregate_by_category(transformed)
    results = aggregated.to_pandas()

    return {
        "total_records": dataset.count(),
        "categories": len(results),
        "summary": results.to_dict(orient="records"),
    }
