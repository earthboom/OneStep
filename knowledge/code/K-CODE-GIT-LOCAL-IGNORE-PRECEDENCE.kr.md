---
id: K-CODE-GIT-LOCAL-IGNORE-PRECEDENCE
title: 하위 .gitignore 가 부정 패턴으로 다시 포함시키는 경로를 로컬에서만 Git 밖에 두기
summary: $GIT_DIR/info/exclude 의 패턴은 작업 트리 안 .gitignore 의 !dir/** 같은 부정 패턴에 진다. 그래서 경로가 추적되지 않은 채 계속 보인다. 로컬 무시 줄은 같은 .gitignore 의 부정 줄 뒤에 넣고, git check-ignore -v 로 확인할 때는 종료 코드가 아니라 보고된 패턴을 읽는다.
kind: reference
scope: 커밋된 .gitignore 가 디렉터리(예 공용 도구나 스킬 폴더)를 다시 포함시키고, 한 사용자가 개인 하위 폴더를 커밋에서 빼야 하는 Git 작업 트리
keywords: [git, gitignore, ".git/info/exclude", info/exclude, negation, "!dir/**", precedence, check-ignore, "git check-ignore -v", local-only, untracked, personal files, skip-worktree, "git update-index --skip-worktree", "git ls-files -v", "would be overwritten by checkout", git switch]
status: active
checked_at: "2026-12-02"
context:
  git: "2.45.1.windows.1"
  platform: Windows
---

## 지침

Git 은 여러 곳의 무시 패턴을 정해진 우선순위로 읽는다. 작업 트리 안 `.gitignore` 의 패턴이 `$GIT_DIR/info/exclude` 를 이기고, `info/exclude` 는 `core.excludesFile` 을 이긴다. 같은 수준에서는 마지막에 맞는 패턴이 이기고, 아래 수준 `.gitignore` 가 위 수준 것을 이긴다.

그래서 커밋된 `.gitignore` 가 `*` 다음에 `!skills/`, `!skills/**` 를 두면 `info/exclude` 에 `sub/skills/mine/` 을 넣어도 소용없다. 부정 패턴이 그 경로를 다시 포함시킨다. 개인 폴더를 로컬에만 두려면:

1. 부정 줄이 있는 같은 `.gitignore` 에, 부정 줄 뒤에 무시 줄을 넣는다(예 `skills/mine/`).
2. 그 `.gitignore` 수정도 작업 트리 변경이다. 커밋하지 않고 두거나, 팀이 그 규칙을 커밋하길 원하는지 묻는다. `git update-index --skip-worktree` 로 그 수정을 `git status` 에서 숨길 수 있다. 하지만 그 파일의 이후 upstream 변경도 숨기고, 브랜치를 바꿀 때 수정을 지켜 주지도 않는다. 파일 내용이 다른 커밋으로 `git switch` 나 `git checkout` 하면 `git status` 에는 아무것도 없는데도 "Your local changes to the following files would be overwritten by checkout" 로 멈춘다. 바꾸려면 로컬 수정 사본을 저장하고, `git update-index --no-skip-worktree <file>` 를 실행하고, `git checkout -- <file>` 로 파일을 되돌린 뒤 브랜치를 바꾼다. 그다음 새 버전 위에 수정을 다시 넣고 `--skip-worktree` 를 다시 건다.
3. 그 파일을 고칠 수 없으면 우선순위와 싸우지 말고 개인 폴더를 다시 포함되는 디렉터리 밖(예 사용자 수준 도구 디렉터리)에 둔다.

## 적용 범위와 예외

무시 규칙은 추적되지 않은 경로에 적용된다. 지침 2번의 skip-worktree 설명은 로컬에서 고친 추적 파일에 적용된다. 이미 추적되는 파일은 무시 규칙과 상관없이 계속 추적되므로 `git rm --cached` 나 다른 방법이 필요하다. 부모 디렉터리가 제외된 파일은 부정 패턴으로 다시 포함시킬 수 없다. 그래서 `!dir/**` 는 `dir/` 자체가 다시 포함될 때(`!skills/` 처럼)만 동작한다. 연결된 워크트리들은 `info/exclude` 를 함께 쓰지만 트리 안 `.gitignore` 는 각자 가진다. 그래서 커밋하지 않은 규칙은 필요한 워크트리마다 넣어야 한다.

## 점검

- `git check-ignore -v <path>` 를 실행하고 보고된 출처와 패턴을 읽는다. 종료 코드 0 은 어떤 패턴이 맞았다는 뜻일 뿐이다. `!` 패턴이 맞았다면 그 경로는 무시되지 않는다.
- `git status --short --untracked-files=all <dir>` 가 개인 파일을 더 이상 보여 주지 않는다.
- 숨은 로컬 수정이 있을 수 있는 트리에서 브랜치를 바꾸기 전에 `git ls-files -v | grep '^S'` 를 실행한다. 나온 파일은 모두 switch 를 막을 수 있는 skip-worktree 파일이고, 위의 저장, 해제, 되돌림, 재적용 순서가 필요하다.

## 근거

Git 문서 gitignore 의 "Pattern format" 절과 우선순위 목록(https://git-scm.com/docs/gitignore). 2026-11-25 git 2.45.1.windows.1 임시 저장소 재현: `sub/.gitignore` 에 `*`, `!.gitignore`, `!skills/`, `!skills/**` 를 두고 `.git/info/exclude` 에 `sub/skills/mine/` 을 넣자 `git check-ignore -v` 가 `sub/.gitignore:4:!skills/**` 를 보고했고(종료 코드 0) `git status` 는 여전히 `sub/skills/mine/SKILL.md` 를 보여 줬다. `sub/.gitignore` 에 `skills/mine/` 을 덧붙이자 `check-ignore` 가 그 줄을 보고했고 파일이 `git status` 에서 사라졌다. 실제 프로젝트의 개인 스킬 폴더에서도 같은 결과를 봤다. 무시 우선순위에 대해 추적 파일과 다른 Git 버전은 시험하지 않았다.

skip-worktree 의 switch 막힘, 2026-12-02 git 2.45.1.windows.1 임시 저장소 재현: `main` 에 커밋하고 두 번째 브랜치에서 바꾼 파일을 `main` 에서 로컬로 고치고 `--skip-worktree` 를 걸었다. `git status --short` 는 아무것도 출력하지 않았고, `git ls-files -v` 는 `S` 를 출력했고, 두 번째 브랜치로의 `git switch` 는 종료 코드 1 과 "would be overwritten by checkout" 메시지로 실패했다. 사본 저장, `--no-skip-worktree`, `git checkout -- <file>` 뒤의 switch 는 성공했다. 추적되는 지침 파일 끝에 로컬 전용 블록을 덧붙여 둔 실제 프로젝트 체크아웃에서도 같은 막힘이 있었다. 파일이 바뀌지 않은 커밋으로의 switch 는 시험하지 않았다.
