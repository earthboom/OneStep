# 살아남은 변이를 반복 실행 가능한 회귀 테스트로 보강하기

- 날짜 2026-12-14
- OneStep 버전 1bb016f6 및 로컬 뮤테이션·실행 범위 변경
- Scout, Revise, Code, Review 확장 경로
- 종류 문제
- 상태 접수
- Windows CPython 3.12, MSVC, .NET Framework, .NET SDK

## 기대 동작과 관찰

기존 뮤테이션 검증은 9, 10, 11을 실행하고도 10의 잘못된 가격을 무시한 테스트의 완료를 차단했다. 별도 가격표가 있어도 새 테스트 작성과 확인은 수동이었다. 현재 반환값을 그대로 정답으로 쓰면 구현 결함을 고정할 위험이 있다.

## 개선과 확인

[회귀 테스트 생성기](../tools/mutation_repair.py)는 기존 검증을 통과한 변이가 있을 때만 검토한 정수 규칙에서 표본을 선택한다. [실행 도구](../tools/run_evidence.py)는 새 복사본에서 원본 대조 실행 두 번과 생존 변이별 두 번의 검사를 수행한다. [감사 도구](../tools/mutation_evidence.py)는 호출 소스를 재구성하고 실행 식별자와 실패 입력을 비교하며 미해결 상태를 보존한다. 효과가 확인된 테스트는 별도 파일로 내보낸다. [사용 안내](../agents/references/checking-evidence.md#strengthen-tests-for-surviving-mutations)를 참고한다.

[벤치마크](../benchmarks/test_mutation_repair.py)는 두 배포 ZIP을 각각 풀고 Python, C++, C#에서 조건별 3회 실행했다. 보강 가능한 9건 모두 입력 10에서 <와 <=를 구별했다. 기대값 누락 9건은 차단을 유지했고 기존 탐지 9건은 중복 생성이 없었다. [데이터](../benchmarks/results/2026-12-14-mutation-repair.json)와 [차트](../benchmarks/results/2026-12-14-mutation-repair.png)는 한 종류의 합성 변경을 다룬다.

[회귀 테스트](../tools/test_mutation_repair.py) 11개가 로컬과 배포본에서 각각 모두 통과했다. 규칙 충돌, 실행 오류, 실행 범위 부족, 기록 재사용과 변조, SDK 빌드, 독립 실행과 선행 단계 차단을 확인했다. 배포본 안내의 명령과 생성 파일 해시도 별도로 확인했다.

K-CODE-CHANGE-TESTS와 K-CODE-AI-CHANGE-QUALITY를 공개 명령 테스트, 독립 기대값과 오류 버전 재실행에 적용했다. R-CODE-UE-EVIDENCE-PROXY를 동일 실행 범위의 대조군과 의도적인 경계 기대값 누락에 적용했다. 엔진별 절차와 관련 없는 외부 자료는 제외했다.

## 한계

명시적인 선언과 출력 경로가 필요하다. 출처 표기만으로 규칙의 권위를 입증할 수 없으며 구간 표본이 모든 동작을 보장하지 않는다. 정수 하나를 받아 정수 하나를 반환하는 순수 함수에 적용한다. 생성 파일은 통합 전에 검토한다. 독립 검토를 기다린다.
