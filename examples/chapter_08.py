import numpy as np
import pandas as pd
from scipy.stats import norm


def bsm_call(S, K, T, r, q, sigma):
    if T <= 0:
        return max(S-K, 0.0)
    if sigma <= 0:
        return np.exp(-r*T) * max(S*np.exp((r-q)*T)-K, 0.0)
    d1 = (np.log(S/K) + (r-q+0.5*sigma*sigma)*T) / (sigma*np.sqrt(T))
    d2 = d1 - sigma*np.sqrt(T)
    return S*np.exp(-q*T)*norm.cdf(d1)-K*np.exp(-r*T)*norm.cdf(d2)

S, K, T, r, q, sigma = 100.0, 100.0, 1.0, 0.05, 0.0, 0.20
rng = np.random.default_rng(2026)
n_pairs = 100_000
z = rng.standard_normal(n_pairs)
drift = (r-q-0.5*sigma**2)*T
scale = sigma*np.sqrt(T)
st_plus = S*np.exp(drift+scale*z)
st_minus = S*np.exp(drift-scale*z)
pair_values = np.exp(-r*T)*0.5*(np.maximum(st_plus-K, 0)+np.maximum(st_minus-K, 0))
mc = pair_values.mean()
se = pair_values.std(ddof=1)/np.sqrt(n_pairs)
price = bsm_call(S, K, T, r, q, sigma)
print(pd.DataFrame({"方法": ["BSM 解析", "MC 对偶抽样", "MC 标准误", "95% 区间下界", "95% 区间上界"],
                    "数值": [price, mc, se, mc-1.96*se, mc+1.96*se]}
                   ).to_string(index=False, float_format="%.6f"))
