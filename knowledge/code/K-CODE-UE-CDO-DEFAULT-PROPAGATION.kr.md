# 기존 인스턴스에 새 기본값이 반영되지 않는 이유 찾기

K-CODE-UE-CDO-DEFAULT-PROPAGATION | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

네이티브 기본값, 자식 클래스 기본값, 저장된 인스턴스와 실행 뒤 결과를 나눠 비교한다.

UClass에는 기본값을 나타내는 Class Default Object(CDO)가 있다. UPROPERTY는 필드를 리플렉션에 노출한다. Epic 문서에 따르면 로딩 때 이전 기본값과 같던 값은 새 기본값을 따라갈 수 있고 다른 값은 유지될 수 있다. 실제 자식 클래스, 속성 플래그, 로딩 직후 값과 이후 게임 코드가 쓴 값을 기록한다.

## 적용 조건과 예외

이전 값과 같다는 사실만으로 설정한 사람의 의도를 알 수 없다. 별도 직렬화, Construction Script, 계산해 둔 캐시도 결과에 영향을 준다. 실제 이전 버전 에셋으로 확인한다.

## 확인 방법

새 인스턴스, 저장 후 수정하지 않은 인스턴스, 값을 다르게 설정한 인스턴스를 재시작 뒤 비교한다. CDO가 맞고 계산값만 틀리면 최초 계산 시점과 입력이 마지막으로 바뀐 시점을 찾는다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Objects - class default object and reflection](https://dev.epicgames.com/documentation/en-us/unreal-engine/objects-in-unreal-engine)
- [Epic Unreal Object Handling - default property changes](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-object-handling-in-unreal-engine)

관련 자료는 [K-CODE-UE-CDO-DUMP-COMPARE](K-CODE-UE-CDO-DUMP-COMPARE.kr.md), [K-CODE-UE-DERIVED-STATE-AT-LOAD](K-CODE-UE-DERIVED-STATE-AT-LOAD.kr.md).
