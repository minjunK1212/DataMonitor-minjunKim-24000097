from dataclasses import dataclass, field
from datetime import datetime

KNOWN_ORDER_STATUSES = ("RESERVED", "PRODUCING", "CONFIRMED", "RELEASE")
REJECTED_STATUS = "REJECTED"
EXCLUDED_FROM_VALID_QUANTITY = {REJECTED_STATUS, "RELEASE"}

STATUS_DEPLETED = "고갈"
STATUS_SHORTAGE = "부족"
STATUS_SUFFICIENT = "여유"


@dataclass
class Summary:
    total_samples: int
    total_inventory: int
    total_orders: int
    production_queue_count: int
    checked_at: datetime


@dataclass
class OrderStatusCounts:
    counts: dict = field(default_factory=dict)
    rejected: int = 0
    unknown: int = 0


@dataclass
class SampleInventoryRow:
    sample_id: str
    name: str
    inventory: int
    valid_quantity: int
    status: str


def build_summary(load_result, now=None) -> Summary:
    checked_at = now if now is not None else datetime.now()
    return Summary(
        total_samples=len(load_result.samples),
        total_inventory=sum(s.inventory for s in load_result.samples),
        total_orders=len(load_result.orders),
        production_queue_count=len(load_result.production_queue),
        checked_at=checked_at,
    )


def count_orders_by_status(orders) -> OrderStatusCounts:
    counts = {status: 0 for status in KNOWN_ORDER_STATUSES}
    rejected = 0
    unknown = 0
    for order in orders:
        if order.status == REJECTED_STATUS:
            rejected += 1
        elif order.status in counts:
            counts[order.status] += 1
        else:
            unknown += 1
    return OrderStatusCounts(counts=counts, rejected=rejected, unknown=unknown)


def valid_order_quantity_by_sample(orders) -> dict:
    """REJECTED, RELEASE 상태의 주문을 제외한 시료별 유효 주문 수량 합계."""
    totals = {}
    for order in orders:
        if order.status in EXCLUDED_FROM_VALID_QUANTITY:
            continue
        totals[order.sample_id] = totals.get(order.sample_id, 0) + order.quantity
    return totals


def inventory_status(inventory: int, valid_quantity: int) -> str:
    if inventory == 0:
        return STATUS_DEPLETED
    if inventory < valid_quantity:
        return STATUS_SHORTAGE
    return STATUS_SUFFICIENT


def build_sample_inventory_rows(load_result) -> list:
    valid_quantities = valid_order_quantity_by_sample(load_result.orders)
    rows = []
    for sample in load_result.samples:
        valid_quantity = valid_quantities.get(sample.sample_id, 0)
        rows.append(
            SampleInventoryRow(
                sample_id=sample.sample_id,
                name=sample.name,
                inventory=sample.inventory,
                valid_quantity=valid_quantity,
                status=inventory_status(sample.inventory, valid_quantity),
            )
        )
    return rows


def sorted_production_queue(load_result) -> list:
    return sorted(load_result.production_queue, key=lambda item: item.queue_position)
