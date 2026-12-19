"""Read the original source CSV and validate a single customer snapshot."""
from pathlib import Path
import hashlib
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/telco_churn.csv"
CLEAN = ROOT / "data/processed/customers_base.csv"
REPORT = ROOT / "reports/data_quality_report.json"
EXPECTED_SHA256 = "16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91"
RENAME = {
    "customerID": "customer_id", "gender": "gender", "SeniorCitizen": "senior_citizen",
    "Partner": "partner", "Dependents": "dependents", "tenure": "tenure",
    "PhoneService": "phone_service", "MultipleLines": "multiple_lines",
    "InternetService": "internet_service", "OnlineSecurity": "online_security",
    "OnlineBackup": "online_backup", "DeviceProtection": "device_protection",
    "TechSupport": "tech_support", "StreamingTV": "streaming_tv",
    "StreamingMovies": "streaming_movies", "Contract": "contract",
    "PaperlessBilling": "paperless_billing", "PaymentMethod": "payment_method",
    "MonthlyCharges": "monthly_charges", "TotalCharges": "total_charges", "Churn": "churn",
}
BASE_COLUMNS = list(RENAME.values())
ADDONS = ["online_security", "online_backup", "device_protection", "tech_support",
          "streaming_tv", "streaming_movies"]
NUMERIC = ["senior_citizen", "tenure", "monthly_charges", "total_charges"]
DOMAINS = {
    "gender": {"Female", "Male", "Unknown"},
    **{c: {"Yes", "No"} for c in ["partner", "dependents", "phone_service",
                                     "paperless_billing", "churn"]},
    "multiple_lines": {"Yes", "No", "No phone service"},
    "internet_service": {"DSL", "Fiber optic", "No"},
    **{c: {"Yes", "No", "No internet service"} for c in ADDONS},
    "contract": {"Month-to-month", "One year", "Two year"},
    "payment_method": {"Electronic check", "Mailed check", "Bank transfer (automatic)",
                       "Credit card (automatic)", "Unknown"},
}


def clean_data(raw: pd.DataFrame):
    """Return a validated frame and a transparent data-quality report.

    Exact duplicate rows are removed; conflicting IDs and invalid values fail fast.
    A blank cumulative bill may be 0 only for a zero-tenure customer.
    Numeric IQR anomalies are flagged, not overwritten.
    """
    missing_cols = set(RENAME) - set(raw.columns)
    unexpected = set(raw.columns) - set(RENAME)
    if missing_cols or unexpected:
        raise ValueError(f"Schema mismatch: missing={sorted(missing_cols)}, extra={sorted(unexpected)}")
    df = raw.rename(columns=RENAME)[BASE_COLUMNS].copy()
    raw_rows = len(df)
    for c in set(BASE_COLUMNS) - set(NUMERIC):
        df[c] = df[c].astype("string").str.strip().replace("", pd.NA)
    # Normalize spaces in numeric columns before checking exact duplicate records.
    for c in NUMERIC:
        df[c] = df[c].astype("string").str.strip().replace("", pd.NA)
    duplicates = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    if df["customer_id"].isna().any() or df["customer_id"].duplicated().any():
        raise ValueError("Missing or conflicting customer ID")
    missing_before = {c: int(v) for c, v in df.isna().sum().items() if v}
    for c in NUMERIC:
        raw_col = df[c]
        converted = pd.to_numeric(raw_col, errors="coerce")
        if (raw_col.notna() & converted.isna()).any():
            raise ValueError(f"Non-numeric value in {c}")
        df[c] = converted
    zero_tenure_missing = df["tenure"].eq(0) & df["total_charges"].isna()
    filled_bills = int(zero_tenure_missing.sum())
    df.loc[zero_tenure_missing, "total_charges"] = 0.0
    for c in ["gender", "payment_method"]:
        df[c] = df[c].fillna("Unknown")
    if df.isna().any().any():
        raise ValueError(f"Unresolved missing values: {df.isna().sum().loc[lambda s:s>0].to_dict()}")
    for c in NUMERIC:
        if not df[c].map(lambda x: float("-inf") < x < float("inf")).all():
            raise ValueError(f"Non-finite numeric values in {c}")
    if not df["senior_citizen"].isin([0, 1]).all():
        raise ValueError("Senior citizen must be 0 or 1")
    if not (df["tenure"].ge(0) & df["tenure"].mod(1).eq(0)).all():
        raise ValueError("Tenure must be a nonnegative whole number")
    if not df[["monthly_charges", "total_charges"]].ge(0).all().all():
        raise ValueError("Billing values cannot be negative")
    for c, allowed in DOMAINS.items():
        if not df[c].isin(allowed).all():
            raise ValueError(f"Invalid {c}: {df.loc[~df[c].isin(allowed), c].unique()}")
    # In the IBM sample, lack of internet implies the dedicated no-service category.
    no_net = df["internet_service"].eq("No")
    for c in ADDONS:
        if not df[c].eq("No internet service").eq(no_net).all():
            raise ValueError(f"Inconsistent internet service and {c}")
    if not df["multiple_lines"].eq("No phone service").eq(df["phone_service"].eq("No")).all():
        raise ValueError("Inconsistent phone service and multiple lines")
    df[["senior_citizen", "tenure"]] = df[["senior_citizen", "tenure"]].astype(int)
    df[["monthly_charges", "total_charges"]] = df[["monthly_charges", "total_charges"]].astype(float)
    q1, q3 = df["monthly_charges"].quantile([.25, .75])
    iqr = q3-q1
    lo, hi = q1-1.5*iqr, q3+1.5*iqr
    report = {
        "raw_rows": raw_rows, "raw_columns": len(raw.columns),
        "exact_duplicates_removed": duplicates, "cleaned_rows": len(df),
        "unique_customers": int(df.customer_id.nunique()),
        "missing_values_before_imputation": missing_before,
        "zero_tenure_blank_total_charges_set_to_zero": filled_bills,
        "remaining_missing_values": int(df.isna().sum().sum()),
        "monthly_charges_iqr": {"q1": float(q1), "q3": float(q3),
            "lower_fence": round(float(lo), 4), "upper_fence": round(float(hi), 4),
            "flagged_count": int((df.monthly_charges.lt(lo) | df.monthly_charges.gt(hi)).sum()),
            "treatment": "Investigate only; no valid bills changed."},
        "data_grain": "one row per customer snapshot",
    }
    return df, report


def run(source=RAW):
    source = Path(source)
    if not source.exists():
        raise FileNotFoundError("Download the IBM sample using data/README.md")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    raw = pd.read_csv(source)
    df, report = clean_data(raw)
    report.update({"source_file": source.name, "sha256": digest,
                   "matches_ibm_source": digest == EXPECTED_SHA256})
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False)
    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Cleaned {report['cleaned_rows']:,} rows; {report['remaining_missing_values']} missing values.")
    return df, report

if __name__ == "__main__":
    run()
