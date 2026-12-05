import pandas as pd


def buy_and_hold(prices: pd.Series) -> pd.Series:
    return pd.Series(1.0, index=prices.index)


def sma_cross(prices: pd.Series, fast: int = 20, slow: int = 50) -> pd.Series:
  
    """Posisi 1 kalau MA cepat di atas MA lambat, selain itu 0.
    Sinyal digeser 1 hari (shift) supaya keputusan hari ini cuma pakai harga sampai kemarin.
    Tanpa shift hasilnya kelihatan bagus tapi sebenarnya curang lookahead bias.
    """
    
    if fast >= slow:
        raise ValueError("fast harus lebih kecil dari slow")
    ma_cepat = prices.rolling(fast).mean()
    ma_lambat = prices.rolling(slow).mean()
    sinyal = (ma_cepat > ma_lambat).astype(float)
    return sinyal.shift(1).fillna(0.0)
