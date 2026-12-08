#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Art Generator for Japanese Rural Objects (J02)
Batch: j02_b06 — 시골 도로 가드레일·커브미러·표지판·반사경 10종 (Form-Class C)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0)
Alpha: Binary 0 or 255 only (av=0)
Pure black (#000000): Strictly 0px
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for ramp_name, hex_list in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black found in palette {ramp_name}"
            cols.append((r, g, b, 255))
        pal[ramp_name] = cols
    return pal


P = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def erase(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = (0, 0, 0, 0)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, c)


def draw_grass_tuft(cv: Canvas, cx: int, by: int, variant: int = 0) -> None:
    """Crisp 2-4px clustered roadside grass tuft grounded at base y=by."""
    f = P["foliage"]
    lw = P["lawn"]
    ms = P["moss"]
    cv.hline(cx - 2, cx + 2, by, f[0])
    cv.hline(cx - 1, cx + 1, by - 1, lw[1])
    cv.px(cx - 2, by - 1, f[2])
    cv.px(cx + 2, by - 1, lw[2])
    cv.px(cx - 1, by - 2, lw[4])
    cv.px(cx, by - 2, lw[3])
    cv.px(cx + 1, by - 2, ms[3] if variant % 2 else lw[4])
    if variant == 0:
        cv.px(cx - 2, by - 2, lw[3])
        cv.px(cx, by - 3, lw[5])
    elif variant == 1:
        cv.px(cx + 2, by - 2, lw[3])
        cv.px(cx - 1, by - 3, lw[5])
        cv.px(cx + 1, by - 3, ms[4])
    else:
        cv.px(cx, by - 3, f[5])
        cv.px(cx + 1, by - 2, lw[4])


def _draw_guardrail_base_white(cv: Canvas) -> None:
    """Shared Japanese corrugated W-beam guardrail with curved end-sleeves (48x16)."""
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    pv = P["pavement"]
    or_ = P["orange"]
    yl = P["yellow"]

    # Grounded right-down cast shadows under posts and beam
    for px0 in (9, 23, 37):
        cv.rect(px0, 14, px0 + 4, 15, pv[0])
    cv.hline(5, 45, 14, pv[0])
    cv.hline(3, 6, 13, pv[1])
    cv.hline(42, 45, 13, pv[0])

    # Three cylindrical steel support posts (x=9..11, 23..25, 37..39)
    for px0 in (9, 23, 37):
        # Top cap peeking behind upper rail
        cv.px(px0, 2, st[3])
        cv.px(px0 + 1, 2, wh[5])
        cv.px(px0 + 2, 2, st[1])
        # Lower cylindrical leg (y=11..14)
        for y in range(11, 15):
            cv.px(px0, y, st[3])
            cv.px(px0 + 1, y, st[6] if y < 14 else st[4])
            cv.px(px0 + 2, y, st[1])
        cv.hline(px0, px0 + 2, 14, st[0])

    # Main W-beam section (x=7..40, y=3..11)
    cv.hline(7, 40, 3, cw[0])        # 3/4 top back contour
    cv.hline(7, 40, 4, wh[6])        # 3/4 bright sunlit top lip
    cv.hline(7, 40, 5, wh[5])        # Upper convex ridge highlight
    cv.hline(7, 40, 6, cw[3])        # Upper ridge lower slope
    cv.hline(7, 40, 7, cw[1])        # Deep center W-groove channel
    cv.hline(7, 40, 8, cw[2])        # Lower groove upper slope
    cv.hline(7, 40, 9, wh[5])        # Lower convex ridge highlight
    cv.hline(7, 40, 10, cw[2])       # Lower ridge underside
    cv.hline(7, 40, 11, cw[0])       # Crisp dark bottom contour

    # Extra sunlit specular runs on upper ridge
    cv.hline(11, 21, 5, wh[6])
    cv.hline(26, 35, 5, wh[6])

    # Center panel overlap seam at x=24 & post mounting bolts in W-groove
    cv.vline(24, 4, 10, cw[2])
    cv.px(24, 4, wh[5])
    cv.px(24, 9, wh[4])
    for bx in (10, 24, 38):
        cv.px(bx - 1, 7, cw[0])
        cv.px(bx, 7, st[1])
        cv.px(bx + 1, 7, wh[4])

    # Left curved end-sleeve (袖ビーム, x=1..6, y=3..11)
    # Rounded D-profile flare curling backward
    cv.vline(1, 5, 9, cw[0])
    cv.px(2, 4, cw[0])
    cv.px(2, 10, cw[0])
    cv.vline(2, 5, 9, cw[2])
    cv.hline(3, 6, 3, cw[0])
    cv.hline(3, 6, 11, cw[0])
    cv.hline(3, 6, 4, wh[6])
    cv.vline(3, 5, 9, wh[5])
    cv.px(3, 10, cw[2])
    for x in (4, 5):
        cv.px(x, 5, wh[6])
        cv.px(x, 6, wh[4])
        cv.px(x, 7, cw[2])
        cv.px(x, 8, cw[3])
        cv.px(x, 9, wh[5])
        cv.px(x, 10, cw[2])
    # Sleeve splice seam & bolts at x=6
    cv.vline(6, 4, 10, cw[2])
    cv.px(6, 4, wh[5])
    cv.px(6, 6, st[2])
    cv.px(6, 9, st[2])

    # Right curved end-sleeve (袖ビーム, x=41..46, y=3..11) — shaded away from top-left light
    cv.vline(41, 4, 10, cw[1])
    cv.px(41, 4, wh[4])
    cv.px(41, 6, st[1])
    cv.px(41, 9, st[1])
    cv.hline(41, 44, 3, cw[0])
    cv.hline(41, 44, 11, cw[0])
    cv.hline(42, 44, 4, wh[5])
    for x, hi, mid, lo in ((42, wh[5], cw[2], cw[3]), (43, wh[4], cw[1], cw[2]), (44, cw[3], cw[1], cw[1])):
        cv.px(x, 5, hi)
        cv.px(x, 6, cw[3] if x == 42 else cw[2])
        cv.px(x, 7, mid)
        cv.px(x, 8, lo)
        cv.px(x, 9, hi)
        cv.px(x, 10, cw[1])
    cv.px(45, 4, cw[0])
    cv.px(45, 10, cw[0])
    cv.vline(45, 5, 9, cw[1])
    cv.vline(46, 5, 9, cw[0])

    # Iconic Japanese orange reflector tab mounted atop left end-post (x=8..11, y=0..3)
    cv.hline(9, 10, 0, st[1])
    cv.vline(8, 1, 2, st[1])
    cv.vline(11, 1, 2, st[0])
    cv.hline(9, 10, 3, st[1])
    cv.px(9, 1, yl[5])
    cv.px(10, 1, or_[4])
    cv.px(9, 2, or_[4])
    cv.px(10, 2, or_[3])

    # Small recessed right-end amber reflector dot in groove (x=39, y=7)
    cv.px(39, 7, or_[4])


# 1. jp-j02-guardrail-white (3x1 = 48x16)
def make_guardrail_white() -> Image.Image:
    cv = Canvas(48, 16)
    _draw_guardrail_base_white(cv)
    return cv.img


# 2. jp-j02-guardrail-ivy (3x1 = 48x16)
def make_guardrail_ivy() -> Image.Image:
    cv = Canvas(48, 16)
    _draw_guardrail_base_white(cv)

    kn = P["kinari"]
    br = P["brick"]
    ch = P["cha"]
    cw = P["coolwhite"]
    or_ = P["orange"]
    f = P["foliage"]
    lw = P["lawn"]
    ms = P["moss"]

    # Weather off-white paint & add warm rust streaks around bolts/seams
    for y in range(4, 11):
        for x in range(2, 45):
            cur = cv.get(x, y)
            if cur == P["white"][6] and (x + y) % 3 != 0:
                cv.px(x, y, kn[5])
            elif cur == P["white"][5] and (x * 3 + y) % 2 == 0:
                cv.px(x, y, kn[4])

    # Rust patches & drips around splice bolts and lower groove
    rust_spots = [
        (6, 7, br[3]), (6, 8, ch[4]), (6, 10, br[2]),
        (10, 8, br[3]), (10, 9, ch[4]), (11, 7, ch[5]),
        (23, 6, ch[5]), (24, 7, br[2]), (24, 8, br[3]), (24, 9, ch[4]), (25, 10, br[3]),
        (37, 7, ch[4]), (38, 8, br[3]), (38, 10, br[2]), (41, 7, br[3]), (41, 8, ch[3]),
        (19, 10, ch[4]), (20, 10, br[3]), (32, 5, ch[5]),
    ]
    for rx, ry, rc in rust_spots:
        cv.px(rx, ry, rc)

    # Slightly dulled weathered orange reflector
    cv.px(9, 1, or_[4])
    cv.px(10, 1, or_[2])
    cv.px(9, 2, or_[3])
    cv.px(10, 2, br[3])

    # Tall roadside grass verge tufts around the 3 post bases (y=11..15)
    for gx, var in ((5, 0), (11, 1), (17, 2), (25, 0), (32, 1), (39, 2), (43, 0)):
        draw_grass_tuft(cv, gx, 15, var)

    # Creeping mountain ivy Cluster A (left-center, x=12..21, wrapping top & front)
    ivy_a_dark = [
        (13, 3), (14, 2), (15, 2), (16, 3), (12, 5), (17, 5), (18, 7), (15, 9), (19, 9), (20, 11)
    ]
    for ix, iy in ivy_a_dark:
        cv.px(ix, iy, f[1])
    ivy_a_mid = [
        (13, 4), (14, 3), (15, 3), (16, 4), (13, 5), (14, 5), (15, 6), (16, 6),
        (16, 7), (17, 7), (14, 8), (15, 8), (17, 8), (18, 8), (18, 9), (19, 10), (16, 10)
    ]
    for ix, iy in ivy_a_mid:
        cv.px(ix, iy, f[3])
    ivy_a_hi = [
        (14, 4), (15, 4), (13, 6), (15, 5), (16, 5), (17, 6), (15, 7), (18, 10), (14, 7)
    ]
    for ix, iy in ivy_a_hi:
        cv.px(ix, iy, f[5] if (ix + iy) % 2 == 0 else lw[4])
    cv.px(14, 3, f[6])
    cv.px(16, 5, ms[4])
    # Leaf drop shadows onto white rail
    cv.px(13, 7, cw[0])
    cv.px(16, 9, f[0])
    cv.px(20, 10, cw[0])

    # Creeping mountain ivy Cluster B (right section, x=28..37, draping from top down to grass)
    for ix, iy in [(29, 2), (30, 2), (31, 3), (34, 3), (28, 5), (32, 6), (35, 6), (33, 9), (36, 9)]:
        cv.px(ix, iy, f[1])
    for ix, iy in [
        (29, 3), (30, 3), (31, 4), (32, 4), (33, 4), (34, 4),
        (29, 4), (30, 5), (31, 5), (33, 5), (34, 5),
        (31, 6), (33, 7), (34, 7), (35, 7), (34, 8), (35, 8), (35, 10), (36, 11)
    ]:
        cv.px(ix, iy, f[3])
    for ix, iy in [(30, 4), (32, 5), (33, 6), (34, 6), (30, 3), (35, 9)]:
        cv.px(ix, iy, f[5])
    cv.px(31, 4, f[6])
    cv.px(33, 5, ms[4])
    cv.px(30, 6, cw[0])
    cv.px(32, 8, f[0])

    return cv.img


# 3. jp-j02-guardrail-snow (3x1 = 48x16)
def make_guardrail_snow() -> Image.Image:
    cv = Canvas(48, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    st = P["steel"]
    or_ = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    pv = P["pavement"]

    # First lay down the shaded winter metallic guardrail in the middle (y=4..11)
    # Slightly cooler steel-white shading so bright white snow caps & drifts pop crisply!
    cv.hline(2, 45, 5, cw[3])
    cv.hline(2, 45, 6, cw[2])
    cv.hline(2, 45, 7, st[2])    # Dark W-groove channel
    cv.hline(2, 45, 8, cw[1])
    cv.hline(2, 45, 9, cw[3])
    cv.hline(2, 45, 10, cw[1])
    cv.vline(1, 5, 9, cw[0])
    cv.vline(46, 5, 9, cw[0])
    cv.vline(6, 5, 10, st[3])
    cv.vline(41, 5, 10, st[2])
    cv.vline(24, 5, 10, st[3])
    # Bolts visible in exposed center W-groove
    for bx in (10, 24, 38):
        cv.px(bx, 7, st[0])
        cv.px(bx + 1, 7, cw[3])
    # Center post peeking slightly through mid snow dip
    for y in range(10, 13):
        cv.px(23, y, st[2])
        cv.px(24, y, st[4])
        cv.px(25, y, st[1])

    # Sculpted 3/4 Top Snow Cap resting along upper guardrail crest (x=2..45, y=1..5)
    top_profile = [
        2, 2, 2, 1, 1, 1, 2, 2, 2, 2, 1, 1, 1, 1, 2, 2, 2, 1, 1, 1, 2, 2,
        2, 1, 1, 1, 1, 2, 2, 2, 1, 1, 1, 2, 2, 1, 1, 1, 2, 2, 2, 2, 2, 3
    ]  # len 44 for x=2..45
    bottom_lip = [
        4, 5, 5, 5, 5, 4, 4, 4, 4, 5, 5, 5, 4, 4, 4, 5, 5, 5, 4, 4, 4, 4,
        5, 5, 5, 4, 4, 4, 5, 5, 5, 5, 4, 4, 4, 5, 5, 5, 4, 4, 5, 5, 4, 4
    ]
    for i, x in enumerate(range(2, 46)):
        yt = top_profile[i]
        yb = bottom_lip[i]
        cv.px(x, yt, cw[2])                 # Soft cool snow top rim
        for y in range(yt + 1, yb):
            cv.px(x, y, wh[6])              # Sunlit crisp pure snow cushion
        cv.px(x, yb, gl[6] if (x % 3) else gl[5])  # Cool blue-cyan overhang shadow lip
        if yb + 1 <= 6:
            cv.px(x, yb + 1, cw[1])         # Cast shadow onto steel rail beneath snow cap

    # Sculpted lower roadside snowbanks half-burying the guardrail (x=1..46, y=8..15)
    bank_top = [
        11, 10,  9,  8,  8,  8,  8,  9,  9,  9, 10, 10, 10, 11, 11, 11,
        12, 12, 11, 11, 11, 12, 12, 12, 12, 11, 11, 10, 10,  9,  9,  9,
         8,  8,  8,  8,  7,  7,  8,  8,  8,  9,  9, 10, 10, 11
    ]  # len 46 for x=1..46
    for i, x in enumerate(range(1, 47)):
        yt = bank_top[i]
        cv.px(x, yt, wh[6])
        if yt + 1 <= 14:
            cv.px(x, yt + 1, wh[6] if x < 38 else cw[5])
        for y in range(yt + 2, 15):
            # Sculpted drift contour shading (blue-white snow hollow + mid drift)
            if y == 14:
                cv.px(x, y, gl[5] if (x + y) % 4 != 0 else cw[2])
            elif (x in range(10, 17) or x in range(36, 44)) and y >= yt + 3:
                cv.px(x, y, gl[6])
            else:
                cv.px(x, y, cw[5])
        # Grounded base edge at y=15
        cv.px(x, 15, cw[0] if 2 <= x <= 45 else pv[1])
    # Extra secondary snow mound ridge highlight in foreground
    cv.hline(4, 10, 12, wh[6])
    cv.hline(5, 11, 13, gl[5])
    cv.hline(34, 41, 11, wh[6])
    cv.hline(35, 42, 12, gl[5])

    # Prominent Snow-Country Raised Orange Reflector on left post (x=8..11, y=0..4)
    cv.vline(9, 3, 4, st[1])
    cv.vline(10, 3, 4, st[3])
    cv.hline(9, 10, 0, rd[1])
    cv.vline(8, 1, 2, rd[1])
    cv.vline(11, 1, 2, rd[0])
    cv.hline(9, 10, 3, st[1])
    cv.px(9, 1, yl[5])
    cv.px(10, 1, or_[4])
    cv.px(9, 2, or_[5])
    cv.px(10, 2, or_[3])

    # Exposed bright orange reflector peeking on right section (x=39, y=6)
    cv.px(39, 6, or_[4])
    cv.px(39, 7, or_[3])

    return cv.img


def _draw_striped_pole(
    cv: Canvas,
    px0: int,
    y_top: int,
    y_stripe_start: int,
    y_bot: int,
    weathered: bool = False,
) -> None:
    """Draw a 4px cylindrical Japanese steel traffic mirror/beacon pole (px0..px0+3)."""
    st = P["steel"]
    yl = P["yellow"]
    kr = P["kuro"]
    sw = P["straw"]
    br = P["brick"]

    # Upper galvanized steel pole section
    for y in range(y_top, y_stripe_start):
        if weathered:
            cv.px(px0, y, st[1])
            cv.px(px0 + 1, y, br[3] if (y % 5 == 0) else st[3])
            cv.px(px0 + 2, y, br[2] if (y % 4 == 1) else st[2])
            cv.px(px0 + 3, y, st[0])
        else:
            cv.px(px0, y, st[2])
            cv.px(px0 + 1, y, st[6])
            cv.px(px0 + 2, y, st[4])
            cv.px(px0 + 3, y, st[1])

    # Lower diagonal yellow-and-dark caution stripe sleeve
    for y in range(y_stripe_start, y_bot + 1):
        for dx in range(4):
            band = ((y - y_stripe_start) + dx) // 3
            is_yellow = (band % 2 == 0)
            if weathered:
                if is_yellow:
                    cols = [sw[1], sw[3], sw[2], yl[0]]
                    c = br[2] if (y + dx) % 7 == 0 else cols[dx]
                else:
                    cols = [kr[1], kr[2], kr[1], kr[0]]
                    c = cols[dx]
            else:
                if is_yellow:
                    cols = [yl[2], yl[5], yl[4], yl[1]]
                    c = cols[dx]
                else:
                    cols = [kr[1], kr[2], kr[1], kr[0]]
                    c = cols[dx]
            cv.px(px0 + dx, y, c)


def _draw_pole_footing(cv: Canvas, cx_left: int, width: int, y_base: int) -> None:
    """3/4 concrete base collar & grounded cast shadow."""
    cn = P["concrete"]
    pv = P["pavement"]
    # Cast shadow to right-down
    cv.rect(cx_left + 1, y_base + 1, cx_left + width + 4, y_base + 2, pv[0])
    cv.hline(cx_left + 2, cx_left + width + 3, y_base + 3, pv[0])
    # Molded concrete collar (width + 2)
    x1 = cx_left - 1
    x2 = cx_left + width
    cv.hline(x1 + 1, x2 - 1, y_base - 1, cn[5])
    cv.px(x1, y_base - 1, cn[2])
    cv.px(x2, y_base - 1, cn[1])
    for x in range(x1, x2 + 1):
        if x == x1:
            c = cn[1]
        elif x <= x1 + 2:
            c = cn[4]
        elif x < x2:
            c = cn[3]
        else:
            c = cn[0]
        cv.px(x, y_base, c)
    cv.hline(x1, x2, y_base + 1, cn[0])


def _draw_convex_mirror_head(
    cv: Canvas,
    cx: int,
    cy: int,
    facing: str = "center",
) -> None:
    """
    Draw a crisp round Japanese orange-hooded convex road mirror centered at (cx, cy).
    Radius ~6px (13x14 px silhouette), facing in {'center', 'left', 'right'}.
    """
    or_ = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    f = P["foliage"]
    st = P["steel"]

    # Shift mirror glass slightly according to facing angle so 3/4 orange shell shows depth!
    gx_off = 0
    if facing == "left":
        gx_off = -1
    elif facing == "right":
        gx_off = 1
    gcx = cx + gx_off
    gcy = cy + 1

    # Outer orange hood/shell circle completely enclosing the inner bezel + overhanging top visor
    ocx = cx + 0.45 * gx_off
    ocy = cy + 0.35
    for dy in range(-7, 8):
        for dx in range(-7, 8):
            x, y = cx + dx, cy + dy
            ddx = x - ocx
            ddy = (y - ocy) * 0.90
            dist2 = ddx * ddx + ddy * ddy
            if dist2 <= 42.5:
                # Outer dark contour
                if dist2 >= 32.0:
                    if dy < -2 and dx <= 2:
                        cv.px(x, y, or_[1])
                    else:
                        cv.px(x, y, or_[0])
                else:
                    # 3/4 orange hood shading
                    if dy <= -4:
                        cv.px(x, y, or_[5] if dx <= 1 else or_[4])
                    elif dy <= -2:
                        cv.px(x, y, or_[4] if dx <= 1 else or_[3])
                    else:
                        cv.px(x, y, or_[3] if dx < 0 else or_[2])

    # Inner white bezel + convex mirror glass (radius ~4.6)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            rx = dx * (1.12 if facing != "center" else 1.0)
            d2 = rx * rx + dy * dy
            x, y = gcx + dx, gcy + dy
            if 16.5 < d2 <= 23.5:
                # Crisp white inner mirror ring (shaded under top orange visor at dy <= -4)
                cv.px(x, y, cw[3] if dy <= -3 else wh[5])
            elif d2 <= 16.5:
                # Convex reflection: sky top, horizon trees mid-low, curved road bottom
                if dy == -4:
                    cv.px(x, y, gl[2])  # Visor cast shadow across top of glass
                elif dy <= 0:
                    cv.px(x, y, gl[5] if (dx + dy) <= -1 else gl[4])
                elif dy in (1, 2):
                    # Distant rural mountain/treeline reflection
                    if abs(dx) >= 2 or dy == 1:
                        cv.px(x, y, f[3] if dx <= 0 else f[2])
                    else:
                        cv.px(x, y, gl[5])
                else:
                    # Curved grey rural road reflection at bottom of convex glass
                    if -1 <= dx <= 2:
                        cv.px(x, y, st[4] if dx <= 0 else st[3])
                    else:
                        cv.px(x, y, f[1])

    # Curved convex specular highlight arc in upper-left of mirror glass
    cv.px(gcx - 2, gcy - 2, wh[6])
    cv.px(gcx - 1, gcy - 3, wh[6])
    cv.px(gcx - 3, gcy - 1, gl[6])
    cv.px(gcx + 2, gcy + 2, gl[6])

    # Overhanging top orange visor lip reinforce (y = cy - 5..cy - 4)
    cv.hline(cx - 3, cx + 2, cy - 6, or_[5])
    cv.hline(cx - 4, cx + 3, cy - 5, or_[4])


# 4. jp-j02-mirror-single-or (1x3 = 16x48)
def make_mirror_single_or() -> Image.Image:
    cv = Canvas(16, 48)
    st = P["steel"]
    wh = P["white"]

    # Pole & footing (x=6..9, y=17..44)
    _draw_pole_footing(cv, 6, 4, 44)
    draw_grass_tuft(cv, 3, 45, 0)
    _draw_striped_pole(cv, 6, 17, 29, 43, weathered=False)

    # Mounting collar clamp below mirror (y=16..18)
    cv.rect(5, 16, 10, 17, st[2])
    cv.px(6, 16, st[5])
    cv.px(9, 17, st[0])

    # Small municipal ID sticker on upper galvanized pole (y=22..25)
    cv.rect(7, 22, 8, 25, wh[5])
    cv.px(7, 23, st[3])

    # Single vivid orange convex mirror head centered at (7, 9)
    _draw_convex_mirror_head(cv, 7, 9, facing="center")

    return cv.img


# 5. jp-j02-mirror-double-or (2x3 = 32x48)
def make_mirror_double_or() -> Image.Image:
    cv = Canvas(32, 48)
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]

    # Center pole & footing (x=14..17, y=10..44)
    _draw_pole_footing(cv, 14, 4, 44)
    draw_grass_tuft(cv, 10, 45, 1)
    _draw_striped_pole(cv, 14, 11, 29, 43, weathered=False)

    # Pole top cap at (14..17, y=9..10)
    cv.hline(14, 17, 9, st[1])
    cv.px(14, 10, st[3])
    cv.px(15, 10, wh[5])
    cv.px(16, 10, st[5])
    cv.px(17, 10, st[1])

    # Horizontal steel twin-arm T-bracket supporting both mirrors (x=6..25, y=15..17)
    cv.hline(6, 25, 15, st[5])
    cv.hline(6, 25, 16, st[2])
    cv.hline(6, 8, 17, st[1])
    cv.hline(23, 25, 17, st[1])
    cv.hline(13, 18, 17, st[1])

    # Vertical Japanese '注意' (CAUTION) plaque on upper pole (x=13..18, y=19..27)
    cv.rect(13, 19, 18, 27, cw[0])
    cv.rect(14, 20, 17, 26, wh[6])
    # Red vertical kanji-pixel accents inside plaque
    cv.hline(15, 16, 21, rd[3])
    cv.px(15, 22, rd[2])
    cv.hline(15, 16, 24, rd[3])
    cv.px(16, 25, rd[2])

    # Twin convex mirrors angled Left (cx=7, cy=9) and Right (cx=24, cy=9)
    _draw_convex_mirror_head(cv, 7, 9, facing="left")
    _draw_convex_mirror_head(cv, 24, 9, facing="right")

    return cv.img


# 6. jp-j02-mirror-cracked (1x3 = 16x48)
def make_mirror_cracked() -> Image.Image:
    cv = Canvas(16, 48)
    br = P["brick"]
    ch = P["cha"]
    rt = P["rooftile"]
    cw = P["coolwhite"]
    gl = P["glass"]
    tl = P["tile"]
    kr = P["kuro"]
    st = P["steel"]
    f = P["foliage"]
    ms = P["moss"]
    cn = P["concrete"]

    # Weathered cracked concrete base & pole (x=6..9, y=18..44)
    _draw_pole_footing(cv, 6, 4, 44)
    cv.px(5, 44, ms[2])
    cv.px(6, 43, ms[3])
    cv.px(9, 44, cn[1])
    _draw_striped_pole(cv, 6, 18, 30, 43, weathered=True)

    # Rusted bent neck bracket (y=17..19)
    cv.rect(5, 17, 10, 18, br[1])
    cv.px(6, 17, ch[4])
    cv.px(8, 18, st[2])

    # Slightly drooping/tilted rusted mirror head centered around (8, 10)
    cx, cy = 8, 10
    for dy in range(-7, 8):
        for dx in range(-6, 7):
            # Slight downward droop on the right side
            ty = (dy - 0.35) - (0.35 if dx >= 2 else 0.0)
            dist2 = dx * dx + (ty * 0.90) * (ty * 0.90)
            if dist2 <= 42.0:
                x, y = cx + dx, cy + dy
                # Missing chipped notch on upper-right visor
                if dx in (3, 4) and dy in (-6, -5):
                    continue
                if dist2 >= 31.5:
                    cv.px(x, y, br[0] if dy >= -1 else br[1])
                else:
                    if dy <= -4:
                        cv.px(x, y, rt[4] if (dx + dy) % 2 == 0 else ch[4])
                    elif dy <= -2:
                        cv.px(x, y, br[3] if dx < 1 else br[2])
                    else:
                        cv.px(x, y, ch[3] if dx < 0 else br[1])

    # Tarnished murky mirror glass + tarnished rim
    gcx, gcy = 8, 11
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            x, y = gcx + dx, gcy + dy
            if 16.5 < d2 <= 23.0:
                cv.px(x, y, st[3] if (dx + dy) % 3 else br[2])
            elif d2 <= 16.5:
                if dy <= -3:
                    cv.px(x, y, gl[0])
                elif (dx + dy) % 3 == 0:
                    cv.px(x, y, tl[2])
                else:
                    cv.px(x, y, gl[1] if dy < 1 else tl[1])

    # Spiderweb crack pattern radiating from dark shattered impact void at (9, 10..11)
    cv.px(9, 10, kr[0])
    cv.px(9, 11, kr[0])
    cv.px(10, 11, kr[0])
    cracks_bright = [
        (8, 9), (7, 8), (6, 7),         # Up-left ray
        (10, 9), (11, 8),               # Up-right ray
        (7, 11), (6, 11), (5, 12),      # Left-down ray
        (9, 12), (8, 13), (8, 14),      # Down ray
        (11, 12), (12, 13),             # Down-right ray
    ]
    for qx, qy in cracks_bright:
        cv.px(qx, qy, cw[5] if (qx + qy) % 2 == 0 else cw[3])
    # Concentric spiderweb ring arcs connecting rays
    for wx, wy in [(8, 8), (10, 10), (7, 10), (10, 13), (6, 9)]:
        cv.px(wx, wy, tl[4])

    # Creeping dark forest ivy spiraling up the pole from mossy base to mirror neck
    draw_grass_tuft(cv, 4, 45, 2)
    draw_grass_tuft(cv, 11, 45, 0)
    vine_pts = [
        (5, 42, f[2]), (6, 41, f[3]), (7, 40, f[4]), (8, 39, f[2]), (9, 38, f[1]),
        (9, 36, f[3]), (8, 35, f[4]), (7, 34, f[3]), (6, 33, f[1]), (5, 32, f[3]),
        (6, 31, ms[3]), (7, 29, f[2]), (8, 28, f[4]), (9, 27, f[3]), (10, 26, f[2]),
        (9, 25, ms[3]), (8, 23, f[3]), (7, 22, f[4]), (6, 21, f[2]), (5, 19, f[3]),
        (6, 18, f[4]), (7, 17, ms[3]), (5, 16, f[2]),
    ]
    for vx, vy, vc in vine_pts:
        cv.px(vx, vy, vc)
        if vx + 1 <= 11 and (vy % 3 == 0):
            cv.px(vx + 1, vy + 1, f[1])

    return cv.img


# 7. jp-j02-sign-tomare-jp (1x3 = 16x48)
def make_sign_tomare_jp() -> Image.Image:
    cv = Canvas(16, 48)
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]

    # Slim 3px galvanized steel pole (x=6..8, y=16..44) & concrete footing
    _draw_pole_footing(cv, 6, 3, 44)
    draw_grass_tuft(cv, 3, 45, 1)
    for y in range(16, 44):
        cv.px(6, y, st[3])
        cv.px(7, y, st[6])
        cv.px(8, y, st[1])
    # Municipal white band sticker around mid-pole (y=28..30)
    cv.px(6, 29, cw[2])
    cv.px(7, 29, wh[6])
    cv.px(8, 29, cw[1])
    cv.px(7, 30, wh[5])

    # Unmistakable Japanese inverted red triangle '止まれ' (STOP) sign
    # Symmetrical around x=7, spanning x=0..14 (width 15px), y=2..16 (height 15px)
    # 3/4 thin metal upper-back plate bevel at y=2
    cv.hline(1, 13, 2, st[4])
    cv.px(0, 2, st[2])
    cv.px(14, 2, st[1])

    # Uniform 2-rows-per-1px-inset equilateral inverted triangle (y=3..16)
    # y=3: top crisp white border row
    cv.px(0, 3, rd[0])
    cv.hline(1, 13, 3, wh[6])
    cv.px(14, 3, rd[0])

    # Rows y=4..16
    dx_by_y = {
        4: 7,
        5: 6, 6: 6,
        7: 5, 8: 5,
        9: 4, 10: 4,
        11: 3, 12: 3,
        13: 2, 14: 2,
        15: 1,
        16: 0,
    }
    for y, dx in dx_by_y.items():
        xl, xr = 7 - dx, 7 + dx
        if dx == 0:
            cv.px(7, y, rd[0])
        elif dx == 1:
            cv.px(xl, y, rd[0])
            cv.px(7, y, wh[5])
            cv.px(xr, y, rd[0])
        elif dx == 2 and y == 14:
            cv.px(xl, y, rd[0])
            cv.hline(xl + 1, xr - 1, y, wh[5])
            cv.px(xr, y, rd[0])
        else:
            cv.px(xl, y, rd[1] if y <= 6 else rd[0])
            cv.px(xr, y, rd[0])
            cv.px(xl + 1, y, wh[6] if y <= 11 else wh[5])
            cv.px(xr - 1, y, wh[5])
            if xl + 2 <= xr - 2:
                for x in range(xl + 2, xr - 1):
                    # Subtle top-left vivid red sheen to lower-right rich crimson
                    c = rd[4] if (y == 4 and x <= 9) else (rd[3] if x <= 8 and y <= 10 else rd[2])
                    cv.px(x, y, c)

    # Crisp horizontal white '止まれ' lettering across upper-middle red interior (y=5..7)
    # Guaranteed >=1px red buffer from white triangle border at every row!
    # '止' (x=4..5, y=5..6; x=5, y=7)
    cv.px(4, 5, wh[6])
    cv.px(5, 5, wh[5])
    cv.px(4, 6, wh[5])
    cv.px(5, 6, wh[6])
    cv.px(5, 7, wh[5])
    # 'ま' (x=7, y=5..7)
    cv.px(7, 5, wh[6])
    cv.px(7, 6, wh[6])
    cv.px(7, 7, wh[5])
    # 'れ' (x=9..10, y=5..6; x=9, y=7)
    cv.px(9, 5, wh[6])
    cv.px(10, 5, wh[5])
    cv.px(9, 6, wh[6])
    cv.px(10, 6, wh[4])
    cv.px(9, 7, wh[5])

    return cv.img


def _draw_warning_diamond(cv: Canvas, cx: int, cy: int) -> None:
    """Draw a 15x15 (Manhattan radius 7) Japanese yellow warning diamond centered at (cx, cy)."""
    yl = P["yellow"]
    kr = P["kuro"]
    st = P["steel"]

    # 1px 3/4 upper-back steel plate rim above top edges
    for dx in range(-6, 7):
        dy = -(7 - abs(dx))
        cv.px(cx + dx, cy + dy - 1, st[4] if dx <= 0 else st[2])

    for dy in range(-7, 8):
        for dx in range(-7, 8):
            d = abs(dx) + abs(dy)
            if d > 7:
                continue
            x, y = cx + dx, cy + dy
            if d == 7:
                cv.px(x, y, yl[1] if (dx + dy) < 0 else yl[0])
            elif d == 6:
                cv.px(x, y, kr[0])
            else:
                # Vivid highway warning yellow field
                if dx + dy <= -3:
                    cv.px(x, y, yl[5])
                elif dx + dy >= 3:
                    cv.px(x, y, yl[3])
                else:
                    cv.px(x, y, yl[4])


# 8. jp-j02-sign-rockfall-yl (2x3 = 32x48)
def make_sign_rockfall_yl() -> Image.Image:
    cv = Canvas(32, 48)
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    or_ = P["orange"]

    # Two slightly staggered slim 3px steel posts for natural 3/4 mountain-verge depth:
    # Left post: x=7..9, base at y=43 (Falling Rocks sign at cx=8, cy=9)
    # Right post: x=22..24, base at y=45 (Deer Warning sign at cx=23, cy=11)
    _draw_pole_footing(cv, 7, 3, 43)
    _draw_pole_footing(cv, 22, 3, 45)
    draw_grass_tuft(cv, 4, 44, 0)
    draw_grass_tuft(cv, 15, 45, 1)
    draw_grass_tuft(cv, 28, 46, 2)

    for px0, y_top, y_bot in ((7, 16, 42), (22, 18, 44)):
        for y in range(y_top, y_bot + 1):
            cv.px(px0, y, st[3])
            cv.px(px0 + 1, y, st[6])
            cv.px(px0 + 2, y, st[1])
        # Reflective orange-white safety collar band near lower pole
        rb = y_bot - 6
        cv.px(px0, rb, or_[3])
        cv.px(px0 + 1, rb, or_[5])
        cv.px(px0 + 2, rb, or_[2])
        cv.px(px0, rb + 1, cw[3])
        cv.px(px0 + 1, rb + 1, wh[6])
        cv.px(px0 + 2, rb + 1, cw[1])

    # Small auxiliary rectangular white sub-plates below diamonds ('落石注意' / '動物注意')
    for cx, py in ((8, 18), (23, 20)):
        cv.rect(cx - 3, py, cx + 3, py + 3, cw[0])
        cv.rect(cx - 2, py + 1, cx + 2, py + 2, wh[6])
        cv.px(cx - 1, py + 1, kr[2])
        cv.px(cx + 1, py + 1, kr[2])

    # Left Yellow Diamond (cx=8, cy=9): Falling Rocks pictogram (strictly d <= 4)
    _draw_warning_diamond(cv, 8, 9)
    # Steep cliff wedge on left interior
    cliff_pts = [
        (6, 7),
        (5, 8), (6, 8),
        (4, 9), (5, 9), (6, 9),
        (5, 10), (6, 10), (7, 10),
        (6, 11), (7, 11), (8, 11),
        (7, 12), (8, 12),
    ]
    for x, y in cliff_pts:
        cv.px(x, y, kr[0])
    # Tumbling rocks & falling pebble chips on right interior (all d <= 4)
    for rx, ry in [(8, 7), (9, 9), (10, 9), (9, 10), (10, 10), (11, 10), (10, 7)]:
        if abs(rx - 8) + abs(ry - 9) <= 4:
            cv.px(rx, ry, kr[0])
    cv.px(8, 8, kr[2])

    # Right Yellow Diamond (cx=23, cy=11): Leaping Deer silhouette (strictly d <= 4!)
    _draw_warning_diamond(cv, 23, 11)
    deer_pts = [
        (22, 8),                        # Antler tine
        (21, 9),                        # Head
        (20, 10), (21, 10),             # Snout & neck
        (22, 10), (23, 10), (24, 10),   # Upper back
        (25, 10),                       # Raised tail
        (21, 11), (22, 11), (23, 11), (24, 11), (25, 11),  # Arched torso
        (20, 12),                       # Leaping foreleg
        (25, 12), (26, 12),             # Extended hind legs
    ]
    for dx_pt, dy_pt in deer_pts:
        assert abs(dx_pt - 23) + abs(dy_pt - 11) <= 4
        cv.px(dx_pt, dy_pt, kr[0])

    return cv.img


# 9. jp-j02-beacon-amber-rd (1x3 = 16x48)
def make_beacon_amber_rd() -> Image.Image:
    cv = Canvas(16, 48)
    st = P["steel"]
    nv = P["navy"]
    gl = P["glass"]
    kr = P["kuro"]
    or_ = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    rd = P["red"]
    cn = P["concrete"]

    # Heavy bolted base & concrete pad (y=43..45)
    _draw_pole_footing(cv, 6, 4, 44)
    # Bolted steel flange plate above concrete (x=5..10, y=42..43)
    cv.hline(5, 10, 42, st[4])
    cv.hline(5, 10, 43, st[1])
    cv.px(5, 42, st[1])
    cv.px(9, 42, st[5])
    draw_grass_tuft(cv, 3, 45, 2)

    # Full-height yellow-and-dark diagonal striped intersection post (x=6..9, y=20..41)
    _draw_striped_pole(cv, 6, 20, 20, 41, weathered=False)

    # Compact silver battery/control box below beacon (x=5..10, y=16..19)
    cv.rect(5, 16, 10, 19, st[1])
    cv.rect(6, 16, 9, 18, st[5])
    cv.vline(9, 16, 18, st[3])
    cv.px(7, 17, rd[4])  # Red status indicator LED
    cv.px(8, 17, wh[6])

    # Dark beacon lamp housing & overhanging sun-visor (x=4..11, y=7..15)
    cv.hline(3, 12, 7, kr[1])   # Wide weather visor hood
    cv.hline(4, 11, 6, st[3])
    cv.rect(4, 8, 11, 15, kr[0])
    cv.vline(4, 8, 14, kr[2])
    cv.vline(11, 8, 14, kr[0])

    # Glowing Amber Flashing Beacon Lens (x=5..10, y=9..14)
    # Warm outer amber aura
    cv.rect(5, 9, 10, 14, or_[3])
    cv.px(5, 9, or_[2])
    cv.px(10, 9, or_[2])
    cv.px(5, 14, or_[2])
    cv.px(10, 14, or_[1])
    # Bright golden-amber inner core
    cv.rect(6, 10, 9, 13, yl[4])
    cv.rect(6, 10, 8, 12, yl[5])
    # Blazing hot specular center
    cv.px(7, 10, wh[6])
    cv.px(7, 11, wh[6])
    cv.px(8, 11, yl[5])
    # Warm amber bounce light on housing lip below
    cv.hline(6, 9, 15, or_[2])

    # Tilted 3/4 Solar Panel Cap atop beacon (x=3..12, y=1..5)
    cv.rect(3, 1, 12, 5, st[2])         # Aluminum frame contour
    cv.hline(3, 11, 1, st[6])           # Sunlit top-left frame edge
    cv.vline(3, 1, 4, st[5])
    cv.hline(3, 12, 5, st[1])           # Front frame thickness edge
    # Dark photovoltaic cell array (x=4..11, y=2..4)
    cv.rect(4, 2, 11, 4, nv[2])
    cv.hline(4, 11, 2, nv[3])
    # Crisp solar cell busbar grid + sky reflection glint
    cv.vline(7, 2, 4, gl[4])
    cv.px(5, 2, gl[5])
    cv.px(6, 3, gl[4])
    cv.px(10, 4, nv[1])
    cv.px(11, 4, nv[1])

    return cv.img


# 10. jp-j02-delineator-row (3x1 = 48x16)
def make_delineator_row() -> Image.Image:
    cv = Canvas(48, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    or_ = P["orange"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Natural clustered roadside grass verge tufts along bottom edge (not a solid tile block)
    grass_positions = [
        (4, 15, 0), (8, 15, 1), (13, 15, 2),
        (19, 15, 0), (24, 15, 2), (28, 15, 1),
        (34, 15, 2), (39, 15, 0), (43, 15, 1),
    ]
    for gx, gy, var in grass_positions:
        draw_grass_tuft(cv, gx, gy, var)

    # Three neat white Japanese roadside delineator posts at cx = 9, 24, 39
    for cx in (9, 24, 39):
        # Grounded right-down cast shadow
        cv.rect(cx, 14, cx + 4, 15, pv[0])

        # Cylindrical white post shaft (cx-1..cx+1, y=7..14)
        for y in range(7, 15):
            if y in (10, 11):
                # Signature black contrast band around mid-post
                cv.px(cx - 1, y, kr[2])
                cv.px(cx, y, kr[3])
                cv.px(cx + 1, y, kr[0])
            else:
                cv.px(cx - 1, y, cw[3])
                cv.px(cx, y, wh[6])
                cv.px(cx + 1, y, cw[1])
        cv.hline(cx - 1, cx + 1, 14, cw[0])

        # Molded 3/4 circular white reflector housing head (cx-2..cx+2, y=1..6)
        cv.hline(cx - 1, cx + 1, 1, wh[6])
        cv.px(cx - 2, 2, wh[5])
        cv.px(cx - 2, 3, wh[5])
        cv.px(cx - 2, 4, cw[3])
        cv.px(cx - 2, 5, cw[1])
        cv.px(cx + 2, 2, cw[2])
        cv.px(cx + 2, 3, cw[1])
        cv.px(cx + 2, 4, cw[0])
        cv.px(cx + 2, 5, cw[0])
        cv.hline(cx - 1, cx + 1, 6, cw[0])

        # Bright round orange retro-reflector lens inside housing (cx-1..cx+1, y=2..5)
        cv.rect(cx - 1, 2, cx + 1, 5, or_[3])
        cv.px(cx - 1, 2, yl[5])     # Crisp prism highlight top-left
        cv.px(cx, 2, or_[5])
        cv.px(cx - 1, 3, or_[5])
        cv.px(cx, 3, or_[4])
        cv.px(cx + 1, 4, or_[2])
        cv.px(cx, 5, or_[2])
        cv.px(cx + 1, 5, or_[1])

    return cv.img


SPRITES: list[tuple[str, tuple[int, int], callable]] = [
    ("jp-j02-guardrail-white", (48, 16), make_guardrail_white),
    ("jp-j02-guardrail-ivy", (48, 16), make_guardrail_ivy),
    ("jp-j02-guardrail-snow", (48, 16), make_guardrail_snow),
    ("jp-j02-delineator-row", (48, 16), make_delineator_row),
    ("jp-j02-mirror-single-or", (16, 48), make_mirror_single_or),
    ("jp-j02-mirror-double-or", (32, 48), make_mirror_double_or),
    ("jp-j02-mirror-cracked", (16, 48), make_mirror_cracked),
    ("jp-j02-sign-tomare-jp", (16, 48), make_sign_tomare_jp),
    ("jp-j02-sign-rockfall-yl", (32, 48), make_sign_rockfall_yl),
    ("jp-j02-beacon-amber-rd", (16, 48), make_beacon_amber_rd),
]


def validate_strict(name: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    assert img.size == expected_size, f"{name}: expected {expected_size}, got {img.size}"
    allowed = {
        (c[0], c[1], c[2])
        for ramp in P.values()
        for c in ramp
    }
    w, h = img.size
    px = img.load()
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                opaque += 1
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black #000000 at ({x},{y})"
                assert (r, g, b) in allowed, f"{name}: off-palette RGB {(r,g,b)} at ({x},{y})"
    assert opaque > 0, f"{name}: image is completely empty"


def build_preview_4x(rendered: list[tuple[str, Image.Image]]) -> None:
    """Render a labeled 4x nearest-neighbor QA contact sheet (+ 1x actual-size inset)."""
    scale = 4
    cols = 4
    cell_w = 240
    cell_h = 250
    pad = 16
    rows = (len(rendered) + cols - 1) // cols
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = 52 + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "J02 Batch j02_b06 - Rural Guardrails, Curve Mirrors, Signs & Delineators (4x Nearest + 1x)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = 52 + row * cell_h

        # Card frame
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(42, 44, 58, 255),
            outline=(76, 80, 98, 255),
            width=1,
        )

        # Checkerboard backdrop for 4x sprite
        up_w, up_h = img.width * scale, img.height * scale
        cx0 = x0 + (cell_w - up_w) // 2
        cy0 = y0 + 36 + (180 - up_h) // 2
        chk = 8
        for cy in range(0, up_h, chk):
            for cx in range(0, up_w, chk):
                shade = (58, 62, 78, 255) if ((cx // chk) + (cy // chk)) % 2 == 0 else (50, 54, 68, 255)
                draw.rectangle(
                    [cx0 + cx, cy0 + cy, min(cx0 + cx + chk - 1, cx0 + up_w - 1), min(cy0 + cy + chk - 1, cy0 + up_h - 1)],
                    fill=shade,
                )

        up = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (cx0, cy0))

        # Subtle 16px tile grid outline around 4x area
        draw.rectangle([cx0 - 1, cy0 - 1, cx0 + up_w, cy0 + up_h], outline=(100, 108, 130, 255), width=1)

        # 1x actual-size preview in top-right of card
        ix0 = x0 + cell_w - img.width - 14
        iy0 = y0 + 10
        draw.rectangle([ix0 - 2, iy0 - 2, ix0 + img.width + 1, iy0 + img.height + 1], fill=(56, 60, 76, 255))
        sheet.alpha_composite(img, (ix0, iy0))

        # Label & dimensions
        short = name.replace("jp-j02-", "")
        draw.text((x0 + 12, y0 + 10), short, fill=(242, 238, 234, 255), font=font)
        draw.text(
            (x0 + 12, y0 + 22),
            f"{img.width}x{img.height}px ({img.width // 16}x{img.height // 16})",
            fill=(164, 172, 190, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, Image.Image]] = []
    for name, expected_size, fn in SPRITES:
        img = fn()
        validate_strict(name, img, expected_size)
        out_path = PIECES_DIR / f"{name}.png"
        img.save(out_path)
        rendered.append((name, img))
        print(f"[OK] {out_path.name} ({img.width}x{img.height})")

    build_preview_4x(rendered)
    print(f"[OK] {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
