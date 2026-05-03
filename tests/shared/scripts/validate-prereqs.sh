#!/usr/bin/env bash
set -euo pipefail

root_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$root_dir"

test -f package.json
test -f pnpm-workspace.yaml
test ! -f package-lock.json
test ! -f yarn.lock
test ! -f bun.lockb

test -f services/api/pyproject.toml
test -f services/workers/pyproject.toml
test -f services/replay-renderer/pyproject.toml
test ! -f requirements.txt
test ! -f poetry.lock

for service in postgres redis minio; do
  grep -q "^  ${service}:" infra/docker/docker-compose.yml
done

grep -q "mock-render-worker" infra/docker/docker-compose.yml
grep -q "lolcoach_postgres_data" infra/docker/docker-compose.yml

echo "Layer 0 prerequisites present."
