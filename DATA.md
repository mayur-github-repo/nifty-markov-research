# Data

No market data is stored in this repository. Every file the scripts read lives under `data/` (ignored by git) and is
downloaded from a public source with the commands below. Run them from the repository root after setting up the
virtual environment (see README.md).

Some datasets carry a licence of "Unknown", "other" or CC BY-NC. Use them for private research only and do not
republish them. Check each dataset's own page before you use it.

## The core dataset: NIFTY 50 and India VIX minute bars (needed by most scripts)

- Kaggle dataset `debashis74017/nifty-50-minute-data`, version 18, licence CC0:
  https://www.kaggle.com/datasets/debashis74017/nifty-50-minute-data
- Holds `NIFTY 50_minute.csv` (2015-01-09 09:15 to 2026-05-15, 1,048,738 rows), `NIFTY 50_day.csv` (1990-07-03 to
  2026-05-19), the 5, 15 and 60 minute NIFTY files, `INDIA VIX_minute.csv` and six sector indices (BANK, AUTO, FMCG, IT,
  METAL, PHARMA), all as `date,open,high,low,close,volume`.
- Pin version 18. Newer versions run past 2026-05-15 and would change every result.
- kagglehub fetches public datasets without a login. The whole dataset is 874 MB, so fetch file by file:

```bash
mkdir -p data
.venv/bin/python -c "import kagglehub,shutil; [shutil.copy(kagglehub.dataset_download('debashis74017/nifty-50-minute-data/versions/18', path=f), 'data/'+f) for f in ['NIFTY 50_day.csv','NIFTY 50_minute.csv','INDIA VIX_minute.csv','NIFTY 50_5minute.csv','NIFTY 50_15minute.csv','NIFTY 50_60minute.csv']]"
```

The sector files (`NIFTY BANK_minute.csv` and the others) are fetched by `13_kill_test.py` when it finds them missing.

For the Colab notebooks, put the same files in a Drive folder and set `DATA_DIR` in the first code cell, or set the
`NIFTY_DATA_DIR` environment variable when running `colab/notebook1_final.py` or `colab/notebook2_final.py` locally.

## Daily series from Yahoo Finance (yfinance)

| file under `data/` | what it is | command |
|---|---|---|
| `NIFTY 50_yahoo_daily.csv` | `^NSEI` daily bars from 2015, NSE's official close; extends the Kaggle daily file past May 2026 | `.venv/bin/python 11_forward_test.py --refresh` |
| `INDIA VIX_yahoo_daily.csv` | `^INDIAVIX` daily from 2008 | `.venv/bin/python 30_vol_forecast.py --refresh` |
| `SENSEX_yahoo_daily.csv` | `^BSESN` daily | `.venv/bin/python 13_kill_test.py` |
| `etf/` | Indian and US ETF histories for rows 67-68 | `.venv/bin/python 67_giordano.py --stage data` |

Yahoo drops a row dated today before 16:00 IST, so refresh after that time.

## Option and stock data used by later rows

| folder or file under `data/` | source | how to fetch |
|---|---|---|
| `kaggle_nifty100_5min/` | Kaggle `debashis74017/stock-market-data-nifty-100-stocks-5-min-data`, version 13, CC0 | `KAGGLEHUB_CACHE="$PWD/data/kaggle_nifty100_5min/cache" .venv/bin/python -c "import kagglehub; print(kagglehub.dataset_download('debashis74017/stock-market-data-nifty-100-stocks-5-min-data/versions/13'))"` |
| `options/kaggle_amogharyan10/NIFTY_options.csv` | Kaggle `amogharyan10/nifty-daily-options-data-apr-2026`, version 1, MIT; NSE daily NIFTY option records 2001-2026 | `.venv/bin/python -c "import kagglehub; print(kagglehub.dataset_download('amogharyan10/nifty-daily-options-data-apr-2026/versions/1', path='NIFTY_options.csv', output_dir='data/options/kaggle_amogharyan10'))"` |
| `options/kaggle_ayushsacri/` | Kaggle `ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024`, version 1, licence Unknown; 1-minute NIFTY and BANKNIFTY weekly option bars 2020-2024 | `kagglehub.dataset_download('ayushsacri/indian-nifty-and-banknifty-options-data-2020-2024/versions/1', path=<file>)`, one file per call (about 7 GB in all; see `option_chain_loader.py` and `banknifty_chain_loader.py`) |
| `options/kaggle_rahultr1/` | Kaggle `rahultr1/nifty-options-weekly-1min-2025-01-01-to-2026-07-25`, version 1, licence Unknown; 1-minute NIFTY weekly options 2025-2026 | `.venv/bin/python -c "import kagglehub; print(kagglehub.dataset_download('rahultr1/nifty-options-weekly-1min-2025-01-01-to-2026-07-25/versions/1', path='dhan_historical_options_1min_20260725.csv', output_dir='data/options/kaggle_rahultr1'))"`, then `dhan_loader.py` builds its cache |
| `options/nifty_1y_1min.xlsx` | GitHub `rajmaurya0904/bhav`, file `sample_data/nifty_1y_1min.xlsx` (1-minute ATM options, Jul 2025 to Jun 2026) | `curl -fL -o data/options/nifty_1y_1min.xlsx https://raw.githubusercontent.com/rajmaurya0904/bhav/main/sample_data/nifty_1y_1min.xlsx` |
| `options/sensex/bse/` | BSE equity-derivatives bhavcopy, one file per day | `.venv/bin/python sensex_loader.py --download-bse` |
| `options/sensex/codepyx23/`, `options/sensex/rissin/` | Hugging Face `codepyx23/india-index-options-1m` (CC BY-NC 4.0) and `rissin/nse-options-intraday` (licence other) | `.venv/bin/python sensex_loader.py --download` |
| `options/sensex/independent/` | Kaggle `sandeepkapri/sensex-minute-data-08-mar-2018-to-22-mar-2024` | `.venv/bin/python sensex_loader.py --download-independent` |
| NSE F&O bhavcopies | NSE archive, fetched day by day with a pause between files | `45_real_price_check.py`, `48_expiry_day.py`, `82_fetch.py` (each fetches what it needs) |
| `eod2_data/` | GitHub `BennyThadikaran/eod2_data`, NSE daily stock prices | `git clone --depth 1 https://github.com/BennyThadikaran/eod2_data data/eod2_data` |
| `row91_indices/` | niftyindices.com daily index closes | `.venv/bin/python 91_corr_pairs.py --fetch` |
| `fo_stocks_2021-12-31.csv` | NSE F&O bhavcopy for 2021-12-31 | `.venv/bin/python 20_stock_screen.py` |

The forward-collection scripts (`27_collect_1515.py`, `33_collect_0915.py`, `collect_1min.py`) only build new files
from Yahoo's last 7 days of minute bars. They need no account.

## What the results depend on

The reports in `results/` were produced on the versions pinned above. A different version, or an unpinned clone of a
moving source, can shift row counts and every number after it. Each report states the date range it read.
