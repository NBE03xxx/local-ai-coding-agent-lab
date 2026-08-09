from inventory import Inventory


def test_reserve():
    inventory = Inventory({"A": 5})

    inventory.reserve("A", 2)

    assert inventory.available("A") == 3


def test_release():
    inventory = Inventory({"A": 5})

    inventory.reserve("A", 2)
    inventory.release("A", 2)

    assert inventory.available("A") == 5
