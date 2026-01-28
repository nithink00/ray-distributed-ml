"""Command line interface."""

import argparse
import sys

import ray


def cmd_process(args: argparse.Namespace) -> None:
    from raydemo.processing import process_batch

    print("Processing data...")
    records = [{"id": i, "text": f"Sample document {i}"} for i in range(args.count)]
    result = process_batch(records)
    print(f"Processed {len(result['records'])} records")
    print(f"Summary: {result['summary']}")


def cmd_pipeline(args: argparse.Namespace) -> None:
    from raydemo.pipeline import run_pipeline

    print("Running pipeline...")
    result = run_pipeline(args.source, args.destination)
    print(f"Result: {result}")


def cmd_predict(args: argparse.Namespace) -> None:
    from raydemo.models import ModelPool

    print("Running predictions...")
    pool = ModelPool(num_replicas=args.replicas)
    for i, text in enumerate(args.texts):
        pred = pool.predict(text, f"cli-{i}")
        print(f"'{text}' -> {pred.label} ({pred.confidence:.2f})")


def cmd_data(args: argparse.Namespace) -> None:
    from raydemo.data import run_data_pipeline

    print("Running data pipeline...")
    result = run_data_pipeline()
    print(f"Processed {result['total_records']} records, {result['categories']} categories")
    for cat in result["summary"]:
        print(f"  {cat['category']}: count={cat['count']}, mean={cat['mean_value']:.3f}")


def cmd_serve(args: argparse.Namespace) -> None:
    import uvicorn

    from raydemo.api import app

    print(f"Starting server on {args.host}:{args.port}...")
    uvicorn.run(app, host=args.host, port=args.port)


def cmd_info(args: argparse.Namespace) -> None:
    nodes = [n for n in ray.nodes() if n["Alive"]]
    resources = ray.cluster_resources()
    print(f"Ray {ray.__version__}")
    print(f"Nodes: {len(nodes)}, CPUs: {resources.get('CPU', 0)}, Memory: {resources.get('memory', 0) / (1024**3):.1f} GB")


def main() -> None:
    parser = argparse.ArgumentParser(description="Ray Data Platform")
    parser.add_argument("--address", type=str, default=None, help="Ray cluster address")
    subparsers = parser.add_subparsers(dest="command")

    proc = subparsers.add_parser("process", help="Process data")
    proc.add_argument("--count", type=int, default=100)

    pipe = subparsers.add_parser("pipeline", help="Run pipeline")
    pipe.add_argument("--source", type=str, default="sample")
    pipe.add_argument("--destination", type=str, default="output")

    pred = subparsers.add_parser("predict", help="Run predictions")
    pred.add_argument("texts", nargs="+")
    pred.add_argument("--replicas", type=int, default=2)

    subparsers.add_parser("data", help="Run data pipeline")

    srv = subparsers.add_parser("serve", help="Start API server")
    srv.add_argument("--host", type=str, default="0.0.0.0")
    srv.add_argument("--port", type=int, default=8000)

    subparsers.add_parser("info", help="Show cluster info")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    ray.init(address=args.address, ignore_reinit_error=True)
    {"process": cmd_process, "pipeline": cmd_pipeline, "predict": cmd_predict, "data": cmd_data, "serve": cmd_serve, "info": cmd_info}[args.command](args)


if __name__ == "__main__":
    main()
