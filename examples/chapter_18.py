import numpy as np
import pandas as pd

rng = np.random.default_rng(18)
n = 30
market = rng.normal(0, 0.0005, 2 * n)
stock = 1.1 * market + np.r_[rng.normal(0, 0.0007, n), rng.normal(0, 0.002, n)]
stock[n] += 0.01
spread_bp = np.r_[rng.uniform(1, 3, n), rng.uniform(5, 12, n)]
# Fit beta only on pre-event observations, including an intercept.
beta, intercept = np.polyfit(market[:n], stock[:n], 1)
ar = stock - (intercept + beta * market)
data = pd.DataFrame({"event_minute": np.arange(-n, n), "stock_log_return": stock,
                     "abnormal_log_return": ar, "spread_bp": spread_bp})
rows = []
for name, block in [("pre", data.iloc[:n]), ("post", data.iloc[n:])]:
    rows.append({"window": name, "realized_vol": np.sqrt(np.sum(block.stock_log_return ** 2)),
                 "mean_spread_bp": block.spread_bp.mean(),
                 "CAR_log_approx": block.abnormal_log_return.sum()})
print("Pre-event estimated beta:", round(beta, 4))
print(pd.DataFrame(rows).round(6).to_string(index=False))
print("Event first five minutes:")
print(data.iloc[n:n + 5].round(6).to_string(index=False))
