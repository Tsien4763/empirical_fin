import json
import math
from scipy.stats import norm

def quant_research_tool(args):
    required = ("S", "K", "T", "r", "q", "vol", "contracts", "multiplier",
                "current_shares", "spread_bp", "daily_vol", "daily_volume", "impact_y")
    try:
        x = {key: float(args[key]) for key in required}
        if not all(math.isfinite(v) for v in x.values()):
            raise ValueError("all inputs must be finite")
        if min(x["S"], x["K"], x["T"], x["vol"], x["multiplier"], x["daily_volume"]) <= 0:
            raise ValueError("S, K, T, vol, multiplier and daily_volume must be positive")
        if min(x["spread_bp"], x["daily_vol"], x["impact_y"]) < 0:
            raise ValueError("cost parameters must be nonnegative")
        S, K, T, r, q, vol = (x[k] for k in ("S", "K", "T", "r", "q", "vol"))
        d1 = (math.log(S / K) + (r - q + 0.5 * vol ** 2) * T) / (vol * math.sqrt(T))
        d2 = d1 - vol * math.sqrt(T)
        call = S * math.exp(-q * T) * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)
        delta = math.exp(-q * T) * norm.cdf(d1)
        target = -x["contracts"] * x["multiplier"] * delta
        trade = target - x["current_shares"]
        half_spread = x["spread_bp"] / (2 * 10_000)
        impact = x["impact_y"] * x["daily_vol"] * math.sqrt(abs(trade) / x["daily_volume"])
        cost = abs(trade) * S * (half_spread + impact)
        return {"ok": True, "inputs": x, "model": "European BSM; continuous rates",
                "call_price_per_share": float(call), "option_delta_per_share": float(delta),
                "target_shares": float(target), "trade_shares": float(trade),
                "estimated_cost_currency": float(cost), "cost_model": "half spread plus sqrt impact",
                "execution": "simulation only; no order sent"}
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        return {"ok": False, "error": str(exc)}

request = {"S": 100, "K": 100, "T": 0.5, "r": 0.04, "q": 0.01, "vol": 0.20,
           "contracts": 10, "multiplier": 100, "current_shares": 0,
           "spread_bp": 10, "daily_vol": 0.0126, "daily_volume": 1_000_000,
           "impact_y": 0.5}
print(json.dumps(quant_research_tool(request), indent=2))
