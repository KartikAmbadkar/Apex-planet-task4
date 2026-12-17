"""Task 4 - Statistical validation of Task 1-3 findings.
Input : Task 1 cleaned data (outputs/cleaned_sales_data.csv)
Output: outputs/test_results.json
Run   : python hypothesis_tests.py [path_to_cleaned_sales_data.csv]
"""
import sys, json
import numpy as np
import pandas as pd
from scipy import stats

SRC = sys.argv[1] if len(sys.argv) > 1 else "cleaned_sales_data.csv"
OUT = "outputs/test_results.json"
rng = np.random.default_rng(42)
ALPHA = 0.05

df = pd.read_csv(SRC, parse_dates=["Order_Date"])
# Jan 2026 holds only 5 orders (data ends 1 Jan 2026); excluded from time comparisons, as in Task 2
d25 = df[df["Order_Date"] < "2026-01-01"].copy()

def cohens_d(a, b):
    sp = np.sqrt(((len(a)-1)*a.var(ddof=1) + (len(b)-1)*b.var(ddof=1)) / (len(a)+len(b)-2))
    return (a.mean() - b.mean()) / sp

def mde(a, b):
    """Smallest true mean difference detectable with 80% power at alpha=0.05 (two-sided, normal approx)."""
    sd = np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
    return float((1.96 + 0.84) * sd * np.sqrt(1/len(a) + 1/len(b)))

def boot_ci(a, b, n=10000, stat=lambda x, y: x.mean() - y.mean()):
    a, b = np.asarray(a), np.asarray(b)
    res = [stat(rng.choice(a, len(a)), rng.choice(b, len(b))) for _ in range(n)]
    return [float(np.percentile(res, 2.5)), float(np.percentile(res, 97.5))]

def compare_means(a, b, label_a, label_b):
    """Welch t-test + Mann-Whitney U (robustness, since Total_Sales is right-skewed)."""
    t = stats.ttest_ind(a, b, equal_var=False)
    ci = t.confidence_interval(0.95)
    mw = stats.mannwhitneyu(a, b, alternative="two-sided")
    return {
        "group_a": label_a, "n_a": int(len(a)), "mean_a": float(a.mean()), "median_a": float(a.median()),
        "group_b": label_b, "n_b": int(len(b)), "mean_b": float(b.mean()), "median_b": float(b.median()),
        "mean_diff": float(a.mean() - b.mean()),
        "mean_diff_pct": float((a.mean() / b.mean() - 1) * 100),
        "ci95_low": float(ci.low), "ci95_high": float(ci.high),
        "welch_t": float(t.statistic), "welch_p": float(t.pvalue),
        "mannwhitney_p": float(mw.pvalue),
        "cohens_d": float(cohens_d(a, b)),
        "mde_80pct_power": mde(a, b),
        "mde_pct_of_b_mean": float(mde(a, b) / b.mean() * 100),
    }

R = {}

# ---------- H1: H2-2025 vs H1-2025 (Task 3: "H2 was 4.2% below H1") ----------
h1 = d25[d25["Order_Month"] <= 6]; h2 = d25[d25["Order_Month"] >= 7]
r = compare_means(h2["Total_Sales"], h1["Total_Sales"], "H2 (Jul-Dec)", "H1 (Jan-Jun)")
rev_h1, rev_h2 = h1["Total_Sales"].sum(), h2["Total_Sales"].sum()
r["revenue_h1"] = float(rev_h1); r["revenue_h2"] = float(rev_h2)
r["revenue_change_pct"] = float((rev_h2 / rev_h1 - 1) * 100)
r["revenue_change_ci95"] = [float(x) for x in boot_ci(
    h2["Total_Sales"], h1["Total_Sales"],
    stat=lambda x, y: (x.mean() * len(h2)) / (y.mean() * len(h1)) * 100 - 100)]
r["orders_h1"] = int(len(h1)); r["orders_h2"] = int(len(h2))
days1, days2 = 181, 184
r["order_count_binom_p"] = float(stats.binomtest(len(h2), len(h1)+len(h2), days2/(days1+days2)).pvalue)
R["H1_h2_vs_h1"] = r

# ---------- H1b: Aug-Sep trough vs other months ----------
trough = d25[d25["Order_Month"].isin([8, 9])]; rest = d25[~d25["Order_Month"].isin([8, 9])]
r = compare_means(trough["Total_Sales"], rest["Total_Sales"], "Aug-Sep", "Other months")
r["orders_trough"] = int(len(trough)); r["orders_rest"] = int(len(rest))
r["orders_per_month_trough"] = float(len(trough) / 2); r["orders_per_month_rest"] = float(len(rest) / 10)
r["order_count_binom_p"] = float(stats.binomtest(len(trough), len(d25), 61 / 365).pvalue)  # Aug+Sep = 61 of 365 days
r["revenue_per_month_trough"] = float(trough["Total_Sales"].sum() / 2)
r["revenue_per_month_rest"] = float(rest["Total_Sales"].sum() / 10)
R["H1b_aug_sep_dip"] = r

# ---------- H2: repeat vs one-time customers ----------
cnt = df.groupby("Customer_ID")["Order_ID"].transform("size")
rep = df[cnt > 1]; one = df[cnt == 1]
r = compare_means(rep["Total_Sales"], one["Total_Sales"], "Repeat customers' orders", "One-time customers' orders")
r["repeat_customers"] = int(df.loc[cnt > 1, "Customer_ID"].nunique())
r["total_customers"] = int(df["Customer_ID"].nunique())
r["repeat_rate_pct"] = float(r["repeat_customers"] / r["total_customers"] * 100)
r["repeat_revenue_share_pct"] = float(rep["Total_Sales"].sum() / df["Total_Sales"].sum() * 100)
r["repeat_rate_ci95"] = [float(x * 100) for x in stats.binomtest(r["repeat_customers"], r["total_customers"]).proportion_ci(0.95, method="wilson")]
R["H2_repeat_vs_onetime"] = r

# ---------- H3: Electronics vs other categories (order value) + all five categories ----------
el = df[df["Category"] == "Electronics"]; ot = df[df["Category"] != "Electronics"]
r = compare_means(el["Total_Sales"], ot["Total_Sales"], "Electronics", "Other categories")
r["electronics_order_share_pct"] = float(len(el) / len(df) * 100)
r["electronics_revenue_share_pct"] = float(el["Total_Sales"].sum() / df["Total_Sales"].sum() * 100)
groups = [g["Total_Sales"].values for _, g in df.groupby("Category")]
r["anova_p"] = float(stats.f_oneway(*groups).pvalue)
r["kruskal_p"] = float(stats.kruskal(*groups).pvalue)
r["aov_by_category"] = {k: float(v) for k, v in df.groupby("Category")["Total_Sales"].mean().items()}
# order-count test: is Electronics' order share above 2/6 of products (it holds 2 of 6 products)?
r["share_vs_two_of_six_binom_p"] = float(stats.binomtest(len(el), len(df), 2 / 6).pvalue)
R["H3_electronics_aov"] = r

# ---------- H4: chi-squared tests of independence ----------
def chi(a, b, data):
    ct = pd.crosstab(data[a], data[b])
    c2, p, dof, _ = stats.chi2_contingency(ct)
    n = ct.values.sum(); v = np.sqrt(c2 / (n * (min(ct.shape) - 1)))
    return {"chi2": float(c2), "dof": int(dof), "p": float(p), "cramers_v": float(v), "n": int(n)}
known = df[df["Age_Group"] != "Unknown"]
R["H4_chi_category_gender"] = chi("Category", "Gender", df)
R["H4_chi_category_region"] = chi("Category", "Region", df)
R["H4_chi_category_agegroup"] = chi("Category", "Age_Group", known)
R["H4_chi_price_band_gender"] = chi("Price_Band", "Gender", df)

# ---------- extra: do age / gender / region shift order value? ----------
R["X_aov_gender"] = compare_means(df[df.Gender == "Male"]["Total_Sales"], df[df.Gender == "Female"]["Total_Sales"], "Male", "Female")
R["X_aov_agegroup_kruskal_p"] = float(stats.kruskal(*[g["Total_Sales"].values for _, g in known.groupby("Age_Group")]).pvalue)
R["X_aov_region_kruskal_p"] = float(stats.kruskal(*[g["Total_Sales"].values for _, g in df.groupby("Region")]).pvalue)
R["X_aov_city_kruskal_p"] = float(stats.kruskal(*[g["Total_Sales"].values for _, g in df[df.City != "Unknown"].groupby("City")]).pvalue)

# ---------- Holm correction across the headline family ----------
family = {
    "H1 H2 vs H1 order value": R["H1_h2_vs_h1"]["welch_p"],
    "H1b Aug-Sep order value": R["H1b_aug_sep_dip"]["welch_p"],
    "H1b Aug-Sep order count": R["H1b_aug_sep_dip"]["order_count_binom_p"],
    "H2 repeat vs one-time": R["H2_repeat_vs_onetime"]["welch_p"],
    "H3 Electronics vs other": R["H3_electronics_aov"]["welch_p"],
    "H4 category x gender": R["H4_chi_category_gender"]["p"],
    "H4 category x region": R["H4_chi_category_region"]["p"],
    "H4 category x age group": R["H4_chi_category_agegroup"]["p"],
}
items = sorted(family.items(), key=lambda kv: kv[1]); m = len(items); holm = {}; running = 0
for i, (k, p) in enumerate(items):
    running = max(running, min(1, (m - i) * p)); holm[k] = {"raw_p": float(p), "holm_p": float(running)}
R["holm_family"] = holm
R["meta"] = {"rows": int(len(df)), "rows_2025": int(len(d25)), "alpha": ALPHA, "seed": 42}

import os; os.makedirs("outputs", exist_ok=True)
json.dump(R, open(OUT, "w"), indent=1)
print(json.dumps(R, indent=1))
