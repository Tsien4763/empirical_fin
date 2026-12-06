import numpy as np
import pandas as pd
from scipy.optimize import minimize

rng = np.random.default_rng(7)
names = ["股票", "债券", "商品"]
annual_mu = np.array([0.07, 0.035, 0.045])
annual_vol = np.array([0.18, 0.06, 0.15])
corr = np.array([[1.0, -0.10, 0.25], [-0.10, 1.0, 0.05], [0.25, 0.05, 1.0]])
true_cov = np.outer(annual_vol, annual_vol) * corr
independent = rng.standard_normal((1000, 3))
returns = np.einsum("ij,kj->ik", independent, np.linalg.cholesky(true_cov / 252)) + annual_mu / 252
train, test = returns[:750], returns[750:]
sample_cov = np.cov(train, rowvar=False, ddof=1) * 252
shrinkage = 0.30
cov = (1 - shrinkage) * sample_cov + shrinkage * np.diag(np.diag(sample_cov))
assert np.linalg.eigvalsh(cov).min() > 0

# 给定市场组合与风险厌恶系数，得到均衡收益先验。
market_w = np.array([0.50, 0.35, 0.15])
gamma = 3.0
pi = gamma * cov @ market_w
tau = 0.05
P = np.array([[1.0, -1.0, 0.0]])
q = np.array([0.02])
omega = np.array([[0.0004]])
bl_mu = pi + tau * cov @ P.T @ np.linalg.solve(P @ (tau * cov) @ P.T + omega, q - P @ pi)

bounds = [(0.0, 1.0)] * 3
constraint = {"type": "eq", "fun": lambda w: w.sum() - 1.0}
def solve(objective):
    opt = minimize(objective, np.ones(3) / 3, method="SLSQP", bounds=bounds,
                   constraints=[constraint], options={"ftol": 1e-12, "maxiter": 2000})
    if not opt.success:
        raise RuntimeError(opt.message)
    return opt.x

def risk_contributions(w):
    vol = np.sqrt(w @ cov @ w)
    return w * (cov @ w) / vol

bl_w = solve(lambda w: -(w @ bl_mu - gamma / 2 * (w @ cov @ w)))
rp_w = solve(lambda w: np.sum((risk_contributions(w) - np.mean(risk_contributions(w))) ** 2))
strategies = {"市场权重": market_w, "BL优化": bl_w, "等风险贡献": rp_w}
print("组合权重与估计风险贡献：")
for name, w in strategies.items():
    print(f"\n{name}")
    print(pd.DataFrame({"资产": names, "权重%": 100 * w,
                        "年化风险贡献%": 100 * risk_contributions(w)}).to_string(
                            index=False, float_format=lambda x: f"{x:.3f}"))

# 最差 tail_fraction 的离散经验分布：末端情景可部分计权。
def historical_var_es(losses, confidence=0.95):
    losses = np.sort(np.asarray(losses))
    var = np.quantile(losses, confidence, method="linear")
    tail_count = (1 - confidence) * len(losses)
    whole = int(np.floor(tail_count + 1e-12))
    fraction = tail_count - whole
    total = losses[-whole:].sum() if whole else 0.0
    if fraction > 1e-10:
        total += fraction * losses[-whole - 1]
    return var, total / tail_count

rows = []
for name, w in strategies.items():
    # 每日恢复固定权重，未计交易与融资成本。
    daily = test @ w
    var, es = historical_var_es(-daily)
    rows.append({"组合": name, "测试期累计收益%": 100 * (np.prod(1 + daily) - 1),
                 "测试期年化波动%": 100 * np.std(daily, ddof=1) * np.sqrt(252),
                 "日95% VaR%": 100 * var, "日95% ES%": 100 * es})
print("\n样本外模拟（每日再平衡，未计成本）：")
print(pd.DataFrame(rows).to_string(index=False, float_format=lambda x: f"{x:.3f}"))
print("BL后验年化收益%：", dict(zip(names, np.round(bl_mu * 100, 3))))
