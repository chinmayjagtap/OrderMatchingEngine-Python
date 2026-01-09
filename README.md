# Trading Order Matching Engine (Python)

## Overview
This project implements an in-memory trading order matching engine that simulates the core functionality of a financial exchange. It supports multiple trade types, validates business rules, matches buy and sell orders using price–time priority, executes trades, generates execution reports, and safely handles concurrent order submissions.

The solution is designed to be:
- Thread-safe
- Extensible
- Testable using unit, integration, and stress tests
- Close to real-world exchange behavior

---

## Core Features

### Order Management
Each order contains:
- Order ID
- Trader ID
- Trade type (EQUITY, FOREX, CRYPTO)
- Order type (BUY, SELL)
- Price
- Quantity
- Country code
- Timestamp
- Status (PENDING, PARTIALLY_FILLED, FILLED, REJECTED)

### Validation Rules
Orders are validated before entering the order book:
- Allowed country codes only (US, UK, IN, SG, JP, DE, FR)
- Positive price and quantity
- Maximum order value per trade type:
  - EQUITY: 100,000
  - FOREX: 500,000
  - CRYPTO: 50,000

Invalid orders are rejected early.

### Matching Logic
- Matching occurs within the same trade type
- Buy price ≥ Sell price
- FIFO priority for same price
- Partial fills supported
- Orders stay active until fully filled

### Execution Report
- Each successful match generates a trade record
- Execution report includes:
  - Buy Order ID
  - Sell Order ID
  - Trade Type
  - Price
  - Quantity
  - Timestamp
- Exported as execution_report.csv

### Concurrency
- Supports concurrent order submission
- Global lock ensures order ID uniqueness
- Per trade-type order book locks ensure safe matching
- Prevents race conditions and inconsistent updates

---

## Project Structure

```
order_matching_engine/
├── engine.py
├── test_engine.py
├── test_engine1.py
├── test_engine2.py
├── test_stress.py
├── buy_orders.csv
├── sell_orders.csv
├── execution_report.csv
├── requirements.txt
└── README.md
```

---

## Test Files

### test_engine.py
- Hardcoded unit tests
- Covers basic matching, FIFO, partial fills

### test_engine1.py
- Reads buy_orders.csv and sell_orders.csv
- Performs CSV-based order matching

### test_engine2.py
- Performs CSV-based matching
- Generates execution_report.csv

### test_stress.py
- Submits 1000 BUY and 1000 SELL orders
- Uses multi-threading
- Measures execution time and concurrency safety

---

## Installation

### Create virtual environment (optional but recommended)
```
python -m venv venv
venv\Scripts\activate
```

### Install dependencies
```
pip install -r requirements.txt
```

---

## Running Tests

Run all tests:
```
pytest
```

Run specific tests:
```
pytest test_engine.py
pytest test_engine1.py
pytest test_engine2.py
pytest test_stress.py
```

To view stress test timing output:
```
pytest -s test_stress.py
```

---

## requirements.txt

```
pytest>=8.0.0
pandas>=2.0.0
```

---

## Summary
This project demonstrates a production-style order matching engine with correct validation, deterministic matching, execution reporting, and thread-safe concurrency handling. It is suitable for technical assessments and interview discussions.
