import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .data import load_prices, simulate_prices
from .engine import run
from .metrics import summary
from .strategies import buy_and_hold, sma_cross


def jalankan(prices, fast, slow, cost_bps, rf=0.0):
    bh = run(prices, buy_and_hold(prices), cost_bps)
    sma = run(prices, sma_cross(prices, fast, slow), cost_bps)
    tabel = pd.DataFrame(
        {"buy_and_hold": summary(bh["ret_strategi"], rf), f"sma_{fast}_{slow}": summary(sma["ret_strategi"], rf)}
    ).T
    tabel["jumlah_trade"] = [1, int(sma["posisi"].diff().abs().fillna(0).sum() + abs(sma["posisi"].iloc[0]))]
    return tabel, bh, sma


def main(argv=None):
    p = argparse.ArgumentParser(description="Backtest SMA crossover vs buy and hold")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--csv", type=Path, help="CSV harga (kolom Date dan Close/Adj Close)")
    src.add_argument("--simulate", action="store_true", help="pakai harga tiruan")
    p.add_argument("--fast", type=int, default=20)
    p.add_argument("--slow", type=int, default=50)
    p.add_argument("--cost-bps", type=float, default=10.0)
    p.add_argument("--rf", type=float, default=0.0, help="risk-free rate tahunan, mis. 0.05")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--out-dir", type=Path, default=Path("hasil"))
    a = p.parse_args(argv)

    prices = simulate_prices(seed=a.seed) if a.simulate else load_prices(a.csv)
    tabel, bh, sma = jalankan(prices, a.fast, a.slow, a.cost_bps, a.rf)

    a.out_dir.mkdir(parents=True, exist_ok=True)
    tabel.to_csv(a.out_dir / "ringkasan.csv")
    ekuitas = pd.DataFrame({"buy_and_hold": (1 + bh["ret_strategi"]).cumprod(),
                            f"sma_{a.fast}_{a.slow}": (1 + sma["ret_strategi"]).cumprod()})
    ekuitas.to_csv(a.out_dir / "ekuitas.csv")
    ax = ekuitas.plot(figsize=(9, 4.5))
    ax.set_title("Nilai Rp1 yang diinvestasikan")
    ax.set_xlabel("")
    plt.tight_layout()
    plt.savefig(a.out_dir / "ekuitas.png", dpi=120)

    fmt = tabel.copy()
    for k in ["total_return", "cagr", "volatilitas", "max_drawdown"]:
        fmt[k] = (fmt[k] * 100).map("{:.1f}%".format)
    fmt["sharpe"] = fmt["sharpe"].map("{:.2f}".format)
    print(fmt.to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
