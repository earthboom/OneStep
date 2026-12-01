# 전투 피드백과 서버의 타격 결과 검증

K-CODE-UE-GAS-HIT-OUTCOME | 방법 | 2026-12-01 확인

공격 한 번의 활성화, 대상 데이터, Effect 적용, 대상 Attribute를 추적한다. 공격자와 관찰자에게 보이는 연출 횟수는 따로 센다.

## 방법

Gameplay Ability가 행동을 조율하고 GameplayEffect는 Attribute Set의 값을 바꿀 수 있다. GameplayCue는 화면과 소리로 반응을 표현한다. Ability를 실행하는 쪽, 서버가 받아들인 결과, 입력한 플레이어에게 바로 보이는 연출을 확인한다. Shield 흡수나 면역이 있다면 대상의 최종 Attribute 또는 Effect까지 읽는다.

## 적용 범위와 예외

실행 정책은 Ability마다 다르다. 체력 손실 없이 상태만 바뀔 수 있다. 로컬 호스트는 같은 프로세스에서 Authority와 연출 경로를 함께 실행할 수 있다.

## 확인 항목

승인된 접촉에서 Effect 횟수, 대상 수치, 양쪽의 연출을 따로 관찰한다. 거절, 막기, 접촉 전 취소를 반복하고 지연을 준 뒤 상태가 일치하는지 확인한다. 지원하는 경우 standalone 호스트도 별도로 본다.

## 근거

Epic 문서에서 Ability, Attribute, Effect와 Cue의 역할을 확인했다. 관찰 항목은 대상 게임의 계약을 검증하기 위한 것이다. 이 지식에 대해 네트워크 플레이를 실행하지 않았다. [Gameplay Ability System](https://dev.epicgames.com/documentation/en-us/unreal-engine/understanding-the-unreal-engine-gameplay-ability-system)