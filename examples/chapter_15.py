import numpy as np
import pandas as pd

bids = [(99.99, 600), (99.98, 900), (99.97, 1200)]
asks = [(100.01, 400), (100.02, 700), (100.03, 1000)]
bid, qb = bids[0]
ask, qa = asks[0]
mid = (bid + ask) / 2
imbalance = (qb - qa) / (qb + qa)

def sweep_buy(levels, quantity):
    if quantity <= 0:
        raise ValueError("quantity must be positive")
    remaining, cost = quantity, 0.0
    for price, available in levels:
        take = min(remaining, available)
        cost += take * price
        remaining -= take
        if remaining == 0:
            break
    if remaining:
        raise ValueError("insufficient visible depth")
    return cost / quantity

trades = pd.DataFrame({"side": [1, -1, 1], "price": [100.01, 99.99, 100.02],
                       "mid_before": [100.00, 100.00, 100.01],
                       "mid_after": [100.006, 99.995, 100.015]})
trades["effective"] = 2 * trades.side * (trades.price - trades.mid_before)
trades["realized"] = 2 * trades.side * (trades.price - trades.mid_after)
trades["impact"] = 2 * trades.side * (trades.mid_after - trades.mid_before)
print(pd.DataFrame({"metric": ["mid", "spread", "imbalance", "buy_800_vwap"],
                    "value": [mid, ask - bid, imbalance, sweep_buy(asks, 800)]}).to_string(index=False))
print(trades.round(6).to_string(index=False))
print("max decomposition error:", np.max(np.abs(trades.effective - trades.realized - trades.impact)))
