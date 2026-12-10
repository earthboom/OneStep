# 블루프린트 편집이 클래스 기본값을 하나도 바꾸지 않았음을 헤드리스로 증명하는 방법

- ID: K-CODE-UE-CDO-DUMP-COMPARE
- 종류: 방법
- 범위: Unreal Engine 5 에디터 Python을 헤드리스(UnrealEditor-Cmd -run=pythonscript)로 돌려, 부모 변경, 멤버 이관 같은 구조 편집 전후의 블루프린트 클래스 기본값을 비교할 때
- 상태: active, 확인일 2026-12-02
- 조건: Unreal Engine 5.8 (PythonScriptPlugin PyGenUtil.cpp), Windows 11

요약: 편집 전과 후에, 각 클래스 기본 객체(CDO), 그 네이티브 기본 하위 객체, SCS 컴포넌트 템플릿을 로그 표지 사이에서 `obj dump` 콘솔 명령으로 덤프하고, 파싱한 프로퍼티 줄을 비교합니다. Python 속성 목록에는 편집 가능하지만 블루프린트에 보이지 않는 프로퍼티가 빠집니다. 또 하위 객체 데이터 API는 상속된 네이티브 컴포넌트에 대해 블루프린트의 재정의 값이 아니라 네이티브 원형을 돌려줍니다.

## 방법

편집이 모든 클래스 기본값을 유지했음을 보이려면, 같은 객체들의 전체 프로퍼티 덤프를 편집 전후로 떠서 비교합니다.

1. **대상 고르기.** 블루프린트마다 다음을 덤프합니다.
   - 클래스 기본 객체(CDO).
   - CDO가 가진 모든 컴포넌트(`cdo.get_components_by_class(unreal.ActorComponent)`). 이것이 블루프린트가 값을 재정의하는 네이티브 기본 하위 객체입니다.
   - `SubobjectDataSubsystem.k2_gather_subobject_data_for_blueprint(bp)`와 `SubobjectDataBlueprintFunctionLibrary.get_object(data)`로 얻는 SCS 템플릿.
2. **`obj dump`로 덤프하기.** 고정 키로 시작 표지를 로그에 남기고, `unreal.SystemLibrary.execute_console_command(None, "obj dump " + obj.get_path_name())`를 부른 뒤, 끝 표지를 남깁니다. 이 명령은 리플렉션된 프로퍼티를 모두 `  Name=Value`로 씁니다. 선언 클래스마다 `=== <Class> properties ===` 머리줄 아래에 묶고, 객체 참조는 경로로 씁니다.
3. **로그를 파싱**해 `{키: {프로퍼티: 값}}`으로 만듭니다. 클래스 머리줄은 버립니다. 그래야 계층에 새로 생긴 빈 클래스 단계(예: 중간 부모를 끼운 뒤)가 변경으로 잡히지 않습니다.
4. **두 가지로 비교하기.**
   - 편집하는 프로세스 안에서 편집 직전과 직후에 덤프합니다.
   - 따로 띄운 새 프로세스에서 편집 전 에셋과 저장된 결과를 덤프합니다. 이 비교는 직렬화가 남긴 결과까지 보고, 편집한 기저 클래스의 자손 전부를 포함할 수 있습니다.
5. **저장 조건 걸기.** 전체 비교가 실행이 끝난 뒤에만 가능하면, 몇몇 지정 값을 직접 읽어(CDO나 하위 객체에서 `get_editor_property`) 저장 조건으로 씁니다. 실행 뒤 비교에서 차이가 나오면 버전 관리에서 에셋을 되돌립니다.

다음 두 지름길은 불완전하거나 틀린 결과를 줍니다.

- **Python 속성은 블루프린트에 보이는 프로퍼티만 나열합니다.**
  - `dir(obj)`와 속성 접근은 `CPF_BlueprintVisible`이나 `CPF_BlueprintAssignable`이 있는 프로퍼티만 다룹니다(`IsScriptExposedProperty`).
  - 에디터에서는 `get_editor_property(name)`이 `CPF_Edit` 프로퍼티까지 읽습니다(`ShouldExportEditorOnlyProperty`). 하지만 이름을 미리 알아야 합니다.
  - 그래서 `dir()`로 만든 덤프에는 `BlueprintReadOnly`도 `BlueprintReadWrite`도 아닌 `EditDefaultsOnly` 프로퍼티가 소리 없이 빠집니다.
- **하위 객체 데이터 API는 상속된 네이티브 컴포넌트에 대해 네이티브 원형을 돌려줍니다.**
  - 네이티브 부모가 `CreateDefaultSubobject`로 만든 컴포넌트에 대해, 블루프린트 문맥의 하위 객체 데이터에 `get_object`를 부르면 재정의 값이 비어 있는 객체가 나왔습니다.
  - 블루프린트의 재정의 값은 CDO 자신의 하위 객체(`<Package>.Default__<BP>_C:<ComponentName>`)에 있습니다.
  - 네이티브 컴포넌트는 CDO에서 읽습니다. SCS 경로는 블루프린트가 추가한 컴포넌트에 씁니다.

## 적용 범위와 예외

확인한 범위:
- 네이티브 부모가 기본 하위 객체를 만드는 Actor 블루프린트.
- 기저 블루프린트 하나는 같은 프로세스 안에서, 약 800개는 새 프로세스들 사이에서 비교했습니다.

확인하지 않은 것:
- Widget 블루프린트와 Animation 블루프린트.
- 부모 블루프린트에서 물려받은 컴포넌트 템플릿(inheritable component handler).
- 레벨에 배치한 액터의 인스턴스별 값.

이런 경우에는 해당 템플릿 객체나 레벨 액터를 골라 같은 덤프와 비교를 적용합니다.

`obj dump`는 객체의 현재 상태를 출력하므로 로드 때 정해진 transient 값도 들어갑니다. 같은 조건(같은 에디터 빌드, 같은 로드 순서)에서 뜬 덤프끼리 비교합니다. transient 프로퍼티의 차이는 결함의 증거가 아니라 단서로 다룹니다.

덤프는 큽니다. 객체 약 6,000개에 로그가 약 30 MB입니다. 파싱은 에디터 밖에서 하고, 작업에는 비교 결과만 남깁니다.

UE 5.8 Python에서 `SubobjectDataBlueprintFunctionLibrary`는 사용 중단 경고를 남겼지만 동작은 했습니다.

## 점검

- 덤프를 믿기 전에, 데이터에서만 재정의된다고 아는 프로퍼티(네이티브 하위 객체의 `EditDefaultsOnly` 참조)가 덤프에 기대한 값으로 나오는지 확인합니다.
- 두 비교 모두 차이가 0이어야 합니다. 객체 수와 값 수도 예상한 규모여야 합니다(블루프린트마다 CDO와 그 네이티브 하위 객체들).
- 편집 전과 후에 같은 에셋 목록을 씁니다. 더는 없는 에셋은 조용히 빠지게 두지 말고 목록으로 남깁니다.
- 저장 뒤 버전 관리 상태에서 의도한 에셋 하나만 바뀌었는지 봅니다.

## 근거

- 엔진 소스 UE 5.8 `Engine/Plugins/Experimental/PythonScriptPlugin/Source/PythonScriptPlugin/Private/PyGenUtil.cpp`
  - `IsScriptExposedProperty`(1609줄)는 `CPF_BlueprintVisible | CPF_BlueprintAssignable`을 요구합니다.
  - `ShouldExportEditorOnlyProperty`(1811줄)는 에디터에서 `CPF_Edit` 프로퍼티를 허용합니다.
- 작업 실행, 2026-12-02, Windows 11의 UE 5.8 에디터, 헤드리스 `-run=pythonscript`
  - 네이티브 어빌리티 시스템 컴포넌트 하위 객체의 `EditDefaultsOnly` 에셋 참조가 `dir()` 기반 덤프에 없었습니다.
  - `get_editor_property`는 CDO 하위 객체에서 그 값을 돌려줬습니다.
  - 같은 컴포넌트에 대해 SCS `get_object` 경로는 빈 값을 돌려줬습니다.
  - `obj dump`는 그 값을 보여 줬습니다.
- 같은 실행에서 Actor 블루프린트 기저를 새 네이티브 중간 클래스로 부모 변경
  - 같은 프로세스 안: 객체 19개, 값 981개, 차이 0.
  - 새 프로세스들 사이: 블루프린트 797개(객체 5,913개, 값 286,880개), 차이 0.
