# 구현 전 요구사항의 불일치 탐지

- 날짜 2026-12-14
- 사용 버전 18577d19 및 로컬 원문 대조 변경 사항
- Scout, Revise, Code, Review 확장 경로
- 유형 문제
- 상태 received
- Windows CPython 3.12

## 관찰과 기대

0부터 10까지의 정수 x, y, z에 대해 0 < x < y이면 허용하고 y < z < 10이면 거부한다. 기본값은 거부다. 이전 추출기는 (1, 2, 3)에서 두 결과가 충돌해도 초안을 만들었다. 테스트나 구현을 작성하기 전에 충돌하는 두 문장과 이를 구분하는 입력을 제시해야 한다. 일부만 해결한 경우 의존 작업은 계속 보류해야 한다.

## 변경과 검증

[검사 도구](../tools/requirement_readiness.py)는 수치 구간마다 연결된 인수의 순서를 고려한다. 추출 전에 누락과 중의성, 모순을 진단한다. [작업 절차](../agents/references/work-lifecycle.kr.md#구현-전에-요구사항-결함-해결하기)는 결정 권한이 있는 근거로 의도를 확정하고 다시 검사하도록 한다. `python tools/requirement_readiness.py benchmarks/examples/quantity-review.json quantity --original`을 실행하면 수량 10의 충돌과 15의 결과 누락, 불명확한 표현을 재현한다. 마지막 옵션을 빼면 원문을 보존한 채 예시 결정 세 건을 적용한다.

[벤치마크](../benchmarks/test_readiness.py)에서 각 배포 ZIP으로 다섯 조건을 한국어와 영어로 세 번씩 실행했다. 기존 도구는 결함 사례 24건 중 18건을 차단했고 순서 충돌 6건을 모두 놓쳤다. 개선판은 24건 모두 분류하고 차단했으며 정상 6건은 통과했다. [데이터](../benchmarks/results/2026-12-14-readiness.json)와 [차트](../benchmarks/results/2026-12-14-readiness.png)에서 확인할 수 있다. 중복된 기본값의 원문 표시 위치를 고친 뒤 배포 도구에서 요구사항 테스트 42건을 모두 통과했다. 두 명령행 예제도 배포본에서 재현했다.

K-CODE-ACCEPTANCE-GLOSSARY를 경계 판정에, K-CODE-ACTIVE-DESIGN-REVIEW를 해석을 구분하는 입력과 우선 적용할 결정에, R-CODE-CHAINED-CHECK-DOES-NOT-GATE를 실패 종료 코드와 의존 관계 검사에 적용했다. 무관한 외부 자료와 브랜치 처리 세부 사항은 제외했다.

## 한계

지원 문형과 선언된 범위만 검사한다. 대표 입력이 65,536개를 넘으면 진행을 중단한다. 결정 근거의 진위를 인증하거나 절차 밖에서 파일을 쓰는 행위를 막지 못한다. 독립 검토 대기 중이다.
