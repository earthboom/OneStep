# 선언된 검토 범위 밖의 요구사항과 정적 참조 탐색

- 날짜 2026-12-14
- 사용 버전 18577d19 및 로컬 문서 간 영향 분석 변경 사항
- Scout, Revise, Code, Review 확장 경로
- 유형 문제
- 상태 received
- Windows CPython 3.12

## 관찰과 기대

기존 영향 검사는 등록되지 않은 정책 수정본과 미등록 중간 모듈을 통해 구현을 참조하는 테스트가 있어도 통과했다. 양쪽 검사를 모두 등록해도 관계를 누락할 수 있다. 목록 검토에서는 추정한 관계, 확인하지 못한 범위, 실행 근거를 구별해야 한다.

## 변경과 검증

`python tools/requirement_impact.py benchmarks/examples/discovery/review.json --discover`를 실행한다. [예제](../benchmarks/examples/discovery/review.json)에서 수량 10의 충돌과 limits.py에서 orders.py를 거쳐 checks.py로 이어지는 경로가 드러난다. [탐색기](../tools/requirement_discovery.py)는 근거 줄을 보여주고 검토 전 기준 저장을 보류한다. 임시 사본에 문서를 연결하자 실제 충돌을 차단했다. 문구를 수정하고 누락된 관계를 등록한 뒤 배포본이 기준을 저장했으며 경계값 테스트도 따로 통과했다.

[벤치마크](../benchmarks/test_discovery.py)는 합성 조건 11개를 배포 ZIP별로 3회씩 실행했다. 이전 버전은 선언된 관계만 검사했다. 개선판은 문서·구현 12건과 의존 관계 12건을 모두 발견했고 대조군 9건에서는 후보가 없었다. [데이터](../benchmarks/results/2026-12-14-discovery.json)와 [차트](../benchmarks/results/2026-12-14-discovery.png)에서 확인할 수 있다. 크기와 개수 경고의 순서를 가정한 테스트를 수정해 각각의 경고를 확인했다. 배포본의 요구사항 테스트 65건을 통과했다.

K-CODE-DEPENDENCY-DIRECTION을 제공 및 사용 경로에, R-CODE-ABSENCE-CLAIM-NARROW-SEARCH를 탐색 공백 표시에, R-CODE-UE-EVIDENCE-PROXY를 별도 실행 확인에 적용했다. 엔진 세부 사항과 라이브러리 선정은 제외했다.

## 한계

[탐색](../agents/references/checking-evidence.kr.md#미등록-요구사항과-의존-관계-탐색)은 제한된 정적 단서를 사용한다. 결과만으로 완전성을 입증할 수 없다. 지원하지 않는 문장, 생성 파일, 동적 참조와 외부 관계는 별도 확인한다. 독립 검토 대기 중이다.
