# %% [markdown]
# # NSE pairs-trading correlation scan
#
# Ranks pairs of large NSE stocks by the correlation of their hourly returns, as the first step of a
# pairs-trading (mean reversion) study. The pairs-trading method and the cointegration, ADF and
# z-score steps follow Spencer Pao's tutorial notebook:
# https://github.com/SpencerPao/Quantitative_Strategies (Pairs Trading). That repository has no
# license, so its code is not copied here. Work through it there for the later steps.
#
# My changes: an NSE universe of about 90 stocks across sectors, hourly data from Yahoo Finance,
# return correlations instead of price correlations, duplicate and index columns removed, and a
# ranked list of the most correlated pairs.

# %%
# !pip install yfinance pandas matplotlib

# %%
from datetime import datetime

import matplotlib.pyplot as plt
import pandas as pd
import yfinance as yf

START = datetime(2024, 10, 24)
END = datetime(2026, 10, 22)
INTERVAL = "1h"  # Yahoo keeps about 730 days of hourly data


def get_closes(tickers, start=START, end=END, interval=INTERVAL):
    """Return one column of closing prices per ticker (adjusted close when Yahoo has it)."""
    frames = []
    for ticker in tickers:
        df = yf.download(ticker, start=start, end=end, interval=interval, progress=False)
        if df.empty:
            print(f"no data for {ticker}, skipped")
            continue
        column = "Adj Close" if "Adj Close" in df.columns else "Close"
        series = df[column]
        if isinstance(series, pd.DataFrame):  # newer yfinance returns a one-column frame
            series = series.iloc[:, 0]
        frames.append(series.rename(ticker))
    return pd.concat(frames, axis=1)


# %%
TICKERS = [
    # Large caps
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "SBIN.NS", "ITC.NS", "MARUTI.NS",
    "AXISBANK.NS", "BAJFINANCE.NS", "WIPRO.NS", "ONGC.NS", "SUNPHARMA.NS", "NTPC.NS",
    "HINDUNILVR.NS", "KOTAKBANK.NS", "ICICIBANK.NS", "BHARTIARTL.NS", "LT.NS", "HCLTECH.NS",
    "ASIANPAINT.NS", "TATASTEEL.NS", "POWERGRID.NS", "ULTRACEMCO.NS", "DRREDDY.NS",
    # Banks and insurance
    "INDUSINDBK.NS", "BANDHANBNK.NS", "FEDERALBNK.NS", "IDFCFIRSTB.NS", "PNB.NS",
    "BANKBARODA.NS", "YESBANK.NS", "HDFCLIFE.NS", "SBILIFE.NS", "ICICIPRULI.NS",
    # IT
    "TECHM.NS", "LTIM.NS", "COFORGE.NS", "MPHASIS.NS",
    # Pharma and healthcare
    "CIPLA.NS", "BIOCON.NS", "LUPIN.NS", "TORNTPHARM.NS", "GLENMARK.NS", "LAURUSLABS.NS",
    "APOLLOHOSP.NS", "DIVISLAB.NS",
    # Auto
    "TATAMOTORS.NS", "M&M.NS", "ASHOKLEY.NS", "EICHERMOT.NS", "BOSCHLTD.NS", "ESCORTS.NS",
    # FMCG
    "DABUR.NS", "BRITANNIA.NS", "GODREJCP.NS", "MARICO.NS", "COLPAL.NS", "NESTLEIND.NS",
    "PIDILITIND.NS",
    # Energy
    "IOC.NS", "BPCL.NS", "GAIL.NS", "PETRONET.NS", "ADANIGREEN.NS", "TATAPOWER.NS",
    # Metals and mining
    "HINDALCO.NS", "JSWSTEEL.NS", "SAIL.NS", "COALINDIA.NS", "VEDL.NS", "NATIONALUM.NS",
    # Real estate and infrastructure
    "DLF.NS", "SOBHA.NS", "GODREJPROP.NS", "OBEROIRLTY.NS", "IRB.NS",
    # Telecom and media
    "IDEA.NS", "SUNTV.NS", "INDUSTOWER.NS",
    # Indices, used only for the index comparison below
    "^NSEI", "^NSEBANK", "^CNXAUTO", "^CNXMETAL", "NIFTY_FIN_SERVICE.NS",
]

prices = get_closes(list(dict.fromkeys(TICKERS)))  # dict.fromkeys drops repeated tickers
print(prices.shape)
prices.tail()

# %%
# Correlate hourly returns, not prices: two trending price series look correlated even when
# their moves are unrelated.
stocks = prices.drop(columns=[c for c in prices.columns if c.startswith("^") or c.startswith("NIFTY_")])
corr_matrix = stocks.pct_change(fill_method=None).corr()

pairs = corr_matrix.stack().reset_index()
pairs.columns = ["stock_1", "stock_2", "correlation"]
pairs = pairs[pairs["stock_1"] != pairs["stock_2"]]
pairs = pairs[~pairs[["stock_1", "stock_2"]].apply(frozenset, axis=1).duplicated()]
pairs = pairs.sort_values("correlation", ascending=False)

print("Top 30 pairs by hourly-return correlation:")
pairs.head(30)

# %%
# Bank Nifty against Nifty Financial Services: closely related indices, as a sanity check.
plt.figure(figsize=(8, 5), dpi=120)
plt.plot(prices["^NSEBANK"], label="Bank Nifty")
plt.plot(prices["NIFTY_FIN_SERVICE.NS"], label="Nifty Financial Services")
plt.legend()
plt.title("Raw prices are on different scales; compare returns or ratios instead")
plt.show()

# %% [markdown]
# Next steps for a pair from the top of the list: test cointegration (Engle-Granger), check that the
# spread or ratio is stationary (ADF), then trade the z-score of the ratio with a holdout period and
# after-cost results. See the tutorial linked above for the method.
