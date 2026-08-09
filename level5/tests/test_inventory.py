from concurrent.futures import ThreadPoolExecutor

from inventory import Inventory


def test_reserve_and_release():
    inventory = Inventory({"A": 10})

    assert inventory.try_reserve("A", 4)
    assert inventory.available("A") == 6

    inventory.release("A", 4)

    assert inventory.available("A") == 10


def test_concurrent_reservations_do_not_overreserve():
    inventory = Inventory({"A": 5})

    def reserve():
        return inventory.try_reserve("A", 1)

    with ThreadPoolExecutor(max_workers=20) as pool:
        results = list(pool.map(lambda _: reserve(), range(20)))

    assert sum(results) == 5
    assert inventory.available("A") == 0
