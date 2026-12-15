# Tick 선행 조건과 이벤트 갱신 비교하기

K-CODE-UE-TICK-ORDER-MEASUREMENT | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

어느 프레임의 값이 필요한지 정한다. 동일한 작업량에서 처리 시간과 화면에 반영된 값의 지연을 비교한다.

Tick Group은 프레임 안의 실행 단계를 정한다. TG_PostPhysics는 물리 계산 뒤에 실행된다. 특정 대상의 갱신을 기다리려면 AddTickPrerequisiteActor나 AddTickPrerequisiteComponent로 연결한다. 변화가 드물면 최초 값과 변경 알림을 조합해 본다. 값을 만드는 쪽과 읽는 쪽에 프레임 번호, 갱신 횟수, 처리 시간을 기록하고 같은 빌드와 장비, 장면에서 Unreal Insights로 비교한다.

## 적용 조건과 예외

연속 보간에는 프레임마다 계산이 필요할 수 있다. 평균 CPU 시간이 줄어도 한 프레임이 늦어지거나 미룬 작업이 몰릴 수 있다.

## 확인 방법

대기, 단일 변경, 집중 변경, 일시 정지, 재활성화를 시험한다. 프레임 시간의 중앙값과 95백분위수, 최대 지연, 누락 수를 비교한다. 첫 표시와 갱신 대상 교체도 확인한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Actor Ticking - groups and dependencies](https://dev.epicgames.com/documentation/en-us/unreal-engine/actor-ticking-in-unreal-engine)
- [Epic Unreal Insights - tracing](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine)

관련 자료는 [K-CODE-PERFORMANCE-MEASUREMENT](K-CODE-PERFORMANCE-MEASUREMENT.kr.md), [K-CODE-UE-COMPONENT-START-STATE](K-CODE-UE-COMPONENT-START-STATE.kr.md).
