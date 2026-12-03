from pathlib import Path
import sqlite3

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "retail.db"
SQL_PATH = ROOT / "sql" / "commercial_analysis.sql"
OUTPUT_PATH = ROOT / "reports" / "sql_results"


def main() -> None:
    """Execute SQL queries and export analytical results."""

    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    sql = SQL_PATH.read_text(encoding="utf-8")

    queries = [
        query.strip()
        for query in sql.split(";")
        if query.strip()
    ]

    names = [
        "country_performance",
        "monthly_growth",
        "product_profitability",
        "segment_performance",
        "customer_concentration",
    ]

    if len(queries) != len(names):
        raise ValueError("Unexpected number of SQL queries.")

    with sqlite3.connect(DB_PATH) as conn:

        for name, query in zip(names, queries):

            result = pd.read_sql_query(query, conn)

            print(f"\n{name.upper()}")
            print(result.to_string(index=False))

            result.to_csv(
                OUTPUT_PATH / f"{name}.csv",
                index=False,
            )

    print(pd.read_sql_query("""
                            SELECT invoicedate,
                                   TYPEOF(invoicedate) AS data_type,
                                   STRFTIME('%Y-%m', invoicedate) AS month
                            FROM transactions
                            ORDER BY invoicedate DESC
                                LIMIT 10
                            """, conn).to_string(index=False))

    print("\nSQL analysis completed successfully.")


if __name__ == "__main__":
    main()