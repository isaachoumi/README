#!/usr/bin/env python3
"""Stock market research agent: fetches price history and summarizes trend, momentum, and risk for one or more tickers."""

import argparse
import json
import sys

import numpy as np
import pandas as pd
import yfinance as yf


def fetch_history(ticker: str, period: str = "1y") -> pd.DataFrame:
    df = yf.Ticker(ticker).history(period=period, auto_adjust=True)
    if df.empty:
        raise ValueError(f"no data returned for '{ticker}' (check the symbol)")
    return df


def compute_rsi(closes: pd.Series, window: int = 14) -> float:
    delta = closes.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / window, min_periods=window).mean()
    avg_loss = loss.ewm(alpha=1 / window, min_periods=window).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return float(rsi.iloc[-1])


def pct_change_over(closes: pd.Series, trading_days: int) -> float | None:
    if len(closes) <= trading_days:
        return None
    past = closes.iloc[-trading_days - 1]
    now = closes.iloc[-1]
    return (now / past - 1) * 100


def compute_indicators(df: pd.DataFrame) -> dict:
    closes = df["Close"]
    price = float(closes.iloc[-1])

    sma20 = closes.rolling(20).mean().iloc[-1] if len(closes) >= 20 else None
    sma50 = closes.rolling(50).mean().iloc[-1] if len(closes) >= 50 else None
    sma200 = closes.rolling(200).mean().iloc[-1] if len(closes) >= 200 else None

    daily_returns = closes.pct_change().dropna()
    volatility_annualized = float(daily_returns.std() * np.sqrt(252) * 100) if len(daily_returns) > 1 else None

    return {
        "price": price,
        "sma20": float(sma20) if sma20 is not None and not pd.isna(sma20) else None,
        "sma50": float(sma50) if sma50 is not None and not pd.isna(sma50) else None,
        "sma200": float(sma200) if sma200 is not None and not pd.isna(sma200) else None,
        "rsi14": compute_rsi(closes) if len(closes) >= 15 else None,
        "week52_high": float(closes.max()),
        "week52_low": float(closes.min()),
        "change_1d_pct": pct_change_over(closes, 1),
        "change_1m_pct": pct_change_over(closes, 21),
        "change_3m_pct": pct_change_over(closes, 63),
        "volatility_annualized_pct": volatility_annualized,
    }


def build_signal(ind: dict) -> str:
    price, sma50, sma200, rsi = ind["price"], ind["sma50"], ind["sma200"], ind["rsi14"]

    trend = "insufficient history for a trend read"
    if sma50 is not None and sma200 is not None:
        if price > sma50 > sma200:
            trend = "uptrend (price above both the 50- and 200-day averages)"
        elif price < sma50 < sma200:
            trend = "downtrend (price below both the 50- and 200-day averages)"
        else:
            trend = "mixed / no clear trend"

    momentum = ""
    if rsi is not None:
        if rsi >= 70:
            momentum = f", RSI {rsi:.0f} suggests overbought"
        elif rsi <= 30:
            momentum = f", RSI {rsi:.0f} suggests oversold"
        else:
            momentum = f", RSI {rsi:.0f} is neutral"

    return trend + momentum


def format_pct(x: float | None) -> str:
    return f"{x:+.2f}%" if x is not None else "n/a"


def format_price(x: float | None) -> str:
    return f"{x:.2f}" if x is not None else "n/a"


def analyze(ticker: str, period: str) -> dict:
    df = fetch_history(ticker, period)
    ind = compute_indicators(df)
    ind["ticker"] = ticker.upper()
    ind["signal"] = build_signal(ind)
    return ind


def print_report(ind: dict) -> None:
    print(f"\n=== {ind['ticker']} ===")
    print(f"Price: {format_price(ind['price'])}")
    print(f"  SMA20: {format_price(ind['sma20'])}   SMA50: {format_price(ind['sma50'])}   SMA200: {format_price(ind['sma200'])}")
    print(f"  RSI(14): {format_price(ind['rsi14'])}")
    print(f"  52w range: {format_price(ind['week52_low'])} - {format_price(ind['week52_high'])}")
    print(f"  Change 1d: {format_pct(ind['change_1d_pct'])}   1m: {format_pct(ind['change_1m_pct'])}   3m: {format_pct(ind['change_3m_pct'])}")
    print(f"  Annualized volatility: {format_pct(ind['volatility_annualized_pct'])}")
    print(f"  Signal: {ind['signal']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Study a stock's trend, momentum, and volatility from recent price history.")
    parser.add_argument("tickers", nargs="+", help="one or more ticker symbols, e.g. AAPL MSFT NVDA")
    parser.add_argument("--period", default="1y", help="history window passed to yfinance (default: 1y)")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON instead of a text report")
    args = parser.parse_args()

    results = []
    had_error = False
    for ticker in args.tickers:
        try:
            results.append(analyze(ticker, args.period))
        except Exception as exc:
            had_error = True
            print(f"error: {ticker}: {exc}", file=sys.stderr)

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for ind in results:
            print_report(ind)

    if had_error:
        sys.exit(1)


if __name__ == "__main__":
    main()
