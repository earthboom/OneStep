# Scout

## 작업 정의와 분류

[Agent](../../agents/vegabond-agent.kr.md)를 한 번 적용한다. 자체적으로 해결할 수 있는 일은 직접 처리한다. 구체적인 필요가 없으면 저장소 탐색과 추가 지침을 생략한다.

## 작업을 스킬 및 검사와 연결

- 프로젝트의 관련 원본을 먼저 확인한다. 지역 관례, 이전 결정, 재개한 작업, 복잡한 기능과 반복 오류에 [지식](../vegabond-knowledge/SKILL.kr.md)을 활용한다. 설정된 프로젝트에서는 접근법을 정하기 전에 [경험 검색](../vegabond-knowledge/references/automatic-experience.kr.md)을 실행한다. 발생 조건과 반례를 확인한다. 무관한 저장소는 생략한다.
- 변경된 동작을 실행한다. 불확실한 수정은 [구현](../vegabond-code/references/local-implementation.kr.md)을 참조한다. 소프트웨어 검토나 위험한 상태 변경에는 [코드 검사](../vegabond-review/references/code.kr.md)를 읽는다. 언리얼에서는 항상 [에셋 소유권](../vegabond-code/references/cpp-project-guidelines.kr.md)을 적용하고 재컴파일 없이 편집기 변경을 확인한다.
- 연속성과 독자 피드백에는 [소설](../vegabond-fiction/SKILL.kr.md)을, 전문 기준에는 [검토](../vegabond-review/SKILL.kr.md)를 활용한다. 그 밖의 스킬은 필요할 때 호출한다.
- 여러 시스템에 걸친 중대한 변경, 출시 또는 데이터 손실 위험에는 [단계별 검사](../../agents/references/work-lifecycle.kr.md)를 사용한다.

## 비용이 큰 설계 가정 재검토

수정이 반복해서 실패하면 전제를 재검토하고 대안 설명을 시험한다.
