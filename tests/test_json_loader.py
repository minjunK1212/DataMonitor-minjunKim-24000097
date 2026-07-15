import json

import pytest

from data_monitor.json_loader import MonitorDataError, load_data


VALID_PAYLOAD = {
    "samples": [
        {
            "sample_id": "S-001",
            "name": "Silicon Wafer 8-inch",
            "average_production_time": 0.5,
            "yield_rate": 0.92,
            "inventory": 480,
        }
    ],
    "orders": [
        {
            "order_id": "ORD-001",
            "sample_id": "S-001",
            "customer_name": "S-Semi Research",
            "quantity": 100,
            "status": "RESERVED",
        }
    ],
    "production_queue": [
        {
            "order_id": "ORD-002",
            "sample_id": "S-001",
            "required_quantity": 170,
            "production_quantity": 218,
            "queue_position": 1,
        }
    ],
}


def write_json(path, payload):
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def test_load_valid_json_file(tmp_path):
    data_path = tmp_path / "sample_management.json"
    write_json(data_path, VALID_PAYLOAD)

    result = load_data(data_path)

    assert len(result.samples) == 1
    assert result.samples[0].sample_id == "S-001"
    assert len(result.orders) == 1
    assert len(result.production_queue) == 1
    assert result.warnings == []


def test_load_missing_file_raises(tmp_path):
    data_path = tmp_path / "does_not_exist.json"

    with pytest.raises(MonitorDataError):
        load_data(data_path)


def test_load_invalid_json_syntax_raises(tmp_path):
    data_path = tmp_path / "broken.json"
    data_path.write_text("{ this is not valid json", encoding="utf-8")

    with pytest.raises(MonitorDataError):
        load_data(data_path)


def test_load_empty_file_raises(tmp_path):
    data_path = tmp_path / "empty.json"
    data_path.write_text("", encoding="utf-8")

    with pytest.raises(MonitorDataError):
        load_data(data_path)


def test_load_missing_orders_defaults_to_empty(tmp_path):
    data_path = tmp_path / "samples_only.json"
    write_json(data_path, {"samples": VALID_PAYLOAD["samples"]})

    result = load_data(data_path)

    assert len(result.samples) == 1
    assert result.orders == []
    assert result.production_queue == []


def test_load_does_not_modify_file(tmp_path):
    data_path = tmp_path / "sample_management.json"
    write_json(data_path, VALID_PAYLOAD)

    before_bytes = data_path.read_bytes()
    before_mtime = data_path.stat().st_mtime_ns

    for _ in range(3):
        load_data(data_path)

    assert data_path.read_bytes() == before_bytes
    assert data_path.stat().st_mtime_ns == before_mtime


def test_load_skips_item_missing_required_field_with_warning(tmp_path):
    data_path = tmp_path / "missing_field.json"
    payload = {
        "samples": [
            {"sample_id": "S-001", "name": "Incomplete Sample"}  # missing other required fields
        ]
    }
    write_json(data_path, payload)

    result = load_data(data_path)

    assert result.samples == []
    assert len(result.warnings) == 1


def test_load_skips_item_with_negative_quantity_with_warning(tmp_path):
    data_path = tmp_path / "negative_quantity.json"
    payload = {
        "samples": VALID_PAYLOAD["samples"],
        "orders": [
            {
                "order_id": "ORD-999",
                "sample_id": "S-001",
                "customer_name": "Bad Data Inc",
                "quantity": -5,
                "status": "RESERVED",
            }
        ],
    }
    write_json(data_path, payload)

    result = load_data(data_path)

    assert result.orders == []
    assert len(result.warnings) == 1
