# Thiranex Data Cleaning & Reporting Automation

Automated Python pipeline for cleaning raw CSV datasets, removing duplicates, imputing missing values, exporting cleaned data, and generating summary reports and charts.

## Results Summary
- Input: `raw_data.csv` (1,218 rows x 2 columns)
- Duplicate Rows Removed: 0
- Missing Values: 43 -> 0
- `dcoilwtico` Summary: mean = 67.6827, min = 26.19, max = 110.62

## Outputs
- `automate_report.py` - Automated cleaning, reporting, and visualization script.
- `cleaned_data.csv` - Cleaned dataset.
- `automation_report.txt` - Automated text summary report.
- `summary_dashboard.png` - Visual summary of missing values reduction and trend.

## How to Run
Run: python automate_report.py
