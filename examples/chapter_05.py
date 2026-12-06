import numpy as np
import pandas as pd

spot, rate, storage, convenience, maturity = 100.0, 0.04, 0.01, 0.02, 1.0
forward0 = spot * np.exp((rate + storage - convenience) * maturity)
new_forward, remaining = 106.0, 0.5
value = np.exp(-rate * remaining) * (new_forward - forward0)
print(pd.DataFrame({"指标": ["初始公平远期价", "存续多头远期价值"],
                    "数值": [forward0, value]}).to_string(index=False, float_format="%.4f"))

# 单手合约：第 2 日收盘卖出旧合约、买入新合约；无手续费。
old = np.array([100.0, 101.0, 102.0])
new = np.array([103.0, 104.0, 105.0])  # 第 2 日至第 4 日
multiplier = 10.0
old_pnl = (old[-1] - old[0]) * multiplier
new_pnl = (new[-1] - new[0]) * multiplier
roll_cash_flow = (old[-1] - new[0]) * multiplier
result = pd.DataFrame({"项目": ["旧合约逐日结算合计", "新合约逐日结算合计",
                                  "展期报价差（非实际现金流）", "总期货 PnL"],
                       "金额": [old_pnl, new_pnl, roll_cash_flow, old_pnl + new_pnl]})
print(result.to_string(index=False, float_format="%.2f"))
