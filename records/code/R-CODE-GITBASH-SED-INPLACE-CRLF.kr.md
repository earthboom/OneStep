# Git Bash 의 sed -i 가 CRLF 소스 파일을 LF 줄 끝으로 다시 썼다

- ID: R-CODE-GITBASH-SED-INPLACE-CRLF
- 종류: error
- 상태: resolved, 확인일 2026-12-02
- 범위: core.autocrlf 정규화를 쓰는 체크아웃에서 Git for Windows Bash(MSYS2 GNU sed)로 CRLF 텍스트 파일을 편집하는 경우
- 발생 조건: CRLF 줄 끝으로 체크아웃된 파일에 Git Bash 에서 sed -i(또는 파일을 다시 쓰는 다른 MSYS 텍스트 도구)를 실행할 때
- 증상: git diff 에는 의도한 줄만 보이지만, git 이 sed 로 편집한 파일에 대해서만 'LF will be replaced by CRLF the next time Git touches it'을 출력한다.
- 원인 확신도: suspected
- 예방: Windows 에서 스크립트로 제자리 편집을 한 뒤 git diff --stat 을 실행해 파일별 줄 끝 경고를 찾는다. CRLF 를 되돌리거나, 기존 줄 끝을 지키는 편집기나 스크립트를 쓴다. (proposed)
- 요약: Windows 의 Git Bash 에서 실행한 제자리 sed 편집이 편집한 파일의 줄 끝을 CRLF 에서 LF 로 바꿨다. autocrlf 아래에서 Git 은 diff 에는 이를 숨기지만 파일마다 경고한다. 경고를 확인하고 줄 끝을 되돌리거나, 줄 끝을 지키는 도구로 편집한다.

## 기대와 관찰

파일마다 한 줄을 바꾸는 치환은 나머지 내용을 그대로 두어야 한다. Git Bash 에서 `sed -i -E 's/.../.../'` 한 번으로 편집한 C++ 파일 11개가 LF 줄 끝으로 바뀌었다. 같은 작업에서 줄 끝을 지키는 편집기로 고친 파일을 포함해 체크아웃의 다른 파일은 CRLF 를 유지했다. autocrlf 정규화는 두 경우 모두 LF 로 비교하므로 `git diff`에는 파일마다 의도한 한두 줄만 보였고, 변화는 Git 의 파일별 경고로만 드러났다.

## 원인과 해결

추정 원인: Git for Windows 에 들어 있는 MSYS2 빌드의 GNU sed 가 이 설정에서 줄을 읽을 때 캐리지 리턴을 떼고 LF 로 써 낸다. 정확한 동작 방식은 가려내지 않았다(바이너리 모드와 텍스트 모드, `-b` 옵션 등을 시험하지 않았다).

해결: 각 파일을 UTF-8 BOM 유무를 지키면서 CRLF 줄 끝으로 다시 썼다(11개 모두 BOM 이 없었다). 그 뒤 `git diff --stat`은 줄 끝 경고 없이 이전과 같은 15개 파일과 줄 수를 보였다.

## 재확인과 예방

수행한 재확인: 파일별 경고가 사라졌고 diff 내용은 그대로였다. 제안하는 예방은 스크립트로 제자리 편집을 한 뒤 경고를 찾거나, 기존 줄 끝을 지키는 도구를 쓰는 것이다. 아직 기본 점검으로 써 보지 않았고, 변환을 피하는 sed 모드는 시험하지 않았다.

## 근거

- 2026-12-02 작업 관찰, Git for Windows Bash, autocrlf 정규화를 쓰는 체크아웃: `file` 명령이 sed 로 편집한 파일에 CRLF 를 보고하지 않았고, `git diff --stat`이 바로 그 11개 파일에 경고를 출력했으며, 다시 쓴 뒤 둘 다 사라졌다.
- 줄 끝 정규화에 관한 Git 문서: [gitattributes, text and eol](https://git-scm.com/docs/gitattributes#_text) · [git-config core.autocrlf](https://git-scm.com/docs/git-config#Documentation/git-config.txt-coreautocrlf)
