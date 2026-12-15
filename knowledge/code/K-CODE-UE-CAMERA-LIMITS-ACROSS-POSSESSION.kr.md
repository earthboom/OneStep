---
id: K-CODE-UE-CAMERA-LIMITS-ACROSS-POSSESSION
title: 언리얼에서 빙의한 폰이 바뀔 때 컨트롤러 소유 카메라 시야 제한을 소유 클라이언트에서 되돌리기
summary: APlayerCameraManager 시야 제한(ViewYawMin/Max, ViewPitchMin/Max)은 플레이어 컨트롤러 소유라 폰이 바뀌어도 남고, APawn::UnPossessed 는 권한 쪽에서만 돈다. 데디 서버 클라이언트에서는 클라이언트가 새 폰을 알게 되는 곳, 즉 AController::OnRep_Pawn 과 APlayerController::ClientRestart_Implementation 두 곳에서 되돌린다.
kind: reference
scope: 폰이나 폰의 이동이 로컬 플레이어 카메라 매니저의 시야 제한을 좁히고, 컨트롤러가 나중에 다른 폰에 빙의할 수 있는 Unreal Engine 5 네트워크 게임(다른 폰으로 이어지는 사망, 탈것, 빙의 능력)
keywords: [APlayerCameraManager, ViewYawMin, ViewYawMax, ViewPitchMin, ViewPitchMax, LimitViewYaw, LimitViewPitch, APawn::UnPossessed, AController::OnRep_Pawn, APlayerController::ClientRestart, ClientRestart_Implementation, ClientRetryClientRestart, OnPossessedPawnChanged, SetPawn, IsLocalPlayerController, dedicated server, possession, pawn change, camera clamp, aim clamp, view limit leak]
status: active
checked_at: "2026-12-11"
context:
  engine: Unreal Engine 5.8 source
---

## 지침

- `APlayerCameraManager` 의 시야 제한(`ViewYawMin`, `ViewYawMax`, `ViewPitchMin`, `ViewPitchMax`, `ViewRollMin`, `ViewRollMax`)은 폰이 아니라 컨트롤러 카메라 매니저의 상태다. 어떤 상태(벽 달리기, 좌석, 숨는 곳)를 위해 이 값을 좁힌 폰은, 누군가 기본값을 다시 쓰지 않으면 컨트롤러가 다른 폰에 빙의한 뒤에도 좁힌 값을 남긴다.
- 폰의 `UnPossessed` 에 둔 리셋은 원격 클라이언트에 닿지 않는다. `APawn::UnPossessed` 는 권한 쪽에서 돌고, 데디 서버의 컨트롤러는 로컬 플레이어 컨트롤러가 아니므로 로컬 컨트롤러 조건이 걸린 리셋은 일찍 반환한다.
- 소유 클라이언트에서는 옛 폰도 컨트롤러를 잃는다. `AController::OnRep_Pawn` 이 옛 폰의 컨트롤러를 null 로 만든다. 그래서 나중에 도는 폰 쪽 정리(상태 종료, 태그 제거 콜백) 가운데 "내 컨트롤러가 로컬 플레이어 컨트롤러" 조건이 걸린 것도 건너뛴다.
- 리셋은 소유 클라이언트가 새 폰을 알게 되는 컨트롤러 쪽에 둔다. 진입점은 둘이고 어느 쪽이 먼저 올 수도 있다.
  - `AController::OnRep_Pawn`: 복제되는 `Pawn` 속성(`REPNOTIFY_Always`)이며, `OnPossessedPawnChanged` 도 브로드캐스트한다.
  - `APlayerController::ClientRestart_Implementation`: `SetPawn` 을 직접 부르고 `OnPossessedPawnChanged` 는 브로드캐스트하지 않는다. `ClientRetryClientRestart_Implementation` 은 `ClientRestart` 로 끝나므로, `ClientRestart_Implementation` 을 재정의하면 재시도도 함께 덮인다.
- 기본 제한을 쓰는 함수는 하나만 두고, 폰 쪽 리셋과 컨트롤러의 두 진입점에서 모두 그 함수를 부른다. 필드에 직접 쓴다. `LimitViewYaw`, `LimitViewPitch`, `LimitViewRoll` 은 넘겨받은 회전값을 고정할 뿐이다. 그래서 컨트롤 회전의 지역 복사본에 부르고 버리면 아무것도 바뀌지 않는다.

## 적용 범위와 예외

- 리슨 서버와 스탠드얼론 호스트는 컨트롤러가 로컬이라 이미 `UnPossessed` 에서 되돌린다. 클라이언트 쪽 리셋이 있어도 해가 없다.
- 시야를 제한하는 기능은 새로 빙의한 폰의 로컬 컨트롤러를 통해 제한을 다시 걸어야 한다. 폰이 바뀌어도 제한이 이어지기를 기대하는 기능은 깨진다. 리셋을 더하기 전에 제한을 거는 곳을 모두 확인한다.
- 따져 볼 행동 변화: 제한 상태를 아직 가진 폰에 컨트롤러가 다시 빙의하면(예: 임시 폰에서 살아 있는 자기 폰으로 돌아올 때), 그 폰은 상태가 제한을 다시 걸 때까지 제한 없이 시작한다. 틱마다 거는 곳은 다음 틱에 회복한다. 이벤트로 거는 곳(태그 추가 콜백)은 다음 상태 변화 때만 회복한다.
- Blueprint 카메라 매니저 하위 클래스가 기본 제한을 바꾸면, 엔진 기본 상수를 쓰는 리셋은 그 클래스의 기본값과 다를 수 있다. 프로젝트가 그 값에 기대면 클래스 기본 객체를 읽는다.

## 점검

- 데디 서버와 소유 클라이언트로 network PIE 테스트를 쓴다. 실제로 제한을 거는 상태로 제한을 좁히고, 서버에서 다른 폰에 빙의시킨다. 클라이언트 컨트롤러가 새 폰을 로컬 제어한 뒤부터 관찰 구간 동안 클라이언트 카메라 매니저의 제한을 본다.
- 테스트가 구별력을 갖게 한다. 빙의 전에 클라이언트 제한이 실제로 좁혀졌는지를 전제로 단언한다. 컨트롤러 쪽 리셋이 없는 코드에서 테스트가 실패하는지 확인한다.
- 지연 없는 변형과 높은 지연 변형을 둘 다 돌린다. `ClientRestart` 와 `Pawn` 복제는 어느 순서로든 도착할 수 있다.

## 근거

2026-12-11 UE 5.8 소스 `Engine/Source/Runtime/Engine/Private` 에서 읽었다.

- `Controller.cpp`: `OnRep_Pawn` 이 옛 폰의 컨트롤러를 null 로 만든다(약 555~558줄). `OnPossessedPawnChanged` 브로드캐스트는 이곳과 `Possess`, `UnPossess` 에만 있다(약 350, 404, 572줄). `SetPawn`(약 530줄)은 아무것도 브로드캐스트하지 않는다.
- `PlayerController.cpp`: `ClientRetryClientRestart_Implementation` 이 `SetPawn` 을 부른 뒤 `ClientRestart` 를 부른다(약 797~813줄).

실행 결과(한 스튜디오 프로젝트, 2026-12-11): 벽 달리기 상태가 yaw 를 플러스마이너스 90도, pitch 를 플러스마이너스 45도로 좁혔고, 리셋은 폰의 `UnPossessed` 에만 있었다. 데디 서버와 클라이언트 둘로 돌린 network PIE 테스트에서, 클라이언트가 벽 달리기 중일 때 서버가 다른 폰에 빙의시켰다. 수정 전에는 기본 변형과 150 ms 지연 변형 모두에서 클라이언트 제한이 좁힌 값에 머물렀다. `OnRep_Pawn` 과 `ClientRestart_Implementation` 에 리셋을 더한 뒤에는 두 변형 모두 통과했다. 확인하지 않은 것: 실제 사망 경로, 리슨 서버 호스트, 기본값을 바꾼 Blueprint 카메라 매니저 하위 클래스.
