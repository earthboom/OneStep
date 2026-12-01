# Windows 네이티브 Python에 넘긴 Git Bash 드라이브 경로가 파일을 다른 드라이브에 썼다

- ID: R-CODE-GITBASH-POSIX-PATH-NATIVE-PYTHON
- 종류: error
- 범위: Windows의 Git Bash(MSYS)가 Windows 네이티브 프로그램(여기서는 CPython)을 실행하고, 셸이 다시 쓰지 않는 스크립트 본문이나 인자 안에서 POSIX 형식 드라이브 경로를 넘기는 경우
- 상태: resolved, 확인일 2026-12-01
- 조건: Windows 11, Git Bash, Windows 네이티브 CPython 3
- 발생 조건: Git Bash heredoc으로 넘긴 Python 코드에서 현재 디렉터리가 다른 드라이브에 있는 상태로 `/<drive>/...` 형식 경로에 파일을 쓸 때
- 증상: 스크립트는 성공으로 끝나지만 `E:\dir`에 파일이 없고 `C:\e\dir`에 있다. 파일을 읽는 프로그램은 파일을 로드하지 못했다고 보고한다.
- 원인 확신도: confirmed
- 예방: Windows 네이티브 프로그램이 읽는 코드에는 드라이브 경로(`E:/dir`)를 쓰거나 `cygpath -m`으로 바꾸고, 소비자가 쓰는 경로에서 파일을 직접 확인한다
- 예방 상태: proposed

요약: Windows 네이티브 Python은 `/e/dir` 같은 MSYS 경로를 변환하지 않는다. 그래서 `/e/dir`를 현재 드라이브 루트의 `e` 폴더로 읽고 파일을 `C:\e\dir`에 썼다. Windows 프로그램에는 드라이브 경로를 주고, 소비자가 읽는 위치에 파일이 있는지 확인한다.

## 기대와 관찰

기대: Git Bash에서 시작한 Python 스크립트가 `/e/project/Saved/list.txt` 경로로 `E:/project/Saved/list.txt`를 만들고, Windows 프로그램이 거기서 읽는다.

관찰: 스크립트는 오류 없이 끝났다. Windows 프로그램은 파일을 로드하지 못했다고 기록했고, 파일은 `C:\e\project\Saved\list.txt`에 있었다. Python 프로세스의 현재 디렉터리는 C 드라이브였다.

## 원인과 해결

원인, confirmed: MSYS는 네이티브 프로그램에 넘기는 명령줄 인자 안의 POSIX 경로만 다시 쓴다. 스크립트 본문(여기서는 heredoc) 안의 경로는 그대로 네이티브 CPython에 닿는다. Windows는 `/e/project/...`를 현재 드라이브 루트 기준 경로로 읽으므로, `os.makedirs`와 `open`이 `C:\e\project\...`를 만들었다.

뒤따른 확인도 이를 잡지 못했다. 의도한 경로에 `git check-ignore -v`를 돌리자 해당 무시 규칙이 출력됐지만, 이 명령은 경로 패턴을 맞출 뿐 파일 존재를 요구하지 않는다.

해결: 파일을 의도한 드라이브 경로로 옮기고, 이후 스크립트는 `E:/...` 경로를 직접 썼다. 그러자 소비자가 파일을 로드했다.

## 재확인과 예방

수정 재확인, 2026-12-01: 소비자가 옮긴 파일을 로드했고 파일에 적힌 항목을 모두 처리했다.

제안하는 예방 장치: Windows 네이티브 프로그램이 읽는 코드에는 드라이브 경로(`E:/dir`)나 `cygpath -m`을 쓴다. 파일을 쓴 뒤에는 소비자가 쓰는 정확한 경로에서 목록을 본다(`ls E:/dir/file` 또는 `Test-Path`). `git check-ignore` 같은 패턴 일치 명령을 존재 확인으로 쓰지 않는다. 이 장치가 같은 실패의 재발을 잡는지는 아직 시연하지 않았다.

관련: Windows Python이 텍스트 모드로 쓴 파일은 줄 끝이 CRLF다. 이런 파일에 `tr '\n' '+'`를 쓰면 각 `\r`이 남고, 그 `\r`이 뒤의 Windows 배치 명령줄을 끊었다. `\r`을 지우거나 이어 붙인 문자열을 Python에서 만든다.

## 근거

- 세션 관찰, 2026-11-30과 2026-12-01, Windows 11, Git Bash, 네이티브 CPython 3: 소비자의 `Failed to Load` 로그 줄, `C:\e\...`의 디렉터리 목록, 파일을 의도한 드라이브로 옮긴 뒤의 성공한 실행.
