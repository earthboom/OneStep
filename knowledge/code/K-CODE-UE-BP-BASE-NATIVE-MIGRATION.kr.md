---
id: K-CODE-UE-BP-BASE-NATIVE-MIGRATION
title: 널리 상속된 Blueprint 기반 클래스의 로직을 자식과 배치 액터를 깨지 않고 C++로 옮기는 방법
summary: Blueprint 기반 클래스의 현재 네이티브 부모와 그 Blueprint 사이에 네이티브 클래스 하나를 끼우고, 그 Blueprint 하나만 부모를 바꾼 뒤, Blueprint는 컴포넌트와 기본값을 가진 껍데기로 두고 로직을 작은 기능 단위로 옮긴다. Blueprint를 지우는 것이 목표라면 로직 이관 전에 SCS 컴포넌트 전환을 측정하고 시범으로 확인한다. 삭제 가능 여부는 그 전환 하나가 정하기 때문이다. 나란한 네이티브 클래스를 만들고 자식의 부모를 바꾸면 옛 네이티브 조상으로 타입이 잡힌 참조가 모두 깨진다.
kind: method
scope: Blueprint 자손이 많고, 레벨에 배치된 인스턴스와 네이티브 조상으로 타입이 잡힌 데이터 참조가 있는 Blueprint 액터 기반 클래스를 가진 Unreal Engine 5 프로젝트
keywords: [Blueprint nativization, reparent Blueprint, reparent_blueprint, BlueprintEditorLibrary, NativeParentClass, PackageRedirects, native intermediate class, TSubclassOf, CoreRedirects, ClassRedirects, PropertyRedirects, SimpleConstructionScript, SCS component, InheritableComponentHandler, CreationMethod, Blueprint deletion, default subobject, CreateDefaultSubobject, tagged property serialization, package name table, placed actor, level instance, Blueprint 코드화, 부모 클래스 변경]
status: active
checked_at: "2026-12-03"
context:
  engine: Unreal Engine 5 (패키지 파일 버전 ue5=1018 확인)
---

## 지침

이 이관을 한 번의 전환이 아니라, 각 변경이 건드리는 직렬화 콘텐츠의 양에 따라 순서를 정한 여러 개의 작은 변경으로 다룹니다.

1. **계획 전에 영향 범위를 잽니다.** 각 Blueprint의 `ParentClass` 에셋 레지스트리 태그로 자손 트리를 만들고, Blueprint 멤버(변수, 함수, SCS 컴포넌트)마다 그 이름이 이름 테이블에 들어 있는 자손 패키지와 레벨 패키지 수를 셉니다. 어떤 레벨 패키지에도 나오지 않는 Blueprint 변수나 함수 이름은 그 레벨에 인스턴스별 override가 없습니다. SCS 컴포넌트 이름은 자손을 배치한 모든 레벨에 나옵니다. 컴포넌트 인스턴스가 배치된 액터와 함께 직렬화되기 때문입니다.
2. **기존 에셋의 클래스 정체성을 지킵니다.** Blueprint의 현재 네이티브 부모 `A`에서 파생한 네이티브 클래스 `B`를 하나 추가하고, Blueprint 기반 하나만 부모를 `A`에서 `B`로 바꿉니다. 모든 클래스가 여전히 `A`에서 파생하므로 자식, 배치된 액터, `TSubclassOf<A>`로 타입이 잡힌 데이터 필드가 모두 유효합니다. 형제 네이티브 클래스를 만들고 자식의 부모를 그쪽으로 바꾸지 않습니다. `A`를 요구하는 필드, 검증기, 캐스트가 모두 그 자식들을 거부합니다.
   - 첫 변경에서는 `B`에 생성자, 멤버, 추가 지정자를 두지 않아 클래스 기본값이 `A`와 같게 합니다. `Blueprintable`은 `AActor`에서 상속되므로 `Abstract`면 충분합니다.
   - `B`를 추가하기 전에 리플렉션으로 네이티브 클래스를 나열하는 목록을 찾습니다. 예를 들어 모든 네이티브 클래스에 대해 `TFieldIterator<FProperty>`를 돌며 상속된 복제 멤버가 있는 클래스를 모두 목록에 올리도록 요구하는 테스트가 있습니다. `B`는 아무것도 선언하지 않아도 `A`의 멤버를 상속하므로 그런 목록에 들어갑니다.
   - `-run=pythonscript` 실행에서 `BlueprintEditorLibrary.reparent_blueprint`와 `compile_blueprint`로 헤드리스로 부모를 바꾸고, 부모와 컴파일 결과를 확인한 뒤에만 저장합니다. 기본값이 바뀌지 않았음을 클래스 기본값 전체 덤프로 증명합니다. [CDO 덤프 비교](K-CODE-UE-CDO-DUMP-COMPARE.kr.md)를 봅니다.
3. **로직을 변경 하나에 기능 하나씩 `B`로 옮깁니다.** 같은 변경에서 그 기능을 네이티브로 구현하고 해당 Blueprint 그래프 노드를 지운 뒤, 옮긴 멤버를 호출하거나 override하는 자손을 고칩니다. 자손이 override하거나 호출하지 않고 기존 테스트가 덮는 기능부터 시작합니다. 자식 override가 많은 데이터 변수는 전용 이관 단계로 남깁니다.
   - 기능마다 레지스트리 트리로 자손 목록을 다시 만듭니다. 처음에 저장한 목록은 다른 변경이 Blueprint를 더하면서 낡고, 그 목록으로 돌린 검사는 새 Blueprint를 조용히 건너뜁니다.
   - 자손이 우회하는 게이트는 제자리에 둡니다. 플래그를 켜는 Blueprint `BeginPlay`는 부모를 부르지 않고 `BeginPlay`를 override한 자식에서는 돌지 않습니다. 그 플래그 검사나 설정 위치를 옮기면 그 자식들의 동작이 바뀝니다.
   - 옮긴 Blueprint 변수가 기반 CDO에 값을 넣는 네이티브 프로퍼티가 되면, 기반 기본값을 바꾼 같은 에디터 세션에서 자식 Blueprint를 편집하고 저장하지 않습니다. 자식 CDO는 기반 컴파일을 거쳐도 로드될 때의 값(옛 네이티브 기본값)을 유지할 수 있고, 자식을 저장하면 그 값이 명시 override로 쓰여 자식과 그 하위 트리 전체에서 기반 값을 가립니다. 자식은 새 세션에서 저장하거나, 저장 전에 자식 값을 기반 값과 같게 맞춥니다(archetype과 같은 값은 직렬화되지 않음).
4. **끝 상태를 먼저 정합니다: Blueprint 껍데기인가, Blueprint가 없는가.** SCS 컴포넌트와 클래스 기본값만 가진 Blueprint도 유효한 끝 상태이고, 네이티브 코드는 타입 조회로 그 컴포넌트에 닿을 수 있습니다. Blueprint를 지워야 한다면 SCS 컴포넌트를 네이티브 default subobject로 바꾸는 일이 필수가 되고, 삭제 가능 여부는 로직이 아니라 그 전환이 정합니다. 첫 로직 기능 전에 그것을 재고 시범으로 확인해, 불가능한 목표를 로직 작업을 쓰기 전에 찾습니다.
   - SCS 컴포넌트마다 직렬화 데이터 세 종류를 잽니다. 상속 컴포넌트에 대한 자손 override는 자식의 inheritable component handler에 저장되고, 텍스트 렌더에서 `<Child>_C.<Component>_GEN_VARIABLE.<Property> = value` 줄로 보입니다. 상속 컴포넌트에 붙은 자손 SCS 노드는 `parent=<Component>`로 보입니다. 배치된 레벨 인스턴스는 각 SCS 컴포넌트를 `CreationMethod = SimpleConstructionScript`인 자기 subobject로 저장하고, 때로 상대 위치 같은 인스턴스별 값을 가집니다.
   - 버리는 브랜치에서 대표 자손 몇 개, 그 조상 사슬, 레벨로 시범하고 트리를 되돌립니다. 전환 방법과 함정(배치 인스턴스의 로드 시 `CreationMethod` 보정, 상속된 override 값, 자식 액터 템플릿, 새 프로세스 검증)은 [SCS 컴포넌트를 네이티브 default subobject로](K-CODE-UE-SCS-TO-NATIVE-SUBOBJECT.kr.md)에 있습니다.
5. **껍데기가 비고 컴포넌트가 네이티브가 된 뒤에만 지웁니다.** 직계 자식 전부의 부모를 네이티브 클래스로 바꾸고, 남은 클래스 기본값을 네이티브 코드나 설정으로 옮기고(Blueprint 클래스 기본값에 넣은 에셋 참조는 생성자의 하드 참조를 피하는 설계가 필요), 트리 밖 참조를 위해 Blueprint 생성 클래스에서 네이티브 클래스로의 `ClassRedirects` 항목을 둡니다. 지우기 전에 그 참조를 나열합니다: 다른 Blueprint에서 Blueprint 클래스를 통한 캐스트와 멤버 읽기, Blueprint 클래스로 타입이 잡힌 변수, soft 참조, 에디터 유틸리티, 새 이름이 그 Blueprint 클래스인 기존 리다이렉트.

`ClassRedirects`는 더는 존재하지 않는 클래스에만 씁니다. 옛 이름이 아직 컴파일되는 네이티브 클래스인 리다이렉트는 코드에서는 여전히 그 클래스로 캐스트할 수 있는데 에셋에서는 그 클래스에 닿을 수 없게 만듭니다.

## 적용 범위와 예외

Blueprint 기반의 네이티브 부모에서 다른 네이티브 클래스나 Blueprint 클래스도 파생할 때 적용합니다. 공유 네이티브 부모에 로직을 넣으면 Blueprint 동작을 가진 적 없는 형제가 바뀐다면 중간 클래스가 필요합니다. Blueprint 기반이 그 네이티브 부모의 유일한 사용자라면 부모에 로직을 넣는 것도 대안입니다.

여기서 확인하지 않은 것: 지운 Blueprint 변수와 이름과 타입이 정확히 같은 네이티브 프로퍼티를 추가하면 자손에 직렬화된 override를 로드 때 이어받는지, `PropertyRedirects` 항목으로 Blueprint 변수를 네이티브 프로퍼티에 연결할 수 있는지. 둘 다 가설로 다루고, 기대기 전에 자손 하나로 시험합니다. 안전한 대안은 새 이름의 네이티브 프로퍼티와, Blueprint 변수를 지우기 전에 자손마다 값을 복사하는 에디터 스크립트입니다.

이름 테이블 수는 "이 멤버를 쓴다"의 상한입니다. 같은 철자의 무관한 멤버나 값을 읽기만 하는 노드에서도 이름이 나옵니다.

## 점검

- 부모 변경 전과 각 기능 뒤: Blueprint 기반과 모든 자손을 오류 0으로 컴파일하고, 데이터 검증을 돌리고, 자손 클래스를 참조하는 행을 가진 데이터 에셋을 다시 임포트합니다.
- 부모 변경: 기반과 각 자손의 클래스 기본값 전부(CDO, 네이티브 default subobject, SCS 템플릿)를 전후로 비교하고, 대표 레벨을 전후로 로드해 로드 경고를 비교합니다.
- 다시 저장한 기반은 부모 말고도 달라질 수 있습니다. 저장할 때 활성 `PackageRedirects`가 import 경로에 적용됩니다. 변경 설명에 이를 적습니다. 다시 저장하지 않은 자손은 디스크에 옛 `NativeParentClass` 에셋 레지스트리 태그를 유지하므로, 그 태그로 `B`의 자손을 찾는 코드는 그들을 놓칩니다. 로드된 클래스의 `IsChildOf`나 `ParentClass` 사슬로 찾습니다.
- 첫 로직 기능과 함께 기반의 부모가 `B`인지 확인하는 자동 검사를 더합니다. 상대편을 고른 바이너리 머지는 부모를 조용히 되돌릴 수 있습니다.
- 각 기능 뒤: 옮긴 동작을 덮는 자동화 테스트를 권한 쪽, 소유 클라이언트, 늦게 접속한 클라이언트에서 돌리고, 하네스가 없는 동작은 수동 QA 케이스로 적습니다.
- 지운 Blueprint 멤버를 참조하는 자손과 레벨 패키지를 다시 셉니다. 변경을 넣기 전에 풀리지 않은 참조 수가 0이어야 합니다.
- 새 기반 클래스 기본값을 넣은 기능 뒤에는 기반만이 아니라 모든 자손의 클래스 기본값을 비교합니다. 기반만 검증하는 스크립트는 override를 저장한 자식을 놓칩니다. 자식의 텍스트 렌더에서 override는 `Default__<Child>_C.<Property>` 줄로 보입니다.
- 옮긴 복제 변수는 늦은 클라이언트의 초기 상태와 이미 relevant한 클라이언트의 변경 수신을, dormancy 깨우기 경로까지 포함해 확인합니다.

## 근거

- 작업 분석 (2026-11-27), 실제 UE5 프로젝트: Blueprint 자손 801개(직계 149개, 깊이 최대 6)를 가지고 레벨 패키지 946개가 참조하는 Blueprint 액터 기반 하나. 패키지 이름 테이블의 바이트 검색에서 SCS 컴포넌트 이름은 946개 레벨 전부에 있었고, Blueprint의 변수 16개와 함수 이름 13개는 어떤 레벨에도 없었습니다. 데이터 변수 두 개는 자손 124개와 140개에 나왔습니다. 정적 Blueprint 텍스트 렌더에서 기반의 멤버와 클래스 기본값 override(net dormancy, gameplay cue relation group)를 확인했습니다.
- 같은 프로젝트의 이전 사고 (2025): 나란한 네이티브 클래스를 만들고 자손의 부모를 그쪽으로 바꿨습니다. 데이터 행의 액터 클래스 필드가 옛 네이티브 조상으로 타입이 잡혀 있어 데이터 임포트가 실패했고, Blueprint 기반의 클래스 기본값 설정을 다시 만들어야 했습니다. 나란한 클래스에서 Blueprint로의 `ClassRedirects` 항목으로 되돌렸고, 그 결과 나란한 클래스는 컴파일은 되지만 에셋에서는 닿을 수 없게 남았습니다(이번 작업에서 패키지 참조 0 확인).
- 리다이렉트 엔진 참고: [Core Redirects, Epic 문서](https://dev.epicgames.com/documentation/en-us/unreal-engine/core-redirects-in-unreal-engine).
- 작업 실행 (2026-12-02), 같은 프로젝트, UE 5.8: 멤버 없는 중간 클래스를 추가하고 기반 Blueprint의 부모를 헤드리스로 바꿨습니다. 에디터, 게임, 서버 타깃이 빌드됐습니다. 트리의 기존 Blueprint 797개가 기준선과 같은 기존 오류 두 개로 컴파일됐습니다. 데이터 테이블 재임포트는 아무것도 바꾸지 않았습니다. Blueprint 797개의 클래스 기본값 덤프 차이 0(객체 5,913개, 값 286,880개). 에셋별 수동 검증과 레벨 다섯 개 로드가 전후 같았습니다. 다시 저장할 때 `PackageRedirects` 와일드카드로 import 경로 하나가 바뀌었습니다. 복제 등록 테스트는 상속 멤버를 검사하므로 새 클래스를 목록에 한 줄 더해야 했습니다.
- 작업 실행 (2026-12-03), 같은 프로젝트, UE 5.8: 손상 연출 기능이 복제되는 단계 판단과 소리 태그 변수 두 개를 중간 클래스로 옮겼습니다(태그는 기반 CDO에 넣는 네이티브 클래스 기본값). Blueprint 텍스트 캐시에서 자손 919개를 찾았고, 시작 때 저장한 목록보다 123개 많았습니다. 자손 194개가 부모를 부르지 않고 `BeginPlay`를 override하므로 기반 Blueprint의 관찰 플래그는 Blueprint에 남겼습니다. 헤드리스 편집 스크립트가 기반 기본값을 바꾼 뒤 같은 세션에서 자식 Blueprint 하나를 편집하고 저장했고, 그 자식이 빈 태그를 override로 저장해 그 자식과 자손 72개가 무음이 됐습니다. 스크립트 자체 검증은 기반만 읽어 통과했고, 새 프로세스에서 920개 클래스 전체의 CDO 덤프가 빈 값 73개를 찾았습니다. 자식 태그를 기반 값과 같게 맞추고 다시 저장하자 override 줄이 사라졌고, 다음 덤프에는 의도한 변경만 남았습니다(변수 4개 제거, 네이티브 프로퍼티 4개가 객체 921개에서 같은 값으로 추가, 값 300,563개 가운데 다른 차이 0).
- 삭제 측정 (2026-12-03), 같은 프로젝트, Blueprint 텍스트 캐시와 레벨 패키지 바이트 검색: 기반은 SCS 컴포넌트 6개와 자손 919개(직계 151개)를 가졌습니다. 자손 710개가 상속 컴포넌트를 override했습니다: Niagara 컴포넌트 509개(값 3,319개, 거의 전부 사용자 파라미터 override), 오디오 컴포넌트 상대 위치 392개, 에디터 전용 시각화 플래그 102개, 나머지 6개, 두 컴포넌트는 0개. 자손 560개가 자기 컴포넌트를 상속 씬 컴포넌트 하나 아래에 붙였습니다. 레벨 패키지 3,313개 중 967개가 컴포넌트 인스턴스를 저장했고, 렌더한 레벨에서 배치된 인스턴스마다 컴포넌트 6개가 `CreationMethod = SimpleConstructionScript`로 저장되고 일부는 인스턴스별 상대 위치를 가졌습니다. 트리 밖 에셋 8개가 Blueprint 클래스를 참조했고(컴포넌트 변수를 읽는 캐스트, 배열 변수 타입, soft 참조, 에디터 유틸리티), 기존 클래스 리다이렉트 하나가 그것을 가리켰습니다.
- 컴포넌트 전환 시범 (2026-12-03), 같은 프로젝트: 자손 38개와 레벨 네 개를 전환하고 새 프로세스에서 비교해, 방법을 두 번 고친 뒤 컴포넌트 값 차이 0. 상세와 수치는 [SCS 컴포넌트를 네이티브 default subobject로](K-CODE-UE-SCS-TO-NATIVE-SUBOBJECT.kr.md)에 있습니다. 삭제 가능으로 판정했고, 트리 밖 참조를 위한 클래스 리다이렉트는 시범하지 않았습니다.
- 실행하지 않음: 같은 이름 프로퍼티 가설.
