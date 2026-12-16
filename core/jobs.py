"""작업(글 1건) 상태 관리 + 사람 검수 요청서(REVIEW.md).

상태 흐름 (발행은 사람만 할 수 있음)
  created → researched → built → naver_draft_saved → (사람이 네이버에서 직접 발행)
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from config import NAVER_BLOG_URL, OUTPUT_DIR

STATES = ["created", "researched", "built", "naver_draft_saved"]


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def read_status(job: Path) -> dict:
    f = Path(job) / "status.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    return {"state": "created", "history": []}


def set_status(job: Path, state: str, note: str = "") -> dict:
    assert state in STATES, state
    st = read_status(job)
    st["state"] = state
    st["updated_at"] = _now()
    st["history"].append({"state": state, "at": st["updated_at"], "note": note})
    (Path(job) / "status.json").write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")
    return st


def list_jobs() -> list[dict]:
    jobs = []
    for d in sorted(OUTPUT_DIR.glob("2*_*")):
        if d.is_dir() and (d / "draft.json").exists():
            st = read_status(d)
            title = ""
            if (d / "post.json").exists():
                title = json.loads((d / "post.json").read_text(encoding="utf-8")).get("title", "")
            jobs.append({"job": str(d), "state": st.get("state"), "updated_at": st.get("updated_at", ""), "title": title})
    return jobs


def write_review(job: Path, draft, post: dict | None, validation: dict) -> Path:
    job = Path(job)
    st = read_status(job)
    lines = [f"# 검수 요청: {post['title'] if post else draft.topic}", "",
             f"- 상태: **{st['state']}**",
             f"- 글 종류: {'후기·스펙 조사 기반 비교 글 (research)' if draft.mode == 'research' else '직접 사용 후기 (experience)'}",
             f"- 카테고리: {draft.category} / 이미지 {post['image_count'] if post else '-'}장",
             f"- 미리보기: {job / 'preview.html'}", ""]
    if st["state"] == "naver_draft_saved":
        lines += ["## 네이버에서 할 일", f"1. {NAVER_BLOG_URL} → 글쓰기 → 우측 상단 '저장' 옆 숫자(임시저장 목록)에서 이 글 열기",
                  "2. 아래 체크리스트 확인 후 제목·문장 다듬기", "3. 태그 칸에 본문 마지막 해시태그 붙여넣기", "4. **직접 '발행'** (자동화는 발행하지 않음)", ""]
    lines += ["## 사람이 꼭 확인할 것",
              "- [ ] 가격이 지금도 맞는지 (가격 확인 시각 아래 참고)",
              "- [ ] 파트너스 링크가 내 계정 링크인지 (클릭해서 상품 페이지 열리는지)",
              "- [ ] 본문 최상단·하단 대가성 문구 존재",
              "- [ ] 사실과 다른 스펙·과장 표현 없는지 (출처 링크로 확인)"]
    if draft.mode == "research":
        lines.append("- [ ] 직접 써본 것처럼 읽히는 문장이 없는지 (조사 기반 글)")
    else:
        lines.append("- [ ] 경험 서술이 내 실제 사용 메모(my_notes)와 맞는지")
    lines.append("")
    if validation.get("warnings"):
        lines += ["## 자동 검수 경고"] + [f"- ⚠ {w}" for w in validation["warnings"]] + [""]
    lines += ["## 상품·가격", "| 상품 | 가격 | 확인 시각 | 로켓 | 링크 |", "|---|---|---|---|---|"]
    for it in draft.items:
        lines.append(f"| {it.name} | {it.price:,}원 | {it.price_checked_at or '-'} | {'O' if it.is_rocket else '-'} | {it.link or '없음'} |")
    lines.append("")
    if draft.sources:
        lines += ["## 조사 출처"] + [f"- [{s.get('title', s.get('url'))}]({s.get('url')}) – {s.get('used_for', '')}" for s in draft.sources] + [""]
    path = job / "REVIEW.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
