"""Collect the figures used in the deck from the Task 1 and Task 3 outputs (so every number is traceable)."""
import pandas as pd, json, sys
T1 = sys.argv[1]; T3 = sys.argv[2]
d = pd.read_csv(T1, parse_dates=["Order_Date"]); o = pd.read_csv(T3)
d25 = d[d.Order_Date < "2026-01-01"]
out = {}
m = d25.groupby("Order_Month")["Total_Sales"].sum()
out["monthly_cr"] = [round(v / 1e7, 2) for v in m.values]
out["category_cr"] = {k: round(v / 1e7, 2) for k, v in d.groupby("Category")["Total_Sales"].sum().sort_values(ascending=False).items()}
out["revenue_cr"] = round(d.Total_Sales.sum() / 1e7, 2); out["orders"] = len(d); out["customers"] = d.Customer_ID.nunique()
o["Segment"] = o["Segment"].str.replace(" - ", " · ")
tot = o.Total_Sales.sum()
cust = o.groupby(["Segment", "Customer_ID"]).agg(spend=("Total_Sales", "sum"), days=("Days_Since_Last_Order", "min")).reset_index()
seg = cust.groupby("Segment").agg(customers=("Customer_ID", "nunique"), avg_spend=("spend", "mean"), avg_days=("days", "mean"))
seg["revenue"] = o.groupby("Segment")["Total_Sales"].sum(); seg["share"] = seg.revenue / tot * 100
out["segments"] = seg.sort_values("share", ascending=False).round(2).reset_index().to_dict("records")
json.dump(out, open("outputs/deck_data.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
