import numpy as np
import pandas as pd
from scipy.integrate import quad

notional = 10_000_000.0
maturity = 5.0
rate = 0.03

def credit_legs(hazard, recovery):
    annuity = quad(lambda t: np.exp(-(rate + hazard) * t), 0, maturity)[0]
    protection = (1.0 - recovery) * hazard * annuity
    return annuity, protection

rows = []
for hazard, recovery in [(0.01, 0.4), (0.02, 0.4), (0.04, 0.4), (0.02, 0.2)]:
    annuity, protection = credit_legs(hazard, recovery)
    spread = protection / annuity
    rows.append({"违约强度%": 100 * hazard, "回收率%": 100 * recovery,
                 "5年风险中性PD%": 100 * (1 - np.exp(-hazard * maturity)),
                 "公允保费bp/年": 10000 * spread,
                 "保护腿现值元": notional * protection,
                 "年金现值系数": annuity})
print(pd.DataFrame(rows).to_string(index=False, float_format=lambda x: f"{x:,.4f}"))
h, rec = 0.02, 0.4
annuity, protection = credit_legs(h, rec)
contract_spread = 0.01
buyer_mtm = notional * (protection - contract_spread * annuity)
print(f"\n已有100bp合约对保护买方的模型价值：{buyer_mtm:,.2f} 元")
print("注：不含已支付保费、应计、违约结算与对手方风险。")
