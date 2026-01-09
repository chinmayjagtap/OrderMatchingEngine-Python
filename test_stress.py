import threading
import time
from engine1 import *

def test_stress_concurrent_matching():
    engine = MatchingEngine()
    threads = []

    start = time.time()

    def submit_buy(i):
        o = Order(
            f"B{i}", f"T{i}",
            TradeType.FOREX,
            OrderType.BUY,
            100,
            1,
            "US"
        )
        try:
            engine.submit_order(o)
        except ValidationError:
            pass

    def submit_sell(i):
        o = Order(
            f"S{i}", f"T{i}",
            TradeType.FOREX,
            OrderType.SELL,
            100,
            1,
            "US"
        )
        try:
            engine.submit_order(o)
        except ValidationError:
            pass

    for i in range(1000):
        threads.append(threading.Thread(target=submit_buy, args=(i,)))
        threads.append(threading.Thread(target=submit_sell, args=(i,)))

    for t in threads:
        t.start()

    for t in threads:
        t.join()

    end = time.time()

    print(f"Stress test completed in {end - start:.2f}s")

    # At least some trades must have happened
    assert len(engine.trades) > 0
