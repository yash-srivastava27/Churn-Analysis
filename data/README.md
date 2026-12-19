# Dataset provenance

The raw file is the public **IBM Telco Customer Churn sample**, a fictional telecom company snapshot, not a private real-world customer extract. Each row is a customer; Churn indicates whether they left within the last month. No time-series data or future prediction horizon is provided.

- Source: https://github.com/IBM-Labs/telco-customer-churn-on-icp4d/blob/master/data/Telco-Customer-Churn.csv
- Raw download: https://raw.githubusercontent.com/IBM-Labs/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv
- Alternate listing: https://www.kaggle.com/datasets/blastchar/telco-customer-churn
- IBM documentation: https://www.ibm.com/docs/en/cognos-analytics/12.1.x?topic=samples-telco-customer-churn
- Source file SHA-256: 16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91
- Source Git blob: 3de7a612d1609f25f21a455bda77948729369002
- Retrieved from IBM-Labs on 2026-12-18; 7,043 data rows, 21 columns.

The source file is preserved byte-for-byte in raw/telco_churn.csv. Review upstream dataset terms before any redistribution outside educational/portfolio use. If replacing the CSV, use the exact 21-column IBM format; regenerate every output and review the quality report.

Processed files:
- customers_base.csv: validated original 21 fields, standardized names.
- customers_cleaned.csv: base + 12 descriptive features (33 fields).
- powerbi/churn_powerbi_data.csv: byte-identical copy for dashboard import.

The earlier project ZIP remains untouched, outside this updated deliverable. No legacy model or synthetic dataset is used or bundled.
