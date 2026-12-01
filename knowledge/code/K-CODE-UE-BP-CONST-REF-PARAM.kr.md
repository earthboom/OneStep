---
id: K-CODE-UE-BP-CONST-REF-PARAM
title: Blueprint 에서 부르는 함수의 구조체 파라미터를 값 전달에서 const 참조로 바꿀 때 Blueprint 호출 노드를 깨지 않는 방법
summary: BlueprintCallable 이나 BlueprintPure 함수의 const 참조 입력은 함수가 meta AutoCreateRefTerm 에 그 이름을 넣지 않는 한 모든 Blueprint 그래프에서 연결돼 있어야 한다. 값 전달 구조체 파라미터를 좁힐 때 이 메타데이터를 붙이고, 함수를 부르는 Blueprint 를 다시 컴파일한다.
kind: reference
scope: Blueprint 그래프에서 부르는 Unreal Engine 5 리플렉션 C++ 함수. 성능 때문에 파라미터 전달 방식을 바꾸는 경우
keywords: [AutoCreateRefTerm, UFUNCTION, BlueprintCallable, BlueprintPure, const reference, pass by value, by ref param, FGameplayEventData, FGameplayTagContainer, FGameplayTagQuery, Blueprint compile error, unconnected pin, 참조 파라미터]
status: active
checked_at: "2026-11-30"
context:
  engine: Unreal Engine 5.8
---

## 지침

큰 구조체를 리플렉션 함수에 값으로 넘기면 호출마다 복사하고, 태그 컨테이너를 가진 `FGameplayEventData` 같은 구조체는 복사할 때마다 할당한다. 파라미터를 `const FStruct&`로 바꾸면 복사가 없어지지만, Blueprint 그래프에서 구조체 타입의 `const&` 입력은 참조 핀이 된다. Blueprint 컴파일러는 연결되지 않은 참조 입력 핀을 거절한다("must have an input wired into it"). 함수가 그 파라미터를 `AutoCreateRefTerm` 함수 메타데이터에 넣었다면 예외다. 메타데이터가 있으면 노드 확장 단계가 연결되지 않은 핀에 임시 기본값을 만들고, 핀에 인라인 기본값도 넣을 수 있다.

그래서 파라미터를 좁힐 때는 다음을 한다.

1. C++ 시그니처를 `const FStruct&`로 바꾼다(태그 컨테이너와 쿼리 타입도 같다).
2. Blueprint 호출 노드에서 연결되지 않을 수 있는 바꾼 파라미터마다 `meta=(AutoCreateRefTerm="ParamA,ParamB")`를 붙인다. 확실하지 않으면 붙인다. 연결된 핀에는 영향이 없다.
3. 파라미터 이름을 그대로 둔다. Blueprint 핀은 이름으로 맞춰지므로 기존 연결이 시그니처 변경 뒤에도 남는다.
4. 함수를 부르는 Blueprint 를 다시 컴파일하고 저장해 컴파일 오류가 없는지 본다.

## 적용 조건과 예외

- const 참조로 넘기는 컨테이너 파라미터(`TArray`, `TSet`, `TMap`)는 자체 "must have an input wired into them" 메시지를 내고 보통 make 노드로 값을 받는다. 따로 확인한다.
- 네이티브 C++ 호출처는 복사가 없어지는 것 말고는 영향이 없다.
- 연결되지 않은 핀은 자동 생성 term 으로 기본값을 유지하므로 그런 호출처의 동작은 바뀌지 않는다. 엔진 확장 코드를 읽고 판단했고 실행으로 확인하지는 않았다.
- 출력 파라미터(비 const 참조)는 출력 핀이 되므로 이 항목의 대상이 아니다.

## 확인

- 바꾸기 전에 모든 Blueprint 에셋에서 함수 호출 노드를 찾고, 연결되지 않은 입력 핀을 적어 둔다.
- 바꾼 뒤 함수를 부르는 Blueprint 를 모두 컴파일해 "by ref params expect a valid input" 오류가 없는지 확인한다.
- 변경 리뷰에 같은 메타데이터를 쓰는 프로젝트 선례나 아래 엔진 선언을 적는다.

## 근거

- Unreal Engine 5.8 `Engine/Source/Runtime/CoreUObject/Public/UObject/ObjectMacros.h` 1668-1671줄: `AutoCreateRefTerm` 함수 메타데이터. 참조 파라미터에 연결된 입력이 없으면 값을 만들어 쓴다. 입력에만 쓸 수 있다.
- Unreal Engine 5.8 `Engine/Source/Editor/BlueprintGraph/Private/EdGraphSchema_K2.cpp` 2957-2995줄: 자동 생성 참조 term 이 아닌, 연결되지 않은 참조 입력 핀은 "by ref params expect a valid input" 컴파일 메시지를 낸다.
- Unreal Engine 5.8 `Engine/Source/Editor/BlueprintGraph/Private/K2Node_CallFunction.cpp` 2746-2770줄: 노드 확장에서 목록에 있는 핀이 연결되지 않았으면 기본값 term 을 만든다.
- 작업 확인 2026-11-30(읽기 전용 계획): 한 게임 프로젝트에서 값 전달 `FGameplayEventData` 판별 함수를 Blueprint 노드 30개가 불렀다. 판별 함수의 구조체 핀은 연결돼 있었고, 값 전달 이벤트 트리거 함수의 노드 2개는 payload 핀이 비어 있어 메타데이터 없이 좁히면 컴파일이 실패할 상태였다. 변경 자체는 하지 않았고 컴파일하지 않았다.
