-- Superstore sales analysis (SQLite). Table: orders (one row per order line).

-- Q1. Headline KPIs
SELECT ROUND(SUM(sales),0) AS sales,
       ROUND(SUM(profit),0) AS profit,
       ROUND(100.0*SUM(profit)/SUM(sales),1) AS profit_margin_pct,
       COUNT(DISTINCT order_id) AS orders,
       COUNT(DISTINCT customer_id) AS customers
FROM orders;

-- Q2. Yearly sales, profit and YoY growth (window function: LAG)
WITH yearly AS (
  SELECT SUBSTR(order_date,1,4) AS yr, SUM(sales) AS sales, SUM(profit) AS profit
  FROM orders GROUP BY yr)
SELECT yr, ROUND(sales,0) AS sales, ROUND(profit,0) AS profit,
       ROUND(100.0*profit/sales,1) AS margin_pct,
       ROUND(100.0*(sales - LAG(sales) OVER (ORDER BY yr)) / LAG(sales) OVER (ORDER BY yr),1) AS sales_yoy_pct
FROM yearly ORDER BY yr;

-- Q3. Monthly sales with 3-month moving average (window frame)
WITH monthly AS (
  SELECT SUBSTR(order_date,1,7) AS month, SUM(sales) AS sales
  FROM orders GROUP BY month)
SELECT month, ROUND(sales,0) AS sales,
       ROUND(AVG(sales) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),0) AS moving_avg_3m
FROM monthly ORDER BY month;

-- Q4. Profit by category and sub-category, with rank inside each category
SELECT category, sub_category,
       ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit,
       ROUND(100.0*SUM(profit)/SUM(sales),1) AS margin_pct,
       RANK() OVER (PARTITION BY category ORDER BY SUM(profit) DESC) AS rank_in_category
FROM orders GROUP BY category, sub_category
ORDER BY category, rank_in_category;

-- Q5. Does discounting hurt profit? Margin by discount band
SELECT CASE WHEN discount = 0 THEN '0%'
            WHEN discount <= 0.2 THEN '1-20%'
            WHEN discount <= 0.4 THEN '21-40%'
            ELSE '41%+' END AS discount_band,
       COUNT(*) AS order_lines,
       ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit,
       ROUND(100.0*SUM(profit)/SUM(sales),1) AS margin_pct
FROM orders GROUP BY discount_band
ORDER BY MIN(discount);

-- Q6. Loss-making sub-categories by region (CTE + HAVING)
SELECT region, sub_category, ROUND(SUM(profit),0) AS profit, ROUND(SUM(sales),0) AS sales
FROM orders GROUP BY region, sub_category
HAVING SUM(profit) < 0
ORDER BY profit LIMIT 10;

-- Q7. Region and segment performance
SELECT region, segment, ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit,
       ROUND(100.0*SUM(profit)/SUM(sales),1) AS margin_pct
FROM orders GROUP BY region, segment ORDER BY region, profit DESC;

-- Q8. Top 10 customers by sales and their share of total (window SUM)
SELECT customer_name, ROUND(SUM(sales),0) AS sales, ROUND(SUM(profit),0) AS profit,
       ROUND(100.0*SUM(sales)/SUM(SUM(sales)) OVER (),2) AS pct_of_total_sales
FROM orders GROUP BY customer_id, customer_name
ORDER BY SUM(sales) DESC LIMIT 10;

-- Q9. Customer retention: share of each year's customers who also bought the year before
WITH cy AS (SELECT DISTINCT customer_id, SUBSTR(order_date,1,4) AS yr FROM orders)
SELECT cur.yr,
       COUNT(*) AS customers,
       SUM(prev.customer_id IS NOT NULL) AS returning_customers,
       CASE WHEN cur.yr = (SELECT MIN(yr) FROM cy) THEN NULL   -- no prior year to compare
            ELSE ROUND(100.0*SUM(prev.customer_id IS NOT NULL)/COUNT(*),1) END AS retention_pct
FROM cy cur LEFT JOIN cy prev
  ON prev.customer_id = cur.customer_id AND CAST(prev.yr AS INT) = CAST(cur.yr AS INT) - 1
GROUP BY cur.yr ORDER BY cur.yr;

-- Q10. Shipping: average days to ship by ship mode
SELECT ship_mode, COUNT(DISTINCT order_id) AS orders,
       ROUND(AVG(JULIANDAY(ship_date) - JULIANDAY(order_date)),1) AS avg_days_to_ship
FROM orders GROUP BY ship_mode ORDER BY avg_days_to_ship;

-- Q11. Top 3 products by profit within each category (ROW_NUMBER)
WITH p AS (
  SELECT category, product_name, SUM(profit) AS profit,
         ROW_NUMBER() OVER (PARTITION BY category ORDER BY SUM(profit) DESC) AS rn
  FROM orders GROUP BY category, product_name)
SELECT category, product_name, ROUND(profit,0) AS profit FROM p WHERE rn <= 3 ORDER BY category, rn;

