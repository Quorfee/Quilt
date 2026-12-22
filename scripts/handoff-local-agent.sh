#!/usr/bin/env bash
set -euo pipefail

REPORT=$(./scripts/doctor.sh --json)
echo "$REPORT"

if ! echo "$REPORT" | grep -q '"stage_ready": "stage2_agent"'; then
  echo "HOLD: Stage 2 handoff not ready yet. Complete Stage 0/1 first."
  exit 1
fi

echo "READY: Handing off to local.agent (remind: never read raw secret files or age keys)."
