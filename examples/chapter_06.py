import numpy as np
import pandas as pd

notional = 10_000_000.0
payment_years = np.array([1.0, 2.0])
alpha = np.array([1.0, 1.0])
discounts = np.array([0.96, 0.92])
fixed_rate = 0.05
annuity = np.sum(alpha * discounts)
par_rate = (1.0 - discounts[-1]) / annuity
fixed_leg = notional * fixed_rate * annuity
floating_leg = notional * (1.0 - discounts[-1])
print(pd.DataFrame({"付款年": payment_years, "年分数": alpha, "折现因子": discounts,
                    "固定腿现金流": notional * fixed_rate * alpha,
                    "固定腿现值": notional * fixed_rate * alpha * discounts
                    }).to_string(index=False, float_format="%.4f"))
print(pd.DataFrame({"指标": ["Par 固定利率", "浮动腿现值", "固定腿现值", "付固定方价值"],
                    "数值": [par_rate, floating_leg, fixed_leg, floating_leg-fixed_leg]
                    }).to_string(index=False, float_format="%.4f"))

# 一期 TRS：收到总回报，支付融资；不含税费与抵押品影响。
total_return, funding_return = 0.06, 0.04
trs_net = notional * (total_return - funding_return)
print(pd.DataFrame({"项目": ["标的总收益", "支付融资", "TRS 到期净现金流"],
                    "金额": [notional*total_return, -notional*funding_return, trs_net]}
                   ).to_string(index=False, float_format="%.2f"))
