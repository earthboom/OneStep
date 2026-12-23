# 다른 프로젝트에서 OneStep 사용

## 로컬 프로젝트

[ZIP](OneStep-Project.zip)을 별도 폴더에 푼다. 대상 프로젝트 루트에 onestep-strategy를 복사하고 Codex는 AGENTS.md, Claude Code는 CLAUDE.md, Gemini CLI는 GEMINI.md의 해당 항목을 기존 지침 뒤에 추가한다. 별도 지침 파일을 쓰는 경우 실제 활성 파일에 추가한다. 새 세션에서 변경을 지배하는 프로젝트 원문과 확인할 동작, 전문 자료가 필요한지 질문하고 실제 파일 읽기와 대조한다.

Python 3.8 이상으로 압축을 푼 위치에서 다음처럼 설치할 수도 있다.

```sh
python install.py "D:/Work/My Project"
```

같은 버전의 재설치는 같은 항목을 건너뛴다. 새 버전 설치 전 이전 폴더를 따로 보존하고 수정사항을 검토한다. UTF-8이 아닌 지침은 편집기에서 병합한다. 비공개 프로젝트 기록과 연결은 배포본에 포함되지 않는다.

## ChatGPT 프로젝트와 Gemini Gems

[웹 파일](OneStep-Web.txt)을 프로젝트 자료 또는 Gem 지식으로 올린다. 실질적인 작업에서는 해당 파일의 Agent와 Scout부터 확인하고 프로젝트 자료를 우선하며 필요한 절만 사용하라고 지정한다. 제공한 문서에서 확인 가능한 지적이나 교정을 받아 점검한다. 빌드와 실행은 세션의 도구에 따라 달라진다. 새 버전은 파일을 교체한다.

## 게임 개발 자료

작업 프로젝트의 원문에서 부족한 부분이 있으면 game, code, records의 색인을 API와 증상으로 찾고 적용 조건과 근거를 읽는다. 현재 동작은 현 프로젝트에서 검증한다. 작업 프로젝트 루트에서 Python 3.9 이상으로 기본 검색이 가능하다.

```sh
python onestep-strategy/skills/vegabond-knowledge/scripts/search.py find --project onestep-strategy --store records --query "duplicate stop"
```

한국어 동의어와 순위에는 PyYAML을 추가한다.

```sh
python onestep-strategy/skills/vegabond-knowledge/scripts/search.py search --project onestep-strategy --query "메모리 풀링" --portable-library
```

## 배포 갱신

game-library.txt에서 포함 범위를 확인한다. 항목이 바뀌면 카탈로그를 먼저 갱신한다. OneStep에서 Python과 PyYAML로 `python portable/build.py` 후 `python portable/test_portable.py`를 실행한다. 생성한 두 파일을 사용한다.
