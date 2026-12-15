# 관련 없는 변경 인용문에 대한 피드백

- 날짜 2026-12-15
- 사용한 OneStep 버전 1d217a81 및 작업 트리의 intent_change, intent_review 변경
- 관련 스킬 및 지침 vegabond-scout, vegabond-revise, vegabond-code, vegabond-review, agents/references/intent-review.md
- 종류 문제
- 상태 접수
- 작업 맥락 구현 전에 변경된 지시를 결정론적 일정 배정 예제와 대조했다.

## 기대와 관찰

AI가 관찰했다. 용량 변경은 예약 수량 해제 지시를 인용해야 한다. 다른 대기열 변경 지시를 정확히 인용했을 때 기존 계획 검사를 통과했다. 실제 원문의 일부여도 엉뚱한 필드의 근거로 사용될 수 있다.

## 근거와 추정 원인

tools/test_intent_change.py의 test_clause_review_blocks_unrelated_quote_before_replay에서 기존 통과를 재현했고 intent_review를 적용하면 실행 전에 인용 불일치가 차단됐다. 인용을 바로잡으면 실행과 신뢰 감사가 통과했다. 이후 필드 연결을 없애면 실패했다. 기존 검사는 발화에 문구가 있는지 확인했다. 새 검사는 선언한 조항과 필드 연결을 대조한다.

K-CODE-ACTIVE-DESIGN-REVIEW와 K-CODE-ACCEPTANCE-GLOSSARY는 구별 사례와 경계값 검사에, K-CODE-AI-CHANGE-QUALITY는 동작 보존과 기존 경로 검사에 적용했다. R-CODE-UE-EVIDENCE-PROXY와 R-CODE-ABSENCE-CLAIM-NARROW-SEARCH는 독립 대조와 실제 입력 필드 확인에 적용했다. 엔진 세부 동작과 Suno 전송 사건은 제외했다. 관련 9개 묶음에서 128개, 배포판에서 9개 검사가 통과했다. 이 사례로 실제 모델의 정확도를 측정하지는 않았다.

## 개선 제안

선택적인 조항 및 필드 검사를 유지한다. 연결과 인용이 같은 방향으로 잘못된 예를 독립 검토한다. 자동 적용을 확대하기 전에 오차단과 미탐지를 함께 측정한다.

## 검토와 검증

의역, 복합 발화, 연결과 인용이 함께 잘못된 경우에 대한 관리자의 검토를 기다린다.
