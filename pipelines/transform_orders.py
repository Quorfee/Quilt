from pathlib import Path
import os
import sys
import duckdb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "config"))

from storage_config import load_storage_config, apply_duckdb_storage

def main():
    cfg = load_storage_config()
    con = duckdb.connect()
    apply_duckdb_storage(con, cfg)

    if cfg.mode == "minio":
        src = f"{cfg.bronze_uri}/orders/*.parquet"
        dst = f"{cfg.silver_uri}/orders/summary.parquet"
    else:
        root = Path(os.getenv("LOCAL_DATA_ROOT", "/srv/quilt"))
        src = str(root / "bronze" / "orders" / "*.parquet")
        dst_path = root / "silver" / "orders" / "summary.parquet"
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        dst = str(dst_path)

    con.execute(f"""
        COPY (
            SELECT currency, COUNT(*) AS order_count, SUM(total) AS revenue
            FROM read_parquet('{src}')
            GROUP BY currency
        ) TO '{dst}' (FORMAT PARQUET);
    """)
    print(f"Wrote silver summary to {dst}")

if __name__ == "__main__":
    main()
