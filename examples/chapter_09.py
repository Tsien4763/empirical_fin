import numpy as np
import pandas as pd
from scipy.stats import norm


def call_greeks(S, K, tau, r, vol):
    if tau <= 1e-12:
        return max(S-K, 0.0), float(S > K), 0.0, 0.0
    root = np.sqrt(tau)
    d1 = (np.log(S/K)+(r+0.5*vol**2)*tau)/(vol*root)
    d2 = d1-vol*root
    price = S*norm.cdf(d1)-K*np.exp(-r*tau)*norm.cdf(d2)
    delta = norm.cdf(d1)
    gamma = norm.pdf(d1)/(S*vol*root)
    theta = -S*norm.pdf(d1)*vol/(2*root)-r*K*np.exp(-r*tau)*norm.cdf(d2)
    return price, delta, gamma, theta

rng = np.random.default_rng(19)
S0, K, r = 100.0, 100.0, 0.03
T, Th, steps = 0.5, 0.75, 126
dt = T/steps
vol_target, vol_hedge, realized_vol, drift = 0.23, 0.21, 0.26, 0.06
stock_cost_rate, option_cost_rate = 0.0005, 0.002
n0 = -100.0
S = np.empty(steps+1)
S[0] = S0
for i in range(steps):
    S[i+1] = S[i]*np.exp((drift-0.5*realized_vol**2)*dt
                          +realized_vol*np.sqrt(dt)*rng.standard_normal())

p0, d0, g0, _ = call_greeks(S0, K, T, r, vol_target)
ph, dh, gh, _ = call_greeks(S0, K, Th, r, vol_hedge)
nh = -n0*g0/gh
ns = -(n0*d0+nh*dh)
# 现金包括收到目标期权权利金，所有交易均以中间价记账。
initial_cost = option_cost_rate*(abs(n0)*p0+abs(nh)*ph)+stock_cost_rate*abs(ns)*S0
cash = -n0*p0-nh*ph-ns*S0-initial_cost
initial_equity = cash+n0*p0+nh*ph+ns*S0
rows = []
total_cost = initial_cost
attribution = dict(delta=0.0, gamma=0.0, theta=0.0, interest=0.0, residual=0.0)
for i in range(steps):
    t = i*dt
    p0, d0, g0, th0 = call_greeks(S[i], K, T-t, r, vol_target)
    ph, dh, gh, thh = call_greeks(S[i], K, Th-t, r, vol_hedge)
    p0_next, _, _, _ = call_greeks(S[i+1], K, T-t-dt, r, vol_target)
    ph_next, _, _, _ = call_greeks(S[i+1], K, Th-t-dt, r, vol_hedge)
    ds = S[i+1]-S[i]
    interest = cash*(np.exp(r*dt)-1.0)
    cash += interest
    delta_pnl = (n0*d0+nh*dh+ns)*ds
    gamma_pnl = 0.5*(n0*g0+nh*gh)*ds**2
    theta_pnl = (n0*th0+nh*thh)*dt
    mark_change = n0*(p0_next-p0)+nh*(ph_next-ph)+ns*ds
    residual = mark_change-delta_pnl-gamma_pnl-theta_pnl
    attribution["delta"] += delta_pnl
    attribution["gamma"] += gamma_pnl
    attribution["theta"] += theta_pnl
    attribution["interest"] += interest
    attribution["residual"] += residual
    if i < steps-1:
        _, d0n, g0n, _ = call_greeks(S[i+1], K, T-(t+dt), r, vol_target)
        _, dhn, ghn, _ = call_greeks(S[i+1], K, Th-(t+dt), r, vol_hedge)
        new_nh = -n0*g0n/ghn if ghn > 1e-10 else 0.0
        new_ns = -(n0*d0n+new_nh*dhn)
        dh_trade, ds_trade = new_nh-nh, new_ns-ns
        cost = option_cost_rate*abs(dh_trade)*ph_next+stock_cost_rate*abs(ds_trade)*S[i+1]
        cash -= dh_trade*ph_next+ds_trade*S[i+1]+cost
        nh, ns = new_nh, new_ns
        total_cost += cost
    rows.append((i+1, S[i+1], nh, ns))

# 到期支付目标期权，平掉对冲期权和股票。
final_target = max(S[-1]-K, 0.0)
final_hedge = call_greeks(S[-1], K, Th-T, r, vol_hedge)[0]
close_cost = option_cost_rate*abs(nh)*final_hedge+stock_cost_rate*abs(ns)*S[-1]
cash += n0*final_target+nh*final_hedge+ns*S[-1]-close_cost
total_cost += close_cost
pnl = cash  # 策略从零初始资金出发，初始交易成本已付
attributed = sum(attribution.values())-total_cost
summary = pd.DataFrame({"项目": ["期末标的", "期初建仓后净值", "Delta 项", "Gamma 项", "Theta 项",
                                  "现金利息", "高阶及离散残差", "全部交易成本", "最终 PnL", "归因核对误差"],
                        "数值": [S[-1], initial_equity, attribution["delta"], attribution["gamma"],
                                 attribution["theta"], attribution["interest"], attribution["residual"],
                                 total_cost, pnl, pnl-attributed]})
print(summary.to_string(index=False, float_format="%.6f"))
print("\n末五次收盘持仓（目标期权到期结算前）")
print(pd.DataFrame(rows[-5:], columns=["步", "现价", "对冲期权份数", "股票股数"])
      .to_string(index=False, float_format="%.4f"))
