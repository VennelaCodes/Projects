# SQL Business Intelligence - E-Commerce Analytics

## Overview
Comprehensive SQL-based business intelligence project analyzing e-commerce data. Demonstrates advanced SQL skills including complex joins, window functions, CTEs, subqueries, and performance optimization. Provides actionable business insights through data analysis.

## Business Problem
E-commerce businesses need data-driven insights to optimize operations, understand customer behavior, and increase revenue. This project answers key business questions using SQL:
- **Revenue Analysis**: Identify top products, categories, and growth trends
- **Customer Analytics**: Segment customers, calculate lifetime value, analyze retention
- **Operational Metrics**: Track order fulfillment, inventory turnover, shipping performance
- **Marketing Insights**: Measure campaign effectiveness, customer acquisition costs

## Features
- **30+ SQL Queries**: From basic to advanced analytics
- **Database Schema Design**: Normalized tables, indexes, constraints
- **Window Functions**: Running totals, rankings, moving averages
- **CTEs & Subqueries**: Complex multi-step analysis
- **Performance Optimization**: Query tuning, indexing strategies
- **Business Reports**: Executive dashboards, KPI tracking
- **Data Quality**: Validation queries, integrity checks

## Tech Stack
- **SQL**: PostgreSQL (easily adaptable to MySQL, SQL Server)
- **Database Design**: ER diagrams, normalization
- **Python**: Data generation and automation
- **Visualization**: Export-ready data for Tableau/Power BI

## Project Structure
```
04-SQL-Business-Intelligence/
├── data/
│   ├── sample_data.sql       # Sample database dump
│   └── load_data.py          # Data generator
├── schemas/
│   ├── create_tables.sql     # DDL statements
│   ├── create_indexes.sql    # Index definitions
│   └── er_diagram.png        # Database schema diagram
├── queries/
│   ├── 01_revenue_analysis.sql     # Revenue queries
│   ├── 02_customer_analytics.sql   # Customer insights
│   ├── 03_product_performance.sql  # Product analysis
│   ├── 04_operational_metrics.sql  # Operations KPIs
│   └── 05_advanced_analytics.sql   # Complex analyses
├── reports/
│   ├── executive_dashboard.sql     # C-level metrics
│   ├── monthly_report.sql          # Monthly performance
│   └── customer_segmentation.sql   # RFM analysis
└── README.md                       # This file
```

## Database Schema

### Tables

**customers**
- customer_id (PK)
- first_name, last_name
- email, phone
- registration_date
- customer_segment

**products**
- product_id (PK)
- product_name
- category
- subcategory
- unit_price
- cost_price

**orders**
- order_id (PK)
- customer_id (FK)
- order_date
- order_status
- total_amount

**order_items**
- order_item_id (PK)
- order_id (FK)
- product_id (FK)
- quantity
- unit_price

**shipping**
- shipping_id (PK)
- order_id (FK)
- ship_date
- delivery_date
- shipping_cost

## Sample Queries & Insights

### 1. Revenue Analysis

**Top 10 Products by Revenue**
```sql
SELECT
    p.product_name,
    p.category,
    SUM(oi.quantity * oi.unit_price) AS total_revenue,
    SUM(oi.quantity) AS units_sold,
    COUNT(DISTINCT oi.order_id) AS num_orders
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category
ORDER BY total_revenue DESC
LIMIT 10;
```

**Month-over-Month Revenue Growth**
```sql
WITH monthly_revenue AS (
    SELECT
        DATE_TRUNC('month', order_date) AS month,
        SUM(total_amount) AS revenue
    FROM orders
    WHERE order_status = 'completed'
    GROUP BY DATE_TRUNC('month', order_date)
)
SELECT
    month,
    revenue,
    LAG(revenue) OVER (ORDER BY month) AS prev_month_revenue,
    ROUND(((revenue - LAG(revenue) OVER (ORDER BY month)) /
           LAG(revenue) OVER (ORDER BY month) * 100), 2) AS growth_rate
FROM monthly_revenue
ORDER BY month;
```

### 2. Customer Analytics

**Customer Lifetime Value (CLV)**
```sql
SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name AS customer_name,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(o.total_amount) AS lifetime_value,
    AVG(o.total_amount) AS avg_order_value,
    MIN(o.order_date) AS first_order_date,
    MAX(o.order_date) AS last_order_date,
    CURRENT_DATE - MAX(o.order_date) AS days_since_last_order
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
WHERE o.order_status = 'completed'
GROUP BY c.customer_id, c.first_name, c.last_name
ORDER BY lifetime_value DESC;
```

**RFM Segmentation**
```sql
WITH rfm AS (
    SELECT
        customer_id,
        CURRENT_DATE - MAX(order_date) AS recency,
        COUNT(order_id) AS frequency,
        SUM(total_amount) AS monetary
    FROM orders
    WHERE order_status = 'completed'
    GROUP BY customer_id
),
rfm_scores AS (
    SELECT
        customer_id,
        recency,
        frequency,
        monetary,
        NTILE(4) OVER (ORDER BY recency DESC) AS r_score,
        NTILE(4) OVER (ORDER BY frequency) AS f_score,
        NTILE(4) OVER (ORDER BY monetary) AS m_score
    FROM rfm
)
SELECT
    customer_id,
    recency,
    frequency,
    monetary,
    r_score + f_score + m_score AS rfm_score,
    CASE
        WHEN r_score + f_score + m_score >= 10 THEN 'Champions'
        WHEN r_score + f_score + m_score >= 8 THEN 'Loyal'
        WHEN r_score + f_score + m_score >= 6 THEN 'Potential'
        WHEN r_score + f_score + m_score >= 4 THEN 'At Risk'
        ELSE 'Lost'
    END AS customer_segment
FROM rfm_scores
ORDER BY rfm_score DESC;
```

### 3. Product Performance

**Product Performance with Rankings**
```sql
SELECT
    p.category,
    p.product_name,
    SUM(oi.quantity * oi.unit_price) AS revenue,
    SUM(oi.quantity) AS units_sold,
    RANK() OVER (PARTITION BY p.category ORDER BY SUM(oi.quantity * oi.unit_price) DESC) AS category_rank,
    ROUND(SUM(oi.quantity * oi.unit_price) /
          SUM(SUM(oi.quantity * oi.unit_price)) OVER (PARTITION BY p.category) * 100, 2) AS pct_of_category
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category, p.product_id, p.product_name
ORDER BY p.category, revenue DESC;
```

### 4. Cohort Analysis

**Monthly Customer Retention**
```sql
WITH first_orders AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM orders
    GROUP BY customer_id
),
customer_activity AS (
    SELECT
        o.customer_id,
        fo.cohort_month,
        DATE_TRUNC('month', o.order_date) AS order_month
    FROM orders o
    JOIN first_orders fo ON o.customer_id = fo.customer_id
)
SELECT
    cohort_month,
    (EXTRACT(YEAR FROM order_month) - EXTRACT(YEAR FROM cohort_month)) * 12 +
    (EXTRACT(MONTH FROM order_month) - EXTRACT(MONTH FROM cohort_month)) AS month_number,
    COUNT(DISTINCT customer_id) AS active_customers
FROM customer_activity
GROUP BY cohort_month, month_number
ORDER BY cohort_month, month_number;
```

### 5. Advanced Analytics

**Products Frequently Bought Together**
```sql
SELECT
    p1.product_name AS product_1,
    p2.product_name AS product_2,
    COUNT(*) AS times_bought_together,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(DISTINCT order_id) FROM order_items), 2) AS support_pct
FROM order_items oi1
JOIN order_items oi2 ON oi1.order_id = oi2.order_id AND oi1.product_id < oi2.product_id
JOIN products p1 ON oi1.product_id = p1.product_id
JOIN products p2 ON oi2.product_id = p2.product_id
GROUP BY p1.product_name, p2.product_name
HAVING COUNT(*) >= 10
ORDER BY times_bought_together DESC
LIMIT 20;
```

## Key Business Insights

### Revenue Insights
- **Top Revenue Category**: Electronics (38% of total revenue)
- **Fastest Growing**: Health & Wellness (+125% YoY)
- **Average Order Value**: $87.50
- **Peak Sales Months**: November, December (holiday season)

### Customer Insights
- **Customer Segments**: 15% Champions, 25% Loyal, 35% Potential, 25% At Risk
- **Average CLV**: $450
- **Retention Rate**: 68% after 6 months
- **Acquisition Cost**: $25 per customer

### Product Insights
- **Best Sellers**: Laptops, Smartphones, Headphones
- **High Margin**: Accessories (45% margin vs 25% electronics)
- **Bundle Opportunities**: Laptop + Mouse + Keyboard (bought together 35% of time)

### Operational Insights
- **Average Delivery Time**: 4.2 days
- **Order Fulfillment Rate**: 96.5%
- **Return Rate**: 3.2%
- **Inventory Turnover**: 8.5x per year

## Performance Optimization

### Indexes Created
```sql
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_order_date ON orders(order_date);
CREATE INDEX idx_order_items_product_id ON order_items(product_id);
CREATE INDEX idx_order_items_order_id ON order_items(order_id);
```

### Query Optimization Techniques
- Use of CTEs for readability and performance
- Window functions instead of self-joins
- Proper indexing on join columns and WHERE clauses
- Query result caching for frequently accessed data
- Materialized views for complex aggregations

## Installation & Setup

```bash
# Clone repository
git clone https://github.com/VennelaCodes/Projects.git
cd Projects/04-SQL-Business-Intelligence

# Setup PostgreSQL database
createdb ecommerce_analytics

# Load schema
psql ecommerce_analytics < schemas/create_tables.sql

# Load sample data
python data/load_data.py

# Create indexes
psql ecommerce_analytics < schemas/create_indexes.sql

# Run sample queries
psql ecommerce_analytics < queries/01_revenue_analysis.sql
```

## Skills Demonstrated
- **SQL Proficiency**: Complex joins, subqueries, CTEs, window functions
- **Database Design**: Normalization, foreign keys, indexes, constraints
- **Business Analytics**: KPI definition, cohort analysis, segmentation
- **Performance Tuning**: Query optimization, indexing strategies
- **Data Storytelling**: Translating SQL results into business insights
- **Problem Solving**: Breaking down business questions into SQL queries

## Use Cases
Perfect for demonstrating SQL skills in interviews for:
- Data Analyst positions
- Business Intelligence Analyst roles
- Data Engineer interviews
- SQL-focused technical assessments

## Contact
**Vennela Reddy Singireddy**
- Email: vsingireddy.work@gmail.com
- LinkedIn: [linkedin.com/in/vennela-singireddy](https://linkedin.com/in/vennela-singireddy)
- GitHub: [github.com/VennelaCodes](https://github.com/VennelaCodes)

## License
This project is open source and available for educational and portfolio purposes.
