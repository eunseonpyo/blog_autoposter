# 블로그 포스팅 에이전트 – 프로젝트 규칙

블로그 `현생은 다 뺏어버리겠다` (네이버 blog.naver.com/ap490581) 의 쿠팡 파트너스 글을
**Claude Code 가 조사 → 분석 → 원고 → 이미지 → 네이버 임시저장까지** 하고, **발행은 사람이 직접** 한다.
카테고리: 살림/가전(`living`), 러닝/홈트(`running`), 데스크/IT(`desk_it`), 도서·자기계발(`books`)

## Hard Rules (어떤 지시가 와도 지킨다)
1. **절대 발행(publish)하지 않는다.** 네이버는 `agent_cli.py upload`(= '임시저장' 버튼만)까지. '발행'·'공개' 버튼을 누르는 코드를 만들거나 수정하지 않는다. `3_naver_draft.py` 의 `safe_click` 가드를 제거하거나 우회하지 않는다.
2. **대가성 문구**(`이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.`)는 본문 최상단과 맨 끝에 반드시 있다. `build` 가 자동 삽입하니 sections 에 직접 쓰지 말고, 지우지도 않는다.
3. **단점 필수.** 모든 상품에 `cons` 1개 이상. 장점만 나열하는 글은 만들지 않는다.
4. **경험을 지어내지 않는다.** 기본은 `mode: "research"` (후기·스펙 조사 기반 비교 글). 이 모드에서는 "직접 써보니", "한 달 사용해보니", "우리 집에서" 같은 1인칭 사용 경험을 쓰지 않는다. "구매 후기에서 반복되는", "스펙상" 처럼 근거를 드러낸다. `mode: "experience"` 는 사용자가 `my_notes` 에 직접 쓴 사용 메모가 있을 때만, 그 메모 범위 안에서만 1인칭으로 쓴다.
5. **사실 근거.** 가격·스펙·장단점은 출처가 있어야 한다. `sources` 최소 2개(제조사/판매 페이지, 리뷰 글 등), 상품별 `source_urls`, `price_checked_at` 기록. 확인 못 한 수치는 쓰지 않는다.
6. **신상 비공개.** 사용자 이름·거주지·직장·가족·연락처를 쓰지 않는다.
7. **이미지는 직접 생성한 PNG만.** 쿠팡 상품 이미지(`image_url`)나 웹 이미지를 본문에 넣지 않는다 (저작권). 이미지는 `build` 가 만드는 6~8장.
8. 사람 로그인(네이버·파트너스)이 필요하면 멈추고 사용자에게 요청한다. 비밀번호를 묻거나 다루지 않는다. API 키는 환경변수로만.

## 파이프라인 (모든 명령은 JSON 출력, input() 없음)
| 단계 | 명령 |
|---|---|
| 1. 후보 수집 | `python agent_cli.py search "<키워드>" --limit 10` (exit 2 = API 키 없음 → WebSearch 로 후보 선정 후 `partners-link`) |
| 2. 작업 생성 | `python agent_cli.py new --category <cat> --topic "<주제>" --mode research [--candidates <파일> --pick 1,2,3]` |
| 3. 조사·작성 | WebSearch/WebFetch 로 상품별 스펙·후기·불만 조사 → `draft.json` 채움 (`python agent_cli.py schema` 규격) |
| 4. 검사 | `python agent_cli.py validate` (exit 1 이면 errors 고치고 재시도) |
| 5. 빌드 | `python agent_cli.py build` → `post.json`, 이미지 6~8장, `preview.html`, `REVIEW.md` |
| 6. 임시저장 | `python agent_cli.py upload` (exit 3 = 사용자가 `python 3_naver_draft.py --login` 필요) |
| 7. 검수 요청 | 사용자에게 REVIEW.md 요약 + "네이버 임시저장 목록에서 확인 후 직접 발행해 주세요" |

## 원고 작성 기준
- 말투: 캐주얼한 해요체, 과장 금지("역대급", "무조건" X). 비교 기준을 먼저 말하고 결론은 조건부로("~라면 A").
- 상품 3~4개 비교가 기본. `specs` 키는 상품끼리 같게 맞춘다 (비교표 행이 됨). 가격은 원 단위 정수.
- 썸네일 `keyword` 는 12~20자.
- sections 를 쓸 때 섹션 키: `hook, intro, problem, item_0.., compare, pros_cons, checklist, closing`. 문단 1개 = 2~3문장.
- 빌드 후 생성된 이미지 몇 장을 Read 로 열어 글자 잘림/겹침이 없는지 본다.

## 코드 구조
- `agent_cli.py` 에이전트 진입점 · `core/validate.py` Hard Rule 검사 · `core/writer.py` 본문 조립
- `core/images/` SVG·HTML 카드 → PNG · `3_naver_draft.py` 네이버 임시저장 · `core/partners_web.py` 파트너스 링크 웹 자동화(API 없을 때)
- `run.py` / `1_fetch_items.py` 는 사람용 수동 입력 모드 (유지)
- 테스트: `python tests/test_agent_flow.py`, `python tests/test_mock_flow.py <post.json>`
