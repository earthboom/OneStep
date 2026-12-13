# 테스트 보강에서 인수 순서와 자료형 보존

- 날짜 2026-12-14
- OneStep 버전 1bb016f6 및 로컬 뮤테이션 보강·실행 범위 변경
- Scout, Revise, Code, Review 확장 경로
- 종류 문제
- 상태 접수
- Windows CPython 3.12, MSVC, .NET Framework, .NET SDK

## 기대 동작과 관찰

인수 네 개로 혜택 적용 여부를 판단할 때 10에서 <를 <=로 바꾼 결함을 놓쳤다. 단일 정수 구간으로는 나머지 인수와 불리언 반환값을 표현할 수 없었다. Python의 일반적인 리스트 비교는 저장된 true가 1로 바뀌어도 같다고 판단할 수 있다.

## 개선과 확인

[생성기](../tools/mutation_repair.py)는 기존 단일 정수 구간과 별도로 자료형을 지정한 사례를 받는다. 실패를 재현하는 인수 전체를 순서대로 기록한다. 선언한 자료형을 확인하고 소스를 재구성하며 직렬화한 사례에서 자료형 차이를 확인한다. 원본 대조 실행 사이에 생존 변이를 반복 검증한다. [사용 안내](../agents/references/checking-evidence.md#use-several-arguments-or-different-data-types)를 참고한다.

[벤치마크](../benchmarks/test_typed_mutation.py)는 두 배포본의 기존 호출 코드를 동일하게 유지하고 개선판에서만 새 규칙을 사용한다. 일반 회원 대조군은 10에서 VIP 인수 조합을 의도적으로 누락한다. 세 언어에서 조건별 3회씩 비교해 9건 모두 VIP 조합으로 탐지했고 누락 9건은 차단했다. 이미 탐지한 9건에서는 추가 파일을 만들지 않았다. [원본 결과](../benchmarks/results/2026-12-14-typed-mutation.json)와 [차트](../benchmarks/results/2026-12-14-typed-mutation.png)를 참고한다.

[테스트](../tools/test_typed_repair.py)는 인수 순서, 원소 자료형, 잘못된 규칙, 기록 변조, 정수 한계와 MSVC 및 두 C# 환경의 독립 바이트 대조를 확인한다. 배포본의 Python 예제는 VIP 인수 조합 전체를 기록했다. 인수 8개와 사례 64개를 사용한 독립 실행도 Python, MSVC, Framework C#에서 통과했다.

K-CODE-DATA-INVARIANTS를 입력과 감사의 자료형 검증에, K-CODE-CHANGE-TESTS 및 K-CODE-AI-CHANGE-QUALITY를 명령줄 회귀와 기존 동작 보존에 적용했다. R-CODE-UE-EVIDENCE-PROXY를 회원 조건 변경과 독립 바이트 대조에 적용했다. 엔진 내부 구현과 PowerShell Start-Process 인용 문제는 JSON과 직접 프로세스 호출 범위에서 제외했다.

## 한계

검토된 사례로 다른 조합의 정답을 추정하지 않는다. 위치 인수, 기본 자료형 네 종류와 단일 자료형의 1차원 배열을 지원한다. 숫자는 정확히 비교한다. 단일 합성 비교 결과를 일반적인 결함 탐지율로 해석할 수 없다. 독립 검토를 기다린다.
