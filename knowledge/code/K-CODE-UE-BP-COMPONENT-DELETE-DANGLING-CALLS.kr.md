---
id: K-CODE-UE-BP-COMPONENT-DELETE-DANGLING-CALLS
title: 블루프린트 컴포넌트를 지우면 그래프에 무엇이 남고 어떻게 정리하나
summary: 블루프린트에서 더한 컴포넌트를 지우면 그 변수의 Get 노드만 없어진다. 그 노드가 값을 주던 함수 호출은 Target 핀이 빈 채로 그래프에 남고, 에디터는 컴파일 오류가 있어도 에셋을 저장한다. 컴포넌트를 지운 뒤에는 컴파일해서 "This blueprint (self) is not a X, therefore 'Target' must have a connection" 오류를 찾고, 끊긴 호출과 그 호출에만 값을 주던 순수 노드를 지우고, 실행선을 다시 잇는다.
kind: method
scope: 언리얼 엔진 5 블루프린트 구성 스크립트(SCS) 컴포넌트를 블루프린트 에디터나 SubobjectDataSubsystem으로 지우는 경우. 그 컴포넌트의 함수를 부르던 그래프
keywords: [Blueprint, SimpleConstructionScript, SCS component, delete component, SubobjectDataSubsystem, DeleteSubobject, delete_subobject, FBlueprintEditorUtils::RemoveVariableNodes, K2Node_VariableGet, K2Node_CallFunction, self pin, Target pin, PinMustHaveConnection_WrongClass_ErrorFmt, compile error, exec chain, dangling node, orphan node, 컴포넌트 삭제, 끊긴 노드]
status: active
checked_at: "2026-11-30"
context:
  engine: Unreal Engine 5.8 소스와 에디터
---

## Guidance

SCS 컴포넌트를 지우면 그 컴포넌트의 변수 이름으로 `FBlueprintEditorUtils::RemoveVariableNodes`가 불린다. 이 함수는 블루프린트의 모든 그래프에서 그 변수의 `UK2Node_Variable` 노드(Get과 Set)를 없애고, 그 밖에는 아무것도 하지 않는다. 그 컴포넌트를 Target으로 받던 호출, 예를 들어 씬 컴포넌트의 `SetRelativeLocation`이나 `SetRelativeScale3D`는 Target(self) 핀이 끊긴 채 제자리에 남는다. 그 호출의 입력을 계산하던 순수 노드도 남는다.

그러면 컴파일러가 끊긴 호출마다 `This blueprint (self) is not a <Class>, therefore 'Target' must have a connection.`을 낸다. 에디터는 그래도 패키지를 저장하므로, 저장된 에셋이 누군가 다시 컴파일할 때까지 이 오류를 안고 있을 수 있다.

손으로든 스크립트로든 컴포넌트를 지운 뒤에는 다음을 한다.

1. 컴파일하고 메시지를 읽는다. 지운 컴포넌트의 클래스에 속한 함수 호출에 위 형식의 오류가 나면 그 호출이 끊긴 호출이다.
2. 끊긴 호출을 지운다. 그다음 출력이 지운 노드로만 가던 순수 노드를 지우고, 더 없을 때까지 되풀이한다.
3. 지운 호출이 실행선 중간에 있었다면, 처음 지운 호출을 몰던 핀을 마지막 지운 호출이 몰던 핀에 잇는다.
4. 저장하기 전에 다시 컴파일해 오류 0을 확인한다.

끊긴 상태를 아예 만들지 않으려면 컴포넌트를 지우기 전에 그 컴포넌트를 쓰는 호출부터 지운다. 그래프마다 컴포넌트 변수의 Get 노드, 그 노드가 값을 주는 실행 호출, 그 호출의 실행선 앞뒤를 나열해 지운 뒤 컴포넌트를 지운다.

## Applicability and exceptions

블루프린트에서 더한 SCS 컴포넌트에 해당한다. 바인딩된 컴포넌트 이벤트(`UK2Node_ComponentBoundEvent`)는 같은 삭제 경로에서 따로 다룬다. 엔진은 그 노드를 지우지 않고 별도의 컴파일 오류로 표시한다. Target이 블루프린트 자기 클래스였던 호출은 연결 없이도 컴파일되므로 이 오류로는 잡히지 않는다. 다른 클래스의 호출만 잡힌다. 끊긴 호출이 마침 self를 받을 수 있는 경우(예를 들어 액터 블루프린트의 액터 함수)라면 조용히 self로 대상이 바뀌므로, 컴파일 오류에만 기대지 말고 지운 변수를 쓰던 곳을 확인한다.

에디터 월드에 이미 스폰된 인스턴스는 블루프린트가 다시 컴파일될 때까지 옛 바이트코드를 돌린다. 지운 뒤 다시 컴파일하기 전까지 `Attempted to access TRASH_... via property <Component>` 경고를 낸다. 이 경고는 편집의 부작용이지 따로 있는 결함이 아니다.

## Checks

- 지우기 전에 그래프마다 컴포넌트의 Get 노드와 그 소비자를 기록하고, 지운 뒤 그 변수를 가리키는 노드가 없는지 확인한다.
- 컴파일해 오류 0을 요구한다. 정리 전 대상 끊김 오류 수를 세고 정리 뒤 0이 되는지 확인한다.
- 지운 호출이 있던 그래프마다 그 자리를 대신하는 실행선 연결을 확인하고, 다른 그래프는 바뀌지 않았는지(노드 제목, 클래스, 연결의 전후 비교) 확인한다.
- 정리 뒤 고아 핀이 없는지 확인한다.

## Evidence

- 엔진 소스, UE 5.8: `Editor/SubobjectDataInterface/Private/SubobjectDataSubsystem.cpp`의 `DeleteSubobjects`가 지운 SCS 노드의 변수로 `FBlueprintEditorUtils::RemoveVariableNodes`를 부르고 바인딩된 이벤트를 표시한다. `Editor/UnrealEd/Private/Kismet2/BlueprintEditorUtils.cpp`의 `RemoveVariableNodes`는 그 이름의 `UK2Node_Variable` 노드만 없앤다. `Editor/KismetCompiler/Private/KismetCompilerMisc.cpp`의 메시지 `PinMustHaveConnection_WrongClass_ErrorFmt`.
- 작업 관찰(2026-11-30): 데칼 컴포넌트를 블루프린트 에디터에서 지우고 저장했다. 에디터 로그에 위 형식의 컴파일 오류 2건과 그 뒤 패키지 저장이 있었다. 이후 헤드리스 그래프 스냅샷에는 그 컴포넌트의 Get 노드가 없고, Target 핀이 끊긴 씬 컴포넌트 호출 2개가 있었다. 스크립트가 그 두 호출과 그 호출에만 값을 주던 순수 노드 4개를 지우고, 앞 호출을 뒤 호출에 이은 뒤 오류 0으로 컴파일했다. 다른 그래프는 전후 비교에서 같았다.
