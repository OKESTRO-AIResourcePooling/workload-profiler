# profiler/collector — CUPTI Activity 커널 트레이서

분석기의 **수집 계층**이다. `kernel_tracer.so`를 대상 프로세스에 `LD_PRELOAD` 하면
CUPTI Activity API로 커널 · memcpy · memset 기록을 파이프 구분 텍스트로 내보낸다.
`kernel_class/classify.py`와 `phase_online/detector.py`(온라인 위상 감지)의 입력이다.

## 빌드

```bash
make          # gcc -shared -fPIC -O2 kernel_tracer.c -o kernel_tracer.so -lcupti
```

요구 사항: CUDA 툴킷의 CUPTI (`/usr/local/cuda/extras/CUPTI`).

## 사용

```bash
KTRACE_OUT=/tmp/trace.txt KTRACE_FLUSH_MS=100 KTRACE_BUF_KB=64 \
  LD_LIBRARY_PATH=/usr/local/cuda/extras/CUPTI/lib64 \
  LD_PRELOAD=$PWD/kernel_tracer.so python3 workload.py
```

`libcupti.so.12`가 기본 검색 경로에 없으면 `LD_LIBRARY_PATH`가 필요하다.

### 컨테이너 주입

컨테이너에서는 `LD_LIBRARY_PATH` 대신 **`libcupti.so.12`를 `LD_PRELOAD`에 함께 싣는다** — 워크로드가 이미 쓰고 있을
`LD_LIBRARY_PATH`를 덮어쓰지 않기 위해서다(주입하는 device-plugin Allocate 는 파드의 기존 env 를 읽을 수 없다).

```bash
LD_PRELOAD=/…/libcupti.so.12:/…/kernel_tracer.so \
KTRACE_OUT=/tmp/trace.%p.txt KTRACE_FLUSH_MS=100 KTRACE_BUF_KB=64 …
```

의존은 `libcupti.so.12` 하나뿐이다(나머지는 glibc).

**`%p`는 pid로 바뀐다.** `LD_PRELOAD`로 주입하면 컨테이너의 모든 프로세스가 트레이서를 적재하고, 트레이서는 `KTRACE_OUT`을
새로 쓰기로 연다 — 같은 경로를 쓰면 나중에 뜬 프로세스가 앞서 수집한 기록을 지운다. CUDA를 안 쓰는 프로세스는 빈 파일만
남기므로 수집기는 가장 큰 파일을 고른다. `%p`가 없으면 기존 동작 그대로다.

| 환경변수 | 기본 | 설명 |
|---|---|---|
| `KTRACE_OUT` | stderr | 트레이스 출력 파일 |
| `KTRACE_DEFER` | (꺼짐) | `1`이면 시작 시 수집하지 않고 `ctypes.CDLL(None).ktrace_start()` 호출 시점부터 수집 |
| `KTRACE_FLUSH_MS` | (꺼짐) | N ms 주기 `cuptiActivityFlushAll(0)` — 실행 중 스트리밍 관측 |
| `KTRACE_BUF_KB` | 8192 | activity 버퍼 크기(KB). 스트리밍 시 저율 워크로드는 64 권장 |

## 출력 형식 (classify.py · phase_online 입력과 같음)

```
K|start_ns|dur_ns|gx,gy,gz|bx,by,bz|stream|regs|smem|name(mangled)
M|start_ns|dur_ns|bytes|copyKind
S|start_ns|dur_ns|bytes
#dropped|N        (기록 유실이 있을 때만 — 정상이면 이 줄이 없다)
```

## 동작 규칙

- **완료 버퍼만 소비**: 주기 플러시는 `flag=0`(완료 버퍼만). 강제 플러시(`flag=1`)를 주기적으로 쓰면 미완료 기록이
  start=0 으로 새어 나오므로 종료 시(소멸자)에만 쓴다.
- **작은 버퍼로 회전**: 완료된 버퍼만 나가므로, 저율 워크로드를 스트리밍하려면 `KTRACE_BUF_KB=64`처럼 버퍼를 작게 둔다.
- **100 ms 주기 플러시**: 온라인 위상 감지의 기준 조건이다.

## 주의

- libbless 와 함께 적재할 수 있다. 주입 순서는 `libbless → libcupti → tracer`로 둔다.
- 이 상태에서 `ldd`는 멈춘다 — 로더 추적 모드가 트레이서 생성자를 돌리기 때문이다. 진단할 때는 `LD_PRELOAD`를 뺀 채 `ldd`를 쓴다.
- 상시 적재 여부는 성능보다 **기록량**으로 판단한다 — 커널이 많은 워크로드에서는 파드당 시간당 수 GB가 쌓일 수 있다.
- 한 프로세스에 CUPTI 구독자는 하나뿐이다 — 다른 CUPTI 기반 도구(libbless 의 GPU 시간 청구 포함)와 같은 프로세스에서 함께 켤 수 없다.
