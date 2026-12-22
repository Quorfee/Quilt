from dataclasses import dataclass
from pathlib import Path
import os

from secret_provider import SecretProvider, build_secret_provider


@dataclass(frozen=True)
class StorageConfig:
    mode: str
    bronze_uri: str
    silver_uri: str
    duckdb_mode: str
    endpoint: str | None = None
    access_key: str | None = None
    secret_key: str | None = None
    use_ssl: bool = False


def load_storage_config(secrets: SecretProvider | None = None) -> StorageConfig:
    provider = secrets or build_secret_provider()
    mode = os.getenv("STORAGE_MODE", "local").strip().lower()

    if mode == "minio":
        endpoint = os.environ["MINIO_ENDPOINT"]
        use_ssl = os.getenv("MINIO_USE_SSL", "false").lower() == "true"
        bronze_bucket = os.getenv("MINIO_BRONZE_BUCKET", "bronze")
        silver_bucket = os.getenv("MINIO_SILVER_BUCKET", "silver")
        return StorageConfig(
            mode="minio",
            duckdb_mode="s3",
            bronze_uri=f"s3://{bronze_bucket}",
            silver_uri=f"s3://{silver_bucket}",
            endpoint=endpoint,
            access_key=provider.require("MINIO_ACCESS_KEY"),
            secret_key=provider.require("MINIO_SECRET_KEY"),
            use_ssl=use_ssl,
        )

    root = Path(os.getenv("LOCAL_DATA_ROOT", "/srv/quilt"))
    return StorageConfig(
        mode="local",
        duckdb_mode="local",
        bronze_uri=(root / "bronze").as_uri(),
        silver_uri=(root / "silver").as_uri(),
    )


def apply_duckdb_storage(con, cfg: StorageConfig) -> None:
    if cfg.duckdb_mode != "s3":
        return
    con.execute("INSTALL httpfs; LOAD httpfs;")
    ssl_flag = "true" if cfg.use_ssl else "false"
    con.execute(f"""
        CREATE OR REPLACE SECRET quilt_minio (
            TYPE s3,
            PROVIDER config,
            KEY_ID '{cfg.access_key}',
            SECRET '{cfg.secret_key}',
            ENDPOINT '{cfg.endpoint}',
            URL_STYLE 'path',
            USE_SSL {ssl_flag}
        );
    """)
