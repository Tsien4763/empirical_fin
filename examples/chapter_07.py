import numpy as np
import pandas as pd


def crr_price(S, K, T, r, q, sigma, steps, kind="call", american=False):
    dt = T / steps
    u = np.exp(sigma * np.sqrt(dt))
    d = 1.0 / u
    p = (np.exp((r - q) * dt) - d) / (u - d)
    if not 0.0 < p < 1.0:
        raise ValueError("树参数不满足无套利：请增加步数或调整参数")
    j = np.arange(steps + 1)
    nodes = S * u ** j * d ** (steps - j)
    values = np.maximum(nodes - K, 0.0) if kind == "call" else np.maximum(K - nodes, 0.0)
    disc = np.exp(-r * dt)
    for i in range(steps - 1, -1, -1):
        values = disc * (p * values[1:] + (1.0 - p) * values[:-1])
        if american:
            j = np.arange(i + 1)
            nodes = S * u ** j * d ** (i - j)
            exercise = np.maximum(nodes - K, 0.0) if kind == "call" else np.maximum(K - nodes, 0.0)
            values = np.maximum(values, exercise)
    return float(values[0])

one_step_p = (1.0 - 0.8) / (1.2 - 0.8)
print(f"单步树：风险中性概率={one_step_p:.3f}，call={one_step_p*20:.3f}")
S, K, T, r, q, sigma, steps = 100.0, 100.0, 1.0, 0.05, 0.02, 0.20, 400
call = crr_price(S, K, T, r, q, sigma, steps, "call")
put = crr_price(S, K, T, r, q, sigma, steps, "put")
put_american = crr_price(S, K, T, r, q, sigma, steps, "put", True)
parity_residual = call-put-(S*np.exp(-q*T)-K*np.exp(-r*T))
print(pd.DataFrame({"指标": ["欧式 Call", "欧式 Put", "美式 Put", "平价残差"],
                    "数值": [call, put, put_american, parity_residual]}
                   ).to_string(index=False, float_format="%.6f"))
