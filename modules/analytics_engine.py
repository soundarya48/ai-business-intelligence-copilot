
import pandas as pd


def calculate_business_metrics(df):

    data = df.copy()

    # Convert financial columns into numeric values
    financial_columns = ["Sales", "Revenue", "Cost", "Profit"]

    for col in financial_columns:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col].astype(str)
                .str.replace(",", "", regex=False)
                .str.replace("₹", "", regex=False)
                .str.strip(),
                errors="coerce"
            )

    # Use Sales as the main revenue column
    revenue_column = "Sales" if "Sales" in data.columns else "Revenue"

    if revenue_column not in data.columns:
        raise ValueError("Sales or Revenue column is required.")

    data = data.dropna(subset=[revenue_column])

    total_revenue = data[revenue_column].sum()

    total_cost = (
        data["Cost"].sum()
        if "Cost" in data.columns
        else 0
    )

    # Calculate profit directly from revenue and cost
    total_profit = total_revenue - total_cost

    # Orders
    if "Order_ID" in data.columns:
        total_orders = data["Order_ID"].nunique()
    else:
        total_orders = len(data)

    # Customers
    if "Customer" in data.columns:
        total_customers = data["Customer"].nunique()
    elif "Customer_ID" in data.columns:
        total_customers = data["Customer_ID"].nunique()
    else:
        total_customers = 0

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0 else 0
    )

    profit_margin = (
        (total_profit / total_revenue) * 100
        if total_revenue > 0 else 0
    )

    # Best region
    best_region = "Not Available"

    if "Region" in data.columns:
        region_sales = data.groupby("Region")[revenue_column].sum()
        if not region_sales.empty:
            best_region = region_sales.idxmax()

    # Best product
    best_product = "Not Available"

    if "Product" in data.columns:
        product_sales = data.groupby("Product")[revenue_column].sum()
        if not product_sales.empty:
            best_product = product_sales.idxmax()

    return {
        "total_records": len(data),
        "total_revenue": round(total_revenue, 2),
        "total_cost": round(total_cost, 2),
        "total_profit": round(total_profit, 2),
        "profit_margin": round(profit_margin, 2),
        "total_orders": total_orders,
        "total_customers": total_customers,
        "average_order_value": round(average_order_value, 2),
        "best_region": best_region,
        "best_product": best_product
    }
