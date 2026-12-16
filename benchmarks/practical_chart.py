"""Draw the reviewed A/B report with Pillow and a local Korean font."""
import argparse
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def render(data, regular, bold):
    labels = {c["id"]: c["field"] for c in json.loads(
        Path(__file__).with_name("practical_blind.json").read_text(encoding="utf-8"))}
    rows = data["answers"]
    if Counter((r["case"], r["arm"]) for r in rows) != Counter(
            (k, a) for k in labels for a in "AB"):
        raise ValueError("Need all seven pairs")
    cells = {(r["case"], r["arm"]): r for r in rows}
    a, b = (data["summary"][arm] for arm in "AB")
    for arm, totals in zip("AB", (a, b)):
        group = [cells[k, arm] for k in labels]
        if (sum(sum(r["checks"]) for r in group) != totals["score"]
                or any(sum(r["metrics"][field] for r in group) != totals[field]
                       for field in ("input", "uncached", "output"))
                or sum(r["repair"] == 0 for r in group) != totals["ready"]):
            raise ValueError("Inconsistent result")
    img = Image.new("RGB", (1520, 1090), "#F2F5F9")
    draw = ImageDraw.Draw(img)
    ink, muted, blue, teal = "#142B46", "#4E647A", "#516AA0", "#00796F"

    @lru_cache(None)
    def font(size, heavy):
        return ImageFont.truetype(str(bold if heavy else regular), size)

    def text(x, y, value, size=23, color=ink, heavy=False, right=False):
        draw.text((x, y), str(value), font=font(size, heavy), fill=color,
                  anchor="rm" if right else "lm")

    def section(box):
        draw.rounded_rectangle(box, radius=22, fill="white", outline="#DCE4ED", width=2)

    if "initial_comparison" in data:
        before, after = "이전", "수정 후"
        title = "작업별 지침 선택  |  첫 답변 비교"
        caption = "ONESTEP    /    ROUTING"
        transition = "이전 → 이후"
        note = "기존 7건은 블라인드 평가에서 가져왔습니다. 수정 후에는 같은 과제를 1회씩 다시 실행해 AI가 조건을 알고 평가했습니다."
    else:
        before, after = "기본", "OneStep"
        title = "실무 과제 7종  |  첫 답변 블라인드 평가"
        caption = "ONESTEP    /    BLIND COMPARISON"
        transition = "기본 → 적용"
        note = "조건별 1회씩 비교한 표본입니다. 수정 필요도는 AI 평가이며, 시간은 개별 세션의 합계입니다."
    text(60, 50, caption + "                                     " + data["date"], 21, teal, True)
    text(60, 118, title, 45, ink, True)
    text(1460, 116, data["model"] + "    ·    14회 실행", 24, muted, False, True)
    for i, (title, key, unit) in enumerate([
            ("채점 기준 충족", "score", " / 42"), ("바로 사용 가능", "ready", " / 7"),
            ("신규 입력 토큰", "uncached", ""), ("실행 시간 합계", "seconds", "초")]):
        x = 60 + 355 * i
        section((x, 180, x + 335, 369))
        text(x + 24, 214, title, 23, muted, True)
        for j, (label, row, color) in enumerate([(before, a, blue), (after, b, teal)]):
            y = 272 + j * 54
            text(x + 24, y, label, 20, color, True)
            text(x + 310, y, f"{row[key]:,.0f}" + unit, 29, color, True, True)
    section((60, 397, 1460, 924))
    text(92, 441, "분야", 23, muted, True)
    text(342, 441, before, 22, blue, True)
    text(617, 441, after, 22, teal, True)
    text(1150, 441, "신규 입력   " + transition, 22, muted, True, True)
    text(1425, 441, "시간(초)   " + transition, 22, muted, True, True)
    for i, (k, field) in enumerate(labels.items()):
        y = 504 + i * 63
        draw.line((92, y - 32, 1426, y - 32), fill="#E4EAF1", width=1)
        text(92, y, field, 24, ink, True)
        left, right = cells[k, "A"], cells[k, "B"]
        for x, r, color in [(342, left, blue), (617, right, teal)]:
            for n in range(6):
                start = x + n * 28
                draw.rounded_rectangle((start, y - 10, start + 22, y + 10), radius=4,
                                       fill=color if n < r["score"] else "#DFE6EF")
            text(x + 208, y, str(r["score"]) + "/6", 22, color, True, True)
        for x, key in [(1150, "uncached"), (1425, "seconds")]:
            text(x, y, f"{left['metrics'][key]:,.0f}  →  {right['metrics'][key]:,.0f}",
                 22, ink, False, True)
    text(65, 969, f"캐시 포함 입력    {a['input']:,} → {b['input']:,}       |       출력    {a['output']:,} → {b['output']:,}", 24, ink, True)
    text(65, 1028, note, 21, muted)
    return img


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    parser.add_argument("--regular", default="malgun.ttf")
    parser.add_argument("--bold", default="malgunbd.ttf")
    args = parser.parse_args()
    render(json.loads(args.result.read_text(encoding="utf-8")), args.regular,
           args.bold).save(args.result.with_suffix(".png"))
