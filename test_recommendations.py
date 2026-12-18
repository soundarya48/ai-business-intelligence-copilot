
import pandas as pd

from modules.business_recommendations import (
    prepare_business_summary,
    generate_business_recommendations
)

# Load sample dataset

df = pd.read_excel("data/sample_sales.xlsx")

# Display business summary

print("\n===== BUSINESS SUMMARY =====")

summary = prepare_business_summary(df)

print(summary)

# Generate AI recommendations

print("\n===== AI BUSINESS RECOMMENDATIONS =====")

result = generate_business_recommendations(df)

print(result)
