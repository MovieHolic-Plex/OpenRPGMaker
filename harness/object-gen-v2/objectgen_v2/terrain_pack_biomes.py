"""Pack E — 12 Outdoor Biome & Indoor Floor 8-Way 47-Blob Autotiles (`object-gen-v2 terrain`).

Stores the 6 outdoor biome floors (autumn-leaves, forest-moss, farmland-soil, beach-sand,
volcanic-crater, snow-turf) and 6 indoor floors (wood-parquet, tatami-mat, marble-floor,
checker-tile, red-carpet, factory-concrete) crafted via `object-gen-v2` Carbon 4 Medium
64x64 shared-seam masters (`scripts/content/terrain-packs/ogv2_pack_e_b{1,2}.py`).

Each folder contains 47 canonical 8-way blob masks (`m_000..m_255`), 5 interior variants
(`v_0..v_4` sampled from `master_64`), and 1 matching `outer.png`, locked to `fable-city.json`
(`pv=0, av=0, #000000=0px`) and the Figure-Ground Calmness Law (`std <= 12.5, grad <= 10.5`).
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from .terrain_packs import CANON_MASKS, TerrainPackDef

REPO_ROOT = Path(__file__).resolve().parents[3]
CANONICAL_PACK_E_ROOT = REPO_ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_e_biomes"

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



def write_biome_autotile_folder(spec: dict[str, Any], out_root: Path) -> Path:
    """Copy the canonical Carbon 4 Medium 47-blob biome/indoor floor tiles into `out_root/<slug>/`."""
    slug = spec["slug"]
    rdir = out_root / slug
    rdir.mkdir(parents=True, exist_ok=True)
    src_dir = CANONICAL_PACK_E_ROOT / slug
    fnames = [f"m_{m:03d}.png" for m in CANON_MASKS] + [f"v_{i}.png" for i in range(5)] + ["outer.png"]
    for fname in fnames:
        src = src_dir / fname
        if not src.is_file():
            raise FileNotFoundError(
                f"Missing canonical Carbon Medium Pack E tile {src}. "
                "Re-run scripts/content/terrain-packs/ogv2_pack_e_b{1,2}.py to regenerate."
            )
        dst = rdir / fname
        if src.resolve() != dst.resolve():
            shutil.copy2(src, dst)
    return rdir


PACK_E_BIOMES = TerrainPackDef(
    pack_id="pack-e-biomes",
    title="Pack E — 12 Outdoor Biome & Indoor Floor 8-Way 47-Blob Autotiles",
    kind="biome",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_e_biomes",
    specs=lambda: BIOME_PACK_SPECS,
    builder=write_biome_autotile_folder,
)
