from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "processed" / "retail_cleaned.parquet"

df = pd.read_parquet(DATA_PATH)

# Separate merchandise, sales and returns
merchandise = df.loc[df["is_merchandise"]].copy()

sales = merchandise.loc[
    ~merchandise["is_cancelled"] & ~merchandise["is_return"]
]

returns = merchandise.loc[merchandise["is_return"]]

profit_data = merchandise.loc[merchandise["unit_cost"].notna()]

# Commercial KPIs
kpis = pd.Series({
    "Gross sales (£)": sales["revenue"].sum(),
    "Net merchandise revenue (£)": merchandise["revenue"].sum(),
    "Simulated gross profit (£)": profit_data["gross_profit"].sum(),
    "Simulated gross margin (%)": (
        profit_data["gross_profit"].sum()
        / profit_data["revenue"].sum() * 100
    ),
    "Total orders": sales["invoice"].nunique(),
    "Unique identified customers": sales["customer_id"].nunique(),
    "Unique products": sales["stockcode"].nunique(),
    "Average order value (£)": (
        sales["revenue"].sum() / sales["invoice"].nunique()
    ),
    "Units sold": sales["quantity"].sum(),
    "Returned units": returns["quantity"].abs().sum(),
    "Return rate (%)": (
        returns["quantity"].abs().sum()
        / sales["quantity"].sum() * 100
    ),
})

print("\nCOMMERCIAL KPIs")
print(kpis.round(2).to_string())

# Monthly sales trends
monthly_sales = (
    sales.groupby(pd.Grouper(key="invoicedate", freq="MS"))
    .agg(
        revenue=("revenue", "sum"),
        orders=("invoice", "nunique"),
        units_sold=("quantity", "sum"),
    )
)

monthly_sales["growth_pct"] = (
    monthly_sales["revenue"].pct_change().mul(100)
)

print("\nMONTHLY PERFORMANCE")
print(monthly_sales.round(2).to_string())

# Product performance
product_performance = (
    sales.groupby("stockcode")
    .agg(
        description=("description", "first"),
        revenue=("revenue", "sum"),
        units_sold=("quantity", "sum"),
        orders=("invoice", "nunique"),
    )
    .sort_values("revenue", ascending=False)
)

print("\nTOP 10 PRODUCTS")
print(product_performance.head(10).round(2).to_string())

# Geographical performance
country_performance = (
    sales.groupby("country")
    .agg(
        revenue=("revenue", "sum"),
        orders=("invoice", "nunique"),
        customers=("customer_id", "nunique"),
    )
    .sort_values("revenue", ascending=False)
)

print("\nTOP 10 COUNTRIES")
print(country_performance.head(10).round(2).to_string())

# Customer performance
customer_performance = (
    sales.dropna(subset=["customer_id"])
    .groupby("customer_id")
    .agg(
        total_spend=("revenue", "sum"),
        orders=("invoice", "nunique"),
        units_purchased=("quantity", "sum"),
    )
    .sort_values("total_spend", ascending=False)
)

repeat_purchase_rate = (
    customer_performance["orders"].gt(1).mean() * 100
)

print("\nTOP 10 CUSTOMERS")
print(customer_performance.head(10).round(2).to_string())

print(f"\nRepeat purchase rate: {repeat_purchase_rate:.2f}%")