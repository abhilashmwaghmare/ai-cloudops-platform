#!/usr/bin/env bash
set -euo pipefail

echo "Running Trivy filesystem scan on ai-cloudops-platform..."
trivy fs --severity HIGH,CRITICAL --exit-code 0 .

echo "Scanning Dockerfile configurations..."
trivy config --severity HIGH,CRITICAL .
