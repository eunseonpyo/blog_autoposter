"""HTML 카드 → PNG (Playwright 스크린샷)."""
from __future__ import annotations

from pathlib import Path

from config import CHROMIUM_PATH, IMAGE_WIDTH
from core.categories import get_category
from core.models import Draft
from core.images import cards

MAX_EXTRA_ITEM_CARDS = 2   # 6장 + 제품별 카드 최대 2장 = 최대 8장


def plan_images(d: Draft, headline: str, scene_caption: str) -> list[dict]:
    """생성할 이미지 목록(순서 = 파일 번호)."""
    cat = get_category(d.category)
    plan = [
        {"key": "thumb", "file": "img_01_thumb.png", "html": cards.thumb(d, cat, headline),
         "alt": f"{d.topic} 썸네일"},
        {"key": "scene", "file": "img_02_scene.png", "html": cards.scene(d, cat, scene_caption),
         "alt": f"{d.topic} 사용 장면 일러스트"},
        {"key": "problem", "file": "img_03_problem.png", "html": cards.problem(d, cat),
         "alt": "구매 실패 사례 카드"},
        {"key": "compare", "file": "img_04_compare.png", "html": cards.compare(d, cat),
         "alt": "스펙·가격 비교표"},
        {"key": "pros_cons", "file": "img_05_pros_cons.png", "html": cards.pros_cons(d, cat),
         "alt": "장점과 단점 비교 카드"},
        {"key": "checklist", "file": "img_06_checklist.png", "html": cards.checklist(d, cat),
         "alt": "구매 전 체크리스트"},
    ]
    # 상품이 2개 이상이면 제품별 개별 카드 추가 (총 7~8장)
    if len(d.items) > 1:
        for i, it in enumerate(d.items[:MAX_EXTRA_ITEM_CARDS]):
            plan.append({"key": f"item_{i}", "file": f"img_{7 + i:02d}_item_{'ab'[i]}.png",
                         "html": cards.item_card(d, cat, it, i), "alt": f"{it.name} 상세 카드", "item_index": i})
    return plan


def render(plan: list[dict], out_dir: Path) -> list[dict]:
    from playwright.sync_api import sync_playwright

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM_PATH) if CHROMIUM_PATH else p.chromium.launch()
        page = browser.new_page(viewport={"width": IMAGE_WIDTH, "height": 1400}, device_scale_factor=1)
        for spec in plan:
            page.set_content(spec["html"], wait_until="load")
            page.evaluate("document.fonts.ready")
            path = out_dir / spec["file"]
            page.locator("#card").screenshot(path=str(path), omit_background=False)
            results.append({k: v for k, v in spec.items() if k != "html"} | {"path": str(path)})
            (out_dir / "_html").mkdir(exist_ok=True)
            (out_dir / "_html" / spec["file"].replace(".png", ".html")).write_text(spec["html"], encoding="utf-8")
        browser.close()
    return results
