
#!/usr/bin/env bash

set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

PREVIOUS="$ROOT/releases/previous.env"

if [ ! -f "$PREVIOUS" ]; then
    echo "No previous release available."
    exit 1
fi

echo "Rolling back to the previous successful release..."

bash "$ROOT/scripts/deploy.sh" "$PREVIOUS"
