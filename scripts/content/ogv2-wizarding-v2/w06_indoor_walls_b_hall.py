#!/usr/bin/env python3
"""OGv2 Wizarding World v2 Worker WZ-W6 — Indoor Walls B & Great Hall/Corridor Landmarks (Pure 1-Pass).

Generates 8 locked-palette 16px-grid 3/4 pixel-art sprites into:
  tiledata/wizarding-ogv2-v2/pieces/

Targets:
  1. wz-v2-in-wall-greenhouse.png  (16x32, 1x2, opaque=512) - Herbology Conservatory North Wall
  2. wz-v2-in-wall-sweetshop.png   (16x32, 1x2, opaque=512) - Honeydukes Sweetshop North Wall
  3. wz-v2-in-wall-dungeon.png     (16x32, 1x2, opaque=512) - Potions Dungeon Subterranean North Wall
  4. wz-v2-in-door-gothic.png      (16x32, 1x2, transparent inner doorway) - Open Gothic Oak & Brass Archway
  5. wz-v2-in-banners-four.png     (64x32, 4x2, transparent gaps) - Quartet of House Silk Wall Banners
  6. wz-v2-in-knight-armor.png     (32x48, 2x3, transparent corners) - Standing Silver Medieval Plate Armor
  7. wz-v2-in-talking-gargoyle.png (32x48, 2x3, transparent corners) - Headmaster's Stone Gargoyle Statue
  8. wz-v2-in-trophy-case.png      (48x48, 3x3, transparent corners) - Illuminated Trophy Room Display Cabinet
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v2" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
        for name, hexes in raw.items()
    }


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and locked palette."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: Color) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x1, x2)), min(self.w - 1, max(x1, x2))
            for x in range(xa, xb + 1):
                self.pix[x, y] = c

    def vline(self, x: int, y1: int, y2: int, c: Color) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y1, y2)), min(self.h - 1, max(y1, y2))
            for y in range(ya, yb + 1):
                self.pix[x, y] = c

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: Color) -> None:
        xa, xb = max(0, min(x1, x2)), min(self.w - 1, max(x1, x2))
        ya, yb = max(0, min(y1, y2)), min(self.h - 1, max(y1, y2))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.pix[x, y] = c

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


# ==============================================================================
# 1. wz-v2-in-wall-greenhouse.png (16x32, 1x2, 100% OPAQUE = 512 px)
#    Herbology Conservatory North Wall — upper teal-glass & wrought-iron mullion
#    window panes with trailing green ivy vine, lower warm terracotta brick dado
#    & sill, horizontally tileable!
# ==============================================================================
def make_wall_greenhouse(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(16, 32)
    stl = R["steel"]
    kuro = R["kuro"]
    gls = R["glass"]
    teal = R["teal"]
    mid = R["midori"]
    fol = R["foliage"]
    moss = R["moss"]
    stn = R["stone"]
    crm = R["cream"]
    brk = R["brick"]
    rft = R["rooftile"]
    aka = R["aka"]

    # 1) Wrought-iron conservatory eave & transom cornice (y = 0..3)
    c.hline(0, 15, 0, kuro[1])
    c.hline(0, 15, 1, stl[2])
    for x in (2, 3, 4, 10, 11, 12):
        c.px(x, 1, stl[4])
    for rx in (0, 8):
        c.px(rx, 0, stl[3])
        c.px(rx, 1, stl[5])
    c.hline(0, 15, 2, stl[0])
    c.hline(0, 15, 3, stl[1])

    # 2) Teal-glass conservatory panes & wrought-iron Gothic mullions (y = 4..19)
    for y in range(4, 20):
        for x in range(16):
            # Diagonal misty conservatory sunlight across aqua-teal glass
            diag = x + (y - 4)
            if y <= 7:
                col = gls[6] if (diag % 7 in (2, 3)) else (gls[5] if y <= 5 else teal[4])
            elif y <= 13:
                col = teal[4] if (diag % 6 in (1, 2)) else (gls[4] if y <= 10 else teal[3])
            else:
                # Subtle misty botanical foliage silhouette behind lower glass
                if (x + y * 2) % 5 in (0, 1):
                    col = mid[3] if y <= 16 else mid[2]
                else:
                    col = teal[2] if y <= 17 else gls[2]
            c.px(x, y, col)

    # Specular glass sheen streaks inside each lancet pane (x=1..6 and x=9..14)
    for px_x, px_y in (
        (2, 6), (3, 7), (2, 8), (4, 11), (3, 12),
        (10, 6), (11, 7), (10, 8), (12, 11), (11, 12),
    ):
        c.px(px_x, px_y, gls[6])

    # Main vertical wrought-iron mullions straddling seam (x=15, 0) & center (x=7, 8)
    for y in range(4, 20):
        c.px(15, y, stl[3] if y < 12 else stl[2])
        c.px(0, y, stl[0])
        c.px(7, y, stl[2] if y < 12 else stl[1])
        c.px(8, y, stl[0])

    # Pointed iron lancet arches in spandrels (y = 4..6) over x=1..6 and x=9..14
    for ox in (1, 9):
        # y=4: outer 2px spandrels iron, center 2px peak glass
        c.px(ox + 0, 4, kuro[1])
        c.px(ox + 1, 4, stl[2])
        c.px(ox + 4, 4, stl[1])
        c.px(ox + 5, 4, kuro[1])
        c.px(ox + 2, 3, stl[2])
        c.px(ox + 3, 3, stl[1])
        # y=5: outer 1px iron curve
        c.px(ox + 0, 5, stl[2])
        c.px(ox + 5, 5, stl[1])
        # Iron rosette stud in central spandrel
    c.px(7, 4, stl[4])
    c.px(15, 4, stl[4])

    # Horizontal wrought-iron muntin glazing bars (y = 10 and y = 15)
    for my in (10, 15):
        c.hline(0, 15, my, stl[1])
        for x in (1, 2, 3, 9, 10, 11):
            c.px(x, my, stl[2])
        c.px(0, my, stl[0])
        c.px(8, my, stl[0])
        c.px(7, my, stl[3])
        c.px(15, my, stl[3])

    # 3) Trailing green ivy vines weaving seamlessly across x=15 -> x=0 & center mullion
    ivy_dark = [
        (14, 3), (15, 4), (0, 5), (1, 6), (0, 7), (15, 8), (14, 9), (15, 10), (0, 11), (1, 12),
        (6, 4), (7, 5), (8, 6), (9, 7), (8, 8), (7, 9), (6, 10), (7, 11), (8, 12), (8, 13),
    ]
    for ix, iy in ivy_dark:
        c.px(ix, iy, fol[1])

    ivy_mid = [
        (13, 4), (14, 4), (15, 5), (0, 6), (1, 5), (2, 7), (1, 8), (15, 7), (13, 8),
        (14, 10), (0, 10), (1, 11), (2, 12), (15, 12),
        (5, 5), (6, 5), (8, 5), (9, 6), (10, 7), (7, 7), (6, 9), (5, 10), (8, 10), (9, 11), (7, 13), (9, 14),
    ]
    for ix, iy in ivy_mid:
        c.px(ix, iy, fol[3])

    ivy_bright = [
        (13, 3), (15, 3), (0, 4), (2, 6), (14, 7), (15, 9), (1, 10), (0, 12),
        (5, 4), (7, 4), (9, 5), (6, 8), (5, 9), (9, 10), (7, 12), (8, 14),
    ]
    for ix, iy in ivy_bright:
        c.px(ix, iy, fol[5])

    for ix, iy in ((14, 3), (1, 5), (6, 4), (9, 6), (5, 9)):
        c.px(ix, iy, fol[6])

    # 4) Projecting 3/4 limestone & mossy conservatory window sill (y = 20..21)
    for x in range(16):
        c.px(x, 20, crm[4] if (x % 4 in (1, 2)) else stn[5])
        c.px(x, 21, stn[2] if (x % 4 != 0) else stn[1])
    # Damp greenhouse moss patches resting on sill
    for mx, col in ((2, moss[4]), (3, moss[3]), (11, moss[4]), (12, moss[2])):
        c.px(mx, 20, col)

    # 5) Lower warm terracotta brick dado in seamless running bond (y = 22..31)
    # Course A (y = 22..24): vertical mortar at x=3, 11 (2x 8px bricks wrapping 12..15,0..2)
    c.hline(0, 15, 22, brk[2])  # Under-sill shadow along top of first brick course
    for y in (22, 23):
        for x in range(16):
            if x in (3, 11):
                c.px(x, y, stn[3] if y == 22 else crm[2])
            else:
                in_b1 = 4 <= x <= 10
                warm = rft[4] if in_b1 else brk[5]
                shade = brk[3] if in_b1 else aka[4]
                if y == 22:
                    c.px(x, y, brk[2] if x not in (5, 6, 13, 14) else brk[3])
                else:
                    c.px(x, y, warm if (x % 3 != 0) else shade)
    c.hline(0, 15, 24, stn[4])
    for x in (2, 7, 10, 15):
        c.px(x, 24, crm[2])

    # Course B (y = 25..27): vertical mortar at x=7, 15 (bricks 0..6 and 8..14)
    for y in (25, 26):
        for x in range(16):
            if x in (7, 15):
                c.px(x, y, crm[2] if y == 25 else stn[3])
            else:
                in_b0 = 0 <= x <= 6
                if y == 25:
                    hi = brk[6] if in_b0 else aka[5]
                    mid_c = brk[5] if in_b0 else rft[4]
                    c.px(x, y, hi if (x % 7 in (1, 2, 3)) else mid_c)
                else:
                    c.px(x, y, brk[4] if in_b0 else aka[3])
    c.hline(0, 15, 27, stn[3])
    for x in (3, 4, 11, 12):
        c.px(x, 27, moss[2])  # Damp conservatory mortar moss

    # Course C (y = 28..29): lower terracotta brick course (vertical mortar at x=3, 11)
    for y in (28, 29):
        for x in range(16):
            if x in (3, 11):
                c.px(x, y, stn[2])
            else:
                in_b1 = 4 <= x <= 10
                if y == 28:
                    c.px(x, y, brk[4] if in_b1 else aka[4])
                else:
                    c.px(x, y, brk[2] if in_b1 else brk[3])
    c.px(0, 29, moss[1])
    c.px(12, 29, moss[2])

    # Terracotta plinth & crisp floor contact line (y = 30..31)
    c.hline(0, 15, 30, brk[1])
    c.hline(0, 15, 31, brk[0])
    return c


# ==============================================================================
# 2. wz-v2-in-wall-sweetshop.png (16x32, 1x2, 100% OPAQUE = 512 px)
#    Honeydukes Sweetshop North Wall — cheerful pastel mint-teal upper wallpaper
#    with subtle vertical candy-stripe trim and warm cream-and-rose painted wood
#    wainscot dado below, horizontally tileable!
# ==============================================================================
def make_wall_sweetshop(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(16, 32)
    teal = R["teal"]
    gls = R["glass"]
    mid = R["midori"]
    pnk = R["pink"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    yel = R["yellow"]
    org = R["orange"]

    # 1) Painted rose-and-cream sweetshop crown cornice (y = 0..4)
    c.hline(0, 15, 0, pnk[1])
    c.hline(0, 15, 1, crm[6])
    for x in range(16):
        c.px(x, 2, yel[4] if (x % 4 == 1) else pnk[4])
        c.px(x, 3, crm[5] if (x % 2 == 0) else kin[5])
        # Scalloped pastel candy-ribbon border under cornice (period 4 -> seamless)
        c.px(x, 4, pnk[3] if (x % 4 in (0, 3)) else teal[4])

    # 2) Pastel mint-teal vertical candy-stripe wallpaper (y = 5..18)
    # 4px repeating pastel stripe (16 % 4 == 0 -> 100% seamless horizontal tiling)
    for y in range(5, 19):
        for x in range(16):
            m = x % 4
            if m == 0:
                col = gls[6] if y <= 9 else teal[5]
            elif m == 1:
                col = teal[5] if y <= 15 else teal[4]
            elif m == 2:
                col = crm[6] if y <= 14 else crm[5]
            else:
                col = mid[6] if y >= 15 else teal[5]
            c.px(x, y, col)

    # Subtle scalloped cream-and-rose bonbon trim along y = 5
    for x in range(16):
        if x % 4 in (1, 2):
            c.px(x, 5, pnk[5] if x % 4 == 1 else crm[6])

    # Dainty pastel candy-lozenge wallpaper accents (8px spacing: centers at x=3, 11)
    for cx in (3, 11):
        c.px(cx, 10, pnk[4])
        c.px(cx - 1, 11, pnk[5])
        c.px(cx, 11, yel[5])
        c.px(cx + 1, 11, pnk[4])
        c.px(cx, 12, pnk[3])

    # 3) Sunlit cream & gilt-rose chair rail molding (y = 19..20)
    for x in range(16):
        c.px(x, 19, crm[6] if (x % 4 != 3) else yel[5])
        c.px(x, 20, pnk[3] if (x % 2 == 0) else pnk[2])

    # 4) Warm cream-and-rose painted wood wainscot dado (y = 21..31)
    # Two 8px wainscot bays per 16px tile (x = 0..7 and x = 8..15 -> seamless stiles at 15|0 and 7|8)
    c.rect(0, 21, 15, 28, crm[5])
    c.hline(0, 15, 21, crm[4])
    c.hline(0, 15, 28, crm[6])

    for x_stile in (0, 7, 8, 15):
        for y in range(21, 29):
            c.px(x_stile, y, crm[5] if x_stile in (0, 8) else crm[4])

    # Recessed rose-painted inner wainscot panels (x = 1..6 and x = 9..14, y = 22..27)
    for ox in (1, 9):
        for y in range(22, 28):
            for x in range(ox, ox + 6):
                if y == 22 or x == ox:
                    col = pnk[2]  # Top-left inner recessed molding shadow
                elif y == 27 or x == ox + 5:
                    col = pnk[5]  # Bottom-right sunlit inner bevel
                else:
                    col = pnk[4] if (x + y) % 3 != 0 else pnk[3]
                c.px(x, y, col)
        # Tiny cream-and-gold confectionery rosette in center of each wainscot panel
        c.px(ox + 2, 24, crm[6])
        c.px(ox + 3, 24, yel[5])
        c.px(ox + 2, 25, pnk[5])
        c.px(ox + 3, 25, org[4])

    # Painted rose-plum baseboard skirting & crisp contact line (y = 29..31)
    c.hline(0, 15, 29, pnk[2])
    c.hline(0, 15, 30, pnk[1])
    c.hline(0, 15, 31, pnk[0])
    return c


# ==============================================================================
# 3. wz-v2-in-wall-dungeon.png (16x32, 1x2, 100% OPAQUE = 512 px)
#    Potions Dungeon Subterranean North Wall — dark blue-slate vaulted stone
#    masonry with wrought-iron sconce casting eerie emerald-green flame glow,
#    horizontally tileable!
# ==============================================================================
def make_wall_dungeon(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(16, 32)
    kaw = R["kawara"]
    til = R["tile"]
    nav = R["navy"]
    kuro = R["kuro"]
    stl = R["steel"]
    grn = R["green"]
    fol = R["foliage"]
    teal = R["teal"]
    mid = R["midori"]

    # 1) Subterranean vaulted stone arch cornice & corbeling (y = 0..4)
    # Corbel ribs at x=15,0 wrap seamlessly; slight vault curve over x=2..13
    c.hline(0, 15, 0, nav[0])
    for x in range(16):
        in_rib = x in (0, 1, 14, 15)
        c.px(x, 1, kaw[2] if in_rib else kaw[1])
        c.px(x, 2, til[2] if x in (15, 4, 5, 10, 11) else kaw[1])
        c.px(x, 3, kaw[3] if (2 <= x <= 13 and x not in (7, 8)) else til[1])
        c.px(x, 4, kuro[0])
    # Subtle green upward bounce on vault rib directly above sconce
    for x in (6, 7, 8, 9):
        c.px(x, 3, mid[2] if x in (7, 8) else til[2])

    # 2) Blue-slate stone masonry courses (y = 5..27) with symmetric emerald radial glow
    # Glow center cx = 7.5 so |0 - 7.5| == |15 - 7.5| == 7.5 -> 100% seamless wrap!
    courses = [
        (5, 8, (3, 11)),
        (9, 13, (0, 8)),
        (14, 18, (4, 12)),
        (19, 23, (1, 9)),
        (24, 27, (5, 13)),
    ]
    for idx, (y0, y1, joints) in enumerate(courses):
        for y in range(y0, y1 + 1):
            is_h_mortar = (y == y1)
            is_top_bevel = (y == y0)
            for x in range(16):
                is_v_mortar = (x in joints) and not is_h_mortar
                d = math.hypot(x - 7.5, y - 10.5)

                if is_h_mortar or is_v_mortar:
                    if d <= 3.6:
                        col = grn[1]
                    elif d <= 5.8:
                        col = mid[0]
                    else:
                        col = kuro[0] if (x + y) % 3 != 0 else nav[0]
                else:
                    # Stone block face with top-edge bevel + eerie emerald sconce illumination
                    damp_low = (idx >= 3) and ((x * 3 + y) % 5 == 0)
                    if d <= 2.8:
                        col = grn[3] if is_top_bevel else teal[3]
                    elif d <= 4.4:
                        col = teal[2] if is_top_bevel else (grn[1] if y <= 14 else mid[2])
                    elif d <= 6.2:
                        col = til[3] if is_top_bevel else (mid[1] if y <= 16 else til[1])
                    else:
                        if damp_low:
                            col = mid[1] if is_top_bevel else grn[0]
                        else:
                            col = kaw[3] if is_top_bevel else (kaw[2] if (x + idx) % 2 == 0 else til[1])
                c.px(x, y, col)

    # 3) Wrought-iron wall sconce & eerie emerald-green potion-fire flame (x = 6..9, y = 7..17)
    # Iron mounting plate & bracket arm (y = 12..17)
    c.vline(7, 13, 17, stl[2])
    c.vline(8, 13, 17, stl[0])
    c.px(7, 17, kuro[1])
    c.px(8, 17, kuro[0])
    # Wrought-iron cresset basket rim (x = 6..9, y = 12..13)
    c.px(6, 12, stl[3])
    c.px(7, 12, stl[4])
    c.px(8, 12, stl[2])
    c.px(9, 12, stl[1])
    c.px(6, 13, kuro[1])
    c.px(9, 13, kuro[0])
    c.px(7, 14, stl[3])

    # Eerie emerald-green magical flame (y = 7..11)
    flame_pixels = [
        (7, 7, grn[3]),
        (7, 8, grn[4]), (8, 8, grn[2]),
        (6, 9, grn[2]), (7, 9, grn[5]), (8, 9, grn[4]), (9, 9, teal[2]),
        (6, 10, grn[3]), (7, 10, grn[5]), (8, 10, fol[6]), (9, 10, grn[3]),
        (6, 11, grn[2]), (7, 11, grn[4]), (8, 11, grn[5]), (9, 11, grn[2]),
    ]
    for fx, fy, fcol in flame_pixels:
        c.px(fx, fy, fcol)

    # 4) Heavy damp subterranean stone plinth & contact shadow (y = 28..31)
    for x in range(16):
        c.px(x, 28, mid[2] if x in (6, 7, 8, 9) else kaw[3])
        if x in (0, 8):
            c.px(x, 29, kuro[0])
            c.px(x, 30, kuro[0])
        else:
            c.px(x, 29, kaw[2] if x % 3 != 0 else mid[1])
            c.px(x, 30, kaw[1] if x % 4 != 0 else grn[0])
    c.hline(0, 15, 31, kuro[0])
    return c


# ==============================================================================
# 4. wz-v2-in-door-gothic.png (16x32, 1x2, transparent inner open doorway)
#    Open Gothic Oak & Brass Interior Partition Archway — carved stone/oak
#    pointed arch frame in upper tile (0..15) and warm oak threshold step with
#    side jambs in lower tile (16..31) so characters walk cleanly through!
# ==============================================================================
def make_door_gothic(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(16, 32)
    stn = R["stone"]
    wood = R["wood"]
    dw = R["darkwood"]
    ced = R["cedar"]
    fw = R["floorwood"]
    yel = R["yellow"]
    org = R["orange"]
    kuro = R["kuro"]

    # Outer & inner x-bounds for pointed Gothic archway (y = 0..27)
    # Leaves upper outer corners (y=0..2) AND central walk-through opening (y=5..27) transparent!
    outer_span: dict[int, tuple[int, int]] = {
        0: (5, 10),
        1: (2, 13),
        2: (1, 14),
    }
    inner_gap: dict[int, tuple[int, int]] = {
        5: (7, 8),
        6: (6, 9),
        7: (5, 10),
        8: (4, 11),
        9: (4, 11),
    }
    for y in range(10, 28):
        inner_gap[y] = (3, 12)

    # 1) Paint Gothic stone hood-mold & carved oak pointed arch + side jambs (y = 0..27)
    for y in range(0, 28):
        ox0, ox1 = outer_span.get(y, (0, 15))
        gap = inner_gap.get(y, None)
        for x in range(ox0, ox1 + 1):
            if gap is not None and gap[0] <= x <= gap[1]:
                continue  # Transparent open Gothic walk-through!

            # Outer contour
            if x == ox0 or x == ox1 or (y == 0 and 5 <= x <= 10):
                c.px(x, y, stn[0] if y <= 9 else dw[0])
                continue

            # Upper pointed arch hood & carved oak archivolt (y = 1..9)
            if y <= 9:
                # Stone keystone at center top (x = 7..8, y = 1..4)
                if x in (7, 8) and y <= 4:
                    c.px(x, y, stn[6] if (x == 7 and y <= 2) else stn[4])
                # Outer carved stone voussoir ring
                elif y <= 2 or x in (ox0 + 1, ox1 - 1) and y <= 6:
                    c.px(x, y, stn[5] if x < 8 else stn[3])
                else:
                    # Rich carved oak inner arch molding
                    if gap is not None and x in (gap[0] - 1, gap[1] + 1):
                        c.px(x, y, dw[1] if x < 8 else wood[4])  # 3/4 inner arch reveal
                    else:
                        c.px(x, y, wood[5] if x < 8 else wood[3])
            else:
                # Vertical side jambs (x = 0..2 left, x = 13..15 right)
                if y >= 25:
                    # Carved stone jamb plinth blocks
                    if x == 1:
                        c.px(x, y, stn[5] if y == 25 else stn[4])
                    elif x == 2:
                        c.px(x, y, stn[2])
                    elif x == 13:
                        c.px(x, y, stn[4] if y == 25 else stn[3])
                    elif x == 14:
                        c.px(x, y, stn[2])
                else:
                    # Molded oak jambs with 3/4 inner jamb thickness on right (x = 13)
                    if x == 1:
                        c.px(x, y, wood[5] if y < 18 else wood[4])
                    elif x == 2:
                        c.px(x, y, dw[2])
                    elif x == 13:
                        c.px(x, y, wood[4] if y < 18 else wood[3])
                    elif x == 14:
                        c.px(x, y, wood[2] if y < 18 else dw[3])

    # Gleaming brass keystone stud, spandrel rosettes & Gothic strap-hinge plates
    c.px(7, 2, yel[5])
    c.px(8, 2, org[3])
    for bx, by in ((2, 6), (3, 6), (12, 6), (13, 6)):
        c.px(bx, by, yel[4] if bx in (2, 12) else org[3])
    for hy in (13, 21):
        c.px(1, hy, yel[4])
        c.px(2, hy, org[3])
        c.px(13, hy, yel[4])
        c.px(14, hy, org[2])

    # 2) Warm polished oak & brass threshold step across bottom (y = 28..31)
    # Side stone plinth bases continue at x=0..2 and x=13..15
    for y in (28, 29, 30):
        c.px(0, y, stn[0])
        c.px(1, y, stn[4] if y < 30 else stn[2])
        c.px(2, y, stn[2] if y < 30 else stn[1])
        c.px(13, y, stn[3] if y < 30 else stn[2])
        c.px(14, y, stn[2] if y < 30 else stn[1])
        c.px(15, y, stn[0])

    # Walkable bevelled oak sill step (x = 3..12, y = 28..30)
    for x in range(3, 13):
        c.px(x, 28, ced[5] if x in (4, 5, 6, 7) else ced[4])
        if 5 <= x <= 10:
            # Flush burnished brass threshold tread plate
            c.px(x, 29, yel[4] if x in (6, 7) else (yel[3] if x != 10 else org[3]))
        else:
            c.px(x, 29, fw[4])
        c.px(x, 30, dw[3] if x < 8 else dw[2])

    # Crisp contact shadow along floor base (y = 31)
    c.hline(0, 15, 31, kuro[0])
    return c


# ==============================================================================
# 5. wz-v2-in-banners-four.png (64x32, 4x2, transparent gaps between banners)
#    Quartet of Hogwarts-style House Silk Wall Banners hanging from a brass rod —
#    4 distinct swallowtail silk banners side by side (1: Crimson & Gold lion,
#    2: Emerald & Silver serpent, 3: Cobalt & Bronze eagle, 4: Amber-Gold &
#    Charcoal badger — NO text/letters!).
# ==============================================================================
def make_banners_four(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(64, 32)
    yel = R["yellow"]
    org = R["orange"]
    wood = R["wood"]
    red = R["red"]
    mpl = R["maple"]
    grn = R["green"]
    fol = R["foliage"]
    blu = R["blue"]
    nav = R["navy"]
    cw = R["coolwhite"]
    wht = R["white"]
    stl = R["steel"]
    ced = R["cedar"]
    kuro = R["kuro"]
    cha = R["cha"]

    # 1) Continuous gleaming brass hanging rod across y = 2..3 (x = 1..62)
    #    with decorative brass acorn finials & wrought-iron wall brackets
    for x in range(2, 62):
        c.px(x, 2, yel[5] if (x % 8 in (2, 3, 4)) else yel[4])
        c.px(x, 3, org[3] if (x % 4 != 0) else wood[2])
    # Left & right brass finials (x=0..2 and x=61..63, y=1..4)
    for fx, col_top, col_mid in ((0, org[3], org[2]), (1, yel[5], yel[3]), (62, yel[4], org[3]), (63, org[2], wood[2])):
        c.px(fx, 2, col_top)
        c.px(fx, 3, col_mid)
    c.px(1, 1, yel[4])
    c.px(1, 4, org[2])
    c.px(62, 1, yel[4])
    c.px(62, 4, org[2])

    # Wall mounting brackets in the gaps between banners (x = 15..16, 31..32, 47..48)
    for bx in (15, 31, 47):
        c.px(bx, 1, stl[2])
        c.px(bx + 1, 1, stl[1])
        c.px(bx, 2, yel[5])
        c.px(bx + 1, 2, org[3])
        c.px(bx, 3, stl[1])
        c.px(bx + 1, 3, kuro[1])
        c.px(bx, 4, kuro[0])
        c.px(bx + 1, 4, kuro[0])

    # 2) Helper to paint one 12px-wide swallowtail silk banner at x0..x0+11 (y = 4..30)
    #    Leaves 4px-wide transparent gaps (x=14..17, 30..33, 46..49) + outer margins!
    house_specs = [
        # (x0, body_ramp, contour, trim_hi, trim_mid, trim_sh)
        (2, [mpl[1], red[1], red[2], red[3], red[4]], mpl[0], yel[5], yel[4], org[3]),
        (18, [grn[0], fol[1], grn[1], grn[2], grn[3]], grn[0], wht[6], cw[4], stl[4]),
        (34, [nav[0], nav[1], blu[1], blu[2], blu[3]], nav[0], ced[6], org[4], ced[3]),
        (50, [cha[2], yel[2], org[3], yel[3], yel[4]], cha[1], kuro[3], kuro[2], kuro[0]),
    ]

    for x0, body, contour, t_hi, t_mid, t_sh in house_specs:
        # Hanging rings/loops from rod (y = 2..4)
        for lx in (x0 + 1, x0 + 4, x0 + 7, x0 + 10):
            c.px(lx, 2, t_hi)
            c.px(lx, 3, t_mid)
            c.px(lx, 4, t_sh)

        # Top header bar (y = 5)
        c.px(x0, 5, contour)
        c.px(x0 + 11, 5, contour)
        for dx in range(1, 11):
            c.px(x0 + dx, 5, t_hi if dx < 6 else t_mid)

        # Swallowtail silk drape (y = 6..28)
        # V-notch cut out of center bottom:
        #   y=24: dx 5..6 open
        #   y=25: dx 4..7 open
        #   y=26: dx 4..7 open, outer edges taper dx 0, 11 open
        #   y=27: only twin pennant tips at dx=2..3 and dx=8..9
        #   y=28: tassels at dx=2 and dx=9
        for y in range(6, 28):
            for dx in range(12):
                # Check swallowtail cutout
                if y == 24 and dx in (5, 6):
                    continue
                if y == 25 and 4 <= dx <= 7:
                    continue
                if y == 26 and (dx in (0, 11) or 4 <= dx <= 7):
                    continue
                if y == 27 and dx not in (2, 3, 8, 9):
                    continue

                px_x = x0 + dx
                # Outer vertical contour
                if (y <= 25 and dx in (0, 11)) or (y == 26 and dx in (1, 10)) or (y == 27):
                    c.px(px_x, y, t_mid if y == 27 else contour)
                    continue

                # Inner metallic brocade trim border (dx=1, 10 and along swallowtail V-edge)
                on_v_trim = (
                    (y == 23 and dx in (5, 6))
                    or (y == 24 and dx in (4, 7))
                    or (y == 25 and dx in (3, 8))
                    or (y == 26 and dx in (2, 3, 8, 9))
                )
                if dx in (1, 10) or on_v_trim:
                    c.px(px_x, y, t_hi if dx <= 5 else t_mid)
                    continue

                # Rich vertical silk ripple shading across dx = 2..9
                if dx in (3, 4):
                    shade_idx = 4 if y < 18 else 3
                elif dx in (2, 5, 6):
                    shade_idx = 3 if y < 20 else 2
                elif dx in (7, 8):
                    shade_idx = 2 if y < 19 else 1
                else:
                    shade_idx = 1
                c.px(px_x, y, body[shade_idx])

        # Dangling tassels below twin swallowtail tips (y = 28..29)
        c.px(x0 + 2, 28, t_hi)
        c.px(x0 + 2, 29, t_sh)
        c.px(x0 + 9, 28, t_mid)
        c.px(x0 + 9, 29, t_sh)

    # 3) Pure Iconic House Animal Silhouettes (ZERO text/letters!)
    # Banner 1 (x0 = 2, silk field x = 4..11, y = 8..20): Golden Rampant Lion
    lion_pts = [
        # Crowned/maned head facing left (x=6..8, y=8..10)
        (6, 8, yel[5]), (7, 8, yel[4]), (8, 9, org[4]),
        (5, 9, yel[5]), (6, 9, yel[5]), (7, 9, yel[4]),
        (6, 10, yel[4]), (7, 10, yel[4]), (8, 10, org[3]),
        # Raised forepaws (x=4..5, y=11..12) + proud chest (x=6..8, y=11..14)
        (4, 11, yel[5]), (5, 12, yel[4]),
        (6, 11, yel[5]), (7, 11, yel[4]), (8, 11, org[4]),
        (6, 12, yel[5]), (7, 12, yel[4]), (8, 12, yel[3]),
        (6, 13, yel[4]), (7, 13, yel[4]), (8, 13, org[3]),
        (7, 14, yel[4]), (8, 14, yel[3]),
        # Hindquarters & rampant legs (y=15..19)
        (6, 15, yel[5]), (7, 15, yel[4]), (8, 15, org[4]),
        (5, 16, yel[5]), (6, 16, yel[4]), (8, 16, yel[4]), (9, 16, org[3]),
        (5, 17, yel[4]), (8, 17, yel[3]), (9, 18, org[3]),
        (4, 18, yel[5]),
        # S-curved tufted lion tail on right (x=9..10, y=10..14)
        (10, 10, yel[5]), (10, 11, yel[4]), (9, 11, org[4]),
        (10, 12, org[3]), (10, 13, yel[3]), (9, 14, org[3]),
    ]
    for px_x, px_y, col in lion_pts:
        c.px(px_x, px_y, col)

    # Banner 2 (x0 = 18, silk field x = 20..27, y = 8..20): Coiled Silver Serpent
    serpent_pts = [
        # Hooded serpent head facing left (y=8..10)
        (22, 8, wht[6]), (23, 8, wht[6]), (24, 8, cw[4]),
        (21, 9, wht[6]), (22, 9, grn[4]), (23, 9, cw[5]), (24, 9, stl[5]),
        (20, 10, grn[5]),  # Forked emerald tongue glint
        (24, 10, cw[5]), (25, 10, stl[5]),
        # Upper right curve (y=11..12)
        (25, 11, wht[6]), (26, 11, cw[4]),
        (24, 12, wht[6]), (25, 12, cw[5]),
        # Sweeping middle S-coil left (y=13..15)
        (22, 13, wht[6]), (23, 13, cw[5]), (24, 13, stl[5]),
        (21, 14, wht[6]), (22, 14, cw[4]),
        (21, 15, cw[5]), (22, 15, wht[6]), (23, 15, cw[4]),
        # Lower coil & tapered tail tip (y=16..19)
        (24, 16, wht[6]), (25, 16, cw[5]), (26, 16, stl[4]),
        (25, 17, cw[5]), (26, 17, stl[5]),
        (23, 18, wht[6]), (24, 18, cw[4]),
        (22, 19, stl[5]),
    ]
    for px_x, px_y, col in serpent_pts:
        c.px(px_x, px_y, col)

    # Banner 3 (x0 = 34, silk field x = 36..43, y = 8..20): Soaring Bronze Eagle
    eagle_pts = [
        # Eagle head facing left (x=39..40, y=8..9)
        (39, 8, ced[6]), (40, 8, org[4]),
        (38, 9, yel[5]), (39, 9, ced[5]), (40, 9, org[4]),
        # High spread wings (left wing x=36..38, right wing x=41..43, y=9..14)
        (36, 9, ced[6]), (36, 10, ced[6]), (37, 10, ced[5]),
        (36, 11, ced[5]), (37, 11, org[4]), (38, 11, ced[5]),
        (36, 12, org[4]), (37, 12, ced[4]), (38, 12, org[4]),
        (37, 13, org[3]),
        (43, 9, ced[5]), (42, 10, ced[5]), (43, 10, org[4]),
        (41, 11, ced[5]), (42, 11, org[4]), (43, 11, org[3]),
        (41, 12, org[4]), (42, 12, ced[4]), (43, 12, ced[3]),
        (42, 13, org[3]),
        # Proud breast & torso (x=39..40, y=10..15)
        (39, 10, ced[6]), (40, 10, ced[5]),
        (39, 11, ced[6]), (40, 11, org[4]),
        (39, 12, ced[5]), (40, 12, org[4]),
        (39, 13, ced[5]), (40, 13, org[3]),
        (39, 14, org[4]), (40, 14, ced[4]),
        (38, 15, ced[5]), (41, 15, org[3]),  # Talons
        # Fanned tail feathers (x=38..41, y=16..18)
        (39, 16, ced[5]), (40, 16, org[4]),
        (38, 17, ced[5]), (39, 17, org[4]), (40, 17, org[3]), (41, 17, ced[3]),
        (39, 18, org[3]), (40, 18, ced[3]),
    ]
    for px_x, px_y, col in eagle_pts:
        c.px(px_x, px_y, col)

    # Banner 4 (x0 = 50, silk field x = 52..59, y = 9..19): Striped Charcoal Badger
    badger_pts = [
        # Distinctive black-and-white striped badger head facing left (x=52..55, y=11..13)
        (54, 10, kuro[1]), (55, 10, wht[6]),
        (53, 11, wht[6]), (54, 11, kuro[0]), (55, 11, kuro[1]),
        (52, 12, kuro[0]), (53, 12, wht[6]), (54, 12, wht[5]), (55, 12, kuro[1]),
        (53, 13, kuro[1]), (54, 13, kuro[0]),
        # Grizzled arched charcoal-and-silver body (x=55..59, y=11..16)
        (56, 11, stl[4]), (57, 11, stl[3]),
        (56, 12, stl[5]), (57, 12, stl[4]), (58, 12, kuro[2]),
        (55, 13, kuro[2]), (56, 13, kuro[2]), (57, 13, kuro[1]), (58, 13, kuro[1]), (59, 13, kuro[2]),
        (54, 14, kuro[1]), (55, 14, kuro[1]), (56, 14, kuro[0]), (57, 14, kuro[1]), (58, 14, kuro[0]), (59, 14, stl[3]),
        (55, 15, kuro[0]), (56, 15, kuro[1]), (57, 15, kuro[0]), (58, 15, kuro[1]),
        # Sturdy digging paws/legs (y=16..17) + bushy tail tip
        (53, 16, kuro[0]), (54, 16, kuro[1]), (57, 16, kuro[0]), (58, 16, kuro[1]),
        (53, 17, stl[3]), (57, 17, stl[3]),
        (59, 15, wht[5]),  # White-tipped badger tail
    ]
    for px_x, px_y, col in badger_pts:
        c.px(px_x, px_y, col)

    return c


# ==============================================================================
# 6. wz-v2-in-knight-armor.png (32x48, 2x3, transparent corners)
#    Standing Suit of Polished Silver Medieval Plate Armor — visored sallet/armet
#    helmet with crimson plume, articulated pauldrons & breastplate, holding an
#    upright steel halberd on a bevelled limestone plinth (3/4 view!).
# ==============================================================================
def make_knight_armor(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(32, 48)
    stl = R["steel"]
    cw = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    org = R["orange"]
    wood = R["wood"]
    dw = R["darkwood"]
    stn = R["stone"]
    con = R["concrete"]
    kuro = R["kuro"]

    # 1) Bevelled 3/4 Limestone Plinth (x = 4..27, y = 36..46)
    # 3/4 sunlit top plane (y = 36..40) with chamfered front/back corners
    for y in range(36, 41):
        inset = 2 if y == 36 else (1 if y in (37, 40) else 0)
        x0, x1 = 5 + inset, 26 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 36:
                col = stn[1] if x == x1 else stn[2]
            elif y == 40:
                col = stn[6] if x < 18 else stn[5]  # Bright front bevel edge
            else:
                col = stn[5] if (x + y) % 5 != 0 else con[5]
            c.px(x, y, col)

    # Cast shadow of knight & halberd on plinth top plane
    for sx, sy in (
        (11, 39), (12, 39), (13, 39), (17, 39), (18, 39), (19, 39),
        (14, 38), (15, 38), (23, 39), (24, 39),
    ):
        c.px(sx, sy, stn[2])

    # Plinth vertical front face & stepped molding base (y = 41..46)
    for y in range(41, 45):
        for x in range(5, 27):
            if x == 5:
                col = stn[1]
            elif x == 26:
                col = stn[0]
            elif x >= 23:
                col = stn[2]  # Right 3/4 shaded chamfer
            elif 8 <= x <= 21 and 42 <= y <= 43:
                col = stn[3] if y == 42 else stn[4]  # Recessed carved panel
            else:
                col = stn[4] if x < 16 else stn[3]
            c.px(x, y, col)
    c.hline(7, 22, 41, stn[2])

    # Stepped plinth foot (y = 45) & crisp contact shadow (y = 46)
    for x in range(4, 28):
        c.px(x, 45, stn[0] if x in (4, 27) else (stn[3] if x < 18 else stn[2]))
    c.hline(4, 28, 46, kuro[0])

    # 2) Upright Steel Halberd on right (shaft x = 23..24, y = 2..39)
    # Turned oak shaft
    for y in range(13, 40):
        c.px(23, y, wood[5] if y % 6 != 0 else yel[4])  # Brass shaft bands
        c.px(24, y, dw[1])
    c.px(23, 39, yel[3])  # Brass butt-cap resting on plinth

    # Gleaming steel spear tip (y = 2..12)
    c.px(23, 2, stl[2])
    c.px(23, 3, wht[6])
    c.px(24, 3, stl[2])
    for y in range(4, 13):
        c.px(23, y, wht[6] if y <= 8 else cw[5])
        c.px(24, y, stl[3] if y <= 8 else stl[1])
    c.px(22, 6, cw[4])
    c.px(22, 7, stl[3])

    # Curved steel halberd axe-blade (x = 25..29, y = 7..15) + rear beak (x = 20..22, y = 9..11)
    axe_rows = {
        7: (26, 28),
        8: (25, 29),
        9: (25, 29),
        10: (25, 28),
        11: (25, 28),
        12: (25, 29),
        13: (25, 29),
        14: (26, 28),
        15: (27, 28),
    }
    for y, (ax0, ax1) in axe_rows.items():
        for x in range(ax0, ax1 + 1):
            if x == ax1:
                col = wht[6] if 8 <= y <= 13 else cw[5]  # Razor-sharp sunlit edge
            elif x == ax1 - 1:
                col = cw[4]
            elif y in (7, 15):
                col = stl[1]
            else:
                col = stl[3] if y < 12 else stl[2]
            c.px(x, y, col)
    # Rear armour-piercing fluke hook
    for fx, fy, fcol in ((22, 9, stl[3]), (21, 10, cw[5]), (22, 10, stl[4]), (20, 11, stl[2]), (21, 11, stl[1])):
        c.px(fx, fy, fcol)
    # Brass socket collar & crimson halberd tassel (y = 13..16)
    c.hline(22, 24, 13, yel[4])
    for tx, ty, tcol in ((22, 14, red[4]), (22, 15, red[3]), (21, 15, red[2]), (22, 16, mpl[1])):
        c.px(tx, ty, tcol)

    # 3) Crimson Plume & Visored Sallet/Armet Helmet (y = 3..15)
    plume_pts = [
        (11, 3, mpl[1]), (12, 3, red[4]), (13, 3, red[5]), (14, 3, red[4]), (15, 3, red[2]),
        (9, 4, mpl[1]), (10, 4, red[3]), (11, 4, red[5]), (12, 4, red[5]), (13, 4, red[4]), (14, 4, red[3]), (15, 4, mpl[2]),
        (8, 5, mpl[0]), (9, 5, red[3]), (10, 5, red[4]), (11, 5, red[3]), (12, 5, mpl[2]), (14, 5, yel[4]),
        (8, 6, red[2]), (9, 6, red[3]), (10, 6, mpl[2]),
        (7, 7, mpl[1]), (8, 7, red[2]), (9, 7, mpl[0]),
        (8, 8, mpl[0]),
    ]
    for px_x, px_y, col in plume_pts:
        c.px(px_x, px_y, col)

    # Polished steel helmet dome & pointed 3/4 visor (x = 10..19, y = 6..14)
    helm_rows = {
        6: (12, 17),
        7: (11, 18),
        8: (10, 18),
        9: (10, 19),
        10: (10, 19),
        11: (10, 20),  # Pointed visor prow jutting slightly right-front
        12: (10, 19),
        13: (11, 18),
        14: (11, 18),
    }
    for y, (hx0, hx1) in helm_rows.items():
        for x in range(hx0, hx1 + 1):
            if x in (hx0, hx1) or y == 6:
                col = stl[0]
            elif y == 10 and 12 <= x <= 18:
                col = kuro[0]  # Crisp dark visor ocularium eye-slit!
            elif y == 11 and 12 <= x <= 18:
                col = wht[6] if x <= 15 else cw[4]  # Sunlit upper ridge of lower visor bevel
            elif x <= 13 and y <= 9:
                col = wht[6] if (x == 12 and y in (7, 8)) else cw[5]
            elif x <= 15:
                col = stl[5] if y != 13 else stl[4]
            elif x <= 17:
                col = stl[3] if y != 12 else stl[2]
            else:
                col = stl[2]
            c.px(x, y, col)
    c.px(11, 11, yel[4])  # Brass visor pivot rivet

    # Articulated steel gorget collar (y = 15)
    c.px(10, 15, stl[0])
    c.hline(11, 14, 15, cw[4])
    c.hline(15, 17, 15, stl[3])
    c.px(18, 15, stl[0])

    # 4) Globose Breastplate, Articulated Pauldrons, Fauld & Crimson Velvet Skirt (y = 16..28)
    for y in range(16, 24):
        # Left pauldron (x = 7..10, y = 16..21)
        if y <= 21:
            c.px(7, y, stl[0])
            c.px(8, y, wht[6] if y in (17, 18) else cw[5])
            c.px(9, y, stl[5] if y != 19 else stl[2])  # Lame articulation line at y=19
            c.px(10, y, stl[3] if y != 21 else stl[0])

        # Central globose cuirass with bright medial ridge (x = 11..18)
        for x in range(11, 19):
            if x == 18 and y >= 22:
                col = stl[0]
            elif x in (13, 14):
                col = wht[6] if y <= 19 else cw[5]  # Bright polished vertical ridge
            elif x <= 12:
                col = cw[4] if y <= 20 else stl[4]
            elif x <= 16:
                col = stl[4] if y <= 19 else stl[3]
            else:
                col = stl[2]
            c.px(x, y, col)

        # Right pauldron & extended arm holding halberd (x = 19..22, y = 16..23)
        if y <= 21:
            c.px(19, y, stl[4] if y <= 18 else stl[2])
            c.px(20, y, stl[3] if y != 19 else stl[1])
            c.px(21, y, stl[2] if y <= 18 else stl[1])
            c.px(22, y, stl[0])

    # Gilded brass studs on breastplate & pauldrons
    for bx, by in ((9, 17), (12, 17), (17, 17), (20, 17)):
        c.px(bx, by, yel[4])

    # Left vambrace, couter & steel gauntlet resting on sword pommel at hip (x = 7..10, y = 22..29)
    for y in range(22, 28):
        c.px(7, y, stl[0])
        c.px(8, y, cw[4] if y != 24 else wht[6])
        c.px(9, y, stl[3])
        c.px(10, y, stl[0])
    # Belted knightly sword hilt & scabbard peeking at left hip (x = 7..10, y = 26..34)
    c.hline(7, 10, 26, yel[4])  # Brass crossguard
    c.px(8, 25, yel[5])         # Pommel
    for sy in range(27, 34):
        c.px(8, sy, mpl[1])
        c.px(9, sy, dw[1])
    c.px(8, 34, yel[4])         # Brass scabbard chape

    # Right forearm & steel gauntlet gripping halberd shaft at x = 20..24, y = 21..24
    for gx, gy, gcol in (
        (20, 22, stl[3]), (21, 22, cw[4]), (22, 22, cw[5]), (23, 22, cw[4]), (24, 22, stl[2]),
        (20, 23, stl[1]), (21, 23, stl[3]), (22, 23, stl[4]), (23, 23, stl[3]), (24, 23, stl[0]),
        (22, 24, stl[0]), (23, 24, stl[1]),
    ):
        c.px(gx, gy, gcol)

    # Articulated steel fauld, tassets & crimson-gold velvet arming skirt (y = 24..28)
    c.hline(11, 18, 24, yel[3])  # Gilded knightly belt
    c.px(14, 24, yel[5])         # Belt buckle
    for y in range(25, 29):
        for x in range(10, 20):
            if x in (10, 19):
                c.px(x, y, stl[0])
            elif x in (14, 15) and y >= 26:
                # Crimson velvet tabard skirt visible between tasset plates
                c.px(x, y, yel[4] if y == 28 else red[3])
            elif x < 14:
                c.px(x, y, cw[4] if y in (25, 27) else stl[4])
            else:
                c.px(x, y, stl[3] if y in (25, 27) else stl[2])

    # 5) Armored Legs: Cuisses, Poleyn Knee-Cops, Greaves & Sabatons (y = 29..39)
    for y in range(29, 39):
        # Left leg (x = 10..13)
        c.px(10, y, stl[0])
        if y in (32, 33):  # Winged poleyn knee-cop highlight
            c.px(11, y, wht[6])
            c.px(12, y, cw[5])
        else:
            c.px(11, y, cw[5] if y < 35 else cw[4])
            c.px(12, y, stl[4] if y < 35 else stl[3])
        c.px(13, y, stl[1])

        # Right leg (x = 16..19)
        c.px(16, y, stl[1])
        if y in (32, 33):
            c.px(17, y, wht[6] if y == 32 else cw[5])
            c.px(18, y, stl[4])
        else:
            c.px(17, y, cw[4] if y < 35 else stl[4])
            c.px(18, y, stl[2])
        c.px(19, y, stl[0])

    # Articulated steel sabatons planted solidly on plinth top (y = 38..39)
    for sx, scol in ((9, stl[0]), (10, cw[4]), (11, wht[6]), (12, stl[4]), (13, stl[1])):
        c.px(sx, 38, scol)
        c.px(sx, 39, stl[0] if sx in (9, 13) else stl[2])
    for sx, scol in ((16, stl[1]), (17, cw[4]), (18, stl[4]), (19, stl[3]), (20, stl[0])):
        c.px(sx, 38, scol)
        c.px(sx, 39, stl[0] if sx in (16, 20) else stl[1])

    return c


# ==============================================================================
# 7. wz-v2-in-talking-gargoyle.png (32x48, 2x3, transparent corners)
#    Headmaster's Spiral-Stair Stone Gargoyle Guardian Statue — carved weathered
#    grey stone winged griffin/gargoyle perched on a gothic octagonal pedestal
#    with glowing amber eyes.
# ==============================================================================
def make_talking_gargoyle(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(32, 48)
    stn = R["stone"]
    ibu = R["ibushi"]
    con = R["concrete"]
    moss = R["moss"]
    yel = R["yellow"]
    org = R["orange"]
    kuro = R["kuro"]

    # 1) Gothic Octagonal Stone Pedestal (y = 29..46, x = 5..26)
    # 3/4 Octagonal capital cornice top plane (y = 29..32)
    cap_spans = {29: (8, 23), 30: (6, 25), 31: (6, 25), 32: (7, 24)}
    for y, (x0, x1) in cap_spans.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 29:
                col = ibu[0] if x == x1 else ibu[1]
            elif y == 30:
                col = stn[6] if x < 16 else stn[5]  # Sunlit 3/4 octagonal top plane
            elif y == 31:
                col = stn[5] if x < 17 else ibu[4]
            else:
                col = ibu[2] if x < 17 else ibu[1]
            c.px(x, y, col)

    # Carved octagonal Gothic shaft with 3 visible angled facets (y = 33..42, x = 7..24)
    for y in range(33, 43):
        for x in range(7, 25):
            if x == 7:
                col = ibu[1]
            elif x == 24:
                col = ibu[0]
            elif 8 <= x <= 11:
                # Sunlit left angled facet with recessed lancet groove at x=9..10
                if x in (9, 10) and 35 <= y <= 40:
                    col = ibu[3] if y == 35 else stn[3]
                else:
                    col = stn[5] if x == 8 else stn[4]
            elif x == 12 or x == 19:
                # Facet arris ribs
                col = stn[5] if x == 12 else ibu[2]
            elif 13 <= x <= 18:
                # Front Gothic pointed trefoil niche (x = 14..17, y = 34..41)
                in_arch = (
                    (y == 34 and x in (15, 16))
                    or (35 <= y <= 41 and 14 <= x <= 17)
                )
                if in_arch:
                    col = ibu[1] if (x in (14, 15) and y <= 37) else ibu[0]
                    if x in (15, 16) and y == 38:
                        col = ibu[2]  # Carved stone mullion boss
                else:
                    col = stn[4] if y < 38 else ibu[4]
            else:
                # Shaded right angled facet (x = 20..23)
                if x in (21, 22) and 35 <= y <= 40:
                    col = ibu[1]
                else:
                    col = ibu[2]
            c.px(x, y, col)

    # Subtle weathered castle moss in pedestal joints
    for mx, my in ((8, 42), (9, 42), (13, 42), (20, 33)):
        c.px(mx, my, moss[2])

    # Stepped octagonal pedestal base (y = 43..45) & contact shadow (y = 46)
    for x in range(6, 26):
        c.px(x, 43, ibu[0] if x in (6, 25) else (stn[5] if x < 16 else ibu[3]))
    for x in range(5, 27):
        c.px(x, 44, ibu[0] if x in (5, 26) else (stn[4] if x < 16 else ibu[2]))
        c.px(x, 45, ibu[0] if x in (5, 26) else (ibu[2] if x < 16 else ibu[1]))
    c.hline(5, 27, 46, kuro[0])

    # 2) Raised Carved Stone Griffin/Gargoyle Wings (left x = 2..11, right x = 20..29, y = 3..23)
    # Left sunlit carved stone wing
    left_wing_spans = {
        3: (4, 6),
        4: (3, 7),
        5: (3, 8),
        6: (2, 9),
        7: (2, 10),
        8: (2, 10),
        9: (2, 11),
        10: (3, 11),
        11: (3, 11),
        12: (3, 11),
        13: (4, 11),
        14: (4, 11),
        15: (5, 11),
        16: (5, 11),
        17: (6, 10),
        18: (7, 10),
        19: (8, 10),
    }
    for y, (wx0, wx1) in left_wing_spans.items():
        for x in range(wx0, wx1 + 1):
            if x == wx0 or y == 3 or (x == wx1 and y <= 8):
                col = ibu[0]
            elif x == wx0 + 1 or (y == 4 and x <= 6):
                col = stn[6] if y <= 10 else stn[5]  # Sunlit carved wing bone leading edge
            elif (x + y) % 4 == 0:
                col = ibu[2]  # Carved feather/rib groove
            else:
                col = stn[4] if y <= 12 else ibu[4]
            c.px(x, y, col)

    # Right shaded carved stone wing (mirroring silhouette with 3/4 right-side shade)
    for y, (lx0, lx1) in left_wing_spans.items():
        rx0, rx1 = 31 - lx1, 31 - lx0
        for x in range(rx0, rx1 + 1):
            if x == rx1 or y == 3 or (x == rx0 and y <= 8):
                col = ibu[0]
            elif x == rx0 + 1 and y <= 11:
                col = stn[5] if y <= 7 else ibu[4]  # Upper inner wing bone catching top-left light
            elif (x - y) % 4 == 0:
                col = ibu[1]
            else:
                col = ibu[3] if y <= 11 else ibu[2]
            c.px(x, y, col)

    # 3) Perched Gargoyle/Griffin Body, Horned Head, Glowing Amber Eyes & Talons (y = 8..31)
    # Swept-back stone horns & pointed ears (y = 8..10)
    for hx, hy, hcol in (
        (11, 8, stn[5]), (12, 8, ibu[1]), (11, 9, stn[6]), (12, 9, stn[4]),
        (19, 8, ibu[1]), (20, 8, ibu[3]), (19, 9, ibu[3]), (20, 9, ibu[0]),
    ):
        c.px(hx, hy, hcol)

    # Fierce sculpted stone head (x = 11..20, y = 10..17)
    for y in range(10, 18):
        x0, x1 = (11, 20) if y <= 15 else (12, 19)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 10:
                col = ibu[0]
            elif y == 11:
                col = stn[6] if x <= 15 else ibu[4]  # Heavy furrowed stone brow
            elif y == 12:
                col = ibu[1] if x in (13, 14, 17, 18) else stn[4]  # Deep eye-socket shadow
            elif x <= 15:
                col = stn[5] if y <= 14 else ibu[4]
            else:
                col = ibu[3] if y <= 14 else ibu[2]
            c.px(x, y, col)

    # GLOWING AMBER EYES (y = 13, x = 13..14 and x = 17..18) + warm socket rim
    c.px(13, 13, yel[5])
    c.px(14, 13, org[4])
    c.px(17, 13, yel[5])
    c.px(18, 13, org[4])
    c.px(12, 13, org[2])
    c.px(19, 13, org[1])

    # Hooked stone griffin beak & open speaking gargoyle maw (x = 14..17, y = 14..17)
    c.px(15, 14, stn[6])
    c.px(16, 14, stn[5])
    c.px(15, 15, stn[6])
    c.px(16, 15, ibu[4])
    c.px(14, 16, kuro[0])  # Open speaking mouth cavity
    c.px(15, 16, org[3])   # Faint inner amber throat glint
    c.px(16, 16, kuro[0])
    c.px(17, 16, ibu[0])
    c.px(14, 17, stn[4])
    c.px(15, 17, stn[5])
    c.px(16, 17, ibu[3])

    # Muscular crouched stone chest, haunches & weathered moss (y = 18..29, x = 10..21)
    for y in range(18, 30):
        x0, x1 = (10, 21) if y >= 21 else (11, 20)
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                col = ibu[0]
            elif x in (14, 15, 16, 17) and 25 <= y <= 29:
                # Deep shadow under crouched belly between forelegs
                col = ibu[1] if y < 28 else stn[3]
            elif x <= 13:
                # Sunlit left shoulder & foreleg
                col = stn[5] if (x == 11 or y <= 21) else stn[4]
            elif x <= 17:
                # Carved feathered/ribbed stone breast
                col = stn[5] if (y % 2 == 0 and x <= 15) else ibu[3]
            else:
                # Shaded right haunch & foreleg
                col = ibu[3] if x == 18 else ibu[2]
            c.px(x, y, col)

    # Ancient moss touch on shoulder
    c.px(12, 19, moss[3])
    c.px(13, 19, moss[2])

    # Curved stone talons gripping front cornice of pedestal (y = 29..31)
    for tx in (10, 12, 18, 20):
        c.px(tx, 29, stn[6] if tx < 15 else ibu[4])
        c.px(tx, 30, stn[5] if tx < 15 else ibu[3])
        c.px(tx, 31, ibu[0])

    # Coiled stone gargoyle tail wrapping right side of pedestal capital (x = 22..26, y = 24..29)
    tail_pts = [
        (22, 26, ibu[3]), (23, 25, ibu[4]), (24, 24, stn[4]), (25, 24, ibu[2]),
        (25, 25, ibu[3]), (26, 26, ibu[0]), (25, 27, ibu[2]), (24, 28, ibu[3]),
        (23, 28, ibu[1]), (22, 27, ibu[0]),
    ]
    for tx, ty, tcol in tail_pts:
        c.px(tx, ty, tcol)

    return c


# ==============================================================================
# 8. wz-v2-in-trophy-case.png (48x48, 3x3, transparent outer top corners)
#    Illuminated Hogwarts Trophy Room Display Cabinet — tall carved dark-oak &
#    glass vitrine cabinet with 3 shelves gleaming with golden goblets, silver
#    house shields, crystal hourglasses, and medals.
# ==============================================================================
def make_trophy_case(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 48)
    dw = R["darkwood"]
    wood = R["wood"]
    ced = R["cedar"]
    gls = R["glass"]
    til = R["tile"]
    nav = R["navy"]
    yel = R["yellow"]
    org = R["orange"]
    wht = R["white"]
    cw = R["coolwhite"]
    stl = R["steel"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    teal = R["teal"]
    kuro = R["kuro"]

    # 1) Carved Gothic Pediment Crest & 3/4 Dark-Oak Cabinet Roof Top Plane (y = 1..11)
    #    Leaves outer top corners (y=0, and x=0..12 / x=35..47 on y=1..3, etc.) transparent!
    crest_spans = {
        1: (21, 25),
        2: (17, 29),
        3: (13, 33),
        4: (8, 38),
    }
    for y, (cx0, cx1) in crest_spans.items():
        for x in range(cx0, cx1 + 1):
            if x in (cx0, cx1) or y == 1:
                c.px(x, y, dw[0])
            elif 22 <= x <= 24 and y in (2, 3):
                c.px(x, y, yel[5] if x == 23 else yel[3])  # Gilded Gothic crest emblem
            else:
                c.px(x, y, wood[4] if x < 24 else dw[4])
    c.px(23, 0, TRANSPARENT)  # Keep row 0 completely clean/transparent

    # 3/4 Top plane of tall cabinet (y = 5..9, x = 4..43 sloping out to 2..45)
    for y in range(5, 10):
        x0 = max(2, 6 - (y - 5))
        x1 = min(44, 41 + (y - 5))
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 5:
                col = dw[0]
            elif y == 9:
                col = wood[6] if x < 26 else wood[5]  # Bright sunlit front roof cornice edge
            else:
                col = wood[4] if (x + y) % 5 != 0 else dw[5]
            c.px(x, y, col)

    # Molded dentil cornice & brass bead frieze (y = 10..11, x = 2..45)
    c.px(2, 10, dw[0])
    c.px(45, 10, dw[0])
    for x in range(3, 45):
        c.px(x, 10, yel[4] if (x % 3 == 1 and x < 42) else dw[3])
    c.hline(2, 45, 11, dw[1])
    c.px(2, 11, dw[0])
    c.px(45, 11, dw[0])

    # 2) Main Cabinet Body (y = 12..44, front x = 3..42, 3/4 right depth cheek x = 43..45)
    for y in range(12, 45):
        c.px(3, y, dw[0])
        c.px(4, y, wood[4] if y < 37 else dw[4])  # Left sunlit oak stile
        c.px(42, y, dw[2])                        # Right front oak stile
        # 3/4 right side panel depth (x = 43..45)
        c.px(43, y, dw[2] if y % 8 != 0 else dw[3])
        c.px(44, y, dw[1])
        c.px(45, y, dw[0])

    # 3) Illuminated Glass Vitrine Interior (x = 5..41, y = 12..36)
    #    3 bays separated by carved oak mullions at x = 17 and x = 30:
    #      Left Bay: x = 5..16 | Center Bay: x = 18..29 | Right Bay: x = 31..41
    for y in range(12, 37):
        for x in range(5, 42):
            if x in (17, 30):
                c.px(x, y, wood[3] if y < 25 else dw[4])
                continue
            # Warm top spotlight glow fading into deep velvet/glass vitrine blue
            local_y = (y - 12) % 8
            if local_y == 0:
                col = til[3] if x % 2 == 0 else gls[3]
            elif local_y <= 2:
                col = gls[2] if (x + y) % 4 != 0 else til[2]
            else:
                col = gls[1] if (x + y) % 3 != 0 else nav[1]
            c.px(x, y, col)

    # Warm overhead vitrine light cones at top of each bay (y = 12..13)
    for bx0, bx1 in ((8, 13), (21, 26), (34, 38)):
        for x in range(bx0, bx1 + 1):
            c.px(x, 12, yel[3] if x in (bx0 + 2, bx0 + 3) else gls[4])
            c.px(x, 13, gls[3])

    # Three polished oak & cedar display shelves at y = 19, y = 28, and y = 36
    for sy in (19, 28, 36):
        for x in range(5, 42):
            if x in (17, 30):
                c.px(x, sy, wood[4])
            else:
                c.px(x, sy, ced[5] if x % 5 in (1, 2) else wood[5])

    # 4) Gleaming Trophies, House Shields, Crystal Hourglasses & Medals!
    # --- SHELF 1 (sits on y = 19, items y = 13..18) ---
    # Left Bay (x=5..16): Golden Goblet (x=7..11) + Ruby Star Medal (x=13..15)
    goblet1 = [
        (7, 13, yel[5]), (8, 13, wht[6]), (9, 13, yel[5]), (10, 13, yel[4]), (11, 13, org[3]),
        (7, 14, yel[4]), (8, 14, yel[5]), (9, 14, yel[4]), (10, 14, org[4]), (11, 14, org[3]),
        (8, 15, yel[4]), (9, 15, org[4]), (10, 15, org[3]),
        (9, 16, yel[5]),
        (9, 17, org[3]),
        (8, 18, yel[5]), (9, 18, yel[4]), (10, 18, org[3]),
        # Ruby medal on stand
        (14, 15, red[3]), (13, 16, yel[5]), (14, 16, red[4]), (15, 16, yel[4]),
        (14, 17, yel[4]), (13, 18, dw[3]), (14, 18, yel[3]), (15, 18, dw[2]),
    ]
    for px_x, px_y, col in goblet1:
        c.px(px_x, px_y, col)

    # Center Bay (x=18..29): Grand Silver & Gold Championship Cup with handles (x=20..27, y=13..18)
    grand_cup = [
        (21, 13, wht[6]), (22, 13, wht[6]), (23, 13, cw[5]), (24, 13, yel[5]), (25, 13, cw[4]), (26, 13, stl[4]),
        (20, 14, yel[4]), (21, 14, wht[6]), (22, 14, cw[5]), (23, 14, cw[4]), (24, 14, stl[5]), (25, 14, stl[4]), (26, 14, stl[3]), (27, 14, org[3]),
        (20, 15, yel[5]), (22, 15, wht[6]), (23, 15, cw[5]), (24, 15, cw[4]), (25, 15, stl[3]), (27, 15, org[3]),
        (23, 16, cw[5]), (24, 16, stl[4]),
        (23, 17, yel[5]), (24, 17, org[4]),
        (21, 18, dw[3]), (22, 18, yel[5]), (23, 18, yel[4]), (24, 18, org[4]), (25, 18, org[3]), (26, 18, dw[2]),
    ]
    for px_x, px_y, col in grand_cup:
        c.px(px_x, px_y, col)

    # Right Bay (x=31..41): Crystal Emerald Hourglass in brass frame (x=34..38, y=13..18)
    hg_emerald = [
        (34, 13, yel[5]), (35, 13, yel[4]), (36, 13, yel[4]), (37, 13, org[3]), (38, 13, org[2]),
        (34, 14, org[3]), (35, 14, wht[6]), (36, 14, gls[6]), (37, 14, grn[4]), (38, 14, org[2]),
        (34, 15, org[3]), (36, 15, grn[5]), (38, 15, org[2]),
        (34, 16, org[3]), (36, 16, wht[6]), (38, 16, org[2]),
        (34, 17, org[3]), (35, 17, grn[5]), (36, 17, grn[4]), (37, 17, teal[3]), (38, 17, org[2]),
        (34, 18, yel[5]), (35, 18, yel[4]), (36, 18, yel[4]), (37, 18, org[3]), (38, 18, org[2]),
    ]
    for px_x, px_y, col in hg_emerald:
        c.px(px_x, px_y, col)

    # --- SHELF 2 (sits on y = 28, items y = 21..27) ---
    # Left Bay (x=5..16): Silver & Crimson House Shield (x=6..11, y=21..27) + Mini Gold Cup (x=13..15)
    for y in range(21, 28):
        sx0, sx1 = (6, 11) if y <= 24 else ((7, 10) if y <= 26 else (8, 9))
        for x in range(sx0, sx1 + 1):
            if x in (sx0, sx1) or y == 21:
                col = wht[6] if x <= 8 else stl[4]
            else:
                # Quartered crimson & gold heraldry
                q = ((x >= 9) ^ (y >= 24))
                col = red[4] if q else yel[4]
            c.px(x, y, col)
    for px_x, px_y, col in ((13, 24, yel[5]), (14, 24, yel[4]), (15, 24, org[3]), (14, 25, yel[4]), (14, 26, org[3]), (13, 27, yel[4]), (14, 27, org[3])):
        c.px(px_x, px_y, col)

    # Center Bay (x=18..29): Pair of Silver-Emerald & Gold-Sapphire House Shields (y=21..27)
    for y in range(21, 28):
        # Left shield (x=19..23): Silver & Emerald
        ax0, ax1 = (19, 23) if y <= 24 else ((20, 22) if y <= 26 else (21, 21))
        for x in range(ax0, ax1 + 1):
            if x in (ax0, ax1) or y == 21:
                c.px(x, y, wht[6] if x <= 21 else cw[4])
            else:
                c.px(x, y, grn[4] if x == 21 and y == 23 else grn[2])
        # Right shield (x=25..29): Gold & Cobalt
        bx0, bx1 = (25, 29) if y <= 24 else ((26, 28) if y <= 26 else (27, 27))
        for x in range(bx0, bx1 + 1):
            if x in (bx0, bx1) or y == 21:
                c.px(x, y, yel[5] if x <= 27 else org[3])
            else:
                c.px(x, y, blu[4] if x == 27 and y == 23 else blu[2])

    # Right Bay (x=31..41): Velvet Medal Cushion (x=32..36, y=22..27) + Silver Chalice (x=38..40)
    for y in range(23, 28):
        for x in range(32, 37):
            c.px(x, y, red[3] if (x + y) % 2 == 0 else red[2])
    # Gleaming gold & silver medals pinned to velvet stand
    for mx, my, mcol in ((33, 24, yel[5]), (35, 24, wht[6]), (34, 26, yel[4]), (33, 23, blu[4]), (35, 23, grn[4])):
        c.px(mx, my, mcol)
    for px_x, px_y, col in (
        (38, 22, wht[6]), (39, 22, cw[5]), (40, 22, stl[4]),
        (38, 23, cw[5]), (39, 23, cw[4]), (40, 23, stl[3]),
        (39, 24, cw[4]), (39, 25, stl[4]), (39, 26, cw[5]),
        (38, 27, cw[5]), (39, 27, stl[4]), (40, 27, stl[3]),
    ):
        c.px(px_x, px_y, col)

    # --- SHELF 3 (sits on y = 36, items y = 30..35) ---
    # Left Bay (x=5..16): Crystal Ruby Hourglass (x=6..10) + Silver Bowl (x=12..15)
    hg_ruby = [
        (6, 30, yel[5]), (7, 30, yel[4]), (8, 30, yel[4]), (9, 30, org[3]), (10, 30, org[2]),
        (6, 31, org[3]), (7, 31, wht[6]), (8, 31, gls[6]), (9, 31, red[4]), (10, 31, org[2]),
        (6, 32, org[3]), (8, 32, red[4]), (10, 32, org[2]),
        (6, 33, org[3]), (8, 33, wht[6]), (10, 33, org[2]),
        (6, 34, org[3]), (7, 34, red[5]), (8, 34, red[4]), (9, 34, red[3]), (10, 34, org[2]),
        (6, 35, yel[5]), (7, 35, yel[4]), (8, 35, yel[4]), (9, 35, org[3]), (10, 35, org[2]),
        # Silver trophy bowl
        (12, 33, wht[6]), (13, 33, cw[5]), (14, 33, cw[4]), (15, 33, stl[4]),
        (12, 34, cw[4]), (13, 34, stl[5]), (14, 34, stl[4]), (15, 34, stl[3]),
        (13, 35, cw[5]), (14, 35, stl[4]),
    ]
    for px_x, px_y, col in hg_ruby:
        c.px(px_x, px_y, col)

    # Center Bay (x=18..29): Ringed Quidditch Golden Sphere Trophy (x=21..26, y=29..35)
    quidditch_cup = [
        (23, 29, yel[5]), (24, 29, yel[4]),
        (22, 30, yel[5]), (23, 30, wht[6]), (24, 30, yel[4]), (25, 30, org[4]),
        (21, 31, yel[5]), (22, 31, yel[4]), (25, 31, org[4]), (26, 31, org[3]),
        (22, 32, yel[5]), (23, 32, yel[4]), (24, 32, org[4]), (25, 32, org[3]),
        (23, 33, yel[5]), (24, 33, org[3]),
        (22, 34, dw[3]), (23, 34, yel[4]), (24, 34, org[3]), (25, 34, dw[2]),
        (21, 35, dw[4]), (22, 35, dw[3]), (23, 35, yel[5]), (24, 35, yel[4]), (25, 35, dw[2]), (26, 35, dw[1]),
        # Flanking ribbon medals
        (19, 33, blu[4]), (19, 34, yel[5]), (19, 35, yel[4]),
        (28, 33, red[4]), (28, 34, wht[6]), (28, 35, cw[4]),
    ]
    for px_x, px_y, col in quidditch_cup:
        c.px(px_x, px_y, col)

    # Right Bay (x=31..41): Silver Shield Plaque (x=32..35) + Golden Goblet (x=37..40)
    right_s3 = [
        (32, 31, dw[4]), (33, 31, wht[6]), (34, 31, cw[4]), (35, 31, dw[3]),
        (32, 32, wht[6]), (33, 32, yel[5]), (34, 32, cw[5]), (35, 32, stl[4]),
        (32, 33, cw[5]), (33, 33, yel[4]), (34, 33, stl[4]), (35, 33, stl[3]),
        (33, 34, cw[4]), (34, 34, stl[3]),
        (33, 35, dw[3]), (34, 35, dw[2]),
        # Golden goblet
        (37, 31, yel[5]), (38, 31, wht[6]), (39, 31, yel[4]), (40, 31, org[3]),
        (37, 32, yel[4]), (38, 32, yel[5]), (39, 32, org[4]), (40, 32, org[3]),
        (38, 33, yel[4]), (39, 33, org[3]),
        (38, 34, yel[5]), (39, 34, org[3]),
        (37, 35, yel[5]), (38, 35, yel[4]), (39, 35, org[4]), (40, 35, org[3]),
    ]
    for px_x, px_y, col in right_s3:
        c.px(px_x, px_y, col)

    # Crisp diagonal specular glass highlights on front vitrine doors + brass handles
    for gx, gy in (
        (6, 14), (7, 15), (6, 22), (7, 23),
        (19, 14), (20, 15), (19, 29), (20, 30),
        (32, 14), (33, 15), (32, 21), (33, 22),
    ):
        c.px(gx, gy, gls[6])
    for hx in (16, 18, 29, 31):
        c.px(hx, 24, yel[5] if hx in (16, 29) else org[3])
        c.px(hx, 25, org[3])

    # 5) Lower Carved Dark-Oak Cabinet Base, 3 Drawers & Bracket Feet (y = 37..46)
    c.hline(4, 42, 37, wood[4])  # Waist rail molding
    for y in range(38, 44):
        for x in range(4, 42):
            if x in (4, 17, 30, 41):
                c.px(x, y, dw[3] if x != 41 else dw[2])
            else:
                c.px(x, y, dw[4])

    # Three recessed drawer fronts with brass pulls (x=6..15, 19..28, 32..39, y=39..42)
    for dx0, dx1 in ((6, 15), (19, 28), (32, 39)):
        c.hline(dx0, dx1, 39, dw[1])
        c.hline(dx0, dx1, 42, wood[3])
        c.vline(dx0, 39, 42, dw[1])
        c.vline(dx1, 39, 42, wood[3])
        mid_x = (dx0 + dx1) // 2
        c.px(mid_x, 40, yel[5])
        c.px(mid_x + 1, 40, yel[4])
        c.px(mid_x, 41, org[3])
        c.px(mid_x + 1, 41, org[2])

    # Bottom apron rail (y = 44) & sturdy carved bracket feet (y = 45..46)
    c.hline(3, 45, 44, dw[1])
    c.px(3, 44, dw[0])
    c.px(45, 44, dw[0])
    feet_ranges = [(3, 7), (16, 19), (29, 32), (40, 45)]
    for x in range(3, 46):
        in_foot = any(f0 <= x <= f1 for f0, f1 in feet_ranges)
        if in_foot:
            c.px(x, 45, dw[0] if x in (3, 45) else (dw[3] if x < 25 else dw[2]))
            c.px(x, 46, kuro[0])
        else:
            # Recessed toe-kick shadow under cabinet apron
            c.px(x, 45, kuro[0])

    return c


# ==============================================================================
# Batch Entrypoint & Strict Verification
# ==============================================================================
def main() -> int:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stage_tmp = tempfile.TemporaryDirectory()
    stage_dir = Path(stage_tmp.name)

    jobs: list[tuple[str, object, tuple[int, int], bool]] = [
        ("wz-v2-in-wall-greenhouse.png", make_wall_greenhouse, (16, 32), True),
        ("wz-v2-in-wall-sweetshop.png", make_wall_sweetshop, (16, 32), True),
        ("wz-v2-in-wall-dungeon.png", make_wall_dungeon, (16, 32), True),
        ("wz-v2-in-door-gothic.png", make_door_gothic, (16, 32), False),
        ("wz-v2-in-banners-four.png", make_banners_four, (64, 32), False),
        ("wz-v2-in-knight-armor.png", make_knight_armor, (32, 48), False),
        ("wz-v2-in-talking-gargoyle.png", make_talking_gargoyle, (32, 48), False),
        ("wz-v2-in-trophy-case.png", make_trophy_case, (48, 48), False),
    ]

    all_ok = True
    for filename, builder, (exp_w, exp_h), must_be_full_opaque in jobs:
        out_path = stage_dir / filename
        canvas = builder(ramps)  # type: ignore[operator]
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)

        extra_errs: list[str] = []
        if (rep.width, rep.height) != (exp_w, exp_h):
            extra_errs.append(f"expected {exp_w}x{exp_h}, got {rep.width}x{rep.height}")
        total_px = exp_w * exp_h
        if must_be_full_opaque and rep.opaque_pixels != total_px:
            extra_errs.append(f"expected opaque_pixels={total_px}, got {rep.opaque_pixels}")
        if not must_be_full_opaque and rep.opaque_pixels >= total_px:
            extra_errs.append(f"expected transparent outer pixels (<{total_px}), got {rep.opaque_pixels}")

        ok = rep.ok and not extra_errs
        all_errs = list(rep.errors) + extra_errs
        status = "PASS" if ok else f"FAIL ({'; '.join(all_errs)})"
        print(
            f"{filename:29s} | {rep.width:2d}x{rep.height:<2d} | "
            f"opaque={rep.opaque_pixels:4d}/{total_px:<4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} | sha256={rep.pixel_sha256} | {status}"
        )
        if not ok:
            all_ok = False

    if not all_ok:
        stage_tmp.cleanup()
        return 1

    for filename, _, _, _ in jobs:
        shutil.copy2(stage_dir / filename, OUT_DIR / filename)
    stage_tmp.cleanup()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
