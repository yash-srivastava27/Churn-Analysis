-- PostgreSQL schema, in exact order of data/processed/customers_cleaned.csv.
-- Create/connect to churn_analysis database first. Run once in a new database.
CREATE TABLE customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    gender VARCHAR(20) NOT NULL,
    senior_citizen INTEGER NOT NULL CHECK (senior_citizen IN (0,1)),
    partner VARCHAR(10) NOT NULL,
    dependents VARCHAR(10) NOT NULL,
    tenure INTEGER NOT NULL CHECK (tenure >= 0),
    phone_service VARCHAR(30) NOT NULL,
    multiple_lines VARCHAR(30) NOT NULL,
    internet_service VARCHAR(30) NOT NULL,
    online_security VARCHAR(30) NOT NULL,
    online_backup VARCHAR(30) NOT NULL,
    device_protection VARCHAR(30) NOT NULL,
    tech_support VARCHAR(30) NOT NULL,
    streaming_tv VARCHAR(30) NOT NULL,
    streaming_movies VARCHAR(30) NOT NULL,
    contract VARCHAR(30) NOT NULL,
    paperless_billing VARCHAR(10) NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    monthly_charges NUMERIC(12,2) NOT NULL CHECK (monthly_charges >= 0),
    total_charges NUMERIC(14,2) NOT NULL CHECK (total_charges >= 0),
    churn VARCHAR(10) NOT NULL CHECK (churn IN ('Yes','No')),
    churn_flag INTEGER NOT NULL CHECK (churn_flag IN (0,1)),
    tenure_group VARCHAR(30) NOT NULL,
    tenure_sort INTEGER NOT NULL CHECK (tenure_sort BETWEEN 1 AND 4),
    addon_count INTEGER NOT NULL CHECK (addon_count BETWEEN 0 AND 6),
    has_protection_service INTEGER NOT NULL CHECK (has_protection_service IN (0,1)),
    autopay INTEGER NOT NULL CHECK (autopay IN (0,1)),
    avg_monthly_spend NUMERIC(14,2) NOT NULL,
    charges_per_addon_proxy NUMERIC(14,2) NOT NULL,
    value_segment VARCHAR(30) NOT NULL CHECK (value_segment IN ('Low Value','Medium Value','High Value')),
    retention_priority VARCHAR(30) NOT NULL CHECK (retention_priority IN ('Not Eligible','Standard','High Priority')),
    monthly_charge_band VARCHAR(30) NOT NULL,
    charge_band_sort INTEGER NOT NULL CHECK (charge_band_sort BETWEEN 1 AND 4),
    CHECK ((churn = 'Yes' AND churn_flag = 1) OR (churn = 'No' AND churn_flag = 0)),
    CHECK ((churn = 'Yes' AND retention_priority = 'Not Eligible')
         OR (churn = 'No' AND retention_priority <> 'Not Eligible'))
);
CREATE INDEX idx_customers_contract ON customers(contract);
CREATE INDEX idx_customers_priority ON customers(retention_priority);
