# 코드 작업

## 작업 환경 확인

공개 진입점과 호출부, 테스트, 빌드 설정, 실행 환경에서 실제 구성 요소와 언어를 확인한다. 구체적인 사례의 판정이 해석에 따라 달라질 때만 프로젝트 용어집과 관련 계약, 호출부를 대조한다. 설계가 정해진 국소 변경은 [구현 안내](references/local-implementation.md)를 따른다.

C++ 구현 전 [프로젝트 지침](references/cpp-project-guidelines.md)을 읽는다. 언리얼 에셋의 값 관리 주체와 에디터 설정을 보존한다. 언어 기능, 공개 API, 소유권, 패턴, 최적화는 관련 [C++ 상세 자료](references/cpp-implementation.md)를 살핀다. [게임 근거](../../knowledge/game/K-GAME-RESEARCH-USE.md)를 실제 엔진, 플랫폼, 상태 결정 권한과 증상에 비춰 확인한다.

## 설계 범위

소유권, 수명, 동시성, 영속성, 통합, 이관이나 공개 동작이 미정이면 [설계](../vegabond-code-design/SKILL.md)를 참조한다. 단계별 변경은 소비자 간 [호환 가능한 단위](../vegabond-code-design/references/scope-and-delivery.md)를 정한다.

새 게임의 골격을 만들기 전에 [기반 결정](../vegabond-code-design/references/gameplay-framework.md#plan-a-new-game-foundation)을 내린다. 기존 게임은 확장 지점을 재사용하고 [기능 의존성](../vegabond-code-design/references/gameplay-framework.md#make-feature-dependencies-explicit)을 확인한다. 공통 계약이 바뀌면 설계를 다시 살핀다.

## 구현과 조사

결함을 재현하거나 독립적인 기대 결과를 정한다. 원인 후보를 구별할 관측을 선택한다. 영향받는 빌드와 테스트, 실행은 [검증](references/verification.md)을 따른다. 공통 변환 때문에 위험해지는 기존 호출부까지 실제 호출부에서 결정의 영향을 확인한다. 회귀를 잡는 기존 단언을 재사용하고 빈틈이 있으면 경계 양쪽과 보존 동작, 오류 상태 및 재시도를 확인한다.

게임에서는 해당 [회귀 검사](references/verification.md#gameplay-regression-checks), 입력·타격·에셋 변경의 [피드백 검사](references/verification.md#gameplay-feedback-checks), 데이터·스트리밍·풀링·렌더링 예산·NPC 수명의 [실행 검사](references/world-lifecycle-verification.md)를 수행한다.

## 결과 전달

관찰한 공개 동작과 근거, 남은 공백을 알린다. 정적 분석과 실행 검증을 구분한다.
