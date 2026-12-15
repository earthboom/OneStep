# vector 확장과 삭제 뒤에 같은 대상 찾기

K-CODE-CPP-VECTOR-BORROW-INVALIDATION | C++ 언어와 표준 라이브러리. 작업 초안 기준이므로 대상 표준 판본을 확인한다. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

구조가 바뀐 뒤에는 고정 ID로 다시 찾는다. 원소 위치와 포인터가 가리키는 객체의 수명을 구분한다.

std::vector를 재할당하면 원소 참조, 포인터, 반복자가 모두 무효가 된다. 재할당 없이 삽입해도 삽입 위치부터 무효가 된다. erase는 삭제 위치부터 참조와 반복자를 무효화한다. reserve도 재할당할 수 있다. 콜백이 저장 공간을 바꾼 뒤에는 ID로 다시 찾는다. 재사용할 슬롯에는 세대 번호를 붙인다.

## 적용 조건과 예외

RAII는 자원 해제를 관리 객체의 수명과 묶는다. std::unique_ptr를 이동해도 따로 할당한 대상의 주소는 유지될 수 있다. 대상을 해제하면 빌린 참조도 쓸 수 없다. 삭제 뒤 같은 인덱스가 다른 ID를 가리킬 수 있다.

## 확인 방법

용량을 넘겨 추가한 경우, 앞 원소만 지운 경우, 슬롯을 재사용한 경우를 나눠 검사한다. 무효 포인터를 역참조하지 않고 같은 ID를 찾거나 조회에 실패하는지 본다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [C++ draft vector.modifiers - insertion and erase](https://eel.is/c++draft/vector.modifiers)
- [C++ draft vector.capacity - reserve](https://eel.is/c++draft/vector.capacity)
- [C++ draft unique.ptr - ownership](https://eel.is/c++draft/unique.ptr)
- [Microsoft C++ - object lifetime and RAII](https://learn.microsoft.com/en-us/cpp/cpp/object-lifetime-and-resource-management-modern-cpp?view=msvc-170)

관련 자료는 [K-CODE-RESOURCE-OWNERSHIP](K-CODE-RESOURCE-OWNERSHIP.kr.md).
