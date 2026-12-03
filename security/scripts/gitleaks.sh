#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
REPORT_DIR="$ROOT_DIR/security-reports"

mkdir -p "$REPORT_DIR"

echo "========== GITLEAKS SCAN =========="

docker run --rm \
    --network none \
    --user "$(id -u):$(id -g)" \
    -v "$ROOT_DIR:/repo:ro" \
    -v "$REPORT_DIR:/reports" \
    ghcr.io/gitleaks/gitleaks:v8.24.3 \
    git /repo \
    --log-opts="HEAD" \
    --redact=100 \
    --report-format=json \
    --report-path=/reports/gitleaks.json

echo "Gitleaks security gate passed."