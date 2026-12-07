"""Pack E — 12 Outdoor Biome & Indoor Floor 8-Way 47-Blob Autotiles (`object-gen-v2 terrain`).

Generates 6 outdoor biome floors (autumn-leaves, forest-moss, farmland-soil, beach-sand,
volcanic-crater, snow-turf) and 6 indoor floors (wood-parquet, tatami-mat, marble-floor,
checker-tile, red-carpet, factory-concrete), each with 47 canonical 8-way blob masks
(`m_000..m_255`), 5 interior variation tiles (`v_0..v_4`), and 1 matching `outer.png`.

Strictly adheres to the Figure-Ground Calmness Law (`m_255 std <= 12.5, grad <= 10.5`,
`outer std <= 9.5, grad <= 8.5`, `fable-city.json` palette lock `pv=0, av=0, #000000=0px`).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .terrain_packs import (
    CANON_MASKS,
    T,
    TerrainPackDef,
    h2,
    inside_slab_mask,
    make_outer_tex,
    outer_shadow_color,
    rc,
    set_px,
)

BIOME_PACK_SPECS: list[dict[str, Any]] = [
    # ── 6 Outdoor Biomes ──
    {
        "slug": "autumn-leaves",
        "id": "mc-at-biome-autumn-leaves",
        "groupId": "mc:at-biome-autumn-leaves",
        "name": "단풍 낙엽 숲 바닥 (8방 오토타일)",
        "en": "Autumn Fallen Leaves Floor",
        "category": "outdoor",
        "outerKind": "overgrown_earth",
        "edgeStyle": "organic_verge",
        "tags": ["modern-city", "biome", "ground", "단풍", "낙엽", "가을", "가을숲", "autumn", "leaves"],
        "keywords": ["단풍", "낙엽", "가을숲", "가을바닥", "autumn-leaves", "autumn", "fall-leaves"],
    },
    {
        "slug": "forest-moss",
        "id": "mc-at-biome-forest-moss",
        "groupId": "mc:at-biome-forest-moss",
        "name": "깊은 숲 이끼 바닥 (8방 오토타일)",
        "en": "Deep Forest Moss Carpet",
        "category": "outdoor",
        "outerKind": "dark_overgrown",
        "edgeStyle": "organic_verge",
        "tags": ["modern-city", "biome", "ground", "이끼", "숲바닥", "깊은숲", "forest-moss", "moss"],
        "keywords": ["이끼", "숲이끼", "깊은숲", "이끼바닥", "forest-moss", "moss", "woodland"],
    },
    {
        "slug": "farmland-soil",
        "id": "mc-at-biome-farmland-soil",
        "groupId": "mc:at-biome-farmland-soil",
        "name": "경작지 밭고랑 흙 (8방 오토타일)",
        "en": "Plowed Farmland Soil Furrows",
        "category": "outdoor",
        "outerKind": "grass_lawn",
        "edgeStyle": "organic_verge",
        "tags": ["modern-city", "biome", "ground", "밭", "농장", "경작지", "밭고랑", "farmland", "soil", "crop-soil"],
        "keywords": ["밭", "밭고랑", "경작지", "농장흙", "farmland", "plowed-soil", "crop-field"],
    },
    {
        "slug": "beach-sand",
        "id": "mc-at-biome-beach-sand",
        "groupId": "mc:at-biome-beach-sand",
        "name": "해변 백사장 모래 (8방 오토타일)",
        "en": "Warm Coastal Beach Sand",
        "category": "outdoor",
        "outerKind": "desert_sand",
        "edgeStyle": "organic_verge",
        "tags": ["modern-city", "biome", "ground", "해변", "백사장", "모래사장", "모래", "beach-sand", "sand"],
        "keywords": ["백사장", "해변모래", "모래사장", "해안모래", "beach-sand", "coastal-sand"],
    },
    {
        "slug": "volcanic-crater",
        "id": "mc-at-biome-volcanic-crater",
        "groupId": "mc:at-biome-volcanic-crater",
        "name": "화산 분화구 현무암 바닥 (8방 오토타일)",
        "en": "Volcanic Basalt Crater Floor",
        "category": "outdoor",
        "outerKind": "volcanic_ash",
        "edgeStyle": "organic_verge",
        "tags": ["modern-city", "biome", "ground", "화산", "분화구", "현무암", "화산지대", "volcanic-crater", "basalt"],
        "keywords": ["분화구", "화산바닥", "현무암바닥", "화산지대", "volcanic-crater", "basalt-floor"],
    },
    {
        "slug": "snow-turf",
        "id": "mc-at-biome-snow-turf",
        "groupId": "mc:at-biome-snow-turf",
        "name": "겨울 설원 눈밭 (8방 오토타일)",
        "en": "Winter Snowdrift Turf",
        "category": "outdoor",
        "outerKind": "snow_ground",
        "edgeStyle": "organic_verge",
        "tags": ["modern-city", "biome", "ground", "설원", "눈밭", "겨울", "눈바닥", "snow-turf", "snowfield"],
        "keywords": ["설원", "눈밭", "눈바닥", "겨울들판", "snow-turf", "snowfield", "winter-ground"],
    },
    # ── 6 Indoor Floors ──
    {
        "slug": "wood-parquet",
        "id": "mc-at-biome-wood-parquet",
        "groupId": "mc:at-biome-wood-parquet",
        "name": "실내 원목 마루 바닥 (8방 오토타일)",
        "en": "Indoor Oak Wood Parquet",
        "category": "indoor",
        "outerKind": "dark_overgrown",
        "edgeStyle": "indoor_trim",
        "tags": ["modern-city", "biome", "indoor", "floor", "원목마루", "나무바닥", "실내바닥", "마루", "wood-parquet", "hardwood"],
        "keywords": ["원목마루", "나무마루", "나무바닥", "마루바닥", "wood-parquet", "hardwood", "wood-floor"],
    },
    {
        "slug": "tatami-mat",
        "id": "mc-at-biome-tatami-mat",
        "groupId": "mc:at-biome-tatami-mat",
        "name": "실내 다다미 방 바닥 (8방 오토타일)",
        "en": "Japanese Tatami Mat Floor",
        "category": "indoor",
        "outerKind": "overgrown_earth",
        "edgeStyle": "indoor_trim",
        "tags": ["modern-city", "biome", "indoor", "floor", "다다미", "일본방", "화실", "도장", "tatami", "tatami-mat"],
        "keywords": ["다다미", "다다미방", "화실바닥", "도장바닥", "tatami", "tatami-mat"],
    },
    {
        "slug": "marble-floor",
        "id": "mc-at-biome-marble-floor",
        "groupId": "mc:at-biome-marble-floor",
        "name": "실내 대리석 로비 바닥 (8방 오토타일)",
        "en": "Polished Marble Lobby Floor",
        "category": "indoor",
        "outerKind": "tech_deck",
        "edgeStyle": "indoor_trim",
        "tags": ["modern-city", "biome", "indoor", "floor", "대리석", "로비", "신전바닥", "궁전바닥", "marble", "marble-floor"],
        "keywords": ["대리석", "대리석바닥", "로비바닥", "호텔로비", "marble", "marble-floor", "lobby-floor"],
    },
    {
        "slug": "checker-tile",
        "id": "mc-at-biome-checker-tile",
        "groupId": "mc:at-biome-checker-tile",
        "name": "실내 클래식 체크 타일 바닥 (8방 오토타일)",
        "en": "Classic Muted Checker Tile Floor",
        "category": "indoor",
        "outerKind": "tech_deck",
        "edgeStyle": "indoor_trim",
        "tags": ["modern-city", "biome", "indoor", "floor", "체크타일", "카페바닥", "식당바닥", "다이너", "checker-tile", "diner-floor"],
        "keywords": ["체크타일", "체크바닥", "카페바닥", "식당바닥", "checker-tile", "checkerboard", "diner-floor"],
    },
    {
        "slug": "red-carpet",
        "id": "mc-at-biome-red-carpet",
        "groupId": "mc:at-biome-red-carpet",
        "name": "실내 호텔·궁전 레드카펫 (8방 오토타일)",
        "en": "Plush Crimson Carpet Floor",
        "category": "indoor",
        "outerKind": "tech_deck",
        "edgeStyle": "carpet_gold_trim",
        "tags": ["modern-city", "biome", "indoor", "floor", "카펫", "레드카펫", "융단", "궁전", "호텔", "red-carpet", "carpet"],
        "keywords": ["레드카펫", "카펫", "융단", "붉은카펫", "red-carpet", "crimson-carpet", "carpet"],
    },
    {
        "slug": "factory-concrete",
        "id": "mc-at-biome-factory-concrete",
        "groupId": "mc:at-biome-factory-concrete",
        "name": "실내 공장·창고 콘크리트 바닥 (8방 오토타일)",
        "en": "Industrial Factory Concrete Floor",
        "category": "indoor",
        "outerKind": "tech_deck",
        "edgeStyle": "indoor_trim",
        "tags": ["modern-city", "biome", "indoor", "floor", "공장바닥", "창고바닥", "에폭시", "콘크리트바닥", "factory-concrete", "warehouse"],
        "keywords": ["공장바닥", "창고바닥", "지하주차장", "에폭시바닥", "factory-concrete", "warehouse-floor", "industrial-floor"],
    },
]


def _make_biome_tex(slug: str, variant: int = 0) -> np.ndarray:
    """Generate a calm 16x16 biome or indoor floor texture (strictly std <= 12.5, grad <= 10.5)."""
    arr = np.zeros((T, T, 4), dtype=np.uint8)
    s = variant * 131 + 19

    if slug == "autumn-leaves":
        base, warm, lit, sh = rc("earth", 2), rc("cedar", 3), rc("earth", 3), rc("earth", 1)
        arr[:, :] = base
        for y in range(T):
            for x in range(T):
                v = h2(x, y, s)
                if v < 36:
                    set_px(arr, x, y, warm)
                elif v < 56:
                    set_px(arr, x, y, lit)
                elif v > 236:
                    set_px(arr, x, y, sh)
        if variant in (1, 3):
            set_px(arr, 4 + variant, 5, rc("aka", 3))
            set_px(arr, 10, 11 - variant, rc("straw", 3))
        return arr

    if slug == "forest-moss":
        base, hi, sh = rc("moss", 2), rc("moss", 3), rc("foliage", 2)
        arr[:, :] = base
        for y in range(T):
            for x in range(T):
                v = h2(x, y, s + 7)
                if v < 16:
                    set_px(arr, x, y, hi)
                elif v > 244:
                    set_px(arr, x, y, sh)
        if variant == 2:
            set_px(arr, 6, 7, rc("moss", 3))
            set_px(arr, 7, 7, rc("moss", 3))
        return arr

    if slug == "farmland-soil":
        furrow, ridge, sh = rc("earth", 2), rc("earth", 3), rc("earth", 1)
        for y in range(T):
            band = y % 4
            col = sh if band == 0 else (ridge if band == 1 else furrow)
            for x in range(T):
                v = h2(x, y, s + 13)
                if band in (2, 3) and v < 26:
                    set_px(arr, x, y, ridge)
                elif band in (2, 3) and v > 232:
                    set_px(arr, x, y, sh)
                else:
                    set_px(arr, x, y, col)
        if variant in (2, 4):
            set_px(arr, 5 + variant, 6, rc("moss", 2))
        return arr

    if slug == "beach-sand":
        base, hi, sh = rc("straw", 4), rc("cream", 4), rc("straw", 3)
        arr[:, :] = base
        for y in range(T):
            for x in range(T):
                ripple = (x + (y // 4) * 3) % 8
                v = h2(x, y, s + 23)
                if y % 4 == 1 and ripple in (1, 2):
                    set_px(arr, x, y, hi)
                elif v < 12:
                    set_px(arr, x, y, sh)
        if variant == 3:
            set_px(arr, 9, 10, rc("coolwhite", 4))
        return arr

    if slug == "volcanic-crater":
        base, hi, sh = rc("tarmac", 1), rc("tarmac", 2), rc("kuro", 1)
        arr[:, :] = base
        for y in range(T):
            for x in range(T):
                v = h2(x, y, s + 31)
                if v < 36:
                    set_px(arr, x, y, hi)
                elif v > 224:
                    set_px(arr, x, y, sh)
        if variant == 4:
            set_px(arr, 6, 8, rc("aka", 2))
            set_px(arr, 7, 8, rc("earth", 1))
        return arr

    if slug == "snow-turf":
        base, hi, sh = rc("coolwhite", 4), rc("coolwhite", 5), rc("coolwhite", 3)
        arr[:, :] = base
        for y in range(T):
            for x in range(T):
                v = h2(x, y, s + 41)
                if y % 5 == 1 and (x + y) % 6 in (1, 2):
                    set_px(arr, x, y, hi)
                elif v < 22:
                    set_px(arr, x, y, sh)
        if variant == 2:
            set_px(arr, 5, 9, rc("glass", 4))
        return arr

    if slug == "wood-parquet":
        base, hi, seam = rc("cedar", 3), rc("earth", 3), rc("earth", 2)
        for y in range(T):
            row = y // 4
            off = 8 if row % 2 else 0
            for x in range(T):
                if y % 4 == 0 or (x + off) % 16 == 0:
                    set_px(arr, x, y, seam)
                elif y % 4 == 1 and h2(x, y, s + 51) < 90:
                    set_px(arr, x, y, hi)
                else:
                    set_px(arr, x, y, base)
        return arr

    if slug == "tatami-mat":
        base, weave, heri = rc("straw", 3), rc("moss", 3), rc("straw", 2)
        for y in range(T):
            for x in range(T):
                if y == 0:
                    set_px(arr, x, y, heri)
                elif x % 4 == 0 and y % 4 == 2:
                    set_px(arr, x, y, weave)
                else:
                    set_px(arr, x, y, base)
        if variant in (1, 3):
            for x in range(2, 14, 3):
                set_px(arr, x, 7, weave)
        return arr

    if slug == "marble-floor":
        base, vein, grout = rc("coolwhite", 4), rc("concrete", 4), rc("coolwhite", 3)
        arr[:, :] = base
        for y in range(T):
            for x in range(T):
                if (y == 0 and x % 2 == 0) or (x == 0 and y % 2 == 0):
                    set_px(arr, x, y, grout)
                elif (x + y * 2) % 13 == 0 and h2(x, y, s + 61) < 90:
                    set_px(arr, x, y, vein)
        return arr

    if slug == "checker-tile":
        # Low-contrast calm diner/cafe stone check (concrete[4] vs stone[4], std <= 9!)
        light, dark, grout = rc("concrete", 4), rc("stone", 4), rc("concrete", 3)
        for y in range(T):
            for x in range(T):
                cell = ((x // 8) + (y // 8)) % 2
                if x == 0 or y == 0:
                    set_px(arr, x, y, grout)
                else:
                    set_px(arr, x, y, light if cell == 0 else dark)
        return arr

    if slug == "red-carpet":
        base, hi, sh = rc("aka", 2), rc("aka", 3), rc("aka", 1)
        arr[:, :] = base
        for y in range(T):
            for x in range(T):
                if (x + y) % 4 == 0 and h2(x, y, s + 71) < 75:
                    set_px(arr, x, y, hi)
                elif (x - y) % 4 == 0 and h2(x, y, s + 73) < 40:
                    set_px(arr, x, y, sh)
        return arr

    # factory-concrete
    base, hi, joint = rc("concrete", 3), rc("stone", 3), rc("concrete", 2)
    arr[:, :] = base
    for y in range(T):
        for x in range(T):
            if y == 0 and x % 2 == 0:
                set_px(arr, x, y, joint)
            elif h2(x, y, s + 83) < 28:
                set_px(arr, x, y, hi)
    return arr


def _biome_edge_palette(slug: str) -> dict[str, tuple[int, int, int, int]]:
    if slug == "red-carpet":
        return dict(hi=rc("yellow", 3), mid=rc("aka", 3), sh=rc("aka", 1), ao=rc("soil", 1))
    if slug in ("wood-parquet", "tatami-mat"):
        return dict(hi=rc("cedar", 3), mid=rc("wood", 3), sh=rc("wood", 2), ao=rc("soil", 1))
    if slug in ("marble-floor", "checker-tile", "factory-concrete"):
        return dict(hi=rc("concrete", 5), mid=rc("concrete", 3), sh=rc("stone", 2), ao=rc("stone", 1))
    if slug == "snow-turf":
        return dict(hi=rc("coolwhite", 5), mid=rc("coolwhite", 3), sh=rc("glass", 4), ao=rc("concrete", 3))
    if slug == "beach-sand":
        return dict(hi=rc("straw", 5), mid=rc("straw", 3), sh=rc("earth", 3), ao=rc("earth", 2))
    if slug == "volcanic-crater":
        return dict(hi=rc("tarmac", 2), mid=rc("tarmac", 1), sh=rc("kuro", 1), ao=rc("kuro", 0))
    if slug == "autumn-leaves":
        return dict(hi=rc("earth", 3), mid=rc("earth", 2), sh=rc("earth", 1), ao=rc("soil", 1))
    return dict(hi=rc("moss", 3), mid=rc("foliage", 2), sh=rc("foliage", 1), ao=rc("soil", 1))


def _compose_biome_blob(spec: dict[str, Any], mask: int) -> np.ndarray:
    slug = spec["slug"]
    inner = _make_biome_tex(slug, 0)
    outer = make_outer_tex(spec["outerKind"])
    if mask == 255:
        return inner.copy()

    ep = _biome_edge_palette(slug)
    ao = outer_shadow_color(spec["outerKind"])
    pad = 2 if spec["edgeStyle"] != "organic_verge" else 3
    inside = inside_slab_mask(mask, pad_n=pad, pad_s=pad, pad_w=pad, pad_e=pad)

    out = outer.copy()
    is_organic = spec["edgeStyle"] == "organic_verge"
    is_gold_carpet = spec["edgeStyle"] == "carpet_gold_trim"

    for y in range(T):
        for x in range(T):
            if inside[y, x]:
                out[y, x] = inner[y, x]
                # Check if pixel lies on the perimeter of the inside slab
                n_out = y > 0 and not inside[y - 1, x]
                s_out = y < T - 1 and not inside[y + 1, x]
                w_out = x > 0 and not inside[y, x - 1]
                e_out = x < T - 1 and not inside[y, x + 1]
                if n_out or s_out or w_out or e_out:
                    if is_organic:
                        if h2(x, y, 47) < 160:
                            out[y, x] = ep["mid"] if (n_out or w_out) else ep["sh"]
                    elif is_gold_carpet:
                        out[y, x] = ep["hi"]
                    else:
                        out[y, x] = ep["hi"] if (n_out or w_out) else ep["sh"]
                elif is_gold_carpet:
                    # 2nd inner pixel thin crimson border accent
                    n2 = y > 1 and not inside[y - 2, x]
                    s2 = y < T - 2 and not inside[y + 2, x]
                    w2 = x > 1 and not inside[y, x - 2]
                    e2 = x < T - 2 and not inside[y, x + 2]
                    if n2 or s2 or w2 or e2:
                        out[y, x] = ep["mid"]
            else:
                # 1px ground-tinted soft AO directly outside south/east/cardinal boundary
                adj_n = y > 0 and inside[y - 1, x]
                adj_s = y < T - 1 and inside[y + 1, x]
                adj_w = x > 0 and inside[y, x - 1]
                adj_e = x < T - 1 and inside[y, x + 1]
                if adj_n or adj_w:
                    out[y, x] = ao
                elif (adj_s or adj_e) and not is_organic:
                    out[y, x] = ao
    return out


def write_biome_autotile_folder(spec: dict[str, Any], out_root: Path) -> Path:
    rdir = out_root / spec["slug"]
    rdir.mkdir(parents=True, exist_ok=True)
    for m in CANON_MASKS:
        arr = _compose_biome_blob(spec, m)
        Image.fromarray(arr, "RGBA").save(rdir / f"m_{m:03d}.png")
    for idx in range(5):
        arr = _make_biome_tex(spec["slug"], idx)
        Image.fromarray(arr, "RGBA").save(rdir / f"v_{idx}.png")
    outer = make_outer_tex(spec["outerKind"])
    Image.fromarray(outer, "RGBA").save(rdir / "outer.png")
    return rdir


PACK_E_BIOMES = TerrainPackDef(
    pack_id="pack-e-biomes",
    title="Pack E — 12 Outdoor Biome & Indoor Floor 8-Way 47-Blob Autotiles",
    kind="biome",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_e_biomes",
    specs=lambda: BIOME_PACK_SPECS,
    builder=write_biome_autotile_folder,
)
