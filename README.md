# Quilt (NUC Mini-Fabric Bootstrap Repo)

A bootstrapped, AI-agent-friendly starter repository for provisioning a single-node Ubuntu + Docker
Medallion lakehouse stack on an older NUC, designed to hand off final configuration to a
local agent (`local.agent`) once OS, Docker, and core infrastructure are healthy.

## Two-Stage Handoff Model
1. **Stage 0-1 (External AI / Human):** Provision Ubuntu Server, Docker Engine + Compose v2,
   generate/store the host `age` key (`0600`, outside the repo), decrypt or inject secrets via
   SOPS + `age`, bring up `minio` + `postgres`, and validate health with `./scripts/doctor.sh`.
2. **Stage 2 (Local Agent Handoff):** Once `./scripts/doctor.sh` reports `stage2_agent`, point
   your local agent (Ollama/LM Studio/CLI agent) at `AGENT_HANDOFF.md`, `AGENTS.md`, and
   `schemas/agent-state.schema.json` to finish bucket/secret syncing, `dlt`/`dbt` smoke runs,
   ontology registration, and Cube/BI wiring.

## Quick Start
```bash
cp .env.example .env
# Prefer SOPS + age for real secrets (see secrets/README.md)
./scripts/bootstrap-host.sh      # Stage 0: OS/Docker/age/sops checks
./scripts/doctor.sh              # Check readiness & emit state snapshot
./scripts/handoff-local-agent.sh # Stage 2: Print/verify agent handoff packet
```

## Repo Layout
- `AGENTS.md` — Canonical operating rules, blast-radius guardrails, secret boundaries, and ledger protocol.
- `AGENT_HANDOFF.md` — Explicit contract for handing off from external chat/human to `local.agent`.
- `.env.example` — Non-secret template for storage, DB, semantic, and agent config.
- `secrets/README.md` — SOPS + `age` conventions, key placement, rotation, and runtime injection.
- `secrets/.sops.yaml.example` — Starter SOPS creation rules (copy to `.sops.yaml` with your `age` public key).
- `secrets/quilt.env.sops.example` — Example encrypted-shape layout (never store real plaintext here).
- `config/secret_provider.py` — `SecretProvider` protocol + `EnvSecretProvider` and `SopsAgeSecretProvider` adapters.
- `config/storage_config.py` — Shared `STORAGE_MODE` (`local` | `minio`) loader backed by `SecretProvider`.
- `scripts/sync_dlt_secrets.py` — Generates `.dlt/secrets.toml` from resolved `SecretProvider` values.
- `docker/docker-compose.core.yml` — Core storage and metadata services.
- `docker/docker-compose.stage2-agent.yml` — Agent runner container with read-only secret conventions.
- `pipelines/ingest_orders.py` — Sample `dlt` ingestion resource.
- `pipelines/transform_orders.py` — Sample DuckDB Medallion transform.
- `ontology/orders.yaml` — Starter YAML ontology & lineage metadata stub.
- `schemas/agent-state.schema.json` — JSON Schema for machine-readable handoff/status state.
