"""papaya-gen 진입점.

사용법 (papaya-gen 폴더에서):
    python src/main.py "data/facts/러닝화 고르는 법.json"            # Claude API 로 원고 생성
    python src/main.py "data/facts/러닝화 고르는 법.json" --offline  # API 없이 초안 생성
    python src/main.py "data/facts/러닝화 고르는 법.json" --check-only

흐름: facts 검사 → 원고 생성 → 이미지 생성 → 조립 → 원고 검사 → 저장
결과: output/<주제>/ 에 post.md, post.html(미리보기), post.txt, post.json, draft.json, images/*.png
발행은 하지 않는다. 결과를 사람이 검수한 뒤 직접 올린다.

종료 코드: 0 성공 · 1 검사 실패 · 2 생성 오류
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check import check_facts, check_post  # noqa: E402
from generate import generate  # noqa: E402
from media import make_images  # noqa: E402
from render import build_post  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def load_env() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv(ROOT / ".env")


def load_yaml(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def slugify(text: str) -> str:
    return re.sub(r"[^\w가-힣-]+", "_", text).strip("_") or "post"


def emit(payload: dict, code: int) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    sys.exit(code)


def main() -> None:
    parser = argparse.ArgumentParser(description="papaya-gen 블로그 글 생성기")
    parser.add_argument("facts", help="facts JSON 경로 (data/facts/*.json)")
    parser.add_argument("--offline", action="store_true", help="API 없이 facts 로만 초안 생성")
    parser.add_argument("--check-only", action="store_true", help="facts 검사만 하고 끝냄")
    parser.add_argument("--out", help="결과 폴더 (기본: $PAPAYA_OUTPUT_DIR 또는 output)")
    args = parser.parse_args()

    load_env()
    brand = load_yaml(ROOT / "config" / "brand.yaml")
    categories = load_yaml(ROOT / "config" / "categories.yaml")

    facts_path = Path(args.facts)
    if not facts_path.is_absolute() and not facts_path.exists():
        facts_path = ROOT / facts_path
    try:
        facts = json.loads(facts_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        emit({"ok": False, "stage": "load", "error": str(e)}, 2)

    # 1. facts 검사
    fact_check = check_facts(facts, brand, categories)
    if not fact_check["ok"] or args.check_only:
        emit({"stage": "check_facts", **fact_check}, 0 if fact_check["ok"] else 1)

    # 2. 원고 생성
    try:
        draft = generate(facts, brand, categories, offline=args.offline)
    except Exception as e:  # API 오류, 거절, JSON 파싱 실패 등
        emit({"ok": False, "stage": "generate", "error": f"{type(e).__name__}: {e}",
              "hint": "API 키가 없으면 --offline 으로 먼저 흐름을 확인할 수 있어요."}, 2)

    out_root = Path(args.out or os.getenv("PAPAYA_OUTPUT_DIR", "output"))
    if not out_root.is_absolute():
        out_root = ROOT / out_root
    out_dir = out_root / slugify(facts["topic"])
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "draft.json").write_text(json.dumps(draft, ensure_ascii=False, indent=2), encoding="utf-8")

    # 3. 이미지 → 4. 조립
    images = make_images(draft, facts, brand, categories, out_dir)
    post = build_post(draft, facts, brand, categories, images)

    # 5. 원고 검사
    post_check = check_post(post, facts, brand, categories)

    # 6. 저장 (검사에 실패해도 고칠 수 있게 파일은 남긴다)
    (out_dir / "post.md").write_text(post["markdown"], encoding="utf-8")
    (out_dir / "post.txt").write_text(post["plain_text"], encoding="utf-8")
    (out_dir / "post.html").write_text(post["html"], encoding="utf-8")
    meta = {k: v for k, v in post.items() if k not in ("markdown", "plain_text", "html")}
    meta["check"] = post_check
    (out_dir / "post.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    emit(
        {
            "ok": post_check["ok"],
            "stage": "done" if post_check["ok"] else "check_post",
            "title": post["title"],
            "generator": post["generator"],
            "out_dir": str(out_dir),
            "files": sorted(str(p.relative_to(out_dir)) for p in out_dir.rglob("*") if p.is_file()),
            "fact_warnings": fact_check["warnings"],
            "post_errors": post_check["errors"],
            "post_warnings": post_check["warnings"],
            "next": "post.html 로 미리 보고, 내용을 검수한 뒤 직접 발행하세요.",
        },
        0 if post_check["ok"] else 1,
    )


if __name__ == "__main__":
    main()
