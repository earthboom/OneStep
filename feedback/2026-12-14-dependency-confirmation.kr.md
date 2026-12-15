# 제공 코드의 반복 변경과 실행으로 발견된 의존 관계 확정

- 날짜 2026-12-14
- 사용 버전 18577d19 및 로컬 정적 탐색 변경 사항
- Scout, Revise, Code, Review 확장 경로
- 유형 문제
- 상태 received
- Windows CPython 3.12, MSVC, .NET Framework

## 관찰과 기대

정적 탐색은 사용하지 않는 import, 반환값을 무시하는 호출, 경계 검증문에 모두 같은 Python 의존 관계를 보고했다. 어느 경우에 테스트 결과가 바뀌는지 구별할 수 없었다. 관계를 확정하기 전에 원본 확인과 분리한 변경의 반복 실행, 원본 복원을 통해 이를 구별해야 한다.

## 변경과 검증

[탐색 도구](../tools/requirement_impact.py)에 [예제](../benchmarks/examples/confirmation/review.json)와 --discover를 전달한다. 의존 관계 ID와 명령을 검토한 뒤 --confirm에 그 ID를 전달한다. [실행 검증기](../tools/dependency_confirmation.py)는 기존 변이 시험과 실행 이미지 근거, [Python 호출 경로](../tools/dependency_probe.py)를 사용한다. 원본 선언을 바꾸지 않고 확정된 관계와 관측값을 저장할 수 있다. 오래된 ID, 혼합 경로, 프로그램 오류, 탐지하지 못한 변이는 확정 근거가 될 수 없다.

[벤치마크](../benchmarks/test_confirmation.py)는 10가지 조건을 배포 ZIP마다 3회 실행했다. 개선판은 양성 12건을 확정하고 음성 18건 모두 확정하지 않았다. [결과](../benchmarks/results/2026-12-14-confirmation.json)와 [차트](../benchmarks/results/2026-12-14-confirmation.png)에서 확인할 수 있다. 배포본의 [지침](../agents/references/checking-evidence.kr.md#실제-실행으로-의존-관계-확정하기) 재현과 요구사항 테스트 77개를 통과했다.

K-CODE-DEPENDENCY-DIRECTION을 의존 방향 검사에, K-CODE-CHANGE-TESTS와 R-CODE-UE-EVIDENCE-PROXY를 미사용 및 무시 대조군에, R-CODE-CHAINED-CHECK-DOES-NOT-GATE를 원본 미통과 시 중단에 적용했다. 외부 계정 연결과 Git 브랜치 복구는 제외했다.

## 한계

신뢰할 수 있는 독립 검사만 실행한다. 임시 사본은 외부 영향을 격리하지 못한다. Python은 특정 파일 경로를 확인하고 컴파일 검사는 소스 두 개로 만든 프로그램의 영향을 확인한다. 양성 판정만으로 정책 의도나 전체 테스트를 보증할 수 없다. 독립 검토 대기 중이다.
