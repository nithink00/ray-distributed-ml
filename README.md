# Ray Data Platform

Distributed data processing and ML inference using Ray.

## What It Does

- **Parallel Processing** - Process data across multiple workers using Ray Tasks
- **ML Serving** - Serve ML models with Ray Actors
- **Data Pipelines** - Chain tasks together for multi-step processing
- **Scalable Data** - Handle large datasets with Ray Data
- **REST API** - HTTP endpoints with Ray Serve

## Project Structure

```
raydemo/           # Main application
├── processing.py  # Parallel data processing (Ray Tasks)
├── models.py      # ML model serving (Ray Actors)
├── pipeline.py    # Data pipelines (chained tasks)
├── data.py        # Dataset operations (Ray Data)
├── api.py         # HTTP API (Ray Serve)
├── cli.py         # Command line interface
└── cluster.py     # Cluster utilities

scripts/           # Demo and benchmarks
├── demo.py        # Run all features
└── benchmark.py   # Performance testing

kubernetes/        # Kubernetes deployment
├── ray-cluster/   # Ray cluster config
├── ingress-local/ # Local dev access
└── ingress-nginx/ # Production ingress
```

## Quick Start

```bash
# Install
make install

# Run demo
make demo

# Start API server
make serve

# Test API
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Great product!"}'
```

## Commands

```bash
make demo        # Run complete demo
make serve       # Start API server
make process     # Run data processing
make pipeline    # Run data pipeline
make predict     # Run ML predictions
make benchmark   # Performance test
```

## Deploy to Kubernetes

```bash
make cluster           # Create local k3d cluster
make kuberay raycluster # Deploy Ray
make ingress-local     # Setup networking
make status            # Check status
```

## Requirements

- Python 3.11+
- [uv](https://docs.astral.sh/uv/)
- Docker (for Kubernetes)
