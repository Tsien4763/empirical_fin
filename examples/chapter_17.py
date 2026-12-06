import numpy as np
import pandas as pd

records = pd.DataFrame([
    ("A", "2024-03-31", "2024-04-25", 1, 120.0),
    ("A", "2024-03-31", "2024-05-10", 2, 110.0),
    ("B", "2024-03-31", "2024-04-20", 1, 100.0),
    ("A", "2023-12-31", "2024-02-15", 1, 90.0),
    ("B", "2023-12-31", "2024-02-14", 1, 95.0),
], columns=["asset", "period", "available", "revision", "value"])
records["period"] = pd.to_datetime(records["period"])
records["available"] = pd.to_datetime(records["available"])

def pit_snapshot(asof):
    visible = records[records.available <= pd.Timestamp(asof)].copy()
    visible = visible.sort_values(["asset", "period", "available", "revision"])
    latest_revision = visible.drop_duplicates(["asset", "period"], keep="last")
    return latest_revision.sort_values(["asset", "period"]).drop_duplicates("asset", keep="last")

for date in ["2024-04-10", "2024-04-26", "2024-05-11"]:
    snap = pit_snapshot(date)
    print("\nPIT at", date)
    print(snap[["asset", "period", "available", "revision", "value"]].to_string(index=False))

# At t's close choose asset with largest reported value; simulate next-period returns.
returns = pd.DataFrame({"A": [0.01, -0.02, 0.015], "B": [0.005, 0.01, -0.005]},
                       index=pd.to_datetime(["2024-04-11", "2024-04-27", "2024-05-12"]))
decision_dates = ["2024-04-10", "2024-04-26", "2024-05-11"]
previous = pd.Series(0.0, index=["A", "B"])
rows = []
for decision, (_, next_ret) in zip(decision_dates, returns.iterrows()):
    snap = pit_snapshot(decision).sort_values("value", ascending=False)
    weights = pd.Series(0.0, index=previous.index)
    weights[snap.iloc[0].asset] = 1.0
    turnover = (weights - previous).abs().sum()
    gross = float((weights * next_ret).sum())
    net = gross - 0.001 * turnover
    rows.append({"decision": decision, "chosen": snap.iloc[0].asset,
                 "turnover": turnover, "gross": gross, "net": net})
    # Simplification: target weights are either all A or all B, so no drift within a one-asset book.
    previous = weights
out = pd.DataFrame(rows)
print("\nBacktest:")
print(out.to_string(index=False))
print("Compounded net return:", round(np.prod(1 + out.net) - 1, 6))
