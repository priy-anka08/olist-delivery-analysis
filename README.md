# Olist E-commerce: Delivery Performance and Customer Satisfaction

## Business question
Do late deliveries hurt customer reviews, and where should the company focus its delivery improvements first?

## Data
[Brazilian E-Commerce Public Dataset by Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

99,441 orders, of which 96,476 were delivered. The data files are not included in this repository. Download them and save the CSV files in `data/`.

## Method
1. **Cleaning (Python, pandas):** joined orders, items, customers, reviews and products into order-level and item-level tables stored in SQLite. Averaged multiple reviews per order and calculated delivery days and a late flag (delivered after the estimated date).
2. **Analysis (SQL):** KPIs, late vs on-time reviews, monthly trend with a window function, state performance and category performance.
3. **Dashboard (Power BI):** KPI cards and three charts built with DAX measures.

## Dashboard
![Dashboard](images/dashboard.png)

## Key findings
- **Late delivery sharply lowers reviews.** Late orders average **2.27** stars against **4.29** for on-time orders. **62.3%** of late orders get a 1-2 star review, compared with 9.2% of on-time orders.
- **Overall late rate is 6.77%** across 96,476 delivered orders (R$13.2M in product revenue).
- **Late rate spiked in some months:** 12.4% in November 2017, 14.1% in February 2018 and 19.0% in March 2018.
- **Rio de Janeiro and São Paulo account for about half of all late orders** (3,315 of 6,535). Rio's late rate is **12.1%** against 4.5% for São Paulo.
- **Northeastern states have the highest late rates:** Maranhão 17.4%, Ceará 13.8% and Bahia 12.2%.

## Recommendations
1. **Prioritise Rio de Janeiro:** it combines a high late rate with a large order volume.
2. **Review capacity before peak months** such as November, when late deliveries rose.
3. **Set more realistic delivery estimates** in high-late states such as Maranhão, Ceará and Bahia.
4. **Contact customers proactively** when an order is likely to be late.

## Limitations
- The analysis shows association, not proof of cause. Late delivery is linked to low reviews, but product quality and other factors also affect reviews.
- The reasons for the monthly spikes are not in the data.
- Revenue is the product price only (freight excluded), in Brazilian reais, for delivered orders.
- Months in 2016 are left out of the trend chart because of very low volume. States with fewer than 500 orders are left out of the state chart.

## How to run
```
pip install pandas
python step1_load_clean.py
python step2_sql_analysis.py
```
Then load `orders_clean.csv` (created by step 1) into Power BI Desktop and create the DAX measures: Delivered Orders, Revenue, Late Rate and Avg Review. The Power BI file itself is not included because of its size.

## Tools
Python (pandas), SQL (SQLite), Power BI, DAX
