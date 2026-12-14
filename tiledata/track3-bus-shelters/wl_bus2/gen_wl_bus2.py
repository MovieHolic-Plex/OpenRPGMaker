#!/usr/bin/env python3
"""Generate Wasteland Corrugated Scrap Bus-Stop Barricade Shelter (wl-bus2-shelter.png, 96x48).

Strict 3/4 orthographic RPG top-down sprite locked to wasteland-ruins.json.
No assert statements used; raises ValueError on any verification failure.
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
from PIL import Image

REPO_BGEN = "/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab/harness/building-gen"
PALETTE_PATH = f"{REPO_BGEN}/palettes/wasteland-ruins.json"
if REPO_BGEN not in sys.path:
    sys.path.insert(0, REPO_BGEN)

from building_gen.palette import load_palette, pixel_sha256, verify_part_image  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent
OUT_PNG = OUT_DIR / "wl-bus2-shelter.png"
PREVIEW_PNG = OUT_DIR / "preview_4x.png"

W, H = 96, 48


def build_sprite(pal) -> Image.Image:
    R = pal.ramps
    canvas = np.zeros((H, W, 4), dtype=np.uint8)

    def px(x: int, y: int, rgb: tuple[int, int, int]) -> None:
        if 0 <= x < W and 0 <= y < H:
            canvas[y, x, 0] = rgb[0]
            canvas[y, x, 1] = rgb[1]
            canvas[y, x, 2] = rgb[2]
            canvas[y, x, 3] = 255

    def hline(x0: int, x1: int, y: int, rgb: tuple[int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            px(x, y, rgb)

    def vline(x: int, y0: int, y1: int, rgb: tuple[int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            px(x, y, rgb)

    def fill(x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px(x, y, rgb)

    # Locked palette ramp tokens
    INK0, INK1, INK2 = R["ink"][0], R["ink"][1], R["ink"][2]
    ST1, ST2, ST3, ST4, ST5, ST6 = (
        R["steel"][1],
        R["steel"][2],
        R["steel"][3],
        R["steel"][4],
        R["steel"][5],
        R["steel"][6],
    )
    CON1, CON2, CON3, CON4 = (
        R["concrete"][1],
        R["concrete"][2],
        R["concrete"][3],
        R["concrete"][4],
    )
    PAV0, PAV1, PAV2, PAV3, PAV4 = (
        R["pavement"][0],
        R["pavement"][1],
        R["pavement"][2],
        R["pavement"][3],
        R["pavement"][4],
    )
    ASP0, ASP1 = R["asphalt"][0], R["asphalt"][1]
    CHA1, CHA2, CHA3, CHA4, CHA5, CHA6, CHA7 = (
        R["cha"][1],
        R["cha"][2],
        R["cha"][3],
        R["cha"][4],
        R["cha"][5],
        R["cha"][6],
        R["cha"][7],
    )
    AKA5, AKA6, AKA7 = R["aka"][5], R["aka"][6], R["aka"][7]
    RED3, RED4, RED5 = R["red"][3], R["red"][4], R["red"][5]
    ORG2, ORG3, ORG4 = R["orange"][2], R["orange"][3], R["orange"][4]
    YEL1, YEL2, YEL3, YEL4, YEL5 = (
        R["yellow"][1],
        R["yellow"][2],
        R["yellow"][3],
        R["yellow"][4],
        R["yellow"][5],
    )
    SOIL1, SOIL2, SOIL3 = R["soil"][1], R["soil"][2], R["soil"][3]
    MID1, MID2, MID3, MID4, MID5 = (
        R["midori"][1],
        R["midori"][2],
        R["midori"][3],
        R["midori"][4],
        R["midori"][5],
    )
    MOSS1, MOSS2, MOSS3 = R["moss"][1], R["moss"][2], R["moss"][3]
    GL1, GL2, GL3, GL4, GL5, GL6 = (
        R["glass"][1],
        R["glass"][2],
        R["glass"][3],
        R["glass"][4],
        R["glass"][5],
        R["glass"][6],
    )
    TL1, TL2, TL3, TL4 = R["tile"][1], R["tile"][2], R["tile"][3], R["tile"][4]
    CRM3, CRM4, CRM5 = R["cream"][3], R["cream"][4], R["cream"][5]
    CED3, CED4 = R["cedar"][3], R["cedar"][4]
    STR3, STR4 = R["straw"][3], R["straw"][4]
    GRN4 = R["green"][4]

    # =========================================================================
    # 1. CRACKED CONCRETE PLATFORM (y=33..43) & STRICT 2PX CONTACT SHADOW (y=43..46)
    # =========================================================================
    # Concrete foundation slab (x=6..79, y=33..42)
    fill(6, 33, 79, 40, PAV2)
    fill(22, 29, 62, 33, PAV1)   # recessed floor shadow toward back wall
    fill(24, 34, 60, 39, PAV2)
    fill(26, 37, 58, 40, PAV3)   # lighter central boarding apron
    hline(26, 58, 40, CON4)      # crisp front curb bevel highlight

    # Curb vertical front face (y=41..42 on center, y=42..43 under sandbag wings)
    hline(6, 79, 41, CON3)
    hline(6, 79, 42, PAV1)
    # Slightly protruding front sandbag apron stone lip on left (x=6..23) & right (x=61..78) at y=43
    hline(6, 23, 43, PAV0)
    hline(61, 78, 43, PAV0)

    # Strictly 2px-tall grounded contact shadow (y=43..46):
    # - Center recessed boarding curb ends at y=42 -> 2px shadow at y=43..44
    hline(24, 60, 43, INK0)
    hline(25, 59, 44, ASP0)
    # - Left & right fortified barricade wings end at y=43 -> 2px shadow at y=44..45 (with 2px toe at y=45..46 under frontmost sandbag bulge)
    hline(5, 24, 44, INK0)
    hline(6, 23, 45, ASP0)
    hline(9, 19, 44, PAV0)       # protruding stone base toe at y=44
    hline(9, 19, 45, INK0)       # 2px shadow row 1
    hline(10, 18, 46, ASP0)      # 2px shadow row 2

    hline(60, 79, 44, INK0)
    hline(61, 78, 45, ASP0)
    hline(65, 75, 44, PAV0)      # protruding stone base toe at y=44
    hline(65, 75, 45, INK0)      # 2px shadow row 1
    hline(66, 74, 46, ASP0)      # 2px shadow row 2

    # - Rubble tie-in (x=80..82) ends at y=42 -> 2px shadow at y=43..44
    hline(80, 82, 43, INK0)
    hline(80, 82, 44, ASP0)
    # - Sign concrete bollard (x=83..89) ends at y=43 -> 2px shadow at y=44..45 (center toe y=45..46)
    hline(82, 90, 44, INK0)
    hline(83, 89, 45, ASP0)
    hline(84, 88, 44, PAV0)
    hline(84, 88, 45, INK0)
    hline(85, 87, 46, ASP0)

    # Expansion joints, cracks & curb weeds
    for jx in (26, 37, 48, 58):
        vline(jx, 34, 42, PAV1)
        px(jx + 1, 40, CON4)
    px(32, 38, PAV0)
    px(33, 39, PAV0)
    px(33, 40, PAV0)
    px(34, 41, INK1)
    px(34, 42, INK1)
    px(25, 41, MOSS2)
    px(25, 42, MOSS3)
    px(24, 42, MOSS1)
    px(59, 41, MOSS2)
    px(59, 42, MOSS3)

    # =========================================================================
    # 2. BACK FORTIFIED BARRICADE WALL UNDER CANOPY (x=9..75, y=18..30)
    # =========================================================================
    fill(9, 18, 75, 29, ST1)
    fill(9, 18, 75, 20, INK1)  # canopy overhang cast shadow

    # Horizontal corrugated scrap-steel back wall ribs
    for y in range(21, 29):
        hline(10, 74, y, ST2 if (y % 2 == 0) else ST1)

    # Oxidized rust sheet panel on left-center back wall (x=25..40, y=21..28)
    for y in range(21, 29):
        hline(25, 40, y, CHA3 if (y % 2 == 0) else CHA2)
    hline(25, 40, 23, ST3)     # welded horizontal stiffening bar
    vline(40, 20, 29, INK1)

    # Sandbag parapet visible along inner back wall base behind bench (x=26..39, y=24..27)
    for sbx in (26, 33):
        fill(sbx, 24, sbx + 5, 26, YEL2)
        hline(sbx + 1, sbx + 4, 24, YEL3)
        hline(sbx, sbx + 5, 26, SOIL1)

    # Shattered transit route map display case on back wall (x=42..57, y=20..27)
    fill(42, 20, 57, 27, INK1)
    fill(43, 21, 56, 26, GL1)
    fill(44, 22, 52, 25, CRM3)
    hline(45, 51, 22, CRM4)
    hline(45, 50, 23, RED3)    # red transit line
    px(48, 24, TL4)            # blue branch line
    px(49, 24, TL4)
    px(50, 25, TL4)
    px(53, 22, GL4)            # broken glass shard glint
    px(54, 23, GL5)
    px(55, 24, GL3)
    px(54, 25, INK1)
    px(55, 25, INK1)
    hline(42, 57, 20, ST3)
    hline(42, 57, 27, ST2)
    vline(42, 20, 27, ST3)
    vline(57, 20, 27, CHA4)    # warm lantern bounce on case frame

    # Subtle warm lantern glow on back wall behind lantern (x=52..58, y=24..28)
    fill(53, 25, 57, 28, CHA2)
    px(52, 27, CHA3)
    px(57, 27, CHA3)

    # =========================================================================
    # 3. BATTERED STEEL BENCH & GLOWING CAMP LANTERN INSIDE (x=26..58, y=25..39)
    # =========================================================================
    hline(27, 49, 36, PAV0)
    hline(51, 58, 37, PAV0)

    # Battered perforated steel bus bench (x=26..48, y=26..36)
    fill(27, 26, 48, 29, ST2)
    hline(27, 48, 26, ST4)
    vline(27, 26, 31, ST3)
    vline(48, 26, 31, CHA5)
    for sx in range(29, 42, 2):
        px(sx, 27, INK1)
        px(sx, 28, ST3)
    # Field-repaired wood slat lashed over broken right backrest (x=42..47, y=27..28)
    fill(42, 27, 47, 28, CED3)
    hline(42, 47, 27, CED4)
    px(43, 27, ST5)
    px(46, 28, ST5)

    # 3/4 flat bench seat top plane (y=30..32)
    hline(26, 48, 30, ST4)
    hline(26, 48, 31, ST5)
    hline(26, 48, 32, ST2)
    # Rust wear & warm lantern rim highlight on right end of bench seat
    hline(39, 43, 30, CHA4)
    hline(40, 44, 31, CHA5)
    hline(45, 48, 30, CHA5)
    hline(45, 48, 31, CHA6)
    hline(45, 48, 32, CHA3)

    # Welded steel bench legs (y=33..36)
    for lx in (28, 37, 46):
        vline(lx, 33, 35, ST3 if lx < 45 else CHA4)
        vline(lx + 1, 33, 35, INK1)
        px(lx, 36, ST2)

    # Salvaged military crate side-table for lantern (x=51..58, y=31..36)
    fill(51, 31, 58, 36, MID2)
    hline(51, 58, 31, CHA5)    # crate top lit warmly by lantern
    hline(52, 57, 32, MID4)
    hline(51, 58, 36, INK1)
    vline(51, 31, 36, MID3)
    vline(58, 31, 36, INK1)
    hline(52, 57, 34, MID1)
    px(53, 33, CHA6)

    # Glowing Camp Lantern (x=53..56, y=24..30)
    hline(54, 55, 24, INK1)    # wire handle arch
    hline(53, 56, 25, CHA3)    # lantern ventilator hood
    hline(54, 55, 25, CHA5)
    hline(53, 56, 26, INK1)    # upper cage ring
    # Incandescent glass globe (y=27..29)
    fill(53, 27, 56, 29, AKA6)
    px(54, 27, CHA7)
    px(55, 27, AKA7)
    px(54, 28, YEL5)           # bright filament core
    px(55, 28, YEL5)
    px(53, 28, CHA7)
    px(56, 28, AKA6)
    px(54, 29, CHA7)
    px(55, 29, RED5)
    # Fuel fount base (y=30)
    hline(53, 56, 30, RED3)
    hline(54, 55, 30, CHA5)

    # Warm amber bounce-light pool on concrete slab
    hline(50, 58, 37, ORG3)
    hline(51, 57, 38, ORG4)
    hline(52, 56, 39, CHA5)
    px(49, 38, PAV4)
    px(58, 38, PAV4)

    # =========================================================================
    # 4. SIDE BARRICADE BREASTWORK (y=20..38) + WELDED STEEL I-BEAM POSTS
    # =========================================================================
    def draw_sandbag(x0: int, y0: int, w: int = 8, h: int = 4, warm: bool = False) -> None:
        """Plump 3/4 top-down sandbag with distinct top plane, highlight, and tied neck."""
        c_outline = SOIL1
        c_shadow = SOIL2 if not warm else CHA2
        c_mid = YEL2 if not warm else ORG3
        c_top = YEL3 if not warm else ORG4
        c_hi = YEL4 if not warm else CHA6
        fill(x0, y0, x0 + w - 1, y0 + h - 1, c_mid)
        hline(x0 + 1, x0 + w - 2, y0, c_top)
        hline(x0 + 2, x0 + w - 3, y0 + 1, c_hi)
        hline(x0 + 1, x0 + w - 2, y0 + h - 1, c_shadow)
        px(x0, y0, c_outline)
        px(x0 + w - 1, y0, c_outline)
        px(x0, y0 + h - 1, c_outline)
        px(x0 + w - 1, y0 + h - 1, c_outline)
        vline(x0, y0 + 1, y0 + h - 2, c_shadow)
        vline(x0 + w - 1, y0 + 1, y0 + h - 2, c_outline)
        px(x0 + w - 2, y0 + 1, c_shadow)  # tied sack cinch

    def draw_ibeam(x0: int, y0: int, y1: int, lantern_lit: bool = False) -> None:
        left_flange = ST5 if not lantern_lit else CHA6
        web = ST1
        right_flange = ST3 if not lantern_lit else CHA4
        vline(x0, y0, y1, left_flange)
        vline(x0 + 1, y0, y1, web)
        vline(x0 + 2, y0, y1, right_flange)
        px(x0 - 1, y0, ST3)
        px(x0 + 3, y0, ST2)
        px(x0 + 1, y0 + 1, ST4)
        px(x0, y1 - 2, CHA4)
        px(x0 + 2, y1 - 1, CHA3)
        hline(x0 - 1, x0 + 3, y1, ST4)
        hline(x0 - 1, x0 + 3, y1 + 1, INK1)

    # --- LEFT WING BREASTWORK (x=4..24, y=20..39) ---
    # Upper rusted corrugated sheet-metal breastwork wall between outer & inner left I-beams (x=6..22, y=20..32)
    fill(6, 20, 22, 32, CHA2)
    hline(6, 22, 20, INK1)
    for ry in range(21, 32, 2):
        hline(7, 21, ry, CHA4)
        hline(7, 21, ry + 1, CHA2)
    # Galvanized scrap patch riveted to upper left breastwork (x=11..18, y=22..27)
    fill(11, 22, 18, 27, ST3)
    hline(11, 18, 22, ST5)
    hline(11, 18, 24, ST2)
    hline(11, 18, 26, ST4)
    hline(11, 18, 27, INK1)
    px(12, 23, ST6)
    px(17, 23, ST6)

    # Outer-left & entrance-left welded steel I-beam posts
    draw_ibeam(7, 18, 39, lantern_lit=False)
    draw_ibeam(22, 18, 39, lantern_lit=False)

    # Staggered 3/4 sandbag breastwork stacked IN FRONT of lower left wall & outer edge (y=25..39)
    draw_sandbag(4, 25, 8, 4)
    draw_sandbag(11, 28, 9, 4)
    draw_sandbag(4, 29, 8, 4)
    draw_sandbag(5, 33, 9, 4)
    draw_sandbag(13, 32, 9, 4)
    draw_sandbag(6, 36, 8, 4)
    draw_sandbag(14, 36, 9, 4)
    # Diagonal steel rebar stake pinning front sandbags
    vline(13, 29, 40, INK1)
    vline(14, 29, 40, CHA4)

    # --- RIGHT WING BREASTWORK (x=60..80, y=20..39) ---
    # Upper salvaged hazard-chevron & corrugated steel breastwork wall (x=62..78, y=20..32)
    fill(62, 20, 78, 32, ST2)
    hline(62, 78, 20, INK1)
    for ry in range(21, 32, 2):
        hline(63, 77, ry, ST3)
        hline(63, 77, ry + 1, ST1)
    # Weathered highway hazard chevron plate bolted to upper right breastwork (x=64..73, y=22..28)
    for hx in range(64, 74):
        for hy in range(22, 29):
            if ((hx + hy) // 2) % 2 == 0:
                px(hx, hy, YEL3 if hy < 27 else CHA4)
            else:
                px(hx, hy, INK1)
    hline(64, 73, 22, ST4)

    # Entrance-right & outer-right welded steel I-beam posts
    draw_ibeam(60, 18, 39, lantern_lit=True)
    draw_ibeam(74, 18, 39, lantern_lit=False)

    # Staggered 3/4 sandbag breastwork stacked IN FRONT of lower right wall (y=25..39)
    draw_sandbag(72, 25, 8, 4)
    draw_sandbag(63, 28, 9, 4, warm=True)
    draw_sandbag(72, 29, 8, 4)
    draw_sandbag(62, 32, 9, 4, warm=True)
    draw_sandbag(71, 33, 9, 4)
    draw_sandbag(62, 36, 9, 4, warm=True)
    draw_sandbag(71, 36, 8, 4)
    # Vertical angle-iron stake pinning right sandbags
    vline(70, 29, 40, CHA5)
    vline(71, 29, 40, INK1)

    # Welded diagonal knee-braces under canopy header at entrance bay
    px(25, 19, ST4)
    px(26, 18, ST4)
    px(25, 20, INK1)
    px(59, 19, CHA5)
    px(58, 18, CHA5)
    px(59, 20, INK1)

    # =========================================================================
    # 5. 3/4 FLAT CANOPY ROOF (y=3..17, x=4..80) — CORRUGATED SCRAP + OLIVE CANVAS
    # =========================================================================
    fill(4, 3, 80, 17, INK1)
    hline(5, 79, 3, ST3)
    hline(5, 79, 4, ST5)
    vline(4, 4, 16, ST2)
    vline(5, 4, 15, ST4)
    vline(79, 4, 15, ST3)
    vline(80, 4, 16, INK0)

    # Left & center canopy: patched corrugated rusted sheet-metal with 0-degree horizontal ribs (x=6..51, y=5..14)
    rib_profile = [
        (5, ST2, CHA2),
        (6, ST5, CHA5),
        (7, ST3, CHA3),
        (8, ST1, CHA1),
        (9, ST5, CHA5),
        (10, ST3, CHA4),
        (11, ST2, CHA2),
        (12, ST5, CHA6),
        (13, ST3, CHA4),
        (14, ST2, CHA2),
    ]
    for ry, c_steel, c_rust in rib_profile:
        for rx in range(6, 52):
            if rx < 22:
                use_rust = (rx in (8, 9, 10) and ry >= 10) or (rx >= 19 and ry <= 8)
            elif rx < 38:
                use_rust = not (28 <= rx <= 33 and ry >= 9)
            else:
                use_rust = rx in (39, 40) or (ry >= 12 and rx >= 47)
            px(rx, ry, c_rust if use_rust else c_steel)

    for seam_x in (22, 38):
        vline(seam_x, 5, 14, INK1)
        vline(seam_x + 1, 5, 14, ST4 if seam_x == 38 else CHA5)
        for rv_y in (6, 9, 12):
            px(seam_x + 1, rv_y, ST6)

    # Welded steel patch plate bolted over roof puncture (x=40..49, y=8..13)
    fill(40, 8, 49, 13, ST3)
    hline(40, 49, 8, ST5)
    hline(40, 49, 13, INK1)
    vline(40, 8, 13, ST4)
    vline(49, 8, 13, ST1)
    for bx, by in ((41, 9), (48, 9), (41, 12), (48, 12)):
        px(bx, by, ST6)
    px(44, 11, CHA4)
    px(45, 11, CHA3)
    px(45, 12, CHA4)

    # Right canopy: weathered olive military canvas tarp (x=52..78, y=4..16)
    # Broad, soft draped cloth planes instead of rigid metal corrugation
    fill(52, 4, 78, 14, MID3)
    fill(53, 5, 77, 7, MID4)     # broad sun-bleached upper cloth swell
    hline(53, 77, 4, MID5)       # taut north edge highlight
    fill(54, 11, 76, 13, MID2)   # gentle sag basin before front eave bar
    hline(53, 77, 14, MID4)      # taut front bar wrap
    # Subtle diagonal cloth tension creases from grommets
    for d in range(5):
        px(54 + d * 2, 6 + d, MID4)
        px(54 + d * 2, 7 + d, MID2)
        px(76 - d * 2, 7 + d, MID2)

    # Lashed seam overlapping corrugated metal at x=51..53
    vline(51, 4, 15, INK1)
    vline(52, 4, 15, MID4)
    for gy in (5, 8, 11, 14):
        px(53, gy, CHA6)         # brass grommet
        px(51, gy, STR4)         # rope tie
        px(52, gy, STR3)

    # Stitched faded-khaki canvas repair patch (x=58..66, y=8..12)
    fill(58, 8, 66, 12, YEL2)
    hline(58, 66, 8, YEL4)
    hline(59, 65, 9, YEL3)
    hline(58, 66, 12, SOIL2)
    for sy in (9, 11):
        px(58, sy, STR4)
        px(66, sy, STR4)

    # Canopy front fascia / I-beam header (y=15..17, x=5..79)
    hline(5, 51, 15, ST5)
    hline(5, 51, 16, ST2)
    hline(5, 79, 17, INK0)

    # Faded yellow/black hazard stripes on left fascia (x=7..18, y=15..16)
    for fx in range(7, 19):
        if (fx // 2) % 2 == 0:
            px(fx, 15, YEL4)
            px(fx, 16, YEL2)
        else:
            px(fx, 15, ST2)
            px(fx, 16, INK1)

    # Faded blue transit route number plate on center fascia (x=32..46, y=15..17)
    fill(32, 15, 46, 17, TL2)
    hline(32, 46, 15, TL4)
    hline(32, 46, 17, INK1)
    for gx in (34, 35, 37, 39, 40, 43, 44):
        px(gx, 16, CRM5)
    px(45, 15, CHA4)
    px(46, 16, CHA3)

    # Scalloped olive canvas front valance flap (x=52..78, y=15..18)
    hline(52, 78, 15, MID5)
    for tx in range(52, 79):
        if (tx % 4) in (0, 1, 2):
            px(tx, 16, MID3)
            px(tx, 17, MID1)
            px(tx, 18, INK0)
        else:
            px(tx, 16, MID2)
            px(tx, 17, INK0)

    # Rooftop Scrap Solar Panel (x=13..29, y=4..11)
    fill(13, 4, 29, 11, INK1)
    hline(13, 29, 4, ST5)
    hline(13, 29, 11, ST3)
    vline(13, 4, 11, ST4)
    vline(29, 4, 11, ST2)
    fill(14, 5, 28, 10, GL2)
    hline(14, 28, 5, GL3)
    hline(14, 28, 7, GL4)
    hline(14, 28, 8, GL2)
    hline(14, 28, 10, GL1)
    for cx in (18, 23):
        vline(cx, 5, 10, ST4)
    px(15, 5, GL6)
    px(16, 5, GL5)
    px(15, 6, GL5)
    px(20, 6, GL5)
    px(21, 6, GL6)
    px(25, 8, GL5)
    px(26, 9, GL5)

    # Solar charge controller box + red wire
    hline(30, 32, 8, INK1)
    hline(30, 32, 9, RED3)
    fill(32, 6, 36, 10, ST2)
    hline(32, 36, 6, ST4)
    hline(32, 36, 10, INK1)
    px(34, 8, GRN4)
    px(35, 8, AKA6)
    vline(35, 11, 14, INK1)

    # Salvaged Rooftop Radio Antenna Mast (x=67..74, y=1..8)
    fill(68, 5, 73, 8, ST2)
    hline(68, 73, 5, ST4)
    px(68, 8, INK1)
    px(73, 8, INK1)
    vline(70, 1, 7, ST4)
    vline(71, 2, 7, INK1)
    hline(67, 74, 3, ST4)
    px(67, 3, ST5)
    px(74, 3, CHA5)
    px(70, 1, RED4)

    # =========================================================================
    # 6. BENT RUSTED BUS-STOP SIGN POLE ON RIGHT END (x=82..91, y=7..43)
    # =========================================================================
    # Rubble stones tying shelter curb to sign bollard (x=80..82, y=40..42)
    fill(80, 41, 82, 42, CON2)
    px(80, 40, CON4)
    px(81, 41, CON3)

    # Cracked concrete sign anchor bollard (x=83..89, y=38..43)
    fill(83, 38, 89, 42, CON2)
    hline(84, 88, 38, CON4)
    hline(83, 89, 39, CON3)
    hline(83, 89, 42, PAV1)
    hline(83, 89, 43, INK1)
    px(86, 40, PAV0)
    px(86, 41, PAV0)

    # Bent rusted steel pipe pole (rises at x=85..86, bends right at y=25..29 to x=86..87)
    vline(85, 30, 38, ST4)
    vline(86, 30, 38, INK1)
    vline(86, 20, 29, CHA4)
    vline(87, 20, 29, INK1)
    px(85, 29, ST3)
    px(86, 25, ST4)

    # Crooked lower schedule sub-plate centered cleanly on bent pole (x=83..90, y=16..19)
    fill(83, 16, 90, 19, INK1)
    fill(84, 16, 89, 18, YEL3)
    hline(84, 88, 16, YEL4)
    px(88, 17, CHA4)
    px(89, 18, CHA3)
    hline(85, 87, 17, INK2)

    # Round rusted blue-enamel Bus-Stop Sign Disc (x=82..91, y=7..15)
    for sy in range(7, 16):
        for sx in range(82, 92):
            dx = min(sx - 82, 91 - sx)
            dy = min(sy - 7, 15 - sy)
            if dx + dy <= 1:
                continue
            if dx == 0 or dy == 0 or dx + dy == 2:
                px(sx, sy, ST3 if (sy <= 9 and sx <= 88) else INK1)
            else:
                px(sx, sy, TL3 if sy < 11 else TL2)

    hline(84, 88, 7, ST5)
    px(89, 8, CHA5)
    px(90, 9, CHA4)
    px(89, 9, CHA3)
    px(90, 10, CHA3)
    px(88, 9, RED3)

    # Crisp mini pixel BUS icon on sign face (x=85..88, y=9..13)
    fill(85, 9, 88, 12, CRM5)
    hline(85, 88, 10, TL1)
    px(85, 12, RED4)
    px(88, 12, RED4)
    px(85, 13, INK1)
    px(88, 13, INK1)

    return Image.fromarray(canvas, mode="RGBA")


def build_preview_4x(sprite: Image.Image, pal) -> Image.Image:
    """Render 4x nearest-neighbor preview (384x192) on textured wasteland dirt ground."""
    R = pal.ramps
    bg_1x = np.zeros((H, W, 4), dtype=np.uint8)
    earth = R["earth"]
    soil = R["soil"]
    pave = R["pavement"]

    rng = np.random.default_rng(4202)
    for y in range(H):
        for x in range(W):
            if y >= 42:
                n = int(rng.integers(0, 10))
                col = pave[1] if n < 2 else (pave[2] if n < 8 else earth[1])
            else:
                n = int(rng.integers(0, 12))
                col = earth[1] if n < 3 else (earth[2] if n < 9 else (soil[2] if n == 9 else earth[3]))
            bg_1x[y, x, :3] = col
            bg_1x[y, x, 3] = 255

    for x in range(6, 90):
        if (x // 10) % 2 == 0:
            bg_1x[46, x, :3] = R["yellow"][2]

    bg_im = Image.fromarray(bg_1x, mode="RGBA")
    comp = Image.alpha_composite(bg_im, sprite)
    preview = comp.resize((W * 4, H * 4), resample=Image.Resampling.NEAREST)
    if preview.size != (384, 192):
        raise ValueError(f"Expected 384x192 preview, got {preview.size}")
    return preview


def main() -> None:
    pal = load_palette(PALETTE_PATH)
    sprite = build_sprite(pal)
    if sprite.size != (96, 48):
        raise ValueError(f"Invalid sprite dimensions: {sprite.size}, expected (96, 48)")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sprite.save(OUT_PNG)

    report = verify_part_image(OUT_PNG, pal)
    if not report.ok:
        raise ValueError(f"verify_part_image FAILED: {report.errors}")
    if report.palette_violations != 0:
        raise ValueError(f"palette_violations must be 0, got {report.palette_violations}")
    if report.alpha_violations != 0:
        raise ValueError(f"alpha_violations must be 0, got {report.alpha_violations}")
    if report.pure_black_pixels != 0:
        raise ValueError(f"pure_black_pixels must be 0, got {report.pure_black_pixels}")

    preview = build_preview_4x(sprite, pal)
    preview.save(PREVIEW_PNG)

    sha = pixel_sha256(sprite)
    print(
        f"PASS wl-bus2-shelter.png | size={report.width}x{report.height} "
        f"| opaque={report.opaque_pixels} ({report.opaque_pixels / (W * H) * 100:.1f}%) "
        f"| colors={report.unique_colors} "
        f"| pv={report.palette_violations} av={report.alpha_violations} pure_black={report.pure_black_pixels} "
        f"| interior_dark0_ratio={report.interior_dark0_ratio:.4f} "
        f"| sha256={sha}"
    )


if __name__ == "__main__":
    main()
