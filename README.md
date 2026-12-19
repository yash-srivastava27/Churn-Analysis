# Telecom Customer Churn and Retention Analysis

An end-to-end descriptive analytics case study using Python, Pandas, SQL (PostgreSQL-compatible), SciPy, and Power BI-ready outputs. Identify customer segments associated with churn, quantify snapshot billing exposure, and provide an actionable, transparent retention contact list. **No machine-learning prediction is used in the current workflow.**

## Results from the IBM sample

| KPI | Value |
|---|---:|
| Customers | 7,043 |
| Churned | 1,869 |
| Retained | 5,174 |
| Churn rate | 26.54% |
| Retained customer share | 73.46% |
| Total monthly charges | 456,116.60 |
| Active monthly charges | 316,985.75 |
| Monthly charges of churned customers | 139,130.85 |
| Churn-associated charge share | 30.50% |
| Active customer average monthly charge (ARPU proxy) | 61.27 |
| High-priority active customers | 970 |
| High-priority, high-value active customers | 51 |

All charge figures are snapshot billing proxies, not audited losses, future revenue or a verified MRR series. See [calculated KPIs](reports/kpis.json) and [business insights](reports/business_insights.md).

## Data source and quality

The 7,043 × 21 public IBM Telco Customer Churn **fictional** company sample replaces the legacy custom synthetic dataset. Source: [IBM-Labs repository](https://github.com/IBM-Labs/telco-customer-churn-on-icp4d/blob/master/data/Telco-Customer-Churn.csv). See [provenance and checksum](data/README.md).

- 0 exact duplicates; 7,043 unique IDs.
- 11 blank TotalCharges records with tenure zero were set to 0; no remaining missing values.
- The IQR check flags 0 monthly-charge outliers; no billing values were capped.
- Schema, valid category values, nonnegative amounts, ID uniqueness and service consistency are checked.
- 12 descriptive fields generated, including churn flag, tenure segments, add-ons, autopay, spending bands and contact priority.
- High priority = active, month-to-month, tenure at most 12 months. This is a selected business rule, not a validated churn probability.

## Workflow

Raw IBM CSV → validated base data → descriptive feature engineering → EDA and statistics → SQL business queries → billing and retention recommendations → Power BI dataset and DAX measures → dashboard built by the user.

## Quick start

Use Python 3.11 or 3.12 and run commands from project root:

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
python -m pip install -r requirements.txt
python -m src.run_pipeline
python -m unittest discover -s tests -v
```

The raw dataset is included, so the analysis works offline after dependencies are installed. Run `python -m jupyter notebook` then open the notebooks. The pipeline produces all reports, charts and a Power BI CSV without training ML. Exact tested library versions are recorded in reports/environment.txt.

## Repository structure

```text
data/raw/telco_churn.csv             Original IBM CSV
data/processed/                     Clean and enriched datasets
src/data_cleaning.py                 Validation and cleaning
src/feature_engineering.py           Descriptive rules
src/analysis.py                      KPIs, statistics, plots, insights
src/sql_snapshot.py                  Offline execution of SQL queries
src/run_pipeline.py                  End-to-end entrypoint
notebooks/                          EDA and statistical walkthroughs
sql/                                PostgreSQL schema, checks, 20 business queries
powerbi/                            Import CSV, 20 DAX measures, theme, setup guide
images/eda/                         Nine actual charts
reports/                            KPIs, statistics, test log, SQL query results
tests/                              Automated Python and SQL reconciliation tests
```

## SQL analytics

The 20 queries demonstrate aggregation, conditional expressions, CTEs, window functions, CROSS JOIN, HAVING, customer ranking, subgroup churn and billing proxies. Follow [PostgreSQL import steps](sql/README.md). The schema and queries have been executed offline in SQLite; a PostgreSQL server was not available for independent native execution. Expected results are in reports/sql_results/.

## Visual insights

![Customer distribution](images/eda/01_churn_distribution.png)

![Churn drivers](images/eda/02_churn_drivers.png)

![Contract and tenure](images/eda/04_contract_tenure_heatmap.png)

![Billing exposure by contract](images/eda/07_billing_exposure.png)

- Month-to-month customers: 42.71% churn vs two-year: 2.83%.
- First 12 months: 47.44% churn vs 49+ months: 9.51%.
- Fiber-optic customers: 41.89%; electronic-check customers: 45.29%.
- Contract has the strongest measured categorical association among the tested variables (Cramer's V 0.410).
- High-priority contact list contains 970 active customers; 51 are High Value.

## Statistical analysis

Pearson chi-square tests for categorical features, Cramer's V effect size, Welch t-tests and Mann–Whitney U for numeric features, and Bonferroni correction within test families. Expected counts are included for assumption checks. Results do not establish causation.

## Power BI

See [Power BI step-by-step guide](powerbi/README.md). Import the supplied CSV, create 20 DAX measures, apply theme, then construct Executive Overview, Churn Drivers, Revenue and Retention pages. Verify KPI values and save the .pbix locally. No .pbix or fake dashboard screenshot is provided.

## Retention recommendations

Test voluntary annual-plan incentives, improve onboarding, investigate fiber service quality and payment experience, offer opt-in support/security trials, and prioritize the rule-based active contact list. Randomized tests should validate incremental retention, margins and customer experience.

## Limitations

- Public fictional customer snapshot, no real company validation.
- No dates or transaction histories, so no monthly/annual trends or realized churn revenue/lifetime-value forecasts.
- Statistical associations are not causal; correlated internet add-ons and contracts can confound comparisons.
- Retention priority rule is transparent but not a prediction or experimentally validated treatment-selection policy.
- Power BI report construction and native PostgreSQL import remain user-side steps.

Dataset references and attribution in data/README.md. See CHANGELOG.md for the transition from the earlier project.
