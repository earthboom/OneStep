# 지식과 문제 기록

[프로젝트 원문](references/project-sources.md)으로 충분하면 바로 처리한다. 허용된 저장소에서 방법과 결정은 knowledge, 재발 위험은 records, 둘 다 필요하면 양쪽을 확인한다. 해결된 사례도 고려한다.

## 찾기와 적용

작업 프로젝트에서 Python 3.9 이상으로 실행한다. 외부 연결에서는 스크립트의 절대 경로를 쓴다.

```sh
python skills/vegabond-knowledge/scripts/search.py lookup --project . --store records --query "duplicate stop" --no-cache
```

`lookup`은 ID의 파일명 또는 특징이 있는 API 기호부터 확인한다. 문장과 필터 조회는 PyYAML을 사용하는 [순위 검색](references/retrieval.md)을 따른다. PyYAML이 없으면 단순 질의는 경고와 함께 문자열 일치 후보만 반환한다. 필터에는 순위 검색이 필요하다. 문자열 검색은 `find`, 강제 순위 검색은 `search`, 저장소별 결과는 `--store each --brief`를 쓴다.

필요한 원문을 읽고 범위, 상태, 버전, 권한과 작동 원리를 현재 계약과 대조한다. 같은 증상은 검사 단서다. 다른 원인을 구별한 뒤 해결책을 적용한다. 조회 전에 `*.kr.md`를 제외한다.

## 부족한 근거 보완

접근 실패, 저장소 부재와 검색 결과 없음을 구분한다. 중요한 공백만 다른 용어나 독립 검사로 확인한다.

## 저장과 관리

비공개 사실은 해당 프로젝트에 둔다. 허용 범위에서 [경험 기록 기준](references/experience.md)과 [저장 규칙](references/storage.md)을 적용해 확인된 선택, 재사용 가능한 실험과 재현 가능한 실패를 남긴다. 일상 로그와 추측한 사용자 성향은 저장하지 않는다.
