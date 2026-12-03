from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd
import pytest


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed"
DB_PATH = DATA_PATH / "retail.db"


@pytest.fixture(scope="module")
def df():
    """Load the cleaned dataset once for all tests."""
    return pd.read_parquet(
        DATA_PATH / "retail_cleaned.parquet"
    )


@pytest.fixture(scope="module")
def rfm():
    """Load customer segmentation data."""
    return pd.read_csv(
        DATA_PATH / "customer_segments.csv"
    )


@pytest.fixture(scope="module")
def conn():
    """Establish a read-only SQLite connection."""
    connection = sqlite3.connect(
        f"{DB_PATH.as_uri()}?mode=ro",
        uri=True,
    )
    yield connection
    connection.close()


# 1. Data integrity tests

def test_dataset_not_empty(df):
    assert not df.empty


def test_required_columns(df):
    required = {
        "invoice", "stockcode", "quantity", "price",
        "invoicedate", "customer_id", "country",
        "revenue", "unit_cost", "gross_profit",
        "is_merchandise", "is_cancelled", "is_return",
    }

    assert required.issubset(df.columns)


def test_essential_fields_not_missing(df):
    columns = [
        "invoice", "stockcode", "quantity",
        "price", "invoicedate", "country",
    ]

    assert df[columns].notna().all().all()


def test_positive_prices(df):
    assert df["price"].gt(0).all()


def test_nonzero_quantities(df):
    assert df["quantity"].ne(0).all()


def test_no_duplicate_records(df):
    original_columns = [
        "invoice", "stockcode", "description",
        "quantity", "invoicedate", "price",
        "customer_id", "country",
    ]

    assert not df.duplicated(
        subset=original_columns
    ).any()


def test_return_flags(df):
    assert df["is_return"].eq(
        df["quantity"].lt(0)
    ).all()


def test_cancellation_flags(df):
    assert df["is_cancelled"].eq(
        df["invoice"].str.startswith("C")
    ).all()


# 2. Commercial calculation tests

def test_revenue_calculation(df):
    expected = (df["quantity"] * df["price"]).round(2)

    np.testing.assert_allclose(
        df["revenue"],
        expected,
        atol=0.01,
        rtol=0,
    )


def test_total_cost_calculation(df):
    valid = df.dropna(subset=["unit_cost"])

    expected = (
        valid["quantity"] * valid["unit_cost"]
    ).round(2)

    np.testing.assert_allclose(
        valid["total_cost"],
        expected,
        atol=0.01,
        rtol=0,
    )


def test_gross_profit_calculation(df):
    valid = df.dropna(subset=["unit_cost"])

    expected = (
        valid["revenue"] - valid["total_cost"]
    ).round(2)

    np.testing.assert_allclose(
        valid["gross_profit"],
        expected,
        atol=0.01,
        rtol=0,
    )


def test_non_merchandise_has_no_cost(df):
    non_merchandise = df.loc[~df["is_merchandise"]]

    assert non_merchandise["unit_cost"].isna().all()


def test_merchandise_sales_have_costs(df):
    sales = df.loc[
        df["is_merchandise"]
        & ~df["is_cancelled"]
        & ~df["is_return"]
    ]

    assert sales["unit_cost"].notna().all()


def test_consistent_product_costs(df):
    costs_per_product = (
        df.groupby("stockcode")["unit_cost"].nunique()
    )

    assert costs_per_product.le(1).all()


# 3. Customer segmentation tests

def test_unique_customer_ids(rfm):
    assert rfm["customer_id"].is_unique


def test_rfm_scores(rfm):
    columns = ["r_score", "f_score", "m_score"]

    assert rfm[columns].isin(range(1, 6)).all().all()


def test_valid_recency_and_frequency(rfm):
    assert rfm["recency"].gt(0).all()
    assert rfm["frequency"].ge(1).all()


def test_all_customers_segmented(rfm):
    assert rfm["segment"].notna().all()


def test_customer_count_reconciliation(df, rfm):
    sales = df.loc[
        df["is_merchandise"]
        & ~df["is_cancelled"]
        & ~df["is_return"]
    ]

    assert len(rfm) == sales["customer_id"].nunique()


# 4. Database integrity tests

def test_sql_transaction_count(df, conn):
    count = conn.execute("""
        SELECT COUNT(*) FROM transactions
    """).fetchone()[0]

    assert count == len(df)


@pytest.mark.parametrize(
    "table, column",
    [
        ("transactions", "transaction_id"),
        ("products", "stockcode"),
        ("customers", "customer_id"),
        ("countries", "country_id"),
    ],
)
def test_sql_unique_keys(conn, table, column):
    total, unique = conn.execute(f"""
        SELECT COUNT(*), COUNT(DISTINCT {column})
        FROM {table}
    """).fetchone()

    assert total == unique


@pytest.mark.parametrize(
    "table, column",
    [
        ("products", "stockcode"),
        ("customers", "customer_id"),
        ("countries", "country_id"),
    ],
)
def test_sql_referential_integrity(conn, table, column):
    count = conn.execute(f"""
        SELECT COUNT(*)
        FROM transactions AS t
        LEFT JOIN {table} AS d
            ON t.{column} = d.{column}
        WHERE t.{column} IS NOT NULL
            AND d.{column} IS NULL
    """).fetchone()[0]

    assert count == 0


# 5. Python-SQL reconciliation tests

def test_net_revenue_reconciliation(df, conn):
    python_revenue = df.loc[
        df["is_merchandise"], "revenue"
    ].sum()

    sql_revenue = conn.execute("""
        SELECT SUM(t.revenue)
        FROM transactions AS t
        JOIN products AS p
            ON t.stockcode = p.stockcode
        WHERE p.is_merchandise = 1
    """).fetchone()[0]

    assert sql_revenue == pytest.approx(
        python_revenue, abs=0.01, rel=0
    )


def test_gross_profit_reconciliation(df, conn):
    python_profit = df.loc[
        df["is_merchandise"], "gross_profit"
    ].sum()

    sql_profit = conn.execute("""
        SELECT SUM(t.gross_profit)
        FROM transactions AS t
        JOIN products AS p
            ON t.stockcode = p.stockcode
        WHERE p.is_merchandise = 1
    """).fetchone()[0]

    assert sql_profit == pytest.approx(
        python_profit, abs=0.01, rel=0
    )


def test_monthly_revenue_reconciliation(df, conn):
    python_monthly = (
        df.loc[df["is_merchandise"]]
        .groupby(pd.Grouper(key="invoicedate", freq="MS"))
        ["revenue"]
        .sum()
    )

    python_monthly.index = python_monthly.index.strftime("%Y-%m")

    sql_monthly = pd.read_sql_query("""
        SELECT
            STRFTIME('%Y-%m', t.invoicedate) AS year_month,
            SUM(t.revenue) AS revenue
        FROM transactions AS t
        JOIN products AS p
            ON t.stockcode = p.stockcode
        WHERE p.is_merchandise = 1
        GROUP BY STRFTIME('%Y-%m', t.invoicedate)
        ORDER BY year_month
    """, conn).set_index("year_month")["revenue"]

    assert list(python_monthly.index) == list(sql_monthly.index)

    np.testing.assert_allclose(
        python_monthly,
        sql_monthly,
        atol=0.01,
        rtol=0,
    )