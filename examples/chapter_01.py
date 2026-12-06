import numpy as np
import pandas as pd

S0, Su, Sd = 100.0, 120.0, 80.0
r, strike = 0.05, 100.0
R = 1.0 + r
if not Sd < R * S0 < Su:
    raise ValueError("参数不满足严格无套利条件")
Vu, Vd = max(Su - strike, 0.0), max(Sd - strike, 0.0)
q = (R * S0 - Sd) / (Su - Sd)
value_q = (q * Vu + (1 - q) * Vd) / R
delta = (Vu - Vd) / (Su - Sd)
B = (Vu - delta * Su) / R
value_replica = delta * S0 + B
states = pd.DataFrame({
    "状态": ["上涨", "下跌"], "股票到期价": [Su, Sd],
    "期权现金流": [Vu, Vd],
    "复制组合到期值": [delta * Su + B * R, delta * Sd + B * R],
})
print(f"风险中性上涨权重: {q:.4f}")
print(f"风险中性定价: {value_q:.4f}; 复制定价: {value_replica:.4f}")
print(f"股票持仓: {delta:.4f}; 无风险资产初始头寸: {B:.4f}")
print(states.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
assert np.isclose(value_q, value_replica)
