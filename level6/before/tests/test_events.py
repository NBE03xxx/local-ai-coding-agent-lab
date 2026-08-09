from decimal import Decimal

from events import EventProcessor
from ledger import Ledger
from points import PointsLedger


def test_event_is_idempotent():
    points = PointsLedger()
    ledger = Ledger()

    processor = EventProcessor(
        points,
        ledger,
    )

    event = {
        "event_id": "E1",
        "event_type": "order.paid",
        "order_id": "O1",
        "payload": {
            "customer_id": "C1",
            "amount": Decimal("100.00"),
        },
    }

    assert processor.process(event)
    assert not processor.process(event)

    assert points.balance("C1") == Decimal("100.00")
    assert ledger.total("sale") == Decimal("100.00")
