---
id: K-CODE-UE-UNITY-BUILD-ANON-NAMESPACE
title: Unreal 모듈에서 서로 다른 .cpp 파일의 익명 namespace 에 있는 같은 이름 헬퍼가 컴파일에 실패할 수 있는 이유
summary: Unreal Build Tool 은 기본으로 모듈을 unity 파일로 컴파일해 여러 .cpp 파일을 한 번역 단위로 묶는다. 익명 namespace 는 번역 단위마다 하나이므로, 두 파일이 같은 헬퍼를 각각 정의하면 충돌한다(MSVC C2084). 헬퍼를 복사하지 말고 지원 파일에서 함께 쓴다.
kind: reference
scope: Unreal Build Tool 로 빌드하는 Unreal Engine 5 C++ 모듈. 특히 지역 헬퍼를 정의하는 자동화 테스트 파일
keywords: [unity build, bUseUnity, bUseUnityBuild, DisableUnityBuildForModules, anonymous namespace, unnamed namespace, translation unit, C2084, function already has a body, redefinition, test helper, adaptive unity, 유니티 빌드, 익명 네임스페이스]
status: active
checked_at: "2026-11-30"
context:
  engine: Unreal Engine 5.8
  compiler: MSVC
---

## 지침

이름 없는(익명) namespace 는 번역 단위마다 하나이므로 파일 안에서만 쓰는 헬퍼를 두는 보통의 방법이다. 그런데 Unreal Build Tool 은 기본으로 모듈을 unity 파일로 빌드한다. 여러 `.cpp` 파일을 생성된 파일 하나로 이어 붙여 한 번역 단위로 컴파일한다. 두 소스 파일이 각각 `namespace { ... }` 안에 같은 시그니처의 같은 헬퍼를 정의하면, 한 번역 단위에 같은 함수가 두 번 정의되고 MSVC 가 C2084("function already has a body")를 낸다. 빌드 도구가 어떤 파일을 묶느냐에 따라 나므로 상관없는 파일을 추가한 뒤에야 나타날 수 있고, adaptive unity(편집 중인 파일을 따로 컴파일한다)가 로컬에서 이를 가릴 수 있다.

여러 파일이 쓰는 헬퍼는 파일마다 복사하지 말고 공용 지원 헤더와 소스에 둬서 막는다. 정말로 한 파일에만 있는 지역 헬퍼는 괜찮다.

## 적용 조건과 예외

- 모듈이나 타깃은 unity 빌드를 끌 수 있다(모듈 규칙의 `bUseUnity`, 타깃 규칙의 `DisableUnityBuildForModules`나 `bUseUnityBuild`). 그 설정에서는 이 충돌이 나지 않지만, 다른 설정은 여전히 unity 를 쓸 수 있다.
- 시그니처가 다르면 충돌하지 않고 오버로드가 된다. 익명 namespace 의 같은 이름 변수나 타입도 충돌한다.
- 파일 범위 `static` 함수도 번역 단위마다 같은 성질을 가지므로 같은 충돌 위험이 있다.

## 확인

- 파일 지역 헬퍼를 추가하기 전에 모듈의 다른 파일에서 같은 이름을 검색한다.
- 반복된 헬퍼를 모은 뒤, unity 를 켜고 adaptive unity 가 바꾼 파일을 따로 떼지 않는 상태로 모듈이 빌드되는지 확인한다.

## 근거

- Unreal Engine 5.8 `Engine/Source/Programs/UnrealBuildTool/Configuration/Rules/ModuleRules.cs` 1069-1073줄: 모듈별 override 가 없고 타깃이 모듈을 `DisableUnityBuildForModules`에 넣지 않으면 `bUseUnity`는 true 다.
- Unreal Engine 5.8 `Engine/Source/Programs/UnrealBuildTool/Configuration/Rules/TargetRules.cs` 1838-1841줄: `bUseUnityBuild` 기본값은 intermediate environment 에서 정해진다.
- C++ 초안 [namespace.unnamed], https://eel.is/c++draft/namespace.unnamed: 이름 없는 namespace 는 그 번역 단위에서 유일한 이름을 가진다.
- Microsoft C++ 컴파일러 오류 C2084, https://learn.microsoft.com/en-us/cpp/error-messages/compiler-errors-1/compiler-error-c2084: function already has a body.
- 작업 확인 2026-11-30(읽기 전용): 한 게임 프로젝트의 테스트 작성 규칙이 이 충돌을 반복 헬퍼를 공용 지원 폴더에 두는 이유로 적고 있다. 그 프로젝트 조사에서 헬퍼 하나가 테스트 파일 29개에, 다른 하나가 5개에 복사돼 있었다. 이 항목을 위해 빌드를 돌리지는 않았다.
