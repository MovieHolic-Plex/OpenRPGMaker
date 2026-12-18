#!/usr/bin/env python3
"""Render Wild-Frontier Wave 1 Live Showcase Diorama (48x32 tiles) directly from the baked chipset!

Reads ONLY `public/assets/wild-frontier/wild-frontier-chipset.png` and
`src/assets/wildFrontierTileset.json` (plus RPG actor sprites from
`public/assets/generated/charsets/FantasyPeople1.png`) to prove real in-engine
layering, 47-blob autotiling, 16-mask fences, 45° limestone cliffs, and visual scale!
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCRATCH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/scratch/wild_frontier_vqa"
)
SCRATCH.mkdir(parents=True, exist_ok=True)

T = 16
W, H = 48, 32

sheet = Image.open(ROOT / "public" / "assets" / "wild-frontier" / "wild-frontier-chipset.png").convert("RGBA")
ts = json.loads((ROOT / "src" / "assets" / "wildFrontierTileset.json").read_text(encoding="utf-8"))
pins = json.loads((ROOT / "tiledata" / "wild-frontier" / "pins-wild-frontier.json").read_text(encoding="utf-8"))["cells"]
cols = int(ts["tilesPerRow"])

kits = {k["id"]: k for k in ts["structureKits"]}
autotiles = {a["id"]: a for a in ts["autotileGroups"]}


def tile_img(tid: int) -> Image.Image:
    cx, cy = (tid % cols) * T, (tid // cols) * T
    return sheet.crop((cx, cy, cx + T, cy + T))


def apply_autotile_8(grid: list[list[bool]], at_id: str, target_layer: list[list[int]]) -> None:
    ag = autotiles[at_id]
    vmap = ag["variantMap"]
    inter = ag["interiorVariants"][0]
    for y in range(H):
        for x in range(W):
            if not grid[y][x]:
                continue
            def has(nx: int, ny: int) -> bool:
                if nx < 0 or ny < 0 or nx >= W or ny >= H:
                    return True
                return grid[ny][nx]
            m = 0
            if has(x, y - 1): m |= 1
            if has(x + 1, y): m |= 2
            if has(x, y + 1): m |= 4
            if has(x - 1, y): m |= 8
            if has(x + 1, y - 1) and (m & 1) and (m & 2): m |= 16
            if has(x + 1, y + 1) and (m & 4) and (m & 2): m |= 32
            if has(x - 1, y + 1) and (m & 4) and (m & 8): m |= 64
            if has(x - 1, y - 1) and (m & 1) and (m & 8): m |= 128
            if m == 255:
                target_layer[y][x] = inter[(y % 4) * 4 + (x % 4)]
            else:
                target_layer[y][x] = vmap[str(m)]


def apply_autotile_4(grid: list[list[bool]], at_id: str, target_layer: list[list[int]]) -> None:
    ag = autotiles[at_id]
    vmap = ag["variantMap"]
    for y in range(H):
        for x in range(W):
            if not grid[y][x]:
                continue
            m = 0
            if y > 0 and grid[y - 1][x]: m |= 1
            if x + 1 < W and grid[y][x + 1]: m |= 2
            if y + 1 < H and grid[y + 1][x]: m |= 4
            if x > 0 and grid[y][x - 1]: m |= 8
            target_layer[y][x] = vmap[str(m)]


def main() -> None:
    lower = [[-1] * W for _ in range(H)]
    upper = [[-1] * W for _ in range(H)]
    upper2 = [[-1] * W for _ in range(H)]  # Overlay layer (decals / tall props over fences)

    # 1) Base 4x4 seamless hyrule-steppe grass everywhere
    for y in range(H):
        for x in range(W):
            lower[y][x] = pins[f"wf:ter:hyrule-steppe:b{(y % 4) * 4 + (x % 4):02d}"]

    # 2) Winding Crystal Brook river & lakeside pond (right/center-south)
    water = [[False] * W for _ in range(H)]
    # Upper plateau spring pond feeding waterfall at x=12, y=7..9
    for y in range(3, 7):
        for x in range(11, 14):
            water[y][x] = True
    # Lower river basin from waterfall (12, 10) curving east & south into a lake
    for y in range(9, 12):
        for x in range(11, 16):
            water[y][x] = True
    for y in range(11, 14):
        for x in range(14, 23):
            water[y][x] = True
    for y in range(14, 24):
        for x in range(20, 23):
            water[y][x] = True
    for y in range(23, 32):
        for x in range(19, 25):
            water[y][x] = True
    # Lake bulge near pier (x=22..28, y=24..29)
    for y in range(24, 30):
        for x in range(22, 29):
            water[y][x] = True

    # 3) Hyrule Trail dirt roads (winding from Stable -> Stone Bridge -> Shrine Stairs -> Monster Camp)
    trail = [[False] * W for _ in range(H)]
    # Trail from west (x=0..18, y=17..18) across river at y=17..18 -> Stable plaza (x=25..35, y=15..18)
    for y in range(17, 19):
        for x in range(0, 21):
            trail[y][x] = True
    # Branch north up to plateau stairs (x=7..8, y=11..17)
    for y in range(10, 18):
        for x in range(7, 9):
            trail[y][x] = True
    # Upper plateau path to Shrine (x=5..9, y=5..7)
    for y in range(5, 8):
        for x in range(5, 10):
            trail[y][x] = True
    # East trail from bridge to Stable & south to Windmill/Ruins
    for y in range(16, 19):
        for x in range(23, 38):
            trail[y][x] = True
    for y in range(18, 26):
        for x in range(31, 33):
            trail[y][x] = True
    # Branch north from Stable to Sheikah Tower (x=34..36, y=10..17)
    for y in range(10, 17):
        for x in range(34, 36):
            trail[y][x] = True

    # 4) Malice Pool patch in NW dark ruin corner (x=1..5, y=21..25)
    malice = [[False] * W for _ in range(H)]
    for y in range(22, 26):
        for x in range(2, 7):
            if not (x == 6 and y == 22) and not (x == 2 and y == 25):
                malice[y][x] = True

    # 5) Ancient Shrine Floor plaza around Sheikah Shrine on plateau (x=3..9, y=2..6)
    shrine_fl = [[False] * W for _ in range(H)]
    for y in range(3, 6):
        for x in range(3, 10):
            shrine_fl[y][x] = True

    # Apply 47-blob autotiles cleanly
    apply_autotile_8(trail, "wf-at-trail-on-steppe", lower)
    apply_autotile_8(shrine_fl, "wf-at-shrine-floor", lower)
    apply_autotile_8(malice, "wf-at-malice-on-steppe", lower)
    apply_autotile_8(water, "wf-at-brook-on-steppe", lower)

    # 6) Raised 45° Limestone Plateau (x=1..15, y=1..7 top, cliff face y=8..9)
    def set_cliff(x: int, y: int, name: str, is_upper: bool = False) -> None:
        tid = pins[f"wf:cliff:{name}"]
        if is_upper:
            upper[y][x] = tid
        else:
            lower[y][x] = tid

    # Plateau rim (y=1 top, x=1 west, x=15 east, y=7 south lip)
    set_cliff(1, 1, "rim_nw")
    for x in range(2, 15):
        set_cliff(x, 1, "rim_n")
    set_cliff(15, 1, "rim_ne")
    for y in range(2, 7):
        set_cliff(1, y, "rim_w")
        set_cliff(15, y, "rim_e")
    set_cliff(1, 7, "rim_sw")
    for x in range(2, 15):
        if x not in (7, 8, 12):
            set_cliff(x, 7, "rim_s")
    set_cliff(15, 7, "rim_se")

    # 2-tier limestone cliff face (y=8 top, y=9 bot) with 45° diagonals at x=1 & x=15!
    set_cliff(1, 8, "diag_sw_top", is_upper=True)
    set_cliff(1, 9, "diag_sw_bot", is_upper=True)
    set_cliff(15, 8, "diag_se_top", is_upper=True)
    set_cliff(15, 9, "diag_se_bot", is_upper=True)
    for x in range(2, 15):
        set_cliff(x, 8, "face_top_m")
        set_cliff(x, 9, "face_bot_m")
    set_cliff(2, 8, "face_top_l")
    set_cliff(2, 9, "face_bot_l")
    set_cliff(14, 8, "face_top_r")
    set_cliff(14, 9, "face_bot_r")

    # Stamp Cave Arch (x=4..5, y=8..9), Stairs (x=7..8, y=8..9), Waterfall (x=12, y=8..10)
    def stamp_kit(kit_id: str, ox: int, oy: int, onto_overlay: bool = False) -> None:
        k = kits[kit_id]
        for ry, row in enumerate(k["rows"]):
            for rx, tid in enumerate(row["tiles"]):
                if tid >= 0 and 0 <= ox + rx < W and 0 <= oy + ry < H:
                    lower[oy + ry][ox + rx] = tid
            for rx, tid in enumerate(row["upperTiles"]):
                if tid >= 0 and 0 <= ox + rx < W and 0 <= oy + ry < H:
                    if onto_overlay or upper[oy + ry][ox + rx] >= 0:
                        upper2[oy + ry][ox + rx] = tid
                    else:
                        upper[oy + ry][ox + rx] = tid

    stamp_kit("wf-cliff-cave-arch", 4, 8)
    stamp_kit("wf-cliff-stairs", 7, 8)
    stamp_kit("wf-cliff-stairs", 8, 8)
    stamp_kit("wf-cliff-waterfall", 12, 8)

    # 7) 16-Mask Cardinal Autotiles (Ruined Stone Wall around Temple Ruins, Spiked Palisade around Monster Camp, Thorny Bramble around Malice!)
    ruin_wall = [[False] * W for _ in range(H)]
    for x in range(18, 29):
        if x not in (22, 23, 24):
            ruin_wall[2][x] = True
    for y in range(2, 8):
        ruin_wall[y][18] = True
        ruin_wall[y][28] = True
    apply_autotile_4(ruin_wall, "wf-at-ruined-wall", upper)

    palisade = [[False] * W for _ in range(H)]
    for x in range(38, 47):
        if x not in (41, 42):
            palisade[29][x] = True
            palisade[21][x] = True
    for y in range(21, 30):
        palisade[y][38] = True
        palisade[y][46] = True
    apply_autotile_4(palisade, "wf-at-spiked-palisade", upper)

    bramble = [[False] * W for _ in range(H)]
    for x in range(1, 9):
        if x not in (4, 5):
            bramble[20][x] = True
            bramble[27][x] = True
    for y in range(20, 28):
        bramble[y][1] = True
        bramble[y][8] = True
    apply_autotile_4(bramble, "wf-at-thorny-bramble", upper)

    # 8) Ground Decals (wildflowers, autumn leaves, wagon ruts, Korok ring, cliff scree, scorched grass)
    for kid, dx, dy in [
        ("wf-decal-wagon-ruts", 12, 17),
        ("wf-decal-wagon-ruts", 26, 17),
        ("wf-decal-wildflowers-a", 15, 19),
        ("wf-decal-wildflowers-lavender", 10, 14),
        ("wf-decal-tall-grass", 16, 15),
        ("wf-decal-cliff-scree", 2, 10),
        ("wf-decal-cliff-scree", 9, 10),
        ("wf-decal-autumn-leaves-scatter", 41, 14),
        ("wf-decal-autumn-leaves-scatter", 44, 17),
        ("wf-decal-korok-ring", 11, 21),
        ("wf-decal-mushrooms-cluster", 40, 18),
        ("wf-decal-hyrule-herb", 17, 21),
        ("wf-decal-scorched-grass", 35, 25),
        ("wf-decal-ruin-flagstones", 22, 6),
    ]:
        stamp_kit(kid, dx, dy)

    # 9) Bridges, Raft & Pier over Crystal Brook!
    stamp_kit("wf-stone-arch-bridge-ew", 20, 17, onto_overlay=True)
    stamp_kit("wf-rope-suspension-bridge-ew", 19, 14, onto_overlay=True)
    stamp_kit("wf-lakeside-pier-ns", 25, 23, onto_overlay=True)
    stamp_kit("wf-korok-raft", 26, 27, onto_overlay=True)
    stamp_kit("wf-lilypad-lotus", 23, 27, onto_overlay=True)
    stamp_kit("wf-reeds-cluster", 28, 25, onto_overlay=True)

    # 10) Hero Landmarks & Architecture (sorted top-to-bottom for clean Y-depth!)
    stamps = [
        # Plateau top: Active Cyan Sheikah Shrine + Grand Goddess Statue + Blue Flame Braziers
        ("wf-sheikah-shrine-cyan", 4, 1),
        ("wf-blue-flame-brazier-lit", 3, 4),
        ("wf-blue-flame-brazier-lit", 8, 4),
        ("wf-sheikah-pedestal", 10, 4),
        # Central Ruins Courtyard: Master Sword Pedestal + Ruined Temple Arch + Fountain + Pillars
        ("wf-ruined-temple-arch", 22, 1),
        ("wf-master-sword-pedestal", 22, 5),
        ("wf-ruined-fountain", 18, 9),
        ("wf-decayed-guardian", 16, 4),
        ("wf-ancient-stele", 27, 4),
        # NE Sheikah Tower (stacked Base + Shaft + Top = 4x9 tiles towering hero landmark!)
        ("wf-sheikah-tower-base", 33, 7),
        ("wf-sheikah-tower-shaft", 34, 4),
        ("wf-sheikah-tower-top", 33, 1),
        # Alpine & Snow Pine Ridge (NE corner behind tower)
        ("wf-pine-tree-snow", 40, 1),
        ("wf-pine-tree-alpine", 43, 2),
        ("wf-pine-tree-alpine", 38, 2),
        ("wf-melting-ice-block", 42, 7),
        # East Hyrule Stable Hub (Iconic 6x4 Horse-Head Stable + Cooking Pot + Hay Cart + Signpost + Tent)
        ("wf-hyrule-stable-tent", 27, 11),
        ("wf-stable-signpost", 26, 15),
        ("wf-cooking-pot-campfire", 34, 14),
        ("wf-hay-bale-cart", 37, 11),
        ("wf-horse-trough-post", 34, 12),
        ("wf-traveler-tent-blue", 38, 15),
        # Akkala Autumn Maple Grove (Far East)
        ("wf-akkala-maple-red", 42, 11),
        ("wf-akkala-maple-gold", 45, 13),
        ("wf-birch-tree", 44, 16),
        # West Forest & Sacred Grove: Great Fairy Fountain Bud + Ancient Oak + Apple Tree + Korok Statues!
        ("wf-hyrule-oak-tree", 0, 11),
        ("wf-hyrule-apple-tree", 3, 12),
        ("wf-oak-tree-ancient", 9, 11),
        ("wf-korok-offering-statues", 14, 15),
        ("wf-korok-pinwheel", 16, 19),
        # Malice Zone (SW): Malice Eye + Bomb-Cracked Boulder + Sheikah Chest
        ("wf-malice-eye", 4, 23),
        ("wf-bomb-cracked-boulder", 9, 25),
        ("wf-sheikah-chest-closed", 7, 25),
        ("wf-luminous-ore", 2, 18),
        ("wf-rare-ore", 10, 19),
        # South-Central Sacred & Village Zone: Great Fairy Fountain + Windmill + Grand Goddess Statue
        ("wf-great-fairy-fountain-bud", 13, 25),
        ("wf-goddess-statue-grand", 9, 27),
        ("wf-wooden-windmill-tower", 30, 21),
        ("wf-fox-shrine-statue", 29, 25),
        ("wf-stone-brazier-bowl", 33, 25),
        ("wf-road-waypost", 30, 19),
        # SE Bokoblin Monster Camp (Skull Cave + Watchtower + Meat Spit + Red Barrels + Totem!)
        ("wf-bokoblin-skull-cave", 40, 21),
        ("wf-monster-watchtower", 43, 23),
        ("wf-meat-roast-spit", 40, 25),
        ("wf-explosive-barrel-red", 39, 27),
        ("wf-explosive-barrel-red", 42, 27),
        ("wf-skull-totem-pole", 44, 27),
        ("wf-monster-crate-stack", 39, 23),
        ("wf-wood-chest-open", 43, 27),
    ]

    # Render base lower -> upper -> upper2
    canvas = Image.new("RGBA", (W * T, H * T), (0, 0, 0, 255))
    for y in range(H):
        for x in range(W):
            tid = lower[y][x]
            if tid >= 0:
                canvas.paste(tile_img(tid), (x * T, y * T))
    for y in range(H):
        for x in range(W):
            tid = upper[y][x]
            if tid >= 0:
                canvas.alpha_composite(tile_img(tid), (x * T, y * T))
    for y in range(H):
        for x in range(W):
            tid = upper2[y][x]
            if tid >= 0:
                canvas.alpha_composite(tile_img(tid), (x * T, y * T))

    # Composite hero stamps directly in Y-sorted order so overlapping canopies/towers look 100% authentic!
    # (Using the exact tiles from the baked chipset via kits[kid]!)
    stamps_sorted = sorted(stamps, key=lambda s: s[2] + kits[s[0]]["height"])
    for kid, ox, oy in stamps_sorted:
        k = kits[kid]
        for ry, row in enumerate(k["rows"]):
            for rx, tid in enumerate(row["upperTiles"]):
                if tid >= 0 and 0 <= ox + rx < W and 0 <= oy + ry < H:
                    canvas.alpha_composite(tile_img(tid), ((ox + rx) * T, (oy + ry) * T))

    # Add 3 RPG Heroes from FantasyPeople1.png for living scale reference!
    actors = Image.open(ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png").convert("RGBA")
    # Frame (col=1, row=2) = front-facing idle for actor 0, 1, 2
    hero0 = actors.crop((24, 64, 48, 96))        # Adventurer near bridge
    hero1 = actors.crop((72 + 24, 64, 72 + 48, 96))  # Traveler at Hyrule Stable
    hero2 = actors.crop((144 + 24, 64, 144 + 48, 96))  # Explorer at Shrine stairs
    canvas.alpha_composite(hero0, (21 * T - 4, 17 * T - 14))
    canvas.alpha_composite(hero1, (30 * T - 4, 16 * T - 14))
    canvas.alpha_composite(hero2, (7 * T - 4, 11 * T - 14))

    out_1x = SCRATCH / "wave1_diorama_1x.png"
    out_2x = SCRATCH / "wave1_diorama_2x.png"
    canvas.save(out_1x, optimize=True)
    canvas.resize((W * T * 2, H * T * 2), Image.Resampling.NEAREST).save(out_2x, optimize=True)

    # Also save a 2x contact preview of the entire baked wild-frontier-chipset.png
    sheet_2x = SCRATCH / "wild_frontier_chipset_2x.png"
    bg = Image.new("RGBA", sheet.size, (26, 30, 38, 255))
    bg.alpha_composite(sheet, (0, 0))
    bg.resize((sheet.width * 2, sheet.height * 2), Image.Resampling.NEAREST).save(sheet_2x, optimize=True)

    print(f"Saved diorama 1x ({canvas.size}) -> {out_1x}")
    print(f"Saved diorama 2x ({W*T*2}x{H*T*2}) -> {out_2x}")
    print(f"Saved chipset 2x ({sheet.width*2}x{sheet.height*2}) -> {sheet_2x}")


if __name__ == "__main__":
    main()
