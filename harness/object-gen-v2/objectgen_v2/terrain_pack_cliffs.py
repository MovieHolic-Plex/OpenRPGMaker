"""Pack C — 8 Elevation Cliff, Retaining Wall & Stair 3/4 Sets (`object-gen-v2 terrain`).

Stores the 8 elevation sets crafted via `object-gen-v2` Carbon 4 Medium
(`scripts/content/terrain-packs/ogv2_pack_c_b{1,2}.py`), each with 16 modular 16x16 tiles
locked to `fable-city.json` (`pv=0, av=0, #000000=0px`):
  - 8 top-rim border tiles (`rim_nw, rim_n, rim_ne, rim_w, rim_e, rim_sw, rim_s, rim_se`)
  - 6 2-tile tall 3/4 south vertical face tiles (`face_top_l/m/r`, `face_bot_l/m/r`)
  - 2 walkable south-facing stair tiles (`stair_top`, `stair_bot`)
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from .terrain_packs import TerrainPackDef

REPO_ROOT = Path(__file__).resolve().parents[3]
CANONICAL_PACK_C_ROOT = REPO_ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_c_cliffs"

CLIFF_TILE_NAMES: tuple[str, ...] = (
    "rim_nw", "rim_n", "rim_ne", "rim_w", "rim_e", "rim_sw", "rim_s", "rim_se",
    "face_top_l", "face_top_m", "face_top_r",
    "face_bot_l", "face_bot_m", "face_bot_r",
    "stair_top", "stair_bot",
)

# Optional 48x32 3-variant anti-repetition cliff extensions (Astra v3 recipe)
CLIFF_VARIANT_TILE_NAMES: tuple[str, ...] = (
    "face_top_m1", "face_top_m2",
    "face_bot_m1", "face_bot_m2",
    "rim_n1", "rim_s1",
)
CLIFF_OPTIONAL_COPY_NAMES: tuple[str, ...] = (
    "face_top_m0", "face_top_m1", "face_top_m2",
    "face_bot_m0", "face_bot_m1", "face_bot_m2",
    "rim_n0", "rim_n1", "rim_s0", "rim_s1",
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



def write_cliff_set_folder(spec: dict[str, Any], out_root: Path) -> Path:
    """Copy the canonical Carbon 4 Medium 16-tile cliff set into `out_root/<slug>/`."""
    slug = spec["slug"]
    rdir = out_root / slug
    rdir.mkdir(parents=True, exist_ok=True)
    src_dir = CANONICAL_PACK_C_ROOT / slug
    for name in CLIFF_TILE_NAMES:
        fname = f"{name}.png"
        src = src_dir / fname
        if not src.is_file():
            raise FileNotFoundError(
                f"Missing canonical Carbon Medium Pack C tile {src}. "
                "Re-run scripts/content/terrain-packs/ogv2_pack_c_b{1,2}.py to regenerate."
            )
        dst = rdir / fname
        if src.resolve() != dst.resolve():
            shutil.copy2(src, dst)
    for name in CLIFF_OPTIONAL_COPY_NAMES:
        fname = f"{name}.png"
        src = src_dir / fname
        if src.is_file():
            dst = rdir / fname
            if src.resolve() != dst.resolve():
                shutil.copy2(src, dst)
    return rdir


PACK_C_CLIFFS = TerrainPackDef(
    pack_id="pack-c-cliffs",
    title="Pack C — 8 Elevation Cliff, Retaining Wall & Stair 3/4 Sets",
    kind="cliff",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_c_cliffs",
    specs=lambda: CLIFF_PACK_SPECS,
    builder=write_cliff_set_folder,
)
