# 현재 검색 결과에서 필수 항목 누락

- 날짜: 2026-12-11
- 사용한 버전: 854d93f에 로컬 변경이 있는 상태, 기준 항목 285개
- 관련 스킬: vegabond-knowledge
- 유형: 문제
- 상태: verifying
- 작업 맥락: Windows와 Python 3.12.3에서 로컬 회귀 검사 수행

## 기대 동작과 관찰 결과

저장소에서 정한 개수 안에 필수 ID가 포함되지 않았다. [공통 검사](../skills/vegabond-knowledge/tests/retrieval_cases.json)는 58/59, [게임 확장 검사](../skills/vegabond-knowledge/tests/game-application/extended-retrieval-cases.json)는 20/25, [네이티브 검사](../skills/vegabond-knowledge/tests/game-application/native-retrieval-cases.json)는 140/150이었다. 검사 사이에 중복 질문이 있다. 주제에 맞는 자료가 있어도 빈 목록을 반환할 수 있었다.

## 근거와 원인 가설

각 검사 파일을 python -B skills/vegabond-knowledge/scripts/search.py evaluate --project . --no-cache --cases 뒤에 지정해 실행했다. 게임 영역의 연막 시야 질문에는 검색어 두 그룹 이상이 일치해야 한다는 조건이 적용돼 결과가 없었다. 연막만 검색하면 K-GAME-TECH-VOLUME이 첫 번째였다. [일치 기준](../skills/vegabond-knowledge/scripts/search.py)과 다른 표현에 대한 대응 범위가 점검 대상이었다. 코드 영역의 UObject GC 질문에서는 상위 세 개에 들어야 하는 K-CODE-RESOURCE-OWNERSHIP이 4위였다. 두 실패의 양상은 달랐다.

## 개선 제안

순위나 일치 기준을 변경할 때 원문 질문과 무관한 결과를 배제하는 대조 사례를 함께 실행한다. 원문과 핵심어 재검색의 결과를 구분해 기록한다. [이전 검색 잡음 조사](2026-11-30-natural-language-retrieval-noise.md)와 함께 확인한다.

## 검토 및 검증

한영 검색 용어, 복합 주제 인식, 일반 표현만 남은 질문의 처리를 수정했다. 질문, 정답 ID와 결과 개수 제한은 유지했다. 수정 후 연막 시야 질문 원문에서 K-GAME-TECH-VOLUME이 1위, UObject GC 질문에서 K-CODE-RESOURCE-OWNERSHIP이 3위였다.

[저장소 회귀 검사](../skills/vegabond-knowledge/tests/test_published_references.py)가 기존 평가 세트 8개를 실행한다. 실제 항목 285개에서 이전 실패와 음성 대조를 포함해 296회 모두 통과했다. 세트 사이에 중복이 있어 새 질문에 대한 정확도 추정에는 사용할 수 없다. 별도의 1,050개 항목 SQLite 검사에서도 14개 사례와 단일 파일 변경 감지가 통과했다. 유지보수자의 독립 검토를 기다린다.
