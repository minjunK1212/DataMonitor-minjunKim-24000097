# DataMonitor

반도체 시료 생산주문관리 시스템 — 데이터 모니터링 PoC (JSON, 읽기 전용)

## 프로젝트 목적

이 저장소는 반도체 시료 생산주문관리 시스템에 저장된 데이터를 콘솔에서 실시간으로 확인하기 위한
관리자 도구 PoC이다. 시료·주문·생산 큐 데이터를 JSON 파일에서 읽어 요약·집계·재고 상태를
콘솔에 표시하며, 데이터를 생성·수정·삭제하지 않는 **읽기 전용** 도구이다.

## DataPersistence PoC와 사용할 수 있는 JSON 형식

같은 시리즈의 `DataPersistence` PoC는 시료(Sample) CRUD와 JSON 영속성만 다루며
`{"samples": [...]}` 형식을 사용한다. 이 도구는 그보다 넓은 범위(주문, 생산 큐 포함)의
JSON을 대상으로 하며, 아래 형식을 기대한다. `orders`, `production_queue` 키가 없어도
빈 목록으로 처리하므로 `DataPersistence`가 만든 `samples`만 있는 JSON 파일도 그대로 조회할 수 있다.

```json
{
  "samples": [
    {
      "sample_id": "S-001",
      "name": "Silicon Wafer 8-inch",
      "average_production_time": 0.5,
      "yield_rate": 0.92,
      "inventory": 480
    }
  ],
  "orders": [
    {
      "order_id": "ORD-001",
      "sample_id": "S-001",
      "customer_name": "S-Semi Research",
      "quantity": 100,
      "status": "RESERVED"
    }
  ],
  "production_queue": [
    {
      "order_id": "ORD-002",
      "sample_id": "S-001",
      "required_quantity": 200,
      "production_quantity": 218,
      "queue_position": 1
    }
  ]
}
```

## 프로젝트 구조

```
DataMonitor/
├── main.py                        # 명령행 인자 처리 + 실행 진입점
├── pyproject.toml                 # pytest 설정
├── conftest.py                    # src/ 레이아웃을 테스트에서 임포트하기 위한 sys.path 설정
├── data/
│   └── sample_management.json     # 예시 데이터
└── src/data_monitor/
│   ├── models.py                  # Sample/Order/ProductionQueueItem/LoadResult (순수 데이터)
│   ├── json_loader.py             # JSON 로딩 + 구조 검증 + 항목 단위 부분 복구
│   ├── monitor_service.py         # 집계·재고 상태 계산 (순수 함수)
│   └── console_view.py            # 콘솔 출력 전담
└── tests/
    ├── test_json_loader.py
    ├── test_monitor_service.py
    └── test_inventory_status.py
```

- **model**: 데이터만 표현하는 불변 dataclass. 검증/집계 로직을 갖지 않는다.
- **loader**: 파일 존재 여부, 빈 파일, JSON 문법, 최상위/각 목록의 타입을 검증한다.
  구조적으로 읽을 수 없는 경우에만 `MonitorDataError`를 던지고, 개별 항목의 문제
  (필수 필드 누락, 음수 수량 등)는 해당 항목만 건너뛰고 경고 메시지로 남긴다.
- **monitor**: `LoadResult`를 받아 시스템 요약, 상태별 주문 수, 시료별 유효 주문 수량,
  재고 상태(여유/부족/고갈), 생산 큐 정렬을 계산하는 순수 함수 모음. 입출력이 없어
  pytest로 검증하기 쉽다.
- **view**: 위 계산 결과를 콘솔에 출력만 한다. 값을 바꾸거나 파일에 쓰지 않는다.

## 설치 및 실행 방법

Python 3.12 이상, 표준 라이브러리(`json`, `argparse`, `pathlib`, `time`)만 사용하므로
실행 자체에는 추가 설치가 필요 없다. 테스트 실행에는 `pytest`가 필요하다.

```bash
pip install pytest
```

## 단일 조회 방법

```bash
python main.py
python main.py --data-path data/sample_management.json
```

## 실시간 모니터링 방법

```bash
python main.py --watch
python main.py --watch --interval 3
python main.py --data-path data/sample_management.json --watch --interval 3
```

- `--interval`은 초 단위이며 기본값은 2초이다. 0 이하의 값을 주면 실행 전에 오류 메시지를
  출력하고 종료한다.
- `Ctrl+C`를 누르면 "모니터링을 종료합니다." 메시지를 출력하고 정상적으로 종료된다.
- 화면 갱신은 `cls`/`clear` 같은 OS 종속적인 화면 지우기 없이, 매 주기마다 구분선과
  조회 시각을 다시 출력하는 방식으로 구현했다. 어떤 터미널에서도 동일하게 동작한다.

## 콘솔 출력 예시

```
======================================================================
반도체 시료 생산주문관리 - 데이터 모니터링 (조회 시각: 2026-07-15 10:31:16)
======================================================================
[시스템 요약]
  등록 시료 수      : 3종
  전체 재고 수량    : 510ea
  전체 주문 수      : 3건
  생산 대기 작업 수 : 1건

[주문 상태별 현황]
  RESERVED  : 1건
  PRODUCING : 1건
  CONFIRMED : 0건
  RELEASE   : 0건
  REJECTED  : 1건 (정상 집계 제외)

[시료별 재고 현황]
  ID        이름                      재고      유효주문      상태
  S-001     Silicon Wafer 8-inch    480     100       여유
  S-002     GaN Epitaxy 4-inch      30      200       부족
  S-003     SiC Power Wafer 6-inch  0       0         고갈

[생산 대기열]
  순서    주문ID        시료ID      부족수량      실생산량
  1     ORD-002     S-002     170       218
```

## 테스트 실행 방법

```bash
pytest -v
```

모든 테스트는 `tmp_path`로 임시 JSON 파일을 만들어 검증하므로 `data/sample_management.json`은
수정되지 않는다.

## 읽기 전용으로 설계한 이유

이 도구는 "관리자가 현재 상태를 관찰"하는 용도이며, 운영 중인 시스템의 실제 데이터를
실수로 바꾸는 사고를 원천적으로 막기 위해 쓰기 경로 자체를 코드에 두지 않았다.
`json_loader.load_data`는 파일을 여는 것 외에 어떤 파일 시스템 조작(쓰기, 삭제, 이동)도
하지 않으며, 이는 `test_load_does_not_modify_file` 테스트로 검증한다. CRUD가 필요한 경우
`DataPersistence` PoC의 책임 영역이다.

## 예외 처리 정책

구조적으로 데이터를 신뢰할 수 없는 경우에만 예외를 던지고 조회를 중단한다.

- 파일이 존재하지 않음 / 비어 있음 / JSON 문법 오류 / 최상위가 객체가 아님 /
  `samples`·`orders`·`production_queue`가 목록이 아님 → `MonitorDataError`,
  콘솔에는 "오류: ..." 형태의 이해하기 쉬운 메시지만 출력하고 트레이스백은 노출하지 않는다.
  `--watch` 모드에서는 이 오류가 나도 루프가 종료되지 않고 다음 주기에 다시 시도한다.

개별 데이터 항목만 문제가 있는 경우에는 전체 조회를 막지 않는다.

- 필수 필드 누락, `inventory`/`quantity`가 음수인 항목은 해당 항목만 건너뛰고
  나머지 정상 데이터는 그대로 표시하며, 화면 하단에 건너뛴 항목 수와 경고 메시지를 출력한다.

## 범위 제한

이 PoC는 JSON 데이터 조회와 모니터링에만 집중한다. 시료/주문 등록·수정·삭제, 주문 승인,
생산 처리, 출고 처리 기능은 구현하지 않는다.
