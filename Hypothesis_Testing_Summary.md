# Hypothesis Testing Summary (Task 4)

**Data:** Task 1 cleaned dataset (`cleaned_sales_data.csv`), 1,000 orders, 947 customers, 1 Jan 2025 to 1 Jan 2026.
**Code:** `code/hypothesis_tests.py` (Python, scipy). **Raw results:** `outputs/test_results.json`. Random seed 42 for bootstrap intervals.
**Currency:** Indian rupees (₹). 1 L = 1 lakh = 100,000; 1 Cr = 1 crore = 10 million.

## 1. Why these hypotheses

The task's example suggests a website A/B test on conversion rate. This dataset has completed orders only: no sessions, clicks, layouts or conversion events, so that test cannot be run. Instead, each hypothesis below checks a finding from Tasks 2 or 3 that the business might act on.

## 2. Method

| Choice | Detail |
|---|---|
| Significance level | α = 0.05, two-sided |
| Comparing order values | Welch's t-test (no equal-variance assumption), with Mann-Whitney U as a robustness check because `Total_Sales` is right-skewed (skew 0.99) |
| Intervals | 95% confidence interval for the difference in means; bootstrap (10,000 resamples) for the second-half vs first-half revenue change |
| Effect size | Cohen's d for mean differences, Cramér's V for chi-squared tests |
| Multiple testing | Holm correction across the 8 headline tests |
| Time comparisons | Orders from 1 Jan 2026 (5 orders) excluded, as in Task 2 |
| Power | Smallest difference detectable with 80% power reported for each mean comparison |

## 3. Results

### H1. Were Aug–Sep orders smaller than in the other months?

- **H0:** mean order value in Aug–Sep equals that in the other ten months. **H1:** it differs.
- Aug–Sep: n = 154, mean ₹1.21 L, median ₹0.94 L. Other months: n = 841, mean ₹1.43 L, median ₹1.12 L.
- Difference −₹21.7k (-15.2%), 95% CI −₹40.7k to −₹2.6k.
- Welch t = -2.24, **p = 0.026**. Mann-Whitney **p = 0.014**. Cohen's d = -0.19 (small).
- Orders per month: 77 in Aug–Sep vs 84.1 elsewhere (binomial test p = 0.308, not significant).
- After Holm correction across 8 tests: p = 0.21.
- **Conclusion:** significant at 5% on its own. Most of the Aug–Sep revenue dip (about −22% per month) comes from smaller baskets (−15%); orders per month were also about 8% lower, but that gap is not significant. It does not survive correction for multiple testing, so treat it as a lead to investigate (pricing, promotions, stock), not a proven cause.

### H2. Was second-half revenue lower than first-half revenue?

- First half (Jan–Jun): 499 orders, ₹7.08 Cr. Second half (Jul–Dec): 496 orders, ₹6.78 Cr. Change -4.2% (bootstrap 95% CI -13.5% to +5.9%).
- Mean order value ₹1.37 L (second half) vs ₹1.42 L (first half). Welch **p = 0.476**, Mann-Whitney p = 0.513, d = -0.05. Order count p = 0.727.
- **Conclusion:** not significant. The 4.2% drop seen in Task 3 is within normal variation, and the interval includes zero.

### H3. Do repeat customers place larger orders?

- Repeat customers: 52 of 947 (5.5%, Wilson 95% CI 4.2% to 7.1%). They bring 11.6% of revenue.
- Order value: repeat customers' orders n = 105, mean ₹1.54 L; one-time customers' orders n = 895, mean ₹1.38 L. Difference +₹16.4k (+11.9%), 95% CI −₹8.5k to +₹41.2k.
- Welch **p = 0.196**, Mann-Whitney p = 0.228, d = 0.14.
- **Conclusion:** not significant. Repeat orders are about 12% larger in this sample, but the data cannot confirm it. The case for retention rests on the loyalty gap (5.5% repeat rate), not on bigger baskets. Note: the repeat group is small, and orders from the same customer are not independent, so the test is approximate.

### H4. Are Electronics orders larger than orders in other categories?

- Electronics n = 354, mean ₹1.43 L; other categories n = 646, mean ₹1.37 L. Difference +4.6%, 95% CI −₹8.8k to +₹21.3k.
- Welch **p = 0.414**, Mann-Whitney p = 0.514. One-way ANOVA across all five categories p = 0.580, Kruskal-Wallis p = 0.735.
- Electronics share of orders 35.4% vs the 33.3% expected if each of 6 products sold equally (binomial p = 0.169).
- **Conclusion:** not significant. Electronics leads in revenue (36.4%) because it contains two of the six products, not because its orders are larger.

### H5. Does category mix depend on customer demographics? (chi-squared tests of independence)

| Test | χ² | df | p | Cramér's V | Result |
|---|---|---|---|---|---|
| Category × gender | 9.09 | 4 | 0.059 | 0.10 | Borderline, small effect |
| Category × region | 10.66 | 16 | 0.830 | 0.05 | Independent |
| Category × age group (n = 980, unknown age excluded) | 9.76 | 16 | 0.879 | 0.05 | Independent |
| Price band × gender (extra) | 3.20 | 3 | 0.361 | 0.06 | Independent |

**Conclusion:** no evidence that category mix differs by region or age. Gender is borderline (p = 0.059) with a very small effect (V = 0.10), and it does not survive Holm correction (p = 0.41).

### Extra: does order value differ by gender, age, region or city?

| Test | p |
|---|---|
| Male vs female (Welch), difference +3.6% | 0.495 |
| Age group (Kruskal-Wallis) | 0.346 |
| Region (Kruskal-Wallis) | 0.355 |
| City (Kruskal-Wallis) | 0.548 |

None are significant, which confirms the Task 2 observation that age has no relationship with spend.

## 4. Multiple-testing check (Holm)

| Test | Raw p | Holm-adjusted p |
|---|---|---|
| H1 Aug–Sep order value | 0.026 | 0.21 |
| H5 category x gender | 0.059 | 0.41 |
| H3 repeat vs one-time | 0.196 | 1.00 |
| H1 Aug–Sep order count | 0.308 | 1.00 |
| H4 Electronics vs other | 0.414 | 1.00 |
| H2 second half vs first half, order value | 0.476 | 1.00 |
| H5 category x region | 0.830 | 1.00 |
| H5 category x age group | 0.879 | 1.00 |

With 8 tests at α = 0.05, about 0.4 false positives are expected by chance alone. After correction, nothing is significant.

## 5. How much can the non-significant results be trusted?

Smallest difference in average order value detectable with 80% power:

| Comparison | Detectable difference | As % of comparison mean |
|---|---|---|
| Second half vs first half | ₹0.20 L | 14% |
| Aug–Sep vs other months | ₹0.28 L | 19% |
| Repeat vs one-time | ₹0.34 L | 25% |
| Electronics vs other | ₹0.21 L | 16% |

"Not significant" therefore means no large effect was found. Effects below roughly 15% to 25% of order value could be real and still go undetected with 1,000 orders.

## 6. Business conclusions

1. **Target by behaviour, not demographics.** No significant link between age, gender, region or city and what or how much customers buy. Keep using the Task 3 RFM segments.
2. **Justify retention by the loyalty gap.** Only 5.5% of customers repeat and they bring 11.6% of revenue. The data does not show that repeat customers spend more per order.
3. **Investigate Aug–Sep, but do not act on it as proven.** Smaller baskets are a plausible cause (p = 0.026), though the result does not survive multiple-testing correction. Re-test with the 2026 data.
4. **Run the win-back as a controlled experiment.** Hold out a random control group from the 104 At Risk big spenders and compare reactivation rates with a chi-squared or two-proportion test. This is the test the original task describes, and it needs data this dataset does not have.

## 7. Limitations

- The data looks synthetic: prices, ages, cities and months are evenly spread, so large real-world effects are unlikely to appear.
- One year of data and 895 of 947 customers with a single order limit any customer-level test.
- Orders are treated as independent in the t-tests. Repeat customers contribute several orders, which makes H3 approximate.
- Eight headline tests plus several extras were run. Only the headline family was corrected.
