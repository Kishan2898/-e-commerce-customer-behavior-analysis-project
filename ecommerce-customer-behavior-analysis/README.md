# E-Commerce Customer Behavior Analysis

An end-to-end analytics case study that simulates how an e-commerce analytics team would investigate acquisition quality, customer conversion behavior, cart abandonment, repeat purchases, and product performance.

## Project Overview
This project was built as a portfolio-ready repository for data analyst, business analyst, and product analyst interviews. It combines synthetic transactional data generation, SQL analysis, Python-based data cleaning, feature engineering, exploratory analysis, visualization, dashboard-ready exports, and a polished Streamlit app.

## Business Problem
An e-commerce business wants to understand:
- How much revenue it generates and what drives average order value
- Where customers drop out in the purchase funnel
- Which channels and devices convert best
- How repeat buyers differ from first-time customers
- Which products and categories drive both revenue and retention

## Core Questions Answered
- What is the cart abandonment rate?
- What does the purchase funnel look like?
- What is the average order value (AOV)?
- Which users are most likely to convert?
- Which categories drive repeat purchases?
- Which products and categories generate the most revenue?
- Which traffic sources bring the best customers?
- How do repeat customers differ from new customers?

## Dataset Description
The project uses realistic synthetic data across five linked tables:
- `customers`: demographic, geo, and acquisition information
- `products`: product catalog, categories, pricing, and brand
- `sessions`: browsing behavior, traffic source, device, and conversion flags
- `orders`: purchased items, quantities, discounts, payment methods, and revenue
- `cart_events`: behavioral event trail across view, add-to-cart, purchase, and remove-from-cart actions

## Tools Used
- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Plotly
- SQLite
- Jupyter Notebook
- Streamlit
- Power BI / Tableau-ready CSV exports

## Folder Structure
```text
ecommerce-customer-behavior-analysis/
|- app/
|  `- streamlit_app.py
|- dashboard/
|  |- powerbi_export.csv
|  `- tableau_export.csv
|- data/
|  |- cleaned/
|  |- raw/
|  `- sample_data/
|- notebooks/
|  `- ecommerce_analysis.ipynb
|- outputs/
|  |- customer_features.csv
|  |- kpis.csv
|  |- orders_enriched.csv
|  |- sessions_enriched.csv
|  |- sql_query_results.csv
|  `- figures/
|- reports/
|  |- business_insights.md
|  `- executive_summary.md
|- sql/
|  |- queries.sql
|  |- schema.sql
|  `- views.sql
|- src/
|  |- analysis.py
|  |- data_cleaning.py
|  |- data_generation.py
|  |- database_setup.py
|  |- feature_engineering.py
|  |- utils.py
|  `- visualization.py
|- ecommerce_behavior.db
|- .gitignore
|- README.md
`- requirements.txt
```

## KPIs Analyzed
- Total revenue
- Delivered order count
- Average order value
- Session conversion rate
- Cart abandonment rate
- Repeat customer rate
- Revenue by category and geography
- Conversion by traffic source and device
- Customer lifetime value

## Workflow
### 1. Data Generation
`src/data_generation.py` creates linked customer, product, session, order, and event datasets with realistic business logic.

### 2. Data Cleaning
`src/data_cleaning.py` standardizes schemas, fixes datatypes, removes duplicates, validates joins, and flags order anomalies.

### 3. Feature Engineering
`src/feature_engineering.py` derives customer type, order month, order weekday, cart abandonment, customer lifetime value, purchase frequency, and category repeat metrics.

### 4. Analysis and Visualization
`src/analysis.py` computes KPIs, creates dashboard exports, writes recruiter-friendly reports, and saves reusable visual assets.

### 5. SQL Layer
The SQL folder includes production-style schema definitions, business queries, and reusable views for BI analysis.

### 6. SQLite Automation
`src/database_setup.py` builds a local SQLite database from the cleaned CSV files, applies schema and views, and exports query outputs to `outputs/sql_query_results.csv`.

## Dashboard Preview
Dashboard files are prepared for:
- Power BI via `dashboard/powerbi_export.csv`
- Tableau via `dashboard/tableau_export.csv`
- Streamlit via `app/streamlit_app.py`

Suggested preview images:
- `outputs/figures/revenue_trend.png`
- `outputs/figures/top_products.png`
- `outputs/figures/conversion_by_traffic.png`

The Streamlit dashboard includes:
- Executive-style KPI cards
- Revenue trend and funnel visuals
- Category, product, channel, device, and geography performance views
- Customer segmentation and repeat-customer analysis
- Filters for date, category, device, and traffic source

## How To Run
```bash
pip install -r requirements.txt
py -3.12 src/data_generation.py
py -3.12 src/data_cleaning.py
py -3.12 src/analysis.py
py -3.12 src/database_setup.py
py -3.12 -m streamlit run app/streamlit_app.py
```

## Key Insights
- High-intent channels such as email and direct traffic outperform broader discovery channels on conversion quality.
- Repeat customers contribute disproportionately more lifetime value than one-time buyers.
- Cart abandonment remains a meaningful revenue recovery opportunity, especially on lower-intent and mobile-heavy sessions.
- A small number of categories and products account for a large share of overall revenue.

## Why This Project Is Portfolio-Ready
- It shows both analytics thinking and engineering discipline.
- It includes SQL, Python, documentation, dashboard delivery, and a reproducible SQLite setup in one repo.
- It answers business questions in stakeholder-friendly language instead of stopping at charts.
- It is structured like a real analytics handoff that could support BI tools and interview walkthroughs.

## Future Improvements
- Add cohort retention analysis and survival curves
- Add churn prediction or conversion propensity modeling
- Deploy the dashboard publicly using Streamlit Community Cloud
