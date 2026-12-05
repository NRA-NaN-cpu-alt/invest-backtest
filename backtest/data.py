import numpy as np
import pandas as pd


def load_prices(path) -> pd.Series:
    """Baca CSV harga (format Yahoo Finance: Date, Close / Adj Close). Pakai Adj Close kalau ada."""
    df = pd.read_csv(path)
    df.columns = [c.strip().lower() for c in df.columns]
    if "date" not in df.columns:
        raise ValueError("kolom 'date' tidak ada di CSV")
    for kolom in ("adj close", "adj_close", "close"):
        if kolom in df.columns:
            break
    else:
        raise ValueError("kolom 'close' atau 'adj close' tidak ada di CSV")

    harga = pd.Series(
        pd.to_numeric(df[kolom], errors="coerce").values,
        index=pd.to_datetime(df["date"], errors="coerce"),
        name="close",
    )
    harga = harga[harga.index.notna()].dropna()
    harga = harga[~harga.index.duplicated(keep="first")].sort_index()
    harga = harga[harga > 0]
    if len(harga) < 30:
        raise ValueError(f"data terlalu sedikit ({len(harga)} baris), minimal 30")
    return harga


def simulate_prices(n=1000, mu=0.08, sigma=0.20, seed=1, s0=100.0) -> pd.Series:
    """Harga tiruan dengan geometric brownian motion. Cuma buat demo, bukan data pasar."""
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(n)
    r = (mu - 0.5 * sigma**2) / 252 + sigma / np.sqrt(252) * z
    idx = pd.bdate_range("2020-01-01", periods=n)
    return pd.Series(s0 * np.exp(np.cumsum(r)), index=idx, name="close")
