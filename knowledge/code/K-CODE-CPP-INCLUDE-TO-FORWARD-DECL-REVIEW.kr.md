---
id: K-CODE-CPP-INCLUDE-TO-FORWARD-DECL-REVIEW
title: include 를 전방 선언으로 바꾸는 대량 변경을 리뷰할 때 컴파일 통과가 보장하지 않는 것
summary: include 를 지우고 전방 선언을 더하기만 하는 변경은 컴파일로 대부분 증명된다. 완전한 타입이 필요한 사용은 빌드가 실패하기 때문이다. 컴파일이 남기는 부분을 순서대로 본다. include 가 아닌 줄, 선언 불일치, 불완전 타입으로도 컴파일되지만 뜻이 달라지는 구문, 컴파일 근거가 덮는 번역 단위와 트리, 함께 딸려 온 순서 변경이다.
kind: method
scope: 여러 파일에서 헤더 include 를 지우거나 전방 선언으로 바꾸는 변경에 대한 C++, Unreal Engine 5 코드 리뷰
keywords: [include cleanup, header hygiene, forward declaration, incomplete type, opaque enum declaration, include what you use, IWYU, unity build, standalone compile, C-style cast, reinterpret_cast, UE_STATIC_ASSERT_COMPLETE_TYPE, TPointerIsConvertibleFromTo, TIsUEnumClass, Cast, class-key mismatch, C4099, include closure, stale branch, merge result, git merge-tree, include order, 헤더 정리, 전방 선언, 불완전 타입, 컴파일 시간 단축]
status: active
checked_at: "2026-12-02"
context:
  engine: Unreal Engine 5.8
  compiler: MSVC
---

## 지침

`#include` 줄을 지우고 전방 선언을 더하는 대량 변경은 보통 "여전히 컴파일된다"로 방어한다. 이 근거는 위험의 대부분을 덮는다. 더 이상 완전하지 않은 타입의 멤버 접근, `sizeof`, 기반 클래스 변환, 값으로 쓰는 사용은 빌드를 멈춘다. 리뷰는 컴파일이 보여 주지 않는 부분에 쓰고, 아래 순서로 본다.

1. **"기계적인 대체만 했다"는 주장을 diff 로 확인한다.** 바뀐 줄을 모두 include, 전방 선언, 빈 줄, 그 밖으로 나눈다. "그 밖"의 줄이 일반 코드 리뷰가 필요한 부분이다. 무거운 include 를 지우려고 타입을 다른 헤더로 옮긴 경우가 예다.
2. **더한 전방 선언을 정의와 비교한다.** 클래스 키(`class` 또는 `struct`)가 맞아야 한다. MSVC 는 C4099 로 경고하고, 장식된 이름에 클래스 키를 넣기 때문에 불일치가 unresolved external 로 드러날 수도 있다. 불투명 enum 선언(`enum class E : T;`)은 기반 타입이 정의와 같아야 한다.
3. **완전한 타입과 불완전한 타입 양쪽에서 컴파일되지만 뜻이 다른 구문을 찾는다.**
   - 한쪽이 불완전한 클래스 타입 포인터 사이의 C 스타일 캐스트. 표준은 이것이 `static_cast` 로 동작할지 `reinterpret_cast` 로 동작할지 정하지 않으므로, 포인터 보정이 진단 없이 사라질 수 있다.
   - 변환 가능 여부나 기반 클래스 여부를 묻는 트레이트로 고르는 오버로드와 `if constexpr`. 표준 라이브러리 트레이트는 답이 달라질 불완전 타입을 넣으면 미정의 동작이다. 쓰는 라이브러리가 불완전 타입을 거부하는지 확인한다. Unreal Engine 5.8 에서 `TPointerIsConvertibleFromTo` 와 `TIsUEnumClass` 는 `UE_STATIC_ASSERT_COMPLETE_TYPE`(타입이 완전한지 보는 `static_assert`)를 쓰고, `Cast` 는 두 타입에 크기가 있는지 assert 한다. 그래서 이들은 빌드를 멈추고, 뜻이 말없이 바뀌지 않는다.
   - 불투명 enum 선언은 완전한 타입이라 완전성 assert 를 통과한다. 불투명 선언만 보이고 리플렉션 enum 의 생성 헤더가 보이지 않는 번역 단위는 값이 false 인 기본 `TIsUEnumClass` 템플릿을 쓴다. 그런 파일에서 이 트레이트로 분기하는 범용 코드를 확인한다.
4. **컴파일 근거가 어떤 번역 단위를 덮는지 묻는다.** 유니티 빌드는 소스 파일 여러 개를 합치므로, 한 파일이 뺀 include 를 같은 생성 파일의 이웃이 대신 넣어 줄 수 있다. 소스 파일을 하나씩 따로 컴파일해야 모든 파일이 스스로 충분한지 드러난다. 출시하는 모든 타깃, 플랫폼, 구성과, 빌드하지 않은 구성에서만 켜지는 조건부 블록을 확인한다.
5. **컴파일 근거를 어느 트리에서 만들었는지 묻는다.** 이 크기의 변경은 대상 브랜치에 금방 뒤처진다. 분기 뒤에 대상 브랜치에서 추가되거나 고쳐진 파일은 가벼워진 헤더로 컴파일된 적이 없고, 텍스트 머지가 깨끗해도 그 파일이 빌드된다는 증명이 아니다. 작업 트리를 건드리지 않고 머지를 흉내 내고(`git merge-tree --write-tree <target> <head>`), 머지 직전에 머지 결과에서 파일별 컴파일을 다시 돌리도록 요청한다.
6. **주장한 효과를 값싼 모델로 재현한다.** 소스 파일마다 include 로 닿는 프로젝트 헤더 수를 전후로 센다. 합계가 주장한 규모와 맞아야 하고, 수가 늘어난 파일은 따로 본다.
7. **살아남은 include 의 순서가 바뀌었는지 확인한다.** 대량 도구는 include 블록에 줄을 넣으면서 블록을 다시 정렬하곤 한다. 양쪽에 모두 있는 include 의 상대 순서를 프로젝트 규칙과 비교한다. 순서 변경은 빌드 변경에 딸려 온 서식 변경이다.

유니티 빌드는 반대 문제도 만든다. 파일을 합칠 때만 나타나는 충돌이다. [익명 네임스페이스의 같은 이름 헬퍼](K-CODE-UE-UNITY-BUILD-ANON-NAMESPACE.md)를 본다.

## 적용 범위와 예외

- 정규식 검색과 include 폐포 모델은 추정 도구다. 매크로, 조건부 블록, 헤더에서 인스턴스화되는 템플릿을 무시하고, 흔한 식별자에서 잘못된 결과를 낸다. 읽을 곳을 가리킬 뿐 컴파일을 대신하지 않는다.
- 엔진 트레이트가 불완전 타입을 거부한다는 내용은 Unreal Engine 5.8 선언에서 읽은 것이다. 다른 엔진 버전이나 라이브러리에서는 기대기 전에 다시 확인한다.
- 인라인 본문 이동, 헤더 분할, 미리 컴파일된 헤더 변경이 함께 있는 변경은 이 목록만으로 부족하다.

## 점검

- 바뀐 줄을 모두 분류했고, include, 전방 선언, 빈 줄이 아닌 줄은 코드로 리뷰했다.
- 더한 전방 선언에 클래스 키나 기반 타입 불일치가 없다.
- 완전성을 잃은 타입으로의 C 스타일 캐스트 검색 결과를 0 건이어도 건수와 함께 적고, 추정이라고 표시했다.
- 보고에 컴파일 근거가 덮는 타깃, 구성, 커밋과 덮지 못한 부분을 적었다.
- 현재 대상 브랜치에 대한 머지 흉내 결과와 충돌 파일을 적었다.

## 근거

- C++ 초안 [expr.cast], https://eel.is/c++draft/expr.cast: 캐스트 표기의 피연산자나 대상이 불완전한 클래스 타입 포인터이면 `static_cast` 해석과 `reinterpret_cast` 해석 중 어느 쪽을 쓰는지 정해져 있지 않다.
- C++ 초안 [dcl.enum], https://eel.is/c++draft/dcl.enum: 기반 타입이 고정된 열거형은 enum-base 바로 뒤부터 완전한 타입이다.
- C++ 초안 [meta.rqmts], https://eel.is/c++draft/meta.rqmts: 타입 트레이트가 불완전하게 정의된 타입에 기대고, 그 타입이 완전했다면 결과가 달라질 수 있으면 미정의 동작이다.
- Microsoft C++ 컴파일러 경고 C4099, https://learn.microsoft.com/en-us/cpp/error-messages/compiler-warnings/compiler-warning-level-2-c4099: 한 클래스 키로 처음 본 타입 이름을 다른 클래스 키로 다시 봄.
- Unreal Engine 5.8 `Engine/Source/Runtime/Core/Public/Templates/PointerIsConvertibleFromTo.h`: 구현 템플릿이 두 타입 모두에 `UE_STATIC_ASSERT_COMPLETE_TYPE` 을 쓴다. `Engine/Source/Runtime/Core/Public/Misc/StaticAssertCompleteType.h` 62 행이 그 매크로를 `static_assert` 로 정의한다. `Engine/Source/Runtime/CoreUObject/Public/Templates/IsUEnumClass.h` 10-15 행: 기본 템플릿이 완전성을 assert 하고 값은 false 다. `Engine/Source/Runtime/CoreUObject/Public/Templates/Casts.h` 91, 201, 220, 248, 318 행: "Attempting to cast between incomplete types" 메시지의 `static_assert`.
- 작업 점검 2026-12-02 (파일 약 1,400개를 건드린 게임 프로젝트 변경의 읽기 전용 리뷰): 줄 분류 결과 include 가 아닌 줄은 모두 옮긴 구조체 하나에 속했다. 더한 전방 선언 899개에 불일치가 없었다. include 폐포 모델이 주장된 약 53 퍼센트 감소를 1 포인트 안에서 재현했고 수가 늘어난 파일 하나를 찾았다. 267 커밋 앞서간 대상 브랜치에 대한 머지 흉내에서 8개 파일이 충돌했고 그중 하나는 대상 브랜치에서 지워진 파일이었다. 헤더 87개에서 살아남은 include 의 순서가 바뀌었다. 완전성을 잃은 타입으로의 캐스트와 트레이트 기반 로깅 검색은 0 건이었다. 이 항목을 위해 컴파일은 돌리지 않았다.
