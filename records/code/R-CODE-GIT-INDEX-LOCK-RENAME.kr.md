---
id: R-CODE-GIT-INDEX-LOCK-RENAME
title: "중단된 Windows 체크아웃 뒤 인덱스와 ref 확인"
summary: "Git for Windows 에서 switch 가 중간에 멈추면 파일은 바뀌었는데 인덱스는 대기 중이거나 옛 상태이고 HEAD 는 옛 브랜치를 가리킬 수 있다. 복구 방법을 정하기 전에 실제 상태를 살피고, 작업 트리가 실제로 담은 커밋을 고정한다."
kind: error
scope: "Git for Windows, Git LFS 필터가 있는 작업 트리에서 중단된 체크아웃(git switch, git restore). 다른 Git 클라이언트가 인덱스를 잡거나 주기적으로 읽을 수 있는 상황"
keywords: ["Git for Windows","index.lock","unable to write new index file","could not write index","stash failed","GIT_INDEX_FILE","reflog","symbolic-ref","read-tree --reset","HEAD","git worktree","Git LFS","auto-fetch","remote-tracking ref","인덱스"]
status: resolved
checked_at: '2026-12-08'
trigger: "Git GUI 클라이언트, IDE 의 Git 연동, 상태 캐시 프로세스가 도는 동안 큰 Windows 작업 트리에서 브랜치를 바꿀 때, 또는 인덱스 재시도 프롬프트가 입력을 받을 수 없을 때"
symptom: "switch 가 작업 트리 파일은 바꿨지만 HEAD 는 옛 브랜치를 가리키고 인덱스가 맞지 않았다. 이후 사례에서는 switch, merge, add 에서 'fatal: unable to write new index file', 'could not write index', 'fatal: stash failed' 가 나왔고, 재시도하거나 Git GUI 클라이언트를 닫자 사라졌다"
cause_status: suspected
prevention: "큰 switch 나 merge 전, 그리고 복구 첫 단계로 다른 Git 클라이언트(Git GUI 클라이언트부터)를 닫거나 멈춘다. 대상 커밋 해시는 remote-tracking ref 를 다시 읽지 말고 fetch 출력에서 가져온다. 실패 뒤에는 고치기 전에 HEAD, 인덱스, 작업 트리를 따로 살핀다"
prevention_status: proposed
---

## 기대와 관찰

브랜치 전환은 작업 트리, 인덱스, HEAD 를 함께 바꿔야 한다. 처음 두 사례에서는 작업 트리만 대상 커밋에 이르고 인덱스와 HEAD 는 이르지 못했다. 세 번째에서는 전환은 끝났고 그 뒤 인덱스 쓰기가 실패했다.

- 2026-11-18: 체크아웃이 인덱스 교체 단계에 이르렀지만 재시도 프롬프트가 입력을 받을 수 없었다. 작업 트리, 인덱스, 브랜치 ref, 심볼릭 HEAD 가 서로 다른 단계에 멈췄다.
- 2026-12-02: 비대화형 `git switch --no-track -c <new> <remote>/<base>` 가 `fatal: unable to write new index file` 을 냈다. 작업 트리 파일은 이미 기준 커밋이었고 HEAD 는 이전 브랜치를, 인덱스는 이전 브랜치 내용을 담고 있어 파일 수백 개가 수정됨으로 보였다. 같은 시간대에 단일 인덱스 쓰기(`git update-index`, `git restore`)가 실패와 성공을 오갔다. Git GUI 클라이언트 여럿, IDE 의 Git 연동, Git 상태 캐시 프로세스가 돌고 있었다.
- 2026-12-07: 전환 자체는 성공했지만 그 뒤 단일 인덱스 쓰기가 모두 실패했다. `git update-index --skip-worktree <file>` 이 몇 분 동안 일곱 번 넘게 `fatal: Unable to write new index file` 을 냈고, `git status` 로 갱신한 뒤나 명령 샌드박스 밖에서도 같았다. `index.lock` 은 남지 않았고 디스크 여유도 충분했다. Git GUI 클라이언트 하나와 Git 상태 캐시 프로세스가 돌고 있었다.
- 2026-12-08: 로컬 추적 파일 수정이 있는 브랜치에서 `git checkout`, `git merge`, `git add` 가 `could not write index` 나 `fatal: unable to write new index file` 로 거듭 실패했다. 로컬 수정을 잠시 치우려던 merge 는 `fatal: stash failed` 를 냈다. Git GUI 클라이언트, Git 상태 캐시 프로세스, Git 연동이 있는 IDE 둘이 돌고 있었다. Git GUI 클라이언트만 닫은 뒤 다음 `git add` 가 첫 시도에 성공했고, merge 와 이후 커밋도 더 실패하지 않고 끝났다.

## 원인과 해결

처음 두 사례에서 의심한 원인: Git 이 `index.lock` 을 `index` 위로 이름 바꾸는 순간 다른 프로세스가 인덱스 파일을 열고 있었고, 삭제 공유 없이 열린 핸들이 있으면 Windows 는 이를 거부한다. 핸들을 잡은 프로세스는 끝내 밝히지 못했다. 2026-12-07 사례는 이 설명을 약하게 한다. 실패한 두 시도 사이에 `.git/index` 를 공유 없이 읽기 쓰기로 여는 것이 성공했으므로 그 순간에는 열린 핸들이 없었다. Git 추적에도 마지막 쓰기 실패 말고 다른 오류는 없었다. 그 사례의 원인은 알 수 없다. 플래그 변경은 포기하고 수정한 파일을 `git status` 에 보이는 채로 두었다.

2026-12-08 사례는 Git GUI 클라이언트를 가리킨다. 다른 것은 건드리지 않고 그것만 닫자 여러 명령에 걸친 실패가 끝났고, 상태 캐시 프로세스와 IDE 는 계속 돌았다. 핸들 추적 없는 관찰 한 번이므로 원인은 여전히 의심 단계다. 백그라운드에서 인덱스를 갱신하거나 다시 쓰는 클라이언트라면, 핸들을 잡는다는 설명과 확인한 순간에는 열린 핸들이 없던 2026-12-07 결과 양쪽에 들어맞는다.

Git 의 인덱스는 경로와 객체를 스테이징한다. `index.lock` 은 대기 중인 교체본을 담을 수 있다. `GIT_INDEX_FILE` 은 다른 인덱스를 고르며, **사본**에서 읽기 전용 비교를 하게 해 준다. reflog 는 로컬 ref 이동을 기록하므로, remote-tracking ref 가 움직이기 전에 의도한 커밋을 가려낼 수 있다. `HEAD` 는 보통 체크아웃한 브랜치를 가리킨다. 잠금 파일을 오래된 것으로 해석하기 전에 그 잠금을 가진 작업 트리, 살아 있는 쓰기 프로세스, 로컬 수정, 의도한 커밋을 먼저 확인한다.

2026-12-02 복구. 옮길 로컬 수정은 없었고, 남아 있어야 하는 무관한 추적 파일 수정만 있었다:

1. 파일을 건드리지 않고 브랜치 ref 를 만들고(`git branch --no-track <new> <commit>`) HEAD 를 그쪽으로 돌렸다(`git symbolic-ref HEAD refs/heads/<new>`).
2. 작업 트리를 바꾸지 않고 그 커밋에서 인덱스를 읽었다(`git read-tree --reset <commit>`, `-u` 없이). 간헐적인 잠금 때문에 쓰기를 몇 번 다시 시도했다.
3. fetch 와 1단계 사이에 백그라운드 auto-fetch 가 remote-tracking ref 를 옮겨, 처음 쓴 `<commit>` 은 옮겨진 ref 에서 나왔고 작업 트리와 맞지 않았다. 파일 백여 개가 수정됨으로 보였다. 브랜치 ref 를 switch 가 실제로 쓴 커밋(앞선 fetch 가 출력한 해시)으로 옮기고 그 해시로 `git read-tree --reset` 을 다시 실행해 고쳤다.
4. 인덱스를 다시 만들면 `skip-worktree` 로 보호하던 파일은 그 플래그를 잃는다. 플래그를 다시 설정해야 했다.

## 재확인과 예방

2026-11-18: 두 인덱스 파일을 백업했고, 대기 중인 인덱스 사본이 의도한 커밋과 맞았으며, 쓰기 프로세스를 멈추고 확인한 인덱스와 브랜치/HEAD 를 확정했다. 결과 상태, 브랜치, 내려받은 LFS 내용, 잠금 상태를 확인했다.

2026-12-02: 3단계 뒤 `git status --short` 에는 의도한 소스 수정, 원래 있던 무관한 수정, 그리고 [R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED](R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED.md) 에서 따로 설명한 바이너리 파일 묶음만 나왔다. 브랜치에는 의도대로 upstream 이 없었다. 그냥 `git read-tree <commit>` 은 캐시된 파일 stat 정보를 버려서, 다음 `git status` 가 모든 파일을 LFS 필터로 다시 해시했고 큰 에셋 저장소에서 10분 넘게 걸렸다. 단일 트리로 `git read-tree --reset` 을 하는 것이 권하는 복구다.

재시도 프롬프트를 쓸 수 있으면 원래 작업이 끝나게 둔다. 손으로 마무리하면 체크아웃 훅이 빠질 수 있고, 옮길 로컬 수정이 있을 때는 커밋 트리를 맞추는 것만으로 모자라다.

2026-12-07: 인덱스 쓰기 실패는 해결하지 못했다. 경로를 지정해 스테이징해서, 보이는 로컬 수정이 커밋에 들어가지 않게 했다.

2026-12-08: Git GUI 클라이언트를 닫는 것이 복구였다. 이후 merge 는 일반 머지 커밋으로 했고 stash, reset, 브랜치 전환은 필요 없었다.

예방 단계(다른 Git 클라이언트 닫기, fetch 한 해시 고정, 상태를 나눠 살피기)는 여전히 제안 단계다. GUI 클라이언트를 닫자 진행 중이던 실패 하나가 풀렸지만, 실패 전에 해 보지 않았고 그것이 실패를 막는지 보여 주는 반복 실행도 없었다.

## 근거

- Windows 작업 트리 관찰 한 번, 2026-11-18.
- 작업 관찰 2026-12-02, Git for Windows, Git LFS 를 쓰는 큰 Unreal Engine 저장소: 실패한 switch, 간헐적인 `update-index` 와 `restore` 결과, 움직인 remote-tracking ref(전후 `git rev-parse`), 위에 적은 복구 뒤 상태.
- 작업 관찰 2026-12-07, git 2.45.1.windows.1, 같은 종류의 저장소: `git status` 전후의 반복된 `update-index` 실패, 마지막 쓰기 오류만 남긴 `GIT_TRACE2_EVENT` 출력, 실패 사이 `.git/index` 독점 열기 성공, 여유 공간 확인.
- 작업 관찰 2026-12-08, 같은 종류의 저장소: 실패한 `checkout`, `merge`(`fatal: stash failed`), `add` 명령, 돌던 클라이언트 프로세스, Git GUI 클라이언트를 닫은 직후 첫 시도에 성공한 `git add`.
- 공개 자료는 Git 용어를 정할 뿐, 일시적인 핸들의 정체를 밝히지 않는다. [Git glossary](https://git-scm.com/docs/gitglossary) · [git-reflog](https://git-scm.com/docs/git-reflog) · [git-read-tree](https://git-scm.com/docs/git-read-tree) · [작업 트리 분리](../../knowledge/code/K-CODE-GIT-ISOLATED-MERGE.md)
