# 최종 결과물과 원문을 양방향으로 대조하기

- 날짜 2026-12-15
- 버전 1d217a81과 로컬 작업 변경분. 지침 해시는 [결과](../benchmarks/results/2026-12-15-output-quality.json)에 수록
- Scout, Research, Planning, Code, Review 사용. 관찰 대상에 Document와 Fiction 포함
- 유형 제안
- 상태 verifying
- Windows, gpt-6-sol, codex-cli 0.163.0

## 남은 문제

[전후 비교](../benchmarks/intent.md)에서 [완료 지침](../agents/vegabond-agent.md#completion-evidence-for-any-deliverable)에 양방향 대조를 추가하고 여섯 과제로 누락, 근거 없는 구체화, 기존 의미 보존을 확인했다. 이전 공지 네 건이 티켓 종류를 임의로 정했고 소설 네 건에서 가족 관계가 빠졌다. 새 실행에서는 두 지침 모두 여섯 과제에 통과해 반복적인 효과는 아직 입증되지 않았다. 더 어려운 별도 예제를 여러 번 실행해 확인한 뒤 마무리한다. 신규 입력과 전체 토큰을 함께 살핀다.
