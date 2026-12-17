"""
Pack the 36 hand-pixeled (gpt-6.3-astra medium + object-gen-v2 + pixel-dot-authoring)
ground decal 1x PNGs from `tiledata/ground-decals/pieces/` into:
  - public/assets/generated/decals/ground_decals.png
  - src/assets/groundDecalCatalog.json

Verifies every single piece against its own worldview locked palette
(palette_violations == 0, alpha_violations == 0, pure_black_pixels == 0)
and records all piece & atlas SHA-256 hashes in the standing owner waiver.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from PIL import Image

from .palette import load_palette, verify_sprite

REPO_ROOT = Path(__file__).resolve().parents[3]
PIECES_DIR = REPO_ROOT / "tiledata/ground-decals/pieces"
OUT_PNG = REPO_ROOT / "public/assets/generated/decals/ground_decals.png"
OUT_JSON = REPO_ROOT / "src/assets/groundDecalCatalog.json"
WAIVER_JSON = (
    REPO_ROOT
    / "harness-data/object-gate/waivers/owner-ogv5-terrain-astra-v3-all19worlds-and-worldmap-2026-12-15.json"
)

PAL_GROUND_BASE28 = "harness/object-gen-v2/palettes/ground-decals-base28.json"
PAL_GROUND_FULL = "harness/object-gen-v2/palettes/ground-decals.json"
PAL_GROUND_SUNLIT = "harness/object-gen-v2/palettes/ground-decals-sunlit.json"

# (id, category, ko, en, aliases, w, h, defaultAlpha, paletteRel)
# 2-Profile Ground-Decal Palette Architecture:
#   - Profile A (Weathered/Moody): 16 Base-28 + 4 Focal-8 = 20 decals (dungeon, snow/volcanic, modern/sci-fi)
#   - Profile B (Sunlit Daylight): 16 Sunlit-29 decals (meadow 8, village road 6, desert 2)
SPECS: list[tuple[str, str, str, str, list[str], int, int, float, str]] = [
    # meadow (8) — Sunlit Daylight
    ("decal-ancient-slabs", "meadow", "고대 이끼 석판", "Weathered Ancient Stone Slabs", ["ancient-slabs", "고대석판", "이끼석판", "유적석판"], 48, 32, 1.0, PAL_GROUND_SUNLIT),
    ("decal-wildflowers-white", "meadow", "하얀 들꽃 무리", "White & Gold Wildflower Cluster", ["wildflowers-white", "하얀들꽃", "들꽃무리", "야생화"], 28, 20, 1.0, PAL_GROUND_SUNLIT),
    ("decal-wildflowers-pink", "meadow", "분홍 들꽃 무리", "Pink & Lavender Wildflower Cluster", ["wildflowers-pink", "분홍들꽃", "꽃다발", "보라들꽃"], 28, 20, 1.0, PAL_GROUND_SUNLIT),
    ("decal-grass-tufts", "meadow", "조각된 풀잎 다발", "Sculpted Meadow Grass Tufts", ["grass-tufts", "풀잎다발", "잔풀", "풀포기"], 28, 16, 1.0, PAL_GROUND_SUNLIT),
    ("decal-moss-stepping", "meadow", "이끼 징검돌", "Mossy Stepping Stones", ["moss-stepping", "이끼징검돌", "징검돌", "정원돌"], 40, 24, 1.0, PAL_GROUND_SUNLIT),
    ("decal-autumn-leaves", "meadow", "단풍 낙엽 더미", "Drifted Autumn Leaf Pile", ["autumn-leaves", "단풍낙엽", "낙엽더미", "가을낙엽"], 36, 24, 1.0, PAL_GROUND_SUNLIT),
    ("decal-clover-sprouts", "meadow", "클로버 새싹 패치", "Clover & Sprout Patch", ["clover-sprouts", "클로버", "새싹패치", "풀새싹"], 24, 16, 1.0, PAL_GROUND_SUNLIT),
    ("decal-dirt-hollow", "meadow", "패인 흙 자갈 웅덩이", "Sunken Dirt & Pebble Hollow", ["dirt-hollow", "흙웅덩이", "자갈패치", "패인흙"], 36, 24, 1.0, PAL_GROUND_SUNLIT),
    # road (6) — Sunlit Daylight
    ("decal-worn-cobbles", "road", "낡은 포석 돌길 패치", "Worn Cobblestone Patch", ["worn-cobbles", "낡은포석", "돌길패치", "코블스톤"], 40, 24, 1.0, PAL_GROUND_SUNLIT),
    ("decal-wagon-ruts", "road", "마차 바퀴 자국", "Wagon Wheel Rut Segment", ["wagon-ruts", "바퀴자국", "마차자국", "수레바퀴"], 48, 16, 0.9, PAL_GROUND_SUNLIT),
    ("decal-road-pebbles", "road", "길가 조약돌 무리", "Scattered Road Pebbles", ["road-pebbles", "조약돌", "길가돌", "자갈무리"], 28, 16, 1.0, PAL_GROUND_SUNLIT),
    ("decal-rain-puddle", "road", "얕은 빗물 웅덩이", "Shallow Rain Puddle", ["rain-puddle", "빗물웅덩이", "물웅덩이", "웅덩이"], 36, 24, 0.92, PAL_GROUND_SUNLIT),
    ("decal-plank-repair", "road", "덧댄 목조 판자", "Patched Timber Deck Planks", ["plank-repair", "덧댄판자", "나무판자", "부두판자"], 32, 20, 1.0, PAL_GROUND_SUNLIT),
    ("decal-sakura-drift", "road", "쌓인 벚꽃잎 더미", "Fallen Sakura Petal Drift", ["sakura-drift", "벚꽃잎", "꽃잎더미", "사쿠라꽃잎"], 36, 24, 1.0, PAL_GROUND_SUNLIT),
    # dungeon (8) — Weathered Base-28 (+ Focal-8 arcane inlay)
    ("decal-floor-grate", "dungeon", "매립형 철제 배수구", "Recessed Iron Floor Grate", ["floor-grate", "배수구", "철제그레이트", "바닥환기구"], 36, 24, 1.0, PAL_GROUND_BASE28),
    ("decal-stone-medallion", "dungeon", "석재 바닥 원형 문양", "Carved Stone Floor Medallion", ["stone-medallion", "바닥문양", "원형문양", "신전문양"], 40, 40, 1.0, PAL_GROUND_BASE28),
    ("decal-flagstone-crack", "dungeon", "갈라진 판석 균열", "Fractured Flagstone Crack", ["flagstone-crack", "판석균열", "바닥균열", "석재금"], 28, 16, 0.95, PAL_GROUND_BASE28),
    ("decal-moss-corner", "dungeon", "습한 석재 이끼 번짐", "Damp Dungeon Moss Patch", ["moss-corner", "석재이끼", "던전이끼", "이끼번짐"], 24, 24, 0.95, PAL_GROUND_BASE28),
    ("decal-rubble-bones", "dungeon", "무너진 돌조각과 유골", "Scattered Rubble & Bones", ["rubble-bones", "돌조각", "유골흔적", "던전잔해"], 32, 20, 1.0, PAL_GROUND_BASE28),
    ("decal-arcane-inlay", "dungeon", "고대 마법진 바닥 상감", "Arcane Floor Rune Inlay", ["arcane-inlay", "마법진상감", "바닥마법진", "룬문양"], 40, 40, 0.92, PAL_GROUND_FULL),
    ("decal-damp-stain", "dungeon", "지하 수로 습기 물자국", "Damp Sewer Water Stain", ["damp-stain", "습기자국", "물자국", "수로얼룩"], 28, 20, 0.88, PAL_GROUND_BASE28),
    ("decal-sunken-bricks", "dungeon", "주저앉은 벽돌 패치", "Sunken Brick Floor Patch", ["sunken-bricks", "벽돌패치", "주저앉은벽돌", "고벽돌"], 32, 24, 1.0, PAL_GROUND_BASE28),
    # wilderness (6) — Desert Sunlit (2) + Snow/Volcanic Weathered/Focal (4)
    ("decal-sand-ripples", "wilderness", "바람결 모래 능선", "Wind-Carved Sand Ripples", ["sand-ripples", "모래물결", "사막능선", "바람결"], 48, 24, 0.92, PAL_GROUND_SUNLIT),
    ("decal-buried-ruin", "wilderness", "모래에 묻힌 유적 석판", "Sand-Buried Ruin Slab", ["buried-ruin", "사막유적", "묻힌석판", "폐허조각"], 40, 24, 1.0, PAL_GROUND_SUNLIT),
    ("decal-snowdrift", "wilderness", "바람에 쌓인 눈더미", "Sculpted Snowdrift Ridge", ["snowdrift", "눈더미", "설원능선", "눈결"], 48, 24, 0.95, PAL_GROUND_FULL),
    ("decal-ice-fissure", "wilderness", "빙판 표면 균열", "Glacial Ice Surface Fissure", ["ice-fissure", "빙판균열", "얼음금", "빙하균열"], 36, 24, 0.95, PAL_GROUND_FULL),
    ("decal-magma-crust", "wilderness", "용암 지각 틈새 균열", "Cooled Magma Crust Crack", ["magma-crust", "용암균열", "마그마틈", "화산균열"], 40, 28, 1.0, PAL_GROUND_FULL),
    ("decal-ash-pebbles", "wilderness", "현무암 화산 자갈", "Volcanic Basalt Pebbles", ["ash-pebbles", "현무암자갈", "화산자갈", "검은자갈"], 28, 18, 1.0, PAL_GROUND_BASE28),
    # modern (8) — Weathered Base-28 (+ Focal-8 cyber conduit)
    ("decal-asphalt-crack", "modern", "아스팔트 균열", "Asphalt Road Crack", ["asphalt-crack", "아스팔트균열", "도로금", "포장균열"], 40, 28, 0.95, PAL_GROUND_BASE28),
    ("decal-manhole-cover", "modern", "도시 맨홀 뚜껑", "City Iron Manhole Cover", ["manhole-cover", "맨홀", "맨홀뚜껑", "하수구뚜껑"], 28, 28, 1.0, PAL_GROUND_BASE28),
    ("decal-road-arrow", "modern", "도로 직진 화살표", "Painted Road Lane Arrow", ["road-arrow", "도로화살표", "차선화살표", "직진표시"], 28, 40, 0.9, PAL_GROUND_BASE28),
    ("decal-gutter-leaves", "modern", "보도 틈 잡초와 낙엽", "Sidewalk Gutter Weeds & Leaves", ["gutter-leaves", "보도잡초", "길가낙엽", "틈새잡초"], 32, 16, 1.0, PAL_GROUND_BASE28),
    ("decal-cyber-conduit", "modern", "사이버 바닥 발광 도관", "Cyber Recessed Floor Conduit", ["cyber-conduit", "사이버도관", "바닥배선", "네온도관"], 48, 16, 1.0, PAL_GROUND_FULL),
    ("decal-starship-hatch", "modern", "우주선 갑판 정비 해치", "Starship Deck Maintenance Hatch", ["starship-hatch", "갑판해치", "우주선해치", "정비해치"], 36, 36, 1.0, PAL_GROUND_BASE28),
    ("decal-hazard-strip", "modern", "공업 구역 경고 띠", "Industrial Caution Hazard Strip", ["hazard-strip", "경고띠", "안전선", "위험빗금"], 48, 16, 0.95, PAL_GROUND_BASE28),
    ("decal-oil-sheen", "modern", "격납고 기름 얼룩", "Garage Oil Sheen Stain", ["oil-sheen", "기름얼룩", "오일얼룩", "차고자국"], 28, 20, 0.88, PAL_GROUND_BASE28),
]


def pack_all() -> dict:
    pal_cache: dict[str, set[tuple[int, int, int]]] = {}
    loaded: list[tuple[tuple, Image.Image, str]] = []
    piece_hashes: set[str] = set()

    for spec in SPECS:
        did, _cat, _ko, _en, _al, exp_w, exp_h, _da, pal_rel = spec
        p = PIECES_DIR / f"{did}.png"
        if not p.is_file():
            raise FileNotFoundError(f"Missing hand-pixeled decal piece: {p}")
        if pal_rel not in pal_cache:
            pal_cache[pal_rel] = load_palette(REPO_ROOT / pal_rel)
        pal_set = pal_cache[pal_rel]
        rep = verify_sprite(p, pal_set, tile_size=1, forbid_pure_black=True)
        assert rep.palette_violations == 0, f"{did}: pv={rep.palette_violations}"
        assert rep.alpha_violations == 0, f"{did}: av={rep.alpha_violations}"
        assert rep.pure_black_pixels == 0, f"{did}: pb={rep.pure_black_pixels}"
        im = Image.open(p).convert("RGBA")
        assert im.size == (exp_w, exp_h), f"{did}: expected {(exp_w, exp_h)}, got {im.size}"
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        piece_hashes.add(sha)
        loaded.append((spec, im, sha))

    atlas_w = 512
    pad = 2
    cx, cy, row_h = pad, pad, 0
    placements: list[dict] = []
    coords: list[tuple[int, int, Image.Image]] = []

    for spec, im, _sha in loaded:
        did, cat, ko, en, aliases, sw, sh, da, _pal = spec
        if cx + sw + pad > atlas_w:
            cx = pad
            cy += row_h + pad
            row_h = 0
        coords.append((cx, cy, im))
        entry: dict = {
            "id": did,
            "category": cat,
            "ko": ko,
            "en": en,
            "aliases": aliases,
            "x": cx,
            "y": cy,
            "w": sw,
            "h": sh,
        }
        if da < 1.0:
            entry["defaultAlpha"] = da
        placements.append(entry)
        cx += sw + pad
        row_h = max(row_h, sh)

    atlas_h = ((cy + row_h + pad + 15) // 16) * 16
    atlas = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))
    for x, y, im in coords:
        atlas.paste(im, (x, y))

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(OUT_PNG)

    # Verify packed atlas binary alpha & zero pure black
    union_pal = set().union(*pal_cache.values())
    atlas_rep = verify_sprite(OUT_PNG, union_pal, tile_size=16, forbid_pure_black=True)
    assert atlas_rep.palette_violations == 0
    assert atlas_rep.alpha_violations == 0
    assert atlas_rep.pure_black_pixels == 0

    catalog = {
        "version": 1,
        "imagePath": "/assets/generated/decals/ground_decals.png",
        "atlasWidth": atlas_w,
        "atlasHeight": atlas_h,
        "decals": placements,
    }
    OUT_JSON.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    atlas_sha = hashlib.sha256(OUT_PNG.read_bytes()).hexdigest()
    waiver = json.loads(WAIVER_JSON.read_text(encoding="utf-8"))
    waiver["hashes"] = sorted(set(waiver["hashes"]) | piece_hashes | {atlas_sha})
    waiver["summary"]["uniqueSha256"] = len(waiver["hashes"])
    waiver["summary"]["groundDecalAtlasSprites"] = len(placements)
    WAIVER_JSON.write_text(json.dumps(waiver, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "count": len(placements),
        "atlasSize": [atlas_w, atlas_h],
        "atlasSha256": atlas_sha,
        "pieceHashesAdded": len(piece_hashes),
        "uniqueWaiverHashes": len(waiver["hashes"]),
        "pv": atlas_rep.palette_violations,
        "av": atlas_rep.alpha_violations,
        "pb": atlas_rep.pure_black_pixels,
    }


if __name__ == "__main__":
    print(json.dumps(pack_all(), indent=2))
