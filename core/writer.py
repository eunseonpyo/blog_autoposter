"""본문 생성기 (템플릿 기반, 캐주얼한 경험자 말투).

원칙
- 단점은 반드시 포함 (단점이 비어 있으면 생성 중단)
- 신상 비공개: 이름/지역/직장/가족 등 구체 정보 미사용 + scrub_private() 로 한 번 더 마스킹
- 쿠팡 대가성 문구: 글 맨 앞 + 맨 끝 두 번
- 해시태그: 마지막 문단
"""
from __future__ import annotations

import random
import re

from config import BLOG_NAME, COUPANG_DISCLOSURE
from core.categories import get_category
from core.models import Draft, won
from core.utils import scrub_private


class DraftError(ValueError):
    pass


def validate(d: Draft) -> None:
    if not d.items:
        raise DraftError("상품(items)이 최소 1개 필요해요.")
    for it in d.items:
        if not it.cons:
            raise DraftError(f"'{it.name}' 의 단점(cons)이 비어 있어요. 단점은 필수입니다.")
        if not it.pros:
            raise DraftError(f"'{it.name}' 의 장점(pros)이 비어 있어요.")


def make_title(d: Draft) -> str:
    if d.title:
        return d.title
    n = len(d.items)
    head = d.topic if ("후기" in d.topic or "추천" in d.topic) else f"{d.topic} 솔직 후기"
    if n > 1:
        tail = "단점까지 다 말해요" if ("비교" in d.topic or "종" in d.topic) else f"{n}종 비교, 단점까지 다 말해요"
    else:
        period = d.usage_period.split("(")[0].strip() or "한 달"
        tail = f"{period} 써보고 단점까지 솔직 정리"
    return f"{head} | {tail}"


def headline(d: Draft) -> str:
    return d.keyword or d.topic


def hashtags(d: Draft) -> list[str]:
    cat = get_category(d.category)
    raw = list(cat["hashtags"]) + list(d.extra_hashtags)
    raw += [re.sub(r"\s+", "", it.display_short) for it in d.items]
    raw += [re.sub(r"\s+", "", d.keyword or d.topic)]
    if d.coupang:
        raw.append("쿠팡추천")
    raw += ["솔직후기", "내돈내산후기" if not d.coupang else "실사용후기"]
    out, seen = [], set()
    for t in raw:
        t = re.sub(r"[^\w가-힣]", "", t)
        if t and t not in seen:
            seen.add(t)
            out.append("#" + t)
    return out[:15]


def _pick(rng, options):
    return rng.choice(options)


def _josa(word: str, pair=("은", "는")) -> str:
    if not word:
        return pair[1]
    ch = word.strip()[-1]
    if "가" <= ch <= "힣":
        return pair[0] if (ord(ch) - 0xAC00) % 28 else pair[1]
    # 숫자/영문은 읽는 소리 기준 (1=일, 3=삼, M=엠, L=엘 ... 받침 있음)
    if ch in "013678" or ch.upper() in "LMNR":
        return pair[0]
    return pair[1]


def build_sections(d: Draft) -> dict:
    validate(d)
    cat = get_category(d.category)
    rng = random.Random(d.topic + d.created_at)
    multi = len(d.items) > 1
    names = ", ".join(it.display_short for it in d.items)
    s = {}

    # ── 도입 훅 (썸네일 앞) ──
    hook = []
    if d.coupang:
        hook.append(f"※ {COUPANG_DISCLOSURE}")
    hook.append(f"안녕하세요, '{BLOG_NAME}' 입니다.")
    hook.append(_pick(rng, [
        f"오늘은 {d.topic} 이야기예요. 광고 문구 말고, 직접 써보면서 느낀 것 위주로 정리해볼게요.",
        f"{d.topic}, 저도 한참 고민하다가 결국 직접 써보고 정리했어요. 결론부터 궁금하신 분은 맨 아래 체크리스트만 보셔도 돼요.",
        f"요즘 {cat['label']} 쪽에서 제일 많이 받은 질문이 이거라서요. {d.topic}, 써본 사람 입장에서 솔직하게 풀어볼게요.",
    ]))
    s["hook"] = hook

    # ── 상황 (장면 일러스트 앞) ──
    situation = d.situation or _pick(rng, [
        "평소에 쓰던 게 슬슬 불편해지기 시작해서 바꿀 타이밍이다 싶었어요.",
        "있으면 좋겠다 수준이었는데, 매일 쓰는 거라 제대로 골라보자는 마음이 생겼어요.",
    ])
    s["intro"] = [
        f"{situation}",
        f"이번에 써본 건 {names}{_josa(names[-1:] if names else '', ('이에요', '예요'))}. "
        f"사용 기간은 {d.usage_period} 정도라 장기 내구성까지는 아직 말씀드리기 어렵고, 그 기간 동안 느낀 것만 적을게요.",
    ]

    # ── 문제점 (실패 카드 앞) ──
    pains = [p[0] for p in d.pain_points[:3]]
    s["problem"] = [
        _pick(rng, ["사실 저도 예전에 한 번 실패한 적이 있어요.", "본격적으로 비교하기 전에, 이거 사면서 흔히 겪는 실패부터 짚고 갈게요."]),
        " / ".join(f"‘{p}’" for p in pains) + " … 한 번쯤 들어보셨거나 겪어보셨을 거예요.",
        "이번에는 이 세 가지를 피하는 걸 기준으로 골랐어요.",
    ]

    # ── 제품별 소개 (제품 카드 앞) ──
    for i, it in enumerate(d.items):
        pts = " ".join(f"{p}." if not p.endswith((".", "요", "다")) else p for p in (it.points or it.pros)[:3])
        lines = [
            f"[{'AB'[i] if i < 2 else i + 1}] {it.name}" + (f" · {it.brand}" if it.brand else ""),
            f"가격은 글 쓰는 시점 기준 {won(it.price)}"
            + (f", 정가 대비 약 {it.discount_rate}% 할인된 가격이었어요." if it.discount_rate else "이었어요.")
            + " 가격은 수시로 바뀌니까 구매 전에 꼭 다시 확인해 주세요.",
            f"제가 느낀 포인트는 이래요. {pts}",
        ]
        if it.link:
            lines.append(f"👉 {it.display_short} 최저가 확인: {it.link}")
        s[f"item_{i}"] = lines

    # ── 비교 (비교표 앞) ──
    if multi:
        cheap = min(d.items, key=lambda x: x.price or 10**12)
        best = max(d.items, key=lambda x: sum(x.scores.values()))
        cmp_lines = [
            "스펙이랑 가격을 표로 한 번에 정리했어요.",
            f"가격만 보면 {cheap.display_short}{_josa(cheap.display_short)} 확실히 부담이 덜하고, "
            f"전체적인 만족도는 {best.display_short} 쪽이 조금 더 높았어요.",
        ]
        if cheap is not best:
            gap = abs(best.price - cheap.price)
            cmp_lines.append(f"차이가 {gap:,}원 정도라서, 이 금액만큼의 차이가 나한테 필요한지가 선택 포인트예요.")
    else:
        it = d.items[0]
        top = max(it.scores, key=it.scores.get)
        low = min(it.scores, key=it.scores.get)
        cmp_lines = ["핵심 스펙이랑 제가 매긴 체감 점수를 정리했어요.",
                     f"{top}{_josa(top)} 확실히 만족스러웠고, {low}{_josa(low)} 기대보다 아쉬웠어요."]
    s["compare"] = cmp_lines

    # ── 장단점 (장단점 카드 앞) – 단점 필수 ──
    pc = [_pick(rng, ["이제 제일 중요한 장단점이에요. 좋은 점만 쓰면 의미가 없으니까 단점도 그대로 적을게요.",
                      "솔직히 말하면 완벽한 제품은 없더라구요. 써보면서 좋았던 점, 아쉬웠던 점 그대로 적어요."])]
    for it in d.items:
        prefix = f"{it.display_short} – " if multi else ""
        pc.append(f"{prefix}좋았던 점: " + ", ".join(it.pros[:3]) + ".")
        pc.append(f"{prefix}아쉬운 점: " + ", ".join(it.cons[:3]) + ". 이건 사기 전에 꼭 알고 계셨으면 해요.")
    nots = list(dict.fromkeys(n for it in d.items for n in it.not_for))
    if nots:
        pc.append("그래서 " + ", ".join(nots[:3]) + "에 해당하신다면 다른 선택지를 보시는 게 나을 수 있어요.")
    s["pros_cons"] = pc

    # ── 체크리스트 + 결론 (체크리스트 카드 앞) ──
    s["checklist"] = [
        "마지막으로, 사기 전에 이것만 체크해 보세요.",
        " ".join(f"{i + 1}) {c}" for i, c in enumerate(d.checklist[:5])),
        f"한 줄 결론: {d.verdict}",
    ]

    # ── 마무리 + 링크 + 대가성 문구 + 해시태그 ──
    closing = [_pick(rng, [
        "제 기준이 정답은 아니니까, 본인 환경에 맞춰서 체크리스트만 한 번 대입해 보세요. 궁금한 점은 댓글로 남겨주시면 아는 선에서 답해드릴게요.",
        "광고 글이 너무 많아서 고르기 힘드셨다면 이 글이 조금이라도 도움이 됐으면 좋겠어요. 추가로 궁금한 건 댓글 주세요!",
    ])]
    links = [f"· {it.display_short}: {it.link}" for it in d.items if it.link]
    if links:
        closing.append("오늘 소개한 제품 링크\n" + "\n".join(links))
    if d.coupang:
        closing.append(COUPANG_DISCLOSURE)
    closing.append(" ".join(hashtags(d)))
    s["closing"] = closing

    return {k: [scrub_private(x) for x in v] for k, v in s.items()}


def assemble_blocks(sections: dict, images: list[dict]) -> list[dict]:
    """[text, image, text, image, ..., text] 구조로 배치."""
    by_key = {img["key"]: img for img in images}
    order = ["thumb", "scene", "problem"]
    order += sorted(k for k in by_key if k.startswith("item_"))
    order += ["compare", "pros_cons", "checklist"]
    text_for = {"thumb": "hook", "scene": "intro", "problem": "problem",
                "compare": "compare", "pros_cons": "pros_cons", "checklist": "checklist"}

    # 제품 카드가 없는 단일 상품 글이면 제품 소개 문단을 도입부에 합침
    sections = dict(sections)
    for k in [k for k in sections if k.startswith("item_") and k not in by_key]:
        sections["intro"] = sections["intro"] + sections[k]

    blocks = []
    for key in order:
        if key not in by_key:
            continue
        sec = text_for.get(key, key)
        blocks.append({"type": "text", "section": sec, "paragraphs": sections.get(sec, [])})
        img = by_key[key]
        blocks.append({"type": "image", "key": key, "file": img["file"], "path": img["path"], "alt": img["alt"]})
    blocks.append({"type": "text", "section": "closing", "paragraphs": sections["closing"]})
    return blocks
