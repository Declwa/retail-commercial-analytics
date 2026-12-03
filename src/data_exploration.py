from pathlib import Path

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "online_retail_II.xlsx"

sheets = pd.read_excel(DATA_PATH, sheet_name=None)
df = pd.concat(sheets.values(), ignore_index=True)

print("\nAvailable sheets:")
print(list(sheets))

print("\nDataset dimensions:")
print(df.shape)

print("\nFirst five rows:")
print(df.head())

print("\nData types:")
print(df.dtypes)

print("\nMissing values:")
print(df.isna().sum())

print("\nDuplicate rows:")
print(df.duplicated().sum())

print("\nDescriptive statistics:")
print(df.describe(include="all").T)

print("\nNegative quantities:")
print(df["Quantity"].lt(0).sum())

print("\nZero quantities:")
print(df["Quantity"].eq(0).sum())

print("\nNegative prices:")
print(df["Price"].lt(0).sum())

print("\nZero prices:")
print(df["Price"].eq(0).sum())

print("\nCancelled transactions:")
print(df["Invoice"].astype(str).str.startswith("C").sum())

print("\nQuantity distribution:")
print(df["Quantity"].describe(percentiles=[0.01, 0.95, 0.99]))

print("\nPrice distribution:")
print(df["Price"].describe(percentiles=[0.01, 0.95, 0.99]))

print("\nTop 10 countries:")
print(df["Country"].value_counts().head(10))

print("\nProducts with highest prices:")
print(df.nlargest(10, "Price").to_string(index=False))

print("\nProducts with highest quantities:")
print(df.nlargest(10, "Quantity").to_string(index=False))

# Simulate product-level unit costs
rng = np.random.default_rng(seed=42)

reference_prices = (
    df.loc[df["Price"].gt(0)]
    .groupby("StockCode")["Price"]
    .median()
)

cost_ratios = rng.uniform(0.40, 0.75, size=len(reference_prices))

product_costs = (reference_prices * cost_ratios).round(2)

df["UnitCost"] = df["StockCode"].map(product_costs)

# Calculate commercial metrics
df["Revenue"] = df["Quantity"] * df["Price"]
df["TotalCost"] = df["Quantity"] * df["UnitCost"]
df["GrossProfit"] = df["Revenue"] - df["TotalCost"]

print(df.head(10).to_string(index=False))