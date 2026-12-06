"""
THE COST MODEL. One place, verified against the live charge sheets on 2026-09-17.

Why this file exists
--------------------
Every script takes its cost from here and nowhere else. Costs are taken at a zero-brokerage discount broker,
so every strategy is judged at that broker's figure: index futures 0.057% of contract
value per round trip; options OPTION_RT_PCT_OF_PREMIUM percent of the premium per round trip, which
is the statutory charge plus half the quoted bid-ask spread crossed on each leg.

Rates (sources: zerodha.com/charges read 2026-09-17; NSE levies page; NSE circular FA64232)
  STT   options  0.15% of the SELL premium            (raised from 0.10% on 1 Apr 2026)
        futures  0.05% of the SELL contract value     (raised from 0.02% on 1 Apr 2026)
        equity   0.025% on the sell (intraday), 0.1% on BOTH sides (delivery)
  NSE   options  0.03553% of premium turnover, both sides
        futures  0.00183% of turnover, both sides
        equity   0.00307% of turnover, both sides (0.00297% before NSE raised it; per two brokers' published charge pages, checked 2026-10-02)
  SEBI  Rs 10 per crore of turnover, i.e. 0.0001%
  IPFT  Rs 50 per crore of option premium, Rs 10 per crore of futures turnover
  Stamp options 0.003% of the BUY premium; futures 0.002%; equity delivery 0.015%, intraday 0.003%
  GST   18% on (brokerage + exchange charge + SEBI fee + IPFT)
  Brokerage per executed order: a zero-brokerage discount broker and Shoonya 0, Zerodha and Dhan 20
    (Zerodha futures is 0.03% or Rs 20, whichever is lower, so Rs 20 binds on a full lot.)

Everything except brokerage and its GST is statutory and identical at every broker.
That is why broker choice moves a futures round trip by under half a basis point, and
moves an option round trip by a third.

Run it to print the table:  .venv/bin/python costs.py
"""
BROKERAGE = {"discount": 0.0, "shoonya": 0.0, "zerodha": 20.0, "dhan": 20.0}
DEFAULT_BROKER = "discount"   # judge every strategy at the cheapest real broker
OPTION_RT_PCT_OF_PREMIUM = 0.39   # percent of premium per option round trip at the discount broker: statutory charges on the
                                  # legs plus half the quoted bid-ask spread crossed on each leg, in and out


def _gst(*charges):
    return 0.18 * sum(charges)


def option_round_trip(premium_in, premium_out, legs=1, broker=DEFAULT_BROKER):
    """Rupees to open and close `legs` option legs. premium_* are rupee totals across all legs.
    Assumes the position is SOLD to open (the premium seller's case); for a bought option the
    STT lands on the closing sale instead and the total is within a rupee of this."""
    b = BROKERAGE[broker] * 2 * legs
    stt = 0.0015 * premium_in
    txn = 0.0003553 * (premium_in + premium_out)
    sebi = 0.000001 * (premium_in + premium_out)
    ipft = 0.0000050 * (premium_in + premium_out)
    stamp = 0.00003 * premium_out
    return b + stt + txn + sebi + ipft + stamp + _gst(b, txn, sebi, ipft)


def option_round_trip_bse(premium_in, premium_out, legs=1, broker=DEFAULT_BROKER):
    """Rupees to open and close `legs` BSE index-option legs (SENSEX, BANKEX), SOLD to open, as option_round_trip but at
    BSE's own exchange transaction charge. premium_* are rupee totals across all legs. Added 2026-10-02 for row 70
    (results/70_sensex_close_dip.md); no other function in this file was changed.

    Exchange  0.0325% of premium turnover, both sides: "BSE: 0.0325% (on premium)" (the broker's published charges page, read 2026-10-02;
              zerodha.com/charges shows the same), which is BSE's own rate: "Sensex Options (All Expiries) Rs. 3,250 per
              crore of premium turnover value", BSE notice 20240927-37 of 27 Sep 2024, effective 1 Oct 2024 (filed to NSE as
              nsearchives.nseindia.com/corporate/BSE_27092024184037_NSEintimation.pdf). NSE's is 0.03553%.
    STT, stamp, SEBI and GST as in option_round_trip: STT 0.15% of the sell premium, stamp 0.003% of the buy premium,
              SEBI Rs 10 a crore, GST 18% on (brokerage + exchange charge + SEBI fee).
    No IPFT: the Rs 50 a crore Investor Protection Fund Trust charge in option_round_trip is NSE's levy (zerodha.com/charges
              lists it under NSE); were it charged here too it would add 0.0005% of premium a side, under Rs 0.10 on a SENSEX
              straddle lot.
    Not included: the bid-ask spread, which row 70 adds as a stated share of each leg's price."""
    b = BROKERAGE[broker] * 2 * legs
    stt = 0.0015 * premium_in
    txn = 0.000325 * (premium_in + premium_out)
    sebi = 0.000001 * (premium_in + premium_out)
    stamp = 0.00003 * premium_out
    return b + stt + txn + sebi + stamp + _gst(b, txn, sebi)


# THE BID-ASK SPREAD, measured (row 62, results/62_real_spread.md, 2026-10-02). Half the quoted spread of the at-the-money NIFTY
# weekly option, in rupees per unit, paid on each leg on the way in and again on the way out (a two-leg straddle round trip of one
# lot pays 2 legs x 2 sides x lot x this). Medians of 94 days of NSE option-chain snapshots, 2023-08 to 2025-12, stable by half-year
# (Rs 0.075 to 0.10 at 15:00-15:30). The 09:15 minute itself was never quoted, so an order there keeps the cautious Rs 0.50.
OPTION_HALF_SPREAD_FIRST_MINUTE = 0.50


def option_half_spread(hhmm: str = "12:00", days_to_expiry: int = 2) -> float:
    """Rs per unit per side for an at-the-money NIFTY weekly option traded at clock time hhmm ('HH:MM', India time)."""
    if hhmm < "09:16":
        return OPTION_HALF_SPREAD_FIRST_MINUTE      # the first minute: unmeasured
    if hhmm < "09:20":
        return 0.125                                # 09:16-09:20: measured on only 7 days
    if days_to_expiry <= 0:
        return 0.075 if hhmm < "14:00" else 0.025   # expiry day
    if days_to_expiry == 1:
        return 0.075
    return 0.10                                     # ordinary days, 09:20-15:30 (90th percentile Rs 0.15)


def futures_round_trip(notional, broker=DEFAULT_BROKER):
    """Rupees to buy and sell one futures position of this contract value."""
    b = BROKERAGE[broker] * 2
    stt = 0.0005 * notional
    txn = 0.0000183 * 2 * notional
    sebi = 0.000001 * 2 * notional
    ipft = 0.000001 * 2 * notional
    stamp = 0.00002 * notional
    return b + stt + txn + sebi + ipft + stamp + _gst(b, txn, sebi, ipft)


def equity_round_trip(notional, delivery=False, broker=DEFAULT_BROKER):
    """Rupees to buy and sell a cash equity position. Delivery is what any overnight hold pays."""
    b = BROKERAGE[broker] * 2 if not delivery else 0.0     # delivery is free at all four brokers
    stt = (0.001 * 2 if delivery else 0.00025) * notional
    txn = 0.0000307 * 2 * notional
    sebi = 0.000001 * 2 * notional
    stamp = (0.00015 if delivery else 0.00003) * notional
    return b + stt + txn + sebi + stamp + _gst(b, txn, sebi)


def etf_round_trip(notional, kind="equity"):
    """Rupees to buy and later sell (delivery) one Indian ETF position of this value at the discount broker. Added 2026-10-02
    for row 68 (results/67_giordano.md); no other function in this file was changed.

    kind  "equity"         an equity-oriented fund: at least 65% in shares of listed Indian companies
                           (NIFTYBEES, JUNIORBEES, BANKBEES, PSUBNKBEES, INFRABEES)
          "international"  foreign shares (MON100, HNGSNGBEES): not equity-oriented under the tax law, so no STT
          "gold"           (GOLDBEES)   "gilt" (LTGILTBEES)   "liquid" (LIQUIDBEES)

    Every rate below is from a page read on 2026-10-02:
      STT    0.001% of the SALE value, kind "equity" only. NSE circular NSE/FATAX/73524 of 31 March 2026, row 2A: "Sale of
             a unit of an equity oriented fund" settled by actual delivery, 0.001 per cent, payable by the seller, not
             changed by the Finance Act 2026 (nsearchives.nseindia.com/content/circulars/FATAX73524.pdf). The circular
             has no row for units of any other fund, so gold, gilt, liquid and international ETFs pay none; Bajaj AMC
             says the same: STT "does not ordinarily apply to gold, silver, debt or other non-equity ETFs"
             (bajajamc.com/knowledge-centre/taxation-of-exchange-traded-funds). "Equity oriented" means at least 65%
             of the fund in "equity shares of domestic companies listed on a recognised stock exchange" (Income-tax
             Act section 112A, Explanation, incometaxindia.gov.in/w/section-112a-54).
      Stamp  0.015% of the BUY value: "0.015% or Rs.1500 per crore on buy side only" (the broker's published charges page, equity
             delivery; the Indian Stamp Act rate for any security bought for delivery).
      NSE    0.00307% of turnover, both sides; SEBI Rs 10 a crore (0.0001%); GST 18% on (brokerage + exchange + SEBI):
             the equity rates already in this file, as row 68 registers them. On 2026-10-02 the broker's published charges page and
             zerodha.com/charges both showed NSE delivery at 0.00307%, 0.0001% a side more: Rs 0.40 on a Rs 2 lakh
             round trip, left out so that nothing already in this file changes.
      DP     Rs 20 + 18% GST = Rs 23.60 per ISIN per day sold: "A flat charge of Rs 20 per Debit Transaction +
             applicable GST" (the broker's published charges page), levied "per demat debit instruction per ISIN per day"
             (the broker's published charges page). A flat rupee amount, so
             it weighs more on small trades.
      Brokerage: nil for delivery (the broker's published charges page).
    Not included: the bid-ask spread, which no part of this project has measured for Indian ETFs."""
    kinds = ("equity", "international", "gold", "gilt", "liquid")
    if kind not in kinds:
        raise ValueError(f"kind must be one of {kinds}")
    b = 0.0                                              # delivery brokerage at the discount broker
    stt = 0.00001 * notional if kind == "equity" else 0.0
    txn = 0.0000307 * 2 * notional
    sebi = 0.000001 * 2 * notional
    stamp = 0.00015 * notional
    dp = 20.0 * 1.18                                     # Rs 20 + 18% GST per ISIN per day sold = Rs 23.60
    return b + stt + txn + sebi + stamp + dp + _gst(b, txn, sebi)


def futures_rt_pct(broker=DEFAULT_BROKER, notional=1_750_000):
    return futures_round_trip(notional, broker) / notional * 100


def option_rt_pct_of_premium(premium_in, premium_out, legs=1, broker=DEFAULT_BROKER):
    return option_round_trip(premium_in, premium_out, legs, broker) / premium_in * 100


if __name__ == "__main__":
    print(__doc__.split("Run it")[0])
    lot, spot = 75, 23400
    print(f"{'':34s} {'Discount':>12s} {'Zerodha':>12s}")
    rows = [
        ("one option leg, premium Rs 100 x 75", lambda b: option_round_trip(7500, 7500, 1, b), 7500),
        ("weekly ATM straddle, 2 legs", lambda b: option_round_trip(0.01382*spot*lot, 0.01175*spot*lot, 2, b), 0.01382*spot*lot),
    ]
    for label, fn, base in rows:
        f, z = fn("discount"), fn("zerodha")
        print(f"{label:34s} Rs {f:8.2f}  Rs {z:8.2f}   = {f/base*100:.3f}% / {z/base*100:.3f}% of premium")
    for label, notional in (("NIFTY futures lot, Rs 17.5 lakh", 1_750_000), ("NIFTY futures, Rs 1 lakh", 100_000)):
        f, z = futures_round_trip(notional, "discount"), futures_round_trip(notional, "zerodha")
        print(f"{label:34s} Rs {f:8.2f}  Rs {z:8.2f}   = {f/notional*100:.4f}% / {z/notional*100:.4f}% of value")
    for label, kw in (("equity intraday, Rs 1 lakh", dict(delivery=False)), ("equity delivery, Rs 1 lakh", dict(delivery=True))):
        f = equity_round_trip(100_000, broker="discount", **kw)
        z = equity_round_trip(100_000, broker="zerodha", **kw)
        print(f"{label:34s} Rs {f:8.2f}  Rs {z:8.2f}   = {f/1000:.4f}% / {z/1000:.4f}% of value")
