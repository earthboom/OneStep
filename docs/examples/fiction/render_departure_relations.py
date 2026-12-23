"""Render the scene's selected relationship views locally, without network calls.

Run from the repository root. Manuscript facts and view sources live in the
companion JSON; the fixed layout is specific to this small worked example.
"""
from pathlib import Path
import hashlib
import html
import json
import re

BASE = Path(__file__).resolve().parent
STEM = "2026-11-17-departure-list-relations"
DATA = BASE / (STEM + ".json")
FONT = "'Malgun Gothic','Apple SD Gothic Neo',sans-serif"


def esc(value):
    return html.escape(str(value), quote=True)


def text(x, y, value, size=19, anchor="middle", color="#182c3a", weight=400):
    lines = value.split("\n")
    return '<text x="%s" y="%s" text-anchor="%s" fill="%s" font-size="%s" font-weight="%s">%s</text>' % (
        x, y, anchor, color, size, weight,
        ''.join('<tspan x="%s" dy="%s">%s</tspan>' % (x, 0 if i == 0 else size * 1.5, esc(line))
                for i, line in enumerate(lines)))


def rect(x, y, w, h, fill="#ffffff", stroke="#b8c7d0", radius=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>'


def arrow(x1, y1, x2, y2, dashed=False):
    dash = ' stroke-dasharray="7 6"' if dashed else ''
    return f'<path d="M{x1},{y1} L{x2},{y2}" stroke="#42657a" stroke-width="2" fill="none"{dash} marker-end="url(#arrow)"/>'


def svg(content, height, title, desc):
    # The three SVGs share one HTML document, so marker and ARIA IDs must differ.
    prefix = 'v' + hashlib.sha256(title.encode('utf-8')).hexdigest()[:8]
    content = content.replace('url(#arrow)', f'url(#{prefix}-arrow)')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {height}" role="img" aria-labelledby="{prefix}-title {prefix}-desc">
<title id="{prefix}-title">{esc(title)}</title><desc id="{prefix}-desc">{esc(desc)}</desc>
<defs><marker id="{prefix}-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#42657a"/></marker></defs>
<rect width="900" height="{height}" fill="#f4f7fa"/>
<g font-family="{FONT}">{content}</g></svg>'''


def agreement(d):
    view = d['views']['agreement']
    parts = [text(45, 48, '출항 명단 · ' + view['title'], 27, 'start', weight=600),
             text(45, 82, 'P2  공개 동의 직후 / 전송 직전 · 원고 v3', 18, 'start', '#496171')]
    labels = view['node_labels']
    for x, ident, relid in [(35, 'narrator', 'R11'), (325, 'captain', 'R12'), (615, 'jinwoo', 'R13')]:
        cx = x + 125
        parts += [arrow(cx, 230, cx, 545), rect(x, 125, 250, 105),
                  text(cx, 164, labels[ident][0], 25, weight=600),
                  text(cx, 201, labels[ident][1], 17, color='#496171')]
        parts += [rect(x-2, 297, 254, 155, '#f4f7fa', '#f4f7fa'),
                  text(cx, 325, view['edge_labels'][relid], 19),
                  text(cx, 434, relid + (' · R14 승인' if relid == 'R13' else ''), 16, color='#496171')]
    parts += [rect(35, 550, 830, 125, '#e5eef3', '#7699ac'),
              text(450, 590, '공개 전송 합의', 25, weight=600),
              text(450, 628, '사고 당일 원본 기록 · 세 사람의 조건이 연결된 하나의 사건', 20),
              text(45, 723, '실선: 각 인물이 합의에 건 조건. 친밀함이나 전면적 신뢰를 뜻하지 않음.', 18, 'start'),
              text(45, 755, '자원 표시는 장면 초기 기준. 지급·무죄·영구 보관은 확인되지 않음.', 18, 'start')]
    return svg(''.join(parts), 800, view['title'], '세 인물이 사고 당일 원본 공개 전송에 서로 다른 조건으로 참여한다.')


def context(d):
    v = d['views']['context']
    p = [text(45, 48, v['title'], 27, 'start', weight=600),
         text(45, 82, '보고서의 주장과 원고의 관찰을 구분', 18, 'start', '#496171'),
         arrow(370, 213, 190, 368, True), arrow(530, 213, 710, 368, True),
         rect(330, 115, 240, 98), text(450, 173, '회사 / 본사', 25, weight=600),
         rect(55, 235, 305, 97, '#f4f7fa', '#f4f7fa'),
         text(207, 263, '보고서 주장: 추가 적재\nR02 · 사실 확정 아님', 18),
         rect(540, 225, 320, 120, '#f4f7fa', '#f4f7fa'),
         text(700, 251, '보고서 주장: 감독자 임의 차단\nR03 · 진우 연결은 역할상 추정\n보고서 인용에 실명은 없음', 17),
         rect(65, 372, 250, 83), text(190, 423, '강 선장', 25, weight=600),
         rect(585, 372, 250, 83), text(710, 423, '진우', 25, weight=600),
         rect(65, 545, 250, 83), text(190, 595, '화자', 25, weight=600),
         arrow(315, 586, 585, 586),
         text(450, 570, '오빠라고 지칭 · R01', 18),
         rect(585, 545, 250, 83), text(710, 579, '오빠', 25, weight=600),
         text(710, 611, '사고 관련 인물', 17, color='#496171'),
         text(45, 685, '점선 = 문서가 제기한 주장. 회사의 책임이나 인물의 유죄 판정이 아님.', 18, 'start'),
         text(45, 718, '화자와 오빠의 친족 관계만 기록. 생사 등 본문이 확정하지 않은 정보는 유보.', 18, 'start')]
    return svg(''.join(p), 755, v['title'], '회사 보고서의 두 주장과 화자의 친족 관계. 진우에 대한 보고서 대상 연결은 추정이다.')


def sequence(d):
    v = d['views']['sequence']
    names = {'N': '화자', 'C': '강 선장', 'J': '진우'}
    p = [text(45, 48, v['title'], 27, 'start', weight=600),
         text(45, 82, '위에서 아래로 · 제안 / 거절 / 동의 / 실행을 구분', 18, 'start', '#496171')]
    y = 120
    for line in v['mermaid'].splitlines():
        if 'Note over' in line:
            label = line.split(': ', 1)[1]
            p += [rect(35, y, 830, 56, '#e5eef3', '#b8c7d0'), text(55, y+35, label, 20, 'start', weight=600)]
            y += 83
        else:
            m = re.match(r'\s*([NCJ])->>([NCJ]): (.+)', line)
            if not m:
                continue
            a, b, label = m.groups()
            actor = names[a] + (' · 행동' if a == b else ' → ' + names[b])
            p += [text(55, y+17, actor, 18, 'start', '#42657a', 600), text(345, y+17, label, 18, 'start')]
            y += 54
    p += [text(45, y+35, '협상 발화의 방향과 행동 순서를 요약. 관계의 실제 대상·근거는 JSON에서 확인.', 17, 'start')]
    return svg(''.join(p), y+80, v['title'], '조회 전부터 공개 합의와 실행까지의 협상 순서를 네 단계로 나눈다.')


def main():
    d = json.loads(DATA.read_text(encoding='utf-8'))
    src = Path(d['sources']['scene_v3']['path'])
    if hashlib.sha256(src.read_bytes()).hexdigest() != d['sources']['scene_v3']['raw_sha256']:
        raise SystemExit('Manuscript changed: revalidate annotations before rendering.')
    rendered = {}
    for key, render in [('agreement', agreement), ('context', context), ('sequence', sequence)]:
        content = render(d)
        path = BASE / (STEM + '-' + key + '.svg')
        path.write_text(content, encoding='utf-8')
        path.with_suffix('.mmd').write_text(d['views'][key]['mermaid'], encoding='utf-8')
        rendered[key] = content
    # A local, offline document; the SVGs and source JSON remain separate exports.
    nav = ''.join(f'<button type="button" data-view="{k}" aria-pressed="{str(k == "agreement").lower()}">{esc(d["views"][k]["title"])}</button>' for k in rendered)
    panels = ''.join(f'<section id="{k}" {"" if k == "agreement" else "hidden"}>{value}</section>' for k, value in rendered.items())
    document = '''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>출항 명단 관계도</title>
<style>body{margin:0;background:#f4f7fa;color:#182c3a;font:16px "Malgun Gothic",sans-serif}main{max-width:1000px;margin:auto;padding:20px}nav{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}button{font:inherit;border:1px solid #7699ac;border-radius:8px;background:#fff;color:#182c3a;padding:10px 14px;cursor:pointer}button[aria-pressed="true"]{background:#264b61;color:white}button:focus-visible{outline:3px solid #42657a;outline-offset:3px}svg{display:block;width:100%;height:auto}footer{line-height:1.8;margin:14px 0}a{color:#244c65}section[hidden]{display:none}</style>
<main><nav aria-label="관계도 보기">''' + nav + '</nav>' + panels + '''<footer>원고 v3에 근거한 편집용 도식. 전체 관계·근거: <a href="''' + STEM + '.json">JSON</a> · <a href="' + STEM + '''.md">해설과 조사 자료</a><br>작은 화면에서는 도식을 확대해 읽을 수 있습니다. 세 가지 보기는 같은 원고와 기록을 참조합니다.</footer></main>
<script>const buttons=[...document.querySelectorAll('button[data-view]')];buttons.forEach(b=>b.addEventListener('click',()=>{buttons.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));document.querySelectorAll('main>section').forEach(s=>s.hidden=s.id!==b.dataset.view)}));</script></html>'''
    (BASE / (STEM + '.html')).write_text(document, encoding='utf-8')
    print(json.dumps({'rendered':list(rendered),'source_sha256':d['sources']['scene_v3']['raw_sha256']},ensure_ascii=False))


if __name__ == '__main__':
    main()
