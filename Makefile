SHELL := /bin/bash
.PHONY: doctor handoff sync-secrets ingest transform up-core up-agent

doctor:
	./scripts/doctor.sh

handoff:
	./scripts/handoff-local-agent.sh

sync-secrets:
	set -a && [ -f .env ] && source .env && set +a && python3 scripts/sync_dlt_secrets.py

ingest: sync-secrets
	set -a && [ -f .env ] && source .env && set +a && python3 pipelines/ingest_orders.py

transform:
	set -a && [ -f .env ] && source .env && set +a && python3 pipelines/transform_orders.py

up-core:
	docker compose --env-file .env -f docker/docker-compose.core.yml up -d

up-agent:
	docker compose --env-file .env -f docker/docker-compose.core.yml -f docker/docker-compose.stage2-agent.yml up -d
