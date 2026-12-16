"""draft.json 검수 규칙 – CLAUDE.md 의 Hard Rule 을 코드로 강제.

errors   : 하나라도 있으면 빌드/업로드 중단
warnings : 진행은 하되 REVIEW.md 에 '사람이 확인할 것' 으로 표시
"""
from __future__ import annotations

import re

from core.categories import CATEGORIES
from core.models import Draft

SECTION_KEYS = {"hook", "intro", "problem", "compare", "pros_cons", "checklist", "closing"}

# research 모드에서 쓰면 안 되는 '직접 써봤다' 류 1인칭 경험 표현
FIRST_HAND_PATTERNS = [
    r"직접\s*(써|사용|구매|사서|착용|읽어)", r"써\s*보니", r"써\s*봤", r"사용해\s*보니", r"사용해\s*봤",
    r"제가\s*(써|사용|산|구매)", r"(한|두|세)\s*(달|주)\s*(동안\s*)?(써|사용)", r"실사용\s*해\s*보", r"내돈내산",
    r"우리\s*집에서", r"저희\s*집에서",
]
PRIVATE_PATTERNS = [r"[\w.+-]+@[\w-]+\.[\w.]+", r"01[016789][-\s.]?\d{3,4}[-\s.]?\d{4}", r"\d{1,4}동\s?\d{1,4}호"]


def _all_text(d: Draft) -> list[tuple[str, str]]:
    out = []
    for sec, paras in (d.sections or {}).items():
        for p in paras:
            out.append((sec, p))
    for it in d.items:
        for f in ("pros", "cons", "points", "best_for", "not_for"):
            for t in getattr(it, f):
                out.append((f"{it.display_short}.{f}", t))
    out.append(("verdict", d.verdict))
    return out


def validate_draft(d: Draft) -> dict:
    errors, warnings = [], []

    if d.category not in CATEGORIES:
        errors.append(f"category '{d.category}' 는 {list(CATEGORIES)} 중 하나여야 해요.")
    if d.mode not in ("experience", "research"):
        errors.append("mode 는 'experience' 또는 'research' 여야 해요.")
    if not d.items:
        errors.append("items 가 비어 있어요.")
    if len(d.items) > 4:
        warnings.append("상품이 4개를 넘으면 비교표가 복잡해져요. 3~4개 권장.")
    if not d.verdict:
        errors.append("verdict(한 줄 결론)가 비어 있어요.")

    for it in d.items:
        if not it.cons:
            errors.append(f"[{it.name}] 단점(cons)은 필수예요.")
        if not it.pros:
            errors.append(f"[{it.name}] 장점(pros)이 비어 있어요.")
        if not it.price:
            warnings.append(f"[{it.name}] 가격이 0원이에요. 확인 필요.")
        if d.mode == "research" and not it.price_checked_at:
            warnings.append(f"[{it.name}] price_checked_at(가격 확인 시각)이 없어요.")
        if not it.link:
            warnings.append(f"[{it.name}] 구매 링크(affiliate_url)가 없어요. 파트너스 링크인지 확인 필요.")
        elif "coupang" in it.link and "link.coupang.com" not in it.link and "coupa.ng" not in it.link:
            warnings.append(f"[{it.name}] 링크가 파트너스 추적 링크(link.coupang.com)가 아닐 수 있어요: {it.link}")

    if d.mode == "research":
        if len(d.sources) < 2:
            errors.append("research 모드는 근거 출처(sources)가 최소 2개 필요해요.")
        for sec, text in _all_text(d):
            for pat in FIRST_HAND_PATTERNS:
                m = re.search(pat, text or "")
                if m:
                    errors.append(f"research 모드인데 직접 사용한 것처럼 쓴 표현이 있어요 → [{sec}] '…{m.group(0)}…'. "
                                  "후기·스펙 조사 기반임이 드러나게 고쳐 주세요.")
    elif d.mode == "experience" and d.sections and not d.my_notes:
        warnings.append("experience 모드에서 Claude 가 문단을 썼는데 my_notes(내 사용 메모)가 없어요. 경험 서술의 근거를 확인하세요.")

    for sec, text in _all_text(d):
        for pat in PRIVATE_PATTERNS:
            if re.search(pat, text or ""):
                errors.append(f"개인정보로 보이는 내용이 있어요 → [{sec}]")
        if re.search(r"https?://\S+\.(png|jpe?g|webp|gif)\b", text or "", re.I):
            errors.append(f"외부 이미지 URL 은 본문에 쓰지 않아요 → [{sec}]")

    unknown = set(d.sections or {}) - SECTION_KEYS - {f"item_{i}" for i in range(len(d.items))}
    if unknown:
        warnings.append(f"알 수 없는 section 키(무시됨): {sorted(unknown)}")
    for sec, paras in (d.sections or {}).items():
        if not isinstance(paras, list) or not all(isinstance(p, str) for p in paras):
            errors.append(f"sections['{sec}'] 는 문자열 리스트여야 해요.")

    return {"ok": not errors, "errors": errors, "warnings": warnings}
