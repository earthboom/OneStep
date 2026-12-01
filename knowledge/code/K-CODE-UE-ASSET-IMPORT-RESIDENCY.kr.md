# 게임 데이터 한 행의 임포트와 런타임 상주 추적

K-CODE-UE-ASSET-IMPORT-RESIDENCY | 방법 | 2026-12-01 확인

한 행의 ID로 대상별 내보내기, 생성 에셋, Cook 등록과 첫 사용을 차례로 확인한다. 필요할 때 로드하는 에셋은 유지 기간도 따로 본다.

## 방법

기본값과 구별되는 행을 고른다. 각 실행 파일이 읽는 내보내기 결과를 확인하고 생성된 필드 값을 대조한 다음 대상 빌드에서 FPrimaryAssetId로 찾는다. UAssetManager는 이 ID로 Primary Asset을 다룬다. UPrimaryDataAsset은 Primary Asset ID와 이름이 있는 Asset Bundles를 지원한다. 번들은 함께 다룰 참조 에셋을 묶는다.

## 적용 범위와 예외

내보내기 이름, 임포터, Cook 규칙과 참조 유지 기간은 프로젝트마다 다르다. 디스크나 에디터에서 찾은 에셋도 패키지의 첫 사용 시점에는 사용할 수 없을 수 있다.

## 확인 항목

부분 임포트 전후에 대상 행과 관계없는 행 하나를 비교하고, 존재하지 않는 ID도 확인한다. 새 패키지 프로세스에서 번들을 요청해 첫 사용, 유지, 해제를 관찰한다. 장기 세션에서는 다른 에셋을 계속 요청하며 대기 시간과 메모리를 잰다.

## 근거

Epic의 문서에서 ID, 번들, Asset Manager의 로드 방식을 확인했다. 행부터 런타임까지 비교하는 절차는 검토 방법이다. 패키지 동작과 지연은 대상 프로젝트에서 측정해야 한다. [Asset Management](https://dev.epicgames.com/documentation/unreal-engine/asset-management-in-unreal-engine)