# 풀링한 Niagara 컴포넌트가 월드가 끝날 때까지 붙어 있지 않게 반환하는 방법

- **ID:** K-CODE-UE-NIAGARA-POOL-RELEASE
- **요약:** `ENCPoolMethod::ManualRelease`로 스폰한 Niagara 컴포넌트는 `ReleaseToPool`을 통해서만 풀에 돌아간다. `Deactivate`만 하면 등록되고 붙은 채로 남는다. 자주 나는 일회성 이펙트는 `ENCPoolMethod::None` 대신 `AutoRelease`를 쓸 수 있다.
- **종류:** reference
- **범위:** 월드 컴포넌트 풀링이 켜진 상태에서 `UNiagaraFunctionLibrary`나 `FFXSystemSpawnParameters`로 스폰한 Unreal Engine 5 Niagara 컴포넌트
- **상태:** active, 확인일 2026-12-08
- **맥락:** Unreal Engine 5.8 소스

## 지침

**풀 방식(뜻).** `None`은 스폰마다 새 컴포넌트를 만들고, auto destroy면 완료 때 파괴한다. `AutoRelease`는 시스템이 완료되면 컴포넌트를 월드 풀에 돌려준다. `ManualRelease`는 호출자가 `ReleaseToPool()`을 부를 때까지 컴포넌트를 호출자에게 맡긴다. `ManualRelease_OnComplete`는 아직 활성인 컴포넌트에 `ReleaseToPool()`이 설정하는 상태로, 비활성화한 뒤 시스템이 완료되면 풀에 돌아간다.

**누수.** 풀링한 컴포넌트는 auto destroy가 꺼진 채로 만들어진다. `ManualRelease` 시스템이 `ReleaseToPool()` 없이 완료되면 `OnSystemComplete`는 렌더 상태만 없앤다. 컴포넌트는 월드가 내려갈 때까지 등록되고 부모에 붙은 채 남고, 풀은 그것을 돌려받지 못하므로 다음 스폰은 새 컴포넌트를 또 만든다. `ManualRelease` 컴포넌트의 반환 경로: `Deactivate()`(페이드아웃용) 뒤 `ReleaseToPool()`, 또는 `ReleaseToPool()`만 부른다. 후자는 활성 컴포넌트를 비활성화하고 완료 때까지 반환을 미룬다. 여러 큐나 이펙트 클래스가 `ManualRelease` 배열을 가진 프로젝트라면 반환 헬퍼 하나를 둔다. `Deactivate()`만 부르는 복사된 정리 코드가 흔한 어긋남이다.

**자주 나는 일회성 이펙트.** 위치에 `None`(`SpawnSystemAtLocation`의 기본 인자)으로 스폰하는 타격, 피격, 폭발 이펙트는 타격마다 컴포넌트를 만들고 등록한다. `AutoRelease`는 컴포넌트를 재사용한다. 풀은 회수 때 트랜스폼 상태를 초기화하지만, 재사용된 컴포넌트가 이전 값을 가지고 있을 수 있으므로 호출자는 스폰마다 모든 user parameter를 설정한다. 시스템마다 `MaxPoolSize`개까지 유휴 컴포넌트가 상주하므로 메모리와 스폰 비용을 맞바꾼다.

## 적용 범위와 예외

- 풀링은 `FX.NiagaraComponentPool.Enable`이 1일 때(엔진 기본값) 켜진다. 꺼져 있으면 모든 컴포넌트의 풀 방식이 `None`이고 `ReleaseToPool()`은 경고만 남긴다.
- 풀링한 컴포넌트의 owner는 스폰한 액터가 아니라 월드 세팅이다. 붙는 이펙트의 수명이 부모를 따라야 한다면 `None`에서 풀 방식으로 바꾸기 전에 검토한다.
- 여기서 스폰 비용 절감은 측정하지 않았다. 이득을 주장하기 전에 스폰 빈도와 게임 스레드 시간을 잰다.

## 확인

- `ManualRelease` 스폰 지점마다 반환 경로를 찾고 `ReleaseToPool()`을 부르는지 확인한다.
- 회귀 테스트는 스폰하고 정리를 두 번 돌린 뒤 이전 컴포넌트가 풀에 돌아갔거나 더 이상 붙어 있지 않은지 단언할 수 있다.
- `AutoRelease`로 바꾼 자주 나는 이펙트는 읽는 user parameter를 모두 나열하고 스폰마다 설정되는지 확인한다.

## 근거

2026-12-08 UE 5.8 소스 확인(`Engine/Plugins/FX/Niagara/Source/Niagara/Private`): `NiagaraComponent.cpp` 816-856행(`ReleaseToPool`: 비활성 컴포넌트는 바로 회수, 활성 컴포넌트는 `ManualRelease_OnComplete`로 바꾸고 비활성화)과 1866-1893행(`OnSystemComplete`: `AutoRelease`와 `ManualRelease_OnComplete`만 회수, 나머지는 auto destroy 또는 렌더 상태 제거만), `NiagaraComponentPool.cpp` 110-116행(풀 컴포넌트는 auto destroy를 끄고 outer를 월드 세팅으로 만듦)과 136행 부근(회수 때 상대 스케일 초기화). 읽은 회수 경로에서 user parameter override 초기화는 찾지 못했다. 같은 날 UE 5.8 게임의 읽기 전용 조사 작업에서 확인: 한 큐 클래스는 `ManualRelease`로 스폰하고 `Deactivate()`만으로 정리했지만, 기본 클래스와 형제 큐 둘은 `ReleaseToPool()`도 불렀다. 자주 나는 타격 이펙트 넷이 `None`으로 스폰했다. 실행이나 측정은 하지 않았다.
