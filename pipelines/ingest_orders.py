import dlt

@dlt.resource(write_disposition="merge", primary_key="order_id")
def orders():
    yield [
        {"order_id": 1, "total": 42.50, "currency": "GBP"},
        {"order_id": 2, "total": 19.00, "currency": "GBP"},
    ]

def main():
    pipeline = dlt.pipeline(
        pipeline_name="quilt_orders_ingest",
        destination="filesystem",
        dataset_name="orders",
    )
    info = pipeline.run(orders, loader_file_format="parquet")
    print(info)

if __name__ == "__main__":
    main()
