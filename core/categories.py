"""4개 카테고리별 기본값: 색감, 기본 스펙 항목, 공감 포인트, 체크리스트, 해시태그, 아이콘."""

CATEGORIES = {
    "living": {
        "label": "살림/가전",
        "accent": "#13a38b", "accent2": "#7fe0c8", "ink": "#0b3d36", "soft": "#e6f7f3",
        "scene": "living",
        "default_icon": "robot_vacuum",
        "icons": ["robot_vacuum", "air_purifier", "humidifier", "airfryer", "box"],
        "spec_keys": ["가격", "소비전력", "소음", "크기", "관리 난이도"],
        "preset_topics": ["로봇청소기 입문용 비교", "원룸 공기청정기 고르기", "가습기 세척 편한 모델", "에어프라이어 용량별 비교"],
        "pain_points": [
            ("광고만 보고 샀다가 소음 때문에 밤에 못 켬", "noise"),
            ("필터·소모품 값이 본체 값보다 더 나감", "money"),
            ("세척이 귀찮아서 결국 베란다행", "trash"),
        ],
        "checklist": ["우리 집 평수/공간에 맞는 용량인가", "소모품(필터 등) 1년 유지비 계산해봤나",
                      "세척·관리 동선이 현실적인가", "밤에 켤 수 있는 소음 수준인가", "AS 센터 접근성은 괜찮은가"],
        "hashtags": ["살림템", "가전추천", "내돈내산", "살림꿀팁", "자취템"],
    },
    "running": {
        "label": "러닝/홈트",
        "accent": "#ff6b35", "accent2": "#ffc15e", "ink": "#3a1608", "soft": "#fff1e8",
        "scene": "running",
        "default_icon": "running_shoes",
        "icons": ["running_shoes", "smartwatch", "yoga_mat", "dumbbell", "box"],
        "spec_keys": ["가격", "무게", "쿠션/강도", "용도", "내구성"],
        "preset_topics": ["입문 러닝화 2종 비교", "러닝워치 가성비 모델", "홈트 매트 두께별 비교", "가변 덤벨 후기"],
        "pain_points": [
            ("멋만 보고 샀다가 3km 만에 발바닥 불남", "pain"),
            ("기능 많은 비싼 모델, 정작 쓰는 건 2개", "money"),
            ("층간소음 때문에 홈트를 못 하게 됨", "noise"),
        ],
        "checklist": ["내 운동 빈도/거리에 맞는 스펙인가", "직접 착용·사이즈 확인 가능했나",
                      "층간소음·보관 공간은 괜찮은가", "꼭 필요한 기능만 골랐나", "교체 주기와 비용을 알고 있나"],
        "hashtags": ["러닝", "홈트", "러닝화추천", "운동기록", "오운완"],
    },
    "desk_it": {
        "label": "데스크/IT",
        "accent": "#5b5bf0", "accent2": "#a5a6ff", "ink": "#16164a", "soft": "#eeeefe",
        "scene": "desk",
        "default_icon": "monitor_arm",
        "icons": ["monitor_arm", "monitor", "keyboard", "laptop_stand", "box"],
        "spec_keys": ["가격", "호환", "하중/크기", "설치 방식", "무게"],
        "preset_topics": ["재택 책상 모니터암 2종 비교", "기계식 키보드 입문 추천", "노트북 거치대 비교", "데스크 셋업 가성비 템"],
        "pain_points": [
            ("책상 상판 두께 확인 안 해서 설치 실패", "fail"),
            ("싼 거 샀더니 모니터가 슬금슬금 처짐", "down"),
            ("선 정리 안 돼서 셋업이 더 지저분해짐", "mess"),
        ],
        "checklist": ["책상 상판 두께·재질 확인했나", "모니터 무게/VESA 규격이 맞나",
                      "선 정리 구조가 있나", "내 작업 자세에 맞는 높이 조절 범위인가", "흔들림/처짐 후기 확인했나"],
        "hashtags": ["데스크셋업", "재택근무", "IT리뷰", "책상꾸미기", "모니터암"],
    },
    "books": {
        "label": "도서·자기계발",
        "accent": "#9a6b3f", "accent2": "#e2c08d", "ink": "#3b2614", "soft": "#f8f0e3",
        "scene": "books",
        "default_icon": "book",
        "icons": ["book", "planner", "ereader", "box"],
        "spec_keys": ["가격", "분량", "난이도", "추천 대상", "실천 포인트"],
        "preset_topics": ["습관 만들기 책 2권 비교", "직장인 자기계발서 추천", "전자책 리더기 후기", "6개월 플래너 사용기"],
        "pain_points": [
            ("베스트셀러라 샀는데 30쪽에서 멈춤", "stop"),
            ("읽을 땐 끄덕였는데 남는 게 없음", "empty"),
            ("플래너 1월만 빽빽, 2월부터 백지", "blank"),
        ],
        "checklist": ["지금 내 고민과 직접 연결되는 책인가", "목차·미리보기로 문체를 확인했나",
                      "읽고 바로 해볼 실천 1개가 있나", "끝까지 읽을 분량인가", "전자책/종이책 중 나에게 맞는 형태인가"],
        "hashtags": ["책추천", "자기계발", "독서기록", "책스타그램", "직장인자기계발"],
    },
}

CATEGORY_ORDER = ["living", "running", "desk_it", "books"]


def get_category(key: str) -> dict:
    return CATEGORIES.get(key, CATEGORIES["desk_it"])
