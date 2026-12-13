# 변경 파일과 Python 테스트 실행 범위 연결

- 날짜 2026-12-14
- OneStep 버전 1bb016f6 및 로컬 변경
- Scout, Revise, Code, Review 확장 경로
- 유형 문제
- 상태 접수
- 로컬 Git 작업 트리, Windows CPython 3.12 및 배포 ZIP

## 기대 동작과 관찰 결과

변경 파일을 대상으로 선언하고 예상 출력만 맞추면 변경 함수를 호출하지 않아도 완료 판정을 받을 수 있었다. 개선 전에는 실행 범위가 부족한 15건이 모두 완료됐다. 정답만 출력, 모듈만 불러오기, 한 줄 함수 본문 미실행, 조건문의 한쪽 경로 누락, 다른 파일 실행을 각각 3회 재현했다.

## 개선과 검증

[계획 및 결과 감사](../tools/execution_coverage.py)에서 변경한 실행 지점과 [Python 실행 기록](../tools/execution_trace.py)을 연결했다. 파일과 변경 전후 내용이 일치하는 유효한 통과 기록끼리 실행 범위를 합산한다. 실행 지점이 누락되면 전체 완료와 이에 의존하는 검증을 차단한다. [사용 안내](../agents/references/checking-evidence.kr.md#변경된-python-코드의-실행-범위)에서 지점별 테스트 확인 방법과 측정 필수 옵션을 설명한다.

[벤치마크](../benchmarks/test_execution_coverage.py)는 버전별로 새 Git 저장소에서 합성 사례 8종을 한 묶음으로 3회 실행했다. [데이터](../benchmarks/results/2026-12-14-execution-coverage.json)와 [차트](../benchmarks/results/2026-12-14-execution-coverage.png)에서 재생성한 ZIP의 판정 24건이 모두 기대와 일치했다. 실행이 부족한 15건은 모두 차단했다. 정상 실행과 주석만 바꾼 경우는 통과했고 오답은 차단했다. 압축을 푼 도구에서 [통합 테스트](../tools/test_execution_coverage.py) 11건도 통과했다.

K-CODE-CHANGE-TESTS와 K-CODE-AI-CHANGE-QUALITY에 따라 호출부에서 동작을 확인하고 기대 출력도 독립적으로 대조했다. R-CODE-UE-EVIDENCE-PROXY에 따라 정상 대조군과 실패 사례를 함께 확인했다. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH에 따라 실행기와 감사 경로를 모두 확인하고 미지원 범위를 기록했다. 엔진별 절차와 외부 증거는 이번 범위에서 제외했다.

## 한계

신뢰하는 실행 환경에서 일부 실행 줄, 함수 진입과 조건 분기를 관측한다. 단언문의 품질이나 모든 경로를 보장할 수 없다. 자식 프로세스와 컴파일된 코드의 소스 줄은 이번 계측 대상에서 제외했다. `--require-execution-coverage`로 미측정 변경을 차단할 수 있다. 독립 검토 대기 중이다.
