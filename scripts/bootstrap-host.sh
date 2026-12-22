#!/usr/bin/env bash
set -euo pipefail

echo "[Quilt Stage 0] Checking host prerequisites..."
command -v docker >/dev/null 2>&1 && echo "  OK: docker found" || echo "  MISSING: install Docker Engine"
docker compose version >/dev/null 2>&1 && echo "  OK: docker compose v2 found" || echo "  MISSING: install docker-compose-plugin"
command -v python3 >/dev/null 2>&1 && echo "  OK: python3 found" || echo "  MISSING: install python3"
command -v age >/dev/null 2>&1 && echo "  OK: age found" || echo "  INFO: age not installed (needed for SOPS+age secrets)"
command -v sops >/dev/null 2>&1 && echo "  OK: sops found" || echo "  INFO: sops not installed (needed for SOPS+age secrets)"

if [ ! -f .env ]; then
  echo "  INFO: .env not found. Copy .env.example to .env before starting services."
fi
if [ ! -f secrets/.sops.yaml ]; then
  echo "  INFO: secrets/.sops.yaml not found. See secrets/README.md for SOPS+age setup."
fi
