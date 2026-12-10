# filter=lfs 로 추적하지만 원본 블롭으로 커밋된 파일은 바이트가 같아도 수정됨으로 보인다

- ID: R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED
- 종류: error
- 상태: resolved, 확인일 2026-12-02
- 범위: .gitattributes 로 Git LFS 를 쓰는 Git 저장소에서, 속성이 적용되기 전에 커밋됐거나 필터 없이 커밋된 바이너리 파일. Git for Windows 에서 관찰했다.
- 발생 조건: LFS 속성이 걸렸지만 원본 블롭으로 저장된 파일이 있는 저장소에서, index 의 캐시된 stat 정보가 사라진 뒤(read-tree 로 index 재생성, 새 clone, 타임스탬프 변경) git status 를 실행할 때
- 증상: 아무도 고치지 않은 바이너리 파일 몇 개가 수정됨으로 보인다. 파일에 대한 git hash-object 결과는 커밋된 블롭과 다르지만, 파일 바이트는 git cat-file blob HEAD:<path> 와 같다.
- 원인 확신도: confirmed
- 예방: 설명할 수 없는 바이너리 변경을 스테이징하거나 되돌리기 전에 git cat-file blob HEAD:<path> 와 파일 바이트를 비교하고, 커밋된 블롭이 LFS 포인터인지 확인한다. (proposed)
- 요약: 경로에 Git LFS 필터 속성이 있는데 커밋된 블롭이 LFS 포인터가 아니라 원본 파일이면, 작업 트리 바이트가 커밋된 블롭과 같아도 git status 가 수정됨으로 보고한다. 이런 파일을 수정으로 다루기 전에 원본 바이트를 비교한다.

## 기대와 관찰

고치지 않은 파일은 `git status`에 나오지 않아야 한다. index 를 다시 만든 뒤 바이너리 에셋 파일 7개가 수정됨으로 나타났다. 마지막 쓰기 시각은 일주일 전이었고, 어떤 작업도 이 파일들을 쓰지 않았다. `git check-attr filter`는 이 파일들에 `lfs`를 보고했다. HEAD 의 커밋된 블롭은 약 130바이트짜리 LFS 포인터가 아니라 바이너리 파일 전체(약 11 KB)였고, 관련된 모든 커밋에서 같은 블롭이었다.

## 원인과 해결

메커니즘을 확인했다. `filter=lfs`가 걸린 경로에서 Git 은 작업 트리 파일을 index 와 비교하기 전에 LFS clean 필터에 통과시키므로, 비교 대상은 LFS 포인터가 된다. 커밋된 블롭은 원본 파일이라 포인터와 블롭은 절대 맞지 않고, 파일은 수정됨으로 보고된다. 근거: clean 필터를 적용하는 `git hash-object <path>`는 `git rev-parse HEAD:<path>`와 다른 id 를 냈고, `git cat-file blob HEAD:<path> | cmp - <path>`는 7개 파일 모두 바이트가 같다고 보고했다.

전에는 index 의 캐시된 stat 정보(크기와 타임스탬프) 덕분에 `git status`가 파일을 다시 읽지 않고 넘어가서 증상이 숨어 있었다. index 를 다시 만들면서 그 캐시가 사라져 불일치가 드러났다.

파일은 바꾸지 않았다. 작업의 커밋에서 뺐다. 이 파일들을 진짜 LFS 포인터로 바꾸는 일은 그 에셋을 맡은 쪽의 별도 정리다.

## 재확인과 예방

수행한 재확인: 나열한 파일마다 위의 바이트 비교, 필터 속성, 블롭 크기를 확인했다. 제안하는 예방은 설명할 수 없는 바이너리 변경을 스테이징하거나 되돌리거나 보고하기 전에 같은 비교를 기본 단계로 하고, 커밋된 블롭이 `version https://git-lfs.github.com/spec/v1`로 시작하는지 확인하는 것이다. 아직 다른 작업에서 관문으로 써 보지 않았다.

관련: 이 현상이 드러난 [중단된 체크아웃 복구](R-CODE-GIT-INDEX-LOCK-RENAME.md), [다른 ref 의 LFS 내용 읽기](../../knowledge/code/K-CODE-GIT-LFS-READ-AT-REF.md).

## 근거

- 2026-12-02 작업 관찰, Git for Windows, 큰 Unreal Engine 저장소: 7개 파일 각각에 대해 `git check-attr filter`, `git hash-object`, 세 커밋에서의 `git rev-parse <commit>:<path>`, 파일 크기와 쓰기 시각, `git cat-file blob HEAD:<path>`와의 `cmp`.
- Git LFS 는 Git 의 clean, smudge 필터 메커니즘을 쓴다: [gitattributes, filter](https://git-scm.com/docs/gitattributes#_filter) · [Git LFS specification](https://github.com/git-lfs/git-lfs/blob/main/docs/spec.md)
