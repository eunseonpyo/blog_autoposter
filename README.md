# 현생은 다 뺏어버리겠다 · 반자동 블로그 포스팅 생성기

주제/상품 입력 → **본문 + 서로 다른 이미지 6~8장(PNG)** 생성 → 네이버 블로그 **임시저장**까지 자동화.
발행은 직접 검토 후 수동으로 합니다.

## 🤖 에이전트 모드 (권장): Claude Code 가 조사·작성·임시저장, 나는 승인만

| 단계 | 누가 | 무엇을 |
|---|---|---|
| 주제 추천 | Claude | `/suggest-topics` – 시즌·이슈 조사 후 카테고리별 주제 추천 |
| 상품·링크 수집 | Claude | 쿠팡 파트너스 Open API 검색 (키 없으면 웹 검색 + 파트너스 웹 자동화로 링크 생성) |
| 조사·원고 | Claude | 스펙·구매 후기·불만 포인트 조사 → 출처와 함께 `draft.json` 작성 → 규칙 검사 |
| 이미지·업로드 | Claude | PNG 6~8장 생성 → 네이버 **임시저장**까지만 → `REVIEW.md` 검수 요청 |
| **발행** | **나** | 네이버 임시저장 목록에서 확인·수정 후 '발행' 클릭 |

```bash
cd blog_autoposter
```

```bash
claude
```

Claude Code 안에서:

```
/write-post 에어프라이어 용량별 비교
```

최초 1회만 직접 해야 하는 것:

```bash
python 3_naver_draft.py --login
```

```bash
python agent_cli.py partners-login
```

(두 번째는 쿠팡 파트너스 API 키가 없을 때만 필요합니다.)

쿠팡 파트너스 Open API 키가 있으면 환경변수로 넣어 두세요 (Windows: `setx COUPANG_ACCESS_KEY ...`, macOS: `~/.zshrc` 에 `export`).

### 안전장치
- `CLAUDE.md` Hard Rules: 발행 금지, 대가성 문구 필수, 단점 필수, 경험 날조 금지, 출처 필수, 개인정보 금지, 외부 이미지 금지
- 코드 강제: `core/validate.py` 가 규칙 위반 시 build/upload 를 막고, `3_naver_draft.py` 의 `safe_click` 이 '발행'·'공개' 버튼 클릭을 차단
- **글 종류(`mode`)**: 기본 `research` 는 "구매 후기·스펙 조사 기반 비교 글" 로 쓰고 "직접 써보니" 같은 1인칭 경험 표현은 검사에서 에러가 납니다. 직접 써본 제품은 `/write-post <주제> experience` 로 실행하고 내 사용 메모를 주면 `experience` 모드로 그 메모 범위 안에서 후기체로 씁니다. (써보지 않은 제품을 써본 것처럼 쓰면 독자를 속이는 것이고, 표시광고법상 문제가 될 수 있어서입니다.)
- 상태 확인: `python agent_cli.py status` (created → built → naver_draft_saved → 사람이 발행)

### 권한 프롬프트 줄이기 (선택)
Claude Code 가 `python agent_cli.py ...` 를 실행할 때마다 묻는 게 번거로우면, 본인이 직접 `/permissions` 에서
`Bash(python agent_cli.py:*)` 를 허용 목록에 추가하세요. (발행 동작은 코드에 없으니 이 명령만 허용해도 발행되지 않습니다.)

---

## 수동 모드 (기존)

```
blog_autoposter/
├── CLAUDE.md               # 에이전트 Hard Rules + 파이프라인
├── .claude/commands/       # /write-post, /suggest-topics
├── agent_cli.py            # 에이전트용 비대화형 CLI (search/new/schema/validate/build/upload/status)
├── run.py                  # 메인 메뉴 (1~3단계 선택/전체 실행)
├── 1_fetch_items.py        # 주제·상품 URL(쿠팡 단축링크) → draft.json
├── 2_generate_post.py      # draft.json → 본문 + 이미지 6~8장 → post.json, preview.html
├── 3_naver_draft.py        # post.json → 네이버 글쓰기: 문단 → 사진 → 문단 → 사진 … → '저장'
├── config.py               # 블로그 ID, 경로, 쿠팡 API 키(환경변수), 폰트
├── core/
│   ├── categories.py       # 4개 카테고리(살림/가전, 러닝/홈트, 데스크/IT, 도서·자기계발) 색감·체크리스트·해시태그
│   ├── models.py           # draft.json 구조 (Draft / Item)
│   ├── providers.py        # URL 해석, 메타 수집, 쿠팡 파트너스 Open API(HMAC) 클라이언트
│   ├── writer.py           # 캐주얼 경험자 말투 본문 + blocks 조립
│   ├── utils.py            # 작업 폴더, 개인정보 마스킹
│   ├── validate.py         # Hard Rule 검사 (단점·출처·경험 날조·개인정보·외부 이미지)
│   ├── jobs.py             # 작업 상태(status.json) + 검수 요청서(REVIEW.md)
│   ├── partners_web.py     # API 키 없을 때 파트너스 '링크 만들기' 웹 자동화 (미검증)
│   └── images/
│       ├── svg_art.py      # 직접 그린 SVG: 제품 16종, 카테고리별 사용 장면 4종, 아이콘
│       ├── cards.py        # 카드 7종 HTML (각각 레이아웃·색감 완전히 다름)
│       └── renderer.py     # Playwright 스크린샷 → PNG
├── samples/                # 카테고리별 샘플 draft (가상 상품)
├── tests/                  # 네이버 에디터 모의 페이지 + 흐름 검증 스크립트
└── output/<날짜_주제>/      # draft.json, post.json, preview.html, images/*.png
```

## 설치 (Windows / macOS)

```bash
pip install -r requirements.txt
```

```bash
python -m playwright install chromium
```

## 사용법

```bash
python run.py
```

1. **최초 1회** 메뉴 `6` (또는 `python 3_naver_draft.py --login`): 브라우저가 열리면 네이버에 로그인 → 터미널에서 엔터. 세션은 `.naver_session/` 에 저장됩니다.
2. 메뉴 `5`: 샘플로 글과 이미지를 생성하고 `output/…/preview.html` 로 확인
3. 메뉴 `4`: 실제 글 작성 (입력 → 생성 → 미리보기 확인 → 임시저장)

개별 실행:

```bash
python 1_fetch_items.py --category desk_it --url https://link.coupang.com/a/xxxx --url https://link.coupang.com/a/yyyy
```

```bash
python 2_generate_post.py
```

```bash
python 3_naver_draft.py
```

## 이미지 구성 (글 1편당 6~8장, 전부 새로 그린 PNG)

| 파일 | 디자인 |
|---|---|
| `img_01_thumb.png` | 1080×1080 대각선 그라디언트 배너, 초대형 타이포 + 형광펜 밑줄, 원형 제품 일러스트, 회전 스티커 |
| `img_02_scene.png` | 폴라로이드 프레임 안 카테고리별 SVG 사용 장면(책상/거실/러닝 코스/독서 테이블) |
| `img_03_problem.png` | 다크 모드, 좌우 지그재그 말풍선 + 실패 아이콘 + "실패담" 도장 |
| `img_04_compare.png` | 네이비 헤더 + 2단 스펙 비교표 + 가로 막대 차트(가격, 단일 상품이면 점수) |
| `img_05_pros_cons.png` | 초록/빨강 좌우 분할, 엄지 아이콘, 비추천 대상 다크 스트립 |
| `img_06_checklist.png` | 노란 줄노트 + 마스킹테이프 + 체크박스 + 회전 도장 "한 줄 결론" |
| `img_07_item_a.png`, `img_08_item_b.png` | (상품 2개 이상일 때) 제품별 스펙 시트: 가격 태그, 할인율, 별점, 레이더 차트 |

`post.json` 의 `blocks` 는 `[text, image, text, image, …, text]` 순서이고, 3단계는 이 순서 그대로 입력합니다.

## 본문 규칙
- **단점 필수**: 상품에 `cons` 가 비어 있으면 2단계가 생성을 중단합니다.
- **신상 비공개**: 개인 정보 없이 일반적인 표현만 씁니다. 이메일·전화번호·동/호수는 자동으로 마스킹됩니다.
- **쿠팡 대가성 문구**: 글 맨 앞과 맨 끝에 자동 삽입됩니다 (`draft.json` 의 `"coupang": false` 로 끌 수 있음).
- **해시태그**: 마지막 문단에 최대 15개. (네이버 '태그' 칸은 발행 창에 있어서 임시저장 단계에선 본문에만 넣습니다.)
- 템플릿 문장은 출발점입니다. `draft.json` 에 **직접 써본 내용(장단점, 사용 기간, 구매 계기)** 을 채울수록 글이 좋아지고, 발행 전에 직접 다듬는 것을 권장합니다.

## 쿠팡 파트너스 API 연동
```bash
set COUPANG_ACCESS_KEY=...      # macOS/Linux: export COUPANG_ACCESS_KEY=...
set COUPANG_SECRET_KEY=...
python 1_fetch_items.py --category living --search "로봇청소기"
```
키가 있으면 상품 검색(`search_products`)과 일반 URL → 파트너스 링크 변환(`deeplink`)이 자동으로 활성화됩니다.
키가 없으면 URL에서 공개 메타정보 수집을 시도하고, 실패하면 수동 입력으로 넘어갑니다. 쿠팡은 봇 접근을 자주 차단합니다.

## 네이버 임시저장 관련
- '발행' 버튼은 누르지 않습니다. 상단 **'저장'** 버튼만 누릅니다.
- 이미지는 에디터의 **사진 버튼 → 파일 선택창**에 실제 PNG 파일을 넣는 방식입니다.
- 네이버 에디터 화면 구조가 바뀌면 `3_naver_draft.py` 상단의 `SEL` 셀렉터만 수정하면 됩니다. 실패 시 `output/…/naver_debug_*.png` 스크린샷이 남고, 브라우저는 열린 채로 유지되니 직접 '저장'을 눌러도 됩니다.
- 기본은 설치된 Chrome(`NAVER_BROWSER_CHANNEL=chrome`)을 사용합니다. 없으면 Playwright Chromium으로 대체됩니다.
- 모의 에디터로 흐름 테스트: `python tests/test_mock_flow.py output/<작업폴더>/post.json`
- 에이전트 파이프라인 전체 테스트: `python tests/test_agent_flow.py`
