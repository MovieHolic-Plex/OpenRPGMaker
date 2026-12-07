"""Pack F — 40 Multi-Tile 3/4 Condition Streetscape Prop Kits (`object-gen-v2 terrain`).

Generates 40 condition-matched 3/4 multi-tile props across 5 themes:
  - `apocalypse` / `zombieland` (12 kits): burned sedans, sandbag checkpoint, quarantine tent,
    burning barrel, rubble piles, toppled Jersey barrier, biohazard sign, crates, bent lamp, rebar
  - `badlands` (8 kits): rusted container, scrap signpost, saguaro cactus, desert rocks,
    rusty water tank, tire stack, corrugated lean-to, oil drums
  - `snow` (6 kits): small & large snowbanks, snowman, frosted pine, salt grit bin, icicle lamp
  - `wet-neon` (6 kits): cyan/magenta/amber vertical neon signs, steaming grate, neon vending kiosk,
    neon ramen lantern stand
  - `medieval` / `ancient` (8 kits): merchant cart, stone well, iron brazier, barrel/crate set,
    market awning stall, mossy obelisk, ruined pillar, wooden signpost

All 40 sprites are strictly locked to `fable-city.json` (`pv=0, av=0, #000000=0px`), with crisp
3/4 top+front shading and material-tinted outlines.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .terrain_packs import (
    T,
    TerrainPackDef,
    h2,
    rc,
)

PROP_PACK_SPECS: list[dict[str, Any]] = [
    # ── Apocalypse / Zombieland (12) ──
    {"slug": "wreck-sedan-ew", "w": 4, "h": 2, "theme": "apocalypse", "ko": "불탄 폐차 세단 (가로 4×2)", "en": "Burned Wrecked Sedan (EW)", "solidRows": 2, "tags": ["apocalypse", "zombieland", "폐차", "차량잔해", "wreck"]},
    {"slug": "wreck-sedan-ns", "w": 2, "h": 3, "theme": "apocalypse", "ko": "방치된 폐차 세단 (세로 2×3)", "en": "Abandoned Wrecked Sedan (NS)", "solidRows": 2, "tags": ["apocalypse", "zombieland", "폐차", "차량잔해", "wreck"]},
    {"slug": "sandbag-checkpoint", "w": 3, "h": 2, "theme": "apocalypse", "ko": "군용 모래주머니 검문소 (3×2)", "en": "Military Sandbag Checkpoint", "solidRows": 1, "tags": ["apocalypse", "zombieland", "검문소", "바리케이드", "checkpoint"]},
    {"slug": "quarantine-tent", "w": 3, "h": 3, "theme": "apocalypse", "ko": "격리·구호 야전 텐트 (3×3)", "en": "Quarantine Relief Tent", "solidRows": 2, "tags": ["apocalypse", "zombieland", "격리텐트", "구호소", "tent"]},
    {"slug": "burn-barrel", "w": 1, "h": 2, "theme": "apocalypse", "ko": "타오르는 드럼통 화로 (1×2)", "en": "Burning Oil Drum Barrel", "solidRows": 1, "tags": ["apocalypse", "zombieland", "드럼통", "화로", "burn-barrel"]},
    {"slug": "rubble-pile-sm", "w": 2, "h": 1, "theme": "apocalypse", "ko": "무너진 콘크리트 잔해 소형 (2×1)", "en": "Small Concrete Rubble Pile", "solidRows": 1, "tags": ["apocalypse", "zombieland", "잔해", "폐허", "rubble"]},
    {"slug": "rubble-pile-lg", "w": 2, "h": 2, "theme": "apocalypse", "ko": "붕괴된 벽돌·콘크리트 더미 (2×2)", "en": "Large Collapsed Rubble Mound", "solidRows": 1, "tags": ["apocalypse", "zombieland", "잔해", "폐허", "rubble"]},
    {"slug": "toppled-barrier", "w": 2, "h": 1, "theme": "apocalypse", "ko": "쓰러진 콘크리트 방호벽 (2×1)", "en": "Toppled Jersey Roadblock", "solidRows": 1, "tags": ["apocalypse", "zombieland", "방호벽", "바리케이드", "barrier"]},
    {"slug": "biohazard-sign", "w": 1, "h": 2, "theme": "apocalypse", "ko": "감염 통제 경고 표지판 (1×2)", "en": "Quarantine Biohazard Sign", "solidRows": 1, "tags": ["apocalypse", "zombieland", "경고판", "감염표지", "biohazard"]},
    {"slug": "supply-crates", "w": 2, "h": 2, "theme": "apocalypse", "ko": "군용 보급 상자 더미 (2×2)", "en": "Military Supply Crates", "solidRows": 1, "tags": ["apocalypse", "zombieland", "보급상자", "군용상자", "crates"]},
    {"slug": "bent-streetlamp", "w": 1, "h": 3, "theme": "apocalypse", "ko": "휘어진 파손 가로등 (1×3)", "en": "Bent Broken Streetlamp", "solidRows": 1, "tags": ["apocalypse", "zombieland", "파손가로등", "가로등", "streetlamp"]},
    {"slug": "rebar-debris", "w": 2, "h": 1, "theme": "apocalypse", "ko": "휘어진 철근·아스팔트 파편 (2×1)", "en": "Twisted Rebar & Asphalt Debris", "solidRows": 1, "tags": ["apocalypse", "zombieland", "철근", "파편", "debris"]},

    # ── Badlands (8) ──
    {"slug": "rusted-container", "w": 4, "h": 2, "theme": "badlands", "ko": "녹슨 화물 컨테이너 (4×2)", "en": "Rusted Shipping Container", "solidRows": 2, "tags": ["badlands", "컨테이너", "황무지", "container"]},
    {"slug": "scrap-signpost", "w": 1, "h": 3, "theme": "badlands", "ko": "황무지 고철 이정표 (1×3)", "en": "Wasteland Scrap Signpost", "solidRows": 1, "tags": ["badlands", "이정표", "고철", "signpost"]},
    {"slug": "saguaro-cactus", "w": 1, "h": 2, "theme": "badlands", "ko": "사막 대형 선인장 (1×2)", "en": "Desert Saguaro Cactus", "solidRows": 1, "tags": ["badlands", "선인장", "사막", "cactus"]},
    {"slug": "desert-rocks", "w": 2, "h": 1, "theme": "badlands", "ko": "황무지 적토 바위 무더기 (2×1)", "en": "Badlands Red Sandstone Rocks", "solidRows": 1, "tags": ["badlands", "바위", "사막바위", "rocks"]},
    {"slug": "rusty-water-tank", "w": 2, "h": 3, "theme": "badlands", "ko": "녹슨 철제 물탱크 타워 (2×3)", "en": "Rusty Sheet-Metal Water Tank", "solidRows": 1, "tags": ["badlands", "물탱크", "급수탑", "water-tank"]},
    {"slug": "tire-stack", "w": 2, "h": 2, "theme": "badlands", "ko": "폐타이어·고철 더미 (2×2)", "en": "Wasteland Tire Stack", "solidRows": 1, "tags": ["badlands", "폐타이어", "고철더미", "tires"]},
    {"slug": "scrap-leanto", "w": 3, "h": 2, "theme": "badlands", "ko": "양철 그늘막 간이 천막 (3×2)", "en": "Corrugated Scrap Lean-To", "solidRows": 1, "tags": ["badlands", "천막", "그늘막", "leanto"]},
    {"slug": "oil-drums", "w": 2, "h": 1, "theme": "badlands", "ko": "녹슨 연료 드럼통 한 쌍 (2×1)", "en": "Rusted Fuel Oil Drums", "solidRows": 1, "tags": ["badlands", "드럼통", "연료통", "oil-drums"]},

    # ── Snow (6) ──
    {"slug": "snowbank-sm", "w": 2, "h": 1, "theme": "snow", "ko": "길가 제설 눈더미 소형 (2×1)", "en": "Roadside Plowed Snowbank (S)", "solidRows": 1, "tags": ["snow", "눈더미", "제설", "snowbank"]},
    {"slug": "snowbank-lg", "w": 3, "h": 1, "theme": "snow", "ko": "보도 대형 눈더미 (3×1)", "en": "Wide Sidewalk Snowbank (L)", "solidRows": 1, "tags": ["snow", "눈더미", "제설", "snowbank"]},
    {"slug": "snowman", "w": 1, "h": 2, "theme": "snow", "ko": "빨간 목도리 눈사람 (1×2)", "en": "Cozy Winter Snowman", "solidRows": 1, "tags": ["snow", "눈사람", "겨울", "snowman"]},
    {"slug": "frosted-pine", "w": 2, "h": 3, "theme": "snow", "ko": "눈 쌓인 겨울 소나무 (2×3)", "en": "Snow-Laden Frosted Pine", "solidRows": 1, "tags": ["snow", "눈나무", "소나무", "pine"]},
    {"slug": "salt-grit-bin", "w": 2, "h": 1, "theme": "snow", "ko": "노란 제설함·모래함 (2×1)", "en": "Winter Road-Salt Grit Bin", "solidRows": 1, "tags": ["snow", "제설함", "염화칼슘", "grit-bin"]},
    {"slug": "icicle-lamp", "w": 1, "h": 3, "theme": "snow", "ko": "고드름 달린 겨울 가로등 (1×3)", "en": "Frosted Icicle Streetlamp", "solidRows": 1, "tags": ["snow", "겨울가로등", "가로등", "lamp"]},

    # ── Wet-Neon (6) ──
    {"slug": "neon-sign-cyan", "w": 1, "h": 3, "theme": "wet-neon", "ko": "시안 네온 세로 간판 (1×3)", "en": "Vertical Cyan Neon Sign", "solidRows": 1, "tags": ["wet-neon", "네온간판", "사이버", "neon-cyan"]},
    {"slug": "neon-sign-magenta", "w": 1, "h": 3, "theme": "wet-neon", "ko": "레드·마젠타 네온 간판 (1×3)", "en": "Vertical Crimson Neon Sign", "solidRows": 1, "tags": ["wet-neon", "네온간판", "사이버", "neon-red"]},
    {"slug": "neon-sign-amber", "w": 1, "h": 3, "theme": "wet-neon", "ko": "앰버 이자카야 네온 간판 (1×3)", "en": "Vertical Amber Neon Sign", "solidRows": 1, "tags": ["wet-neon", "네온간판", "야간", "neon-amber"]},
    {"slug": "steam-vent", "w": 1, "h": 1, "theme": "wet-neon", "ko": "증기 뿜는 지하철 환풍구 (1×1)", "en": "Steaming Subway Sidewalk Vent", "solidRows": 0, "tags": ["wet-neon", "환풍구", "증기", "steam-vent"]},
    {"slug": "neon-vending", "w": 2, "h": 2, "theme": "wet-neon", "ko": "야간 발광 자판기 키오스크 (2×2)", "en": "Glowing Night Vending Kiosk", "solidRows": 1, "tags": ["wet-neon", "자판기", "네온자판기", "vending"]},
    {"slug": "neon-lantern-stand", "w": 2, "h": 2, "theme": "wet-neon", "ko": "야간 네온 라멘 포장마차 (2×2)", "en": "Neon Ramen Lantern Stall", "solidRows": 1, "tags": ["wet-neon", "포장마차", "라멘가판", "lantern-stall"]},

    # ── Medieval / Ancient (8) ──
    {"slug": "merchant-cart", "w": 3, "h": 2, "theme": "medieval", "ko": "중세 목재 상인 수레 (3×2)", "en": "Medieval Wooden Merchant Cart", "solidRows": 1, "tags": ["medieval", "ancient", "수레", "마차", "cart"]},
    {"slug": "stone-well", "w": 2, "h": 2, "theme": "medieval", "ko": "이끼 낀 마을 석조 우물 (2×2)", "en": "Mossy Stone Town Well", "solidRows": 1, "tags": ["medieval", "ancient", "우물", "석조우물", "well"]},
    {"slug": "iron-brazier", "w": 1, "h": 2, "theme": "medieval", "ko": "중세 철제 횃불 화로 (1×2)", "en": "Wrought-Iron Fire Brazier", "solidRows": 1, "tags": ["medieval", "ancient", "화로", "횃불", "brazier"]},
    {"slug": "barrel-crate-set", "w": 2, "h": 2, "theme": "medieval", "ko": "오크통·나무상자 묶음 (2×2)", "en": "Oak Barrels & Crates Cluster", "solidRows": 1, "tags": ["medieval", "ancient", "오크통", "나무상자", "barrels"]},
    {"slug": "market-stall", "w": 3, "h": 2, "theme": "medieval", "ko": "중세 줄무늬 천막 노점 (3×2)", "en": "Striped Canvas Market Stall", "solidRows": 1, "tags": ["medieval", "ancient", "노점", "시장천막", "market-stall"]},
    {"slug": "mossy-obelisk", "w": 1, "h": 3, "theme": "medieval", "ko": "고대 이끼 룬 오벨리스크 (1×3)", "en": "Mossy Ancient Rune Obelisk", "solidRows": 1, "tags": ["medieval", "ancient", "오벨리스크", "유적비석", "obelisk"]},
    {"slug": "ruined-pillar", "w": 1, "h": 2, "theme": "medieval", "ko": "부러진 고대 석조 기둥 (1×2)", "en": "Broken Ancient Stone Pillar", "solidRows": 1, "tags": ["medieval", "ancient", "폐허기둥", "석주", "pillar"]},
    {"slug": "wood-signpost", "w": 1, "h": 2, "theme": "medieval", "ko": "중세 목재 갈림길 이정표 (1×2)", "en": "Carved Wooden Crossroads Sign", "solidRows": 1, "tags": ["medieval", "ancient", "목재이정표", "표지판", "signpost"]},
]


def _rect(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    h, w, _ = arr.shape
    arr[max(0, y0):min(h, y1), max(0, x0):min(w, x1)] = col


def _px(arr: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    h, w, _ = arr.shape
    if 0 <= x < w and 0 <= y < h:
        arr[y, x] = col


def _box34(
    arr: np.ndarray,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_h: int,
    outline: tuple[int, int, int, int],
    top_c: tuple[int, int, int, int],
    front_c: tuple[int, int, int, int],
    shade_c: tuple[int, int, int, int],
) -> None:
    """Draw a clean 3/4 box with outline, bright top plane, mid front plane & grounded bottom shade."""
    _rect(arr, x0, y0, x1, y1, outline)
    _rect(arr, x0 + 1, y0 + 1, x1 - 1, min(y1 - 1, y0 + 1 + top_h), top_c)
    if y0 + 1 + top_h < y1 - 1:
        _rect(arr, x0 + 1, y0 + 1 + top_h, x1 - 1, y1 - 1, front_c)
        _rect(arr, x0 + 1, y1 - 2, x1 - 1, y1 - 1, shade_c)


def _draw_prop_sprite(spec: dict[str, Any]) -> np.ndarray:
    slug = spec["slug"]
    w, h = spec["w"] * T, spec["h"] * T
    arr = np.zeros((h, w, 4), dtype=np.uint8)

    # ── APOCALYPSE / ZOMBIELAND ──
    if slug == "wreck-sedan-ew":  # 64x32
        o, body_d, body_m, body_h = rc("kuro", 1), rc("tarmac", 1), rc("aka", 2), rc("aka", 3)
        rust, gl_d, gl_h, tire = rc("earth", 2), rc("tarmac", 0), rc("glass", 3), rc("kuro", 0)
        # Ground shadow
        _rect(arr, 4, 27, 60, 30, rc("tarmac", 0))
        # Lower chassis
        _box34(arr, 4, 13, 60, 27, 4, o, body_h, body_m, body_d)
        # Cabin roof (offset slightly back)
        _box34(arr, 15, 5, 48, 16, 4, o, body_h, gl_d, body_d)
        # Cracked windshield & side windows
        _rect(arr, 17, 10, 29, 15, gl_d)
        _rect(arr, 31, 10, 45, 15, gl_d)
        _px(arr, 20, 11, gl_h)
        _px(arr, 21, 12, gl_h)
        _px(arr, 35, 11, gl_h)
        # Rust / scorch patches on hood & trunk
        _rect(arr, 7, 15, 13, 18, rust)
        _rect(arr, 50, 15, 56, 19, rust)
        _rect(arr, 22, 7, 27, 9, body_d)
        # Wheels
        for wx in (11, 45):
            _rect(arr, wx, 22, wx + 8, 29, o)
            _rect(arr, wx + 1, 23, wx + 7, 28, tire)
            _rect(arr, wx + 3, 25, wx + 5, 27, rc("steel", 3))
        # Broken headlights
        _rect(arr, 5, 18, 7, 21, rc("straw", 3))
        _rect(arr, 57, 18, 59, 21, rc("aka", 4))
        return arr

    if slug == "wreck-sedan-ns":  # 32x48
        o, body_d, body_m, body_h = rc("kuro", 1), rc("tarmac", 1), rc("steel", 2), rc("steel", 3)
        rust, gl_d, gl_h = rc("aka", 2), rc("tarmac", 0), rc("glass", 3)
        _rect(arr, 4, 42, 28, 46, rc("tarmac", 0))
        _box34(arr, 5, 6, 27, 43, 10, o, body_h, body_m, body_d)
        # Windshield + roof + rear glass
        _rect(arr, 7, 16, 25, 23, gl_d)
        _px(arr, 10, 18, gl_h)
        _px(arr, 11, 19, gl_h)
        _rect(arr, 7, 23, 25, 33, body_h)
        _rect(arr, 10, 26, 16, 30, rust)
        _rect(arr, 7, 33, 25, 37, gl_d)
        # Hood rust & bumper headlights
        _rect(arr, 14, 9, 22, 13, rust)
        _rect(arr, 7, 39, 11, 41, rc("straw", 3))
        _rect(arr, 21, 39, 25, 41, rc("straw", 3))
        return arr

    if slug == "sandbag-checkpoint":  # 48x32
        o, bg_d, bg_m, bg_h = rc("soil", 1), rc("earth", 1), rc("earth", 2), rc("straw", 3)
        st_d, st_h, red, wht = rc("tarmac", 1), rc("steel", 4), rc("aka", 4), rc("coolwhite", 4)
        # Guard booth post on left + striped barrier gate arm across right
        _box34(arr, 3, 6, 17, 28, 4, o, st_h, rc("steel", 2), st_d)
        _rect(arr, 5, 12, 15, 19, rc("glass", 2))
        _rect(arr, 6, 13, 14, 15, rc("glass", 4))
        # Sandbag base wall across front
        for bx in range(4, 42, 7):
            _box34(arr, bx, 21, bx + 8, 29, 3, o, bg_h, bg_m, bg_d)
        # Striped gate bar
        _rect(arr, 17, 15, 45, 19, o)
        for sx in range(18, 44, 4):
            _rect(arr, sx, 16, min(44, sx + 2), 18, red if ((sx // 4) % 2 == 0) else wht)
        return arr

    if slug == "quarantine-tent":  # 48x48
        o, cv_d, cv_m, cv_h = rc("foliage", 0), rc("moss", 1), rc("moss", 2), rc("moss", 3)
        pole, wht, red = rc("wood", 2), rc("coolwhite", 4), rc("aka", 4)
        _rect(arr, 3, 42, 45, 46, rc("tarmac", 0))
        # Pitched tent roof (3/4 trapezoid)
        for row in range(16):
            inset = max(0, (15 - row) // 2)
            _rect(arr, 4 + inset, 6 + row, 44 - inset, 7 + row, o if row == 0 else (cv_h if row < 8 else cv_m))
            _px(arr, 4 + inset, 6 + row, o)
            _px(arr, 43 - inset, 6 + row, o)
        # Tent walls
        _box34(arr, 4, 21, 44, 43, 2, o, cv_h, cv_m, cv_d)
        # Open dark tent entrance + medical cross badge
        _rect(arr, 19, 27, 29, 42, rc("kuro", 1))
        _rect(arr, 20, 28, 28, 42, rc("tarmac", 0))
        _rect(arr, 8, 26, 15, 33, wht)
        _rect(arr, 11, 27, 12, 32, red)
        _rect(arr, 9, 29, 14, 30, red)
        # Guy-rope stakes
        _rect(arr, 2, 38, 4, 43, pole)
        _rect(arr, 44, 38, 46, 43, pole)
        return arr

    if slug == "burn-barrel":  # 16x32
        o, m_d, m_m, m_h = rc("soil", 1), rc("aka", 1), rc("aka", 2), rc("earth", 3)
        # Barrel body in lower half
        _box34(arr, 3, 14, 13, 29, 3, o, rc("tarmac", 1), m_m, m_d)
        _rect(arr, 4, 19, 12, 20, m_h)
        _rect(arr, 4, 24, 12, 25, m_h)
        # Warm glowing fire tongue above
        _rect(arr, 5, 11, 11, 16, rc("aka", 4))
        _rect(arr, 6, 8, 10, 14, rc("yellow", 3))
        _rect(arr, 7, 6, 9, 11, rc("yellow", 4))
        return arr

    if slug == "rubble-pile-sm":  # 32x16
        o, c_d, c_m, c_h = rc("stone", 1), rc("stone", 2), rc("concrete", 3), rc("concrete", 5)
        for bx, by, bw, bh in ((3, 6, 9, 7), (10, 4, 11, 9), (19, 7, 10, 6), (7, 9, 12, 5)):
            _box34(arr, bx, by, bx + bw, by + bh, 2, o, c_h, c_m, c_d)
        _rect(arr, 13, 3, 20, 4, rc("aka", 2))  # bent rebar poke
        return arr

    if slug == "rubble-pile-lg":  # 32x32
        o, c_d, c_m, c_h, br = rc("stone", 1), rc("stone", 2), rc("concrete", 3), rc("concrete", 5), rc("aka", 3)
        _rect(arr, 2, 26, 30, 30, rc("tarmac", 0))
        for bx, by, bw, bh in ((3, 15, 12, 12), (14, 12, 14, 15), (7, 7, 13, 11), (11, 18, 15, 10)):
            _box34(arr, bx, by, bx + bw, by + bh, 3, o, c_h, c_m, c_d)
        _rect(arr, 10, 12, 14, 15, br)
        _rect(arr, 18, 19, 23, 22, br)
        _rect(arr, 16, 5, 18, 12, rc("steel", 2))
        return arr

    if slug == "toppled-barrier":  # 32x16
        o, c_d, c_m, c_h, yel = rc("stone", 1), rc("concrete", 2), rc("concrete", 3), rc("concrete", 5), rc("yellow", 3)
        _box34(arr, 2, 5, 29, 14, 3, o, c_h, c_m, c_d)
        for x in range(4, 27, 4):
            _rect(arr, x, 9, x + 2, 11, yel)
        _rect(arr, 24, 6, 28, 12, rc("stone", 2))  # chipped corner
        return arr

    if slug == "biohazard-sign":  # 16x32
        o, pole, yel, dk = rc("kuro", 1), rc("steel", 3), rc("yellow", 3), rc("tarmac", 1)
        _rect(arr, 6, 26, 10, 30, o)
        _rect(arr, 7, 14, 9, 29, pole)
        # Yellow warning diamond/board
        _box34(arr, 2, 4, 14, 15, 2, o, rc("yellow", 4), yel, rc("earth", 3))
        _rect(arr, 7, 7, 9, 10, dk)
        _px(arr, 6, 11, dk)
        _px(arr, 9, 11, dk)
        _px(arr, 7, 12, dk)
        _px(arr, 8, 12, dk)
        return arr

    if slug == "supply-crates":  # 32x32
        o, g_d, g_m, g_h = rc("foliage", 0), rc("moss", 1), rc("moss", 2), rc("moss", 3)
        wd_d, wd_m, wd_h = rc("wood", 2), rc("cedar", 3), rc("straw", 3)
        _rect(arr, 2, 27, 30, 30, rc("tarmac", 0))
        _box34(arr, 2, 13, 17, 28, 4, o, g_h, g_m, g_d)
        _box34(arr, 15, 15, 30, 28, 4, rc("soil", 1), wd_h, wd_m, wd_d)
        _box34(arr, 8, 4, 22, 16, 4, o, g_h, g_m, g_d)
        _rect(arr, 10, 9, 20, 10, rc("yellow", 3))
        return arr

    if slug == "bent-streetlamp":  # 16x48
        o, m_d, m_m, m_h = rc("kuro", 1), rc("tarmac", 1), rc("steel", 2), rc("steel", 4)
        _rect(arr, 4, 42, 12, 46, o)
        _rect(arr, 5, 43, 11, 45, m_m)
        # Lower vertical shaft
        _rect(arr, 6, 22, 10, 44, o)
        _rect(arr, 7, 22, 9, 43, m_m)
        # Bent upper shaft leaning right
        for dy in range(16):
            bx = 7 + (dy // 3)
            _rect(arr, bx - 1, 22 - dy, bx + 2, 23 - dy, o)
            _px(arr, bx, 22 - dy, m_h)
        # Dangling lamp head
        _box34(arr, 10, 5, 16, 10, 2, o, m_h, rc("glass", 3), m_d)
        return arr

    if slug == "rebar-debris":  # 32x16
        o, a_d, a_m, rust = rc("kuro", 1), rc("tarmac", 1), rc("tarmac", 2), rc("aka", 2)
        _box34(arr, 3, 7, 15, 14, 2, o, rc("concrete", 3), a_m, a_d)
        _box34(arr, 17, 6, 29, 14, 2, o, rc("stone", 3), a_m, a_d)
        for x in range(6, 26):
            y = 5 + ((x // 4) % 2)
            _px(arr, x, y, rust)
            _px(arr, x, y + 1, rc("steel", 2))
        return arr

    # ── BADLANDS ──
    if slug == "rusted-container":  # 64x32
        o, r_d, r_m, r_h = rc("soil", 1), rc("aka", 1), rc("aka", 2), rc("aka", 3)
        _rect(arr, 2, 28, 62, 31, rc("tarmac", 0))
        _box34(arr, 3, 4, 61, 29, 7, o, r_h, r_m, r_d)
        # Corrugated vertical ribs on front wall
        for x in range(6, 59, 4):
            _rect(arr, x, 12, x + 1, 27, r_d)
            _rect(arr, x + 1, 12, x + 2, 27, r_h)
        # Rust patch
        _rect(arr, 18, 15, 28, 22, rc("earth", 2))
        _rect(arr, 44, 6, 54, 10, rc("earth", 2))
        return arr

    if slug == "scrap-signpost":  # 16x48
        o, wd, rust, yel = rc("soil", 1), rc("wood", 2), rc("aka", 2), rc("straw", 3)
        _rect(arr, 5, 42, 11, 46, o)
        _rect(arr, 6, 10, 10, 44, o)
        _rect(arr, 7, 11, 9, 43, wd)
        _box34(arr, 1, 8, 14, 16, 2, o, yel, rust, rc("aka", 1))
        _box34(arr, 3, 18, 15, 25, 2, o, rc("steel", 3), rc("steel", 2), rc("tarmac", 1))
        return arr

    if slug == "saguaro-cactus":  # 16x32
        o, c_d, c_m, c_h = rc("foliage", 0), rc("foliage", 1), rc("moss", 2), rc("moss", 3)
        _rect(arr, 5, 27, 11, 30, rc("earth", 1))
        # Main trunk
        _box34(arr, 5, 5, 11, 29, 2, o, c_h, c_m, c_d)
        # Left & right arms
        _box34(arr, 1, 11, 6, 18, 2, o, c_h, c_m, c_d)
        _box34(arr, 10, 9, 15, 16, 2, o, c_h, c_m, c_d)
        _rect(arr, 7, 7, 8, 27, c_h)
        return arr

    if slug == "desert-rocks":  # 32x16
        o, r_d, r_m, r_h = rc("soil", 1), rc("earth", 1), rc("earth", 3), rc("straw", 3)
        _box34(arr, 3, 5, 17, 14, 3, o, r_h, r_m, r_d)
        _box34(arr, 15, 7, 29, 14, 2, o, r_h, rc("aka", 3), r_d)
        _px(arr, 26, 13, rc("moss", 2))
        _px(arr, 27, 12, rc("moss", 3))
        return arr

    if slug == "rusty-water-tank":  # 32x48
        o, st_d, st_m, st_h, rust = rc("soil", 1), rc("steel", 2), rc("steel", 3), rc("concrete", 4), rc("aka", 2)
        # Stilts / legs
        for lx in (6, 22):
            _rect(arr, lx, 28, lx + 4, 45, o)
            _rect(arr, lx + 1, 28, lx + 3, 44, st_d)
        _rect(arr, 8, 35, 24, 37, o)
        # Cylindrical tank body
        _box34(arr, 4, 6, 28, 30, 6, o, st_h, st_m, st_d)
        _rect(arr, 5, 16, 27, 17, o)
        _rect(arr, 5, 23, 27, 24, o)
        _rect(arr, 8, 18, 16, 22, rust)
        return arr

    if slug == "tire-stack":  # 32x32
        o, t_d, t_m, t_h = rc("kuro", 0), rc("kuro", 1), rc("tarmac", 1), rc("tarmac", 2)
        _box34(arr, 3, 18, 17, 29, 4, o, t_h, t_m, t_d)
        _rect(arr, 7, 20, 13, 22, o)
        _box34(arr, 15, 19, 29, 29, 4, o, t_h, t_m, t_d)
        _rect(arr, 19, 21, 25, 23, o)
        _box34(arr, 8, 9, 22, 20, 4, o, t_h, t_m, t_d)
        _rect(arr, 12, 11, 18, 13, o)
        return arr

    if slug == "scrap-leanto":  # 48x32
        o, r_d, r_m, r_h, pole = rc("soil", 1), rc("earth", 2), rc("aka", 2), rc("straw", 3), rc("wood", 2)
        # 4 support poles
        for px_x in (4, 41):
            _rect(arr, px_x, 14, px_x + 3, 30, o)
            _rect(arr, px_x + 1, 14, px_x + 2, 29, pole)
        # Corrugated tin sloped canopy
        _box34(arr, 2, 5, 46, 17, 8, o, r_h, r_m, r_d)
        for x in range(5, 44, 4):
            _rect(arr, x, 6, x + 1, 15, r_d)
        return arr

    if slug == "oil-drums":  # 32x16
        o, a_d, a_m, a_h = rc("soil", 1), rc("aka", 1), rc("aka", 2), rc("aka", 3)
        b_d, b_m, b_h = rc("steel", 1), rc("steel", 2), rc("steel", 4)
        _box34(arr, 3, 2, 14, 15, 3, o, a_h, a_m, a_d)
        _rect(arr, 4, 8, 13, 9, a_h)
        _box34(arr, 17, 3, 28, 15, 3, rc("kuro", 1), b_h, b_m, b_d)
        _rect(arr, 18, 9, 27, 10, b_h)
        return arr

    # ── SNOW ──
    if slug in ("snowbank-sm", "snowbank-lg"):  # 32x16 or 48x16
        o, s_d, s_m, s_h = rc("glass", 3), rc("coolwhite", 3), rc("coolwhite", 4), rc("coolwhite", 5)
        _box34(arr, 2, 5, w - 2, 14, 4, o, s_h, s_m, s_d)
        _rect(arr, 5, 3, w - 5, 6, s_h)
        _rect(arr, 5, 2, w - 5, 3, o)
        return arr

    if slug == "snowman":  # 16x32
        o, s_d, s_m, s_h = rc("glass", 3), rc("coolwhite", 3), rc("coolwhite", 4), rc("coolwhite", 5)
        red, dk = rc("aka", 4), rc("kuro", 1)
        _box34(arr, 2, 17, 14, 29, 4, o, s_h, s_m, s_d)
        _box34(arr, 4, 7, 12, 17, 3, o, s_h, s_m, s_d)
        # Scarf + eyes + carrot nose
        _rect(arr, 4, 15, 12, 17, red)
        _rect(arr, 10, 17, 12, 21, red)
        _px(arr, 6, 10, dk)
        _px(arr, 9, 10, dk)
        _rect(arr, 7, 12, 10, 13, rc("yellow", 3))
        return arr

    if slug == "frosted-pine":  # 32x48
        o, f_d, f_m, sn_m, sn_h, tr = rc("foliage", 0), rc("foliage", 1), rc("foliage", 2), rc("coolwhite", 4), rc("coolwhite", 5), rc("wood", 2)
        # Trunk
        _rect(arr, 13, 36, 19, 46, o)
        _rect(arr, 14, 36, 18, 45, tr)
        # 3 snow-dusted evergreen tiers
        for ty, tw in ((6, 10), (15, 16), (25, 22)):
            x0 = 16 - tw // 2
            _box34(arr, x0, ty, x0 + tw, ty + 12, 4, o, sn_h, f_m, f_d)
            _rect(arr, x0 + 2, ty + 1, x0 + tw - 2, ty + 5, sn_m)
        return arr

    if slug == "salt-grit-bin":  # 32x16
        o, y_d, y_m, y_h = rc("earth", 1), rc("earth", 3), rc("yellow", 3), rc("yellow", 4)
        _box34(arr, 3, 3, 29, 15, 4, o, y_h, y_m, y_d)
        _rect(arr, 5, 4, 27, 6, rc("coolwhite", 5))  # snow cap on lid
        return arr

    if slug == "icicle-lamp":  # 16x48
        o, m_d, m_m, m_h, ice = rc("kuro", 1), rc("steel", 2), rc("steel", 3), rc("coolwhite", 5), rc("glass", 4)
        _rect(arr, 4, 42, 12, 46, o)
        _rect(arr, 6, 12, 10, 44, o)
        _rect(arr, 7, 13, 9, 43, m_m)
        _box34(arr, 3, 5, 13, 13, 3, o, m_h, rc("yellow", 4), m_d)
        for ix in (4, 8, 11):
            _rect(arr, ix, 13, ix + 1, 16, ice)
        return arr

    # ── WET-NEON ──
    if slug in ("neon-sign-cyan", "neon-sign-magenta", "neon-sign-amber"):  # 16x48
        o, frame = rc("kuro", 1), rc("tarmac", 1)
        if slug == "neon-sign-cyan":
            glow_d, glow_h = rc("teal", 3), rc("teal", 4)
        elif slug == "neon-sign-magenta":
            glow_d, glow_h = rc("aka", 3), rc("aka", 4)
        else:
            glow_d, glow_h = rc("yellow", 3), rc("yellow", 4)
        # Support post + tall vertical glowing neon box
        _rect(arr, 5, 42, 11, 46, o)
        _rect(arr, 7, 32, 9, 44, rc("steel", 2))
        _box34(arr, 2, 4, 14, 34, 2, o, rc("steel", 3), frame, o)
        _rect(arr, 3, 6, 13, 32, glow_d)
        _rect(arr, 4, 7, 12, 31, frame)
        # Stylized luminous vertical kanji/neon bars
        for gy in (9, 15, 21, 26):
            _rect(arr, 5, gy, 11, gy + 3, glow_h)
            _rect(arr, 6, gy + 1, 10, gy + 2, glow_d)
        return arr

    if slug == "steam-vent":  # 16x16
        o, m_d, m_h, st_m, st_h = rc("tarmac", 0), rc("steel", 2), rc("steel", 4), rc("coolwhite", 3), rc("coolwhite", 5)
        _box34(arr, 1, 2, 15, 14, 2, o, m_h, m_d, o)
        for x in range(3, 13, 2):
            _rect(arr, x, 4, x + 1, 12, o)
        # Wispy steam puff pixels
        for sx, sy in ((5, 1), (6, 2), (9, 0), (10, 1), (7, 3)):
            _px(arr, sx, sy, st_h if sy < 2 else st_m)
        return arr

    if slug == "neon-vending":  # 32x32
        o, b_d, b_m, b_h = rc("kuro", 1), rc("tarmac", 1), rc("steel", 2), rc("steel", 4)
        _box34(arr, 3, 3, 29, 30, 5, o, b_h, b_m, b_d)
        # Glowing glass display shelves
        _rect(arr, 5, 10, 21, 21, rc("teal", 4))
        _rect(arr, 6, 11, 20, 20, rc("coolwhite", 5))
        for ry in (13, 16, 19):
            _rect(arr, 6, ry, 20, ry + 1, rc("steel", 3))
        for cx in (7, 10, 13, 16):
            _px(arr, cx, 12, rc("aka", 4))
            _px(arr, cx, 15, rc("teal", 3))
            _px(arr, cx, 18, rc("yellow", 4))
        # Pickup slot + glowing magenta accent strip
        _rect(arr, 5, 23, 21, 28, o)
        _rect(arr, 23, 10, 27, 20, rc("aka", 4))
        return arr

    if slug == "neon-lantern-stand":  # 32x32
        o, wd_d, wd_m, wd_h = rc("soil", 1), rc("wood", 2), rc("cedar", 3), rc("straw", 3)
        # Wooden counter & noren canopy
        _box34(arr, 2, 16, 30, 30, 4, o, wd_h, wd_m, wd_d)
        _rect(arr, 3, 6, 5, 20, o)
        _rect(arr, 27, 6, 29, 20, o)
        _box34(arr, 1, 3, 31, 12, 4, o, rc("aka", 4), rc("aka", 3), rc("aka", 2))
        # Hanging glowing lanterns
        for lx in (7, 15, 23):
            _rect(arr, lx, 11, lx + 4, 16, rc("yellow", 4))
            _px(arr, lx + 1, 13, rc("aka", 4))
        return arr

    # ── MEDIEVAL / ANCIENT ──
    if slug == "merchant-cart":  # 48x32
        o, wd_d, wd_m, wd_h = rc("soil", 1), rc("wood", 2), rc("cedar", 3), rc("earth", 4)
        sack_m, sack_h = rc("straw", 3), rc("straw", 5)
        _rect(arr, 6, 27, 42, 30, rc("tarmac", 0))
        # Cart bed + stacked grain sacks
        _box34(arr, 6, 11, 38, 25, 5, o, wd_h, wd_m, wd_d)
        _box34(arr, 10, 5, 23, 15, 4, o, sack_h, sack_m, rc("earth", 2))
        _box34(arr, 21, 6, 34, 15, 4, o, sack_h, sack_m, rc("earth", 2))
        # Pull shafts on right
        _rect(arr, 38, 16, 46, 18, o)
        _rect(arr, 38, 21, 46, 23, o)
        # Twin spoked wooden wheels
        for wx in (11, 27):
            _rect(arr, wx, 21, wx + 8, 29, o)
            _rect(arr, wx + 1, 22, wx + 7, 28, wd_m)
            _rect(arr, wx + 3, 24, wx + 5, 26, wd_h)
        return arr

    if slug == "stone-well":  # 32x32
        o, st_d, st_m, st_h = rc("stone", 1), rc("flagstone", 2), rc("stone", 3), rc("concrete", 4)
        wd_d, wd_m, rf_h = rc("wood", 2), rc("cedar", 3), rc("aka", 3)
        # Stone well ring base + water glint inside
        _box34(arr, 4, 17, 28, 30, 5, o, st_h, st_m, st_d)
        _rect(arr, 8, 19, 24, 22, rc("glass", 3))
        _rect(arr, 10, 20, 18, 21, rc("glass", 4))
        # Twin timber posts + pitched roof canopy
        _rect(arr, 6, 8, 9, 21, o)
        _rect(arr, 23, 8, 26, 21, o)
        _rect(arr, 7, 9, 8, 20, wd_m)
        _rect(arr, 24, 9, 25, 20, wd_m)
        _box34(arr, 3, 2, 29, 11, 5, o, rf_h, rc("aka", 2), wd_d)
        return arr

    if slug == "iron-brazier":  # 16x32
        o, ir_d, ir_m, ir_h = rc("kuro", 1), rc("tarmac", 1), rc("steel", 2), rc("steel", 4)
        # Iron stand + bowl
        _rect(arr, 4, 26, 12, 30, o)
        _rect(arr, 6, 17, 10, 28, o)
        _rect(arr, 7, 18, 9, 27, ir_m)
        _box34(arr, 2, 12, 14, 19, 3, o, ir_h, ir_m, ir_d)
        # Flame
        _rect(arr, 4, 8, 12, 14, rc("aka", 4))
        _rect(arr, 6, 5, 10, 11, rc("yellow", 3))
        _rect(arr, 7, 3, 9, 8, rc("yellow", 4))
        return arr

    if slug == "barrel-crate-set":  # 32x32
        o, wd_d, wd_m, wd_h, band = rc("soil", 1), rc("wood", 2), rc("cedar", 3), rc("earth", 4), rc("steel", 2)
        _box34(arr, 3, 14, 17, 29, 4, o, wd_h, wd_m, wd_d)
        _rect(arr, 5, 18, 15, 27, wd_d)
        _rect(arr, 6, 19, 14, 26, wd_m)
        _box34(arr, 17, 12, 29, 29, 4, o, wd_h, wd_m, wd_d)
        _rect(arr, 18, 18, 28, 19, band)
        _rect(arr, 18, 24, 28, 25, band)
        _box34(arr, 9, 4, 21, 16, 4, o, wd_h, wd_m, wd_d)
        return arr

    if slug == "market-stall":  # 48x32
        o, wd_d, wd_m, wd_h = rc("soil", 1), rc("wood", 2), rc("cedar", 3), rc("straw", 3)
        red, crm = rc("aka", 3), rc("cream", 5)
        # Counter & display goods
        _box34(arr, 4, 18, 44, 30, 4, o, wd_h, wd_m, wd_d)
        for gx, gc in ((9, rc("aka", 4)), (17, rc("moss", 3)), (25, rc("yellow", 3)), (33, rc("straw", 4))):
            _rect(arr, gx, 16, gx + 5, 20, gc)
        # Support poles + striped awning roof
        _rect(arr, 5, 8, 7, 20, o)
        _rect(arr, 41, 8, 43, 20, o)
        _box34(arr, 2, 3, 46, 13, 6, o, crm, red, rc("aka", 2))
        for x in range(4, 44, 6):
            _rect(arr, x, 4, min(44, x + 3), 12, red if ((x // 6) % 2 == 0) else crm)
        return arr

    if slug == "mossy-obelisk":  # 16x48
        o, st_d, st_m, st_h, ms = rc("stone", 1), rc("flagstone", 2), rc("stone", 3), rc("concrete", 4), rc("moss", 2)
        _box34(arr, 2, 36, 14, 46, 3, o, st_h, st_m, st_d)
        _box34(arr, 4, 10, 12, 38, 3, o, st_h, st_m, st_d)
        _box34(arr, 5, 4, 11, 11, 2, o, st_h, st_m, st_d)
        # Carved glowing rune + moss
        for ry in (15, 21, 27):
            _rect(arr, 7, ry, 9, ry + 3, rc("teal", 3))
        _rect(arr, 4, 32, 7, 36, ms)
        _rect(arr, 9, 25, 11, 28, ms)
        return arr

    if slug == "ruined-pillar":  # 16x32
        o, st_d, st_m, st_h = rc("stone", 1), rc("flagstone", 2), rc("stone", 3), rc("concrete", 5)
        _box34(arr, 2, 24, 14, 30, 2, o, st_h, st_m, st_d)
        _box34(arr, 4, 8, 12, 26, 3, o, st_h, st_m, st_d)
        # Jagged broken top + fluting lines
        _rect(arr, 4, 6, 8, 10, st_h)
        _rect(arr, 6, 11, 7, 24, st_d)
        _rect(arr, 9, 11, 10, 24, st_d)
        return arr

    # wood-signpost (16x32)
    o, wd_d, wd_m, wd_h = rc("soil", 1), rc("wood", 2), rc("cedar", 3), rc("straw", 3)
    _rect(arr, 6, 26, 10, 30, o)
    _rect(arr, 7, 6, 9, 29, wd_d)
    _box34(arr, 1, 7, 14, 14, 2, o, wd_h, wd_m, wd_d)
    _box34(arr, 3, 15, 15, 21, 2, o, wd_h, wd_m, wd_d)
    return arr


def write_prop_kit_folder(spec: dict[str, Any], out_root: Path) -> Path:
    rdir = out_root / spec["slug"]
    rdir.mkdir(parents=True, exist_ok=True)
    arr = _draw_prop_sprite(spec)
    Image.fromarray(arr, "RGBA").save(rdir / f"{spec['slug']}.png")
    return rdir


PACK_F_PROPS = TerrainPackDef(
    pack_id="pack-f-props",
    title="Pack F — 40 Multi-Tile 3/4 Condition Streetscape Prop Kits",
    kind="prop",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_f_props",
    specs=lambda: PROP_PACK_SPECS,
    builder=write_prop_kit_folder,
)
