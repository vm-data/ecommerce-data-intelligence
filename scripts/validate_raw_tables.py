from sqlalchemy import inspect, text

from storage.database import get_engine


EXPECTED_TABLES = [
    "customers",
    "geolocation",
    "order_items",
    "order_payments",
    "order_reviews",
    "orders",
    "products",
    "sellers",
    "product_category_name_translation",
]


def main():
    engine = get_engine()

    try:
        inspector = inspect(engine)
        existing_tables = set(inspector.get_table_names(schema="raw"))

        missing_tables = set(EXPECTED_TABLES) - existing_tables

        if missing_tables:
            raise RuntimeError(
                f"Missing raw tables: {sorted(missing_tables)}"
            )

        total_rows = 0

        with engine.connect() as connection:
            for table in EXPECTED_TABLES:
                result = connection.execute(
                    text(f'SELECT COUNT(*) FROM raw."{table}"')
                )
                row_count = result.scalar_one()

                print(f"raw.{table}: {row_count:,} rows")

                if row_count == 0:
                    raise RuntimeError(
                        f"Raw table raw.{table} is empty"
                    )

                total_rows += row_count

        print(f"\nValidated {len(EXPECTED_TABLES)} raw tables.")
        print(f"Total raw rows: {total_rows:,}")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
