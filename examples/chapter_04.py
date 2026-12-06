import numpy as np
import pandas as pd

t = np.array([1.0, 2.0, 3.0])
cf = np.array([5.0, 5.0, 105.0])
y = 0.05
pv = cf / (1 + y) ** t
price = pv.sum()
mac = np.sum(t * pv) / price
modified = mac / (1 + y)
convexity = np.sum(t * (t + 1) * cf / (1 + y) ** (t + 2)) / price
dy = 0.01
actual = np.sum(cf / (1 + y + dy) ** t)
approx = price * (1 - modified * dy + 0.5 * convexity * dy**2)
print(f"到期收益率定价: {price:.6f}")
print(f"Macaulay久期: {mac:.6f}; Modified久期: {modified:.6f}")
print(f"凸性: {convexity:.6f}")
print(f"收益率上升100bp: 精确价格 {actual:.6f}, 二阶近似 {approx:.6f}")

nodes = np.array([1.0, 2.0, 3.0])
zero_rates = np.array([0.040, 0.045, 0.050])  # 连续复利
h = 0.0001

def curve_price(rates):
    interpolated = np.interp(t, nodes, rates)
    return np.sum(cf * np.exp(-interpolated * t))

base = curve_price(zero_rates)
rows = []
for k in range(len(nodes)):
    bump = np.zeros_like(zero_rates)
    bump[k] = h
    krd = (curve_price(zero_rates - bump) - curve_price(zero_rates + bump)) / (2 * h * base)
    rows.append((nodes[k], krd, base * krd * 0.0001))
out = pd.DataFrame(rows, columns=["节点年限", "关键利率久期", "每100面值的DV01"])
print(f"零息曲线基准价格: {base:.6f}")
print(out.to_string(index=False, float_format=lambda x: f"{x:.6f}"))
