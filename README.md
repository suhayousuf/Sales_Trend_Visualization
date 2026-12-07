# SalesPulse — Sales Trend Visualization

A multi-page, interactive sales analytics dashboard built with Python, Streamlit, Pandas and Plotly.

## Features

- Executive overview with revenue, profit, units sold, record count and profit margin KPIs
- Date, region and category filters
- Monthly revenue and profit trend chart
- Category, region and sales-channel breakdowns
- Top product performance ranking
- Product and region insights, including a category-region heatmap
- Sales explorer with product search and channel/product filters
- CSV upload with required-column validation
- CSV export of filtered or complete data
- Included fictional sample dataset

## Project structure

```text
Sales_Trend_Visualization/
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── sales.csv
```

## Run on Windows

1. Install Python 3.10 or newer: https://www.python.org/downloads/
2. Extract the ZIP.
3. Open PowerShell in the extracted project folder.
4. Create a virtual environment:

   ```powershell
   python -m venv .venv
   ```

5. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If script execution is blocked:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

6. Install packages:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

7. Launch the app:

   ```powershell
   python -m streamlit run app.py
   ```

8. Open the URL shown in the terminal, usually `http://localhost:8501`.

## Dataset format

CSV must contain these columns:

| Column | Meaning |
|---|---|
| Date | Transaction date |
| Product | Product name |
| Category | Product category |
| Region | Sales region |
| Sales | Revenue amount |
| Units | Quantity sold |
| Profit | Profit amount |
| Channel | Sales channel |

Dates should be parseable by Pandas and Sales, Units, Profit should be numeric. Sales and Units cannot be negative.

## Notes

- The included dataset is fictional demonstration data.
- Uploaded data is held in the current Streamlit session. Download the current dataset to preserve it.
- Currency display uses Indian Rupees (₹). Change the `inr()` helper in `app.py` for another currency.

## Resume description

Developed **SalesPulse**, a multi-page sales analytics dashboard using Python, Pandas, Streamlit and Plotly. Implemented revenue and profit KPIs, monthly trend analysis, product rankings, regional and channel comparisons, interactive filtering, CSV upload validation and downloadable reports.
