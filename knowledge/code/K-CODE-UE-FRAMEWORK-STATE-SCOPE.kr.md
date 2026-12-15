# 게임 상태를 담당할 클래스 고르기

K-CODE-UE-FRAMEWORK-STATE-SCOPE | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

값을 변경할 곳을 하나 정한다. 필요한 기간과 볼 수 있는 대상을 따로 적고 어떤 전환에서 값을 비울지 정한다.

GameMode는 서버에서 규칙을 실행한다. GameState에는 공유할 매치 정보를, PlayerState에는 Pawn이 바뀌어도 유지할 플레이어별 매치 정보를 둔다. PlayerController는 조작 요청을 받고 Pawn은 현재 조종하는 몸을 나타낸다. UGameInstanceSubsystem은 같은 게임 인스턴스와, ULocalPlayerSubsystem은 각 로컬 플레이어와 함께 유지된다. 수명만으로 네트워크 공개 범위가 정해지지는 않는다.

## 적용 조건과 예외

리스폰 후에도 점수를 유지하지만 같은 World에서 다음 라운드를 시작하면 초기화할 수 있다. Seamless Travel에서는 일부 Actor가 남으므로 초기화 조건을 생성자와 따로 정한다.

## 확인 방법

두 플레이어의 점수를 다르게 설정한다. 한 명의 Pawn 교체, 맵 이동, 재접속, 다음 라운드마다 서버 값과 각 화면을 비교한다. 로컬 플레이어 둘로도 반복한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Gameplay Framework - core classes](https://dev.epicgames.com/documentation/en-us/unreal-engine/gameplay-framework-in-unreal-engine)
- [Epic Game Mode and Game State - server and clients](https://dev.epicgames.com/documentation/en-us/unreal-engine/game-mode-and-game-state-in-unreal-engine)
- [Epic Programming Subsystems - lifetimes](https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-subsystems-in-unreal-engine)
- [Epic Travelling in Multiplayer - seamless travel](https://dev.epicgames.com/documentation/en-us/unreal-engine/travelling-in-multiplayer-in-unreal-engine)

관련 자료는 [K-CODE-CPP-GAMEPLAY-FRAMEWORK](K-CODE-CPP-GAMEPLAY-FRAMEWORK.kr.md).
