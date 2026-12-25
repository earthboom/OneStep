# OneStep 성능 평가

[경험 재사용 실측](memory.kr.md)은 새 세션 사이에서 결정이 저장되고 검색되며 실제로 적용되는지 평가한다. `python -B benchmarks/evaluate_memory.py`로 저장된 합성 관찰 9건을 오프라인에서 재검사한다.

[다섯 조건 실측](transfer.kr.md)은 과제 해결, 전문 지침 활용, 범위가 지정된 기록 검색과 직접 제공을 구분한다. [답변 및 사용량 15건](results/2026-12-25-transfer.json)과 [채점 기준](suites/transfer.json)을 참조한다. 채점 기준은 실험 프로젝트 외부에 둔다.

## 실행

저장소 루트에서 Git과 Python 3.10 이상, PyYAML을 사용한다. [실행 코드](transfer.py)는 [프로젝트 스냅숏과 실행](run.py), [근거 검증](report.py)을 재사용한다. 계획과 원본 세션은 Git에서 제외한 로컬 캐시에 보관한다.

```sh
python -B benchmarks/transfer.py
python -B -m unittest discover -s benchmarks -p test_transfer.py
python -B -m unittest discover -s skills/vegabond-knowledge/tests
python -B portable/test_link_project.py
```

전체 오프라인 검사는 `python -B -m unittest discover -s benchmarks -v`로 실행한다. Windows 컴파일 검사에는 Visual Studio 개발자 셸을 사용한다. 실측에는 별도 `--live` 호출과 인증된 [CLI](../tools/codex_cli.kr.md), 입력 및 예산 승인이 필요하다. 다섯 조건 실험은 반복당 15개, 경험 실험은 신규 실행당 9개 세션을 사용한다.

## 채점과 보고

출력 형식, 누락, 근거 없는 식별자, 실제 도구 출력, 잘못된 버전의 전이, 소요 시간과 캐시 제외 입력을 구분한다. 실패한 시도도 남긴다. 인프라 실패는 영향을 받는 비교에서만 제외한다. 실제 교정 시간과 사용자 수락은 관찰한 경우에만 기록한다.

## 회귀 검사

- [중복 정지](../records/code/R-CODE-UE-MUSIC-STOP.kr.md)는 [재시작 사례](reform.py) 및 [한국어 증상 검사](../skills/vegabond-knowledge/tests/test_lookup_contract.py)에서 기한 유지, 재시작과 취소를 구분한다. 같은 계약에서만 사용한다.
- [작업 요약 순서](../records/code/R-CODE-AGENT-BRIEF-ORDER.kr.md)의 [검색 검사](../skills/vegabond-knowledge/tests/test_lookup_contract.py)는 과거 Claude Code 사례가 검색되는지만 확인한다. 해당 규칙의 채택 여부는 별도다.
- [대규모 월드 떨림](../knowledge/code/K-CODE-RTR-CAMERA-RELATIVE.kr.md)은 [관련 질의와 방해 사례](../skills/vegabond-knowledge/tests/test_auto_lookup.py)를 검사한다. 검색 결과는 진단 후보이므로 코드 변경 전 좌표 크기와 정밀도를 확인한다.

## 판단 범위

과거 실험은 분리한다. [세 조건 안내](legacy-abc.kr.md), [네 조건 개편](reform.kr.md), [별도 검증](holdout.kr.md), [첫 응답 비교](practical_blind.kr.md)는 원래 조건과 가정을 유지한다. 공개 과제는 회귀 검사에 사용한다. 일반화 주장은 새 과제와 미리 정한 기준으로 검증한다.
