"""Generate the Korean comparison card from the audited results."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import interpretation as bench
import report


def draw(data, path):
    cases = report.read(bench.SCOPE_SOURCE if data.get("scope") else bench.SOURCE)
    image = Image.new("RGB", (1400, 1194), "#eff4f8")
    canvas = ImageDraw.Draw(image)
    navy, grey = "#102d48", "#496179"
    colors = ["#365b86", "#006954"]

    def text(x, y, value, size=24, color=navy, align="lm", bold=False):
        font = ImageFont.truetype("malgunbd.ttf" if bold else "malgun.ttf", size)
        box = canvas.textbbox((x, y), value, font=font, anchor=align)
        if box[0] < 0 or box[2] > image.width or box[3] > image.height:
            raise ValueError(value)
        canvas.text((x, y), value, font=font, anchor=align, fill=color)

    def panel(box):
        canvas.rounded_rectangle(box, radius=20, fill="white")

    canvas.rectangle((0, 0, 1400, 146), fill=navy)
    text(52, 50, "OneStep    /    사용자 의도 해석 벤치마크", 39, "white", bold=True)
    text(52, 104, "기획 전 지침 문단 비교     •     한국어 과제 6개 × 조건별 3회     •     자유 서술형 답변 36개", 24, "#cae4f9")
    text(1345, 55, data["environment"]["model"], 25, "#adf2d9", "rm", True)
    panel((38, 173, 1362, 421))
    panel((38, 446, 709, 977))
    panel((733, 446, 1362, 977))
    text(70, 216, "전체 통과", 28, bold=True)
    text(427, 216, "요구 조건 충족  +  임의 추가 없음  +  필요한 질문만 제시", 22, grey)
    text(70, 494, "과제별 전체 통과", 27, bold=True)
    text(765, 494, "조건별 세부 결과", 27, bold=True)
    for i, arm in enumerate(bench.ARMS):
        stats = data["summary"][arm]
        label = ["이전", "변경"][i]
        color = colors[i]
        y = 276 + 80*i
        text(72, y, label + " 지침", 26, color, bold=True)
        canvas.rounded_rectangle((245,y-18,1055,y+18), 10, fill="#e4ebf3")
        if stats["passed"]:
            canvas.rounded_rectangle((245,y-18,245 + 45*stats["passed"],y+18), 10, fill=color)
        text(1324,y, f'{stats["passed"]}/18   {stats["passed"]/18:.1%}', 27, color, "rm", True)
        x = 427 + i*170
        text(x, 552, label, 23, color, "mm", True)
        for j, c in enumerate(cases):
            y = 608 + j*60
            if not i:
                text(72, y, c["label"], 24)
            rows = sorted((r for r in data["trials"] if r["arm"] == arm and r["case"] == c["id"]),
                          key=lambda r: r["repeat"])
            if [r["repeat"] for r in rows] != [1,2,3]:
                raise ValueError("Missing trials")
            for k, row in enumerate(rows):
                pos = x + 34*(k-1)
                canvas.ellipse((pos-12,y-12,pos+12,y+12),
                               fill=color if row["score"]["passed"] else "white", outline=color, width=3)
        m = stats["mean"]
        metrics = [("요구 조건 충족", f'{stats["required"]-stats["missed"]}/{stats["required"]}'),
                   ("임의 추가 조건", str(stats["extra"])),
                   ("필수 질문 제시", f'{stats["asked"]}/{stats["needs"]}'),
                   ("불필요한 질문", str(stats["needless"])),
                   ("평균 신규 입력", f'{m["uncached"]:,.0f}'),
                   ("평균 전체 입력", f'{m["input"]:,.0f}'),
                   ("평균 출력", f'{m["output"]:,.0f}'),
                   ("평균 소요 시간", f'{m["seconds"]:.2f}초')]
        x = 1107 + i*154
        text(x,552,label,23,color,"mm",True)
        for j, (name, val) in enumerate(metrics):
            y = 603 + j*48
            if not i:
                text(767,y,name,22)
            text(x,y,val,23,color,"mm",True)
    panel((38, 995, 1362, 1066))
    if data.get("scope"):
        pairs = data["pairs"]
        note = (f"범위 검토 지침 비교     직전 지침만 통과 {pairs['loss']}건     변경 지침만 통과 {pairs['gain']}건"
                f"     동반 통과 {pairs['both']}건     동반 실패 {pairs['neither']}건")
    else:
        a, b = (data["sensitivity"][arm]["allow_notice_questions"] for arm in bench.ARMS)
        note = f"채점 기준에 따른 차이     공지 초안의 세부 질문을 허용하면 이전 {a}/18, 변경 {b}/18로 집계됩니다."
    text(64, 1030, note, 24, navy, bold=True)
    text(49, 1104, "● 통과     ○ 미통과      왼쪽부터 1·2·3회차     |     질문은 독립적으로 답할 항목별 집계     |     전체 입력에 캐시 포함", 21, grey)
    text(49, 1150, "같은 과제를 반복한 소규모 비교입니다. 작업 요약의 정확도를 측정했으며, 실제 구현과 전체 하네스의 성능은 평가하지 않았습니다.", 20, grey)
    image.save(path)


def scope_chart(data, followup, path):
    if (not data.get("scope") or data["source"] != followup["source"]
            or data["environment"]["model"] != followup["model"] or data["rubric"] != followup["rubric"]):
        raise ValueError("Expected scope trials on the same model and rubric")
    image = Image.new("RGB", (1420, 1010), "#edf3f7")
    canvas = ImageDraw.Draw(image)
    navy, muted = "#112e49", "#405d72"

    def label(x, y, s, size=23, color=navy, anchor="lm", bold=False):
        font = ImageFont.truetype("malgunbd.ttf" if bold else "malgun.ttf", size)
        canvas.text((x, y), s, font=font, fill=color, anchor=anchor)

    canvas.rectangle((0, 0, 1420, 141), fill=navy)
    label(46, 46, "OneStep   /   요구 범위 보존과 임의 조건 추가 방지", 38, "white", bold=True)
    label(48, 100, f"{followup['model']}     •     신규 과제 6개 × 3회씩     •     비교 36건과 최종 재검사 18건", 24, "#c3e2f4")
    canvas.rounded_rectangle((36, 166, 1384, 847), 22, fill="white")
    label(74, 227, "작업 요약 평가", 27, bold=True)
    metrics = ["전체 통과", "회차별 통과 수", "필수 조건 충족", "임의 추가 조건", "필수 질문 제시", "불필요한 질문",
               "평균 신규 입력 토큰", "평균 출력 토큰", "평균 실행 시간"]
    for j, metric in enumerate(metrics):
        label(74, 308+j*61, metric, 24)
    canvas.rounded_rectangle((1050, 184, 1365, 828), 16, fill="#e2f5ee")
    for y in (266, 397, 638):
        canvas.line((64,y,1351,y),fill="#cadae2",width=2)
    for i, stat in enumerate([data["summary"]["old"], data["summary"]["new"], followup["summary"]]):
        if stat["answers"] != 18:
            raise ValueError("Incomplete scope trials")
        x = 502 + 350*i
        color = "#006450" if i == 2 else navy
        label(x, 226, ["직전 지침", "1차 수정안", "최종 지침 재검사"][i], 26, color, "mm", True)
        vals = [f'{stat["passed"]}/18   {stat["passed"]/18:.1%}', "   ·   ".join(map(str,stat["rounds"])),
                f'{stat["required"]-stat["missed"]}/{stat["required"]}', str(stat["extra"]),
                f'{stat["asked"]}/{stat["needs"]}', str(stat["needless"]), f'{stat["mean"]["uncached"]:,.0f}',
                f'{stat["mean"]["output"]:,.0f}', f'{stat["mean"]["seconds"]:.2f}초']
        for j, v in enumerate(vals):
            label(x,308+j*61,v,31 if not j else 26,color,"mm",not j or i==2)
    label(48,895,"최종 지침은 1차 결과를 본 뒤 같은 과제로 재검사했습니다. 새 과제에서의 개선 폭은 확정할 수 없습니다.",24,navy,bold=True)
    label(48,949,"전체 통과는 필수 조건 보존, 임의 추가 없음, 필요한 질문만 제시한 경우입니다. 사용량과 시간에는 실행 환경의 영향이 포함됩니다.",21,muted)
    image.save(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("--followup", type=Path)
    args = parser.parse_args()
    if args.followup:
        scope_chart(report.read(args.results), report.read(args.followup), args.followup.with_suffix(".png"))
    else:
        draw(report.read(args.results), args.results.with_suffix(".png"))
