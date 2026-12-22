#!/usr/bin/env bash
set -euo pipefail

JSON_MODE=false
if [ "${1:-}" = "--json" ]; then
  JSON_MODE=true
fi

DOCKER_OK=false
COMPOSE_OK=false
ENV_OK=false
SOPS_OK=false
AGE_OK=false
MINIO_OK=false
PG_OK=false

command -v docker >/dev/null 2>&1 && docker info >/dev/null 2>&1 && DOCKER_OK=true
docker compose version >/dev/null 2>&1 && COMPOSE_OK=true
[ -f .env ] && ENV_OK=true
command -v sops >/dev/null 2>&1 && SOPS_OK=true
command -v age >/dev/null 2>&1 && AGE_OK=true

if $DOCKER_OK && $COMPOSE_OK; then
  docker ps --format '{{.Names}}' 2>/dev/null | grep -q '^quilt-minio$' && MINIO_OK=true
  docker ps --format '{{.Names}}' 2>/dev/null | grep -q '^quilt-postgres$' && PG_OK=true
fi

STAGE_READY="stage0_host"
if $DOCKER_OK && $COMPOSE_OK && $ENV_OK; then
  STAGE_READY="stage1_core"
fi
if [ "$STAGE_READY" = "stage1_core" ] && $MINIO_OK && $PG_OK; then
  STAGE_READY="stage2_agent"
fi

if $JSON_MODE; then
  cat <<EOF
{
  "docker_ok": $DOCKER_OK,
  "compose_ok": $COMPOSE_OK,
  "env_ok": $ENV_OK,
  "sops_installed": $SOPS_OK,
  "age_installed": $AGE_OK,
  "minio_running": $MINIO_OK,
  "postgres_running": $PG_OK,
  "stage_ready": "$STAGE_READY"
}
EOF
else
  echo "Quilt Doctor Report"
  echo "  docker_ok:        $DOCKER_OK"
  echo "  compose_ok:       $COMPOSE_OK"
  echo "  env_ok:           $ENV_OK"
  echo "  sops_installed:   $SOPS_OK"
  echo "  age_installed:    $AGE_OK"
  echo "  minio_running:    $MINIO_OK"
  echo "  postgres_running: $PG_OK"
  echo "  stage_ready:      $STAGE_READY"
fi
