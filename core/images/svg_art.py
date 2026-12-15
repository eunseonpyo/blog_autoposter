"""직접 그린 SVG 일러스트 모음 (외부 이미지 사용 없음).

product_svg(kind, accent)  : 제품 도식 (viewBox 0 0 200 200)
scene_svg(scene, accent, product_kind) : 사용 장면 일러스트 (viewBox 0 0 960 540)
small icons                : 문제 카드/체크리스트용 아이콘
"""


def _svg(inner: str, vb: str = "0 0 200 200", w="100%", h="100%") -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">{inner}</svg>'


# ─────────────────────────── 제품 도식 ───────────────────────────
def _monitor_arm(a):
    return f'''
    <rect x="18" y="168" width="70" height="10" rx="3" fill="#8a8fa3"/>
    <rect x="44" y="150" width="14" height="22" rx="3" fill="#5c6175"/>
    <rect x="46" y="60" width="10" height="96" rx="5" fill="#cfd3df"/>
    <g transform="rotate(-18 51 70)"><rect x="50" y="64" width="78" height="12" rx="6" fill="{a}"/></g>
    <circle cx="51" cy="68" r="9" fill="#5c6175"/>
    <circle cx="124" cy="44" r="8" fill="#5c6175"/>
    <rect x="118" y="38" width="14" height="10" fill="#5c6175"/>
    <rect x="128" y="10" width="64" height="100" rx="6" fill="#23263a" transform="skewY(4)"/>
    <rect x="134" y="18" width="52" height="84" rx="3" fill="#3f4ad8" opacity=".85" transform="skewY(4)"/>
    <path d="M140 40 l18 -8 l20 14" stroke="#fff" stroke-width="3" fill="none" opacity=".6" transform="skewY(4)"/>'''


def _monitor(a):
    return f'''
    <rect x="20" y="30" width="160" height="104" rx="8" fill="#23263a"/>
    <rect x="28" y="38" width="144" height="86" rx="4" fill="{a}"/>
    <circle cx="70" cy="70" r="16" fill="#fff" opacity=".35"/>
    <rect x="96" y="60" width="60" height="8" rx="4" fill="#fff" opacity=".6"/>
    <rect x="96" y="76" width="40" height="8" rx="4" fill="#fff" opacity=".4"/>
    <rect x="92" y="134" width="16" height="26" fill="#8a8fa3"/>
    <rect x="58" y="158" width="84" height="10" rx="5" fill="#5c6175"/>'''


def _keyboard(a):
    keys = "".join(
        f'<rect x="{26 + c * 15}" y="{82 + r * 15}" width="12" height="12" rx="2.5" fill="{"#ffffff" if (r + c) % 5 else a}"/>'
        for r in range(3) for c in range(10))
    return f'''
    <rect x="14" y="70" width="172" height="72" rx="10" fill="#2b2e42"/>
    {keys}
    <rect x="56" y="127" width="88" height="10" rx="3" fill="#ffffff"/>'''


def _laptop_stand(a):
    return f'''
    <path d="M40 160 L100 70 L160 160" stroke="#8a8fa3" stroke-width="10" fill="none" stroke-linecap="round"/>
    <rect x="34" y="154" width="132" height="10" rx="5" fill="#5c6175"/>
    <g transform="rotate(-28 100 80)">
      <rect x="40" y="70" width="120" height="10" rx="4" fill="#cfd3df"/>
      <rect x="44" y="0" width="112" height="72" rx="6" fill="#23263a"/>
      <rect x="50" y="6" width="100" height="60" rx="3" fill="{a}"/>
    </g>'''


def _robot_vacuum(a):
    return f'''
    <ellipse cx="100" cy="150" rx="78" ry="14" fill="#000" opacity=".08"/>
    <circle cx="100" cy="100" r="76" fill="#f4f6f8" stroke="#c9d1d9" stroke-width="4"/>
    <circle cx="100" cy="100" r="58" fill="#ffffff" stroke="#e2e8ee" stroke-width="3"/>
    <circle cx="100" cy="64" r="16" fill="#2b2e42"/>
    <circle cx="100" cy="64" r="7" fill="{a}"/>
    <rect x="70" y="112" width="60" height="8" rx="4" fill="{a}"/>
    <path d="M30 70 A76 76 0 0 1 60 34" stroke="{a}" stroke-width="6" fill="none" stroke-linecap="round"/>'''


def _air_purifier(a):
    grill = "".join(f'<rect x="62" y="{70 + i * 12}" width="76" height="5" rx="2.5" fill="#c9d1d9"/>' for i in range(7))
    return f'''
    <ellipse cx="100" cy="186" rx="52" ry="8" fill="#000" opacity=".08"/>
    <rect x="50" y="20" width="100" height="164" rx="22" fill="#ffffff" stroke="#d6dde4" stroke-width="4"/>
    <rect x="70" y="34" width="60" height="18" rx="9" fill="{a}"/>
    <circle cx="80" cy="43" r="4" fill="#fff"/>
    {grill}
    <path d="M60 14 q10 -10 20 0 q10 10 20 0 q10 -10 20 0" stroke="{a}" stroke-width="3" fill="none" opacity=".7"/>'''


def _humidifier(a):
    return f'''
    <path d="M60 60 Q60 30 100 30 Q140 30 140 60 L150 170 Q150 182 138 182 L62 182 Q50 182 50 170 Z" fill="#ffffff" stroke="#d6dde4" stroke-width="4"/>
    <path d="M58 110 L142 110 L148 170 Q148 178 138 178 L62 178 Q52 178 52 170 Z" fill="{a}" opacity=".35"/>
    <circle cx="100" cy="140" r="10" fill="{a}"/>
    <path d="M88 26 q-8 -12 0 -22 M100 24 q-8 -12 0 -22 M112 26 q-8 -12 0 -22" stroke="#9fb3c8" stroke-width="3" fill="none" stroke-linecap="round"/>'''


def _airfryer(a):
    return f'''
    <rect x="40" y="30" width="120" height="150" rx="34" fill="#2b2e42"/>
    <rect x="52" y="44" width="96" height="40" rx="12" fill="#3d4159"/>
    <circle cx="100" cy="64" r="12" fill="{a}"/>
    <rect x="52" y="96" width="96" height="70" rx="14" fill="#3d4159"/>
    <rect x="80" y="118" width="40" height="12" rx="6" fill="{a}"/>'''


def _running_shoes(a):
    return f'''
    <ellipse cx="100" cy="166" rx="84" ry="8" fill="#000" opacity=".08"/>
    <path d="M18 150 Q16 120 40 112 L80 96 Q96 70 118 76 L132 84 Q150 108 178 118 Q192 124 190 144 L188 152 Z" fill="{a}"/>
    <path d="M16 148 L190 148 Q192 162 176 164 L30 164 Q14 162 16 148 Z" fill="#ffffff" stroke="#d6dde4" stroke-width="3"/>
    <path d="M86 98 L98 120 M98 90 L112 112 M110 84 L124 104" stroke="#fff" stroke-width="5" stroke-linecap="round"/>
    <path d="M140 116 Q160 122 176 130" stroke="#fff" stroke-width="4" fill="none" opacity=".7"/>
    <path d="M40 130 L70 130" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".6"/>'''


def _smartwatch(a):
    return f'''
    <rect x="72" y="8" width="56" height="58" rx="12" fill="#3d4159"/>
    <rect x="72" y="134" width="56" height="58" rx="12" fill="#3d4159"/>
    <rect x="52" y="50" width="96" height="100" rx="26" fill="#23263a"/>
    <rect x="60" y="58" width="80" height="84" rx="20" fill="#0f1120"/>
    <path d="M70 100 L84 100 L90 86 L98 116 L106 92 L112 100 L130 100" stroke="{a}" stroke-width="4" fill="none" stroke-linejoin="round"/>
    <rect x="148" y="84" width="8" height="20" rx="3" fill="#5c6175"/>'''


def _yoga_mat(a):
    return f'''
    <rect x="20" y="118" width="150" height="40" rx="6" fill="{a}" opacity=".85"/>
    <ellipse cx="170" cy="118" rx="22" ry="40" fill="{a}"/>
    <ellipse cx="170" cy="118" rx="14" ry="28" fill="#ffffff" opacity=".35"/>
    <ellipse cx="170" cy="118" rx="6" ry="14" fill="#ffffff" opacity=".6"/>
    <rect x="20" y="78" width="150" height="80" rx="6" fill="{a}" opacity=".55"/>
    <path d="M30 98 L160 98 M30 118 L160 118 M30 138 L160 138" stroke="#fff" stroke-width="2" opacity=".5"/>'''


def _dumbbell(a):
    return f'''
    <rect x="56" y="92" width="88" height="16" rx="8" fill="#8a8fa3"/>
    <rect x="30" y="56" width="26" height="88" rx="8" fill="#2b2e42"/>
    <rect x="144" y="56" width="26" height="88" rx="8" fill="#2b2e42"/>
    <rect x="14" y="70" width="18" height="60" rx="6" fill="{a}"/>
    <rect x="168" y="70" width="18" height="60" rx="6" fill="{a}"/>'''


def _book(a):
    return f'''
    <path d="M100 46 Q70 30 24 36 L24 164 Q70 158 100 174 Z" fill="#fffaf0" stroke="#d8c7a7" stroke-width="3"/>
    <path d="M100 46 Q130 30 176 36 L176 164 Q130 158 100 174 Z" fill="#fffaf0" stroke="#d8c7a7" stroke-width="3"/>
    <path d="M100 46 L100 174" stroke="#c4ad85" stroke-width="3"/>
    <path d="M38 64 Q66 60 88 70 M38 84 Q66 80 88 90 M38 104 Q66 100 88 110" stroke="#c4ad85" stroke-width="3" fill="none"/>
    <path d="M112 70 Q134 60 162 64 M112 90 Q134 80 162 84" stroke="#c4ad85" stroke-width="3" fill="none"/>
    <path d="M146 30 L146 76 L156 66 L166 76 L166 30" fill="{a}"/>'''


def _planner(a):
    rings = "".join(f'<circle cx="{50 + i * 25}" cy="34" r="6" fill="#fff" stroke="#8a8fa3" stroke-width="3"/>' for i in range(5))
    lines = "".join(f'<rect x="48" y="{70 + i * 18}" width="{100 - (i % 3) * 18}" height="6" rx="3" fill="#d8c7a7"/>' for i in range(5))
    return f'''
    <rect x="34" y="30" width="132" height="150" rx="10" fill="{a}"/>
    <rect x="42" y="38" width="120" height="136" rx="6" fill="#fffaf0"/>
    {rings}{lines}
    <path d="M128 140 l8 8 l16 -18" stroke="{a}" stroke-width="5" fill="none" stroke-linecap="round"/>'''


def _ereader(a):
    lines = "".join(f'<rect x="62" y="{52 + i * 14}" width="{76 - (i % 4) * 10}" height="5" rx="2.5" fill="#9aa0a6"/>' for i in range(7))
    return f'''
    <rect x="46" y="20" width="108" height="160" rx="14" fill="#2b2e42"/>
    <rect x="54" y="32" width="92" height="126" rx="4" fill="#eef0e8"/>
    {lines}
    <rect x="86" y="164" width="28" height="6" rx="3" fill="{a}"/>'''


def _box(a):
    return f'''
    <path d="M100 26 L170 60 L170 140 L100 176 L30 140 L30 60 Z" fill="#f1e6d2" stroke="#c4ad85" stroke-width="3"/>
    <path d="M30 60 L100 96 L170 60 M100 96 L100 176" stroke="#c4ad85" stroke-width="3" fill="none"/>
    <path d="M64 43 L134 78 L134 104" stroke="{a}" stroke-width="10" fill="none"/>'''


_PRODUCTS = {
    "monitor_arm": _monitor_arm, "monitor": _monitor, "keyboard": _keyboard, "laptop_stand": _laptop_stand,
    "robot_vacuum": _robot_vacuum, "air_purifier": _air_purifier, "humidifier": _humidifier, "airfryer": _airfryer,
    "running_shoes": _running_shoes, "smartwatch": _smartwatch, "yoga_mat": _yoga_mat, "dumbbell": _dumbbell,
    "book": _book, "planner": _planner, "ereader": _ereader, "box": _box,
}
PRODUCT_KINDS = list(_PRODUCTS)


def product_svg(kind: str, accent: str, w="100%", h="100%") -> str:
    fn = _PRODUCTS.get(kind, _box)
    return _svg(fn(accent), w=w, h=h)


def product_group(kind: str, accent: str, x: float, y: float, size: float) -> str:
    """다른 SVG 안에 끼워 넣을 수 있는 <g> 형태."""
    fn = _PRODUCTS.get(kind, _box)
    s = size / 200
    return f'<g transform="translate({x} {y}) scale({s})">{fn(accent)}</g>'


# ─────────────────────────── 사용 장면 일러스트 ───────────────────────────
def _scene_desk(a, a2, kind):
    return f'''
    <defs><linearGradient id="wall" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f3f1ff"/><stop offset="1" stop-color="#e4e2fb"/></linearGradient></defs>
    <rect width="960" height="540" fill="url(#wall)"/>
    <rect x="640" y="50" width="240" height="190" rx="10" fill="#cfe8ff" stroke="#fff" stroke-width="12"/>
    <path d="M640 200 Q700 150 760 190 T880 170 L880 240 L640 240 Z" fill="#a9d6a0" opacity=".8"/>
    <circle cx="830" cy="100" r="26" fill="#ffd86b"/>
    <rect x="60" y="70" width="150" height="110" rx="8" fill="#fff" stroke="#d9d7f2" stroke-width="4"/>
    <path d="M80 150 L115 110 L140 135 L160 115 L190 150 Z" fill="{a2}"/>
    <rect x="0" y="380" width="960" height="26" fill="#c79a6b"/>
    <rect x="0" y="406" width="960" height="134" fill="#d9b48a"/>
    <rect x="70" y="406" width="20" height="134" fill="#a87b4f"/>
    <rect x="870" y="406" width="20" height="134" fill="#a87b4f"/>
    {product_group(kind, a, 300, 140, 250) if kind in ("monitor_arm", "monitor", "laptop_stand") else product_group("monitor_arm", a, 300, 140, 250)}
    {product_group(kind, a, 460, 262, 170) if kind == "keyboard" else product_group("keyboard", "#8a8fa3", 470, 275, 150)}
    <rect x="660" y="330" width="44" height="52" rx="8" fill="#fff" stroke="#d9d7f2" stroke-width="4"/>
    <path d="M704 344 q18 0 18 14 q0 14 -18 14" stroke="#d9d7f2" stroke-width="5" fill="none"/>
    <path d="M672 318 q-6 -12 0 -22 M688 318 q-6 -12 0 -22" stroke="#b8b5d8" stroke-width="4" fill="none" stroke-linecap="round"/>
    <rect x="790" y="320" width="56" height="62" rx="8" fill="{a}"/>
    <path d="M818 322 Q790 270 810 240 Q822 280 818 322 Q840 260 870 250 Q850 290 818 322" fill="#5fbf73"/>
    <path d="M110 380 L150 250 L230 230" stroke="#4b4e66" stroke-width="8" fill="none" stroke-linecap="round"/>
    <path d="M206 214 L262 236 L246 262 Z" fill="#4b4e66"/>
    <polygon points="246,262 262,236 360,380 190,380" fill="#fff6c9" opacity=".45"/>'''


def _scene_living(a, a2, kind):
    main = kind if kind in ("robot_vacuum", "air_purifier", "humidifier", "airfryer") else "robot_vacuum"
    if main == "robot_vacuum":
        hero = f'''<path d="M200 470 Q340 400 470 450 T760 430" stroke="{a}" stroke-width="5" stroke-dasharray="4 16" fill="none" stroke-linecap="round"/>
        {product_group(main, a, 420, 360, 150)}'''
    else:
        hero = product_group(main, a, 640, 210, 230)
    return f'''
    <rect width="960" height="540" fill="#fdf8ef"/>
    <rect x="0" y="380" width="960" height="160" fill="#efe3cf"/>
    <path d="M0 380 L960 380" stroke="#e2d2b6" stroke-width="6"/>
    <rect x="80" y="60" width="210" height="230" rx="12" fill="#dff3ff" stroke="#fff" stroke-width="12"/>
    <path d="M185 60 L185 290 M80 175 L290 175" stroke="#fff" stroke-width="8"/>
    <circle cx="245" cy="110" r="24" fill="#ffd86b"/>
    <rect x="60" y="250" width="40" height="0"/>
    <rect x="70" y="270" width="380" height="110" rx="30" fill="{a2}"/>
    <rect x="90" y="230" width="340" height="80" rx="30" fill="{a}" opacity=".8"/>
    <rect x="90" y="360" width="16" height="30" fill="#8a6d4b"/><rect x="414" y="360" width="16" height="30" fill="#8a6d4b"/>
    <rect x="130" y="252" width="80" height="50" rx="14" fill="#fff" opacity=".7"/>
    <rect x="840" y="300" width="60" height="80" rx="10" fill="#c98b5e"/>
    <path d="M870 300 Q830 220 860 170 Q876 240 870 300 Q900 210 940 200 Q910 260 870 300" fill="#5fbf73"/>
    <circle cx="560" cy="120" r="40" fill="#fff" stroke="#e2d2b6" stroke-width="6"/>
    <path d="M560 95 L560 120 L578 132" stroke="#8a6d4b" stroke-width="5" fill="none" stroke-linecap="round"/>
    {hero}'''


def _scene_running(a, a2, kind):
    return f'''
    <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffd3a8"/><stop offset=".6" stop-color="#ffe9d1"/><stop offset="1" stop-color="#fff6ea"/></linearGradient></defs>
    <rect width="960" height="540" fill="url(#sky)"/>
    <circle cx="760" cy="150" r="70" fill="{a2}" opacity=".9"/>
    <path d="M0 330 Q160 240 320 310 T640 290 T960 300 L960 540 L0 540 Z" fill="#f3b27a" opacity=".55"/>
    <path d="M0 370 Q200 310 420 360 T960 350 L960 540 L0 540 Z" fill="#9fcf8a"/>
    <path d="M380 540 L520 360 L560 360 L700 540 Z" fill="#6b6f86"/>
    <path d="M540 380 L540 400 M540 430 L540 460 M540 490 L540 530" stroke="#fff" stroke-width="6"/>
    <g transform="translate(250 170)">
      <circle cx="60" cy="20" r="22" fill="#3a1608"/>
      <path d="M58 44 L48 120" stroke="{a}" stroke-width="30" stroke-linecap="round"/>
      <path d="M52 64 L10 92 L-10 80" stroke="#3a1608" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M56 62 L96 84 L118 60" stroke="#3a1608" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M48 120 L90 160 L76 214" stroke="#2b2e42" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M48 120 L20 170 L-26 180" stroke="#2b2e42" stroke-width="14" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    </g>
    {product_group("running_shoes", a, 296, 352, 90)}
    <path d="M120 250 L190 250 M90 280 L170 280 M130 310 L200 310" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".9"/>
    <g transform="translate(700 300)"><circle r="78" fill="#fff" opacity=".85"/>{product_group(kind, a, -60, -60, 120)}</g>
    <path d="M820 470 L820 400 L870 415 L820 430" fill="{a}" stroke="#3a1608" stroke-width="3"/>'''


def _scene_books(a, a2, kind):
    return f'''
    <rect width="960" height="540" fill="#f6efe2"/>
    <rect x="40" y="40" width="300" height="220" rx="10" fill="#fff" opacity=".6"/>
    <rect x="60" y="70" width="34" height="170" fill="#c0826b"/><rect x="98" y="90" width="28" height="150" fill="#7f9c8a"/>
    <rect x="130" y="60" width="38" height="180" fill="{a}"/><rect x="172" y="100" width="26" height="140" fill="#e2c08d"/>
    <rect x="202" y="80" width="32" height="160" fill="#6c7fa8"/><rect x="238" y="110" width="40" height="130" fill="#d9a441" transform="rotate(8 258 175)"/>
    <rect x="40" y="240" width="300" height="14" fill="#b58a5c"/>
    <rect x="0" y="360" width="960" height="180" fill="#c89f74"/>
    <rect x="0" y="352" width="960" height="14" fill="#b08458"/>
    {product_group(kind if kind in ("book", "planner", "ereader") else "book", a, 360, 190, 260)}
    <g transform="translate(680 300)">
      <rect x="0" y="0" width="90" height="80" rx="10" fill="#fff"/>
      <path d="M90 16 q30 0 30 24 q0 24 -30 24" stroke="#fff" stroke-width="10" fill="none"/>
      <rect x="8" y="8" width="74" height="18" rx="6" fill="#7b4a2a"/>
      <path d="M24 -10 q-10 -20 0 -40 M46 -10 q-10 -20 0 -40 M68 -10 q-10 -20 0 -40" stroke="#bfa98a" stroke-width="5" fill="none" stroke-linecap="round"/>
    </g>
    <g transform="translate(140 400) rotate(-6)">
      <rect width="110" height="90" fill="#ffe680"/><rect x="14" y="20" width="80" height="6" fill="#d9b84a"/>
      <rect x="14" y="38" width="60" height="6" fill="#d9b84a"/></g>
    <g transform="translate(830 410) rotate(8)"><circle r="28" fill="none" stroke="#3b2614" stroke-width="6"/>
      <circle cx="70" r="28" fill="none" stroke="#3b2614" stroke-width="6"/><path d="M28 0 L42 0" stroke="#3b2614" stroke-width="6"/></g>
    <rect x="600" y="80" width="10" height="200" fill="#3b2614"/>
    <path d="M560 80 L650 80 L630 30 L580 30 Z" fill="{a2}"/>
    <polygon points="575,80 635,80 700,300 500,300" fill="#fff3c4" opacity=".4"/>'''


_SCENES = {"desk": _scene_desk, "living": _scene_living, "running": _scene_running, "books": _scene_books}


def scene_svg(scene: str, accent: str, accent2: str, product_kind: str) -> str:
    fn = _SCENES.get(scene, _scene_desk)
    return _svg(fn(accent, accent2, product_kind), vb="0 0 960 540")


# ─────────────────────────── 작은 아이콘 ───────────────────────────
def icon_svg(name: str, color: str = "#ff5a5f", size: int = 72) -> str:
    c = color
    shapes = {
        "noise": f'<path d="M20 40 L34 40 L52 24 L52 76 L34 60 L20 60 Z" fill="{c}"/><path d="M64 34 q10 16 0 32 M74 26 q18 24 0 48" stroke="{c}" stroke-width="6" fill="none" stroke-linecap="round"/>',
        "money": f'<circle cx="50" cy="50" r="32" fill="none" stroke="{c}" stroke-width="7"/><path d="M36 36 L44 64 L50 44 L56 64 L64 36 M32 48 L68 48" stroke="{c}" stroke-width="5" fill="none" stroke-linejoin="round"/>',
        "trash": f'<rect x="28" y="32" width="44" height="50" rx="6" fill="none" stroke="{c}" stroke-width="7"/><path d="M20 30 L80 30 M42 20 L58 20 M42 44 L42 70 M58 44 L58 70" stroke="{c}" stroke-width="7" stroke-linecap="round"/>',
        "pain": f'<path d="M50 14 L60 40 L88 40 L64 56 L74 84 L50 66 L26 84 L36 56 L12 40 L40 40 Z" fill="{c}"/>',
        "fail": f'<circle cx="50" cy="50" r="34" fill="none" stroke="{c}" stroke-width="8"/><path d="M34 34 L66 66 M66 34 L34 66" stroke="{c}" stroke-width="8" stroke-linecap="round"/>',
        "down": f'<path d="M14 26 L40 52 L56 40 L86 72" stroke="{c}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M62 74 L88 74 L88 48" stroke="{c}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
        "mess": f'<path d="M14 50 C 30 10, 40 90, 56 40 S 80 80, 88 30" stroke="{c}" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M18 76 C 40 60, 60 96, 84 70" stroke="{c}" stroke-width="7" fill="none" stroke-linecap="round"/>',
        "stop": f'<polygon points="34,12 66,12 88,34 88,66 66,88 34,88 12,66 12,34" fill="{c}"/><rect x="28" y="44" width="44" height="12" rx="3" fill="#fff"/>',
        "empty": f'<path d="M20 30 L80 30 L72 84 L28 84 Z" fill="none" stroke="{c}" stroke-width="7" stroke-linejoin="round"/><path d="M40 50 q10 10 20 0" stroke="{c}" stroke-width="6" fill="none"/>',
        "blank": f'<rect x="22" y="14" width="56" height="72" rx="6" fill="none" stroke="{c}" stroke-width="7"/><path d="M34 34 L66 34" stroke="{c}" stroke-width="6" stroke-dasharray="4 8"/>',
        "warn": f'<path d="M50 12 L90 84 L10 84 Z" fill="{c}"/><rect x="46" y="36" width="8" height="28" rx="3" fill="#fff"/><circle cx="50" cy="73" r="5" fill="#fff"/>',
        "thumb_up": f'<path d="M30 46 L30 86 L16 86 L16 46 Z" fill="{c}"/><path d="M36 46 L52 14 Q62 14 62 26 L58 40 L82 40 Q90 42 88 52 L80 80 Q78 86 70 86 L36 86 Z" fill="{c}"/>',
        "thumb_down": f'<g transform="rotate(180 50 50)"><path d="M30 46 L30 86 L16 86 L16 46 Z" fill="{c}"/><path d="M36 46 L52 14 Q62 14 62 26 L58 40 L82 40 Q90 42 88 52 L80 80 Q78 86 70 86 L36 86 Z" fill="{c}"/></g>',
        "person_x": f'<circle cx="44" cy="30" r="16" fill="{c}"/><path d="M14 86 Q14 54 44 54 Q74 54 74 86 Z" fill="{c}"/><circle cx="76" cy="70" r="16" fill="#fff" stroke="{c}" stroke-width="4"/><path d="M69 63 L83 77 M83 63 L69 77" stroke="{c}" stroke-width="4" stroke-linecap="round"/>',
        "check": f'<path d="M20 52 L42 74 L82 28" stroke="{c}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
    }
    return _svg(shapes.get(name, shapes["warn"]), vb="0 0 100 100", w=size, h=size)


def stars_svg(rating: float, color: str = "#ffb400", size: int = 30) -> str:
    out = []
    star = "M12 2 L15 9 L22 9.3 L16.5 14 L18.5 21 L12 17 L5.5 21 L7.5 14 L2 9.3 L9 9 Z"
    for i in range(5):
        fill = max(0.0, min(1.0, rating - i))
        gid = f"sg{i}{int(rating * 10)}"
        out.append(
            f'<svg width="{size}" height="{size}" viewBox="0 0 24 24"><defs><linearGradient id="{gid}">'
            f'<stop offset="{fill}" stop-color="{color}"/><stop offset="{fill}" stop-color="#dcdfe6"/></linearGradient></defs>'
            f'<path d="{star}" fill="url(#{gid})"/></svg>')
    return "".join(out)
