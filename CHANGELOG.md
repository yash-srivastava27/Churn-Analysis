# Analytics-focused revision

- Replaced generated sample with checksum-verified IBM public sample (7,043 rows, 21 source fields).
- Preserved the original uploaded ZIP separately without modification; the updated deliverable excludes legacy models, synthetic data and outputs.
- Separated cleaning, deterministic feature engineering, descriptive analytics, SQL and pipeline entrypoint. Added reproducible source validation and quality report.
- Changed automatic outlier capping to investigation-only.
- Added 12 features, including rule-based active retention contact list and percentile value segments.
- Implemented 20 PostgreSQL-compatible queries plus table constraints and validation SQL; ran all 20 with SQLite and reconciled key metrics against Pandas.
- Rebuilt EDA/statistics for IBM dataset, added nine charts and Bonferroni-corrected tests, effect sizes, business insight report and contact list.
- Added two ordered notebooks, tests, environment details, requirements, setup instructions.
- Replaced model-based DAX and risk forecast with 20 descriptive measures, actual snapshot data and a three-page Power BI build guide.
- Not included: new ML, a trained model in the active pipeline, native PostgreSQL server validation, a completed .pbix or Power BI screenshots.
