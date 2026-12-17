"""사실 데이터와 완성 원고를 검사한다.

- check_facts: 생성 전에 facts JSON 이 근거를 갖췄는지 본다.
- check_post: 생성·렌더링 후 원고가 블로그 규칙을 지키는지 본다.

두 함수 모두 {"ok": bool, "errors": [...], "warnings": [...]} 를 돌려준다.
errors 가 하나라도 있으면 파이프라인은 멈춘다.
"""
from __future__ import annotations

import re
from datetime import date


def _result(errors: list[str], warnings: list[str]) -> dict:
    return {"ok": not errors, "errors": errors, "warnings": warnings}


def _is_url(value: str) -> bool:
    return bool(re.match(r"^https?://\S+\.\S+", value or ""))


def _is_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
        return True
    except (TypeError, ValueError):
        return False


def check_facts(facts: dict, brand: dict, categories: dict) -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    for key in ("topic", "category", "mode", "keyword"):
        if not facts.get(key):
            errors.append(f"'{key}' 가 비어 있습니다.")

    cat_key = facts.get("category")
    cat_cfg = categories.get("categories", {}).get(cat_key)
    if cat_key and not cat_cfg:
        errors.append(f"알 수 없는 카테고리 '{cat_key}'. config/categories.yaml 을 확인하세요.")

    mode = facts.get("mode")
    if mode not in ("research", "experience"):
        errors.append("mode 는 'research' 또는 'experience' 여야 합니다.")
    if mode == "experience" and not (facts.get("my_notes") or "").strip():
        errors.append("experience 모드는 my_notes(직접 쓴 사용 메모)가 있어야 합니다.")

    keyword = facts.get("keyword") or ""
    if keyword and not 12 <= len(keyword) <= 20:
        errors.append(f"썸네일 keyword 는 12~20자여야 합니다 (지금 {len(keyword)}자).")

    # 출처
    sources = facts.get("sources") or []
    valid_sources = set()
    for s in sources:
        sid = s.get("id", "?")
        if not _is_url(s.get("url", "")):
            errors.append(f"출처 {sid}: url 이 비었거나 형식이 틀립니다.")
            continue
        if not _is_date(s.get("checked_at", "")):
            errors.append(f"출처 {sid}: checked_at(YYYY-MM-DD) 이 없습니다.")
            continue
        if str(s.get("title", "")).startswith("TODO"):
            warnings.append(f"출처 {sid}: 제목이 아직 TODO 입니다.")
        valid_sources.add(sid)
    if len(valid_sources) < 2:
        errors.append(f"확인된 출처가 최소 2개 필요합니다 (지금 {len(valid_sources)}개).")

    # 사실
    fact_list = facts.get("facts") or []
    if not fact_list:
        errors.append("facts 가 비어 있습니다.")
    fact_ids = set()
    for f in fact_list:
        fid = f.get("id", "?")
        fact_ids.add(fid)
        if not (f.get("text") or "").strip():
            errors.append(f"사실 {fid}: text 가 비어 있습니다.")
        refs = f.get("source_ids") or []
        if not refs:
            errors.append(f"사실 {fid}: source_ids 가 없습니다.")
        for ref in refs:
            if ref not in {s.get("id") for s in sources}:
                errors.append(f"사실 {fid}: 없는 출처 '{ref}' 를 가리킵니다.")

    for c in facts.get("criteria") or []:
        for ref in c.get("fact_ids") or []:
            if ref not in fact_ids:
                errors.append(f"기준 '{c.get('name')}': 없는 사실 '{ref}' 를 가리킵니다.")

    # 상품
    products = facts.get("products") or []
    if cat_cfg:
        lo, hi = cat_cfg.get("min_products", 0), cat_cfg.get("max_products", 4)
        if not lo <= len(products) <= hi:
            errors.append(f"'{cat_key}' 카테고리는 상품 {lo}~{hi}개가 필요합니다 (지금 {len(products)}개).")

    spec_keys = None
    for i, p in enumerate(products):
        name = p.get("name") or f"상품 {i + 1}"
        if not p.get("cons"):
            errors.append(f"{name}: 단점(cons)이 최소 1개 필요합니다.")
        if not p.get("pros"):
            warnings.append(f"{name}: 장점(pros)이 없습니다.")
        price = p.get("price")
        if price is not None and not isinstance(price, int):
            errors.append(f"{name}: price 는 원 단위 정수여야 합니다.")
        if price is not None and not _is_date(p.get("price_checked_at", "")):
            errors.append(f"{name}: price_checked_at(YYYY-MM-DD) 이 없습니다.")
        urls = p.get("source_urls") or []
        if not urls or not all(_is_url(u) for u in urls):
            errors.append(f"{name}: source_urls 가 비었거나 형식이 틀립니다.")
        if p.get("image_url"):
            errors.append(f"{name}: image_url 은 쓰지 않습니다 (본문 이미지는 직접 생성한 것만).")
        keys = sorted((p.get("specs") or {}).keys())
        if spec_keys is None:
            spec_keys = keys
        elif keys != spec_keys:
            errors.append(f"{name}: specs 키가 다른 상품과 다릅니다 ({keys} vs {spec_keys}).")

    return _result(errors, warnings)


def check_post(post: dict, facts: dict, brand: dict, categories: dict) -> dict:
    """post: render.build_post() 결과 (title, markdown, plain_text, sections ...)."""
    errors: list[str] = []
    warnings: list[str] = []

    text = post.get("plain_text", "")
    disclosure = brand.get("disclosure", "").strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]

    if not lines or lines[0] != disclosure:
        errors.append("대가성 문구가 본문 맨 위에 없습니다.")
    if not lines or lines[-1] != disclosure:
        errors.append("대가성 문구가 본문 맨 끝에 없습니다.")

    tone = brand.get("tone", {})
    for phrase in tone.get("banned_phrases", []):
        if phrase in text:
            errors.append(f"과장 표현 '{phrase}' 이 들어 있습니다.")

    if facts.get("mode", "research") == "research":
        for phrase in tone.get("first_person_experience", []):
            if phrase in text:
                errors.append(f"research 모드에서 1인칭 경험 표현 '{phrase}' 은 쓸 수 없습니다.")

    cat_cfg = categories.get("categories", {}).get(facts.get("category"), {})
    sections = post.get("sections", {})
    for key in cat_cfg.get("sections", []):
        if key == "products" and not facts.get("products"):
            continue
        if key in ("compare", "pros_cons") and not facts.get("products"):
            continue
        if not sections.get(key):
            errors.append(f"섹션 '{key}' 가 비어 있습니다.")

    for key, paragraphs in sections.items():
        for p in paragraphs:
            n = len(re.findall(r"[.!?](?:\s|$)", p.strip()))
            if n > 4:
                warnings.append(f"섹션 '{key}' 의 문단이 깁니다 (문장 약 {n}개). 2~3문장 권장.")

    length = categories.get("length", {})
    body_len = len(re.sub(r"\s", "", text))
    if body_len < length.get("min_chars", 0):
        warnings.append(f"본문이 짧습니다 ({body_len}자, 권장 {length.get('min_chars')}자 이상).")
    if body_len > length.get("max_chars", 10**9):
        warnings.append(f"본문이 깁니다 ({body_len}자, 권장 {length.get('max_chars')}자 이하).")

    if re.search(r"https?://\S*(coupang|coupangcdn)\S*\.(jpg|jpeg|png|webp)", post.get("markdown", "")):
        errors.append("쿠팡 상품 이미지 URL 이 본문에 있습니다.")

    if not post.get("title"):
        errors.append("제목이 없습니다.")

    return _result(errors, warnings)
