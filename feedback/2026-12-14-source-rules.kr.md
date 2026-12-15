# 원문과 조건표의 조항별 대조

- 날짜 2026-12-14
- OneStep 버전 18577d19 및 로컬 조건표 기반 사례 생성 변경
- Scout, Revise, Code, Review 확장 경로
- 종류 문제
- 상태 접수
- Windows CPython 3.12

## 관찰과 기대 동작

조건표 내부에 모순이 없어도 수량 5의 예외가 빠지거나, 모든 표본이 만족하던 요금 조건이 사라지거나, 10 미만을 10 이하로 잘못 해석할 수 있었다. 기존 도구는 첨부한 원문을 읽지 않고 사례를 생성했다. 원문과 독립적으로 대조해 근거 문장을 찾고 잘못된 해석을 차단하며 불가능한 입력과 실제 반환값을 구분해야 한다.

## 변경과 검증

[원문 분석기](../tools/requirement_text.py)는 문서, 인수 이름, 단일 자료형에서 초안을 추출한다. 조항 구조를 비교하고 가능한 경우 판정이 달라지는 입력을 출력한다. [예제](../benchmarks/examples/member-policy.json)는 [한국어 원문](../benchmarks/examples/member-policy.txt)을 연결한다. [사용 안내](../agents/references/checking-evidence.md#verify-a-decision-table-against-natural-language)에 추출, 예외 우선순위, 필수 대조 범위와 원문 해시 검사를 설명했다. 첫 통합 검사에서 추적 전인 근거 문서의 연결이 빠진 문제를 발견했다. 대조를 통과한 신규 원문은 근거로 표시하고 추적 중인 파일 변경은 계속 검사한다.

[원문 테스트](../tools/test_requirement_text.py)는 원문 변경, 조항 누락, 모호성, 사례 생성, 변이 재검증과 후속 작업을 확인한다. 경계 오해는 VIP 수량 10에서, 예외 누락은 VIP 수량 5에서 판정이 달라졌다. [벤치마크](../benchmarks/test_source_review.py)는 두 ZIP에서 언어별 6개 조건을 각각 3회 실행했다. 개선 도구는 일치 6건 모두 통과하고 문제 30건을 모두 차단했다. [데이터](../benchmarks/results/2026-12-14-source-review.json)와 [차트](../benchmarks/results/2026-12-14-source-review.png)를 참고한다. 배포본의 두 예제와 테스트 27개가 통과했다. 묶음 실행에서 기존 자료형 테스트 8개가 Git 초기화 오류로 중단돼 두 그룹을 새 프로세스에서 재실행했고 모두 통과했다.

K-CODE-ACCEPTANCE-GLOSSARY를 경계 포함 여부 검증에 적용했다. K-CODE-DESIGN-VALIDATION-EVIDENCE와 R-CODE-UE-EVIDENCE-PROXY는 기준 측정과 결과가 달라지지 않는 조건 누락 대조에 적용했다. 엔진별 절차와 연결되지 않은 외부 자료, 관련 없는 작업 개요 전달 순서 사례는 제외했다.

## 한계

원문의 권위와 문구, 실제 인수 연결은 직접 확인해야 한다. 합성 시험은 지원하는 한국어와 영어 문장만 다룬다. 구조가 다르면 논리적으로 같은 표도 거부할 수 있다. 일반 산문이나 제공된 파일 밖의 요구사항까지 검증했다는 의미는 아니다. 독립 검토를 기다린다.
