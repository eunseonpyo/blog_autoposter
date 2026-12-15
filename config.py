"""프로젝트 전역 설정."""
import os
from pathlib import Path

BLOG_NAME = "현생은 다 뺏어버리겠다"
NAVER_BLOG_ID = "ap490581"
NAVER_BLOG_URL = f"https://blog.naver.com/{NAVER_BLOG_ID}"
# 글쓰기 화면 (SmartEditor ONE). blog.naver.com/{id}?Redirect=Write 도 같은 화면으로 연결됨
NAVER_WRITE_URL = f"https://blog.naver.com/{NAVER_BLOG_ID}?Redirect=Write&"
NAVER_LOGIN_URL = "https://nid.naver.com/nidlogin.login"

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
SAMPLES_DIR = BASE_DIR / "samples"
SESSION_DIR = Path(os.environ.get("NAVER_SESSION_DIR", BASE_DIR / ".naver_session"))  # 네이버 로그인 세션(브라우저 프로필)
LATEST_POINTER = OUTPUT_DIR / "latest.txt"      # 가장 최근 작업 폴더 경로

# 이미지 렌더링용 Chromium 경로 (비워두면 `playwright install chromium` 으로 설치된 기본 브라우저 사용)
CHROMIUM_PATH = os.environ.get("PW_CHROMIUM_PATH") or None
# 네이버 임시저장 시 사용할 브라우저 채널: "chrome" / "msedge" / "" (= Playwright Chromium)
NAVER_BROWSER_CHANNEL = os.environ.get("NAVER_BROWSER_CHANNEL", "chrome")

# 쿠팡 파트너스 Open API (발급 후 환경변수로 넣으면 자동 활성화)
COUPANG_ACCESS_KEY = os.environ.get("COUPANG_ACCESS_KEY", "")
COUPANG_SECRET_KEY = os.environ.get("COUPANG_SECRET_KEY", "")

COUPANG_DISCLOSURE = "이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."

IMAGE_WIDTH = 1080
FONT_STACK = ("'Pretendard','Noto Sans KR','Noto Sans CJK KR','Malgun Gothic',"
              "'Apple SD Gothic Neo','Nanum Gothic',sans-serif")
