# invest-backtest

Backtest sederhana buat strategi saham: SMA crossover (beli kalau rata-rata 20 hari di atas rata-rata 50 hari, selain itu pegang cash) dibandingkan dengan buy and hold. Ada hitungan biaya transaksi, dan metriknya CAGR, volatilitas, Sharpe, sama max drawdown.

Ini proyek belajar, bukan saran investasi.

## Jalanin

```
pip install -r requirements.txt

python -m backtest --simulate                 # pakai harga tiruan
python -m backtest --csv BBCA.JK.csv          # pakai data sendiri
python -m backtest --csv BBCA.JK.csv --fast 10 --slow 100 --cost-bps 20

python -m unittest discover -s tests
```

CSV-nya format Yahoo Finance (download dari tombol Historical Data), minimal ada kolom `Date` dan `Close`. Kalau ada `Adj Close` yang dipakai itu. Hasilnya masuk ke folder `hasil/` (tabel ringkasan dan grafik).

Catatan: di environment tempat aku bikin ini nggak ada internet, jadi script ini belum pernah aku coba dengan data pasar asli. Loader CSV-nya dites pakai file berformat Yahoo buatan sendiri.

## Yang aku temuin

Pakai harga tiruan (geometric brownian motion, jadi memang acak murni), aku jalanin `eksperimen_banyak_seed.py` di 300 seed:

- SMA lebih bagus dari buy and hold (dari sisi Sharpe) cuma di 31% seed
- Median Sharpe: buy and hold 0.44, SMA 0.23
- Median max drawdown: buy and hold -31%, SMA -24%

Jadi di harga acak strategi SMA nggak punya keunggulan, wajar karena nggak ada tren yang bisa ditebak. Drawdown-nya lebih kecil karena SMA sering lagi pegang cash, bukan karena pinter. Kalau jalanin satu seed doang hasilnya bisa kelihatan bagus atau jelek tergantung hoki, makanya aku tes banyak seed.

## Soal lookahead bias

Sinyal digeser 1 hari (`shift(1)`), jadi keputusan hari ini cuma pakai harga sampai kemarin. Kalau nggak digeser, hasil backtest kelihatan bagus banget tapi curang. Ada tes yang ngecek ini: harga di masa depan diubah, terus posisi di masa lalu nggak boleh ikut berubah.

## Struktur

```
backtest/data.py        load CSV dan simulasi harga
backtest/metrics.py     CAGR, vol, Sharpe, drawdown
backtest/strategies.py  buy and hold, SMA cross
backtest/engine.py      hitung return strategi + biaya
backtest/cli.py
tests/
```

Pas bikin tes, ketemu bug: Sharpe dari return konstan harusnya NaN, tapi malah keluar angka raksasa karena std-nya 1e-19 bukan 0. Udah dibenerin.

## Todo
- [ ] coba data saham IDX beneran
- [ ] strategi lain (momentum, RSI)
- [ ] walk-forward biar parameter nggak di-tune di data yang sama
