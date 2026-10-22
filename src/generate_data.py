"""
generate_data.py
----------------
Creates a SYNTHETIC telecom customer churn dataset (same columns as the public IBM / Kaggle
"Telco Customer Churn" dataset) so the whole project runs without downloading anything.

It is NOT real customer data. Churn is generated from a logistic relationship with contract type,
tenure, internet service, monthly charges, payment method etc., plus noise, and a few data-quality
problems (blank TotalCharges, outliers) are added on purpose so the cleaning step has real work to do.

TIP: To use the real dataset instead, download "WA_Fn-UseC_-Telco-Customer-Churn.csv" from Kaggle,
save it as data/telco_churn_raw.csv and skip this script - everything else works unchanged.

Run from the project root:  python src/generate_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 7043
OUT = Path(__file__).resolve().parents[1] / "data" / "telco_churn_raw.csv"


def pick(options, probs, n=N):
    return rng.choice(options, n, p=probs)


df = pd.DataFrame({"customerID": [f"{rng.integers(1000, 9999)}-{''.join(rng.choice(list('ABCDEFGHJKLMNPQRSTUVWXYZ'), 5))}" for _ in range(N)]})
df["customerID"] = df["customerID"] + "-" + np.arange(N).astype(str)  # guarantee uniqueness
df["gender"] = pick(["Male", "Female"], [0.505, 0.495])
df["SeniorCitizen"] = pick([0, 1], [0.84, 0.16])
df["Partner"] = pick(["Yes", "No"], [0.48, 0.52])
df["Dependents"] = np.where(df["Partner"].eq("Yes"), pick(["Yes", "No"], [0.4, 0.6]), pick(["Yes", "No"], [0.12, 0.88]))

# ---- account info ----
df["Contract"] = pick(["Month-to-month", "One year", "Two year"], [0.55, 0.21, 0.24])
base_tenure = rng.gamma(shape=2.2, scale=14, size=N)
tenure = np.where(df["Contract"].eq("Month-to-month"), base_tenure * 0.65,
                  np.where(df["Contract"].eq("One year"), base_tenure * 1.15, base_tenure * 1.55))
df["tenure"] = np.clip(tenure.round(), 0, 72).astype(int)
df["PaperlessBilling"] = pick(["Yes", "No"], [0.59, 0.41])
df["PaymentMethod"] = pick(["Electronic check", "Mailed check", "Bank transfer (automatic)", "Credit card (automatic)"],
                           [0.34, 0.23, 0.22, 0.21])

# ---- services ----
df["PhoneService"] = pick(["Yes", "No"], [0.90, 0.10])
df["MultipleLines"] = np.where(df["PhoneService"].eq("No"), "No phone service", pick(["Yes", "No"], [0.47, 0.53]))
df["InternetService"] = pick(["Fiber optic", "DSL", "No"], [0.44, 0.34, 0.22])
net = df["InternetService"].ne("No")
for col, p_yes in [("OnlineSecurity", 0.29), ("OnlineBackup", 0.35), ("DeviceProtection", 0.34),
                   ("TechSupport", 0.29), ("StreamingTV", 0.49), ("StreamingMovies", 0.50)]:
    df[col] = np.where(net, pick(["Yes", "No"], [p_yes, 1 - p_yes]), "No internet service")

# ---- charges ----
monthly = 20 + np.where(df["PhoneService"].eq("Yes"), 0, -5).astype(float)
monthly += np.where(df["InternetService"].eq("DSL"), 25, np.where(df["InternetService"].eq("Fiber optic"), 55, 0))
for col, add in [("OnlineSecurity", 5), ("OnlineBackup", 5), ("DeviceProtection", 5), ("TechSupport", 5),
                 ("StreamingTV", 10), ("StreamingMovies", 10)]:
    monthly += np.where(df[col].eq("Yes"), add, 0)
monthly += np.where(df["MultipleLines"].eq("Yes"), 5, 0)
monthly += rng.normal(0, 3, N)
df["MonthlyCharges"] = np.clip(monthly, 18.25, 118.75).round(2)
df["TotalCharges"] = (df["MonthlyCharges"] * df["tenure"] * rng.uniform(0.96, 1.04, N)).round(2)

# ---- churn: logistic model with noise ----
z = (-1.35
     + np.where(df["Contract"].eq("Month-to-month"), 1.25, np.where(df["Contract"].eq("One year"), -0.2, -1.4))
     - 0.035 * df["tenure"]
     + np.where(df["InternetService"].eq("Fiber optic"), 0.75, np.where(df["InternetService"].eq("DSL"), -0.1, -0.9))
     + 0.012 * (df["MonthlyCharges"] - 65)
     + np.where(df["PaymentMethod"].eq("Electronic check"), 0.55, 0)
     + np.where(df["PaperlessBilling"].eq("Yes"), 0.25, 0)
     + np.where(df["SeniorCitizen"].eq(1), 0.3, 0)
     - np.where(df["TechSupport"].eq("Yes"), 0.55, 0)
     - np.where(df["OnlineSecurity"].eq("Yes"), 0.5, 0)
     - np.where(df["Partner"].eq("Yes"), 0.15, 0)
     - np.where(df["Dependents"].eq("Yes"), 0.25, 0)
     + rng.normal(0, 0.55, N))
p = 1 / (1 + np.exp(-z))
df["Churn"] = np.where(rng.random(N) < p, "Yes", "No")

# ---- intentional data-quality problems ----
# 1) customers with tenure 0 have a blank TotalCharges (same quirk as the real Telco file)
zero = df["tenure"].eq(0)
df["TotalCharges"] = df["TotalCharges"].astype(object)
df.loc[zero, "TotalCharges"] = " "
# 2) a few extreme monthly charge outliers (billing glitches)
out_idx = rng.choice(df.index[~zero], 25, replace=False)
df.loc[out_idx, "MonthlyCharges"] = (df.loc[out_idx, "MonthlyCharges"] * rng.uniform(2.2, 3.0, 25)).round(2)
# 3) a few missing values in gender / PaymentMethod
for col in ["gender", "PaymentMethod"]:
    df.loc[rng.choice(df.index, 12, replace=False), col] = np.nan
# 4) exact duplicate rows
df = pd.concat([df, df.sample(18, random_state=7)], ignore_index=True)

OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)
print(f"saved {OUT}  shape={df.shape}  churn rate={(df['Churn'] == 'Yes').mean():.1%}")
