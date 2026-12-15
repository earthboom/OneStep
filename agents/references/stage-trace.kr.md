# 단계 사이에서 요구사항 보존하기

어떤 분야든 [기존 작업 요약](work-lifecycle.md)을 사용한다. 독립적으로 검사할 수 있는 의무마다 같은 ID를 유지한다. 각 단계에서 현재 사용자 요청과 적용 계약을 직접 대조한다. 반대 방향으로도 추가된 작업, 임의 기본값, 사라진 예외를 확인한다. 작은 작업은 한 문장으로도 추적할 수 있다.

| 판단 | 다음 단계 전 근거 | 어긋날 때 |
|---|---|---|
| 요구사항 | 현재 조항, 유지 계약, 철회와 독립 기대 결과 | 2단계에서 영향받는 인수 조건을 명확히 한다. |
| 기획 | 모든 ID의 의도한 결과와 범위. 예시 밖의 사례도 포함한다. | 3단계에서 고친 뒤 4단계에서 검토한다. |
| 설계 | ID마다 메커니즘과 담당 주체를 명시하고 같은 결과를 관찰할 수 있어야 한다. 해석을 구분하는 사례를 따라간다. | 5단계에서 고친 뒤 6단계에서 검토한다. |
| 구현 | 실제 호출 경로를 따라가며 영향받지 않는 사례까지 검토한 입력의 출력을 관찰한다. | 원인을 먼저 진단한다. 구현 오류라면 7단계, 앞선 판단이 잘못됐다면 해당 단계로 돌아간다. |
| 최종 검수 | 실제 결과물, 예외와 의존 결과를 원문과 다시 대조한다. | 오래된 근거에 의존하는 작업을 보류하고 의존 순서대로 재검증한 뒤 통합 검수를 반복한다. |

예를 들어 30일 이상은 365일도 포함한다. 기획에 30일과 31일만 나열하면 규칙이 사라진다. 설계가 >30을 쓰면 경계가 달라진다. 예시만 구현했다면 32일에서 실패한다. 이후 단계가 통과해도 앞선 불일치는 남는다. 요청 변경 시 같은 ID라도 관련 합의를 다시 검토한다.

## 선택적 실행 예제

[회원 예제](../../benchmarks/examples/stage-trace/spec.json)는 두 조건을 개별 측정한다. 결합 동작은 별도 통합 검사가 필요하다. 주변 저장소의 관련 없는 변경이 포함되지 않도록 독립 복사본을 쓴다. 앞 명령이 통과한 뒤 다음 명령을 실행한다. 실제 작업에서는 프로젝트의 Git 검사를 유지한다.

```powershell
$dir = Join-Path ([IO.Path]::GetTempPath()) ("stage-" + [guid]::NewGuid().ToString("N"))
Copy-Item benchmarks/examples/stage-trace $dir -Recurse
$spec = Join-Path $dir spec.json
python -B tools/stage_trace.py $spec member --through requirements
python -B tools/stage_trace.py $spec member --through plan
python -B tools/stage_trace.py $spec member --through design
python -B tools/check_evidence.py $spec --plan --require-stages member
$out = Join-Path $dir result.json
python -B tools/run_evidence.py $spec member --out $out --stage-replay -- work.py cases.json
$pin = Read-Host "Runner SHA256"
python -B tools/check_evidence.py $spec --results $out --trusted $pin --require-stages member
```

### 판단 정의

1. [의도 검토](intent-review.md)와 결정적인 Python 검사를 사용한다. `stage_trace`의 `inputs`, `plan`, `design`에 다른 상대경로를 지정한다. 실행은 입력 경로 하나만 인수로 받는다. 진입점과 실행 소스, 입력을 대상으로 선언한다. 사용자 원문, 계약과 기획 문서는 실행 대상에서 제외한다.
2. 각 입력 배열의 키는 활성 조항 ID, 명시적 철회 ID 또는 가정 순서에 따른 `contract.1`, `contract.2` 등이다. 대체된 조항, 기본값과 예시는 뺀다. ID당 서로 다른 입력과 구별되는 결과가 각각 두 개 이상이어야 한다. `expected`와 실제 표준 출력에는 Python `json.dumps(expected_by_id, sort_keys=True)` 형식을 사용한다. 구현 전 기대값을 독립 도출한다. 단순 수치 비교는 경계와 양쪽의 불리언 결과가 필요하며 정수 경계는 인접 값들과 범위가 이어지는 쪽의 더 먼 입력도 필요하다.
3. 설계까지 각 단계는 후속 파일이 없어도 확인할 수 있다. 출력 ID를 검토한다. 기획의 `basis`에 검토한 요구사항 해시를 넣는다. `items`마다 정확한 `rule`, 연결된 `check` 발췌문과 타입을 유지한 `outcomes`를 기록하고 `decision`에 기획 판단을 적는다. 설계의 `basis`에는 검증한 기획 해시를 넣고 구현 판단과 ID별 `work.py:age` 같은 `handler`를 추가한다. 수치 판단은 같은 비교를 사용한다. 일반 서술은 독립 검토한다. 파일, 도구, 줄바꿈 변경으로 기준 해시가 달라지면 검토 후 교체해야 한다. 자동으로 갱신하지 않는다.
4. 단계 명령은 파일만 읽고 실패 시 단계와 복귀 지점을 반환한다. 기획과 감사에서 `--require-stages ID`를 지정해 추적 삭제를 탐지한다. 신뢰한 실행 해시를 별도 보관한다. 기획 변경은 설계를 무효화한다. 설계나 구현 변경은 이전 실행 근거와 이에 의존한 통과 결과를 무효화한다. 독립 검사는 별도 실행할 수 있다.
5. 외부 효과가 없고 검토한 반복 가능 로컬 코드에만 `--stage-replay`를 사용한다. 새 Python 프로세스가 각 입력 목록을 한 칸 회전시키며 독립 예측도 같은 순서로 회전한 결과와 일치해야 한다. 두 실행 모두 복사한 파일의 모든 선언 함수를 호출해야 한다. 기존 대조군과 커버리지 요구를 유지한다. 대조군이 있으면 두 실행 모두 일반 primary/control 래퍼를 사용하고 대조군은 유지한다. 빌드, 뮤테이션과 의도 변경 역전 검사는 별도 연결 검사에서 다룬다.

### 요구사항에서 검증 조건 도출하기

지원하는 규칙에는 [derive_semantics.py](../../tools/derive_semantics.py)를 사용한다. 적용할 문장 하나로 합성 기준 입력, 기대 결과와 검증 조건 쌍의 **초안**을 만든다. 구현은 실행하지 않는다. 예시 입력, 필드 표현과 선택한 테스트 값을 새 요구사항으로 추가하지 않는다. 실제 입력 범위에 맞는지 검토한다.

```powershell
python -B tools/derive_semantics.py "가입일수는 30 이상."
python -B tools/derive_semantics.py "나이는 18 이상이고 점수는 80 이상일 때만 허용한다."
python -B tools/derive_semantics.py "If age is at least 18 or points is greater than 70, return true, otherwise return false."
```

실행 검증에는 `stage_trace.semantics` 아래에서 선택한 ID마다 직접 작성한 그룹 배열 대신 `{"derive": true}`를 넣는다. 다른 ID는 필요에 따라 수동으로 유지한다. 기준 입력과 기대 결과는 기존처럼 검토해서 제공한다. 배열이라면 필드 위치도 지정한다. [배차 예제](../../benchmarks/examples/semantic-replay/spec.json)는 다음 연결을 사용한다.

```json
{"1.1": {"derive": true, "columns": {"노선": 1, "긴급": 6, "점수": 5, "id": 0, "소유자": 2}}}
```

요구사항 검토 때 `derived`와 `probes`를 최신 원문에 대조하고 각 필드가 올바른 값을 가리키는지 확인한다. 검토한 조항이나 계약 인용문에서 구현과 독립적으로 기준 결과를 다시 계산한다. 불일치, 미지원 문장, 결과를 구분할 수 있는 조건 쌍의 부재는 해당 ID를 2단계에서 차단한다. 필드 연결이나 생성된 검사가 바뀌면 기획을 다시 검토한다. 계획과 감사에서 `--require-derived CHECK CLAUSE`를 지정해 자동 도출을 삭제하거나 수동 입력으로 바꾼 경우를 거부한다. 감사 통과 시 `verified_semantics`에 포함된 자동 도출 건수를 `verified_derived`로 확인한다.

| 지원 형태 | 의미와 한계 |
|---|---|
| `days is at least 30`, `점수는 80 미만`, `days <= 30` | 이름 있는 정수 부등식 하나. 경계 양쪽에서 새로운 값을 만든다. |
| 위 예시처럼 결과가 명시된 허용·거부 조건 | 정수 필드 최대 8개, 필드별 부등식 하나. 한 조항에서 AND와 OR 중 하나를 사용한다. 각 필드가 실제로 결과를 바꿀 수 있는 기준 사례가 필요하다. |
| `상태가 "활성" 또는 "체험"이면 허용하고 그 외에는 거부한다` 또는 `If state is "active" or "trial", return true, otherwise return false` | 인용한 문자열 두 개와 명시적 기본 결과. 허용 값 하나는 새 입력으로 남겨 둔다. 합성 거부 값이 유효한 입력인지 확인한다. |
| [한국어 우선순위 규칙](../../benchmarks/examples/semantic-replay/user.txt) | 사례당 노선 하나의 적격 작업, 알려진 소유자, 고유 정수 ID와 정수 점수를 사용한다. 1은 긴급, 0은 일반이며 원문에 미기록이 일반과 같다는 규정이 필요하다. 명시한 정렬 방향과 상한을 반영해 소유자별 선별 후 순위가 바뀌는 입력을 구한다. |

한정된 문장 패턴을 지원한다. 문장을 맞추려고 예외를 삭제하지 않는다. 중대한 모호성은 결정권자와 해결하고 다른 규칙에는 직접 검토한 조건 쌍을 사용한다. 단독 초안은 여러 대화에 걸친 수정을 판단하지 않는다. 통합 경로에서는 의도 검토와 현재 의무 ID를 사용한다.

### 실행 결과로 규칙의 의미 확인하기

다른 해석이 가능한 동작이라면 관찰할 결과를 정하고 입력 하나를 두 가지 방식으로 변경한다. 하나는 결과가 유지돼야 하고 다른 하나는 구체적으로 다른 결과가 나와야 한다. 구현을 보기 전에 최신 요청과 계약에서 두 결과를 독립적으로 도출한다. 원문만으로 중요한 차이를 결정할 수 없으면 먼저 그 의미를 확정한다. 기존 사례도 유지하며 실제 사용 경로를 확인한다. 요약이 같아도 필드 타입이나 순서가 결과를 바꿀 수 있다.

[배차 예제](../../benchmarks/examples/semantic-replay/spec.json)는 긴급 여부 미기록을 0과 같은 우선순위로 명시한다. 1번 사례의 결과는 ID [3, 1]이다. 첫 작업의 긴급 여부를 0에서 NULL로 바꿔도 [3, 1]이어야 한다. 1로 바꾸면 [1, 3]이어야 한다. 2번 사례에서는 첫 두 작업의 소유자가 같아서 노선별 상한을 적용하기 전에 같은 오류로 선정 대상이 바뀐다. 한정된 회귀 검사용 새 입력이며 모델 품질을 새로 추정한 결과로 해석하지 않는다.

수동 검사는 `stage_trace.semantics` 아래의 해당 ID에 아래와 같은 그룹을 배열로 연결한다.

```json
{"case": 1, "path": [0, 6], "same": null, "contrast": 1, "expected": [1, 3]}
```

- `case`는 해당 ID의 원본 입력에서 1부터 세는 위치다. 사례 내부의 `path`는 객체 키와 0부터 세는 배열 인덱스를 사용한다. 스칼라 입력에는 `[]`를 쓴다. 말단 스칼라 값 하나만 바꿀 수 있다.
- `same`은 검토된 원래 출력을 물려받는다. `contrast`에는 원래와 다른 정확한 결과를 순서와 JSON 타입까지 포함해 `expected`로 지정한다. 두 입력 모두 이 ID에서 새로운 값이어야 한다. 지원하는 단순 수치 경계는 원문과도 대조한다. 일반 규칙은 경로, 대체 값과 기대 결과를 독립 검토한다.
- 기획 기준 해시를 승인하기 전 요구사항 검토에서 생성된 `probes`를 확인한다. 그룹이 바뀌면 기획을 다시 검토한다. 계획과 감사에서 필수 조합마다 `--require-semantics CHECK CLAUSE`를 넣어 삭제를 감지한다. 단계 추적도 필수로 적용된다. 계획 수립만으로 실행 검증을 통과할 수 없다.
- 코드와 입력을 검토한 뒤 `--stage-replay`에 `--semantic-replay`를 추가해 프로세스를 한 번 더 실행한다. 원본 입력 뒤에 변형을 붙이고 기대 결과는 전달하지 않는다. 감사는 변형을 다시 생성하고 실행과 입력의 연결을 확인하며 영향받지 않은 의무를 포함한 모든 결과를 대조한다. `verified_semantics`는 ID별 추가 입력 수다. 불일치하면 기준 사례와 변경 값, 기대 결과와 실제 결과를 검토한다. 처음 어긋난 지점을 고치고 관련 검사를 다시 수행한다.

독립 복사본에서 다음 순서를 따르고 실패하면 중단한다. 예제에서도 해시가 달라졌다면 원본을 검토해야 한다.

```powershell
$dir = Join-Path ([IO.Path]::GetTempPath()) ("semantic-" + [guid]::NewGuid().ToString("N"))
Copy-Item benchmarks/examples/semantic-replay $dir -Recurse
$spec = Join-Path $dir spec.json
python -B tools/stage_trace.py $spec dispatch --through requirements
python -B tools/stage_trace.py $spec dispatch --through plan
python -B tools/stage_trace.py $spec dispatch --through design
python -B tools/check_evidence.py $spec --plan --require-derived dispatch 1.1
$out = Join-Path $dir result.json
python -B tools/run_evidence.py $spec dispatch --out $out --stage-replay --semantic-replay -- work.py cases.json
$pin = Read-Host "Runner SHA256"
python -B tools/check_evidence.py $spec --results $out --trusted $pin --require-derived dispatch 1.1
```

[회귀 테스트](../../tools/test_semantic_replay.py)에서는 검토한 과거 모델 쿼리 6개를 다시 실행한다. `(urgent = 1) DESC`로 정렬해 NULL을 0 뒤에 배치한 쿼리는 원본과 순서 변경 검사에 모두 통과했다. 추가 입력에서는 이 쿼리가 실패하고 다른 다섯 쿼리는 통과한다. Python 진입점으로 검토한 유한 입력을 검사한다. 임의 자연어의 의미를 추론하거나 모든 SQL 입력의 검증을 보장하지 않는다.

### 한계

검사기는 제공한 구조화 판단, 지원 비교, 해시, 실제 함수 호출과 관찰된 출력을 확인한다. 요청의 진위, 검토 순서, 임의 서술의 의미 또는 특정 호출이 결과를 만들었다는 인과관계는 보장하지 못한다. 함수 호출 후 결과를 버리는 코드도 가능하다. 중요한 주장은 호출자를 검토하고 독립 대조군을 추가한다. 이 명령 밖에서는 자동 검증이 실행되지 않는다.
