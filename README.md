A lightweight, production-ready Python wrapper for the Binance USDT-M Futures API. This bot simplifies complex order types (Market, Limit, Stop-Limit, OCO) and provides built-in logging and input validation for secure trading.

Key Features..
Multi-Order Support: Seamlessly execute Market, Limit, Stop-Limit, and OCO (One-Cancels-Other) orders.

Safety First: Includes a validate_input layer to check quantities and prices before they hit the exchange.

Dual-Environment: Switch between Testnet (paper trading) and Mainnet with a single boolean flag.

Account Management: One-click retrieval of wallet balances, unrealized PnL, and current positions.

Automated Logging: Tracks every API call and execution status in trading_bot.log
