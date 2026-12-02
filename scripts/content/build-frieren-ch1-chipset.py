#!/usr/bin/env python3
"""Compose the Frieren Chapter 1 Prototype 16px custom chipset (256x256 = 16x16 tiles).

Combines Carbon-generated Track 2 terrain & object assets verbatim:
  - bluemoon_meadow.png (64x64 -> 4x4 seamless Blue-Moon Weed meadow tiles)
  - northern_plateau_road.png (64x64 -> 4x4 seamless Northern Plateau stone road tiles)
  - himmel_statue.png (32x48 -> 2x3 tiles)
  - mimic_chest.png (32x32 -> 2x2 tiles)
  - grimoire_lectern.png (32x32 -> 2x2 tiles)
Plus harmonized 16px pastoral grass, transparent flower overlay tiles (for Field Folk-Magic),
cliff overlook edges (with transparent Tile 0 so sky/valley panoramas shine through),
stone parapet walls, pine/birch trees, campfire, wooden signpost, and ancient altar pillars.
"""
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "qa-runs/frieren-pilot"
OUT_DIR = PILOT / "prototype"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TILE = 16
COLS = 16
ROWS = 10  # 256 x 160 = 160 tiles


def tile_xy(tid: int) -> tuple[int, int]:
    return (tid % COLS) * TILE, (tid // COLS) * TILE


def paste_at_tile(sheet: Image.Image, img: Image.Image, col: int, row: int) -> list[int]:
    sheet.paste(img, (col * TILE, row * TILE), img if img.mode == "RGBA" else None)
    tw = img.width // TILE
    th = img.height // TILE
    ids = []
    for dy in range(th):
        for dx in range(tw):
            ids.append((row + dy) * COLS + (col + dx))
    return ids


def put(px, x, y, c):
    if 0 <= x < px_w and 0 <= y < px_h:
        px[x, y] = c


def main():
    global px_w, px_h
    px_w, px_h = COLS * TILE, ROWS * TILE
    sheet = Image.new("RGBA", (px_w, px_h), (0, 0, 0, 0))

    # Load Track 2 Carbon masters verbatim
    meadow = Image.open(PILOT / "track2-terrain/masters/bluemoon_meadow.png").convert("RGBA")
    road = Image.open(PILOT / "track2-terrain/masters/northern_plateau_road.png").convert("RGBA")
    statue = Image.open(PILOT / "track2-objects/pieces/himmel_statue.png").convert("RGBA")
    mimic = Image.open(PILOT / "track2-objects/pieces/mimic_chest.png").convert("RGBA")
    lectern = Image.open(PILOT / "track2-objects/pieces/grimoire_lectern.png").convert("RGBA")

    # Palette harmonized to Track 2 meadow & road (no #000000 pure black!)
    GRASS_D = (66, 118, 52, 255)
    GRASS_M = (84, 142, 64, 255)
    GRASS_L = (108, 166, 78, 255)
    GRASS_H = (132, 186, 96, 255)
    BM_DEEP = (68, 92, 188, 255)
    BM_MID = (106, 148, 232, 255)
    BM_LIGHT = (168, 206, 252, 255)
    BM_CORE = (242, 248, 255, 255)

    STONE_OUT = (46, 52, 66, 255)
    STONE_D = (84, 92, 112, 255)
    STONE_M = (122, 130, 150, 255)
    STONE_L = (158, 166, 184, 255)
    STONE_H = (192, 198, 214, 255)

    CLIFF_OUT = (44, 38, 48, 255)
    CLIFF_D = (82, 70, 68, 255)
    CLIFF_M = (114, 98, 92, 255)
    CLIFF_L = (146, 128, 118, 255)

    WOOD_OUT = (48, 34, 26, 255)
    WOOD_D = (96, 66, 44, 255)
    WOOD_M = (138, 98, 64, 255)
    WOOD_L = (176, 134, 90, 255)

    LEAF_OUT = (30, 56, 38, 255)
    LEAF_D = (44, 86, 50, 255)
    LEAF_M = (66, 120, 64, 255)
    LEAF_L = (98, 156, 84, 255)
    LEAF_H = (134, 188, 108, 255)

    GOLD_D = (154, 118, 48, 255)
    GOLD_L = (224, 188, 94, 255)
    FIRE_R = (228, 96, 48, 255)
    FIRE_O = (248, 168, 64, 255)
    FIRE_Y = (255, 238, 148, 255)

    px = sheet.load()
    rng = random.Random(20261202)

    # --- ROW 0 ---
    # Tile 0: Pure Transparent (Sky / Canyon Overlook Void -> reveals MapBackground panorama!)
    # Tiles 1..4: Pastoral Meadow Grass (4 organic variations matching bluemoon_meadow)
    for var in range(4):
        ox, oy = tile_xy(1 + var)
        for y in range(TILE):
            for x in range(TILE):
                n = ((x * 7 + y * 13 + var * 29) ^ (x * 3 - y * 5)) & 15
                c = GRASS_M
                if n in (0, 1, 2):
                    c = GRASS_D
                elif n in (12, 13, 14):
                    c = GRASS_L
                elif n == 15 and ((x + y + var) % 3 == 0):
                    c = GRASS_H
                px[ox + x, oy + y] = c
        # Little grass blade tufts
        for _ in range(4 + var):
            gx = rng.randint(1, 14)
            gy = rng.randint(2, 14)
            px[ox + gx, oy + gy] = GRASS_D
            px[ox + gx, oy + gy - 1] = GRASS_H

    # Tiles 5..8: Transparent Blue-Moon Weed Blossom Overlays (for Field Folk-Magic & meadow accents!)
    flower_layouts = [
        [(4, 5), (11, 4), (7, 11), (13, 12), (3, 12)],  # Tile 5: lush cluster (Plugin Flower Magic!)
        [(5, 6), (11, 10), (3, 11)],                    # Tile 6: medium tuft
        [(8, 7), (4, 12), (12, 5)],                     # Tile 7: airy petals
        [(6, 4), (10, 8), (5, 13), (12, 13)],           # Tile 8: dense blossom
    ]
    for idx, pts in enumerate(flower_layouts):
        ox, oy = tile_xy(5 + idx)
        for fx, fy in pts:
            # Tiny stem & leaf
            if fy + 2 < TILE:
                px[ox + fx, oy + fy + 2] = GRASS_D
            if fy + 1 < TILE:
                px[ox + fx, oy + fy + 1] = GRASS_L
                if fx - 1 >= 0:
                    px[ox + fx - 1, oy + fy + 1] = GRASS_D
            # 5-pixel glowing blue-moon blossom
            for dx, dy, col in [
                (0, -1, BM_LIGHT), (-1, 0, BM_MID), (1, 0, BM_MID),
                (0, 1, BM_DEEP), (0, 0, BM_CORE)
            ]:
                tx, ty = fx + dx, fy + dy
                if 0 <= tx < TILE and 0 <= ty < TILE:
                    px[ox + tx, oy + ty] = col

    # Tile 9: North Cliff Grass Lip (top 6px transparent sky, bottom 10px grass overhang + stone lip)
    ox, oy = tile_xy(9)
    for y in range(5, TILE):
        for x in range(TILE):
            if y == 5:
                px[ox + x, oy + y] = CLIFF_OUT if (x % 3 != 0) else GRASS_D
            elif y in (6, 7):
                px[ox + x, oy + y] = GRASS_L if ((x + y) % 2 == 0) else GRASS_H
            elif y in (8, 9, 10):
                px[ox + x, oy + y] = GRASS_M if ((x * 3 + y) % 4 != 0) else GRASS_D
            else:
                px[ox + x, oy + y] = GRASS_M if ((x + y) % 3 != 0) else GRASS_L

    # Tile 10: South Cliff Edge Drop (top 11px grass overhang, bottom 5px rocky drop edge)
    ox, oy = tile_xy(10)
    for y in range(TILE):
        for x in range(TILE):
            if y < 9:
                px[ox + x, oy + y] = GRASS_M if ((x + y) % 3 != 0) else GRASS_L
            elif y == 9:
                px[ox + x, oy + y] = GRASS_D if (x % 2 == 0) else GRASS_M
            elif y == 10:
                px[ox + x, oy + y] = CLIFF_OUT
            elif y in (11, 12, 13):
                px[ox + x, oy + y] = CLIFF_L if ((x + y) % 3 == 0) else CLIFF_M
            else:
                px[ox + x, oy + y] = CLIFF_D

    # Tile 11: Cliff Vertical Rock Face (16x16 solid rock wall)
    ox, oy = tile_xy(11)
    for y in range(TILE):
        for x in range(TILE):
            seam = (y in (5, 11) and x % 4 != 0) or (x in (4, 12) and y % 3 != 0)
            if seam:
                px[ox + x, oy + y] = CLIFF_OUT
            elif (x + y * 2) % 7 == 0:
                px[ox + x, oy + y] = CLIFF_L
            elif (x * 3 + y) % 5 == 0:
                px[ox + x, oy + y] = CLIFF_D
            else:
                px[ox + x, oy + y] = CLIFF_M

    # Tile 12: Canyon Stone Parapet / Low Wall (transparent sky upper 5px, 3/4 stone ledge below)
    ox, oy = tile_xy(12)
    for y in range(4, TILE):
        for x in range(TILE):
            if y == 4:
                px[ox + x, oy + y] = STONE_OUT
            elif y in (5, 6, 7):
                px[ox + x, oy + y] = STONE_H if y == 5 else STONE_L
                if x in (0, 8):
                    px[ox + x, oy + y] = STONE_M
            elif y == 8:
                px[ox + x, oy + y] = STONE_OUT
            elif y < 15:
                px[ox + x, oy + y] = STONE_M if ((x + y) % 4 != 0) else STONE_D
                if x in (0, 8):
                    px[ox + x, oy + y] = STONE_D
            else:
                px[ox + x, oy + y] = STONE_OUT

    # Tiles 13..15: Plaza & Altar Sacred Stone Pavers
    for idx in range(3):
        ox, oy = tile_xy(13 + idx)
        for y in range(TILE):
            for x in range(TILE):
                border = (x == 0 or y == 0)
                inner = (x == 1 or y == 1)
                if border:
                    c = STONE_D
                elif inner:
                    c = STONE_H if idx != 2 else GOLD_L
                elif idx == 2 and (4 <= x <= 11 and 4 <= y <= 11) and (x in (4, 11) or y in (4, 11)):
                    c = GOLD_D
                else:
                    c = STONE_L if ((x + y + idx) % 5 != 0) else STONE_M
                px[ox + x, oy + y] = c

    # --- ROWS 1..4: Track 2 Carbon Terrain Masters Verbatim! ---
    meadow_ids = paste_at_tile(sheet, meadow, col=0, row=1)  # 4x4 at (0,1)..(3,4)
    road_ids = paste_at_tile(sheet, road, col=4, row=1)      # 4x4 at (4,1)..(7,4)

    # --- ROWS 1..3, COLS 8..11: Highland Pine Tree (2x3) + Birch Tree (2x3) ---
    def draw_tree(col: int, row: int, birch: bool = False):
        ox, oy = col * TILE, row * TILE
        w, h = 32, 48
        # Soft ground shadow
        for y in range(38, 46):
            for x in range(6, 26):
                if ((x - 16) / 10.0) ** 2 + ((y - 42) / 4.0) ** 2 <= 1.0:
                    px[ox + x, oy + y] = (34, 58, 38, 175)
        # Trunk
        for y in range(28, 44):
            for x in range(13, 19):
                if birch:
                    c = STONE_H if x in (14, 15, 16) else STONE_M
                    if y in (31, 36, 40) and x in (14, 15):
                        c = STONE_OUT
                else:
                    c = WOOD_L if x == 14 else (WOOD_M if x in (15, 16) else WOOD_D)
                if x in (13, 18):
                    c = WOOD_OUT if not birch else STONE_OUT
                px[ox + x, oy + y] = c
        # Layered foliage crown (3/4 top-lit)
        blobs = [(16, 12, 10, 8), (10, 20, 8, 7), (22, 20, 8, 7), (16, 25, 11, 7)]
        l_out = LEAF_OUT
        l_d = LEAF_D if not birch else (58, 106, 62, 255)
        l_m = LEAF_M if not birch else (92, 152, 82, 255)
        l_l = LEAF_L if not birch else (136, 188, 106, 255)
        l_h = LEAF_H if not birch else (178, 218, 138, 255)
        mask = [[False] * w for _ in range(h)]
        for bx, by, rx, ry in blobs:
            for y in range(max(1, by - ry), min(36, by + ry + 1)):
                for x in range(max(1, bx - rx), min(31, bx + rx + 1)):
                    if ((x - bx) / rx) ** 2 + ((y - by) / ry) ** 2 <= 1.0:
                        mask[y][x] = True
        for y in range(1, 36):
            for x in range(1, 31):
                if not mask[y][x]:
                    continue
                edge = any(not mask[y + dy][x + dx] for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
                if edge:
                    c = l_out
                else:
                    lit = (24 - y) * 0.7 + (18 - x) * 0.45 + ((x * 5 + y * 7) % 5) - 2
                    if lit > 12:
                        c = l_h
                    elif lit > 6:
                        c = l_l
                    elif lit > 0:
                        c = l_m
                    else:
                        c = l_d
                px[ox + x, oy + y] = c

    draw_tree(8, 1, birch=False)
    draw_tree(10, 1, birch=True)
    pine_ids = [(1 + dy) * COLS + (8 + dx) for dy in range(3) for dx in range(2)]
    birch_ids = [(1 + dy) * COLS + (10 + dx) for dy in range(3) for dx in range(2)]

    # --- ROWS 1..2, COLS 12..15: Street Lantern (1x2), Signpost (1x1), Campfire (1x1), Boulders (2x2) ---
    # Lantern at col=12, row=1..2
    ox, oy = 12 * TILE, 1 * TILE
    for y in range(2, 30):
        px[ox + 7, oy + y] = STONE_OUT
        px[ox + 8, oy + y] = STONE_M
        px[ox + 9, oy + y] = STONE_OUT
    # Lantern head glowing amber
    for y in range(3, 11):
        for x in range(5, 12):
            if y in (3, 10) or x in (5, 11):
                px[ox + x, oy + y] = STONE_OUT
            elif y in (5, 6, 7) and x in (7, 8, 9):
                px[ox + x, oy + y] = FIRE_Y
            else:
                px[ox + x, oy + y] = FIRE_O
    for x in range(6, 11):
        px[ox + x, oy + 29] = STONE_D
        px[ox + x, oy + 30] = STONE_OUT
    lantern_ids = [1 * COLS + 12, 2 * COLS + 12]

    # Wooden Signpost at col=13, row=1
    ox, oy = 13 * TILE, 1 * TILE
    for y in range(3, 15):
        for x in range(7, 10):
            px[ox + x, oy + y] = WOOD_OUT if x in (7, 9) else WOOD_D
    for y in range(3, 10):
        for x in range(2, 14):
            if y in (3, 9) or x in (2, 13):
                px[ox + x, oy + y] = WOOD_OUT
            elif y == 4:
                px[ox + x, oy + y] = WOOD_L
            else:
                px[ox + x, oy + y] = WOOD_M
    signpost_id = 1 * COLS + 13

    # Warm Campfire at col=13, row=2
    ox, oy = 13 * TILE, 2 * TILE
    for angle in range(0, 360, 45):
        rx = int(8 + math.cos(math.radians(angle)) * 5)
        ry = int(11 + math.sin(math.radians(angle)) * 3)
        for dx in (-1, 0, 1):
            for dy in (-1, 0):
                if 0 <= rx + dx < TILE and 0 <= ry + dy < TILE:
                    px[ox + rx + dx, oy + ry + dy] = STONE_M if dy == -1 else STONE_D
    for y in range(4, 12):
        w_f = max(1, (y - 3) // 2 + 1) if y < 9 else max(1, 12 - y)
        for x in range(8 - w_f, 8 + w_f + 1):
            c = FIRE_Y if (abs(x - 8) <= 1 and y >= 7) else (FIRE_O if y >= 6 else FIRE_R)
            px[ox + x, oy + y] = c
    campfire_id = 2 * COLS + 13

    # Mossy Highland Boulder (2x2) at col=14..15, row=1..2
    ox, oy = 14 * TILE, 1 * TILE
    for y in range(4, 29):
        for x in range(3, 29):
            d = ((x - 16) / 12.5) ** 2 + ((y - 17) / 11.0) ** 2
            if d <= 1.0:
                if d > 0.84:
                    c = STONE_OUT
                elif y < 12 and x < 18:
                    c = STONE_H if (x + y) % 3 != 0 else LEAF_L
                elif y < 18:
                    c = STONE_L if (x + y) % 4 != 0 else STONE_M
                else:
                    c = STONE_D
                px[ox + x, oy + y] = c
    boulder_ids = [1 * COLS + 14, 1 * COLS + 15, 2 * COLS + 14, 2 * COLS + 15]

    # --- ROWS 5..7: Track 2 Carbon Object-Gen-V2 Unique Frieren Props Verbatim! ---
    statue_ids = paste_at_tile(sheet, statue, col=0, row=5)    # 2x3 at (0,5)..(1,7)
    mimic_ids = paste_at_tile(sheet, mimic, col=2, row=5)      # 2x2 at (2,5)..(3,6)
    lectern_ids = paste_at_tile(sheet, lectern, col=4, row=5)  # 2x2 at (4,5)..(5,6)

    # Ancient Ruin Pillar (1x3) at col=6, row=5..7 (for Boss Hill Altar)
    ox, oy = 6 * TILE, 5 * TILE
    for y in range(2, 46):
        for x in range(2, 14):
            if y in (2, 7, 41, 45) or x in (2, 13):
                c = STONE_OUT
            elif y < 7 or y > 41:
                c = STONE_H if y in (3, 42) else STONE_L
            else:
                if x in (4, 8, 11):
                    c = STONE_D
                elif x in (5, 9):
                    c = STONE_H
                else:
                    c = STONE_M
                if (x + y) % 13 == 0 and y > 26:
                    c = LEAF_M
            px[ox + x, oy + y] = c
    pillar_ids = [5 * COLS + 6, 6 * COLS + 6, 7 * COLS + 6]

    # Save 1x chipset + 2x preview
    out_png = OUT_DIR / "frieren_ch1_chipset.png"
    sheet.save(out_png, "PNG")
    sheet.resize((px_w * 2, px_h * 2), Image.Resampling.NEAREST).save(OUT_DIR / "frieren_ch1_chipset_x2.png", "PNG")

    # Build solid tile list (tiles players cannot walk onto)
    solid = set([
        0,   # sky abyss void
        10, 11, 12,  # south cliff drop, rock face, parapet wall
        *pine_ids[2:], *birch_ids[2:],  # tree trunks/lower canopy
        lantern_ids[1], signpost_id, campfire_id,
        *boulder_ids,
        *statue_ids[2:],  # himmel statue base
        *mimic_ids,
        *lectern_ids,
        pillar_ids[1], pillar_ids[2],
    ])
    # Tiles rendered on upper layer above ground
    upper_tiles = set([
        *pine_ids, *birch_ids, *lantern_ids, signpost_id, campfire_id,
        *boulder_ids, *statue_ids, *mimic_ids, *lectern_ids, *pillar_ids,
    ])

    manifest = {
        "chipsetPath": str(out_png),
        "tileSize": TILE,
        "tilesPerRow": COLS,
        "rows": ROWS,
        "count": COLS * ROWS,
        "tiles": {
            "skyVoid": 0,
            "grass": [1, 2, 3, 4],
            "flowerOverlay": [5, 6, 7, 8],
            "flowerMagicTile": 5,
            "cliffNorthLip": 9,
            "cliffSouthDrop": 10,
            "cliffRock": 11,
            "parapet": 12,
            "plazaStone": 13,
            "plazaBright": 14,
            "altarGold": 15,
            "bluemoonMeadow4x4": meadow_ids,
            "northernRoad4x4": road_ids,
            "pine2x3": pine_ids,
            "birch2x3": birch_ids,
            "lantern1x2": lantern_ids,
            "signpost": signpost_id,
            "campfire": campfire_id,
            "boulder2x2": boulder_ids,
            "himmelStatue2x3": statue_ids,
            "mimicChest2x2": mimic_ids,
            "grimoireLectern2x2": lectern_ids,
            "pillar1x3": pillar_ids,
        },
        "solidTiles": sorted(solid),
        "upperTiles": sorted(upper_tiles),
    }
    manifest_path = OUT_DIR / "frieren_ch1_chipset_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out_png} ({px_w}x{px_h}, {COLS*ROWS} tiles) and {manifest_path}")


if __name__ == "__main__":
    main()
