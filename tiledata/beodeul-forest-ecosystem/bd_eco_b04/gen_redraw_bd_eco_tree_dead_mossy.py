#!/usr/bin/env python3
"""Standalone blank-slate redraw generator for bd-eco-tree-dead-mossy (48x64 px = 3x4 tiles).

Sculpts a gnarly, leaning 3/4 ancient deadwood snag with:
- Wide 3/4 hollow root buttresses actively clamping a beveled mossy slate stone (y=45..60) + 2px base shadow
- Twisted S-curved deeply furrowed trunk with 3D cylindrical bark cords and open top-left sel-out
- 3 asymmetric angled broken boughs with sharp splintered wood spire tips and an angled 3/4 oval hollow limb opening
- 3 cohesive chunky 4-8px sunlit green moss pads draped organically over the upper bough crotches
- ONE focal tiered cluster of 3 amber shelf mushrooms (with crisp dark bark separation) on the shaded lower-right trunk
- 100% locked to palette_oak_ecosystem_24.json (pv=0, av=0, #000000=0, binary alpha)
"""

from pathlib import Path
from PIL import Image

W, H = 48, 64

# Exact locked 24-color palette (palette_oak_ecosystem_24.json)
PAL = {
    # Moss / foliage + deepest void/shadow
    "INK":      (0x07, 0x1D, 0x1B, 255),  # #071d1b - 2px base shadow & deep hollow void
    "MOSS_INK": (0x13, 0x31, 0x20, 255),  # #133120 - moss dark sel-out
    "MOSS_SHD": (0x25, 0x4D, 0x2C, 255),  # #254d2c - moss underside shadow lip
    "MOSS_MID": (0x36, 0x63, 0x24, 255),  # #366324 - moss mid body
    "MOSS_LIT": (0x58, 0x79, 0x37, 255),  # #587937 - moss upper plane
    "MOSS_HI":  (0x94, 0xB3, 0x53, 255),  # #94b353 - sunlit moss crest
    # Bark / weathered deadwood
    "BARK_OUT": (0x2E, 0x20, 0x16, 255),  # #2e2016 - right/bottom dark bark sel-out & deep fissures
    "BARK_SHD": (0x4C, 0x36, 0x20, 255),  # #4c3620 - shaded cylinder & furrow grooves
    "BARK_MID": (0x70, 0x50, 0x2E, 255),  # #70502e - warm mid bark plates
    "BARK_LIT": (0x96, 0x70, 0x42, 255),  # #967042 - sunlit top-left bark ridges & splinter spires
    # Mossy slate boulder
    "STN_OUT":  (0x2B, 0x39, 0x34, 255),  # #2b3934 - dark stone sel-out & root clamp shadow
    "STN_SHD":  (0x6F, 0x7C, 0x78, 255),  # #6f7c78 - shaded right stone face
    "STN_MID":  (0x92, 0x94, 0x91, 255),  # #929491 - front vertical stone bevel
    "STN_MOSS": (0xB4, 0xC8, 0xB0, 255),  # #b4c8b0 - cool mossy-slate upper plane
    "STN_HI":   (0xD9, 0xD2, 0xBE, 255),  # #d9d2be - sunlit 3/4 stone bevel crest
    # Amber shelf fungi
    "FUN_UND":  (0x8C, 0x2A, 0x24, 255),  # #8c2a24 - deep red-brown gill underside
    "FUN_MID":  (0xA2, 0x5A, 0x30, 255),  # #a25a30 - front russet shelf bevel
    "FUN_TOP":  (0xDC, 0x9F, 0x5C, 255),  # #dc9f5c - warm amber shelf cap
    "FUN_HI":   (0xFF, 0xF0, 0xC0, 255),  # #fff0c0 - crisp top-left shelf rim highlight
}


def set_px(px, x: int, y: int, col: str) -> None:
    if 0 <= x < W and 0 <= y < H:
        px[x, y] = PAL[col]


def hspan(px, y: int, x0: int, x1: int, col: str) -> None:
    if 0 <= y < H:
        for x in range(max(0, x0), min(W - 1, x1) + 1):
            px[x, y] = PAL[col]


def paint_row_spans(px, y: int, spans: list[tuple[int, int, str]]) -> None:
    for x0, x1, col in spans:
        hspan(px, y, x0, x1, col)


def sculpt_trunk_and_boughs(px) -> None:
    """Sculpt S-curved furrowed trunk with multi-cord bark plates and 3 asymmetric broken boughs."""

    # --- 1. Twisted S-Curved Trunk Base Cylinder (y = 20..46) ---
    trunk_bounds = {
        20: (17, 29),
        21: (17, 29),
        22: (16, 29),
        23: (16, 28),
        24: (15, 28),
        25: (14, 27),
        26: (13, 27),
        27: (13, 26),
        28: (12, 26),
        29: (12, 25),
        30: (12, 25),
        31: (12, 26),
        32: (12, 26),
        33: (13, 27),
        34: (13, 28),
        35: (13, 28),
        36: (14, 29),
        37: (14, 30),
        38: (14, 30),
        39: (13, 31),
        40: (13, 31),
        41: (12, 32),
        42: (11, 33),
        43: (10, 34),
        44: (10, 35),
        45: (9, 36),
    }

    for y, (xl, xr) in trunk_bounds.items():
        w = xr - xl + 1
        for x in range(xl, xr + 1):
            t = (x - xl) / max(1, w - 1)
            if x == xr or (x == xr - 1 and y >= 27):
                col = "BARK_OUT"
            elif t >= 0.62:
                col = "BARK_SHD"
            elif x == xl:
                # Open top-left sel-out: warm mid-bark grazing contour on lower/mid left, sunlit on upper-left crest
                col = "BARK_LIT" if y <= 29 else "BARK_MID"
            elif t <= 0.30:
                col = "BARK_LIT"
            else:
                col = "BARK_MID"
            set_px(px, x, y, col)

    # Sculpt gnarled S-twisting bark plates & furrows (matching bd-eco-elder-split-sanctuary bark craft!)
    bark_furrows_and_ribs = [
        # Left outer furrow & stepped bark plate break (breaks flat left light band into crisp 2-3px bark cords)
        (26, 15, 16, "BARK_MID"),
        (27, 15, 15, "BARK_SHD"),
        (28, 14, 15, "BARK_SHD"),
        (29, 14, 15, "BARK_SHD"),
        (30, 14, 14, "BARK_SHD"), (30, 15, 16, "BARK_LIT"),
        (31, 14, 14, "BARK_SHD"), (31, 15, 17, "BARK_LIT"),
        (32, 14, 15, "BARK_MID"), (32, 16, 17, "BARK_LIT"),
        (33, 15, 16, "BARK_SHD"), (33, 17, 18, "BARK_LIT"),
        (34, 15, 16, "BARK_SHD"), (34, 17, 18, "BARK_LIT"),
        (35, 16, 16, "BARK_SHD"), (35, 17, 19, "BARK_LIT"),
        (36, 15, 16, "BARK_LIT"), (36, 17, 17, "BARK_SHD"), (36, 18, 19, "BARK_MID"),
        (37, 15, 16, "BARK_LIT"), (37, 17, 18, "BARK_SHD"),
        (38, 15, 16, "BARK_LIT"), (38, 17, 18, "BARK_SHD"),
        (39, 14, 15, "BARK_LIT"), (39, 16, 17, "BARK_MID"),
        (40, 14, 15, "BARK_LIT"),

        # Primary central S-twist furrow + bright twisting cord ridge beside it
        (22, 20, 21, "BARK_SHD"), (22, 22, 23, "BARK_MID"),
        (23, 20, 21, "BARK_SHD"), (23, 22, 23, "BARK_LIT"),
        (24, 19, 20, "BARK_SHD"), (24, 21, 23, "BARK_LIT"),
        (25, 18, 19, "BARK_SHD"), (25, 20, 22, "BARK_LIT"),
        (26, 18, 19, "BARK_SHD"), (26, 20, 21, "BARK_LIT"),
        (27, 17, 18, "BARK_SHD"), (27, 19, 21, "BARK_MID"),
        (28, 17, 18, "BARK_OUT"), (28, 19, 20, "BARK_MID"),
        (29, 17, 18, "BARK_OUT"), (29, 19, 20, "BARK_LIT"),
        (30, 18, 18, "BARK_OUT"), (30, 19, 20, "BARK_LIT"),
        (31, 18, 19, "BARK_SHD"), (31, 20, 21, "BARK_LIT"),
        (32, 18, 19, "BARK_SHD"), (32, 20, 22, "BARK_MID"),
        (33, 19, 20, "BARK_SHD"), (33, 21, 23, "BARK_MID"),
        (34, 19, 20, "BARK_OUT"), (34, 21, 23, "BARK_LIT"),
        (35, 20, 21, "BARK_OUT"), (35, 22, 24, "BARK_MID"),
        (36, 20, 21, "BARK_SHD"), (36, 22, 24, "BARK_MID"),
        (37, 21, 22, "BARK_SHD"), (37, 23, 25, "BARK_MID"),
        (38, 22, 23, "BARK_SHD"), (38, 24, 25, "BARK_MID"),
        (39, 23, 24, "BARK_OUT"), (39, 25, 27, "BARK_MID"),
        (40, 24, 25, "BARK_OUT"), (40, 26, 28, "BARK_MID"),
        (41, 24, 25, "BARK_OUT"), (41, 26, 28, "BARK_MID"),

        # Deep shaded right-flank split fissure
        (24, 25, 26, "BARK_OUT"),
        (25, 24, 25, "BARK_OUT"),
        (26, 23, 24, "BARK_OUT"),
        (27, 23, 24, "BARK_OUT"),
        (28, 22, 23, "BARK_OUT"),
        (29, 22, 23, "BARK_OUT"),
        (30, 22, 23, "BARK_OUT"),
    ]
    for y, x0, x1, col in bark_furrows_and_ribs:
        hspan(px, y, x0, x1, col)

    # --- 2. Bough 1: Tall Upper-Left Angled Limb with Sharp Splintered Wood Spires (y = 2..19) ---
    # Natural weathered wood spires (#967042 / #70502e / #4c3620 — zero chalk-white caps, zero dome!)
    bough1_rows = {
        2:  [(13, 13, "BARK_LIT")],
        3:  [(13, 14, "BARK_LIT")],
        4:  [(13, 14, "BARK_LIT"), (15, 15, "BARK_MID")],
        5:  [(12, 14, "BARK_LIT"), (15, 15, "BARK_SHD"), (19, 19, "BARK_LIT")],
        6:  [(12, 14, "BARK_LIT"), (15, 15, "BARK_SHD"), (18, 19, "BARK_LIT")],
        7:  [(12, 13, "BARK_LIT"), (14, 15, "BARK_MID"), (16, 16, "BARK_OUT"), (18, 19, "BARK_LIT"), (20, 20, "BARK_SHD")],
        8:  [(12, 14, "BARK_LIT"), (15, 16, "BARK_MID"), (17, 17, "BARK_OUT"), (18, 19, "BARK_MID"), (20, 20, "BARK_SHD")],
        9:  [(12, 14, "BARK_LIT"), (15, 16, "BARK_MID"), (17, 18, "BARK_SHD"), (19, 20, "BARK_MID"), (21, 21, "BARK_OUT")],
        10: [(12, 14, "BARK_LIT"), (15, 17, "BARK_MID"), (18, 18, "BARK_SHD"), (19, 20, "BARK_SHD"), (21, 21, "BARK_OUT")],
        11: [(13, 15, "BARK_LIT"), (16, 17, "BARK_MID"), (18, 19, "BARK_SHD"), (20, 21, "BARK_OUT")],
        12: [(13, 15, "BARK_LIT"), (16, 18, "BARK_MID"), (19, 20, "BARK_SHD"), (21, 21, "BARK_OUT")],
        13: [(14, 16, "BARK_LIT"), (17, 17, "BARK_SHD"), (18, 19, "BARK_MID"), (20, 21, "BARK_SHD"), (22, 22, "BARK_OUT")],
        14: [(14, 16, "BARK_LIT"), (17, 17, "BARK_SHD"), (18, 19, "BARK_MID"), (20, 21, "BARK_SHD"), (22, 22, "BARK_OUT")],
        15: [(15, 17, "BARK_LIT"), (18, 18, "BARK_SHD"), (19, 20, "BARK_MID"), (21, 22, "BARK_SHD"), (23, 23, "BARK_OUT")],
        16: [(15, 17, "BARK_LIT"), (18, 19, "BARK_MID"), (20, 22, "BARK_SHD"), (23, 23, "BARK_OUT")],
        17: [(16, 18, "BARK_LIT"), (19, 20, "BARK_MID"), (21, 22, "BARK_SHD"), (23, 24, "BARK_OUT")],
        18: [(16, 18, "BARK_LIT"), (19, 20, "BARK_MID"), (21, 23, "BARK_SHD"), (24, 24, "BARK_OUT")],
        19: [(16, 18, "BARK_LIT"), (19, 21, "BARK_MID"), (22, 23, "BARK_SHD"), (24, 24, "BARK_OUT")],
    }
    for y, spans in bough1_rows.items():
        paint_row_spans(px, y, spans)

    # --- 3. Bough 2: Diagonal Mid-Left Broken Limb with Clear 3/4 Oval Hollow Opening (y = 17..29) ---
    # Elliptical foreshortened 3/4 wooden collar framing a deep hollow interior
    bough2_rows = {
        17: [(4, 5, "BARK_LIT")],  # sharp upper splinter spur on rim
        18: [(4, 7, "BARK_LIT"), (8, 8, "BARK_MID")],
        19: [(3, 4, "BARK_LIT"), (5, 6, "INK"), (7, 7, "BARK_OUT"), (8, 9, "BARK_LIT")],
        20: [(3, 4, "BARK_MID"), (5, 7, "INK"), (8, 8, "BARK_OUT"), (9, 10, "BARK_LIT"), (11, 11, "BARK_MID")],
        21: [(3, 4, "BARK_MID"), (5, 5, "BARK_OUT"), (6, 7, "INK"), (8, 8, "BARK_OUT"), (9, 11, "BARK_LIT")],
        22: [(4, 5, "BARK_SHD"), (6, 7, "BARK_OUT"), (8, 9, "BARK_MID"), (10, 12, "BARK_LIT")],
        23: [(5, 6, "BARK_SHD"), (7, 9, "BARK_LIT"), (10, 12, "BARK_MID")],
        24: [(6, 7, "BARK_OUT"), (8, 10, "BARK_MID"), (11, 13, "BARK_LIT")],
        25: [(7, 8, "BARK_OUT"), (9, 11, "BARK_SHD"), (12, 13, "BARK_MID")],
        26: [(8, 9, "BARK_OUT"), (10, 12, "BARK_SHD")],
        27: [(9, 11, "BARK_OUT"), (12, 12, "BARK_SHD")],
        28: [(10, 11, "BARK_OUT")],
    }
    for y, spans in bough2_rows.items():
        paint_row_spans(px, y, spans)

    # --- 4. Bough 3: Bold Upper-Right Staghorn Forked Deadwood Bough (y = 7..24) ---
    bough3_rows = {
        7:  [(40, 40, "BARK_LIT")],
        8:  [(39, 40, "BARK_LIT")],
        9:  [(38, 39, "BARK_LIT"), (40, 40, "BARK_MID")],
        10: [(37, 38, "BARK_LIT"), (39, 40, "BARK_MID")],
        11: [(36, 37, "BARK_LIT"), (38, 39, "BARK_MID"), (40, 40, "BARK_OUT")],
        12: [(35, 36, "BARK_LIT"), (37, 38, "BARK_MID"), (39, 39, "BARK_OUT")],
        13: [(28, 28, "BARK_LIT"), (34, 36, "BARK_LIT"), (37, 38, "BARK_SHD")],
        14: [(28, 29, "BARK_LIT"), (33, 35, "BARK_LIT"), (36, 38, "BARK_SHD"), (42, 43, "BARK_LIT")],
        15: [(27, 29, "BARK_LIT"), (30, 30, "BARK_SHD"), (32, 34, "BARK_LIT"), (35, 38, "BARK_MID"), (39, 41, "BARK_LIT"), (42, 44, "BARK_MID")],
        16: [(27, 28, "BARK_MID"), (29, 33, "BARK_LIT"), (34, 37, "BARK_MID"), (38, 41, "BARK_SHD"), (42, 44, "BARK_OUT")],
        17: [(26, 30, "BARK_LIT"), (31, 34, "BARK_MID"), (35, 38, "BARK_SHD"), (39, 41, "BARK_OUT")],
        18: [(26, 29, "BARK_LIT"), (30, 33, "BARK_MID"), (34, 36, "BARK_SHD"), (37, 38, "BARK_OUT")],
        19: [(25, 28, "BARK_LIT"), (29, 31, "BARK_MID"), (32, 34, "BARK_SHD"), (35, 36, "BARK_OUT")],
        20: [(25, 28, "BARK_LIT"), (29, 30, "BARK_MID"), (31, 33, "BARK_SHD"), (34, 35, "BARK_OUT")],
        21: [(26, 28, "BARK_MID"), (29, 31, "BARK_SHD"), (32, 33, "BARK_OUT")],
        22: [(27, 28, "BARK_MID"), (29, 30, "BARK_SHD"), (31, 32, "BARK_OUT")],
        23: [(28, 29, "BARK_SHD"), (30, 31, "BARK_OUT")],
        24: [(28, 29, "BARK_OUT")],
    }
    for y, spans in bough3_rows.items():
        paint_row_spans(px, y, spans)


def sculpt_base_hollow_roots_and_boulder(px) -> None:
    """Sculpt 3/4 basal trunk hollow, beveled mossy slate boulder (y=46..58), clamping roots, and 2px shadow."""

    # --- 1. Arched 3/4 Basal Hollow Cavern (x = 15..23, y = 40..48) ---
    hollow_rows = {
        40: [(17, 20, "BARK_OUT")],
        41: [(16, 16, "BARK_OUT"), (17, 20, "INK"), (21, 21, "BARK_OUT")],
        42: [(15, 15, "BARK_OUT"), (16, 21, "INK"), (22, 22, "BARK_OUT")],
        43: [(15, 15, "BARK_OUT"), (16, 21, "INK"), (22, 22, "BARK_OUT")],
        44: [(15, 15, "BARK_OUT"), (16, 22, "INK"), (23, 23, "BARK_OUT")],
        45: [(15, 15, "BARK_OUT"), (16, 22, "INK"), (23, 23, "BARK_OUT")],
        46: [(16, 22, "INK"), (23, 24, "BARK_OUT")],
        47: [(16, 21, "INK")],
    }
    for y, spans in hollow_rows.items():
        paint_row_spans(px, y, spans)

    # Lit 3/4 arch brow wrapping above the cavern
    paint_row_spans(px, 39, [(17, 20, "BARK_MID")])
    paint_row_spans(px, 40, [(15, 16, "BARK_LIT"), (21, 22, "BARK_MID")])
    paint_row_spans(px, 41, [(14, 15, "BARK_LIT")])

    # --- 2. Chiseled 3/4 Beveled Mossy Slate Stone (x = 18..34, y = 46..58) ---
    # Top 3/4 lit facet (#d9d2be + #b4c8b0) -> 1px bevel crest -> front (#929491) & shaded right (#6f7c78) faces
    boulder_rows = {
        46: [(23, 27, "STN_HI"), (28, 30, "STN_MOSS")],
        47: [(21, 26, "STN_HI"), (27, 31, "STN_MOSS"), (32, 32, "STN_MID")],
        48: [(21, 25, "STN_HI"), (26, 31, "STN_MOSS"), (32, 33, "STN_MID")],
        49: [(22, 26, "STN_HI"), (27, 30, "STN_MOSS"), (31, 32, "STN_MID"), (33, 33, "STN_SHD")],
        50: [(22, 29, "STN_MOSS"), (30, 31, "STN_MID"), (32, 33, "STN_SHD"), (34, 34, "STN_OUT")],  # 1px bevel transition
        51: [(21, 28, "STN_MID"), (29, 33, "STN_SHD"), (34, 34, "STN_OUT")],
        52: [(20, 27, "STN_MID"), (28, 33, "STN_SHD"), (34, 34, "STN_OUT")],
        53: [(19, 25, "STN_MID"), (26, 32, "STN_SHD"), (33, 34, "STN_OUT")],
        54: [(18, 23, "STN_MID"), (24, 30, "STN_SHD"), (31, 33, "STN_OUT")],
        55: [(19, 22, "STN_SHD"), (23, 28, "STN_SHD"), (29, 33, "STN_OUT")],
        56: [(19, 25, "STN_SHD"), (26, 32, "STN_OUT")],
        57: [(20, 31, "STN_OUT")],
    }
    for y, spans in boulder_rows.items():
        paint_row_spans(px, y, spans)

    # Subtle flat mossy lichen seam hugging the stone's back-left top edge (cohesive, non-blob)
    paint_row_spans(px, 46, [(21, 23, "MOSS_LIT"), (24, 25, "MOSS_MID")])
    paint_row_spans(px, 47, [(20, 22, "MOSS_MID"), (23, 24, "MOSS_SHD")])

    # --- 3. Wide 3/4 Root Buttresses Wrapping & Gripping OVER the Boulder (y = 45..58) ---
    # (A) Far-left flaring buttress root (x = 5..14, y = 45..55) + Front-left gripping root tendon clamping OVER left boulder face!
    left_roots = {
        45: [(9, 12, "BARK_LIT"), (13, 14, "BARK_MID")],
        46: [(8, 11, "BARK_LIT"), (12, 15, "BARK_MID")],
        47: [(7, 10, "BARK_LIT"), (11, 13, "BARK_MID"), (14, 16, "BARK_LIT"), (17, 19, "BARK_MID")],
        48: [(6, 9, "BARK_LIT"), (10, 12, "BARK_MID"), (13, 13, "BARK_OUT"), (14, 17, "BARK_LIT"), (18, 20, "BARK_MID"), (21, 21, "STN_OUT")],
        49: [(6, 8, "BARK_LIT"), (9, 11, "BARK_SHD"), (12, 12, "BARK_OUT"), (14, 17, "BARK_LIT"), (18, 21, "BARK_MID"), (22, 22, "STN_OUT")],
        50: [(5, 7, "BARK_LIT"), (8, 10, "BARK_SHD"), (11, 11, "BARK_OUT"), (13, 16, "BARK_LIT"), (17, 20, "BARK_MID"), (21, 22, "STN_OUT")],
        51: [(5, 7, "BARK_MID"), (8, 9, "BARK_SHD"), (10, 10, "BARK_OUT"), (13, 16, "BARK_LIT"), (17, 19, "BARK_SHD"), (20, 21, "STN_OUT")],
        52: [(5, 6, "BARK_MID"), (7, 8, "BARK_SHD"), (9, 9, "BARK_OUT"), (13, 15, "BARK_LIT"), (16, 18, "BARK_SHD"), (19, 20, "STN_OUT")],
        53: [(5, 6, "BARK_SHD"), (7, 8, "BARK_OUT"), (13, 15, "BARK_LIT"), (16, 18, "BARK_SHD"), (19, 19, "STN_OUT")],
        54: [(5, 7, "BARK_OUT"), (12, 14, "BARK_MID"), (15, 17, "BARK_SHD"), (18, 18, "BARK_OUT")],
        55: [(12, 14, "BARK_MID"), (15, 16, "BARK_SHD"), (17, 18, "BARK_OUT")],
        56: [(12, 14, "BARK_SHD"), (15, 17, "BARK_OUT")],
        57: [(13, 17, "BARK_OUT")],
    }
    for y, spans in left_roots.items():
        paint_row_spans(px, y, spans)

    # (B) Right clamping root hooking OVER right shoulder of boulder (x = 29..37) + Far-right anchor root (x = 36..43)
    right_roots = {
        45: [(29, 32, "BARK_MID"), (33, 35, "BARK_SHD"), (36, 37, "BARK_OUT")],
        46: [(30, 33, "BARK_MID"), (34, 36, "BARK_SHD"), (37, 38, "BARK_OUT")],
        47: [(31, 33, "BARK_MID"), (34, 35, "BARK_SHD"), (36, 38, "BARK_MID"), (39, 40, "BARK_SHD")],
        48: [(30, 30, "STN_OUT"), (31, 33, "BARK_MID"), (34, 36, "BARK_SHD"), (37, 39, "BARK_MID"), (40, 41, "BARK_SHD")],
        49: [(30, 31, "STN_OUT"), (32, 34, "BARK_MID"), (35, 36, "BARK_SHD"), (37, 37, "BARK_OUT"), (38, 40, "BARK_MID"), (41, 42, "BARK_SHD")],
        50: [(31, 31, "STN_OUT"), (32, 34, "BARK_MID"), (35, 36, "BARK_SHD"), (37, 37, "BARK_OUT"), (39, 40, "BARK_MID"), (41, 42, "BARK_SHD"), (43, 43, "BARK_OUT")],
        51: [(31, 32, "STN_OUT"), (33, 34, "BARK_MID"), (35, 36, "BARK_SHD"), (37, 37, "BARK_OUT"), (39, 41, "BARK_SHD"), (42, 43, "BARK_OUT")],
        52: [(32, 32, "STN_OUT"), (33, 34, "BARK_MID"), (35, 36, "BARK_SHD"), (37, 37, "BARK_OUT"), (40, 43, "BARK_OUT")],
        53: [(33, 34, "BARK_SHD"), (35, 37, "BARK_OUT"), (40, 42, "BARK_OUT")],
        54: [(33, 34, "BARK_SHD"), (35, 37, "BARK_OUT")],
        55: [(33, 34, "BARK_SHD"), (35, 37, "BARK_OUT")],
        56: [(32, 36, "BARK_OUT")],
    }
    for y, spans in right_roots.items():
        paint_row_spans(px, y, spans)

    # --- 4. Clean 2px Opaque Grounded Base Contact Shadow (#071d1b) ---
    shadow_rows = {
        53: [(40, 43, "INK")],
        54: [(39, 43, "INK")],
        55: [(5, 8, "INK")],
        56: [(5, 9, "INK")],
        57: [(32, 37, "INK")],
        58: [(12, 36, "INK")],
        59: [(13, 33, "INK")],
    }
    for y, spans in shadow_rows.items():
        paint_row_spans(px, y, spans)


def sculpt_moss_pads_and_shelf_fungi(px) -> None:
    """Drape 3 stepped irregular 5-8px sunlit green moss saddles over upper crotches + 1 tiered shelf mushroom cluster."""

    # --- Moss Pad 1: Central Main Fork Saddle Drape (8px wide, irregular hanging tendril, x = 19..26, y = 18..24) ---
    moss_pad_1 = {
        18: [(21, 24, "MOSS_HI")],
        19: [(19, 22, "MOSS_HI"), (23, 25, "MOSS_LIT")],
        20: [(19, 20, "MOSS_HI"), (21, 24, "MOSS_LIT"), (25, 26, "MOSS_MID")],
        21: [(19, 21, "MOSS_MID"), (22, 25, "MOSS_SHD"), (26, 26, "MOSS_INK")],
        22: [(20, 22, "MOSS_SHD"), (23, 26, "MOSS_INK")],
        23: [(20, 21, "MOSS_SHD"), (22, 22, "MOSS_INK")],  # asymmetric hanging moss tongue down bark furrow
        24: [(20, 21, "MOSS_INK")],
    }
    for y, spans in moss_pad_1.items():
        paint_row_spans(px, y, spans)

    # --- Moss Pad 2: Mid-Left Bough Crotch / Shoulder Drape (7px wide, stepped saddle, x = 9..15, y = 23..27) ---
    moss_pad_2 = {
        23: [(10, 13, "MOSS_HI")],
        24: [(9, 11, "MOSS_HI"), (12, 14, "MOSS_LIT")],
        25: [(9, 11, "MOSS_LIT"), (12, 14, "MOSS_MID"), (15, 15, "MOSS_SHD")],
        26: [(10, 12, "MOSS_SHD"), (13, 15, "MOSS_INK")],
        27: [(12, 14, "MOSS_INK")],
    }
    for y, spans in moss_pad_2.items():
        paint_row_spans(px, y, spans)

    # --- Moss Pad 3: Upper-Right Staghorn Fork Drape (7px wide, clinging wrap, x = 31..37, y = 13..17) ---
    moss_pad_3 = {
        13: [(32, 35, "MOSS_HI")],
        14: [(31, 33, "MOSS_HI"), (34, 36, "MOSS_LIT")],
        15: [(31, 32, "MOSS_LIT"), (33, 35, "MOSS_MID"), (36, 37, "MOSS_SHD")],
        16: [(31, 32, "MOSS_SHD"), (33, 37, "MOSS_INK")],
        17: [(34, 36, "MOSS_INK")],
    }
    for y, spans in moss_pad_3.items():
        paint_row_spans(px, y, spans)

    # --- ONE Focal Tiered Cluster of 3 Amber Shelf Mushrooms on Shaded Lower-Right Trunk (x = 26..34, y = 31..42) ---
    # Separated by 1px dark bark shadow gaps so each shelf bracket reads crisply at 1x!
    fungi_cluster = {
        # Upper shelf bracket (5x3px, x = 26..30, y = 31..33)
        31: [(26, 28, "FUN_HI"), (29, 30, "FUN_TOP")],
        32: [(26, 28, "FUN_TOP"), (29, 30, "FUN_MID")],
        33: [(27, 28, "FUN_MID"), (29, 30, "FUN_UND")],
        34: [(27, 30, "BARK_OUT")],  # 1px dark bark shadow separation

        # Middle prominent shelf bracket jutting past right trunk contour (6x3px, x = 29..34, y = 35..37)
        35: [(29, 31, "FUN_HI"), (32, 34, "FUN_TOP")],
        36: [(29, 31, "FUN_TOP"), (32, 34, "FUN_MID")],
        37: [(30, 31, "FUN_MID"), (32, 34, "FUN_UND")],
        38: [(27, 31, "BARK_OUT")],  # 1px dark bark shadow separation

        # Lower-left offset companion bracket (5x3px, x = 26..30, y = 39..41)
        39: [(26, 28, "FUN_HI"), (29, 30, "FUN_TOP")],
        40: [(26, 28, "FUN_TOP"), (29, 30, "FUN_MID")],
        41: [(27, 28, "FUN_MID"), (29, 30, "FUN_UND")],
        42: [(27, 30, "BARK_OUT")],
    }
    for y, spans in fungi_cluster.items():
        paint_row_spans(px, y, spans)


def main() -> None:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()

    sculpt_trunk_and_boughs(px)
    sculpt_base_hollow_roots_and_boulder(px)
    sculpt_moss_pads_and_shelf_fungi(px)

    out_path = Path(__file__).resolve().parent / "pieces" / "bd-eco-tree-dead-mossy.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG")
    print(f"Wrote {out_path} ({W}x{H})")


if __name__ == "__main__":
    main()
