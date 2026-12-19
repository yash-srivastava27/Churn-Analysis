# PostgreSQL setup and SQL queries

1. Install PostgreSQL and pgAdmin. In pgAdmin connect to your local server; create database `churn_analysis` (Databases > Create > Database).
2. Open Query Tool on that database; run the entire `01_create_table.sql` once.
3. Expand Schemas > public > Tables > customers. Right-click > Import/Export Data, choose Import. Pick `data/processed/customers_cleaned.csv`, Format CSV, Header Yes, Encoding UTF8, comma delimiter, quote double-quote. Keep all columns in schema order. Click OK.
4. Run `02_data_validation.sql`. Compare row count, unique IDs and churn count to reports/kpis.json; invalid row counts should be zero.
5. Run queries in `03_business_analysis.sql` one at a time. The exported results are in reports/sql_results/q01.csv through q20.csv.
6. For a repeat import into this local practice database, explicitly clear the table first with `TRUNCATE customers;` or create a fresh database. Do not use TRUNCATE on production data.

Alternative command-line import from project root (replace username if necessary):
```bash
psql -U postgres -d churn_analysis -f sql/01_create_table.sql
psql -U postgres -d churn_analysis -c "\copy customers FROM 'data/processed/customers_cleaned.csv' CSV HEADER"
psql -U postgres -d churn_analysis -f sql/02_data_validation.sql
psql -U postgres -d churn_analysis -f sql/03_business_analysis.sql
```

These queries use PostgreSQL-compatible standard SQL. The offline test harness executes the same schema and 20 business queries using Python's SQLite engine (no PostgreSQL server in the build environment). On your local PostgreSQL installation, run validation and compare outputs; monetary rounding from decimal NUMERIC can differ by 0.01 on exact half-cent ties. Indexes are included on contract and priority for demonstration; this small dataset does not require tuning.

Definitions: churn rate = churned customers / all customers in the selected snapshot segment. Churn contribution = segment churners / all churners. Active ARPU is average monthly charge for customers with churn=No. All billing KPIs are snapshot proxies. No future churn prediction or revenue forecast is made.
