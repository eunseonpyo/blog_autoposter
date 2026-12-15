"""1단계: 주제 선택 / 상품 URL(쿠팡 파트너스 단축 링크 포함) 입력 → draft.json

사용법
  python 1_fetch_items.py                         # 대화형
  python 1_fetch_items.py --sample desk_it        # 샘플 draft 로 바로 시작 (living/running/desk_it/books)
  python 1_fetch_items.py --category desk_it --topic "모니터암 비교" --url https://link.coupang.com/a/xxxx --url ...
  python 1_fetch_items.py --category living --topic "로봇청소기" --search "로봇청소기"   # 쿠팡 파트너스 API 키가 있을 때
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from config import SAMPLES_DIR  # noqa: E402
from core.categories import CATEGORIES, CATEGORY_ORDER, get_category  # noqa: E402
from core.models import Draft, Item, DEFAULT_SCORES  # noqa: E402
from core.providers import CoupangPartnersClient, collect_from_url  # noqa: E402
from core.utils import ask, new_work_dir, set_latest, split_list  # noqa: E402


def choose_category() -> str:
    print("\n카테고리를 골라주세요")
    for i, k in enumerate(CATEGORY_ORDER, 1):
        print(f"  {i}) {CATEGORIES[k]['label']}")
    v = ask("번호", "3")
    try:
        return CATEGORY_ORDER[int(v) - 1]
    except (ValueError, IndexError):
        return "desk_it"


def choose_topic(cat: dict) -> str:
    print("\n주제를 고르거나 직접 입력하세요")
    for i, t in enumerate(cat["preset_topics"], 1):
        print(f"  {i}) {t}")
    v = ask("번호 또는 직접 입력", "1")
    if v.isdigit() and 1 <= int(v) <= len(cat["preset_topics"]):
        return cat["preset_topics"][int(v) - 1]
    return v


def _parse_specs(s: str) -> dict:
    out = {}
    for part in split_list(s):
        if "=" in part:
            k, v = part.split("=", 1)
        elif ":" in part:
            k, v = part.split(":", 1)
        else:
            continue
        out[k.strip()] = v.strip()
    return out


def _parse_scores(s: str) -> dict:
    scores = dict(DEFAULT_SCORES)
    vals = [x for x in s.replace(",", " ").split() if x.strip()]
    for k, v in zip(scores, vals):
        try:
            scores[k] = max(1, min(5, int(v)))
        except ValueError:
            pass
    return scores


def fill_item(prefill: dict, cat: dict, idx: int) -> Item:
    """자동 수집값을 기본값으로 보여주고 나머지는 직접 입력."""
    print(f"\n── 상품 {idx + 1} 정보 (엔터 = 기본값 유지, 여러 개는 ; 로 구분) ──")
    name = ask("상품명", prefill.get("name", ""))
    while not name:
        name = ask("상품명(필수)")
    short = ask("짧은 이름(표·카드용, 12자 이내)", name[:12])
    brand = ask("브랜드", prefill.get("brand", ""))
    price = int(ask("판매가(숫자)", str(prefill.get("price", 0) or 0)).replace(",", "") or 0)
    original = int(ask("정가(할인 전, 없으면 0)", "0").replace(",", "") or 0)
    print("  아이콘 종류: " + ", ".join(cat["icons"]))
    icon = ask("아이콘", cat["default_icon"])
    spec_hint = " ; ".join(f"{k}=" for k in cat["spec_keys"][1:])
    specs = _parse_specs(ask(f"핵심 스펙 (예: {spec_hint})"))
    points = split_list(ask("핵심 포인트/특징"))
    pros = split_list(ask("장점(실사용 기준)"))
    cons = []
    while not cons:
        cons = split_list(ask("단점(필수! 솔직하게)"))
    best_for = split_list(ask("추천 대상"))
    not_for = split_list(ask("비추천 대상"))
    rating = float(ask("내 별점(0~5)", "4.0") or 4)
    scores = _parse_scores(ask("점수 5개(가성비 품질 편의성 디자인 내구성, 1~5)", "4 4 4 4 4"))
    affiliate = ask("쿠팡 파트너스 링크", prefill.get("affiliate_url", ""))
    return Item(name=name, short=short, brand=brand, price=price, original_price=original,
                url=prefill.get("url", ""), affiliate_url=affiliate, source=prefill.get("source", "manual"),
                product_id=prefill.get("product_id", ""), icon=icon, rating=rating, points=points,
                specs=specs, pros=pros, cons=cons, best_for=best_for, not_for=not_for, scores=scores)


def interactive(args) -> Draft:
    category = args.category or choose_category()
    cat = get_category(category)
    topic = args.topic or choose_topic(cat)
    keyword = ask("썸네일 문구/검색 키워드", topic)

    prefills: list[dict] = []
    for url in args.url or []:
        print(f"  · URL 정보 수집: {url}")
        prefills.append(collect_from_url(url))

    client = CoupangPartnersClient()
    if args.search:
        if not client.enabled:
            print("  ! COUPANG_ACCESS_KEY / COUPANG_SECRET_KEY 가 없어 검색을 건너뜁니다.")
        else:
            found = client.search_products(args.search, limit=5)
            for i, f in enumerate(found, 1):
                print(f"  {i}) {f['name']} - {f['price']:,}원")
            picks = ask("사용할 번호(쉼표 구분)", "1,2")
            prefills += [found[int(x) - 1] for x in picks.split(",") if x.strip().isdigit() and int(x) <= len(found)]

    if not prefills:
        print("\n상품 URL 또는 쿠팡 파트너스 단축 링크를 입력하세요 (엔터만 치면 수동 입력, 최대 4개)")
        while len(prefills) < 4:
            u = ask(f"URL {len(prefills) + 1} (끝내려면 q)", "")
            if u.lower() == "q":
                break
            if not u:
                prefills.append({})
                if ask("상품 더 추가? (y/n)", "n").lower() != "y":
                    break
                continue
            info = collect_from_url(u)
            print(f"    → 수집 결과: {json.dumps({k: v for k, v in info.items() if k in ('name', 'price', 'product_id')}, ensure_ascii=False)}")
            prefills.append(info)

    items = [fill_item(p, cat, i) for i, p in enumerate(prefills or [{}])]

    print("\n── 글 공통 정보 ──")
    usage = ask("사용 기간", "약 한 달")
    situation = ask("구매 계기 (개인정보 없이 한 줄)", "")
    print("  기본 실패 사례: " + " / ".join(p[0] for p in cat["pain_points"]))
    pains_in = split_list(ask("실패 사례 직접 입력 (엔터 = 기본값)"))
    pains = [[p, cat["pain_points"][i % 3][1]] for i, p in enumerate(pains_in)] or [list(p) for p in cat["pain_points"]]
    print("  기본 체크리스트: " + " / ".join(cat["checklist"]))
    checklist = split_list(ask("체크리스트 직접 입력 (엔터 = 기본값)")) or list(cat["checklist"])
    verdict = ask("한 줄 결론", f"{items[0].short or items[0].name}, 이런 분께는 충분히 추천해요.")
    coupang = ask("쿠팡 파트너스 대가성 문구 넣기? (y/n)", "y").lower() == "y"

    return Draft(category=category, topic=topic, keyword=keyword, usage_period=usage, situation=situation,
                 items=items, pain_points=pains, checklist=checklist, verdict=verdict, coupang=coupang)


def main():
    ap = argparse.ArgumentParser(description="상품 정보 정리 → draft.json")
    ap.add_argument("--sample", choices=CATEGORY_ORDER, help="샘플 draft 사용")
    ap.add_argument("--category", choices=CATEGORY_ORDER)
    ap.add_argument("--topic")
    ap.add_argument("--url", action="append", help="상품 URL / 쿠팡 파트너스 단축 링크 (여러 번 지정 가능)")
    ap.add_argument("--search", help="쿠팡 파트너스 API 키워드 검색")
    args = ap.parse_args()

    if args.sample:
        d = Draft.load(SAMPLES_DIR / f"sample_{args.sample}.json")
    else:
        d = interactive(args)

    work = new_work_dir(d.topic)
    path = d.save(work / "draft.json")
    set_latest(work)
    print(f"\n[1] draft.json 저장 완료 → {path}")
    print("    (필요하면 이 파일을 직접 열어 문구·스펙을 다듬은 뒤 2단계를 실행하세요)")
    return path


if __name__ == "__main__":
    main()
