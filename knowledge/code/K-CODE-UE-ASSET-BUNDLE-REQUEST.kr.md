# 필요한 Asset Bundle만 요청하고 이전 결과 걸러내기

K-CODE-UE-ASSET-BUNDLE-REQUEST | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

정의 ID, 실행 상태, 연출 요청을 분리한다. 요청 ID와 실제 로딩 결과를 함께 확인하고 표시한다.

Primary Asset ID는 타입과 이름을 묶는다. UAssetManager는 FPrimaryAssetId로 기본 에셋을 찾는다. Asset Bundle은 관련 에셋을 이름별로 묶는다. 공통 정의는 변경하지 않고 인스턴스별 변화는 따로 둔다. TSoftObjectPtr가 가리키는 에셋은 로딩 전일 수 있다. FStreamableManager의 RequestAsyncLoad 같은 요청에는 선택 항목과 요청 번호를 기록하고 완료 뒤 에셋을 유지할 곳을 정한다.

## 적용 조건과 예외

ID가 유효해도 패키지에 에셋이 들어 있다는 보장은 없다. 강한 참조로 불필요한 연출 에셋이 따라올 수 있다. 두 화면이 같은 에셋을 서로 다른 기간 사용할 수도 있다.

## 확인 방법

처음과 재로딩을 비교한다. A, B 순으로 선택하고 A를 늦게 완료한다. 두 화면 중 하나를 닫거나 에셋이 누락된 경우를 확인하고 빌드별 실제 로딩 패키지를 검사한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Asset Management - primary assets and bundles](https://dev.epicgames.com/documentation/en-us/unreal-engine/asset-management-in-unreal-engine)
- [Epic Asynchronous Asset Loading - StreamableManager](https://dev.epicgames.com/documentation/en-us/unreal-engine/asynchronous-asset-loading-in-unreal-engine)
- [Epic Object Pointers - GC and reference table](https://dev.epicgames.com/documentation/en-us/unreal-engine/object-pointers-in-unreal-engine)

관련 자료는 [K-CODE-UE-ASSET-IMPORT-RESIDENCY](K-CODE-UE-ASSET-IMPORT-RESIDENCY.kr.md), [K-CODE-UE-ASYNC-WORLD-READINESS](K-CODE-UE-ASYNC-WORLD-READINESS.kr.md).
