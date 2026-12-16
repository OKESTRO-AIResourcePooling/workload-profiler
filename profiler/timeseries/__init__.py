"""시계열 엔진 — 주기성 검출 + 종료 임박 감지.

입력:
  주기성 검출 — 커널 실행 시계열 (kernel_tracer 트레이스의 start_ns)
  종료 감지   — 활용률 시계열 (nvidia-smi / DCGM, 100ms 단위) + 주기성 검출 결과
종료 감지는 주기 정보를 이용해 iteration 사이의 휴지와 실제 종료를 구분함.
"""
from .periodicity import (bin_events, detect_period, detect_period_scan,
                          mem_peak_analysis)
from .termination import detect_termination, hold_from_gaps
from .schema import build_output, validate_output

__all__ = ["bin_events", "detect_period", "detect_period_scan",
           "mem_peak_analysis", "detect_termination", "hold_from_gaps",
           "build_output", "validate_output"]
