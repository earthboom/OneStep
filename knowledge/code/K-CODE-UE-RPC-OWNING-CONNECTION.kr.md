# RPC 도착 경로와 게임 규칙 판정 구분하기

K-CODE-UE-RPC-OWNING-CONNECTION | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

RPC가 오지 않으면 호출한 머신과 Actor의 owner, owning connection을 확인한다. 게임 조건은 결과를 정하는 쪽에서 검사한다.

owning connection은 Actor를 담당하는 PlayerController의 연결을 따라 정해지며 RPC 실행과 Relevancy에 영향을 준다. 플레이어의 요청은 본인의 PlayerController처럼 본인 연결에 속하고 Replication되는 Actor로 보낸다. 서버는 현재 상태로 요청을 검사하고 필요한 대상에게 결과를 알린다. 소유 연결이 있으면 Client RPC는 그 연결로 간다.

## 적용 조건과 예외

Possession이 바뀌면 owner가 달라질 수 있다. Standalone 성공만으로 전송 경로를 확인할 수 없다. Reliable 설정도 잘못된 연결이나 늦은 접속자의 과거 알림까지 해결하지는 않는다.

## 확인 방법

서버와 클라이언트 둘에서 본인과 타인의 Actor로 같은 요청을 보내고 Pawn을 교체한다. RPC 실행 표를 기준으로 도착, 승인, 서버 변경 횟수, 두 화면의 결과를 구분해 본다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Actor Owner and Owning Connection - ownership](https://dev.epicgames.com/documentation/en-us/unreal-engine/actor-owner-and-owning-connection-in-unreal-engine)
- [Epic Remote Procedure Calls - execution matrix](https://dev.epicgames.com/documentation/en-us/unreal-engine/remote-procedure-calls-in-unreal-engine)
- [Epic Game Mode and Game State - server and clients](https://dev.epicgames.com/documentation/en-us/unreal-engine/game-mode-and-game-state-in-unreal-engine)

관련 자료는 [K-CODE-UE-FRAMEWORK-STATE-SCOPE](K-CODE-UE-FRAMEWORK-STATE-SCOPE.kr.md).
