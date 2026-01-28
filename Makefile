
MAKEFLAGS += --warn-undefined-variables
SHELL = /bin/bash -o pipefail
.DEFAULT_GOAL := help

.PHONY: help install clean check format pyright test dist publish hooks \
        demo benchmark process pipeline predict data serve api-test info \
        cluster kuberay push raycluster raycluster-std restart delete \
        ingress-local ingress-nginx forward shell status version ping \
        logs-head logs-worker logs-autoscaler


## Show this help message
help:
	@awk '/^##.*$$/,/^[~\/\.0-9a-zA-Z_-]+:/' $(MAKEFILE_LIST) | awk '!(NR%2){print $$0p}{p=$$0}' | awk 'BEGIN {FS = ":.*?##"}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}' | sort

.uv:
	@uv --version || { echo 'Please install uv: https://docs.astral.sh/uv/getting-started/installation/' && exit 13 ;}

.sync:
	uv sync

## Delete the virtual environment
clean:
	rm -rf .venv

## Install dependencies
install: .uv .sync

## Format, lint, and type check
check: export SKIP=test
check: hooks

## Format and lint only
format: export SKIP=pyright,test
format: hooks

## Run pyright type checker
pyright:
	PYRIGHT_PYTHON_IGNORE_WARNINGS=1 uv run pyright

## Run tests
test:
	uv run pytest

## Build Python wheel
dist:
	rm -rf build dist *.egg-info
	uv run -m build --wheel

## Publish to PyPI
publish:
	uv run twine upload dist/*

## Run pre-commit hooks
hooks:
	uv run pre-commit run --color=always --all-files --hook-stage push

## Run the complete demo
demo:
	uv run python scripts/demo.py

## Run cluster benchmark
benchmark:
	uv run python scripts/benchmark.py

## Run data processing
process:
	uv run python -m raydemo.cli process --count 50

## Run data pipeline
pipeline:
	uv run python -m raydemo.cli pipeline

## Run predictions
predict:
	uv run python -m raydemo.cli predict "Great product!" "Terrible service" "It's okay"

## Run Ray Data pipeline
data:
	uv run python -m raydemo.cli data

## Start the API server
serve:
	uv run python -m raydemo.cli serve

## Test the API
api-test:
	curl -s http://localhost:8000/health | python -m json.tool
	curl -s -X POST http://localhost:8000/predict \
		-H "Content-Type: application/json" \
		-d '{"text": "This is amazing!", "id": "test-1"}' | python -m json.tool

## Show cluster info
info:
	uv run python -m raydemo.cli info

## Create k3d cluster with registry
cluster:
	k3d cluster create ray --registry-create ray-registry:0.0.0.0:5550 --agents 2 --wait \
		-p 10001:10001@loadbalancer -p 8265:8265@loadbalancer -p 6379:6379@loadbalancer \
		--k3s-arg '--kubelet-arg=eviction-hard=imagefs.available<1%,nodefs.available<1%@agent:*' \
		--k3s-arg '--kubelet-arg=eviction-minimum-reclaim=imagefs.available=1%,nodefs.available=1%@agent:*' \
		--k3s-arg '--kubelet-arg=eviction-hard=imagefs.available<1%,nodefs.available<1%@server:0' \
		--k3s-arg '--kubelet-arg=eviction-minimum-reclaim=imagefs.available=1%,nodefs.available=1%@server:0'
	@echo -e "\nTo use your cluster, run:\n"
	@echo "export KUBECONFIG=$$(k3d kubeconfig write ray)"

kuberay_version = 1.3.2

## Install KubeRay operator
kuberay:
	helm repo add kuberay https://ray-project.github.io/kuberay-helm/
	helm repo update kuberay
	helm upgrade --install kuberay-operator kuberay/kuberay-operator --version $(kuberay_version) --wait --debug > /dev/null

## Build and push Docker image
push: service=app-$(shell uname -m)
push:
	docker compose build $(service) && docker compose push $(service)

## Deploy Ray cluster (custom image)
raycluster: push
	helm upgrade --install raycluster kuberay/ray-cluster --version $(kuberay_version) \
		--values kubernetes/ray-cluster/values.yaml --wait --debug > /dev/null
	make restart

## Deploy Ray cluster (standard image)
raycluster-std:
	helm upgrade --install raycluster kuberay/ray-cluster --version $(kuberay_version) \
		--values kubernetes/ray-cluster/values.yaml \
		--set image.repository=rayproject/ray --set image.tag=2.45.0-py311 \
		--wait --debug > /dev/null
	make restart

## Restart Ray cluster pods
restart:
	kubectl delete pod -lapp.kubernetes.io/name=kuberay --wait=false || true

## Delete Ray cluster
delete:
	kubectl delete raycluster raycluster-$(cluster_name)

cluster_name = kuberay
service_name = raycluster-$(cluster_name)-head-svc

## Install local ingress (k3d)
ingress-local:
	helm upgrade --install rayingress kubernetes/ingress-local --set cluster=raycluster-$(cluster_name) --wait

## Install NGINX ingress
ingress-nginx:
	helm upgrade --install rayingress kubernetes/ingress-nginx --wait

## Port-forward services
forward:
	kubectl port-forward svc/$(service_name) 10001:10001 8265:8265 6379:6379

## SSH to head pod
shell:
	kubectl exec -i -t service/$(service_name) -- /bin/bash

## Show Ray status
status:
	uv run ray status --address localhost:6379 -v

## Print Ray version
version:
	uv run python -c 'import ray; print(f"{ray.__version__} {ray.__commit__}")'

## Ping cluster
ping:
	uv run python -c "from raydemo.cluster import ping; print('OK' if ping() else 'FAILED')"

## Head node logs
logs-head:
	kubectl logs -lray.io/cluster=raycluster-kuberay -lray.io/node-type=head -c ray-head -f

## Worker node logs
logs-worker:
	kubectl logs -lray.io/group=workergroup -f

## Autoscaler logs
logs-autoscaler:
	kubectl logs -lray.io/cluster=raycluster-kuberay -lray.io/node-type=head -c autoscaler -f
