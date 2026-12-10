# 피드백: `*.md` 필터로 내용 검색을 하면 사람용 번역본이 함께 나온다

- 날짜: 2026-12-08
- 사용한 OneStep 버전: d0807fa (다른 세션의 커밋되지 않은 변경이 있는 작업 트리)
- 관련 스킬/지침: 사용자 수준 규칙 "OneStep 체크아웃의 `*.kr.md` 파일은 읽거나 검색하거나 불러오지 않는다"; skills/vegabond-knowledge/SKILL.md; skills/vegabond-knowledge/references/storage.md
- 종류: problem
- 상태: received
- 작업 맥락: 게임 프로젝트에서 읽기 전용 리팩터링 조사를 하고, 마지막에 지식 항목 네 개를 저장하고 code 카탈로그를 다시 만들었다. 카탈로그 번역 단계를 찾으려고 knowledge 스킬 폴더를 검색했다.

## 기대와 관찰

기대: OneStep 스킬 폴더 안에서 지침 문장을 검색하면 영문 원본만 나와서, 따로 신경 쓰지 않아도 "번역본을 불러오지 않는다" 규칙이 지켜진다.

관찰: 에이전트가 `skills/vegabond-knowledge`를 파일 필터 `*.md`로 내용 검색했다. 이 필터는 `*.kr.md`에도 맞으므로, 결과에 `references/storage.kr.md`의 일치 행(앞뒤 문맥 포함)이 들어왔다. 에이전트는 열 생각이 없었는데 번역 내용이 문맥에 들어왔고, 결과를 읽은 뒤에야 알아챘다. 영향: 번역 규칙이 조용히 깨진다. 벤치마크나 평가 실행이라면 이 규칙이 깨끗하게 지키려는 입력이 오염된다.

## 근거와 추정 원인

최소 재현: 체크아웃에서 경로 `skills/vegabond-knowledge`, glob `*.md`로 `catalogs_written|human translation`을 내용 검색한다. `references/storage.md`와 `references/storage.kr.md` 양쪽에서 일치가 나온다.

추정 원인: 지침을 따르지 않은 것이 아니라 지침의 빈틈이다. 규칙은 무엇을 읽지 말지 말하지만 안전하게 검색하는 방법은 말하지 않고, "Markdown 파일"에 가장 자연스러운 필터(`*.md`, `**/*.md`)가 번역본을 포함한다. 피드백 안내에 이미 "AI 읽기/검색에서 `*.kr.md`를 제외한다"는 줄이 있지만, 유지보수자 절에 있고 구체적인 필터를 주지 않는다.

## 개선 제안

knowledge 스킬(검색 절)과 에이전트 계약에 임시 검색용 안전 패턴 하나를 구체적으로 적는다. 예: 제외 glob `!*.kr.md`를 더한다(ripgrep `--glob '!*.kr.md'`, 또는 `grep --exclude='*.kr.md'`). 또는 이미 번역본을 건너뛰는 동봉 `search.py`를 우선 쓴다. 확인: 위 재현을 제안한 필터로 돌렸을 때 `.kr.md` 경로가 나오지 않는다.
