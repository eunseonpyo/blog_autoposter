"""draft.json 데이터 구조."""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path

DEFAULT_SCORES = {"가성비": 3, "품질": 3, "편의성": 3, "디자인": 3, "내구성": 3}


@dataclass
class Item:
    name: str
    brand: str = ""
    price: int = 0                    # 현재 판매가(원)
    original_price: int = 0           # 정가(원) – 할인율 계산용
    url: str = ""                     # 원본 상품 URL
    affiliate_url: str = ""           # 쿠팡 파트너스 링크
    source: str = "manual"            # manual / url_meta / coupang_api
    product_id: str = ""
    icon: str = ""                    # 일러스트 종류 (core/images/svg_art.py 참조)
    short: str = ""                   # 표·카드용 짧은 이름
    rating: float = 0.0               # 내 별점(5점 만점)
    points: list = field(default_factory=list)   # 핵심 포인트(특징)
    specs: dict = field(default_factory=dict)    # {"하중": "2~9kg", ...}
    pros: list = field(default_factory=list)
    cons: list = field(default_factory=list)
    best_for: list = field(default_factory=list)
    not_for: list = field(default_factory=list)
    scores: dict = field(default_factory=lambda: dict(DEFAULT_SCORES))
    # ── 에이전트(조사) 모드에서 채우는 필드 ──
    is_rocket: bool = False           # 로켓배송 여부 (쿠팡 API)
    image_url: str = ""               # 쿠팡 대표 이미지 URL – 참고용, 본문에 넣지 않음(저작권)
    category_name: str = ""
    price_checked_at: str = ""        # 가격 확인 시각 (가격은 수시로 변함)
    complaints: list = field(default_factory=list)   # 후기에서 반복되는 불만 포인트
    source_urls: list = field(default_factory=list)  # 이 상품 정보의 근거 URL

    @property
    def display_short(self) -> str:
        return self.short or (self.name if len(self.name) <= 12 else self.name[:12] + "…")

    @property
    def link(self) -> str:
        return self.affiliate_url or self.url

    @property
    def discount_rate(self) -> int:
        if self.original_price and self.price and self.original_price > self.price:
            return round((1 - self.price / self.original_price) * 100)
        return 0

    @classmethod
    def from_dict(cls, d: dict) -> "Item":
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        item = cls(**known)
        merged = dict(DEFAULT_SCORES)
        merged.update(item.scores or {})
        item.scores = merged
        return item


@dataclass
class Draft:
    category: str
    topic: str
    title: str = ""
    keyword: str = ""
    usage_period: str = "약 한 달"
    situation: str = ""               # 구매 계기(개인정보 없이)
    items: list = field(default_factory=list)
    pain_points: list = field(default_factory=list)   # [[문구, 아이콘키], ...]
    checklist: list = field(default_factory=list)
    verdict: str = ""                 # 한 줄 결론
    extra_hashtags: list = field(default_factory=list)
    coupang: bool = True              # 쿠팡 대가성 문구 포함 여부
    note: str = ""
    # ── 에이전트 파이프라인 ──
    mode: str = "experience"          # experience = 내가 직접 써본 글 / research = 후기·스펙 조사 기반 비교 글
    my_notes: str = ""                # experience 모드: 내가 직접 쓴 사용 메모 (Claude 는 이걸 근거로만 1인칭 서술)
    sections: dict = field(default_factory=dict)   # Claude 가 직접 쓴 문단 {section: [문단, ...]} (비면 템플릿 사용)
    sources: list = field(default_factory=list)    # [{"title":..., "url":..., "used_for":...}]
    researched_at: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> dict:
        d = asdict(self)
        d["items"] = [asdict(i) if isinstance(i, Item) else i for i in self.items]
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "Draft":
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        draft = cls(**known)
        draft.items = [i if isinstance(i, Item) else Item.from_dict(i) for i in draft.items]
        draft.pain_points = [list(p) if isinstance(p, (list, tuple)) else [p, "fail"] for p in draft.pain_points]
        return draft

    def save(self, path: Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    @classmethod
    def load(cls, path: Path) -> "Draft":
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


def won(n: int) -> str:
    return f"{n:,}원" if n else "가격 확인 필요"
