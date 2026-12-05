"""Jalankan backtest SMA vs buy and hold di 300 harga acak. Harga acak tidak punya tren yang
bisa ditebak, jadi strategi teknikal seharusnya tidak menang secara konsisten."""
import numpy as np

from backtest.cli import jalankan
from backtest.data import simulate_prices

sharpe_bh, sharpe_sma, dd_bh, dd_sma = [], [], [], []
for seed in range(1, 301):
    tabel, _, _ = jalankan(simulate_prices(seed=seed), 20, 50, 10.0)
    sharpe_bh.append(tabel.loc["buy_and_hold", "sharpe"])
    sharpe_sma.append(tabel.loc["sma_20_50", "sharpe"])
    dd_bh.append(tabel.loc["buy_and_hold", "max_drawdown"])
    dd_sma.append(tabel.loc["sma_20_50", "max_drawdown"])

sharpe_bh, sharpe_sma = np.array(sharpe_bh), np.array(sharpe_sma)
print("Median Sharpe  buy_and_hold:", round(float(np.median(sharpe_bh)), 2),
      "| sma_20_50:", round(float(np.median(sharpe_sma)), 2))
print("SMA lebih baik dari buy_and_hold (Sharpe) di", f"{np.mean(sharpe_sma > sharpe_bh)*100:.0f}%", "dari 300 seed")
print("Median max drawdown  buy_and_hold:", f"{np.median(dd_bh)*100:.1f}%", "| sma_20_50:", f"{np.median(dd_sma)*100:.1f}%")
