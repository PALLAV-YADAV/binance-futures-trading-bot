# Binance Futures Demo Trading Bot

A Python CLI application for placing MARKET and LIMIT orders on Binance USDⓈ-M Futures Demo Trading environment with strict validation, structured logging, reusable architecture, and rich terminal output.

---

## Features

* MARKET and LIMIT order support
* BUY and SELL order execution
* Binance USDⓈ-M Futures Demo Trading integration
* Custom REST client implementation
* HMAC SHA256 request signing
* Exchange-rule validation using `/fapi/v1/exchangeInfo`
* Structured logging with request timing
* Rich terminal output using Rich
* Dry-run mode for safe validation
* Robust error handling and input validation
* Layered architecture (CLI → Service → Client)

---

## Technical Highlights

* Direct Binance REST API integration (without relying on high-level SDK abstractions)
* Exchange filter validation before order placement
* Separation of concerns across CLI, Service, Client, Validation, and Logging layers
* Signed request authentication using Binance HMAC SHA256 signatures
* Execution timing for API requests
* Reusable and maintainable project structure

---

## Project Structure

```text
TradingBot/
├── bot/
│   ├── __init__.py
│   ├── client.py
│   ├── config.py
│   ├── exceptions.py
│   ├── logging_config.py
│   ├── service.py
│   └── validators.py
│
├── logs/
│   └── trading_bot.log
│
├── cli.py
├── README.md
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Setup

### 1. Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
BINANCE_FUTURES_BASE_URL=https://demo-fapi.binance.com

BINANCE_API_KEY=YOUR_API_KEY
BINANCE_API_SECRET=YOUR_API_SECRET

BINANCE_RECV_WINDOW=5000
BINANCE_TIMEOUT=15
BINANCE_LOG_FILE=logs/trading_bot.log
```

---

## Usage

### Place a MARKET Order

```bash
python cli.py BTCUSDT BUY MARKET 0.001
```

### Place a LIMIT Order

```bash
python cli.py BTCUSDT SELL LIMIT 0.001 --price 120000
```

### Validate Without Sending an Order (Dry Run)

```bash
python cli.py BTCUSDT BUY MARKET 0.001 --dry-run
```

---

## Example Output

### MARKET Order

```text
Order Request

symbol      BTCUSDT
side        BUY
type        MARKET
quantity    0.001

SUCCESS Order request completed.

orderId     13680295057
status      NEW
symbol      BTCUSDT
side        BUY
type        MARKET
```

### Dry Run

```text
Validated Payload

symbol      BTCUSDT
side        BUY
type        MARKET
quantity    0.001

DRY RUN No order was sent.
```

---

## Logging

Logs are written to:

```text
logs/trading_bot.log
```

The log file captures:

* Request summaries
* API requests
* API responses
* Execution time
* Validation failures
* Network errors
* Binance API errors

Example:

```text
REQUEST | GET /fapi/v1/exchangeInfo
REQUEST COMPLETED | 0.904s
RESPONSE | status=200

REQUEST | POST /fapi/v1/order
REQUEST COMPLETED | 0.144s
RESPONSE | status=200
```

---

## Validation Rules

The application validates:

* Symbol existence
* Order side (BUY/SELL)
* Order type (MARKET/LIMIT)
* Quantity precision
* Price precision
* Minimum quantity requirements
* Exchange trading rules
* Required LIMIT order price

Orders failing validation are rejected before submission.

---

## Assumptions

* Designed for Binance USDⓈ-M Futures Demo Trading environment.
* API credentials are provided through environment variables.
* LIMIT orders use `GTC` (Good Till Cancelled).
* Quantity and price are validated against Binance exchange filters.
* Dry-run mode performs validation without sending an order.

---

## Deliverables Included

* Source Code
* README.md
* requirements.txt
* MARKET Order Log
* LIMIT Order Log

---

## Future Improvements

Potential enhancements include:

* Stop-Limit Orders
* TWAP Execution Strategy
* Interactive CLI Menus
* Web Dashboard
* Position Monitoring
* Order Cancellation Support
* Automated Trading Strategies

---

## Author

Pallav Yadav

Built as part of the Python Developer Application Task for Binance Futures Trading Bot implementation.