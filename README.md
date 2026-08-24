# Interactive Analytics Dashboard

## Recurring question
**Which products and regions are driving revenue and profit, and where should I focus next?**

The dashboard is decision-first: every filter and chart exists to help answer that question.

## Key decisions
1. Which region should receive the next sales/marketing push?
2. Which categories/products deserve attention?
3. Is revenue growth accompanied by healthy profit?
4. Are discounts helping sales or hurting margin?

## Features
- KPI cards: Revenue, Profit, Profit Margin, Units
- Date, region and category filters
- Monthly revenue/profit trend
- Revenue by region
- Category performance
- Top products by revenue
- Decision summary that changes with filters
- Download filtered data as CSV

## Stack
Python, pandas, NumPy, Plotly, Streamlit.

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501

## Deployment
Push the project to a public GitHub repository, then deploy `app.py` on Streamlit Community Cloud.

## Important
The included `data.csv` is synthetic and intended as a reproducible demo dataset. If your assignment requires an external real-world dataset, replace it with a properly licensed public dataset and update the data dictionary/source note.
