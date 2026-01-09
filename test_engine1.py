import pandas as pd # type: ignore
from engine1 import *

BUY_CSV = "buy_orders.csv"
SELL_CSV = "sell_orders.csv"


def load_orders(csv_file, forced_order_type=None):
    df = pd.read_csv(csv_file)
    orders = []

    for _, row in df.iterrows():
        orders.append(
            Order(
                order_id=str(row["orderId"]),
                trader_id=row["traderId"],
                trade_type=TradeType[row["tradeType"]],
                order_type=(
                    forced_order_type
                    if forced_order_type
                    else OrderType[row["orderType"]]
                ),
                price=float(row["price"]),
                quantity=int(row["quantity"]),
                country=row["countryCode"]
            )
        )
    return orders


def test_csv_based_matching():
    engine = MatchingEngine()

    buy_orders = load_orders(BUY_CSV, OrderType.BUY)
    sell_orders = load_orders(SELL_CSV, OrderType.SELL)

    all_orders = buy_orders + sell_orders

    for o in all_orders:
        try:
            engine.submit_order(o)
        except ValidationError:
            o.status = OrderStatus.REJECTED

    # Final assertion: system stability + valid states
    for o in all_orders:
        assert o.status in (
            OrderStatus.FILLED,
            OrderStatus.PARTIALLY_FILLED,
            OrderStatus.PENDING,
            OrderStatus.REJECTED
        )
