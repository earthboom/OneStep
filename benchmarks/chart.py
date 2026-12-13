"""Render a complete benchmark report as a Korean PNG using Pillow and Noto Sans KR.

Run python -B benchmarks/chart.py benchmarks/results/2026-12-12.json
or pass the report.json produced by report.py. The PNG is saved beside its input.
Use --font PATH for a local Noto Sans KR variable font outside Windows Fonts.
"""
import argparse
from collections import defaultdict
from functools import lru_cache
import json
from math import isfinite
from pathlib import Path
import re
from statistics import mean

ARMS = "ABC"
LABELS = (("기본 AI", "프로젝트 자료만"), ("OneStep", "빈 저장소"), ("OneStep", "지식·기록 제공"))
COLORS = ("#526781", "#3659CA", "#007C71")
INK, MUTED, LINE = "#112743", "#50647A", "#DBE4EE"
REVIEW = ("지연 재현", "원인과 테스트 공백 설명", "예약 시작 취소 확인", "재생 후 새 페이드 확인")


def measurements(report):
    """Check denominators and aggregates before drawing a full, balanced run."""
    groups = defaultdict(dict)
    for row in report["trials"]:
        group = groups[row["case"], row["repeat"]]
        arm = row["arm"]
        if row["status"] != "scored" or arm in group:
            raise ValueError("Expected one scored row per task, repeat and arm")
        group[arm] = row
    if not groups or len(groups) != report["matched"]:
        raise ValueError("No complete comparison")
    repeats = defaultdict(set)
    total = 0
    for (case, repeat), group in groups.items():
        repeats[case].add(repeat)
        if set(group) != set(ARMS):
            raise ValueError("Missing condition")
        widths = set()
        for row in group.values():
            checks = row.get("checks")
            if checks is None and case == "spacing-only":
                checks = [row["passed"]]
            if not checks or any(type(c) is not bool for c in checks) or checks.count(False) != row["omissions"]:
                raise ValueError("Invalid requirement count")
            widths.add(len(checks))
        if len(widths) != 1:
            raise ValueError("Inconsistent scoring criteria")
        total += widths.pop()
    if any(numbers != set(range(1, len(numbers) + 1)) or len(numbers) * len(repeats) != len(groups)
           for numbers in repeats.values()):
        raise ValueError("Incomplete repetitions")
    metrics = []
    for arm in ARMS:
        rows = [g[arm] for g in groups.values()]
        stats = report["arms"][arm]
        passed = sum(r["passed"] for r in rows)
        missed = sum(r["omissions"] for r in rows)
        if (passed, missed) != (stats["passed"], stats["omissions"]):
            raise ValueError("Scores disagree with trial data")
        for key in ("seconds", "uncached"):
            if (any(not isfinite(r[key]) or r[key] < 0 for r in rows)
                    or round(mean(r[key] for r in rows), 2) != stats["mean"][key]):
                raise ValueError(f"Invalid {key} mean")
        metrics.append(dict(passed=passed, met=total - missed, seconds=stats["mean"]["seconds"],
                            tokens=stats["mean"]["uncached"]))
    return metrics, total, len(repeats), len(groups) // len(repeats)


def render(report, date="", font_path="NotoSansKR-VF.ttf"):
    from PIL import Image, ImageDraw, ImageFont

    metrics, total, cases, repeats = measurements(report)
    count = cases * repeats
    review = {r["arm"]: r["checks"] for r in report["trials"] if r["case"] == "review"}
    detail = repeats == 1 and review and all(len(v) == len(REVIEW) for v in review.values())
    height = 990 if detail else 736
    image = Image.new("RGB", (1440 * 2, height * 2), "#F3F6FA")
    draw = ImageDraw.Draw(image)

    @lru_cache(None)
    def font(size, weight):
        face = ImageFont.truetype(str(font_path), size * 2)
        face.set_variation_by_axes([weight])
        return face

    def text(x, y, string, size, weight=550, color=INK, align="l", width=None):
        face = font(size, weight)
        while width and draw.textlength(string, font=face) > width * 2:
            size -= 1
            if size < 16:
                raise ValueError(f"Label too wide: {string}")
            face = font(size, weight)
        draw.text((x * 2, y * 2), string, font=face, fill=color, anchor=align + "m")

    def box(x, y, w, h, color, radius=0):
        draw.rounded_rectangle((x * 2, y * 2, (x + w) * 2 - 1, (y + h) * 2 - 1),
                               radius=radius * 2, fill=color)

    for i, h in enumerate((14, 24, 34)):
        box(56 + 13 * i, 70 - h, 10, h, COLORS[i], 2)
    text(108, 50, "OneStep", 30, 850)
    text(268, 51, "성능 벤치마크", 25, 650, MUTED)
    metadata = "    /    ".join(filter(None, (date, report["model"], f"총 {count * 3}회 실행")))
    text(1384, 51, metadata, 22, 550, MUTED, "r", 820)

    passes = [m["passed"] for m in metrics]
    if len(set(passes)) == 1:
        unit = "개 과제" if repeats == 1 else "회"
        headline = f"세 조건 모두 {count}{unit} 중 {passes[0]}{'개' if repeats == 1 else '회'} 통과"
    else:
        headline = f"조건별 과제 통과율은 {min(passes)/count:.0%} ~ {max(passes)/count:.0%}"
    text(54, 132, headline, 53, 850, width=1330)
    a, b, c = metrics
    if b["met"] == c["met"] > a["met"] and min(b["tokens"], c["tokens"]) > a["tokens"] > 0:
        low, high = sorted(m["tokens"] / a["tokens"] for m in (b, c))
        summary = (f"OneStep을 쓴 두 조건은 기본 AI보다 누락이 {b['met'] - a['met']}건 적었고, "
                   f"캐시를 제외한 평균 입력 토큰은 기본 AI의 {low:.1f}~{high:.1f}배였습니다.")
    else:
        summary = "과제별 필수 항목을 모두 충족하고 중대 오류와 잘못된 사례 적용이 없어야 통과합니다."
    text(56, 201, summary, 27, 500, MUTED, width=1328)

    box(52, 254, 1336, 404, "white", 23)
    text(86, 300, "실험 조건", 23, 700)
    text(436, 300, "과제 통과", 23, 700, align="m")
    text(556, 300, "요구 사항 충족", 23, 700)
    text(827, 300, "평균 실행 시간", 23, 700)
    text(1098, 300, "평균 입력 토큰", 23, 700)
    text(1350, 301, "캐시 제외", 19, 550, MUTED, "r")
    for i, m in enumerate(metrics):
        y, color = 388 + i * 103, COLORS[i]
        box(86, y - 51, 1264, 1, LINE)
        box(86, y - 22, 44, 44, color, 12)
        text(108, y - 2, ARMS[i], 25, 800, "white", "m")
        text(146, y - 16, LABELS[i][0], 27, 740)
        text(146, y + 17, LABELS[i][1], 20, 500, MUTED)
        text(436, y - 2, f"{m['passed']} / {count}", 30, 700, align="m", width=148)
        for key, x, w, value in (("met", 556, 210, f"{m['met']} / {total}"),
                                  ("seconds", 827, 210, f"{m['seconds']:.2f}초"),
                                  ("tokens", 1098, 252, f"{m['tokens']:,.0f}")):
            limit = total if key == "met" else max(r[key] for r in metrics)
            text(x, y - 15, value, 31, 750, width=w if key == "met" else w - 70)
            if key != "met" and a[key]:
                ratio = "기준" if i == 0 else f"{m[key]/a[key]:.2f}배"
                text(x + w, y - 12, ratio, 20, 650, MUTED, "r", 75)
            box(x, y + 18, w, 13, "#E7EDF4", 4)
            if m[key]:
                box(x, y + 18, max(1, round(w * m[key] / limit)), 13, color, 4)
            if key == "met" and total <= 26:
                for j in range(1, total):
                    box(x + round(w * j / total) - 1, y + 18, 2, 13, "white")

    if detail:
        box(52, 688, 1336, 224, "#122B47", 22)
        text(86, 738, "코드 리뷰", 31, 800, "white")
        text(86, 791, "항목별 충족 여부", 22, 500, "#C3D4E7")
        for col, name in enumerate(REVIEW):
            x = 458 + 254 * col
            text(x, 728, name, 21, 650, "white", "m", 245)
            for i, arm in enumerate(ARMS):
                y = 780 + 45 * i
                if col == 0:
                    text(302, y, arm, 22, 700, "white", "m")
                ok = review[arm][col]
                color = "#6CE6C6" if ok else "#FFC399"
                if ok:
                    draw.line([(2*x-60, 2*y), (2*x-49, 2*y+11), (2*x-28, 2*y-13)],
                              fill=color, width=6, joint="curve")
                else:
                    box(x - 38, y - 1, 14, 3, color, 1)
                text(x + 13, y - 1, "충족" if ok else "미충족", 20, 650, color, "m")

    note = f"합성 과제 {cases}개  ·  과제당 조건별 {repeats}회 실행  ·  " + (
        "반복 일관성은 확인하지 않았습니다." if repeats == 1 else "시간과 토큰은 실행당 평균입니다.")
    text(56, height - 39, note, 21, 500, MUTED, width=1000)
    text(1384, height - 39, "입력 토큰은 정수로 반올림", 20, 500, MUTED, "r")
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path, help="Fully scored report.json or dated result JSON")
    parser.add_argument("--font", default="NotoSansKR-VF.ttf", help="Noto Sans KR variable font path")
    args = parser.parse_args()
    if args.report.suffix.lower() != ".json":
        parser.error("Expected a JSON report")
    stamp = args.report.stem if re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.report.stem) else ""
    try:
        data = json.loads(args.report.read_text(encoding="utf-8"))
        image = render(data, stamp, args.font)
        output = args.report.with_suffix(".png")
        image.save(output)
        print(output)
    except (ImportError, OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
