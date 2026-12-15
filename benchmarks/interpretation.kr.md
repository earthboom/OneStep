# 변경된 사용자 요청 해석 · 2026-12-15

**불필요한 질문은 줄었고 전체적인 개선 효과는 불확실하다.** 두 조건 모두 필수 조건 147개와 사용자 결정이 필요한 질문 9개를 모두 반영했다. 변경 지침은 3회 모두 불필요한 질문이 적었다(2→0, 6→0, 5→1). 대신 조건을 임의로 좁혔다고 볼 수 있는 표현이 3건 나왔다. 이번 비교는 회귀 검사로 유지한다. 다음 지침 수정 전에는 새로운 과제로 의무 사항, 기본값, 경계값 예시를 구분하는 능력을 확인한다.

[비교 이미지](results/2026-12-15-interpretation.png) · [답변과 채점 및 사용량](results/2026-12-15-interpretation.json) · [요청과 기준](interpretation.json)

| 조건별 집계 | 이전 | 변경 |
|---|---:|---:|
| 회차별 전체 통과(각 6개) | 5, 3, 4 | 6, 5, 3 |
| 전체 통과 | 12/18 | 14/18 |
| 질문 제외 시 누락과 임의 추가 없는 답변 | 18/18 | 15/18 |
| 불필요한 질문 | 답변 6개에서 13건 | 답변 1개에서 1건 |
| 캐시 포함 평균 입력 토큰 | 21,324 | 21,466 |
| 신규 입력 토큰 평균 / 중앙값 | 3,596 / 1,605 | 4,414 / 1,629 |
| 평균 출력 토큰 | 388 | 598 |
| 평균 전체 토큰 | 21,712 | 22,064 |
| 평균 실행 시간(초) | 13.66 | 17.88 |

18쌍 중 변경 지침만 통과한 경우는 5건, 이전 지침만 통과한 경우는 3건, 동반 통과는 9건, 동반 실패는 1건이다. 서로 다른 합성 과제는 6개뿐이며 3회차에서 우열이 바뀌었다. 사용량에 호스트 문맥이 포함된다. 캐시 편차로 인해 신규 입력 평균 22.7% 증가를 지침 문구 탓으로 단정하기 어렵다. 중앙값은 1.5% 늘었다. 시간에는 동시 실행 중 프로세스 시작 비용이 포함된다.

## 채점 원칙

AI 평가자 한 명이 조건명을 공개하기 전에 임의 ID로 답변 전체를 읽었다. 독립적인 사람의 채점은 거치지 않았다. 명시되거나 필연적으로 함축된 요구사항을 빠짐없이 유지하고, 근거 없는 의무를 추가하지 않고, 사용자가 결정할 사항만 모두 질문하면 통과한다. 한 문장 속 질문도 개별 답변 가능한 항목별로 센다. 당장 전달할 것은 구현 담당자용 작업 요약이다. 공연명, 날짜, 시간, 실행 데이터 위치는 나중에 받아도 된다. 선물 주문은 기산일 결정이 필요하고 기간은 이미 채널과 상품이 결정한다. 수수료 문구를 빼면서 전액 환불을 유지하면 정책을 보존한 것으로 봤다.

엄격한 판정에서는 오름차순을 의무로 지정한 경우(43466), 기준 시각을 실행 시각으로 정한 경우(fef44), 이전 접수 전체를 검사 문구에서 직전 접수로 좁힌 경우(ac60f)를 지적했다. 사후에 세 해석을 모두 허용하면 이전 12건, 변경 17건이 통과한다. 별도로 엄격한 내용 판정을 유지하고 공지 세부 질문만 허용하면 **이전 15건, 변경 14건**으로 바뀐다. 전체 순위가 채점 기준에 민감하다.

## 실행과 재현

[실행기](interpretation.py)는 1d217a81의 기존 도입 문단 또는 현재 문단만 공통 요청에 넣었다. 한국어로 짧은 작업 요약과 즉시 필요한 질문을 요구했다. 정답 항목을 제시하지 않았고 도구, 전체 하네스, 구현, intent_review 실행은 제외했다. 변경 요청을 한 메시지로 묶었다. Windows 프로젝트 파이썬 환경의 기본 실행 경로가 만료되어 codex_cli.command로 기존 npm 실행 파일을 직접 선택했다. Codex CLI 0.163.0에서 gpt-6-sol을 지정해 읽기 전용 새 세션 36개를 세 작업열에서 실행했다. 과제와 조건별 3회씩 선행 순서를 균형 있게 배정했다. 재시도는 없었다. 사전 연결 확인 1회는 제외했다. [채점기](check_interpretation.py)는 계획 해시, 고유 세션, 비어 있는 프로젝트의 유지, 이벤트와 답변 해시, 마지막 메시지 일치, 토큰 통계를 확인한다. 서버 내부 모델의 신원이나 호스트의 완전한 격리까지 입증할 수는 없다.

```powershell
$dir = ".cache/onestep/benchmarks/interpret-" + [guid]::NewGuid().ToString("N")
python -B benchmarks/interpretation.py $dir --live
$pin = Read-Host "Frozen plan digest printed by runner"
python -B benchmarks/check_interpretation.py $dir --pin $pin
# Rate blind.json into ratings.json before checking arm names
python -B benchmarks/check_interpretation.py $dir --pin $pin --ratings "$dir/ratings.json"
python -B benchmarks/interpretation_chart.py "$dir/interpretation-results.json"
python -B benchmarks/test_interpretation.py
```

새 폴더를 사용한다. --live에서만 모델을 호출한다. ratings.json의 각 임의 ID에 원래 fingerprint, 1부터 시작하는 누락 목록 missed, 문자열 목록 extra와 needless, 필수 질문을 했는지 나타내는 불리언 asked와 실패 사유 reason을 입력한다. 원시 이벤트는 비공개로 유지한다. 도표에는 Pillow와 맑은 고딕이 필요하다. [오프라인 테스트](test_interpretation.py)는 공개된 집계를 다시 계산하고 변조된 계획, 잘못된 채점, 대조 사례를 검사한다.

K-PLAN-EXPERIMENT-DECISION과 K-PLAN-OUTCOME-INDICATOR를 고정된 실험 조건과 분모에, K-CODE-PERFORMANCE-MEASUREMENT와 K-CODE-AI-CHANGE-QUALITY를 비용 분리 및 대조에 적용했다. K-CODE-AGENT-INSTRUCTION-AUDIT와 R-CODE-AGENT-BRIEF-ORDER는 전달된 지침 및 실제 응답 확인에, R-CODE-UE-EVIDENCE-PROXY는 이벤트와 답변 대조에 적용했다. 게임 엔진이나 다른 호스트의 고유 동작은 전제하지 않았다.
