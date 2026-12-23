# OneStep

언리얼 엔진 게임 클라이언트 프로그래머 vagabond가 만든 AI 작업 도구다. 프로젝트 결정과 실패 경험을 활용하고 결과에 맞는 검사를 선택한다. 작업 중인 프로젝트의 규칙과 원문을 우선하고 비공개 기록은 해당 프로젝트에 둔다.

## 사용 방법

실질적인 작업에서는 [Agent](agents/vegabond-agent.kr.md)와 [Scout](skills/vegabond-scout/SKILL.kr.md)를 함께 읽고 유효한 맥락을 재사용한다. 요청과 원문으로 해결되면 바로 수행한다. 실제 결과물과 중요한 한계를 확인한다. 사용자가 명시적으로 수락한 경우에만 수락으로 기록한다.

| 필요한 내용 | 선택 자료 |
| --- | --- |
| 프로젝트 관례와 결정, 이전 실패 | [지식](skills/vegabond-knowledge/SKILL.kr.md)과 관련 원문 |
| 코드 변경 | 기존 테스트, 실제 호출부, 복잡한 작업은 [코드](skills/vegabond-code/SKILL.kr.md)와 [설계](skills/vegabond-code-design/SKILL.kr.md) |
| 상태와 실패, 재시도 | 현재 계약을 확인하고 [코드 검사](skills/vegabond-review/references/code.kr.md) |
| 작품 연속성과 독자 반응 | [소설](skills/vegabond-fiction/SKILL.kr.md), 구조가 열려 있으면 [설계](skills/vegabond-fiction-design/SKILL.kr.md) |
| 분야별 검토 | [검토](skills/vegabond-review/SKILL.kr.md)에서 해당 분야만 선택 |
| 중요한 통합, 출시, 데이터 손실 | [단계별 검증](agents/references/work-lifecycle.kr.md), 실행 증거 도구는 선택 사항 |

계획, 학습, 이미지, 음향, 발표, 자기소개서, 한국 법령, 명시적인 프롬프트 개선 요청도 지원한다. 생성·수정·조사 공통 원칙은 Agent에 통합했다. 이전 작업 스킬을 직접 부르던 경우 Agent와 Scout를 사용한다. 기존 실시간 연결은 같은 경로를 사용한다. 복사 설치는 새 배포본으로 갱신한다. [네 조건 실측과 한계](benchmarks/reform.kr.md)

## 지식과 기록

재사용 가능한 결정과 실험은 knowledge, 실패와 재검사는 records, 중요한 작업 전략 문제는 feedback에 보관한다. 적용 범위와 근거, 불확실성을 보존한다. 허용된 변경만 저장 절차에 따라 적용한다.

추가 패키지 없이 Python 3.9 이상에서 다음처럼 후보를 찾는다. 연결한 프로젝트에서는 현재 프로젝트에서 실행하고 스크립트 경로만 체크아웃 기준으로 지정한다.

```sh
python skills/vegabond-knowledge/scripts/search.py find --project . --store records --query "duplicate stop"
```

저장소 부재와 검색 결과 없음은 구분된다. 적용 전 원문을 확인한다. 동의어, 순위, 필터, 관계, 출처 검증에는 PyYAML 기반 상세 검색을 사용한다.

## 연결과 유지보수

PC마다 이 저장소에서 `python link_project.py --register`를 한 번 실행한 뒤 대상 프로젝트의 새 대화에서 연결을 요청할 수 있다. 형제 폴더라면 다음처럼 연결하고 검사한다.

```sh
python OneStep/link_project.py "My Game"
python OneStep/link_project.py "My Game" --check
```

개인용 연결은 두 명령에 `--local`을 추가한다. [연결 안내](docs/linked-projects.kr.md)와 [배포판](portable/README.kr.md)을 참고한다. 카탈로그를 변경하면 해당 분야를 다시 빌드하고 바뀐 번역을 생성한 다음 검사한다.

```sh
python skills/vegabond-knowledge/scripts/catalog.py build --project . --domain fiction
python skills/vegabond-knowledge/scripts/catalog.py check --project . --domain fiction --strict
python -m unittest discover -s skills/vegabond-knowledge/tests -v
```

영문 지침과 지식이 기준이며 한국어 번역은 사람용이다. 한국어 창작 원고와 작업 결과물은 이 번역 제한에 해당하지 않는다. Windows의 별도 Codex CLI는 [실행 안내](tools/codex_cli.md)를 따른다.
