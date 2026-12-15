"""공용 유틸: 작업 폴더, 개인정보 필터 등."""
import re
from datetime import datetime
from pathlib import Path

from config import OUTPUT_DIR, LATEST_POINTER


def slugify(text: str, max_len: int = 30) -> str:
    s = re.sub(r"[^\w가-힣]+", "_", text).strip("_")
    return s[:max_len] or "post"


def new_work_dir(topic: str) -> Path:
    d = OUTPUT_DIR / f"{datetime.now():%Y%m%d_%H%M%S}_{slugify(topic)}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def set_latest(work_dir: Path) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    LATEST_POINTER.write_text(str(Path(work_dir).resolve()), encoding="utf-8")


def get_latest() -> Path | None:
    if LATEST_POINTER.exists():
        p = Path(LATEST_POINTER.read_text(encoding="utf-8").strip())
        if p.exists():
            return p
    return None


# ── 신상 비공개: 본문에 개인정보가 섞여 들어가지 않도록 마스킹 ──────────────
_PRIVACY_PATTERNS = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "[이메일 비공개]"),
    (re.compile(r"01[016789][-\s.]?\d{3,4}[-\s.]?\d{4}"), "[연락처 비공개]"),
    (re.compile(r"\d{6}[-\s]?[1-4]\d{6}"), "[비공개]"),
    (re.compile(r"\d{1,4}동\s?\d{1,4}호"), "[주소 비공개]"),
]


def scrub_private(text: str) -> str:
    for pat, repl in _PRIVACY_PATTERNS:
        text = pat.sub(repl, text)
    return text


def ask(prompt: str, default: str = "") -> str:
    hint = f" [{default}]" if default else ""
    try:
        v = input(f"{prompt}{hint}: ").strip()
    except EOFError:
        v = ""
    return v or default


def split_list(s: str) -> list:
    return [x.strip() for x in re.split(r"[;|\n]", s) if x.strip()]
