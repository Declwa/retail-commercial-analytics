from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import pandas as pd
import seaborn as sns


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed" / "retail_cleaned.parquet"
OUTPUT_PATH = ROOT / "visualisations"

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", palette="muted")


def save_chart(fig, filename):
    """Export a high-resolution chart."""
    fig.tight_layout()
    fig.savefig(
        OUTPUT_PATH / filename,
        dpi=300,
        bbox_inches="tight",
    )
    plt.close(fig)


def format_currency(value, position):
    """Format currency values in thousands or millions."""
    if abs(value) >= 1_000_000:
        return f"£{value / 1_000_000:.1f}m"

    return f"£{value / 1_000:.0f}k"


def main():
    df = pd.read_parquet(DATA_PATH)

    merchandise = df.loc[df["is_merchandise"]].copy()

    sales = merchandise.loc[
        ~merchandise["is_cancelled"]
        & ~merchandise["is_return"]
    ]

    # 1. Monthly revenue trends
    monthly = (
        merchandise.groupby(
            pd.Grouper(key="invoicedate", freq="MS")
        )["revenue"]
        .sum()
    )

    gross_monthly = (
        sales.groupby(
            pd.Grouper(key="invoicedate", freq="MS")
        )["revenue"]
        .sum()
    )

    fig, ax = plt.subplots(figsize=(14, 6))

    ax.plot(gross_monthly, label="Gross sales", marker="o")
    ax.plot(monthly, label="Net merchandise revenue", marker="o")

    ax.set_title("Monthly Retail Revenue")
    ax.set_ylabel("Revenue (£)")
    ax.yaxis.set_major_formatter(
        ticker.FuncFormatter(format_currency)
    )
    ax.legend()
    ax.tick_params(axis="x", rotation=45)

    save_chart(fig, "01_monthly_revenue.png")

    # 2. Top 10 products by net revenue
    products = (
        merchandise.groupby("stockcode")
        .agg(
            description=("description", "first"),
            revenue=("revenue", "sum"),
        )
        .nlargest(10, "revenue")
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(12, 7))

    sns.barplot(
        data=products,
        x="revenue",
        y="description",
        color="#4472C4",
        ax=ax,
    )

    ax.set_title("Top 10 Products by Net Revenue")
    ax.set_xlabel("Net revenue (£)")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(
        ticker.FuncFormatter(format_currency)
    )

    save_chart(fig, "02_product_performance.png")

    # 3. Geographical performance
    countries = (
        merchandise.groupby("country")["revenue"]
        .sum()
        .nlargest(10)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(11, 6))

    sns.barplot(
        data=countries,
        x="revenue",
        y="country",
        color="#4472C4",
        ax=ax,
    )

    ax.set_title("Top 10 Markets by Net Revenue")
    ax.set_xlabel("Net revenue (£)")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(
        ticker.FuncFormatter(format_currency)
    )

    save_chart(fig, "03_country_performance.png")

    # 4. Monthly simulated gross profit
    profit_data = merchandise.dropna(subset=["unit_cost"])

    monthly_profit = (
        profit_data.groupby(
            pd.Grouper(key="invoicedate", freq="MS")
        )
        .agg(
            revenue=("revenue", "sum"),
            gross_profit=("gross_profit", "sum"),
        )
    )

    fig, ax = plt.subplots(figsize=(14, 6))

    ax.bar(
        monthly_profit.index,
        monthly_profit["gross_profit"],
        width=20,
        color="#2A9D8F",
    )

    ax.set_title("Monthly Simulated Gross Profit")
    ax.set_ylabel("Simulated gross profit (£)")
    ax.yaxis.set_major_formatter(
        ticker.FuncFormatter(format_currency)
    )
    ax.tick_params(axis="x", rotation=45)

    save_chart(fig, "04_monthly_profit.png")

    # 5. Monthly return rates
    monthly_units = (
        sales.groupby(
            pd.Grouper(key="invoicedate", freq="MS")
        )["quantity"]
        .sum()
    )

    returned_units = (
        merchandise.loc[merchandise["is_return"]]
        .groupby(pd.Grouper(key="invoicedate", freq="MS"))
        ["quantity"]
        .sum()
        .abs()
    )

    return_rate = (
        returned_units.reindex(monthly_units.index, fill_value=0)
        .div(monthly_units)
        .mul(100)
    )

    fig, ax = plt.subplots(figsize=(14, 6))

    ax.plot(return_rate, marker="o", color="#E76F51")

    ax.set_title("Monthly Returned Units Relative to Units Sold")
    ax.set_ylabel("Return rate (%)")
    ax.tick_params(axis="x", rotation=45)

    save_chart(fig, "05_return_rates.png")

    # 6. Customer purchasing behaviour
    customer_orders = (
        sales.dropna(subset=["customer_id"])
        .groupby("customer_id")["invoice"]
        .nunique()
    )

    customer_types = pd.Series({
        "One-time customers": customer_orders.eq(1).sum(),
        "Repeat customers": customer_orders.gt(1).sum(),
    })

    fig, ax = plt.subplots(figsize=(8, 6))

    ax.pie(
        customer_types,
        labels=customer_types.index,
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops={"width": 0.45, "edgecolor": "white"},
    )

    ax.set_title("Identified Customer Purchasing Behaviour")

    save_chart(fig, "06_customer_behaviour.png")

    print(f"\nAll six charts saved to:\n{OUTPUT_PATH}")


if __name__ == "__main__":
    main()