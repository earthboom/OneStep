# 피드백: 지식 항목 하나를 더해도 도메인 카탈로그 전체를 다시 번역해야 한다

- 날짜: 2026-11-27
- 사용한 OneStep 버전: aba063e, 다른 세션의 미커밋 작업 트리 변경 포함
- 관련 스킬과 지침: skills/vegabond-knowledge/references/storage.md (카탈로그 갱신과 검증, 저장 순서)
- 종류: problem
- 상태: received
- 작업 맥락: 게임 프로젝트 구현 작업, 넘길 때 code 도메인 지식 항목 하나를 새로 저장

## Expected and observed

기대: 새 지식 항목 하나를 저장하는 비용은 대략 항목, 번역, build, check 정도다.

관찰: 행 하나를 더하자 `build` 가 `knowledge/code/index.md`(약 54 KB, 53행)를 다시 썼다. 저장 순서는 그 카탈로그 전체의 사람용 번역을 옛 번역을 읽지 않고 영어에서 다시 만들게 한다. 맡긴 에이전트가 약 6분, 약 16만 4천 토큰을 썼고, 나머지 저장 작업을 합친 것보다 많았다. 그 뒤 `check` 는 오류 0, 경고 0으로 통과했다.

`2026-11-25-full-catalog-retranslation-cost.md` 와 같은 문제다. 이 보고서는 원인이 아니라 두 번째 발생과 측정한 비용을 더한다.

## Evidence and suspected cause

- 지침을 따랐다: 항목과 번역 작성, `build` 가 `catalogs_written` 에 `knowledge/code/index.md` 를 냈고, 전체 번역을 영어에서 다시 만들었고, `check` 가 통과했다.
- 번역 에이전트는 항목 ID 로 번역을 끼워 넣는 스크립트로 결과를 조립했다. 행 단위 내용은 안정적이고 바뀐 행만 새 번역이 필요하다는 뜻으로 보인다.
- 추정 원인: 옛 번역을 읽지 못하게 하는 규칙 때문에 바뀌지 않은 행을 다시 쓸 수 없어, 비용이 변경 크기가 아니라 카탈로그 크기에 비례한다.

## Suggested improvement

`build` 가 더해지거나 바뀐 행 ID 만 번역 작업 목록으로 내고, 도우미가 번역된 행을 ID 로 한국어 카탈로그에 끼워 넣게 한다. `check` 는 영어 카탈로그의 모든 행 ID 가 번역에 한 번씩 있는지 확인한다. 개선을 가려낼 점검: 50행 카탈로그에 항목 하나를 더하면 번역 diff 가 그 행과 머리글 수에만 그친다.

## Review and verification

관리자가 처리할 때 채운다.
