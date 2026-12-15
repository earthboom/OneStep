"""Render the results of a paired retention run with Korean fonts."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import report
from retention import STAGES


def draw(data, diagnostic, path):
    image = Image.new("RGB", (1400, 1194), "#edf3f7")
    canvas = ImageDraw.Draw(image)
    navy, gray, green, blue = "#11314b", "#51697d", "#006b57", "#30578a"
    fonts = {}

    def text(x, y, value, size=25, color=navy, align="lm", bold=False):
        key = (size, bold)
        if key not in fonts:
            fonts[key] = ImageFont.truetype("malgunbd.ttf" if bold else "malgun.ttf", size)
        font = fonts[key]
        box = canvas.textbbox((x, y), value, font=font, anchor=align)
        if min(box) < 0 or box[2] > image.width or box[3] > image.height:
            raise ValueError(value)
        canvas.text((x, y), value, font=font, anchor=align, fill=color)

    def panel(box):
        canvas.rounded_rectangle(box, radius=20, fill="white")

    canvas.rectangle((0, 0, 1400, 144), fill=navy)
    text(52, 51, "OneStep    /    단계별 요구사항 유지율", 41, "white", bold=True)
    text(52, 104, "한국어 SQL 과제 3개  ×  조건별 3회  ×  단계 3개     •     총 54개 독립 세션", 24, "#d1e5f5")
    text(1348, 54, data["model"], 27, "#a9f1dc", "rm", True)
    panel((38, 170, 1362, 435))
    panel((38, 458, 702, 787))
    panel((725, 458, 1362, 787))
    panel((38, 811, 1362, 966))
    text(72, 215, "유지한 조건", 27, bold=True)
    text(73, 398, "단계별 점수는 해당 산출물만 평가합니다. 연속 유지는 세 단계에서 모두 통과한 조건입니다.", 22, gray)
    for j, label in enumerate(["기획", "설계", "구현 실행", "연속 유지"]):
        text(373+j*267, 215, label, 25, gray, "mm", True)
    text(72, 504, "최초 누락과 복구", 28, bold=True)
    text(760, 504, "회차별 연속 유지", 28, bold=True)
    for j, label in enumerate(["기획", "설계", "구현", "최종 복구"]):
        text(263+j*115, 570, label, 22, gray, "mm")
    for j, label in enumerate(["1회", "2회", "3회"]):
        text(957+j*147, 570, label, 22, gray, "mm")
    text(72, 740, "최종 복구는 앞서 놓쳤다가 구현에서 통과한 조건 수", 21, gray)
    text(759, 740, "각 회차는 과제 3개에서 조건 24개를 평가", 21, gray)
    text(72, 852, "작업당 평균", 25, bold=True)
    for j, label in enumerate(["전체 입력", "신규 입력", "출력", "입력 + 출력", "소요 시간"]):
        text(364+j*217, 852, label, 22, gray, "mm", True)
    for i, (arm, name, color) in enumerate([("old", "기본", blue), ("new", "대조 추가", green)]):
        stats = data["summary"][arm]
        y = 280+i*61
        text(72, y, name, 27, color, bold=True)
        for j, value in enumerate([stats["passed"][stage] for stage in STAGES] + [stats["uninterrupted"]]):
            total = stats["total"]
            text(373+j*267, y, f"{value/total:.1%}   {value}/{total}", 25, color, "mm", True)
        y = 625+i*55
        for x in (72, 760):
            text(x, y, name, 23, color, bold=True)
        for j, value in enumerate([stats["first"][stage] for stage in STAGES] + [stats["recovered_at_end"]]):
            text(263+j*115, y, str(value), 28, color, "mm", True)
        for j, value in enumerate(stats["rounds"]):
            text(957+j*147, y, f"{value}/24", 25, color, "mm", True)
        y = 898+i*41
        text(72, y, name, 23, color, bold=True)
        m = stats["mean"]["workflow"]
        values = [m["input"], m["uncached"], m["output"], m["input"]+m["output"]]
        for j, value in enumerate([f"{v:,.0f}" for v in values] + [f'{m["seconds"]:.1f}초']):
            text(364+j*217, y, value, 23, color, "mm", True)
    if diagnostic["plan"] != data["plan"]:
        raise ValueError("Different diagnostic run")
    canvas.rounded_rectangle((38, 988, 1362, 1114), radius=20, fill="#fff1db")
    text(72, 1026, "별도 검사    /    긴급 여부가 비어 있는 배차", 25, "#864009", bold=True)
    text(72, 1076, "답변 검토 후 추가한 검사로, 위 유지율에는 포함하지 않았습니다.", 22, "#703d18")
    for i, (arm, name) in enumerate([("old", "기본"), ("new", "대조 추가")]):
        samples = [v for v in diagnostic["observations"] if v["arm"] == arm]
        if sorted(v["repeat"] for v in samples) != [1, 2, 3]:
            raise ValueError("Incomplete diagnostic")
        text(980+i*240, 1050, f'{name}  {sum(v["passed"] for v in samples)}/3', 27, "#864009", "mm", True)
    text(52, 1152, "기본 지침에 단계별 원문 대조 문단만 추가했습니다. 기획·설계는 지침 구분을 가리고 판정했고 구현은 SQLite로 실행했습니다.", 21, gray)
    image.save(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("diagnostic", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    draw(report.read(args.data), report.read(args.diagnostic), args.output)
