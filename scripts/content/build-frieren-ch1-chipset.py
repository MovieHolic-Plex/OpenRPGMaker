#!/usr/bin/env python3
"""Pure Carbon lossless compositor for Frieren Chapter 1 Prototype chipset (256x144 = 16x9 tiles).

100% pure `Gemini 4 Carbon (medium)` assets — ZERO procedural fallback pixels!
Every tile comes verbatim from verified `object-gen-v2` and `objectgen_v2/terrain.py` outputs
locked to `harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, pure_black=0):

  Terrain 64x64 (4x4 seamless masters):
    - pastoral_grass.png          (carbon-env-terrain)
    - bluemoon_meadow.png         (track2-terrain)
    - northern_plateau_road.png   (track2-terrain)
    - royal_plaza_stone.png       (carbon-env-terrain)
    - canyon_cliff_rock.png       (carbon-env-terrain)

  Signature & Environment Objects (3/4 top-down):
    - himmel_statue.png           (32x48, track2-objects)
    - mimic_chest.png             (32x32, track2-objects)
    - grimoire_lectern.png        (32x32, track2-objects)
    - highland_pine.png           (32x48, carbon-env-objects)
    - silver_birch.png            (32x48, carbon-env-objects)
    - plaza_lantern.png           (16x32, carbon-env-objects)
    - wooden_signpost.png         (16x16, carbon-env-objects)
    - camp_fire.png               (16x16, carbon-env-objects)
    - mossy_boulder.png           (32x32, carbon-env-objects)
    - ancient_pillar.png          (16x48, carbon-env-objects)
    - stone_parapet_seg.png       (16x16, carbon-env-objects)
    - bluemoon_flower_tuft.png    (16x16, carbon-env-objects)

  Cliff & Altar Special Pieces (16x16):
    - cliff_north_lip.png         (carbon-env-terrain/edges)
    - cliff_south_drop.png        (carbon-env-terrain/edges)
    - altar_gold_center.png       (carbon-env-terrain/edges)
"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "qa-runs/frieren-pilot"
OUT_DIR = PILOT / "prototype"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TILE = 16
COLS = 16
ROWS = 9  # 256 x 144 = 144 tiles


def paste_at(sheet: Image.Image, path: Path, col: int, row: int) -> list[int]:
    im = Image.open(path).convert("RGBA")
    assert im.width % TILE == 0 and im.height % TILE == 0, f"{path} size {im.size} not multiple of {TILE}"
    sheet.paste(im, (col * TILE, row * TILE), im)
    tw, th = im.width // TILE, im.height // TILE
    return [(row + dy) * COLS + (col + dx) for dy in range(th) for dx in range(tw)]


def main():
    px_w, px_h = COLS * TILE, ROWS * TILE
    sheet = Image.new("RGBA", (px_w, px_h), (0, 0, 0, 0))

    # Row 0: Tile 0 = Transparent Sky Void (alpha=0 -> reveals panorama!)
    cliff_north_lip = paste_at(sheet, PILOT / "carbon-env-terrain/edges/pieces/cliff_north_lip.png", 1, 0)[0]
    cliff_south_drop = paste_at(sheet, PILOT / "carbon-env-terrain/edges/pieces/cliff_south_drop.png", 2, 0)[0]
    parapet = paste_at(sheet, PILOT / "carbon-env-objects/pieces/stone_parapet_seg.png", 3, 0)[0]
    altar_gold = paste_at(sheet, PILOT / "carbon-env-terrain/edges/pieces/altar_gold_center.png", 4, 0)[0]
    flower_tuft = paste_at(sheet, PILOT / "carbon-env-objects/pieces/bluemoon_flower_tuft.png", 5, 0)[0]
    signpost = paste_at(sheet, PILOT / "carbon-env-objects/pieces/wooden_signpost.png", 6, 0)[0]
    campfire = paste_at(sheet, PILOT / "carbon-env-objects/pieces/camp_fire.png", 7, 0)[0]

    # Rows 1..4: Four 64x64 (4x4) Carbon Seamless Terrain Masters
    pastoral_grass_4x4 = paste_at(sheet, PILOT / "carbon-env-terrain/masters/pastoral_grass.png", 0, 1)
    bluemoon_meadow_4x4 = paste_at(sheet, PILOT / "track2-terrain/masters/bluemoon_meadow.png", 4, 1)
    northern_road_4x4 = paste_at(sheet, PILOT / "track2-terrain/masters/northern_plateau_road.png", 8, 1)
    royal_plaza_4x4 = paste_at(sheet, PILOT / "carbon-env-terrain/masters/royal_plaza_stone.png", 12, 1)

    # Rows 5..8: Canyon Cliff Rock (4x4) + All Carbon 3/4 Objects
    canyon_cliff_4x4 = paste_at(sheet, PILOT / "carbon-env-terrain/masters/canyon_cliff_rock.png", 0, 5)
    himmel_statue = paste_at(sheet, PILOT / "track2-objects/pieces/himmel_statue.png", 4, 5)          # 2x3
    mimic_chest = paste_at(sheet, PILOT / "track2-objects/pieces/mimic_chest.png", 6, 5)              # 2x2
    grimoire_lectern = paste_at(sheet, PILOT / "track2-objects/pieces/grimoire_lectern.png", 8, 5)    # 2x2
    highland_pine = paste_at(sheet, PILOT / "carbon-env-objects/pieces/highland_pine.png", 10, 5)     # 2x3
    silver_birch = paste_at(sheet, PILOT / "carbon-env-objects/pieces/silver_birch.png", 12, 5)       # 2x3
    plaza_lantern = paste_at(sheet, PILOT / "carbon-env-objects/pieces/plaza_lantern.png", 14, 5)     # 1x2
    ancient_pillar = paste_at(sheet, PILOT / "carbon-env-objects/pieces/ancient_pillar.png", 15, 5)   # 1x3
    mossy_boulder = paste_at(sheet, PILOT / "carbon-env-objects/pieces/mossy_boulder.png", 6, 7)      # 2x2

    # Verify zero pure-black (#000000) pixels and binary alpha (0 or 255) across entire composed chipset!
    pure_black = 0
    semi_alpha = 0
    for r, g, b, a in sheet.getdata():
        if a not in (0, 255):
            semi_alpha += 1
        elif a == 255 and (r, g, b) == (0, 0, 0):
            pure_black += 1
    assert pure_black == 0 and semi_alpha == 0, f"Chipset purity check failed: pure_black={pure_black}, semi_alpha={semi_alpha}"

    out_png = OUT_DIR / "frieren_ch1_chipset.png"
    sheet.save(out_png, "PNG")
    sheet.resize((px_w * 2, px_h * 2), Image.Resampling.NEAREST).save(OUT_DIR / "frieren_ch1_chipset_x2.png", "PNG")

    solid = set([
        0,  # sky void
        cliff_south_drop,
        parapet,
        *canyon_cliff_4x4,
        *highland_pine[2:], *silver_birch[2:],
        plaza_lantern[1], signpost, campfire,
        *mossy_boulder,
        *himmel_statue[2:],
        *mimic_chest,
        *grimoire_lectern,
        ancient_pillar[1], ancient_pillar[2],
    ])
    upper_tiles = set([
        *highland_pine, *silver_birch, *plaza_lantern, signpost, campfire,
        *mossy_boulder, *himmel_statue, *mimic_chest, *grimoire_lectern, *ancient_pillar,
    ])

    manifest = {
        "chipsetPath": str(out_png),
        "assetProvenance": "100% Gemini 4 Carbon (medium) via object-gen-v2 & objectgen_v2/terrain.py (fable-city.json)",
        "tileSize": TILE,
        "tilesPerRow": COLS,
        "rows": ROWS,
        "count": COLS * ROWS,
        "width": px_w,
        "height": px_h,
        "purity": {"pureBlack": pure_black, "semiAlpha": semi_alpha},
        "tiles": {
            "skyVoid": 0,
            "cliffNorthLip": cliff_north_lip,
            "cliffSouthDrop": cliff_south_drop,
            "parapet": parapet,
            "altarGold": altar_gold,
            "flowerMagicTile": flower_tuft,
            "signpost": signpost,
            "campfire": campfire,
            "pastoralGrass4x4": pastoral_grass_4x4,
            "bluemoonMeadow4x4": bluemoon_meadow_4x4,
            "northernRoad4x4": northern_road_4x4,
            "royalPlaza4x4": royal_plaza_4x4,
            "canyonCliff4x4": canyon_cliff_4x4,
            "himmelStatue2x3": himmel_statue,
            "mimicChest2x2": mimic_chest,
            "grimoireLectern2x2": grimoire_lectern,
            "pine2x3": highland_pine,
            "birch2x3": silver_birch,
            "lantern1x2": plaza_lantern,
            "pillar1x3": ancient_pillar,
            "boulder2x2": mossy_boulder,
        },
        "solidTiles": sorted(solid),
        "upperTiles": sorted(upper_tiles),
    }
    manifest_path = OUT_DIR / "frieren_ch1_chipset_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Pure Carbon Chipset composed: {out_png} ({px_w}x{px_h}, {COLS*ROWS} tiles, pure_black=0, av=0)")


if __name__ == "__main__":
    main()
