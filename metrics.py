import numpy as np
import pandas as pd

PERIODS = 252


def cagr(returns: pd.Series, periods: int = PERIODS) -> float:
    total = (1 + returns).prod()
    tahun = len(returns) / periods
    return float(total ** (1 / tahun) - 1)


def annual_vol(returns: pd.Series, periods: int = PERIODS) -> float:
    return float(returns.std(ddof=1) * np.sqrt(periods))


def sharpe(returns: pd.Series, rf: float = 0.0, periods: int = PERIODS) -> float:
    excess = returns - rf / periods
    sd = excess.std(ddof=1)
    # std dari angka konstan di floating point bisa 1e-19, bukan 0 persis
    if np.isnan(sd) or sd < 1e-12:
        return float("nan")
    return float(excess.mean() / sd * np.sqrt(periods))


def max_drawdown(returns: pd.Series) -> float:
    equity = (1 + returns).cumprod()
    puncak = np.maximum(equity.cummax(), 1.0)
    return float((equity / puncak - 1).min())


def summary(returns: pd.Series, rf: float = 0.0) -> dict:
    return {
        "total_return": float((1 + returns).prod() - 1),
        "cagr": cagr(returns),
        "volatilitas": annual_vol(returns),
        "sharpe": sharpe(returns, rf),
        "max_drawdown": max_drawdown(returns),
    }
