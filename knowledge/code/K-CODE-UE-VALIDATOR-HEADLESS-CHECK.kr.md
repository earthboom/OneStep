---
id: K-CODE-UE-VALIDATOR-HEADLESS-CHECK
title: 헤드리스 에디터 Python 스크립트에서 에디터 에셋 검사기 결과를 확인하는 방법
summary: UE 5.8에서 헤드리스 -ExecutePythonScript 실행이 한 저장은 저장 시 검사 메시지를 보여 주지 않는다. UEditorValidatorSubsystem이 저장된 패키지를 다음 에디터 틱으로 미루기 때문이다. 대신 변경 전과 후에 Manual 용도로 EditorValidatorSubsystem.validate_assets_with_settings를 부르고 결과 개수와 AssetCheck 로그 줄을 읽는다.
kind: method
scope: 프로젝트 검사기(네이티브 UEditorValidatorBase나 Editor Utility Blueprint 검사기)가 저장 때 검사하는 에셋을, 대화형 에디터 세션 없이 헤드리스로 바꾸는 Unreal Engine 5 에디터 Python
keywords: [UEditorValidatorSubsystem, EditorValidatorSubsystem, validate_assets_with_settings, ValidateAssetsWithSettings, ValidateAssetsSettings, ValidateAssetsResults, DataValidationUsecase, EDataValidationUsecase, Manual, Save, bValidateOnSave, ValidateSavedPackage, ValidateAllSavedPackages, ShouldValidateOnSave, IsProceduralSave, UEditorValidatorBase, K2_ValidateLoadedAsset, Editor Utility Blueprint validator, AssetCheck, ExecutePythonScript, headless editor, 저장 검사기, 에셋 검증, 검증기]
status: active
checked_at: "2026-11-30"
context:
  engine: Unreal Engine 5.8 소스와 에디터 Python (UnrealEditor-Cmd -ExecutePythonScript, -nullrhi, -unattended)
---

## 안내

저장 시 검사는 저장 호출 안에서 돌지 않는다. `FDataValidationModule::OnPackageSaved`가 패키지를 `UEditorValidatorSubsystem::ValidateSavedPackage`에 넘긴다. 이 함수는 `ShouldValidateOnSave`가 거짓이면(저장 시 검사가 꺼졌거나 억제됨, 절차적 저장, 자동 저장) 바로 돌아간다. 아니면 패키지를 목록에 넣고 `SetTimerForNextTick`으로 `ValidateAllSavedPackages`를 예약한다. 저장한 뒤 바로 끝나는 헤드리스 스크립트는 그 틱에 닿지 않는다. 그래서 스크립트 저장 뒤 검사기 에러가 없다는 것은 에셋이 통과한다는 근거가 아니다.

대신 검사기를 직접 돌린다.

```python
subsystem = unreal.get_editor_subsystem(unreal.EditorValidatorSubsystem)
settings = unreal.ValidateAssetsSettings()
settings.set_editor_property("validation_usecase", unreal.DataValidationUsecase.MANUAL)
count, results = subsystem.validate_assets_with_settings([asset_data], settings)
# results.num_valid, results.num_invalid, results.num_warnings, ...
```

변경 전에 한 번 돌려 보고된 실패를 재현한다(검사기 메시지가 로그에 AssetCheck 에러로 나오고 `num_invalid`가 0이 아님). 같은 실행에서 변경 뒤에 다시 돌린다. 검사 결과가 바뀔 수 있는 에셋을 모두 검사한다. 고친 에셋과, 고친 검사기 에셋이 있으면 그것도 포함한다.

## 적용 범위와 예외

검사기가 Manual 용도를 받으면 Manual을 쓴다. Save 용도로만 도는 검사기(`CanValidate`나 그 Blueprint 재정의로 제한)는 Manual에서 돌지 않는다. 그 검사기의 용도 필터를 확인하고 그 용도를 넘긴다. 용도를 지정해 부르는 것은 대화형 저장 경로의 자체 게이트(절차적 저장, 자동 저장, 저장 시 검사 설정)를 재현하지 않는다.

에셋의 임시 인스턴스를 스폰하는 검사기 Blueprint는 컴포넌트 트리의 컴포넌트뿐 아니라 컨스트럭션 스크립트가 만든 컴포넌트도 검사한다. 그래서 Blueprint 에디터 컴포넌트 목록에 추가 컴포넌트로 보이지 않는 컴포넌트 때문에 컴포넌트 클래스 검사가 실패할 수 있다.

변경이 검사기 Blueprint를 고치면 변경 뒤 검사 전에 컴파일한다. 확인한 실행은 그렇게 했고, 고쳤지만 컴파일하지 않은 검사기로 검사하는 경우는 시험하지 않았다.

## 점검

- 변경 전 검사가 보고된 메시지와 0이 아닌 `num_invalid`를 재현한다. 재현하지 않으면 재현 방법이나 용도가 틀렸다.
- 변경 뒤 검사가 영향받는 에셋마다 `num_invalid` 0을 보고하고, 그 에셋의 새 AssetCheck 에러 줄이 로그에 없다.
- 두 결과를 모두 기록했을 때만 저장한다. 원래 보고가 에디터 저장 경로에서 나왔으면 대화형 에디터 저장 한 번을 여전히 요청한다.

## 근거

- 엔진 소스, UE 5.8: `Engine/Plugins/Editor/DataValidation/Source/DataValidation/Private/EditorValidatorSubsystem.cpp`의 `ShouldValidateOnSave`와 `ValidateSavedPackage`(다음 틱 타이머), `DataValidationModule.cpp`의 `OnPackageSaved`.
- 작업 확인(2026-11-30): Blueprint를 헤드리스 스크립트로 저장했을 때는 검사기 에러가 없었고, 같은 Blueprint를 대화형 에디터에서 저장하면 컴포넌트 클래스 AssetCheck 에러가 기록됐다. Manual 용도의 `validate_assets_with_settings`가 검사기 Blueprint 변경 전에 그 메시지와 `num_invalid` 1을 그대로 재현했고, 변경 뒤에 `num_valid` 1을 보고했다. 한 번의 `-ExecutePythonScript -nullrhi` 실행이었다. 변경 뒤 사용자가 대화형 에디터에서 그 Blueprint를 저장했고, 에러가 더 나오지 않는다고 보고했다.
