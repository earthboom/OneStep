# 중복 클론을 지우기 전에 stash, 푸시 안 한 커밋, 그 LFS 파일을 보존하기

- **ID:** K-CODE-GIT-LFS-PRESERVE-LOCAL-WORK-BEFORE-CLONE-DELETE
- **요약:** 같은 원격을 쓰는 다른 클론이 있는 상태에서 클론 하나를 지우기 전에, 어떤 원격에도 없는 작업(stash, 원격 ref 에서 닿지 않는 커밋, 무시된 개인 파일)을 찾는다. 그 커밋은 남는 저장소에 백업 ref 로 가져오고, 커밋이 가리키는 LFS 객체는 따로 복사한다. ref 를 fetch 하면 Git 객체는 옮겨지지만 LFS 내용은 옮겨지지 않기 때문이다.
- **종류:** method
- **범위:** 한 컴퓨터에 같은 원격의 클론이 둘 이상 있고 그중 하나를 지우는, Git LFS 를 쓰는 Git 저장소
- **상태:** active, 확인일 2026-12-14
- **환경:** Windows 11, Git for Windows 와 Git LFS

## 지침

- **이 클론에만 있는 것을 찾는다.** 원격 브랜치는 안전하다. 다음은 아니다.
  - 로컬 브랜치에서는 닿지만 어떤 원격 ref 에서도 닿지 않는 커밋: 로컬 브랜치마다 `git rev-list --count <branch> --not --remotes`
  - 모든 stash(`git stash list`). stash 는 첫째 부모가 기준 커밋, 둘째 부모가 index, 선택적인 셋째 부모가 추적 안 된 파일인 커밋이다.
  - 저장소가 추적하지 않는 무시된 개인 파일(로컬 에이전트 설정, 에디터 `Saved` 설정, 개인 노트 폴더)
  - 이 클론에 연결된 워크트리(`git worktree list`). 클론과 함께 사라진다.
- **커밋은 패치가 아니라 ref 로 옮긴다.** 지울 클론에서 stash 와 푸시 안 한 커밋마다 임시 ref 를 건다(`git update-ref refs/<export>/<name> <sha>`). 그다음 남는 저장소에서 `git fetch --no-tags <옛 클론 경로> "+refs/<export>/*:refs/backup/<name>/*"` 를 실행한다. 이렇게 하면 stash 의 index 커밋과 추적 안 된 파일 커밋까지 부모 전체가 복사되고, 두 저장소의 index 와 작업 트리는 건드리지 않는다. 이후 `git stash show` 와 `git stash apply` 는 백업 ref 를 바로 받는다.
- **LFS 내용은 따로 복사한다.** fetch 는 포인터 파일만 옮긴다. 백업한 커밋마다 부모와 diff 하고(stash 는 index 커밋도 기준 커밋과 diff), 바뀐 blob 을 읽어 LFS 포인터이면 옛 클론의 `.git/lfs/objects/<o[0:2]>/<o[2:4]>/<oid>` 를 남는 저장소로 복사한다. 저장소 밖에도 사본을 둔다. `git lfs prune` 은 최근 ref 와 푸시 안 된 ref 로 남길 객체를 정하므로, 브랜치가 아닌 백업 ref 가 객체를 지켜 주지 못할 수 있다.
- **사용이 끝난 뒤에 지운다.** 클론 안의 파일로 시작한 프로세스(예: 플러그인 폴더에서 띄운 도구 서버)와 작업 폴더가 클론인 세션은 Windows 에서 파일을 잡고 있다. 클론을 가리키는 설정을 먼저 바꾸고, 그 프로세스를 끝낸 뒤 지운다.

## 적용 조건과 예외

- ref 이름은 유효해야 한다. stash 메시지에서 `[A-Za-z0-9_.-]` 밖의 문자를 바꿔 만든다.
- 옛 클론 저장소에 객체가 없는 LFS 포인터는 원래 로컬에 없던 것이다. 삭제로 잃은 것으로 보지 말고 기록해 둔다. 원본 바이너리를 포인터로 바꾸기만 한 stash 에는 내용 변경이 없다.
- 이미 원격 ref 에서 닿는 커밋은 로컬 브랜치의 upstream 이 사라졌어도 백업할 필요가 없다.

## 점검

- 각 백업 ref 가 원래 SHA 를 가리킨다(`git rev-parse refs/backup/...` 이 원래 stash 나 브랜치 SHA 와 같다).
- 남는 저장소에서 `git stash show --stat <백업 ref>` 가 예상 파일 수를 보여 준다.
- 복사한 LFS 파일마다 SHA-256 이 파일 이름과 같다. 남는 저장소와 바깥 사본 둘 다 확인한다.
- 지우기 전에, 실행 중인 프로세스의 명령줄이나 실행 파일 경로에 그 클론이 나오지 않는다.

## 근거

- 작업 점검, 2026-12-14: stash 48개와 푸시 안 한 커밋 1개가 있던 중복 Unreal 프로젝트 클론을 이 방법으로 백업한 뒤 지웠다. 백업 ref 49개가 모두 원래 SHA 와 맞았고, LFS 객체 196개(약 4MB)를 복사해 해시를 확인했으며 불일치는 0개였다. stash 하나의 포인터 2개는 로컬 객체가 없었고, 그 stash 는 원본 바이너리를 포인터로 바꾸기만 한 것이었다(`R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED` 참고). 클론의 플러그인 폴더에서 띄운 도구 서버 프로세스 20개는 설정 경로를 바꾼 뒤 끝내야 했다.
- Git 문서: `git stash`(stash 커밋 구조, 커밋 적용), `git fetch`(refspec), Git LFS 명세(포인터 형식 `version`/`oid sha256:`/`size`, 로컬 객체 배치). 브랜치가 아닌 ref 에 대한 `git lfs prune` 의 보존 동작은 시험하지 않았다.
