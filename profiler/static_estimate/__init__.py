"""정적 프로파일링 추정 엔진.

K8s Pod annotation(keti.re.kr/*)만으로 워크로드 자원 요구를 계산식 기반으로 추정하고,
controller 가 사용할 초기값(SM / Quota / 토큰 예산)을 산출함.

- 모든 출력은 초기 추정값(source=static_estimate)이며 측정으로 보정하는 대상
- 근거 식이 없는 항목은 미추정(unestimated)으로 표시
- controller 에 직접 적용(POST /register)하지 않음 — 출력 형식과 매핑만 정의
"""
from .schema import parse_annotations, WorkloadSpec, ANNOTATION_PREFIX
from .estimator import estimate
from .output_schema import validate_output, OUTPUT_SCHEMA_VERSION

__all__ = [
    "parse_annotations", "WorkloadSpec", "ANNOTATION_PREFIX",
    "estimate", "validate_output", "OUTPUT_SCHEMA_VERSION",
]
