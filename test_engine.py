
import threading
from engine1 import *

def test_basic_match():
    engine = MatchingEngine()
    b = Order("1","T1",TradeType.EQUITY,OrderType.BUY,100,5,"IN")
    s = Order("2","T2",TradeType.EQUITY,OrderType.SELL,90,5,"IN")
    engine.submit_order(b)
    engine.submit_order(s)
    assert b.status == OrderStatus.FILLED
    assert s.status == OrderStatus.FILLED

def test_partial_fill():
    engine = MatchingEngine()
    b = Order("1","T1",TradeType.EQUITY,OrderType.BUY,100,10,"IN")
    s = Order("2","T2",TradeType.EQUITY,OrderType.SELL,90,5,"IN")
    engine.submit_order(b)
    engine.submit_order(s)
    assert b.status == OrderStatus.PARTIALLY_FILLED
    assert s.status == OrderStatus.FILLED

def test_concurrent():
    engine = MatchingEngine()

    def worker(i):
        o = Order(str(i),f"T{i}",TradeType.FOREX,OrderType.BUY,100,1,"US")
        engine.submit_order(o)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(50)]
    for t in threads: t.start()
    for t in threads: t.join()
