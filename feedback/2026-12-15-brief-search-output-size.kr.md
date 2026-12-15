# 피드백: brief 검색 출력의 대부분을 연결되지 않은 원본 확인 정보가 차지한다

- 날짜: 2026-12-15
- 사용한 OneStep 버전: 1d217a8, 항목 562개
- 관련 스킬과 지침: vegabond-knowledge, skills/vegabond-knowledge/scripts/search.py, agents/vegabond-agent.md (지식 적용 체크포인트)
- 종류: 문제
- 상태: received
- 작업 맥락: 연결된 게임 프로젝트에서 한 읽기 전용 조사. 렌더링 지식 항목을 훑고 성능 작업에 쓸 수 있는 항목을 골랐다.

## 기대와 관찰

기대: `--store each --brief`로 한 쌍 검색을 하면 여러 질의 결과를 도구 결과 하나에서 읽을 수 있을 만큼 짧은 목록이 나온다. 그래야 상세를 열기 전에 후보를 비교할 수 있다.

관찰 (AI 관찰): 셸 호출 한 번에 `--domain code --store each --brief --limit 6 --no-cache`로 질의 네 개를 실행하니 57.6 KB가 나왔다. 호스트가 결과를 2 KB 미리보기로 잘랐다. 그 미리보기에는 결과 하나만 들어 있었고, 대부분은 연결되지 않은 등록 원본 아홉 개에 대한 `caveats` 문장과 `source_checks` 배열이었다. `--limit 3`으로 질의 하나만 실행해도 8.3 KB였다.

영향: 첫 검색에서 쓸 수 있는 후보 목록을 얻지 못했다. `id` 값만 출력하는 작은 필터 스크립트를 만들어 검색을 다시 실행했다.

## 근거와 추정 원인

- 명령 형태: `python skills/vegabond-knowledge/scripts/search.py search --project <checkout> --query "<terms>" --domain code --store each --brief --limit 6 --no-cache`.
- 첫 결과는 `K-CODE-PERFORMANCE-MEASUREMENT`였다. brief 행에 `SRC-UE-LAB-*` 식별자 아홉 개가 각각 두 번 나왔다. 한 번은 `caveats` 문장에, 한 번은 필드 일곱 개짜리 `source_checks` 객체에 있었고 값은 모두 `unbound` 또는 `not_checked`였다.
- 추정 원인: brief 모드가 원본별 확인 객체를 그대로 유지한다. 작업 프로젝트에 연결되지 않은 등록 원본이 많은 항목에서는 이 필드가 요약보다 크다. 스크립트를 읽어 확인하지는 않았다.
- 확인하지 않은 것: 원본 확인을 끄는 옵션이 이미 있는지, 등록 원본이 없는 항목에서는 크기가 어떤지.

## 개선 제안

brief 모드에서는 원본별 객체 대신 상태별 개수 하나만 보여 주고 (예: `sources: 9 unbound`) `caveats`의 식별자 반복 목록을 뺀다. 전체 객체는 brief가 아닌 출력과 원본을 명시적으로 요청한 경우에 유지한다. 확인 방법: 같은 네 질의 호출이 몇 KB 안에 들어오면서 반환된 모든 `id`, `summary`, 저장소가 보여야 한다.

## 검토와 검증

처리 중에 관리자가 작성한다.
