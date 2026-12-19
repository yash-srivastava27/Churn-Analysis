# Business insights and retention recommendations

Source: IBM Telco Customer Churn fictional company sample; one customer snapshot.
All numbers below are calculated from the current processed dataset. Findings are associations, not causal estimates.

Overall: **7,043 customers**, 1,869 churned (26.54%), 5,174 retained. Churned customers' monthly charges total 139,130.85 (billing exposure proxy, not audited loss).

## Contract
Month-to-month: 42.71% churn (1,655/3,875); Two year: 2.83% (48/1,695).
Cramer's V = 0.410; Bonferroni-adjusted p = 8.79e-257.
Recommendation: Test voluntary annual-plan incentives; compare incremental retention and margin.

## Tenure Group
0-12 months: 47.44% churn (1,037/2,186); 49+ months: 9.51% (213/2,239).
Cramer's V = 0.349; Bonferroni-adjusted p = 4.42e-184.
Recommendation: Test proactive onboarding and follow-up for early-tenure accounts.

## Internet Service
Fiber optic: 41.89% churn (1,297/3,096); No: 7.40% (113/1,526).
Cramer's V = 0.322; Bonferroni-adjusted p = 1.44e-158.
Recommendation: Investigate price, outages, and service satisfaction before testing targeted fixes.

## Payment Method
Electronic check: 45.29% churn (1,071/2,365); Credit card (automatic): 15.24% (232/1,522).
Cramer's V = 0.303; Bonferroni-adjusted p = 5.52e-139.
Recommendation: Test convenient payment options and opt-in automatic payment.

## Tech Support
No: 41.64% churn (1,446/3,473); No internet service: 7.40% (113/1,526).
Cramer's V = 0.343; Bonferroni-adjusted p = 2.16e-179.
Recommendation: Evaluate whether better access to support improves retention.

## Online Security
No: 41.77% churn (1,461/3,498); No internet service: 7.40% (113/1,526).
Cramer's V = 0.347; Bonferroni-adjusted p = 3.99e-184.
Recommendation: Test an optional security service trial rather than asserting a causal benefit.

## Retention contact list
970 active month-to-month customers with tenure <=12 months qualify under the transparent rule. Of them, 51 are High Value; total monthly charges for the full priority list are 47,785.05. These are not model probabilities or expected losses.

## Measure business impact
Randomly allocate eligible customers to treatment and control, define a future retention window, compare absolute churn reduction, incremental margin net of offer costs, and customer experience. No intervention results exist in this sample.

## Limitations
- The sample is fictional; patterns cannot be generalized directly to a live company.
- Churn is observed for the last month, not a time-series. Do not draw trend, MoM or YoY charts.
- Associations may be confounded. Statistical significance is not causal evidence.
- Billing values are snapshot charge proxies. There is no cancellation transaction history, verified MRR, or realized revenue loss.
- The retention rule is a descriptive operational heuristic, not a validated predictive model.
