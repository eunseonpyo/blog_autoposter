"""facts JSON 으로 원고(제목·섹션 문단·체크리스트·해시태그)를 만든다.

- generate_with_claude: Claude API 로 원고를 쓴다 (ANTHROPIC_API_KEY 또는 `ant auth login` 필요).
- generate_offline: API 없이 facts 문장을 그대로 엮어 초안을 만든다 (파이프라인 테스트용).

두 함수 모두 같은 모양의 dict 를 돌려준다:
{
  "title": str,
  "sections": {section_key: [문단, ...]},
  "checklist": [str, ...],
  "hashtags": [str, ...]
}
"""
from __future__ import annotations

import json
import os

DEFAULT_MODEL = "claude-opus-5-5"


def _writable_sections(facts: dict, cat_cfg: dict) -> list[str]:
    keys = list(cat_cfg.get("sections", []))
    if not facts.get("products"):
        keys = [k for k in keys if k not in ("products", "compare", "pros_cons")]
    return keys


def _output_schema(section_keys: list[str]) -> dict:
    paragraphs = {"type": "array", "items": {"type": "string"}}
    return {
        "type": "object",
        "properties": {
            "title": {"type": "string"},
            "sections": {
                "type": "object",
                "properties": {k: paragraphs for k in section_keys},
                "required": section_keys,
                "additionalProperties": False,
            },
            "checklist": {"type": "array", "items": {"type": "string"}},
            "hashtags": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["title", "sections", "checklist", "hashtags"],
        "additionalProperties": False,
    }


def _facts_for_prompt(facts: dict) -> dict:
    """모델에게 넘길 부분만 고른다 (출처 URL 은 넘기지 않고 id 만 남긴다)."""
    return {
        "topic": facts.get("topic"),
        "audience": facts.get("audience"),
        "mode": facts.get("mode"),
        "my_notes": facts.get("my_notes") if facts.get("mode") == "experience" else "",
        "facts": [{"id": f["id"], "text": f["text"]} for f in facts.get("facts", [])],
        "criteria": facts.get("criteria", []),
        "products": [
            {k: p.get(k) for k in ("name", "price", "price_checked_at", "specs", "pros", "cons")}
            for p in facts.get("products", [])
        ],
    }


def build_prompt(facts: dict, brand: dict, categories: dict) -> tuple[str, str, list[str]]:
    cat_cfg = categories["categories"][facts["category"]]
    section_keys = _writable_sections(facts, cat_cfg)
    titles = categories.get("section_titles", {})
    tone = brand.get("tone", {})

    mode_rule = (
        "이 글은 research 모드다. '직접 써보니', '사용해보니', '우리 집에서' 같은 1인칭 사용 경험을 "
        "절대 쓰지 않는다. 근거는 '가이드에서는', '스펙상', '구매 후기에서 반복되는'처럼 드러낸다."
        if facts.get("mode") == "research"
        else "이 글은 experience 모드다. 1인칭 경험은 my_notes 에 적힌 범위 안에서만 쓴다. "
        "my_notes 에 없는 경험은 지어내지 않는다."
    )

    system = "\n".join(
        [
            f"너는 네이버 블로그 '{brand['blog']['name']}'의 원고 작가다.",
            f"말투: {tone.get('style', '해요체')}.",
            *[f"- {r}" for r in tone.get("rules", [])],
            f"- 다음 표현은 쓰지 않는다: {', '.join(tone.get('banned_phrases', []))}.",
            f"- {mode_rule}",
            "- 주어진 facts 에 없는 수치·스펙·가격·효과는 쓰지 않는다. 모르면 쓰지 않는다.",
            "- 상품이 있으면 각 상품의 단점도 반드시 함께 쓴다.",
            "- 대가성 문구와 링크는 쓰지 않는다 (프로그램이 따로 넣는다).",
            "- 사람 이름·거주지·직장·가족 같은 신상 정보는 쓰지 않는다.",
        ]
    )

    section_guide = "\n".join(
        f"- {k}" + (f" ('{titles[k]}' 섹션)" if titles.get(k) else " (도입 한두 문단, 제목 없음)")
        for k in section_keys
    )
    user = f"""아래 facts 만 근거로 블로그 글 원고를 써 줘.

[주제] {facts['topic']}
[독자] {facts.get('audience') or '일반 독자'}

[섹션] 순서대로, 섹션마다 문단 1~4개, 문단 하나는 2~3문장.
{section_guide}

[체크리스트] 구매·선택 전에 확인할 항목 4~6개, 각 한 줄.
[해시태그] '#' 없이 5~8개.
[제목] 25~40자, 검색 키워드 '{facts.get('keyword')}'의 핵심어를 포함.

[facts]
{json.dumps(_facts_for_prompt(facts), ensure_ascii=False, indent=2)}
"""
    return system, user, section_keys


def generate_with_claude(facts: dict, brand: dict, categories: dict) -> dict:
    import anthropic  # 오프라인 모드에서는 설치 안 돼 있어도 되도록 여기서 import

    system, user, section_keys = build_prompt(facts, brand, categories)
    client = anthropic.Anthropic()

    with client.beta.messages.stream(
        model=os.getenv("PAPAYA_MODEL", DEFAULT_MODEL),
        max_tokens=32000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",  # 안전 분류기가 거절하면 서버가 대체 모델로 다시 시도
        system=system,
        messages=[{"role": "user", "content": user}],
        output_config={
            "effort": os.getenv("PAPAYA_EFFORT", "high"),
            "format": {"type": "json_schema", "schema": _output_schema(section_keys)},
        },
    ) as stream:
        message = stream.get_final_message()

    if message.stop_reason == "refusal":
        detail = getattr(message, "stop_details", None)
        raise RuntimeError(f"모델이 요청을 거절했습니다: {getattr(detail, 'explanation', '') or '사유 없음'}")
    if message.stop_reason == "max_tokens":
        raise RuntimeError("출력이 max_tokens 에서 잘렸습니다. 다시 실행하거나 facts 를 줄여 주세요.")

    text = "".join(b.text for b in message.content if b.type == "text")
    draft = json.loads(text)
    draft["_meta"] = {"generator": "claude", "model": message.model}
    return draft


def generate_offline(facts: dict, brand: dict, categories: dict) -> dict:
    """API 없이 만드는 초안. 문장이 딱딱하지만 사실만 담는다."""
    cat_cfg = categories["categories"][facts["category"]]
    section_keys = _writable_sections(facts, cat_cfg)
    fact_by_id = {f["id"]: f["text"] for f in facts.get("facts", [])}
    criteria = facts.get("criteria", [])
    products = facts.get("products", [])
    topic = facts["topic"]
    audience = facts.get("audience") or "처음 고르는 분"

    def cite(ids: list[str]) -> str:
        return " ".join(fact_by_id[i] for i in ids if i in fact_by_id)

    sections: dict[str, list[str]] = {}
    for key in section_keys:
        if key == "hook":
            sections[key] = [f"{topic}, 막상 찾아보면 기준이 너무 많아서 헷갈리죠. 이 글은 {audience}을 위해 기준부터 차례로 정리했어요."]
        elif key == "intro":
            names = ", ".join(c["name"] for c in criteria) or "핵심 기준"
            sections[key] = [f"이 글에서는 {names}을 차례로 봐요. 모든 내용은 가이드와 공개 자료를 바탕으로 정리했어요."]
        elif key == "criteria":
            sections[key] = [f"{c['name']}: {c['desc']}. 가이드에서는 이렇게 안내해요. {cite(c.get('fact_ids', []))}" for c in criteria]
        elif key == "guide":
            sections[key] = [f"{i}단계는 {c['name']} 확인이에요. {c['desc']}를 먼저 보면 선택지가 줄어들어요." for i, c in enumerate(criteria, 1)]
        elif key == "products":
            sections[key] = [f"{p['name']}은(는) 공개된 스펙과 후기를 기준으로 살펴봤어요. 장점과 함께 단점도 아래에 정리했어요." for p in products]
        elif key == "compare":
            sections[key] = ["아래 표는 상품별 주요 스펙을 같은 기준으로 놓은 거예요. 가격은 확인한 날짜 기준이라 달라질 수 있어요."]
        elif key == "pros_cons":
            sections[key] = ["장점만 보면 다 좋아 보이니까 단점을 같이 봐 주세요. 내 상황에서 걸리는 단점이 있는지가 더 중요해요."]
        elif key == "checklist":
            sections[key] = ["고르기 전에 아래 항목만 확인해도 실패할 확률이 줄어요."]
        elif key == "closing":
            sections[key] = [f"{topic}의 핵심은 내 조건에 맞는 기준을 먼저 정하는 거예요. 기준이 정해지면 후보는 생각보다 금방 줄어들어요."]
        else:
            sections[key] = []

    checklist = [f"{c['name']} — {c['desc']}" for c in criteria][:6] or ["내 용도와 예산을 먼저 정했나요?"]
    hashtags = [topic.replace(" ", ""), *[c["name"].replace("·", "") for c in criteria]][:8]

    return {
        "title": f"{topic}, 처음이라면 이 기준부터 보세요",
        "sections": sections,
        "checklist": checklist,
        "hashtags": hashtags,
        "_meta": {"generator": "offline"},
    }


def generate(facts: dict, brand: dict, categories: dict, offline: bool = False) -> dict:
    if offline:
        return generate_offline(facts, brand, categories)
    return generate_with_claude(facts, brand, categories)
