"""Standard-library unittest suite. Run from repository root."""
import json
import unittest
import pandas as pd
from src.data_cleaning import RAW, clean_data, BASE_COLUMNS
from src.feature_engineering import engineer, OUTPUT_COLUMNS, OUTPUT, POWERBI
from src.analysis import kpis, categorical_tests, numeric_tests
from src.sql_snapshot import load_database, queries
from src.data_cleaning import ROOT

class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=pd.read_csv(RAW)
        cls.base,cls.report=clean_data(cls.raw)
        cls.df,cls.rules=engineer(cls.base)

    def test_source_schema_count(self):
        self.assertEqual(self.raw.shape,(7043,21))
        self.assertEqual(self.base.columns.tolist(),BASE_COLUMNS)
        self.assertEqual(self.df.columns.tolist(),OUTPUT_COLUMNS)

    def test_quality(self):
        self.assertEqual(self.report["exact_duplicates_removed"],0)
        self.assertEqual(self.report["zero_tenure_blank_total_charges_set_to_zero"],11)
        self.assertTrue(self.base.customer_id.is_unique)
        self.assertEqual(int(self.base.isna().sum().sum()),0)
        self.assertEqual(self.report["monthly_charges_iqr"]["flagged_count"],0)

    def test_exact_duplicate(self):
        raw=pd.concat([self.raw,self.raw.iloc[[0]]],ignore_index=True)
        frame,report=clean_data(raw)
        self.assertEqual(len(frame),7043)
        self.assertEqual(report["exact_duplicates_removed"],1)

    def test_conflicting_id_rejected(self):
        raw=self.raw.copy()
        raw.loc[1,"customerID"]=raw.loc[0,"customerID"]
        with self.assertRaisesRegex(ValueError,"customer ID"):
            clean_data(raw)

    def test_nonzero_tenure_missing_total_rejected(self):
        raw=self.raw.copy()
        idx=raw.index[raw.tenure.gt(0)][0]
        raw.loc[idx,"TotalCharges"]=" "
        with self.assertRaisesRegex(ValueError,"Unresolved missing"):
            clean_data(raw)

    def test_invalid_churn_rejected(self):
        raw=self.raw.copy()
        raw.loc[0,"Churn"]="Maybe"
        with self.assertRaisesRegex(ValueError,"Invalid churn"):
            clean_data(raw)

    def test_invalid_numeric_rejected(self):
        raw=self.raw.copy()
        raw["MonthlyCharges"]=raw.MonthlyCharges.astype(object)
        raw.loc[0,"MonthlyCharges"]="invalid"
        with self.assertRaisesRegex(ValueError,"Non-numeric"):
            clean_data(raw)

    def test_features(self):
        df=self.df
        self.assertEqual(len(df),7043)
        self.assertEqual(int(df.churn_flag.sum()),1869)
        self.assertTrue(df.addon_count.between(0,6).all())
        self.assertTrue(df.loc[df.tenure.eq(0),"avg_monthly_spend"].eq(df.loc[df.tenure.eq(0),"monthly_charges"]).all())
        self.assertTrue(df.loc[df.tenure.eq(12),"tenure_group"].eq("0-12 months").all())
        self.assertTrue(df.loc[df.tenure.eq(13),"tenure_group"].eq("13-24 months").all())
        expected=df.churn.eq("No") & df.contract.eq("Month-to-month") & df.tenure.le(12)
        self.assertTrue(expected.eq(df.retention_priority.eq("High Priority")).all())
        self.assertEqual(int(expected.sum()),970)
        self.assertTrue(df.loc[df.churn.eq("Yes"),"retention_priority"].eq("Not Eligible").all())

    def test_kpis(self):
        k=kpis(self.df)
        self.assertEqual(k["total_customers"],7043)
        self.assertEqual(k["churned_customers"],1869)
        self.assertEqual(k["retained_customers"],5174)
        self.assertAlmostEqual(k["churn_rate_pct"],26.54)
        self.assertAlmostEqual(k["active_monthly_charges"]+k["churned_monthly_charges"],k["total_monthly_charges"],places=2)
        self.assertEqual(k, json.loads((ROOT/"reports/kpis.json").read_text()))

    def test_stats(self):
        chi=categorical_tests(self.df)
        self.assertEqual(chi.iloc[0].feature,"contract")
        self.assertTrue(chi.cramers_v.between(0,1).all())
        self.assertTrue(chi.p_adjusted_bonferroni.ge(chi.p_value).all())
        self.assertEqual(len(numeric_tests(self.df)),4)

    def test_processed_and_dashboard_equal(self):
        self.assertEqual(OUTPUT.read_bytes(),POWERBI.read_bytes())
        self.assertEqual(pd.read_csv(OUTPUT).columns.tolist(),OUTPUT_COLUMNS)
        self.assertEqual(len(pd.read_csv(OUTPUT)),7043)

    def test_all_twenty_sql_queries(self):
        with load_database() as con:
            self.assertEqual(len(queries()),20)
            results={i:pd.read_sql_query(sql,con) for i,_,sql in queries()}
            k=kpis(self.df)
            q=results["Q01"].iloc[0]
            for name in ["total_customers","churned_customers","retained_customers","churn_rate_pct"]:
                self.assertEqual(q[name],k[name])
            q=results["Q10"].iloc[0]
            for name in ["total_monthly_charges","active_monthly_charges","churned_monthly_charges","churn_revenue_share_pct"]:
                self.assertAlmostEqual(q[name],k[name],places=2)
            self.assertAlmostEqual(results["Q12"].iloc[0].active_arpu,k["active_arpu"],places=2)
            self.assertEqual(len(results["Q15"]),970)
            self.assertEqual(len(results["Q16"]),10)
            self.assertAlmostEqual(results["Q17"].churn_contribution_pct.sum(),100.0,places=1)
            self.assertEqual(int(results["Q19"].customers.sum()),7043)
            self.assertEqual(int(results["Q19"].churned.sum()),1869)

if __name__=="__main__":
    unittest.main()
