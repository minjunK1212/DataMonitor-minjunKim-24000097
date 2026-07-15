from data_monitor.models import Order, ProductionQueueItem
from data_monitor.monitor_service import (
    count_orders_by_status,
    sorted_production_queue,
    valid_order_quantity_by_sample,
)
from data_monitor.models import LoadResult


def make_order(**overrides):
    defaults = dict(
        order_id="ORD-001",
        sample_id="S-001",
        customer_name="S-Semi Research",
        quantity=100,
        status="RESERVED",
    )
    defaults.update(overrides)
    return Order(**defaults)


def test_count_orders_by_status():
    orders = [
        make_order(order_id="ORD-001", status="RESERVED"),
        make_order(order_id="ORD-002", status="PRODUCING"),
        make_order(order_id="ORD-003", status="PRODUCING"),
        make_order(order_id="ORD-004", status="CONFIRMED"),
        make_order(order_id="ORD-005", status="RELEASE"),
    ]

    result = count_orders_by_status(orders)

    assert result.counts == {"RESERVED": 1, "PRODUCING": 2, "CONFIRMED": 1, "RELEASE": 1}
    assert result.rejected == 0
    assert result.unknown == 0


def test_rejected_excluded_from_normal_status_counts():
    orders = [
        make_order(order_id="ORD-001", status="RESERVED"),
        make_order(order_id="ORD-002", status="REJECTED"),
        make_order(order_id="ORD-003", status="REJECTED"),
    ]

    result = count_orders_by_status(orders)

    assert result.counts["RESERVED"] == 1
    assert sum(result.counts.values()) == 1
    assert result.rejected == 2


def test_valid_order_quantity_excludes_rejected_and_release():
    orders = [
        make_order(order_id="ORD-001", sample_id="S-001", quantity=100, status="RESERVED"),
        make_order(order_id="ORD-002", sample_id="S-001", quantity=50, status="REJECTED"),
        make_order(order_id="ORD-003", sample_id="S-001", quantity=30, status="RELEASE"),
        make_order(order_id="ORD-004", sample_id="S-001", quantity=20, status="CONFIRMED"),
    ]

    totals = valid_order_quantity_by_sample(orders)

    assert totals["S-001"] == 120  # 100 (RESERVED) + 20 (CONFIRMED), REJECTED/RELEASE excluded


def test_sorted_production_queue_orders_by_queue_position():
    load_result = LoadResult(
        production_queue=[
            ProductionQueueItem("ORD-003", "S-001", 80, 114, queue_position=3),
            ProductionQueueItem("ORD-001", "S-001", 150, 190, queue_position=1),
            ProductionQueueItem("ORD-002", "S-001", 170, 206, queue_position=2),
        ]
    )

    ordered = sorted_production_queue(load_result)

    assert [item.order_id for item in ordered] == ["ORD-001", "ORD-002", "ORD-003"]


def test_unknown_order_status_counted_as_unknown():
    orders = [
        make_order(order_id="ORD-001", status="RESERVED"),
        make_order(order_id="ORD-002", status="SHIPPED"),  # not a known status
    ]

    result = count_orders_by_status(orders)

    assert result.unknown == 1
    assert result.counts["RESERVED"] == 1
