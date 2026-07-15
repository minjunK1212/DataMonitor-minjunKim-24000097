import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from data_monitor.json_loader import MonitorDataError, load_data  # noqa: E402
from data_monitor.monitor_service import build_summary  # noqa: E402
from data_monitor.console_view import render  # noqa: E402

DEFAULT_DATA_PATH = Path("data/sample_management.json")
DEFAULT_INTERVAL = 2.0


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="반도체 시료 생산주문관리 시스템 - 데이터 모니터링 도구 (읽기 전용)"
    )
    parser.add_argument(
        "--data-path",
        type=Path,
        default=DEFAULT_DATA_PATH,
        help=f"조회할 JSON 파일 경로 (기본값: {DEFAULT_DATA_PATH})",
    )
    parser.add_argument("--watch", action="store_true", help="주기적으로 데이터를 다시 조회한다")
    parser.add_argument(
        "--interval",
        type=float,
        default=DEFAULT_INTERVAL,
        help=f"조회 주기(초 단위, 기본값: {DEFAULT_INTERVAL})",
    )
    return parser.parse_args(argv)


def check_once(data_path):
    try:
        result = load_data(data_path)
    except MonitorDataError as e:
        print(f"오류: {e}")
        return
    summary = build_summary(result)
    render(result, summary)


def watch(data_path, interval):
    try:
        while True:
            print("\n")
            check_once(data_path)
            print(f"\n[{interval:g}초 후 갱신, Ctrl+C로 종료]")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\n모니터링을 종료합니다.")


def main(argv=None):
    args = parse_args(argv)

    if args.interval <= 0:
        print("오류: --interval 값은 0보다 커야 합니다.")
        return 1

    if args.watch:
        watch(args.data_path, args.interval)
    else:
        check_once(args.data_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
