# 무협 독자의 반응으로 학습하기

OneStep에서 독자 반응 학습을 요청받으면 에이전트가 자료 탐색, 예측, 해석, 집필을 맡는다. [learn.py](../learn.py)는 파이썬 표준 라이브러리로 자료를 등록하고 대조한다. 다음 실행에 남는 학습 결과는 사례와 조건부 가설이다. 별도 계정이나 자동 게시, 상시 실행 작업, 모델 가중치 변경은 없다.

## 이어서 학습할 때

새 작품 한 편과 [최근 가설](wuxia/next/lesson.json)로 시작한다. 주인공이 옛 꿈을 고집하는 이유에 대한 [첫 가설](wuxia/first/lesson.json)도 아직 결론이 나지 않았다. 한 번에 한 가지만 시험한다. 일상적인 집필 요청에는 학습 실험을 끼워 넣지 않는다.

[목록](wuxia/works.json)의 [연습 사례 세 편](wuxia/study.json)은 이미 공개된 자료다. 《무당마검》의 한 독자는 첫 권의 진입 부담과 이후 성장의 재미를 따로 봤다. 《무림서부》 추천글은 인물의 일상적인 행동에서 세계의 분위기를 읽었다. 《절대회귀》에서는 대화에 대한 호평과 주인공에게 유리한 전개에 대한 비판을 구별할 수 있다. 작품마다 반례를 찾을 질문으로만 사용한다.

저장소 루트에서 두 차례 기록을 다시 확인할 수 있다.

```powershell
$tool = "benchmarks/fiction/learn.py"
$w = "benchmarks/fiction/learning/wuxia"
python -I -X utf8 -B $tool verify "$w/first/run" "$w/first/reviews.json"
python -I -X utf8 -B $tool verify "$w/next/run" "$w/next/reviews.json"
```

## 새 작품으로 한 차례 실행하기

1. 같은 위치에 새 회차 폴더를 만든다. **리뷰를 보기 전에** 작품과 표본 선정 방법을 정한다. 허용된 본문 발췌를 우선한다. [예시](wuxia/next/works.json)에 맞춰 제목, 지은이, 판본, 주소, 읽은 범위와 직접 요약한 내용을 기록한다. 고정 ID를 쓰고 연습과 시험 작품을 분리한다. 모든 이전 목록에서 다른 제목, 같은 작가, 각색판, 속편, 세계관 중복을 확인하고 연관 작품은 같은 묶음에 둔다. 도구는 현재와 직전 출처 목록의 ID, 주소, 공백과 대소문자를 정리한 제목 중복을 검사한다. 더 오래된 회차는 에이전트가 확인한다.
2. 문제지를 만든다. 선택한 가설은 같은 폴더의 reviews.json과 실행 보고서를 검증할 수 있어야 하며 관측된 작품과 항목을 출처로 삼는다. 예외와 지킬 장점을 보존한다. 가림 시험이면 예측자에게 prompt.json만 전달한다. 같은 세션에서 자료를 찾았다면 소개 노출은 synopsis-seen, 발췌 노출은 excerpt-seen을 쓴다. 이미 리뷰를 봤거나 연습 자료라면 replay로 표시하고 성능 검증에서 뺀다.
3. 배정된 모든 작품에 [예측](wuxia/first/forecast.json)을 남긴다. 예상 반응과 다른 해석을 구체적으로 적고 작품별 항목마다 방향은 하나만 정한다. 리뷰 검색 전에 등록을 마친다. 사용자의 채점 없이 진행하되 자신의 평과 독자의 반응을 구별한다.
4. 같은 장면을 읽은 독자의 직접 감상을 우선한다. 권이나 작품 전체에 대한 평이라면 그 범위를 표시한다. 미리 정한 범위에서 예측과 상관없이 호평과 비판을 수집한다. 조사일, 접근 불가, 제외 이유, 반례를 남긴다. [관측 예시](wuxia/next/reviews.json)처럼 주소, 원문을 구별할 단서, 범위를 붙여 직접 요약한다. 개인 식별 정보와 본문 전문은 저장하지 않는다. 별점만 있는 평가, 홍보문, 자동 요약, 각색판 감상, 중복 전재를 제외한다. 쓸 수 있는 리뷰가 없는 작품은 미결로 둔다.
5. 한 번 공개하고 검증한다. 어떤 반례가 나오면 생각을 바꿀지 기록한다. 새 lesson.json에는 출처인 작품 ID/항목, 바꿀 점, 지킬 장점, 예외를 적는다. 다음 회차에 쓸 잠정 가설을 이 문서에 연결하고 과거 입력은 보존한다.

```powershell
# Set $round to a new folder with works.json. Use a fresh run directory.
$round = "$w/round-03"
python -I -X utf8 -B $tool prepare "$round/works.json" "$round/run" --lesson "$w/next/lesson.json"
# Write forecast.json before opening reviews.
python -I -X utf8 -B $tool lock "$round/run" "$round/forecast.json" --exposure excerpt-seen
# Gather reviews.json only after the lock succeeds.
python -I -X utf8 -B $tool reveal "$round/run" "$round/reviews.json"
python -I -X utf8 -B $tool verify "$round/run" "$round/reviews.json"
```

모든 경로는 로컬이다. 출력 파일은 한 번만 등록한다. 거절된 입력은 최초 등록 전에 고치고, 중단된 기록은 보존한 뒤 새 디렉터리에서 사유를 밝힌다. 검증 명령은 보고서를 다시 계산하고 해시를 비교한다. 원자료의 진위나 접근 순서, 세션 격리, 여러 파일을 함께 바꾼 경우까지 입증할 수는 없다.

## 결과 읽기

premise는 소재, entry는 진입, character는 동기와 선택, relationships는 관계, craft는 직업적 솜씨, dialogue는 대화, combat은 무공과 전투, world는 세계, pace는 속도, causality는 개연성, payoff는 앞에서 쌓은 것의 보상을 뜻한다. 항목별 호평은 positive, 비판은 negative로 적는다. 한 리뷰에서 여러 가지를 관측했다면 같은 위치 단서를 쓴다.

aligned와 opposed는 방향의 일치와 반대를 뜻한다. mixed는 양쪽 반응을 보존한다. unknown은 해당 항목의 근거가 없다는 뜻이다. 예상 밖의 반응도 남긴다. 한 리뷰에서 여러 행이 나올 수 있다. 읽은 구간과 원인, 독자가 실제로 한 말을 따로 확인한다. 소재 호평으로 첫 권을 열 의향을 추정하지 않는다. 언급이 없거나 인기가 높거나 읽은 구간이 다르다는 이유로 정확도를 산출하지 않는다.

## 창작으로 옮기기

역할과 배경, 해결 방법을 바꾼 독립된 상황에서 연습한다. [첫 가설](wuxia/first/lesson.json)은 [기존 비교 시험](../README.md)의 설계로도 쓸 수 있다. [연습 원고](wuxia/first/practice.txt)와 [자체 예측](wuxia/first/practice-note.json)은 조건을 미리 본 한 차례의 시도다. 다음 회차의 무공 가설도 아직 검증 전이다.

```powershell
python -I -X utf8 -B benchmarks/fiction/trial.py prepare "$w/first/lesson.json" .cache/onestep/wuxia-practice
python -X utf8 -B -m unittest discover -s benchmarks -p "test_fiction*.py"
```

향상을 판단하려면 새 과제에서 같은 분량과 조건으로 독립적인 첫 시도를 비교한다. 기존 벤치마크 절차를 따라 원래 방식의 결과와 새 작품으로의 전이, 익명 순서, 첫인상, 실패까지 보존한다. 지킬 장점과 의도한 효과를 함께 확인한다. 독자의 이견을 남기고 반례에 따라 가설을 폐기한다. 독립 근거가 없을 때 자체 검토는 탐색으로 한정한다. 작가 개인 취향, 공개 독자 반응, 창작 원고의 성과를 구별한다. 이번 예비 실행만으로 실제 집필 규칙을 바꾸지 않는다.


[시범 실행 기록](wuxia/pilot.md)에서 출처의 범위, 두 소개문의 정정 내용, 항목별 해석 한계를 확인할 수 있다.
