"""Creates data/sales_data.csv (a messy retail dataset). Already run once - the CSV is included."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 1000
cities = ["Mumbai", "Delhi", "Pune", "Bengaluru", "Chennai"]
cats = ["Electronics", "Clothing", "Grocery", "Furniture", "Toys"]

df = pd.DataFrame({
    "Order ID": range(1001, 1001 + n),
    "Order Date": pd.date_range("2023-01-01", periods=n, freq="8h").strftime("%d-%m-%Y"),
    " City ": rng.choice(cities, n),
    "Category": rng.choice(cats, n, p=[.25, .25, .2, .15, .15]),
    "Quantity": rng.integers(1, 8, n).astype(float),
    "Unit Price": rng.gamma(4, 500, n).round(2),
})
df["Sales"] = (df["Quantity"] * df["Unit Price"]).round(2)
df["Profit"] = (df["Sales"] * rng.normal(0.15, 0.08, n)).round(2)

# make it messy
df.loc[rng.choice(n, 60, replace=False), "Quantity"] = np.nan
df.loc[rng.choice(n, 40, replace=False), "Unit Price"] = np.nan
df.loc[rng.choice(n, 25, replace=False), " City "] = np.nan
df.loc[rng.choice(n, 8, replace=False), "Sales"] = 500000
df[" City "] = df[" City "].map(lambda x: x.upper() + " " if isinstance(x, str) and rng.random() < .2 else x)
df = pd.concat([df, df.sample(30, random_state=1)])

df.to_csv("data/sales_data.csv", index=False)
print("Saved data/sales_data.csv", df.shape)
