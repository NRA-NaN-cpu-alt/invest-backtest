import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from backtest.cli import main
from backtest.data import load_prices, simulate_prices
from backtest.engine import run
from backtest.metrics import annual_vol, cagr, max_drawdown, sharpe
from backtest.strategies import buy_and_hold, sma_cross


def seri(nilai):
    return pd.Series(nilai, index=pd.bdate_range("2024-01-01", periods=len(nilai)), dtype=float)


class TestMetrics(unittest.TestCase):
    def test_cagr_setahun_return_konstan(self):
        r = seri([0.001] * 252)
        self.assertAlmostEqual(cagr(r), 1.001**252 - 1, places=9)

    def test_cagr_dua_tahun(self):
        r = seri([0.0005] * 504)
        self.assertAlmostEqual(cagr(r), 1.0005**252 - 1, places=9)

    def test_max_drawdown_contoh_tangan(self):
        harga = seri([100, 120, 60, 90])
        self.assertAlmostEqual(max_drawdown(harga.pct_change().dropna()), -0.5)

    def test_max_drawdown_naik_terus_nol(self):
        self.assertEqual(max_drawdown(seri([0.01] * 50)), 0.0)

    def test_drawdown_dihitung_dari_modal_awal(self):
        # langsung turun di hari pertama: puncak = modal awal, bukan nilai setelah turun
        self.assertAlmostEqual(max_drawdown(seri([-0.1, 0.02])), -0.1)

    def test_sharpe_tanpa_volatilitas_nan(self):
        self.assertTrue(np.isnan(sharpe(seri([0.001] * 100))))

    def test_volatilitas_diskalakan(self):
        r = seri([0.01, -0.01] * 100)
        self.assertAlmostEqual(annual_vol(r), r.std(ddof=1) * np.sqrt(252))


class TestStrategi(unittest.TestCase):
    def test_tidak_ada_lookahead(self):
        harga = simulate_prices(n=300, seed=3)
        asli = sma_cross(harga, 5, 20)
        ubah = harga.copy()
        ubah.iloc[200:] *= 3  # ubah masa depan
        baru = sma_cross(ubah, 5, 20)
        # posisi sampai hari ke-200 tidak boleh berubah
        pd.testing.assert_series_equal(asli.iloc[:201], baru.iloc[:201])

    def test_posisi_nol_sebelum_ma_lambat_terisi(self):
        pos = sma_cross(simulate_prices(n=200), 5, 30)
        self.assertTrue((pos.iloc[:30] == 0).all())

    def test_fast_harus_lebih_kecil(self):
        with self.assertRaises(ValueError):
            sma_cross(simulate_prices(n=100), 50, 20)

    def test_tren_naik_dapat_posisi(self):
        harga = seri(np.linspace(100, 200, 200))
        self.assertEqual(sma_cross(harga, 5, 20).iloc[-1], 1.0)


class TestEngine(unittest.TestCase):
    def test_buy_hold_tanpa_biaya_sama_dengan_harga(self):
        harga = simulate_prices(n=200, seed=2)
        hasil = run(harga, buy_and_hold(harga), cost_bps=0)
        ekuitas_akhir = (1 + hasil["ret_strategi"]).prod()
        self.assertAlmostEqual(ekuitas_akhir, harga.iloc[-1] / harga.iloc[0])

    def test_biaya_mengurangi_hasil(self):
        harga = simulate_prices(n=500, seed=4)
        pos = sma_cross(harga, 10, 40)
        murah = (1 + run(harga, pos, 0)["ret_strategi"]).prod()
        mahal = (1 + run(harga, pos, 50)["ret_strategi"]).prod()
        self.assertLess(mahal, murah)

    def test_biaya_masuk_di_hari_pertama(self):
        harga = seri([100, 100, 100])
        hasil = run(harga, seri([1, 1, 1]), cost_bps=100)
        self.assertAlmostEqual(hasil["ret_strategi"].iloc[0], -0.01)
        self.assertAlmostEqual(hasil["ret_strategi"].iloc[1], 0.0)


class TestData(unittest.TestCase):
    def tulis(self, isi):
        d = tempfile.mkdtemp()
        p = Path(d) / "x.csv"
        p.write_text(isi)
        return p

    def test_format_yahoo_pakai_adj_close(self):
        baris = ["Date,Open,High,Low,Close,Adj Close,Volume"]
        for i in range(40):
            tgl = (pd.Timestamp("2024-01-01") + pd.Timedelta(days=i)).strftime("%Y-%m-%d")
            baris.append(f"{tgl},1,1,1,{100 + i},{90 + i},1000")
        s = load_prices(self.tulis("\n".join(baris)))
        self.assertEqual(s.iloc[0], 90)

    def test_baris_rusak_dibuang(self):
        baris = ["Date,Close"]
        for i in range(40):
            tgl = (pd.Timestamp("2024-01-01") + pd.Timedelta(days=i)).strftime("%Y-%m-%d")
            baris.append(f"{tgl},{100 + i}")
        baris += ["2024-03-01,null", "tanggal-ngaco,50", "2024-03-02,-5"]
        s = load_prices(self.tulis("\n".join(baris)))
        self.assertEqual(len(s), 40)

    def test_kolom_hilang_dan_terlalu_sedikit(self):
        with self.assertRaises(ValueError):
            load_prices(self.tulis("Date,Volume\n2024-01-01,5\n"))
        with self.assertRaises(ValueError):
            load_prices(self.tulis("Date,Close\n2024-01-01,5\n2024-01-02,6\n"))

    def test_simulasi_reproducible(self):
        pd.testing.assert_series_equal(simulate_prices(seed=5), simulate_prices(seed=5))


class TestCli(unittest.TestCase):
    def test_simulate_menghasilkan_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(main(["--simulate", "--out-dir", tmp]), 0)
            for f in ["ringkasan.csv", "ekuitas.csv", "ekuitas.png"]:
                self.assertTrue((Path(tmp) / f).exists(), f)


if __name__ == "__main__":
    unittest.main()
