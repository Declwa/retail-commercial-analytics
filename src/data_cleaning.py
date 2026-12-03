from pathlib import Path

import numpy as np
import pandas as pd


# File paths
ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "online_retail_II.xlsx"
PROCESSED_PATH = ROOT / "data" / "processed"


def load_data(path: Path) -> pd.DataFrame:
    """Import and combine all Excel worksheets."""
    sheets = pd.read_excel(path, sheet_name=None)
    return pd.concat(sheets.values(), ignore_index=True)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Standardise and validate transaction data."""
    df = df.copy()

    # Standardise column names
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Standardise data types
    df["invoice"] = df["invoice"].astype("string").str.strip()
    df["stockcode"] = df["stockcode"].astype("string").str.strip()
    df["customer_id"] = df["customer_id"].astype("Int64")

    df["description"] = df["description"].str.strip()
    df["country"] = df["country"].str.strip()

    # Remove exact duplicate records
    df = df.drop_duplicates()

    # Flag cancellations and returns
    df["is_cancelled"] = df["invoice"].str.startswith("C")
    df["is_return"] = df["quantity"].lt(0)

    # Exclude zero quantities and non-positive prices
    df = df.loc[
        df["quantity"].ne(0) & df["price"].gt(0)
    ].copy()

    # Recover missing product descriptions
    descriptions = (
        df.dropna(subset=["description"])
        .groupby("stockcode")["description"]
        .first()
    )

    df["description"] = df["description"].fillna(
        df["stockcode"].map(descriptions)
    )

    df["description"] = df["description"].fillna("Unknown")

    # Flag transactions without customer identifiers
    df["has_customer_id"] = df["customer_id"].notna()

    non_product_codes = {
        "POST", "DOT", "M", "C2", "D", "S",
        "BANK CHARGES", "ADJUST", "ADJUST2",
        "AMAZONFEE", "CRUK", "TEST001",
    }

    codes = df["stockcode"].str.upper()

    df["is_merchandise"] = ~(
            codes.isin(non_product_codes)
            | codes.str.startswith("GIFT_")
    )

    return df.reset_index(drop=True)


def simulate_costs(
    df: pd.DataFrame,
    seed: int = 42,
) -> pd.DataFrame:
    """Generate reproducible, simulated product-level costs."""
    df = df.copy()
    rng = np.random.default_rng(seed)

    # Estimate reference prices from positive sales
    reference_prices = (
        df.loc[
            df["is_merchandise"]
            & ~df["is_cancelled"]
            & ~df["is_return"]
            ]
        .groupby("stockcode")["price"]
        .median()
    )

    cost_ratios = rng.uniform(
        low=0.40,
        high=0.75,
        size=len(reference_prices),
    )

    product_costs = (reference_prices * cost_ratios).round(2)

    df["unit_cost"] = df["stockcode"].map(product_costs)

    return df


def calculate_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate commercial and time-related metrics."""
    df = df.copy()

    # Commercial metrics
    df["revenue"] = (df["quantity"] * df["price"]).round(2)

    df["total_cost"] = (
        df["quantity"] * df["unit_cost"]
    ).round(2)

    df["gross_profit"] = (
        df["revenue"] - df["total_cost"]
    ).round(2)

    df["gross_margin_pct"] = (
        df["gross_profit"]
        .div(df["revenue"].replace(0, np.nan))
        .mul(100)
        .round(2)
    )

    # Date-related features
    df["date"] = df["invoicedate"].dt.normalize()
    df["year"] = df["invoicedate"].dt.year
    df["month"] = df["invoicedate"].dt.month
    df["month_name"] = df["invoicedate"].dt.month_name()
    df["quarter"] = df["invoicedate"].dt.quarter
    df["day_of_week"] = df["invoicedate"].dt.day_name()
    df["hour"] = df["invoicedate"].dt.hour

    return df


def validate_data(df: pd.DataFrame) -> None:
    """Check essential data quality requirements."""
    assert df["invoice"].notna().all()
    assert df["stockcode"].notna().all()
    assert df["price"].gt(0).all()
    assert df["quantity"].ne(0).all()

    print("\nData validation passed.")


def main() -> None:
    """Execute the data preparation pipeline."""
    raw = load_data(RAW_PATH)

    print(f"Original records: {len(raw):,}")

    df = (
        raw.pipe(clean_data)
        .pipe(simulate_costs)
        .pipe(calculate_metrics)
    )

    validate_data(df)

    print(f"Processed records: {len(df):,}")
    print(f"Excluded records: {len(raw) - len(df):,}")

    print("\nMissing values:")
    print(df.isna().sum())

    print("\nProcessed dataset:")
    print(df.head().to_string(index=False))

    print("\nProducts with missing costs:")
    print(
        df.loc[df["unit_cost"].isna(),
        ["stockcode", "description", "quantity", "price"]]
        .to_string(index=False)
    )

    print("\nNon-standard product codes:")
    print(
        df.loc[
            ~df["stockcode"].str.fullmatch(r"\d{5}[A-Za-z]*"),
            ["stockcode", "description"]
        ]
        .value_counts()
        .head(30)
    )

    print("\nZero revenue records:")
    print(df["revenue"].eq(0).sum())

    # Export processed dataset
    PROCESSED_PATH.mkdir(parents=True, exist_ok=True)

    df.to_parquet(
        PROCESSED_PATH / "retail_cleaned.parquet",
        index=False,
    )

    df.to_csv(
        PROCESSED_PATH / "retail_cleaned.csv",
        index=False,
    )

    print("\nProcessed datasets saved successfully.")


if __name__ == "__main__":
    main()