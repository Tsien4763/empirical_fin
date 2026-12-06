import numpy as np
import pandas as pd

maturities = np.array([1, 2, 3], dtype=int)
coupons = np.array([5.0, 6.0, 6.5])  # 每年每100面值支付的金额
prices = np.array([100.0, 100.0, 100.0])
face = 100.0
discounts = []
for n, c, price in zip(maturities, coupons, prices):
    prior = sum(c * discounts[i] for i in range(n - 1))
    df = (price - prior) / (face + c)
    if df <= 0:
        raise ValueError("输入报价产生非正贴现因子")
    discounts.append(df)
d = np.array(discounts)
zeros = -np.log(d) / maturities
forward = np.r_[1 / d[0] - 1, d[:-1] / d[1:] - 1]
repriced = [sum(c * d[i] for i in range(n - 1)) + (face + c) * d[n - 1]
            for n, c in zip(maturities, coupons)]
out = pd.DataFrame({"年限": maturities, "贴现因子": d,
                    "连续零息率": zeros, "一年远期简单利率": forward,
                    "回代价格": repriced})
print(out.to_string(index=False, float_format=lambda x: f"{x:.6f}"))
assert np.allclose(repriced, prices)
