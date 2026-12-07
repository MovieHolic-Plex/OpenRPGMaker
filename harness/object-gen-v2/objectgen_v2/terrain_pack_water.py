"""Pack A — 10 Water & Liquid 8-Way 47-Blob Autotiles (`object-gen-v2 terrain`).

All 10 water/liquid autotiles strictly use `fable-city.json` (`pv=0, av=0, #000000=0px`),
feature true 3/4 north vertical embankment/basin depth (3-4px), calm horizontal dot-ripples
(`luma_std <= 20, mean_grad <= 14`), and ultra-calm outer ground (`std <= 9.5, grad <= 8.5`).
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
    fill_px,
    h2,
    inside_slab_mask,
    make_outer_tex,
    outer_shadow_color,
    rc,
    set_px,
)

WATER_PACK_SPECS: list[dict[str, Any]] = [
    {
        "slug": "canal-water",
        "id": "mc-at-water-canal",
        "groupId": "mc:at-water-canal",
        "name": "도심 운하·호수 (8방 오토타일)",
        "en": "Urban Canal & Lake Water",
        "outerKind": "grass_lawn",
        "passable": False,
        "bankStyle": "stone_quay",
        "tags": ["modern-city", "water", "운하", "호수", "물", "수변", "canal", "lake", "water"],
        "keywords": ["운하", "도심운하", "호수", "연못", "물", "canal", "lake", "pond", "urban-water"],
    },
    {
        "slug": "clear-river",
        "id": "mc-at-water-river",
        "groupId": "mc:at-water-river",
        "name": "맑은 강·시냇물 (8방 오토타일)",
        "en": "Clear Flowing River",
        "outerKind": "grass_lawn",
        "passable": False,
        "bankStyle": "earth_bank",
        "tags": ["modern-city", "water", "강", "시냇물", "하천", "계곡", "river", "stream", "creek"],
        "keywords": ["강", "시냇물", "하천", "개울", "계곡물", "river", "stream", "creek", "brook"],
    },
    {
        "slug": "ocean-surf",
        "id": "mc-at-water-ocean",
        "groupId": "mc:at-water-ocean",
        "name": "해변·바다 파도 (8방 오토타일)",
        "en": "Coastal Ocean & Surf",
        "outerKind": "desert_sand",
        "passable": False,
        "bankStyle": "sand_surf",
        "tags": ["modern-city", "water", "바다", "해변", "파도", "해안", "ocean", "sea", "beach", "coast"],
        "keywords": ["바다", "해변", "파도", "해안", "바닷물", "ocean", "sea", "beach", "surf", "coast"],
    },
    {
        "slug": "swamp-murk",
        "id": "mc-at-water-swamp",
        "groupId": "mc:at-water-swamp",
        "name": "늪지·탁수 (8방 오토타일)",
        "en": "Murky Swamp Water",
        "outerKind": "marsh_grass",
        "passable": False,
        "bankStyle": "moss_bank",
        "tags": ["modern-city", "water", "늪", "늪지", "습지", "탁수", "swamp", "marsh", "bog", "mire"],
        "keywords": ["늪", "늪지", "습지", "탁수", "늪물", "swamp", "marsh", "bog", "mire"],
    },
    {
        "slug": "toxic-sludge",
        "id": "mc-at-water-toxic",
        "groupId": "mc:at-water-toxic",
        "name": "독성 폐수·방사능 웅덩이 (8방 오토타일)",
        "en": "Toxic Industrial Sludge",
        "outerKind": "overgrown_earth",
        "passable": False,
        "bankStyle": "ruined_basin",
        "tags": ["modern-city", "water", "독성", "폐수", "오염수", "방사능", "좀비", "아포칼립스", "toxic", "acid", "sludge"],
        "keywords": ["독성", "폐수", "오염수", "독늪", "방사능", "산성액", "toxic", "acid", "sludge", "radioactive"],
    },
    {
        "slug": "molten-lava",
        "id": "mc-at-water-lava",
        "groupId": "mc:at-water-lava",
        "name": "용암·마그마 수로 (8방 오토타일)",
        "en": "Molten Volcanic Lava",
        "outerKind": "volcanic_ash",
        "passable": False,
        "bankStyle": "basalt_rim",
        "tags": ["modern-city", "water", "용암", "마그마", "화산", "지옥", "lava", "magma", "volcano"],
        "keywords": ["용암", "마그마", "용암지대", "화산용암", "lava", "magma", "molten"],
    },
    {
        "slug": "frozen-lake",
        "id": "mc-at-water-frozen",
        "groupId": "mc:at-water-frozen",
        "name": "결빙 호수·얼음판 (8방 오토타일)",
        "en": "Frozen Ice Lake",
        "outerKind": "snow_ground",
        "passable": True,
        "bankStyle": "snow_rim",
        "tags": ["modern-city", "water", "terrain", "얼음", "빙판", "결빙호수", "겨울호수", "ice", "frozen", "lake"],
        "keywords": ["얼음", "결빙호수", "빙판", "얼어붙은호수", "frozen-lake", "ice-lake", "glacier"],
    },
    {
        "slug": "flood-puddle",
        "id": "mc-at-water-flood",
        "groupId": "mc:at-water-flood",
        "name": "침수 도로·큰 빗물 웅덩이 (8방 오토타일)",
        "en": "Flooded Street Water",
        "outerKind": "wet_concrete",
        "passable": True,
        "bankStyle": "puddle_soft",
        "tags": ["modern-city", "water", "terrain", "침수", "웅덩이", "빗물", "홍수", "flood", "puddle", "rain"],
        "keywords": ["침수", "침수도로", "물웅덩이", "홍수", "빗물웅덩이", "flood", "puddle", "rainwater"],
    },
    {
        "slug": "sewer-runoff",
        "id": "mc-at-water-sewer",
        "groupId": "mc:at-water-sewer",
        "name": "하수도·지하 수로 (8방 오토타일)",
        "en": "Underground Sewer Runoff",
        "outerKind": "wet_concrete",
        "passable": False,
        "bankStyle": "sewer_quay",
        "tags": ["modern-city", "water", "하수도", "오수", "지하수로", "배수로", "sewer", "drainage", "runoff"],
        "keywords": ["하수도", "하수", "오수", "지하수로", "sewer", "runoff", "culvert"],
    },
    {
        "slug": "cyber-coolant",
        "id": "mc-at-water-cyber",
        "groupId": "mc:at-water-cyber",
        "name": "SF·사이버 냉각 수로 (8방 오토타일)",
        "en": "Sci-Fi Cyber Coolant Channel",
        "outerKind": "tech_deck",
        "passable": False,
        "bankStyle": "metal_trough",
        "tags": ["modern-city", "water", "사이버", "냉각수", "홀로수로", "SF수로", "cyber", "coolant", "scifi"],
        "keywords": ["냉각수", "사이버수로", "홀로수로", "SF물", "coolant", "cyber-water", "plasma-canal"],
    },
]


def _make_water_variants(slug: str) -> list[np.ndarray]:
    """Build 5 calm 16x16 water/liquid interior tiles with subtle horizontal dot-ripples."""
    pal_map: dict[str, tuple[tuple[int, int, int, int], tuple[int, int, int, int], tuple[int, int, int, int], tuple[int, int, int, int]]] = {
        # (base, deep1, glint1, glint2) — adjacent calm steps!
        "canal-water":   (rc("glass", 3),    rc("glass", 2),    rc("glass", 4),    rc("teal", 3)),
        "clear-river":   (rc("glass", 4),    rc("glass", 3),    rc("glass", 5),    rc("teal", 4)),
        "ocean-surf":    (rc("glass", 3),    rc("glass", 2),    rc("glass", 4),    rc("coolwhite", 4)),
        "swamp-murk":    (rc("midori", 2),   rc("midori", 1),   rc("moss", 2),     rc("midori", 3)),
        "toxic-sludge":  (rc("moss", 2),     rc("foliage", 2),  rc("moss", 3),     rc("lawn", 4)),
        "molten-lava":   (rc("red", 2),      rc("maple", 2),    rc("orange", 2),   rc("orange", 3)),
        "frozen-lake":   (rc("coolwhite", 3), rc("glass", 5),   rc("coolwhite", 4), rc("coolwhite", 5)),
        "flood-puddle":  (rc("glass", 2),    rc("navy", 2),     rc("glass", 3),    rc("steel", 3)),
        "sewer-runoff":  (rc("midori", 1),   rc("foliage", 1),  rc("midori", 2),   rc("moss", 1)),
        "cyber-coolant": (rc("teal", 2),     rc("teal", 1),     rc("teal", 3),     rc("glass", 4)),
    }
    base, deep1, glint1, glint2 = pal_map[slug]

    v0 = np.zeros((T, T, 4), dtype=np.uint8)
    v0[:, :] = base
    # Calm 2-3px horizontal dot-ripples (period-free placement, low gradient)
    for rx, ry, ln in ((2, 3, 3), (10, 6, 3), (4, 11, 4), (12, 14, 2)):
        for k in range(ln):
            set_px(v0, (rx + k) % T, ry, glint1)
    for rx, ry, ln in ((6, 4, 3), (1, 9, 2), (9, 13, 3)):
        for k in range(ln):
            set_px(v0, (rx + k) % T, ry, deep1)

    v4 = v0.copy()
    for rx, ry in ((8, 2), (3, 7), (12, 10)):
        set_px(v4, rx, ry, deep1)
        set_px(v4, (rx + 1) % T, ry, deep1)

    # v1: Gentle twin ripple highlight
    v1 = v0.copy()
    for k in range(4):
        set_px(v1, 5 + k, 7, glint2 if k in (1, 2) else glint1)
    for k in range(3):
        set_px(v1, 7 + k, 10, glint1)

    # v2: Theme-specific subtle surface feature (lily/bubble/crust/ice-crack/debris)
    v2 = v0.copy()
    if slug in ("canal-water", "clear-river", "ocean-surf"):
        for k in range(5):
            set_px(v2, 3 + k, 5, glint2 if k == 2 else glint1)
            set_px(v2, 4 + k, 6, deep1)
    elif slug == "swamp-murk":
        # Small floating lily pad
        fill_px(v2, 6, 6, 10, 9, rc("lawn", 2))
        set_px(v2, 7, 6, rc("lawn", 3))
        set_px(v2, 9, 7, deep1)
    elif slug == "toxic-sludge":
        # Subtle toxic bubble ring
        for bx, by in ((6, 6), (7, 6), (5, 7), (8, 7), (6, 8), (7, 8)):
            set_px(v2, bx, by, glint2)
        fill_px(v2, 6, 7, 8, 8, glint1)
    elif slug == "molten-lava":
        # Floating cooled dark basalt crust island
        fill_px(v2, 5, 6, 11, 10, rc("tarmac", 1))
        fill_px(v2, 6, 7, 10, 9, rc("tarmac", 2))
        set_px(v2, 5, 10, rc("orange", 2))
        set_px(v2, 10, 9, rc("orange", 3))
    elif slug == "frozen-lake":
        # Fine translucent ice hairline crack
        for x, y in ((3, 4), (5, 5), (7, 6), (9, 7), (11, 9), (7, 6), (8, 4)):
            set_px(v2, x, y, glint2)
            set_px(v2, x, y + 1, deep1)
    elif slug == "flood-puddle":
        # Subtle concentric raindrop ring
        for rx, ry in ((6, 6), (7, 6), (8, 6), (5, 7), (9, 7), (6, 8), (7, 8), (8, 8)):
            set_px(v2, rx, ry, glint2)
    elif slug == "sewer-runoff":
        # Subtle floating foam wisp
        for k in range(4):
            set_px(v2, 4 + k, 8, rc("moss", 2))
            set_px(v2, 5 + k, 9, deep1)
    else:  # cyber-coolant
        # Faint geometric grid reflection beneath liquid
        for k in range(6):
            set_px(v2, 5 + k, 7, glint2 if k % 2 == 0 else glint1)

    # v3: Soft deeper water current eddy
    v3 = v0.copy()
    for k in range(4):
        set_px(v3, 4 + k, 9, deep1)
        set_px(v3, 6 + k, 10, glint1)

    return [v0, v1, v2, v3, v4]


def _build_basin_blobs(
    in_tex: np.ndarray,
    out_tex: np.ndarray,
    bank_style: str,
    out_shadow: tuple[int, int, int, int],
) -> dict[int, np.ndarray]:
    """Build 47 canonical 8-way water masks with authentic 3/4 north vertical shoreline drop."""
    if bank_style == "stone_quay":
        lip_hi, wall_top, wall_bot, foam = rc("concrete", 4), rc("concrete", 3), rc("stone", 2), rc("glass", 4)
    elif bank_style == "earth_bank":
        lip_hi, wall_top, wall_bot, foam = rc("earth", 3), rc("earth", 2), rc("earth", 1), rc("glass", 5)
    elif bank_style == "sand_surf":
        lip_hi, wall_top, wall_bot, foam = rc("straw", 4), rc("earth", 4), rc("glass", 4), rc("coolwhite", 4)
    elif bank_style == "moss_bank":
        lip_hi, wall_top, wall_bot, foam = rc("moss", 2), rc("foliage", 2), rc("midori", 1), rc("moss", 2)
    elif bank_style == "ruined_basin":
        lip_hi, wall_top, wall_bot, foam = rc("tarmac", 4), rc("tarmac", 2), rc("tarmac", 1), rc("moss", 3)
    elif bank_style == "basalt_rim":
        lip_hi, wall_top, wall_bot, foam = rc("tarmac", 2), rc("tarmac", 1), rc("kuro", 1), rc("orange", 2)
    elif bank_style == "snow_rim":
        lip_hi, wall_top, wall_bot, foam = rc("coolwhite", 5), rc("coolwhite", 4), rc("coolwhite", 2), rc("coolwhite", 4)
    elif bank_style == "puddle_soft":
        lip_hi, wall_top, wall_bot, foam = rc("tarmac", 2), rc("tarmac", 1), rc("glass", 2), rc("glass", 3)
    elif bank_style == "sewer_quay":
        lip_hi, wall_top, wall_bot, foam = rc("tarmac", 3), rc("tarmac", 2), rc("tarmac", 1), rc("midori", 2)
    else:  # metal_trough
        lip_hi, wall_top, wall_bot, foam = rc("steel", 3), rc("steel", 2), rc("tarmac", 1), rc("teal", 3)

    is_shallow = bank_style in ("puddle_soft", "snow_rim")
    pad_n = 2 if is_shallow else 4
    tiles: dict[int, np.ndarray] = {}

    for m in CANON_MASKS:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        mask_water = inside_slab_mask(m, pad_n=pad_n, pad_s=2, pad_w=2, pad_e=2)
        cell = in_tex.copy()

        for y in range(T):
            for x in range(T):
                if mask_water[y, x]:
                    # Subtle foam/edge reflection 1px inside water perimeter
                    up_land = (y == 0 and not n) or (y > 0 and not mask_water[y - 1, x])
                    dn_land = (y == 15 and not s) or (y < 15 and not mask_water[y + 1, x])
                    lt_land = (x == 0 and not w) or (x > 0 and not mask_water[y, x - 1])
                    rt_land = (x == 15 and not e) or (x < 15 and not mask_water[y, x + 1])
                    if up_land:
                        # Under-bank water shadow (recessed 3/4 depth)
                        cell[y, x] = foam if bank_style in ("sand_surf", "molten-lava", "basalt_rim") else wall_bot
                    elif (dn_land or lt_land or rt_land) and h2(x, y, 71) < 135:
                        cell[y, x] = foam
                else:
                    # 3/4 vertical north embankment wall directly ABOVE water pixels!
                    below1 = y + 1 < T and mask_water[y + 1, x]
                    below2 = y + 2 < T and mask_water[y + 2, x]
                    below3 = y + 3 < T and mask_water[y + 3, x]
                    adj_side = (
                        (y > 0 and mask_water[y - 1, x])
                        or (x > 0 and mask_water[y, x - 1])
                        or (x + 1 < T and mask_water[y, x + 1])
                    )
                    if not is_shallow and below1:
                        cell[y, x] = wall_bot if x % 6 != 0 else out_shadow
                    elif not is_shallow and below2:
                        cell[y, x] = wall_top if x % 6 != 0 else wall_bot
                    elif not is_shallow and below3:
                        cell[y, x] = lip_hi
                    elif is_shallow and below1:
                        cell[y, x] = wall_top
                    elif adj_side:
                        cell[y, x] = lip_hi if h2(x, y, 97) < 150 else out_shadow
                    else:
                        cell[y, x] = out_tex[y, x]
        tiles[m] = cell
    return tiles


def write_water_autotile_folder(spec: dict[str, Any], out_root: Path) -> Path:
    rdir = out_root / spec["slug"]
    rdir.mkdir(parents=True, exist_ok=True)
    variants = _make_water_variants(spec["slug"])
    out_tex = make_outer_tex(spec["outerKind"])
    out_shadow = outer_shadow_color(spec["outerKind"])
    blobs = _build_basin_blobs(variants[0], out_tex, spec["bankStyle"], out_shadow)
    for m, arr in blobs.items():
        Image.fromarray(arr, "RGBA").save(rdir / f"m_{m:03d}.png")
    for idx, arr in enumerate(variants):
        Image.fromarray(arr, "RGBA").save(rdir / f"v_{idx}.png")
    Image.fromarray(out_tex, "RGBA").save(rdir / "outer.png")
    return rdir


PACK_A_WATER = TerrainPackDef(
    pack_id="pack-a-water",
    title="Pack A — 10 Water & Liquid 8-Way 47-Blob Autotiles",
    kind="water",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_a_water",
    specs=lambda: WATER_PACK_SPECS,
    builder=write_water_autotile_folder,
)
