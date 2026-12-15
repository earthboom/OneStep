"""Render a scored quality comparison with Pillow and the Windows Malgun Gothic fonts."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


CASES = dict(picking="코드 수정", shelf="코드 리뷰", parcel="시스템 설계", beacon="게임 기획",
             notice="고객 공지", lantern="소설 집필", dispatch="복합 조건 판정")
INK = "#132D46"
MUTED = "#506981"
TEAL = "#006859"
AMBER = "#904500"


def draw(data, destination):
    trials = data["trials"]
    keys = Counter((t["case"], t["arm"], t["repeat"]) for t in trials if t["status"] == "scored")
    if keys != Counter(product(CASES, "ABC", (1, 2, 3))) or len(trials) != 63:
        raise ValueError("Expected 63 scored trials")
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
    text(56, 55, "OneStep   /   첫 답변의 품질과 비용", 42, "white", True)
    text(56, 111, "같은 모델과 요청   ·   7개 과제 × 3개 환경 × 3회   ·   과제별 필수 기준 4개를 모두 충족해야 통과",
         24, "#C6DCEB")
    text(1460, 58, data["environment"]["model"], 24, "#AEF0E2", True, "rm")
    centers = [548, 910, 1272]
    box((42, 178, 1478, 728), "white")
    text(78, 221, "과제별 통과 횟수", 27, INK, True)
    for x, label in zip(centers, ["A    일반 환경", "B    OneStep 기본", "C    OneStep + 지식·기록"]):
        text(x, 221, label, 25, INK, True, "mm", 340)
    for i, (key, label) in enumerate(CASES.items()):
        y = 282 + 54 * i
        text(78, y, label, 25)
        for x, arm in zip(centers, "ABC"):
            n = sum(t["passed"] for t in trials if t["case"] == key and t["arm"] == arm)
            box((x-169, y-22, x+169, y+22), ["#FCDDCF", "#FBE8D0", "#FFF2D9", "#DCFAF0"][n], 8)
            text(x, y, str(n)+" / 3", 25, TEAL if n == 3 else AMBER, True, "mm")
    text(78, 676, "첫 답변 통과", 27, INK, True)
    box((42, 750, 1478, 1062), "white")
    for i, label in enumerate(("충족한 기준", "중대 오류", "평균 전체 토큰", "평균 신규 입력 토큰", "평균 소요 시간")):
        text(78, 791+i*57, label, 24, MUTED)
    for x, arm in zip(centers, "ABC"):
        stats = data["arms"][arm]
        text(x, 675, f'{stats["passed"]} / 21', 35, INK, True, "mm")
        sample = [t for t in trials if t["arm"] == arm]
        tokens = sum(t["input"] + t["output"] for t in sample) / len(sample)
        values = [f'{84-stats["omissions"]} / 84', f'{stats["critical"]}건', f'{tokens:,.0f}',
                  f'{stats["mean"]["uncached"]:,.0f}', f'{stats["mean"]["seconds"]:.1f}초']
        for i, label in enumerate(values):
            text(x, 791+i*57, label, 26, INK, True, "mm", 330)
    text(56, 1096, "전체 토큰은 캐시를 포함한 입력과 출력의 합계입니다. 신규 입력은 캐시 적중분을 제외합니다.", 21, MUTED)
    text(56, 1131, "분야마다 합성 과제 1개를 반복했습니다. 통과 횟수는 실제 업무 전반의 성공률을 뜻하지 않습니다.", 21, MUTED)
    img.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    draw(json.loads(args.result.read_bytes()), args.result.with_suffix(".png"))
