# 실행 횟수가 달라지는 작업의 인수와 결과 연결

- 날짜 2026-12-13
- OneStep 버전 31af9c94 및 로컬 프로세스 트리 검증 변경분
- Scout, Revise, Code, Review 확장 경로
- 종류: 문제
- 상태: received
- 검토한 Windows MSVC 및 C# 코드, 프로세스당 한 작업

## 기대와 관찰

기존 실행기는 작업자에 잘못된 인수인 "wrong 999"를 전달해도 부모가 42를 출력하고 필수 DLL 확인 지점에 도달해 두 프로세스가 정상 종료하면 통과시켰다. 고정 횟수 선언은 실행 중 작업 선택을 표현하기 어려웠다. 결과 합계만 대조하면 두 답이 서로 바뀌어도 통과할 수 있었다.

## 수정과 검증

[가이드](../agents/references/checking-evidence.kr.md)는 가능한 ID, 정확한 인수, 독립적인 기대값, 필수 작업과 선택 범위를 선언한다. [관찰 도구](../tools/child_trace.py)는 이번 실행의 채널로 사전 배정, 런타임 인수, 최종 값을 기록한다. [감사 도구](../tools/work_evidence.py)는 기존 실행 파일, 모듈과 종료 검사를 유지하고 실행 ID, 부모, 실행 파일, 작업 ID 및 작업자 PID로 관찰값을 연결한다. 작업별 조회에는 신뢰한 기록과 민감하지 않은 테스트 데이터를 사용한다.

[배포본 실험](../benchmarks/results/2026-12-13-dynamic-work.json)과 [차트](../benchmarks/results/2026-12-13-dynamic-work.png)는 Framework와 MSVC에서 조건별 세 번씩 확인했다. 36건 모두 기대한 판정과 일치했다. 정상 실행과 완료 순서 역전 12건은 통과했다. 인수 분리와 결과 교환 12건은 실패했다. 결과 누락과 중복 배정 12건은 보류했다. 동적 배정 6건은 같은 빌드로 두 작업을 실행한 뒤 세 작업으로 재실행했다. [통합 테스트](../tools/test_work_evidence.py)는 SDK 작업자, 손자, 사후 배정, 다른 기록 혼입 및 후속 검사 차단을 포함한다.

R-CODE-PS-STARTPROCESS-ARG-QUOTING은 공백과 빈 값까지 보존하는 수신 인수 배열에, K-CODE-CONCURRENCY-LIFETIMES는 전체 작업 종료 후 대조에 적용했다. K-CODE-UE-PIE-VERIFICATION과 R-CODE-UE-EVIDENCE-PROXY는 실제 실행 주체와 관찰 순서 검증에, K-CODE-CHANGE-TESTS는 합계와 부모 출력이 같은 대조군에 적용했다. 엔진 전용 구현 및 미연결 프로젝트는 제외했다.

## 한계

검토한 계측 코드가 실제 값을 보고해야 한다. 미리 정한 작업 후보의 범위와 필수 ID를 확인한다. 선택 작업에 대한 스케줄러의 판단과 별도 업무 효과는 독립적으로 검증해야 한다. 독립 검토 대기 중이다.
