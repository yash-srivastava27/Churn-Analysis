"""Deterministic, descriptive customer features. No churn prediction."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from src.data_cleaning import ROOT, CLEAN, BASE_COLUMNS, ADDONS

OUTPUT = ROOT / "data/processed/customers_cleaned.csv"
POWERBI = ROOT / "powerbi/churn_powerbi_data.csv"
META = ROOT / "reports/segmentation_rules.json"
FEATURES = ["churn_flag", "tenure_group", "tenure_sort", "addon_count",
            "has_protection_service", "autopay", "avg_monthly_spend",
            "charges_per_addon_proxy", "value_segment", "retention_priority",
            "monthly_charge_band", "charge_band_sort"]
OUTPUT_COLUMNS = BASE_COLUMNS + FEATURES
TENURE_LABELS = ["0-12 months", "13-24 months", "25-48 months", "49+ months"]
CHARGE_LABELS = ["0-35", ">35-60", ">60-85", ">85"]

def engineer(base):
    df = base.copy()
    df["churn_flag"] = df["churn"].eq("Yes").astype(int)
    df["tenure_group"] = pd.cut(df.tenure, [-1, 12, 24, 48, np.inf], labels=TENURE_LABELS)
    df["tenure_sort"] = df.tenure_group.cat.codes.astype(int) + 1
    df["addon_count"] = df[ADDONS].eq("Yes").sum(axis=1).astype(int)
    df["has_protection_service"] = (
        df.online_security.eq("Yes") | df.tech_support.eq("Yes")).astype(int)
    df["autopay"] = df.payment_method.str.contains("automatic", case=False, na=False).astype(int)
    # No historic bill when tenure=0: substitute the current plan charge.
    df["avg_monthly_spend"] = (df.total_charges / df.tenure.replace(0, np.nan)).fillna(df.monthly_charges).round(2)
    df["charges_per_addon_proxy"] = (df.monthly_charges / (df.addon_count + 1)).round(2)
    q25, q75 = df.monthly_charges.quantile([.25, .75])
    df["value_segment"] = "Medium Value"
    df.loc[df.monthly_charges.le(q25), "value_segment"] = "Low Value"
    df.loc[df.monthly_charges.ge(q75), "value_segment"] = "High Value"
    # Explicit criteria selected for a transparent contact list, not an estimated probability.
    active = df.churn.eq("No")
    priority = active & df.contract.eq("Month-to-month") & df.tenure.le(12)
    df["retention_priority"] = np.select(
        [~active, priority], ["Not Eligible", "High Priority"], default="Standard")
    df["monthly_charge_band"] = pd.cut(df.monthly_charges, [-1, 35, 60, 85, np.inf], labels=CHARGE_LABELS)
    df["charge_band_sort"] = df.monthly_charge_band.cat.codes.astype(int) + 1
    if df[OUTPUT_COLUMNS].isna().any().any():
        raise ValueError("Feature engineering produced nulls")
    rules = {"value_q25": float(q25), "value_q75": float(q75),
        "value_rule": "Low <= Q25; High >= Q75; Medium otherwise; High wins ties.",
        "high_priority_rule": "Churn=No AND Contract=Month-to-month AND tenure<=12.",
        "tenure_group_order": TENURE_LABELS, "charge_band_order": CHARGE_LABELS,
        "retention_priority_is_prediction": False}
    return df[OUTPUT_COLUMNS], rules

def run(base=None):
    base = pd.read_csv(CLEAN) if base is None else base
    df, rules = engineer(base)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    POWERBI.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT, index=False, float_format="%.2f")
    # Same canonical export, kept in Power BI folder for a simple local import.
    POWERBI.write_bytes(OUTPUT.read_bytes())
    META.write_text(json.dumps(rules, indent=2), encoding="utf-8")
    print(f"Exported {len(df):,} customers, {len(df.columns)} fields.")
    return df, rules

if __name__ == "__main__":
    run()
