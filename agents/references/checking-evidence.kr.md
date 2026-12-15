# 저장된 검증 근거 확인

기존 작업 요약에 [작업 생명주기](work-lifecycle.kr.md)를 적용한다. 여러 버전이나 독립된 검사가 많은 작업을 인계할 때는 Python 3.9 이상에서 이 도구로 저장한 파일을 검사할 수 있다. 허용된 로컬 입력만 사용한다. 도구가 없으면 동일한 대조를 직접 한다. 일반 작업에는 추가 파일이 필요 없다.

## 작업 전

요청에서 고정 검사 ID를 정한다. 보존 및 통합 검사를 포함해 독립적으로 실패할 수 있는 기대 결과를 분리한다. 결과를 보기 전에 기준을 정한다. 정의와 관찰 결과는 따로 관리한다. 기대 결과, 적용 여부 또는 범위의 변경에는 근거가 필요하다. 삭제된 ID까지 포함해 최종 목록을 최초 요청과 대조한다.

예를 들어 환불을 달러로 표시해야 하고 같은 요청을 다시 전송해도 지급이 한 번만 일어나야 한다고 하자. 검사할 파일들의 루트에 다음을 `requirements.json`으로 저장한다. 각 키는 개별 의무를 나타낸다. 상위 파일, 테스트, 설정 등 관찰 결과를 무효화할 수 있는 모든 입력을 `targets`에 넣는다. 선택 필드인 기획과 설계 메모에는 그 의무를 달성할 방법을 적는다.

```json
{
  "R1.amount": {
    "source": "Refund contract, amount",
    "plan": "Keep ledger cents unchanged",
    "design": "Convert once at the display boundary",
    "check": "Replay a 1200-cent refund and capture the displayed amount",
    "expected": "$12.00",
    "targets": ["contract.txt", "app.py", "replay.py"],
    "proof": "amount.txt"
  },
  "R1.retry": {
    "source": "Refund contract, duplicate delivery",
    "check": "Replay the same event twice and count credits",
    "expected": "credits=1",
    "targets": ["contract.txt", "ledger.py", "replay.py"],
    "proof": "credits.txt"
  }
}
```

## 검사 후

실제 검사를 실행하고 결과를 살펴본다. 관찰한 내용을 간결한 UTF-8 파일로 저장한다. 요구사항 파일이 있는 폴더를 기준으로 그 안의 상대 경로만 쓴다. 검사 시점에 검증한 버전과 그 증빙 파일의 지문을 계산한다. 반환된 값을 `results.json`의 해당 행에 저장한다.

```text
python tools/check_evidence.py requirements.json --snapshot
```

```json
{
  "R1.amount": {"status": "PASS", "observed": "$12.00", "snapshot": "<returned R1.amount value>"},
  "R1.retry": {"status": "BLOCKED", "reason": "The replay service is unavailable"}
}
```

일부 검사에서 증빙을 확보할 수 없는 경우에는 `--snapshot R1.amount`로 완료한 검사만 지정한다. 위 사례는 재시도 검증 전까지 미결이다. 체크아웃에서 아래 명령을 실행한다. 배포 압축을 풀었다면 그 안의 실제 스크립트 경로를 사용한다.

```text
python tools/check_evidence.py requirements.json --results results.json
```

- **PASS**의 기본 조건은 기대 문구, 관찰 문구, 증빙 전체의 앞뒤 공백을 제거한 문구가 정확히 일치하는 것이다. 일치 검사는 각각 전용 출력 파일을 쓴다.
- 정성적 판단은 작업 전에 정의에 `"mode": "review"`를 설정한다. 증빙에서 완전한 한 줄 또는 전문을 `observed`로 인용한다. 관찰이 기준을 충족하는 이유를 `reason`에 설명한다. 판단의 타당성은 검토자가 확인해야 한다.
- **FAIL**과 **BLOCKED**는 사유가 필요하며 완료를 막는다. 실제 불일치 또는 확보할 수 없는 전제 조건과 다음 검사를 밝힌다.
- **N/A**에는 정의의 명시적 `when` 조건, 사유, 일치하는 지문, 해당 조건이 성립하지 않음을 보여 주는 관찰 문구가 필요하다. 적용 여부는 직접 검토한다.

종료 코드 0은 선언한 모든 행이 구조와 내용 검사를 통과했음을 뜻한다. 1은 미결 항목을 ID별로 보고한다. 2는 잘못된 입력 또는 지문 생성 실패다. 원인을 수정하고 영향받은 검사를 다시 실행한 뒤 해당 지문을 갱신한다. 이 사례에서 `app.py`만 바꾸면 금액 검사만 무효가 된다. 공통 명세 변경은 두 검사를 모두 무효화한다.

이 도구는 로컬 파일을 읽으며 검사 설명을 명령으로 실행하지 않는다. 지문은 기록 이후의 변경을 감지한다. 실제 테스트 실행 여부, 누락된 의존성이나 요구사항, 기준 자체의 교체 여부, 판단의 타당성을 보증할 수 없다. 완료를 보고하기 전 원래 근거를 살펴보고 승인된 범위와 대조한다.

## 현재 버전의 실행 기록

신뢰하는 검사에서 UTF-8 표준 출력을 정확히 비교할 때 사용한다. 읽기 전용 검사 도구는 명령을 실행하지 않는다. 별도 실행 도구는 명시적으로 입력한 인자가 필요하며 자체 실행 가능한 Python 스크립트와 컴파일된 Windows 실행 파일을 지원한다. 임시 복사본은 보안 격리 환경이 아니다. 신뢰할 수 없는 코드와 기밀 정보는 사용하지 않는다. 다른 환경에서는 실제 빌드와 실행 기록을 직접 확인한다.

예를 들어 현재 `app.py`, `replay.py` 옆에 다음 객체를 `run-spec.json`으로 저장한다. 스크립트는 해당 앱을 실행하고 금액만 출력해야 한다. 모든 로컬 실행 입력과 검사 파일을 `targets`에 포함한다. 저장된 `proof` 경로 대신 `run`을 사용한다.

    {"amount":{"source":"Refund contract","check":"Display cents as dollars","expected":"$12.00","targets":["app.py","replay.py"],"run":["replay.py","1200"]}}

```text
python tools/run_evidence.py run-spec.json amount --out first.json -- replay.py 1200
python tools/check_evidence.py run-spec.json --results first.json --trusted SHA256
```

SHA256 위치에 실행 도구가 출력하고 원래 도구 실행 기록이나 신뢰하는 CI 출력에 별도로 보존한 지문을 입력한다. 제출된 파일로 신뢰 기준을 다시 계산해서는 안 된다. 실패를 포함한 가장 최근 실행을 사용한다. 원래 기록이 없다면 다시 실행한다. 출력 경로는 새 파일이어야 한다. 기록에는 인자와 콘솔 출력이 포함되므로 민감 정보로 다룬다.

다른 검사를 실행할 때는 `--` 앞에 이전 기록과 지문을 전달하고 새 출력 경로를 지정한다. 실행 도구는 먼저 선행 조건을 확인한다. 이후 실행, `--before` 및 최종 감사에는 합쳐진 기록과 **새 지문**을 사용한다. 선행 검사를 다시 실행하면 후속 실행이 무효화된다. 대조 사례를 선언한 경우 표준 출력에 실제 관찰값 두 개가 모두 있어야 한다. 필요하면 감사에 `--require-control`을 추가한다.

심볼릭 링크나 캐시된 바이트코드 없이 직접 파일을 사용한다. 실행 도구의 종료 코드 0은 선택한 검사 통과, 1은 검사 실패 기록이다. 2는 설정, 시간 초과, 무결성 오류로 미검증으로 본다. 최종 감사는 별도로 수행한다.

실행 도구는 명시한 인자가 정의와 일치하는지 확인하고 선언된 파일을 깨끗한 디렉터리에 복사해 스크립트를 실행한 뒤 입력의 전후 상태를 비교한다. 기록에는 검사, 작업 폴더, 정의, 선행 검사 버전, 파일 지문, 인터프리터, 인자, 실행 ID, 시각, 종료 코드와 출력이 연결된다. 일반 스냅샷으로는 실행 근거를 생성할 수 없다. 지문 기반 감사에서 모든 PASS에는 실행 근거가 필요하다. `run`을 사용하지 않는 기존 파일 검사는 별도로 유지된다.

지문은 출처를 신뢰할 때만 기록의 사후 변경을 검출할 수 있다. 스크립트가 무엇을 불러오는지 살펴본다. 외부 의존성, 절대 경로, 서비스, 캐시된 답, 신뢰할 수 없는 실행 도구와 출력을 꾸며내는 검사는 보장 범위 밖이다. 중요한 환경 변경을 `revision`에 기록하고 다시 실행한다.

## 컴파일된 Windows 실행 파일 검증

Windows CPython과 신뢰할 수 있는 직접 호출 방식의 컴파일러를 사용한다. 독립 실행형 콘솔 EXE가 대상이다. C 또는 C++의 경우 환경이 설정된 개발자 셸의 `cl.exe`나 GCC 또는 Clang 드라이버(`gcc.exe`, `g++.exe`, `clang.exe`, `clang++.exe`)를 사용한다. 독립형 .NET Framework 프로그램에는 `csc.exe`를 사용한다. 예제의 `main.cs`는 입력받은 센트를 달러로 환산해 출력하는 신뢰할 수 있는 코드다.

    {"amount":{"source":"Refund contract","check":"Run current candidate","expected":"$12.00","targets":["main.cs"],"build":["csc.exe","main.cs"],"run":["refund.exe","1200"]}}

프로젝트 루트에 `native.json`으로 저장한다. 프로젝트 소스와 헤더, 관련 설정 파일을 모두 `targets`에 포함한다. `build`에서 컴파일러 뒤에는 직접 컴파일할 소스만 나열한다. 출력은 별도로 지정한다. 기존 체크아웃의 도구가 아래 경로에 있다면 PowerShell에서 다음을 실행한다.

```powershell
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
python tools/run_evidence.py native.json amount --out build.json --build $compiler main.cs -- refund.exe 1200
python tools/check_evidence.py native.json --results build.json --trusted SHA256
```

위와 같이 출력된 지문을 별도로 보존한다. C++에서는 `["cl.exe","main.cpp"]`를 사용하고 대상과 명령의 소스 인자를 `main.cpp`로 변경한다. `$compiler = (Get-Command cl.exe).Source`로 지정한다. 검토한 코드와 컴파일러 경로만 사용한다. 컴파일러는 깨끗한 복사본에서 실행한다. EXE는 **사용자 권한으로 프로젝트 디렉터리에서 실행**되며 파일을 변경할 수 있다. 민감한 정보는 입력하지 않는다.

- 새 빌드는 링크까지 성공해야 한다. 파일이 없다면 프로젝트 루트 아래 이미 존재하는 디렉터리에 요청한 EXE를 만든다. 기존 EXE는 덮어쓰지 않는다. 기존 파일은 새 빌드와 바이트 단위로 일치해야 한다. 컴파일러가 기록하는 시각이나 경로가 달라도 불일치할 수 있다. 이 경우 기존 파일을 보존하고 정의와 명령에 새 출력 이름을 지정해 빌드한다.
- 실행 도구는 EXE의 쓰기와 삭제를 막고 절대 경로로 프로세스를 일시 정지 상태에서 생성한다. Windows에 프로세스 이미지 경로를 질의하고 경로와 SHA-256이 빌드 결과와 일치할 때만 실행한다. 기록에는 컴파일러 식별 정보, 인자, 빌드 출력, 이미지 경로, PID, 종료 코드와 콘솔 출력이 포함된다. 감사 도구는 현재 입력, 보존한 파일과 기록상 연결을 다시 확인한다. 실행 기록은 로컬용이며 절대 경로가 포함될 수 있다.
- 재컴파일 없이 검증한 빌드를 반복하려면 신뢰한 원래 지문과 변경되지 않은 입력을 사용한다. 프로세스를 새로 시작한다. 이후 새 기록과 지문을 사용한다.

```text
python tools/run_evidence.py native.json amount --out again.json --results build.json --trusted SHA256 --reuse-build -- refund.exe 1200
```

검증 범위는 직접 실행한 EXE와 선언한 입력이다. 컴파일러 신뢰성, SDK, 선언에서 빠진 헤더, 링크된 라이브러리, 선언하지 않은 DLL과 플러그인, 선언하지 않은 자식 프로세스, 외부 데이터는 별도로 확인한다. 프로젝트 빌드 시스템이나 다른 플랫폼에서는 실제 빌드 로그, 소스 목록과 지문, 링크된 출력의 지문, 운영체제가 확인한 프로세스 이미지를 보존한다. 근거가 부족한 판단은 보류한다.

## 네이티브 DLL과 플러그인 검증

네이티브 C/C++ DLL을 동적으로 불러오는 신뢰할 수 있는 Windows MSVC 호스트에서 빌드 전 필수 모듈과 함수를 선언한다. 호스트, 컴파일러와 Python의 아키텍처를 일치시킨다. 이 방식에는 모듈 내부의 협조가 필요하다. 실행 지점을 보고하는 코드를 검토한다. 계측하지 않은 모듈의 함수 실행 여부는 이 도구로 입증할 수 없다.

다음 정의를 `plugins.json`으로 저장하고 빈 출력 디렉터리 `plugins`를 미리 만든다.

    {"double":{"source":"Double 21","check":"Call Compute from the plugin","expected":"42","targets":["host.cpp","double.cpp"],"build":["cl.exe","host.cpp"],"modules":{"plugins/double.dll":{"sources":["double.cpp"],"functions":["Compute"]}},"run":["host.exe","plugins/double.dll"]}}

`double.cpp`의 해당 함수 내부에서 필요한 동작을 수행한 다음 실행 확인 지점을 둔다. 실행 도구가 헤더를 제공하고 지문을 확인하므로 `onestep_module.h` 파일 이름은 비워 둔다.

```cpp
#include <onestep_module.h>
extern "C" __declspec(dllexport) int Compute(int n) {
    int result = n * 2;
    ONESTEP_EXECUTED();
    return result;
}
```

`host.cpp`에서 선택적으로 로딩 확인 지점을 사용하면 DLL을 불러오고도 사용하지 않은 경우와 로딩 근거가 없는 경우를 구분할 수 있다.

```cpp
#include <onestep_module.h>
int main(int argc, char **argv) {
    HMODULE m = LoadLibraryA(argv[1]);
    if (!m) return 1;
    ONESTEP_LOADED(m);
    auto compute = (int (*)(int))GetProcAddress(m, "Compute");
    if (!compute) return 2;
    int answer = compute(21);
    FreeLibrary(m);
    printf("%d", answer);
}
```

```powershell
$compiler = (Get-Command cl.exe).Source
python tools/run_evidence.py plugins.json double --out first.json --build $compiler host.cpp --module plugins/double.dll double.cpp -- host.exe plugins/double.dll
python tools/check_evidence.py plugins.json --results first.json --trusted SHA256
```

- 모든 프로젝트 입력을 `targets`에 포함한다. 모듈마다 `--module 출력.dll 소스...`를 지정한다. 모든 빌드가 성공하고 기존 파일이 있으면 그 파일과 일치해야 한다. `--reuse-build`로 재실행할 때는 빌드와 모듈 인자를 생략한다. 도구는 보존한 각 파일을 재검증하고 새 실행 관찰값을 요구한다.
- 실행 중 호스트와 모듈 파일을 잠근다. 확인 지점마다 실행별 통신 경로에 신호를 보내고, 실행 도구가 호스트 프로세스의 실제 모듈 경로를 조회할 때까지 기다린다. 감사에서는 각 모듈의 경로, 파일 지문, PID, 실행별 추적 ID와 모든 필수 함수를 확인한다. 신뢰한 최초 지문과 기대 동작 확인도 필요하다.
- 단순하고 서로 다른 ASCII 함수 이름을 사용한다. 실행 지점에서는 `__func__`를 기록한다. 한 DLL에 같은 이름이 여러 개 있거나 오버로드된 경우 구분하지 못한다. `DllMain`이나 로더 콜백 안에 확인 지점을 넣지 않는다. 해당 위치까지 도달했음을 확인하므로 출력과 실제 효과는 별도로 검증한다.
- 로딩이나 호출 근거가 빠지면 해당 검사와 후속 검사의 통과를 보류한다. 경로가 일치하지 않으면 기록 생성을 중단한다. 선언되지 않은 라이브러리, 엔진 전용 패키지와 미선언 자식 프로세스는 별도로 검증한다. 신뢰할 수 없는 호스트나 조작된 실행 신호를 방어하지는 못한다.

## 관리형 .NET DLL 검증

신뢰할 수 있는 Windows C# 콘솔 소스와 파일로 저장한 어셈블리에 적용한다. 호스트, DLL별 소스와 반드시 호출할 메서드를 선언한다. 로컬 .NET SDK와 대상 팩, 런타임을 갖춘 환경에서는 다음 정의를 `managed.json`에 저장하고 `net10.0`처럼 설치된 프레임워크를 지정한다. 처음에는 새 출력 이름을 사용한다. `SHA256`에는 첫 실행기가 출력한 지문을 넣는다.

    {"double":{"source":"Double 21","check":"Call the integer overload","expected":"42","targets":["host.cs","math.cs"],"build":["dotnet.exe","host.cs"],"modules":{"math.dll":{"sources":["math.cs"],"functions":["Demo.Maths.Double(System.Int32)"]}},"run":["host.exe"],"framework":"net10.0"}}

`math.cs`

```csharp
namespace Demo {
    public static class Maths {
        public static int Double(int n) {
            int result = n * 2;
            OneStepEvidence.Executed();
            return result;
        }
    }
}
```

`host.cs`

```csharp
class Host {
    static void Main() {
        OneStepEvidence.Loaded(typeof(Demo.Maths).Assembly);
        System.Console.WriteLine(Demo.Maths.Double(21));
    }
}
```

```powershell
$compiler = (Get-Command dotnet.exe).Source
python tools/run_evidence.py managed.json double --out first.json --build $compiler host.cs --module math.dll math.cs -- host.exe
python tools/check_evidence.py managed.json --results first.json --trusted SHA256
python tools/run_evidence.py managed.json double --out again.json --results first.json --trusted SHA256 --reuse-build -- host.exe
```

.NET Framework에서는 `framework`를 빼고 `build`를 `["csc.exe","host.cs"]`로 바꾼 뒤 위의 Framework 컴파일러 경로를 사용한다. 두 방식 모두 지문을 확인한 `OneStepEvidence.cs`를 호스트와 각 DLL에 함께 컴파일한다. 이 파일명은 비워 둔다. 모든 소스를 `targets`에 넣고 DLL마다 `--module`을 반복한다. SDK는 로컬 참조와 설치된 팩으로 격리된 프로젝트를 만든다. 앱 시작 시 관리형 진입 DLL도 대조하고 `.deps.json`과 `.runtimeconfig.json`을 보존해 검증한다. 선언한 소스 집합을 대상으로 하며 임의의 프로젝트 설정, NuGet 패키지와 릴리스 최적화는 재현하지 않는다.

- 검사기는 새 빌드의 메타데이터에서 어셈블리 이름과 모듈 버전 ID(MVID)를 읽는다. 실행 중 각 확인 지점은 이번 실행의 전용 채널을 통해 CLR이 보고한 위치, 어셈블리 이름, MVID와 프로세스 ID를 전달한다. 실행기는 검증한 프로세스 및 잠근 빌드 파일의 정보와 SHA-256을 대조한다. 경로가 다른 복사본, 파일 위치 누락, 식별 정보 불일치는 기록 생성을 중단한다.
- 선택 사항인 `Loaded`는 로딩만 기록한다. 확인할 작업을 수행한 직후 해당 메서드 안에서 직접 `Executed()`를 호출한다. 호출 스택에서 메서드를 식별한다. 네임스페이스를 포함한 선언 형식과 메서드 이름 뒤 괄호에 CLR 매개변수 형식 이름을 순서대로 쓰고 공백 없이 쉼표로 구분한다. 매개변수가 없으면 `()`를 쓴다. 서명이 명확한 일반 동기식 비제네릭 메서드에 적용한다.
- 출력이 맞아도 관찰 근거가 없거나 다른 오버로드만 실행했다면 통과를 보류한다. 빌드를 재사용해도 입력과 바이너리를 다시 대조하고 새 실행 근거를 요구한다. 확인 지점의 위치를 검토하고 기능의 효과는 독립적으로 확인한다. 이 방식은 호스트와 계측 코드를 신뢰한다. 계측하지 않은 어셈블리, 메모리 복사본과 미선언 자식 프로세스의 실행은 입증할 수 없다.

## 직접 실행한 자식 프로세스 검증

신뢰할 수 있는 Windows 호스트에서 `children`의 키로 각 자식 EXE 경로를 지정한다. 자식마다 소스, 필수 실행 지점(`entry`)과 필요한 경우 `modules`를 선언한다. 최상위 `modules`는 부모의 검사 대상이다. 같은 DLL을 사용해도 각 프로세스가 자신의 확인 지점에 도달해야 한다.

다음을 `family.json`에 저장하고 앞의 관리형 예제에서 `math.cs`를 가져온다. 부모는 의도적으로 42를 출력하고 자식을 기다리지 않고 종료한다. 자식은 실제 계산 결과를 검사해 종료 코드에 반영한다. 실행 요청을 없애거나 Double 호출 없이 0을 반환하면 통과가 보류돼야 한다.

    {"family":{"source":"Calculation contract","check":"Run Double in worker","expected":"42","targets":["parent.cs","worker.cs","math.cs"],"build":["csc.exe","parent.cs"],"run":["parent.exe"],"children":{"worker.exe":{"sources":["worker.cs"],"entry":"Worker.Main()","modules":{"math.dll":{"sources":["math.cs"],"functions":["Demo.Maths.Double(System.Int32)"]}}}}}}

`parent.cs`

```csharp
class Parent {
    static void Main() {
        var start = new System.Diagnostics.ProcessStartInfo("worker.exe");
        start.UseShellExecute = false;
        System.Diagnostics.Process.Start(start);
        System.Console.WriteLine(42);
    }
}
```

`worker.cs`

```csharp
class Worker {
    static int Main() {
        OneStepEvidence.Executed();
        OneStepEvidence.Loaded(typeof(Demo.Maths).Assembly);
        return Demo.Maths.Double(21) == 42 ? 0 : 1;
    }
}
```

```powershell
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
python tools/run_evidence.py family.json family --out first.json --build $compiler parent.cs --child worker.exe worker.cs --module math.dll math.cs -- parent.exe
python tools/check_evidence.py family.json --results first.json --trusted SHA256
python tools/run_evidence.py family.json family --out again.json --results first.json --trusted SHA256 --reuse-build -- parent.exe
```

- 같은 컴파일러를 사용한다. SDK는 `["dotnet.exe","parent.cs"]`로 바꾸고 `"framework":"net10.0"`을 추가한 뒤 설치된 dotnet 실행 파일을 선택한다. MSVC는 `cl.exe`, C/C++ 소스, `"entry":"main"`을 사용하고 자식의 main 안에 `ONESTEP_EXECUTED();`를 넣는다. DLL은 앞의 네이티브 확인 방식을 사용한다. 모든 소스를 `targets`에 포함한다. 각 자식 EXE에 `--child`를 지정하고 DLL마다 `--module`을 한 번만 지정한다. 공유 DLL의 소스 목록은 동일해야 한다.
- 실행기는 선언한 산출물을 새로 빌드하고 잠근다. 시작 전 일시 중단한 부모를 전용 Windows 작업 개체에 할당한다. 자식은 환경 변수를 상속해야 한다. 확인 지점에서 실행기는 작업 개체 소속, 직계 부모, 실행 중인 EXE 경로와 지문을 확인한다. 실행별 기록에 자식 PID와 실행 지점, DLL 관찰 결과를 남긴다. SDK 자식은 관리형 진입 DLL 및 런타임 파일도 대조한다.
- 부모가 먼저 종료돼도 전체 프로세스의 종료를 기다린다. 자식의 종료 코드가 0이 아니면 실패한다. 실행 근거가 부족하면 완료와 후속 검사를 보류한다. 시간 초과나 실행 파일 불일치는 기록 생성을 중단한다. 재사용하더라도 기존에 보관한 신뢰 지문, 변경되지 않은 파일과 각 프로세스의 새 실행 근거가 필요하다.
- 기본적으로 각 자식은 정확히 한 번 실행해야 한다. 다른 구성은 아래의 반복 실행 및 하위 프로세스 검증을 참고한다. 외부 실행기, 혼합 도구와 계측하지 않은 코드는 별도 검증한다. 입력과 효과는 독립적으로 검증한다.

## 반복 실행 및 하위 프로세스 검증

실행 파일마다 **실제 부모 프로세스 하나당** 필요한 실행 횟수를 양의 정수 `count`로 지정한다. 생략하면 한 번이다. 손자는 실행 주체인 자식의 `children` 안에 넣는다. 더 깊은 단계도 같은 방식으로 선언한다. 전체 트리에서 서로 다른 출력 경로마다 `--child` 또는 `--module`을 한 번만 지정한다. 같은 경로는 소스 목록도 같아야 한다. 모든 프로세스가 자기 실행 지점과 해당 역할에 선언한 DLL 호출을 각각 입증해야 한다.

새 폴더에 정의를 `tree.json`으로 저장하고 관리형 예제의 `math.cs`를 사용한다. 자식 두 개가 각각 손자를 두 개 실행한다. 하위 프로세스 여섯 개 모두 Double을 호출해야 한다. 부모는 실행이 누락돼도 같은 42를 출력한다.

    {"family":{
      "source":"Calculation contract", "check":"Run Double in every worker and leaf", "expected":"42",
      "targets":["parent.cs","worker.cs","leaf.cs","math.cs"],
      "build":["csc.exe","parent.cs"], "run":["parent.exe"],
      "children":{
        "worker.exe":{
          "sources":["worker.cs"], "entry":"Worker.Main()", "count":2,
          "modules":{"math.dll":{"sources":["math.cs"],"functions":["Demo.Maths.Double(System.Int32)"]}},
          "children":{
            "leaf.exe":{
              "sources":["leaf.cs"], "entry":"Leaf.Main()", "count":2,
              "modules":{"math.dll":{"sources":["math.cs"],"functions":["Demo.Maths.Double(System.Int32)"]}}
            }
          }
        }
      }
    }}

`parent.cs`

```csharp
class Parent {
    static void Main() {
        for (int i = 0; i < 2; i++) {
            var start = new System.Diagnostics.ProcessStartInfo("worker.exe", i.ToString());
            start.UseShellExecute = false;
            System.Diagnostics.Process.Start(start);
        }
        System.Console.WriteLine(42);
    }
}
```

`worker.cs`

```csharp
class Worker {
    static int Main() {
        string id = System.Environment.GetCommandLineArgs()[1];
        for (int i = 0; i < 2; i++) {
            var start = new System.Diagnostics.ProcessStartInfo("leaf.exe", id + " " + i);
            start.UseShellExecute = false;
            System.Diagnostics.Process.Start(start);
        }
        OneStepEvidence.Executed();
        return Demo.Maths.Double(21) == 42 ? 0 : 1;
    }
}
```

`leaf.cs`

```csharp
class Leaf {
    static int Main() {
        OneStepEvidence.Executed();
        OneStepEvidence.Loaded(typeof(Demo.Maths).Assembly);
        return Demo.Maths.Double(21) == 42 ? 0 : 1;
    }
}
```

```powershell
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
python tools/run_evidence.py tree.json family --out tree-run.json --build $compiler parent.cs --child worker.exe worker.cs --child leaf.exe leaf.cs --module math.dll math.cs -- parent.exe
python tools/check_evidence.py tree.json --results tree-run.json --trusted SHA256
python tools/run_evidence.py tree.json family --out tree-again.json --results tree-run.json --trusted SHA256 --reuse-build -- parent.exe
```

- 횟수, work 또는 tasks 계약, 하위 단계가 지정되면 `execution.children`은 이번 실행의 PID를 키로 사용한다. 기록에는 EXE, 실제 부모 PID, 실행 이미지, 실행 지점과 모듈 관찰 결과, 종료 코드가 남는다. 횟수와 동적 작업이 없는 단일 단계 선언은 기존 EXE 키를 유지한다. 빌드는 출력 경로별로 기록한다.
- 전체 작업이 종료된 뒤 검증한 최상위 프로세스에서 실제 부모 관계를 따라 대조한다. 관찰 순서에는 의존하지 않는다. 각 부모에 손자 둘이 필요한 경우 한쪽에 셋, 다른 쪽에 하나가 있으면 통과하지 못한다. 미선언 분기, 실행 근거 누락, 연결이 끊기거나 일관성이 없는 기록도 완료를 차단한다.
- 순차 실행과 동시 실행 모두 횟수를 확인한다. 한 프로세스의 DLL 호출로 다른 프로세스의 조건을 충족할 수 없다. 실행 중 작업 선택과 개별 결과는 아래의 동적 작업 검증을 참고한다.

## 동적 작업 검증

손자를 포함한 각 하위 프로세스에 `count` 대신 `work`를 사용할 수 있다. 가능한 작업과 독립적인 기대값을 실행 전에 정의한다. 실제 부모마다 다른 작업 집합을 선택할 수 있다. 작업 ID 하나는 같은 부모 아래 해당 EXE의 실행 한 건을 식별한다. 같은 입력을 반복해도 ID는 구분한다. 범위를 생략하면 모든 작업이 필요하다. 일부만 실행할 수 있다면 최소 횟수 `min`을 지정한다. 최대 횟수 `max`의 기본값은 전체 작업 수다. 필수 ID는 `required`로 지정한다. 작업이 없는 실행을 허용하려면 최소 횟수를 0으로 명시하고 필수 ID를 두지 않는다.

새 폴더에 정의를 `jobs.json`으로 저장하고 관리형 예제의 `math.cs`를 사용한다. 예제에서 A와 B는 필수다. 스케줄러는 환경 변수 `EXTRA_JOB`이 1이면 C도 실행한다. 환경 변수가 없는 상태로 한 번 실행하고 값을 1로 바꿔 첫 기록의 지문과 `--reuse-build`로 다시 실행한다. 각 기록은 해당 실행의 지문으로 감사한다.

    {"family":{
      "source":"Calculation contract", "check":"Double each scheduled value", "expected":"OK",
      "targets":["parent.cs","worker.cs","math.cs"],
      "build":["csc.exe","parent.cs"], "run":["parent.exe"],
      "children":{"worker.exe":{
        "sources":["worker.cs"], "entry":"Worker.Main()",
        "modules":{"math.dll":{"sources":["math.cs"],"functions":["Demo.Maths.Double(System.Int32)"]}},
        "work":{"min":2,"required":["A","B"],"cases":{
          "A":{"args":["21","north lane",""],"expected":"42"},
          "B":{"args":["32","south"],"expected":"64"},
          "C":{"args":["9"],"expected":"18"}
        }}
      }}
    }}

`parent.cs`

```csharp
class Parent {
    static void Start(string id, string args) {
        OneStepEvidence.Dispatch("worker.exe", id);
        var start = new System.Diagnostics.ProcessStartInfo("worker.exe", id + " " + args);
        start.UseShellExecute = false;
        System.Diagnostics.Process.Start(start);
    }
    static void Main() {
        Start("A", "21 \"north lane\" \"\"");
        Start("B", "32 south");
        if (System.Environment.GetEnvironmentVariable("EXTRA_JOB") == "1")
            Start("C", "9");
        System.Console.WriteLine("OK");
    }
}
```

`worker.cs`

```csharp
class Worker {
    static void Main() {
        OneStepEvidence.Begin();
        OneStepEvidence.Executed();
        string[] argv = System.Environment.GetCommandLineArgs();
        int answer = Demo.Maths.Double(int.Parse(argv[2]));
        OneStepEvidence.Result(answer.ToString(System.Globalization.CultureInfo.InvariantCulture));
    }
}
```

```powershell
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
python tools/run_evidence.py jobs.json family --out jobs-run.json --build $compiler parent.cs --child worker.exe worker.cs --module math.dll math.cs -- parent.exe
python tools/check_evidence.py jobs.json --results jobs-run.json --trusted SHA256 --show-work
```

1. 부모는 프로세스를 실행하기 직전에 작업 배정을 등록한다. 실행 파일 뒤 첫 인수로 작업 ID를 전달한다. 작업자는 진입 시 `Begin()`으로 런타임이 받은 인수 배열을 기록한다. ID 뒤의 인수는 순서, 공백, 대소문자, 빈 문자열까지 `args`와 일치해야 한다.
2. EXE와 DLL 실행 지점 확인은 유지한다. 마지막 확인 지점에서 실제 계산값이나 생성한 산출물의 지문으로 `Result(text)`를 한 번 호출한다. 해당 작업의 `expected`와 문자열을 정확히 비교한다. MSVC에서는 와이드 문자열을 사용하여 `ONESTEP_DISPATCH(L"worker.exe", id)`, `wmain` 안의 `ONESTEP_BEGIN()`, `ONESTEP_RESULT(value)`를 호출한다.
3. 실행기는 이번 실행의 `work_events`에 순서대로 기록한다. 감사 도구는 실제 부모 PID와 실행 파일을 기준으로 배정을 대조하고 작업자 PID로 실행 인수와 결과를 연결한다. 완료 순서에는 의존하지 않는다. 누락, 중복, 사후 배정, 무관한 근거가 있으면 통과하지 못한다. 실제 인수나 결과가 기대와 다르면 실패한다. `--show-work`로 검증을 통과한 작업의 부모와 작업자 PID, 인수와 결과를 확인한다.

스케줄러와 결과 기록 위치를 검토한다. 이 방식은 신뢰할 수 있는 계측 코드와 프로세스당 한 작업, 사전에 정한 작업 후보를 전제로 한다. 선택 작업 자체를 올바르게 골랐는지와 별도의 업무 효과는 따로 검증한다. 기록과 보고서에는 인수와 출력이 포함될 수 있으므로 민감하지 않은 테스트 데이터를 사용한다.

## 실행 중 생성된 작업 유형과 프로세스당 여러 작업 검증

컴파일 검사 최상위에 `tasks`를 추가한다. 스케줄러가 실행 중 새 작업 ID나 유형을 만들거나 작업자 하나가 여러 메시지를 처리하는 경우에 사용한다. 단독 EXE나 선언된 Windows 프로세스 트리에서 동작한다. 자식 선언은 계속 프로세스 수와 DLL 검사를 담당한다. 기존 `work`로는 선택한 사례별 실행 한 건을 독립적으로 확인할 수 있다.

각 작업 ID는 한 실행 전체에서 고유해야 한다. 처리 전에 대상 EXE, 유형과 입력을 함께 등록한다. 작업자는 시작 시 실제 받은 유형과 입력을 기록하고 완료 시 계산한 값을 보고한다. 여러 작업을 겹쳐 수행하거나 다른 순서로 끝내도 된다. 한 프로세스가 자신에게 작업을 등록하거나 직계 자식에게 배정할 수 있다. 각 작업의 시작과 완료는 같은 작업자 PID에서 발생해야 한다. 입력과 값은 NUL 문자가 없는 일반 텍스트나 일관되게 직렬화한 JSON으로 전달한다.

새 폴더에 다음 정의를 `tasks.json`으로 저장한다. 입력 21에서 `scale/3`과 `scale/4`라는 유형이 생성되고 두 번째 작업이 먼저 끝난다. 별도 기준 구현은 덧셈으로 기대값 63과 88을 계산한다.

    {"batch":{
      "source":"Scale positive integers", "check":"Check every generated scale operation",
      "expected":"OK", "targets":["batch.cs","reference.py"],
      "build":["csc.exe","batch.cs"], "run":["batch.exe","21"],
      "tasks":{"oracle":"reference.py","min":2,"required":["first","second"]}
    }}

`batch.cs`

```csharp
class Batch {
    static void Main(string[] args) {
        int n = int.Parse(args[0]);
        int factor = n % 5 + 2;
        string type = "scale/" + factor;
        OneStepEvidence.QueueTask("batch.exe", "first", type, args[0]);
        OneStepEvidence.BeginTask("first", type, args[0]);
        int a = n * factor;

        string next = "scale/" + (factor + 1);
        string input = (n + 1).ToString();
        OneStepEvidence.QueueTask("batch.exe", "second", next, input);
        OneStepEvidence.BeginTask("second", next, input);
        int b = (n + 1) * (factor + 1);
        OneStepEvidence.FinishTask("second", b.ToString());
        OneStepEvidence.FinishTask("first", a.ToString());
        System.Console.WriteLine("OK");
    }
}
```

`reference.py`

```python
import json, re, sys

def expected(task):
    match = re.fullmatch(r"scale/([1-9][0-9]?)", task["type"])
    if not match or not re.fullmatch(r"[1-9][0-9]*", task["input"]):
        return None
    return str(sum([int(task["input"])] * int(match[1])))

requests = json.load(sys.stdin)
print(json.dumps({key: expected(task) for key, task in requests.items()}))
```

```powershell
$compiler = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
python tools/run_evidence.py tasks.json batch --out batch.json --oracle reference.py --build $compiler batch.cs -- batch.exe 21
python tools/check_evidence.py tasks.json --results batch.json --trusted SHA256 --show-work
python tools/run_evidence.py tasks.json batch --out repeat.json --results batch.json --trusted SHA256 --oracle reference.py --reuse-build -- batch.exe 21
```

- 검토한 독립 Python 기준 프로그램을 `targets`에 넣고 각 실행마다 `--oracle`로 직접 지정한다. 이 프로그램은 새 디렉터리에서 사용자의 권한으로 실행된다. 표준 입력에는 작업 ID별 유형과 입력만 담은 JSON 객체가 전달된다. 표준 출력에는 ID마다 기대 문자열 하나를 담은 JSON 객체를 반환한다. 지원하지 않는 유형은 JSON null로 반환한다. 작업자의 결과를 복사하거나 전달된 입력을 코드로 실행하지 않는다.
- 기본 최소 작업 수는 하나다. `min`, `max`, 필수 ID 목록 `required`로 범위를 정할 수 있다. 누락, 중복, 미배정이나 미지원 작업은 완료를 보류한다. 실제 받은 입력이나 결과가 기대와 다르면 실패한다. 실행마다 새 신뢰 지문을 사용한다. 읽기 전용 감사는 기준 프로그램을 실행하지 않고 기록된 기대값, 입력 지문, 기준 소스와 실행 식별 정보를 대조한다.
- SDK도 같은 C# 메서드를 사용한다. MSVC는 와이드 문자열과 `ONESTEP_QUEUE_TASK(exe, id, type, input)`, `wmain` 프로세스의 `ONESTEP_BEGIN_TASK(id, type, input)`, `ONESTEP_FINISH_TASK(id, value)`를 사용한다. 기존 진입 지점 및 모듈 검사는 유지한다. `work`도 사용하면 최종 프로세스 결과를 기록하기 전에 모든 작업을 끝낸다.
- 스케줄러, 계측 위치와 기준 구현을 독립적으로 검토한다. 관찰 프로그램이 없으면 보고된 작업만 확인할 수 있다. 민감하지 않은 테스트 데이터를 사용한다.

## 미보고 작업과 외부 부수 효과 확인

`tools/observe_files.py`를 `tasks.json` 옆에 복사한다. `tasks`에 `"observer":"observe_files.py"`를 추가하고 `targets`에 `"observe_files.py"`와 `"queue.json"`을 넣는다. 다음 독립 배정 목록을 `queue.json`에 저장한다.

    {"first":{"exe":"batch.exe","type":"scale/3","input":"21","effects":{"out:first":{"result":true}}},
     "second":{"exe":"batch.exe","type":"scale/4","input":"22","effects":{"out:second":{"result":true}}}}

앞 예제의 OK 출력 직전에 다음 쓰기를 넣는다. 미보고 작업을 시험하려면 `second`의 계산과 쓰기는 유지하고 OneStep 호출 세 개만 생략한다.

```csharp
        string dir = System.IO.Path.Combine("outbox", System.Environment.GetEnvironmentVariable("ONESTEP_TRACE"));
        System.IO.Directory.CreateDirectory(dir);
        string suffix = "." + System.Diagnostics.Process.GetCurrentProcess().Id + ".txt";
        System.IO.File.WriteAllText(System.IO.Path.Combine(dir, "first" + suffix), type + "\n" + args[0] + "\n" + a);
        System.IO.File.WriteAllText(System.IO.Path.Combine(dir, "second" + suffix), next + "\n" + input + "\n" + b);
```

```powershell
python tools/run_evidence.py tasks.json batch --out files.json --oracle reference.py --observer observe_files.py --build $compiler batch.cs -- batch.exe 21
python tools/check_evidence.py tasks.json --results files.json --trusted SHA256 --show-work
```

재실행(`--reuse-build`)을 포함해 매번 검토한 관찰 프로그램을 지정한다. 실행기는 지문을 확인한 복사본을 프로그램 시작 전과 모든 하위 프로세스 종료 후 사용자 권한으로 실행한다. 읽기 전용 감사는 저장된 관찰 내용과 연결을 확인한다. 두 스크립트를 다시 실행하거나 현재 외부 상태를 조회하지 않는다. 실행기의 결과 지문은 별도 보관한다.

- 실제 작업 대기열과 대상 시스템을 읽기 전용으로 조회한다. 표준 입력 JSON에는 `root`, `phase`(before 또는 after), `trace_id`만 들어온다. 같은 단계와 추적 ID, 위 형식의 `tasks`, 대상별 실제 문자열을 담은 `state`(없는 대상은 키 생략), 이번 실행에서 확정된 작업 목록 `commits`를 JSON 객체로 반환한다. 개별 기록 예시는 `{"id":"second","pid":123,"trace_id":"…","type":"scale/4","input":"22","result":"88","targets":["out:second"]}`이다. 대상 프로그램은 `ONESTEP_TRACE`에서 실행 ID를 얻는다. 전송 시도와 실제 반영을 구분하고 비동기 시스템은 제한 시간 안에 일관된 조회가 가능할 때까지 기다린다.
- 실행 전 배정을 보존하고 작업자가 보고하지 않은 신규 작업까지 독립 스케줄러에서 조회한다. 작업마다 검증한 프로세스 및 기준 결과와 연결된 반영 기록 한 건이 필요하다. 부분 보고, 누락, 추가 작업과 이전 실행 기록은 통과하지 못한다. 결과에서 `observer-only`와 `probe+observer`를 구분하고 각 변화를 표시한다. 미보고 작업의 생성자나 시작 지점은 추정하지 않는다.
- 실행마다 대상 하나는 한 작업에만 배정한다. 실제 변화가 있고 최종 값이 지정한 문자열 또는 검증된 결과(`{"result":true}`)와 일치해야 한다. 삭제는 null이다. 미배정 변경과 같은 값은 통과하지 못한다. 반복 쓰기에는 서로 다른 영속 이벤트 ID를 사용한다. 별도 완료 기록이 있고 변경할 상태가 없는 작업만 효과 목록을 비워 둔다.
- 격리된 테스트 대상을 관찰한다. 예제는 `outbox/<trace_id>` 아래 실제 파일을 읽고 파일명의 PID를 신뢰한다. 작성자 신원 보증이 필요하면 수신 측에서 인증한 정보를 사용한다. 모든 근거에서 빠진 작업, 두 관찰 사이에 사라진 변화, 작업별 DLL 호출이나 관찰 범위 밖의 효과는 확인할 수 없다.

## Windows가 확인한 발신자와 수신 결과 연결

프로그램이 실제 결과를 로컬 테스트 수신기로 전달할 수 있을 때 사용한다. 원래의 `batch.cs`와 `tasks.json`에서 시작한다. 앞 예제의 `queue.json`을 `targets`에 추가하고 `tasks.receiver`를 `"queue.json"`으로 지정한다. `tasks.observer`는 생략한다. 작업 계측을 유지하고 OK를 출력하기 전에 각 계산 결과를 한 번씩 보낸다.

```csharp
if (!OneStepEvidence.CommitTask("first", type, args[0], a.ToString()) ||
    !OneStepEvidence.CommitTask("second", next, input, b.ToString()))
    throw new System.IO.IOException("Delivery rejected");
```

```powershell
python tools/run_evidence.py tasks.json batch --out delivery.json --oracle reference.py --receiver queue.json --build $compiler batch.cs -- batch.exe 21
python tools/check_evidence.py tasks.json --results delivery.json --trusted SHA256 --show-work
```

- 새 실행과 `--reuse-build` 모두 `--receiver queue.json`을 지정한다. 네이티브에서는 `ONESTEP_COMMIT_TASK(L"first", type, argv[1], a)`와 두 번째 결과 전송의 반환값을 확인한다. 자식은 기존 진입 지점 검사를 먼저 통과해야 한다. 고정 배정 목록에서 각 작업에 `out:<id>` 결과 하나를 둔다. 요청은 UTF-16 기준 64 KiB 이내로 제한한다.
- 실행마다 로컬 명명된 파이프를 연다. 연결마다 PID를 제외한 네 필드를 보낸다. 수신기는 [GetNamedPipeClientProcessId](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getnamedpipeclientprocessid)로 조회한 프로세스의 활성 핸들과 실행 그룹을 확인하고 실행 파일, ID, 유형과 입력을 배정과 비교한다. 결과와 OS가 확인한 PID를 `received-<trace_id>.jsonl`에 기록하고 디스크에 반영한 후 응답한다. 미등록 프로세스 접속 시 실행을 중단한다. 프로그램이 실패 응답을 무시해도 거부된 쓰기나 중복 전송이 있으면 통과하지 못한다.
- 요구사항 파일 옆에 JSONL을 보관한다. 감사 시 배정 목록과 저장 바이트, 신뢰한 결과 지문을 재검증한다. 작업별로 `writer.client_pid`, 수신기 `receiver_pid`, 확인 방법, 파일명과 지문을 표시한다. 같은 실행 파일도 보고한 작업 PID와 실제 발신자가 일치해야 한다. 수신 확인은 저장만 보증한다. 결과의 정확성은 기준 계산과 최종 감사로 판단한다.
- OS는 연결을 연 프로세스를 식별하며 파일은 수신기가 작성한다. 임의 파일 직접 쓰기, 사용자 계정, 다른 프로세스에 넘긴 파이프 핸들이나 후속 외부 시스템은 인증하지 않는다. 신뢰하는 격리된 테스트 프로그램과 데이터를 사용한다. 계측 코드 변경 후에는 기존 바이너리를 다시 빌드해야 한다.

## 수신 이후 업무 처리 확인

전송 성공만으로 후속 업무의 완료 여부를 알 수 없다. 둘 다 검증하려면 Windows 수신기 예제에서 시작한다. `tasks`에 `"processing":{"handler":"settle.py","contract":"effects.json"}`을 추가하고 두 파일을 모두 `targets`에 넣는다. 새 빌드와 빌드 재사용 모두 `--handler settle.py`를 명시한다. 수신기만 쓰는 기존 검사는 이전 범위를 유지한다.

다음 독립 상태 규칙을 `effects.json`에 저장한다. 작업별로 하나 이상의 키가 필요하고 다른 작업과 키를 공유할 수 없다. 값은 정확한 문자열이며 null은 해당 행이 없음을 뜻한다. 각 변경은 한 번씩 일어나야 한다.

    {"first":{"balance:first":{"before":"10","after":"73"},"pending:first":{"before":"21","after":null},"posted:first":{"before":null,"after":"63"}},
     "second":{"balance:second":{"before":"20","after":"108"},"pending:second":{"before":"22","after":null},"posted:second":{"before":null,"after":"88"}}}

다음 예제 코드를 검토한 후 `settle.py`로 저장한다. 계정 잔액을 늘리고 대기 항목을 지운 뒤 금액을 기록한다.

```python
def apply(db, receipt):
    key = receipt["id"]
    amount = int(receipt["result"])
    db.execute("UPDATE state SET value = value + ? WHERE name = ?", (amount, "balance:" + key))
    db.execute("DELETE FROM state WHERE name = ?", ("pending:" + key,))
    db.execute("INSERT INTO state VALUES (?, ?)", ("posted:" + key, str(amount)))
    return True
```

```powershell
python tools/run_evidence.py tasks.json batch --out settled.json --oracle reference.py --receiver queue.json --handler settle.py --build $compiler batch.cs -- batch.exe 21
python tools/check_evidence.py tasks.json --results settled.json --trusted SHA256 --show-work
```

- 수신 검증을 통과하고 독립 기준과도 일치한 결과만 처리한다. 수신 순서대로 별도의 Python 프로세스에서 SQLite 연결과 수신 기록 한 건을 처리 함수에 전달한다. 수신 기록에는 OS가 확인한 발신 PID, 추적 ID, 작업 ID, 유형, 입력, 결과, 대상이 포함된다. 신뢰할 수 있는 독립 코드와 민감하지 않은 데이터를 사용한다. 사용자 권한으로 기본 인터프리터와 표준 라이브러리를 사용한다.
- 실행마다 `processed-<trace_id>.sqlite3`에 선언한 초기값을 넣는다. `apply(db, receipt)`는 `state(name, value)`만 변경한 뒤 승인 시 Python `True`를 반환한다. 트랜잭션은 호스트가 관리한다. 예외나 승인 거절 시 해당 작업을 롤백한다. 호스트는 업무 데이터와 처리 기록을 함께 커밋한다. 처리 기록은 실행, 수신 데이터, 처리 코드, 처리 PID와 실제 변경을 연결한다.
- 호출마다 독립 연결로 DB를 다시 읽는다. 처리 함수가 성공을 반환해도 누락, 중복, 추가 쓰기 또는 잘못된 값은 실패한다. 첫 실패에서 다음 처리를 중단한다. 부분 반영이 커밋됐거나 성공 응답이 유실됐다면 저장된 행이 남을 수 있다. 복구 전 실패 기록과 DB를 점검한다. 자동 재시도와 일괄 롤백은 없다.
- 수신 JSONL과 SQLite 파일을 함께 보관한다. 읽기 전용 감사는 재실행 없이 입력, 파일 지문, 처리 기록과 최종 상태를 검증한다. 작업별로 검증된 변경은 `--show-work`에서 확인한다. 이 방식은 격리된 SQLite 대상을 확인한다. 다른 서비스의 반영 여부와 마지막 관찰 이후의 장기 보존은 확인하지 않는다.

## 완료한 작업을 반복하지 않고 누락된 변경 복구

SQLite 업무 처리가 실패하거나 제한 시간을 넘기면 신뢰한 결과, JSONL, DB와 원본 입력을 보관한다. 복구할 때 실행 파일을 다시 실행하거나 `--reuse-build`를 사용하면 새 전송이 시작된다. 이전 호스트가 실패한 시점의 DB 지문을 남기지 않았다면 복구할 수 없다.

부분 커밋에 대비해 첫 실행 전에 검토한 처리 코드에 `resume(db, receipt, pending)`을 정의한다. 튜플에는 미반영 대상 이름만 들어 있다. 수신 기록과 계정 상태에서 실제 변경을 계산한다. 다음 예제를 앞서 정의한 `apply`와 함께 사용한다.

```python
def resume(db, receipt, pending):
    key = receipt["id"]
    amount = int(receipt["result"])
    if "balance:" + key in pending:
        db.execute("UPDATE state SET value=value+? WHERE name=?", (amount, "balance:" + key))
    if "pending:" + key in pending:
        db.execute("DELETE FROM state WHERE name=?", ("pending:" + key,))
    if "posted:" + key in pending:
        db.execute("INSERT INTO state VALUES (?,?)", ("posted:" + key, str(amount)))
    return True
```

처리가 실패하고 신뢰할 수 있는 실행 결과 지문을 확보하면 복구를 한 번 명시적으로 요청한다.

```powershell
python tools/recover_evidence.py tasks.json batch --results settled.json --trusted ORIGINAL_SHA256 --handler settle.py --out recovered.json
python tools/check_evidence.py tasks.json --results recovered.json --trusted RECOVERED_SHA256 --show-work
```

- 선행 조건, 현재 소스, 바이너리, 수신 출력, 독립 계산 근거, DB 지문과 원장을 다시 검증한다. 원래의 추적 ID와 시도 내역은 유지한다. 처리 코드, 입력과 규칙이 일치해야 한다. 미배정, 충돌 또는 중복 쓰기는 조사해야 한다.
- 작업별 복구 결정을 표시한다. `skip`은 완료한 작업을 보존한다. `confirm`은 커밋된 변경을 모두 검증한 후 유실된 응답을 확인한다. `resume`은 부분 커밋의 나머지를 복구 함수로 처리한다. `retry`는 롤백된 작업에 복구 함수를 쓰고, 없으면 `apply`를 쓴다. `start`는 아직 시도하지 않은 작업을 `apply`로 처리한다.
- 미반영 작업을 한 SQLite 쓰기 트랜잭션으로 묶고 쓰기 잠금 상태에서 실패 당시의 DB를 다시 확인한다. 누락, 추가 또는 중복 쓰기가 있으면 복구 전체를 롤백하고 이전 커밋을 보존한다. 최종 상태와 두 원장을 다시 확인해야 완료된다. 최신 성공 결과로 다시 검사해도 쓰기가 발생하지 않는다. 변경된 DB에 이전 지문으로 쓰기를 승인할 수 없다.
- 각 결과와 지문을 보관한다. 복구 실패를 진단한 뒤 최신 실패 지문으로 명시적으로 재시도할 수 있다. DB가 바뀌었는데 일치하는 신뢰된 결과가 없으면 중단하고 별도로 대조한다. 제공된 연결의 SQLite 변경만 보호한다. 다른 부수 효과를 일으키는 처리 코드는 사용하지 않는다.

## 검증 근거가 실패를 구별하는지 확인

결과를 사용하기 전 관찰값을 얻은 방법을 확인한다. 고정 응답이 우연히 맞을 수도 있고, 같은 계산끼리 비교하면 양쪽이 모두 틀려도 통과할 수 있다. 입증이 부족한 항목은 미해결로 남긴다. 확인된 불일치는 FAIL로 기록한다.

고정 응답에 취약한 정확 일치 검사에는 근거 수집 **전**에 대조 사례를 정의한다. 예를 들어 위 금액 정의에 아래 항목을 추가한다.

    "control": {"case": "Replay a 1250-cent refund", "expected": "$12.50"}

같은 버전에서 두 입력을 동일한 경로로 실행한다. 실제 출력 두 개를 기존 근거 파일인 `amount.txt`에 UTF-8 JSON 객체 하나로 저장한다.

    {"primary": "$12.00", "control": "$12.50"}

PASS 행의 `observed`에는 기본 관찰값을 유지한다. 평소와 같이 새 스냅샷을 기록한다. 선언한 대조 사례는 PASS 판정에서 항상 확인한다. 두 문자열이 독립적으로 정한 각 기대값과 정확히 일치해야 한다. 키 누락, 중복, 추가, 같은 기대값, 고정 응답은 통과할 수 없다. 정의나 두 관찰값 중 하나라도 바뀌면 후속 스냅샷이 무효가 된다.

모든 정확 일치 검사에 대조 사례가 필요하다면 준비 상태 조회와 최종 검사 **양쪽 모두**에 `--require-control`을 추가한다.

```text
python tools/check_evidence.py requirements.json --results results.json --before I --require-control
python tools/check_evidence.py requirements.json --results results.json --require-control
```

이 옵션은 선행 검사를 포함해 평가하는 모든 PASS에 대조 사례를 요구한다. 준비 상태 조회는 여전히 선행 항목에 한한다. 검토 모드의 PASS는 이 옵션을 충족하지 못한다. N/A는 해당 없음의 근거가 계속 필요하다. 이 옵션 없이 대조 사례를 선언하지 않은 기존 정의를 사용하면 원래의 비교 방식을 유지한다. 정성적 판단이나 출력이 일정해야 하는 작업에서는 적절한 반례나 독립적인 관찰 결과를 직접 평가한다.

도구는 제출된 값을 비교한다. 값의 진위, 실제 입력 변경, 실 시스템 실행 여부는 입증할 수 없다. 승인 전에 출처와 실행 기록을 확인한다.

## 선행 결과에 의존하는 검사 시작 전

아래와 같이 필수 선행 검사를 `depends_on`으로 선언한다. 예를 들어 I가 A를 필요로 하고 A가 D를 필요로 하면 I를 시작하기 직전에 준비 상태를 확인한다.

```text
python tools/check_evidence.py requirements.json --results results.json --before I
```

- 종료 코드 0과 `"ready": true`는 선언된 모든 선행 검사에 유효한 통과 근거가 있음을 뜻한다. I를 시작하기 전에 근거와 검토자의 판단을 확인한다. 선행 검사가 없는 경우에도 준비 상태는 참이다. I 자체의 결과나 전체 완료 여부는 따로 판정한다.
- 종료 코드 1과 `"ready": false`이면 `issues`에서 미충족 선행 조건을 확인한다. I를 시작하지 않는다. 가장 앞선 미충족 항목부터 해결하고 재검증한 뒤 준비 상태를 다시 확인한다. 종료 코드 2는 잘못된 입력을 나타낸다. 해당 작업을 멈추고 입력을 바로잡는다.
- 적용 대상 검사 한 건씩 실행 전에 확인한다. 도구는 그 검사의 직간접 선행 항목에 한해 근거 파일을 읽는다. 다른 항목의 실패가 이 선행 항목을 원인으로 지목해 다시 열었다면 진행을 막는다. 무관한 항목의 결과 누락은 I를 막지 않는다. 아직 아무 검사도 실행하지 않았다면 빈 결과 객체 `{}`로 시작한다.

독립적인 검사는 병렬로 실행한다. 스냅샷, 예정 순서 또는 과거 I의 통과 결과를 진행 허가로 사용하지 않는다. 선행 판정 전에 실행했다면 출력을 진단용으로 보존하고 결과는 미해결로 표시한다. 선행 검사 통과 후 다시 실행한다. 완료 판단은 `--before` 없이 전체 검사를 다시 수행한다. 준비 상태 조회는 현재 시점의 저장 근거를 확인한다. 명령 예약, 입력 잠금, 실행 순서 강제는 지원하지 않는다.

## 검사 실패 후 복구

[실패 시 복귀 단계](work-lifecycle.kr.md)를 따른다. 정의의 `depends_on`에 필수 선행 검사 ID를 직접 연결한다. 구현 A가 설계 D를, 통합 I가 A를 필요로 한다면 A에 `"depends_on": ["D"]`, I에 `"depends_on": ["A"]`를 넣는다. ID는 한 번씩만 선언한다. 미등록, 중복, 순환 의존은 오류다. 적용되는 검사에는 적용되는 선행 검사가 필요하다. 일부 스냅샷만 요청하면 선택한 검사와 선행 검사를 읽는다.

실패 결과에 불일치를 기록한다. 원인이 직간접 선행 검사에 있다는 근거가 있을 때만 `origin`을 추가한다. 해당 항목 자체의 결함이면 생략한다. 다음은 통합 I에서 보고하는 예다.

    {"status":"FAIL","reason":"I shows $1200 instead of $12. A follows D's raw cents rule.","cause":"design","origin":"D"}

원인은 `scope`(1), `requirements`(2), `plan`(3), `design`(5), `implementation`(7), `verification`(잘못된 검사의 `defined_at` 단계, 1~9, 기본 2) 중에서 고른다. 진단 중에는 `cause`를 생략하거나 `unknown`으로 둔다. 같은 가정에 따른 수정 실패 횟수를 `failed_corrections`에 적는다. 두 번 실패하면 재시도 전에 전제를 재검토한다. 재실행이 막혀도 이미 확인된 실패는 FAIL을 유지하고 사유에 장애를 포함한다.

`recovery`에서 조치와 복귀 단계 `return_to`, 선행 ID `waiting_for`를 확인한다. 상충하는 진단은 조사한다. 위 예에서는 D 및 다른 기능을 포함해 D에 의존하는 **모든** 검사를 다시 연다. `recheck_order`에 따라 검증하고 여전히 유효한 `unaffected` 결과는 보존한다. 실패 기록을 남긴다. 단계별로 수정할 때는 진단을 D에 FAIL로 옮기고 I에서는 상위 원인 지정을 제거한 뒤 재실행 전까지 FAIL을 유지한다. 각 결과는 검증 후에만 갱신한다. 9단계에서 영향받은 전체 검수를 반복한다.

모든 후속 검사의 스냅샷에 선행 검사의 지문이 반영된다. 수정 또는 환경 변경 뒤 파일이 동일할 수 있다면 재검증 전에 해당 정의에 비어 있지 않은 새 문자열 `revision`을 지정한다. 도구는 현재 내용을 비교한다. 원인 추론, 시도 횟수 집계, 재실행 순서 입증은 지원하지 않는다.

## 검증기 강제 종료 후 재개

SQLite 업무 처리를 사용하는 Windows 수신기 검증에서는 실행기와 복구 명령이 업무 처리 프로세스에 입력을 전달하기 전에 자동으로 체크포인트를 저장한다. 검증된 수신 결과, 이전 처리 시도와 현재 커밋할 수 있는 프로세스의 PID를 기록한다. 체크포인트의 상태는 보류이며 재시작만으로 통과하지 않는다.

실행 또는 복구 명령에 `--checkpoint-log PATH`를 추가해 별도로 보호하는 새 JSONL 로그를 지정한다. 입력 전달 전에 각 알림을 디스크에 반영한다. 이 옵션을 쓰지 않을 경우 표준 오류 출력을 재시작 후에도 남는 별도의 로그에 보관한다. 출력되는 JSON에는 체크포인트 경로, 순번, SHA-256이 있다. 지문은 작업 폴더와 별도로 보관한다. `<결과 파일>.checkpoints` 아래 두 파일을 번갈아 사용해 최신 상태와 바로 이전 상태를 보존한다. 해당 실행의 마지막 온전한 알림을 사용한다. 중단 뒤 발견한 파일에서 지문을 새로 계산해 신뢰하지 않는다.

원래 결과 파일이나 최종 지문을 잃었다면 중단 직전 출력된 실제 경로와 지문을 사용한다. 새 출력 이름을 지정한다.

```powershell
python tools/recover_evidence.py tasks.json batch --results settled.json.checkpoints/slot-1.json --trusted CHECKPOINT_SHA256 --handler settle.py --out resumed.json
python tools/check_evidence.py tasks.json --results resumed.json --trusted RESUMED_SHA256 --show-work
```

- 원래 요구사항, 소스, 실행 파일, 수신 JSONL, DB와 SQLite 저널을 그대로 보관한다. 같은 처리 코드와 추적 ID를 사용한다. 발신 프로그램을 다시 실행하지 않는다. 복구 자체가 중단됐다면 그 복구의 최신 체크포인트에 새 출력 이름을 지정한다.
- 실행 중인 검증기는 프로세스 잠금을 유지한다. 재개 시 SQLite가 중단된 트랜잭션을 정리하고 검증기가 DB, 원장, 처리 PID와 작업 연결을 대조한다. 알 수 없는 종료 코드는 미상으로 남긴다. 커밋된 변경은 확인하고 미완료분만 실행한다. 뒤늦게 실행되는 처리 프로세스는 쓰기 잠금 획득 후 DB가 시작 상태와 일치해야 한다.
- 새 결과의 `execution.processing.interruptions`와 검증 결과의 작업별 복구 결정을 확인한다. 전체 결과를 검증한 뒤 진행한다. 사용 중인 DB, 상태 불일치, 오래된 근거는 조사해야 한다. 마지막으로 신뢰한 체크포인트를 보관한다.
- 수신 검증과 DB 초기화가 완료된 시점부터 지원한다. 컴파일 도중, 일부 수신 상태 또는 신뢰한 로그를 잃어버린 경우에는 재개 지점이 없다. 제공한 SQLite 연결의 변경만 보호한다. 격리된 신뢰할 수 있는 프로그램을 사용한다. 전원 장애 후 저장 내구성은 대상 환경에서 따로 시험한다.

## 검증 수준 자동 선택

수정 분량보다 영향과 의존 관계를 먼저 살핀다. 모든 수준에서 사용자, 프로젝트, 전문 지침의 필수 검사를 유지한다. 검증 정의만 주면 검증 대상 코드를 실행하거나 증거 파일을 읽지 않고 계획을 확인할 수 있다.

    python tools/check_evidence.py requirements.json --plan
    python tools/check_evidence.py requirements.json --results results.json --plan

- **직접 비교(direct)**. 외부 의존성이 없고 수정할 내용이 확정된 단일 대상의 철자·서식 변경에만 `"scope": "spelling"` 또는 `"scope": "formatting"`을 지정한다. 요청한 수정과 보존할 내용을 대조한다. 조건, 실행, 정성 검토, 대조 사례가 있으면 최소 집중 검증을 적용한다.
- **집중 검증(focused)**. 기본값은 `"scope": "local"`이다. 요청한 동작과 발생 가능한 실패, 기존 동작의 보존을 확인한다. 따로 실패할 수 있는 요구사항은 별도 ID로 나눈다.
- **확장 검증(expanded)**. 영향이 미치는 경계와 실패를 구별할 대조 사례 또는 독립 관찰, 통합 결과를 추가로 확인한다. 선행 항목, 빌드, 모듈, 하위 프로세스, 실행 중 작업 또는 `"scope": "integration"`이 있으면 자동 선택한다. 전체 흐름을 확인할 항목도 정의에 포함한다.

중대한 영향이나 불확실성은 `"risks": ["출시", "데이터 손실 가능성"]`처럼 명시한다. 위험이 하나라도 있거나 `"scope": "cross-system"`이면 확장 검증하고 PASS에 대조 근거를 요구한다. 해당 ID에 `control`을 정의한다. 정성 검토나 결과가 일정한 작업은 대조 사례를 가진 직접 선행 항목을 지정할 수 있다. 예를 들어 금액 검증에 대조 사례를 추가한 뒤 `"depends_on": ["R1.amount"], "risk_check": "R1.amount"`로 연결한다. 이 사례가 실제 위험을 구별하는지 검토한다. 대조 정의가 빠지면 실행과 복구를 차단한다. 오래되거나 실패했거나 해당 없는 선행 결과는 PASS를 뒷받침할 수 없다. `--require-control`은 모든 PASS에 자체 대조 사례를 요구한다.

도구는 선언과 검증한 결과를 바탕으로 수준을 정한다. 설명에서 누락된 위험이나 업무 영향을 알아내지는 못한다. 범위, 시나리오, 관찰의 의미는 별도로 검토한다. 계획의 검사는 선언된 근거에 대응하며 어떤 수준도 필수 검사를 면제하거나 실행을 허가하지 않는다. 최상위 수준은 ID별 최댓값이다. 계획만 확인하면 누락 시 종료 코드 1, 없으면 0이며 완료 판정은 하지 않는다. 잘못된 정의나 옵션은 2다. 결과가 있으면 기존 검증이 종료 코드를 결정한다. 실패, 차단, 근거 만료, 재검토 대상은 확장 검증한다. 복구 경로와 선행 조건을 지키고 검증된 통과 결과만 재사용한다. 위험이 남은 동안 선언을 유지한다. 수정 후 다시 검증하면 현재 근거에 맞춰 수준을 선택한다.

## 선언되지 않은 위험 감지

가벼운 검증을 선택하기 전에 누구에게 어떤 변화가 생기는지, 어디에 반영되고 되돌릴 수 있는지 확인한다. 실제 목적지, 접근 권한, 영구 저장, 부수 효과를 살핀다. 작업을 실행하라는 요청과 문서화하거나 금지하라는 요청을 구별한다. 불확실한 위험은 `risks`에 유지한다. 검증을 통과해도 실행 권한이 생기지는 않는다.

검증 도구는 `source`, `check`, `plan`, `design` 및 선택 항목인 `request`에서 한국어·영어 동작과 대상의 조합을 확인한다. 검사 설명만으로 의도가 빠지면 민감한 정보를 제거한 요청을 비어 있지 않은 문자열로 적는다. 선언한 대상 경로와 실행 인수도 살핀다. 파일 내용은 검색하지 않으며, 기대 출력과 관찰 문구를 의도 판정에 쓰지 않는다.

| 신호 | 사례 |
| --- | --- |
| release | 운영 배포, npm 패키지 게시, 출시 워크플로 |
| data | 고객 기록 삭제, 스키마 이관, 데이터베이스 초기화 |
| access | 권한 부여, 인증 해제, 접근 권한 정책 파일 |
| external | 실제 결제, 고객 알림 발송, 개인정보 전송 |

예를 들어 국소 검증 정의에 `"request": "운영 서버에 배포해 줘"`를 추가하면 `"risks": []`여도 `--plan`은 `"signals": [{"category": "release", "field": "request"}]`를 보여 준다. 명시한 위험과 동일하게 대조 근거를 요구한다. 빠지면 PASS, 실행, 복구를 차단한다. 연결한 대조 선행 항목은 통과해야 한다. 선언 변경 시 해당 항목과 의존 항목의 기존 근거는 무효가 된다.

규칙은 일부 부정 표현과 모의 실행을 구별한다. 부정 표현이 다른 필드의 독립 신호나 명시한 위험을 취소하지는 않는다. 종류별로 처음 일치한 필드 이름을 표시한다. 오탐을 검토하고 부정확한 선언을 바로잡는다. 마이그레이션 파일 등은 경로만으로도 감지할 수 있다. 신호는 추가 검사가 필요하다는 뜻이며 실제 변경 발생을 입증하지 않는다. 낯선 표현, 암묵적인 영향, 임의의 스크립트, 다른 언어는 놓칠 수 있다. 실제 코드와 설정을 확인하고 누락된 위험을 기록한다.

## 코드 변경 비교

수정 후 실행 전에 기존 `--plan` 명령을 사용한다. Git 작업 트리 안에서는 선언과 경로 검사에 더해 지원하는 대상의 파일 내용을 비교한다. 도구가 로컬 Git 정보와 파일 객체를 조회하되 프로젝트의 검증 명령은 실행하지 않는다. 기본 기준은 HEAD다. 이미 커밋한 변경까지 포함하려면 해당 정의의 `base_commit`에 작업 전 로컬 커밋의 전체 ID를 넣는다. 관련 코드, 보조 도구, 설정을 모두 `targets`에 포함하고 실제 변경 목록을 따로 확인한다.

현재 파일에 남아 있는 스테이징한 변경과 이후 편집, 새 파일을 포함한다. 기준에 없는 파일과 첫 커밋 전 저장소는 빈 내용을 기준으로 삼는다. 스테이징 후 디스크에서 되돌린 변경은 제외하므로 커밋 전에 인덱스를 따로 확인한다. 파일 삭제로 사라진 접근 검사는 계획에 표시할 수 있지만 없는 대상의 스냅샷과 실행은 인정하지 않는다.

- Python은 구문 트리에서 삭제 호출, 외부 요청, 배포 명령, SQL 실행, 사라진 접근 검사 등을 비교한다. SQL, C#, JavaScript, TypeScript는 제한된 구문과 토큰 규칙을 사용한다. 인식 가능한 주석, 예시, 바뀌지 않은 연산은 제외한다.
- 계획의 `code.compared`와 `code.changed`는 비교한 파일 수와 변경된 파일 수다. 비교 수가 0이면 Git 작업 트리 밖이거나 지원 대상이 없을 수 있다. 선언 검사는 유지한다. 기준 커밋을 지정하면 Git이 필요하다. `code` 신호에는 0부터 시작하는 대상 번호, 규칙, 변경 방향, 1부터 시작하는 줄 번호를 표시한다. 사라진 보호 조건은 기준 파일 줄 번호를 사용한다. 소스 본문은 출력하지 않는다.
- 예를 들어 Python 대상에 `db.execute("DELETE FROM users")`가 추가되면 오탈자 수정 요청이라도 대조 근거를 요구할 수 있다. 실행 가능성은 직접 확인한다. 필요한 대조 근거가 없으면 실행, 복구, PASS를 차단한다. 기준 파일 내용과 현재 파일, 위험 신호를 근거에 연결하므로 기준 변경이나 커밋 후 재검증이 필요할 수 있다.
- 버전별 2 MiB 이내 UTF-8 일반 파일을 사용한다. 바이너리, LFS 포인터, Git 오류, 변경된 Python 코드의 구문 오류는 비교를 중단한다. 체크아웃과 인덱스 변경 없이 로컬 객체를 읽는다.

저장소 전체를 검사하지 않는다. 간접 호출, 동적으로 만든 명령, 제거된 조건, 이름 변경, 다른 구문이나 미지원 언어를 놓칠 수 있다. 실행되지 않는 코드나 이름이 비슷한 무해한 호출을 감지할 수도 있다. 신호가 없어도 실제 변경과 호출부를 검토하고 직접 확인한 위험은 유지한다.

## 변경 파일 누락 확인

Git 프로젝트는 실행 전 전체 계획을 확인하고 마지막 수정 후 전체 결과를 검사한다. 두 명령 모두 요구사항 파일이 하위 폴더에 있어도 저장소 전체 변경 경로와 모든 항목의 검증 대상을 비교한다. 저장소 전체를 참조하려면 정의 파일을 루트에 둔다. 어느 명령에나 `--all-changes`를 더하면 전체 목록을 볼 수 있다.

    python tools/check_evidence.py requirements.json --plan
    python tools/check_evidence.py requirements.json --results results.json --all-changes

`coverage`는 변경 경로 수와 검증 대상에 연결된 수를 표시한다. `omitted`는 Git 루트 기준 누락 경로마다 두 칸의 상태(인덱스, 작업 트리 순서이며 미추적은 `??`)와 아직 연결하지 않은 기준 커밋을 표시한다. 기본 목록은 각각 20개까지 보여 주며 전체 건수도 함께 표시한다. 표시를 줄였으면 `truncated`가 참이다. 스테이징 후 디스크에서 되돌린 변경도 경로 목록에 남는다. 인덱스의 실제 내용은 커밋 전에 따로 확인한다. `base_commit`별로 해당 커밋부터 HEAD까지 변경된 경로는 같은 기준을 쓰는 항목에 연결한다.

- 누락된 파일을 관련 항목의 `targets`에 추가하거나 독립 검사를 정의한다. 해당 항목과 그 결과에 의존하는 검사를 다시 수행한다. 유효한 다른 관찰은 재사용할 수 있다. 경로를 연결하는 것만으로 테스트가 실제 동작을 검사한다는 보장은 없다.
- 삭제한 파일은 살아 있는 회귀 테스트 파일 등을 대상으로 유지하면서 `"removed_targets": ["old.py"]`를 추가한다. 해당 파일은 기준 커밋에 있고 현재 없어야 한다. 이름 변경은 이전 경로의 삭제와 새 경로를 모두 연결한다. 접근 검사를 제거했다면 여전히 대조 근거가 필요하다.
- 가능하면 검증 파일과 생성물을 Git에서 무시하는 위치나 저장소 밖에 둔다. 이번에 사용한 미추적 정의·결과 파일과 선언된 증거 파일 중 지원 소스가 아닌 파일은 `evidence`에 표시한다. 추적 중인 파일의 변경과 이전 출력 파일은 자동으로 제외하지 않는다.
- 검토를 마친 별개의 로컬 변경에만 `"excluded_changes": {"notes/local.txt": {"reason": "기존 초안", "sha256": "<소문자 16진수 64자리>"}}`를 정의에 추가한다. 슬래시를 쓴 Git 루트 기준 정확한 경로와 검토한 파일 바이트의 SHA-256을 사용한다. 이번 작업에 영향을 주는 파일은 제외하지 않는다. 내용이 일치하는 미추적 파일이나 스테이징하지 않은 수정 파일만 제외할 수 있다. 편집 또는 스테이징하면 다시 검사한다. 예외 선언 자체도 검증 정의의 지문을 바꾼다.

누락, 병합 충돌, Git 조회 경고가 있으면 `coverage.status`는 `incomplete`가 되고 확장 검증으로 올라간다. 개별 항목이 모두 통과해도 종료 코드 1을 반환하고 전체 감사의 `complete`는 거짓이다. Git 명령 실패나 잘못된 정의는 종료 코드 2다. Git 작업 트리가 아니면 `not-git`을 표시하고 기존 검사를 유지하므로 변경 목록을 직접 확인해야 한다. 스냅샷, 선행 검사, 실행, 복구는 해당 범위만 처리하며 전체 검증 대상 확인을 대신하지 않는다.

사람용 번역, Git이 무시하는 미추적 파일, 서브모듈 내부 변경은 제외한다. 필요한 서브모듈은 별도로 검사한다. Git 정리 필터와 선택적 인덱스 쓰기를 비활성화하므로 필터 관리 파일은 직접 확인해야 할 수 있다. 경로 대조로 테스트 충분성이나 작업자를 판정하지 않는다.

## 변경된 Python 코드의 실행 범위

출력이 일치해도 테스트가 바뀐 함수를 호출하지 않았을 수 있다. Git 작업 트리의 Python `run` 검증에서는 테스트 진입점과 실제 의존 파일을 모두 `targets`에 넣는다. `--plan`은 HEAD 또는 `base_commit`과 현재 소스를 비교해 실행을 확인해야 할 지점을 정한다. 커밋 후에도 같은 변경을 측정하려면 작업 전 커밋을 지정한다. 계획, 실행 기록 수집, 결과 감사에서 같은 Python 인터프리터와 도구 버전을 사용한다.

    python tools/check_evidence.py run-spec.json --plan
    python tools/run_evidence.py run-spec.json amount --out first.json -- replay.py 1200
    python tools/check_evidence.py run-spec.json --results first.json --trusted SHA256 --require-execution-coverage

실행기는 임시 폴더에 복사한 변경 대상의 코드 객체와 실제 관찰한 코드 객체를 대조한다. 함수 진입, 실행 줄, 지원하는 조건 분기를 기록하고 실행 ID, 인수, 입력 해시, 검증 정의, 인터프리터와 추적 도구에 연결한다. 결과와 실행기가 출력한 해시를 따로 보관한다. 중간 기록은 Git이 무시하는 위치나 저장소 밖에 둔다. 프로세스가 성공했는데 필수 실행 기록이 없으면 무결성 오류로 처리한다.

Git 경로를 확인하는 `coverage`와 실제 실행을 확인하는 `execution_coverage`를 구분한다. 예를 들어 `["price@1", "call"]`은 1행에 정의된 함수 진입을, `["price@1", "line:3"]`은 해당 함수의 소스 3행에 도달했음을 확인한다. 분기 지점에는 소스 줄, 바이트코드 위치, 점프 또는 다음 명령으로 진행한 방향이 표시된다. 모듈을 불러오기만 해서는 함수 호출로 인정하지 않는다. 실행기의 PASS는 해당 실행과 출력의 판정이다. 전체 완료 여부는 최종 감사에서 확인한다.

- 다른 분기를 검증하는 테스트는 서로 다른 검사 ID를 지정하고 신뢰한 결과 파일을 이어서 실행한다. 경로, 기준 파일 내용과 현재 파일 해시가 같은 경우에만 유효한 통과 결과를 합친다. 보고서는 도달한 지점별 검사 ID와 빠진 지점을 보여 준다. 실행되지 않은 지점이 남으면 완료와 의존 작업을 차단한다. 빠진 경로를 테스트한 뒤 영향받는 후속 검사를 다시 실행한다. 선행 조건으로 필요한 테스트 ID를 모두 포함한다.
- 측정하지 못한 변경은 따로 표시한다. 이를 차단하려면 계획과 선행 검사, 최종 감사에서 모두 `--require-execution-coverage`를 사용한다. 저장된 증거 파일만으로는 실제 실행 기록을 제공할 수 없다. 네이티브와 관리형 바이너리의 실행 신원은 별도로 검증하지만 소스 줄은 측정하지 않는다. Git이 없으면 변경 전후를 비교할 수 없다. 삭제된 코드에 실행할 지점이 남지 않으면 독립적인 회귀 사례로 동작을 확인한다.
- 추적 도구는 신뢰한 테스트 프로세스 안에서 동작한다. 주 스레드와 지원하는 새 Python 스레드를 관찰하며 자식 프로세스는 추적하지 않는다. 동적 호출, 생성 코드, 다른 추적기, 최적화로 제거된 명령, 한 줄의 복합 구문과 인터프리터 차이에는 한계가 있다. 구문과 줄 변경을 비교하며 모든 제어 흐름을 증명하지는 않는다. 주석이나 서식만 바뀌면 실행 지점을 추가하지 않는다. 코드에 도달해도 단언의 정확성이나 보고되지 않은 동작의 부재까지 입증할 수 없으므로 결과, 대조 사례, 부수 효과 검증을 유지한다.


## 변경된 컴파일 소스 줄 검증

Git에서 바뀐 C++와 C# 소스의 실행 범위는 Windows에서 확인할 수 있다. MSVC 개발자 셸의 `cl.exe`, .NET Framework의 `csc.exe`, 설치된 대상 프레임워크를 사용하는 `dotnet.exe`를 지원한다. SDK 단독 실행 프로그램도 `"build":["dotnet.exe","main.cs"],"framework":"net11.0"`처럼 설치 버전에 맞춰 지정할 수 있다. Visual Studio의 Microsoft.CodeCoverage.Console.exe를 사용한다. 별도 설치라면 `ONESTEP_COVERAGE_CONSOLE`에 신뢰하는 수집기의 절대 경로를 설정한다. 검토한 코드와 도구만 실행한다.

1. 빌드 선언과 `targets`에 소스를 명시하고 커밋한 변경은 `base_commit`으로 기준을 고정한다. EXE와 DLL, 인접 PDB의 경로가 겹치지 않도록 한다. 생성 파일은 Git이 무시하는 별도 출력 폴더에, 실행 기록은 Git 밖에 보관한다. 변경한 소스는 제외하지 않는다.
2. `python tools/check_evidence.py native.json --plan --require-execution-coverage`로 대상 파일과 이미지, 변경 줄을 확인한다. Windows 빌드 예시의 명시적 실행 명령으로 한 번 실행한다. 실행기는 심볼 해시, 모듈 식별자, 수집기와 보고서 해시, 소스에 대응하는 줄과 관측한 줄을 기록한다. 바이너리와 PDB를 보존한다. 같은 입력을 다시 관측하려면 `--reuse-build`를 사용한다.
3. `python tools/check_evidence.py native.json --results build.json --trusted SHA256 --require-execution-coverage`에서 SHA256을 실행기가 출력한 값으로 바꾼다. `execution_coverage.files`의 `["math.dll","line:4"]`는 해당 DLL의 소스 4번째 줄이다. 성공한 실행 한 번에서 해당 줄의 모든 보고 범위를 실행해야 인정한다. 일부만 실행하거나 소스와 대응되지 않은 줄은 완료를 차단한다. `unmapped`가 있다면 심볼과 소스 형태, 컴파일러 설정을 먼저 확인한다.

수집된 프로세스 트리에서 이미지별로 합산하며 같은 이미지의 여러 PID를 줄별로 구별하지 않는다. 기존의 프로세스별 호출과 결과 검증은 계속 수행한다. 줄 단위 검증이 모든 분기와 단언문, 배포 빌드의 동작을 보장하지는 않는다. 단순한 주석과 중괄호, 일부 선언은 건너뛴다. 매크로와 자동 생성 소스, 조건부 컴파일, 여러 줄에 걸친 문장 등은 보수적으로 판정하거나 놓칠 수 있다. 헤더는 각 네이티브 이미지에 대조하므로 포함 범위가 다르면 검증을 분리한다. 삭제와 미지원 컴파일러는 독립 회귀 근거가 필요하다. 엄격 모드는 미측정 변경도 차단한다.


## 변경된 조건 분기와 정수 경계값 검증

지원되는 Git 변경에 대해 참과 거짓을 모두 실행했는지 확인한다. 정수 상수 T와 직접 비교하는 조건에서는 T−1, T, T+1이 같은 조건식에서 실제로 사용됐는지도 확인한다. 예를 들어 `n < 10`에 1과 20만 넣으면 두 분기를 모두 지나지만 9, 10, 11은 검증되지 않는다. 명령행 인수에 값을 적거나, 출력하거나, 다른 비교식에서 사용한 것만으로는 인정하지 않는다.

실행 전 `--plan --require-execution-coverage`로 `execution_coverage.files[].conditions`의 범위, 조건 위치, 연산자, 판정 기준을 확인한다. 예를 들어 price.py 2행의 `if n < 10`에서 10부터 할인이 시작된다는 요구사항을 검증하려면 아래와 같이 선언할 수 있다. test.py는 9, 10, 11에 해당하는 가격을 공백으로 구분해 출력한다.

```json
{"prices":{"source":"Discount starts at 10","check":"Below, at and above 10",
 "targets":["price.py","test.py"],"run":["test.py"],"expected":"100 90 90",
 "boundary_cases":[{"file":"price.py","line":2,"value":9,"outcome":true},
                   {"file":"price.py","line":2,"value":10,"outcome":false},
                   {"file":"price.py","line":2,"value":11,"outcome":false}]}}
```

선택 항목인 `boundary_cases`는 해당 테스트 자체에서 지정한 값과 분기 결과를 요구한다. 같은 행에 비교가 여러 개면 계획의 `scope`와 `site`로 구분한다. 출력이 우연히 일치해도 잘못된 `<=`는 이 요구사항에 따라 실패할 수 있다. 명시하지 않으면 구현된 비교식을 기준으로 실행 여부와 판정의 일관성을 검사한다. 실제 업무 규칙은 독립적인 기대 출력이나 단언으로 확인한다.

기존 실행 명령과 신뢰하는 해시를 사용한 결과 감사를 수행한다. 파일의 변경 전후 내용과 범위가 같으면 여러 테스트의 유효한 통과 기록을 합칠 수 있다. 후속 검증에는 기여한 모든 ID를 선행 조건으로 지정한다. `boundary:2:10:10:false`는 2행, 위치 10, 입력 10, 기대 결과 거짓을 뜻한다. 위치는 Python에서 바이트코드 오프셋, 컴파일 언어에서는 소스 열이다. `observed`는 근거가 된 테스트 ID를 보여 준다. 누락은 완료와 후속 검증을 차단하며, 테스트나 구현을 보완한 뒤 영향받는 기록을 다시 수집한다.

- Python은 직접 비교 시 실제 점프와 정수 변수 값을 확인한다. 참·거짓 자료형과 실수는 인접 정수를 대신할 수 없다. 관련 없는 지역 변수와 인수 값은 저장하지 않는다.
- Windows MSVC C++와 C#은 검증용 사본에만 비교 함수를 추가해 빌드한다. 수집기는 검증된 이미지에서 각 분기와 인접 값의 반환 줄을 관찰한다. 원본과 계측 사본의 해시를 각각 연결한다. 이 빌드는 출시용 바이너리와 분리한다.
- 컴파일 언어에서는 단순한 부호 있는 int 변수와 최대 9자리 정수 리터럴의 비교, 단순 bool 플래그를 지원한다. 한 줄의 if, while, 일부 대입·반환 삼항식을 대상으로 한다. 복합식, 연산자 재정의, 헤더, 매크로, 실수, 동적 기준값과 최적화에는 한계가 있다. `unmeasured`와 `unmapped`를 확인한다. 엄격 모드는 보고된 미측정 변경을 차단한다. 자동 인식에서 빠질 수 있는 조건을 별도로 검토한다.


## 테스트 자체의 결함 탐지 능력 검증

변경 줄과 경계값을 모두 실행해도 잘못된 결과를 놓칠 수 있다. 예를 들어 함수의 실제 반환값을 버리고 정답을 출력하는 테스트는 실행 범위 검사만으로 구분하기 어렵다. 먼저 요구사항에서 독립적인 기대값을 정한다. 테스트 진입점과 검증문은 변이 대상이 되는 업무 소스와 분리한다.

Git의 로컬 실행 검증 선언에 `mutations`를 추가한다. 예를 들어 price.py의 `if n < 8:`만 `if n < 10:`으로 변경한다. price(n)은 기준 미만에서 1, 그 외에는 0을 반환한다. test.py는 9, 10, 11의 실제 반환값을 구분자 없이 출력한다.

```json
{"prices":{"source":"Price rule","check":"Compare prices","expected":"100",
 "targets":["price.py","test.py"],"run":["test.py"],"mutations":["price.py"]}}
```

    python tools/check_evidence.py prices.json --plan --require-mutations
    python tools/run_evidence.py prices.json prices --out ../prices-run.json --mutate price.py -- test.py
    python tools/check_evidence.py prices.json --results ../prices-run.json --trusted SHA256 --require-mutations --require-execution-coverage

실행 전 계획에서 변이 위치와 유형을 검토한다. `--mutate` 뒤에는 선언과 같은 파일을 같은 순서로 넣는다. SHA256에는 실행기가 출력한 해시를 사용한다. 선언한 변이는 옵션 없이도 결과 감사와 선행 검증에서 확인한다. `--require-mutations`는 범위 안의 실행 검증이 변이 계획을 누락한 경우까지 차단한다. 선언하지 않은 테스트는 기존처럼 한 번만 실행한다.

MSVC C++, .NET Framework C#, SDK C#은 기존 빌드와 모듈 인수를 유지하고 `--` 앞에 `--mutate price.cpp` 또는 `--mutate Price.cs`를 추가한다. 빌드나 모듈 선언에 포함된 업무 소스 파일을 선택한다. 기존 빌드 재사용, 작업 처리 워크플로와 자식 프로세스를 선언한 검증은 제외한다. 임시 사본은 네트워크나 절대 경로, 외부 상태를 격리하지 못한다. 사용자 권한으로 여러 번 실행하므로 반복해도 안전한 독립 테스트에 사용한다.

일반 검증 통과 후 원본 대조군을 격리된 복사본에서 실행한다. 각 변이를 새 사본에 하나씩 적용해 같은 명령으로 검사하고 마지막에 원본 대조군을 다시 실행한다. 변이와 대조군은 실행 줄과 경계값 계측을 제외한 같은 조건을 사용한다. 일반 실행이 통과해도 최종 감사의 `mutation_testing`을 확인한다.

- **killed**는 비어 있지 않은 출력의 불일치나 변경하지 않은 Python 테스트 진입점의 단언 실패를 두 번 재현했다는 뜻이다.
- **survived**는 변이가 있어도 통과했다는 뜻이다. 구별 가능한 검증을 추가하거나 동등한 동작인지 확인한다. 같은 파일 버전의 같은 변이는 여러 테스트의 탐지 근거를 합칠 수 있다.
- **inconclusive**는 빌드 오류, 시간 초과, 비정상 종료, 불충분한 근거, 재실행 결과 불일치 등으로 판정할 수 없는 상태다. 미탐지와 미확정은 완료와 후속 검증을 차단한다.
- 탐지율은 탐지와 미탐지 합계 중 탐지한 비율이다. 측정된 변이가 없으면 값은 null이다. 미확정 건수를 함께 확인한다.

HEAD 또는 base_commit과 대조한 변경 줄에서 비교, 논리 연산, 반환, 단순 함수 호출, 예외 관련 변이를 선택한다. Python은 구문과 토큰 위치를 사용하고 컴파일 언어는 제한적인 어휘 분석을 사용한다. 동등한 변이, 매크로, 템플릿, 테스트 코드와 미지원 구문을 직접 검토한다. 테스트 하나당 32개를 초과하면 범위를 나눈다. 대상이 비어 있으면 통과할 수 없다. 탐지율은 선택된 변이에만 적용된다.


## 살아남은 변이를 바탕으로 테스트 보강하기

부수 효과 없이 반복 실행할 수 있는 정수 함수에 적용한다. 가격 검사에 다음 필드를 넣는다. 각 구간은 양 끝을 포함하며 최솟값, 최댓값, 기대 반환값 순서다.

```json
"strengthen": {
  "source": "Price schedule section 2",
  "caller": "test.py",
  "function": "price.price",
  "ranges": [[0, 9, 1], [10, 20, 0]]
}
```

    python tools/check_evidence.py prices.json --plan --require-mutations
    python tools/run_evidence.py prices.json prices --out ../checked.json --mutate price.py --strengthen ../regression.py -- test.py
    python tools/check_evidence.py prices.json --results ../checked.json --trusted SHA256 --require-mutations --require-execution-coverage

호출 파일과 확장자가 같은 새 경로를 지정한다. 변경 목록 밖에 두고 실행 도구가 출력한 해시를 별도로 보관한다. 구현에서 기대값을 추정하지 않는다. source는 검토한 규칙의 출처를 표시하며 도구가 그 권위를 확인할 수는 없다. 32비트 부호 있는 정수 구간을 오름차순으로 1~8개 지정한다. 겹치는 구간은 거부하고 비어 있는 구간은 추정하지 않는다.

- Python은 호출 파일과 같은 폴더의 모듈.함수, Windows MSVC C++은 전역 함수, Framework 또는 SDK C#은 클래스.정적메서드를 사용한다. 정수 하나를 받고 정수를 반환해야 한다. 별도 호출 파일과 구현 파일을 포함하고 모듈 빌드, 자식 프로세스, 작업 처리 흐름은 제외한다.
- 살아남은 변이에 대해 구간 양 끝과 안쪽 인접값, 중간값, 0, 해당 행에서 인식한 비교 기준과 인접값을 규칙 범위 안에서 뽑는다. 임시 복사본에서만 호출 파일을 교체한다. 함수는 추가 표준 출력 없이 반복 호출할 수 있어야 한다.
- 원본 대조 실행이 앞뒤로 통과하고 변이에서 두 번 같은 입력이 실패해야 탐지로 인정한다. 생성 테스트는 M: 뒤에 순서대로 성공 1과 실패 0을 출력하고 실패 시 종료 코드 1을 반환한다. 출력 오류, 시간 초과, 비정상 종료와 불일치는 미확정으로 남긴다. 기존 테스트를 끝에 다시 실행하며 원래 실행 범위도 따로 검증한다.
- mutation_testing.mutants[].checks에서 original, reason, witnesses를 확인한다. 예시에서 <를 <=로 바꾸면 10에서 실패한다. execution.mutation_testing.repair에는 입력과 기대값, 대조 실행, 반복 결과와 생성 소스 해시를 기록한다. 감사 시 실행한 소스를 재구성한다. 내보낸 파일의 추후 편집은 추적하지 않는다.
- 탐지를 확인한 경우에만 파일을 생성한다. 기존 테스트는 보존한다. 생성 파일과 해시를 검토한 뒤 구현 모듈 옆에 두거나 원래 진입점 대신 빌드한다. 남은 변이와 규칙 누락은 검토 후 재실행한다. 기존 테스트가 모두 탐지했다면 새 파일을 만들지 않는다.


### 여러 인수와 다양한 자료형을 사용한 보강

앞의 정수 구간 방식 외에 여러 인수와 다양한 반환 자료형도 지원한다. 가격 함수 price.price(n, member, fee, tag)가 1.5를 지불하는 VIP 회원에게 10 미만일 때만 혜택을 준다면 ranges 대신 아래처럼 설정한다. 기존과 동일한 명령으로 해당 소스와 테스트를 검증한다.

```json
"strengthen": {
  "source": "Member prices",
  "caller": "test.py",
  "function": "price.price",
  "parameters": ["int", "bool", "double", "string"],
  "returns": "bool",
  "cases": [
    [[9, true, 1.5, "VIP"], true],
    [[10, true, 1.5, "VIP"], false],
    [[10, true, 1.5, "guest"], false]
  ]
}
```

위치 인수를 1~8개 지정한다. 각 cases 항목은 [인수 목록, 기대 반환값] 형식으로 서로 다른 입력 조합 1~64개를 넣는다. 생존 변이가 있으면 선언한 순서대로 모두 사용한다. 누락된 조합의 결과를 추정하지 않는다. 예를 들어 일반 회원으로 10을 확인해도 VIP 회원의 10을 검증할 수 없다. <를 <=로 바꿨을 때 실패를 재현하는 인수 전체 [10, true, 1.5, "VIP"]를 witnesses에 기록한다. 기존 정수 구간은 단일 정수를 유지한다.

| 자료형 | JSON 값 | Python | MSVC C++ | C# |
| --- | --- | --- | --- | --- |
| int | 부호 있는 32비트 정수 | int | int | int |
| bool | true 또는 false | bool | bool | bool |
| double | 소수점 또는 지수 표기가 있는 유한수 | float | double | double |
| string | 유니코드 문자 최대 1024개 | str | UTF-8 std::string | string |
| T[] | 같은 기본 자료형의 원소 최대 64개 | list | std::vector<T> | T[] |

인수와 반환값 모두 이 자료형을 지원한다. C++은 값으로 전달한다. 문자열 배열은 "string[]"과 ["VIP", "guest"]처럼 작성한다. 빈 배열도 허용한다. 실수는 허용 오차 없이 비교하고 배열은 원소 순서까지 비교한다. 1.0, 1, true를 구분한다. null, 중첩 배열, 중복 입력, ASCII JSON 변환 후 64KiB를 초과하는 사례 목록은 거부한다. 생성 소스와 검증 기록에 남으므로 민감한 데이터는 쓰지 않는다. 생성기나 규칙이 바뀌면 다시 실행한다.


### 요구사항에서 누락된 조합과 경계값 생성하기

요구사항이 여러 조합의 결과를 정의한다면 검토한 조건표를 사용한다. 입력 범위, 조건, 제외 사항, 기대값을 명시하고 원문과 대조한다. 도구는 구조화된 JSON을 읽는다. 원문의 모호한 부분을 먼저 해결하고 관찰한 구현 결과를 누락된 정답으로 채우지 않는다.

회원 가격 예제의 기존 사례 3개에는 10에서 VIP인 경우가 빠져 있다. 첫 인수는 0부터 20까지이며 VIP는 반드시 회원이어야 한다.

```json
"strengthen": {
  "source": "Member prices",
  "caller": "test.py",
  "function": "price.price",
  "parameters": ["int", "bool", "double", "string"],
  "returns": "bool",
  "cases": [
    [[9, true, 1.5, "VIP"], true],
    [[10, true, 1.5, "guest"], false],
    [[11, true, 1.5, "VIP"], false]
  ],
  "decision": {
    "domains": [{"min": 0, "max": 20}, [false, true], [1.5], ["guest", "VIP"]],
    "exclude": [[[1, "==", false], [3, "==", "VIP"]]],
    "rules": [
      {"when": [[0, "<", 10], [1, "==", true], [2, "==", 1.5], [3, "==", "VIP"]], "expected": true}
    ],
    "otherwise": false
  }
}
```

    python tools/requirement_cases.py prices.json prices

명령은 지정한 검사의 strengthen 항목만 사용한다. Git 변경이나 프로젝트 코드 실행 없이 axes, existing, excluded, rule_hits, missing을 확인할 수 있다. 누락은 명시한 cases와 비교한 차이다. 기존 테스트의 실제 호출과 단언 여부는 별도로 검증한다. cases를 생략하면 기존 사례는 0개다. --plan의 mutation_testing.case_generation에도 같은 결과가 표시된다.

- 인수마다 입력 영역을 하나씩 지정한다. 목록은 배열 전체를 포함해 가능한 값을 열거한다. 숫자의 min과 max는 양 끝을 포함한다. 양 끝과 조건·제외 규칙의 수치 기준 주변에서 범위 안에 있는 값을 뽑는다. 정수는 한 칸씩, 실수는 표현 가능한 바로 앞뒤 값을 사용한다. 범위 안의 기존 입력도 유지한다.
- 비교는 0부터 시작하는 인수 번호, 연산자, 상수 순이다. 모든 형식에 ==와 !=를, 숫자에는 <, <=, >, >=도 쓴다. 같은 형식의 두 인수는 [0, "<=", {"arg": 1}]처럼 비교한다. 숫자 인수 참조 시 상대 인수의 고정 경계나 선택값도 표본 기준으로 쓴다. 표본 밖의 값까지 검증된 것은 아니다.
- 한 그룹의 조건은 모두 참이어야 한다. exclude 중 한 그룹이라도 맞으면 불가능한 조합으로 제외한다. 잘못된 입력에 대한 특정 응답을 확인해야 한다면 제외하지 말고 결과 규칙을 둔다. 일치하는 규칙들의 답은 같아야 한다. 기본값은 otherwise에 명시할 때만 적용한다. 정답 누락·충돌, 도달하지 못하는 규칙, 제외되거나 모순되는 기존 사례는 계획 단계에서 거부한다.
- 규칙 1~32개, 제외 그룹 최대 32개, 그룹별 비교 1~16개를 허용한다. 후보 조합 4096개 또는 허용 사례 64개를 넘으면 표를 나눈다. 임의로 잘라서 통과시키지 않는다. 예시는 후보 28개에서 7개를 제외하고 기존 3개 외에 VIP 경계를 포함한 18개를 자동 생성한다.
- 검증할 때는 기존 --mutate와 --strengthen 명령을 사용한다. 기존 호출 코드가 변이를 모두 잡아도 생성된 전체 허용 조합으로 원본을 두 번 대조한다. 하나라도 실패하면 완료를 차단한다. 생존 변이에 대해서만 변이 검사를 추가 실행한다. 최종 감사에서 생성 수와 대조 결과를 확인하고 execution.mutation_testing.repair.cases에서 정확한 입력과 기대값을 확인한다. 새 결함 탐지를 확인한 경우에만 별도 테스트 파일을 내보낸다.


### 자연어 요구사항과 조건표 대조하기

원문을 먼저 읽고 부정 조건, 예외, 기본 결과를 포함한 요구사항을 UTF-8 .txt 또는 .md 문서로 보존한다. 지원하는 문장이라면 검사 정의에서 strengthen과 같은 수준에 다음 필드를 추가한다. 인수 이름은 실제 함수의 위치 인수 순서로 연결하고 자료형은 strengthen에 둔다. 단순한 출처 표기만으로는 대조가 활성화되지 않는다.

```json
"requirement_text": {"path": "member-policy.txt", "arguments": ["수량", "회원 여부", "요금", "등급"]}
```

회원 가격 예제에 다음 조건을 적용한다.

```text
수량은 0부터 20까지다.
회원 여부는 참 또는 거짓이다.
요금은 1.5이다.
등급은 "guest" 또는 "VIP"이다.
회원 여부가 거짓이고 등급이 "VIP"이면 제외한다.
수량이 10 미만이고 회원 여부가 참이고 요금이 1.5이고 등급이 "VIP"이면 참을 반환한다.
단, 수량이 5이면 거짓을 반환한다.
그 외에는 거짓을 반환한다.
```

    python tools/requirement_text.py prices.json prices --extract
    python tools/requirement_text.py prices.json prices
    python tools/requirement_cases.py prices.json prices
    python tools/check_evidence.py prices.json --plan --require-source

1. 첫 명령은 기존 조건표와 예제에 기대지 않고 문장과 인수 연결에서 초안을 만든다. 파일은 변경하지 않는다. 원문과 행·열을 대조하고 모호한 부분을 요구사항 책임자와 확인한다. 원문과 합의한 해석을 보존한다.
2. 두 번째 명령으로 검토한 조건표를 대조한다. 앞선 표에는 수량 5의 예외가 빠져 있다. 그 수량의 VIP 회원에게 결과 차이가 생긴다. 원문에 근거가 있으면 decision에 `"exceptions": [{"when": [[0, "==", 5]], "expected": false}]`를 추가한다. 일치 시 종료 코드 0, 차단 시 1과 함께 문제, 원문 및 찾은 반례를 출력한다. 파일이나 연결 오류는 2로 종료할 수 있다.
3. requirement_text가 있으면 대조를 통과해야 사례 생성과 재검증이 가능하다. 허용된 모든 조합을 실행한다. case_generation의 source_review에서 경로, 해시, 표의 각 행에 대응하는 원문 행을 확인한다. 감사 시 원문과 도구 해시를 다시 확인한다. 변경 후 재실행한다. 새 원문은 검증 근거 목록에 표시하며 추적 중인 문서의 변경은 targets에 명시한다.
4. 계획과 결과 감사에 --require-source를 지정하면 원문 연결을 빠뜨린 실행 검사를 거부한다. --before에서는 선행 검사에 적용한다. 기본 설정은 기존 검사의 동작을 유지한다.

**판정 기준**  제외 조건은 불가능한 입력을 제거한다. 예외는 일반 규칙보다 우선하며 실제 결과를 확인한다. 적용되는 같은 우선순위에서 답이 다르면 차단한다. 어느 쪽에도 해당하지 않을 때만 기본값을 사용한다. 범위와 연산자, 인수 위치, 기대값과 반복 횟수까지 대조한다. 조건, 선택지, 규칙의 순서는 바꿀 수 있다. 표본의 답이 같더라도 조건 누락은 차단한다. 논리적으로 같더라도 구조가 다른 표현은 검토가 필요하다.

**지원 범위**  주어와 단일 자료형의 값이 명확한 짧은 한국어·영어 문장을 지원한다. 인수 이름을 동일하게 쓰고 문자열은 큰따옴표로 묶는다. 정수, 소수, 참·거짓을 구별한다. ‘0부터 20까지다’, ‘0 이상 20 이하이다’, ‘참 또는 거짓이다’로 입력 영역을 지정한다. 미만·이하·초과·이상, ‘이고’, ‘이거나’, ‘단,’, ‘제외한다’, ‘그 외에는’을 지원한다. AND와 OR가 섞이면 문장을 나눈다. 줄바꿈이나 마침표 다음 공백으로 문장을 구분한다. 지원하지 않는 표현, 입력 영역 누락, 모호한 조건과 정답 누락은 차단한다. 통과를 위해 문장을 버리지 않는다. 단위, 배열, 생략된 맥락과 자유 형식 산문은 별도 검토가 필요할 수 있다. 원문의 권위와 외부 누락, 인수 연결 의도는 직접 확인해야 한다.


### 구현 전 요구사항 검사

조건표, Git 변경, 실행 파일이 없어도 검사할 수 있다. 검사 ID를 키로 하는 JSON에 requirement_text의 상대 경로와 인수 이름, strengthen의 인수·반환 자료형을 지정한다. [지원 문장 형식](checking-evidence.kr.md#자연어-요구사항과-조건표-대조하기)을 사용한다. 이 단계는 프로젝트의 테스트, 컴파일러나 구현을 실행하지 않는다.

예를 들어 quantity.txt 파일에 다음 세 문장을 한 줄씩 기록한다.

```text
수량은 0부터 20까지다.
수량이 10 이하이면 허용한다.
수량이 10 이상이면 거부한다.
```

같은 폴더의 review.json에 다음을 저장한다.

```json
{"quantity":{
  "requirement_text":{"path":"quantity.txt","arguments":["수량"]},
  "strengthen":{"parameters":["int"],"returns":"bool"}
}}
```

    python tools/requirement_readiness.py review.json quantity

두 규칙 모두 10에 적용된다. 문제 ID, 확인 질문, 원문 위치, 입력과 결과를 확인한다. 종료 코드 1은 해당 검사와 후속 작업을 차단한다. 종료 코드 2는 정의나 접근 오류 또는 오래된 해결 기록을 나타낸다. depends_on으로 선행 조건을 연결한다. 여러 ID를 선택하거나 생략하여 전체를 검사할 수 있다.

- 같은 우선순위의 모순을 해소한다. 불가능한 입력은 제외하고 일반 규칙보다 예외를 우선한다. 허용된 입력에 답이 없으면 불완전한 요구사항으로 판단한다. 입력 범위 누락, 도달하지 못하는 조건, 모호한 문구, 미지원 표현을 구분한다. provisional 표시가 있는 진단은 읽을 수 있는 문장만 사용한 잠정 결과다.
- 수량 10을 허용하는지 등 의사결정은 공식 근거나 책임자에게 확인한다. 원문을 유지하려면 requirement_text 아래에 resolution을 둔다. 원문 진단의 review_id와 문제 id를 복사한다. 상한을 포함하지 않는다는 근거가 있을 때의 예시다.

```json
{"review_id":"<review_id>","changes":[
  {"issue":"<id>","replace":[2,1],"basis":"예시 정책 2항에서 수량 10은 허용하지 않는다.",
   "text":"수량이 10 미만이면 허용한다."}
]}
```

- 인용된 문장의 행과 열을 1부터 세어 위치를 지정한다. 불완전한 요구사항에 빠진 문장을 추가하려면 replace를 생략한다. 위치마다 한 번 수정한다. 도구는 근거 기재 여부를 확인하며 근거의 권위를 인증하지 않는다. --original로 원문을 확인하고, 추가 수정은 최초 검토에 연결하여 이전 결정도 유지한다. 다른 개정이 필요하면 기준 문서를 고치고 그 버전을 다시 검토한다.
- --original 없이 재실행한다. 원문을 덮어쓰지 않고 메모리에서 수정안을 반영해 전부 재검사한다. 종료 코드 0과 ready가 참인 경우에만 선택 범위의 사전 검사를 통과한다. 적용된 조건표와 출처를 대조한다. 원문 해시, 인수 연결이나 자료형이 바뀌면 이전 결정은 무효다. 동일한 연결로 조건표와 실행 결과를 검증한다. 결정 근거가 바뀌어도 재실행한다.
- 열거된 선택지, 수치 경계와 그 사이에서 연결된 인수들이 가질 수 있는 대소 관계와 동등 관계를 검사한다. 대표 조합 65,536개를 넘으면 차단한다. 인수 간 제약을 보존해 분할한다. 이후 실제 테스트의 64개 제한은 별개다. 선언 범위 밖의 누락이나 책임자의 의도를 자동으로 입증할 수 없으며 실행 검증은 별도로 필요하다.


### 요구사항 문서 대조와 변경 영향 분석

같은 판정을 완결된 형태로 규정하는 문서를 하나의 검사 ID에 연결한다. 각 문서는 [지원 문형](checking-evidence.md#verify-a-decision-table-against-natural-language)으로 독립적인 판정이 가능해야 한다. 인수의 순서, 타입, 단위와 의미가 같은지 먼저 확인한다. 첫 문서가 구현용 조건표의 출처다. 추가 문서는 각각 경로, 인수 이름, 필요한 경우 자체 수정 근거를 가지며 최대 일곱 개까지 연결한다. 언어가 달라도 된다. 순서나 최신 날짜로 충돌의 승자를 결정하지 않는다.

access.json과 같은 위치의 policy.txt에 다음 내용을 둔다.

```text
수량은 0부터 20까지다.
수량이 10 미만이면 허용한다.
그 외에는 거부한다.
```

design.txt에는 다음 내용을 둔다.

```text
Count ranges from 0 to 20.
If Count is at least 10, return false.
Otherwise, return true.
```

access.json에는 다음 내용을 둔다.

```json
{
  "access": {
    "requirement_text": {
      "path": "policy.txt", "arguments": ["수량"],
      "references": [{"path": "design.txt", "arguments": ["Count"]}]
    },
    "strengthen": {"parameters": ["int"], "returns": "bool"}
  },
  "design": {"depends_on": ["access"], "review_targets": {"designs": ["access-flow.md"]}},
  "regression": {"depends_on": ["design"], "review_targets": {"tests": ["test_access.py"]}}
}
```

    python tools/requirement_impact.py access.json --save accepted.json
    python tools/requirement_impact.py access.json --baseline accepted.json

수정 전 검토된 버전에서 첫 명령을 실행한다. 생성 파일에는 판정 내용과 경로가 들어 있다. 변경 대상 밖의 신뢰할 수 있는 저장소에 보관한다. 체크섬은 우발적인 손상만 감지하며 작성자를 인증하지 않는다. 변경 후 두 번째 명령을 실행한다. 옵션을 모두 생략하면 현재 문서의 합치 여부만 확인한다. 프로젝트 코드는 실행하지 않는다.

- 정상 문서 중 하나를 기준으로 나머지 정상 문서와 양쪽의 경계값과 순서 관계를 합쳐 대조한다. 제외, 예외, 기본값을 포함해 양쪽 입력 범위를 확인한다. 한 번의 대조에서 대표 입력이 65,536개를 넘으면 중단한다. 충돌하는 조항 쌍마다 반례 하나와 양쪽 원문과 결과를 보여준다. 설계서의 "at least 10"만 "at least 11"로 바꾸면 10에서 충돌한다. 적용할 정책에 따라 해결 근거를 공식 수정본에 남기고 문서를 모두 재검토한다. 한 문서의 수정 결정으로 두 문서의 충돌을 면제할 수 없다.
- 종료 코드 1은 해당 검사와 의존 작업을 보류한다. 독립 작업은 확인할 수 있다. 2는 의존 관계, 기준 파일 또는 호출 오류다. 0은 선언 범위에서 문서가 일치함을 뜻한다. 재검증 완료는 별도로 확인한다. 두 기준을 모두 11로 바꾸면 문서는 일치하지만 10의 결과는 여전히 달라진다.
- impact.direct에서 문구만 바뀐 경우를 포함한 추가, 수정, 삭제 내역을 살핀다. impact.affected에서 두 버전의 의존 경로와 산출물을 확인한다. 사라진 의무도 검토한다. impact.recheck 순서대로 조건표를 대조하고 영향받은 테스트를 실행한다. 정책 차이 미확정 시 별도 검토한다. 검토 완료 전에는 기준본을 교체하지 않는다.
- depends_on에 후속 작업의 선행 조건을 밝힌다. 선택 항목 review_targets에 설계와 테스트 이름을 기록할 수 있다. 기존 targets, run, proof도 표시한다. 이 연결은 계획용이다. 실행 여부를 입증하거나 미등록 의존 관계를 발견할 수 없다. 실행 검증에는 동일한 requirement_text를 실제 검사에 연결한다. 계획, 실행 기록과 감사 시 문서 일치 여부를 확인하고 원문별 해시를 연결한다.
- 다른 사양, 부분 개정, 단위, 암묵적인 전제는 따로 확인한다. 도구가 파일 간 업무 관련성을 추정하지 않는다. 지원하지 않는 문장은 원문에서 확인하고 범위를 검토한다.


### 미등록 요구사항과 의존 관계 탐색

검토 범위를 확정하기 전과 변경 후, 새 기준을 저장하기 전에 탐색한다. 선언 파일을 프로젝트의 탐색 기준 디렉터리에 두고 다른 프로젝트는 범위에서 분리한다. 아래 access 예제에서 policy.txt를 amendment.txt로 복사하고 복사본에서만 10을 11로 바꾼다.

    python tools/requirement_impact.py access.json --discover

10에서 판정이 다를 수 있다고 보고해야 한다. 예제의 설계와 테스트 이름은 설명을 위한 자리표시자다. 탐색 범위를 확인하려면 실제 파일을 준비한다. --baseline accepted.json을 함께 지정하면 변경과 탐색 결과를 같이 볼 수 있다. 일반 영향 목록은 선언된 관계에 한정된다. 작업이 무관하다고 결론 내리기 전에 discovery.review_checks와 미배정 자료도 확인한다.

- 후보 ID, 경로, 줄 번호, 규칙, 반례, 참조 경로를 확인한다. 지원하는 문서는 합치, 불일치 또는 부분 일치로 표시한다. 인수 관계와 범위를 확인한다. 소속이 없는 규칙과 의무 문장은 원문을 검토한다. 구현 후보는 Python 인수 이름과 비교 연산자, 자료형이 일치하는 상수를 사용한다. 해당 함수와 호출자를 확인한다.
- 입력과 소비 파일을 따라 담당 검사를 찾는다. 의존 관계 후보의 check는 표시된 파일을 거쳐 depends_on을 참조한다. 순환 표시는 기존 선언과 미결 후보를 함께 고려한다. 의존 방향을 해결한 뒤 관계를 추가한다. 정적 참조만으로 실제 실행을 입증할 수 없다. 확인한 관계는 requirement_text.references, targets, review_targets, depends_on에 반영한다. 원문 문제를 해결하고 의존 관계를 다시 검사한 뒤 관련 테스트를 실행한다.
- 오탐은 별도 JSON 객체에 전체 후보 ID를 키로 하고 근거를 비어 있지 않은 문자열로 기록한다. --dismissals decisions.json으로 전달한다. 제외한 항목을 확인하고 오래된 판단은 제거한다. 선언이나 검토한 정책, 인용된 파일이 달라지면 기존 판단은 무효다. 도구가 근거의 진위를 인증할 수 없다. 오탐 처리로 원문 오류, 탐색 공백이나 등록된 문서 간 실제 충돌을 해제할 수 없다.
- 미결 후보, 오래된 제외 판단, 탐색 공백, 차단된 검사가 있으면 종료 코드 1과 ready false로 보고하고 기준 파일 저장을 보류한다. 2는 입력 오류다. 0은 검사 범위에 한정된다. 탐색 도구는 선언을 수정하거나 찾은 파일을 실행하지 않는다.

UTF-8 .md 및 .txt의 규칙과 일부 한국어·영어 의무 표현, Markdown 상대 경로 링크, 선언 파일 기준 Python 모듈과 패키지 상대 import, 따옴표로 감싼 C/C++ include, 단순한 고유 C# 타입 이름을 확인한다. 숨김 항목, 사람용 번역, 지식과 기록 저장소, 일반적인 의존성·빌드 폴더를 제외한다. 안전하게 읽을 수 없는 링크, 디코딩 및 Python 구문 오류, 탐색 한도 초과를 보고한다. 파일 1,000개, 개별 256 KiB, 전체 16 MiB 탐색 예산, 정책 대조 512회, 후보 512개가 한도다. 분리할 때는 서로 다른 범위 사이의 참조를 별도 확인한다. 동적 호출, 지원하지 않는 별칭, 외부 참조, 생성 파일, 암묵적인 업무 관계도 따로 검토한다. 결과가 깨끗해도 숨은 의존 관계가 전혀 없음을 보증하지 않는다.


### 실제 실행으로 의존 관계 확정하기

먼저 --discover만 실행한다. 이 단계는 프로젝트 코드를 실행하지 않는다. 의존 관계 후보의 제공 측과 사용 측, 전체 파일 경로와 소스, 테스트 명령을 확인한다. 외부에 영향을 주지 않고 반복 가능한 신뢰할 수 있는 검사 중 권한이 있는 것만 실행한다. 임시 사본은 원본과 변이 파일을 분리하지만 프로그램의 외부 부수 효과를 차단하지 못한다. 직접 검토한 정확한 후보 ID만 지정한다. 선언과 검토한 원문, 인용한 파일이 ID에 반영된다. ID가 바뀌면 새로 검토한다.

최소 예제로 limits.py에 아래 내용을 넣는다.

```python
def allowed(count):
    return count < 10
```

checks.py에 아래 내용을 넣는다.

```python
from limits import allowed
assert allowed(9)
assert not allowed(10)
print("ok")
```

문서 대조 예제의 policy.txt와 같은 폴더에 다음 review.json을 저장한다.

```json
{
  "limit": {
    "requirement_text": {"path": "policy.txt", "arguments": ["수량"]},
    "strengthen": {"parameters": ["int"], "returns": "bool"},
    "targets": ["limits.py"]
  },
  "checkout": {"run": ["checks.py"], "expected": "ok"}
}
```

    python tools/requirement_impact.py review.json --discover
    python tools/requirement_impact.py review.json --discover --confirm CANDIDATE_ID --save checked.json

CANDIDATE_ID에 첫 결과의 전체 의존 관계 ID를 넣는다. 두 번째 명령은 해당 관계의 사용 측 검사를 실행한다. --confirm을 반복해 검토한 후보를 최대 여덟 건까지 지정할 수 있다. 입력은 인용된 경로에 한정된다. 독립 실행 가능하고 별도 조건 없이 비어 있지 않은 고정 표준 출력을 기대하는 검사를 사용한다. Python에는 빌드 명령을 넣지 않는다. Windows의 직접적인 헤더 포함 관계나 C# 타입 참조에는 --compiler로 cl.exe나 csc.exe의 절대 경로를 지정한다. 사용 측에 targets, build, run을 선언한다. 예를 들어 caller.cpp에 포함되는 헤더에는 build ["cl.exe", "caller.cpp"], 관리형 소스 두 개에는 ["csc.exe", "Limit.cs", "Caller.cs"]를 쓰고 run ["check.exe"]를 사용한다. 빌드와 실제 실행 이미지를 매번 확인한다. 컴파일 방식에서 확인하는 것은 분리한 프로그램에서의 소스 영향이며 내부의 특정 호출 지점을 식별할 수 없다.

- 원본의 기대 결과를 확인한다. 제공 코드의 비교, 논리, 반환 한 곳씩을 바꾼다. 변이 계획은 최대 32개 지점을 허용한다. 동일한 출력 불일치 또는 Python 호출자의 같은 검증문 실패를 반복 확인한 뒤 원본을 복원해 다시 성공해야 한다. 각 실행 프로세스의 제한 시간은 10초다. Python은 해당 줄이 인용한 파일 경로를 거쳐 실행되고 다른 경로와 섞이지 않아야 한다. 비정상 종료, 경로 미도달, 불안정한 대조군, 탐지하지 못한 변경은 확정 근거가 될 수 없다.
- discovery.confirmations에서 호출 경로, 해시, 변이 위치, 실행별 결과와 기록을 확인한다. 확정한 관계는 이번 실행의 dependencies와 영향 분석에 반영한다. 경로와 일치하는 중간 파일 후보만 함께 해소한다. 다른 후보나 미확인 범위가 남으면 기준 저장을 보류한다. 원본 선언은 그대로 유지한다.
- 저장한 기준에는 검토한 관계와 성공한 검증 과정이 남는다. --baseline checked.json과 함께 현재 --discover --confirm ID로 새로 실행한다. 과거 관측값은 이력이며 새 실행의 증거로 인정하지 않는다. 체크섬은 우발적인 변조를 찾지만 악의적인 위조를 막지 못한다. 영구적인 관계는 의도를 검토한 뒤 프로젝트 선언에 반영한다. 이 검사는 관측한 의존성을 입증하는 범위에 한정된다. 업무 의도와 정규 실행 검증은 따로 확인한다.


### 검증한 의존 관계의 선택적 재검증

외부에 영향을 주지 않고 결과가 결정적인 신뢰할 수 있는 로컬 검사에 tools/selective_recheck.py를 사용한다. 매번 요구사항 전체를 검토하고 새로운 참조를 탐색한다. [의존 관계 확정 예제](checking-evidence.kr.md#실제-실행으로-의존-관계-확정하기)의 원문 검토용 선언과 독립적인 정확 일치 검사, 명시한 의존 관계를 지원한다. 슬래시를 쓰는 직접 상대 경로로 지정한다. 실행 검사마다 run과 expected가 있어야 한다. 추가 입력은 targets에 나열한다. 검토 전용 테스트, 조건부 검사, 변이 계획, 특수 커버리지 검증, 업무 처리와 외부 근거는 기존 절차를 사용한다. 선택 실행 보고서는 해당 로컬 검사만 다룬다.

먼저 계획을 만든다. 명령, 파일, 확정할 후보, 삭제 항목, 선택 사유를 확인한다. 계획 단계에서는 프로젝트 코드를 실행하지 않는다. 계획 번호만으로 실행 권한이 생기지는 않는다. 범위와 실행 권한을 검토한 뒤 같은 옵션에 --execute와 새 출력 경로를 추가한다. 성공 시 반환한 SHA-256을 근거 파일과 별도로 보관한다. 예를 들어 확정 예제를 review.json과 같은 위치에 두고 다음 명령을 PowerShell에서 단계별로 실행한다. 대문자 자리표시자는 앞서 받은 값으로 바꾼다.

    python tools/selective_recheck.py review.json
    python tools/selective_recheck.py review.json --execute PLAN --out first.json
    python tools/selective_recheck.py review.json --baseline first.json --trusted SHA256
    python tools/selective_recheck.py review.json --baseline first.json --trusted SHA256 --execute NEXT_PLAN --out second.json

- 최초 실행은 지원하는 의존 관계 후보를 실제 변이로 검증한다. 원본 통과 여부를 확인하고 준비한 입력이 정확히 일치하는 경우에만 복원 대조군을 사용 측 테스트로 인정한다. 다른 경우 전체 사용 측 테스트를 별도로 실행한다. 임시 디렉터리는 변이로부터 원본을 지키지만 외부 효과를 격리하지 않는다.
- 결과를 재사용하려면 이전 선택 검사가 성공하고 독립 보관한 해시, 검사, 입력 바이트, 선언 및 검증 경로와 실행 환경, 도구가 일치해야 한다. 재사용 항목을 따로 표시하고 원본 기록을 남긴다. 변경된 검사와 변경 전후 의존 경로의 후속 작업을 다시 검증한다. 선행 검사를 먼저 실행하고 실패하면 후속 작업을 보류한다. 독립 검사 결과는 표시하되 새 기준은 저장하지 않는다. 관계는 성공한 뒤에만 저장한다.
- 탐색에서 볼 수 없는 외부 입력, 패키지와 설정의 버전은 --context로 지정한다. Windows 직접 빌드는 cl.exe나 csc.exe의 절대 경로를 --compiler로 전달하며 필요시 두 번 지정한다. 빌드에는 라이브러리와 SDK를 식별하는 환경 정보가 필수다. 실행 환경 지문은 CODEX_TOOL_CALL_ID를 제외한다. 이 ID, 시간, 네트워크, 추적되지 않는 상태에 의존하는 검사에는 재사용을 적용하지 않는다.
- --full은 모두 새로 실행한다. 별도로 보관한 해시가 없거나 원문만 저장한 이전 기준, 환경 변경, 소속 미확인 파일 변경, 제외 정책 변경이 있으면 전체로 확대한다. 해시 불일치, 오래된 계획, 지원하지 않는 검사, 미해결 탐색이나 원문 충돌이 있으면 중단하고 원인을 해결한다. retired_links와 삭제된 검사는 원래 정책과 비교한다.
- 계획 시 종료 코드 0은 계획이 만들어졌다는 뜻이다. 실행 시 passed true와 새 근거 파일 및 해시를 확인한다. 1은 검사 실패, 2는 요청 오류 또는 미충족 조건이다. 동일한 버전의 --full 결과와 executed, reused, trials, mutations, builds, elapsed_ms를 비교한다. builds는 실행 이미지까지 확인한 빌드 횟수다. 프로세스 시작을 포함한 전체 시간은 따로 측정한다.


### 위험도와 비용에 따른 검증 순서

`python tools/check_evidence.py review.json --plan`은 실행 없이 직렬 검증 순서를 제안한다. schedule.priority와 각 조치를 함께 확인한다. 대조 사례와 변경 범위의 공백을 먼저 해소하고 보류된 복구 단계는 따로 처리한다. 재사용과 적용 제외는 대기열에서 뺀다. 각 검사에 하루 이내의 양의 정수 estimate_ms로 예상 시간을 지정할 수 있다. 일반 계획의 초기 추정치는 스냅숏 5ms, 실행 80ms, 빌드 300ms다. 비용이 크면 실측값을 지정한다. 계획만으로 통과하지 않는다.

[선택적 재검증](#검증한-의존-관계의-선택적-재검증)은 허용된 로컬 검사를 자동 배치한다. 다음처럼 계획을 검토하고 같은 옵션으로 실행한다.

    python tools/selective_recheck.py review.json --jobs 2 --budget-ms 1500
    python tools/selective_recheck.py review.json --jobs 2 --budget-ms 1500 --execute PLAN --out first.json

- 작업 범위, 위험 선언, 요청·출처·검사 설명, 경로, 명령과 대상 코드의 알려진 연산을 살핀다. 이전에 해시를 대조한 근거와 접근 제어 변경도 비교한다. 탐지되지 않는 위험은 직접 명시한다. 소스의 위험은 처음 실행 가능한 소비 검사로 전파한다. 고위험 검사와 필수 대조는 매번 실행하고 후속 작업도 다시 확인한다. control에는 case와 다른 예상값 expected를 두고 검사는 `{"primary":"allow","control":"deny"}`처럼 두 결과를 출력한다. 의존 관계 변이를 수행하는 소비 검사는 직접 선언한 선행 검사에 대조를 두고 risk_check로 연결한다. 대조가 없으면 계획을 중단한다. 실제로 두 사례를 모두 실행하는지 검토한다.
- 비용은 명시값, 실행 명령·환경·의존 관계 수가 호환되는 최근 성공 기록 최대 5건의 중앙값, 초기 추정치 순으로 정한다. Python은 회당 80ms, 빌드는 회당 300ms를 적용하고 의존 관계당 네 번과 추가 소비 검사를 반영한다. tasks의 비용 출처와 사유, 직렬 합계 work_ms, timeline, 예상 경과 시간 estimate_ms를 확인한다. 예산 초과분을 우선 최소화하고 검사를 생략하지 않는다. over_budget_ms와 실제 실행 시간 execution_ms, 구간 timings_ms, 첫 실패 시점 first_failure_ms를 비교한다. 실행 시간은 초기 조사와 저장을 제외한다.
- 가중치는 고위험 12, 확장 3, 나머지 1로 실패 확률과 별개다. --jobs 1에 대상 12개 이하이면 제약을 지키며 가중 완료 시간 합을 최소화한다. 나머지는 시간당 위험, 최장 경로, 위험 우선, 최단 시간, 선언 순서 후보에서 가중 완료 시간 합과 총 가중치에 경과 시간을 곱한 값을 합산해 고른다. 이때 최적해를 보장하지 않는다. --strategy declared --jobs 1로 비교한다.
- --jobs는 1~8이며 기본값은 2다. 준비된 독립 검사만 겹쳐 실행한다. 공유 자원은 `"resources":["fixture-db"]`처럼 동일한 이름으로 명시한다. 빌드는 compiler를 자동 공유한다. 격리가 불확실하면 1로 설정한다. 선행 검사 종료 뒤에만 후속 검사를 시작한다. 실패해도 독립 검사는 계속하고 모든 작업이 끝나면 입력을 재확인한다. 실제 시작 시각은 예측과 다를 수 있다. 계획 변경 시 재검토한다.


### 이전 검증 결과에서 학습

[로컬 계획기](#위험도와-비용에-따른-검증-순서)에서 선택적으로 사용한다. 검토한 실행에서 이력 수집을 시작하고 출력된 learning_sha256을 별도 보관한다. 계획을 검토한 뒤 PLAN에 해당 ID를 넣는다.

    python tools/selective_recheck.py review.json --execute PLAN --out pass1.json --learning-out history1.json
    python tools/selective_recheck.py review.json --learning history1.json --learning-sha256 PIN
    python tools/selective_recheck.py review.json --learning history1.json --learning-sha256 PIN --execute NEXT_PLAN --out pass2.json --learning-out history2.json

나머지 계획 옵션도 실행 시 그대로 유지한다. 출력마다 새 경로를 사용한다. 실행 중 입력이 안정적으로 유지됐다면 실패 시 종료 코드 1과 함께 이력을 남길 수 있다. 통과 근거와 sha256은 성공 시에만 생성한다. 실패 후에도 최근 이력과 별도 해시를 다음 계획에 전달한다. 선택적 재사용은 --baseline과 --trusted로 따로 설정한다. 오래된 계획과 실행 중 입력 변경은 저장을 막는다. 학습 없이 다시 계획하면 초기화하거나 비교할 수 있다. 일반 읽기 전용 검증은 자체 정책을 사용한다.

- schedule.tasks에서 기본·조정 가중치, 복구 관측 수, 코드 버전 수, 미확정 실패, 비용 표본 수와 예상 시간을 확인한다. 독립 검사가 실패해도 성공한 검사 시간은 반영한다. 명시한 estimate_ms, 최근 성공 5회의 중앙값, 기존 기준, 기본 추정 순으로 비용을 선택한다. 재사용하거나 보류한 검사는 집계하지 않는다. --learning-out으로 출력하는 cost_mae_ms는 새로 실행해 성공한 검사의 평균 절대 예측 오차이며 성공이 없으면 null이다.
- 원본 결과 불일치와 테스트의 단언 실패만 후보로 둔다. 검사별 최근 실패 후보 한 건을 보관하며 같은 검사로 대상 코드를 바꾼 뒤 통과하면 복구로 기록한다. 동일 코드에서 재시도로 통과하면 후보를 지운다. 변이 탐지, 검증 범위 누락, 시간 초과와 실행 오류는 복구 실적에 넣지 않는다. 관측된 복구의 원인은 따로 확인한다.
- 환경이 다르거나 이력 형식·해시가 맞지 않으면 계획을 중단한다. 검사 코드, 명시한 테스트 파일, 기대값, 요구사항 계약, 파일 목록, 선행 계약이 바뀌면 영향받은 검사의 학습을 새로 시작한다. 테스트와 구현은 분리한다. 독립 컴파일 검사에서는 review_targets.tests로 검사 소스를 지정한다. 소비 코드를 알 수 없고 검사 소스도 지정하지 않으면 모든 빌드 소스를 고정한다.
- 검사별로 서로 다른 코드 버전을 최근 20개까지 보관한다. 관측 순서에 따라 1부터 n까지 가중치를 준다. 정책 가중치에 1 + 2 × 복구 가중치 합 / (전체 가중치 합 + 2n)을 곱한다. 표본이 없으면 기본값을 유지하고 최대 3배 미만으로 제한한다. 필수 대조·검증 범위·예산·선행 조건을 그대로 유지한다. 새로운 결함 발견은 늦어질 수 있으므로 반복 결함과 신규 결함의 first_failure_ms를 모두 비교한다.


### 신규 위험 탐색

[별도로 해시를 보관한 학습 이력](#이전-검증-결과에서-학습)이 있으면 로컬 실행기의 기본값 --strategy auto는 관측된 복구, 새 입력과 연속 대기 횟수를 함께 반영한다. 같은 이력에 --strategy history를 사용하면 기존의 복구 이력 기반 순서와 비교할 수 있다. 학습을 생략하면 정적 정책을 쓴다. 전략과 해시는 검토한 계획에 연결된다. 실패한 실행 뒤에도 이력을 전달한다. 실행기 버전이 바뀌면 새 이력으로 시작한다.

`schedule.tasks[ID].exploration`에서 입력 신호와 연속 대기 횟수, 가중치 기여분을 확인한다. 아래 기본값은 선택된 검사 순서에만 적용한다.

- 복구 가산점은 이전 복구 기반 증가분에 n/(n+3)을 곱하며 기본 가중치의 50%로 제한한다. n은 관측한 서로 다른 코드 버전 수다.
- 호환 이력이 없거나(cold), 선행 경로를 포함한 실행 입력이 바뀌었거나(changed), 처음 보는 버전이면(unseen) 기본 가중치의 75% + 25%/(1+n)을 더한다. 입력이 같은 미확정 실패나 기존 관측에는 신규 가산점을 주지 않는다.
- 선행 검사가 끝나고 자원이 비었지만 다른 검사로 작업 슬롯이 차면 실행 회차당 한 번만 대기를 기록한다. 첫 기회에 시작하면 초기화하고 보류·재사용은 집계하지 않는다. 세 번 이상 연속 대기한 검사 중 기본 위험 등급별 최장 대기 검사 하나에 최대 75%를 더한다. 동률은 ID 내림차순으로 정한다. 총 가중치는 기본의 2.75배 이하다. 비용과 선행 조건에 따라 순서가 달라지므로 최대 대기 시간을 보장하지 않는다.
- 개별 변경과 동시 변경 모두에서 first_failure_ms를 확인한다. 무관한 변경으로 정상 검사가 앞당겨질 수 있다. 같은 작업량에서 failed, waiting, trials, mutations가 일치하는지 먼저 확인한다. 위험 예측만으로 재사용하거나 필수 대조를 생략할 수 없다.


### 코드 변경의 의미와 영향 범위 평가

Git 대상에는 `python tools/check_evidence.py review.json --plan`을 사용한다. HEAD 또는 지정한 base_commit과 비교한다. 단순 오탈자 작업으로 선언해도 구조가 달라지면 검증 수준을 높인다. 기존 신호, 검증 범위와 공백을 보고 각 계획의 semantic과 impact를 확인한다. 공백부터 해결한다. 계획만으로 통과할 수 없다.

로컬 재검증은 --strategy auto에 별도로 해시를 보관한 [기존 성공 근거](#검증한-의존-관계의-선택적-재검증) 또는 [학습 이력](#이전-검증-결과에서-학습)을 사용한다. 비교 가능한 성공 근거를 최근 호환 관측보다 우선한다. 비교 기준이 없으면 기존 위험 정책을 유지한다. 도구 버전이 바뀌면 학습을 새로 시작한다. 같은 해시로 --strategy explore를 지정하면 이전 입력·대기 기반 순서와 비교할 수 있다.

- schedule.tasks[ID].semantic에서 Python 구문 트리 지문으로 같은 피연산자의 비교 변경, 비교 추가·삭제, 조건식, 예외 처리, 인터페이스, 호출, 계산과 반환 변경을 구분한다. layout은 구문 구조가 같다는 뜻이다. 판별이 어려운 수정도 있다. C++·C#·JavaScript·TypeScript·SQL은 파일 단위 토큰 추정이다. 구문 일치나 리팩터링만으로 동작이 같다고 판단하지 않는다. 검사 선정, 실행 요건, 접근 제어, 필수 대조와 의존 관계 제약을 유지한다.
- 선언·발견한 경로에 연결된 후속 검사 수를 중복 없이 세고 검토한 요구사항 정책과의 연결을 표시한다. 잠재 영향의 단서이며 모든 핵심 업무를 식별할 수 없으므로 이미 아는 위험은 따로 선언한다. 과거 원본 실패가 복구된 Python 파일, 범위와 변경 종류가 같을 때 유사성을 반영한다. 비교식은 왼쪽 피연산자도 같아야 한다. 구조 해시와 후보당 최대 128개의 위치 지문을 기존 관측 보관 기간 내에 저장한다. 비교에 소스 원문이 필요하지 않으며 유사성만으로 원인을 확정할 수 없다.
- 비교할 수 있는 변경의 경우 자동 모드에서 일반 입력 가산점을 가장 강한 구조 신호로 교체한다. 비교 변경은 기본 가중치의 95%, 비교 추가는 70%, 삭제는 85%다. 구조가 바뀌면 후속 검사당 10%씩 최대 세 개, 요구사항 연결 15%, 유사 복구 이력 40%를 더한다. 기존 복구 이력 가산점과 최대 25%의 대기 가산점을 유지한다. 총 가중치는 기본의 2.75배 이하다. 두 모듈을 동시에 변경하고 결함 위치를 바꾼 대조 실험으로 정책의 효과를 확인한다.

일반 Git 검증의 자동 승격 범위는 조건·경계·예외 처리 변경으로 한정한다. 앞에서 설명한 나머지 구조 변화는 순서 계산에만 반영하며 기존 위험 감지와 필수 대조 규칙은 유지한다.
