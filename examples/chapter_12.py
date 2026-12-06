import numpy as np
import pandas as pd

spot_commodity = 100.0
r, storage = 0.04, 0.03
rows = []
for convenience in [0.00, 0.05, 0.10]:
    for years in [0.5, 1.0, 2.0]:
        forward = spot_commodity * np.exp((r + storage - convenience) * years)
        rows.append({"便利收益%": convenience * 100, "年限": years,
                     "商品远期": forward})
print("商品远期情景：")
print(pd.DataFrame(rows).to_string(index=False, float_format=lambda x: f"{x:.4f}"))

spot_fx, rd, rf, t = 7.0, 0.03, 0.01, 1.0
forward_fx = spot_fx * np.exp((rd - rf) * t)
foreign_units = 1.0
covered_domestic = foreign_units * np.exp(rf * t) * forward_fx
local_deposit = spot_fx * np.exp(rd * t)
print(f"\nCIP 远期：{forward_fx:.4f} 本币/外币")
print(f"抛补外币投资到期本币：{covered_domestic:.4f}")
print(f"等额本币存款到期本币：{local_deposit:.4f}")
assert np.isclose(covered_domestic, local_deposit)

scenarios = []
for terminal_fx in [6.50, 7.00, 7.50]:
    domestic_return = np.exp(rf * t) * terminal_fx / spot_fx - 1
    scenarios.append({"到期即期": terminal_fx,
                      "未抛补外币投资本币回报%": 100 * domestic_return})
print("\n未抛补汇率情景：")
print(pd.DataFrame(scenarios).to_string(index=False, float_format=lambda x: f"{x:.4f}"))
