import logging
import time
from typing import List, Dict, Optional
from bot import BasicBot

logger = logging.getLogger(__name__)

class GridTradingStrategy:
    def __init__(self, bot: BasicBot, symbol: str, grid_levels: int = 5, grid_range: float = 0.05):
        self.bot = bot
        self.symbol = symbol
        self.grid_levels = grid_levels
        self.grid_range = grid_range
        self.orders = []

    def create_grid_orders(self, base_price: float, quantity_per_level: float):
        step = (base_price * self.grid_range) / self.grid_levels
        logger.info(f"Creating grid strategy for {self.symbol} | Base: {base_price} | Levels: {self.grid_levels}")

        for level in range(1, self.grid_levels + 1):
            buy_price = base_price - (step * level)
            sell_price = base_price + (step * level)

            try:
                buy_order = self.bot.place_limit_order(
                    self.symbol,
                    'BUY',
                    quantity_per_level,
                    buy_price
                )
                self.orders.append(buy_order)
                logger.info(f"Grid buy order {level}: {buy_price}")

                sell_order = self.bot.place_limit_order(
                    self.symbol,
                    'SELL',
                    quantity_per_level,
                    sell_price
                )
                self.orders.append(sell_order)
                logger.info(f"Grid sell order {level}: {sell_price}")

            except Exception as e:
                logger.error(f"Failed to create grid level {level}: {str(e)}")

    def cancel_all_orders(self):
        for order in self.orders:
            try:
                self.bot.cancel_order(self.symbol, order['order_id'])
                logger.info(f"Cancelled order: {order['order_id']}")
            except Exception as e:
                logger.error(f"Failed to cancel order {order['order_id']}: {str(e)}")

class DCAStrategy:
    def __init__(self, bot: BasicBot, symbol: str, interval_seconds: int = 300):
        self.bot = bot
        self.symbol = symbol
        self.interval_seconds = interval_seconds
        self.orders = []

    def execute_dca(self, quantity_per_order: float, num_orders: int, use_market: bool = True):
        logger.info(f"Starting DCA strategy | Symbol: {self.symbol} | Orders: {num_orders}")

        for i in range(num_orders):
            try:
                if use_market:
                    order = self.bot.place_market_order(
                        self.symbol,
                        'BUY',
                        quantity_per_order
                    )
                else:
                    order = self.bot.place_limit_order(
                        self.symbol,
                        'BUY',
                        quantity_per_order,
                        price=0
                    )

                self.orders.append(order)
                logger.info(f"DCA order {i+1}/{num_orders} executed | Order ID: {order['order_id']}")

                if i < num_orders - 1:
                    logger.info(f"Next order in {self.interval_seconds} seconds...")
                    time.sleep(self.interval_seconds)

            except Exception as e:
                logger.error(f"DCA order {i+1} failed: {str(e)}")

class ScalpingStrategy:
    def __init__(self, bot: BasicBot, symbol: str, profit_target_percent: float = 0.5):
        self.bot = bot
        self.symbol = symbol
        self.profit_target_percent = profit_target_percent
        self.active_positions = []

    def open_position(self, quantity: float, entry_price: float):
        try:
            buy_order = self.bot.place_limit_order(
                self.symbol,
                'BUY',
                quantity,
                entry_price
            )

            exit_price = entry_price * (1 + self.profit_target_percent / 100)

            self.active_positions.append({
                'entry_order_id': buy_order['order_id'],
                'entry_price': entry_price,
                'exit_price': exit_price,
                'quantity': quantity
            })

            logger.info(f"Scalping position opened | Entry: {entry_price} | Exit: {exit_price}")
            return buy_order

        except Exception as e:
            logger.error(f"Failed to open scalping position: {str(e)}")

    def close_position(self, position: Dict):
        try:
            sell_order = self.bot.place_limit_order(
                self.symbol,
                'SELL',
                position['quantity'],
                position['exit_price']
            )

            logger.info(f"Exit order placed | Order ID: {sell_order['order_id']}")
            return sell_order

        except Exception as e:
            logger.error(f"Failed to close position: {str(e)}")

class RangeTradingStrategy:
    def __init__(self, bot: BasicBot, symbol: str, support: float, resistance: float):
        self.bot = bot
        self.symbol = symbol
        self.support = support
        self.resistance = resistance
        self.buy_orders = []
        self.sell_orders = []

    def setup_range_trades(self, quantity: float, num_levels: int = 3):
        step = (self.resistance - self.support) / (num_levels + 1)

        for level in range(1, num_levels + 1):
            buy_price = self.support + (step * level)
            sell_price = self.resistance - (step * (num_levels - level))

            try:
                buy_order = self.bot.place_limit_order(
                    self.symbol,
                    'BUY',
                    quantity,
                    buy_price
                )
                self.buy_orders.append(buy_order)
                logger.info(f"Buy order at {buy_price}")

                sell_order = self.bot.place_limit_order(
                    self.symbol,
                    'SELL',
                    quantity,
                    sell_price
                )
                self.sell_orders.append(sell_order)
                logger.info(f"Sell order at {sell_price}")

            except Exception as e:
                logger.error(f"Failed to create range order level {level}: {str(e)}")

    def get_range_stats(self) -> Dict:
        return {
            'support': self.support,
            'resistance': self.resistance,
            'range_width': self.resistance - self.support,
            'active_buy_orders': len(self.buy_orders),
            'active_sell_orders': len(self.sell_orders)
        }

if __name__ == '__main__':
    import os
    from dotenv import load_dotenv

    load_dotenv()

    api_key = os.getenv('BINANCE_API_KEY')
    api_secret = os.getenv('BINANCE_API_SECRET')

    print("Advanced Trading Strategies Examples")
    print("=" * 50)

    try:
        bot = BasicBot(api_key, api_secret, testnet=True)

        print("\n1. Grid Trading Strategy")
        print("-" * 50)
        grid = GridTradingStrategy(bot, 'BTCUSDT', grid_levels=3, grid_range=0.10)
        
        print("\n2. Dollar-Cost Averaging Strategy")
        print("-" * 50)
        dca = DCAStrategy(bot, 'BTCUSDT', interval_seconds=10)
        
        print("\n3. Scalping Strategy")
        print("-" * 50)
        scalping = ScalpingStrategy(bot, 'BTCUSDT', profit_target_percent=0.5)
        
        print("\n4. Range Trading Strategy")
        print("-" * 50)
        range_trading = RangeTradingStrategy(bot, 'BTCUSDT', support=40000, resistance=50000)

    except Exception as e:
        logger.error(f"Failed to initialize strategies: {str(e)}")