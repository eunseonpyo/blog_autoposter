"""상품 정보 수집 계층.

- resolve_url()            : 쿠팡 파트너스 단축 링크(link.coupang.com 등) → 실제 상품 URL
- parse_coupang_ids()      : URL에서 productId / itemId / vendorItemId 추출
- fetch_page_meta()        : og:title / 가격 등 공개 메타 정보 시도 (막히면 빈 dict)
- CoupangPartnersClient    : 쿠팡 파트너스 Open API (키가 있으면 자동 활성화)

쿠팡 상품 페이지는 봇 접근을 자주 차단하므로, 메타 수집이 실패하면
1_fetch_items.py 에서 수동 입력으로 자연스럽게 넘어가도록 설계했다.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import time
from urllib.parse import urlparse, parse_qs, urlencode

import requests

from config import COUPANG_ACCESS_KEY, COUPANG_SECRET_KEY

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
TIMEOUT = 8


def is_coupang(url: str) -> bool:
    return "coupang.com" in (urlparse(url).netloc or "")


def resolve_url(url: str) -> str:
    """단축 링크를 따라가 최종 URL을 반환. 실패하면 원본 그대로."""
    try:
        r = requests.get(url, headers={"User-Agent": UA}, allow_redirects=True,
                         timeout=TIMEOUT, stream=True)
        final = r.url
        r.close()
        return final or url
    except requests.RequestException:
        return url


def parse_coupang_ids(url: str) -> dict:
    out = {}
    m = re.search(r"/(?:vp/)?products/(\d+)", url)
    if m:
        out["product_id"] = m.group(1)
    q = parse_qs(urlparse(url).query)
    for k_src, k_dst in (("itemId", "item_id"), ("vendorItemId", "vendor_item_id"), ("pageKey", "product_id")):
        if q.get(k_src) and k_dst not in out:
            out[k_dst] = q[k_src][0]
    return out


def _to_int(s) -> int:
    digits = re.sub(r"[^\d]", "", str(s or ""))
    return int(digits) if digits else 0


def fetch_page_meta(url: str) -> dict:
    """공개 메타 태그 / JSON-LD 에서 상품명·가격을 시도. 실패 시 {}."""
    try:
        from bs4 import BeautifulSoup
        r = requests.get(url, headers={"User-Agent": UA, "Accept-Language": "ko-KR,ko;q=0.9"},
                         timeout=TIMEOUT)
        if r.status_code != 200 or not r.text:
            return {}
        soup = BeautifulSoup(r.text, "html.parser")
    except Exception:
        return {}

    meta = {}
    def og(prop):
        tag = soup.find("meta", attrs={"property": prop}) or soup.find("meta", attrs={"name": prop})
        return tag.get("content", "").strip() if tag else ""

    title = og("og:title") or (soup.title.string.strip() if soup.title and soup.title.string else "")
    if title:
        meta["name"] = re.sub(r"\s*[-|:]\s*(쿠팡|Coupang).*$", "", title).strip()
    price = og("product:price:amount") or og("og:price:amount")
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "{}")
        except Exception:
            continue
        for node in data if isinstance(data, list) else [data]:
            if isinstance(node, dict) and node.get("@type") == "Product":
                meta.setdefault("name", node.get("name", ""))
                brand = node.get("brand")
                if isinstance(brand, dict):
                    meta["brand"] = brand.get("name", "")
                offers = node.get("offers") or {}
                if isinstance(offers, list) and offers:
                    offers = offers[0]
                price = price or offers.get("price", "")
    if price:
        meta["price"] = _to_int(price)
    desc = og("og:description")
    if desc:
        meta["description"] = desc[:200]
    return {k: v for k, v in meta.items() if v}


class CoupangPartnersClient:
    """쿠팡 파트너스 Open API 클라이언트 (HMAC-SHA256 서명).

    환경변수 COUPANG_ACCESS_KEY / COUPANG_SECRET_KEY 를 설정하면 사용 가능.
    """
    DOMAIN = "https://api-gateway.coupang.com"
    BASE = "/v2/providers/affiliate_open_api/apis/openapi/v1"

    def __init__(self, access_key: str = COUPANG_ACCESS_KEY, secret_key: str = COUPANG_SECRET_KEY):
        self.access_key = access_key
        self.secret_key = secret_key

    @property
    def enabled(self) -> bool:
        return bool(self.access_key and self.secret_key)

    def _auth(self, method: str, path: str, query: str = "") -> str:
        signed_date = time.strftime("%y%m%dT%H%M%SZ", time.gmtime())
        message = signed_date + method + path + query
        signature = hmac.new(self.secret_key.encode(), message.encode(), hashlib.sha256).hexdigest()
        return (f"CEA algorithm=HmacSHA256, access-key={self.access_key}, "
                f"signed-date={signed_date}, signature={signature}")

    def _request(self, method: str, path: str, params: dict | None = None, body: dict | None = None) -> dict:
        query = urlencode(params or {})
        headers = {"Authorization": self._auth(method, path, query),
                   "Content-Type": "application/json;charset=UTF-8"}
        url = self.DOMAIN + path + (f"?{query}" if query else "")
        r = requests.request(method, url, headers=headers, json=body, timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()

    def search_products(self, keyword: str, limit: int = 5) -> list[dict]:
        data = self._request("GET", f"{self.BASE}/products/search", {"keyword": keyword, "limit": limit})
        products = (data.get("data") or {}).get("productData") or []
        return [{
            "name": p.get("productName", ""),
            "price": _to_int(p.get("productPrice")),
            "url": p.get("productUrl", ""),
            "affiliate_url": p.get("productUrl", ""),   # 검색 API의 productUrl 은 이미 파트너스 링크
            "product_id": str(p.get("productId", "")),
            "is_rocket": bool(p.get("isRocket")),
            "image_url": p.get("productImage", ""),
            "category_name": p.get("categoryName", ""),
            "rank": p.get("rank"),
            "price_checked_at": time.strftime("%Y-%m-%d %H:%M"),
            "source": "coupang_api",
        } for p in products]

    def deeplink(self, urls: list[str]) -> dict:
        data = self._request("POST", f"{self.BASE}/deeplink", body={"coupangUrls": urls})
        return {d.get("originalUrl"): d.get("shortenUrl") for d in data.get("data") or []}


def collect_from_url(url: str) -> dict:
    """URL 1개 → Item 생성용 dict (가능한 만큼 자동 채움)."""
    result = {"url": url, "source": "manual"}
    final = resolve_url(url)
    if "link.coupang.com" in url or "coupa.ng" in url:
        result["affiliate_url"] = url       # 이미 파트너스 단축 링크
    result["url"] = final
    if is_coupang(final):
        result.update(parse_coupang_ids(final))
        client = CoupangPartnersClient()
        if client.enabled and not result.get("affiliate_url"):
            try:
                result["affiliate_url"] = client.deeplink([final]).get(final, "")
            except Exception as e:  # noqa: BLE001
                print(f"  ! 딥링크 생성 실패: {e}")
    meta = fetch_page_meta(final)
    if meta:
        result.update({k: v for k, v in meta.items() if k in ("name", "brand", "price")})
        result["source"] = "url_meta"
    return result
