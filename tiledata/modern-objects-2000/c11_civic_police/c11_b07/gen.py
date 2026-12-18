#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel-art generator for Modern Objects 2000:
Batch c11_b07 — 시의회·청사 회의·기자회견·대사관 10종

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Alpha: strict binary (0 or 255), zero #000000 pixels.
Perspective: Form-Class A/B/C physical-depth 3/4 orthographic projection.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in palette: {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] == 0:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                rgb = (col[0], col[1], col[2])
                assert rgb in ALLOWED_RGB and rgb != (0, 0, 0), f"Illegal RGB {rgb}"
                self.px[x, y] = (rgb[0], rgb[1], rgb[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
        hi_tl: tuple[int, int, int, int] | None = None,
        sh_br: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)
        if hi_tl and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.hline(x0 + 1, x1 - 1, y0 + 1, hi_tl)
            self.vline(x0 + 1, y0 + 1, y1 - 1, hi_tl)
        if sh_br and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.hline(x0 + 2, x1 - 1, y1 - 1, sh_br)
            self.vline(x1 - 1, y0 + 2, y1 - 1, sh_br)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None = None) -> None:
        sc = col or R["asphalt"][1]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.set(x, y, sc)


# ---------------------------------------------------------------------------
# 1. mo2k-c11-press-podium-mics (2x3 = 32x48, Class A)
# Official navy-and-wood government press briefing lectern clustered with
# 5 broadcast microphones and city crest
# ---------------------------------------------------------------------------
def build_press_podium_mics() -> Image.Image:
    c = Canvas(32, 48)
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]

    # Ground drop shadow (bottom-right offset)
    c.rect(6, 44, 29, 46, R["asphalt"][1])
    c.hline(7, 28, 45, R["asphalt"][0])

    # Stepped Walnut Base Plinth (x=4..27, y=40..45) - strictly vertical outer edges
    c.rect(4, 40, 27, 45, wd[3])
    c.hline(4, 27, 40, dw[1])
    c.hline(5, 26, 41, cd[5])  # 3/4 top step highlight
    c.hline(5, 26, 42, wd[5])  # 2px visible 3/4 step plane
    c.hline(5, 26, 43, wd[3])
    c.hline(5, 26, 44, wd[2])
    c.hline(4, 27, 45, dw[0])
    c.vline(4, 40, 45, dw[1])
    c.vline(27, 40, 45, dw[0])

    # Main Vertical Column (x=5..26, y=21..40) - strict vertical silhouette
    c.rect(5, 21, 26, 40, nv[2])
    c.vline(5, 21, 40, dw[1])
    c.vline(26, 21, 40, dw[0])

    # Left & Right Walnut Pilasters (x=6..8, x=23..25)
    for px0, is_left in [(6, True), (23, False)]:
        c.vline(px0, 22, 39, wd[5] if is_left else wd[4])
        c.vline(px0 + 1, 22, 39, wd[4] if is_left else wd[3])
        c.vline(px0 + 2, 22, 39, wd[2])
        # Brass capital & base accents
        c.hline(px0, px0 + 2, 23, yl[3])
        c.hline(px0, px0 + 2, 39, yl[2])

    # Navy Center Facade (x=9..22, y=23..39)
    c.rect(9, 23, 22, 39, nv[2])
    c.vline(9, 23, 39, nv[0])
    c.vline(22, 23, 39, nv[0])
    # Subtlelit top-left gradient & vertical fluting
    c.rect(10, 24, 15, 34, nv[3])
    for fx in (11, 14, 17, 20):
        c.vline(fx, 24, 38, nv[1])
    c.hline(9, 22, 39, nv[0])

    # Overhang Eave Shadow under top reading box (y=21..23)
    c.hline(5, 26, 21, dw[0])
    c.hline(6, 25, 22, nv[0])
    c.hline(9, 22, 23, nv[0])

    # Circular Gold & Royal-Blue Municipal City Crest (cx=15.5, cy=30)
    crest_ring = [
        (14, 26), (15, 26), (16, 26), (17, 26),
        (12, 27), (13, 27), (18, 27), (19, 27),
        (11, 28), (20, 28),
        (11, 29), (20, 29),
        (11, 30), (20, 30),
        (11, 31), (20, 31),
        (12, 32), (13, 32), (18, 32), (19, 32),
        (14, 33), (15, 33), (16, 33), (17, 33),
    ]
    c.rect(13, 27, 18, 32, bl[3])
    c.rect(12, 28, 19, 31, bl[3])
    c.rect(13, 28, 16, 30, bl[4])
    for rx, ry in crest_ring:
        col = yl[5] if (rx <= 15 and ry <= 29) else (yl[4] if ry <= 31 else yl[2])
        c.set(rx, ry, col)
    # Civic tower/star emblem inside crest
    c.vline(15, 28, 31, wh[6])
    c.vline(16, 28, 31, wh[5])
    c.hline(14, 17, 30, yl[5])
    c.set(14, 29, wh[6])
    c.set(17, 29, wh[5])

    # Brass "PRESS / CITY HALL" plaque bar below crest (y=35..37)
    c.rect(11, 35, 20, 37, yl[3])
    c.hline(11, 19, 35, yl[5])
    c.hline(12, 19, 36, yl[1])  # engraved text line
    c.set(14, 36, yl[4])
    c.set(17, 36, yl[4])
    c.hline(11, 20, 38, nv[0])

    # Class A Top Reading Box (x=3..28, y=11..20 -> 8px horizontal/slanted top deck + 2px front lip!)
    c.rect(3, 11, 28, 20, wd[4])
    c.hline(3, 28, 11, dw[1])
    c.vline(3, 11, 20, dw[1])
    c.vline(28, 11, 20, dw[0])
    # Top plane wood frame (y=12..18)
    c.hline(4, 27, 12, cd[5])
    c.vline(4, 12, 18, cd[5])
    c.vline(5, 12, 18, wd[5])
    c.vline(26, 12, 18, wd[4])
    c.vline(27, 12, 18, wd[3])
    # Recessed dark leather reading pad & twin white speech pages (x=6..25, y=13..17)
    c.rect(6, 13, 25, 17, dw[2])
    # Left speech sheet
    c.rect(7, 13, 15, 17, wh[6])
    c.hline(8, 13, 14, bl[3])   # official letterhead stripe
    c.hline(8, 14, 15, cw[2])
    c.hline(8, 12, 16, cw[2])
    # Right speech sheet
    c.rect(16, 13, 24, 17, wh[5])
    c.vline(16, 13, 17, cw[3])  # center page fold
    c.set(17, 14, R["red"][3])  # talking-point bullet
    c.hline(19, 23, 14, cw[2])
    c.hline(17, 22, 15, cw[2])
    c.hline(17, 21, 16, cw[2])
    # Gold fountain pen on right edge
    c.vline(25, 14, 16, yl[4])
    # Front book-stop ledge & Class A front lip (y=18..20)
    c.hline(4, 27, 18, cd[6])   # bright 1px front top edge
    c.hline(4, 27, 19, wd[4])   # front vertical thickness of lectern top
    c.hline(3, 28, 20, dw[1])   # bottom edge of upper box
    # Brass corner brackets on reading box
    c.rect(4, 18, 5, 19, yl[4])
    c.rect(26, 18, 27, 19, yl[3])

    # 5 Clustered Broadcast Microphones along upper deck (y=4..13)
    mics = [
        # (x_left, y_top, flag_hi, flag_mid, flag_sh, stem_x, stem_y1)
        (4,  6, R["red"][4],    R["red"][3],    R["red"][1],    6, 12),
        (9,  5, bl[4],          bl[3],          bl[1],          10, 12),
        (14, 4, yl[5],          yl[3],          yl[1],          15, 12),
        (19, 5, R["teal"][4],   R["teal"][3],   R["teal"][1],   20, 12),
        (24, 6, R["orange"][4], R["orange"][3], R["orange"][1], 25, 12),
    ]
    for mx, my, f_hi, f_mid, f_sh, sx, sy1 in mics:
        # Gooseneck stem anchoring into lectern top rail
        c.vline(sx, my + 4, sy1, st[3])
        c.set(sx, sy1, kr[1])  # rubber shock mount
        if sx < 15:
            c.set(sx + 1, sy1 - 1, st[4])
        elif sx > 16:
            c.set(sx - 1, sy1 - 1, st[2])
        # Foam windscreen head (3x2 rounded)
        c.rect(mx, my, mx + 2, my + 1, kr[2])
        c.set(mx, my, kr[4])      # foam highlight
        c.set(mx + 2, my + 1, kr[0])
        # Network logo cube flag (3x3)
        c.rect(mx, my + 2, mx + 2, my + 4, f_mid)
        c.set(mx, my + 2, f_hi)
        c.set(mx + 1, my + 3, wh[6])  # crisp TV channel letter pixel
        c.vline(mx + 2, my + 2, my + 4, f_sh)

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c11-press-backdrop-w (4x3 = 64x48, Class B)
# Crisp royal-blue official municipal press-conference step-and-repeat
# backdrop wall flanked by twin standing flags
# ---------------------------------------------------------------------------
def build_press_backdrop_w() -> Image.Image:
    c = Canvas(64, 48)
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]

    # Ground shadows under backdrop truss base & twin flag pedestals
    c.rect(13, 44, 53, 46, R["asphalt"][1])
    c.rect(3, 44, 12, 46, R["asphalt"][1])
    c.rect(53, 44, 62, 46, R["asphalt"][1])

    # --- Central Press-Conference Step-and-Repeat Backdrop (x=12..51) ---
    # Weighted steel base plate (Class B 3px top deck + 2px front edge: y=41..45)
    c.rect(12, 41, 51, 45, st[4])
    c.hline(12, 51, 41, st[2])
    c.hline(13, 50, 42, st[6])
    c.hline(13, 50, 43, st[4])
    c.hline(13, 50, 44, st[2])
    c.hline(12, 51, 45, kr[0])
    c.vline(12, 41, 45, st[1])
    c.vline(51, 41, 45, kr[0])
    # Forward stabilizer truss feet
    for fx in (15, 30, 45):
        c.rect(fx, 42, fx + 3, 45, st[5])
        c.hline(fx, fx + 3, 44, st[2])
        c.hline(fx, fx + 3, 45, kr[0])

    # Slim Aluminum Frame Uprights & Top Header Bar (Class B slim 3px top thickness: y=5..7)
    c.rect(13, 5, 50, 41, bl[2])
    c.hline(13, 50, 5, st[2])
    c.hline(14, 49, 6, st[6])   # top aluminum rail
    c.hline(14, 49, 7, st[4])   # front bevel of rail
    c.vline(13, 5, 41, st[2])
    c.vline(14, 7, 40, st[5])   # left brushed upright
    c.vline(49, 7, 40, st[3])   # right brushed upright
    c.vline(50, 5, 41, kr[0])

    # Royal-Blue Matte Media Banner Field (x=15..48, y=8..40)
    for y in range(8, 41):
        for x in range(15, 49):
            # Subtle studio top-spotlight illumination gradient
            dist_top = y - 8
            if dist_top == 0:
                col = nv[0]  # 1px header shadow
            elif dist_top < 9 and (x in range(17, 25) or x in range(28, 36) or x in range(39, 47)):
                col = bl[3]
            elif dist_top < 22:
                col = bl[2]
            else:
                col = nv[2] if (x + y) % 5 == 0 else bl[1]
            c.set(x, y, col)

    # Gold & White Official Header / Footer Rules
    c.hline(15, 48, 10, yl[4])
    c.hline(16, 47, 39, yl[3])

    # Step-and-Repeat Checkerboard Logos (4 rows x 5 columns across x=16..47, y=12..37)
    col_xs = [17, 23, 29, 35, 41]
    row_ys = [13, 19, 25, 31]
    for r_idx, ry in enumerate(row_ys):
        for c_idx, cx in enumerate(col_xs):
            if (r_idx + c_idx) % 2 == 0:
                # Official Gold Municipal Seal (4x4 circular crest)
                c.set(cx + 1, ry, yl[5])
                c.set(cx + 2, ry, yl[4])
                c.set(cx, ry + 1, yl[5])
                c.set(cx + 1, ry + 1, wh[6])
                c.set(cx + 2, ry + 1, bl[4])
                c.set(cx + 3, ry + 1, yl[3])
                c.set(cx, ry + 2, yl[4])
                c.set(cx + 1, ry + 2, bl[4])
                c.set(cx + 2, ry + 2, yl[5])
                c.set(cx + 3, ry + 2, yl[2])
                c.set(cx + 1, ry + 3, yl[3])
                c.set(cx + 2, ry + 3, yl[2])
            else:
                # Crisp White Civic Wordmark ("CITY / PRESS" micro-lockup 5x3)
                c.set(cx, ry + 1, yl[4])      # mini gold bullet seal
                c.hline(cx + 2, cx + 4, ry + 1, wh[6])
                c.hline(cx + 1, cx + 4, ry + 2, cw[4])

    # 3 Clip-on Studio Floodlights along top rail (x=19, 30, 41 at y=2..6)
    for lx in (19, 30, 41):
        c.rect(lx, 2, lx + 3, 4, kr[2])
        c.hline(lx, lx + 3, 2, kr[4])
        c.hline(lx + 1, lx + 2, 4, yl[5])  # warm LED lens bar
        c.set(lx + 1, 5, wh[6])
        c.set(lx + 2, 5, yl[4])

    # --- Twin Flanking Ceremonial Standing Flags ---
    def draw_standing_flag(pole_x: int, is_national: bool) -> None:
        # Elliptical 4px Domed Brass Pedestal Base (y=41..45)
        bx0 = pole_x - 3
        bx1 = pole_x + 4
        c.hline(bx0 + 1, bx1 - 1, 41, yl[4])
        c.hline(bx0, bx1, 42, yl[5])
        c.set(bx1, 42, yl[3])
        c.hline(bx0, bx1, 43, yl[3])
        c.set(bx0, 43, yl[4])
        c.hline(bx0, bx1, 44, yl[1])
        c.hline(bx0 + 1, bx1 - 1, 45, yl[0])

        # Vertical Brass Pole (y=5..41) & Spear/Ball Finial (y=2..5)
        c.vline(pole_x, 5, 41, yl[4])
        c.vline(pole_x + 1, 5, 41, yl[2])
        c.set(pole_x, 2, yl[5])
        c.rect(pole_x, 3, pole_x + 1, 4, yl[4])
        c.set(pole_x, 3, wh[6])

        # Draped Ceremonial Silk Banner (y=7..36)
        fx0 = pole_x - 3
        fx1 = pole_x + 4
        for fy in range(7, 37):
            # Taper gracefully near top & bottom drapes
            inset_l = 1 if (fy < 10 or fy > 34) else 0
            inset_r = 1 if (fy < 9 or fy > 35) else 0
            x_start = fx0 + inset_l
            x_end = fx1 - inset_r
            for fx in range(x_start, x_end + 1):
                # Gold fringe along outer edges & bottom hem
                if fx == x_start or fx == x_end or fy == 36:
                    c.set(fx, fy, yl[4] if (fx + fy) % 2 == 0 else yl[3])
                    continue
                fold = (fx - fx0) % 3
                if is_national:
                    # Crisp white ceremonial silk with red/blue center taegeuk/seal & dark corner bars
                    base = wh[6] if fold == 0 else (wh[5] if fold == 1 else cw[3])
                    c.set(fx, fy, base)
                else:
                    # Municipal royal-navy & blue silk
                    base = bl[3] if fold == 0 else (bl[2] if fold == 1 else nv[2])
                    c.set(fx, fy, base)

        if is_national:
            # Center crimson-and-blue emblem + corner dark bars
            c.rect(pole_x - 1, 18, pole_x + 2, 19, rd[3])
            c.set(pole_x - 1, 18, rd[4])
            c.rect(pole_x - 1, 20, pole_x + 2, 21, bl[3])
            for cy_mark in (13, 25):
                c.set(pole_x - 2, cy_mark, kr[2])
                c.set(pole_x + 3, cy_mark, kr[2])
        else:
            # Gleaming golden Municipal Emblem on right flag
            c.rect(pole_x - 1, 18, pole_x + 2, 21, yl[4])
            c.set(pole_x, 19, wh[6])
            c.set(pole_x + 1, 19, yl[5])
            c.hline(pole_x - 1, pole_x + 2, 23, wh[5])

        # Hanging golden tassel cord
        c.vline(pole_x + 2, 8, 16, yl[5])
        c.rect(pole_x + 2, 16, pole_x + 3, 17, yl[4])

    draw_standing_flag(6, is_national=True)
    draw_standing_flag(56, is_national=False)

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c11-council-desk-arc (4x2 = 64x32, Class A)
# Formal walnut city-council chamber desk row with 3 brass member nameplates,
# gooseneck microphones, and voting buttons
# ---------------------------------------------------------------------------
def build_council_desk_arc() -> Image.Image:
    c = Canvas(64, 32)
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    mp = R["maple"]
    md = R["midori"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]
    gr = R["green"]
    rd = R["red"]
    gl = R["glass"]

    # Ground drop shadow
    c.rect(4, 29, 62, 30, R["asphalt"][1])

    # 3 High-Back Burgundy Leather Council Chairs peeking behind desk (y=1..7)
    chair_xs = [7, 26, 45]
    for cx0 in chair_xs:
        cx1 = cx0 + 11
        # 3px 3/4 headrest top rail (wood + burgundy leather cushion)
        c.rect(cx0, 1, cx1, 7, mp[2])
        c.hline(cx0, cx1, 1, dw[1])
        c.hline(cx0 + 1, cx1 - 1, 2, wd[5])
        c.hline(cx0 + 1, cx1 - 1, 3, mp[4])  # leather top plane
        c.vline(cx0, 1, 7, dw[1])
        c.vline(cx1, 1, 7, dw[0])
        c.vline(cx0 + 1, 2, 7, wd[4])
        c.vline(cx1 - 1, 2, 7, wd[2])
        # Tufted leather front
        c.set(cx0 + 4, 5, mp[0])
        c.set(cx0 + 7, 5, mp[0])
        c.set(cx0 + 3, 4, mp[3])
        c.set(cx0 + 6, 4, mp[3])

    # Strict Rectangular Class A Chamber Desk (x=2..61, y=7..29)
    # 1) Thick 9px 3/4 Walnut Top Surface (y=7..15)
    c.rect(2, 7, 61, 15, wd[4])
    c.hline(2, 61, 7, dw[1])
    c.hline(3, 60, 8, cd[5])  # sunlit top rear bevel
    c.vline(2, 7, 29, dw[1])
    c.vline(61, 7, 29, dw[0])
    c.vline(3, 8, 15, cd[5])
    c.vline(60, 8, 15, wd[3])
    # Warm wood-grain variation on top surface
    for gx in range(5, 59, 7):
        c.hline(gx, min(58, gx + 4), 9, wd[5])
        c.hline(gx + 1, min(58, gx + 5), 14, wd[5])

    # 3 Councillor Desk Stations across top deck (x=5..20, x=24..39, x=43..58)
    station_xs = [5, 24, 43]
    for idx, sx0 in enumerate(station_xs):
        sx1 = sx0 + 15
        # Inlaid dark-green leather blotter pad (y=10..14)
        c.rect(sx0, 10, sx1, 14, md[1])
        c.hline(sx0, sx1, 10, dw[2])
        c.rect(sx0 + 1, 11, sx1 - 1, 14, md[2])

        # White resolution / agenda paper on left of pad
        c.rect(sx0 + 1, 10, sx0 + 6, 14, wh[6])
        c.hline(sx0 + 2, sx0 + 5, 11, R["blue"][3])
        c.hline(sx0 + 2, sx0 + 5, 12, cw[2])
        c.hline(sx0 + 2, sx0 + 4, 13, cw[2])

        # Electronic Roll-Call Voting Console (Yea=Green, Nay=Red, Abstain=Yellow)
        vx = sx0 + 8
        c.rect(vx, 11, vx + 4, 14, kr[1])
        c.hline(vx, vx + 4, 11, st[3])
        c.set(vx + 1, 13, gr[4])  # YES
        c.set(vx + 2, 13, yl[4])  # ABSTAIN
        c.set(vx + 3, 13, rd[3])  # NO

        # Water tumbler on right
        gx = sx1 - 1
        c.rect(gx - 1, 10, gx, 12, gl[5])
        c.set(gx - 1, 10, wh[6])
        c.set(gx, 12, gl[3])

        # Slender Gooseneck Microphone rising from upper desk edge (y=4..10)
        mx = sx0 + 7
        c.rect(mx, 9, mx + 1, 10, kr[1])     # weighted mic base
        c.vline(mx, 6, 8, st[5])             # gleaming neck
        c.set(mx + 1, 5, st[4])              # angled gooseneck tip
        c.rect(mx + 1, 4, mx + 2, 5, kr[1])  # mic capsule
        c.set(mx + 1, 5, rd[4] if idx == 1 else rd[3])  # live tally LED ring

    # 2) Class A Front Edge Bullnose + Overhang Eave Shadow (y=16..18)
    c.hline(3, 60, 16, cd[6])  # crisp 1px front lip highlight
    c.hline(3, 60, 17, wd[3])  # lower bevel of tabletop slab
    c.hline(3, 60, 18, dw[0])  # deep eave shadow

    # 3) Front Paneled Walnut Facade & 3 Brass Member Nameplates (y=19..29)
    c.rect(3, 19, 60, 28, wd[3])
    # 4 vertical pilasters dividing 3 bays
    for px in (3, 21, 41, 59):
        w_pil = 2 if px in (3, 59) else 3
        c.rect(px, 19, px + w_pil - 1, 28, wd[4])
        c.vline(px, 19, 28, wd[5])
        c.hline(px, px + w_pil - 1, 19, yl[3])  # brass trim collar

    # 3 Recessed Mahogany Bays with Gleaming Brass Nameplates
    bay_ranges = [(5, 20), (24, 40), (44, 58)]
    for bx0, bx1 in bay_ranges:
        c.rect(bx0, 19, bx1, 27, dw[3])
        c.hline(bx0, bx1, 19, dw[1])
        c.vline(bx0, 19, 27, dw[1])
        c.hline(bx0 + 1, bx1 - 1, 27, wd[4])

        # Brass Member Nameplate (centered in bay, y=21..24)
        mid = (bx0 + bx1) // 2
        nx0, nx1 = mid - 5, mid + 5
        c.rect(nx0, 21, nx1, 24, yl[3])
        c.hline(nx0, nx1 - 1, 21, yl[5])
        c.vline(nx0, 21, 23, yl[5])
        c.hline(nx0, nx1, 25, dw[1])  # plate drop shadow
        # Engraved councillor title & name pixels
        for tx in range(nx0 + 2, nx1 - 1):
            if tx != mid:
                c.set(tx, 22, yl[1])
        c.hline(nx0 + 3, nx1 - 3, 23, yl[2])

    # Recessed dark kick-plinth (y=28..29)
    c.hline(3, 60, 28, dw[1])
    c.hline(2, 61, 29, dw[0])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c11-mayor-desk-hall (3x2 = 48x32, Class A)
# Dignified municipal hall diplomatic reception table with two cream armchairs,
# tea service, and mini desk flags
# ---------------------------------------------------------------------------
def build_mayor_desk_hall() -> Image.Image:
    c = Canvas(48, 32)
    cr = R["cream"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    rd = R["red"]

    # Ground shadows under chairs & central diplomatic table
    c.rect(3, 27, 15, 29, R["asphalt"][1])
    c.rect(34, 27, 46, 29, R["asphalt"][1])
    c.rect(14, 28, 35, 30, R["asphalt"][1])

    # --- Two Plush Cream Diplomatic Club Armchairs (Front-3/4 Block Volume!) ---
    # Strictly front-3/4 orthographic (5px top backrest, 5px seat top, 3/4 armrests - NO side profile L-shape)
    def draw_club_armchair(x0: int, facing_right: bool) -> None:
        x1 = x0 + 12  # 13px wide (x=2..14 or x=33..45)
        # Backrest (y=4..14): 5px deep top plane (y=4..8) + front backrest cushion (y=9..14)
        c.rect(x0 + 1, 4, x1 - 1, 14, cr[4])
        c.hline(x0 + 1, x1 - 1, 4, cr[0])
        c.vline(x0 + 1, 4, 12, cr[0])
        c.vline(x1 - 1, 4, 12, cr[0])
        # 5px 3/4 backrest top surface (y=5..8)
        c.rect(x0 + 2, 5, x1 - 2, 8, cr[5])
        c.hline(x0 + 2, x1 - 3, 5, cr[6])
        c.hline(x0 + 2, x1 - 2, 8, cr[6])  # bright front crest of backrest
        # Front upholstered backrest face (y=9..14)
        c.rect(x0 + 2, 9, x1 - 2, 14, cr[3])
        c.rect(x0 + 3, 9, x1 - 4, 13, cr[4])
        c.set(x0 + 4, 11, cr[2])  # upholstery tuft
        c.set(x1 - 5, 11, cr[2])
        # Official navy & gold lumbar accent cushion
        px = x0 + 5 if facing_right else x0 + 4
        c.rect(px, 12, px + 3, 14, nv[3])
        c.hline(px, px + 3, 12, yl[4])

        # Seat Cushion (y=15..21): 5px 3/4 seat top (y=15..19) + 2px front cushion roll (y=20..21)
        c.rect(x0 + 3, 15, x1 - 3, 19, cr[5])
        c.hline(x0 + 3, x1 - 3, 15, cr[2])  # deep crease shadow at backrest base
        c.vline(x0 + 3, 15, 21, cr[2])      # inner armrest shadow crease left
        c.vline(x1 - 3, 15, 21, cr[2])      # inner armrest shadow crease right
        c.hline(x0 + 4, x1 - 4, 19, cr[6])  # seat front edge highlight
        c.rect(x0 + 3, 20, x1 - 3, 21, cr[3])
        c.hline(x0 + 3, x1 - 3, 21, cr[1])

        # Left & Right Padded 3/4 Armrests (x0..x0+2 and x1-2..x1, y=11..23)
        for ax0, is_left_arm in [(x0, True), (x1 - 2, False)]:
            ax1 = ax0 + 2
            c.rect(ax0, 11, ax1, 23, cr[3])
            c.hline(ax0, ax1, 11, cr[0])
            c.vline(ax0 if is_left_arm else ax1, 11, 23, cr[0])
            c.vline(ax1 if is_left_arm else ax0, 11, 21, cr[1])
            # 5px horizontal top arm plane (y=12..16)
            c.rect(ax0 + (1 if is_left_arm else 0), 12, ax1 - (0 if is_left_arm else 1), 16, cr[5])
            c.set(ax0 + 1, 12, cr[6])
            c.set(ax0 + 1, 16, cr[6])
            # Armrest front roll (y=17..23)
            c.set(ax0 + 1, 17, cr[4])
            c.vline(ax0 + 1, 18, 22, cr[3] if is_left_arm else cr[2])

        # Walnut Wood Base Skirt & Stub Legs (y=23..27)
        c.rect(x0 + 1, 23, x1 - 1, 24, wd[3])
        c.hline(x0 + 1, x1 - 1, 23, dw[2])
        c.hline(x0 + 2, x1 - 3, 24, wd[4])
        # Front walnut block legs (y=25..27) & rear legs offset 1px higher
        c.rect(x0 + 1, 25, x0 + 2, 27, wd[4])
        c.hline(x0 + 1, x0 + 2, 27, dw[0])
        c.rect(x1 - 2, 25, x1 - 1, 27, wd[3])
        c.hline(x1 - 2, x1 - 1, 27, dw[0])

    draw_club_armchair(2, facing_right=True)
    draw_club_armchair(33, facing_right=False)

    # --- Central Walnut Diplomatic Reception Table (x=13..34, y=13..29) ---
    # 7px deep rectangular polished tabletop (y=13..19)
    c.rect(13, 13, 34, 20, wd[4])
    c.hline(13, 34, 13, dw[1])
    c.vline(13, 13, 23, dw[1])
    c.vline(34, 13, 23, dw[0])
    # Mitered walnut outer border + warm cedar burl inlay
    c.hline(14, 33, 14, cd[5])
    c.vline(14, 14, 19, cd[5])
    c.vline(33, 14, 19, wd[3])
    c.rect(15, 15, 32, 18, cd[4])
    # Subtle glass/lacquer specular sheen on table inlay
    c.hline(16, 20, 15, cd[5])
    c.hline(15, 18, 16, cd[5])
    # Class A crisp 1px front lip + overhang shadow + carved apron (y=19..23)
    c.hline(14, 33, 19, cd[6])
    c.hline(14, 33, 20, wd[4])
    c.hline(14, 33, 21, dw[0])  # overhang eave shadow
    c.rect(14, 22, 33, 23, wd[3])
    c.hline(13, 34, 24, dw[1])
    # Brass diplomatic medallion on front apron
    c.rect(22, 22, 25, 23, yl[4])
    c.set(23, 22, yl[5])

    # Depth-offset Table Legs (rear legs darker/shorter y=25..27, front legs brighter/lower y=25..29)
    c.rect(16, 25, 17, 27, dw[2])
    c.rect(30, 25, 31, 27, dw[1])
    c.rect(14, 25, 15, 29, wd[4])
    c.vline(14, 25, 28, wd[5])
    c.hline(14, 15, 29, dw[0])
    c.rect(32, 25, 33, 29, wd[3])
    c.vline(32, 25, 28, wd[4])
    c.hline(32, 33, 29, dw[0])

    # --- Porcelain Tea Service on Silver Tray (y=14..18) ---
    c.rect(17, 16, 30, 18, cw[2])
    c.rect(18, 16, 29, 17, cw[4])
    c.hline(17, 29, 18, wd[2])  # tray shadow on tabletop
    # Center white porcelain teapot (x=22..25, y=14..17)
    c.rect(22, 15, 25, 17, wh[5])
    c.rect(23, 14, 24, 16, wh[6])
    c.set(23, 14, yl[4])  # gold lid finial
    c.set(21, 16, wh[6])  # spout
    c.set(26, 16, cw[3])  # handle
    # Left & Right Teacups on crisp saucers with warm amber tea
    for tx in (18, 28):
        c.hline(tx, tx + 1, 17, wh[5])
        c.set(tx, 16, R["orange"][3])
        c.set(tx + 1, 16, wh[6])

    # --- Mini Diplomatic Desk Flags at Rear Center of Table (y=5..14) ---
    # Golden circular flag stand base on table rear (x=22..25, y=13..14)
    c.rect(22, 13, 25, 14, yl[4])
    c.set(22, 13, yl[5])
    c.set(25, 14, yl[2])
    # Left gold mini pole & Royal-Blue Municipal Flag (x=17..22, y=6..12)
    c.vline(22, 6, 12, yl[4])
    c.vline(21, 10, 12, yl[1])
    c.set(22, 5, yl[5])
    c.rect(16, 6, 21, 9, bl[3])
    c.hline(16, 21, 6, bl[4])
    c.hline(16, 21, 9, bl[1])
    c.set(18, 7, yl[5])
    c.set(19, 7, wh[6])
    c.set(18, 8, wh[5])
    # Right gold mini pole & White-and-Crimson Guest Nation Flag (x=25..31, y=6..12)
    c.vline(25, 6, 12, yl[4])
    c.vline(26, 10, 12, yl[1])
    c.set(25, 5, yl[5])
    c.rect(26, 6, 31, 9, wh[6])
    c.hline(26, 31, 9, cw[3])
    c.rect(28, 7, 29, 8, rd[3])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c11-embassy-crest-pd (3x3 = 48x48, Class B)
# Secure marble-and-glass embassy visa window with document pass-through tray,
# passport stack, and crest seal
# ---------------------------------------------------------------------------
def build_embassy_crest_pd() -> Image.Image:
    c = Canvas(48, 48)
    sn = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    st = R["steel"]
    yl = R["yellow"]
    mp = R["maple"]
    rd = R["red"]
    wd = R["wood"]
    kr = R["kuro"]

    # Ground drop shadow
    c.rect(4, 45, 46, 46, R["asphalt"][1])

    # --- Class B Top Marble Entablature (6px deep 3/4 top slab: y=2..7) ---
    c.rect(3, 2, 44, 9, sn[5])
    c.hline(3, 44, 2, sn[1])
    c.vline(3, 2, 27, sn[1])
    c.vline(44, 2, 27, sn[0])
    # Marble top deck with subtle diagonal stone veining
    c.rect(4, 3, 43, 7, cr[5])
    c.hline(4, 43, 3, wh[6])
    for vx in (9, 19, 31, 38):
        c.set(vx, 4, sn[5])
        c.set(vx + 1, 5, sn[4])
        c.set(vx + 2, 6, sn[5])
    c.hline(4, 43, 8, wh[6])   # bright marble cornice front lip
    c.hline(4, 43, 9, sn[2])   # cornice under-shadow

    # Left & Right Marble Pilasters (x=3..7 and x=40..44, y=10..27)
    for px0, is_left in [(3, True), (40, False)]:
        px1 = px0 + 4
        c.rect(px0, 10, px1, 27, sn[5])
        c.vline(px0, 10, 27, sn[1])
        c.vline(px1, 10, 27, sn[1] if is_left else sn[0])
        c.vline(px0 + 1, 10, 27, wh[5] if is_left else sn[6])
        for my in (15, 21):
            c.hline(px0 + 1, px1 - 1, my, sn[3])  # ashlar stone block joints

    # Diplomatic Royal-Navy Header Fascia (x=8..39, y=10..15)
    c.rect(8, 10, 39, 15, nv[1])
    c.hline(8, 39, 10, nv[0])
    c.hline(8, 39, 15, yl[3])  # brass trim rule
    # Left window number "01" & Right green "VISA OPEN" indicator
    c.rect(10, 11, 13, 13, nv[2])
    c.set(11, 12, yl[5])
    c.set(12, 12, yl[4])
    c.rect(33, 11, 37, 13, kr[1])
    c.hline(34, 36, 12, R["green"][4])

    # Embossed Gold Embassy Coat-of-Arms Crest Seal (cx=23.5, cy=12, x=19..28, y=9..15)
    c.rect(20, 10, 27, 14, yl[3])
    c.hline(21, 26, 9, yl[5])   # crown top
    c.hline(19, 28, 11, yl[4])  # outstretched eagle wings
    c.hline(19, 28, 12, yl[3])
    c.set(19, 11, yl[5])
    c.set(20, 10, yl[5])
    # Quartered red/blue heraldic shield in center
    c.set(23, 11, rd[3])
    c.set(24, 11, bl[4])
    c.set(23, 12, bl[3])
    c.set(24, 12, rd[4])
    c.set(23, 9, wh[6])
    c.hline(22, 25, 15, yl[4])

    # --- Ballistic Security Glass Visa Window (x=8..39, y=16..27) ---
    # Slim 1px brushed-steel ballistic mullions (Class B slim glass frame!)
    c.rect(8, 16, 39, 27, st[3])
    c.hline(8, 39, 16, st[2])
    c.rect(9, 17, 38, 26, gl[3])
    # Interior consular office hint behind thick laminated glass
    c.rect(9, 17, 38, 19, gl[1])
    c.rect(10, 20, 16, 25, gl[2])
    c.rect(31, 20, 37, 25, gl[2])
    # Warm consular desk lamp glow inside booth
    c.rect(32, 20, 34, 22, yl[4])
    c.set(33, 21, yl[5])
    # Crisp diagonal ballistic glass specular reflections
    for d in range(7):
        c.set(11 + d, 24 - d, gl[5])
        c.set(12 + d, 24 - d, gl[6])
        if d < 5:
            c.set(29 + d, 25 - d, gl[5])
    # Vertical slim mullions dividing center pane & side panes
    c.vline(16, 17, 26, st[4])
    c.vline(31, 17, 26, st[4])

    # Circular Stainless Speak-Through Acoustic Grille (cx=23.5, cy=21)
    c.rect(21, 19, 26, 23, st[4])
    c.hline(22, 25, 18, st[5])
    c.hline(22, 25, 24, st[2])
    c.vline(20, 20, 22, st[5])
    c.vline(27, 20, 22, st[2])
    for gy in (19, 21, 23):
        c.hline(22, 25, gy, st[1])  # louver slots
    c.hline(22, 25, 20, st[6])

    # Pass-through aperture slot at bottom of glass (x=18..29, y=26..27)
    c.rect(18, 26, 29, 27, kr[0])
    c.hline(18, 29, 25, st[5])

    # --- Thick Class B Polished Marble Counter Deck (x=2..45, y=28..35 -> 7px top plane!) ---
    c.rect(2, 28, 45, 35, sn[5])
    c.hline(2, 45, 28, sn[2])
    c.vline(2, 28, 35, sn[1])
    c.vline(45, 28, 35, sn[0])
    c.rect(3, 29, 44, 33, wh[5])
    c.hline(3, 44, 29, wh[6])

    # 1) Recessed Stainless Document Pass-Through Deal Tray (x=18..29, y=29..33)
    c.rect(18, 29, 29, 33, st[2])
    c.hline(18, 29, 29, st[1])
    c.rect(19, 30, 28, 32, st[3])
    c.hline(19, 28, 33, st[5])
    # Stamped white visa document sliding through tray
    c.rect(21, 30, 26, 32, wh[6])
    c.set(25, 31, rd[3])  # red visa approval seal
    c.hline(22, 24, 31, cw[2])

    # 2) Stacked Diplomatic & Citizen Passports on left counter (x=7..14, y=28..33)
    # Lower burgundy passport
    c.rect(8, 30, 14, 33, mp[2])
    c.hline(9, 14, 33, wh[5])  # page block
    # Upper royal-navy passport with gold crest
    c.rect(7, 28, 13, 31, nv[2])
    c.hline(7, 12, 28, nv[3])
    c.hline(8, 13, 32, wh[6])  # crisp white passport pages
    c.set(13, 29, wh[5])
    c.set(13, 30, wh[5])
    c.rect(9, 29, 10, 30, yl[4])  # gold passport cover seal
    c.set(9, 29, yl[5])

    # 3) Consular Visa Rubber Stamp & Ink Pad on right counter (x=33..40, y=29..33)
    c.rect(33, 31, 37, 33, kr[2])
    c.hline(34, 36, 32, rd[3])  # open red stamp pad
    c.rect(38, 30, 40, 32, st[4])
    c.rect(38, 28, 40, 29, wd[4])  # wooden stamp knob
    c.set(38, 28, wd[6])

    # Front Marble Bullnose & Overhang Eave Shadow (y=34..36)
    c.hline(3, 44, 34, wh[6])
    c.hline(3, 44, 35, sn[4])
    c.hline(3, 44, 36, sn[1])

    # --- Lower Fluted Marble Counter Facade (x=3..44, y=37..45) ---
    c.rect(3, 37, 44, 43, sn[5])
    c.vline(3, 36, 45, sn[1])
    c.vline(44, 36, 45, sn[0])
    # 3 architectural marble panels with brass inlay
    for bx0, bx1 in [(5, 15), (18, 29), (32, 42)]:
        c.box(bx0, 37, bx1, 42, cr[5], sn[3], hi_tl=wh[6], sh_br=sn[4])
    c.hline(19, 28, 39, yl[4])  # center brass accent bar
    # Dark stone kick-plinth (y=44..45)
    c.hline(4, 43, 44, R["pavement"][1])
    c.hline(3, 44, 45, R["ink"][0])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c11-security-xray-cv (4x2 = 64x32, Class B)
# Civic building security baggage X-ray tunnel with dark lead curtains,
# conveyor rollers, and glowing orange-blue scan monitor
# ---------------------------------------------------------------------------
def build_security_xray_cv() -> Image.Image:
    c = Canvas(64, 32)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    kr = R["kuro"]
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    gr = R["green"]
    wd = R["wood"]

    # Ground drop shadow
    c.rect(4, 29, 62, 30, R["asphalt"][1])

    # --- Left Entry & Right Exit Roller Conveyor Tables (x=2..20, x=41..61, y=14..29) ---
    # 6px deep 3/4 conveyor & roller bed (y=14..19)
    c.rect(2, 14, 61, 20, st[3])
    c.hline(2, 61, 14, st[1])
    c.vline(2, 14, 29, st[1])
    c.vline(61, 14, 29, kr[0])
    c.hline(3, 19, 15, st[5])   # rear guide rail left
    c.hline(42, 60, 15, st[5])  # rear guide rail right

    # Cylindrical steel rollers on entry & exit beds (y=16..18)
    for rx in range(4, 19, 2):
        c.vline(rx, 16, 18, st[6])
        c.set(rx, 16, wh[6])
        c.vline(rx + 1, 16, 18, kr[2])
    for rx in range(43, 60, 2):
        c.vline(rx, 16, 18, st[6])
        c.set(rx, 16, wh[6])
        c.vline(rx + 1, 16, 18, kr[2])

    # Front steel guide rail (y=19..20)
    c.hline(3, 19, 19, cw[5])
    c.hline(42, 60, 19, cw[5])
    c.hline(3, 19, 20, st[3])
    c.hline(42, 60, 20, st[3])

    # Conveyor side aprons & support legs (y=21..29)
    c.hline(3, 19, 21, st[1])
    c.hline(42, 60, 21, st[1])
    c.rect(3, 22, 19, 23, st[4])
    c.rect(42, 22, 60, 23, st[4])
    # Open under-space with rear legs & front steel legs
    for lx in (3, 15, 46, 58):
        c.rect(lx, 24, lx + 2, 29, st[3])
        c.vline(lx, 24, 28, st[5])
        c.hline(lx, lx + 2, 29, kr[0])
    # Rear depth-offset legs
    for rlx in (6, 55):
        c.rect(rlx, 24, rlx + 1, 27, st[1])

    # Left Entry Security Plastic Tray + Leather Briefcase (x=5..15, y=11..18)
    c.rect(5, 13, 15, 18, bl[2])
    c.hline(5, 15, 13, bl[4])
    c.hline(6, 14, 17, bl[4])
    # Brown leather briefcase lying in 3/4 inside the blue tray
    c.rect(7, 11, 13, 16, wd[4])
    c.hline(7, 13, 11, wd[1])
    c.rect(8, 12, 12, 14, wd[5])  # briefcase 3/4 top face
    c.hline(8, 12, 15, wd[3])
    c.set(9, 15, yl[4])           # twin brass latches
    c.set(11, 15, yl[4])

    # Right Exit Grey Tray + Navy Commuter Backpack/Laptop Bag (x=46..56, y=11..18)
    c.rect(46, 13, 56, 18, cw[2])
    c.hline(46, 56, 13, cw[4])
    c.hline(47, 55, 17, cw[4])
    c.rect(48, 11, 54, 16, nv[2])
    c.rect(49, 12, 53, 14, nv[3])
    c.set(51, 13, st[5])

    # --- Dark Lead-Rubber Strip Curtains at Left & Right Tunnel Mouths ---
    # Wide 5-strip slitted dark lead curtains overhanging entry & exit apertures (x=16..20, x=41..45)
    for mx0, is_entry in [(16, True), (41, False)]:
        # Dark tunnel mouth header frame
        c.rect(mx0, 9, mx0 + 4, 11, st[2])
        c.hline(mx0, mx0 + 4, 9, st[4])
        # Alternating vertical dark lead-rubber strips with staggered bottom tips over rollers
        for s_i in range(5):
            sx = mx0 + s_i
            y_bot = 18 if s_i % 2 == 0 else 19
            strip_col = kr[2] if s_i % 2 == 0 else kr[0]
            c.vline(sx, 11, y_bot, strip_col)
            c.set(sx, 11, kr[3] if s_i % 2 == 0 else kr[1])
        if is_entry:
            # Corner of second bag peeking right into the lead strips!
            c.rect(15, 14, 17, 17, og[3])
            c.hline(15, 17, 14, og[4])

    # --- Central Lead-Shielded X-Ray Tunnel Housing (x=20..41, y=5..29) ---
    # Class B 7px deep Top Roof Plane (y=5..11)
    c.rect(20, 5, 41, 29, cw[3])
    c.hline(20, 41, 5, st[2])
    c.vline(20, 5, 29, st[1])
    c.vline(41, 5, 29, kr[0])
    c.rect(21, 6, 40, 11, cw[4])
    c.hline(21, 39, 6, cw[5])
    c.vline(21, 6, 11, cw[5])
    c.vline(29, 6, 11, st[3])  # roof service panel seam
    # Yellow/dark hazard caution strip & inspection vent along left roof deck
    for hx in range(22, 28):
        c.set(hx, 10, yl[4] if hx % 2 == 0 else kr[1])
    c.rect(23, 7, 27, 8, st[4])

    # Status Beacon Tower on top-left corner (x=22..23, y=2..6)
    c.rect(22, 2, 23, 3, rd[4])
    c.set(22, 2, wh[6])
    c.rect(22, 4, 23, 5, gr[4])
    c.hline(22, 23, 6, st[2])

    # Class B Slim Operator Dual-Energy X-Ray Monitor (x=29..41, y=1..9 -> 1px slim top bezel!)
    c.rect(31, 9, 34, 10, st[2])  # short monitor neck stand on tunnel roof
    c.rect(28, 1, 41, 9, kr[1])
    c.hline(28, 41, 1, kr[3])     # slim 1px LCD top edge (NOT a 5px CRT block!)
    c.vline(28, 1, 9, kr[2])
    # Dark X-ray viewport (x=29..40, y=2..8) showing glowing orange-and-blue baggage scan!
    c.rect(29, 2, 40, 8, nv[0])
    # False-color X-ray bag silhouette: glowing orange organic suitcase + vivid blue dense laptop/keys!
    c.rect(31, 3, 38, 7, og[2])
    c.hline(32, 37, 3, og[4])
    c.hline(32, 37, 7, og[3])
    c.vline(31, 4, 6, og[4])
    c.vline(38, 4, 6, og[3])
    c.hline(33, 36, 2, og[3])     # suitcase handle in scan
    # Dense blue/cyan metal laptop & bottle inside scanned bag
    c.rect(33, 4, 36, 6, bl[4])
    c.set(34, 4, R["glass"][6])
    c.set(35, 5, bl[5])
    c.set(32, 6, og[5])
    c.set(39, 3, gr[4])           # "SCAN OK" status pixel

    # Tunnel Front Facade & Lower Cabinet (y=12..29)
    c.hline(21, 40, 12, wh[6])    # crisp front roof edge
    c.rect(21, 13, 40, 17, cw[3])
    c.vline(21, 13, 28, cw[5])
    # Official civic navy accent band (y=18..20)
    c.rect(21, 18, 40, 20, nv[2])
    c.hline(21, 40, 18, bl[3])
    # Yellow radiation warning badge (x=23..26, y=14..16)
    c.rect(23, 14, 26, 16, yl[4])
    c.set(24, 14, kr[1])
    c.set(25, 16, kr[1])
    c.set(24, 15, yl[5])
    # Red emergency E-Stop button on yellow collar (x=36..38, y=14..16)
    c.rect(36, 14, 38, 16, yl[4])
    c.set(37, 15, rd[3])
    # Lower steel electronics cabinet doors & louvers (y=21..28)
    c.rect(21, 21, 40, 28, cw[2])
    c.box(22, 22, 30, 27, cw[3], st[3], hi_tl=cw[4])
    c.box(31, 22, 39, 27, cw[3], st[3], hi_tl=cw[4])
    for vy in (24, 26):
        c.hline(24, 28, vy, st[2])
        c.hline(33, 37, vy, st[2])
    c.hline(20, 41, 29, kr[0])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c11-archive-scroll-cb (3x3 = 48x48, Class A)
# High-density municipal records steel rolling archive shelf packed with
# dated ledger binders and rolled cadastral maps
# ---------------------------------------------------------------------------
def build_archive_scroll_cb() -> Image.Image:
    c = Canvas(48, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    tl = R["tile"]
    kr = R["kuro"]
    wh = R["white"]
    cr = R["cream"]
    nv = R["navy"]
    bl = R["blue"]
    mp = R["maple"]
    md = R["midori"]
    wd = R["wood"]
    yl = R["yellow"]
    rd = R["red"]
    sn = R["stone"]

    # Ground shadow & Steel Rolling Track Platform (x=2..45, y=43..46)
    c.rect(4, 45, 46, 47, R["asphalt"][1])
    c.rect(2, 43, 45, 45, R["asphalt"][2])
    c.hline(2, 45, 43, st[4])   # rear steel rail track
    c.hline(2, 45, 45, st[5])   # front gleaming steel rail track
    c.hline(2, 45, 46, kr[0])
    # Flanged steel rolling wheels under shelf carriage
    for wx in (5, 12, 28, 41):
        c.rect(wx, 43, wx + 2, 45, st[6])
        c.set(wx + 1, 44, kr[1])

    # --- Strict Rectangular Class A Steel Rolling Archive Unit (x=3..44, y=2..43) ---
    c.rect(3, 2, 44, 43, st[3])
    c.hline(3, 44, 2, st[1])
    c.vline(3, 2, 43, st[1])
    c.vline(44, 2, 43, kr[0])

    # 1) Class A 7px deep Flat Steel Cabinet Roof (y=2..8) + front lip (y=9) + eave shadow (y=10)
    c.rect(4, 3, 43, 8, cw[3])
    c.hline(4, 43, 3, cw[5])
    c.vline(4, 3, 8, cw[5])
    # Structural seam between front end-column (x=4..13) and open shelf bay (x=14..43)
    c.vline(13, 3, 42, st[2])
    c.vline(14, 3, 9, cw[5])
    c.vline(29, 3, 8, cw[2])
    c.hline(4, 43, 9, cw[5])   # bright 1px front roof edge
    c.hline(4, 13, 10, tl[1])  # eave shadow on left end panel

    # 2) Left Solid Steel Rolling End-Panel with 3-Spoke Rotary Crank Wheel (x=4..13, y=11..42)
    c.rect(4, 11, 12, 42, tl[3])
    c.vline(4, 11, 42, tl[5])
    c.vline(12, 11, 42, tl[2])
    # Brass/white aisle range index card frame ("A-12 / LAND")
    c.rect(5, 13, 11, 17, yl[3])
    c.rect(6, 14, 10, 16, wh[6])
    c.hline(7, 9, 14, bl[3])
    c.hline(7, 9, 15, nv[2])

    # 3-Spoke Mechanical Rotary Hand-Crank Wheel (cx=8, cy=27)
    wheel_ring = [
        (7, 23), (8, 23), (9, 23),
        (5, 24), (6, 24), (10, 24), (11, 24),
        (5, 25), (11, 25),
        (5, 26), (11, 26),
        (5, 27), (11, 27),
        (5, 28), (6, 28), (10, 28), (11, 28),
        (7, 29), (8, 29), (9, 29),
    ]
    # Subtle drop shadow of wheel on panel
    for rx, ry in wheel_ring:
        c.set(rx + 1, ry + 1, tl[1])
    for rx, ry in wheel_ring:
        c.set(rx, ry, st[5] if (rx <= 8 and ry <= 26) else kr[1])
    # 3 spokes + central brass hub + protruding crank handle knob
    c.vline(8, 24, 26, st[5])
    c.set(6, 27, st[4])
    c.set(7, 27, st[5])
    c.set(9, 27, st[4])
    c.set(10, 27, st[4])
    c.set(8, 26, yl[4])   # brass hub
    c.set(8, 23, kr[0])   # top handle knob
    c.set(5, 28, kr[0])   # lower-left handle knob
    c.set(11, 28, kr[0])  # lower-right handle knob

    # Safety lock indicator & lower vents on end panel
    c.rect(7, 33, 9, 34, st[2])
    c.set(8, 33, rd[3])
    for vy in (37, 39, 41):
        c.hline(6, 10, vy, tl[1])

    # 3) Right Open High-Density Archive Shelving (x=14..43, y=10..42)
    c.rect(14, 10, 43, 42, kr[0])  # deep dark interior cabinet recess
    c.vline(43, 10, 42, st[4])     # right outer steel wall edge
    c.vline(28, 10, 41, st[3])     # center vertical steel divider

    # Horizontal steel shelf ledges
    for sy in (20, 31, 41):
        c.hline(14, 43, sy, cw[4])
        c.hline(14, 43, sy + 1, st[2])
        # Tiny white shelf bay barcode tags
        c.hline(20, 22, sy, wh[6])
        c.hline(35, 37, sy, wh[6])

    # --- Tier 1 (y=12..19): Packed Dated Municipal Ledger Binders ---
    binder_specs = [
        (15, nv, 12), (17, nv, 12), (19, mp, 13), (21, mp, 12), (23, bl, 12), (25, md, 13),
        (29, md, 12), (31, nv, 12), (33, wd, 13), (35, wd, 12), (37, mp, 12), (39, bl, 12), (41, nv, 13),
    ]
    for bx, ramp, y_top in binder_specs:
        c.vline(bx, y_top, 19, ramp[4])
        c.vline(bx + 1, y_top, 19, ramp[2])
        # Crisp white dated spine label + finger pull dot
        c.hline(bx, bx + 1, y_top + 2, wh[6])
        c.hline(bx, bx + 1, y_top + 3, cw[4])
        c.set(bx, 18, st[5])

    # --- Tier 2 (y=22..30): Cubbyholes Packed with Rolled Cadastral Maps & Scrolls ---
    # Draw cubby grid dividers & rounded cylindrical scroll tubes (beveled corners + protruding rolls!)
    scroll_cols_left = [15, 19, 23]
    scroll_cols_right = [30, 34, 38]
    for gx in (18, 22, 26, 33, 37, 41):
        c.vline(gx, 22, 30, st[1])
    c.hline(15, 27, 26, st[1])
    c.hline(29, 42, 26, st[1])

    scroll_rows = [23, 27]
    for r_i, sy in enumerate(scroll_rows):
        for c_i, sx in enumerate(scroll_cols_left + scroll_cols_right):
            paper = cr if (r_i + c_i) % 2 == 0 else wh
            # Round cylindrical scroll cross-section (softened corners so it reads round, not square!)
            c.rect(sx, sy, sx + 2, sy + 2, paper[5])
            c.set(sx, sy, st[2])             # rounded top-left cubby corner
            c.set(sx + 2, sy, st[1])         # rounded top-right cubby corner
            c.set(sx + 2, sy + 2, kr[0])     # rounded bottom-right shadow
            c.set(sx, sy + 1, paper[6])      # bright cylindrical scroll lip
            c.set(sx + 1, sy, paper[6])      # bright top scroll lip
            c.set(sx + 1, sy + 1, wd[2])     # spiral map core!
            # Protruding map scroll barrels with crimson/blue ribbon ties on select cubbies
            if (r_i == 0 and c_i in (1, 4)) or (r_i == 1 and c_i == 2):
                c.set(sx, sy, paper[5])
                c.set(sx, sy + 2, rd[3] if c_i % 2 == 1 else bl[3])  # ribbon band around protruding tube!

    # --- Tier 3 (y=33..40): Archival Acid-Free Deed & Blueprint Boxes ---
    boxes = [
        (15, 20, sn),
        (22, 27, tl),
        (30, 35, sn),
        (37, 42, tl),
    ]
    for x0, x1, ramp in boxes:
        c.rect(x0, 34, x1, 40, ramp[5])
        c.hline(x0, x1, 34, ramp[6])  # box lid top edge
        c.hline(x0, x1, 35, ramp[3])  # clamshell lid overhang line
        c.vline(x1, 34, 40, ramp[3])
        # White archival index label & brass pull ring
        c.rect(x0 + 1, 37, x1 - 1, 38, wh[6])
        c.set((x0 + x1) // 2, 39, yl[4])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c11-city-diorama-case (4x2 = 64x32, Class A)
# Illuminated glass civic exhibition table showcasing a miniature
# urban-planning model with tiny buildings, roads, and river
# ---------------------------------------------------------------------------
def build_city_diorama_case() -> Image.Image:
    c = Canvas(64, 32)
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    nv = R["navy"]
    bl = R["blue"]
    wd = R["wood"]
    dw = R["darkwood"]
    yl = R["yellow"]
    lw = R["lawn"]
    gr = R["green"]
    ap = R["asphalt"]
    bk = R["brick"]

    # Ground drop shadow
    c.rect(4, 29, 62, 30, ap[1])

    # --- Strict Rectangular Class A Museum Vitrine Table (x=2..61, y=3..29) ---
    # 1) Lower Royal-Navy & Walnut Exhibition Pedestal Base (x=2..61, y=19..29)
    c.rect(2, 19, 61, 29, wd[3])
    c.vline(2, 19, 29, dw[1])
    c.vline(61, 19, 29, dw[0])
    # Warm museum LED strip & brushed aluminum vitrine seating bezel (y=19..20)
    c.hline(3, 60, 19, cr[6])   # illuminated warm display rim
    c.hline(3, 60, 20, wd[5])   # walnut table molding lip
    c.hline(3, 60, 21, dw[0])   # Class A overhang eave shadow

    # 3 Navy Architectural Cabinet Bays with Walnut Pilasters (y=22..28)
    for px in (3, 21, 41, 59):
        pw = 2 if px in (3, 59) else 3
        c.rect(px, 22, px + pw - 1, 28, wd[4])
        c.vline(px, 22, 28, wd[5])
    for bx0, bx1 in [(5, 20), (24, 40), (44, 58)]:
        c.box(bx0, 22, bx1, 27, nv[2], nv[0], hi_tl=nv[3], sh_br=nv[1])

    # Center Brass Exhibition Plaque ("MASTER PLAN 2040")
    c.rect(26, 23, 38, 26, yl[3])
    c.hline(26, 37, 23, yl[5])
    c.rect(27, 24, 29, 25, bl[4])  # tiny map legend icon
    c.hline(31, 36, 24, yl[1])
    c.hline(31, 35, 25, yl[2])
    c.hline(2, 61, 29, dw[0])

    # 2) Upper Clear Acrylic/Glass Vitrine Case & Miniature City Diorama (x=2..61, y=3..18)
    # Fill interior diorama ground plane (y=8..18) & back glass sky/tint (y=4..8)
    c.rect(3, 4, 60, 8, gl[3])    # translucent top glass plane (7px Class A lid y=3..9!)
    c.rect(3, 9, 60, 18, lw[3])   # lush miniature urban landscape bed

    # Arterial Road Grid across the miniature city (y=11..18)
    c.rect(4, 13, 59, 14, ap[2])   # East-West central boulevard
    for dx in range(6, 58, 4):
        c.set(dx, 13, cr[5])       # tiny lane dashes
    for vx in (14, 46):
        c.rect(vx, 9, vx + 1, 18, ap[3])  # North-South avenues

    # Winding Azure Miniature River (x=24..33, y=9..18) + Two White Bridges
    river_rows = [
        (9,  28, 32),
        (10, 27, 31),
        (11, 27, 31),
        (12, 26, 30),
        (13, 26, 30),
        (14, 25, 29),
        (15, 25, 29),
        (16, 24, 28),
        (17, 24, 28),
        (18, 23, 27),
    ]
    for ry, rx0, rx1 in river_rows:
        c.hline(rx0 - 1, rx1 + 1, ry, cr[4])  # river embankment promenades
        c.hline(rx0, rx1, ry, bl[4])
        c.set(rx0 + 1, ry, gl[5])             # water shimmer
    # Two miniature white arch bridges crossing the river
    c.hline(25, 31, 13, wh[6])
    c.hline(25, 31, 14, cw[4])
    c.set(27, 12, wh[6])  # suspension pylon
    c.set(29, 12, wh[6])
    c.hline(24, 29, 17, wh[6])

    # Helper to place tiny 3/4 architectural scale-model buildings!
    def mini_bldg(x0: int, y_base: int, bw: int, bh: int, top_c, front_c, side_sh) -> None:
        y_top = y_base - bh
        # 2px tiny 3/4 rooftop
        c.rect(x0, y_top, x0 + bw - 1, y_top + 1, top_c)
        # Shaded front facade with tiny window dots
        c.rect(x0, y_top + 2, x0 + bw - 1, y_base, front_c)
        c.vline(x0 + bw - 1, y_top + 1, y_base, side_sh)
        for wy in range(y_top + 3, y_base, 2):
            for wx in range(x0 + 1, x0 + bw - 1, 2):
                c.set(wx, wy, gl[2])

    # West CBD Skyscraper Cluster (x=5..23) - tall towers rising up inside vitrine!
    mini_bldg(6,  12, 4, 5, wh[6], cw[4], cw[2])
    mini_bldg(11, 12, 3, 6, gl[6], gl[4], gl[2])   # flagship glass tower
    mini_bldg(17, 12, 4, 4, cr[6], cr[4], cr[2])
    mini_bldg(5,  17, 4, 4, wh[6], cw[3], cw[1])
    mini_bldg(10, 17, 3, 5, cr[6], cr[4], cr[2])
    mini_bldg(18, 17, 4, 3, wh[6], wh[4], cw[2])

    # Central Civic Plaza & Miniature Domed City Hall (x=33..44)
    c.rect(34, 15, 43, 17, cr[5])  # paved civic square
    mini_bldg(35, 12, 7, 3, cr[6], cr[4], cr[2])
    c.rect(37, 8, 39, 9, gl[5])    # glowing blue glass civic rotunda dome!
    c.set(38, 8, wh[6])
    # Miniature park trees (2px lush green pin-trees)
    for tx, ty in [(22, 11), (33, 11), (43, 11), (34, 16), (43, 16), (52, 11)]:
        c.set(tx, ty, gr[5])
        c.set(tx, ty + 1, lw[1])

    # East Residential Blocks & Miniature Civic Stadium (x=48..58)
    mini_bldg(48, 12, 3, 4, wh[6], bk[5], bk[3])
    mini_bldg(54, 12, 4, 4, cr[6], bk[6], bk[4])
    # Miniature oval stadium on bottom-right (x=49..57, y=15..18)
    c.rect(50, 15, 56, 17, wh[6])
    c.rect(49, 16, 57, 17, cw[4])
    c.rect(51, 16, 55, 16, gr[4])  # green turf pitch inside stadium!

    # 3) Crisp Vitrine Glass Frame, Class A 7px Top Lid Edges & Specular Reflections
    c.hline(2, 61, 3, gl[2])       # rear top edge of glass vitrine
    c.vline(2, 3, 18, gl[2])       # left outer vertical glass edge
    c.vline(61, 3, 18, gl[1])      # right outer vertical glass edge
    c.vline(3, 4, 18, gl[5])       # left glass highlight bevel
    c.vline(60, 4, 18, gl[4])      # right glass bevel
    c.hline(3, 60, 4, gl[5])       # top rear inner highlight
    c.hline(2, 61, 9, gl[6])       # Class A crisp front top glass edge at y=9 (7px top plane y=3..9!)
    for hx in range(4, 59, 3):
        c.set(hx, 9, wh[6])        # delicate glass bevel glints along front top edge
    # Subtle diagonal specular streaks across top & front glass
    for s in range(4):
        c.set(8 + s, 7 - s, wh[6])
        c.set(25 + s, 7 - s, gl[6])
        c.set(44 + s, 7 - s, wh[6])
    c.set(6, 15, wh[6])
    c.set(7, 14, gl[6])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c11-diploma-honor-wl (3x2 = 48x32, Class B)
# Formal wood-paneled hall of honor wall featuring framed official portraits
# and brass commemorative plaques
# ---------------------------------------------------------------------------
def build_diploma_honor_wl() -> Image.Image:
    c = Canvas(48, 32)
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    kn = R["kinari"]
    nv = R["navy"]
    mp = R["maple"]
    md = R["midori"]
    rd = R["red"]
    bl = R["blue"]

    # Ground drop shadow
    c.rect(4, 29, 46, 30, R["asphalt"][1])

    # --- Strict Rectangular Class B Wood-Paneled Hall of Honor Wall (x=2..45, y=2..29) ---
    # 1) Class B 5px deep Mahogany Crown Cornice Top (y=2..6)
    c.rect(2, 2, 45, 29, dw[3])
    c.hline(2, 45, 2, dw[0])
    c.vline(2, 2, 29, dw[1])
    c.vline(45, 2, 29, dw[0])
    c.rect(3, 3, 44, 5, wd[5])
    c.hline(3, 43, 3, cd[5])   # lit top-left cornice plane
    c.hline(3, 44, 6, cd[6])   # bright crown molding front lip
    c.hline(3, 44, 7, dw[1])   # cornice under-shadow

    # 4 Fluted Walnut Pilasters dividing 3 Honor Bays (x=3..4, x=16..17, x=30..31, x=43..44)
    for px in (3, 16, 30, 43):
        c.rect(px, 7, px + 1, 24, wd[4])
        c.vline(px, 7, 24, wd[5])
        c.hline(px, px + 1, 7, yl[3])   # brass capital
        c.hline(px, px + 1, 24, yl[2])  # brass base

    # 3 Brass Picture-Light Sconces along upper cornice (above each portrait)
    for lx in (9, 22, 35):
        c.rect(lx, 5, lx + 3, 6, yl[4])
        c.set(lx, 5, yl[5])
        c.hline(lx, lx + 3, 7, yl[5])   # warm picture-lamp glow bar

    # 3 Official Gilded-Frame Civic Portraits + Brass Commemorative Plaques
    portraits = [
        # (fx0, fx1, bg_ramp, hair_col, tie_col, has_sash)
        (6,  14, nv, cw[4], rd[3], False),  # Elder statesperson (silver hair, crimson tie)
        (19, 28, mp, dw[1], bl[3], True),   # Founding/Current Mayor (burgundy bg, ceremonial gold pin/sash)
        (33, 41, md, wd[3], rd[4], False),  # Dignified Director (emerald bg, chestnut hair)
    ]
    for fx0, fx1, bg, hair, tie, has_sash in portraits:
        # Warm spotlight pool on wood wall around frame
        c.hline(fx0 + 1, fx1 - 1, 8, wd[4])
        # Ornate Gilded Brass Frame (y=9..19)
        c.rect(fx0, 9, fx1, 19, yl[3])
        c.hline(fx0, fx1 - 1, 9, yl[5])
        c.vline(fx0, 9, 18, yl[5])
        c.hline(fx0 + 1, fx1, 19, yl[2])
        c.vline(fx1, 10, 19, yl[2])
        c.hline(fx0, fx1, 20, dw[0])  # frame shadow

        # Portrait Canvas (fx0+1 .. fx1-1, y=10..18)
        ix0, ix1 = fx0 + 1, fx1 - 1
        c.rect(ix0, 10, ix1, 18, bg[1])
        c.hline(ix0, ix1, 10, bg[2])  # lit upper studio backdrop

        mid = (ix0 + ix1) // 2
        # Formal dark suit shoulders (y=15..18)
        c.rect(ix0 + 1, 16, ix1 - 1, 18, nv[0])
        c.hline(mid - 1, mid + 1, 15, nv[1])
        # Crisp white shirt collar & tie
        c.set(mid, 15, wh[6])
        c.set(mid, 16, tie)
        c.set(mid, 17, tie)
        if has_sash:
            c.set(mid + 1, 16, yl[4])  # gold mayoral lapel medal
            c.set(mid - 1, 17, yl[3])
        # Head & hair (y=11..14)
        c.rect(mid - 1, 12, mid + 1, 14, kn[3])
        c.set(mid - 1, 12, kn[4])      # lit forehead/cheek
        c.hline(mid - 1, mid + 1, 11, hair)
        c.set(mid - 1, 12, hair)

        # Gleaming Brass Commemorative Plaque below portrait (y=21..23)
        px0, px1 = fx0 + 1, fx1 - 1
        c.rect(px0, 21, px1, 23, yl[3])
        c.hline(px0, px1 - 1, 21, yl[5])
        c.hline(px0 + 1, px1 - 1, 22, yl[1])  # engraved honor text

    # 2) Class B Protruding Wainscot Display Ledge & Base Plinth (x=2..45, y=25..29)
    c.rect(3, 25, 44, 26, wd[5])
    c.hline(3, 44, 25, cd[5])   # 3/4 horizontal ledge top
    c.hline(3, 44, 27, wd[3])   # ledge front edge
    c.hline(3, 44, 28, dw[2])   # recessed base plinth
    c.hline(2, 45, 29, dw[0])

    # Small golden civic honor medallion / wreath centered on the ledge (x=22..25, y=24..26)
    c.rect(22, 24, 25, 25, yl[4])
    c.set(23, 24, yl[5])
    c.set(23, 25, rd[3])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c11-ribbon-cut-stand (3x2 = 48x32, Class C)
# Pair of gold ceremonial stanchions stretching a wide crimson satin ribbon
# with rosette bows and golden scissors tray
# ---------------------------------------------------------------------------
def build_ribbon_cut_stand() -> Image.Image:
    c = Canvas(48, 32)
    yl = R["yellow"]
    rd = R["red"]
    mp = R["maple"]
    pk = R["pink"]
    wh = R["white"]
    cw = R["coolwhite"]
    nv = R["navy"]
    st = R["steel"]
    ap = R["asphalt"]

    # --- Ground Drop Shadows (anchoring Class C open ceremonial setup in 3/4 space) ---
    # Left & right stanchion base shadows
    c.rect(5, 26, 14, 28, ap[1])
    c.rect(36, 26, 45, 28, ap[1])
    # Projected shadow of stretched ribbon across floor
    c.hline(14, 36, 26, ap[1])
    # Shadow under foreground-offset scissors tray stand
    c.rect(28, 28, 36, 30, ap[1])

    # --- Pair of Gleaming Gold Ceremonial Stanchions (cx=8 and cx=39) ---
    def draw_gold_stanchion(cx: int) -> None:
        # 5px tall 3/4 Elliptical Domed Gold Base (y=23..27, width 9px: cx-4 .. cx+4)
        c.hline(cx - 2, cx + 2, 23, yl[4])
        c.hline(cx - 3, cx + 3, 24, yl[5])
        c.set(cx + 3, 24, yl[3])
        c.hline(cx - 4, cx + 4, 25, yl[4])
        c.set(cx - 3, 25, wh[6])  # gleaming gold dome glint
        c.set(cx + 3, 25, yl[2])
        c.set(cx + 4, 25, yl[1])
        c.hline(cx - 4, cx + 4, 26, yl[2])
        c.set(cx - 4, 26, yl[1])
        c.set(cx + 4, 26, yl[0])
        c.hline(cx - 3, cx + 3, 27, yl[0])

        # Slender 3px Cylindrical Gold Post (x=cx-1 .. cx+1, y=8..24)
        c.vline(cx - 1, 8, 24, yl[4])
        c.vline(cx,     8, 24, yl[5])  # bright cylindrical specular core
        c.vline(cx + 1, 8, 24, yl[2])
        # Brass collar rings
        c.hline(cx - 1, cx + 1, 10, yl[3])
        c.hline(cx - 1, cx + 1, 23, yl[3])

        # Spherical Gold Crown Finial (y=4..7)
        c.hline(cx - 1, cx + 1, 4, yl[4])
        c.rect(cx - 2, 5, cx + 2, 6, yl[4])
        c.set(cx - 1, 5, wh[6])        # crisp specular dot
        c.set(cx, 5, yl[5])
        c.set(cx + 2, 6, yl[2])
        c.hline(cx - 1, cx + 1, 7, yl[2])

    draw_gold_stanchion(8)
    draw_gold_stanchion(39)

    # --- Wide Crimson Satin Ribbon Stretched Between Stanchions (x=9..38) ---
    for x in range(9, 39):
        # Gentle ceremonial drape (1px sag in center x=16..31)
        y0 = 12 if 16 <= x <= 31 else 11
        # 4px wide plush satin ribbon with diagonal silk sheen
        sheen = (x in (14, 15, 28, 29))
        c.set(x, y0,     pk[4] if sheen else rd[4])
        c.set(x, y0 + 1, rd[4] if sheen else rd[3])
        c.set(x, y0 + 2, rd[3] if sheen else rd[2])
        c.set(x, y0 + 3, mp[2])
        c.set(x, y0 + 4, mp[0])  # crisp colored bottom edge

    # --- Pleated Crimson & Gold Rosette Bows (Left, Right, and Grand Center!) ---
    def draw_rosette(cx: int, cy: int, grand: bool) -> None:
        if not grand:
            # Side Stanchion Rosette (5x5 pleated satin bow + hanging ribbon tail)
            c.rect(cx - 1, cy - 2, cx + 1, cy + 2, rd[3])
            c.rect(cx - 2, cy - 1, cx + 2, cy + 1, rd[3])
            c.set(cx - 1, cy - 2, rd[5])
            c.set(cx - 2, cy - 1, rd[4])
            c.set(cx + 2, cy + 1, mp[2])
            c.set(cx + 1, cy + 2, mp[1])
            # Gold center button
            c.set(cx, cy, yl[5])
            # Hanging crimson ribbon tail
            c.vline(cx, cy + 3, cy + 6, rd[3])
            c.vline(cx + 1, cy + 3, cy + 5, mp[2])
        else:
            # Grand Center Ceremonial Cutting Rosette (7x7 ruffled petals + twin V-tails)
            for dy in range(-3, 4):
                for dx in range(-3, 4):
                    dist = abs(dx) + abs(dy)
                    if dist <= 4:
                        if (dx + dy) % 2 == 0:
                            col = rd[4] if (dx <= 0 and dy <= 0) else rd[3]
                        else:
                            col = rd[2] if dy < 2 else mp[2]
                        c.set(cx + dx, cy + dy, col)
            # Outer dark burgundy contour points & bright top-left ruffles
            c.set(cx - 2, cy - 2, pk[4])
            c.set(cx, cy - 3, rd[5])
            c.set(cx - 3, cy, rd[5])
            c.set(cx + 2, cy + 2, mp[1])
            # Gold trimmed center medallion
            c.rect(cx - 1, cy - 1, cx + 1, cy + 1, yl[4])
            c.set(cx - 1, cy - 1, yl[5])
            c.set(cx, cy, wh[6])
            # Twin swallowtail crimson satin streamers hanging to y=22
            for step in range(4, 9):
                c.set(cx - 2, cy + step, rd[3])
                c.set(cx - 1, cy + step - 1, mp[2])
                c.set(cx + 1, cy + step - 1, rd[4])
                c.set(cx + 2, cy + step, mp[2])

    draw_rosette(11, 13, grand=False)
    draw_rosette(36, 13, grand=False)
    draw_rosette(22, 13, grand=True)

    # --- Foreground-Offset Golden Scissors Presentation Tray Stand (x=24..35, y=18..29) ---
    # Small elliptical gold pedestal foot (x=27..32, y=27..29) & slim post (x=29..30, y=23..27)
    c.hline(28, 31, 27, yl[5])
    c.hline(27, 32, 28, yl[3])
    c.set(28, 28, yl[4])
    c.hline(28, 31, 29, yl[0])
    c.vline(29, 23, 27, yl[5])
    c.vline(30, 23, 27, yl[2])

    # Velvet-Lined Brass Presentation Tray (x=24..35, y=18..23 -> 4px 3/4 cushion tray + 1px front rim)
    c.rect(24, 18, 35, 23, yl[3])
    c.hline(24, 35, 18, yl[4])
    c.vline(24, 18, 22, yl[5])
    c.hline(24, 35, 23, yl[1])  # tray front thickness
    # Plush deep royal-navy velvet cushion interior (x=25..34, y=19..22)
    c.rect(25, 19, 34, 22, nv[0])
    c.hline(25, 33, 19, nv[1])

    # Unmistakable Open Golden Ceremonial Scissors on dark navy velvet (x=26..33, y=19..22)
    # Upper & lower golden finger loops on left (x=26..28)
    c.set(26, 19, yl[5])
    c.set(27, 19, yl[4])
    c.set(26, 20, yl[3])
    c.set(26, 22, yl[5])
    c.set(27, 22, yl[4])
    c.set(26, 21, yl[3])
    # Central golden pivot screw (x=28..29)
    c.set(28, 20, yl[5])
    c.set(28, 21, yl[4])
    c.set(29, 20, wh[6])
    # Two distinct open golden scissor blades extending right (x=30..33)
    c.set(30, 19, yl[5])
    c.set(31, 19, yl[5])
    c.set(32, 19, wh[6])  # gleaming upper blade tip
    c.set(30, 21, yl[4])
    c.set(31, 22, yl[5])
    c.set(32, 22, wh[6])  # gleaming lower blade tip

    return c.img


# ---------------------------------------------------------------------------
# Batch Registry & 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c11-press-podium-mics", "2x3 (32x48) [Class A]", "Press Podium & 5 Mics",   build_press_podium_mics),
    ("mo2k-c11-press-backdrop-w",  "4x3 (64x48) [Class B]", "Press Step-Repeat Wall",  build_press_backdrop_w),
    ("mo2k-c11-council-desk-arc",  "4x2 (64x32) [Class A]", "City Council Desk Row",   build_council_desk_arc),
    ("mo2k-c11-mayor-desk-hall",   "3x2 (48x32) [Class A]", "Diplomatic Reception",    build_mayor_desk_hall),
    ("mo2k-c11-embassy-crest-pd",  "3x3 (48x48) [Class B]", "Embassy Visa Window",     build_embassy_crest_pd),
    ("mo2k-c11-security-xray-cv",  "4x2 (64x32) [Class B]", "Security X-Ray Tunnel",   build_security_xray_cv),
    ("mo2k-c11-archive-scroll-cb", "3x3 (48x48) [Class A]", "Rolling Records Archive", build_archive_scroll_cb),
    ("mo2k-c11-city-diorama-case", "4x2 (64x32) [Class A]", "Urban Plan Diorama Case", build_city_diorama_case),
    ("mo2k-c11-diploma-honor-wl",  "3x2 (48x32) [Class B]", "Hall of Honor Portraits", build_diploma_honor_wl),
    ("mo2k-c11-ribbon-cut-stand",  "3x2 (48x32) [Class C]", "Ribbon-Cutting Stanchion", build_ribbon_cut_stand),
]


def verify_image_strict(item_id: str, img: Image.Image) -> None:
    assert img.mode == "RGBA"
    w, h = img.size
    assert w % 16 == 0 and h % 16 == 0, f"{item_id}: bad size {w}x{h}"
    px = img.load()
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{item_id}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                opaque += 1
                assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{item_id}: off-palette {(r,g,b)} at ({x},{y})"
    assert opaque > 0, f"{item_id}: empty sprite"


def build_preview_4x(rendered: list[tuple[str, str, str, Image.Image]], out_path: Path) -> None:
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    card_w = 340
    card_h = 248
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * 12 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c11_b07 (Civic Council, Press, Embassy 10) | 4x + 1x QA | fable-city locked",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, meta, title, img) in enumerate(rendered):
        r = idx // cols
        c_idx = idx % cols
        cx0 = pad + c_idx * (card_w + 12)
        cy0 = header_h + r * (card_h + 12)
        cx1 = cx0 + card_w
        cy1 = cy0 + card_h

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(42, 40, 56, 255), outline=(84, 76, 104, 255), width=1)
        draw.text((cx0 + 10, cy0 + 8), f"{idx + 1}. {item_id}", fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 10, cy0 + 22), f"{title} - {meta}", fill=(160, 192, 224, 255), font=font)

        # Checkerboard stage area for 4x sprite
        stage_x0, stage_y0 = cx0 + 10, cy0 + 42
        stage_w, stage_h = card_w - 20, card_h - 52
        tile_sz = 16
        for ty in range(stage_y0, stage_y0 + stage_h, tile_sz):
            for tx in range(stage_x0, stage_x0 + stage_w, tile_sz):
                even = ((tx - stage_x0) // tile_sz + (ty - stage_y0) // tile_sz) % 2 == 0
                bg_c = (58, 56, 72, 255) if even else (50, 48, 64, 255)
                draw.rectangle(
                    [tx, ty, min(tx + tile_sz - 1, stage_x0 + stage_w), min(ty + tile_sz - 1, stage_y0 + stage_h)],
                    fill=bg_c,
                )

        up4 = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        px = stage_x0 + (stage_w - 56 - up4.width) // 2
        py = stage_y0 + (stage_h - up4.height) // 2
        # Subtle 64px (=16px*4) tile boundary guide around 4x sprite
        draw.rectangle([px - 1, py - 1, px + up4.width, py + up4.height], outline=(112, 106, 128, 255), width=1)
        sheet.alpha_composite(up4, (px, py))

        # 1x actual-size inset on the right of the card
        ix = cx1 - 14 - img.width
        iy = stage_y0 + 10
        draw.text((ix - 2, iy - 11), "1x", fill=(180, 176, 190, 255), font=font)
        draw.rectangle([ix - 2, iy - 2, ix + img.width + 1, iy + img.height + 1], fill=(38, 36, 52, 255), outline=(96, 92, 114, 255))
        sheet.alpha_composite(img, (ix, iy))

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for item_id, meta, title, fn in ITEMS:
        img = fn()
        verify_image_strict(item_id, img)
        out_file = PIECES_DIR / f"{item_id}.png"
        img.save(out_file)
        rendered.append((item_id, meta, title, img))
        print(f"WROTE {out_file.name} ({img.width}x{img.height})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(rendered, preview_path)
    print(f"WROTE {preview_path}")


if __name__ == "__main__":
    main()
