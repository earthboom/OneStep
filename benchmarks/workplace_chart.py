"""Render a scored quality comparison with Pillow and the Windows Malgun Gothic fonts."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


CASES = dict(routing="야간 배차", settlement="정산 SQL", notice="고객 공지")
INK = "#132D46"
MUTED = "#506981"
TEAL = "#006859"
AMBER = "#904500"


def draw(data, destination):
    trials = data["trials"]
    arms = ("old", "new")
    keys = Counter((t["case"], t["arm"], t["repeat"], t["stage"]) for t in trials)
    if keys != Counter(product(CASES, arms, (1, 2, 3), (0, 1))):
        raise ValueError("Expected 18 paired workflows")
    img = Image.new("RGB", (1520, 1160), "#F0F4F8")
    canvas = ImageDraw.Draw(img)

    def text(x, y, message, size=24, color=INK, bold=False, align="lm", width=1440):
        font = ImageFont.truetype("malgunbd.ttf" if bold else "malgun.ttf", size)
        box = canvas.textbbox((x, y), message, font=font, anchor=align)
        if box[0] < 0 or box[2] > img.width or box[2] - box[0] > width or box[3] > img.height:
            raise ValueError("Text overflow " + message)
        canvas.text((x, y), message, font=font, anchor=align, fill=color)

    def box(bounds, color, radius=16):
        canvas.rounded_rectangle(bounds, radius, fill=color)

    box((0, 0, 1519, 151), INK, 0)
    text(56, 56, "OneStep   /   실무 과제에서 사용자 의도 반영", 41, "white", True)
    text(56, 111, "과제 3개  ×  지침 2종  ×  3회 반복  ×  초안과 수정본   ·   총 36개 답변", 25, "#C6DCEB")
    text(1460, 59, data["environment"]["model"], 24, "#AEF0E2", True, "rm")
    centers = [640, 1170]
    for arm, label, x in zip(arms, ("이전 지침", "양방향 대조 지침"), centers):
        stats = data["summary"][arm]
        box((x-254, 177, x+254, 327), "white")
        text(x, 216, label, 27, INK, True, "mm")
        text(x, 277, f'{stats["both"]} / 9', 46, TEAL if stats["both"] == 9 else INK, True, "mm")
    text(62, 224, "두 단계 모두 통과", 29, INK, True)
    text(62, 278, "조건별 9개 작업", 23, MUTED)
    box((42, 352, 1478, 707), "white")
    text(68, 401, "과제별 통과", 25, INK, True)
    for x in centers:
        for dx, title in [(-122, "초안"), (122, "수정본")]:
            text(x+dx, 401, title, 25, MUTED, True, "mm")
    for i, (key, label) in enumerate(CASES.items()):
        y = 466 + 62 * i
        text(68, y, label, 25, INK, True)
        for x, arm in zip(centers, arms):
            for stage, offset in enumerate((-122, 122)):
                passed = sum(t["passed"] for t in trials if
                             (t["arm"], t["case"], t["stage"]) == (arm, key, stage))
                mid = x + offset
                box((mid-114, y-24, mid+114, y+24), "#DFF6EF" if passed == 3 else "#FFEBCB", 9)
                text(mid, y, f"{passed} / 3", 25, TEAL if passed == 3 else AMBER, True, "mm")
    text(68, 659, "단계별 합계", 26, INK, True)
    for x, arm in zip(centers, arms):
        for k, offset in (("drafts", -122), ("finals", 122)):
            text(x+offset, 659, f'{data["summary"][arm][k]} / 9', 31, INK, True, "mm")
    box((42, 732, 1478, 1054), "white")
    for i, label in enumerate(("충족한 기준", "수정 중 통과 → 실패", "평균 전체 토큰", "평균 신규 입력 토큰", "평균 소요 시간")):
        y = 775+i*58
        text(68, y, label, 24, MUTED)
        for x, arm in zip(centers, arms):
            d = data["summary"][arm]
            values = [f'{d["checks"]} / 108', f'{d["lost"]}건', f'{d["tokens"]:,.0f}',
                      f'{d["uncached"]:,.0f}', f'{d["seconds"]:.1f}초']
            text(x, y, values[i], 27, INK, True, "mm")
    text(56, 1093, "각 답변은 6개 기준을 모두 만족해야 통과합니다. 시간과 토큰은 답변 1건 기준이며 전체 토큰에는 캐시 적중분을 포함합니다.", 21, MUTED)
    text(56, 1130, "같은 과제를 세 번 반복한 결과입니다. 수정 요청은 각 초안을 새 세션에 전달했습니다. 두 조건 모두 OneStep을 사용했습니다.", 21, MUTED)
    img.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    draw(json.loads(args.result.read_bytes()), args.result.with_suffix(".png"))
