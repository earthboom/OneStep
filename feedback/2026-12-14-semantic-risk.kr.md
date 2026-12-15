# 여러 파일이 함께 바뀌었을 때 판정 경계 변경과 다른 수정 구분

- 날짜 2026-12-14
- OneStep 버전 1d217a81과 로컬 신규 위험 탐색 변경
- Scout, Revise, Code Design, Code, Review 확장 경로
- 종류 문제
- 상태 접수
- Windows CPython 3.12

## 관찰과 기대

[이전 비교](../benchmarks/results/2026-12-14-exploration.json)에서 Beta와 Gamma를 함께 바꾸면 세 번 밀렸던 Beta가 먼저 실행돼 Gamma 결함 탐지가 늦어졌다. Beta에 추가한 조건도 음수의 동작을 바꾸므로 9와 10에서 통과한 결과로 동작이 같다고 볼 수 없다. 변경한 비교식과 소비자를 구분하면서도 검증을 면제하지 않아야 한다.

## 변경 및 검증

[구조 분석](../tools/semantic_risk.py)은 Git 기준, 별도 해시를 확인한 성공 근거 또는 호환되는 로컬 관측과 Python 구문 및 보수적 토큰 신호를 비교한다. [계획기](../tools/verification_schedule.py)는 대상과 가중치 기여분, 영향받는 후속 검사를 표시한다. 과거 유사성은 원본 실패가 복구된 관측에서만 반영한다. [안내서](../agents/references/checking-evidence.md#assess-changed-behavior-and-downstream-impact)와 [테스트](../tools/test_semantic_risk.py)는 비교 변경과 추가, 중복 비교, 다른 피연산자와 범위, 토큰 분석 한계, 원문 비노출, 영향 전파, 근거 연결과 주석 변경 시 재검증을 다룬다.

K-CODE-CHANGE-TESTS와 K-CODE-MAINTAINABILITY-EVIDENCE는 동작 대조와 구조 근거의 한계, K-CODE-DEPENDENCY-DIRECTION은 중복 의존 경로 집계, K-CODE-PERFORMANCE-MEASUREMENT는 같은 작업량의 교대 실험, R-CODE-UE-EVIDENCE-PROXY와 R-CODE-CHAINED-CHECK-DOES-NOT-GATE는 원본 통과와 실제 후속 검사 차단 확인에 적용했다. 엔진 전용 리팩터링과 외부 시스템 처리는 범위에서 제외했다.

[벤치마크](../benchmarks/test_adaptive.py)는 동일 배포 ZIP과 고정한 학습 이력에서 다섯 조건을 각 방식으로 세 번씩 실행했다. 15쌍 모두 판정과 보류, 실행 횟수, 변이 횟수가 일치했다. 동시 변경 중 Gamma 오류의 첫 탐지 중앙값은 424.32ms에서 89.72ms로 줄었다. 결함을 Beta로 바꿔도 첫 순서를 유지했다(86.99ms와 84.55ms). 정밀 분석 방식의 결함 사례 12회 모두 결함 검사가 첫 순서였다. 초기 정책에서 단순 변경을 과도하게 승격해 기존 대조가 실패했다. 승격을 조건·경계·예외 변경으로 한정한 뒤 대조 24건이 모두 통과했다. 안내서 예제와 배포본 검사 120개, 배포 테스트 19개, 정책·근거 검사 64개, 벤치마크 회귀 검사 66개가 통과했다. 이후 반복 측정에서 결함 위치를 바꾼 뒤 원래 입력으로 제대로 복원되지 않는 문제가 드러났다. 해당 측정은 폐기했다. 조건마다 파일을 원래 바이트로 복원하고 바뀐 모듈을 확인하도록 수정한 뒤 해당 회귀 검사와 15쌍 전체 측정을 다시 수행했다. [원자료](../benchmarks/results/2026-12-14-semantic-risk.json)와 [차트](../benchmarks/results/2026-12-14-semantic-risk.png)에 기록했다.

## 한계

가중치는 계획을 위한 가정이다. 구조 정보만으로 의도나 업무 중요도를 증명할 수 없다. 같은 예상 비용과 Python 합성 결함을 사용한 실험으로 운영 환경 성능을 예측할 수 없다. 컴파일 대상은 파일 단위 토큰 분석에 한정한다. 독립 검토 대기 중이다.
