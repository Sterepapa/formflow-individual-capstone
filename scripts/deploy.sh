
#!/usr/bin/env bash

set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

mkdir -p releases

exec 9>releases/deploy.lock
flock -x 9

SOURCE="${1:?Usage: deploy.sh RELEASE_FILE}"
CURRENT="$ROOT/release.env"
PREVIOUS="$ROOT/releases/previous.env"

test -f "$SOURCE"
test -f "$CURRENT"

CANDIDATE=$(mktemp "$ROOT/releases/.candidate.XXXXXX")
trap 'rm -f "$CANDIDATE"' EXIT

cp "$SOURCE" "$CANDIDATE"

compose() {
    local manifest="$1"
    shift

    sudo -n docker compose \
        --env-file "$ROOT/.env" \
        --env-file "$manifest" \
        -f "$ROOT/docker-compose.prod.yml" "$@"
}

apply_release() {
    local manifest="$1"
    local expected_version

    expected_version=$(sed -n 's/^APP_VERSION=//p' "$manifest")

    test -n "$expected_version" &&
    compose "$manifest" config --quiet &&
    compose "$manifest" pull backend frontend &&
    compose "$manifest" up -d --wait --wait-timeout 120 &&
    curl -fsS http://localhost/api/health &&
    curl -fsS http://localhost/api/version |
        python3 -c '
import json
import sys

data = json.load(sys.stdin)
assert data["version"] == sys.argv[1], "Version mismatch"
print("Verified release:", data["version"])
' "$expected_version"
}

echo "Deploying candidate release..."

if apply_release "$CANDIDATE"; then

    if ! cmp -s "$CURRENT" "$CANDIDATE"; then
        cp "$CURRENT" "$PREVIOUS.tmp"
        mv "$PREVIOUS.tmp" "$PREVIOUS"

        cp "$CANDIDATE" "$CURRENT.tmp"
        mv "$CURRENT.tmp" "$CURRENT"
    fi

    echo "Deployment successful."

else
    echo "Deployment failed. Restoring known-good release."

    if apply_release "$CURRENT"; then
        echo "Previous release restored."
    else
        echo "CRITICAL: Automatic recovery failed."
    fi

    exit 1
fi
