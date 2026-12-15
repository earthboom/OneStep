# ECS 도입 전에 구조 변경 비용 측정하기

K-CODE-ECS-STRUCTURAL-CHANGE-BUDGET | ECS 선택 기준. Unity Entities 1.0.16 저장 방식 예시. | 2026-12-15 | 참고 자료 | 사용 중

## 적용 방법

순회와 구조 변경 비용을 따로 측정한다. 저장 위치가 달라져도 같은 대상을 찾을 수 있어야 한다.

Unity Entities 1.0.16의 archetype은 컴포넌트 타입 조합으로 Entity를 분류한다. 같은 조합의 대상을 chunk에 저장한다. 조합을 바꾸면 대상이 이동할 수 있고 삭제한 자리는 다른 대상이 채울 수 있다. 함께 읽는 필드를 적고 드물게 쓰는 데이터는 분리해 본다. 구조 변경이 읽는 쪽에 보일 시점을 정하고 단순 배열로도 비교한다.

## 적용 조건과 예외

구체적인 저장 규칙은 Unity Entities 기준이다. 다른 엔진에서는 확인이 필요하다. 뒤따르는 조회가 즉시 새 결과를 기대한다면 변경을 미루는 것만으로 동작이 달라진다.

## 확인 방법

대상 수와 입력을 고정하고 순회만 할 때, 값이 자주 바뀔 때, 컴포넌트 추가와 삭제가 몰릴 때를 비교한다. 시간 분포, 이동한 바이트, 삭제 뒤 ID 일치 여부를 본다. 변경 비용이 더 크면 도입 판단을 바꾼다.

## 근거

아래 원문을 확인했다. 설계 예시와 검사는 적용 제안이며 별도의 실행 결과는 없다.

- [Unity Entities 1.0.16 - archetypes and chunks](https://docs.unity3d.com/Packages/com.unity.entities@1.0/manual/concepts-archetypes.html)
- [Unity Entities 1.0.16 - structural changes](https://docs.unity3d.com/Packages/com.unity.entities@1.0/manual/concepts-structural-changes.html)

관련 자료는 [K-CODE-CPP-GAMEPLAY-FRAMEWORK](K-CODE-CPP-GAMEPLAY-FRAMEWORK.kr.md), [K-CODE-PERFORMANCE-MEASUREMENT](K-CODE-PERFORMANCE-MEASUREMENT.kr.md).
