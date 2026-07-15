from data_monitor.monitor_service import (
    STATUS_DEPLETED,
    STATUS_SHORTAGE,
    STATUS_SUFFICIENT,
    inventory_status,
)


def test_inventory_status_sufficient_when_inventory_meets_valid_quantity():
    assert inventory_status(inventory=500, valid_quantity=100) == STATUS_SUFFICIENT
    assert inventory_status(inventory=100, valid_quantity=100) == STATUS_SUFFICIENT


def test_inventory_status_shortage_when_inventory_below_valid_quantity():
    assert inventory_status(inventory=30, valid_quantity=200) == STATUS_SHORTAGE


def test_inventory_status_depleted_when_inventory_is_zero():
    assert inventory_status(inventory=0, valid_quantity=0) == STATUS_DEPLETED
    assert inventory_status(inventory=0, valid_quantity=50) == STATUS_DEPLETED
