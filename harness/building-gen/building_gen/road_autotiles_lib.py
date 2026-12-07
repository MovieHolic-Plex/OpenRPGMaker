"""High-Craft 8-Direction 47-Blob Keyword Road & Path Autotile Generator (`fable-city.json` locked).

Generates 16 distinct genre/era/condition road & path 47-blob autotiles + 4x4 interior variation tiles
(52 unique 16x16 tiles per autotile: 47 canonical 8-bit masks + 5 interior surface variants arranged in
a 16-entry 4x4 `interiorVariants` grid) strictly in the locked `fable-city.json` palette
(`pv=0, av=0, #000000=0px`, binary alpha):

  1. urban-asphalt    (현대 아스팔트 자유도로)
  2. damaged          (파손된 아스팔트 도로 — 노면파손·포트홀·균열)
  3. apocalypse       (아포칼립스 폐허 도로 — 균열·잡초·붕괴 연석)
  4. zombieland       (좀비랜드 방치·감염 도로 — 균열·이끼·혈흔/녹 얼룩)
  5. badlands         (배드랜드 황무지 도로 — 적갈색 건조 황야·바퀴자국)
  6. snow             (눈길·빙판 겨울 도로 — 적설 연석·바퀴자국)
  7. wet-neon         (비 젖은 네온 야간 도로 — 빗물 웅덩이·네온 반사)
  8. medieval-cobble  (중세 자갈길 코블스톤)
  9. medieval-dirt    (중세 마차 흙길)
 10. ancient-ruin     (고대 유적 이끼 석판길)
 11. east-asian       (동양·조선·무림 박석·황토길)
 12. desert-sand      (사막·오아시스 사암길)
 13. cyber-metal      (SF·사이버펑크 금속 도로)
 14. boardwalk        (목재 판자길·부두 보드워크)
 15. gravel           (시골 자갈길·농로)
 16. lava-ash         (화산·마왕성 흑요석 길)
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .modern2000_lib import GLOBAL2000_ROOT, PAL_PATH, ramp, rc
from .palette import TILE_SIZE, load_palette, verify_part_image

ROAD_AUTOTILES_ROOT = GLOBAL2000_ROOT / "road_autotiles"
T = TILE_SIZE


def canon_mask(m: int) -> int:
    """OPRN standard 8-bit mask (N=1, E=2, S=4, W=8, NE=16, SE=32, SW=64, NW=128) -> 47 canonical masks."""
    n, e, s, w = m & 1, m & 2, m & 4, m & 8
    out = m & 15
    if n and e:
        out |= m & 16
    if s and e:
        out |= m & 32
    if s and w:
        out |= m & 64
    if n and w:
        out |= m & 128
    return out


CANON_MASKS: tuple[int, ...] = tuple(sorted({canon_mask(m) for m in range(256)}))
assert len(CANON_MASKS) == 47


def _h2(x: int, y: int, seed: int = 0) -> int:
    """Non-periodic 2D hash returning 0..255."""
    h = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFF


def _set(arr: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < T and 0 <= y < T:
        arr[y, x] = col


def _fill(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    arr[max(0, y0):min(T, y1), max(0, x0):min(T, x1)] = col


# ---------------------------------------------------------------------------
# 16 Keyword Road Autotile Specifications
# ---------------------------------------------------------------------------

ROAD_AUTOTILE_SPECS: list[dict[str, Any]] = [
    {
        "slug": "urban-asphalt",
        "id": "mc-at-road-urban-asphalt",
        "groupId": "mc:at-road-urban-asphalt",
        "name": "현대 아스팔트 자유도로 (8방 오토타일)",
        "en": "Urban Asphalt Road",
        "edgeStyle": "curb34",
        "outerKind": "grass_lawn",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "아스팔트", "현대도로", "자유도로", "asphalt", "urban"],
        "keywords": ["아스팔트", "현대도로", "자유도로", "포장도로", "asphalt", "urban", "modern-road", "freeform"],
    },
    {
        "slug": "damaged",
        "id": "mc-at-road-damaged",
        "groupId": "mc:at-road-damaged",
        "name": "파손된 아스팔트 도로 (노면파손·포트홀 8방 오토타일)",
        "en": "Damaged Cracked Road",
        "edgeStyle": "curb34_chipped",
        "outerKind": "weathered_earth",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "노면파손", "파손도로", "포트홀", "균열", "damaged", "cracked", "pothole"],
        "keywords": ["노면파손", "파손", "파손도로", "금간도로", "포트홀", "노후도로", "균열", "damaged", "cracked", "pothole", "broken-road"],
    },
    {
        "slug": "apocalypse",
        "id": "mc-at-road-apocalypse",
        "groupId": "mc:at-road-apocalypse",
        "name": "아포칼립스 폐허 도로 (균열·잡초 8방 오토타일)",
        "en": "Apocalypse Ruined Road",
        "edgeStyle": "ruined_curb",
        "outerKind": "overgrown_earth",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "아포칼립스", "폐허", "종말", "붕괴", "apocalypse", "post-apocalyptic", "ruin"],
        "keywords": ["아포칼립스", "폐허", "종말", "멸망", "붕괴도로", "apocalypse", "post-apocalyptic", "fallout", "overgrown-road"],
    },
    {
        "slug": "zombieland",
        "id": "mc-at-road-zombieland",
        "groupId": "mc:at-road-zombieland",
        "name": "좀비랜드 방치·감염 도로 (8방 오토타일)",
        "en": "Zombieland Outbreak Road",
        "edgeStyle": "ruined_curb_stained",
        "outerKind": "dark_overgrown",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "좀비랜드", "좀비", "감염지대", "방치도로", "zombieland", "zombie", "outbreak"],
        "keywords": ["좀비랜드", "좀비", "감염", "감염지대", "방치도로", "zombieland", "zombie", "outbreak", "infected"],
    },
    {
        "slug": "badlands",
        "id": "mc-at-road-badlands",
        "groupId": "mc:at-road-badlands",
        "name": "배드랜드 황무지 도로 (적토·바퀴자국 8방 오토타일)",
        "en": "Badlands Wasteland Road",
        "edgeStyle": "organic_verge",
        "outerKind": "badlands_dust",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "배드랜드", "황무지", "황야", "매드맥스", "badlands", "wasteland", "madmax"],
        "keywords": ["배드랜드", "황무지", "황야", "매드맥스", "사막폐허", "badlands", "wasteland", "madmax", "outback"],
    },
    {
        "slug": "snow",
        "id": "mc-at-road-snow",
        "groupId": "mc:at-road-snow",
        "name": "눈길·빙판 겨울 도로 (8방 오토타일)",
        "en": "Snowy Winter Road",
        "edgeStyle": "curb34_snow",
        "outerKind": "snow_ground",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "눈길", "겨울", "빙판", "설원", "snow", "winter", "icy"],
        "keywords": ["눈길", "겨울", "빙판", "설원", "눈쌓인도로", "snow", "winter", "icy", "frost"],
    },
    {
        "slug": "wet-neon",
        "id": "mc-at-road-wet-neon",
        "groupId": "mc:at-road-wet-neon",
        "name": "비 젖은 네온 야간 도로 (8방 오토타일)",
        "en": "Rain-Slicked Neon Road",
        "edgeStyle": "curb34_neon",
        "outerKind": "wet_concrete",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "비오는날", "젖은도로", "네온", "야간", "rain", "wet", "neon"],
        "keywords": ["비", "비오는날", "젖은도로", "네온", "야간도로", "rain", "wet", "neon", "noir"],
    },
    {
        "slug": "medieval-cobble",
        "id": "mc-at-road-medieval-cobble",
        "groupId": "mc:at-road-medieval-cobble",
        "name": "중세 자갈길·코블스톤 (8방 오토타일)",
        "en": "Medieval Cobblestone Road",
        "edgeStyle": "cobble_edge",
        "outerKind": "grass_lawn",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "중세", "자갈길", "코블스톤", "판타지", "성채길", "medieval", "cobble", "fantasy"],
        "keywords": ["중세", "중세시대", "중세길", "자갈길", "코블스톤", "판타지", "성채길", "medieval", "cobble", "cobblestone", "fantasy"],
    },
    {
        "slug": "medieval-dirt",
        "id": "mc-at-road-medieval-dirt",
        "groupId": "mc:at-road-medieval-dirt",
        "name": "중세 마차 흙길 (비포장 8방 오토타일)",
        "en": "Medieval Wagon Dirt Road",
        "edgeStyle": "organic_verge",
        "outerKind": "grass_lawn",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "마차길", "중세흙길", "흙길", "비포장", "wagon", "dirt-road", "medieval-dirt"],
        "keywords": ["마차길", "중세흙길", "비포장길", "시골흙길", "wagon", "medieval-dirt", "country-dirt"],
    },
    {
        "slug": "ancient-ruin",
        "id": "mc-at-road-ancient-ruin",
        "groupId": "mc:at-road-ancient-ruin",
        "name": "고대 유적 이끼 석판길 (8방 오토타일)",
        "en": "Ancient Ruin Flagstone Path",
        "edgeStyle": "cobble_edge_moss",
        "outerKind": "forest_moss",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "고대유적", "유적", "이끼돌길", "신전길", "석판길", "ruins", "ancient", "temple"],
        "keywords": ["고대유적", "유적", "유적지", "이끼돌길", "신전길", "석판길", "던전길", "ruins", "ancient", "temple", "dungeon-road"],
    },
    {
        "slug": "east-asian",
        "id": "mc-at-road-east-asian",
        "groupId": "mc:at-road-east-asian",
        "name": "동양·조선·무림 박석길 (8방 오토타일)",
        "en": "East Asian Stone Palace Road",
        "edgeStyle": "cobble_edge",
        "outerKind": "jade_turf",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "조선", "무림", "사극", "박석길", "한옥길", "동양", "joseon", "murim", "oriental"],
        "keywords": ["조선", "무림", "사극", "박석길", "한옥길", "동양길", "황토박석", "joseon", "murim", "oriental", "hanok"],
    },
    {
        "slug": "desert-sand",
        "id": "mc-at-road-desert-sand",
        "groupId": "mc:at-road-desert-sand",
        "name": "사막·오아시스 사암길 (8방 오토타일)",
        "en": "Desert Sandstone Trail",
        "edgeStyle": "organic_verge",
        "outerKind": "desert_sand",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "사막길", "모래길", "오아시스", "사암길", "desert", "oasis", "dune"],
        "keywords": ["사막", "사막길", "모래길", "오아시스", "사암길", "desert", "oasis", "dune", "sand-road"],
    },
    {
        "slug": "cyber-metal",
        "id": "mc-at-road-cyber-metal",
        "groupId": "mc:at-road-cyber-metal",
        "name": "SF·사이버펑크 금속 도로 (8방 오토타일)",
        "en": "Sci-Fi Cyber Metal Deck Road",
        "edgeStyle": "deck_metal",
        "outerKind": "tech_deck",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "사이버펑크", "SF", "미래도시", "금속도로", "cyberpunk", "scifi", "futuristic"],
        "keywords": ["사이버펑크", "SF", "미래도시", "금속도로", "우주정거장", "cyberpunk", "scifi", "cyber", "futuristic", "metal-road"],
    },
    {
        "slug": "boardwalk",
        "id": "mc-at-road-boardwalk",
        "groupId": "mc:at-road-boardwalk",
        "name": "목재 판자길·부두 보드워크 (8방 오토타일)",
        "en": "Timber Plank Boardwalk",
        "edgeStyle": "deck_wood",
        "outerKind": "marsh_grass",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "판자길", "나무길", "부두", "보드워크", "습지", "boardwalk", "plank", "pier", "swamp"],
        "keywords": ["판자길", "나무길", "부두", "보드워크", "습지", "늪지", "boardwalk", "plank", "pier", "swamp", "dock"],
    },
    {
        "slug": "gravel",
        "id": "mc-at-road-gravel",
        "groupId": "mc:at-road-gravel",
        "name": "시골 자갈길·농로 (8방 오토타일)",
        "en": "Country Gravel Lane",
        "edgeStyle": "organic_verge",
        "outerKind": "grass_lawn",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "자갈길", "농로", "시골길", "오솔길", "gravel", "rural", "country", "trail"],
        "keywords": ["농로", "시골길", "자갈오솔길", "등산로", "산책로", "gravel", "rural", "country", "trail"],
    },
    {
        "slug": "lava-ash",
        "id": "mc-at-road-lava-ash",
        "groupId": "mc:at-road-lava-ash",
        "name": "화산·마왕성 흑요석 길 (8방 오토타일)",
        "en": "Volcanic Obsidian Road",
        "edgeStyle": "cobble_edge_lava",
        "outerKind": "volcanic_ash",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "화산", "용암길", "마왕성", "흑요석", "지옥", "volcano", "lava", "obsidian", "demon"],
        "keywords": ["화산", "용암", "용암길", "마왕성", "흑요석", "지옥", "volcano", "lava", "obsidian", "demon", "hell"],
    },
]


# ---------------------------------------------------------------------------
# Outer Ground Textures (all strictly fable-city.json locked)
# ---------------------------------------------------------------------------

def _make_outer_tex(kind: str) -> np.ndarray:
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    for y in range(T):
        for x in range(T):
            h = _h2(x, y, 31)
            if kind == "grass_lawn":
                arr[y, x] = rc("lawn", 2) if h < 34 else (rc("lawn", 4) if h > 220 else rc("lawn", 3))
            elif kind == "weathered_earth":
                arr[y, x] = rc("moss", 1) if h < 32 else (rc("moss", 3) if h > 224 else rc("moss", 2))
            elif kind == "overgrown_earth":
                arr[y, x] = rc("foliage", 1) if h < 38 else (rc("foliage", 3) if h > 222 else rc("foliage", 2))
            elif kind == "dark_overgrown":
                arr[y, x] = rc("foliage", 0) if h < 36 else (rc("foliage", 2) if h > 224 else rc("foliage", 1))
            elif kind == "badlands_dust":
                arr[y, x] = rc("aka", 3) if h < 34 else (rc("cedar", 4) if h > 218 else rc("earth", 3))
            elif kind == "snow_ground":
                arr[y, x] = rc("coolwhite", 4) if h < 28 else (rc("white", 6) if h > 212 else rc("coolwhite", 5))
            elif kind == "wet_concrete":
                arr[y, x] = rc("kuro", 1) if h < 30 else (rc("kuro", 3) if h > 228 else rc("kuro", 2))
            elif kind == "forest_moss":
                arr[y, x] = rc("midori", 1) if h < 34 else (rc("midori", 3) if h > 224 else rc("midori", 2))
            elif kind == "jade_turf":
                arr[y, x] = rc("midori", 2) if h < 36 else (rc("midori", 4) if h > 220 else rc("midori", 3))
            elif kind == "desert_sand":
                wave = int(round(1.1 * math.sin(2.0 * math.pi * x / 16.0)))
                band = (y + wave) % 8
                if band == 0 and h < 165:
                    arr[y, x] = rc("straw", 3)
                elif band == 1 and h > 95:
                    arr[y, x] = rc("straw", 5)
                else:
                    arr[y, x] = rc("straw", 4)
            elif kind == "tech_deck":
                if x % 8 == 0 or y % 8 == 0:
                    arr[y, x] = rc("kuro", 0)
                else:
                    arr[y, x] = rc("kuro", 1) if h < 32 else rc("kuro", 2)
            elif kind == "marsh_grass":
                arr[y, x] = rc("midori", 1) if h < 36 else (rc("midori", 3) if h > 224 else rc("midori", 2))
            elif kind == "volcanic_ash":
                arr[y, x] = rc("kuro", 0) if h < 42 else (rc("kuro", 2) if h > 228 else rc("kuro", 1))
            else:
                arr[y, x] = rc("lawn", 3)
    return arr


# ---------------------------------------------------------------------------
# Interior Surface Base + 4 Rich Detail Variants per Road Slug
# ---------------------------------------------------------------------------

def _draw_crack_polyline(
    arr: np.ndarray,
    pts: list[tuple[int, int]],
    c_dark: tuple[int, int, int, int],
    c_hi: tuple[int, int, int, int],
    *,
    moss: tuple[int, int, int, int] | None = None,
) -> None:
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = int(round(x0 + (x1 - x0) * (s / steps)))
            y = int(round(y0 + (y1 - y0) * (s / steps)))
            _set(arr, x, y, c_dark)
            if y + 1 < T and arr[y + 1, x, 3] == 255:
                _set(arr, x, y + 1, c_hi)
            if moss and (x + y) % 3 == 0:
                _set(arr, x + 1, y, moss)


def _make_interior_variants(slug: str) -> list[np.ndarray]:
    """Return 5 unique 16x16 interior tiles: [v0_base, v1_detailA, v2_detailB, v3_detailC, v4_subtle]."""
    v0 = np.zeros((T, T, 4), dtype=np.uint8)

    if slug in ("urban-asphalt", "damaged", "apocalypse", "zombieland"):
        r = ramp("tarmac" if slug == "urban-asphalt" else "asphalt")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 7 + len(slug))
                v0[y, x] = r[1] if h < 28 else (r[3] if h > 226 else r[2])
        v4 = v0.copy()
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 91)
                if h < 20:
                    v4[y, x] = r[1]
                elif h > 235:
                    v4[y, x] = r[3]

        if slug == "urban-asphalt":
            v1 = v0.copy()
            # Subtle manhole / utility cover on v1
            _fill(v1, 5, 5, 11, 11, rc("steel", 1))
            _fill(v1, 6, 6, 10, 10, rc("steel", 2))
            _set(v1, 7, 7, rc("steel", 3))
            _set(v1, 9, 8, rc("steel", 0))
            v2 = v0.copy()
            # Subtle tar-patch seam
            _fill(v2, 3, 7, 13, 8, r[1])
            _fill(v2, 3, 8, 13, 9, r[3])
            v3 = v4.copy()
            return [v0, v1, v2, v3, v4]

        if slug == "damaged":
            # v1: Deep jagged branching crack
            v1 = v0.copy()
            _draw_crack_polyline(v1, [(2, 3), (6, 6), (9, 10), (13, 13)], r[0], r[4])
            _draw_crack_polyline(v1, [(6, 6), (11, 4)], r[0], r[3])
            # v2: Sunken dark pothole with exposed gravel bed & sunlit south rim
            v2 = v0.copy()
            for y in range(4, 12):
                for x in range(3, 13):
                    d = ((x - 7.5) / 4.2) ** 2 + ((y - 7.5) / 3.2) ** 2
                    if d <= 0.55:
                        v2[y, x] = rc("earth", 1) if (x + y) % 3 else rc("stone", 2)
                    elif d <= 0.88:
                        v2[y, x] = r[0]
                    elif d <= 1.15 and y >= 8:
                        v2[y, x] = r[4]
            # v3: Tar patch + minor hairline fissure + edge grit
            v3 = v0.copy()
            _fill(v3, 3, 4, 12, 11, r[1])
            _draw_crack_polyline(v3, [(3, 4), (12, 4), (12, 11)], r[0], r[3])
            _set(v3, 6, 12, rc("stone", 3))
            _set(v3, 10, 2, rc("stone", 3))
            return [v0, v1, v2, v3, v4]

        if slug == "apocalypse":
            # Shattered asphalt + creeping green moss/weeds + concrete rubble chunks!
            v1 = v0.copy()
            _draw_crack_polyline(v1, [(1, 4), (6, 7), (10, 12), (14, 13)], r[0], r[4], moss=rc("foliage", 3))
            _draw_crack_polyline(v1, [(6, 7), (12, 3)], r[0], r[3], moss=rc("foliage", 4))
            # v2: Buckled asphalt slab with lush weed clump bursting out
            v2 = v0.copy()
            _draw_crack_polyline(v2, [(3, 2), (7, 8), (5, 14)], r[0], r[4])
            for wx, wy, col in (
                (6, 8, rc("foliage", 1)), (7, 7, rc("foliage", 3)), (8, 7, rc("foliage", 4)),
                (7, 6, rc("foliage", 5)), (9, 8, rc("foliage", 2)), (8, 9, rc("moss", 3)),
                (5, 9, rc("moss", 2)), (6, 10, rc("foliage", 2)),
            ):
                _set(v2, wx, wy, col)
            # v3: Scattered concrete rubble & broken faded yellow stripe fragment
            v3 = v0.copy()
            _fill(v3, 2, 7, 7, 9, rc("yellow", 2))
            _fill(v3, 2, 7, 5, 8, rc("yellow", 3))
            _fill(v3, 9, 4, 12, 7, rc("concrete", 3))
            _set(v3, 9, 4, rc("concrete", 5))
            _set(v3, 11, 6, rc("concrete", 1))
            _fill(v3, 11, 11, 14, 13, rc("stone", 3))
            _set(v3, 13, 12, rc("stone", 1))
            # v4: Subtle weathered crack + moss specks
            _draw_crack_polyline(v4, [(10, 2), (13, 6)], r[0], r[3], moss=rc("moss", 2))
            return [v0, v1, v2, v3, v4]

        # zombieland: Fractured dark tarmac + tangled moss + dark crimson/rust hazard stains + debris!
        v1 = v0.copy()
        _draw_crack_polyline(v1, [(2, 2), (7, 7), (12, 13)], r[0], r[3], moss=rc("moss", 2))
        # Dark rust/crimson biohazard splatter stain (tactful 16-bit dark-red/maple tones)
        for sx, sy, col in (
            (9, 4, rc("maple", 1)), (10, 4, rc("maple", 2)), (10, 5, rc("maple", 1)),
            (11, 5, rc("red", 1)), (9, 5, rc("maple", 0)), (12, 3, rc("maple", 2)),
        ):
            _set(v1, sx, sy, col)
        v2 = v0.copy()
        # Overgrown dark weeds + shattered pothole
        for y in range(5, 11):
            for x in range(4, 11):
                if ((x - 7) ** 2 + (y - 8) ** 2) <= 9:
                    v2[y, x] = r[0]
        for wx, wy, col in (
            (5, 7, rc("foliage", 2)), (6, 6, rc("foliage", 3)), (7, 6, rc("moss", 3)),
            (8, 8, rc("foliage", 1)), (9, 7, rc("moss", 2)),
        ):
            _set(v2, wx, wy, col)
        v3 = v0.copy()
        # Drag streak / rusted scrap & cracked lane paint
        _fill(v3, 2, 10, 9, 12, rc("maple", 1))
        _fill(v3, 4, 11, 8, 12, rc("maple", 2))
        _fill(v3, 10, 3, 13, 6, rc("brick", 2))
        _set(v3, 10, 3, rc("orange", 2))
        _draw_crack_polyline(v4, [(3, 12), (8, 9)], r[0], r[3])
        return [v0, v1, v2, v3, v4]

    if slug == "badlands":
        # Sun-bleached cracked badlands asphalt highway dusted with red desert sand (high contrast vs red-ochre wasteland!)
        st = ramp("stone")
        ar = ramp("asphalt")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 41)
                if h < 28:
                    v0[y, x] = ar[2]
                elif h > 230:
                    v0[y, x] = rc("earth", 3)
                elif h > 195:
                    v0[y, x] = st[3]
                else:
                    v0[y, x] = st[2]
        v4 = v0.copy()
        for y in range(T):
            for x in range(T):
                if _h2(x, y, 109) > 215:
                    v4[y, x] = rc("earth", 3)
        # v1: Deep sun-cracked highway fissure with red dust settled inside
        v1 = v0.copy()
        _draw_crack_polyline(v1, [(1, 4), (7, 7), (14, 5)], ar[0], rc("earth", 3))
        _draw_crack_polyline(v1, [(7, 7), (10, 14)], ar[0], st[4])
        # v2: Red sand drift & eroded asphalt patch
        v2 = v0.copy()
        for y in range(4, 13):
            for x in range(2, 14):
                if ((x - 8.0) ** 2 / 22 + (y - 8.5) ** 2 / 11) <= 1.0:
                    v2[y, x] = rc("earth", 3) if (x + y) % 3 else rc("aka", 3)
        # v3: Faded sun-bleached yellow highway dash fragment + red pebbles
        v3 = v0.copy()
        _fill(v3, 2, 7, 9, 9, rc("yellow", 2))
        _fill(v3, 3, 7, 8, 8, rc("straw", 4))
        for px_i, py_i in ((11, 4), (5, 12)):
            _fill(v3, px_i, py_i, px_i + 2, py_i + 2, rc("cedar", 4))
            _set(v3, px_i + 1, py_i + 1, ar[0])
        return [v0, v1, v2, v3, v4]

    if slug == "snow":
        # Packed winter snow-and-slate road with subtle frosted tire tracks & organic ice glints
        cr = ramp("coolwhite")
        ar = ramp("asphalt")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 53)
                v0[y, x] = cr[2] if h < 28 else (cr[4] if h > 222 else cr[3])
        v4 = v0.copy()
        for y in range(T):
            for x in range(T):
                if _h2(x, y, 127) > 224:
                    v4[y, x] = cr[5]
        # v1: Organic melted slushy road wheel-track patch (irregular oval, not a dot)
        v1 = v0.copy()
        for y in range(4, 13):
            for x in range(2, 14):
                d = ((x - 7.5) ** 2 / 24 + (y - 8.0) ** 2 / 9)
                if d <= 0.72:
                    v1[y, x] = ar[4] if (x + y) % 3 else ar[3]
                elif d <= 1.0:
                    v1[y, x] = cr[1]
        # v2: Diagonal ice-glaze sheen (soft organic crystal streak)
        v2 = v0.copy()
        for i in range(8):
            _set(v2, 3 + i, 5 + i // 2, rc("glass", 5))
            _set(v2, 4 + i, 5 + i // 2, rc("white", 6))
            _set(v2, 3 + i, 6 + i // 2, cr[4])
        # v3: Soft wind-blown curved snowdrift mound
        v3 = v0.copy()
        for y in range(4, 11):
            for x in range(2, 14):
                d = ((x - 8.0) ** 2 / 24 + (y - 7.5) ** 2 / 8)
                if d <= 0.65:
                    v3[y, x] = rc("white", 6)
                elif d <= 1.0:
                    v3[y, x] = cr[5] if y < 8 else cr[2]
        return [v0, v1, v2, v3, v4]

    if slug == "wet-neon":
        # Glossy dark rain-slicked tarmac with organic wavy cyan/pink/amber neon reflections!
        kr = ramp("kuro")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 61)
                v0[y, x] = kr[0] if h < 26 else (kr[2] if h > 222 else kr[1])
        v4 = v0.copy()
        for y in range(T):
            for x in range(T):
                if _h2(x, y, 149) > 235:
                    v4[y, x] = rc("glass", 2)
        # v1: Wavy cyan rain-puddle shimmer
        v1 = v0.copy()
        for y in range(4, 13):
            for x in range(2, 14):
                d = ((x - 7.5) ** 2 / 28 + (y - 8.0) ** 2 / 12)
                if d <= 1.0:
                    v1[y, x] = rc("glass", 1)
                    if y in (6, 9) and 4 <= x <= 11:
                        v1[y, x] = rc("teal", 3) if x % 2 == 0 else rc("glass", 4)
                    elif y == 7 and 5 <= x <= 10:
                        v1[y, x] = rc("teal", 4)
        # v2: Wavy magenta/pink neon puddle reflection
        v2 = v0.copy()
        for y in range(4, 12):
            for x in range(3, 13):
                d = ((x - 8.0) ** 2 / 20 + (y - 8.0) ** 2 / 11)
                if d <= 1.0:
                    v2[y, x] = rc("navy", 1)
                    if y in (6, 8) and 5 <= x <= 10:
                        v2[y, x] = rc("pink", 3) if x % 2 else rc("pink", 2)
                    elif y == 7 and 6 <= x <= 9:
                        v2[y, x] = rc("pink", 4)
        # v3: Soft amber/gold wet light shimmer
        v3 = v0.copy()
        for y in range(5, 12):
            for x in range(3, 14):
                d = ((x - 8.5) ** 2 / 24 + (y - 8.0) ** 2 / 9)
                if d <= 1.0:
                    v3[y, x] = rc("kuro", 2)
                    if y == 7 and 5 <= x <= 11:
                        v3[y, x] = rc("orange", 3)
                    elif y == 8 and 6 <= x <= 10:
                        v3[y, x] = rc("yellow", 3)
        return [v0, v1, v2, v3, v4]

    if slug == "medieval-cobble":
        # Rounded hand-laid medieval river-stone cobblestones!
        fr = ramp("flagstone")
        sr = ramp("stone")
        for y in range(T):
            band = y // 4
            off = 3 if band % 2 else 0
            for x in range(T):
                lx = (x + off) % 5
                ly = y % 4
                stone_id = _h2((x + off) // 5, band, 73)
                if ly == 0 or lx == 0:
                    v0[y, x] = fr[1]
                elif ly == 1 and lx in (1, 2):
                    v0[y, x] = sr[5] if stone_id > 180 else fr[4]
                elif ly == 3 or lx == 4:
                    v0[y, x] = fr[2]
                else:
                    v0[y, x] = sr[4] if stone_id < 70 else fr[3]
        v4 = v0.copy()
        # v1: Mossy stone joint
        v1 = v0.copy()
        for mx, my in ((4, 4), (5, 4), (5, 5), (10, 8), (11, 8)):
            _set(v1, mx, my, rc("moss", 2))
        # v2: Slightly lighter highlight cobble patch
        v2 = v0.copy()
        _fill(v2, 6, 5, 10, 8, sr[5])
        _fill(v2, 6, 7, 10, 8, fr[2])
        # v3: Warm ochre earth settling in cobble gap
        v3 = v0.copy()
        for ex, ey in ((3, 8), (4, 8), (8, 12), (9, 12), (12, 4)):
            _set(v3, ex, ey, rc("earth", 2))
        return [v0, v1, v2, v3, v4]

    if slug == "medieval-dirt":
        # Warm packed medieval dirt road with pebbles & wagon wheel ruts
        er = ramp("earth")
        cr = ramp("cedar")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 83)
                v0[y, x] = er[1] if h < 30 else (er[4] if h > 224 else (er[3] if h > 165 else er[2]))
        v4 = v0.copy()
        # v1: Scattered river pebbles
        v1 = v0.copy()
        for px_i, py_i in ((4, 5), (11, 4), (7, 11)):
            _fill(v1, px_i, py_i, px_i + 2, py_i + 2, rc("stone", 4))
            _set(v1, px_i + 1, py_i + 1, rc("soil", 1))
        # v2: Soft rut depression lines
        v2 = v0.copy()
        _fill(v2, 2, 5, 14, 7, er[1])
        _fill(v2, 2, 10, 14, 12, er[1])
        _fill(v2, 2, 7, 14, 8, cr[4])
        # v3: Tiny roadside clover/grass tuft
        v3 = v0.copy()
        _set(v3, 6, 8, rc("foliage", 2))
        _set(v3, 7, 7, rc("foliage", 4))
        _set(v3, 8, 8, rc("foliage", 3))
        return [v0, v1, v2, v3, v4]

    if slug == "ancient-ruin":
        # Oversized weathered ancient temple flagstones with moss & carved fissures
        sr = ramp("stone")
        fr = ramp("flagstone")
        for y in range(T):
            off = 8 if y >= 8 else 0
            for x in range(T):
                lx = (x + off) % 16
                ly = y % 8
                h = _h2(x, y, 97)
                if ly == 0 or lx == 0:
                    v0[y, x] = fr[0]
                elif ly == 1 or lx == 1:
                    v0[y, x] = sr[5] if h > 90 else fr[4]
                elif h < 28:
                    v0[y, x] = fr[2]
                else:
                    v0[y, x] = fr[3]
        v4 = v0.copy()
        # v1: Cracked flagstone with moss creeping along fissure
        v1 = v0.copy()
        _draw_crack_polyline(v1, [(2, 2), (7, 5), (11, 7)], fr[0], sr[5], moss=rc("moss", 3))
        # v2: Lush emerald moss carpet patch in stone corner
        v2 = v0.copy()
        for mx, my, col in (
            (1, 8, rc("moss", 1)), (2, 8, rc("moss", 2)), (3, 8, rc("moss", 3)),
            (2, 9, rc("moss", 3)), (3, 9, rc("moss", 4)), (4, 9, rc("moss", 2)),
            (1, 10, rc("moss", 1)), (2, 10, rc("moss", 2)),
        ):
            _set(v2, mx, my, col)
        # v3: Faint ancient carved geometric spiral/rune stone
        v3 = v0.copy()
        for rx, ry in ((5, 3), (6, 3), (7, 3), (7, 4), (7, 5), (6, 5), (5, 5), (5, 4)):
            _set(v3, rx, ry, fr[1])
        _set(v3, 6, 4, rc("teal", 3))
        return [v0, v1, v2, v3, v4]

    if slug == "east-asian":
        # Traditional Korean/East Asian granite palace flagstones (박석길)
        kr = ramp("kinari")
        sr = ramp("stone")
        for y in range(T):
            off = 8 if y >= 8 else 0
            for x in range(T):
                lx = (x + off) % 8
                ly = y % 8
                h = _h2(x, y, 107)
                if ly == 0 or lx == 0:
                    v0[y, x] = sr[2]
                elif ly == 1 or lx == 1:
                    v0[y, x] = kr[4]
                elif h < 30:
                    v0[y, x] = sr[4]
                elif h > 225:
                    v0[y, x] = kr[5]
                else:
                    v0[y, x] = kr[3]
        v4 = v0.copy()
        v1 = v0.copy()
        _draw_crack_polyline(v1, [(2, 2), (6, 6)], sr[1], kr[5])
        v2 = v0.copy()
        for mx, my in ((0, 4), (1, 4), (8, 8), (8, 9)):
            _set(v2, mx, my, rc("midori", 3))
        v3 = v0.copy()
        # Subtle warm ochre dust settling in slab seam
        _fill(v3, 1, 7, 7, 8, rc("earth", 3))
        return [v0, v1, v2, v3, v4]

    if slug == "desert-sand":
        # Sun-baked desert sandstone path with warm golden sand drifts
        cr = ramp("cream")
        cd = ramp("cedar")
        for y in range(T):
            off = 4 if (y // 4) % 2 else 0
            for x in range(T):
                lx = (x + off) % 8
                ly = y % 4
                h = _h2(x, y, 113)
                if ly == 0 or lx == 0:
                    v0[y, x] = cd[3]
                elif ly == 1:
                    v0[y, x] = cr[4]
                elif h < 30:
                    v0[y, x] = cd[4]
                else:
                    v0[y, x] = cd[5]
        v4 = v0.copy()
        # v1: Wind-blown golden sand drift over sandstone corner
        v1 = v0.copy()
        for y in range(10, 15):
            for x in range(2, 12):
                if (x + y) % 3 != 0:
                    v1[y, x] = rc("straw", 4)
        # v2: Cracked dry sandstone slab
        v2 = v0.copy()
        _draw_crack_polyline(v2, [(3, 5), (8, 7), (12, 10)], cd[1], cr[5])
        # v3: Subtle desert stone pebble cluster
        v3 = v0.copy()
        _fill(v3, 6, 6, 8, 8, cr[5])
        _set(v3, 7, 7, cd[2])
        return [v0, v1, v2, v3, v4]

    if slug == "cyber-metal":
        # Brushed dark-steel modular deck panels with cyan/amber tech seams
        st = ramp("steel")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 131)
                if x == 0 or y == 0:
                    v0[y, x] = st[0]
                elif x == 1 or y == 1:
                    v0[y, x] = st[3]
                elif h < 22:
                    v0[y, x] = st[1]
                else:
                    v0[y, x] = st[2]
        v4 = v0.copy()
        # v1: Glowing cyan guide LED strip inset
        v1 = v0.copy()
        _fill(v1, 4, 7, 12, 9, rc("teal", 3))
        _fill(v1, 5, 7, 11, 8, rc("teal", 5))
        # v2: Floor ventilation grate
        v2 = v0.copy()
        for gy in range(4, 12, 2):
            _fill(v2, 4, gy, 12, gy + 1, st[0])
            _fill(v2, 4, gy + 1, 12, gy + 2, st[4])
        # v3: Hazard yellow corner chevron
        v3 = v0.copy()
        _fill(v3, 2, 12, 6, 14, rc("yellow", 3))
        _fill(v3, 7, 12, 11, 14, rc("kuro", 1))
        return [v0, v1, v2, v3, v4]

    if slug == "boardwalk":
        # Horizontal weathered cedar timber planks with iron nail heads
        cd = ramp("cedar")
        wd = ramp("wood")
        for y in range(T):
            band = y // 4
            joint_x = (band * 7 + 5) % 16
            for x in range(T):
                ly = y % 4
                h = _h2(x, y, 137)
                if ly == 0 or x == joint_x:
                    v0[y, x] = wd[1]
                elif ly == 1:
                    v0[y, x] = cd[4] if h > 40 else cd[5]
                elif ly == 3:
                    v0[y, x] = cd[2]
                else:
                    v0[y, x] = cd[3] if h > 45 else cd[4]
        v4 = v0.copy()
        # v1: Iron nail heads at plank ends
        v1 = v0.copy()
        for nx, ny in ((2, 2), (13, 2), (2, 10), (13, 10)):
            _set(v1, nx, ny, rc("kuro", 1))
        # v2: Slightly darker weathered replacement plank
        v2 = v0.copy()
        _fill(v2, 0, 5, 16, 8, wd[3])
        _fill(v2, 0, 5, 16, 6, wd[4])
        # v3: Tiny moss sprig poking between boards
        v3 = v0.copy()
        _set(v3, 7, 8, rc("moss", 3))
        _set(v3, 8, 8, rc("moss", 4))
        return [v0, v1, v2, v3, v4]

    if slug == "gravel":
        # Textured mixed country gravel / crushed stone lane
        st = ramp("stone")
        co = ramp("concrete")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 151)
                if h < 42:
                    v0[y, x] = st[3]
                elif h < 95:
                    v0[y, x] = co[3]
                elif h > 215:
                    v0[y, x] = co[5]
                elif h > 165:
                    v0[y, x] = st[5]
                else:
                    v0[y, x] = co[4]
        v4 = v0.copy()
        v1 = v0.copy()
        for px_i, py_i in ((3, 5), (10, 4), (6, 11), (12, 10)):
            _fill(v1, px_i, py_i, px_i + 2, py_i + 2, co[5])
            _set(v1, px_i + 1, py_i + 1, st[2])
        v2 = v0.copy()
        _fill(v2, 4, 6, 11, 10, rc("earth", 3))
        for x in range(5, 10, 2):
            _set(v2, x, 8, co[4])
        v3 = v0.copy()
        _set(v3, 5, 7, rc("lawn", 2))
        _set(v3, 6, 6, rc("lawn", 4))
        _set(v3, 7, 7, rc("lawn", 3))
        return [v0, v1, v2, v3, v4]

    # lava-ash: Charred obsidian basalt slabs with glowing magma fissures!
    kr = ramp("kuro")
    for y in range(T):
        off = 4 if (y // 8) % 2 else 0
        for x in range(T):
            lx = (x + off) % 8
            ly = y % 8
            h = _h2(x, y, 163)
            if ly == 0 or lx == 0:
                v0[y, x] = kr[0]
            elif ly == 1 or lx == 1:
                v0[y, x] = kr[3]
            elif h < 35:
                v0[y, x] = kr[1]
            else:
                v0[y, x] = kr[2]
    v4 = v0.copy()
    # v1: Glowing magma-orange crack between basalt slabs
    v1 = v0.copy()
    _draw_crack_polyline(v1, [(2, 7), (7, 8), (13, 7)], rc("orange", 3), rc("red", 2))
    _set(v1, 7, 8, rc("yellow", 4))
    # v2: Smoldering volcanic ember fissure
    v2 = v0.copy()
    _draw_crack_polyline(v2, [(4, 2), (6, 8), (5, 14)], rc("red", 3), rc("orange", 2))
    _set(v2, 6, 8, rc("orange", 4))
    # v3: Ash-dusted basalt stone
    v3 = v0.copy()
    _fill(v3, 5, 3, 11, 7, kr[4])
    _set(v3, 7, 5, kr[5])
    return [v0, v1, v2, v3, v4]


# ---------------------------------------------------------------------------
# 5 Specialized 47-Blob Edge Sculptors (strictly locked palette!)
# ---------------------------------------------------------------------------

ORGANIC_PROF = {
    "N": [2, 2, 3, 3, 2, 2, 2, 3, 3, 2, 2, 1, 2, 2, 3, 2],
    "S": [2, 2, 1, 2, 2, 3, 3, 2, 2, 2, 3, 3, 2, 2, 2, 2],
    "W": [2, 2, 2, 3, 3, 2, 2, 2, 1, 2, 2, 3, 3, 2, 2, 2],
    "E": [2, 3, 2, 2, 2, 1, 2, 2, 3, 3, 2, 2, 2, 3, 2, 2],
}


def _inside_slab_mask(m: int, *, pad_n: int = 2, pad_s: int = 4, pad_w: int = 2, pad_e: int = 2) -> np.ndarray:
    n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
    ne, se, sw, nw = bool(m & 16), bool(m & 32), bool(m & 64), bool(m & 128)
    mask = np.zeros((T, T), dtype=bool)
    max_y = T - 1 - pad_s
    max_x = T - 1 - pad_e
    for y in range(T):
        for x in range(T):
            ok = True
            if not n and y < pad_n:
                ok = False
            if not w and x < pad_w:
                ok = False
            if not e and x > max_x:
                ok = False
            if not s and y > max_y:
                ok = False
            # Rounded outer corners
            if not n and not w and (x + y < pad_w + pad_n + 1):
                ok = False
            if not n and not e and ((15 - x) + y < pad_e + pad_n + 1):
                ok = False
            if not s and not w and (x + (max_y - y) < pad_w + 1):
                ok = False
            if not s and not e and ((15 - x) + (max_y - y) < pad_e + 1):
                ok = False
            # Inner concave corners
            if n and w and not nw and x < pad_w and y < pad_n:
                ok = False
            if n and e and not ne and x > max_x and y < pad_n:
                ok = False
            if s and w and not sw and x < pad_w and y > max_y:
                ok = False
            if s and e and not se and x > max_x and y > max_y:
                ok = False
            mask[y, x] = ok
    return mask


def _build_curb34_blobs(in_tex: np.ndarray, out_tex: np.ndarray, mode: str) -> dict[int, np.ndarray]:
    if mode == "curb34_snow":
        c_hi, c_mid, c_sh, c_line, c_shad = rc("white", 6), rc("coolwhite", 5), rc("coolwhite", 3), rc("coolwhite", 1), rc("coolwhite", 2)
    elif mode == "curb34_neon":
        c_hi, c_mid, c_sh, c_line, c_shad = rc("teal", 4), rc("steel", 3), rc("steel", 1), rc("kuro", 0), rc("kuro", 0)
    else:
        c_hi, c_mid, c_sh, c_line, c_shad = rc("concrete", 5), rc("concrete", 4), rc("concrete", 2), rc("concrete", 1), rc("asphalt", 1)

    chipped = mode == "curb34_chipped"
    tiles: dict[int, np.ndarray] = {}

    for m in CANON_MASKS:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        mask_in = _inside_slab_mask(m, pad_n=2, pad_s=4, pad_w=2, pad_e=2)
        cell = in_tex.copy()
        for y in range(T):
            for x in range(T):
                if mask_in[y, x]:
                    up_out = (y == 0 and not n) or (y > 0 and not mask_in[y - 1, x])
                    dn_out = (y == 15 and not s) or (y < 15 and not mask_in[y + 1, x])
                    lt_out = (x == 0 and not w) or (x > 0 and not mask_in[y, x - 1])
                    rt_out = (x == 15 and not e) or (x < 15 and not mask_in[y, x + 1])
                    chip_hit = chipped and (_h2(x, y, m + 17) < 35)
                    if chip_hit and (up_out or dn_out or lt_out or rt_out):
                        cell[y, x] = c_line
                    elif up_out or lt_out:
                        cell[y, x] = c_hi if (x + y) % 8 != 0 else c_sh
                    elif dn_out:
                        cell[y, x] = c_hi if x % 8 != 0 else c_sh
                    elif rt_out:
                        cell[y, x] = c_mid
                else:
                    above1 = y >= 1 and mask_in[y - 1, x]
                    above2 = y >= 2 and mask_in[y - 2, x]
                    above3 = y >= 3 and mask_in[y - 3, x]
                    adj = (
                        (y + 1 < T and mask_in[y + 1, x])
                        or (x > 0 and mask_in[y, x - 1])
                        or (x + 1 < T and mask_in[y, x + 1])
                    )
                    if above1:
                        cell[y, x] = c_line if x % 8 == 0 else c_mid
                    elif above2:
                        cell[y, x] = c_line if x % 8 == 0 else c_sh
                    elif above3:
                        cell[y, x] = c_shad
                    elif adj:
                        cell[y, x] = c_line
                    else:
                        cell[y, x] = out_tex[y, x]
        tiles[m] = cell
    return tiles


def _build_ruined_curb_blobs(in_tex: np.ndarray, out_tex: np.ndarray, *, stained: bool = False) -> dict[int, np.ndarray]:
    """Broken, jagged crumbled asphalt edges with moss & weeds spilling over fractured curbs."""
    c_hi, c_mid, c_sh, c_line = rc("stone", 4), rc("stone", 3), rc("stone", 1), rc("asphalt", 0)
    moss_cols = (rc("foliage", 2), rc("foliage", 3), rc("moss", 2), rc("moss", 3))
    tiles: dict[int, np.ndarray] = {}

    for m in CANON_MASKS:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        mask_in = _inside_slab_mask(m, pad_n=2, pad_s=3, pad_w=2, pad_e=2)
        # Erode jagged notches into open border so road edges look authentically shattered!
        jagged = mask_in.copy()
        for y in range(T):
            for x in range(T):
                if not mask_in[y, x]:
                    continue
                near_edge = (
                    (y > 0 and not mask_in[y - 1, x])
                    or (y + 1 < T and not mask_in[y + 1, x])
                    or (x > 0 and not mask_in[y, x - 1])
                    or (x + 1 < T and not mask_in[y, x + 1])
                )
                if near_edge and _h2(x, y, 211) < 62:
                    jagged[y, x] = False

        cell = in_tex.copy()
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 227)
                if jagged[y, x]:
                    up_out = (y == 0 and not n) or (y > 0 and not jagged[y - 1, x])
                    dn_out = (y == 15 and not s) or (y < 15 and not jagged[y + 1, x])
                    lt_out = (x == 0 and not w) or (x > 0 and not jagged[y, x - 1])
                    rt_out = (x == 15 and not e) or (x < 15 and not jagged[y, x + 1])
                    if up_out or dn_out or lt_out or rt_out:
                        if h < 85:
                            cell[y, x] = moss_cols[h % len(moss_cols)]
                        elif stained and h < 105:
                            cell[y, x] = rc("maple", 1)
                        elif up_out or lt_out:
                            cell[y, x] = c_hi
                        else:
                            cell[y, x] = c_mid
                else:
                    above1 = y >= 1 and jagged[y - 1, x]
                    above2 = y >= 2 and jagged[y - 2, x]
                    adj = (
                        (y + 1 < T and jagged[y + 1, x])
                        or (x > 0 and jagged[y, x - 1])
                        or (x + 1 < T and jagged[y, x + 1])
                    )
                    if above1:
                        cell[y, x] = moss_cols[h % 2] if h < 70 else c_sh
                    elif above2:
                        cell[y, x] = c_line if h < 140 else out_tex[y, x]
                    elif adj:
                        cell[y, x] = moss_cols[h % len(moss_cols)] if h < 90 else c_line
                    else:
                        cell[y, x] = out_tex[y, x]
        tiles[m] = cell
    return tiles


def _build_organic_blobs(in_tex: np.ndarray, out_tex: np.ndarray, slug: str) -> dict[int, np.ndarray]:
    if slug == "badlands":
        rim_dark, rim_soft, out_sh = rc("soil", 1), rc("earth", 1), rc("aka", 1)
    elif slug == "desert-sand":
        rim_dark, rim_soft, out_sh = rc("cedar", 2), rc("cedar", 4), rc("straw", 2)
    elif slug == "gravel":
        rim_dark, rim_soft, out_sh = rc("stone", 2), rc("stone", 4), rc("lawn", 1)
    else:  # medieval-dirt
        rim_dark, rim_soft, out_sh = rc("soil", 1), rc("earth", 1), rc("lawn", 1)

    tiles: dict[int, np.ndarray] = {}
    for m in CANON_MASKS:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        ne, se, sw, nw = bool(m & 16), bool(m & 32), bool(m & 64), bool(m & 128)
        cell = in_tex.copy()
        for y in range(T):
            for x in range(T):
                checks = []
                if not n:
                    checks.append(("N", y - ORGANIC_PROF["N"][x]))
                if not s:
                    checks.append(("S", (15 - y) - ORGANIC_PROF["S"][x]))
                if not w:
                    checks.append(("W", x - ORGANIC_PROF["W"][y]))
                if not e:
                    checks.append(("E", (15 - x) - ORGANIC_PROF["E"][y]))
                if not n and not w:
                    checks.append(("NW_OUT", round(3.0 - math.hypot(max(0.0, 5.5 - x), max(0.0, 5.5 - y)))))
                if not n and not e:
                    checks.append(("NE_OUT", round(3.0 - math.hypot(max(0.0, x - 9.5), max(0.0, 5.5 - y)))))
                if not s and not w:
                    checks.append(("SW_OUT", round(3.0 - math.hypot(max(0.0, 5.5 - x), max(0.0, y - 9.5)))))
                if not s and not e:
                    checks.append(("SE_OUT", round(3.0 - math.hypot(max(0.0, x - 9.5), max(0.0, y - 9.5)))))
                if n and w and not nw:
                    checks.append(("NW_IN", int(math.floor(math.hypot(x + 0.5, y + 0.5) - 3.6))))
                if n and e and not ne:
                    checks.append(("NE_IN", int(math.floor(math.hypot(15.5 - x, y + 0.5) - 3.6))))
                if s and w and not sw:
                    checks.append(("SW_IN", int(math.floor(math.hypot(x + 0.5, 15.5 - y) - 3.6))))
                if s and e and not se:
                    checks.append(("SE_IN", int(math.floor(math.hypot(15.5 - x, 15.5 - y) - 3.6))))

                best = 99
                rkind = None
                for side, mg in checks:
                    if mg < best:
                        best = mg
                        rkind = side
                h = _h2(x, y, 59)
                if best < 0:
                    cell[y, x] = out_tex[y, x]
                    if best == -1 and rkind in ("N", "W", "NW_OUT", "NW_IN") and h < 130:
                        cell[y, x] = out_sh
                elif best == 0:
                    if rkind in ("N", "W", "NW_OUT", "NW_IN"):
                        cell[y, x] = rim_dark if h < 145 else rim_soft
                    else:
                        cell[y, x] = rim_soft if h < 155 else in_tex[y, x]
                elif best == 1 and h < 55:
                    cell[y, x] = rim_soft
        tiles[m] = cell
    return tiles


def _build_cobble_edge_blobs(in_tex: np.ndarray, out_tex: np.ndarray, mode: str) -> dict[int, np.ndarray]:
    if mode == "cobble_edge_lava":
        c_hi, c_mid, c_line, accent = rc("kuro", 4), rc("kuro", 2), rc("kuro", 0), rc("orange", 3)
    elif mode == "cobble_edge_moss":
        c_hi, c_mid, c_line, accent = rc("stone", 5), rc("flagstone", 3), rc("flagstone", 0), rc("moss", 3)
    else:
        c_hi, c_mid, c_line, accent = rc("stone", 5), rc("flagstone", 3), rc("flagstone", 1), None

    tiles: dict[int, np.ndarray] = {}
    for m in CANON_MASKS:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        mask_in = _inside_slab_mask(m, pad_n=2, pad_s=3, pad_w=2, pad_e=2)
        cell = in_tex.copy()
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 173)
                if mask_in[y, x]:
                    up_out = (y == 0 and not n) or (y > 0 and not mask_in[y - 1, x])
                    dn_out = (y == 15 and not s) or (y < 15 and not mask_in[y + 1, x])
                    lt_out = (x == 0 and not w) or (x > 0 and not mask_in[y, x - 1])
                    rt_out = (x == 15 and not e) or (x < 15 and not mask_in[y, x + 1])
                    if up_out or lt_out:
                        cell[y, x] = c_line if (x + y) % 5 == 0 else c_hi
                    elif dn_out or rt_out:
                        cell[y, x] = accent if (accent and h < 65) else (c_line if (x + y) % 5 == 0 else c_mid)
                else:
                    above1 = y >= 1 and mask_in[y - 1, x]
                    above2 = y >= 2 and mask_in[y - 2, x]
                    adj = (
                        (y + 1 < T and mask_in[y + 1, x])
                        or (x > 0 and mask_in[y, x - 1])
                        or (x + 1 < T and mask_in[y, x + 1])
                    )
                    if above1:
                        cell[y, x] = c_mid if x % 5 != 0 else c_line
                    elif above2:
                        cell[y, x] = accent if (accent and h < 50) else c_line
                    elif adj:
                        cell[y, x] = accent if (accent and h < 65) else c_line
                    else:
                        cell[y, x] = out_tex[y, x]
        tiles[m] = cell
    return tiles


def _build_deck_frame_blobs(in_tex: np.ndarray, out_tex: np.ndarray, mode: str) -> dict[int, np.ndarray]:
    if mode == "deck_metal":
        c_hi, c_mid, c_sh, c_line, c_strip = rc("steel", 5), rc("steel", 3), rc("steel", 1), rc("kuro", 0), rc("teal", 4)
    else:  # deck_wood boardwalk
        c_hi, c_mid, c_sh, c_line, c_strip = rc("cedar", 5), rc("cedar", 3), rc("wood", 2), rc("wood", 0), rc("cedar", 4)

    tiles: dict[int, np.ndarray] = {}
    for m in CANON_MASKS:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        mask_in = _inside_slab_mask(m, pad_n=2, pad_s=3, pad_w=2, pad_e=2)
        cell = in_tex.copy()
        for y in range(T):
            for x in range(T):
                if mask_in[y, x]:
                    up_out = (y == 0 and not n) or (y > 0 and not mask_in[y - 1, x])
                    dn_out = (y == 15 and not s) or (y < 15 and not mask_in[y + 1, x])
                    lt_out = (x == 0 and not w) or (x > 0 and not mask_in[y, x - 1])
                    rt_out = (x == 15 and not e) or (x < 15 and not mask_in[y, x + 1])
                    if up_out or lt_out:
                        cell[y, x] = c_strip if (mode == "deck_metal" and (x + y) % 6 < 3) else c_hi
                    elif dn_out or rt_out:
                        cell[y, x] = c_strip if (mode == "deck_metal" and (x + y) % 6 < 3) else c_mid
                else:
                    above1 = y >= 1 and mask_in[y - 1, x]
                    above2 = y >= 2 and mask_in[y - 2, x]
                    adj = (
                        (y + 1 < T and mask_in[y + 1, x])
                        or (x > 0 and mask_in[y, x - 1])
                        or (x + 1 < T and mask_in[y, x + 1])
                    )
                    if above1:
                        cell[y, x] = c_mid if x % 8 != 0 else c_line
                    elif above2:
                        cell[y, x] = c_sh
                    elif adj:
                        cell[y, x] = c_line
                    else:
                        cell[y, x] = out_tex[y, x]
        tiles[m] = cell
    return tiles


def build_road_autotile_tiles(spec: dict[str, Any]) -> tuple[dict[int, np.ndarray], list[np.ndarray], np.ndarray]:
    """Return (canon_47_map, interior_5_variants, outer_tex) for one road autotile spec."""
    slug = spec["slug"]
    variants = _make_interior_variants(slug)
    in_base = variants[0]
    out_tex = _make_outer_tex(spec["outerKind"])
    estyle = spec["edgeStyle"]

    if estyle.startswith("curb34"):
        blobs = _build_curb34_blobs(in_base, out_tex, estyle)
    elif estyle.startswith("ruined_curb"):
        blobs = _build_ruined_curb_blobs(in_base, out_tex, stained=("stained" in estyle))
    elif estyle == "organic_verge":
        blobs = _build_organic_blobs(in_base, out_tex, slug)
    elif estyle.startswith("cobble_edge"):
        blobs = _build_cobble_edge_blobs(in_base, out_tex, estyle)
    elif estyle.startswith("deck_"):
        blobs = _build_deck_frame_blobs(in_base, out_tex, estyle)
    else:
        raise ValueError(f"Unknown edgeStyle: {estyle}")

    # Stamp subtle organic wear ONLY on non-repeating corner/endpoint/T-junction masks so straight
    # runs (m=5, 10) and straight outer borders never exhibit 16px repeating "zipper" cracks!
    wear_masks = {1, 2, 3, 4, 6, 8, 9, 12, 15, 47, 79, 143, 191, 223, 239, 247}
    if slug in ("damaged", "apocalypse", "zombieland", "badlands", "lava-ash"):
        for m, cell in blobs.items():
            if m not in wear_masks:
                continue
            roll = _h2(m, len(slug), 313)
            if roll > 180:
                continue
            if slug == "damaged":
                _draw_crack_polyline(cell, [(4 + (m % 3), 5), (8, 7 + (m % 2)), (11, 10)], rc("asphalt", 0), rc("asphalt", 4))
            elif slug == "apocalypse":
                _draw_crack_polyline(cell, [(4, 5 + (m % 2)), (8, 8), (11, 6 + (m % 3))], rc("asphalt", 0), rc("asphalt", 4), moss=rc("foliage", 3))
            elif slug == "zombieland":
                _draw_crack_polyline(cell, [(4, 6), (8, 8), (11, 10)], rc("asphalt", 0), rc("asphalt", 3), moss=rc("moss", 3))
                if roll < 95:
                    _set(cell, 9, 6, rc("maple", 1))
                    _set(cell, 10, 6, rc("maple", 2))
                    _set(cell, 9, 7, rc("maple", 1))
            elif slug == "badlands":
                _draw_crack_polyline(cell, [(4, 6 + (m % 2)), (8, 8), (11, 7)], rc("asphalt", 0), rc("earth", 3))
            elif slug == "lava-ash":
                if roll < 130:
                    _draw_crack_polyline(cell, [(5, 7), (8, 8), (10, 7)], rc("orange", 3), rc("red", 2))

    return blobs, variants, out_tex


# Non-repeating 4x4 interior variant index map (values 0..4)
INTERIOR_4X4_PATTERN: tuple[int, ...] = (
    0, 1, 0, 4,
    2, 0, 3, 0,
    0, 4, 0, 1,
    3, 0, 2, 0,
)


def write_road_autotile_folder(spec: dict[str, Any], out_root: Path | None = None) -> Path:
    rdir = (out_root or ROAD_AUTOTILES_ROOT) / spec["slug"]
    rdir.mkdir(parents=True, exist_ok=True)
    blobs, variants, out_tex = build_road_autotile_tiles(spec)
    for m, arr in blobs.items():
        Image.fromarray(arr, "RGBA").save(rdir / f"m_{m:03d}.png")
    for idx, arr in enumerate(variants):
        Image.fromarray(arr, "RGBA").save(rdir / f"v_{idx}.png")
    Image.fromarray(out_tex, "RGBA").save(rdir / "outer.png")
    return rdir


def render_autotile_vqa_sheet(slug: str, out_png: Path, src_root: Path | None = None) -> Path:
    """Render a 3x-zoom live autotile test map showing winding path, T-junction, crossroads, island & wide plaza."""
    rdir = (src_root or ROAD_AUTOTILES_ROOT) / slug
    blobs = {m: Image.open(rdir / f"m_{m:03d}.png").convert("RGBA") for m in CANON_MASKS}
    variants = [Image.open(rdir / f"v_{i}.png").convert("RGBA") for i in range(5)]
    outer = Image.open(rdir / "outer.png").convert("RGBA")

    # 20x14 test grid exercising ALL 47 blob topologies:
    # - 1-tile winding path, isolated 1x1 island, 2-tile road, 4x4 plaza, T-junction, crossroads, L-bends & inner corners!
    layout = [
        "....................",
        "..#...###.....####..",
        "......#.#....#####..",
        ".######.#....#####..",
        ".#......#....#####..",
        ".#.######....##.##..",
        ".#.##........##.....",
        ".#.####..######.....",
        "......#..#....#.....",
        "..#####..######.###.",
        "..#####.........#...",
        "..#####..########...",
        "..#####.............",
        "....................",
    ]
    H, W = len(layout), len(layout[0])
    canvas = Image.new("RGBA", (W * T, H * T))

    def is_on(x: int, y: int) -> bool:
        return 0 <= x < W and 0 <= y < H and layout[y][x] == "#"

    for y in range(H):
        for x in range(W):
            if not is_on(x, y):
                canvas.paste(outer, (x * T, y * T))
                continue
            m = 0
            if is_on(x, y - 1): m |= 1
            if is_on(x + 1, y): m |= 2
            if is_on(x, y + 1): m |= 4
            if is_on(x - 1, y): m |= 8
            if is_on(x + 1, y - 1): m |= 16
            if is_on(x + 1, y + 1): m |= 32
            if is_on(x - 1, y + 1): m |= 64
            if is_on(x - 1, y - 1): m |= 128
            cm = canon_mask(m)
            if cm == 255:
                vidx = INTERIOR_4X4_PATTERN[(y % 4) * 4 + (x % 4)]
                canvas.paste(variants[vidx], (x * T, y * T))
            else:
                canvas.paste(blobs[cm], (x * T, y * T))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.resize((W * T * 3, H * T * 3), Image.NEAREST).save(out_png)
    return out_png


def build_all_road_autotiles(vqa_dir: Path | None = None) -> dict[str, Any]:
    pal = load_palette(PAL_PATH)
    summary: dict[str, Any] = {}
    errors: list[str] = []

    for spec in ROAD_AUTOTILE_SPECS:
        slug = spec["slug"]
        rdir = write_road_autotile_folder(spec)
        bad = 0
        for p in sorted(rdir.glob("*.png")):
            rep = verify_part_image(p, pal, max_interior_dark0_ratio=0.75)
            if not rep.ok:
                bad += 1
                errors.append(f"{slug}/{p.name}: {rep.errors}")
        if vqa_dir is not None:
            render_autotile_vqa_sheet(slug, vqa_dir / f"{slug}_sheet.png")
        summary[slug] = {"tiles": 53, "errors": bad}

    if errors:
        raise RuntimeError("Road autotile verification failed:\n" + "\n".join(errors[:25]))
    return summary
