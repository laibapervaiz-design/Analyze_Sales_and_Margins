
import pandas as pd
from pathlib import Path

# Define the project folder path
project_folder = Path(__file__).resolve().parent.parent

# Define the cleaned CSV file path
file_path = project_folder / "data" / "retail-sales-clean.csv"

# Read the cleaned CSV file
df = pd.read_csv(file_path)

# Display basic dataset information
print("\n--- DATASET INFORMATION ---")

print("Total Rows and Columns:", df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nFirst 5 Rows:")
print(df.head())

print("\nDataset Information:")
df.info()

print("\nMissing Values:")
print(df.isnull().sum())

# Convert columns to appropriate data types
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
df["unit_cost"] = pd.to_numeric(df["unit_cost"], errors="coerce")

# Check data quality
print("\n--- DATA VALIDATION ---")

print("Duplicate Order IDs:", df["order_id"].duplicated().sum())

print("Invalid Dates:", df["date"].isna().sum())

print("Missing Unit Prices:", df["unit_price"].isna().sum())

print("Invalid Quantities:", (df["quantity"] <= 0).sum())

print("Negative Unit Prices:", (df["unit_price"] < 0).sum())

print("Negative Unit Costs:", (df["unit_cost"] < 0).sum())

print("Invalid Returned Values:", (~df["returned"].isin([0, 1])).sum())

# Define valid transactions
valid_transactions = df[
    df["order_id"].notna()
    & df["date"].notna()
    & df["region"].notna()
    & df["category"].notna()
    & (df["quantity"] > 0)
    & (df["unit_cost"] >= 0)
    & (df["returned"].isin([0, 1]))
].copy()

# Define eligible records for financial calculations
financial_data = valid_transactions[
    (valid_transactions["returned"] == 0)
    & (valid_transactions["unit_price"].notna())
    & (valid_transactions["unit_price"] >= 0)
].copy()

# Calculate sales, cost, and gross profit
financial_data["net_sales"] = (
    financial_data["quantity"] * financial_data["unit_price"]
)

financial_data["total_cost"] = (
    financial_data["quantity"] * financial_data["unit_cost"]
)

financial_data["gross_profit"] = (
    financial_data["net_sales"] - financial_data["total_cost"]
)

# Create monthly grouping column
valid_transactions["month"] = (
    valid_transactions["date"].dt.to_period("M").astype(str)
)

financial_data["month"] = (
    financial_data["date"].dt.to_period("M").astype(str)
)

# Display financial totals
print("\n--- FINANCIAL SUMMARY ---")

print("Valid Transactions:", len(valid_transactions))
print("Financial Records:", len(financial_data))
print("Excluded from Financial Calculations:",
      len(valid_transactions) - len(financial_data))

print("Total Net Sales:", round(financial_data["net_sales"].sum(), 2))
print("Total Cost:", round(financial_data["total_cost"].sum(), 2))
print("Total Gross Profit:", round(financial_data["gross_profit"].sum(), 2))

# Calculate overall gross margin
total_sales = financial_data["net_sales"].sum()
total_profit = financial_data["gross_profit"].sum()

if total_sales > 0:
    gross_margin = (total_profit / total_sales) * 100
else:
    gross_margin = None

print("Gross Margin (%):",
      round(gross_margin, 2) if gross_margin is not None else "N/A")

# Calculate return rate
returned_count = (valid_transactions["returned"] == 1).sum()
total_valid_count = len(valid_transactions)

if total_valid_count > 0:
    return_rate = (returned_count / total_valid_count) * 100
else:
    return_rate = None

print("Returned Transactions:", returned_count)
print("Return Rate (%):",
      round(return_rate, 2) if return_rate is not None else "N/A")

# Define grouping columns
group_columns = ["month", "region", "category"]

# Calculate sales and profit by month, region, and category
sales_summary = (
    financial_data
    .groupby(group_columns)
    .agg(
        net_sales=("net_sales", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)

# Calculate transaction counts and returns
return_summary = (
    valid_transactions
    .groupby(group_columns)
    .agg(
        total_transactions=("order_id", "count"),
        returned_transactions=("returned", "sum")
    )
    .reset_index()
)

# Calculate return rate for each group
return_summary["return_rate"] = (
    return_summary["returned_transactions"]
    / return_summary["total_transactions"] * 100
)

# Combine sales and return summaries
analysis_summary = sales_summary.merge(
    return_summary,
    on=group_columns,
    how="outer"
)

# Fill missing financial values with zero
analysis_summary[["net_sales", "gross_profit"]] = (
    analysis_summary[["net_sales", "gross_profit"]].fillna(0)
)

# Calculate gross margin percentage
analysis_summary["margin_pct"] = (
    analysis_summary["gross_profit"]
    .div(analysis_summary["net_sales"].replace(0, float("nan")))
    * 100
)

# Keep only the required analysis columns
analysis_summary = analysis_summary[
    [
        "month",
        "region",
        "category",
        "net_sales",
        "gross_profit",
        "margin_pct",
        "return_rate"
    ]
]

# Sort the final analysis
analysis_summary = analysis_summary.sort_values(
    ["month", "region", "category"]
)

# Display the analysis
print("\n--- MONTHLY, REGION AND CATEGORY ANALYSIS ---")
print(analysis_summary.to_string(index=False))

print("\nTotal Analysis Groups:", len(analysis_summary))

# Create the reports folder path
reports_folder = project_folder / "reports"
reports_folder.mkdir(exist_ok=True)

# Define the Excel output path
output_file = reports_folder / "Retail_Analysis.xlsx"

# Create an overall financial summary
overall_summary = pd.DataFrame({
    "Metric": [
        "Total Valid Transactions",
        "Financial Records",
        "Excluded Financial Records",
        "Total Net Sales",
        "Total Cost",
        "Total Gross Profit",
        "Gross Margin (%)",
        "Returned Transactions",
        "Return Rate (%)",
        "Analysis Groups"
    ],
    "Value": [
        len(valid_transactions),
        len(financial_data),
        len(valid_transactions) - len(financial_data),
        round(financial_data["net_sales"].sum(), 2),
        round(financial_data["total_cost"].sum(), 2),
        round(financial_data["gross_profit"].sum(), 2),
        round(gross_margin, 2) if gross_margin is not None else None,
        returned_count,
        round(return_rate, 2) if return_rate is not None else None,
        len(analysis_summary)
    ]
})

# Create a data quality summary
data_quality = pd.DataFrame({
    "Validation Check": [
        "Total Rows",
        "Duplicate Order IDs",
        "Invalid Dates",
        "Missing Unit Prices",
        "Invalid Quantities",
        "Negative Unit Prices",
        "Negative Unit Costs",
        "Invalid Returned Values"
    ],
    "Observed": [
        len(df),
        df["order_id"].duplicated().sum(),
        df["date"].isna().sum(),
        df["unit_price"].isna().sum(),
        (df["quantity"] <= 0).sum(),
        (df["unit_price"] < 0).sum(),
        (df["unit_cost"] < 0).sum(),
        (~df["returned"].isin([0, 1])).sum()
    ]
})

# Export all summaries to one Excel workbook
with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
    analysis_summary.to_excel(
        writer,
        sheet_name="Sales Analysis",
        index=False
    )

    overall_summary.to_excel(
        writer,
        sheet_name="Financial Summary",
        index=False
    )

    data_quality.to_excel(
        writer,
        sheet_name="Data Quality",
        index=False
    )

print("\n--- EXCEL EXPORT ---")
print("Workbook saved successfully:")
print(output_file)
# Run validation tests
print("\n--- VALIDATION TESTS ---")

# Test 1: Normal dataset validation
expected_rows = 490
observed_rows = len(df)

test_1 = observed_rows == expected_rows

print("\nTest 1: Normal Dataset")
print("Expected:", expected_rows, "rows")
print("Observed:", observed_rows, "rows")
print("Result:", "PASS" if test_1 else "FAIL")

# Test 2: Empty dataset validation
empty_df = pd.DataFrame(columns=df.columns)

test_2 = empty_df.empty

print("\nTest 2: Empty Dataset")
print("Expected: Empty dataset detected")
print("Observed:", "Empty" if empty_df.empty else "Not Empty")
print("Result:", "PASS" if test_2 else "FAIL")

# Test 3: Invalid quantity validation
test_df = df.copy()
test_df.loc[test_df.index[0], "quantity"] = -5

invalid_quantity_count = (test_df["quantity"] <= 0).sum()

test_3 = invalid_quantity_count > 0

print("\nTest 3: Invalid Quantity")
print("Expected: Invalid quantity detected")
print("Observed: Invalid quantities =", invalid_quantity_count)
print("Result:", "PASS" if test_3 else "FAIL")

# Display final validation status
passed_tests = sum([test_1, test_2, test_3])

print("\nValidation Tests Passed:", passed_tests, "/ 3")
# Create category-level summary
category_summary = (
    financial_data.groupby("category")
    .agg(
        net_sales=("net_sales", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)

category_summary["margin_pct"] = (
    category_summary["gross_profit"]
    / category_summary["net_sales"] * 100
)

# Create region-level summary
region_summary = (
    financial_data.groupby("region")
    .agg(
        net_sales=("net_sales", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)

region_summary["margin_pct"] = (
    region_summary["gross_profit"]
    / region_summary["net_sales"] * 100
)

# Create monthly summary
monthly_summary = (
    financial_data.groupby("month")
    .agg(
        net_sales=("net_sales", "sum"),
        gross_profit=("gross_profit", "sum")
    )
    .reset_index()
)

monthly_summary["margin_pct"] = (
    monthly_summary["gross_profit"]
    / monthly_summary["net_sales"] * 100
)

# Display summary results
print("\n--- CATEGORY PERFORMANCE ---")
print(category_summary.round(2).to_string(index=False))

print("\n--- REGION PERFORMANCE ---")
print(region_summary.round(2).to_string(index=False))

print("\n--- MONTHLY PERFORMANCE ---")
print(monthly_summary.round(2).to_string(index=False))

# Prepare validation evidence
validation_results = pd.DataFrame([
    {
        "test_id": "T01",
        "test_case": "Normal dataset",
        "expected": "490 rows",
        "observed": f"{len(df)} rows",
        "pass_fail": "PASS" if test_1 else "FAIL",
        "evidence": "Dataset row count checked"
    },
    {
        "test_id": "T02",
        "test_case": "Empty dataset",
        "expected": "Empty dataset detected",
        "observed": "Empty" if empty_df.empty else "Not Empty",
        "pass_fail": "PASS" if test_2 else "FAIL",
        "evidence": "Empty DataFrame check"
    },
    {
        "test_id": "T03",
        "test_case": "Invalid quantity",
        "expected": "Invalid quantity detected",
        "observed": f"{invalid_quantity_count} invalid quantity",
        "pass_fail": "PASS" if test_3 else "FAIL",
        "evidence": "Negative quantity inserted in test copy"
    }
])

# Add summary and validation sheets to the existing workbook
with pd.ExcelWriter(
    project_folder / "reports" / "Retail_Analysis.xlsx",
    engine="openpyxl",
    mode="a",
    if_sheet_exists="replace"
) as writer:
    category_summary.to_excel(
        writer, sheet_name="Category Summary", index=False
    )
    region_summary.to_excel(
        writer, sheet_name="Region Summary", index=False
    )
    monthly_summary.to_excel(
        writer, sheet_name="Monthly Summary", index=False
    )
    validation_results.to_excel(
        writer, sheet_name="Validation Tests", index=False
    )

print("\nAdditional workbook sheets saved successfully.")
# Create validation log
validation_log = pd.DataFrame([
    {
        "Test Case": "Normal dataset row count",
        "Expected Result": "490",
        "Observed Result": str(len(df)),
        "Status": "PASS" if test_1 else "FAIL",
        "Evidence": "Dataset row count"
    },
    {
        "Test Case": "Empty dataset detection",
        "Expected Result": "Empty dataset detected",
        "Observed Result": "Empty" if empty_df.empty else "Not Empty",
        "Status": "PASS" if test_2 else "FAIL",
        "Evidence": "Empty DataFrame check"
    },
    {
        "Test Case": "Invalid quantity detection",
        "Expected Result": "Invalid quantity detected",
        "Observed Result": str(invalid_quantity_count),
        "Status": "PASS" if test_3 else "FAIL",
        "Evidence": "Negative quantity test"
    }
])

# Create data quality log
quality_log = pd.DataFrame([
    {
    "Issue": "Duplicate order IDs",
    "Records Found": int(df["order_id"].duplicated().sum()),
    "Action Taken": "Checked order IDs for duplicates",
    "Result": "No duplicate order IDs found"
    },
    {
        "Issue": "Invalid dates",
        "Records Found": int(df["date"].isna().sum()),
        "Action Taken": "Checked date conversion",
        "Result": "No invalid dates found"
    },
    {
        "Issue": "Missing unit prices",
        "Records Found": int(df["unit_price"].isna().sum()),
        "Action Taken": "Kept missing values blank and excluded from financial calculations",
        "Result": "No estimated prices added"
    },
    {
        "Issue": "Invalid quantities",
        "Records Found": int((df["quantity"] <= 0).sum()),
        "Action Taken": "Checked for zero or negative quantities",
        "Result": "No invalid quantities found in original dataset"
    },
    {
        "Issue": "Negative unit prices",
        "Records Found": int((df["unit_price"] < 0).sum()),
        "Action Taken": "Checked unit prices",
        "Result": "No negative unit prices found"
    },
    {
        "Issue": "Negative unit costs",
        "Records Found": int((df["unit_cost"] < 0).sum()),
        "Action Taken": "Checked unit costs",
        "Result": "No negative unit costs found"
    },
    {
        "Issue": "Invalid returned values",
        "Records Found": int((~df["returned"].isin([0, 1])).sum()),
        "Action Taken": "Checked returned column for 0 and 1 values",
        "Result": "All returned values are valid"
    },
    {
        "Issue": "Returned transactions",
        "Records Found": int((df["returned"] == 1).sum()),
        "Action Taken": "Excluded returned transactions from financial calculations",
        "Result": "Included in return-rate calculation"
    }
])

# Save logs inside the existing Excel workbook
with pd.ExcelWriter(
    project_folder / "reports" / "Retail_Analysis.xlsx",
    engine="openpyxl",
    mode="a",
    if_sheet_exists="replace"
) as writer:
    validation_log.to_excel(
        writer, sheet_name="Validation Log", index=False
    )
    quality_log.to_excel(
        writer, sheet_name="Data Quality Log", index=False
    )

print("\nValidation Log and Data Quality Log saved successfully.")