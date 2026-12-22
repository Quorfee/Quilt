from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os
import subprocess
from typing import Protocol


class SecretNotFoundError(KeyError):
    """Raised when a required secret key is missing from all configured sources."""


class SecretProvider(Protocol):
    """Adapter interface for resolving secrets without hardcoding backends."""

    def get(self, key: str, default: str | None = None) -> str | None: ...
    def require(self, key: str) -> str: ...


def _parse_dotenv(raw: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        k, v = stripped.split("=", 1)
        values[k.strip()] = v.strip().strip('"').strip("'")
    return values


@dataclass(frozen=True)
class EnvSecretProvider:
    """Reads from /run/secrets/<key_lower> (if present) then process environment."""

    secrets_dir: Path = Path("/run/secrets")

    def get(self, key: str, default: str | None = None) -> str | None:
        file_candidate = self.secrets_dir / key.lower()
        if file_candidate.is_file():
            return file_candidate.read_text(encoding="utf-8").strip()
        return os.environ.get(key, default)

    def require(self, key: str) -> str:
        val = self.get(key)
        if val is None or val == "":
            raise SecretNotFoundError(f"Missing required secret: {key}")
        return val


@dataclass(frozen=True)
class SopsAgeSecretProvider:
    """Decrypts a SOPS+age dotenv file on demand; falls back to EnvSecretProvider."""

    secrets_file: Path
    age_key_file: Path | None = None
    fallback: EnvSecretProvider = EnvSecretProvider()
    _cache: dict[str, str] | None = None

    def _load_decrypted(self) -> dict[str, str]:
        if not self.secrets_file.is_file():
            return {}
        env = os.environ.copy()
        if self.age_key_file is not None:
            env["SOPS_AGE_KEY_FILE"] = str(self.age_key_file)
        proc = subprocess.run(
            [
                "sops",
                "--decrypt",
                "--input-type",
                "dotenv",
                "--output-type",
                "dotenv",
                str(self.secrets_file),
            ],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"SOPS decryption failed for {self.secrets_file.name} (exit {proc.returncode})"
            )
        return _parse_dotenv(proc.stdout)

    def get(self, key: str, default: str | None = None) -> str | None:
        # Check mounted /run/secrets and explicit env overrides first for runtime injection
        file_candidate = self.fallback.secrets_dir / key.lower()
        if file_candidate.is_file():
            return file_candidate.read_text(encoding="utf-8").strip()
        if key in os.environ and os.environ[key] != "":
            return os.environ[key]

        decrypted = self._load_decrypted()
        if key in decrypted and decrypted[key] != "":
            return decrypted[key]
        return default

    def require(self, key: str) -> str:
        val = self.get(key)
        if val is None or val == "":
            raise SecretNotFoundError(f"Missing required secret: {key}")
        return val


def build_secret_provider(root: Path | None = None) -> SecretProvider:
    base = root or Path(__file__).resolve().parent.parent
    provider_name = os.getenv("SECRET_PROVIDER", "env").strip().lower()
    secrets_dir = Path(os.getenv("DOCKER_SECRETS_DIR", "/run/secrets"))
    env_provider = EnvSecretProvider(secrets_dir=secrets_dir)

    if provider_name in ("sops", "sops_age", "sops-age"):
        secrets_file = Path(os.getenv("SOPS_SECRETS_FILE", "secrets/quilt.env.sops"))
        if not secrets_file.is_absolute():
            secrets_file = base / secrets_file
        age_key_env = os.getenv("SOPS_AGE_KEY_FILE")
        age_key_file = Path(age_key_env) if age_key_env else None
        return SopsAgeSecretProvider(
            secrets_file=secrets_file,
            age_key_file=age_key_file,
            fallback=env_provider,
        )

    return env_provider
