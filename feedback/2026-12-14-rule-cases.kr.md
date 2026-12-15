# 명시한 요구사항에서 누락된 회귀 테스트 생성

- 날짜 2026-12-14
- OneStep 버전 18577d19
- Scout, Revise, Code, Review 확장 경로
- 종류 문제
- 상태 접수
- Windows CPython 3.12, MSVC, .NET Framework

## 관찰과 기대 동작

기존 사례는 9와 11에서 VIP, 10에서 일반 회원을 확인했다. 이전 생성기는 10의 VIP 사례를 추가하지 못했다. 검토한 수치 경계, 회원 여부와 등급 조건을 이용해 기대값을 독립적으로 정해야 한다. 규칙에서 제외한 조합을 사용해 생존 변이를 해결해서는 안 된다.

## 변경과 확인

[생성기](../tools/requirement_cases.py)는 제한된 조건 조합을 기존 사례와 비교하고 정답 누락, 기대값 충돌과 모순되는 제약을 거부한다. [예제](../benchmarks/examples/member-prices.json)는 후보 28개에서 제외 7개와 기존 3개를 빼고 18개를 추가한다. 처음에는 기존 입력도 모두 새 경계로 확장했다. 입력과 경계 기준을 분리해 불필요한 6개를 줄였다. [테스트](../tools/test_requirement_cases.py)는 반복 계획, 실제 재실행, 거부와 후속 단계 차단을 확인한다. [사용 안내](../agents/references/checking-evidence.md#generate-missing-combinations-from-requirements)에 입력 형식을 설명했다.

[벤치마크](../benchmarks/test_requirement_cases.py)는 10에서 <를 <=로 바꾸었다. 기존 ZIP은 자료형이 있는 사례만 사용하고 개선판은 조건표를 추가했다. 두 ZIP에서 각 3개 언어, 3가지 조건을 3회씩 실행했다. 누락 9건 모두 변이를 탐지했다. 명시적 제외 9건은 차단을 유지했고 기존 탐지 9건에서는 중복 파일이 없었다. [원본](../benchmarks/results/2026-12-14-requirement-cases.json)과 [차트](../benchmarks/results/2026-12-14-requirement-cases.png)를 참고한다. 배포 도구에서 신규 테스트 12개가 모두 통과했다. 기존 자료형 테스트 8개는 Git 초기화 오류가 발생해 별도로 다시 실행했고 모두 통과했다.

K-CODE-DESIGN-VALIDATION-EVIDENCE를 기준 측정과 반례 검증에, K-CODE-CONFIGURATION-POLICY를 규칙 충돌 처리에, R-CODE-UE-EVIDENCE-PROXY를 VIP와 일반 회원의 독립 대조에 적용했다. 엔진별 절차와 연결되지 않은 자료는 제외했다.

## 한계

원래 요구사항과 조건표가 일치하는지 검토해야 한다. 누락은 명시한 사례를 기준으로 판단한다. 숫자 구간은 표본으로 검사하며 모든 동작을 입증할 수 없다. 벤치마크는 한 가지 합성 변경을 다룬다. 독립 검토를 기다린다.
