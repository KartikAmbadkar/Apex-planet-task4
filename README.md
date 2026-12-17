# Task 4: Data Storytelling & Statistical Validation (ApexPlanet)

Final story and statistical validation of the Task 1 to 3 findings on the ApexPlanet sales dataset (1,000 orders, 947 customers, 2025).

## Contents
| File | Purpose |
|---|---|
| `Task4_Presentation.pptx` | 11-slide stakeholder deck (story, evidence, call to action). Speaker notes on every slide |
| `Hypothesis_Testing_Summary.md` | Hypotheses, methods, results, Holm correction, power, conclusions |
| `Video_Script.md` | Timed script for the 7 to 10 minute LinkedIn video |
| `code/hypothesis_tests.py` | All statistical tests (Python, pandas, scipy) |
| `code/prep_deck_data.py` | Computes the segment and monthly figures shown in the deck |
| `outputs/test_results.json` | Full test output (every statistic quoted in the deck and summary) |
| `outputs/deck_data.json` | Figures used for the deck charts |

## Reproduce
```
pip install pandas numpy scipy
python code/hypothesis_tests.py path/to/cleaned_sales_data.csv
python code/prep_deck_data.py path/to/cleaned_sales_data.csv path/to/orders_with_segments.csv
```
Inputs come from earlier tasks: `cleaned_sales_data.csv` (Task 1, `outputs/`) and `orders_with_segments.csv` (Task 3, `Data/`).

## Headline results
- Revenue ₹13.94 Cr, flat across 2025. Only 5.5% of customers repeat, bringing 11.6% of revenue.
- 104 big spenders (₹3.2 Cr) have not ordered for about 270 days: the win-back list.
- Aug–Sep order value was 15% lower (p = 0.026), but this does not survive correction for 8 tests (Holm p = 0.21).
- H2 vs H1 revenue (−4.2%), repeat vs one-time order value, Electronics vs other categories, and category mix by region and age: all not significant.
- The example A/B conversion test in the brief needs session data that this dataset does not have, so the hypotheses test the Task 2 and 3 findings instead.

## Links
- Task 1: Apex-planet-task1  |  Task 2: Apex-planet-task2  |  Task 3: Apex-planet-task3
- Dashboard (Task 3): https://public.tableau.com/app/profile/kartik.a6697/viz/ApexPlanetDatasetDashboard/Dashboard1?publish=yes
