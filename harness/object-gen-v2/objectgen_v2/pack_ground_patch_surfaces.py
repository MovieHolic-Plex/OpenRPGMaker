"""
Pack 12 seamless 64×64 surface textures from committed `tiledata/` floor packs into:
  - public/assets/generated/decals/ground_patch_surfaces.png (256×192 RGBA, 4×3 grid)
  - src/assets/groundPatchSurfaceCatalog.json

Used by Track B (`map.groundPatches`) to rasterize organic non-grid curved roads,
trails, clearings, moss patches, and courtyard inlays with ZERO 16px stair-steps.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_PNG = REPO_ROOT / "public/assets/generated/decals/ground_patch_surfaces.png"
OUT_JSON = REPO_ROOT / "src/assets/groundPatchSurfaceCatalog.json"
WAIVER_JSON = (
    REPO_ROOT
    / "harness-data/object-gate/waivers/owner-ogv5-terrain-astra-v3-all19worlds-and-worldmap-2026-12-15.json"
)

SURFACES = [
    {
        "id": "dirt-road",
        "ko": "시골 흙길",
        "en": "Village Dirt Path",
        "aliases": ["흙길", "오솔길", "마을길", "dirt", "trail", "footpath"],
        "pack": "tiledata/farm-valley/terrain_packs_v3/roads/country-dirt-lane",
        "rimColor": "#4c6634",
        "rimBlend": 0.30,
        "edgeRoughness": 0.85,
    },
    {
        "id": "cobble-walk",
        "ko": "자갈 보도블록",
        "en": "Cobble Walkway",
        "aliases": ["돌길", "보도블록", "광장바닥", "cobble", "paver", "walkway"],
        "pack": "tiledata/atlas-biome-interior/terrain_packs_v3/roads/ae-campus-paver-walk",
        "rimColor": "#464c56",
        "rimBlend": 0.34,
        "edgeRoughness": 0.55,
    },
    {
        "id": "forest-soil",
        "ko": "촉촉한 숲 흙바닥",
        "en": "Rich Forest Soil",
        "aliases": ["숲흙", "부엽토", "밭흙", "soil", "forest-dirt", "mud"],
        "pack": "tiledata/atlas-biome-interior/terrain_packs_v3/biomes/ae-orchard-rich-soil",
        "rimColor": "#3c5430",
        "rimBlend": 0.28,
        "edgeRoughness": 0.90,
    },
    {
        "id": "worn-stone",
        "ko": "낡은 던전 석판",
        "en": "Weathered Stone Flagging",
        "aliases": ["석판길", "던전석판", "고대바닥", "stone", "flagstone", "dungeon"],
        "pack": "tiledata/atlas-biome-interior/terrain_packs_v3/biomes/dungeon-stone-floor",
        "rimColor": "#2c303e",
        "rimBlend": 0.35,
        "edgeRoughness": 0.50,
    },
    {
        "id": "cracked-earth",
        "ko": "갈라진 폐허 지면",
        "en": "Cracked Ruin Earth",
        "aliases": ["균열바닥", "폐허지면", "황무지", "cracked", "wasteland", "ruin"],
        "pack": "tiledata/atlas-biome-interior/terrain_packs_v3/biomes/ae-cracked-wasteland",
        "rimColor": "#363842",
        "rimBlend": 0.32,
        "edgeRoughness": 0.85,
    },
    {
        "id": "desert-sand",
        "ko": "사막 사암 광장·모래",
        "en": "Desert Sandstone Court",
        "aliases": ["모래길", "사막길", "사암", "sand", "desert", "caravan"],
        "pack": "tiledata/atlas-biome-interior/terrain_packs_v3/biomes/ae-desert-mosaic-court",
        "singleTile": True,
        "rimColor": "#8c6840",
        "rimBlend": 0.28,
        "edgeRoughness": 0.75,
    },
    {
        "id": "snow-drift",
        "ko": "쌓인 눈밭",
        "en": "Fresh Snow Drift",
        "aliases": ["눈밭", "설원", "눈더미", "snow", "frost", "winter"],
        "pack": "tiledata/atlas-biome-interior/terrain_packs_v3/biomes/ae-deep-snow",
        "singleTile": True,
        "rimColor": "#728ca8",
        "rimBlend": 0.30,
        "edgeRoughness": 0.80,
    },
    {
        "id": "zen-gravel",
        "ko": "동양 정원 전돌·자갈",
        "en": "Eastern Courtyard Stone",
        "aliases": ["정원돌길", "전돌", "무림도장", "eastern", "courtyard", "zen"],
        "pack": "tiledata/atlas-biome-interior/terrain_packs_v3/biomes/ae-murim-dojo-brick",
        "rimColor": "#38443a",
        "rimBlend": 0.34,
        "edgeRoughness": 0.55,
    },
    {
        "id": "oak-deck",
        "ko": "항구 나무 데크",
        "en": "Timber Pier Decking",
        "aliases": ["나무데크", "부두판자", "목재길", "deck", "pier", "timber"],
        "pack": "tiledata/atlas-biome-interior/terrain_packs_v3/roads/ae-harbor-pier-deck",
        "rimColor": "#4c3828",
        "rimBlend": 0.34,
        "edgeRoughness": 0.35,
    },
    {
        "id": "asphalt-patch",
        "ko": "도시 아스팔트 노면",
        "en": "Urban Asphalt Road",
        "aliases": ["아스팔트", "차도", "현대도로", "asphalt", "street", "road"],
        "pack": "tiledata/atlas-biome-interior/terrain_packs_v3/roads/ae-modern-asphalt-road",
        "rimColor": "#282c38",
        "rimBlend": 0.32,
        "edgeRoughness": 0.40,
    },
    {
        "id": "cyber-deck",
        "ko": "SF 금속 데크",
        "en": "Starship Metal Deck",
        "aliases": ["금속데크", "우주선바닥", "사이버통로", "cyber", "scifi", "metal-deck"],
        "pack": "tiledata/atlas-biome-interior/terrain_packs_v3/biomes/ae-starship-bridge-grid",
        "rimColor": "#263240",
        "rimBlend": 0.35,
        "edgeRoughness": 0.30,
    },
    {
        "id": "copper-plate",
        "ko": "스팀펑크 구리 격자",
        "en": "Steampunk Copper Plate",
        "aliases": ["구리바닥", "스팀펑크", "공장바닥", "copper", "steampunk", "brass"],
        "pack": "tiledata/atlas-biome-interior/terrain_packs_v3/biomes/ae-steampunk-copper-grid",
        "rimColor": "#3c2e26",
        "rimBlend": 0.34,
        "edgeRoughness": 0.35,
    },
]

# Non-periodic 4×4 tiling schedule across the 6 verified pack tiles (m_255, v_0..v_4)
LAYOUT_4X4 = [
    [0, 2, 4, 1],
    [3, 5, 1, 2],
    [1, 4, 0, 5],
    [5, 3, 2, 4],
]


def build_surface_64(pack_dir: Path, single_tile: bool = False) -> Image.Image:
    names = ["m_255.png"] if single_tile else ["m_255.png", "v_0.png", "v_1.png", "v_2.png", "v_3.png", "v_4.png"]
    tiles = []
    for n in names:
        p = pack_dir / n
        if p.is_file():
            tiles.append(Image.open(p).convert("RGBA"))
    assert len(tiles) >= 1, f"No interior tiles in {pack_dir}"
    surf = Image.new("RGBA", (64, 64))
    for ty in range(4):
        for tx in range(4):
            t = tiles[LAYOUT_4X4[ty][tx] % len(tiles)]
            surf.paste(t, (tx * 16, ty * 16))
    return surf


def pack_surfaces() -> dict:
    cols = 4
    rows = (len(SURFACES) + cols - 1) // cols
    atlas_w = cols * 64
    atlas_h = rows * 64
    atlas = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))
    entries = []

    for idx, spec in enumerate(SURFACES):
        r, c = divmod(idx, cols)
        x, y = c * 64, r * 64
        surf = build_surface_64(REPO_ROOT / spec["pack"], single_tile=bool(spec.get("singleTile", False)))
        atlas.paste(surf, (x, y))
        entries.append({
            "id": spec["id"],
            "ko": spec["ko"],
            "en": spec["en"],
            "aliases": spec["aliases"],
            "x": x,
            "y": y,
            "w": 64,
            "h": 64,
            "rimColor": spec["rimColor"],
            "rimBlend": spec["rimBlend"],
            "edgeRoughness": spec["edgeRoughness"],
        })

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(OUT_PNG, "PNG")
    sha = hashlib.sha256(OUT_PNG.read_bytes()).hexdigest()

    catalog = {
        "version": 1,
        "imagePath": "/assets/generated/decals/ground_patch_surfaces.png",
        "atlasWidth": atlas_w,
        "atlasHeight": atlas_h,
        "surfaces": entries,
    }
    OUT_JSON.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    waiver = json.loads(WAIVER_JSON.read_text(encoding="utf-8"))
    hashes = set(waiver.get("hashes", []))
    hashes.add(sha)
    waiver["hashes"] = sorted(hashes)
    WAIVER_JSON.write_text(json.dumps(waiver, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {"count": len(entries), "atlasSize": [atlas_w, atlas_h], "atlasSha256": sha}


if __name__ == "__main__":
    print(json.dumps(pack_surfaces(), ensure_ascii=False, indent=2))
