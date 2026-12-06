#!/usr/bin/env python3
"""Teaching-only MCP stdio server (protocol 2025-06-18); no broker access."""
import json
import math
import sys
from scipy.stats import norm

VERSION = "2025-06-18"
PARAMS = {
    "S": "Spot price per share; positive",
    "K": "Strike price per share; positive",
    "T": "Years to expiration; positive",
    "r": "Continuously compounded annual interest rate, decimal",
    "q": "Continuously compounded annual dividend yield, decimal",
    "vol": "Annualized volatility, decimal; positive",
    "contracts": "Signed number of call contracts; negative for short",
    "multiplier": "Shares per contract; positive",
    "current_shares": "Current shares held, signed",
    "spread_bp": "Full bid-ask spread, basis points; nonnegative",
    "daily_vol": "Daily return volatility, decimal; nonnegative",
    "daily_volume": "Forecast daily trading volume in shares; positive",
    "impact_y": "Square-root impact coefficient; nonnegative",
}
SCHEMA = {"type": "object", "properties": {k: {"type": "number", "description": v} for k, v in PARAMS.items()},
          "required": list(PARAMS), "additionalProperties": False}


def calculate(a):
    if not isinstance(a, dict) or set(a) != set(PARAMS):
        raise ValueError("provide exactly the parameters specified by inputSchema")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in a.values()):
        raise ValueError("all parameters must be finite JSON numbers")
    x = {k: float(v) for k, v in a.items()}
    if min(x[k] for k in ("S", "K", "T", "vol", "multiplier", "daily_volume")) <= 0:
        raise ValueError("S, K, T, vol, multiplier and daily_volume must be positive")
    if min(x[k] for k in ("spread_bp", "daily_vol", "impact_y")) < 0:
        raise ValueError("cost parameters must be nonnegative")
    S, K, T, r, q, vol = (x[k] for k in ("S", "K", "T", "r", "q", "vol"))
    d1 = (math.log(S / K) + (r - q + vol * vol / 2) * T) / (vol * math.sqrt(T))
    d2 = d1 - vol * math.sqrt(T)
    price = S * math.exp(-q * T) * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)
    delta = math.exp(-q * T) * norm.cdf(d1)
    target = -x["contracts"] * x["multiplier"] * delta
    trade = target - x["current_shares"]
    impact = x["impact_y"] * x["daily_vol"] * math.sqrt(abs(trade) / x["daily_volume"])
    cost = abs(trade) * S * (x["spread_bp"] / 20000 + impact)
    out = {"call_price_per_share": float(price), "delta_per_share": float(delta),
           "target_shares": float(target), "trade_shares": float(trade),
           "estimated_cost_currency": float(cost), "model": "European BSM; continuous r and q",
           "assumptions": "Simulated mid-price, half spread plus square-root impact; no order sent"}
    if not all(math.isfinite(v) for v in out.values() if isinstance(v, float)):
        raise ValueError("inputs produce non-finite results")
    return out


def main():
    state = "new"
    for line in sys.stdin:
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            print(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}), flush=True)
            continue
        if not isinstance(req, dict) or req.get("jsonrpc") != "2.0" or not isinstance(req.get("method"), str):
            print(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "Invalid Request"}}), flush=True)
            continue
        method, rid = req["method"], req.get("id")
        if "id" not in req:
            if method == "notifications/initialized" and state == "initializing":
                state = "ready"
            continue
        response = {"jsonrpc": "2.0", "id": rid}
        try:
            if method == "initialize" and state == "new":
                state = "initializing"
                result = {"protocolVersion": VERSION, "capabilities": {"tools": {"listChanged": False}},
                          "serverInfo": {"name": "quant-research-lab", "version": "1.0.0"}}
            elif method == "ping":
                result = {}
            elif state != "ready":
                raise RuntimeError("server not initialized")
            elif method == "tools/list":
                result = {"tools": [{"name": "price_hedge_cost", "description": "European call pricing, share hedge and estimated execution cost; simulation only", "inputSchema": SCHEMA}]}
            elif method == "tools/call":
                params = req.get("params", {})
                if not isinstance(params, dict) or params.get("name") != "price_hedge_cost":
                    raise KeyError("unknown tool")
                try:
                    value = calculate(params.get("arguments"))
                    result = {"content": [{"type": "text", "text": json.dumps(value, allow_nan=False)}], "isError": False}
                except (TypeError, ValueError, OverflowError, ZeroDivisionError) as exc:
                    result = {"content": [{"type": "text", "text": str(exc)}], "isError": True}
            else:
                raise KeyError("method not found")
            response["result"] = result
        except RuntimeError as exc:
            response["error"] = {"code": -32002, "message": str(exc)}
        except KeyError as exc:
            response["error"] = {"code": -32601, "message": str(exc)}
        print(json.dumps(response, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
