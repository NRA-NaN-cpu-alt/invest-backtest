import pandas as pd


def run(prices: pd.Series, position: pd.Series, cost_bps: float = 10.0) -> pd.DataFrame:
    """Hitung return harian strategi. cost_bps = biaya per perubahan posisi (1 bps = 0.01%)."""
    ret = prices.pct_change().dropna()
    pos = position.reindex(ret.index).fillna(0.0)
    turnover = pos.diff().abs()
    turnover.iloc[0] = abs(pos.iloc[0])
    biaya = turnover * cost_bps / 10_000
    return pd.DataFrame({"ret_aset": ret, "posisi": pos, "ret_strategi": pos * ret - biaya})
