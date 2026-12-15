# 공개 헤더를 기준으로 UE 모듈 의존성 나누기

K-CODE-UE-MODULE-DEPENDENCY-VISIBILITY | Unreal Engine 게임 개발. Epic UE 5.9 문서 기준이며 대상 브랜치와 빌드에서 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

다른 모듈이 컴파일할 때 필요한 타입을 확인한다. 공개 선언, 내부 구현, 실행 중 에셋 로딩을 구분한다.

Build.cs는 컴파일과 링크 의존성을 정한다. 공개 헤더를 사용하는 데 꼭 필요한 모듈은 PublicDependencyModuleNames에, 구현에서만 쓰면 PrivateDependencyModuleNames에 둔다. IWYU 원칙에 따라 실제 선언이 있는 헤더를 포함한다. 전방 선언으로 충분하면 완전한 타입이 필요한 부분을 소스 파일로 옮긴다. Core와 기능이 서로 의존하면 Core가 독립적으로 정의할 수 있는 작은 계약을 찾는다.

## 적용 조건과 예외

인라인 코드, 템플릿, 리플렉션 타입은 정의가 필요할 수 있다. 모듈 의존성만으로 Cook이나 기능 활성화까지 보장되지 않는다.

## 확인 방법

최소 사용처에서 공개 헤더부터 포함해 컴파일한다. 개별 빌드와 Unity 빌드, Editor와 Runtime, 선택 기능을 뺀 빌드를 비교한다. 오류와 영향받은 번역 단위를 기록한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Epic Unreal Engine Modules - public and private dependencies](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-modules)
- [C++ draft basic.def.odr - translation units](https://eel.is/c++draft/basic.def.odr)

관련 자료는 [K-CODE-DEPENDENCY-DIRECTION](K-CODE-DEPENDENCY-DIRECTION.kr.md), [K-CODE-CPP-INCLUDE-TO-FORWARD-DECL-REVIEW](K-CODE-CPP-INCLUDE-TO-FORWARD-DECL-REVIEW.kr.md).
