"""Descriptive analytics, statistical tests and business reports."""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from src.data_cleaning import ROOT
from src.feature_engineering import OUTPUT, TENURE_LABELS, CHARGE_LABELS

REPORTS = ROOT / "reports"
IMAGES = ROOT / "images/eda"
sns.set_theme(style="whitegrid", context="notebook")
BLUE, ORANGE, TEAL = "#356B9C", "#D67A45", "#228B83"
CAT_TESTS = ["contract", "tenure_group", "internet_service", "payment_method",
             "tech_support", "online_security", "paperless_billing", "autopay",
             "senior_citizen", "gender", "partner", "dependents", "phone_service",
             "value_segment", "monthly_charge_band"]
NUM_TESTS = ["tenure", "monthly_charges", "total_charges", "addon_count"]


def segment_summary(df, group):
    """Compute numerator, denominator, percent and billing proxies for each group."""
    temp = df.assign(churned_charge=df.monthly_charges.where(df.churn_flag.eq(1), 0),
                     active_charge=df.monthly_charges.where(df.churn_flag.eq(0), 0))
    result = temp.groupby(group, observed=True).agg(
        customers=("customer_id","count"), churned=("churn_flag","sum"),
        monthly_charges=("monthly_charges","sum"),
        churned_monthly_charges=("churned_charge","sum"),
        active_monthly_charges=("active_charge","sum")).reset_index()
    result["churn_rate_pct"] = 100*result.churned/result.customers
    result["churn_contribution_pct"] = 100*result.churned/df.churn_flag.sum() if df.churn_flag.sum() else 0.0
    result["retained"] = result.customers-result.churned
    return result

def kpis(df):
    n = len(df); churned = int(df.churn_flag.sum()); retained=n-churned
    total = df.monthly_charges.sum()
    active = df.loc[df.churn_flag.eq(0),"monthly_charges"].sum()
    lost = df.loc[df.churn_flag.eq(1),"monthly_charges"].sum()
    priority = df.retention_priority.eq("High Priority")
    return {"total_customers": n, "churned_customers": churned,
        "retained_customers": retained, "churn_rate_pct": round(100*churned/n, 2),
        "retained_share_pct": round(100*retained/n, 2),
        "total_monthly_charges": round(float(total),2),
        "active_monthly_charges": round(float(active),2),
        "churned_monthly_charges": round(float(lost),2),
        "churn_revenue_share_pct": round(100*float(lost)/total,2) if total else 0.0,
        "active_arpu": round(float(active)/retained,2) if retained else 0.0,
        "high_priority_customers": int(priority.sum()),
        "high_priority_monthly_charges": round(float(df.loc[priority,"monthly_charges"].sum()),2),
        "high_priority_high_value_customers": int((priority & df.value_segment.eq("High Value")).sum()),
        "avg_monthly_charges": round(float(df.monthly_charges.mean()),2)}

def categorical_tests(df):
    """Chi-square independence tests with effect size and Bonferroni correction."""
    rows=[]
    for c in CAT_TESTS:
        tab=pd.crosstab(df[c],df.churn)
        if min(tab.shape)<2:
            continue
        chi,p,dof,expected=stats.chi2_contingency(tab, correction=False)
        v=np.sqrt(chi/(tab.to_numpy().sum()*min(tab.shape[0]-1,tab.shape[1]-1)))
        rows.append({"feature":c,"chi_square":chi,"dof":dof,"p_value":p,
            "cramers_v":v,"minimum_expected_count":expected.min(),
            "expected_below_5_pct":100*(expected<5).mean()})
    result=pd.DataFrame(rows)
    result["p_adjusted_bonferroni"]=(result.p_value*len(result)).clip(upper=1)
    result["significant_adjusted_0_05"]=result.p_adjusted_bonferroni.lt(.05)
    return result.sort_values("cramers_v",ascending=False).reset_index(drop=True)

def numeric_tests(df):
    """Welch mean comparison and Mann-Whitney distribution/rank comparison."""
    rows=[]
    for c in NUM_TESTS:
        a=df.loc[df.churn_flag.eq(1),c]; b=df.loc[df.churn_flag.eq(0),c]
        t,p_t=stats.ttest_ind(a,b,equal_var=False)
        u,p_u=stats.mannwhitneyu(a,b,alternative="two-sided")
        rows.append({"feature":c,"n_churned":len(a),"n_retained":len(b),
          "mean_churned":a.mean(),"mean_retained":b.mean(),"mean_difference":a.mean()-b.mean(),
          "welch_t":t,"welch_p":p_t,"mannwhitney_u":u,"mannwhitney_p":p_u,
          "rank_biserial":2*u/(len(a)*len(b))-1})
    result=pd.DataFrame(rows)
    for col in ["welch_p","mannwhitney_p"]:
        result[col+"_adjusted"]=(result[col]*len(result)).clip(upper=1)
    return result

def save(fig,name):
    fig.tight_layout()
    fig.savefig(IMAGES/name,dpi=160,bbox_inches="tight",facecolor="white")
    plt.close(fig)

def rate_chart(ax, df, column, label=None, order=None):
    s=segment_summary(df,column)
    if order:
        s=s.set_index(column).reindex(order).reset_index()
    else:
        s=s.sort_values("churn_rate_pct",ascending=True)
    bars=ax.barh(s[column].astype(str),s.churn_rate_pct,color=BLUE)
    ax.axvline(100*df.churn_flag.mean(),linestyle="--",color="#555555",linewidth=1)
    ax.bar_label(bars,labels=[f"{v:.1f}%" for v in s.churn_rate_pct],padding=4,fontsize=9)
    ax.set_xlim(0,max(60,float(s.churn_rate_pct.max())+12))
    ax.set_xlabel("Churn rate (%)"); ax.set_title(label or column.replace("_"," ").title())

def charts(df):
    IMAGES.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots(figsize=(7,4))
    counts=df.churn.value_counts().reindex(["No","Yes"])
    bars=ax.bar(["Retained","Churned"],counts,color=[BLUE,ORANGE],width=.55)
    ax.bar_label(bars,labels=[f"{n:,} ({n/len(df):.1%})" for n in counts],padding=4)
    ax.set_ylim(0,counts.max()*1.2); ax.set_ylabel("Customers"); ax.set_title("Customer status in the IBM sample")
    save(fig,"01_churn_distribution.png")
    fig,axes=plt.subplots(2,2,figsize=(12,8))
    rate_chart(axes[0,0],df,"contract","Contract")
    rate_chart(axes[0,1],df,"tenure_group","Tenure",TENURE_LABELS[::-1])
    rate_chart(axes[1,0],df,"internet_service","Internet service")
    rate_chart(axes[1,1],df,"payment_method","Payment method")
    fig.suptitle("Churn associations by customer segment | dashed line = overall rate",fontsize=15,y=1.01)
    save(fig,"02_churn_drivers.png")
    fig,axes=plt.subplots(1,2,figsize=(11,4.3))
    rate_chart(axes[0],df,"tech_support","Technical support")
    rate_chart(axes[1],df,"online_security","Online security")
    save(fig,"03_service_associations.png")
    fig,ax=plt.subplots(figsize=(7,4.3))
    pivot=df.pivot_table(index="contract",columns="tenure_group",values="churn_flag",aggfunc="mean",observed=True)*100
    pivot=pivot.reindex(columns=TENURE_LABELS)
    sns.heatmap(pivot,annot=True,fmt=".1f",cmap="YlOrRd",vmin=0,vmax=100,ax=ax,cbar_kws={"label":"Churn rate (%)"})
    ax.set_title("Churn rate by contract and tenure"); ax.set_xlabel("Tenure"); ax.set_ylabel("Contract")
    save(fig,"04_contract_tenure_heatmap.png")
    fig,axes=plt.subplots(1,2,figsize=(11,4.5))
    sns.boxplot(data=df,x="churn",y="monthly_charges", order=["No","Yes"],color=BLUE,ax=axes[0])
    axes[0].set_title("Monthly charges by churn status"); axes[0].set_xlabel("Churn"); axes[0].set_ylabel("Monthly charges")
    sns.histplot(data=df,x="tenure",hue="churn",hue_order=["No","Yes"],palette=[BLUE,ORANGE],bins=24,multiple="stack",ax=axes[1])
    axes[1].set_title("Tenure distribution"); axes[1].set_xlabel("Tenure (months)")
    save(fig,"05_numeric_distributions.png")
    fig,ax=plt.subplots(figsize=(7,5))
    numbers=["tenure","monthly_charges","total_charges","addon_count","autopay","churn_flag"]
    sns.heatmap(df[numbers].corr(),annot=True,fmt=".2f",cmap="vlag",vmin=-1,vmax=1,ax=ax,square=True)
    ax.set_title("Pearson correlations (numeric variables)")
    save(fig,"06_correlation.png")
    s=segment_summary(df,"contract").sort_values("churned_monthly_charges")
    fig,ax=plt.subplots(figsize=(8,4.1))
    bars=ax.barh(s.contract,s.churned_monthly_charges,color=ORANGE)
    ax.bar_label(bars,labels=[f"{v:,.0f}" for v in s.churned_monthly_charges],padding=4)
    ax.set_xlim(0,s.churned_monthly_charges.max()*1.23)
    ax.set_xlabel("Monthly charges of churned customers (billing proxy)")
    ax.set_title("Churn-associated monthly charges by contract")
    save(fig,"07_billing_exposure.png")
    fig,axes=plt.subplots(1,2,figsize=(11,4.1))
    rate_chart(axes[0],df,"value_segment","Churn by spending segment")
    active=df.loc[df.churn_flag.eq(0),"retention_priority"].value_counts().reindex(["High Priority","Standard"],fill_value=0)
    bars=axes[1].barh(active.index,active,color=[ORANGE,TEAL])
    axes[1].bar_label(bars,labels=[f"{v:,}" for v in active],padding=4)
    axes[1].set_xlim(0,active.max()*1.2); axes[1].set_title("Active customers by contact priority"); axes[1].set_xlabel("Customers")
    save(fig,"08_value_and_retention.png")
    chi=categorical_tests(df).head(10).sort_values("cramers_v")
    fig,ax=plt.subplots(figsize=(8,5))
    bars=ax.barh(chi.feature.str.replace("_"," "),chi.cramers_v,color=TEAL)
    ax.bar_label(bars,labels=[f"{v:.3f}" for v in chi.cramers_v],padding=4)
    ax.set_xlim(0,max(.5,chi.cramers_v.max()+.08))
    ax.set_xlabel("Cramer's V (association strength)"); ax.set_title("Top categorical associations with churn")
    save(fig,"09_statistical_association.png")

def write_insights(df,k,chi):
    lines=["# Business insights and retention recommendations","",
       "Source: IBM Telco Customer Churn fictional company sample; one customer snapshot.",
       "All numbers below are calculated from the current processed dataset. Findings are associations, not causal estimates.","",
       f"Overall: **{k['total_customers']:,} customers**, {k['churned_customers']:,} churned ({k['churn_rate_pct']:.2f}%), "
       f"{k['retained_customers']:,} retained. Churned customers' monthly charges total {k['churned_monthly_charges']:,.2f} "
       "(billing exposure proxy, not audited loss).",""]
    actions={
       "contract":"Test voluntary annual-plan incentives; compare incremental retention and margin.",
       "tenure_group":"Test proactive onboarding and follow-up for early-tenure accounts.",
       "internet_service":"Investigate price, outages, and service satisfaction before testing targeted fixes.",
       "payment_method":"Test convenient payment options and opt-in automatic payment.",
       "tech_support":"Evaluate whether better access to support improves retention.",
       "online_security":"Test an optional security service trial rather than asserting a causal benefit.",
    }
    for col,action in actions.items():
        s=segment_summary(df,col).sort_values("churn_rate_pct",ascending=False)
        hi=s.iloc[0]; low=s.iloc[-1]
        stat=chi.loc[chi.feature.eq(col)].iloc[0]
        lines += [f"## {col.replace('_',' ').title()}",
         f"{hi[col]}: {hi.churn_rate_pct:.2f}% churn ({int(hi.churned):,}/{int(hi.customers):,}); "
         f"{low[col]}: {low.churn_rate_pct:.2f}% ({int(low.churned):,}/{int(low.customers):,}).",
         f"Cramer's V = {stat.cramers_v:.3f}; Bonferroni-adjusted p = {stat.p_adjusted_bonferroni:.3g}.",
         f"Recommendation: {action}",""]
    lines += ["## Retention contact list",
      f"{k['high_priority_customers']:,} active month-to-month customers with tenure <=12 months qualify under the transparent rule. "
      f"Of them, {k['high_priority_high_value_customers']:,} are High Value; total monthly charges for the full priority list are "
      f"{k['high_priority_monthly_charges']:,.2f}. These are not model probabilities or expected losses.",
      "", "## Measure business impact",
      "Randomly allocate eligible customers to treatment and control, define a future retention window, compare absolute churn reduction, "
      "incremental margin net of offer costs, and customer experience. No intervention results exist in this sample.",
      "", "## Limitations",
      "- The sample is fictional; patterns cannot be generalized directly to a live company.",
      "- Churn is observed for the last month, not a time-series. Do not draw trend, MoM or YoY charts.",
      "- Associations may be confounded. Statistical significance is not causal evidence.",
      "- Billing values are snapshot charge proxies. There is no cancellation transaction history, verified MRR, or realized revenue loss.",
      "- The retention rule is a descriptive operational heuristic, not a validated predictive model."]
    (REPORTS/"business_insights.md").write_text("\n".join(lines)+"\n",encoding="utf-8")

def run():
    df=pd.read_csv(OUTPUT)
    REPORTS.mkdir(exist_ok=True)
    k=kpis(df)
    (REPORTS/"kpis.json").write_text(json.dumps(k,indent=2),encoding="utf-8")
    for col in ["contract","tenure_group","internet_service","payment_method","tech_support","online_security","value_segment","monthly_charge_band","retention_priority"]:
        segment_summary(df,col).to_csv(REPORTS/f"by_{col}.csv",index=False,float_format="%.4f")
    chi=categorical_tests(df); nums=numeric_tests(df)
    chi.to_csv(REPORTS/"chi_square_results.csv",index=False)
    nums.to_csv(REPORTS/"numeric_test_results.csv",index=False)
    df.loc[df.retention_priority.eq("High Priority"),
        ["customer_id","contract","tenure","monthly_charges","value_segment","retention_priority"]
        ].sort_values(["monthly_charges","customer_id"],ascending=[False,True]).to_csv(REPORTS/"retention_target_list.csv",index=False)
    charts(df); write_insights(df,k,chi)
    print(json.dumps(k,indent=2))
    return k

if __name__=="__main__":
    run()
