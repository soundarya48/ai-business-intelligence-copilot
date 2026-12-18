
import pandas as pd

from modules.data_cleaning import clean_dataset
from modules.analytics_engine import calculate_business_metrics

# Load your test dataset
df = pd.read_excel("data/Sample_Ai_Data_Dashboard_Ready.xlsx")

# Clean the dataset
cleaned_df, report = clean_dataset(df)

# Remove invalid sales
cleaned_df = cleaned_df.dropna(subset=["Sales"])

# Validate dates
if "Date" in cleaned_df.columns:
    cleaned_df["Date"] = pd.to_datetime(
        cleaned_df["Date"],
        errors="coerce"
    )
    cleaned_df = cleaned_df.dropna(subset=["Date"])

# Calculate business metrics
metrics = calculate_business_metrics(cleaned_df)

print("\n===== BUSINESS ANALYTICS REPORT =====")

for key, value in metrics.items():
    print(f"{key}: {value}")
