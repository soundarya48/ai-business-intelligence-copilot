
import pandas as pd

from google import genai
from modules.ai_insights import API_KEY


# ==========================================
# 1. PREPARE BUSINESS DATA SUMMARY
# ==========================================

def prepare_business_summary(df):

    if df is None or df.empty:
        return None

    data = df.copy()

    if "Sales" not in data.columns:
        raise ValueError("Sales column is required.")

    data["Sales"] = pd.to_numeric(
        data["Sales"], errors="coerce"
    )

    data = data.dropna(subset=["Sales"])

    if data.empty:
        raise ValueError("No valid sales records found.")

    summary = {}

    # Overall performance

    summary["Total Revenue"] = round(
        data["Sales"].sum(), 2
    )

    summary["Total Records"] = len(data)

    summary["Average Sales"] = round(
        data["Sales"].mean(), 2
    )

    summary["Highest Sale"] = round(
        data["Sales"].max(), 2
    )

    summary["Lowest Sale"] = round(
        data["Sales"].min(), 2
    )

    # Region analysis

    if "Region" in data.columns:

        region_sales = (
            data.groupby("Region")["Sales"]
            .sum()
            .sort_values(ascending=False)
        )

        summary["Region Performance"] = (
            region_sales.to_dict()
        )

    # Product analysis

    if "Product" in data.columns:

        product_sales = (
            data.groupby("Product")["Sales"]
            .sum()
            .sort_values(ascending=False)
        )

        summary["Product Performance"] = (
            product_sales.to_dict()
        )

    # Monthly analysis

    if "Date" in data.columns:

        dates = pd.to_datetime(
            data["Date"], errors="coerce"
        )

        valid_dates = data.loc[dates.notna()].copy()

        valid_dates["Month"] = (
            dates[dates.notna()]
            .dt.to_period("M")
            .astype(str)
        )

        monthly_sales = (
            valid_dates.groupby("Month")["Sales"]
            .sum()
            .sort_index()
        )

        summary["Monthly Revenue"] = (
            monthly_sales.to_dict()
        )

    elif "Month" in data.columns:

        monthly_sales = (
            data.groupby("Month")["Sales"]
            .sum()
        )

        summary["Monthly Revenue"] = (
            monthly_sales.to_dict()
        )

    return summary


# ==========================================
# 2. GENERATE BUSINESS RECOMMENDATIONS
# ==========================================

def generate_business_recommendations(df):

    if df is None or df.empty:
        return "Please upload a dataset first."

    if not API_KEY:
        return "Gemini API key is missing."

    try:

        # Prepare business information

        summary = prepare_business_summary(df)

        # Create Gemini client

        client = genai.Client(
            api_key=API_KEY
        )

        # Create recommendation prompt

        prompt = f"""
        You are a professional Business Strategy Consultant.

        Analyze the following business performance data.

        BUSINESS DATA:
        {summary}

        Generate a detailed business recommendation report.

        Follow this structure:

        1. BUSINESS PERFORMANCE SUMMARY
        Explain the overall business performance.

        2. TOP PERFORMING AREAS
        Identify the strongest regions, products
        and monthly performance where available.

        3. BUSINESS PROBLEMS
        Identify possible weaknesses and areas
        requiring improvement.

        4. SALES IMPROVEMENT STRATEGIES
        Suggest practical ways to increase revenue.

        5. MARKETING RECOMMENDATIONS
        Suggest suitable marketing strategies.

        6. BUSINESS GROWTH OPPORTUNITIES
        Identify opportunities for expansion.

        7. ACTION PLAN
        Provide five practical actions the business
        should take.

        IMPORTANT RULES:

        - Use only the supplied numerical information.
        - Do not invent business figures.
        - Do not assume missing information.
        - Explain limitations clearly.
        - Use simple professional English.
        - Give practical and actionable suggestions.
        - Distinguish data-based findings from suggestions.
        """

        # Send request to Gemini

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text or (
            "No recommendations generated."
        )

    except Exception as error:

        return f"Recommendation Error: {str(error)}"
