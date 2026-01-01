import os
from dotenv import load_dotenv
from bot import BasicBot

load_dotenv()

def example_basic_orders():
    print("=== Example: Basic Orders ===\n")

    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')

    bot = BasicBot(api_key, api_secret, testnet=True)

    print("Account Balance:")
    balance = bot.get_account_balance()
    print(f"Total Balance: ${balance['total_wallet_balance']:.2f}")
    print(f"Unrealized P&L: ${balance['total_unrealized_profit']:.2f}\n")

    print("Placing a market buy order for 0.01 BTC at market price:")
    try:
        market_order = bot.place_market_order('BTCUSDT', 'BUY', 0.01)
        print(f"Order ID: {market_order['order_id']}")
        print(f"Status: {market_order['status']}\n")
    except Exception as e:
        print(f"Error: {e}\n")

    print("Placing a limit sell order:")
    try:
        limit_order = bot.place_limit_order('BTCUSDT', 'SELL', 0.01, 45000)
        print(f"Order ID: {limit_order['order_id']}")
        print(f"Status: {limit_order['status']}\n")
    except Exception as e:
        print(f"Error: {e}\n")

def example_advanced_orders():
    print("=== Example: Advanced Orders ===\n")

    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')

    bot = BasicBot(api_key, api_secret, testnet=True)

    print("Placing a stop-limit order:")
    try:
        stop_limit = bot.place_stop_limit_order(
            symbol='BTCUSDT',
            side='SELL',
            quantity=0.01,
            price=40000,
            stop_price=42000
        )
        print(f"Order ID: {stop_limit['order_id']}")
        print(f"Status: {stop_limit['status']}\n")
    except Exception as e:
        print(f"Error: {e}\n")

    print("Placing an OCO (One-Cancels-Other) order:")
    try:
        oco_order = bot.place_oco_order(
            symbol='BTCUSDT',
            side='BUY',
            quantity=0.01,
            price=50000,
            stop_price=35000
        )
        print(f"Order ID: {oco_order['order_id']}")
        print(f"Status: {oco_order['status']}\n")
    except Exception as e:
        print(f"Error: {e}\n")

def example_order_management():
    print("=== Example: Order Management ===\n")

    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')

    bot = BasicBot(api_key, api_secret, testnet=True)

    print("Getting all open orders:")
    try:
        open_orders = bot.get_open_orders()
        print(f"Total open orders: {len(open_orders)}")
        for order in open_orders:
            print(f"  - ID: {order['order_id']}, Symbol: {order['symbol']}, Status: {order['status']}\n")
    except Exception as e:
        print(f"Error: {e}\n")

    print("Checking specific order status:")
    try:
        order_status = bot.get_order_status('BTCUSDT', 12345)
        print(f"Order Status: {order_status['status']}")
        print(f"Filled Quantity: {order_status['filled_quantity']}\n")
    except Exception as e:
        print(f"Error: {e}\n")

    print("Cancelling an order:")
    try:
        cancelled = bot.cancel_order('BTCUSDT', 12345)
        print(f"Order cancelled: {cancelled['order_id']}\n")
    except Exception as e:
        print(f"Error: {e}\n")

def example_input_validation():
    print("=== Example: Input Validation ===\n")

    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')

    bot = BasicBot(api_key, api_secret, testnet=True)

    test_cases = [
        ('BTCUSDT', 'BUY', 0.01, 45000),
        ('ETHUSDT', 'SELL', 0.5, 3000),
        ('BTCUSDT', 'INVALID', 0.01, 45000),
        ('BTCUSDT', 'BUY', -0.01, 45000),
        ('BTCUSDT', 'BUY', 0.01, -45000),
    ]

    for symbol, side, quantity, price in test_cases:
        is_valid, error_msg = bot.validate_input(symbol, side, quantity, price)
        status = "VALID" if is_valid else f"INVALID - {error_msg}"
        print(f"Input({symbol}, {side}, {quantity}, {price}): {status}")

if __name__ == '__main__':
    print("Binance Trading Bot Examples\n")
    
    try:
        example_basic_orders()
        print("\n" + "="*50 + "\n")
        example_advanced_orders()
        print("\n" + "="*50 + "\n")
        example_order_management()
        print("\n" + "="*50 + "\n")
        example_input_validation()
    except Exception as e:
        print(f"Fatal error: {e}")