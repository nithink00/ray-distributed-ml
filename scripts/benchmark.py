#!/usr/bin/env python
"""Benchmark cluster performance."""

import argparse
import time

import ray


@ray.remote
def benchmark_task(n: int) -> int:
    total = 0
    for i in range(n):
        total += i
    return total


def run_benchmark(num_tasks: int, work_per_task: int) -> dict:
    print(f"Running {num_tasks} tasks...")

    start = time.time()
    futures = [benchmark_task.remote(work_per_task) for _ in range(num_tasks)]
    results = ray.get(futures)
    elapsed = time.time() - start

    return {
        "tasks": num_tasks,
        "elapsed_seconds": elapsed,
        "tasks_per_second": num_tasks / elapsed,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Cluster benchmark")
    parser.add_argument("--tasks", type=int, default=1000)
    parser.add_argument("--work", type=int, default=10000)
    parser.add_argument("--address", type=str, default=None)
    args = parser.parse_args()

    ray.init(address=args.address, ignore_reinit_error=True)

    print("=" * 50)
    print("Cluster Benchmark")
    print("=" * 50)

    from raydemo.cluster import get_cluster_info

    info = get_cluster_info()
    print(f"\nCluster: {info['nodes']} nodes, {info['cpus']} CPUs")

    result = run_benchmark(args.tasks, args.work)

    print(f"\nResults:")
    print(f"  Tasks: {result['tasks']}")
    print(f"  Time: {result['elapsed_seconds']:.2f}s")
    print(f"  Throughput: {result['tasks_per_second']:.0f} tasks/sec")


if __name__ == "__main__":
    main()
