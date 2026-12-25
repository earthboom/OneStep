# 소프트웨어 설계

## 설계 결정

[환경과 호출부](../vegabond-code/SKILL.md#identify-the-working-environment)를 살핀다. 기대 결과가 달라지는 구체적 입력으로 모호함을 해소한다. 중요한 불확실성은 기준 원문이나 작은 시제품으로 확인한다. 설계 요청은 결정까지 진행한다.

불변 조건의 책임 주체와 수명, 허용 전이, 관측 주체를 정한다. 정상 사용과 실패 흐름을 인터페이스 사이에서 추적한다. 가능하다면 부분 기록, 취소, 동시성, 재시도와 정리까지 포함한다. 호출자가 관측하는 값과 유지되는 상태를 밝힌다. 후보를 같은 제약으로 비교하고 확정된 선택에는 기존 패턴을 쓴다.

게임은 [이전 근거](../../knowledge/game/K-GAME-RESEARCH-USE.md)를 실제 권한, 플랫폼과 전제 조건에 맞춰 검토한다. 대표적인 플레이로 [신규 게임 기반](references/gameplay-framework.md#plan-a-new-game-foundation)을 정한다. 필요할 때 [기능 경계](references/gameplay-framework.md), [입력과 타격 피드백](references/gameplay-framework.md#design-gameplay-feedback), 데이터 변경·스트리밍·프레임 예산·화면 밖 동작의 [월드 정책](references/world-lifecycle.md)을 확인한다.

공통 규칙, 이관과 호환성의 [적용 순서](references/scope-and-delivery.md)를 정한다. 의존성이 깨지면 실패할 공개 경로의 단언을 짚는다. 공통 변환이라면 영향을 받을 기존 호출부, 대안을 구별할 입력과 기대 결과, 과도한 적용을 잡는 반대 경계를 확인한다.

## 결정 전달

후속 작업 전에 [설계 검토](references/review.md)를 적용한다. [관찰할 수 있는 선택](../../agents/references/design-communication.md), 득실과 미확정 가정을 설명한다. 주요 주장마다 검증 방법, 환경과 기대 결과를 연결하고 성능이 중요하면 예산을 수치화한다. 설계 근거와 [구현 검증](../vegabond-code/references/verification.md)을 구분한다.
