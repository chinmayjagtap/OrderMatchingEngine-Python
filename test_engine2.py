import pandas as pd # type: ignore
from engine1 import *


BUY_CSV = "buy_orders.csv"
SELL_CSV = "sell_orders.csv"


def load_orders(csv_file, forced_type):
    df = pd.read_csv(csv_file)
    orders = []

    for _, row in df.iterrows():
        orders.append(
            Order(
                order_id=str(row["orderId"]),
                trader_id=row["traderId"],
                trade_type=TradeType[row["tradeType"]],
                order_type=forced_type,
                price=float(row["price"]),
                quantity=int(row["quantity"]),
                country=row["countryCode"],
            )
        )
    return orders


def test_csv_execution_and_report_generation():
    engine = MatchingEngine()

    buy_orders = load_orders(BUY_CSV, OrderType.BUY)
    sell_orders = load_orders(SELL_CSV, OrderType.SELL)

    all_orders = buy_orders + sell_orders

    for order in all_orders:
        try:
            engine.submit_order(order)
        except ValidationError:
            order.status = OrderStatus.REJECTED

    # Validate final states
    for order in all_orders:
        assert order.status in (
            OrderStatus.FILLED,
            OrderStatus.PARTIALLY_FILLED,
            OrderStatus.PENDING,
            OrderStatus.REJECTED,
        )

    # Generate execution report
    report_df = engine.export_execution_report("execution_report.csv")

    # Assertions on report
    assert isinstance(report_df, pd.DataFrame)
    assert len(report_df) >= 0
    assert "buyOrderId" in report_df.columns
    assert "sellOrderId" in report_df.columns
