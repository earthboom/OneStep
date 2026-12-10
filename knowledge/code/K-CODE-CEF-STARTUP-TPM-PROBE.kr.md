# CEF를 내장한 호스트가 브라우저 시작 약 3분 뒤 Windows TPM 키 제공자 안에서 죽는 이유

사람이 읽는 번역본이다. 기준 문서는 영어 원문 `K-CODE-CEF-STARTUP-TPM-PROBE.md`이다.

- ID: K-CODE-CEF-STARTUP-TPM-PROBE
- 종류: reference
- 상태: active
- 근거 확인일: 2026-12-04
- 범위: libcef.dll을 자기 프로세스에 올려 Chromium 브라우저 프로세스로 쓰는 Windows 프로그램(예: 게임 엔진의 웹 위젯), Chromium 128. 최상단 프레임이 PCPKsp.dll이나 ncrypt.dll인 네이티브 미니덤프 분류.
- 맥락: Chromium 128.0.6613.138 소스를 그 태그에서 읽음. CEF 128.4.13을 호스트 프로세스에 올리고 화면 밖 렌더링으로 사용. Windows 10과 11. 소스 읽기와 크래시 이벤트 시각으로 확인했고, 완화책은 빌드하거나 실행하지 않았다.

요약: Chromium 브라우저 프로세스는 시작 지표를 모으려고 TPM을 조사한다(기능 이름 TpmLatencyMetrics, 기본값 켜짐). 이 조사는 BEST_EFFORT 우선순위 작업이라 브라우저 시작이 끝날 때까지 막혀 있고, 3분짜리 안전장치가 있다. 그래서 페이지 로드 시작 신호가 오지 않는 내장 호스트에서는 브라우저 시작 약 180초 뒤에 호스트 프로세스 안에서 실행된다. Microsoft Platform Crypto Provider가 그 호출에서 죽는 기기에서는 호스트가 죽는다. 기능을 끄면 호출이 사라질 것으로 보이지만 시험하지는 않았다.

## 지침

**무엇이 실행되나.** Windows의 Chromium 128에서 `ChromeBrowserMainExtraPartsMetrics::PostBrowserStart`는 `RecordStartupMetrics`를 `BEST_EFFORT` 우선순위로 스레드 풀에 넣는다. 이 함수가 `crypto::MaybeMeasureTpmOperations`를 부른다. 기능 `TpmLatencyMetrics`가 켜져 있으면(기본값) `MeasureTpmOperationsInternal`을 다시 `BEST_EFFORT`로 넣는다. 넣어진 함수는 내보낼 수 없는 키 제공자를 만들고 `SelectAlgorithm`을 부른다. Windows에서는 이때 `MS_PLATFORM_CRYPTO_PROVIDER`(TPM 기반 키 저장 제공자, `PCPKsp.dll`)를 열고 `NCryptIsAlgSupported`를 부른다. `crypto/unexportable_key_win.cc`에서 `NCryptIsAlgSupported`를 부르는 곳은 여기 하나뿐이다. 같은 함수에서 키 생성, 서명, 검증이 이어진다.

**언제 실행되나.** `BrowserMainLoop`는 `base::ThreadPoolInstance::ScopedBestEffortExecutionFence`를 들고 있다. 선언부 주석은 content 초기화와 시작 완료 사이에는 BEST_EFFORT 작업을 실행하지 않는다고 적는다. 이 울타리는 `ContentBrowserClient::PostAfterStartupTask`로 넣은 콜백 안에서 풀린다. Chrome은 이를 `AfterStartupTaskUtils::PostTask`로 구현하고, 이 함수는 시작이 끝날 때까지 작업을 대기열에 둔다. 시작 완료는 보이는 페이지가 로드 후 유휴 상태나 로드 시간 초과 상태가 될 때, 또는 `StartMonitoringStartup`이 `base::Minutes(3)`으로 넣은 안전장치가 발동할 때다. TPM 작업을 넣는 두 호출 모두 자체 지연이 없으므로 실행 시각은 울타리가 정한다.

**내장 호스트에서 보이는 것.** 페이지 로드 신호가 오지 않으면 TPM 조사는 브라우저 시작 약 180초 뒤에 실행된다. 브라우저 프로세스가 곧 호스트 프로세스라서, 제공자 안의 오류는 호스트의 치명 크래시가 된다. 프레임은 `libcef.dll`(심볼 없음), `ncrypt.dll!NCryptIsAlgSupported`, `PCPKsp.dll!PCPKspIsAlgSupported`, `ProviderIsKeyAlgorithmSupported`, `TpmProvider20::IsKeyAlgorithmSupported` 순이고, 주소 0을 읽는 접근 위반이다. 영향받는 기기에서는 실행할 때마다, 사용자가 호스트에서 무엇을 하고 있든 약 3분 뒤에 반복된다.

**조절 수단.** `TpmLatencyMetrics`는 일반 `base::Feature`라서 브라우저 프로세스 스위치 `--disable-features=TpmLatencyMetrics`로 조사를 끌 수 있다. 프로세스 명령줄 인자를 막아 둔 CEF 호스트는 브라우저 프로세스에 대한 `CefApp::OnBeforeCommandLineProcessing`에서 넣는다. 이미 `disable-features` 값이 있으면 바꾸지 말고 이어 붙인다. 이는 소스에서 따라 나온 결론이고, 스위치를 넣은 빌드는 실행하지 않았다.

**분류 방법.** 심볼이 없는 서드파티 코드 크래시는, 하위 시스템 시작 시각과 크래시 시각이 둘 다 있는 이벤트마다 그 차이를 구한다. 기기가 달라도 차이가 일정하면, 프레임을 하나도 풀기 전에 타이머나 지연된 시작 작업임을 알 수 있고 소스에서 찾을 상수도 알 수 있다.

## 적용 범위와 예외

- Chromium 128.0.6613.138에서만 읽었다. 다른 버전은 울타리, 안전장치 값, 기능 이름을 소스에서 다시 확인한다.
- CEF의 Chrome 기반 시작 경로가 `StartMonitoringStartup`과 `PostBrowserStart`에 이른다는 것은 CEF 소스에서 읽지 않았다. 아래 시각 자료에서 추론했다.
- 페이지가 시작 신호를 더 빨리 내는 호스트는 울타리가 더 빨리 풀린다. 그러면 조사가 180초보다 일찍 실행된다.
- 3분 시점에는 TPM 조사만이 아니라 대기 중이던 모든 BEST_EFFORT 작업이 풀린다. 다른 시작 지표가 오류를 내면 프레임은 다르고 시각은 같게 보인다.
- 일부 기기에서 제공자가 왜 죽는지는 모른다. 확인한 크래시 그룹에서 CPU 태그가 있는 이벤트는 모두 데스크톱 AMD Ryzen 7000, 9000 계열이었고 이는 펌웨어 TPM 상태를 가리키지만, 제공자 내부는 조사하지 않았다.
- 기능을 끄면 이 호출자만 없어진다. 내보낼 수 없는 키 제공자를 쓰는 다른 Chromium 기능이 켜져 있으면 같은 제공자에 닿는다.

## 점검

- 두 시각이 모두 있는 이벤트 전체에서 크래시 시각에서 브라우저 시작 시각을 뺀다. 약 180초에 모이면 이 원리와 맞는다.
- 어떤 축이 그룹 고유라고 말하기 전에, 크래시 그룹의 하드웨어와 지역 분포를 같은 기간 전체 치명 이벤트와 비교한다.
- 스위치를 넣기 전과 후에, 3분 시점을 조금 지나 호스트 프로세스의 모듈 목록을 본다. 전에는 `PCPKsp.dll`이 올라와 있고 후에는 없으면, 크래시가 나지 않는 기기에서도 조절 수단이 듣는다는 것이 확인된다. 이 예측은 실행하지 않았다.
- 스위치를 넣어 배포한 뒤에는, 그 스위치가 든 빌드에서 크래시 그룹에 이벤트가 들어오지 않아야 한다.

## 근거

- Chromium 소스, 태그 128.0.6613.138, 2026-12-04에 읽음:
  - `crypto/unexportable_key_metrics.cc`: `BASE_FEATURE(kTpmLatencyMetrics, "TpmLatencyMetrics", base::FEATURE_ENABLED_BY_DEFAULT)`, `base::TaskPriority::BEST_EFFORT`인 `base::ThreadPool::PostTask`, `MeasureTpmOperationsInternal`.
  - `crypto/unexportable_key_win.cc`: `NCryptIsAlgSupported` 호출이 하나뿐인 `GetBestSupported`. `UnexportableKeyProviderWin::SelectAlgorithm`에서 `MS_PLATFORM_CRYPTO_PROVIDER`로 부르는 `NCryptOpenStorageProvider`. 이 파일에는 기능, 스위치, 차단 목록이 없다.
  - `chrome/browser/metrics/chrome_browser_main_extra_parts_metrics.cc`: `BUILDFLAG(IS_WIN) || BUILDFLAG(IS_MAC)` 아래에서 `crypto::MaybeMeasureTpmOperations`를 부르는 `RecordStartupMetrics`. `PostBrowserStart`가 BEST_EFFORT 특성으로 넣는다.
  - `content/browser/browser_main_loop.h`와 `.cc`: `scoped_best_effort_execution_fence_`, 그 주석, `PostAfterStartupTask` 콜백 안의 reset.
  - `chrome/browser/chrome_content_browser_client.cc`: `AfterStartupTaskUtils::PostTask`로 넘기는 `ChromeContentBrowserClient::PostAfterStartupTask`.
  - `chrome/browser/after_startup_task_utils.cc`: `IsBrowserStartupComplete()`가 거짓인 동안 대기열에 두는 `PostTask`, `StartupObserver::OnLoadingStateChanged`의 페이지 상태 조건, `base::Minutes(3)` 안전장치.
  - `chrome/browser/chrome_browser_main.cc`: `AfterStartupTaskUtils::StartMonitoringStartup()` 호출.
- 작업 중 확인(2026-12-04), 78일 동안 97건인 라이브 크래시 그룹 하나: 브라우저 프로세스 시각을 기록한 6건은 첫 GPU 프로세스 실행 179.6초에서 179.9초 뒤에 죽었고, 첫 GPU 프로세스 실행은 브라우저 시작 2초에서 8초 뒤였다. 한 기기는 3.3분에서 4분 간격으로 4건을 냈다. CPU 태그가 있는 95건은 모두 AMD Ryzen 7000, 9000 계열이었고, 같은 90일 전체 치명 이벤트에서는 가장 흔한 CPU 값 40개 가운데 Intel이 약 3분의 1이었다.
- 확인하지 않은 것: `libcef.dll` 프레임은 심볼을 풀지 않았다. `NCryptIsAlgSupported`의 호출자는 심볼이 아니라 호출 지점이 하나뿐이라는 사실과 시각으로 특정했다.
