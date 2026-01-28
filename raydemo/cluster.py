"""Cluster utilities for Ray."""

import socket
import sys
import time
from collections import Counter
from typing import Any

import grpc
import grpc._channel
import ray
import ray.core.generated.ray_client_pb2 as ray_client_pb2
import ray.core.generated.ray_client_pb2_grpc as ray_client_pb2_grpc


def ping(address: str = "localhost:10001") -> bool:
    """Quick health check for a Ray cluster."""
    try:
        with grpc.insecure_channel(address) as channel:
            stub = ray_client_pb2_grpc.RayletDriverStub(channel)
            request = ray_client_pb2.ClusterInfoRequest(type="PING")  # type: ignore
            stub.ClusterInfo(request)
            return True
    except grpc._channel._InactiveRpcError:  # noqa: SLF001
        return False


def get_cluster_info() -> dict[str, Any]:
    """Get information about the connected cluster."""
    nodes = [n for n in ray.nodes() if n["Alive"]]
    resources = ray.cluster_resources()

    return {
        "ray_version": ray.__version__,
        "nodes": len(nodes),
        "cpus": resources.get("CPU", 0),
        "memory_gb": resources.get("memory", 0) / (1024**3),
        "gpus": resources.get("GPU", 0),
    }


def wait_for_nodes(required: int, timeout: int = 60) -> bool:
    """Wait for cluster to have required number of nodes."""
    start = time.time()

    while time.time() - start < timeout:
        resources = ray.cluster_resources()
        node_keys = [k for k in resources if "node" in k]
        count = sum(resources[k] for k in node_keys)

        if count >= required:
            return True

        print(f"Waiting for nodes: {int(count)}/{required}")
        sys.stdout.flush()
        time.sleep(2)

    return False


@ray.remote
def get_worker_hostname() -> str:
    """Get hostname of the worker running this task."""
    time.sleep(0.001)
    return socket.gethostname()


def get_task_distribution(num_tasks: int = 1000) -> dict[str, int]:
    """See how tasks are distributed across nodes."""
    futures = [get_worker_hostname.remote() for _ in range(num_tasks)]
    hostnames = ray.get(futures)
    return dict(Counter(hostnames))
