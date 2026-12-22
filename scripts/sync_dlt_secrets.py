from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "config"))

from secret_provider import build_secret_provider
from storage_config import load_storage_config


def main() -> None:
    provider = build_secret_provider(ROOT)
    cfg = load_storage_config(provider)
    secrets_path = ROOT / ".dlt" / "secrets.toml"
    secrets_path.parent.mkdir(parents=True, exist_ok=True)

    if cfg.mode == "minio":
        scheme = "https" if cfg.use_ssl else "http"
        content = f'''[destination.filesystem]
bucket_url = "{cfg.bronze_uri}"

[destination.filesystem.credentials]
aws_access_key_id = "{cfg.access_key}"
aws_secret_access_key = "{cfg.secret_key}"
endpoint_url = "{scheme}://{cfg.endpoint}"
'''
    else:
        content = f'''[destination.filesystem]
bucket_url = "{cfg.bronze_uri}"
'''

    secrets_path.write_text(content, encoding="utf-8")
    secrets_path.chmod(0o600)
    print(f"Synced {secrets_path} for mode={cfg.mode} via {type(provider).__name__}")


if __name__ == "__main__":
    main()
