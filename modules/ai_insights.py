
import os
import pandas as pd

from dotenv import load_dotenv
from google import genai


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = "gemini-3.5-flash-lite"


# ==========================================
# 2. PREPARE DATASET SUMMARY
# ==========================================

def prepare_dataset_summary(df):

    if df is None or df.empty:
        return "No valid dataset available."

    data = df.copy()

    summary = []

    summary.append(
        f"Total records: {len(data)}"
    )

    summary.append(
        f"Available columns: {list(data.columns)}"
    )

    # Revenue analysis
    if "Sales" in data.columns:

        sales = pd.to_numeric(
            data["Sales"],
            errors="coerce"
        ).dropna()

        if not sales.empty:

            summary.append(
                f"Total revenue: {sales.sum():,.2f}"
            )

            summary.append(
                f"Average sales: {sales.mean():,.2f}"
            )

            summary.append(
                f"Maximum sales: {sales.max():,.2f}"
            )

            summary.append(
                f"Minimum sales: {sales.min():,.2f}"
            )

    # Region analysis
    if "Region" in data.columns and "Sales" in data.columns:

        region_data = (
            data.groupby("Region")["Sales"]
            .sum()
            .sort_values(ascending=False)
        )

        summary.append(
            "\nREGION-WISE REVENUE:\n"
            + region_data.head(10).to_string()
        )

    # Product analysis
    if "Product" in data.columns and "Sales" in data.columns:

        product_data = (
            data.groupby("Product")["Sales"]
            .sum()
            .sort_values(ascending=False)
        )

        summary.append(
            "\nPRODUCT-WISE REVENUE:\n"
            + product_data.head(10).to_string()
        )

    # Monthly revenue analysis
    if "Date" in data.columns and "Sales" in data.columns:

        dates = pd.to_datetime(
            data["Date"],
            errors="coerce"
        )

        monthly_data = data.copy()

        monthly_data["Month"] = dates.dt.to_period("M").astype("string")

        monthly_data = monthly_data.dropna(
            subset=["Month", "Sales"]
        )

        if not monthly_data.empty:

            monthly = (
                monthly_data.groupby("Month")["Sales"]
                .sum()
            )

            summary.append(
                "\nMONTHLY REVENUE:\n"
                + monthly.to_string()
            )

    # Order analysis
    if "Order_ID" in data.columns:

        summary.append(
            f"\nUnique orders: {data['Order_ID'].nunique()}"
        )

    # Customer analysis
    if "Customer" in data.columns:

        summary.append(
            f"Unique customers: {data['Customer'].nunique()}"
        )

    return "\n".join(summary)


# ==========================================
# 3. GENERATE BUSINESS INSIGHTS
# ==========================================

def generate_business_insights(df):

    if df is None or df.empty:
        return "Please upload a valid dataset first."

    if not API_KEY:
        return "Gemini API key not found. Check your .env file."

    try:

        client = genai.Client(api_key=API_KEY)

        summary = prepare_dataset_summary(df)

        prompt = f"""
You are an experienced Business Intelligence Analyst.

Analyze the following actual business dataset metrics.

DATASET SUMMARY:
{summary}

Prepare a detailed business intelligence report using:

1. Business Performance Overview
2. Important Data Insights
3. Revenue and Sales Analysis
4. Best Performing Region
5. Best Performing Product
6. Business Problems and Risks
7. Growth Opportunities
8. Actionable Business Recommendations

RULES:

- Use simple business English.
- Use only the supplied numerical values.
- Do not invent numbers.
- Clearly mention unavailable information.
- Distinguish revenue from order frequency.
- Do not claim a trend without sufficient time-based data.
- Explain recommendations with supporting evidence.
"""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        return response.text or "No insights were generated."

    except Exception as error:

        return f"Gemini AI Error: {str(error)}"


# ==========================================
# 4. ASK BUSINESS QUESTIONS
# ==========================================

def ask_business_question(df, question):

    if df is None or df.empty:
        return "Please upload a valid dataset first."

    if not question or not question.strip():
        return "Please enter a business question."

    if not API_KEY:
        return "Gemini API key is missing."

    try:

        client = genai.Client(api_key=API_KEY)

        summary = prepare_dataset_summary(df)

        prompt = f"""
You are an expert Business Intelligence Analyst.

Here is the actual dataset information:

{summary}

USER QUESTION:
{question}

INSTRUCTIONS:

1. Answer the user's question directly.
2. Use simple English.
3. Use actual numerical evidence.
4. Never invent data.
5. If information is insufficient, explain why.
6. Give a practical business recommendation.
7. Distinguish between total revenue and number of orders.

Provide a clear and structured answer.
"""

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        return response.text or "No answer generated."

    except Exception as error:

        return f"Gemini AI Error: {str(error)}"
