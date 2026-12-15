# 공통 생명주기 처리를 유지하며 기능별 규칙 확장하기

K-CODE-CPP-LIFECYCLE-EXTENSION | C++ 언어와 표준 라이브러리. 작업 초안 기준이므로 대상 표준 판본을 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

필수 실행 순서는 한 진입점에서 관리한다. 하위 타입의 계약이 일정하면 훅을 두고 별도로 바뀌는 동작은 정책 객체에 맡긴다.

C++의 virtual은 동적 호출을 지원한다. override를 붙이면 기본 함수를 재정의하지 못한 경우 컴파일 오류가 난다. final은 추가 재정의를 막는다. Template Method는 작은 훅 앞뒤에서 검사와 정리를 맡는다. Strategy는 생명주기를 유지하면서 선택 규칙을 바꾼다. 훅의 실패, 동기 완료, 재진입 가능성을 적고 외부 코드를 부르기 전에 상태를 일관되게 맞춘다.

## 적용 조건과 예외

시그니처가 같아도 하위 타입이 계약을 지킨다고 보장할 수 없다. 별도 상태가 없는 계산 하나는 값이나 함수로 충분할 수 있다. final을 써도 다른 공개 함수로 필수 절차를 건너뛸 수 있는지 확인한다.

## 확인 방법

같은 호출부에서 두 정책을 실행한다. 거절, 훅 도중 취소, 중복 종료, 재사용을 확인한다. 확보한 자원마다 한 번씩만 정리하고 얻지 않은 자원은 건드리지 않아야 한다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [C++ draft class.virtual - virtual functions and specifiers](https://eel.is/c++draft/class.virtual)
- [C++ draft class.abstract - abstract classes](https://eel.is/c++draft/class.abstract)
- [Microsoft C++ - object lifetime and RAII](https://learn.microsoft.com/en-us/cpp/cpp/object-lifetime-and-resource-management-modern-cpp?view=msvc-170)

관련 자료는 [K-CODE-API-CONTRACTS](K-CODE-API-CONTRACTS.kr.md), [K-CODE-ABSTRACTION-COST](K-CODE-ABSTRACTION-COST.kr.md).
