import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

INPUT_CANDIDATES = ["raw_data.csv", "historical_data.csv", "sales_data.csv"]
INPUT_FILE = next((f for f in INPUT_CANDIDATES if os.path.exists(f)), None)

if INPUT_FILE is None:
    raise FileNotFoundError("Place a CSV file named raw_data.csv in the project folder.")

df = pd.read_csv(INPUT_FILE)
raw_rows, raw_cols = df.shape
raw_missing = int(df.isna().sum().sum())
raw_duplicates = int(df.duplicated().sum())

df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
for col in df.select_dtypes(include=["object", "string"]).columns:
    df[col] = df[col].astype(str).str.strip()
    df.loc[df[col].isin(["", "nan", "NaN", "None", "NULL", "null"]), col] = np.nan

df = df.drop_duplicates().copy()

date_cols = [c for c in df.columns if "date" in c or "time" in c]
for col in date_cols:
    parsed = pd.to_datetime(df[col], errors="coerce")
    if parsed.notna().sum() > len(df) * 0.5:
        df[col] = parsed

numeric_cols = []
for col in df.columns:
    if col in date_cols:
        continue
    converted = pd.to_numeric(df[col], errors="coerce")
    if converted.notna().sum() > len(df) * 0.5:
        df[col] = converted.interpolate(method="linear").ffill().bfill()
        numeric_cols.append(col)

for col in df.select_dtypes(exclude=[np.number]).columns:
    if col not in date_cols:
        df[col] = df[col].fillna("Unknown")

df.to_csv("cleaned_data.csv", index=False)

clean_rows, clean_cols = df.shape
clean_missing = int(df.isna().sum().sum())

report_lines = [
    "=== AUTOMATED DATA CLEANING & REPORTING SUMMARY ===",
    f"Source File: {INPUT_FILE}",
    f"Raw Shape: {raw_rows} rows x {raw_cols} columns",
    f"Cleaned Shape: {clean_rows} rows x {clean_cols} columns",
    f"Duplicate Rows Removed: {raw_duplicates}",
    f"Missing Values Before: {raw_missing}",
    f"Missing Values After: {clean_missing}",
    "",
    "--- Numeric Summary ---",
]

if numeric_cols:
    desc = df[numeric_cols].describe().T[["count", "mean", "min", "max"]]
    report_lines.append(desc.round(4).to_string())
else:
    report_lines.append("No numeric columns detected.")

report_text = "\n".join(report_lines)
with open("automation_report.txt", "w", encoding="utf-8") as f:
    f.write(report_text)

print(report_text)

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))

axes[0].bar(["Before Cleaning", "After Cleaning"], [raw_missing, clean_missing], color=["#d9534f", "#5cb85c"])
axes[0].set_title("Missing Values Reduction")
axes[0].set_ylabel("Count")

if numeric_cols:
    target = numeric_cols[-1]
    if date_cols and pd.api.types.is_datetime64_any_dtype(df[date_cols[0]]):
        plot_df = df.sort_values(date_cols[0])
        axes[1].plot(plot_df[date_cols[0]], plot_df[target], linewidth=1.8)
        axes[1].set_xlabel(date_cols[0])
    else:
        axes[1].plot(df[target].values, linewidth=1.8)
        axes[1].set_xlabel("Record Index")
    axes[1].set_title(f"Cleaned Trend: {target}")
    axes[1].set_ylabel(target)
else:
    axes[1].axis("off")

plt.tight_layout()
plt.savefig("summary_dashboard.png", dpi=150)
plt.close()

print("\nSaved: cleaned_data.csv, automation_report.txt, summary_dashboard.png")
