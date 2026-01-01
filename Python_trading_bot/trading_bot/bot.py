import logging
from typing import Dict, Optional, Any, Tuple
from datetime import datetime
from binance.um_futures import UMFutures
from binance.error import ClientError
import json

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class BasicBot:
    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        try:
            self.testnet = testnet
            if testnet:
                base_url = "https://testnet.binancefuture.com"
                self.client = UMFutures(key=api_key, secret=api_secret, base_url=base_url)
                self.base_url = base_url
            else:
                self.client = UMFutures(key=api_key, secret=api_secret)
                self.base_url = "https://fapi.binance.com"

            logger.info(f"Bot initialized | Testnet: {testnet} | Base URL: {self.base_url}")
            self._verify_connection()
        except Exception as e:
            logger.error(f"Failed to initialize bot: {str(e)}")
            raise

    def _verify_connection(self) -> bool:
        try:
            status = self.client.account()
            logger.info(f"Connection verified | Total Balance: {status.get('totalWalletBalance', 'Unknown')}")
            return True
        except ClientError as e:
            logger.error(f"API connection failed: {e.error_message}")
            raise

    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict[str, Any]:
        try:
            logger.info(f"Placing market order | Symbol: {symbol} | Side: {side} | Qty: {quantity}")
            order = self.client.new_order(
                symbol=symbol,
                side=side,
                type='MARKET',
                quantity=quantity
            )
            logger.info(f"Market order executed | Order ID: {order['orderId']} | Status: {order['status']}")
            return self._format_order_response(order, 'MARKET')
        except ClientError as e:
            logger.error(f"Order placement failed: {e.error_message}")
            raise

    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float, time_in_force: str = 'GTC') -> Dict[str, Any]:
        try:
            logger.info(f"Placing limit order | Symbol: {symbol} | Side: {side} | Qty: {quantity} | Price: {price}")
            order = self.client.new_order(
                symbol=symbol,
                side=side,
                type='LIMIT',
                timeInForce=time_in_force,
                quantity=quantity,
                price=price
            )
            logger.info(f"Limit order created | Order ID: {order['orderId']} | Status: {order['status']}")
            return self._format_order_response(order, 'LIMIT')
        except ClientError as e:
            logger.error(f"Limit order failed: {e.error_message}")
            raise

    def place_stop_limit_order(self, symbol: str, side: str, quantity: float, price: float, stop_price: float, time_in_force: str = 'GTC') -> Dict[str, Any]:
        try:
            logger.info(f"Placing stop-limit order | Symbol: {symbol} | Side: {side} | Stop: {stop_price} | Limit: {price}")
            order = self.client.new_order(
                symbol=symbol,
                side=side,
                type='STOP',
                timeInForce=time_in_force,
                quantity=quantity,
                price=price,
                stopPrice=stop_price
            )
            logger.info(f"Stop-limit order created | Order ID: {order['orderId']} | Status: {order['status']}")
            return self._format_order_response(order, 'STOP_LIMIT')
        except ClientError as e:
            logger.error(f"Stop-limit order failed: {e.error_message}")
            raise

    def place_oco_order(self, symbol: str, side: str, quantity: float, price: float, stop_price: float, stop_limit_price: Optional[float] = None) -> Dict[str, Any]:
        try:
            if stop_limit_price is None:
                stop_limit_price = stop_price
            logger.info(f"Placing OCO order | Symbol: {symbol} | Side: {side} | TP: {price} | SL: {stop_price}")
            order = self.client.new_order(
                symbol=symbol,
                side=side,
                type='LIMIT',
                timeInForce='GTC',
                quantity=quantity,
                price=price,
                stopPrice=stop_price,
                stopLimitPrice=stop_limit_price,
                stopLimitTimeInForce='GTC'
            )
            logger.info(f"OCO order created | Order ID: {order['orderId']}")
            return self._format_order_response(order, 'OCO')
        except ClientError as e:
            logger.error(f"OCO order failed: {e.error_message}")
            raise

    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        try:
            logger.info(f"Cancelling order | Symbol: {symbol} | Order ID: {order_id}")
            order = self.client.cancel_order(symbol=symbol, orderId=order_id)
            logger.info(f"Order cancelled | Order ID: {order_id} | Status: {order['status']}")
            return self._format_order_response(order, 'CANCELLED')
        except ClientError as e:
            logger.error(f"Failed to cancel order: {e.error_message}")
            raise

    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        try:
            order = self.client.query_order(symbol=symbol, orderId=order_id)
            logger.info(f"Retrieved order status | Order ID: {order_id} | Status: {order['status']}")
            return self._format_order_response(order, order.get('type', 'UNKNOWN'))
        except ClientError as e:
            logger.error(f"Failed to get order status: {e.error_message}")
            raise

    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        try:
            if symbol:
                orders = self.client.get_orders(symbol=symbol)
                logger.info(f"Retrieved {len(orders)} open orders for {symbol}")
            else:
                orders = self.client.get_orders()
                logger.info(f"Retrieved {len(orders)} open orders")
            return [self._format_order_response(order, order.get('type', 'UNKNOWN')) for order in orders]
        except ClientError as e:
            logger.error(f"Failed to get open orders: {e.error_message}")
            raise

    def get_account_balance(self) -> Dict[str, Any]:
        try:
            account = self.client.account()
            logger.info(f"Retrieved account balance")
            return {
                'total_wallet_balance': float(account['totalWalletBalance']),
                'total_unrealized_profit': float(account['totalUnrealizedProfit']),
                'margin_level': float(account.get('marginLevel', 0)),
                'positions': account.get('positions', [])
            }
        except ClientError as e:
            logger.error(f"Failed to get account balance: {e.error_message}")
            raise

    def _format_order_response(self, order: Dict, order_type: str) -> Dict[str, Any]:
        return {
            'timestamp': datetime.now().isoformat(),
            'order_id': order.get('orderId'),
            'symbol': order.get('symbol'),
            'side': order.get('side'),
            'order_type': order_type,
            'quantity': float(order.get('origQty', 0)),
            'price': float(order.get('price', 0)),
            'stop_price': float(order.get('stopPrice', 0)),
            'status': order.get('status'),
            'filled_quantity': float(order.get('executedQty', 0)),
            'average_price': float(order.get('avgPrice', 0)),
            'commission': float(order.get('commission', 0)),
            'raw_response': order
        }

    def validate_input(self, symbol: str, side: str, quantity: float, price: Optional[float] = None) -> Tuple[bool, str]:
        if side not in ['BUY', 'SELL']:
            return False, "Side must be 'BUY' or 'SELL'"
        if quantity <= 0:
            return False, "Quantity must be greater than 0"
        if price is not None and price <= 0:
            return False, "Price must be greater than 0"
        if not symbol or not isinstance(symbol, str):
            return False, "Invalid symbol format"
        logger.info(f"Input validation passed | Symbol: {symbol} | Side: {side} | Qty: {quantity}")
        return True, ""