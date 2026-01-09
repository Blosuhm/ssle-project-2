#!/usr/bin/env bash

set -eu

DATA_DIR=${DATA_DIR:-}
NODE_NAME=${NODE_NAME:-}
NODE_IP=${NODE_IP:-}
INITIAL_CLUSTER=${INITIAL_CLUSTER:-}
CLUSTER_TOKEN=${CLUSTER_TOKEN:-}

if [[ -z $DATA_DIR ]]; then
  echo "DATA_DIR not set"
  exit 1
fi

if [[ -z $NODE_NAME ]]; then
  echo "NODE_NAME not set"
  exit 1
fi

if [[ -z $NODE_IP ]]; then
  echo "NODE_IP not set"
  exit 1
fi

if [[ -z $INITIAL_CLUSTER ]]; then
  echo "INITIAL_CLUSTER not set"
  exit 1
fi

if [[ -z $CLUSTER_TOKEN ]]; then
  echo "CLUSTER_TOKEN not set"
  exit 1
fi

etcd --data-dir=$DATA_DIR \
    --name $NODE_NAME \
    --initial-advertise-peer-urls http://$NODE_IP:2380 \
    --listen-peer-urls http://0.0.0.0:2380 \
    --advertise-client-urls http://$NODE_IP:2379 \
    --listen-client-urls http://0.0.0.0:2379 \
    --initial-cluster $INITIAL_CLUSTER \
    --initial-cluster-state new \
    --initial-cluster-token $CLUSTER_TOKEN &

uv run fastapi run --host 0.0.0.0 --port 80
