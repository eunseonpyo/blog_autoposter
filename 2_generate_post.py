"""2단계: draft.json → 본문 + 서로 다른 이미지 6~8장 + post.json / preview.html

사용법
  python 2_generate_post.py                       # 최근 작업 폴더의 draft.json
  python 2_generate_post.py --draft output/xxx/draft.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from core.categories import get_category  # noqa: E402
from core.images.renderer import plan_images, render  # noqa: E402
from core.models import Draft  # noqa: E402
from core.utils import get_latest, set_latest  # noqa: E402
from core import writer  # noqa: E402


def build_preview(post: dict, out: Path) -> Path:
    parts = [f"<h1>{escape(post['title'])}</h1>"]
    for b in post["blocks"]:
        if b["type"] == "text":
            parts += [f"<p>{escape(p).replace(chr(10), '<br>')}</p>" for p in b["paragraphs"]]
        else:
            parts.append(f'<figure><img src="images/{b["file"]}" alt="{escape(b["alt"])}"><figcaption>{b["file"]}</figcaption></figure>')
    html = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{escape(post['title'])}</title>
<style>body{{max-width:760px;margin:40px auto;font-family:'Noto Sans KR','Malgun Gothic',sans-serif;line-height:1.8;color:#222;padding:0 16px}}
h1{{font-size:28px}} img{{width:100%;border-radius:8px}} figure{{margin:24px 0}} figcaption{{font-size:12px;color:#999;text-align:center}}</style>
</head><body>{''.join(parts)}</body></html>"""
    path = out / "preview.html"
    path.write_text(html, encoding="utf-8")
    return path


def generate(draft_path: Path) -> dict:
    draft_path = Path(draft_path)
    work = draft_path.parent
    d = Draft.load(draft_path)
    cat = get_category(d.category)

    sections = writer.build_sections(d)            # 단점 누락 시 여기서 DraftError
    title = writer.make_title(d)
    first = d.items[0]
    caption = (f"{first.display_short}, 사기 전에 알아둘 것" if d.mode == "research"
               else f"{first.display_short}, {d.usage_period} 써본 기록")
    plan = plan_images(d, writer.headline(d), caption)
    print(f"[2] 이미지 {len(plan)}장 렌더링 중...")
    images = render(plan, work / "images")

    # 서로 다른 이미지인지 검증 (해시 중복 X)
    hashes = {hashlib.md5(Path(i["path"]).read_bytes()).hexdigest() for i in images}
    assert len(hashes) == len(images), "중복 이미지가 생성됐어요"
    assert 6 <= len(images) <= 8, f"이미지 수가 6~8장이 아니에요: {len(images)}"

    blocks = writer.assemble_blocks(sections, images)
    post = {
        "title": title,
        "category": d.category,
        "category_label": cat["label"],
        "tags": [t.lstrip("#") for t in writer.hashtags(d)],
        "image_count": len(images),
        "blocks": blocks,
    }
    (work / "post.json").write_text(json.dumps(post, ensure_ascii=False, indent=2), encoding="utf-8")
    preview = build_preview(post, work)
    set_latest(work)

    print(f"[2] 제목: {title}")
    for b in blocks:
        if b["type"] == "image":
            print(f"    ├ image  {b['file']}")
        else:
            print(f"    ├ text   ({b['section']}, {len(b['paragraphs'])}문단)")
    print(f"[2] 저장: {work / 'post.json'}")
    print(f"[2] 미리보기: {preview}")
    return post


def main():
    ap = argparse.ArgumentParser(description="draft.json → 본문 + 이미지 생성")
    ap.add_argument("--draft", help="draft.json 경로 (기본: 최근 작업 폴더)")
    args = ap.parse_args()
    path = Path(args.draft) if args.draft else (get_latest() / "draft.json" if get_latest() else None)
    if not path or not path.exists():
        sys.exit("draft.json 을 찾을 수 없어요. 먼저 1_fetch_items.py 를 실행하세요.")
    try:
        generate(path)
    except writer.DraftError as e:
        sys.exit(f"[2] 생성 중단: {e}")


if __name__ == "__main__":
    main()
