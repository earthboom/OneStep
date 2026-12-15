# 변경된 입력을 확인한 뒤 재계산 결과를 신뢰하기

- 날짜 2026-12-15
- 버전 1d217a81과 로컬 수정본. 정확한 지침 해시는 [측정 결과](../benchmarks/results/2026-12-15-workplace.json)에 수록
- Scout, Create, Planning, Code, Review 사용
- 유형 문제
- 상태 verifying
- Windows, codex-cli 0.163.0, gpt-6-sol

[야간 배차](../benchmarks/workplace.md)에서 74e5d0fa1be3은 H의 예외는 적용했지만 사용자가 비상 공간 2칸을 해제한 뒤에도 8칸으로 계산을 시작했다. 실행한 코드와 최종 JSON 모두 같은 화물을 잘못 골랐다. 보고한 잔여량 0은 우연히 정답과 일치했다. 선택한 화물은 10칸 중 8칸만 채웠다.

[새 절차](../agents/references/intent-change.md)에서 변경하거나 철회한 조건을 작업과 검증에 연결한다. 이전 초안과 요청을 고정하고 공통 지침과 새 참조 문서만 교체해 세 세션에서 재실행했다. 이전 실패 한 건과 통과 두 건 모두 원래 수정 기준을 충족했다. 공통 지침의 동작을 확인한 것으로 선택형 Python 실행기 사용을 확인한 실험은 아니다. 합성 사례 하나를 세 번 다시 시험한 결과로 일반적인 개선을 입증할 수 없다.

[배포본 대조 실험](../benchmarks/results/2026-12-15-revised-input.json)은 우선순위별로 미리 정렬한 축소 화물 목록을 별도로 사용했다. 실제 실행기는 정상 구현을 통과시키고 작업만 이전 값 사용, 검산만 이전 값 사용, 양쪽 모두 이전 값 사용, 양쪽 모두 10으로 고정, 양쪽 모두 보류 변경 무시의 다섯 결함을 차단했다. 별도 감사 결과도 일치했다. [회귀 검사](../tools/test_intent_change.py)를 참고한다. K-CODE-ACTIVE-DESIGN-REVIEW와 K-CODE-CHANGE-TESTS를 항목별 되돌리기 검사에, K-CODE-AI-CHANGE-QUALITY와 R-CODE-UE-EVIDENCE-PROXY를 정상 사례 보존과 독립 기대값 확인에 적용했다. 엔진 전용 시간 측정은 제외했다.

요청 해석의 적절성과 다른 변경으로의 일반화는 독립 검토를 기다린다. 임의의 자연어에서 의미를 도구만으로 검증할 수는 없다.
