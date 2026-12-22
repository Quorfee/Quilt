# Quilt Agent Operating Contract

## Principles
- **Facts vs. Assumptions:** Never invent container states, ports, or schemas. Always read
  `state/handoff-state.json` and live health outputs first.
- **Blast-Radius Governance:**
  - Safe / Auto-allowed: reading files, running `doctor.sh`, syncing `.dlt/secrets.toml` via
    `scripts/sync_dlt_secrets.py`, running idempotent sample pipelines in `local` or dev `minio` buckets.
  - Approval required: altering firewall/UFW rules, rotating production credentials, deleting
    MinIO buckets/volumes, modifying `docker-compose.core.yml` ports.
- **Single Source of Truth:** Non-secret defaults live in `.env`; secret resolution goes through
  `config/secret_provider.py` (`SecretProvider`). Do not hardcode credentials in Python scripts or SQL.

## Secret Access Guardrails (Hard Rules)
- **Never read, print, dump, copy, or commit raw secret material:**
  - Do **not** read `SOPS_AGE_KEY_FILE` (for example `/etc/quilt/age-key.txt` or `~/.config/sops/age/keys.txt`),
    private keys, `.dlt/secrets.toml`, `/run/secrets/*`, or plaintext `.env` files into prompts, logs,
    diffs, or `state/handoff-state.json`.
  - Do **not** run `env`, `printenv`, `docker inspect`, or shell expansions that echo secret values.
  - Prefer `SecretProvider` / `sops exec-env` / scoped runtime mounts over file reads.
  - If a task requires a missing or rotated secret, report the missing key **name** only and request
    human/host remediation.

## State Ledger
Update `state/handoff-state.json` after each milestone using `schemas/agent-state.schema.json`.
