"""원고(draft) + facts + 이미지 목록을 블록으로 조립해 Markdown / HTML / 일반 텍스트로 내보낸다.

대가성 문구는 여기서 본문 맨 위와 맨 끝에 자동으로 넣는다. 원고에 직접 쓰지 않는다.
"""
from __future__ import annotations

import html
from pathlib import Path

Block = tuple  # ("kind", ...payload)


def _won(price: int | None) -> str:
    return f"{price:,}원" if isinstance(price, int) else "가격 확인 필요"


def build_blocks(draft: dict, facts: dict, brand: dict, categories: dict, images: list[dict]) -> list[Block]:
    cat_cfg = categories["categories"][facts["category"]]
    titles = categories.get("section_titles", {})
    sections = draft.get("sections", {})
    products = facts.get("products", [])
    disclosure = brand["disclosure"].strip()

    imgs_after: dict[str, list[dict]] = {}
    for img in images:
        imgs_after.setdefault(img.get("after", "_end"), []).append(img)

    blocks: list[Block] = [("disclosure", disclosure), ("h1", draft["title"])]
    for img in imgs_after.get("_top", []):
        blocks.append(("img", img["file"], img["alt"]))

    for key in cat_cfg.get("sections", []):
        paragraphs = sections.get(key) or []
        has_extra = key in ("products", "compare", "pros_cons", "checklist") and (products or key == "checklist")
        if not paragraphs and not has_extra:
            continue
        if titles.get(key):
            blocks.append(("h2", titles[key]))
        for p in paragraphs:
            blocks.append(("p", p))

        if key == "products":
            for p in products:
                blocks.append(("h3", p["name"]))
                price_note = f"{_won(p.get('price'))}"
                if p.get("price_checked_at"):
                    price_note += f" ({p['price_checked_at']} 확인, 변동될 수 있어요)"
                blocks.append(("p", f"가격: {price_note}"))
                if p.get("link"):
                    blocks.append(("link", p["link"], f"{p['name']} 보러 가기"))
        elif key == "compare" and products:
            spec_keys = list((products[0].get("specs") or {}).keys())
            header = ["항목", *[p["name"] for p in products]]
            rows = [["가격", *[_won(p.get("price")) for p in products]]]
            rows += [[k, *[str((p.get("specs") or {}).get(k, "-")) for p in products]] for k in spec_keys]
            blocks.append(("table", header, rows))
        elif key == "pros_cons":
            for p in products:
                blocks.append(("h3", p["name"]))
                blocks.append(("ul", [f"장점: {x}" for x in p.get("pros", [])] + [f"단점: {x}" for x in p.get("cons", [])]))
        elif key == "checklist":
            blocks.append(("checklist", draft.get("checklist", [])))

        for img in imgs_after.get(key, []):
            blocks.append(("img", img["file"], img["alt"]))

    for img in imgs_after.get("_end", []):
        blocks.append(("img", img["file"], img["alt"]))

    sources = [s for s in facts.get("sources", []) if s.get("url")]
    if sources:
        blocks.append(("h2", "참고 자료"))
        blocks.append(("ul", [f"{s.get('title') or s['url']} — {s['url']} ({s.get('checked_at', '')} 확인)" for s in sources]))

    tags = [t.lstrip("#").replace(" ", "") for t in draft.get("hashtags", []) if t.strip()]
    if tags:
        blocks.append(("tags", tags))

    blocks.append(("disclosure", disclosure))
    return blocks


def to_markdown(blocks: list[Block]) -> str:
    out: list[str] = []
    for b in blocks:
        kind = b[0]
        if kind == "disclosure":
            out.append(f"> {b[1]}")
        elif kind == "h1":
            out.append(f"# {b[1]}")
        elif kind == "h2":
            out.append(f"## {b[1]}")
        elif kind == "h3":
            out.append(f"### {b[1]}")
        elif kind == "p":
            out.append(b[1])
        elif kind == "img":
            out.append(f"![{b[2]}]({b[1]})")
        elif kind == "link":
            out.append(f"[{b[2]}]({b[1]})")
        elif kind == "ul":
            out.append("\n".join(f"- {x}" for x in b[1]))
        elif kind == "checklist":
            out.append("\n".join(f"- [ ] {x}" for x in b[1]))
        elif kind == "table":
            header, rows = b[1], b[2]
            lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
            lines += ["| " + " | ".join(r) + " |" for r in rows]
            out.append("\n".join(lines))
        elif kind == "tags":
            out.append(" ".join(f"#{t}" for t in b[1]))
    return "\n\n".join(out) + "\n"


def to_plain_text(blocks: list[Block]) -> str:
    """네이버 에디터에 붙여 넣거나 검사할 때 쓰는 텍스트. 이미지는 [이미지: 파일명] 으로 표시."""
    out: list[str] = []
    for b in blocks:
        kind = b[0]
        if kind in ("disclosure", "h1", "h2", "h3", "p"):
            out.append(b[1])
        elif kind == "img":
            out.append(f"[이미지: {Path(b[1]).name}]")
        elif kind == "link":
            out.append(f"{b[2]}: {b[1]}")
        elif kind == "ul":
            out.extend(f"· {x}" for x in b[1])
        elif kind == "checklist":
            out.extend(f"☐ {x}" for x in b[1])
        elif kind == "table":
            out.append(" / ".join(b[1]))
            out.extend(" / ".join(r) for r in b[2])
        elif kind == "tags":
            out.append(" ".join(f"#{t}" for t in b[1]))
    return "\n\n".join(out) + "\n"


def to_html(blocks: list[Block], title: str) -> str:
    e = html.escape
    body: list[str] = []
    for b in blocks:
        kind = b[0]
        if kind == "disclosure":
            body.append(f'<p class="disclosure">{e(b[1])}</p>')
        elif kind in ("h1", "h2", "h3"):
            body.append(f"<{kind}>{e(b[1])}</{kind}>")
        elif kind == "p":
            body.append(f"<p>{e(b[1])}</p>")
        elif kind == "img":
            body.append(f'<figure><img src="{e(b[1])}" alt="{e(b[2])}"></figure>')
        elif kind == "link":
            body.append(f'<p><a href="{e(b[1])}" rel="sponsored nofollow">{e(b[2])}</a></p>')
        elif kind == "ul":
            body.append("<ul>" + "".join(f"<li>{e(x)}</li>" for x in b[1]) + "</ul>")
        elif kind == "checklist":
            body.append('<ul class="check">' + "".join(f"<li>☐ {e(x)}</li>" for x in b[1]) + "</ul>")
        elif kind == "table":
            head = "".join(f"<th>{e(h)}</th>" for h in b[1])
            rows = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in b[2])
            body.append(f"<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>")
        elif kind == "tags":
            body.append('<p class="tags">' + " ".join(f"#{e(t)}" for t in b[1]) + "</p>")

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<style>
  body {{ max-width: 720px; margin: 40px auto; padding: 0 20px; font-family: 'Noto Sans KR', 'Malgun Gothic', sans-serif; line-height: 1.8; color: #2b2b2b; }}
  h1 {{ font-size: 1.7em; line-height: 1.4; }}
  h2 {{ margin-top: 2.2em; border-left: 6px solid #FF8A3D; padding-left: 10px; }}
  figure {{ margin: 1.5em 0; text-align: center; }}
  img {{ max-width: 100%; border-radius: 12px; }}
  table {{ border-collapse: collapse; width: 100%; }}
  th, td {{ border: 1px solid #ddd; padding: 8px; text-align: center; }}
  th {{ background: #FFF1E3; }}
  .disclosure {{ background: #f4f4f4; padding: 12px; border-radius: 8px; font-size: .9em; color: #555; }}
  .check {{ list-style: none; padding-left: 0; }}
  .tags {{ color: #2E7D5B; }}
</style>
</head>
<body>
{chr(10).join(body)}
</body>
</html>
"""


def build_post(draft: dict, facts: dict, brand: dict, categories: dict, images: list[dict]) -> dict:
    blocks = build_blocks(draft, facts, brand, categories, images)
    return {
        "title": draft["title"],
        "topic": facts["topic"],
        "category": facts["category"],
        "mode": facts.get("mode"),
        "sections": draft.get("sections", {}),
        "checklist": draft.get("checklist", []),
        "hashtags": draft.get("hashtags", []),
        "images": images,
        "markdown": to_markdown(blocks),
        "plain_text": to_plain_text(blocks),
        "html": to_html(blocks, draft["title"]),
        "generator": draft.get("_meta", {}),
    }
