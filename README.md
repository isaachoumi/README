# Stock Market Agent

A small CLI agent that studies stocks for you (étudie le marché de bourse) — trend, momentum, and volatility, in plain language.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python3 stock_agent.py AAPL MSFT NVDA
python3 stock_agent.py TSLA --period 6mo
python3 stock_agent.py TSLA --json
```

For each ticker it reports:
- current price vs. the 20/50/200-day moving averages
- RSI(14), flagged as overbought (>=70) or oversold (<=30)
- 52-week high/low and 1-day / 1-month / 3-month price change
- annualized volatility
- a one-line plain-language signal combining trend + momentum

Data comes from Yahoo Finance via `yfinance` — no API key needed, but it does need outbound network access to `finance.yahoo.com`.
