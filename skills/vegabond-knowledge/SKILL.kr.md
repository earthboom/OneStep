# 지식

[프로젝트 원본](references/project-sources.kr.md)부터 확인하고 문제가 해결되면 멈춘다. 허용된 저장소만 사용한다. 방법과 결정은 지식에서, 재발은 문제 기록에서 검색한다. 필요하면 둘 다 사용하고 해결된 사례도 포함한다.

## 검색과 종합

설정된 프로젝트에서는 [자동 경험 활용](references/automatic-experience.kr.md)을 따른다. 아래 조회 도구와 같은 디렉터리에서 스크립트의 절대 경로로 `recall.py --project . --query "증상 또는 결정"`을 호출한다. 관련 원본을 확인하고 필요하면 구성 요소와 기술 용어로 다시 검색한다. 훅은 후보를 제안한다. 훅이 없어도 같은 절차를 따른다.

작업 프로젝트에서 Python 3.9 이상으로 OneStep 스크립트를 실행한다. 연결된 경우 절대 경로를 사용한다.

```sh
python skills/vegabond-knowledge/scripts/search.py lookup --project . --store records --query "duplicate stop" --no-cache
```

`lookup`은 ID의 파일명이나 구별되는 API 기호를 먼저 확인한다. 문장과 필터 질의는 PyYAML을 사용하는 [순위 검색](references/retrieval.kr.md)을 거친다. PyYAML이 없으면 단순 질의는 경고와 함께 문자 일치 검색으로 전환한다. 필터에는 순위 검색이 필요하다. 문자 일치만 원하면 `find`, 순위 검색을 지정하려면 `search`, 저장소별 요약을 보려면 `--store each --brief`를 사용한다.

유용한 원본을 읽는다. 현재 요구사항에 맞춰 범위, 상태, 버전, 권위와 작동 원리를 확인한다. 비슷한 증상은 검사할 단서다. 해결법을 옮기기 전에 다른 설명도 검증한다. 검색 전에 `*.kr.md`를 제외한다.

## 지식 공백 해소

접근 실패, 저장소 부재, 빈 검색 결과를 구분한다. 중요한 공백은 초점을 좁힌 다른 질의나 독립적인 검사로 확인한다.

## 저장과 유지

비공개 사실을 로컬에 보존한다. 허용된 범위에서 확정된 선택과 재사용 가능한 실험, 재현 검사가 있는 실패에 [경험 기준](references/experience.kr.md)과 [저장](references/storage.kr.md)을 적용한다. 일상 기록과 추정한 사용자 성향은 생략한다.

[기록 도구](references/automatic-experience.kr.md)로 대기 중인 평가를 닫고 의미 있는 재사용 결과를 남긴다. 기준 원본의 권위를 유지한다.
