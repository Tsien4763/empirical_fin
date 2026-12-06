import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm


def call_price(S, K, T, r, q, sigma):
    if sigma <= 1e-12:
        return max(S*np.exp(-q*T)-K*np.exp(-r*T), 0.0)
    z = sigma*np.sqrt(T)
    d1 = (np.log(S/K)+(r-q+0.5*sigma**2)*T)/z
    d2 = d1-z
    return S*np.exp(-q*T)*norm.cdf(d1)-K*np.exp(-r*T)*norm.cdf(d2)


def implied_vol(price, S, K, T, r, q):
    lower = max(S*np.exp(-q*T)-K*np.exp(-r*T), 0.0)
    upper = S*np.exp(-q*T)
    if not lower+1e-10 < price < upper-1e-10:
        return np.nan  # 边界附近无稳定内部解
    try:
        return brentq(lambda vol: call_price(S, K, T, r, q, vol)-price,
                      1e-6, 5.0, xtol=1e-12)
    except ValueError:
        return np.nan  # 上界 500% 未能括住解，扩大上界或检查行情

S, r, q = 100.0, 0.03, 0.01
maturities = [0.25, 0.5, 1.0]
strikes = np.array([80., 90., 100., 110., 120.])
rows = []
for T in maturities:
    F = S*np.exp((r-q)*T)
    for K in strikes:
        k = np.log(K/F)
        # 演示用非平坦、随期限变化的合成波动曲面。
        true_iv = 0.20 + 0.10*(-k) + 0.10*k*k + 0.01*T
        market = call_price(S, K, T, r, q, true_iv)
        fitted_iv = implied_vol(market, S, K, T, r, q)
        rows.append((T, K, k, market, true_iv, fitted_iv))
df = pd.DataFrame(rows, columns=["期限", "执行价", "log远期价比", "call价格", "原始IV", "反解IV"])
print(df.to_string(index=False, float_format="%.5f"))
print(f"\n最大 IV 反解误差: {np.nanmax(abs(df['原始IV']-df['反解IV'])):.3e}")

# 每个期限分别拟合总方差，仅作为可检查的插值示意。
checks = []
for T, group in df.groupby("期限"):
    x = group["log远期价比"].to_numpy()
    w = group["反解IV"].to_numpy()**2*T
    coef = np.polyfit(x, w, 2)
    F = S*np.exp((r-q)*T)
    grid_K = np.linspace(80.0, 120.0, 81)
    grid_k = np.log(grid_K/F)
    grid_w = np.polyval(coef, grid_k)
    positive = bool(np.all(grid_w > 0))
    if positive:
        prices = np.array([call_price(S, K, T, r, q, np.sqrt(wi/T))
                           for K, wi in zip(grid_K, grid_w)])
        monotone = bool(np.all(np.diff(prices) <= 1e-9))
        convex = bool(np.all(np.diff(prices, n=2) >= -1e-9))
    else:
        monotone = convex = False
    checks.append((T, positive, monotone, convex))
print("\n执行价网格静态检查（非全域证明）")
print(pd.DataFrame(checks, columns=["期限", "总方差为正", "call随K不升", "call关于K凸"])
      .to_string(index=False))
