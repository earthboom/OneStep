# 실행 중 새로 생성한 작업 유형과 한 프로세스의 여러 결과 연결

- 날짜 2026-12-13
- OneStep 버전 31af9c94 및 로컬 동적 실행 검증 변경분
- Scout, Revise, Code, Review 확장 경로
- 종류: 문제
- 상태: received
- 검토한 계측 코드가 포함된 Windows MSVC와 C# 호스트 또는 작업자

## 기대와 관찰

기존 검사는 작업을 PID로 식별하고 미리 정의한 사례 목록을 요구했다. 실제 작업자 하나에서 두 번째 시작 이벤트를 보내면 인수 중복으로 보류했다. 하나의 PID만으로 동시에 진행 중인 두 요청을 구분할 수 없으며 새로운 유형의 기대값을 작업자가 낸 값만으로 확정할 수 없다.

## 수정과 근거

[가이드](../agents/references/checking-evidence.kr.md)에 작업 단위 검증 규칙을 추가했다. [관찰 도구](../tools/child_trace.py)는 배정, 실제 수신 입력 및 완료를 기록한다. [검사기](../tools/task_evidence.py)는 실행 전체에서 고유한 ID에 생성 주체, 실행 파일, 작업자 PID를 연결한다. [실행기](../tools/run_evidence.py)는 명시적으로 선택한 기준 구현에 작업 ID, 유형과 입력만 전달한다. 감사에서는 기준 구현을 다시 실행하지 않고 요청, 기준 소스, 실행 및 결과의 연결을 대조한다.

[배포본 실험](../benchmarks/results/2026-12-13-runtime-tasks.json)과 [차트](../benchmarks/results/2026-12-13-runtime-tasks.png)는 환경별 여섯 조건을 세 번씩 검증했다. 정상 처리와 새 유형 생성 12건은 통과했다. 결과 교환과 입력 변경 12건은 실패했다. 검증 규칙 누락과 미완료 12건은 보류했다. 추가 재실행 6건은 같은 바이너리에서 scale/3과 scale/4를 scale/7과 scale/8로 바꿨다. 호스트의 출력은 모두 OK였다. [통합 테스트](../tools/test_task_evidence.py)는 SDK 호스트, DLL을 호출하는 자식의 다중 작업, 여러 스레드, 실행 중 생성한 ID, 유니코드, 기준 프로그램의 일부 응답 누락, 기록 혼입, 소스 변경 및 후속 단계 차단도 검사한다.

K-CODE-CONCURRENCY-LIFETIMES는 작업과 프로세스의 수명 분리에, K-CODE-DESIGN-VALIDATION-EVIDENCE는 진행 중인 작업의 교차 및 역순 완료 검증에 적용했다. R-CODE-UE-EVIDENCE-PROXY와 K-CODE-CHANGE-TESTS는 독립적인 기준 구현과 동일 출력 대조군에, K-CODE-MAINTAINABILITY-EVIDENCE는 기존 실행 규칙 유지에 적용했다. 엔진 고유 계측과 미연결 프로젝트는 제외했다.

## 한계

기준 프로그램은 로컬 권한으로 실행되므로 사전 검토가 필요하다. 처음 보는 동작의 의미를 검증하려면 독립적인 규칙이 필요하다. 전혀 보고하지 않은 작업, 작업별 개별 DLL 호출 및 외부 효과는 별도 근거가 필요하다. 독립 검토 대기 중이다.
