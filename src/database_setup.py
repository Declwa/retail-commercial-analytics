from pathlib import Path
import sqlite3

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed"
DB_PATH = DATA_PATH / "retail.db"


def main() -> None:
    """Create the relational retail database."""

    df = pd.read_parquet(DATA_PATH / "retail_cleaned.parquet")

    rfm = pd.read_csv(DATA_PATH / "customer_segments.csv")

    # Products table
    products = (
        df.groupby("stockcode", as_index=False)
        .agg(
            description=("description", "first"),
            unit_cost=("unit_cost", "first"),
            is_merchandise=("is_merchandise", "first"),
        )
    )

    # Customers table
    customers = (
        df[["customer_id"]]
        .dropna()
        .drop_duplicates()
        .merge(rfm, on="customer_id", how="left")
    )

    # Countries table
    countries = (
        df[["country"]]
        .drop_duplicates()
        .sort_values("country")
        .reset_index(drop=True)
    )

    countries.insert(0, "country_id", countries.index + 1)

    # Transactions table
    transactions = df.merge(
        countries,
        on="country",
        how="left",
        validate="many_to_one",
    )

    transactions = transactions.drop(
        columns=["description", "country", "unit_cost",
                 "is_merchandise"]
    )

    transactions.insert(
        0, "transaction_id", range(1, len(transactions) + 1)
    )

    # Create SQLite database
    with sqlite3.connect(DB_PATH) as conn:

        tables = {
            "products": products,
            "customers": customers,
            "countries": countries,
            "transactions": transactions,
        }

        for name, table in tables.items():
            table.to_sql(
                name,
                conn,
                if_exists="replace",
                index=False,
            )

            print(f"{name}: {len(table):,} records")

        # Create unique key indexes
        conn.executescript("""
            CREATE UNIQUE INDEX idx_product_id
            ON products(stockcode);

            CREATE UNIQUE INDEX idx_customer_id
            ON customers(customer_id);

            CREATE UNIQUE INDEX idx_country_id
            ON countries(country_id);

            CREATE UNIQUE INDEX idx_transaction_id
            ON transactions(transaction_id);

            CREATE INDEX idx_transaction_product
            ON transactions(stockcode);

            CREATE INDEX idx_transaction_customer
            ON transactions(customer_id);

            CREATE INDEX idx_transaction_country
            ON transactions(country_id);

            CREATE INDEX idx_transaction_date
            ON transactions(invoicedate);
        """)

    print(f"\nDatabase created successfully:\n{DB_PATH}")


if __name__ == "__main__":
    main()