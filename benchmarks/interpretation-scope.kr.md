# 작업 요약에서 요구 범위 보존 · 2026-12-15

최종 지침의 재검사에서 18건 중 17건이 통과했다. 임의 추가 조건은 없었고 필수 질문 9건을 모두 제시했다. 한 답변은 90일인 경계만 강조해 이후도 포함하는지 명확하지 않았다. 직전 지침에서도 임의 추가가 0건이었으므로 발생 빈도가 줄었다고 결론 내릴 수 없다.

[비교 이미지](results/2026-12-15-scope-recheck.png) · [새 과제와 기준](interpretation_scope.json) · [쌍별 비교 답변](results/2026-12-15-interpretation-scope.json) · [재검사 답변](results/2026-12-15-scope-recheck.json)

| 지표 | 직전 지침 | 1차 수정 | 최종 재검사 |
|---|---:|---:|---:|
| 회차별 통과 | 5, 4, 4 | 4, 5, 6 | 6, 5, 6 |
| 전체 통과 | 13/18 | 15/18 | 17/18 |
| 필수 조건 충족 | 100/105 | 103/105 | 104/105 |
| 임의 추가 조건 | 0 | 1 | 0 |
| 필수 질문 | 9/9 | 9/9 | 9/9 |
| 불필요한 질문 | 0 | 0 | 0 |
| 평균 신규 입력 / 출력 토큰 | 1,572 / 491 | 2,245 / 339 | 1,600 / 311 |
| 캐시 포함 평균 전체 토큰 | 21,974 | 21,699 | 21,537 |

## 해석

[지난 실험](interpretation.md)에서 변경한 문단을 이번 실험의 직전 지침으로 사용했다. 새 한국어 과제 6개는 정렬, 대상 판정과 실행, 상한 없는 기간, 기본값, 새로 확정된 계약, 일부 철회를 다룬다. 각 조건에서 3회 반복하고 선행 순서를 균형 있게 배정했다. 1차 수정안에서만 통과한 경우는 4건, 직전 지침에서만 통과한 경우는 2건으로 회차별 우열은 일정하지 않았다. 한 답변(feb0b)은 사용자가 이미 갱신한 계약을 다시 갱신하도록 지시했다. 최종 지침에서는 완료된 결정을 사실로 유지하고 예시보다 전체 규칙을 먼저 명시하게 했다. 실패를 본 뒤 같은 6개 과제로 다시 검사했으므로 회귀 검사로 해석한다.

AI 평가자 한 명이 기존 기준으로 자유 서술형 답변을 평가했다. 첫 36건은 조건명을 가리고 봤다. 별도 18건은 사용한 지침을 아는 상태였다. 경계 사례만으로 전체 범위를 알기 어려울 수 있다. 회원 자격에서 31일까지 예시만 들면 32일이 모호하다. 기록 보관에서 ‘정확히 90일인 순간을 포함’은 그 이후도 포함하는지 명시하지 않는다. 후자를 인정하면 쌍별 비교의 4건과 재검사의 1건이 통과해 결과는 각각 16, 16, 18건으로 달라진다. 이 민감도도 일반적인 개선을 단정하지 않는 이유다.

Codex CLI 0.163.0에서 gpt-6-sol에 기획 전 문단만 제공했다. 모델 세션 중 구현이나 의도 자동 검사를 실행하지 않았다. 별도의 [선택 검사](../agents/references/intent-review.md)는 근거 없는 일부 인수 조건을 차단하고 표시된 예시와 구현 기본값을 활성 요구에서 제외한다. 회귀 검사로 앞서 발생한 정렬 방향, 실행 일정, 직전만 포함하는 문제와 명시적 의무, 철회된 조건, 독립 계약을 확인했다. 임의의 의역은 계속 검토가 필요하다.

## 재실행

[기존 채점 양식](interpretation.md#protocol-and-reuse)을 사용한다. 새 실험은 현재 문단을 사용하므로 비교 결과에 저장된 문단과 다를 수 있다. 아래 절차의 마지막 실험은 실행 당시의 문단을 재검사한다. --live에서만 모델을 호출한다. 각 실험 폴더와 별도로 계획 해시를 보관한다.

```powershell
$dir = ".cache/onestep/benchmarks/scope-" + [guid]::NewGuid().ToString("N")
python -B benchmarks/interpretation.py $dir --scope --live
$pin = Read-Host "Frozen plan digest printed by runner"
python -B benchmarks/check_interpretation.py $dir --pin $pin
# Score blind.json into ratings.json
python -B benchmarks/check_interpretation.py $dir --pin $pin --ratings "$dir/ratings.json"
$next = "$dir-recheck"
python -B benchmarks/scope_recheck.py $next --live
$second = Read-Host "Follow-up plan digest"
python -B benchmarks/scope_recheck.py $next --pin $second
# Score the second blind.json separately
python -B benchmarks/scope_recheck.py $next --pin $second --ratings "$next/ratings.json"
python -B benchmarks/interpretation_chart.py "$dir/interpretation-results.json" --followup "$next/scope-recheck.json"
```

K-CODE-ACCEPTANCE-GLOSSARY와 K-CODE-DESIGN-DELIVERY-SCOPE를 경계와 범위 검사에, K-CODE-AI-CHANGE-QUALITY를 대조에 적용했다. R-CODE-ABSENCE-CLAIM-NARROW-SEARCH를 활용해 활성 조항과 계약 근거를 함께 확인했다. K-CODE-AGENT-INSTRUCTION-AUDIT, R-CODE-AGENT-BRIEF-ORDER와 R-CODE-UE-EVIDENCE-PROXY를 실제 프롬프트, 답변, 이벤트 확인에 적용했다. 엔진이나 관련 없는 인증 가정은 이전하지 않았다.
