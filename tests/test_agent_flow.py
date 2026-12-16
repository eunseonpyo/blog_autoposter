"""에이전트 파이프라인 통합 테스트 (실제 쿠팡·네이버 접속 없음).

  PW_CHROMIUM_PATH=... python tests/test_agent_flow.py

1) 쿠팡 API 응답 매핑 + HMAC 헤더 형식 (HTTP 모킹)
2) validate: 단점 누락 / research 모드 1인칭 경험 / 출처 부족 → 에러
3) agent_cli new → build → (모의 에디터) upload → status/REVIEW.md
4) 발행 버튼 클릭 차단 가드
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
os.environ.setdefault("NAVER_SESSION_DIR", tempfile.mkdtemp())
os.environ["NAVER_WRITE_URL_OVERRIDE"] = (BASE / "tests" / "mock_editor.html").as_uri()

from core import providers  # noqa: E402
from core.models import Draft  # noqa: E402
from core.validate import validate_draft  # noqa: E402

PASS = []


def ok(name):
    PASS.append(name)
    print(f"  ✓ {name}")


def cli(*args, expect=0):
    r = subprocess.run([sys.executable, str(BASE / "agent_cli.py"), *args], cwd=BASE, capture_output=True, text=True)
    assert r.returncode == expect, f"{args} → exit {r.returncode}\n{r.stdout[-1500:]}\n{r.stderr[-1500:]}"
    return json.loads(r.stdout)


# 1) 쿠팡 API ------------------------------------------------------------
class FakeResp:
    def __init__(self, data): self._d = data
    def raise_for_status(self): pass
    def json(self): return self._d


captured = {}


def fake_request(method, url, headers=None, json=None, timeout=None):
    captured.update(method=method, url=url, headers=headers)
    return FakeResp({"rCode": "0", "data": {"productData": [
        {"productId": 111, "productName": "테스트 에어프라이어 5L", "productPrice": 59000,
         "productImage": "https://thumbnail.example/1.jpg", "productUrl": "https://link.coupang.com/re/AFFSDP?x=1",
         "isRocket": True, "categoryName": "주방가전", "rank": 1}]}})


providers.requests.request = fake_request
c = providers.CoupangPartnersClient("AK", "SK")
items = c.search_products("에어프라이어", limit=1)
assert items[0]["is_rocket"] is True and items[0]["price"] == 59000 and items[0]["image_url"]
auth = captured["headers"]["Authorization"]
assert re.fullmatch(r"CEA algorithm=HmacSHA256, access-key=AK, signed-date=\d{6}T\d{6}Z, signature=[0-9a-f]{64}", auth), auth
assert "/products/search?keyword=" in captured["url"]
ok("쿠팡 API 검색 결과 매핑 + HMAC 인증 헤더 형식")

# 2) validate ------------------------------------------------------------
base = json.loads((BASE / "samples" / "sample_research_living.json").read_text(encoding="utf-8"))
assert validate_draft(Draft.from_dict(base))["ok"], validate_draft(Draft.from_dict(base))
bad = json.loads(json.dumps(base)); bad["items"][0]["cons"] = []
assert not validate_draft(Draft.from_dict(bad))["ok"]
bad = json.loads(json.dumps(base)); bad["sections"]["hook"] = ["한 달 동안 써보니 정말 좋았어요."]
v = validate_draft(Draft.from_dict(bad)); assert not v["ok"] and any("직접 사용한 것처럼" in e for e in v["errors"])
bad = json.loads(json.dumps(base)); bad["sources"] = bad["sources"][:1]
assert not validate_draft(Draft.from_dict(bad))["ok"]
ok("validate: 단점 누락 / research 모드 경험 날조 표현 / 출처 부족 → 에러")

# 3) new → build → upload --------------------------------------------------
cand = Path(tempfile.mkdtemp()) / "candidates.json"
cand.write_text(json.dumps({"items": items * 3}, ensure_ascii=False), encoding="utf-8")
r = cli("new", "--category", "living", "--topic", "에어프라이어 용량별 비교", "--candidates", str(cand), "--pick", "1,2")
job = Path(r["job"])
assert len(Draft.load(job / "draft.json").items) == 2
ok("new: 후보 JSON 에서 상품 자동 채움")

# 조사·작성 단계(= Claude 가 하는 일)를 샘플로 대체
(job / "draft.json").write_text(json.dumps(base, ensure_ascii=False, indent=2), encoding="utf-8")
cli("upload", "--job", str(job), "--headless", expect=1)          # build 전 업로드 차단
r = cli("build", "--job", str(job))
assert 6 <= r["image_count"] <= 8 and all(Path(p).exists() for p in r["images"])
post = json.loads((job / "post.json").read_text(encoding="utf-8"))
types = [b["type"] for b in post["blocks"]]
assert types[0] == "text" and types[-1] == "text" and all(a != b for a, b in zip(types, types[1:]))
texts = [p for b in post["blocks"] if b["type"] == "text" for p in b["paragraphs"]]
assert "쿠팡 파트너스 활동" in texts[0] and "쿠팡 파트너스 활동" in "\n".join(texts[-3:])
assert texts[-1].startswith("#")
assert not any(re.search(r"직접\s*써|써\s*보니|써\s*봤|사용\s*기간", t) for t in texts), "research 글에 경험 표현"
assert "오늘은 에어프라이어를 용량별로" in "\n".join(texts)          # Claude 작성 섹션 반영
ok(f"build: 이미지 {r['image_count']}장, text/image 교차, 대가성 문구 처음·끝, 경험 표현 없음")

r = cli("upload", "--job", str(job), "--headless")
assert r["state"] == "naver_draft_saved" and Path(r["review"]).exists()
review = Path(r["review"]).read_text(encoding="utf-8")
assert "직접 '발행'" in review and "조사 출처" in review
st = cli("status")
assert any(j["job"] == str(job) and j["state"] == "naver_draft_saved" for j in st["jobs"])
ok("upload: 모의 에디터 임시저장 → status=naver_draft_saved, REVIEW.md 생성")

# 4) 발행 차단 가드 ---------------------------------------------------------
import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location("naver", BASE / "3_naver_draft.py")
naver = importlib.util.module_from_spec(spec); spec.loader.exec_module(naver)


class FakeBtn:
    def __init__(self, text): self.text, self.clicked = text, False
    def inner_text(self, timeout=None): return self.text
    def get_attribute(self, _): return ""
    def click(self): self.clicked = True


b = FakeBtn("발행")
try:
    naver.safe_click(b)
    raise AssertionError("발행 버튼이 클릭됨")
except naver.PublishBlocked:
    assert not b.clicked
s = FakeBtn("저장"); naver.safe_click(s); assert s.clicked
ok("safe_click: '발행' 버튼 클릭 차단, '저장'은 허용")

print(f"\nPASS {len(PASS)}/{len(PASS)}  (작업 폴더: {job})")
