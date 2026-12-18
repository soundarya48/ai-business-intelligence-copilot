
import pandas as pd


# ==========================================
# 1. ANALYZE DATA QUALITY
# ==========================================

def analyze_data_quality(df):

    if df is None:
        raise ValueError("Dataset is not available.")

    data = df.copy()

    total_rows = len(data)
    total_columns = len(data.columns)

    missing_cells = int(data.isnull().sum().sum())

    missing_by_column = {
        str(column): int(count)
        for column, count in data.isnull().sum().items()
    }

    duplicate_rows = int(data.duplicated().sum())

    total_cells = total_rows * total_columns

    completeness = (
        ((total_cells - missing_cells) / total_cells) * 100
        if total_cells else 100.0
    )

    invalid_sales = 0
    negative_sales = 0

    if "Sales" in data.columns:

        sales = pd.to_numeric(
            data["Sales"].astype("string")
            .str.replace(",", "", regex=False)
            .str.replace("₹", "", regex=False)
            .str.strip(),
            errors="coerce"
        )

        invalid_sales = int(
            (sales.isna() & data["Sales"].notna()).sum()
        )

        negative_sales = int((sales < 0).sum())

    invalid_dates = 0

    if "Date" in data.columns:

        dates = pd.to_datetime(
            data["Date"],
            errors="coerce"
        )

        invalid_dates = int(
            (dates.isna() & data["Date"].notna()).sum()
        )

    return {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "missing_cells": missing_cells,
        "missing_by_column": missing_by_column,
        "duplicate_rows": duplicate_rows,
        "completeness": round(completeness, 2),
        "invalid_sales": invalid_sales,
        "negative_sales": negative_sales,
        "invalid_dates": invalid_dates
    }


# ==========================================
# 2. CLEAN DATASET
# ==========================================

def clean_dataset(df):

    if df is None:
        raise ValueError("Dataset is not available.")

    cleaned_df = df.copy()

    original_rows = len(cleaned_df)

    original_missing = int(
        cleaned_df.isnull().sum().sum()
    )

    # Standardize column names
    cleaned_df.columns = (
        cleaned_df.columns
        .astype(str)
        .str.strip()
    )

    # Replace empty strings with missing values
    cleaned_df = cleaned_df.replace(
        r"^\s*$",
        pd.NA,
        regex=True
    )

    # Remove duplicate records
    duplicates_removed = int(
        cleaned_df.duplicated().sum()
    )

    cleaned_df = cleaned_df.drop_duplicates()

    # Convert Sales into numeric values
    invalid_sales = 0

    if "Sales" in cleaned_df.columns:

        original_sales = cleaned_df["Sales"].copy()

        cleaned_sales = pd.to_numeric(
            original_sales.astype("string")
            .str.replace(",", "", regex=False)
            .str.replace("₹", "", regex=False)
            .str.strip(),
            errors="coerce"
        )

        invalid_sales = int(
            (
                cleaned_sales.isna()
                & original_sales.notna()
            ).sum()
        )

        cleaned_df["Sales"] = cleaned_sales

    # Preserve negative sales for refund analysis
    negative_sales = 0

    if "Sales" in cleaned_df.columns:
        negative_sales = int(
            (cleaned_df["Sales"] < 0).sum()
        )

    final_rows = len(cleaned_df)

    remaining_missing = int(
        cleaned_df.isnull().sum().sum()
    )

    cleaning_report = {

        "original_rows": original_rows,

        "final_rows": final_rows,

        "duplicates_removed": duplicates_removed,

        "rows_removed": original_rows - final_rows,

        "original_missing_values": original_missing,

        "remaining_missing_values": remaining_missing,

        "invalid_sales": invalid_sales,

        "negative_sales": negative_sales

    }

    return cleaned_df, cleaning_report
