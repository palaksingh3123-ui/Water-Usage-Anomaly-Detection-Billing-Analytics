# Water Usage Anomaly Detection & Billing Analytics

## What problem does it solve?
Water providers and housing societies receive daily meter readings. A sudden rise in one household's usage may indicate a leak, faulty meter, or unusual consumption. This project cleans readings, calculates an illustrative water bill, flags unusually high readings, stores the results in MySQL, and produces summary reports.

## Tech stack
Python, Pandas, NumPy, Matplotlib, MySQL, SQLAlchemy, VS Code, MySQL Workbench.

## Dataset
`data/water_usage.csv` is a reproducible sample dataset created for this portfolio project. It contains 5,400 daily readings for 30 fictional households over 180 days. It is synthetic, not real customer data. Some readings are deliberately increased to demonstrate anomaly detection.

Columns: household_id, reading_date, household_size, area, usage_liters.

## Run in VS Code (Windows)
1. Install Python 3 and MySQL Server / MySQL Workbench.
2. Extract the project ZIP and open the `water_usage_anomaly_project` folder in VS Code.
3. Open Terminal > New Terminal.
4. Create and activate a virtual environment:
   - `py -m venv .venv`
   - PowerShell: `.venv\Scripts\Activate.ps1`
   - If activation is blocked, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate again.
5. Install packages: `python -m pip install -r requirements.txt`
6. Open `config.py`. Replace `YOUR_MYSQL_PASSWORD` with your MySQL root password. Keep the quotes.
7. Run: `python main.py`

The script creates the `water_analytics` database, cleans the CSV, detects anomalies, loads the result into the `daily_usage` table, and saves reports in `outputs/`.

## View data in MySQL Workbench
Refresh the Schemas panel, expand `water_analytics` > Tables, then right-click `daily_usage` > Select Rows - Limit 1000. You can also open `sql/analysis_queries.sql`, select a query, and click the lightning bolt to execute it.

## Python workflow
1. Read the CSV with Pandas.
2. Standardize column names, parse dates and numeric values, remove duplicate/invalid readings.
3. Add day name and month features.
4. Estimate a bill using a simple illustrative slab tariff.
5. For each household, calculate Q1, Q3 and IQR. Flag readings above Q3 + 1.5 × IQR.
6. Load the cleaned and enriched DataFrame into MySQL with SQLAlchemy `to_sql`.
7. Create CSV summaries and a daily trend chart.

## Important limitations
- The tariff is illustrative only and is not an official municipal tariff.
- The IQR rule identifies unusually high values; it does not prove that a leak exists.
- The sample data is synthetic. In an interview, clearly say that it is simulated data and explain how you would validate it against actual meter readings.

## Interview explanation (short)
"I built a water usage analytics pipeline using Python and MySQL. I generated a sample daily meter-reading dataset, cleaned it with Pandas, engineered date and billing features, and used the IQR statistical method to flag unusually high household readings. I then loaded the processed data into MySQL using SQLAlchemy and wrote SQL queries to compare consumption, estimated bills, monthly trends, and anomaly rates across areas and households. The goal is to help a utility team prioritise readings that may need investigation."

## Business questions
- Which area has the highest total consumption?
- Which households have the highest average daily usage?
- Which readings are unusually high compared with that household's normal range?
- How does consumption change month by month?
- Which area has the highest estimated bill?
- Which households have the highest percentage of flagged readings?
