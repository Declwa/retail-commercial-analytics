from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed" / "retail_cleaned.parquet"
OUTPUT_PATH = ROOT / "data" / "processed"
VIS_PATH = ROOT / "visualisations"

sns.set_theme(style="whitegrid")


def calculate_rfm(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate customer-level RFM metrics."""

    transactions = df.loc[
        df["is_merchandise"]
        & df["customer_id"].notna()
    ].copy()

    sales = transactions.loc[
        ~transactions["is_cancelled"]
        & ~transactions["is_return"]
    ]

    reference_date = df["date"].max() + pd.Timedelta(days=1)

    rfm = (
        sales.groupby("customer_id")
        .agg(
            recency=("date", lambda x: (reference_date - x.max()).days),
            frequency=("invoice", "nunique"),
        )
    )

    # Monetary value accounts for negative revenue from returns
    rfm["monetary"] = (
        transactions.groupby("customer_id")["revenue"].sum()
    )

    return rfm.reset_index()


def score_customers(rfm: pd.DataFrame) -> pd.DataFrame:
    """Assign percentile-based RFM scores from 1 to 5."""

    rfm = rfm.copy()

    rfm["r_score"] = np.ceil(
        rfm["recency"].rank(pct=True, ascending=False) * 5
    ).astype(int)

    rfm["f_score"] = np.ceil(
        rfm["frequency"].rank(pct=True) * 5
    ).astype(int)

    rfm["m_score"] = np.ceil(
        rfm["monetary"].rank(pct=True) * 5
    ).astype(int)

    rfm["rfm_score"] = (
        rfm["r_score"].astype(str)
        + rfm["f_score"].astype(str)
        + rfm["m_score"].astype(str)
    )

    rfm["total_score"] = (
        rfm["r_score"] + rfm["f_score"] + rfm["m_score"]
    )

    return rfm


def segment_customers(rfm: pd.DataFrame) -> pd.DataFrame:
    """Classify customers using rule-based RFM segmentation."""

    rfm = rfm.copy()

    r = rfm["r_score"]
    f = rfm["f_score"]
    m = rfm["m_score"]

    conditions = [
        rfm["monetary"].le(0),
        (r >= 4) & (f >= 4) & (m >= 4),
        (r >= 3) & (f >= 4),
        (r >= 4) & rfm["frequency"].eq(1),
        (r >= 4) & (f < 4),
        (r <= 2) & ((f >= 4) | (m >= 4)),
        (r == 1) & (f <= 2),
        (r <= 2),
    ]

    segments = [
        "Non-positive net spend",
        "Champions",
        "Loyal Customers",
        "Recent One-time Customers",
        "Potential Loyalists",
        "At Risk",
        "Lost Customers",
        "Hibernating",
    ]

    rfm["segment"] = np.select(
        conditions,
        segments,
        default="Regular Customers",
    )

    return rfm


def summarise_segments(rfm: pd.DataFrame) -> pd.DataFrame:
    """Summarise customer segments and commercial contribution."""

    summary = (
        rfm.groupby("segment")
        .agg(
            customers=("customer_id", "nunique"),
            average_recency=("recency", "mean"),
            average_frequency=("frequency", "mean"),
            average_spend=("monetary", "mean"),
            total_revenue=("monetary", "sum"),
        )
        .sort_values("total_revenue", ascending=False)
    )

    summary["customer_share_pct"] = (
        summary["customers"] / summary["customers"].sum() * 100
    )

    summary["revenue_share_pct"] = (
        summary["total_revenue"]
        / summary["total_revenue"].sum() * 100
    )

    return summary.round(2)


def visualise_segments(summary: pd.DataFrame) -> None:
    """Generate customer segmentation charts."""

    VIS_PATH.mkdir(parents=True, exist_ok=True)

    # Customer distribution
    fig, ax = plt.subplots(figsize=(12, 7))

    sns.barplot(
        data=summary.reset_index(),
        x="customers",
        y="segment",
        color="#4472C4",
        ax=ax,
    )

    ax.set_title("Customer Distribution by RFM Segment")
    ax.set_xlabel("Number of Customers")
    ax.set_ylabel("")

    fig.tight_layout()
    fig.savefig(
        VIS_PATH / "07_customer_segments.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)

    # Revenue contribution
    fig, ax = plt.subplots(figsize=(12, 7))

    sns.barplot(
        data=summary.reset_index(),
        x="revenue_share_pct",
        y="segment",
        color="#2A9D8F",
        ax=ax,
    )

    ax.set_title("Net Revenue Contribution by RFM Segment")
    ax.set_xlabel("Revenue Share (%)")
    ax.set_ylabel("")

    fig.tight_layout()
    fig.savefig(
        VIS_PATH / "08_segment_revenue.png",
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)


def main() -> None:
    """Execute the customer segmentation pipeline."""

    df = pd.read_parquet(DATA_PATH)

    rfm = (
        df.pipe(calculate_rfm)
        .pipe(score_customers)
        .pipe(segment_customers)
    )

    summary = summarise_segments(rfm)

    print("\nRFM CUSTOMER DATA")
    print(rfm.head(10).to_string(index=False))

    print("\nCUSTOMER SEGMENT SUMMARY")
    print(summary.to_string())

    print(f"\nTotal customers segmented: {len(rfm):,}")

    # Export results
    rfm.to_csv(
        OUTPUT_PATH / "customer_segments.csv",
        index=False,
    )

    summary.to_csv(
        OUTPUT_PATH / "segment_summary.csv"
    )

    visualise_segments(summary)

    print("\nCustomer segmentation completed successfully.")


if __name__ == "__main__":
    main()