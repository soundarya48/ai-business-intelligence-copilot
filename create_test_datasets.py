
import pandas as pd
import os

os.makedirs("test_datasets", exist_ok=True)

data = {
    "Order_ID": [101, 102, 103, 104, 105],
    "Customer_ID": ["C1", "C2", "C3", "C4", "C5"],
    "Date": [
        "2026-01-01",
        "2026-01-05",
        "2026-02-10",
        "2026-02-15",
        "2026-03-01"
    ],
    "Region": ["North", "South", "East", "West", "North"],
    "Product": ["Laptop", "Mouse", "Keyboard", "Laptop", "Mouse"],
    "Sales": [50000, 1500, 3000, 45000, 2000],
    "Cost": [40000, 800, 1800, 35000, 1000]
}

df = pd.DataFrame(data)

# 1. Clean dataset
df.to_csv("test_datasets/clean_sales.csv", index=False)

# 2. Missing values
missing_df = df.copy()
missing_df.loc[1, "Sales"] = None
missing_df.loc[3, "Region"] = None
missing_df.to_csv("test_datasets/missing_values.csv", index=False)

# 3. Duplicate records
duplicate_df = pd.concat(
    [df, df.iloc[[0, 1]]],
    ignore_index=True
)
duplicate_df.to_csv("test_datasets/duplicate_sales.csv", index=False)

# 4. Invalid financial values
# 4. Invalid financial values
invalid_df = df.copy()

# Convert financial columns to object before inserting text
invalid_df["Sales"] = invalid_df["Sales"].astype(object)
invalid_df["Cost"] = invalid_df["Cost"].astype(object)

invalid_df.loc[0, "Sales"] = "not available"
invalid_df.loc[1, "Cost"] = "invalid"
invalid_df.loc[2, "Sales"] = "₹12,500"

invalid_df.to_csv(
    "test_datasets/invalid_sales.csv",
    index=False
)

print("All test datasets created successfully!")
