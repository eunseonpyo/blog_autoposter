---
description: 주제 하나로 조사→원고→이미지→네이버 임시저장까지 (발행은 사람이)
argument-hint: <주제 또는 키워드> [카테고리: living|running|desk_it|books] [experience]
---
주제: $ARGUMENTS

CLAUDE.md 의 Hard Rules 를 지키면서 아래를 끝까지 진행해 줘. 각 단계의 JSON 결과를 보고 다음으로 넘어가고, 실패하면 원인을 고쳐 재시도해.

1. **카테고리 결정**: 인자에 없으면 주제로 판단 (living/running/desk_it/books). 인자에 `experience` 가 있으면 mode=experience 이고, 사용자에게 my_notes(직접 사용 메모)를 받기 전에는 진행하지 마.
2. **후보 수집**: `python agent_cli.py search "<핵심 키워드>" --limit 10 --job output/_candidates`
   - exit 2(API 키 없음)면: WebSearch 로 이 주제의 인기/추천 상품 3~4개와 쿠팡 상품 URL 을 찾고, 링크는 `python agent_cli.py partners-link <URL...>` 로 만든다. 이것도 실패하면 affiliate_url 을 비워 두고 REVIEW 에서 사용자에게 링크를 요청한다.
3. **상품 선정**: 가격대·용도가 겹치지 않게 3~4개. 선정 이유를 한 줄씩 메모.
4. **작업 생성**: `python agent_cli.py new --category <cat> --topic "<주제>" --keyword "<썸네일 문구>" --mode research [--candidates output/_candidates/candidates.json --pick ...]`
5. **조사**: 상품마다 WebSearch/WebFetch 로 (a) 제조사·판매처 스펙 (b) 리뷰 글·구매 후기에서 반복되는 장점·불만 (c) 현재가 를 확인. 근거 URL 을 `source_urls`/`sources` 에 기록. 확인 못 한 수치는 쓰지 않는다.
6. **원고 작성**: `python agent_cli.py schema` 규격대로 draft.json 을 채운다 (specs 키 통일, cons 필수, scores 1~5, pain_points 3개, checklist 5개, verdict 조건부 결론). sections 는 조사 내용이 드러나게 직접 작성. 대가성 문구·링크 목록·해시태그는 쓰지 않는다(자동).
7. **검사**: `python agent_cli.py validate` → errors 가 0이 될 때까지 수정.
8. **빌드**: `python agent_cli.py build` → 이미지 3장 이상을 Read 로 열어 글자 잘림·겹침 확인, 문제 있으면 draft 문구를 줄여 재빌드.
9. **임시저장**: `python agent_cli.py upload` → exit 3 이면 사용자에게 `python 3_naver_draft.py --login` 을 요청하고 멈춘다.
10. **검수 요청**: REVIEW.md 내용을 요약해서 보여주고, "네이버 임시저장 목록에서 확인 후 직접 발행해 주세요"로 끝낸다. 절대 발행하지 않는다.
