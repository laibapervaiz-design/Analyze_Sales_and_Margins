# Retail Sales and Profitability Analysis

## 1. Project Overview

This project analyzes a simulated retail sales dataset to calculate net sales, total cost, gross profit, gross margin, and return rates across different months, regions, and product categories.

The analysis was performed using Python and Pandas, with Microsoft Excel used to present the results.

## 2. Project Structure

```text
Retail_Analysis/
├── data/
│   ├── retail-sales-raw.csv
│   ├── retail-sales-clean.csv
│   └── data-dictionary.csv
├── reports/
│   └── Retail_Analysis.xlsx
├── scripts/
│   └── analysis.py
└── README.md
```

## 3. Input Data and Workflow

- Original dataset: `retail-sales-raw.csv` (525 records, 8 fields).
- Cleaned dataset: `retail-sales-clean.csv` (490 records, 8 fields).
- The cleaned dataset from Task 01 was used for this analysis.
- The original raw dataset was preserved.
- The data dictionary was reviewed before analysis.

## 4. Tools and Methodology

**Tools:** Python 3.13, Pandas, OpenPyXL, Visual Studio Code, and Microsoft Excel.

**Calculations:**
- Net Sales = Quantity × Unit Price
- Total Cost = Quantity × Unit Cost
- Gross Profit = Net Sales − Total Cost
- Gross Margin (%) = Gross Profit / Net Sales × 100
- Return Rate (%) = Returned Transactions / Valid Transactions × 100

Returned transactions were excluded from sales and cost calculations. Records with missing unit prices were also excluded from financial calculations.

## 5. Key Findings

1. Home category recorded the highest net sales (190,450.00) and gross profit (68,606.18), with a 36.02% gross margin.
2. West region achieved the highest net sales (195,320.00), while North recorded the highest gross margin (36.17%).
3. March 2026 had the highest monthly net sales (150,400.00), while February achieved the highest gross margin (37.13%).

## 6. Overall Results

| Metric | Result |
|---|---:|
| Total Net Sales | 699,180.00 |
| Total Cost | 454,517.12 |
| Total Gross Profit | 244,662.88 |
| Gross Margin | 34.99% |
| Returned Transactions | 39 |
| Return Rate | 7.96% |

## 7. Data Quality and Validation

- Total cleaned records: 490
- Duplicate order IDs: 0
- Invalid dates: 0
- Missing unit prices: 7
- Invalid quantities: 0
- Negative prices and costs: 0
- Invalid returned values: 0

A total of 46 records were excluded from financial calculations: 39 returned transactions and 7 records with missing unit prices. Missing prices were not estimated or replaced.

Three validation cases were performed:

| Test | Expected Result | Observed Result | Status |
|---|---|---|---|
| Normal dataset | 490 rows | 490 rows | PASS |
| Empty dataset | Empty detected | Empty | PASS |
| Invalid quantity | Invalid quantity detected | 1 invalid quantity | PASS |

The empty-input test used an empty DataFrame. The invalid-quantity test used a temporary test copy.

## 8. How to Run

Install dependencies:

```bash
py -3.13 -m pip install pandas openpyxl
```

Run the analysis:

```bash
py -3.13 scripts/analysis.py
```

## 9. Output

The final workbook is saved as `reports/Retail_Analysis.xlsx`.

It includes sales analysis, financial summaries, monthly, regional and category summaries, data quality checks, and validation evidence.

The dataset is simulated and does not represent actual business performance.