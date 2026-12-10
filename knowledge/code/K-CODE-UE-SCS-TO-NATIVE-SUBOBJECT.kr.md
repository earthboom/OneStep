---
id: K-CODE-UE-SCS-TO-NATIVE-SUBOBJECT
title: Blueprint 기반 클래스의 SCS 컴포넌트를 자손과 레벨 데이터를 잃지 않고 네이티브 default subobject로 바꾸는 방법
summary: 같은 이름의 네이티브 default subobject를 만들고, PostLoad에서 CreationMethod를 Native로 돌려 레벨에 배치된 인스턴스가 재저장 없이 저장 값을 유지하게 한다. 기반 SCS 노드를 지우기 전에 자손의 ICH override와 붙은 SCS 노드를 기록하고, 각 자손의 유효값(조상 값 먼저, 자기 값 마지막)을 그 클래스 default subobject에 적용한 뒤, 로드된 자식 액터 템플릿에도 전파한다. 새 프로세스에서 검증한다.
kind: method
scope: Blueprint 기반 클래스의 SimpleConstructionScript에 선언된 컴포넌트를 그 네이티브 부모의 default subobject로 바꾸는 Unreal Engine 5 에디터 스크립트 작업. 자손이 그 컴포넌트를 override하거나 거기에 붙고, 레벨에 자손 인스턴스가 배치된 경우
keywords: [SimpleConstructionScript, SCS component, USCS_Node, SetParent, RemoveNode, InheritableComponentHandler, ICH, FComponentOverrideRecord, ComponentTemplate, default subobject, CreateDefaultSubobject, RF_DefaultSubObject, CreationMethod, EComponentCreationMethod, BlueprintCreatedComponents, PostLoad, archetype, GetArchetypeInstances, delta serialization, class default object, CDO, ChildActorComponent, ChildActorTemplate, CAT, compile on load, Internal Compiler Error, ClassRedirects, OverrideClassName, ObjectRedirects, Niagara OverrideParameters, Blueprint 컴포넌트 네이티브화, 기본 서브오브젝트]
status: active
checked_at: "2026-12-03"
context:
  engine: Unreal Engine 5.8 소스와 헤드리스 에디터 (UnrealEditor-Cmd -run=pythonscript와 작은 C++ 에디터 함수 라이브러리)
---

## 지침

전환을 저장 데이터 네 종류의 이전 작업으로 다룹니다: 기반 SCS 노드, 상속 컴포넌트에 대한 자손 override, 그 컴포넌트에 붙은 자손 SCS 노드, 레벨에 배치된 인스턴스(자식 액터 템플릿 포함).

1. **네이티브 쪽.** 네이티브 부모의 생성자에서 각 컴포넌트를 SCS 변수와 같은 이름, 같은 클래스로 `CreateDefaultSubobject`로 만들고, 같은 부착 구조를 다시 만들고, 기반 SCS 템플릿의 기본값이 아닌 값(예: Niagara 컴포넌트의 `bAutoActivate`)을 옮깁니다. 한 클래스에 같은 이름의 프로퍼티와 SCS 변수가 있으면 SCS 노드를 지울 때까지 Blueprint 컴파일에서 Internal Compiler Error가 나므로, 네이티브 변경과 Blueprint 변경을 함께 내보냅니다.
2. **배치된 레벨 인스턴스는 재저장이 아니라 로드 시 보정이 필요합니다.** 배치된 액터는 SCS 컴포넌트를 `CreationMethod = SimpleConstructionScript`인 자기 subobject로 저장하고 `BlueprintCreatedComponents`에 넣어 두었습니다. 로드할 때 링커는 같은 이름의 네이티브 default subobject를 재사용하고, 저장된 `CreationMethod`가 Native를 덮어쓰므로, 나중에 construction script를 다시 돌리면 그 컴포넌트가 파괴됩니다. 네이티브 클래스의 `PostLoad`(`Super::PostLoad` 전)에서 `RF_DefaultSubObject`를 가진 전환 대상 컴포넌트마다 `CreationMethod`를 `Native`로 바꾸고 `BlueprintCreatedComponents`에서 뺍니다. 상대 위치 같은 인스턴스별 값은 그대로 남습니다. 전환 뒤 재저장한 레벨은 네이티브 형태로 저장되어 이 보정이 더는 필요 없습니다.
3. **지우기 전에 기록합니다.** 에디터 프로세스 하나에서 기반 Blueprint와 자손 전부를 로드합니다. 기반 SCS를 건드리기 전에 자손마다 기반 클래스가 소유한 inheritable component handler 기록(각 `ComponentTemplate`에서 archetype과 다른 편집된 프로퍼티)과, 부모가 전환 대상 컴포넌트인 SCS 노드를 기록합니다. 기록한 템플릿 객체는 살려 둡니다(root에 추가). 복제하면 지연 객체 초기화에서 멈출 수 있습니다. 기반 노드가 사라진 뒤 자식을 컴파일하면 그 노드에 대한 기록이 버려집니다.
4. **붙은 노드의 부모를 다시 지정합니다.** 네이티브 클래스 기본 객체에서 이름으로 찾은 네이티브 컴포넌트를 `USCS_Node::SetParent(const USceneComponent*)`에 넘깁니다. 이 함수가 부모를 네이티브로 표시합니다. 하지 않으면 고아가 된 노드는 로드 때 씬 루트로 옮겨집니다.
5. **기반 SCS 노드를 지우고 기반을 컴파일합니다.** 그 다음 자손을 부모 우선으로 컴파일하고, 기록한 값을 각 자손의 클래스 default subobject에 복사합니다.
   - *유효값*을 적용합니다: 가장 위 조상부터 모든 Blueprint 조상의 기록, 마지막으로 자손 자신의 기록. 중간 Blueprint에서 override를 물려받기만 한 자손은 재컴파일 뒤에도 옛 클래스 기본값(네이티브 기본값)을 유지하므로, 부모에 넣은 값이 내려오지 않습니다. 그러면 그 자손은 네이티브 기본값을 명시 override로 저장합니다. 부모 subobject와 같은 값은 delta 직렬화에서 쓰이지 않으므로, 유효값을 적용해도 불필요한 override는 생기지 않습니다.
6. **자식 액터 템플릿에 전파합니다.** 같은 프로세스에서 로드된 `ChildActorComponent` 템플릿 액터는 네이티브 기본값으로 만들어졌고, 이후의 클래스 기본값 변경을 받지 않습니다. 소유 Blueprint를 저장하면 그 기본값이 명시 override로 저장됩니다. 마지막 컴파일 뒤, 전환한 각 클래스 default subobject의 archetype instance 가운데 outer가 클래스 기본 객체가 아닌 archetype 액터인 것에 유효값을 복사합니다. 전환 전 그런 템플릿에는 이 컴포넌트가 없었으므로(템플릿에서는 construction script가 돌지 않음) 템플릿별 편집 값이 있을 수 없습니다. 전환한 클래스를 자식 액터 클래스로 쓰는 소유 Blueprint와 레벨을 세어 함께 저장합니다.
7. **결과를 믿기 전에 새 프로세스에서 검증합니다.** 같은 프로세스 안의 검사는 저장 데이터가 틀려도 통과합니다. 다시 로드해서 비교합니다: 전환한 각 Blueprint의 클래스 default subobject 값과 유효값, 각 클래스를 스폰한 인스턴스, 대표 레벨 인스턴스(컴포넌트, 부착, 상대와 월드 transform). 생성 이름이 바뀌는 에디터 전용 billboard 컴포넌트는 비교에서 뺍니다.
8. **기반 Blueprint를 지우거나 리다이렉트하기 전에** 자손 전체를 재저장해 기반 클래스를 가리키는 inheritable component handler 기록이 남지 않게 합니다. 소유 클래스가 리다이렉트로 풀리는 오래된 기록은 handler의 `CastChecked`에서 멈춥니다. Blueprint 생성 클래스에서 네이티브 클래스로의 클래스 리다이렉트에는 `OverrideClassName="/Script/CoreUObject.Class"`가 필요하고, soft object 참조에는 `ObjectRedirects` 항목이 필요합니다.

## 적용 범위와 예외

네이티브 부모가 소유할 수 있는, Blueprint 기반의 SCS에 선언된 씬 컴포넌트와 액터 컴포넌트에 적용합니다. Blueprint가 인스턴스로 만들지 않는 자리표시 default scene root는 네이티브 짝이 필요 없고, 그에 대한 자손 override는 에디터 전용입니다.

커맨드릿에서 헤드리스로 레벨을 로드하면 배치된 액터의 construction script가 다시 돌지 않으므로, 캡처는 저장된 컴포넌트 상태를 보여 줍니다. Blueprint에 컴포넌트가 생기기 전에 저장된 레벨은 재저장한 뒤에야 그 컴포넌트를 보여 줍니다. 원래 레벨 패키지를 확인해 이런 콘텐츠 차이를 전환 효과와 구분합니다.

확인하지 않은 것: 8번의 클래스 리다이렉트와 soft 참조 처리(엔진 소스만 읽음), 전환 프로세스에서 로드된 레벨에 저장된 자식 액터 템플릿.

## 점검

- 전: 전환할 컴포넌트마다 override를 가진 자손, 붙은 노드, 인스턴스를 저장한 레벨을 셉니다. 각 종류를 덮는 시범 자손과 그 조상 사슬을 골라 부모 우선으로 정렬합니다.
- 전환 실행 뒤: 기록한 값을 다시 적용한 불일치 0, 기반 클래스가 소유한 handler 기록 0, 붙은 노드 모두 재지정.
- 새 프로세스에서: 유효 클래스 기본값 일치, 스폰한 인스턴스 일치, 배치된 인스턴스 일치. `BlueprintCreatedComponents`에 남거나 `CreationMethod`가 네이티브가 아닌 컴포넌트 0.
- 시범 레벨을 재저장하고 다시 로드: 여전히 같고, 그 레벨에서는 `PostLoad` 보정이 더 일어나지 않음.
- 전환 프로세스에서 기반을 처음 로드할 때 이름 중복 Internal Compiler Error가 기록되고 커맨드릿이 0이 아닌 코드로 끝날 것을 예상합니다. 전환과 저장은 그래도 성공합니다.

## 근거

- 시범 (2026-12-03), 실제 UE 5.8 프로젝트: 자손 919개를 가진 Blueprint 기반에서 컴포넌트 5개를 전환. 시범 자손 38개와 레벨 4개(배치 인스턴스 62개, 스폰 클래스 31개). 수정 뒤: 자기 값 54개와 유효값 70개(Niagara `OverrideParameters`와 `Asset`, 오디오 컴포넌트 상대 위치와 회전, 루트 컴포넌트 스케일, mobility, 복제 설정)가 새 프로세스에서 일치. 붙은 노드 66개 재지정. 배치 및 스폰 컴포넌트 값이 전후 같음. 로드 때 `PostLoad` 보정 310건, 레벨 재저장 뒤 0건.
- 첫 실행은 8개 클래스의 배치 인스턴스 17개에서 상속받은 상대 위치를 잃었습니다(5번의 유효값 규칙). 저장된 손자의 텍스트 렌더에 0 명시 override가 있었습니다. 두 번째 실행은 자식 액터 템플릿에서 스폰된 자식 액터 6개에서 여전히 잃었습니다(6번). 소유 Blueprint의 텍스트 렌더에서 템플릿 컴포넌트에 0 명시 override가 있었습니다.
- 엔진 소스 (UE 5.8): 네이티브 default subobject의 링커 재사용(`LinkerLoad.cpp`), construction script 재실행 시 컴포넌트 파괴(`ActorConstruction.cpp`), 이름 중복 컴파일 오류(`KismetCompilerMisc.cpp`), 자식 컴파일 시 handler 기록 폐기(`InheritableComponentHandler.cpp`), 고아 SCS 노드 보정(`SimpleConstructionScript.cpp`), `USCS_Node::SetParent`(`SCS_Node.cpp`), 소유 클래스에 대한 handler `CastChecked`(`InheritableComponentHandler.cpp`), `OverrideClassName`을 쓴 클래스 리다이렉트 선례(`BaseEngine.ini`).
- 관련: [기반 클래스 이관 계획](K-CODE-UE-BP-BASE-NATIVE-MIGRATION.kr.md), [헤드리스로 SCS 컴포넌트 옮기기](K-CODE-UE-SCS-REPARENT-HEADLESS.kr.md), [CDO 덤프 비교](K-CODE-UE-CDO-DUMP-COMPARE.kr.md).
