"""3_naver_draft.py 흐름을 로컬 모의 에디터(tests/mock_editor.html)로 검증. 실제 네이버 접속 없음.
실행: PW_CHROMIUM_PATH=... python tests/test_mock_flow.py output/<작업폴더>/post.json
"""
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
os.environ["NAVER_WRITE_URL_OVERRIDE"] = (BASE / "tests" / "mock_editor.html").as_uri()
os.environ.setdefault("NAVER_SESSION_DIR", tempfile.mkdtemp())
sys.path.insert(0, str(BASE))
spec = importlib.util.spec_from_file_location("naver", BASE / "3_naver_draft.py")
naver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(naver)

result = {}
orig_save = naver.save_draft


def save_and_inspect(fr, page):
    result["order"] = fr.evaluate("""() => [...document.querySelectorAll('.se-components-wrap > .se-component')].map(c =>
        c.classList.contains('se-image') ? 'IMG:' + c.dataset.name : 'TXT:' + c.innerText.trim().slice(0, 25).replace(/\\n/g,' '))""")
    result["title"] = fr.locator(".se-documentTitle").inner_text()
    ok = orig_save(fr, page)
    result["saved"] = fr.evaluate("() => !!window.SAVED")
    result["published"] = fr.evaluate("() => !!window.PUBLISHED")
    return ok


naver.save_draft = save_and_inspect
post_path = Path(sys.argv[1])
naver.run(post_path, slow=0, keep_open=False, headless=True)

post = json.loads(post_path.read_text(encoding="utf-8"))
expected = [b["file"] for b in post["blocks"] if b["type"] == "image"]
got_imgs = [o[4:] for o in result["order"] if o.startswith("IMG:")]
non_empty = [o for o in result["order"] if o != "TXT:"]
alternating = all(a[:3] != b[:3] for a, b in zip(non_empty, non_empty[1:]))
print("제목:", result["title"])
for o in non_empty:
    print("  ", o)
assert got_imgs == expected, (got_imgs, expected)
assert alternating, "text/image 가 번갈아 배치되지 않았어요"
assert result["saved"] and not result["published"]
print(f"PASS: 이미지 {len(got_imgs)}장이 순서대로 문단 사이에 삽입됨, 임시저장 O / 발행 X")
