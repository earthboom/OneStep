"""Render per-case pass counts and token costs for a complete holdout report."""
import argparse
from functools import lru_cache
import json
from pathlib import Path

from chart import ARMS, COLORS, INK, LINE, MUTED, measurements

LABELS = {
    "handoff": ("코드 리뷰", "같은 대기열로 이동"),
    "receipt": ("코드 리뷰", "전달 실패 후 재시도"),
    "buckets": ("코드 구현", "팀별 상한"),
    "windows": ("코드 구현", "연속 구간 병합"),
    "kiln": ("게임 기획", "가마 생산과 폐기량"),
    "relay": ("게임 기획", "교대 보너스"),
    "ink": ("소설 창작", "등대의 위험 신호"),
    "stamp": ("소설 창작", "기록관의 선택"),
    "ledger": ("지식 활용", "동기화 규칙 변경"),
    "survey": ("지식 활용", "집단별 완료율"),
}


def groups(data):
    metrics, total, count, repeats = measurements(data)
    rows = data["trials"]
    if (total, count, repeats) != (120, 10, 3) or set(r["case"] for r in rows) != set(LABELS):
        raise ValueError("Expected all ten cases, three arms and three rounds")
    if any(len(r["checks"]) != 4 or r["passed"] != (all(r["checks"]) and
           not r["critical"] and not r["transfer"]) for r in rows):
        raise ValueError("Inconsistent ratings")
    for a, metric in zip(ARMS, metrics):
        sample = [r for r in rows if r["arm"] == a]
        metric["cases"] = {k: sum(r["passed"] for r in sample if r["case"] == k) for k in LABELS}
        metric["total_tokens"] = sum(r["input"] + r["output"] for r in sample) / len(sample)
    return metrics


def render(data, font_path):
    from PIL import Image, ImageDraw, ImageFont
    metrics = groups(data)
    image = Image.new("RGB", (2680, 2380), "#F2F6FA")
    draw = ImageDraw.Draw(image)

    @lru_cache(None)
    def font(size, weight):
        face = ImageFont.truetype(str(font_path), size * 2)
        face.set_variation_by_axes([weight])
        return face

    def text(x, y, value, size=23, weight=600, color=INK, align="l"):
        draw.text((x * 2, y * 2), value, font=font(size, weight), fill=color, anchor=align + "m")

    def box(x, y, w, h, color, radius=0):
        draw.rounded_rectangle((2*x, 2*y, 2*(x+w), 2*(y+h)), radius=radius*2, fill=color)

    text(54, 49, "OneStep    /    신규 과제 벤치마크", 28, 820, COLORS[1])
    text(1286, 50, f"{data['model']}    ·    과제 10개    ·    조건별 3회    ·    총 90회", 22, 530, MUTED, "r")
    text(52, 129, "새 과제에서 필수 검증을 얼마나 충족했나", 46, 820)
    titles = ("A   기본 AI", "B   OneStep  ·  빈 저장소", "C   OneStep  ·  지식과 기록")
    for i, metric in enumerate(metrics):
        x, color = 50 + i*418, COLORS[i]
        box(x, 193, 403, 237, "white", 18)
        text(x+26, 230, titles[i], 24, 730, color)
        text(x+25, 292, f"{metric['passed']} / 30회", 39, 830)
        text(x+380, 298, f"항목 {metric['met']}/120", 20, 600, MUTED, "r")
        box(x+25, 337, 353, 1, LINE)
        for j, (label, key) in enumerate([("캐시 제외 입력", "tokens"), ("전체 입력 + 출력", "total_tokens")]):
            text(x+26, 365+j*36, label, 19, 520, MUTED)
            text(x+377, 365+j*36, f"{metric[key]:,.0f}", 22, 710, INK, "r")
    box(50, 458, 1239, 635, "white", 18)
    text(82, 497, "과제별 전체 통과 횟수", 25, 730)
    for i, a in enumerate(ARMS):
        text(665+i*240, 497, a, 25, 780, COLORS[i], "m")
    for j, (key, (area, title)) in enumerate(LABELS.items()):
        y = 563+j*55
        if j % 2 == 0:
            box(80, y-29, 1178, 1, LINE)
            text(82, y, area, 21, 600, MUTED)
        text(250, y, title, 23, 610)
        for i, m in enumerate(metrics):
            x = 582+i*240
            value = m["cases"][key]
            for n in range(3):
                box(x+n*34, y-9, 29, 19, COLORS[i] if n < value else "#E6ECF3", 4)
            text(x+165, y, f"{value}/3", 21, 700, INK, "r")
    text(56, 1124, "과제마다 필수 항목 4개를 모두 충족하고 중대 오류와 잘못된 사례 적용이 없을 때 통과합니다.", 20, 520, MUTED)
    text(56, 1161, "토큰은 실행당 평균입니다. 각 과제의 세 번은 같은 입력을 반복한 결과입니다.", 20, 520, MUTED)
    return image.resize((1340, 1190), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--font", default="NotoSansKR-VF.ttf")
    args = parser.parse_args()
    if args.report.suffix.lower() != ".json":
        parser.error("Expected JSON")
    render(json.loads(args.report.read_text(encoding="utf-8")), args.font).save(args.report.with_suffix(".png"))
