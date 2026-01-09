from enum import Enum
from threading import Lock
from collections import defaultdict, deque
from datetime import datetime
import pandas as pd # type: ignore


class TradeType(Enum):
    EQUITY = "EQUITY"
    FOREX = "FOREX"
    CRYPTO = "CRYPTO"


class OrderType(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(Enum):
    PENDING = "PENDING"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    REJECTED = "REJECTED"


APPROVED_COUNTRIES = {"US", "UK", "IN", "SG", "JP", "DE", "FR"}

MAX_AMOUNT = {
    TradeType.EQUITY: 100_000,
    TradeType.FOREX: 500_000,
    TradeType.CRYPTO: 50_000,
}


class ValidationError(Exception):
    pass


class DuplicateOrderError(Exception):
    pass


class Order:
    def __init__(
        self,
        order_id,
        trader_id,
        trade_type,
        order_type,
        price,
        quantity,
        country,
    ):
        self.order_id = order_id
        self.trader_id = trader_id
        self.trade_type = trade_type
        self.order_type = order_type
        self.price = price
        self.quantity = quantity
        self.remaining = quantity
        self.country = country
        self.timestamp = datetime.utcnow()
        self.status = OrderStatus.PENDING


class Trade:
    def __init__(self, buy_id, sell_id, trade_type, price, quantity):
        self.buy_order_id = buy_id
        self.sell_order_id = sell_id
        self.trade_type = trade_type
        self.price = price
        self.quantity = quantity
        self.timestamp = datetime.utcnow()


class OrderBook:
    def __init__(self):
        self.buy_orders = defaultdict(deque)
        self.sell_orders = defaultdict(deque)
        self.lock = Lock()


class MatchingEngine:
    def __init__(self):
        self.books = defaultdict(OrderBook)
        self.order_ids = set()
        self.trades = []
        self.global_lock = Lock()

    def validate(self, order: Order):
        if order.country not in APPROVED_COUNTRIES:
            raise ValidationError("Invalid country code")
        if order.price <= 0 or order.quantity <= 0:
            raise ValidationError("Invalid price or quantity")
        if order.price * order.quantity > MAX_AMOUNT[order.trade_type]:
            raise ValidationError("Order amount exceeds limit")

    def submit_order(self, order: Order):
        with self.global_lock:
            if order.order_id in self.order_ids:
                raise DuplicateOrderError("Duplicate order ID")
            self.order_ids.add(order.order_id)

        self.validate(order)
        book = self.books[order.trade_type]

        with book.lock:
            if order.order_type == OrderType.BUY:
                self._match_buy(order, book)
                if order.remaining > 0:
                    book.buy_orders[order.price].append(order)
            else:
                self._match_sell(order, book)
                if order.remaining > 0:
                    book.sell_orders[order.price].append(order)

        if order.remaining == 0:
            order.status = OrderStatus.FILLED
        elif order.remaining < order.quantity:
            order.status = OrderStatus.PARTIALLY_FILLED

    def _record_trade(self, buy, sell, price, qty):
        self.trades.append(
            Trade(
                buy.order_id,
                sell.order_id,
                buy.trade_type.value,
                price,
                qty,
            )
        )

    def _match_buy(self, buy, book):
        for price in sorted(book.sell_orders):
            if price > buy.price or buy.remaining == 0:
                break

            queue = book.sell_orders[price]
            while queue and buy.remaining > 0:
                sell = queue[0]
                qty = min(buy.remaining, sell.remaining)

                self._record_trade(buy, sell, price, qty)

                buy.remaining -= qty
                sell.remaining -= qty

                sell.status = (
                    OrderStatus.FILLED if sell.remaining == 0 else OrderStatus.PARTIALLY_FILLED
                )

                if sell.remaining == 0:
                    queue.popleft()

            if not queue:
                del book.sell_orders[price]

    def _match_sell(self, sell, book):
        for price in sorted(book.buy_orders, reverse=True):
            if price < sell.price or sell.remaining == 0:
                break

            queue = book.buy_orders[price]
            while queue and sell.remaining > 0:
                buy = queue[0]
                qty = min(sell.remaining, buy.remaining)

                self._record_trade(buy, sell, price, qty)

                sell.remaining -= qty
                buy.remaining -= qty

                buy.status = (
                    OrderStatus.FILLED if buy.remaining == 0 else OrderStatus.PARTIALLY_FILLED
                )

                if buy.remaining == 0:
                    queue.popleft()

            if not queue:
                del book.buy_orders[price]

    def generate_execution_report(self):
        return pd.DataFrame(
            [
                {
                    "buyOrderId": t.buy_order_id,
                    "sellOrderId": t.sell_order_id,
                    "tradeType": t.trade_type,
                    "price": t.price,
                    "quantity": t.quantity,
                    "timestamp": t.timestamp.isoformat(),
                }
                for t in self.trades
            ]
        )

    def export_execution_report(self, filename="execution_report.csv"):
        df = self.generate_execution_report()
        df.to_csv(filename, index=False)
        return df
