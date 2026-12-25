# OneStep 성능 평가

[5조건 실측](transfer.md)은 자체 문제 해결, 전문 지침 사용, 범위에 맞는 기록 찾기와 같은 기록을 직접 받은 경우를 구분한다. [응답 15건과 사용량](results/2026-12-25-transfer.json)을 참조한다. 채점 기준이 있는 [과제 파일](suites/transfer.json)은 시험 프로젝트에 두지 않는다.

## 실행

Git, Python 3.10 이상과 PyYAML이 있는 환경에서 저장소 루트를 기준으로 오프라인 실행한다. [실행기](transfer.py)는 [프로젝트 스냅샷과 실행](run.py), [근거 검증](report.py)을 재사용한다. 계획과 원본 세션은 Git에서 제외한 로컬 캐시에 둔다.

```sh
python -B benchmarks/transfer.py
python -B -m unittest discover -s benchmarks -p test_transfer.py
python -B -m unittest discover -s skills/vegabond-knowledge/tests
python -B portable/test_link_project.py
```

전체 오프라인 명령은 `python -B -m unittest discover -s benchmarks -v`다. Windows 컴파일 검사는 Visual Studio 개발자 셸에서 진행한다. 실측은 별도의 명시적 `--live` 실행, 인증된 [CLI](../tools/codex_cli.md), 승인된 입력과 사용량이 필요하다. 현재 과제 묶음은 반복당 15개 세션을 실행한다.

## 채점과 보고

자료형과 필드 누락, 근거 없는 식별자, 실제 도구 출력, 다른 버전의 잘못된 적용, 시간과 미캐시 입력을 분리해 확인한다. 실패한 시도도 남긴다. 환경 오류는 무효가 되는 비교에서만 제외한다. 사람의 수정 시간과 수락은 실제로 관측했을 때만 기록한다.

## 회귀 검사 연결

- [중복 정지](../records/code/R-CODE-UE-MUSIC-STOP.md) → [재시작 과제](reform.py)와 [한국어 증상 검사](../skills/vegabond-knowledge/tests/test_lookup_contract.py). 종료 시점 유지, 새 시작과 취소를 구분한다. 계약이 일치할 때만 적용한다.
- [브리프 순서](../records/code/R-CODE-AGENT-BRIEF-ORDER.md) → [검색 계약](../skills/vegabond-knowledge/tests/test_lookup_contract.py). 과거 Claude Code 문제를 찾아내는지 확인한다. 당시 규칙을 다른 프로젝트에 강제하지 않는다.
- [넓은 월드의 떨림](../knowledge/code/K-CODE-RTR-CAMERA-RELATIVE.md) → [적중과 오탐 대조](../skills/vegabond-knowledge/tests/test_auto_lookup.py). 일치 결과는 원인 후보이므로 코드 변경 전 실제 좌표의 크기와 정밀도를 확인한다.

## 해석 범위

과거 실험은 따로 관리한다. [기존 3조건 안내](legacy-abc.md), [4조건 개편](reform.md), [신규 과제 평가](holdout.md), [첫 응답 비교](practical_blind.md)는 각자 조건과 가정을 유지한다. 공개한 과제는 회귀 검사에 쓰고 일반화 여부는 새 과제와 사전 고정한 기준으로 확인한다.
