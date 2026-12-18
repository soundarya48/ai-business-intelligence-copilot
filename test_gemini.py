
import pandas as pd

from modules.ai_insights import generate_business_insights

# Load sample dataset
df = pd.read_excel("data/sample_sales.xlsx")

# Generate AI insights
result = generate_business_insights(df)

print("\n========== GEMINI AI INSIGHTS ==========\n")
print(result)
