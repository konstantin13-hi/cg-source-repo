#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(git rev-parse --show-toplevel)"
REPORT_DIR="$ROOT_DIR/security-reports"

: "${APP_NAME:?APP_NAME is required}"
: "${APP_PORT:?APP_PORT is required}"
: "${BUILD_NUMBER:?BUILD_NUMBER is required}"

APP_CONTAINER="cg-$APP_NAME"
SCAN_NETWORK="zap-$APP_NAME-$BUILD_NUMBER"
ZAP_CONTAINER="zap-scan-$APP_NAME-$BUILD_NUMBER"

ZAP_IMAGE="ghcr.io/zaproxy/zaproxy:2.16.1"

mkdir -p "$REPORT_DIR"

case "$APP_NAME" in
    clinic-v3|clinic-v4)
        ENDPOINT="/api/patients"
        ;;
    university-v3|university-v4)
        ENDPOINT="/api/students"
        ;;
    *)
        echo "Unsupported application: $APP_NAME"
        exit 1
        ;;
esac

echo "========== WAIT FOR APPLICATION =========="

READY=0

for attempt in $(seq 1 60); do
    if curl -fsS --max-time 3 \
        "http://127.0.0.1:$APP_PORT$ENDPOINT" \
        >/dev/null 2>&1; then

        READY=1
        echo "Application is ready."
        break
    fi

    sleep 2
done

if [ "$READY" -ne 1 ]; then
    echo "Application readiness check failed."
    exit 1
fi

echo "========== CREATE ISOLATED NETWORK =========="

docker network create --internal "$SCAN_NETWORK"

cleanup() {
    docker rm -f "$ZAP_CONTAINER" >/dev/null 2>&1 || true

    docker network disconnect \
        "$SCAN_NETWORK" "$APP_CONTAINER" \
        >/dev/null 2>&1 || true

    docker network rm "$SCAN_NETWORK" \
        >/dev/null 2>&1 || true
}

trap cleanup EXIT

docker network connect "$SCAN_NETWORK" "$APP_CONTAINER"

echo "========== OWASP ZAP SCAN =========="

STATUS=0

docker run \
    --name "$ZAP_CONTAINER" \
    --network "$SCAN_NETWORK" \
    "$ZAP_IMAGE" \
    sh -c "mkdir -p /zap/wrk && \
        zap-baseline.py --autooff \
        -t http://$APP_CONTAINER:8080$ENDPOINT \
        -m 1 \
        -J zap.json \
        -r zap.html" || STATUS=$?

echo "ZAP exit code: $STATUS"

docker cp \
    "$ZAP_CONTAINER:/zap/wrk/zap.json" \
    "$REPORT_DIR/zap.json"

docker cp \
    "$ZAP_CONTAINER:/zap/wrk/zap.html" \
    "$REPORT_DIR/zap.html"

case "$STATUS" in
    0)
        echo "ZAP security gate passed."
        ;;
    2)
        echo "ZAP passed with warnings."
        ;;
    *)
        echo "ZAP security gate failed."
        exit 1
        ;;
esac