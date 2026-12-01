# 다른 ref 를 체크아웃하지 않고 Git LFS 로 추적하는 바이너리 파일 내용 검색하기

- **ID:** K-CODE-GIT-LFS-READ-AT-REF
- **요약:** ref 의 포인터 blob 을 git lfs smudge 로 넘기고(git show <ref>:<path> | git lfs smudge) 그 출력을 검색한다. 먼저 출력이 바뀌지 않은 포인터가 아니라 실제 객체인지 확인한다. 포인터를 검색해 0건이 나오면 깨끗한 음성 결과처럼 보이기 때문이다.
- **종류:** method
- **범위:** 바이너리 에셋(예: Unreal .uasset, .umap 패키지)을 Git LFS 로 추적하는 Git 저장소에서, 체크아웃한 ref 가 아닌 다른 ref 를 참조나 문자열 검색으로 확인해야 하거나 working tree 를 바꿀 수 없을 때
- **키워드:** git, git-lfs, `git lfs smudge`, `git show <ref>:<path>`, LFS pointer, lfs.fetchinclude, lfs.fetchexclude, binary asset search, `rg -a`, uasset, umap, asset reference grep, another ref, without checkout
- **상태:** active
- **확인일:** 2026-11-30
- **맥락:** git-lfs 3.5.1, Windows

## 지침

working tree 검색(`rg -a <string> Content/`)은 체크아웃한 커밋만 본다. 다른 ref 에서 `git grep`을 돌리면 에셋 바이트가 아니라 LFS 포인터 텍스트(version, oid, size 줄)만 본다. "ref X 의 어떤 에셋이 이 클래스나 문자열을 참조하는가"를 물어야 하는데 working tree 를 바꿀 수 없거나 바꾸고 싶지 않으면, 그 ref 의 파일을 LFS smudge 필터로 읽는다.

```text
git show <ref>:<path> | git lfs smudge | grep -a -c "<string>"
```

`git lfs smudge`는 표준 입력에서 포인터를 읽고 객체 내용을 쓴다. 로컬 객체 저장소에 없으면 LFS 엔드포인트에서 내려받는다.

1. 체크아웃한 트리를 평소대로 검색하고 그것이 어느 커밋인지 적는다.
2. 대상 ref 쪽으로 달라진 파일을 나열한다(`git diff --name-only HEAD <ref> -- '*.uasset' '*.umap'`).
3. 대상 ref 에서 그 파일만 smudge 해서 검색한다. 0건을 믿기 전에 출력마다 확인한다(점검 참고).

## 적용 조건과 예외

`lfs.fetchinclude`나 `lfs.fetchexclude`가 경로를 제외하면 smudge 는 포인터를 그대로 표준 출력에 복사하고 성공으로 끝난다. 그래서 검색이 로그 없이 약 130바이트의 포인터 텍스트 위에서 돈다. 내려받는 중 네트워크나 인증이 실패했는데 오류를 버리면 같은 위험이 있다. 큰 파일(맵)은 전부 내려받으므로 시간을 잡고 timeout 을 건다. 이 방법은 ref 의 내용만 읽는다. 실행 중인 에디터나 빌드가 어느 커밋을 썼는지는 알려 주지 않는다.

## 점검

- smudge 한 출력 크기가 포인터보다 훨씬 크다(포인터는 약 130바이트이고 `version https://git-lfs.github.com/spec/v1`로 시작한다).
- 출력에 그런 에셋이라면 반드시 들어 있는 문자열이 있다. 예를 들어 Unreal 패키지의 script 클래스(`grep -a -o "/Script/[A-Za-z]*\.[A-Za-z_]*"`). 양성 대조는 검색이 맞을 수 있었음을 보여 준다.
- working tree 검색의 커밋과 smudge 한 파일의 ref 를 따로 보고하고, smudge 하지 않은 변경 파일은 미확인으로 적는다.

## 근거

- Git LFS 매뉴얼, `git lfs help smudge`(git-lfs 3.5.1): 표준 입력에서 포인터를 읽어 큰 파일 내용을 표준 출력에 쓰고, 필요하면 내려받으며, `lfs.fetchinclude`/`lfs.fetchexclude`로 제외된 포인터는 그대로 출력에 복사한다. 온라인 사본: https://github.com/git-lfs/git-lfs/blob/main/docs/man/git-lfs-smudge.adoc
- 작업 확인, 2026-11-30, Windows, git-lfs 3.5.1: 한 Unreal 프로젝트에서 체크아웃한 Content 트리의 클래스 이름 검색은 0개 파일이었고, 원격 main 브랜치 쪽으로 바이너리 에셋 148개가 달랐다. 바뀐 Blueprint 패키지 2개를 그 ref 에서 smudge 했다. 하나는 44,680바이트(포인터가 아님)였고 script 클래스로 `/Script/Engine.Actor`와 `/Script/Engine.Blueprint`가 나왔으므로, 그 파일에서 클래스 이름 0건은 유효한 음성 결과였다. 맵을 포함한 나머지 변경 파일은 그 확인에서 smudge 하지 않았다.
