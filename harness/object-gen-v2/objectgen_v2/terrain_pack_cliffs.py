"""Pack C — 8 Elevation Cliff, Retaining Wall & Stair 3/4 Sets (`object-gen-v2 terrain`).

Each of the 8 elevation sets emits 16 modular 16x16 tiles strictly locked to `fable-city.json`:
  - 8 top-rim border tiles (`rim_nw, rim_n, rim_ne, rim_w, rim_e, rim_sw, rim_s, rim_se`)
  - 6 2-tile tall 3/4 south vertical face tiles (`face_top_l/m/r`, `face_bot_l/m/r`)
  - 2 walkable south-facing stair tiles (`stair_top`, `stair_bot`)
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .terrain_packs import (
    T,
    TerrainPackDef,
    fill_px,
    h2,
    rc,
    set_px,
)

CLIFF_TILE_NAMES: tuple[str, ...] = (
    "rim_nw", "rim_n", "rim_ne", "rim_w", "rim_e", "rim_sw", "rim_s", "rim_se",
    "face_top_l", "face_top_m", "face_top_r",
    "face_bot_l", "face_bot_m", "face_bot_r",
    "stair_top", "stair_bot",
)

CLIFF_PACK_SPECS: list[dict[str, Any]] = [
    {
        "slug": "urban-retaining",
        "groupId": "mc:cliff-urban-retaining",
        "stairGroupId": "mc:stair-urban-retaining",
        "name": "도심 콘크리트 옹벽·계단 (3/4 단차)",
        "en": "Urban Concrete Retaining Wall & Stairs",
        "tags": ["modern-city", "cliff", "wall", "옹벽", "단차", "콘크리트옹벽", "retaining-wall"],
        "keywords": ["옹벽", "도심옹벽", "콘크리트옹벽", "단차", "retaining-wall", "terrace"],
    },
    {
        "slug": "overpass-embankment",
        "groupId": "mc:cliff-overpass",
        "stairGroupId": "mc:stair-overpass",
        "name": "지하철·고가 철근 제방·계단 (3/4 단차)",
        "en": "Overpass & Rail Embankment",
        "tags": ["modern-city", "cliff", "wall", "제방", "고가도로", "철교", "overpass", "embankment"],
        "keywords": ["제방", "고가제방", "고가도로", "철도제방", "overpass", "embankment"],
    },
    {
        "slug": "grass-cliff",
        "groupId": "mc:cliff-grass",
        "stairGroupId": "mc:stair-grass",
        "name": "자연 초원 바위절벽·돌계단 (3/4 단차)",
        "en": "Natural Grass & Rock Cliff",
        "tags": ["modern-city", "cliff", "절벽", "언덕", "바위절벽", "고지대", "grass-cliff", "hill"],
        "keywords": ["절벽", "바위절벽", "언덕", "고지대", "cliff", "hill", "plateau"],
    },
    {
        "slug": "badlands-mesa",
        "groupId": "mc:cliff-badlands",
        "stairGroupId": "mc:stair-badlands",
        "name": "배드랜드 적토 협곡·경사로 (3/4 단차)",
        "en": "Badlands Red Canyon Mesa",
        "tags": ["modern-city", "cliff", "배드랜드", "협곡", "절벽", "황무지", "badlands", "canyon", "mesa"],
        "keywords": ["협곡", "배드랜드절벽", "메사", "적토절벽", "canyon", "mesa", "badlands-cliff"],
    },
    {
        "slug": "snow-cliff",
        "groupId": "mc:cliff-snow",
        "stairGroupId": "mc:stair-snow",
        "name": "설원 빙벽·눈계단 (3/4 단차)",
        "en": "Snowy Alpine Cliff & Ice Wall",
        "tags": ["modern-city", "cliff", "설원", "빙벽", "눈절벽", "겨울", "snow-cliff", "glacier"],
        "keywords": ["빙벽", "눈절벽", "설원절벽", "겨울단차", "snow-cliff", "ice-wall"],
    },
    {
        "slug": "volcanic-cliff",
        "groupId": "mc:cliff-volcanic",
        "stairGroupId": "mc:stair-volcanic",
        "name": "화산 현무암 단애·계단 (3/4 단차)",
        "en": "Volcanic Basalt Cliff",
        "tags": ["modern-city", "cliff", "화산", "현무암", "단애", "용암절벽", "volcanic-cliff", "obsidian"],
        "keywords": ["화산절벽", "현무암단애", "마왕성절벽", "volcanic-cliff", "basalt-cliff"],
    },
    {
        "slug": "castle-rampart",
        "groupId": "mc:cliff-castle",
        "stairGroupId": "mc:stair-castle",
        "name": "중세 석축 성벽 단차·계단 (3/4 단차)",
        "en": "Medieval Stone Rampart & Stairs",
        "tags": ["modern-city", "cliff", "중세", "석축", "성채", "성벽단차", "rampart", "bastion"],
        "keywords": ["석축", "성채단차", "중세석축", "성벽계단", "rampart", "bastion"],
    },
    {
        "slug": "seawall-quay",
        "groupId": "mc:cliff-seawall",
        "stairGroupId": "mc:stair-seawall",
        "name": "해안·항구 콘크리트 방파제 (3/4 단차)",
        "en": "Harbor Concrete Seawall & Quay",
        "tags": ["modern-city", "cliff", "방파제", "부두", "항구", "선착장", "seawall", "quay", "harbor"],
        "keywords": ["방파제", "항구옹벽", "부두단차", "선착장계단", "seawall", "quay", "pier-wall"],
    },
]


def _cliff_palette(slug: str) -> dict[str, tuple[int, int, int, int]]:
    if slug == "urban-retaining":
        return dict(top=rc("concrete", 4), top_var=rc("concrete", 3), rim=rc("concrete", 5), f_hi=rc("concrete", 3), f_mid=rc("stone", 3), f_sh=rc("concrete", 2), f_dk=rc("stone", 1), st_rim=rc("concrete", 5), st_hi=rc("concrete", 4), st_sh=rc("concrete", 2))
    if slug == "overpass-embankment":
        return dict(top=rc("tarmac", 3), top_var=rc("tarmac", 2), rim=rc("steel", 3), f_hi=rc("steel", 3), f_mid=rc("steel", 2), f_sh=rc("tarmac", 2), f_dk=rc("tarmac", 0), st_rim=rc("steel", 4), st_hi=rc("steel", 3), st_sh=rc("tarmac", 1))
    if slug == "grass-cliff":
        return dict(top=rc("lawn", 3), top_var=rc("lawn", 2), rim=rc("lawn", 4), f_hi=rc("earth", 3), f_mid=rc("earth", 2), f_sh=rc("earth", 1), f_dk=rc("soil", 1), st_rim=rc("concrete", 5), st_hi=rc("stone", 4), st_sh=rc("stone", 2))
    if slug == "badlands-mesa":
        return dict(top=rc("earth", 3), top_var=rc("earth", 2), rim=rc("earth", 4), f_hi=rc("aka", 4), f_mid=rc("aka", 3), f_sh=rc("earth", 1), f_dk=rc("soil", 1), st_rim=rc("straw", 4), st_hi=rc("earth", 4), st_sh=rc("earth", 2))
    if slug == "snow-cliff":
        return dict(top=rc("coolwhite", 4), top_var=rc("coolwhite", 3), rim=rc("coolwhite", 5), f_hi=rc("coolwhite", 3), f_mid=rc("glass", 4), f_sh=rc("glass", 3), f_dk=rc("glass", 2), st_rim=rc("coolwhite", 5), st_hi=rc("coolwhite", 4), st_sh=rc("coolwhite", 2))
    if slug == "volcanic-cliff":
        return dict(top=rc("tarmac", 1), top_var=rc("tarmac", 2), rim=rc("tarmac", 2), f_hi=rc("tarmac", 2), f_mid=rc("tarmac", 1), f_sh=rc("kuro", 1), f_dk=rc("kuro", 0), st_rim=rc("steel", 3), st_hi=rc("tarmac", 3), st_sh=rc("tarmac", 0))
    if slug == "castle-rampart":
        return dict(top=rc("stone", 4), top_var=rc("stone", 3), rim=rc("concrete", 4), f_hi=rc("stone", 3), f_mid=rc("flagstone", 3), f_sh=rc("flagstone", 2), f_dk=rc("stone", 1), st_rim=rc("concrete", 5), st_hi=rc("stone", 4), st_sh=rc("flagstone", 2))
    # seawall-quay
    return dict(top=rc("concrete", 4), top_var=rc("concrete", 3), rim=rc("coolwhite", 3), f_hi=rc("stone", 3), f_mid=rc("concrete", 2), f_sh=rc("midori", 2), f_dk=rc("midori", 1), st_rim=rc("coolwhite", 4), st_hi=rc("concrete", 4), st_sh=rc("stone", 2))


def _build_cliff_set(slug: str) -> dict[str, np.ndarray]:
    p = _cliff_palette(slug)
    is_masonry = slug in ("urban-retaining", "overpass-embankment", "castle-rampart", "seawall-quay")
    out: dict[str, np.ndarray] = {}

    # 1) 8 top-rim border tiles (calm top surface + crisp 2px rim lip)
    for name in ("rim_nw", "rim_n", "rim_ne", "rim_w", "rim_e", "rim_sw", "rim_s", "rim_se"):
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        arr[:, :] = p["top"]
        # Subtle 1-step top surface micro-texture matching top biome
        for y in range(T):
            for x in range(T):
                if h2(x, y, 19) < 22:
                    set_px(arr, x, y, p["top_var"])
        if "n" in name[4:]:
            fill_px(arr, 0, 0, T, 2, p["f_dk"])
            fill_px(arr, 0, 2, T, 4, p["rim"])
        if "s" in name[4:]:
            fill_px(arr, 0, T - 4, T, T - 2, p["rim"])
            fill_px(arr, 0, T - 2, T, T, p["f_sh"])
        if "w" in name[4:]:
            fill_px(arr, 0, 0, 2, T, p["f_dk"])
            fill_px(arr, 2, 0, 4, T, p["rim"])
        if "e" in name[4:]:
            fill_px(arr, T - 4, 0, T - 2, T, p["rim"])
            fill_px(arr, T - 2, 0, T, T, p["f_sh"])
        out[name] = arr

    # 2) 6 vertical 3/4 face tiles (2 tiles tall: top half + bottom half, L/M/R)
    for row_idx, row_name in enumerate(("top", "bot")):
        for side in ("l", "m", "r"):
            arr = np.zeros((T, T, 4), dtype=np.uint8)
            for y in range(T):
                gy = row_idx * T + y
                for x in range(T):
                    if is_masonry:
                        course = gy // 6
                        off = 4 if course % 2 else 0
                        lx = (x + off) % 8
                        ly = gy % 6
                        if ly == 0 or lx == 0:
                            col = p["f_sh"]
                        elif ly == 1:
                            col = p["f_hi"]
                        elif row_idx == 1 and y >= 11:
                            col = p["f_sh"]  # grounded water/earth staining at base
                        else:
                            col = p["f_mid"]
                    else:
                        # Stratified natural rock/canyon/ice cliff face
                        band = (gy + int(h2(x // 4, gy // 4, 37) % 3)) % 7
                        if band == 0:
                            col = p["f_sh"]
                        elif band == 1:
                            col = p["f_hi"]
                        elif x % 6 == 0 and h2(x, gy, 59) < 110:
                            col = p["f_sh"]
                        else:
                            col = p["f_mid"]
                    set_px(arr, x, y, col)
            if row_idx == 0:
                # Top overhang lip
                fill_px(arr, 0, 0, T, 2, p["rim"])
                fill_px(arr, 0, 2, T, 3, p["f_sh"])
            if row_idx == 1:
                # Grounded base shadow line
                fill_px(arr, 0, T - 2, T, T, p["f_dk"])
            if side == "l":
                fill_px(arr, 0, 0, 2, T, p["f_dk"])
                fill_px(arr, 2, 0, 3, T, p["f_hi"])
            elif side == "r":
                fill_px(arr, T - 2, 0, T, T, p["f_dk"])
                fill_px(arr, T - 3, 0, T - 2, T, p["f_sh"])
            out[f"face_{row_name}_{side}"] = arr

    # 3) 2 walkable south-facing stair tiles (stair_top, stair_bot)
    for row_idx, sname in enumerate(("stair_top", "stair_bot")):
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        for y in range(T):
            step_y = y % 4
            if step_y == 0:
                col = p["st_sh"]
            elif step_y == 1:
                col = p["st_rim"]
            else:
                col = p["st_hi"]
            fill_px(arr, 2, y, T - 2, y + 1, col)
        # Cheek walls on left & right edges
        fill_px(arr, 0, 0, 2, T, p["f_dk"])
        fill_px(arr, 1, 0, 2, T, p["f_hi"])
        fill_px(arr, T - 2, 0, T, T, p["f_dk"])
        fill_px(arr, T - 2, 0, T - 1, T, p["f_sh"])
        if row_idx == 0:
            fill_px(arr, 2, 0, T - 2, 1, p["st_rim"])
        out[sname] = arr

    return out


def write_cliff_set_folder(spec: dict[str, Any], out_root: Path) -> Path:
    rdir = out_root / spec["slug"]
    rdir.mkdir(parents=True, exist_ok=True)
    tiles = _build_cliff_set(spec["slug"])
    for name in CLIFF_TILE_NAMES:
        Image.fromarray(tiles[name], "RGBA").save(rdir / f"{name}.png")
    return rdir


PACK_C_CLIFFS = TerrainPackDef(
    pack_id="pack-c-cliffs",
    title="Pack C — 8 Elevation Cliff, Retaining Wall & Stair 3/4 Sets",
    kind="cliff",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_c_cliffs",
    specs=lambda: CLIFF_PACK_SPECS,
    builder=write_cliff_set_folder,
)
