#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
REPORT_DIR="$ROOT_DIR/security-reports"
GENERATED_PATH="$ROOT_DIR/${GENERATED_DIR:-generated-output}"

mkdir -p "$REPORT_DIR"

test -d "$GENERATED_PATH"

scan() {
    local SOURCE_PATH="$1"
    local REPORT_NAME="$2"

    docker run --rm \
        --user "$(id -u):$(id -g)" \
        -e HOME=/tmp \
        -v "$SOURCE_PATH:/src:ro" \
        -v "$REPORT_DIR:/reports" \
        semgrep/semgrep:1.120.0 \
        semgrep scan \
        --config p/security-audit \
        --metrics=off \
        --disable-version-check \
        --strict \
        --error \
        --exclude .venv \
        --exclude generated-output \
        --exclude security-reports \
        --exclude target \
        --json \
        --output "/reports/$REPORT_NAME" \
        /src
}

echo "========== SEMGREP: SOURCE CODE =========="

SOURCE_STATUS=0
scan "$ROOT_DIR" semgrep-source.json || SOURCE_STATUS=$?

echo "========== SEMGREP: GENERATED CODE =========="

GENERATED_STATUS=0
scan "$GENERATED_PATH" semgrep-generated.json || GENERATED_STATUS=$?

echo "Source scan exit code: $SOURCE_STATUS"
echo "Generated scan exit code: $GENERATED_STATUS"

if [ "$SOURCE_STATUS" -ne 0 ] || \
   [ "$GENERATED_STATUS" -ne 0 ]; then
    echo "Semgrep security gate failed."
    exit 1
fi

echo "Semgrep security gate passed."
