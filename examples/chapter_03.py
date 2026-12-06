import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 120
factors = rng.normal(loc=[0.005, 0.001, 0.001],
                     scale=[0.04, 0.025, 0.025], size=(n, 3))
true_beta = np.array([1.10, 0.30, -0.20])
alpha_month = 0.001
excess = alpha_month + factors @ true_beta + rng.normal(0, 0.015, n)
X = np.column_stack([np.ones(n), factors])
train = 96
coef, _, _, _ = np.linalg.lstsq(X[:train], excess[:train], rcond=None)
pred = X @ coef
resid = excess - pred
out = pd.DataFrame({"参数": ["月度 Alpha", "市场 Beta", "SMB Beta", "HML Beta"],
                    "样本内估计": coef})
print("股利折现价格:", round(3.0 / (0.10 - 0.04), 4))
print(out.to_string(index=False, float_format=lambda x: f"{x:.6f}"))
print(f"样本内残差均值: {resid[:train].mean():.6f}")
print(f"样本外残差均值: {resid[train:].mean():.6f}")
print(f"样本外预测RMSE: {np.sqrt(np.mean(resid[train:]**2)):.6f}")
