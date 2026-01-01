import os
import logging
from typing import Optional
from dotenv import load_dotenv
from colorama import Fore, Style, init
from bot import BasicBot

init(autoreset=True)
load_dotenv()

logger = logging.getLogger(__name__)

class TradingBotCLI:

    def __init__(self):
        self.bot = None
        self.api_key = os.getenv('BINANCE_API_KEY')
        self.api_secret = os.getenv('BINANCE_API_SECRET')
        self.testnet = os.getenv('USE_TESTNET', 'True').lower() == 'true'

        if not self.api_key or not self.api_secret:
            print(f"{Fore.RED}Error: Missing API credentials in .env file")
            print(f"{Fore.YELLOW}Please set BINANCE_API_KEY and BINANCE_API_SECRET")
            exit(1)

    def connect(self):
        try:
            print(f"\n{Fore.CYAN}Connecting to Binance {'Testnet' if self.testnet else 'Mainnet'}...")
            self.bot = BasicBot(self.api_key, self.api_secret, testnet=self.testnet)
            print(f"{Fore.GREEN}Connected successfully!")
        except Exception as e:
            print(f"{Fore.RED}Connection failed: {str(e)}")
            exit(1)

    def display_menu(self):
        print(f"\n{Fore.CYAN}{'='*50}")
        print(f"{Fore.CYAN}       BINANCE FUTURES TRADING BOT")
        print(f"{Fore.CYAN}{'='*50}")
        print(f"{Fore.WHITE}1. Place Market Order")
        print(f"{Fore.WHITE}2. Place Limit Order")
        print(f"{Fore.WHITE}3. Place Stop-Limit Order")
        print(f"{Fore.WHITE}4. Place OCO Order")
        print(f"{Fore.WHITE}5. Cancel Order")
        print(f"{Fore.WHITE}6. Check Order Status")
        print(f"{Fore.WHITE}7. View Open Orders")
        print(f"{Fore.WHITE}8. View Account Balance")
        print(f"{Fore.WHITE}9. Exit")
        print(f"{Fore.CYAN}{'='*50}")

    def get_input(self, prompt: str, input_type: type = str, required: bool = True) -> Optional[any]:
        while True:
            try:
                user_input = input(f"{Fore.YELLOW}{prompt}{Style.RESET_ALL}").strip()

                if not user_input and required:
                    print(f"{Fore.RED}Input cannot be empty")
                    continue

                if input_type == float:
                    return float(user_input)
                elif input_type == int:
                    return int(user_input)
                else:
                    return user_input
            except ValueError:
                print(f"{Fore.RED}Invalid input. Please enter a valid {input_type.__name__}")
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Operation cancelled")
                return None

    def place_market_order(self):
        print(f"\n{Fore.CYAN}--- MARKET ORDER ---")

        symbol = self.get_input("Enter symbol (e.g., BTCUSDT): ").upper()
        side = self.get_input("Enter side (BUY/SELL): ").upper()
        quantity = self.get_input("Enter quantity: ", float)

        is_valid, error_msg = self.bot.validate_input(symbol, side, quantity)
        if not is_valid:
            print(f"{Fore.RED}{error_msg}")
            return

        try:
            print(f"{Fore.CYAN}Executing order...")
            result = self.bot.place_market_order(symbol, side, quantity)
            self._print_order_result(result)
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}")

    def place_limit_order(self):
        print(f"\n{Fore.CYAN}--- LIMIT ORDER ---")

        symbol = self.get_input("Enter symbol (e.g., BTCUSDT): ").upper()
        side = self.get_input("Enter side (BUY/SELL): ").upper()
        quantity = self.get_input("Enter quantity: ", float)
        price = self.get_input("Enter price: ", float)

        is_valid, error_msg = self.bot.validate_input(symbol, side, quantity, price)
        if not is_valid:
            print(f"{Fore.RED}{error_msg}")
            return

        try:
            print(f"{Fore.CYAN}Executing order...")
            result = self.bot.place_limit_order(symbol, side, quantity, price)
            self._print_order_result(result)
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}")

    def place_stop_limit_order(self):
        print(f"\n{Fore.CYAN}--- STOP-LIMIT ORDER ---")

        symbol = self.get_input("Enter symbol (e.g., BTCUSDT): ").upper()
        side = self.get_input("Enter side (BUY/SELL): ").upper()
        quantity = self.get_input("Enter quantity: ", float)
        price = self.get_input("Enter limit price: ", float)
        stop_price = self.get_input("Enter stop price: ", float)

        is_valid, error_msg = self.bot.validate_input(symbol, side, quantity, price)
        if not is_valid:
            print(f"{Fore.RED}{error_msg}")
            return

        try:
            print(f"{Fore.CYAN}Executing order...")
            result = self.bot.place_stop_limit_order(symbol, side, quantity, price, stop_price)
            self._print_order_result(result)
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}")

    def place_oco_order(self):
        print(f"\n{Fore.CYAN}--- OCO ORDER ---")

        symbol = self.get_input("Enter symbol (e.g., BTCUSDT): ").upper()
        side = self.get_input("Enter side (BUY/SELL): ").upper()
        quantity = self.get_input("Enter quantity: ", float)
        price = self.get_input("Enter take-profit price: ", float)
        stop_price = self.get_input("Enter stop-loss price: ", float)

        is_valid, error_msg = self.bot.validate_input(symbol, side, quantity, price)
        if not is_valid:
            print(f"{Fore.RED}{error_msg}")
            return

        try:
            print(f"{Fore.CYAN}Executing order...")
            result = self.bot.place_oco_order(symbol, side, quantity, price, stop_price)
            self._print_order_result(result)
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}")

    def cancel_order(self):
        print(f"\n{Fore.CYAN}--- CANCEL ORDER ---")

        symbol = self.get_input("Enter symbol (e.g., BTCUSDT): ").upper()
        order_id = self.get_input("Enter order ID: ", int)

        try:
            print(f"{Fore.CYAN}Cancelling order...")
            result = self.bot.cancel_order(symbol, order_id)
            self._print_order_result(result)
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}")

    def check_order_status(self):
        print(f"\n{Fore.CYAN}--- CHECK ORDER STATUS ---")

        symbol = self.get_input("Enter symbol (e.g., BTCUSDT): ").upper()
        order_id = self.get_input("Enter order ID: ", int)

        try:
            result = self.bot.get_order_status(symbol, order_id)
            self._print_order_result(result)
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}")

    def view_open_orders(self):
        print(f"\n{Fore.CYAN}--- OPEN ORDERS ---")

        symbol = self.get_input("Enter symbol (leave empty for all): ", required=False)

        try:
            orders = self.bot.get_open_orders(symbol if symbol else None)

            if not orders:
                print(f"{Fore.YELLOW}No open orders")
                return

            print(f"\n{Fore.GREEN}Total open orders: {len(orders)}\n")
            for i, order in enumerate(orders, 1):
                print(f"{Fore.CYAN}Order {i}:")
                print(f"  ID: {order['order_id']}")
                print(f"  Symbol: {order['symbol']}")
                print(f"  Side: {order['side']}")
                print(f"  Type: {order['order_type']}")
                print(f"  Quantity: {order['quantity']}")
                print(f"  Price: {order['price']}")
                print(f"  Status: {order['status']}\n")
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}")

    def view_account_balance(self):
        print(f"\n{Fore.CYAN}--- ACCOUNT BALANCE ---")

        try:
            balance = self.bot.get_account_balance()

            print(f"{Fore.GREEN}Total Wallet Balance: ${balance['total_wallet_balance']:.2f}")
            print(f"{Fore.GREEN}Unrealized P&L: ${balance['total_unrealized_profit']:.2f}")
            print(f"{Fore.GREEN}Margin Level: {balance['margin_level']}\n")
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}")

    def _print_order_result(self, result: dict):
        print(f"\n{Fore.GREEN}{'='*50}")
        print(f"{Fore.GREEN}ORDER EXECUTED SUCCESSFULLY")
        print(f"{Fore.GREEN}{'='*50}")
        print(f"{Fore.CYAN}Order ID: {result['order_id']}")
        print(f"{Fore.CYAN}Symbol: {result['symbol']}")
        print(f"{Fore.CYAN}Side: {result['side']}")
        print(f"{Fore.CYAN}Type: {result['order_type']}")
        print(f"{Fore.CYAN}Quantity: {result['quantity']}")
        print(f"{Fore.CYAN}Price: {result['price']}")
        if result['stop_price'] > 0:
            print(f"{Fore.CYAN}Stop Price: {result['stop_price']}")
        print(f"{Fore.CYAN}Status: {result['status']}")
        print(f"{Fore.CYAN}Filled: {result['filled_quantity']}")
        print(f"{Fore.GREEN}{'='*50}\n")

    def run(self):
        self.connect()

        while True:
            self.display_menu()
            choice = self.get_input("Enter your choice (1-9): ")

            if choice == '1':
                self.place_market_order()
            elif choice == '2':
                self.place_limit_order()
            elif choice == '3':
                self.place_stop_limit_order()
            elif choice == '4':
                self.place_oco_order()
            elif choice == '5':
                self.cancel_order()
            elif choice == '6':
                self.check_order_status()
            elif choice == '7':
                self.view_open_orders()
            elif choice == '8':
                self.view_account_balance()
            elif choice == '9':
                print(f"{Fore.YELLOW}Exiting... Goodbye!")
                break
            else:
                print(f"{Fore.RED}Invalid choice. Please try again.")

if __name__ == '__main__':
    cli = TradingBotCLI()
    cli.run()