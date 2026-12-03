"""
Mini Project: Data Cleaning & Analysis of Retail Sales
Libraries : pandas, numpy, matplotlib
Run       : python main.py
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

plt.style.use("seaborn-v0_8-whitegrid")
os.makedirs("output", exist_ok=True)

# How to handle rows with a missing city:
#   "label" -> fill with "Unknown" (keeps all rows)
#   "drop"  -> remove those rows
#   "mode"  -> fill with the most common city
UNKNOWN_CITY = "label"

# ------------------------------------------------------------------
# 1. LOAD & INSPECT
# ------------------------------------------------------------------
df = pd.read_csv("data/sales_data.csv")
print("=" * 60)
print("1. RAW DATA")
print("=" * 60)
print("Shape:", df.shape)
print(df.head())
print("\nMissing values:\n", df.isnull().sum())
print("\nDuplicate rows:", df.duplicated().sum())

# ------------------------------------------------------------------
# 2. CLEAN
# ------------------------------------------------------------------
print("\n" + "=" * 60)
print("2. CLEANING")
print("=" * 60)

# a) tidy column names
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# b) remove duplicates
before = len(df)
df = df.drop_duplicates()
print(f"Removed {before - len(df)} duplicate rows")

# c) clean text column
df["city"] = df["city"].str.strip().str.title()
n_missing_city = df["city"].isna().sum()
if UNKNOWN_CITY == "drop":
    df = df.dropna(subset=["city"])
elif UNKNOWN_CITY == "mode":
    df["city"] = df["city"].fillna(df["city"].mode()[0])
else:
    df["city"] = df["city"].fillna("Unknown")
print(f"Missing city in {n_missing_city} rows -> handled with option '{UNKNOWN_CITY}'")

# d) fix data types
df["order_date"] = pd.to_datetime(df["order_date"], format="%d-%m-%Y")

# e) handle missing numeric values (median)
df["quantity"] = df["quantity"].fillna(df["quantity"].median())
df["unit_price"] = df["unit_price"].fillna(df["unit_price"].median())

# f) recompute sales so wrong values are fixed
df["sales"] = (df["quantity"] * df["unit_price"]).round(2)

# g) remove outliers using IQR
q1, q3 = df["sales"].quantile([0.25, 0.75])
iqr = q3 - q1
upper = q3 + 1.5 * iqr
n_out = (df["sales"] > upper).sum()
df = df[df["sales"] <= upper]
print(f"Removed {n_out} outlier rows (sales > {upper:,.0f})")

# h) new columns
df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
df["profit_margin_%"] = (df["profit"] / df["sales"] * 100).round(2)

print("Clean shape:", df.shape)
print("Missing values left:", df.isnull().sum().sum())
df.to_csv("output/cleaned_sales.csv", index=False)

# ------------------------------------------------------------------
# 3. ANALYSIS
# ------------------------------------------------------------------
print("\n" + "=" * 60)
print("3. ANALYSIS")
print("=" * 60)

print(df[["quantity", "unit_price", "sales", "profit"]].describe().round(2))

by_cat = df.groupby("category")["sales"].sum().sort_values(ascending=False)
by_city = df.groupby("city")["profit"].sum().sort_values(ascending=False)
monthly = df.groupby("month")["sales"].sum()
by_city_known = by_city.drop("Unknown", errors="ignore")   # used for chart and findings

print("\nTotal sales by category:\n", by_cat.round(0))
print("\nTotal profit by city:\n", by_city.round(0))
print(f"\nBest month : {monthly.idxmax():%B %Y}  ({monthly.max():,.0f})")
print(f"Worst month: {monthly.idxmin():%B %Y}  ({monthly.min():,.0f})")

# ------------------------------------------------------------------
# 4. VISUALIZATION (matplotlib)
# ------------------------------------------------------------------
# Chart 1: dashboard
fig, axes = plt.subplots(2, 2, figsize=(13, 9))

axes[0, 0].bar(by_cat.index, by_cat.values / 1e6, color="steelblue")
axes[0, 0].set_title("Total Sales by Category")
axes[0, 0].set_ylabel("Sales (INR million)")
axes[0, 0].tick_params(axis="x", rotation=30)

axes[0, 1].plot(monthly.index, monthly.values / 1e6, marker="o", color="darkorange")
axes[0, 1].set_title("Monthly Sales Trend")
axes[0, 1].set_ylabel("Sales (INR million)")
axes[0, 1].tick_params(axis="x", rotation=30)

axes[1, 0].hist(df["sales"], bins=30, color="teal", edgecolor="black")
axes[1, 0].axvline(df["sales"].mean(), color="red", linestyle="--", label="Mean")
axes[1, 0].set_title("Order Value Distribution")
axes[1, 0].set_xlabel("Sales (INR)")
axes[1, 0].set_ylabel("Orders")
axes[1, 0].legend()

axes[1, 1].pie(by_city_known.values, labels=by_city_known.index, autopct="%1.1f%%", startangle=90)
axes[1, 1].set_title("Profit Share by City (excl. Unknown)")

fig.suptitle("Retail Sales Analysis Dashboard", fontsize=16, fontweight="bold")
plt.tight_layout()
plt.savefig("output/dashboard.png", dpi=200)
plt.show()

# Chart 2: correlation heatmap
corr = df[["quantity", "unit_price", "sales", "profit"]].corr()
fig, ax = plt.subplots(figsize=(6, 5))
im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
ax.set_xticks(range(len(corr.columns)))
ax.set_yticks(range(len(corr.columns)))
ax.set_xticklabels(corr.columns, rotation=45, ha="right")
ax.set_yticklabels(corr.columns)
for i in range(len(corr)):
    for j in range(len(corr)):
        ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center")
plt.colorbar(im)
ax.set_title("Correlation Heatmap")
plt.tight_layout()
plt.savefig("output/correlation_heatmap.png", dpi=200)
plt.show()

# ------------------------------------------------------------------
# 5. CONCLUSION
# ------------------------------------------------------------------
print("\n" + "=" * 60)
print("5. KEY FINDINGS")
print("=" * 60)
print(f"- {by_cat.index[0]} is the top category ({by_cat.iloc[0]:,.0f} in sales).")
print(f"- {by_cat.index[-1]} is the weakest category.")
print(f"- {by_city_known.index[0]} gives the highest profit.")
print(f"- Best month was {monthly.idxmax():%B %Y}.")
print(f"- Average order value: {df['sales'].mean():,.0f}")
print("\nCharts and cleaned data saved in the 'output' folder.")
