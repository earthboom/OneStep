"""Draw the field trial report with Pillow and a local Korean font."""
import argparse
from functools import lru_cache
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def render(data, regular, bold):
    img = Image.new("RGB", (1520, 1210), "#F2F5F9")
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


    text(60, 51, "ONESTEP    /    2026.12.16", 23, teal, True)
    text(60, 114, "실무 과제에서 지침이 바꾼 것", 44, ink, True)
    text(1458, 112, data["model"] + "   ·   첫 답변 36건   /   구현 18단계", 23, muted, False, True)
    section((46,174,1474,678))
    text(80,221,"기획  ·  코드 리뷰  ·  공지문",29,ink,True)
    text(1432,222,"과제당 3회  ·  각 6점  ·  입력은 조건별 9회 합계",21,muted,False,True)
    cols=[410,548,688,830,1005,1210,1430]
    for x,v in zip(cols,["기획","리뷰","공지","만점 답변","재진입 대조","신규 입력","전체 입력"]):
        text(x,293,v,21,muted,True,True)
    for i,name in enumerate(["A    기본 모델","B    기존 지침","C    1차 개정","D    보완 후"]):
        arm=name[0]
        g=data["short"][arm]
        y=356+i*65
        if i==3:
            draw.rounded_rectangle((64,y-31,1455,y+32),radius=12,fill="#E3F5F1")
        text(80,y,name,24,teal if i==3 else ink,True)
        vals=[str(g[k]["score"])+"/18" for k in ("studio","dispatchlog","notice")]
        s=g["all"]
        vals += [f"{s['ready']}/9",f"{s['controls']}/3",f"{s['uncached']:,}",f"{s['input']:,}"]
        for x,v in zip(cols,vals):
            text(x,y,v,25,teal if i==3 else ink,i==3,True)
    text(80,628,"재진입 대조는 동일 ID의 즉시 재시도와 재등록 후 재시도를 별도 상태에서 모두 실행한 횟수입니다.",21,muted)
    section((46,707,1474,1047))
    text(80,757,"반품 정산 도구 구현과 정책 변경",29,ink,True)
    text(1432,757,"조건별 2단계 연속 수행  ·  단계별 7개 검사 × 3회",21,muted,False,True)
    cols=[490,715,925,1175,1430]
    for x,v in zip(cols,["1단계 구현","2단계 변경","전부 통과","신규 입력","전체 입력"]):
        text(x,829,v,22,muted,True,True)
    for i,name in enumerate(["A    기본 모델","C    1차 개정","D    보완 후"]):
        g=data["project"][name[0]]
        y=884+i*59
        text(80,y,name,24,teal if i==2 else ink,True)
        for x,v in zip(cols,[f"{g['first']}/21",f"{g['second']}/21",f"{g['complete']}/3",f"{g['uncached']:,}",f"{g['input']:,}"]):
            text(x,y,v,25,teal if i==2 else ink,i==2,True)
    text(60,1101,"첫 답변 A·B는 조건을 가리고 채점했습니다. C·D는 같은 과제로 보완 효과를 살핀 후속 실험입니다.",22,ink,True)
    text(60,1155,"전체 입력은 캐시를 포함합니다. 표본이 작고 실행 순서와 캐시 상태에 따라 비용이 달라질 수 있습니다.",21,muted)
    return img

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    parser.add_argument("--regular", default="malgun.ttf")
    parser.add_argument("--bold", default="malgunbd.ttf")
    args = parser.parse_args()
    render(json.loads(args.result.read_text(encoding="utf-8")), args.regular,
           args.bold).save(args.result.with_suffix(".png"))
