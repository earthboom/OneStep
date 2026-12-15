# 속성을 해석했다고 판단하기 전에 직렬화된 이름 인덱스 확인

기록 ID `R-CODE-UE-PARSER-NAME-INDEX` · 해결 및 예방 검증 완료 · 2026-11-13
적용 범위는 UAssetAPI 1.1.0으로 읽는 버전 정보가 있는 단일 비쿠킹 패키지다.

## 기대 동작과 실제 관찰

리더가 정상 반환했지만 읽힌 속성 사이에 잘못된 이름 참조가 있었다. 성공을 보고하기 전에 데이터 상태를 분류한다.

## 원인과 해결

`AssetBinaryReader.ReadFName`은 이름 맵 인덱스와 인스턴스 번호를 읽는다. 이름을 해석하기 전에 두 필드를 검증한다. 해당 버전의 `UAsset.GetNameReference`는 범위를 벗어난 인덱스를 십진 문자열로 반환할 수 있다. 문자열만으로 손상을 확정할 수 없다.

## 재확인과 예방

| 근거 | 소비자 판정 및 회귀 검사 |
| --- | --- |
| 잘못된 참조 | 무효로 판정한다. 대체 문자열을 해석된 이름으로 표시하지 않는다. |
| 참조가 유효하고 해석되지 않은 내보내기 항목이 있음 | 부분 해석이다. `RawExport`는 바이트를 보존하며 속성 해석을 보장하지 않는다. 정상 해석 항목이 섞여 있어도 마찬가지다. |
| 참조가 유효하고 모든 내용의 해석이 끝남 | 전체 해석이다. 적법한 숫자 이름을 유지한다. |

판독기 버전을 바꿀 때 정상 비쿠킹 UE4·UE5 대조군으로 재검증한다. 쿠킹·분할 패키지와 에디터 대조에는 별도 근거가 필요하다.

## 근거

2026-11-13 원본 소비자 보고서는 잘못된 참조, 원본 바이트 보존 및 대조군을 다룬다. 라이브러리 참조 [Epic, FName](https://dev.epicgames.com/documentation/unreal-engine/fname-in-unreal-engine) · [UAsset.GetNameReference](https://github.com/atenfyr/UAssetAPI/blob/73530811a9d91ffa8959a1a4cb74cc3b9c5c6bed/UAssetAPI/UAsset.cs) · [AssetBinaryReader.ReadFName](https://github.com/atenfyr/UAssetAPI/blob/73530811a9d91ffa8959a1a4cb74cc3b9c5c6bed/UAssetAPI/AssetBinaryReader.cs)
