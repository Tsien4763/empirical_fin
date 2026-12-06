import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 700
common = np.cumsum(rng.normal(0.0001, 0.009, n))
spread = np.zeros(n)
for t in range(1, n):
    spread[t] = 0.92 * spread[t - 1] + rng.normal(0, 0.012)
prices = pd.DataFrame({"A": 100 * np.exp(common + 0.5 * spread),
                       "B": 100 * np.exp(common - 0.5 * spread)})
log_spread = np.log(prices["A"]) - np.log(prices["B"])
# 当前价与过去60日统计量比较；不使用未来数据。
history_mean = log_spread.shift(1).rolling(60).mean()
history_std = log_spread.shift(1).rolling(60).std(ddof=1)
z = (log_spread - history_mean) / history_std
# 持仓状态机：越过1.5标准差建仓，回到0.3以内平仓。
position = np.zeros(n)
state = 0
for t in range(n):
    if np.isfinite(z.iloc[t]):
        if state == 0 and z.iloc[t] > 1.5:
            state = -1  # 空A、多B
        elif state == 0 and z.iloc[t] < -1.5:
            state = 1   # 多A、空B
        elif state != 0 and abs(z.iloc[t]) < 0.3:
            state = 0
    position[t] = state
weights = pd.DataFrame({"A": 0.5 * position, "B": -0.5 * position})
asset_returns = prices.pct_change().fillna(0.0)
# 当日权重只赚取下一交易日收益；首日没有旧仓位。
gross = (weights.shift(1).fillna(0.0) * asset_returns).sum(axis=1)
# 近似：只计目标权重变化，未计价格漂移造成的复位成交。
turnover = weights.diff().abs().sum(axis=1)
turnover.iloc[0] = weights.iloc[0].abs().sum()
fee_rate = 0.001
net = gross - fee_rate * turnover
# 最后一个观测点产生的新信号无法赚取未来收益，但会成交并强制平仓。
net.iloc[-1] -= fee_rate * weights.iloc[-1].abs().sum()
wealth = (1 + net).cumprod()
annual_vol = net.std(ddof=1) * np.sqrt(252)
annual_mean = net.mean() * 252
running_max = wealth.cummax().clip(lower=1.0)
result = pd.DataFrame([{"交易天数": n, "累计净收益%": (wealth.iloc[-1] - 1) * 100,
                        "年化平均日收益%": annual_mean * 100,
                        "年化波动%": annual_vol * 100,
                        "均值/波动": annual_mean / annual_vol if annual_vol else np.nan,
                        "最大回撤%": (wealth / running_max - 1).min() * 100,
                        "累计单边成交额/净资产": turnover.sum() + weights.iloc[-1].abs().sum()}])
print(result.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
print("模拟专门生成均值回归关系，结果不代表真实策略收益。")
