"""3단계: post.json → 네이버 블로그 글쓰기(SmartEditor ONE)에 순서대로 입력 → '임시저장'만 실행

  python 3_naver_draft.py --login            # 최초 1회: 브라우저가 열리면 직접 로그인 → 세션 저장
  python 3_naver_draft.py                    # 최근 작업 폴더의 post.json 을 임시저장
  python 3_naver_draft.py --post output/xxx/post.json --slow 150

동작
  제목 입력 → [문단 입력 → 사진 버튼으로 이미지 1 업로드 → 다음 문단 → 이미지 2 ...] → 저장(임시저장)
  * '발행' 버튼은 절대 누르지 않습니다.
  * 이미지는 에디터의 '사진' 버튼 → 파일 선택창(file chooser)에 실제 PNG 파일을 넣는 방식입니다.

네이버 에디터 DOM 은 예고 없이 바뀔 수 있어서 셀렉터를 SEL 딕셔너리에 모아뒀습니다.
실패하면 output/<작업폴더>/naver_debug_*.png 스크린샷을 남깁니다.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import os  # noqa: E402

from config import (NAVER_BLOG_ID, NAVER_LOGIN_URL, NAVER_WRITE_URL,  # noqa: E402
                    NAVER_BROWSER_CHANNEL, SESSION_DIR, CHROMIUM_PATH)

WRITE_URL = os.environ.get("NAVER_WRITE_URL_OVERRIDE", NAVER_WRITE_URL)   # 테스트용
from core.utils import get_latest  # noqa: E402

SEL = {
    # 글쓰기 진입 후 뜨는 팝업들
    "popup_cancel": ["button.se-popup-button-cancel", ".se-popup-alert-confirm button.se-popup-button-cancel"],
    "help_close": ["button.se-help-panel-close-button", "button[class*='help'][class*='close']"],
    # 제목 / 본문
    "title": [".se-documentTitle .se-text-paragraph", ".se-title-text .se-text-paragraph", ".se-documentTitle"],
    "body_paragraph": [".se-component.se-text .se-text-paragraph"],
    "components": ".se-components-wrap > .se-component, .se-component",
    "image_component": ".se-component.se-image",
    # 툴바 '사진' 버튼
    "photo_button": ["button.se-image-toolbar-button", "button[data-name='image']",
                     "button[data-log='dot.img']", "button:has-text('사진')"],
    # 상단 '저장'(임시저장) 버튼 – '발행' 과 구분
    "save_button": ["button[class*='save_btn']", "button.btn_save", "button:has-text('저장'):not(:has-text('발행'))"],
    "save_done_toast": ["text=저장되었습니다", "text=임시저장", "[class*='toast']"],
}


def _launch(p, headless=False, slow=0):
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    kwargs = dict(user_data_dir=str(SESSION_DIR), headless=headless, slow_mo=slow,
                  viewport={"width": 1400, "height": 950}, locale="ko-KR",
                  args=["--disable-blink-features=AutomationControlled"])
    if CHROMIUM_PATH:
        kwargs["executable_path"] = CHROMIUM_PATH
    elif NAVER_BROWSER_CHANNEL:
        try:
            return p.chromium.launch_persistent_context(channel=NAVER_BROWSER_CHANNEL, **kwargs)
        except Exception as e:  # noqa: BLE001
            print(f"  ! '{NAVER_BROWSER_CHANNEL}' 채널 실행 실패 → Playwright Chromium 사용 ({str(e)[:80]})")
    return p.chromium.launch_persistent_context(**kwargs)


def do_login():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = _launch(p)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(NAVER_LOGIN_URL)
        print("브라우저에서 네이버 로그인을 완료하세요. ('로그인 상태 유지' 체크 권장)")
        input("로그인이 끝났으면 여기서 엔터 ▶ ")
        page.goto(f"https://blog.naver.com/{NAVER_BLOG_ID}")
        time.sleep(2)
        ctx.close()
    print(f"세션 저장 완료 → {SESSION_DIR}")


# ───────────────────────── 발행 차단 가드 ─────────────────────────
FORBIDDEN_BUTTON_WORDS = ("발행", "공개", "publish")


class PublishBlocked(RuntimeError):
    pass


def safe_click(loc):
    """'발행'/'공개' 문구가 있는 버튼은 어떤 경우에도 클릭하지 않는다 (Hard Rule)."""
    try:
        label = " ".join(filter(None, [loc.inner_text(timeout=1000) or "", loc.get_attribute("class") or "",
                                       loc.get_attribute("aria-label") or ""]))
    except Exception:  # noqa: BLE001
        label = ""
    if any(w in label.lower() for w in FORBIDDEN_BUTTON_WORDS):
        raise PublishBlocked(f"발행 관련 버튼 클릭이 차단됐어요: '{label.strip()[:40]}'")
    loc.click()


# ───────────────────────── 에디터 헬퍼 ─────────────────────────
def editor_frame(page, timeout=30):
    """에디터가 iframe(mainFrame) 안에 있을 수도, 최상위에 있을 수도 있음."""
    end = time.time() + timeout
    while time.time() < end:
        for fr in [page.main_frame] + page.frames:
            try:
                if fr.locator(".se-content, .se-documentTitle").count() > 0:
                    return fr
            except Exception:  # noqa: BLE001
                pass
        time.sleep(0.5)
    raise RuntimeError("에디터 화면을 찾지 못했어요. 로그인 상태(--login)를 확인하세요.")


def first(fr, keys, timeout=3000):
    for sel in SEL[keys] if isinstance(keys, str) else keys:
        loc = fr.locator(sel)
        try:
            loc.first.wait_for(state="visible", timeout=timeout)
            return loc.first
        except Exception:  # noqa: BLE001
            continue
    return None


def dismiss_popups(fr):
    for key in ("popup_cancel", "help_close"):
        btn = first(fr, key, timeout=1500)
        if btn:
            try:
                btn.click()
                time.sleep(0.4)
            except Exception:  # noqa: BLE001
                pass


def type_paragraphs(page, paragraphs: list[str]):
    """현재 커서 위치에 문단 입력. 문단 사이 빈 줄 1개."""
    kb = page.keyboard
    for i, para in enumerate(paragraphs):
        for j, line in enumerate(para.split("\n")):
            if j:
                kb.press("Enter")
            kb.insert_text(line)
        kb.press("Enter")
        if i < len(paragraphs) - 1:
            kb.press("Enter")


def focus_end(fr, page):
    """본문 마지막 텍스트 문단 끝으로 커서 이동. 마지막 요소가 이미지면 새 문단 생성."""
    comps = fr.locator(SEL["components"])
    n = comps.count()
    last = comps.nth(n - 1) if n else None
    if last is not None and "se-text" in (last.get_attribute("class") or ""):
        last.locator(".se-text-paragraph").last.click()
        page.keyboard.press("End")
        return
    if last is not None:
        # 이미지 컴포넌트를 선택한 상태에서 Enter → 아래에 새 텍스트 문단
        last.click()
        page.keyboard.press("Enter")
        time.sleep(0.4)
        comps = fr.locator(SEL["components"])
        tail = comps.nth(comps.count() - 1)
        if "se-text" in (tail.get_attribute("class") or ""):
            tail.locator(".se-text-paragraph").last.click()
            page.keyboard.press("End")


def upload_image(fr, page, path: Path, timeout=30):
    before = fr.locator(SEL["image_component"]).count()
    btn = first(fr, "photo_button", timeout=5000)
    if not btn:
        raise RuntimeError("'사진' 버튼을 찾지 못했어요 (SEL['photo_button'] 확인).")
    with page.expect_file_chooser(timeout=15000) as fc_info:
        safe_click(btn)
    fc_info.value.set_files(str(path))
    end = time.time() + timeout
    while time.time() < end:
        if fr.locator(SEL["image_component"]).count() > before:
            time.sleep(1.0)          # 업로드 완료 대기(썸네일 처리)
            return
        time.sleep(0.5)
    raise RuntimeError(f"이미지 업로드 확인 실패: {path.name}")


def save_draft(fr, page) -> bool:
    for target in (fr, page):
        btn = first(target, "save_button", timeout=3000)
        if btn:
            try:
                safe_click(btn)
            except PublishBlocked as e:
                print(f"    ! {e}")
                continue
            for t in SEL["save_done_toast"]:
                try:
                    target.locator(t).first.wait_for(timeout=5000)
                    return True
                except Exception:  # noqa: BLE001
                    continue
            return True   # 토스트 문구가 바뀌었을 수 있음 → 클릭은 성공
    return False


EXIT_OK, EXIT_FAIL, EXIT_NEED_LOGIN = 0, 1, 3


def run(post_path: Path, slow: int = 80, keep_open: bool = True, headless: bool = False):
    from playwright.sync_api import sync_playwright

    post = json.loads(post_path.read_text(encoding="utf-8"))
    work = post_path.parent
    images = [b for b in post["blocks"] if b["type"] == "image"]
    print(f"[3] '{post['title']}' – 문단 {len(post['blocks']) - len(images)}개, 이미지 {len(images)}장")
    for b in images:
        if not Path(b["path"]).exists():
            sys.exit(f"이미지 파일이 없어요: {b['path']}")

    with sync_playwright() as p:
        ctx = _launch(p, headless=headless, slow=slow)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        try:
            page.goto(WRITE_URL, wait_until="domcontentloaded")
            if "nidlogin" in page.url:
                print("로그인 세션이 없어요. 먼저 `python 3_naver_draft.py --login` 을 실행하세요.")
                return EXIT_NEED_LOGIN
            fr = editor_frame(page)
            time.sleep(2)
            dismiss_popups(fr)

            # 제목
            title = first(fr, "title", timeout=10000)
            title.click()
            page.keyboard.insert_text(post["title"])

            # 본문 첫 문단으로 이동
            body = first(fr, "body_paragraph", timeout=10000)
            body.click()

            n_img = 0
            for idx, block in enumerate(post["blocks"]):
                if block["type"] == "text":
                    if idx:
                        focus_end(fr, page)
                    type_paragraphs(page, block["paragraphs"])
                    print(f"    ✓ 문단 입력 ({block['section']})")
                else:
                    focus_end(fr, page)
                    upload_image(fr, page, Path(block["path"]))
                    n_img += 1
                    print(f"    ✓ 이미지 {n_img}/{len(images)} 업로드 ({block['file']})")

            uploaded = fr.locator(SEL["image_component"]).count()
            print(f"[3] 에디터 내 이미지 수: {uploaded}")
            saved = save_draft(fr, page)
            page.screenshot(path=str(work / "naver_after_save.png"), full_page=False)
            if saved and uploaded >= len(images):
                print("[3] ✅ 임시저장 완료 (발행은 하지 않았어요). 네이버에서 검토 후 직접 발행하세요.")
                result = EXIT_OK
            else:
                print(f"[3] ⚠ 저장 확인 실패(저장버튼={saved}, 이미지 {uploaded}/{len(images)}). 브라우저에서 직접 확인해 주세요.")
                result = EXIT_FAIL
            if keep_open:
                input("확인 후 엔터를 누르면 브라우저를 닫아요 ▶ ")
            return result
        except SystemExit:
            raise
        except Exception as e:  # noqa: BLE001
            shot = work / f"naver_debug_{int(time.time())}.png"
            try:
                page.screenshot(path=str(shot), full_page=True)
            except Exception:  # noqa: BLE001
                pass
            print(f"[3] ❌ 실패: {e}\n    디버그 스크린샷: {shot}\n    (지금까지 입력된 내용은 브라우저에 남아있어요. 직접 '저장'을 눌러도 됩니다)")
            if keep_open:
                input("엔터를 누르면 브라우저를 닫아요 ▶ ")
            return EXIT_FAIL
        finally:
            ctx.close()


def main():
    ap = argparse.ArgumentParser(description="네이버 블로그 임시저장")
    ap.add_argument("--login", action="store_true", help="최초 1회 로그인 세션 저장")
    ap.add_argument("--post", help="post.json 경로 (기본: 최근 작업 폴더)")
    ap.add_argument("--slow", type=int, default=80, help="동작 간 지연(ms)")
    ap.add_argument("--no-wait", action="store_true", help="완료 후 바로 브라우저 닫기")
    ap.add_argument("--headless", action="store_true", help="브라우저 창 없이 실행(테스트용)")
    args = ap.parse_args()

    if args.login:
        return do_login()
    path = Path(args.post) if args.post else (get_latest() / "post.json" if get_latest() else None)
    if not path or not path.exists():
        sys.exit("post.json 을 찾을 수 없어요. 먼저 2_generate_post.py 를 실행하세요.")
    sys.exit(run(path, slow=args.slow, keep_open=not args.no_wait, headless=args.headless))


if __name__ == "__main__":
    main()
