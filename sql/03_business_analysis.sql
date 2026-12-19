-- Twenty business queries, in order from basic to advanced.
-- Run each independently; rates are percentages, not fractions.
-- Monthly-charge measures are snapshot proxies, not audited revenue flows.

-- Q01 | Executive customer metrics
SELECT COUNT(*) AS total_customers,
       SUM(churn_flag) AS churned_customers,
       SUM(1-churn_flag) AS retained_customers,
       ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct
FROM customers;

-- Q02 | Contract-wise churn
SELECT contract, COUNT(*) AS customers, SUM(churn_flag) AS churned,
       ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct
FROM customers GROUP BY contract ORDER BY churn_rate_pct DESC, contract;

-- Q03 | Tenure-wise churn
SELECT tenure_group, COUNT(*) AS customers, SUM(churn_flag) AS churned,
       ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct
FROM customers GROUP BY tenure_group, tenure_sort ORDER BY tenure_sort;

-- Q04 | Internet service
SELECT internet_service, COUNT(*) AS customers, SUM(churn_flag) AS churned,
       ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct
FROM customers GROUP BY internet_service ORDER BY churn_rate_pct DESC;

-- Q05 | Payment method
SELECT payment_method, COUNT(*) AS customers, SUM(churn_flag) AS churned,
       ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct
FROM customers GROUP BY payment_method ORDER BY churn_rate_pct DESC;

-- Q06 | Demographic analysis
SELECT gender, senior_citizen, COUNT(*) AS customers, SUM(churn_flag) AS churned,
       ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct
FROM customers GROUP BY gender, senior_citizen ORDER BY gender, senior_citizen;

-- Q07 | Technical support
SELECT tech_support, COUNT(*) AS customers, SUM(churn_flag) AS churned,
       ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct
FROM customers GROUP BY tech_support ORDER BY churn_rate_pct DESC;

-- Q08 | Online security and backup
SELECT online_security, online_backup, COUNT(*) AS customers, SUM(churn_flag) AS churned,
       ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct
FROM customers GROUP BY online_security, online_backup
HAVING COUNT(*) >= 30 ORDER BY churn_rate_pct DESC;

-- Q09 | Autopay versus other payment methods
SELECT CASE WHEN autopay=1 THEN 'Automatic' ELSE 'Other' END AS payment_group,
       COUNT(*) AS customers, SUM(churn_flag) AS churned,
       ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct
FROM customers GROUP BY autopay ORDER BY churn_rate_pct DESC;

-- Q10 | Billing snapshot metrics
SELECT ROUND(SUM(monthly_charges),2) AS total_monthly_charges,
       ROUND(SUM(CASE WHEN churn_flag=0 THEN monthly_charges ELSE 0 END),2) AS active_monthly_charges,
       ROUND(SUM(CASE WHEN churn_flag=1 THEN monthly_charges ELSE 0 END),2) AS churned_monthly_charges,
       ROUND(100.0*SUM(CASE WHEN churn_flag=1 THEN monthly_charges ELSE 0 END)/
             NULLIF(SUM(monthly_charges),0),2) AS churn_revenue_share_pct
FROM customers;

-- Q11 | Billing exposure and ARPU by contract
SELECT contract,
       ROUND(SUM(monthly_charges),2) AS monthly_charges,
       ROUND(SUM(CASE WHEN churn_flag=1 THEN monthly_charges ELSE 0 END),2) AS churned_monthly_charges,
       ROUND(SUM(CASE WHEN churn_flag=0 THEN monthly_charges ELSE 0 END)/
             NULLIF(SUM(1-churn_flag),0),2) AS active_arpu
FROM customers GROUP BY contract ORDER BY churned_monthly_charges DESC;

-- Q12 | Active customer ARPU
SELECT COUNT(*) AS active_customers,
       ROUND(AVG(monthly_charges),2) AS active_arpu,
       ROUND(AVG(tenure),2) AS avg_active_tenure
FROM customers WHERE churn_flag=0;

-- Q13 | Value segmentation
SELECT value_segment, COUNT(*) AS customers, SUM(churn_flag) AS churned,
       ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct,
       ROUND(SUM(monthly_charges),2) AS monthly_charges
FROM customers GROUP BY value_segment ORDER BY monthly_charges DESC;

-- Q14 | Priority segment overview
SELECT retention_priority, COUNT(*) AS customers,
       ROUND(SUM(monthly_charges),2) AS monthly_charges
FROM customers GROUP BY retention_priority ORDER BY customers DESC;

-- Q15 | Retention target list, most valuable first
SELECT customer_id, contract, tenure, monthly_charges, value_segment
FROM customers WHERE retention_priority='High Priority'
ORDER BY monthly_charges DESC, customer_id;

-- Q16 | Top 10 active customers (CTE and window rank)
WITH ranked AS (
    SELECT customer_id, contract, tenure, monthly_charges,
           ROW_NUMBER() OVER (ORDER BY monthly_charges DESC, customer_id) AS customer_rank
    FROM customers WHERE churn_flag=0
)
SELECT * FROM ranked WHERE customer_rank<=10 ORDER BY customer_rank;

-- Q17 | Contract contribution to all churners (window aggregate)
SELECT contract, SUM(churn_flag) AS churned,
       ROUND(100.0*SUM(churn_flag)/NULLIF(SUM(SUM(churn_flag)) OVER (),0),2)
           AS churn_contribution_pct
FROM customers GROUP BY contract ORDER BY churn_contribution_pct DESC;

-- Q18 | Contract vs overall rate benchmark (CTE, CROSS JOIN, HAVING)
WITH overall AS (SELECT AVG(churn_flag) AS overall_rate FROM customers)
SELECT c.contract, COUNT(*) AS customers,
       ROUND(100.0*AVG(c.churn_flag),2) AS segment_rate_pct,
       ROUND(100.0*o.overall_rate,2) AS overall_rate_pct,
       ROUND(100.0*(AVG(c.churn_flag)-o.overall_rate),2) AS difference_pp
FROM customers c CROSS JOIN overall o
GROUP BY c.contract, o.overall_rate HAVING COUNT(*)>=50
ORDER BY difference_pp DESC;

-- Q19 | Contract x tenure matrix (multi-column grouping)
SELECT contract, tenure_group, COUNT(*) AS customers, SUM(churn_flag) AS churned,
       ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct
FROM customers GROUP BY contract, tenure_group, tenure_sort
ORDER BY contract, tenure_sort;

-- Q20 | Top service-count segment within each internet service (rank over CTE)
WITH service_summary AS (
    SELECT internet_service, addon_count, COUNT(*) AS customers,
           SUM(churn_flag) AS churned, ROUND(100.0*AVG(churn_flag),2) AS churn_rate_pct
    FROM customers GROUP BY internet_service, addon_count HAVING COUNT(*)>=30
), ranked AS (
    SELECT *, DENSE_RANK() OVER (
        PARTITION BY internet_service ORDER BY churn_rate_pct DESC
    ) AS churn_rank
    FROM service_summary
)
SELECT * FROM ranked WHERE churn_rank=1 ORDER BY internet_service, addon_count;
