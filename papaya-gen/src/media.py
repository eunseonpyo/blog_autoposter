"""본문 이미지를 직접 그려 PNG 로 저장한다 (Pillow).

웹·쿠팡 상품 이미지는 쓰지 않는다. 글 하나에 6~8장을 만든다.
make_images() 는 [{"file": "images/01_thumbnail.png", "alt": ..., "after": 섹션키}, ...] 를 돌려준다.
"after" 는 그 이미지를 넣을 섹션 키 ("_top" 은 제목 바로 아래).
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

MIN_IMAGES = 6
MAX_IMAGES = 8


class Painter:
    def __init__(self, brand: dict):
        cfg = brand.get("images", {})
        self.w = cfg.get("width", 1080)
        self.h = cfg.get("height", 1080)
        self.c = cfg.get("colors", {})
        self.font_path = next((p for p in cfg.get("font_candidates", []) if Path(p).exists()), None)
        self.blog_name = brand.get("blog", {}).get("name", "")

    def font(self, size: int) -> ImageFont.FreeTypeFont:
        if self.font_path:
            return ImageFont.truetype(self.font_path, size)
        return ImageFont.load_default(size=size)

    @staticmethod
    def wrap(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
        """띄어쓰기 단위로 줄바꿈하고, 한 단어가 한 줄보다 길 때만 글자 단위로 자른다."""
        lines: list[str] = []
        for para in str(text).split("\n"):
            line = ""
            for word in para.split(" "):
                trial = f"{line} {word}" if line else word
                if draw.textlength(trial, font=font) <= max_width:
                    line = trial
                    continue
                if line:
                    lines.append(line)
                line = ""
                for ch in word:  # 너무 긴 단어
                    if draw.textlength(line + ch, font=font) <= max_width:
                        line += ch
                    else:
                        lines.append(line)
                        line = ch
            lines.append(line)
        return [ln for ln in lines if ln]

    def canvas(self) -> tuple[Image.Image, ImageDraw.ImageDraw]:
        img = Image.new("RGB", (self.w, self.h), self.c.get("background", "#FFFFFF"))
        draw = ImageDraw.Draw(img)
        # 아래 띠 + 블로그 이름
        draw.rectangle([0, self.h - 90, self.w, self.h], fill=self.c.get("primary", "#FF8A3D"))
        f = self.font(30)
        tw = draw.textlength(self.blog_name, font=f)
        draw.text(((self.w - tw) / 2, self.h - 65), self.blog_name, font=f, fill="#FFFFFF")
        return img, draw

    def text_block(self, draw, x, y, text, size, color, max_width, line_gap=1.35, max_lines=None) -> int:
        f = self.font(size)
        lines = self.wrap(draw, text, f, max_width)
        if max_lines and len(lines) > max_lines:
            lines = lines[:max_lines]
            lines[-1] = lines[-1][:-1] + "…"
        for ln in lines:
            draw.text((x, y), ln, font=f, fill=color)
            y += int(size * line_gap)
        return y

    # ---- 카드 종류 ----
    def thumbnail(self, keyword: str, topic: str) -> Image.Image:
        img, d = self.canvas()
        pad = 90
        d.rounded_rectangle([pad - 30, 200, self.w - pad + 30, 760], radius=40, fill="#FFFFFF")
        y = self.text_block(d, pad, 280, keyword, 92, self.c.get("text"), self.w - pad * 2, max_lines=3)
        d.rectangle([pad, y + 20, pad + 120, y + 32], fill=self.c.get("primary"))
        self.text_block(d, pad, y + 70, topic, 40, self.c.get("muted"), self.w - pad * 2, max_lines=2)
        return img

    def list_card(self, title: str, items: list[str], numbered: bool = True, check: bool = False) -> Image.Image:
        img, d = self.canvas()
        pad = 80
        y = self.text_block(d, pad, 90, title, 64, self.c.get("text"), self.w - pad * 2, max_lines=2)
        y += 40
        size = 42 if len(items) <= 5 else 36
        for i, item in enumerate(items, 1):
            if y > self.h - 200:
                break
            mark = f"{i}"
            r = 30
            if check:  # 체크 상자는 글꼴에 없는 기호 대신 직접 그린다
                d.rounded_rectangle([pad + 8, y + 6, pad + 52, y + 50], radius=8, outline=self.c.get("accent"), width=5)
                d.line([(pad + 17, y + 28), (pad + 28, y + 40), (pad + 46, y + 14)], fill=self.c.get("accent"), width=6)
            elif not numbered:
                d.ellipse([pad + 18, y + 18, pad + 38, y + 38], fill=self.c.get("accent"))
            else:
                d.ellipse([pad, y, pad + r * 2, y + r * 2], fill=self.c.get("primary"))
                f = self.font(32)
                tw = d.textlength(mark, font=f)
                d.text((pad + r - tw / 2, y + 10), mark, font=f, fill="#FFFFFF")
            y = self.text_block(d, pad + 90, y + 4, item, size, self.c.get("text"), self.w - pad * 2 - 90, max_lines=2)
            y += 28
        return img

    def detail_card(self, label: str, title: str, body: str) -> Image.Image:
        img, d = self.canvas()
        pad = 90
        d.rounded_rectangle([pad, 110, pad + 260, 180], radius=35, fill=self.c.get("primary"))
        f = self.font(34)
        tw = d.textlength(label, font=f)
        d.text((pad + 130 - tw / 2, 124), label, font=f, fill="#FFFFFF")
        y = self.text_block(d, pad, 240, title, 76, self.c.get("text"), self.w - pad * 2, max_lines=2)
        d.rectangle([pad, y + 20, pad + 100, y + 30], fill=self.c.get("accent"))
        self.text_block(d, pad, y + 80, body, 42, self.c.get("text"), self.w - pad * 2, line_gap=1.5, max_lines=8)
        return img

    def table_card(self, title: str, header: list[str], rows: list[list[str]]) -> Image.Image:
        img, d = self.canvas()
        pad = 60
        y = self.text_block(d, pad, 80, title, 60, self.c.get("text"), self.w - pad * 2, max_lines=1) + 40
        cols = len(header)
        first_w = 220
        col_w = (self.w - pad * 2 - first_w) / max(cols - 1, 1)
        row_h = min(110, int((self.h - 160 - y) / (len(rows) + 1)))
        size = 30 if cols <= 4 else 26

        def cell(x, y, w, text, fill, bold_color):
            d.rectangle([x, y, x + w, y + row_h], fill=fill, outline="#E5D7C6", width=2)
            lines = self.wrap(d, text, self.font(size), int(w - 20))[:2]
            ty = y + (row_h - len(lines) * size * 1.25) / 2
            for ln in lines:
                tw = d.textlength(ln, font=self.font(size))
                d.text((x + (w - tw) / 2, ty), ln, font=self.font(size), fill=bold_color)
                ty += size * 1.25

        for r_i, row in enumerate([header, *rows]):
            x = pad
            for c_i, text in enumerate(row):
                w = first_w if c_i == 0 else col_w
                fill = "#FFE3CC" if r_i == 0 else ("#FFF1E3" if c_i == 0 else "#FFFFFF")
                cell(x, y, w, text, fill, self.c.get("text"))
                x += w
            y += row_h
        return img


def make_images(draft: dict, facts: dict, brand: dict, categories: dict, out_dir: Path) -> list[dict]:
    p = Painter(brand)
    img_dir = Path(out_dir) / "images"
    img_dir.mkdir(parents=True, exist_ok=True)

    cat_sections = categories["categories"][facts["category"]].get("sections", [])
    criteria = facts.get("criteria", [])
    products = facts.get("products", [])
    topic = facts["topic"]
    fact_by_id = {f["id"]: f["text"] for f in facts.get("facts", [])}

    def anchor(*prefs: str) -> str:
        return next((k for k in prefs if k in cat_sections), "_end")

    # (우선순위 필수 카드, 남는 자리 채울 카드) — 각 항목: (slug, alt, after, painter 함수)
    required = [("thumbnail", f"{topic} 썸네일", "_top", lambda: p.thumbnail(facts.get("keyword") or topic, topic))]
    if criteria:
        required.append(("criteria", f"{topic} 비교 기준", anchor("criteria", "intro"),
                         lambda: p.list_card(f"{topic}, 이것만 보세요", [c["name"] for c in criteria])))
    if products:
        spec_keys = list((products[0].get("specs") or {}).keys())[:5]
        header = ["항목", *[x["name"] for x in products]]
        rows = [["가격", *[f"{x['price']:,}원" if isinstance(x.get("price"), int) else "-" for x in products]]]
        rows += [[k, *[str((x.get("specs") or {}).get(k, "-")) for x in products]] for k in spec_keys]
        required.append(("compare", "상품 비교표", anchor("compare", "products"),
                         lambda: p.table_card("한눈에 비교", header, rows)))
        for i, prod in enumerate(products):
            items = [f"장점: {x}" for x in prod.get("pros", [])[:2]] + [f"단점: {x}" for x in prod.get("cons", [])[:2]]
            required.append((f"pros_cons_{i + 1}", f"{prod['name']} 장단점", anchor("pros_cons", "products"),
                             lambda prod=prod, items=items: p.list_card(prod["name"], items, numbered=False)))
    checklist = draft.get("checklist", [])
    if checklist:
        required.append(("checklist", "구매 전 체크리스트", anchor("checklist", "closing"),
                         lambda: p.list_card("구매 전 체크리스트", checklist[:6], check=True)))
    closing = (draft.get("sections", {}).get("closing") or [""])[0]
    required.append(("summary", "정리", anchor("closing"),
                     lambda: p.detail_card("정리하면", topic, closing)))

    fillers = []
    detail_anchor = anchor("guide", "criteria", "intro")
    for i, c in enumerate(criteria, 1):
        body = c["desc"] + ".\n" + " ".join(fact_by_id[f] for f in c.get("fact_ids", [])[:1] if f in fact_by_id)
        fillers.append((f"step_{i}", f"{c['name']} 설명", detail_anchor,
                        lambda c=c, i=i, body=body: p.detail_card(f"기준 {i}", c["name"], body)))
    for key in ("hook", "intro", "problem"):
        text = (draft.get("sections", {}).get(key) or [""])[0]
        if text:
            fillers.append((f"quote_{key}", f"{topic} 요약", key,
                            lambda text=text: p.detail_card("포인트", topic, text)))

    cards = required[:MAX_IMAGES]
    for f in fillers:
        if len(cards) >= MAX_IMAGES:
            break
        cards.insert(len(cards) - 1, f)  # 정리 카드는 맨 끝에 두기

    if len(cards) < MIN_IMAGES:
        print(f"[media] 경고: 이미지가 {len(cards)}장뿐입니다 (권장 {MIN_IMAGES}~{MAX_IMAGES}장).")

    result = []
    for n, (slug, alt, after, paint) in enumerate(cards, 1):
        name = f"{n:02d}_{slug}.png"
        paint().save(img_dir / name, "PNG", optimize=True)
        result.append({"file": f"images/{name}", "alt": alt, "after": after})
    return result
