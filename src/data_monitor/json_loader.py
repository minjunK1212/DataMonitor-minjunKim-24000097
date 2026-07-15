import json
from pathlib import Path

from data_monitor.models import LoadResult, Order, ProductionQueueItem, Sample


class MonitorDataError(Exception):
    """JSON 데이터 파일 구조 자체가 읽을 수 없을 때 발생한다 (파일 없음/빈 파일/문법 오류/타입 오류)."""


def _is_non_negative_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _parse_samples(raw_list):
    items = []
    warnings = []
    for idx, raw in enumerate(raw_list):
        try:
            sample_id = raw["sample_id"]
            name = raw["name"]
            average_production_time = raw["average_production_time"]
            yield_rate = raw["yield_rate"]
            inventory = raw["inventory"]
        except (KeyError, TypeError):
            warnings.append(f"samples[{idx}]: 필수 필드가 누락되어 건너뜁니다.")
            continue
        if not _is_non_negative_int(inventory):
            warnings.append(f"samples[{idx}] ({sample_id}): inventory 값이 올바르지 않아 건너뜁니다.")
            continue
        items.append(Sample(sample_id, name, average_production_time, yield_rate, inventory))
    return items, warnings


def _parse_orders(raw_list):
    items = []
    warnings = []
    for idx, raw in enumerate(raw_list):
        try:
            order_id = raw["order_id"]
            sample_id = raw["sample_id"]
            customer_name = raw["customer_name"]
            quantity = raw["quantity"]
            status = raw["status"]
        except (KeyError, TypeError):
            warnings.append(f"orders[{idx}]: 필수 필드가 누락되어 건너뜁니다.")
            continue
        if not _is_non_negative_int(quantity):
            warnings.append(f"orders[{idx}] ({order_id}): quantity 값이 올바르지 않아 건너뜁니다.")
            continue
        items.append(Order(order_id, sample_id, customer_name, quantity, status))
    return items, warnings


def _parse_production_queue(raw_list):
    items = []
    warnings = []
    for idx, raw in enumerate(raw_list):
        try:
            order_id = raw["order_id"]
            sample_id = raw["sample_id"]
            required_quantity = raw["required_quantity"]
            production_quantity = raw["production_quantity"]
            queue_position = raw["queue_position"]
        except (KeyError, TypeError):
            warnings.append(f"production_queue[{idx}]: 필수 필드가 누락되어 건너뜁니다.")
            continue
        if not _is_non_negative_int(required_quantity) or not _is_non_negative_int(production_quantity):
            warnings.append(f"production_queue[{idx}] ({order_id}): 수량 값이 올바르지 않아 건너뜁니다.")
            continue
        items.append(
            ProductionQueueItem(order_id, sample_id, required_quantity, production_quantity, queue_position)
        )
    return items, warnings


def load_data(path) -> LoadResult:
    """읽기 전용으로 JSON 파일을 로드한다. 이 함수는 파일에 아무것도 쓰지 않는다."""
    path = Path(path)

    if not path.exists():
        raise MonitorDataError(f"파일이 존재하지 않습니다: {path}")
    if path.stat().st_size == 0:
        raise MonitorDataError(f"파일이 비어 있습니다: {path}")

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise MonitorDataError(f"JSON 문법이 잘못되었습니다: {path} (사유: {e})") from e

    if not isinstance(raw, dict):
        raise MonitorDataError(f"최상위 데이터가 객체(object)가 아닙니다: {path}")

    samples_raw = raw.get("samples", [])
    if not isinstance(samples_raw, list):
        raise MonitorDataError("samples 항목은 목록(list) 형식이어야 합니다.")

    orders_raw = raw.get("orders", [])
    if not isinstance(orders_raw, list):
        raise MonitorDataError("orders 항목은 목록(list) 형식이어야 합니다.")

    queue_raw = raw.get("production_queue", [])
    if not isinstance(queue_raw, list):
        raise MonitorDataError("production_queue 항목은 목록(list) 형식이어야 합니다.")

    samples, sample_warnings = _parse_samples(samples_raw)
    orders, order_warnings = _parse_orders(orders_raw)
    queue, queue_warnings = _parse_production_queue(queue_raw)

    return LoadResult(
        samples=samples,
        orders=orders,
        production_queue=queue,
        warnings=sample_warnings + order_warnings + queue_warnings,
    )
