import numpy as np
import pandas as pd
from scipy.optimize import minimize

Q, N = 10000.0, 8
eta, lam, sigma_price = 1e-5, 1e-4, 0.2
forecast_volume = np.array([18, 14, 11, 9, 9, 11, 14, 14], dtype=float)
twap = np.full(N, Q / N)
vwap = Q * forecast_volume / forecast_volume.sum()

def components(n):
    remaining = Q - np.cumsum(n)
    impact_cost = eta * np.sum(n ** 2)
    risk_variance = sigma_price ** 2 * np.sum(remaining ** 2)
    return impact_cost, risk_variance

def objective(n):
    cost, var = components(n)
    return cost + lam * var

result = minimize(objective, twap, method="SLSQP", bounds=[(0, Q)] * N,
                  constraints=[{"type": "eq", "fun": lambda n: np.sum(n) - Q}],
                  options={"ftol": 1e-8, "maxiter": 2000})
if not result.success or abs(result.x.sum() - Q) > 1e-4:
    raise RuntimeError(result.message)
ac = result.x
rows = []
for name, schedule in [("TWAP", twap), ("forecast VWAP", vwap), ("risk-aware", ac)]:
    cost, variance = components(schedule)
    rows.append({"strategy": name, "impact_cost": cost, "risk_sd_currency": np.sqrt(variance),
                 "objective": objective(schedule), "first_slice": schedule[0]})
print(pd.DataFrame(rows).round(4).to_string(index=False))
print("Schedule:", np.round(ac, 2))
print("Square-root estimate (bp):", 1e4 * 0.5 * 0.02 * np.sqrt(Q / 1_000_000))
