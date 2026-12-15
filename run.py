"""메인 메뉴: 1~3단계를 골라 실행하거나 한 번에 실행."""
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
PY = sys.executable

MENU = """
==============================================
  현생은 다 뺏어버리겠다 · 반자동 포스팅 생성기
==============================================
  1) 상품/주제 입력        → draft.json
  2) 본문 + 이미지 6~8장   → post.json, images/
  3) 네이버 블로그 임시저장
  4) 전체 실행 (1 → 2 → 3)
  5) 샘플로 1 → 2 테스트 (네이버 업로드 없음)
  6) 네이버 로그인 세션 저장 (최초 1회)
  0) 종료
"""

SAMPLES = ["living", "running", "desk_it", "books"]


def step(script, *args) -> bool:
    r = subprocess.run([PY, str(BASE / script), *args], cwd=BASE)
    return r.returncode == 0


def main():
    while True:
        print(MENU)
        c = input("선택 ▶ ").strip()
        if c == "1":
            step("1_fetch_items.py")
        elif c == "2":
            step("2_generate_post.py")
        elif c == "3":
            step("3_naver_draft.py")
        elif c == "4":
            if step("1_fetch_items.py") and step("2_generate_post.py"):
                if input("미리보기(preview.html) 확인 후 네이버에 임시저장할까요? (y/n) ▶ ").lower() == "y":
                    step("3_naver_draft.py")
        elif c == "5":
            print("  샘플 카테고리: " + ", ".join(f"{i}) {s}" for i, s in enumerate(SAMPLES, 1)))
            v = input("번호 [3] ▶ ").strip() or "3"
            cat = SAMPLES[int(v) - 1] if v.isdigit() and 1 <= int(v) <= 4 else "desk_it"
            step("1_fetch_items.py", "--sample", cat) and step("2_generate_post.py")
        elif c == "6":
            step("3_naver_draft.py", "--login")
        elif c == "0":
            break


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--all":
        ok = step("1_fetch_items.py") and step("2_generate_post.py") and step("3_naver_draft.py")
        sys.exit(0 if ok else 1)
    main()
