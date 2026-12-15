# 네트워크 회귀 테스트에서 확인할 조건 고르기

K-CODE-UE-NETWORK-REGRESSION-MATRIX | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 검토 방법 | 사용 중

## 적용 방법

서버와 실제 수신 클라이언트를 함께 본다. 전송 기록, 반영된 상태, 플레이어가 본 결과를 구분한다.

값 규칙은 독립 테스트로, 생명주기는 World에서 확인한다. 전송과 Prediction은 서버, owner, 다른 클라이언트에서 따로 본다. 실제 실행 역할과 Iris 사용 여부를 기록한다. Network Emulation에서 지연(PktLag), 손실(PktLoss), 지연 변동(PktJitter)을 하나씩 바꾼다. Networking Insights에서 패킷에 담긴 속성과 RPC를 확인하고 수신 객체와 화면의 결과도 검사한다.

## 적용 조건과 예외

송신 패킷만으로 적용 여부를 알 수 없다. 패키징과 플랫폼에 따라 달라지는 문제는 대상 빌드에서도 시험한다.

## 확인 방법

정상 전달, 늦은 접속, 재접속, Pawn 교체, 손실을 비교한다. 각 경우 수신 대상, 최종값, 생기면 안 되는 효과, 제한 시간을 기록한다. 기대값을 틀리게 하면 테스트가 실패해야 한다. 시험 후 설정을 복원한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Automation Test Framework - test design](https://dev.epicgames.com/documentation/en-us/unreal-engine/automation-test-framework-in-unreal-engine)
- [Epic Network Emulation - packet settings](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-network-emulation-in-unreal-engine)
- [Epic Networking Insights - Packet Content](https://dev.epicgames.com/documentation/en-us/unreal-engine/networking-insights-in-unreal-engine)
- [Epic Iris Replication System - backend selection](https://dev.epicgames.com/documentation/en-us/unreal-engine/iris-replication-system-in-unreal-engine)

관련 자료는 [K-CODE-UE-PIE-VERIFICATION](K-CODE-UE-PIE-VERIFICATION.kr.md), [K-CODE-CHANGE-TESTS](K-CODE-CHANGE-TESTS.kr.md).
