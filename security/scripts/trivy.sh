#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
REPORT_DIR="$ROOT_DIR/security-reports"
GENERATED_PATH="$ROOT_DIR/${GENERATED_DIR:-generated-output}"
CACHE_DIR="${TRIVY_CACHE_DIR:-$HOME/.cache/cg-trivy}"

TRIVY_IMAGE="aquasec/trivy:0.61.1"

: "${IMAGE_TAG:?IMAGE_TAG is required}"

mkdir -p "$REPORT_DIR" "$CACHE_DIR"

test -d "$GENERATED_PATH"

docker image inspect "$IMAGE_TAG" >/dev/null

run_trivy() {
    docker run --rm \
        --user "$(id -u):$(id -g)" \
        -e HOME=/tmp \
        -v "$ROOT_DIR:/source:ro" \
        -v "$GENERATED_PATH:/generated:ro" \
        -v "$REPORT_DIR:/reports" \
        -v "$CACHE_DIR:/cache" \
        "$TRIVY_IMAGE" "$@"
}

echo "========== TRIVY: SOURCE DEPENDENCIES =========="

run_trivy fs \
    --cache-dir /cache \
    --scanners vuln \
    --skip-dirs /source/.venv \
    --skip-dirs /source/generated-output \
    --skip-dirs /source/security-reports \
    --format json \
    --output /reports/trivy-source.json \
    /source

echo "========== TRIVY: CONFIGURATION =========="

run_trivy config \
    --cache-dir /cache \
    --format json \
    --output /reports/trivy-config.json \
    /generated

echo "========== TRIVY: DOCKER IMAGE =========="

IMAGE_ARCHIVE="$(mktemp -d)"

trap 'rm -rf "$IMAGE_ARCHIVE"' EXIT

docker save -o "$IMAGE_ARCHIVE/application.tar" "$IMAGE_TAG"

docker run --rm \
    --user "$(id -u):$(id -g)" \
    -e HOME=/tmp \
    -v "$IMAGE_ARCHIVE:/images:ro" \
    -v "$REPORT_DIR:/reports" \
    -v "$CACHE_DIR:/cache" \
    "$TRIVY_IMAGE" \
    image \
    --input /images/application.tar \
    --cache-dir /cache \
    --scanners vuln \
    --format json \
    --output /reports/trivy-image.json

echo "========== TRIVY: SECURITY QUALITY GATE =========="

python3 - "$REPORT_DIR" <<'PY'
import json
import sys
from pathlib import Path
from collections import Counter

report_dir = Path(sys.argv[1])
blocked = 0

reports = {
    "trivy-source.json": "Vulnerabilities",
    "trivy-config.json": "Misconfigurations",
    "trivy-image.json": "Vulnerabilities",
}

for filename, finding_type in reports.items():
    data = json.loads((report_dir / filename).read_text())

    if not data.get("Results"):
        raise SystemExit(f"Missing scan results: {filename}")

    counts = Counter(
        finding.get("Severity", "UNKNOWN")
        for result in data["Results"]
        for finding in (result.get(finding_type) or [])
    )

    print(f"\n{filename}")

    for severity in ("CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"):
        print(f"  {severity}: {counts[severity]}")

    blocked += counts["CRITICAL"] + counts["HIGH"]

print(f"\nBlocking findings: {blocked}")

if blocked:
    print("Trivy security gate failed.")
    sys.exit(1)

print("Trivy security gate passed.")
PY

