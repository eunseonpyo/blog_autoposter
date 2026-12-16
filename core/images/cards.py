"""이미지 카드 HTML 빌더.

각 카드는 레이아웃·색감·그래픽 요소가 완전히 다르게 설계됨.
  01 thumb      : 대각선 그라디언트 배너 + 초대형 타이포 + 원형 제품 일러스트 + 스티커
  02 scene      : 폴라로이드 프레임 안 SVG 사용 장면 일러스트 + 손글씨풍 캡션
  03 problem    : 다크 모드, 좌우 지그재그 말풍선 + 경고 아이콘 + FAIL 도장
  04 compare    : 화이트/네이비 2단 스펙 비교표 + 가로 막대 차트(가격 or 점수)
  05 pros_cons  : 초록/빨강 좌우 분할 + 엄지 아이콘 + 비추천 대상 다크 스트립
  06 checklist  : 노란 줄노트 + 마스킹테이프 + 체크박스 배지 + 회전 도장 결론
  07~ item      : 제품별 스펙 시트 – 대형 일러스트, 가격 태그, 별점, 레이더 차트
"""
from __future__ import annotations

import math
from html import escape

from config import BLOG_NAME, FONT_STACK, IMAGE_WIDTH
from core.models import Draft, Item, won
from core.images.svg_art import product_svg, scene_svg, icon_svg, stars_svg

W = IMAGE_WIDTH


def e(s) -> str:
    return escape(str(s or ""))


def page(body: str, css: str) -> str:
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:transparent}}
body{{font-family:{FONT_STACK};-webkit-font-smoothing:antialiased;word-break:keep-all}}
#card{{width:{W}px;position:relative;overflow:hidden}}
{css}
</style></head><body>{body}</body></html>"""


def _wrap_title(title: str, max_chars: int = 9) -> list[str]:
    """제목을 단어 단위로 2~3줄로 나눔."""
    words, lines, cur = title.split(), [], ""
    for w in words:
        if cur and len(cur) + len(w) + 1 > max_chars:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    if len(lines) > 3:
        lines = lines[:2] + [" ".join(lines[2:])]
    return lines


# ───────────────────────────── 01 썸네일 ─────────────────────────────
def thumb(d: Draft, cat: dict, headline: str) -> str:
    item = d.items[0] if d.items else Item(name=d.topic)
    L = len(headline)
    size, per = (112, 8) if L <= 20 else (92, 10) if L <= 28 else (76, 12)
    lines = _wrap_title(headline, per)
    title_html = "".join(f'<div class="t-line"><span>{e(l)}</span></div>' for l in lines)
    n = len(d.items)
    research = d.mode == "research"
    sticker = f"{n}종 비교" if n > 1 else ("단점 정리" if research else "한 달 실사용")
    sticker_top = "후기분석" if research else "솔직후기"
    css = f"""
#card{{height:{W}px;background:linear-gradient(135deg,{cat['accent']} 0%,{cat['ink']} 100%);color:#fff}}
.stripe{{position:absolute;width:1600px;height:120px;background:rgba(255,255,255,.07);transform:rotate(-35deg)}}
.pill{{position:absolute;left:72px;top:72px;padding:14px 30px;border-radius:999px;background:#fff;color:{cat['ink']};
  font-size:34px;font-weight:800;letter-spacing:-1px}}
.title{{position:absolute;left:72px;top:190px;right:72px}}
.t-line{{font-size:{size}px;font-weight:900;letter-spacing:-5px;line-height:1.18}}
.t-line span{{background:linear-gradient(transparent 62%,{cat['accent2']}aa 62%);padding:0 6px}}
.sub{{margin-top:34px;padding-left:6px;font-size:40px;font-weight:600;opacity:.92;letter-spacing:-1px}}
.circle{{position:absolute;right:-60px;bottom:-60px;width:520px;height:520px;border-radius:50%;background:#fff;
  box-shadow:0 30px 80px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center}}
.circle svg{{width:330px;height:330px;margin:-60px 0 0 -60px}}
.sticker{{position:absolute;right:400px;bottom:350px;width:190px;height:190px;border-radius:50%;
  background:#ffe14d;color:#1d1d1d;display:flex;flex-direction:column;align-items:center;justify-content:center;
  font-weight:900;font-size:36px;letter-spacing:-1.5px;transform:rotate(-12deg);box-shadow:0 10px 30px rgba(0,0,0,.25);
  border:6px dashed #1d1d1d}}
.sticker small{{font-size:24px;font-weight:700}}
.blog{{position:absolute;left:78px;bottom:72px;font-size:30px;font-weight:700;opacity:.85}}
.blog b{{display:inline-block;width:16px;height:16px;border-radius:50%;background:{cat['accent2']};margin-right:12px}}"""
    stripes = "".join(f'<div class="stripe" style="left:-300px;top:{-100 + i * 330}px"></div>' for i in range(5))
    body = f"""<div id="card">{stripes}
  <div class="pill">{e(cat['label'])}</div>
  <div class="title">{title_html}<div class="sub">단점까지 솔직하게, 돈 아끼는 선택법</div></div>
  <div class="circle">{product_svg(item.icon or cat['default_icon'], cat['accent'])}</div>
  <div class="sticker"><small>{sticker_top}</small><span style="font-size:{36 if len(sticker) <= 5 else 28}px">{e(sticker)}</span></div>
  <div class="blog"><b></b>{e(BLOG_NAME)}</div>
</div>"""
    return page(body, css)


# ───────────────────────────── 02 장면 ─────────────────────────────
def scene(d: Draft, cat: dict, caption: str) -> str:
    item = d.items[0] if d.items else Item(name=d.topic)
    css = f"""
#card{{background:{cat['soft']};padding:70px 80px 60px}}
.polaroid{{background:#fff;padding:28px 28px 34px;border-radius:6px;box-shadow:0 24px 60px rgba(0,0,0,.14);
  transform:rotate(-1.6deg)}}
.polaroid svg{{display:block;width:100%;height:auto;border-radius:4px}}
.cap{{margin-top:26px;font-size:40px;font-weight:800;color:{cat['ink']};letter-spacing:-1.5px;text-align:center}}
.cap em{{font-style:normal;color:{cat['accent']}}}
.tape{{position:absolute;top:40px;left:50%;width:200px;height:56px;margin-left:-100px;background:{cat['accent2']};
  opacity:.75;transform:rotate(3deg)}}
.meta{{display:flex;justify-content:space-between;margin-top:44px;font-size:28px;color:{cat['ink']};opacity:.75;font-weight:600}}
.meta span{{background:#fff;padding:10px 22px;border-radius:999px}}"""
    body = f"""<div id="card"><div class="tape"></div>
  <div class="polaroid">{scene_svg(cat['scene'], cat['accent'], cat['accent2'], item.icon or cat['default_icon'])}
    <div class="cap">{e(caption)}</div></div>
  <div class="meta"><span>{"조사 기준 · " + e(d.researched_at or "작성일") if d.mode == "research" else "사용 기간 · " + e(d.usage_period)}</span><span>{e(cat['label'])} 기록</span></div>
</div>"""
    return page(body, css)


# ───────────────────────────── 03 문제점 ─────────────────────────────
def problem(d: Draft, cat: dict) -> str:
    colors = ["#ff5a5f", "#ffb020", "#b38cff"]
    bubbles = []
    for i, (text, ic) in enumerate(d.pain_points[:3]):
        side = "left" if i % 2 == 0 else "right"
        c = colors[i % 3]
        bubbles.append(f"""<div class="row {side}">
      <div class="ic" style="border-color:{c}">{icon_svg(ic, c, 76)}</div>
      <div class="bubble" style="--c:{c}"><div class="no" style="color:{c}">FAIL 0{i + 1}</div>{e(text)}</div></div>""")
    css = """
#card{background:#161824;color:#f1f2f6;padding:80px 70px 90px}
.top{display:flex;align-items:center;gap:22px}
.top h2{font-size:66px;font-weight:900;letter-spacing:-3px;line-height:1.2}
.top h2 em{font-style:normal;color:#ff5a5f}
.desc{margin:18px 0 50px;font-size:32px;color:#9a9db0;font-weight:500}
.row{display:flex;align-items:center;gap:28px;margin-bottom:38px}
.row.right{flex-direction:row-reverse}
.ic{flex:0 0 130px;height:130px;border-radius:50%;border:5px solid;display:flex;align-items:center;justify-content:center;background:#20232f}
.bubble{position:relative;flex:1;background:#232637;border:2px solid #31354a;border-radius:28px;padding:34px 40px;
  font-size:40px;font-weight:700;line-height:1.4;letter-spacing:-1.2px}
.bubble .no{font-size:24px;font-weight:900;letter-spacing:3px;margin-bottom:8px}
.row.left .bubble::before,.row.right .bubble::before{content:"";position:absolute;top:44px;width:28px;height:28px;background:#232637;
  border:2px solid #31354a;transform:rotate(45deg)}
.row.left .bubble::before{left:-16px;border-top:none;border-right:none}
.row.right .bubble::before{right:-16px;border-bottom:none;border-left:none}
.stamp{position:absolute;right:56px;top:60px;border:6px solid #ff5a5f;color:#ff5a5f;font-size:42px;font-weight:900;
  padding:10px 26px;border-radius:14px;transform:rotate(12deg);letter-spacing:2px;opacity:.9}
.foot{margin-top:20px;text-align:center;font-size:30px;color:#c8cad6}
.foot b{color:#fff;background:#ff5a5f;padding:4px 14px;border-radius:8px}"""
    body = f"""<div id="card">
  <div class="stamp">실패담</div>
  <div class="top">{icon_svg('warn', '#ffb020', 88)}<h2>이런 경험,<br><em>저만 있는 거 아니죠?</em></h2></div>
  <div class="desc">{e(cat['label'])} 살 때 제일 많이 후회하는 포인트 3가지</div>
  {''.join(bubbles)}
  <div class="foot">그래서 이번엔 <b>이 기준으로</b> {"비교했어요" if d.mode == "research" else "확인하고 골랐어요"}</div>
</div>"""
    return page(body, css)


# ───────────────────────────── 04 비교표 + 차트 ─────────────────────────────
def compare(d: Draft, cat: dict) -> str:
    items = d.items
    keys = []
    for it in items:
        for k in it.specs:
            if k not in keys:
                keys.append(k)
    keys = keys[:6]
    best_value = min(items, key=lambda x: x.price or 10**12) if len(items) > 1 else None

    head = "".join(
        f'<th><div class="mini">{product_svg(it.icon or cat["default_icon"], cat["accent"], 90, 90)}</div>'
        f'{e(it.display_short)}{"<i>가성비 PICK</i>" if it is best_value else ""}</th>' for it in items)
    price_row = "<tr><td class='k'>가격</td>" + "".join(
        f'<td class="price">{e(won(it.price))}{f"<s>{it.original_price:,}</s>" if it.discount_rate else ""}</td>'
        for it in items) + "</tr>"
    rows = "".join(
        "<tr><td class='k'>" + e(k) + "</td>" + "".join(f"<td>{e(it.specs.get(k, '-'))}</td>" for it in items) + "</tr>"
        for k in keys)

    # 막대 차트: 2개 이상 → 가격 비교, 1개 → 항목별 점수
    bars = []
    if len(items) > 1 and any(it.price for it in items):
        mx = max(it.price for it in items) or 1
        chart_title = "가격 비교 (낮을수록 지갑에 친절)"
        palette = [cat["accent"], "#ff8a3d", "#1fb6a6", "#e05a8b"]
        for i, it in enumerate(items):
            pct = max(8, it.price / mx * 100)
            bars.append(f'<div class="bar"><span class="bl">{e(it.display_short)}</span><div class="track">'
                        f'<div class="fill" style="width:{pct:.0f}%;background:{palette[i % 4]}">{it.price:,}원</div></div></div>')
    else:
        chart_title = "항목별 체감 점수 (5점 만점)"
        it = items[0]
        for k, v in it.scores.items():
            bars.append(f'<div class="bar"><span class="bl">{e(k)}</span><div class="track">'
                        f'<div class="fill" style="width:{v / 5 * 100:.0f}%;background:{cat["accent"]}">{v}</div></div></div>')

    css = f"""
#card{{background:#ffffff;color:#1b2140}}
.hd{{background:#1b2140;color:#fff;padding:56px 70px 50px;position:relative}}
.hd small{{display:inline-block;background:{cat['accent']};padding:8px 20px;border-radius:8px;font-size:26px;font-weight:800}}
.hd h2{{font-size:62px;font-weight:900;letter-spacing:-2.5px;margin-top:18px}}
.hd .grid{{position:absolute;right:50px;top:40px;width:220px;height:150px;opacity:.18;
  background-image:linear-gradient(#fff 2px,transparent 2px),linear-gradient(90deg,#fff 2px,transparent 2px);background-size:30px 30px}}
table{{width:calc(100% - 120px);margin:46px 60px 0;border-collapse:separate;border-spacing:0;font-size:32px}}
th{{background:{cat['soft']};padding:22px 14px;font-size:34px;font-weight:900;letter-spacing:-1px;position:relative;vertical-align:bottom}}
th:first-child{{background:transparent}}
th:nth-child(2){{border-top-left-radius:22px}} th:last-child{{border-top-right-radius:22px}}
th .mini{{display:flex;justify-content:center;margin-bottom:6px}}
th i{{position:absolute;top:-18px;left:50%;transform:translateX(-50%);background:#ff3d6e;color:#fff;font-style:normal;
  font-size:22px;padding:6px 16px;border-radius:999px;white-space:nowrap}}
td{{padding:22px 14px;text-align:center;border-bottom:2px solid #edf0f6;font-weight:600}}
td.k{{text-align:left;color:#6a7190;font-weight:800;width:200px;padding-left:10px}}
td.price{{font-size:36px;font-weight:900;color:{cat['accent']}}}
td.price s{{display:block;font-size:24px;color:#a0a6bd;font-weight:600}}
.chart{{margin:50px 60px 70px;padding:40px 44px;background:#f6f7fb;border-radius:26px}}
.chart h3{{font-size:34px;font-weight:900;margin-bottom:26px;letter-spacing:-1px}}
.bar{{display:flex;align-items:center;margin:16px 0}}
.bl{{flex:0 0 220px;font-size:28px;font-weight:700;color:#4a5170}}
.track{{flex:1;height:54px;background:#e4e7f0;border-radius:14px;overflow:hidden}}
.fill{{height:100%;border-radius:14px;color:#fff;font-weight:800;font-size:26px;display:flex;align-items:center;
  justify-content:flex-end;padding-right:18px;white-space:nowrap}}"""
    body = f"""<div id="card">
  <div class="hd"><div class="grid"></div><small>SPEC CHECK</small><h2>한눈에 보는 핵심 비교</h2></div>
  <table><thead><tr><th></th>{head}</tr></thead><tbody>{price_row}{rows}</tbody></table>
  <div class="chart"><h3>{e(chart_title)}</h3>{''.join(bars)}</div>
</div>"""
    return page(body, css)


# ───────────────────────────── 05 장단점 ─────────────────────────────
def pros_cons(d: Draft, cat: dict) -> str:
    multi = len(d.items) > 1
    pros, cons, nots = [], [], []
    for it in d.items:
        tag = f'<b>{e(it.display_short)}</b>' if multi else ""
        per = max(1, min(3, 5 // len(d.items)))       # 상품 수에 맞춰 골고루
        pros += [f"{tag}{e(p)}" for p in it.pros[:per]]
        cons += [f"{tag}{e(c)}" for c in it.cons[:per]]
        nots += it.not_for[:2]
    nots = list(dict.fromkeys(nots))[:3]
    li_p = "".join(f"<li><span class='dot'>+</span><div>{p}</div></li>" for p in pros[:5])
    li_c = "".join(f"<li><span class='dot'>−</span><div>{c}</div></li>" for c in cons[:5])
    not_html = "".join(f'<div class="nf">{icon_svg("person_x", "#ffb4b4", 64)}<span>{e(n)}</span></div>' for n in nots)
    css = """
#card{background:#fff}
.title{padding:56px 70px 30px;font-size:58px;font-weight:900;letter-spacing:-2.5px;color:#1d1f2b}
.title span{font-size:30px;font-weight:700;color:#8b8fa3;display:block;letter-spacing:-.5px;margin-top:8px}
.split{display:flex;min-height:560px}
.col{flex:1;padding:44px 44px 50px}
.col.p{background:#e8f8ee;border-right:4px dashed #fff}
.col.c{background:#fdeceb}
.col h3{display:flex;align-items:center;gap:16px;font-size:46px;font-weight:900;letter-spacing:-1.5px;margin-bottom:24px}
.col.p h3{color:#16a05a} .col.c h3{color:#e2443f}
ul{list-style:none}
li{display:flex;gap:16px;font-size:31px;font-weight:600;line-height:1.42;margin-bottom:22px;color:#2a2d3a;letter-spacing:-.8px}
li b{display:block;font-size:22px;font-weight:800;opacity:.6;margin-bottom:2px}
.dot{flex:0 0 44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;
  font-weight:900;font-size:32px;color:#fff;margin-top:2px}
.p .dot{background:#16a05a} .c .dot{background:#e2443f}
.nfbar{background:#2a1e22;color:#fff;padding:40px 60px 50px}
.nfbar h4{font-size:36px;font-weight:900;margin-bottom:24px;color:#ffb4b4;letter-spacing:-1px}
.nfs{display:flex;gap:22px;flex-wrap:wrap}
.nf{display:flex;align-items:center;gap:14px;background:#3a2b30;border-radius:18px;padding:16px 26px 16px 16px;
  font-size:28px;font-weight:700}"""
    body = f"""<div id="card">
  <div class="title">{"후기로 본 진짜 장단점" if d.mode == "research" else "써보니까 진짜 이랬어요"}<span>{"구매 후기·스펙 기준 장점 vs 솔직한 단점" if d.mode == "research" else "실사용 기준 장점 vs 솔직한 단점"}</span></div>
  <div class="split">
    <div class="col p"><h3>{icon_svg('thumb_up', '#16a05a', 56)}{"장점" if d.mode == "research" else "좋았던 점"}</h3><ul>{li_p}</ul></div>
    <div class="col c"><h3>{icon_svg('thumb_down', '#e2443f', 56)}{"단점" if d.mode == "research" else "아쉬운 점"}</h3><ul>{li_c}</ul></div>
  </div>
  <div class="nfbar"><h4>이런 분께는 비추천해요</h4><div class="nfs">{not_html}</div></div>
</div>"""
    return page(body, css)


# ───────────────────────────── 06 체크리스트 ─────────────────────────────
def checklist(d: Draft, cat: dict) -> str:
    rows = "".join(f"""<div class="ck"><div class="box">{icon_svg('check', cat['accent'], 46)}</div>
      <div class="num">{i + 1:02d}</div><div class="txt">{e(t)}</div></div>""" for i, t in enumerate(d.checklist[:6]))
    css = f"""
#card{{background:#3a3226;padding:70px 64px 80px}}
.paper{{position:relative;background:#fff8d9;border-radius:6px;padding:110px 60px 60px 130px;
  background-image:repeating-linear-gradient(#fff8d9 0 74px,#c9dff2 74px 76px);box-shadow:0 20px 50px rgba(0,0,0,.35)}}
.paper::before{{content:"";position:absolute;left:96px;top:0;bottom:0;width:4px;background:#f19a9a}}
.tape{{position:absolute;top:-22px;width:180px;height:50px;background:rgba(255,255,255,.55);border:1px solid rgba(0,0,0,.05)}}
.tape.l{{left:40px;transform:rotate(-8deg)}} .tape.r{{right:40px;transform:rotate(6deg)}}
.paper h2{{position:absolute;top:22px;left:130px;font-size:54px;font-weight:900;letter-spacing:-2px;color:#2d2a20}}
.paper h2 em{{font-style:normal;background:#ffe14d;padding:0 8px}}
.ck{{display:flex;align-items:center;height:76px;gap:18px}}
.box{{flex:0 0 58px;height:58px;border:4px solid #2d2a20;border-radius:10px;background:#fff;display:flex;align-items:center;justify-content:center}}
.num{{font-size:26px;font-weight:900;color:{cat['accent']};width:44px}}
.txt{{font-size:34px;font-weight:700;color:#2d2a20;letter-spacing:-1px}}
.verdict{{display:flex;align-items:center;gap:36px;margin-top:56px}}
.stampc{{flex:0 0 210px;height:210px;border-radius:50%;border:8px double #e2443f;color:#e2443f;display:flex;
  align-items:center;justify-content:center;text-align:center;font-size:40px;font-weight:900;line-height:1.15;
  transform:rotate(-14deg);letter-spacing:-1px}}
.vbox{{flex:1;background:#fff;border-radius:24px;padding:34px 40px;font-size:38px;font-weight:800;line-height:1.45;
  color:#2d2a20;letter-spacing:-1.2px;box-shadow:0 10px 0 {cat['accent']}}}"""
    body = f"""<div id="card"><div class="paper"><div class="tape l"></div><div class="tape r"></div>
  <h2>구매 전 <em>체크리스트</em></h2>{rows}</div>
  <div class="verdict"><div class="stampc">한 줄<br>결론</div><div class="vbox">{e(d.verdict)}</div></div>
</div>"""
    return page(body, css)


# ───────────────────────────── 07~ 제품별 카드 ─────────────────────────────
def _radar(scores: dict, color: str, size: int = 420) -> str:
    keys = list(scores)[:6]
    n = len(keys)
    cx = cy = size / 2
    R = size / 2 - 95

    def pt(i, r):
        ang = -math.pi / 2 + 2 * math.pi * i / n
        return cx + r * math.cos(ang), cy + r * math.sin(ang)

    grid = ""
    for lv in range(1, 6):
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * lv / 5) for i in range(n)))
        grid += f'<polygon points="{pts}" fill="none" stroke="#d5d9e4" stroke-width="2"/>'
    axes = "".join(f'<line x1="{cx}" y1="{cy}" x2="{pt(i, R)[0]:.1f}" y2="{pt(i, R)[1]:.1f}" stroke="#d5d9e4" stroke-width="2"/>'
                   for i in range(n))
    vals = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, R * scores[k] / 5) for i, k in enumerate(keys)))
    dots = "".join(f'<circle cx="{pt(i, R * scores[k] / 5)[0]:.1f}" cy="{pt(i, R * scores[k] / 5)[1]:.1f}" r="8" fill="{color}"/>'
                   for i, k in enumerate(keys))
    labels = ""
    for i, k in enumerate(keys):
        x, y = pt(i, R + 40)
        labels += (f'<text x="{x:.1f}" y="{y + 10:.1f}" text-anchor="middle" font-size="26" font-weight="800" '
                   f'fill="#3b3f52">{e(k)} {scores[k]}</text>')
    return (f'<svg style="overflow:visible" width="{size}" height="{size}" viewBox="0 0 {size} {size}">{grid}{axes}'
            f'<polygon points="{vals}" fill="{color}" fill-opacity=".28" stroke="{color}" stroke-width="5"/>{dots}{labels}</svg>')


def item_card(d: Draft, cat: dict, it: Item, idx: int) -> str:
    letter = "ABCDEFGH"[idx]
    points = "".join(f"<li>{e(p)}</li>" for p in (it.points or it.pros)[:3])
    best = "".join(f'<span class="chip">{e(b)}</span>' for b in it.best_for[:3])
    disc = f'<div class="disc">-{it.discount_rate}%</div>' if it.discount_rate else ""
    css = f"""
#card{{background:{cat['soft']};padding:60px 60px 64px}}
.bigletter{{position:absolute;right:30px;top:-60px;font-size:420px;font-weight:900;color:{cat['accent']};opacity:.09;line-height:1}}
.label{{font-size:28px;font-weight:900;color:{cat['accent']};letter-spacing:4px}}
.name{{font-size:56px;font-weight:900;color:{cat['ink']};letter-spacing:-2.5px;margin:10px 0 6px;line-height:1.2;max-width:860px}}
.brand{{font-size:28px;color:{cat['ink']};opacity:.6;font-weight:700}}
.main{{display:flex;gap:40px;margin-top:36px;align-items:center}}
.art{{flex:0 0 440px;height:440px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;
  box-shadow:inset 0 -14px 0 {cat['accent2']}66}}
.art svg{{width:300px;height:300px}}
.right{{flex:1}}
.tag{{position:relative;display:inline-flex;align-items:center;background:{cat['ink']};color:#fff;font-size:48px;font-weight:900;
  padding:18px 36px 18px 60px;clip-path:polygon(28px 0,100% 0,100% 100%,28px 100%,0 50%);letter-spacing:-1px}}
.tag::before{{content:"";position:absolute;left:22px;width:16px;height:16px;border-radius:50%;background:{cat['soft']}}}
.disc{{display:inline-block;margin-left:14px;background:#ff3d6e;color:#fff;font-weight:900;font-size:34px;padding:12px 20px;
  border-radius:14px;vertical-align:middle}}
.orig{{font-size:26px;color:#8b8fa3;margin-top:10px;text-decoration:line-through}}
.stars{{display:flex;align-items:center;gap:4px;margin:24px 0 10px}}
.stars b{{margin-left:12px;font-size:32px;font-weight:900;color:{cat['ink']}}}
ul{{list-style:none;margin-top:18px}}
li{{font-size:30px;font-weight:700;color:#2a2d3a;padding:12px 0 12px 44px;position:relative;letter-spacing:-.8px;line-height:1.35}}
li::before{{content:"";position:absolute;left:0;top:20px;width:26px;height:26px;border-radius:8px;background:{cat['accent']}}}
.lower{{display:flex;gap:30px;margin-top:40px;align-items:center;background:#fff;border-radius:30px;padding:20px 40px 20px 20px}}
.lower h4{{font-size:32px;font-weight:900;color:{cat['ink']};margin-bottom:16px}}
.chip{{display:inline-block;background:{cat['soft']};color:{cat['ink']};border:3px solid {cat['accent']};font-size:26px;
  font-weight:800;padding:10px 20px;border-radius:999px;margin:0 10px 12px 0}}"""
    body = f"""<div id="card"><div class="bigletter">{letter}</div>
  <div class="label">PRODUCT {letter}</div>
  <div class="name">{e(it.name)}</div><div class="brand">{e(it.brand)}</div>
  <div class="main">
    <div class="art">{product_svg(it.icon or cat['default_icon'], cat['accent'])}</div>
    <div class="right">
      <div><span class="tag">{e(won(it.price))}</span>{disc}</div>
      {f'<div class="orig">정가 {it.original_price:,}원</div>' if it.discount_rate else ''}
      <div class="stars">{stars_svg(it.rating or 4)}<b>{it.rating or 4:.1f}</b></div>
      <ul>{points}</ul>
    </div>
  </div>
  <div class="lower">{_radar(it.scores, cat['accent'], 400)}
    <div><h4>이런 분께 추천</h4>{best}</div></div>
</div>"""
    return page(body, css)
