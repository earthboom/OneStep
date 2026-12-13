# 검증 대상에서 누락된 Git 변경 경로 대조

- 날짜 2026-12-14
- 사용한 OneStep 버전 31af9c94에 로컬 소스 비교 기능 포함
- Scout, Revise, Code, Review 확장 경로
- 유형 problem
- 상태 received
- Windows 로컬 Git 작업 트리와 배포용 검증 도구

## 기대와 관찰

파일 하나의 검사가 통과하는 동안 다른 변경 파일은 검증 대상에서 빠질 수 있었다. 누락 유형 일곱 가지를 새 저장소에서 각각 세 번 시험하자 기존 검증 계획은 모두 정상 종료했다. 이전 코드 분석기는 선언된 대상만 확인했다.

## 개선과 검증

[경로 대조 도구](../tools/change_coverage.py)는 작업 트리와 인덱스의 변경, Git이 무시하지 않는 새 파일, 기준 커밋 이후 변경을 모든 선언 대상과 비교한다. 이름 변경은 이전 경로와 새 경로를 따로 확인한다. 삭제한 경로는 기준에 파일이 있고 현재는 없어야 한다. 무관한 변경을 제외하려면 정확한 경로, 사유, 일치하는 해시가 필요하다. 누락, 충돌, 조회 경고가 있으면 전체 계획과 결과를 통과시키지 않는다. 범위가 한정된 검사는 독립적으로 유지한다. [사용법과 한계](../agents/references/checking-evidence.kr.md#변경-파일-누락-확인)를 기록했다.

[반복 시험](../benchmarks/test_change_coverage.py)과 [통합 검사](../tools/test_change_coverage.py)는 누락, 인덱스에만 있는 변경, 이름 변경, 예외 만료, 근거 파일, 출력 제한, 재검증을 다룬다. [ZIP 결과](../benchmarks/results/2026-12-14-change-coverage.json)와 [그래프](../benchmarks/results/2026-12-14-change-coverage.png)에서 누락 21회와 정상 대조 3회 모두 예상 경로와 종료 코드가 일치했다. 실제 저장소에서는 접근할 수 없는 마운트가 있었다. 이런 경고가 발생하면 확인한 경로를 유지하며 전체 대조가 불완전하다고 표시한다.

K-CODE-GIT-LOCAL-IGNORE-PRECEDENCE에 따라 Git 미추적 목록을 사용했다. R-CODE-GIT-INDEX-LOCK-RENAME을 참고해 스테이징과 작업 트리를 구별했다. R-CODE-GITBASH-POSIX-PATH-NATIVE-PYTHON을 적용해 네이티브 경로를 처리하고 공백과 한글 경로를 시험했다. K-CODE-GIT-LFS-READ-AT-REF와 R-CODE-GIT-LFS-RAW-BLOB-SHOWS-MODIFIED에 따라 필터를 비활성화하고 한계를 명시했다. 병합, 엔진 및 외부 자산 절차는 제외했다. K-CODE-DESIGN-VALIDATION-EVIDENCE와 R-CODE-UE-EVIDENCE-PROXY에 따라 변경 전 결과와 정상 대조 사례를 확인했다.

## 한계

명시한 합성 사례만 측정했다. 경로 대조만으로 인덱스와 디스크 내용의 동일성, 작업자, 검사의 충분성을 보장하지 않는다. Git이 무시하는 미추적 파일, 사람용 번역, 서브모듈 내부 변경은 목록에서 제외한다. 전체 범위는 계획과 최종 감사에서 확인한다. 독립 검토 대기 중이다.
