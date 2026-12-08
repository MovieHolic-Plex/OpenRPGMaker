"""Pack A — 10 Water & Liquid 8-Way 47-Blob Autotiles (`object-gen-v2 terrain`).

Stores the 10 water/liquid autotiles crafted via `object-gen-v2` Carbon 4 Medium 64x64
shared-seam masters (`scripts/content/terrain-packs/ogv2_pack_a_b{1,2}.py`), strictly locked
to `fable-city.json` (`pv=0, av=0, #000000=0px`), with true 3/4 north basin embankments,
calm interior waves (`luma_std <= 20, mean_grad <= 14`), and ultra-calm outer ground
(`std <= 9.5, grad <= 8.5`).
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from .terrain_packs import CANON_MASKS, TerrainPackDef

REPO_ROOT = Path(__file__).resolve().parents[3]
CANONICAL_PACK_A_ROOT = REPO_ROOT / "tiledata" / "modern-city" / "global2000" / "terrain_packs" / "pack_a_water"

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



def write_water_autotile_folder(spec: dict[str, Any], out_root: Path) -> Path:
    """Copy the canonical Carbon 4 Medium 47-blob water tiles into `out_root/<slug>/`."""
    slug = spec["slug"]
    rdir = out_root / slug
    rdir.mkdir(parents=True, exist_ok=True)
    src_dir = CANONICAL_PACK_A_ROOT / slug
    fnames = [f"m_{m:03d}.png" for m in CANON_MASKS] + [f"v_{i}.png" for i in range(5)] + ["outer.png"]
    for fname in fnames:
        src = src_dir / fname
        if not src.is_file():
            raise FileNotFoundError(
                f"Missing canonical Carbon Medium Pack A tile {src}. "
                "Re-run scripts/content/terrain-packs/ogv2_pack_a_b{1,2}.py to regenerate."
            )
        dst = rdir / fname
        if src.resolve() != dst.resolve():
            shutil.copy2(src, dst)
    return rdir


PACK_A_WATER = TerrainPackDef(
    pack_id="pack-a-water",
    title="Pack A — 10 Water & Liquid 8-Way 47-Blob Autotiles",
    kind="water",
    default_out_rel="tiledata/modern-city/global2000/terrain_packs/pack_a_water",
    specs=lambda: WATER_PACK_SPECS,
    builder=write_water_autotile_folder,
)
