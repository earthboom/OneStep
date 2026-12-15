---
id: K-CODE-UE-ENSURE-ONCE-TEST-OBSERVATION
title: Unreal 자동화 테스트의 실패 신호로 ensure 발동을 쓰지 않는다
summary: Unreal ensure 는 호출 위치마다 프로세스에서 처음 실패한 한 번만 보고한다. 그래서 같은 실행에서 뒤에 같은 ensure 에 닿는 테스트는 보고를 보지 못한다. 막는 경로가 항상 남기는 흔적(범위 로그 캡처로 센 로그 줄)이나 결과 상태를 단언한다.
kind: method
scope: 한 에디터 프로세스에서 여러 개를 돌리는 Unreal Engine 5.8 C++ 자동화 테스트와 PIE 테스트. ensureAlways 와 DO_ENSURE 가 없는 빌드는 다르게 동작한다
keywords: ["ensure","ensureMsgf","ensureAlways","DO_ENSURE","AssertionMacros.h","automation test","test discrimination","log capture","once per call site","RED run","regression test","ensure 한 번"]
status: active
checked_at: '2026-12-10'
context:
  engine: "UE 5.8 소스 빌드, Win64 Editor, 네트워크 PIE 자동화"
  verification: "엔진 헤더 읽기와 한 프로세스에서 테스트 두 개를 돌린 RED 실행 한 번. 다른 엔진 버전은 확인하지 않음"
---

## Guidance

`ensure` 와 `ensureMsgf` 는 조건을 매번 평가한다. 실패하면 그 호출 위치가 프로세스에서 처음 실패했을 때만 콜스택을 찍고 보고를 보낸다. 같은 위치의 다음 실패는 조용하다. `ensureAlways` 는 실패할 때마다 보고한다. ensure 가 실패해도 실행은 멈추지 않는다.

자동화 실행은 보통 에디터 프로세스 하나에서 테스트 여러 개를 돌린다. 테스트 두 개가 같은 실패 ensure 에 닿으면 첫 테스트만 ensure 보고를 본다. 그래서 "ensure 가 터졌다"에 기대어 실패하는 테스트는 테스트 순서와 선택에 따라 통과하거나 실패한다. RED 실행에서 첫 테스트 말고는 모두 녹색처럼 보일 수 있다.

테스트가 막는 경로가 항상 남기는 것을 보게 한다.

1. 결과 상태를 먼저 본다. 잘못된 경로가 확정하는 부작용(탈출, 아이템 손실, 카운터)이다.
2. 또는 막는 코드 경로가 돌 때마다 쓰는 로그 줄을 센다. 테스트가 동작 전에 범위 로그 캡처를 열고 동작 뒤에 읽는다.
3. 정말 불가능한 상태라면 제품 코드의 ensure 는 둔다. 테스트가 보게 하려고만 `ensureAlways` 로 바꾸지 않는다.

## Applicability and exceptions

- `DO_ENSURE` 가 0 인 빌드(보통 Shipping 과 Test)는 식만 평가하므로 보고 자체가 없다.
- 새 프로세스에서 혼자 도는 테스트는 첫 ensure 를 본다. 그래서 테스트 하나만 돌린 RED 결과와 묶음 RED 결과가 다를 수 있다.
- 관계없는 작업(다른 테스트, 에디터 시작)이 프로세스에서 먼저 그 ensure 를 쳤다면 첫 테스트도 보고를 보지 못한다.

## Checks

- 고치기 전 코드에서 실패해야 하는 테스트마다, 같은 위치에 닿는 테스트를 둘 이상 넣어 RED 묶음을 돌린다. 각 테스트가 ensure 보고가 아니라 자기 단언으로 실패하는지 본다.
- 테스트에서 "ensure" 나 ensure 만 만드는 오류 수를 단언하는 곳을 찾는다. 상태나 로그 흔적 단언으로 바꾼다.

## Evidence

- ensure 가 호출 위치마다 세션에서 한 번만 보고하고 `ensureAlways` 가 매번 보고한다는 엔진 주석: `Engine/Source/Runtime/Core/Public/Misc/AssertionMacros.h`, UE 5.8, 364-366줄. 위치별 `std::atomic<uint8>& bExecuted` 플래그는 397-399줄의 `CheckEnsureFailed` 와 `EnsureFailed` 에 있다.
- 2026-12-10 프로젝트 RED 실행에서 확인했다. 한 프로세스의 네트워크 PIE 테스트 두 개가 같은 실패 ensure 에 닿았다. 첫 테스트는 ensure 를 기록했고, 둘째 테스트는 아무것도 기록하지 않고 막는 경로의 로그 줄 수 단언으로만 실패했다.
