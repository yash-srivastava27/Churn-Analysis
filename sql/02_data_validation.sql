-- Run after import. Every error count should be zero.
SELECT COUNT(*) AS rows_loaded,
       COUNT(DISTINCT customer_id) AS unique_customers,
       SUM(churn_flag) AS churned_customers
FROM customers;

SELECT customer_id, COUNT(*) AS occurrences
FROM customers GROUP BY customer_id HAVING COUNT(*) > 1;

SELECT COUNT(*) AS invalid_churn_flags
FROM customers
WHERE (churn = 'Yes' AND churn_flag <> 1)
   OR (churn = 'No' AND churn_flag <> 0);

SELECT COUNT(*) AS invalid_priority_rules
FROM customers
WHERE retention_priority <> CASE
  WHEN churn = 'Yes' THEN 'Not Eligible'
  WHEN contract = 'Month-to-month' AND tenure <= 12 THEN 'High Priority'
  ELSE 'Standard' END;
