
# Retail Commercial Analytics

## Project Overview

An end-to-end commercial analytics project analysing over one million retail transaction records to evaluate sales performance, profitability, customer behaviour, product performance and geographical trends.

The project integrates Python, SQL and Power BI to transform transactional data into actionable business insights.

## Business Objectives

- Evaluate revenue, profitability and sales growth.
- Identify seasonal purchasing patterns.
- Assess product and market performance.
- Segment customers using RFM analysis.
- Identify customer retention opportunities.
- Develop interactive business intelligence dashboards.
- Ensure data quality through automated validation.

## Dataset

**Source:** UCI Machine Learning Repository — Online Retail II.

- Original records: 1,067,371
- Processed records: 1,027,017
- Reporting period: December 2009 – December 2011
- Industry: Online retail
- Licence: CC BY 4.0

[Access the original dataset](https://archive.ics.uci.edu/dataset/502/online+retail+ii)

## Technologies

| Technology | Application |
|---|---|
| Python | Data processing and analytics |
| Pandas | Data manipulation |
| NumPy | Numerical calculations |
| Matplotlib | Data visualisation |
| Seaborn | Statistical visualisation |
| SQLite | Relational database |
| SQL | Commercial analytics |
| Power BI | Interactive reporting |
| DAX | Dynamic commercial measures |
| Power Query | Data transformation |
| Pytest | Automated validation |
| Git and GitHub | Version control |

## Methodology

### 1. Data Preparation

- Combined multiple Excel worksheets.
- Standardised column names and data types.
- Removed exact duplicates.
- Excluded non-positive prices.
- Identified returns and cancellations.
- Separated merchandise from administrative transactions.
- Retained unidentified customers for commercial analysis.
- Generated reproducible simulated product costs.

### 2. Commercial Analytics

Calculated revenue, gross profit, gross margin, average order value, sales growth, return rates and customer purchasing behaviour.

### 3. Customer Segmentation

Implemented RFM segmentation based on:

- Recency: days since the last purchase.
- Frequency: number of distinct purchase orders.
- Monetary: net customer spending.

Customers were classified into nine behavioural segments using percentile-based scoring and rule-based classification.

### 4. SQL Analytics

Developed a relational SQLite database and analytical queries using:

- Joins and aggregations.
- Common Table Expressions (CTEs).
- Window functions.
- Conditional calculations.
- Product profitability rankings.
- Revenue growth and customer concentration analysis.

### 5. Data Visualisation

Developed eight Python visualisations and four interactive Power BI report pages.

## Commercial Performance

| KPI | Result |
|---|---:|
| Gross Sales | £19,654,924.68 |
| Net Merchandise Revenue | £18,938,462.11 |
| Simulated Gross Profit | £7,396,193.94 |
| Simulated Gross Margin | 39.05% |
| Total Orders | 39,518 |
| Identified Purchasing Customers | 5,852 |
| Unique Products Sold | 4,897 |
| Average Order Value | £497.37 |
| Units Sold | 11,188,063 |
| Return Rate | 4.18% |
| Repeat Purchase Rate | 72.35% |

## Key Findings and Business Recommendations

### Seasonality

November recorded the highest monthly revenue in both 2010 and 2011.

**Recommendation:** Align inventory planning, marketing campaigns and operational capacity with seasonal demand.

### Geographical Concentration

The United Kingdom generated approximately 85.4% of net merchandise revenue.

**Recommendation:** Protect domestic market performance while evaluating international expansion opportunities.

### Customer Revenue Concentration

Champions represented 21.48% of segmented customers but generated 68.99% of segmented customer revenue.

**Recommendation:** Prioritise high-value customer retention through targeted loyalty programmes.

### Customer Reactivation

475 At Risk customers historically generated approximately £1.32 million in net revenue.

**Recommendation:** Test personalised reactivation campaigns and evaluate their incremental impact.

### Product Performance

The Regency Cakestand 3 Tier generated approximately £314,045 in net revenue.

**Recommendation:** Evaluate inventory availability and promotional opportunities for high-performing products.

## Power BI Dashboards

### Executive Overview

![Executive Overview](dashboards/Visualisations/executive_overview.png)

### Sales and Profitability

![Sales and Profitability](dashboards/Visualisations/sales_profitability.png)

### Product and Market Performance

![Product and Market Performance](dashboards/Visualisations/product_market_performance.png)

### Customer Segmentation

![Customer Segmentation](dashboards/Visualisations/customer_segmentation.png)

## Python Visualisations

### Monthly Revenue Performance

![Monthly Revenue](visualisations/01_monthly_revenue.png)

### Product Performance

![Product Performance](visualisations/02_product_performance.png)

### Customer Segmentation

![Customer Segmentation](visualisations/07_customer_segments.png)

## Automated Data Validation

All 30 automated tests passed successfully.

| Validation Category | Tests Passed |
|---|---:|
| Data Integrity | 8/8 |
| Commercial Calculations | 6/6 |
| Customer Segmentation | 5/5 |
| Database Integrity | 8/8 |
| Python–SQL Reconciliation | 3/3 |
| Total | 30/30 |

Validation includes numerical reconciliation between Python and SQL, transaction counts, key uniqueness and referential integrity.

## Repository Structure

    retail-commercial-analytics/
    ├── dashboards/
    ├── data/
    │   ├── raw/
    │   └── processed/
    ├── notebooks/
    ├── reports/
    ├── sql/
    ├── src/
    ├── tests/
    ├── visualisations/
    ├── requirements.txt
    ├── setup_project.py
    └── README.md

## Reproducing the Analysis

Clone the repository and create a Python virtual environment.

Install the required dependencies:

    python -m pip install -r requirements.txt

Create the project directories:

    python setup_project.py

Download the Online Retail II dataset and place the Excel file at:

    data/raw/online_retail_II.xlsx

Execute the analytical pipeline from the project root:

    python src/data_exploration.py
    python src/data_cleaning.py
    python src/eda.py
    python src/visualisation.py
    python src/customer_segmentation.py
    python src/database_setup.py
    python src/sql_analysis.py

Run the automated validation tests:

    python -m pytest tests/test_data_quality.py -v

Raw and processed datasets are excluded from version control to minimise repository size.

## Limitations

- Product costs are simulated rather than observed.
- Profitability estimates are illustrative and do not represent actual financial results.
- December 2011 contains an incomplete reporting period.
- Missing customer identifiers limit customer-level analysis.
- Exact duplicate removal is an analytical assumption.
- Monthly return rates are period-based rather than matched to original purchases.
- RFM segments are rule-based classifications, not validated churn predictions.
- Historical commercial findings may not generalise to current retail markets.

## Development

Developed using Python, SQL, Power BI and AI-assisted programming.

## Author

Spyros Bissas

[LinkedIn](https://www.linkedin.com/in/spyros-bissas/)
