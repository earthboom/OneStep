# 반복 실행과 하위 프로세스별 부모 관계 및 DLL 실행 검증

- 날짜 2026-12-13
- OneStep 버전 31af9c94 및 로컬 직계 자식 실행 검증 변경분
- Scout, Revise, Code, Review 확장 경로
- 종류: 문제
- 상태: received
- Windows x64, 검토한 MSVC와 C# 소스

## 기대와 관찰

기존 방식은 출력 경로별로 한 건의 근거를 보관해 두 번 실행하라는 선언을 거부했다. 의도한 손자 실행과 동일 EXE 반복 실행도 거부했다. 실행 파일별 총횟수만 세면 각 자식이 손자 두 개를 실행해야 할 때 한쪽이 셋, 다른 쪽이 하나인 경우도 통과할 수 있다.

## 수정과 근거

[가이드](../agents/references/checking-evidence.kr.md)는 부모마다 필요한 횟수를 양의 정수로 지정하고 하위 프로세스를 중첩 선언한다. [빌드](../tools/binary_evidence.py)는 출력마다 한 번 수행한다. [관찰 도구](../tools/child_trace.py)는 전체 작업이 끝날 때까지 핸들을 유지하고 PID별로 실제 부모와 실행 근거를 수집한다. [감사 도구](../tools/check_evidence.py)는 수집 완료 후 최상위 프로세스부터 관계를 확인한다. 부모별 횟수를 대조하고 연결되지 않은 기록을 거부하며 모듈 서명, 지문, 프로세스 식별 정보와 종료 코드를 실행별로 확인한다.

[배포본 실험](../benchmarks/results/2026-12-13-process-tree.json)과 [차트](../benchmarks/results/2026-12-13-process-tree.png)는 새 디렉터리에서 Framework와 MSVC로 여섯 조건을 각각 세 번 검증했다. 동시 요청 및 순차 실행 12건이 통과했다. 자식 누락, 손자 수 3개와 1개, DLL 호출 하나 누락의 18건은 보류했다. 손자 하나가 종료 코드 9를 반환한 6건은 실패했다. 부모의 출력은 모두 42였다. 정상 사례마다 재실행과 손자 소스, DLL 소스, EXE 및 DLL을 각각 변경했을 때의 재사용 차단을 확인했다. [회귀 검사](../tools/test_child_evidence.py)는 부모의 늦은 보고, SDK 진입 어셈블리, 같은 EXE의 재귀 실행, 잘못된 PID, 연결이 끊긴 분기, 순환 기록과 후속 검사 차단을 다룬다.

K-CODE-CONCURRENCY-LIFETIMES와 K-CODE-RESOURCE-OWNERSHIP은 작업 종료까지 자원 유지에, K-CODE-API-CONTRACTS는 기본 횟수와 호환성에 적용했다. K-CODE-UE-PIE-VERIFICATION과 R-CODE-UE-EVIDENCE-PROXY는 실제 실행 주체 대조에, K-CODE-CHANGE-TESTS는 출력과 실행 총수가 같은 대조군에 적용했다. 엔진 고유 구현과 연결되지 않은 프로젝트는 제외했다.

## 한계

부모별 고정 횟수를 선언하고 계측 코드와 별도 보관한 지문을 신뢰하는 경우에 적용한다. 동시 요청 실험에서는 종료를 기다리지 않고 실행을 요청한다. 실제 동시 스케줄링까지 확인하지는 않는다. 인수, 요청별 출력과 업무 효과는 별도로 검증해야 한다. 독립 검토 대기 중이다.
