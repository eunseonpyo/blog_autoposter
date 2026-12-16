"""Claude Code 에이전트용 비대화형 CLI (모든 출력 = JSON, input() 없음).

  python agent_cli.py search "에어프라이어" --limit 10 [--job DIR]   쿠팡 파트너스 API 상품 검색
  python agent_cli.py deeplink URL [URL ...]                         일반 쿠팡 URL → 파트너스 링크 (API)
  python agent_cli.py partners-link URL [URL ...]                    API 키가 없을 때: 파트너스 웹 자동화 (사람 로그인 세션 사용)
  python agent_cli.py new --category living --topic "에어프라이어 용량별 비교" [--mode research] [--candidates FILE --pick 1,3,4]
  python agent_cli.py schema                                          draft.json 작성 규격 출력
  python agent_cli.py validate [--job DIR]                            Hard Rule 검사 (에러 시 exit 1)
  python agent_cli.py build [--job DIR]                               본문 + 이미지 6~8장 생성 → post.json, REVIEW.md
  python agent_cli.py upload [--job DIR]                              네이버 '임시저장'까지만 (발행 X)
  python agent_cli.py status                                          작업 목록과 상태

사람이 해야 하는 것: 최초 로그인 2회(네이버·파트너스), 최종 '발행' 클릭.
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from core.categories import CATEGORIES, get_category  # noqa: E402
from core.jobs import list_jobs, read_status, set_status, write_review  # noqa: E402
from core.models import Draft, Item  # noqa: E402
from core.providers import CoupangPartnersClient  # noqa: E402
from core.utils import get_latest, new_work_dir, set_latest  # noqa: E402
from core.validate import validate_draft  # noqa: E402

EXIT_OK, EXIT_ERR, EXIT_NO_API, EXIT_NEED_LOGIN = 0, 1, 2, 3


def out(obj, code=EXIT_OK):
    print(json.dumps(obj, ensure_ascii=False, indent=2))
    sys.exit(code)


def _job(arg) -> Path:
    job = Path(arg) if arg else get_latest()
    if not job or not (job / "draft.json").exists():
        out({"ok": False, "error": "작업 폴더(draft.json)를 찾을 수 없어요. `agent_cli.py new` 먼저."}, EXIT_ERR)
    return job.resolve()


def _load_module(name, file):
    spec = importlib.util.spec_from_file_location(name, BASE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ─────────────────────────── 명령 ───────────────────────────
def cmd_search(a):
    client = CoupangPartnersClient()
    if not client.enabled:
        out({"ok": False, "reason": "no_api_key",
             "message": "COUPANG_ACCESS_KEY / COUPANG_SECRET_KEY 환경변수가 없어요.",
             "fallback": ["WebSearch 로 후보 상품을 고른 뒤 쿠팡 상품 URL 확보",
                          "python agent_cli.py partners-link <쿠팡 상품 URL ...> 로 파트너스 링크 생성",
                          "또는 사용자에게 파트너스 링크를 한 번에 요청"]}, EXIT_NO_API)
    try:
        items = client.search_products(a.keyword, limit=a.limit)
    except Exception as e:  # noqa: BLE001
        out({"ok": False, "error": f"쿠팡 API 호출 실패: {e}"}, EXIT_ERR)
    res = {"ok": True, "keyword": a.keyword, "count": len(items), "items": items}
    if a.job:
        Path(a.job).mkdir(parents=True, exist_ok=True)
        (Path(a.job) / "candidates.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        res["saved"] = str(Path(a.job) / "candidates.json")
    out(res)


def cmd_deeplink(a):
    client = CoupangPartnersClient()
    if not client.enabled:
        out({"ok": False, "reason": "no_api_key", "fallback": "python agent_cli.py partners-link URL ..."}, EXIT_NO_API)
    try:
        out({"ok": True, "links": client.deeplink(a.urls)})
    except Exception as e:  # noqa: BLE001
        out({"ok": False, "error": str(e)}, EXIT_ERR)


def cmd_partners_login(a):
    from core.partners_web import login
    out({"ok": True, "session": login()})


def cmd_partners_link(a):
    from core.partners_web import make_links
    res = make_links(a.urls, headless=a.headless, debug_dir=BASE / "output")
    err = res.pop("_error", None)
    failed = [u for u, v in res.items() if not v]
    code = EXIT_NEED_LOGIN if err and "로그인" in err else (EXIT_ERR if err or failed else EXIT_OK)
    out({"ok": not err and not failed, "links": res, "error": err, "failed": failed}, code)


def cmd_new(a):
    cat = get_category(a.category)
    items = []
    if a.candidates:
        cands = json.loads(Path(a.candidates).read_text(encoding="utf-8"))["items"]
        picks = [int(x) for x in a.pick.split(",")] if a.pick else list(range(1, min(4, len(cands)) + 1))
        for i in picks:
            c = cands[i - 1]
            items.append(Item.from_dict({k: v for k, v in c.items() if k in Item.__dataclass_fields__}
                                        | {"icon": cat["default_icon"]}))
    d = Draft(category=a.category, topic=a.topic, keyword=a.keyword or "", mode=a.mode, items=items,
              pain_points=[list(p) for p in cat["pain_points"]], checklist=list(cat["checklist"]),
              researched_at=datetime.now().strftime("%Y-%m-%d") if a.mode == "research" else "")
    job = new_work_dir(a.topic)
    d.save(job / "draft.json")
    if a.candidates:
        (job / "candidates.json").write_text(Path(a.candidates).read_text(encoding="utf-8"), encoding="utf-8")
    set_latest(job)
    set_status(job, "created", f"mode={a.mode}")
    out({"ok": True, "job": str(job), "draft": str(job / "draft.json"),
         "next": "draft.json 의 items(pros/cons/specs/scores/complaints/source_urls), sources, verdict, sections 를 채운 뒤 validate → build"})


def cmd_schema(a):
    example = {
        "category": "living | running | desk_it | books",
        "topic": "에어프라이어 용량별 비교", "keyword": "썸네일 큰 글씨 (짧게)",
        "mode": "research(조사 기반 비교) | experience(직접 사용 후기 – my_notes 필수)",
        "my_notes": "experience 모드일 때만: 사용자가 직접 쓴 사용 메모",
        "researched_at": "2026-12-16", "usage_period": "experience 모드: 사용 기간",
        "situation": "도입 문장(개인정보 금지)",
        "items": [{
            "name": "정식 상품명", "short": "12자 이내 별칭", "brand": "", "price": 0, "original_price": 0,
            "affiliate_url": "https://link.coupang.com/a/...", "url": "원본 상품 URL", "product_id": "",
            "is_rocket": False, "price_checked_at": "2026-12-16 14:00",
            "icon": " | ".join(sorted({i for c in CATEGORIES.values() for i in c['icons']})),
            "rating": 4.2, "points": ["핵심 특징 3개"], "specs": {"스펙명": "값 (3~6개, 상품 간 같은 키)"},
            "pros": ["후기에서 반복되는 장점"], "cons": ["필수! 반복되는 단점"], "complaints": ["주요 불만"],
            "best_for": ["추천 대상"], "not_for": ["비추천 대상"],
            "scores": {"가성비": 4, "품질": 4, "편의성": 4, "디자인": 4, "내구성": 4},
            "source_urls": ["근거 URL"]}],
        "pain_points": [["흔한 실패 사례 문장", "noise|money|trash|pain|fail|down|mess|stop|empty|blank"]],
        "checklist": ["구매 전 체크 항목 5개"], "verdict": "한 줄 결론",
        "sources": [{"title": "출처 제목", "url": "https://...", "used_for": "무엇의 근거인지"}],
        "sections": {k: ["문단", "..."] for k in ["hook", "intro", "problem", "item_0", "item_1", "compare",
                                                  "pros_cons", "checklist", "closing"]},
        "_notes": ["sections 는 선택: 비우면 템플릿 문장 사용. 쓰면 해당 섹션만 교체됨",
                   "대가성 문구·링크 목록·해시태그는 build 가 자동으로 맨 앞/맨 끝에 넣음 (직접 쓰지 말 것)",
                   "research 모드에서 '직접 써보니/한 달 사용' 같은 1인칭 경험 표현은 validate 에서 에러"],
    }
    out(example)


def cmd_validate(a):
    job = _job(a.job)
    res = validate_draft(Draft.load(job / "draft.json"))
    out(res | {"job": str(job)}, EXIT_OK if res["ok"] else EXIT_ERR)


def cmd_build(a):
    job = _job(a.job)
    d = Draft.load(job / "draft.json")
    v = validate_draft(d)
    if not v["ok"]:
        out(v | {"job": str(job), "stage": "validate"}, EXIT_ERR)
    gen = _load_module("gen", "2_generate_post.py")
    with contextlib.redirect_stdout(sys.stderr):      # 진행 로그는 stderr, 결과 JSON 만 stdout
        post = gen.generate(job / "draft.json")
    set_status(job, "built", f"images={post['image_count']}")
    review = write_review(job, d, post, v)
    out({"ok": True, "job": str(job), "title": post["title"], "image_count": post["image_count"],
         "images": [b["path"] for b in post["blocks"] if b["type"] == "image"],
         "warnings": v["warnings"], "review": str(review), "preview": str(job / "preview.html")})


def cmd_upload(a):
    job = _job(a.job)
    st = read_status(job)
    if st["state"] not in ("built", "naver_draft_saved") or not (job / "post.json").exists():
        out({"ok": False, "error": "먼저 build 를 성공시켜야 해요.", "state": st["state"]}, EXIT_ERR)
    d = Draft.load(job / "draft.json")
    v = validate_draft(d)
    if not v["ok"]:
        out(v | {"stage": "validate"}, EXIT_ERR)
    cmd = [sys.executable, str(BASE / "3_naver_draft.py"), "--post", str(job / "post.json"), "--no-wait"]
    if a.headless:
        cmd.append("--headless")
    r = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True)
    log = (r.stdout + r.stderr)[-3000:]
    if r.returncode == 0:
        set_status(job, "naver_draft_saved", "임시저장 완료 – 발행 대기")
        post = json.loads((job / "post.json").read_text(encoding="utf-8"))
        review = write_review(job, d, post, v)
        out({"ok": True, "job": str(job), "state": "naver_draft_saved", "review": str(review),
             "message": "네이버 임시저장 완료. 사용자가 REVIEW.md 확인 후 네이버에서 직접 발행해야 합니다.", "log": log})
    if r.returncode == 3:
        out({"ok": False, "reason": "need_login",
             "message": "네이버 로그인 세션이 없어요. 사용자가 `python 3_naver_draft.py --login` 을 한 번 실행해야 해요.",
             "log": log}, EXIT_NEED_LOGIN)
    out({"ok": False, "error": "네이버 임시저장 실패", "log": log}, EXIT_ERR)


def cmd_status(a):
    out({"ok": True, "jobs": list_jobs()})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("keyword"); s.add_argument("--limit", type=int, default=10); s.add_argument("--job")
    s = sub.add_parser("deeplink"); s.add_argument("urls", nargs="+")
    sub.add_parser("partners-login")
    s = sub.add_parser("partners-link"); s.add_argument("urls", nargs="+"); s.add_argument("--headless", action="store_true")
    s = sub.add_parser("new"); s.add_argument("--category", required=True, choices=list(CATEGORIES))
    s.add_argument("--topic", required=True); s.add_argument("--keyword"); s.add_argument("--mode", default="research", choices=["research", "experience"])
    s.add_argument("--candidates"); s.add_argument("--pick")
    sub.add_parser("schema")
    for name in ("validate", "build"):
        s = sub.add_parser(name); s.add_argument("--job")
    s = sub.add_parser("upload"); s.add_argument("--job"); s.add_argument("--headless", action="store_true")
    sub.add_parser("status")
    a = ap.parse_args()
    {"search": cmd_search, "deeplink": cmd_deeplink, "partners-login": cmd_partners_login,
     "partners-link": cmd_partners_link, "new": cmd_new, "schema": cmd_schema, "validate": cmd_validate,
     "build": cmd_build, "upload": cmd_upload, "status": cmd_status}[a.cmd](a)


if __name__ == "__main__":
    main()
