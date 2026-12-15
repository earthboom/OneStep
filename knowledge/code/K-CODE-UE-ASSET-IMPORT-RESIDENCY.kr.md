---
id: K-CODE-UE-ASSET-IMPORT-RESIDENCY
title: 게임플레이 행을 임포트부터 런타임 상주까지 추적하기
summary: 안정적인 행 식별자를 대상 export, 생성 에셋, 쿠크 등록, 런타임 첫 읽기까지 따라간다. 필요할 때 로드하는 에셋은 유지 여부를 따로 확인한다.
kind: method
scope: 표 형식 정의에서 게임플레이 에셋을 생성하는 Unreal Engine 프로젝트
keywords: [FPrimaryAssetId, UPrimaryDataAsset, Asset Bundles, UAssetManager, residency, data import, preload, AddToRoot, TSubclassOf, hard reference closure, reference graph, 데이터 임포트, 상주, 생성 에셋]
status: active
checked_at: '2026-12-10'
---

# 게임플레이 행을 임포트부터 런타임 상주까지 추적하기

## 지침

기본값과 구별되는 변경이 있는 행 하나를 고른다. 실행 파일마다 어떤 export를 읽는지 확인한다. 생성된 속성을 확인한 뒤, 대상 빌드에서 그 행의 FPrimaryAssetId를 해석한다. UAssetManager는 이 식별자로 주 에셋을 다룬다. UPrimaryDataAsset은 주 ID와 이름 붙은 Asset Bundles를 지원하며, Asset Bundles는 참조하는 에셋의 묶음을 기술한다.

## 적용 범위와 예외

임포터, export 라벨, 쿠크 규칙, 유지 정책은 프로젝트의 것이다. 디스크에 있거나 에디터에서 로드된 에셋도 패키지 프로세스에서 처음 필요할 때는 없을 수 있다.

반대쪽 실패는 과다 유지다. 하드 객체 참조나 클래스 참조(`TSubclassOf`, 하드 객체 포인터)를 가진 행은 로드될 때 그 참조가 닿는 모든 것을 함께 로드한다. 한 행 타입 전체를 프리로드하고 루트에 묶으면(`AddToRoot` 또는 유지되는 핸들) 그 하드 참조 폐포 전체가 프로세스 수명 동안 상주한다. 여기에는 현재 세션이 쓰지 않는 콘텐츠의 액터 클래스, 메시, 애니메이션도 들어간다. 일괄 프리로드를 받아들이기 전에 폐포 크기를 확인하고, 프로세스별 플래그(클라이언트, 데디케이티드 서버)가 각 행 타입을 실제로 쓰는 곳과 맞는지 확인한다.

## 점검

좁은 임포트 전후로 같은 행을 비교하고, 바뀌지 않아야 할 관계없는 행도 함께 비교한다. 알 수 없는 ID를 확인한다. 콜드 패키지 프로세스에서 해당 번들을 요청하고, 첫 사용을 살피고, 유지와 해제를 검증한다. 오래 사는 프로세스라면 다른 에셋으로 반복하며 대기 시간과 메모리를 측정한다.

통째로 프리로드되는 행 타입은 그 하드 참조가 닿는 패키지 수를 센다(예: 에셋 레지스트리 의존성 그래프나 에셋 텍스트 덤프에서). 패키지 빌드에서 그 타입을 제외하기 전후로 클래스별 상주 객체 수를 비교한다.

## 근거

Epic은 주 에셋 식별자, 번들, Asset Manager를 통한 로드를 설명한다. 행에서 런타임까지의 비교는 리뷰 방법이다. 패키지 동작과 지연 시간은 사용하는 프로젝트에서 측정해야 한다. [Asset Management](https://dev.epicgames.com/documentation/unreal-engine/asset-management-in-unreal-engine)

작업 확인 2026-12-10(Unreal Engine 5.8 게임 프로젝트의 읽기 전용 조사): 클라이언트 프로세스가 여러 게임플레이 행 타입의 모든 행을 프리로드하고 루트에 묶었다. 그 행들은 하드 액터 클래스 참조를 가진다. 에셋 텍스트 덤프로 하드 참조 폐포를 세어 보니 타입마다 수천 패키지였고, 대부분 애니메이션과 스켈레탈 메시였다. 바이트 크기와 로드 시간은 측정하지 않았다.
