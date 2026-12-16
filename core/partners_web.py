"""쿠팡 파트너스 Open API 키가 없을 때의 대안: 파트너스 웹사이트의 '간편 링크 만들기'를
내 로그인 세션으로 자동 조작해 상품 URL → 파트너스 단축 링크(link.coupang.com/a/...)를 만든다.

⚠ 주의
- 이 모듈은 실제 파트너스 사이트에서 검증되지 않았습니다. 화면 구조가 다르면 SEL 만 고치면 됩니다.
- 내 계정으로 내 링크를 만드는 용도로만, 천천히(기본 4초 간격) 사용하세요.
  자동화 사용이 파트너스 이용약관에 맞는지는 직접 확인하세요. 대량 반복 요청은 계정 제재 위험이 있습니다.
- 로그인은 최초 1회 사람이 직접 합니다 (`python agent_cli.py partners-login`).
"""
from __future__ import annotations

import os
import re
import time
from pathlib import Path

from config import BASE_DIR, CHROMIUM_PATH, NAVER_BROWSER_CHANNEL

SESSION_DIR = Path(os.environ.get("COUPANG_SESSION_DIR", BASE_DIR / ".coupang_session"))
LOGIN_URL = "https://partners.coupang.com/"
LINK_PAGE_URL = os.environ.get("COUPANG_LINK_PAGE_URL", "https://partners.coupang.com/#affiliate/ws/link-to-any-page")
DELAY_SEC = float(os.environ.get("COUPANG_LINK_DELAY", "4"))

SEL = {
    "url_input": ["input[placeholder*='URL']", "input[placeholder*='url']", "input[type='url']",
                  "textarea[placeholder*='URL']", "input[type='text']"],
    "make_button": ["button:has-text('링크 생성')", "button:has-text('생성')", "button:has-text('링크 만들기')"],
    "result": ["input[value*='link.coupang.com']", "textarea:has-text('link.coupang.com')",
               "text=/https:\\/\\/link\\.coupang\\.com\\/a\\/\\w+/"],
}
SHORT_RE = re.compile(r"https://(?:link\.coupang\.com/a/\w+|coupa\.ng/\w+)")


def _launch(p, headless=False):
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    kw = dict(user_data_dir=str(SESSION_DIR), headless=headless, locale="ko-KR",
              viewport={"width": 1300, "height": 900})
    if CHROMIUM_PATH:
        kw["executable_path"] = CHROMIUM_PATH
    elif NAVER_BROWSER_CHANNEL:
        try:
            return p.chromium.launch_persistent_context(channel=NAVER_BROWSER_CHANNEL, **kw)
        except Exception:  # noqa: BLE001
            pass
    return p.chromium.launch_persistent_context(**kw)


def login():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = _launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(LOGIN_URL)
        input("브라우저에서 쿠팡 파트너스에 로그인한 뒤 엔터 ▶ ")
        ctx.close()
    return str(SESSION_DIR)


def _first(page, keys, timeout=4000):
    for sel in SEL[keys]:
        loc = page.locator(sel).first
        try:
            loc.wait_for(state="visible", timeout=timeout)
            return loc
        except Exception:  # noqa: BLE001
            continue
    return None


def make_links(urls: list[str], headless: bool = False, debug_dir: Path | None = None) -> dict:
    """{원본 URL: 단축 링크 또는 None}"""
    from playwright.sync_api import sync_playwright
    out = {}
    with sync_playwright() as p:
        ctx = _launch(p, headless=headless)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            for i, url in enumerate(urls):
                out[url] = None
                page.goto(LINK_PAGE_URL, wait_until="domcontentloaded")
                time.sleep(2)
                if "login" in page.url:
                    raise RuntimeError("쿠팡 파트너스 로그인이 필요해요: python agent_cli.py partners-login")
                box = _first(page, "url_input")
                btn = _first(page, "make_button")
                if not box or not btn:
                    raise RuntimeError("링크 생성 화면 요소를 못 찾았어요 (core/partners_web.py SEL 확인)")
                box.fill(url)
                btn.click()
                end = time.time() + 15
                while time.time() < end and not out[url]:
                    m = SHORT_RE.search(page.content())
                    if m:
                        out[url] = m.group(0)
                    time.sleep(0.5)
                if i < len(urls) - 1:
                    time.sleep(DELAY_SEC)
        except Exception as e:  # noqa: BLE001
            if debug_dir:
                Path(debug_dir).mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(Path(debug_dir) / f"partners_debug_{int(time.time())}.png"))
            out["_error"] = str(e)
        finally:
            ctx.close()
    return out
