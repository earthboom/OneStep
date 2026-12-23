# J1–J7 판본 대조

2026-12-17 · UTF-8, LF, 문서 양끝의 공백 제거. 아래는 시험 후 대조 시점의 값이다. 이 표 자체는 제외했다. 외부 시각 인증이나 독립성 증명이 아니다.

| 파일 | 글자 수 | SHA-256 |
| --- | ---: | --- |
| 07-1.md | 885 | 1e0f59f73c639d3a6f86c1072f262691406c5b4ae644c6cbf37be373168c806e |
| 07-2.md | 962 | 02825757a03fe2ee5354dffe8d35e020a36a8e1d074cef23f9f9d322bed614bb |
| 07-3.md | 1475 | cc3e9e72cd27a6c1330845d5d62b660066e9966e471a4443e67c3f347e820679 |
| author.md | 544 | 9ac4a5b2ad17334e1561871047e390d522ff9b3b6b352de3e478d559e0d49a3f |
| baseline.md | 979 | 95a196baa2e32a2d61d0d0c1b077e7e2438b77ed4d211d0239920847493b5449 |
| comparison.md | 1883 | a9ba21e5167033ebe71ac3ad75dff38b63f68963b7852fd4c2cd00022bf1a063 |
| deck.md | 1722 | a68482869fa616577e1ef71d65300894ecbaa58a987c5d2ce242b8ea5ed5e328 |
| editing.md | 2122 | 053bb6a55cfe241628bb7a4f765c17cf447ac703e58ec7f92dd8149e077b0109 |
| followup.md | 601 | 9b19eb064d708608d17f51e9a83c7bcb67cbb782d7ba9157adfa205b943ddb7b |
| forecasts.md | 1902 | ba64830bf93e8cfd40e4b0dc6ecb86e77ac1f6ebb402ecf010226bd83f90bbe6 |
| pairs.md | 1054 | 867b5f3d85c26eb5dd410592fa315e6e51ba7a496494ca6f9b3d4653ae4d28a0 |
| protocol.md | 1666 | d1c99aa82c38af925ec1439addf44b82a0dfc9846dc11e901afbd4eedee1671d |
| read.md | 3868 | 4f210d13f44522a124297e6185810125ce83dad8dbe2d6941ced9727da12494c |
| README.md | 349 | 7ee1eb41c195bf9b500ace97448483b483b73e109f7a76737648cb007c22905a |
| results.md | 2424 | c9e2f2f2afc63018d834bd026114217038aa9b44a56fce54a137cd3e9bedfe5a |
| reverse.md | 1055 | 284bd02919a80f06f486e08dd5543af56419ba2bb3ef0b5cd26d7e75076fddf5 |
| seventeen.md | 3368 | 8185c2962bc1a420c5aee48ec8ac0654ddc125e269410ab378743abeeb94b0e2 |
| small.md | 1188 | 0adf73f0a3e3c60ffbbfb39a29bcd40946b36fddb04665010a9848d50993e2de |
| source.md | 477 | 0e9be3d00ca45d37d0bb631952850f0c15bb365b2c6f616d081f26179e7365ee |
| story.md | 3444 | 4d9387686341392aa3e04c6354e763223c3e9a8ed0fa82f9fabdcfc83d3dcea5 |
| transfer.md | 2229 | 3a6233e16de027991215453ca706ac565f0921239fccd8d34e1fa0bd992333a6 |
| visible.md | 1465 | e8640a70ebf2b269b6cae9556a8479d13895a43b96a2b13e010a421ed6db73d2 |

신작 6편 각 4문단, 대련·불빛의 번호별 본문과 역순, 갑판 원본 일치와 퇴고 2편의 분량, 후속 1문단 차이, 〈열일곱 걸음〉의 중간 구간과 마지막 문장 보존을 확인했다. 원고와 설계 검토의 영문 절·링크, 비교 문서의 상대 경로와 표 열 수도 확인했다.

- `benchmarks/test_fiction_trial.py` 8개 통과. 최초 결과를 보존하는 시험 도구의 회귀 검사다.
- `skills/vegabond-knowledge/tests/test_published_references.py` 7개 중 6개 통과. 소설 검색 5종은 모두 통과했다. 전체 저장소 검색 시험 한 개가 실패했다. 종전과 같은 소설 외 6건이다. Korean body-only memory pooling, Unreal GC ownership distinctions, 두 항목의 0: 변형, Queue cap not whole memory bound, Planning wall is snapshot. 본 시험에서 검색 순위나 기존 정답을 바꾸지 않았다.
- 두 영문 검토 지침에 대해 git diff --check를 통과했다. 한국어 번역은 프로젝트 규칙대로 작성 후 재열람하지 않았다. 소설의 품질 평가는 [별도 결과](results.md)에 담았다.
