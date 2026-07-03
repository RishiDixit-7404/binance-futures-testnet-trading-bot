# Binance Futures Testnet Trading Bot

## Overview
A simplified CLI trading bot for the Binance Futures Testnet (USDT-M) that allows users to place **MARKET** and **LIMIT** orders. The application is built with a clean, modular architecture, separating the API client layer, input validation, order placement logic, and the command-line interface.

## Setup
1. Clone the repository and install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create a `.env` file in the project root with your Binance Demo Trading credentials:
   ```env
   BINANCE_API_KEY=your_api_key_here
   BINANCE_API_SECRET=your_api_secret_here
   ```
   > **Note:** Generate these keys from Binance's **Demo Trading / Futures Testnet** API Management section. As of late 2025, Binance migrated the testnet base URL from `testnet.binancefuture.com` to `demo.binance.com` / `demo-fapi.binance.com`.

## How to Run
The bot offers both a command-line interface and a web-based frontend.

### Web Frontend (Streamlit)
To launch the interactive web application, run:
```bash
streamlit run app.py
```
This will open a UI in your browser where you can intuitively configure and place orders.

### Command-Line Interface (CLI)
Use the `cli.py` entry point to place orders from the terminal.

**Place a MARKET Order:**
```bash
python3 cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 1
```

**Place a LIMIT Order:**
```bash
python3 cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 30000
```

## Project Structure
```text
├── bot/
│   ├── __init__.py
│   ├── client.py         # Binance API client wrapper & request signing
│   ├── logging_config.py # File and console logger setup
│   ├── orders.py         # Order placement logic
│   └── validators.py     # Pure-function input validation
├── logs/
│   └── trading_bot.log   # Auto-generated log file
├── app.py                # Streamlit web frontend entry point
├── cli.py                # CLI entry point (argparse)
├── requirements.txt      # Project dependencies
└── README.md             # Documentation
```

## Assumptions
- **USDT-Margined Pairs Only:** The application assumes trading is restricted to USDT-M pairs. Symbol validation explicitly requires the symbol to end in `USDT` (e.g., `BTCUSDT`).
- **Testnet Liquidity Behavior:** It has been observed that placing a `MARKET` order on the demo/testnet environment may sometimes return a status of `NEW` with a zero `executedQty` rather than an immediate `FILLED`. This is a known behavior of the testnet's order-book/liquidity simulation and not an application bug.
- **Security:** The `.env` file is strictly required and must be gitignored. No API credentials are hardcoded anywhere in the source code.

## Logs
All API requests, responses, and validation failures are logged to both the console and a dedicated file located at `logs/trading_bot.log`. 

The log format is standardized as:
`timestamp | level | logger name | message`  
*(e.g., `2026-07-03 17:30:17 | INFO | orders | Placing LIMIT order for BTCUSDT...`)*
