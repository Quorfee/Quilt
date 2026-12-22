# Handoff Protocol: External AI -> `local.agent`

## Preconditions (Must be true before handing off)
- [ ] Ubuntu Server reachable over SSH/LAN with Docker & Compose v2 installed.
- [ ] Host `age` key provisioned outside the repo (`0600`) and `sops` + `age` installed (or explicit dev-env mode).
- [ ] `.env` exists (non-secret config) and encrypted secrets are available via SOPS/runtime injection.
- [ ] `docker compose -f docker/docker-compose.core.yml ps` shows `minio` and `postgres` healthy.
- [ ] `./scripts/doctor.sh --json` exits `0` with `stage_ready: "stage2_agent"`.

## Mission for `local.agent`
1. Run `python3 scripts/sync_dlt_secrets.py` (via `SecretProvider`) and verify `.dlt/secrets.toml` exists without printing its contents.
2. Ensure required buckets (`bronze`, `silver`, `gold`) exist in MinIO (when `STORAGE_MODE=minio`).
3. Run `python3 pipelines/ingest_orders.py` and `python3 pipelines/transform_orders.py`.
4. Validate `ontology/orders.yaml` against expected output columns.
5. Record completed checks (key names only, never secret values), warnings, and next actions in `state/handoff-state.json`.
