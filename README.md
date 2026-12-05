#HI WARGA GITHUB COMEL DAN MENGGEMASKAN JANGAN DIHUJAT YAKK

# invest-backtest

ini projek gabut doang yak Backtest simple unvest: SMA crossover (beli kalau rata-rata 20 hari di atas rata-rata 50 hari, dilain itu pegang cash) dibandingkan dengan buy and hold. hitungan biaya transaksi, dan metriknya CAGR, volatilitas, Sharpe, sama max drawdown.

ini projext gabut doang yakkk.

## Jalanin

```
pip install -r requirements.txt

python -m backtest --simulate                 # pake harga tiruan
python -m backtest --csv BBCA.JK.csv          # pake data sendiri
python -m backtest --csv BBCA.JK.csv --fast 10 --slow 100 --cost-bps 20

python -m unittest discover -s tests
```

CSV nya format Yahoo Finance download dari tombol Historical Data, minimal ada kolom "Date" dan "Close". Kalau ada "Adj Close" yang dipakai itu. Hasilnya masuk ke folder hasil/tabel ringkasan dan grafik.

noted: di environment yg aku bikin script ini belum pernah tak coba dengan data pasar asli. Loader CSV nya dites pakai data dummy.
## Yang tak temuin

Pakai harga tiruan (geometric brownian motion, jadi memang acak murni), aku jalanin "eksperimen_seed.py" di 300 seed:
- SMA lebih bagus dari buy and hold (dari sisi Sharpe) cuma di 31% seed
- Median Sharpe: buy and hold 0.44, SMA 0.23
- Median max drawdown: buy and hold -31%, SMA -24%

Jadi pas di harga acak strategi SMA nggak ada keunggulan, karena nggak ada tren yang ditebak. Drawdown nya lebih kecil karena SMA sering lagi pegang cash, bukan karena pinter. Kalau jalanin satu seed doang hasilnya bisa kelihatan bagus atau jelek tergantung hoki, makanya tak tes banyak seed.

## perkara lookahead bias

Sinyal digeser 1 hari (shift(1)), jadi keputusan hari ini cuma pake harga sampai kemarin. kalo nggak digeser, hasil backtest kelihatan bagus banget tapi curang. Ada tes yang ngecek ini: harga di masa depan diubah, terus posisi di masa lalu nggak boleh ikut berubah.

## Struktur

```
backtest/data.py        load CSV dan simulasi harga
backtest/metrics.py     CAGR, vol, Sharpe, drawdown
backtest/strategies.py  buy and hold, SMA cross
backtest/engine.py      hitung return strategi + biaya
backtest/cli.py
tests/
```
Pas bikin tes, ketemu bug: Sharpe dari return konstan harusnya NaN,  malah keluar angka raksasa karena std-nya 1e-19 bukan 0. Udah dibenerin.

## saran dari ara lucu yak
- [ ] coba data saham IDX beneran
- [ ] strategi lain (momentum, RSI)
- [ ] walk forward biar parameter nggak di tune di data yang sama
- [ ] sekian terima gaji jangan lupa subrek.
