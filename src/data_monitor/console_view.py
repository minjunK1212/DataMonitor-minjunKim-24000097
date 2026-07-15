from data_monitor.monitor_service import (
    KNOWN_ORDER_STATUSES,
    build_sample_inventory_rows,
    count_orders_by_status,
    sorted_production_queue,
)


def render(load_result, summary):
    print("=" * 70)
    print(f"반도체 시료 생산주문관리 - 데이터 모니터링 (조회 시각: {summary.checked_at:%Y-%m-%d %H:%M:%S})")
    print("=" * 70)

    print("[시스템 요약]")
    print(f"  등록 시료 수      : {summary.total_samples}종")
    print(f"  전체 재고 수량    : {summary.total_inventory}ea")
    print(f"  전체 주문 수      : {summary.total_orders}건")
    print(f"  생산 대기 작업 수 : {summary.production_queue_count}건")
    print()

    status_counts = count_orders_by_status(load_result.orders)
    print("[주문 상태별 현황]")
    for status in KNOWN_ORDER_STATUSES:
        print(f"  {status:<10}: {status_counts.counts[status]}건")
    print(f"  {'REJECTED':<10}: {status_counts.rejected}건 (정상 집계 제외)")
    if status_counts.unknown:
        print(f"  {'UNKNOWN':<10}: {status_counts.unknown}건")
    print()

    rows = build_sample_inventory_rows(load_result)
    print("[시료별 재고 현황]")
    if not rows:
        print("  등록된 시료가 없습니다.")
    else:
        print(f"  {'ID':<10}{'이름':<24}{'재고':<8}{'유효주문':<10}{'상태':<6}")
        for row in rows:
            print(
                f"  {row.sample_id:<10}{row.name:<24}{row.inventory:<8}"
                f"{row.valid_quantity:<10}{row.status:<6}"
            )
    print()

    queue = sorted_production_queue(load_result)
    print("[생산 대기열]")
    if not queue:
        print("  대기 중인 생산 작업이 없습니다.")
    else:
        print(f"  {'순서':<6}{'주문ID':<12}{'시료ID':<10}{'부족수량':<10}{'실생산량':<10}")
        for item in queue:
            print(
                f"  {item.queue_position:<6}{item.order_id:<12}{item.sample_id:<10}"
                f"{item.required_quantity:<10}{item.production_quantity:<10}"
            )

    if load_result.warnings:
        print()
        print(f"[경고] {len(load_result.warnings)}건의 데이터 항목을 건너뛰었습니다.")
        for warning in load_result.warnings:
            print(f"  - {warning}")
