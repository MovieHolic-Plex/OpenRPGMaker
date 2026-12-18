#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c03_b01 (침대 10종).

Strict 3/4 orthographic top-down view, Form-Class A/C physical depth,
100% locked to fable-city.json (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in ramp {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


def draw_ground_shadow(c: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Crisp opaque 2-tone ground contact shadow biased to bottom-right."""
    sh_outer = R["pavement"][1]
    sh_core = R["pavement"][0]
    c.rect(x0 + 1, y0, x1 - 1, y1, sh_outer)
    c.rect(x0 + 2, y0, x1 - 2, max(y0, y1 - 1), sh_core)


def draw_pillow(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: list[tuple[int, int, int, int]],
    *,
    i_dark: int = 1,
    i_sh: int = 2,
    i_mid: int = 4,
    i_lit: int = 5,
    i_hi: int = 6,
    stripes: tuple[int, int, int, int] | None = None,
) -> None:
    """Sculpt a plump rounded 3/4 pillow with top-left light and soft corner pinch."""
    hi = ramp[min(i_hi, len(ramp) - 1)]
    lit = ramp[min(i_lit, len(ramp) - 1)]
    mid = ramp[min(i_mid, len(ramp) - 1)]
    sh = ramp[min(i_sh, len(ramp) - 1)]
    dk = ramp[min(i_dark, len(ramp) - 1)]

    # Soft cast shadow beneath pillow
    c.hline(x0 + 1, x1 - 1, y1 + 1, sh)

    # Rounded body
    c.rect(x0 + 1, y0, x1 - 1, y1, lit)
    c.rect(x0, y0 + 1, x1, y1 - 1, lit)

    # Outline with soft pinched corners
    c.hline(x0 + 1, x1 - 1, y0, dk)
    c.hline(x0 + 1, x1 - 1, y1, dk)
    c.vline(x0, y0 + 1, y1 - 1, dk)
    c.vline(x1, y0 + 1, y1 - 1, dk)

    # Interior shading (top-left bright, bottom-right curved shadow)
    c.hline(x0 + 2, x1 - 2, y0 + 1, hi)
    c.vline(x0 + 1, y0 + 2, y1 - 2, hi)
    if y1 - y0 >= 5:
        c.hline(x0 + 2, x1 - 3, y0 + 2, hi)
    c.hline(x0 + 1, x1 - 1, y1 - 1, mid)
    c.vline(x1 - 1, y0 + 2, y1 - 1, mid)
    if y1 - y0 >= 6:
        c.hline(x0 + 3, x1 - 2, y1 - 2, mid)
    # Soft center dimple crease
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    c.set(cx - 1, cy, mid)
    c.set(cx, cy + 1, mid)

    if stripes is not None:
        for sx in range(x0 + 3, x1 - 1, 3):
            for sy in range(y0 + 1, y1):
                c.set(sx, sy, stripes)


def add_duvet_wrinkles(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    c_hi: tuple[int, int, int, int],
    c_mid_sh: tuple[int, int, int, int],
    c_deep: tuple[int, int, int, int],
) -> None:
    """Hand-placed organic diagonal & curved duvet folds so bedding feels plush and 3D."""
    w = x1 - x0
    # Upper-left sun highlight pockets
    c.hline(x0 + 2, x0 + max(4, (w * 3) // 5), y0 + 1, c_hi)
    c.hline(x0 + 1, x0 + max(3, w // 2), y0 + 2, c_hi)
    # Right-side soft cylindrical mattress roll-off shading
    if w >= 16:
        c.vline(x1 - 1, y0 + 1, y1 - 1, c_mid_sh)
    # Gentle sweeping diagonal crease 1 from upper-left
    for i in range(min(11, (w * 2) // 3)):
        px = x0 + 3 + i
        py = y0 + 2 + (i // 3)
        if py < y1 and px < x1 - 1:
            c.set(px, py, c_mid_sh)
            if i in (3, 4, 5):
                c.set(px, py, c_deep)
            if py - 1 >= y0 + 1:
                c.set(px, py - 1, c_hi)
    # Gentle sweeping crease 2 from right-center
    for i in range(min(12, (w * 2) // 3)):
        px = x1 - 3 - i
        py = y0 + 3 + (i // 4)
        if py < y1 and px > x0 + 1:
            c.set(px, py, c_mid_sh)
            if i in (4, 5):
                c.set(px, py, c_deep)
            if py - 1 >= y0 + 1:
                c.set(px, py - 1, c_hi)
    # Lower puff highlight before front roll
    if y1 - y0 >= 5:
        c.hline(x0 + 3, x1 - 4, y1 - 1, c_hi)


# ---------------------------------------------------------------------------
# 1. mo2k-c03-bed-queen-oak (3x3 = 48x48, Form-Class A)
# Warm oak modern queen bed with crisp white duvet, terracotta folded throw blanket, and two plump pillows
# ---------------------------------------------------------------------------
def gen_queen_oak() -> Path:
    c = Canvas(48, 48)
    oak = R["cedar"]
    wood_dk = R["wood"]
    wh = R["white"]
    tc = R["brick"]

    # Ground shadow (shifted slightly down-right)
    draw_ground_shadow(c, 4, 43, 45, 46)

    # Oak headboard (x=3..44, strictly vertical sides)
    # Class A 5px deep top plane: y=2..6
    c.box(3, 2, 44, 15, oak[4], wood_dk[1])
    c.rect(4, 3, 43, 5, oak[5])
    c.hline(4, 42, 3, oak[6])  # top-left sunlit rim
    for gx in (9, 10, 21, 22, 23, 35, 36):
        c.set(gx, 4, oak[4])
    c.hline(4, 43, 6, oak[6])      # 1px crisp front bevel edge of headboard top
    c.hline(4, 43, 7, wood_dk[2])  # 1px eave shadow under top cap

    # Front vertical headboard face (y=8..14) — two recessed warm oak panels
    c.rect(4, 8, 43, 14, oak[3])
    c.box(6, 9, 22, 13, oak[2], wood_dk[2])
    c.hline(7, 21, 10, oak[3])
    c.box(25, 9, 41, 13, oak[2], wood_dk[2])
    c.hline(26, 40, 10, oak[3])

    # Strictly vertical oak side rails framing the mattress (x=3..44, y=14..42)
    c.rect(3, 14, 44, 42, oak[3])
    c.vline(3, 2, 42, wood_dk[1])
    c.vline(44, 2, 42, wood_dk[0])
    c.vline(4, 14, 39, oak[5])   # lit left wood rail top
    c.vline(43, 14, 39, oak[2])  # shaded right wood rail top

    # Mattress interior (x=5..42, y=14..38)
    c.rect(5, 14, 42, 38, wh[5])
    c.hline(5, 42, 14, wh[2])

    # Two plump white pillows (y=9..17) overlapping headboard front
    draw_pillow(c, 7, 9, 22, 17, wh)
    draw_pillow(c, 25, 9, 40, 17, wh)

    # Crisp folded white top-sheet collar (y=18..20)
    c.rect(5, 18, 42, 20, wh[6])
    c.hline(5, 42, 18, wh[3])
    c.hline(5, 42, 21, wh[3])  # soft fold shadow onto duvet

    # Cozy white duvet top plane (y=22..34) + front drop (y=35..38)
    c.rect(5, 22, 42, 34, wh[5])
    add_duvet_wrinkles(c, 5, 22, 42, 28, wh[6], wh[4], wh[3])
    # Front drape of white duvet on left/right sides of runner
    c.rect(5, 35, 42, 37, wh[4])
    c.hline(5, 42, 35, wh[6])
    c.hline(5, 42, 38, wh[2])
    c.vline(5, 20, 38, wh[4])
    c.vline(6, 22, 27, wh[6])
    c.vline(42, 20, 38, wh[3])

    # Terracotta folded throw blanket across lower bed (x=6..41, top y=28..34, front drape y=35..38)
    c.rect(6, 28, 41, 34, tc[5])
    c.hline(6, 41, 28, tc[2])  # back edge crease on duvet
    c.hline(7, 40, 29, tc[6])  # sunlit upper fold
    # Subtle woven herringbone texture & double-layer fold seam on throw
    c.hline(7, 40, 31, tc[4])
    c.hline(8, 39, 32, tc[6])
    for tx in range(8, 40, 4):
        c.set(tx, 30, tc[4])
        c.set(tx + 2, 33, tc[4])
    c.hline(6, 41, 34, tc[6])  # crisp front bevel of throw
    # Front vertical overhang of terracotta throw (y=35..38) with subtle woven hem
    c.rect(6, 35, 41, 38, tc[3])
    c.hline(7, 40, 35, tc[4])
    for fx in range(8, 40, 2):
        c.set(fx, 37, tc[4])
    c.hline(6, 41, 38, tc[1])

    # Oak footboard & front frame rail (y=39..42)
    c.rect(4, 39, 43, 42, oak[3])
    c.hline(4, 43, 39, oak[5])  # top 1px bevel of footboard rail
    for gx in (10, 11, 12, 24, 25, 33, 34):
        c.set(gx, 40, oak[4])
    c.hline(4, 43, 41, oak[2])
    c.hline(3, 44, 42, wood_dk[1])

    # Sturdy tapered oak legs (y=43..45)
    c.rect(4, 43, 7, 45, oak[3])
    c.vline(4, 43, 45, wood_dk[1])
    c.vline(5, 43, 44, oak[5])
    c.vline(7, 43, 45, wood_dk[1])
    c.hline(4, 7, 45, wood_dk[0])

    c.rect(40, 43, 43, 45, oak[2])
    c.vline(40, 43, 45, wood_dk[1])
    c.vline(41, 43, 44, oak[4])
    c.vline(43, 43, 45, wood_dk[0])
    c.hline(40, 43, 45, wood_dk[0])

    return c.save("mo2k-c03-bed-queen-oak")


# ---------------------------------------------------------------------------
# 2. mo2k-c03-bed-king-hotel (4x3 = 64x48, Form-Class A)
# Plush charcoal upholstered headboard king bed with layered hotel pillows, slate runner, and floating side panels
# ---------------------------------------------------------------------------
def gen_king_hotel() -> Path:
    c = Canvas(64, 48)
    ch = R["kuro"]
    st = R["kawara"]
    wh = R["white"]
    cw = R["coolwhite"]
    kn = R["kinari"]
    yl = R["yellow"]
    wd = R["darkwood"]

    # Ground shadow under king frame + floating side panels
    draw_ground_shadow(c, 8, 43, 57, 46)

    # Wide plush charcoal headboard + floating wing panels (x=2..61)
    # Class A 5px deep top plane across full headboard (y=2..6)
    c.box(2, 2, 61, 16, ch[3], ch[0])
    c.rect(3, 3, 60, 5, ch[4])
    c.hline(3, 58, 3, ch[5])  # sunlit top plane edge
    c.hline(3, 60, 6, ch[5])  # front bevel of headboard top
    c.hline(3, 60, 7, ch[1])  # under-bevel shadow

    # Vertical channel tufting across headboard top & front
    for tx in range(9, 56, 6):
        c.set(tx, 4, ch[3])
        c.set(tx, 5, ch[3])
        c.vline(tx, 8, 15, ch[1])
        c.vline(tx + 1, 8, 14, ch[4])

    # Floating side wing panels (left x=2..8, right x=55..61, extending down to y=24 with floating walnut mini-shelf + warm sconce!)
    for wx0, wx1 in ((2, 8), (55, 61)):
        c.box(wx0, 6, wx1, 24, ch[2], ch[0])
        c.hline(wx0 + 1, wx1 - 1, 6, ch[4])
        # Warm glowing brass hotel wall sconce
        sx = (wx0 + wx1) // 2
        c.rect(sx - 1, 10, sx + 1, 13, yl[4])
        c.set(sx, 11, yl[5])
        c.set(sx, 14, R["orange"][3])
        # Floating mini walnut shelf at y=18..21
        c.rect(wx0 + 1, 18, wx1 - 1, 20, wd[5])
        c.hline(wx0 + 1, wx1 - 1, 18, R["cedar"][5])
        c.hline(wx0 + 1, wx1 - 1, 21, wd[1])
        c.hline(wx0 + 1, wx1, 25, R["pavement"][1])

    # King upholstered divan frame (strictly vertical sides x=8..55, y=15..43)
    c.box(8, 15, 55, 43, ch[2], ch[0])
    c.vline(9, 15, 42, ch[4])
    c.vline(54, 15, 42, ch[1])

    # King mattress top & white hotel duvet (x=10..53, y=15..38)
    c.rect(10, 15, 53, 38, wh[5])

    # Back row: 2 wide slate-taupe Euro sham pillows (y=8..15)
    draw_pillow(c, 12, 8, 30, 15, st, i_dark=1, i_sh=3, i_mid=5, i_lit=6, i_hi=7)
    draw_pillow(c, 33, 8, 51, 15, st, i_dark=1, i_sh=3, i_mid=5, i_lit=6, i_hi=7)

    # Front row: 2 plump crisp white hotel pillows (y=11..18)
    draw_pillow(c, 13, 11, 29, 18, wh)
    draw_pillow(c, 34, 11, 50, 18, wh)

    # Center champagne velvet accent cushion (x=27..36, y=13..19)
    draw_pillow(c, 27, 13, 36, 19, kn, i_dark=1, i_sh=1, i_mid=2, i_lit=4, i_hi=5)

    # Crisp hotel turn-down sheet collar (y=19..21)
    c.rect(10, 19, 53, 21, wh[6])
    c.hline(10, 53, 19, cw[3])
    c.hline(10, 53, 22, cw[3])

    # Tailored white king duvet surface (y=23..34) with lush soft pillowing folds
    c.rect(10, 23, 53, 34, wh[5])
    add_duvet_wrinkles(c, 11, 23, 32, 28, wh[6], cw[4], cw[3])
    add_duvet_wrinkles(c, 31, 23, 52, 28, wh[6], cw[4], cw[3])
    c.vline(10, 20, 38, cw[3])
    c.vline(53, 20, 38, cw[2])
    c.rect(10, 35, 53, 38, wh[4])
    c.hline(10, 53, 35, wh[6])
    c.hline(10, 53, 38, cw[2])

    # Quilted slate hotel bed runner (x=10..53, top y=28..34, front drape y=35..38)
    c.rect(10, 28, 53, 34, st[4])
    c.hline(10, 53, 28, st[1])
    c.hline(11, 52, 29, st[5])
    for qy in range(30, 34):
        for qx in range(12, 52):
            if (qx + qy) % 4 == 0:
                c.set(qx, qy, st[3])
            elif (qx - qy) % 4 == 0:
                c.set(qx, qy, st[5])
    c.hline(10, 53, 34, st[6])  # crisp front edge highlight of runner
    c.rect(10, 35, 53, 38, st[2])
    c.hline(11, 52, 35, st[3])
    c.hline(10, 53, 38, st[0])

    # Upholstered charcoal footboard / divan front (y=39..43)
    c.rect(9, 39, 54, 42, ch[2])
    c.hline(9, 54, 39, ch[4])
    c.vline(31, 39, 42, ch[1])
    c.vline(32, 39, 42, ch[3])
    c.hline(8, 55, 43, ch[0])

    # Recessed dark-wood plinth
    c.rect(11, 44, 52, 45, wd[1])
    c.hline(14, 49, 44, wd[3])

    return c.save("mo2k-c03-bed-king-hotel")


# ---------------------------------------------------------------------------
# 3. mo2k-c03-bed-single-wood (2x3 = 32x48, Form-Class A)
# Cozy birch-wood single bed with sage-green quilted blanket, striped pillow, and under-bed storage drawer
# ---------------------------------------------------------------------------
def gen_single_wood() -> Path:
    c = Canvas(32, 48)
    br = R["cream"]
    ok = R["cedar"]
    wd = R["wood"]
    sg = R["midori"]
    wh = R["white"]
    bl = R["tile"]

    draw_ground_shadow(c, 3, 43, 29, 46)

    # Birch-wood headboard (x=3..28, strictly vertical sides)
    # Class A 5px top shelf plane: y=2..6 with warm natural birch wood grain
    c.box(3, 2, 28, 15, ok[5], wd[1])
    c.rect(4, 3, 27, 5, br[5])
    c.hline(4, 26, 3, br[6])
    c.hline(7, 13, 4, br[3])
    c.hline(18, 24, 5, br[3])
    c.hline(4, 27, 6, br[6])    # 1px crisp front edge
    c.hline(4, 27, 7, ok[2])    # 1px eave shadow

    # Vertical slatted birch headboard front (y=8..14)
    c.rect(4, 8, 27, 14, br[4])
    for sx in range(7, 26, 4):
        c.vline(sx, 8, 13, ok[3])
        c.vline(sx + 1, 8, 13, br[5])

    # Strictly vertical birch side rails (x=3..28, y=14..43)
    c.box(3, 14, 28, 43, br[4], wd[1])
    c.vline(4, 14, 38, br[6])
    c.vline(27, 14, 38, ok[4])

    # Mattress & striped pillow (x=5..26)
    c.rect(5, 14, 26, 37, wh[5])
    draw_pillow(c, 6, 9, 25, 17, wh, stripes=bl[4])

    # Folded white sheet collar (y=18..20)
    c.rect(5, 18, 26, 20, wh[6])
    c.hline(5, 26, 18, wh[3])
    c.hline(5, 26, 21, sg[3])

    # Sage-green quilted blanket (top y=21..34, front drape y=35..37)
    c.rect(5, 21, 26, 34, sg[5])
    # Soft puffy quilted squares (gentler stitch contrast so squares read plush!)
    for qy in (25, 29):
        c.hline(5, 26, qy, sg[4])
        c.hline(6, 24, qy + 1, sg[6])
    for qx in (10, 16, 21):
        c.vline(qx, 22, 33, sg[4])
        c.vline(qx + 1, 22, 33, sg[6])
    for qy in (25, 29):
        for qx in (10, 16, 21):
            c.set(qx, qy, sg[3])
    # Top-left bright sun puff & right roll-off shade
    c.rect(6, 22, 9, 24, sg[6])
    c.set(7, 22, sg[7])
    c.set(8, 22, sg[7])
    c.vline(26, 22, 34, sg[4])
    c.hline(5, 26, 34, sg[6])  # front roll highlight

    # Blanket front edge (y=35..37)
    c.rect(5, 35, 26, 37, sg[4])
    c.hline(5, 26, 35, sg[5])
    c.hline(5, 26, 37, sg[2])

    # Birch footboard + under-bed pull-out storage drawer front (y=38..43)
    c.rect(4, 38, 27, 42, br[4])
    c.hline(4, 27, 38, br[6])  # top bevel
    c.box(6, 39, 25, 42, br[3], ok[2])
    c.hline(7, 24, 40, br[4])
    c.rect(13, 39, 18, 40, wd[1])  # recessed finger pull handle
    c.hline(13, 18, 41, br[5])
    c.hline(3, 28, 43, wd[1])

    # Short sturdy birch corner feet (y=44..45)
    c.rect(4, 44, 6, 45, ok[4])
    c.vline(4, 44, 45, wd[1])
    c.vline(6, 44, 45, wd[1])
    c.rect(25, 44, 27, 45, ok[3])
    c.vline(25, 44, 45, wd[1])
    c.vline(27, 44, 45, wd[0])

    return c.save("mo2k-c03-bed-single-wood")


# ---------------------------------------------------------------------------
# 4. mo2k-c03-bed-single-iron (2x3 = 32x48, Form-Class C)
# Slim matte-black tubular iron-frame single bed with warm mustard plaid comforter and white pillow
# ---------------------------------------------------------------------------
def gen_single_iron() -> Path:
    c = Canvas(32, 48)
    ir = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    sw = R["straw"]
    ch = R["cha"]
    wh = R["white"]

    draw_ground_shadow(c, 4, 42, 28, 45)

    # Open tubular matte-black iron headboard (x=3..28, y=1..15)
    c.rect(5, 3, 26, 4, ir[1])
    c.hline(5, 26, 3, ir[3])
    c.rect(8, 2, 23, 3, ir[1])
    c.hline(8, 23, 2, ir[3])
    c.hline(10, 20, 2, st[4])  # metallic highlight glint on arched top pipe

    # Left & right headboard iron posts with round brass finials (x=3..4, x=27..28)
    for px0, lit_col in ((3, ir[3]), (27, ir[2])):
        c.rect(px0, 3, px0 + 1, 16, ir[1])
        c.vline(px0, 3, 15, lit_col)
        c.rect(px0, 1, px0 + 1, 2, yl[4])
        c.set(px0, 1, yl[5])

    # Cross bar & vertical iron spindles (open transparent gaps between spindles!)
    c.hline(5, 26, 6, ir[1])
    for sx in (7, 11, 15, 20, 24):
        c.vline(sx, 4, 13, ir[1])
        if sx < 18:
            c.set(sx, 5, ir[3])

    # Strictly vertical iron side rails holding the mattress (x=3..28, y=15..40)
    c.vline(3, 15, 41, ir[1])
    c.vline(4, 15, 40, ir[3])
    c.vline(27, 15, 40, ir[2])
    c.vline(28, 15, 41, ir[0])

    # Mattress & plump white pillow (x=5..26, y=9..17)
    c.rect(5, 15, 26, 39, wh[5])
    draw_pillow(c, 6, 9, 25, 17, wh)

    # Crisp white sheet fold-back (y=18..19)
    c.rect(5, 18, 26, 19, wh[6])
    c.hline(5, 26, 18, wh[3])
    c.hline(5, 26, 20, yl[2])

    # Warm mustard plaid comforter (top plane y=21..34, front drop y=35..39)
    c.rect(5, 21, 26, 35, yl[4])
    for py in (24, 28, 32):
        c.hline(5, 26, py, og[3])
        c.hline(5, 26, py + 1, sw[4])
    for px in (8, 13, 18, 23):
        c.vline(px, 21, 38, og[3])
        c.vline(px + 1, 21, 38, yl[5])
    for py in (24, 28, 32):
        for px in (8, 13, 18, 23):
            c.set(px, py, ch[2])
    c.hline(6, 15, 21, yl[5])
    c.hline(6, 12, 22, yl[5])

    # Front vertical drape of mustard plaid comforter (y=35..39, visible behind footboard spindles!)
    c.rect(5, 35, 26, 39, yl[3])
    for px in (8, 13, 18, 23):
        c.vline(px, 35, 39, og[2])
    c.hline(5, 26, 35, yl[5])
    c.hline(5, 26, 39, yl[1])

    # Class C open tubular iron footboard IN FRONT of comforter foot! (y=30..45)
    for px0, lit_col in ((3, ir[4]), (27, ir[3])):
        c.rect(px0, 32, px0 + 1, 45, ir[1])
        c.vline(px0, 32, 44, lit_col)
        c.rect(px0, 30, px0 + 1, 31, yl[4])  # matching brass finial!
        c.set(px0, 30, yl[5])
        c.hline(px0, px0 + 1, 45, ir[0])

    # Footboard top tubular rail (y=32..33)
    c.rect(5, 32, 26, 33, ir[1])
    c.hline(5, 26, 32, ir[4])
    c.hline(9, 21, 32, st[4])

    # Open vertical iron spindles on footboard (y=34..40) — mustard plaid peeks through!
    for sx in (8, 12, 16, 20, 23):
        c.vline(sx, 34, 40, ir[1])
        c.set(sx, 35, ir[3])

    # Lower tubular iron frame rail (y=40..41) — open air gap y=42..45 underneath!
    c.rect(3, 40, 28, 41, ir[1])
    c.hline(4, 27, 40, ir[3])

    return c.save("mo2k-c03-bed-single-iron")


# ---------------------------------------------------------------------------
# 5. mo2k-c03-bed-bunk-wood (2x4 = 32x64, Form-Class C)
# Sturdy pine double-decker bunk bed with wooden ladder, safety rail, navy upper bedding and coral lower bedding
# ---------------------------------------------------------------------------
def gen_bunk_wood() -> Path:
    c = Canvas(32, 64)
    pn = R["cedar"]
    cr = R["cream"]
    wd = R["wood"]
    nv = R["navy"]
    bl = R["blue"]
    co = R["red"]
    pk = R["pink"]
    wh = R["white"]

    draw_ground_shadow(c, 3, 59, 30, 62)

    # Back-depth pine headboard rail (recessed 1px lower than corner post caps: y=3..10, x=4..27)
    c.box(4, 3, 27, 10, pn[4], wd[1])
    c.hline(5, 26, 4, cr[5])
    c.rect(5, 6, 26, 9, pn[3])

    # Upper bunk mattress & pillow (x=5..26, y=6..26)
    c.rect(5, 8, 26, 26, wh[5])
    draw_pillow(c, 7, 6, 24, 12, wh)

    # Upper bunk crisp white sheet collar (y=13..14) + Navy upper bedding (y=15..26)
    c.rect(5, 13, 26, 14, wh[6])
    c.hline(5, 26, 13, wh[3])
    c.rect(5, 15, 26, 26, nv[4])
    add_duvet_wrinkles(c, 5, 15, 26, 22, bl[4], nv[3], nv[2])
    for sx, sy in ((8, 17), (15, 18), (22, 17), (11, 21), (19, 20)):
        c.set(sx, sy, cr[5])
    c.hline(5, 26, 25, nv[2])

    # Upper bunk wooden safety guardrail (left side x=5..19, y=19..26; ladder entry on right x=20..26)
    c.rect(5, 19, 19, 20, pn[5])
    c.hline(5, 19, 19, cr[5])
    c.hline(5, 19, 21, wd[2])
    c.rect(5, 23, 19, 24, pn[4])
    c.hline(5, 19, 23, pn[5])
    c.vline(10, 20, 26, pn[4])
    c.vline(15, 20, 26, pn[4])
    c.vline(19, 19, 26, wd[1])

    # Upper bunk main pine support beam (y=27..29)
    c.box(4, 27, 27, 29, pn[4], wd[1])
    c.hline(5, 26, 27, cr[5])
    c.hline(5, 26, 28, pn[4])

    # Lower bunk interior (x=5..26, y=30..54 — shaded at top by upper bunk!)
    c.rect(5, 30, 26, 34, wd[1])
    draw_pillow(c, 6, 32, 19, 38, R["kinari"], i_dark=0, i_sh=1, i_mid=2, i_lit=4, i_hi=5)

    # Lower bunk sheet collar (y=39..40) + Coral lower bedding (y=41..54)
    c.rect(5, 39, 26, 40, R["kinari"][4])
    c.hline(5, 26, 39, R["kinari"][2])
    c.rect(5, 41, 26, 43, co[3])
    c.rect(5, 44, 26, 51, co[4])
    add_duvet_wrinkles(c, 5, 43, 20, 50, pk[4], co[3], co[2])
    c.hline(6, 18, 45, co[5])
    c.hline(5, 26, 51, pk[4])
    c.rect(5, 52, 26, 54, co[3])
    c.hline(5, 26, 54, co[1])

    # Lower bunk pine frame rail (y=55..57)
    c.box(4, 55, 27, 57, pn[4], wd[1])
    c.hline(5, 26, 55, cr[5])

    # Sturdy vertical 3px pine corner posts (x=2..4, x=27..29, y=2..61) with crisp 3/4 square post caps!
    for px0, is_left in ((2, True), (27, False)):
        c.box(px0, 2, px0 + 2, 61, pn[4] if is_left else pn[3], wd[1])
        c.vline(px0 + 1, 5, 60, cr[5] if is_left else pn[5])
        c.set(px0 + 1, 3, cr[6] if is_left else cr[5])
        c.hline(px0, px0 + 2, 4, wd[2])

    # Crisp Pine Bunk Ladder mounted on front-right (x=20..26, y=20..61)
    c.vline(19, 27, 57, wd[1])
    for lx in (20, 25):
        c.rect(lx, 20, lx + 1, 61, pn[5])
        c.vline(lx, 20, 61, wd[1])
        c.vline(lx + 1, 21, 60, cr[5])
        c.set(lx + 1, 20, cr[6])
        c.hline(lx, lx + 1, 61, wd[0])

    for ry in (25, 31, 37, 43, 49, 55):
        c.hline(21, 25, ry, cr[6])
        c.hline(21, 25, ry + 1, pn[4])
        c.hline(21, 25, ry + 2, wd[1])

    return c.save("mo2k-c03-bed-bunk-wood")


# ---------------------------------------------------------------------------
# 6. mo2k-c03-bed-loft-desk (3x4 = 48x64, Form-Class C)
# Modern studio loft bed with elevated single mattress above and compact computer desk + chair tucked underneath
# ---------------------------------------------------------------------------
def gen_loft_desk() -> Path:
    c = Canvas(48, 64)
    ir = R["kuro"]
    st = R["steel"]
    ok = R["cedar"]
    cr = R["cream"]
    wd = R["wood"]
    bl = R["tile"]
    wh = R["white"]
    gl = R["glass"]
    yl = R["yellow"]

    # Ground shadow spanning loft legs, desk area, and chair base
    draw_ground_shadow(c, 4, 58, 45, 62)

    # Back-depth matte-steel posts (darker & ending higher at y=57 for true Class C depth!)
    c.rect(6, 26, 7, 57, ir[1])
    c.rect(40, 26, 41, 57, ir[1])
    c.hline(7, 40, 34, ir[1])
    c.hline(7, 40, 52, ir[1])

    # --- UNDER-LOFT WORKSPACE: Compact Oak Computer Desk + Monitor + Lamp + Chair (x=6..34, y=29..60) ---
    c.box(6, 39, 34, 46, ok[4], wd[1])
    c.rect(7, 40, 33, 43, ok[5])
    c.hline(7, 32, 40, cr[5])
    c.hline(7, 33, 44, cr[5])  # crisp front desktop bevel
    c.hline(7, 33, 45, ok[3])
    # Side 3-drawer unit on right (x=27..33, y=47..57)
    c.box(27, 47, 33, 57, ok[3], wd[1])
    c.hline(28, 32, 50, wd[2])
    c.hline(28, 32, 53, wd[2])
    c.set(30, 48, cr[5])
    c.set(30, 51, cr[5])
    c.set(30, 55, cr[5])

    # Warm glowing desk lamp on left of desk (x=8..12, y=32..41)
    c.hline(8, 10, 41, ir[2])
    c.vline(9, 34, 40, ir[3])
    c.rect(9, 33, 12, 35, yl[4])
    c.rect(10, 34, 12, 35, yl[5])
    c.hline(8, 13, 40, cr[6])

    # Slim thin-bezel computer monitor on desk (Class B 1px slim bezel! x=15..27, y=30..39)
    c.rect(20, 39, 22, 41, st[3])
    c.hline(19, 23, 41, st[4])
    c.box(15, 30, 27, 38, ir[1], ir[0])
    c.hline(15, 27, 30, st[3])
    c.rect(16, 31, 26, 37, gl[2])
    c.rect(17, 32, 22, 35, gl[5])
    c.hline(18, 21, 33, wh[6])
    c.rect(23, 32, 25, 36, gl[4])
    c.hline(16, 26, 37, gl[3])

    # Keyboard, mouse & red coffee mug on desk surface
    c.rect(16, 42, 23, 43, wh[5])
    c.hline(16, 23, 43, st[3])
    c.set(25, 42, wh[5])
    c.rect(29, 40, 31, 42, R["red"][4])
    c.set(30, 40, wh[6])

    # Tucked Ergonomic Task Chair in front of desk (x=13..24, y=45..60)
    c.box(14, 45, 23, 53, ir[3], ir[0])
    c.rect(15, 46, 22, 52, st[2])
    c.hline(15, 22, 45, st[4])
    c.hline(16, 21, 49, ir[2])
    c.vline(13, 50, 53, bl[3])
    c.vline(24, 50, 53, bl[2])
    c.rect(18, 54, 19, 58, ir[2])
    c.hline(14, 23, 58, st[3])
    c.hline(13, 24, 59, ir[1])
    for wx in (13, 18, 24):
        c.set(wx, 60, ir[0])

    # --- UPPER LOFT BED (x=3..44, y=2..27) ---
    # Back upper headboard/guardrail (x=5..42, y=2..7)
    c.box(5, 2, 42, 7, ir[2], ir[0])
    c.hline(5, 42, 2, st[3])
    c.rect(6, 4, 41, 6, ok[4])

    # Elevated horizontal single mattress (x=5..42, y=7..23)
    c.rect(5, 7, 42, 23, wh[5])
    c.hline(5, 42, 7, wh[3])

    # Crisp folded white top-sheet collar on left (x=16..18, y=7..22) + Slate-Blue quilted duvet (x=19..42)
    c.rect(15, 7, 17, 22, wh[6])
    c.vline(15, 7, 22, wh[3])
    c.vline(18, 7, 22, bl[2])
    c.rect(18, 7, 42, 22, bl[4])
    # Rich 3D quilt folds & sunlit top plane on loft duvet
    c.rect(19, 8, 38, 12, bl[5])
    c.hline(20, 34, 8, bl[6])
    c.hline(20, 29, 9, bl[6])
    for i in range(10):
        c.set(21 + i, 12 + (i // 3), bl[3])
        c.set(21 + i, 11 + (i // 3), bl[5])
        c.set(39 - i, 13 + (i // 4), bl[3])
    c.hline(19, 41, 16, bl[5])

    # Plump main white sleeping pillow on left head-end (x=6..14, y=8..19)
    draw_pillow(c, 6, 8, 14, 19, wh)

    # Front steel & oak safety guardrail on left/center (x=5..34, y=17..24; right opening x=35..41 for ladder)
    c.rect(5, 17, 34, 18, ir[3])
    c.hline(5, 34, 17, st[4])
    for sx in range(9, 34, 4):
        c.vline(sx, 19, 23, ir[2])
    c.vline(34, 17, 24, ir[1])

    # Main loft steel & oak platform beam (x=4..43, y=24..27)
    c.box(4, 24, 43, 27, ir[2], ir[0])
    c.hline(5, 42, 24, st[3])
    c.hline(5, 42, 25, ok[4])

    # Sturdy front-left & front-right vertical matte-steel corner posts (x=3..4 and x=43..44, y=2..61)
    for px0, hi_col in ((3, st[3]), (43, ir[3])):
        c.rect(px0, 3, px0 + 1, 61, ir[1])
        c.vline(px0, 4, 60, hi_col)
        c.rect(px0, 2, px0 + 1, 3, st[4])
        c.hline(px0, px0 + 1, 61, ir[0])

    # Crisp Industrial Steel+Oak Vertical Ladder on right (x=35..42, y=18..61)
    for lx in (35, 41):
        c.rect(lx, 18, lx + 1, 61, ir[2])
        c.vline(lx, 18, 61, ir[0])
        c.vline(lx + 1, 19, 60, st[3])
        c.set(lx + 1, 18, st[4])
    for ry in (23, 29, 35, 41, 47, 53, 58):
        c.hline(36, 41, ry, cr[5])
        c.hline(36, 41, ry + 1, ok[4])
        c.hline(36, 41, ry + 2, ir[0])

    return c.save("mo2k-c03-bed-loft-desk")


# ---------------------------------------------------------------------------
# 7. mo2k-c03-bed-low-floor (3x3 = 48x48, Form-Class A)
# Minimalist Japanese/Korean low platform walnut bed with cream linen duvet and reading book on corner
# ---------------------------------------------------------------------------
def gen_low_floor() -> Path:
    c = Canvas(48, 48)
    wn = R["darkwood"]
    wd = R["wood"]
    cr = R["cream"]
    kn = R["kinari"]
    wh = R["white"]

    draw_ground_shadow(c, 3, 44, 46, 46)

    # Low Walnut Slatted Headboard (x=2..45, strictly vertical sides)
    # Class A 5px deep top ledge: y=4..8
    c.box(2, 4, 45, 15, wn[4], wn[0])
    c.rect(3, 5, 44, 7, wn[5])
    c.hline(3, 37, 5, wd[5])
    c.hline(3, 44, 8, wd[5])  # 1px crisp front bevel edge of headboard top
    c.hline(3, 44, 9, wn[1])  # under-ledge shadow
    # Tiny ceramic yunomi teacup sitting naturally on right headboard ledge (x=39..41, y=5..7)
    c.rect(39, 5, 41, 7, R["midori"][5])
    c.hline(39, 41, 5, wh[5])
    c.set(42, 7, wn[2])

    # Horizontal walnut slat groove on headboard front (y=10..14)
    c.rect(3, 10, 44, 14, wn[3])
    c.hline(4, 43, 12, wn[1])
    c.hline(4, 43, 13, wn[4])

    # Wide Low Walnut Platform Surround (strictly vertical outer edges x=2..45, y=15..44)
    c.box(2, 15, 45, 44, wn[4], wn[0])
    c.rect(3, 15, 6, 40, wn[5])
    c.vline(3, 15, 40, wd[5])
    c.rect(41, 15, 44, 40, wn[3])
    c.vline(44, 15, 40, wn[2])
    for py in (22, 30, 37):
        c.hline(3, 6, py, wn[3])
        c.hline(41, 44, py, wn[2])

    # Inset Queen Mattress & Natural Oatmeal Pillows (x=7..40, y=15..38)
    c.box(7, 15, 40, 38, cr[5], kn[1])
    draw_pillow(c, 9, 10, 22, 17, kn, i_dark=0, i_sh=1, i_mid=2, i_lit=4, i_hi=5)
    draw_pillow(c, 25, 10, 38, 17, kn, i_dark=0, i_sh=1, i_mid=2, i_lit=4, i_hi=5)

    # Folded linen sheet collar (y=18..20)
    c.rect(8, 18, 39, 20, cr[6])
    c.hline(8, 39, 18, kn[2])
    c.hline(8, 39, 21, cr[3])

    # Relaxed organic Cream Linen Duvet (top y=22..35, front roll y=36..38)
    c.rect(8, 22, 39, 35, cr[5])
    add_duvet_wrinkles(c, 8, 22, 39, 34, cr[6], cr[3], kn[1])
    for lx, ly in ((12, 27), (19, 31), (24, 25), (15, 33)):
        c.set(lx, ly, cr[4])
    c.rect(8, 36, 39, 38, cr[3])
    c.hline(8, 39, 36, cr[6])
    c.hline(7, 40, 38, wn[1])

    # Open Reading Book resting on bottom-right corner of duvet! (x=26..37, y=28..35)
    c.rect(26, 29, 37, 35, R["navy"][2])
    c.rect(27, 28, 31, 34, wh[6])
    c.rect(32, 28, 36, 34, cr[6])
    c.vline(31, 28, 34, kn[2])
    for ty in (30, 32):
        c.hline(28, 30, ty, R["stone"][3])
        c.hline(33, 35, ty, R["stone"][3])
    c.vline(32, 33, 36, R["red"][4])

    # Exposed Walnut Platform Front Ledge & Low Plinth (y=39..44)
    c.rect(3, 39, 44, 40, wn[5])
    c.hline(3, 44, 41, wd[5])
    c.rect(3, 42, 44, 43, wn[2])
    c.hline(6, 41, 44, wn[0])

    return c.save("mo2k-c03-bed-low-floor")


# ---------------------------------------------------------------------------
# 8. mo2k-c03-bed-futon-floor (2x2 = 32x32, Form-Class A)
# Flat cozy floor futon mattress with plump folded pastel-blue quilt and soft buckwheat pillow
# ---------------------------------------------------------------------------
def gen_futon_floor() -> Path:
    c = Canvas(32, 32)
    cr = R["cream"]
    kn = R["kinari"]
    bl = R["blue"]
    tl = R["tile"]
    wh = R["white"]
    sw = R["straw"]

    # Ground contact shadow hugging the floor shikibuton (y=28..30)
    draw_ground_shadow(c, 4, 28, 29, 30)

    # Cream Shikibuton (floor mattress, strictly vertical left/right x=3..28, y=2..28)
    c.rect(4, 2, 27, 28, cr[5])
    c.rect(3, 3, 28, 27, cr[5])
    c.hline(4, 27, 2, kn[0])
    c.hline(4, 27, 28, kn[0])
    c.vline(3, 3, 27, kn[0])
    c.vline(28, 3, 27, kn[0])
    c.hline(4, 26, 3, cr[6])
    c.vline(4, 4, 13, cr[6])
    c.vline(27, 4, 13, cr[4])
    # Visible shikibuton front mattress thickness at bottom (y=26..27)
    c.hline(4, 27, 26, cr[6])
    c.hline(4, 27, 27, cr[3])

    # Soft Buckwheat Pillow (메밀 베개: rounded plump cylinder x=9..22, y=4..10)
    draw_pillow(c, 9, 4, 22, 10, sw, i_dark=1, i_sh=2, i_mid=3, i_lit=4, i_hi=5)
    # Traditional buckwheat pillow side piping bands
    c.vline(11, 5, 9, sw[3])
    c.vline(20, 5, 9, sw[3])

    # Plump Folded Pastel-Blue Quilt (x=4..27, y=12..25) wrapping cozily over the futon!
    c.rect(4, 13, 27, 25, bl[4])
    c.hline(5, 26, 12, tl[2])
    c.vline(4, 13, 25, tl[2])
    c.vline(27, 13, 25, tl[1])

    # Crisp folded white top-sheet turn-down collar (y=13..14) + diagonal cozy corner fold-back on right!
    c.rect(5, 13, 26, 14, wh[6])
    c.hline(5, 26, 15, tl[4])
    # Cozy diagonal corner turn-down on top-right revealing soft white underside of quilt
    c.hline(21, 26, 15, wh[6])
    c.hline(23, 26, 16, wh[5])
    c.set(25, 17, wh[5])
    c.set(20, 15, tl[3])
    c.set(22, 16, tl[3])
    c.set(24, 17, tl[3])

    # Lush puffy pastel-blue quilt top plane (y=16..23) with soft quilted stitch tucks & folds
    c.rect(5, 16, 26, 23, bl[5])
    # Re-apply diagonal fold-back corner cleanly on top
    c.hline(22, 26, 15, wh[6])
    c.hline(23, 26, 16, wh[5])
    c.hline(25, 26, 17, wh[5])
    c.set(22, 16, tl[4])
    c.set(24, 17, tl[4])
    # Soft sunlit upper-left puff & quilted dimple stitches
    c.rect(6, 16, 14, 18, bl[5])
    c.hline(6, 13, 16, wh[6])
    c.hline(6, 10, 17, wh[6])
    for sx, sy in ((10, 19), (16, 19), (21, 20), (13, 21), (19, 22)):
        c.set(sx, sy, bl[4])
        c.set(sx + 1, sy, tl[6])
    c.vline(26, 18, 23, bl[4])
    c.hline(6, 25, 23, tl[6])  # plump front roll highlight

    # Plump 2px front vertical edge of folded quilt (y=24..25)
    c.rect(5, 24, 26, 25, bl[3])
    c.hline(5, 26, 24, bl[4])
    c.hline(4, 27, 25, tl[1])

    return c.save("mo2k-c03-bed-futon-floor")


# ---------------------------------------------------------------------------
# 9. mo2k-c03-bed-canopy-mod (3x3 = 48x48, Form-Class C)
# Sleek four-poster matte-black modern canopy queen bed draped with airy sheer cream curtains
# ---------------------------------------------------------------------------
def gen_canopy_mod() -> Path:
    c = Canvas(48, 48)
    ir = R["kuro"]
    st = R["steel"]
    cr = R["cream"]
    kn = R["kinari"]
    wh = R["white"]
    pk = R["pink"]
    wd = R["wood"]

    draw_ground_shadow(c, 4, 42, 45, 45)

    # --- BACK CANOPY RAIL, SHEER BACK DRAPES & HEADBOARD ---
    c.rect(3, 2, 44, 3, ir[1])
    c.hline(4, 43, 2, ir[3])

    # Strictly vertical depth side bars of top canopy rectangle (x=3..4, x=43..44, y=2..9)
    c.rect(3, 2, 4, 9, ir[2])
    c.vline(3, 2, 9, ir[0])
    c.vline(4, 3, 8, st[3])
    c.rect(43, 2, 44, 9, ir[1])
    c.vline(43, 3, 8, ir[3])
    c.vline(44, 2, 9, ir[0])

    # Back corner posts (x=5..6, x=41..42, y=3..41)
    c.rect(5, 3, 6, 41, ir[1])
    c.rect(41, 3, 42, 41, ir[1])

    # Sheer cream curtains hanging along the back left & back right behind headboard (y=4..16)
    for bx0, bx1 in ((7, 16), (31, 40)):
        c.rect(bx0, 4, bx1, 16, cr[4])
        for vx in range(bx0 + 1, bx1, 2):
            c.vline(vx, 4, 15, kn[4])
            c.vline(vx + 1, 4, 15, cr[5])
        # Subtle curtain rings on back bar
        for rx in range(bx0 + 1, bx1, 3):
            c.set(rx, 3, cr[5])

    # Modern upholstered taupe-walnut headboard inside frame (x=7..40, y=10..17)
    c.box(7, 10, 40, 17, kn[2], wd[1])
    c.hline(8, 39, 11, kn[4])
    c.rect(8, 12, 39, 16, kn[1])
    for tx in range(13, 36, 6):
        c.vline(tx, 12, 16, kn[0])
        c.vline(tx + 1, 12, 16, kn[2])

    # --- QUEEN MATTRESS, PILLOWS & BEDDING INSIDE (x=7..40, y=14..40) ---
    c.rect(7, 17, 40, 39, wh[5])
    draw_pillow(c, 10, 13, 22, 19, wh)
    draw_pillow(c, 25, 13, 37, 19, wh)
    # Soft blush-rose velvet accent pillow in center (gentler outline pk[1] so it blends softly!)
    draw_pillow(c, 20, 15, 27, 20, pk, i_dark=1, i_sh=2, i_mid=3, i_lit=4, i_hi=5)

    # Folded cream-white sheet collar (y=20..22)
    c.rect(8, 20, 39, 22, wh[6])
    c.hline(8, 39, 20, kn[2])
    c.hline(8, 39, 23, kn[2])

    # Luxurious cream-white duvet + blush-champagne throw runner (y=24..38)
    c.rect(8, 24, 39, 35, wh[5])
    add_duvet_wrinkles(c, 10, 24, 37, 30, wh[6], wh[3], kn[2])

    # Soft champagne-rose throw blanket across lower bed (y=30..35 top, y=36..38 front)
    c.rect(9, 30, 38, 35, kn[4])
    c.hline(9, 38, 30, kn[1])
    c.hline(10, 37, 31, kn[5])
    c.hline(10, 37, 33, pk[4])
    for tx in range(12, 36, 4):
        c.set(tx, 32, pk[5])
    c.hline(9, 38, 35, kn[5])
    c.rect(9, 36, 38, 38, kn[2])
    c.hline(9, 38, 38, kn[0])

    # Matte-black lower platform bed rail (x=5..42, y=39..41)
    c.box(5, 39, 42, 41, ir[2], ir[0])
    c.hline(6, 41, 39, ir[4])

    # --- FRONT 4-POSTER CANOPY BAR, VERTICAL POSTS & TIED-BACK SHEER CREAM CURTAINS ---
    c.rect(3, 8, 44, 9, ir[1])
    c.hline(4, 43, 8, st[4])
    # Curtain loops along front canopy bar ends
    for rx in (6, 9, 12, 35, 38, 41):
        c.set(rx, 8, cr[5])
        c.set(rx, 9, cr[4])

    # Front left & right vertical matte-black posts (x=3..4, x=43..44, y=8..45)
    for px0, hi in ((3, st[3]), (43, ir[3])):
        c.rect(px0, 8, px0 + 1, 45, ir[1])
        c.vline(px0, 9, 44, hi)
        c.hline(px0, px0 + 1, 45, ir[0])

    # Left sheer cream curtain tied gracefully to front-left post
    for y in range(10, 40):
        if y < 16:
            w_drape = 10 - (y - 10) // 2
        elif y <= 26:
            w_drape = max(5, 7 - (y - 16) // 4)
        else:
            w_drape = min(7, 5 + (y - 26) // 5)
        xL, xR = 4, 4 + w_drape
        for x in range(xL, xR + 1):
            fold = (x - xL) % 3
            col = cr[6] if fold == 0 else (cr[5] if fold == 1 else kn[3])
            if x == xR:
                col = kn[1]
            c.set(x, y, col)
    c.hline(3, 9, 25, R["yellow"][4])
    c.hline(4, 9, 26, R["orange"][3])
    c.set(8, 27, R["yellow"][4])

    # Right sheer cream curtain tied gracefully to front-right post
    for y in range(10, 40):
        if y < 16:
            w_drape = 10 - (y - 10) // 2
        elif y <= 26:
            w_drape = max(5, 7 - (y - 16) // 4)
        else:
            w_drape = min(7, 5 + (y - 26) // 5)
        xL, xR = 43 - w_drape, 43
        for x in range(xL, xR + 1):
            fold = (xR - x) % 3
            col = cr[5] if fold == 0 else (cr[4] if fold == 1 else kn[2])
            if x == xL:
                col = kn[1]
            c.set(x, y, col)
    c.hline(38, 44, 25, R["yellow"][4])
    c.hline(38, 43, 26, R["orange"][3])
    c.set(39, 27, R["yellow"][4])

    return c.save("mo2k-c03-bed-canopy-mod")


# ---------------------------------------------------------------------------
# 10. mo2k-c03-bed-crib-baby (2x2 = 32x32, Form-Class C)
# Slatted natural-beech baby crib with pastel star mobile hanging above and tiny plush bear inside
# ---------------------------------------------------------------------------
def gen_crib_baby() -> Path:
    c = Canvas(32, 32)
    bc = R["cedar"]
    cr = R["cream"]
    wd = R["wood"]
    pk = R["pink"]
    tl = R["teal"]
    yl = R["yellow"]
    bl = R["blue"]
    wh = R["white"]

    draw_ground_shadow(c, 4, 28, 29, 30)

    # --- BACK SLATTED BEECH CRIB RAIL (x=3..28, y=8..16) ---
    c.rect(4, 8, 27, 9, bc[4])
    c.hline(4, 27, 8, wd[2])
    c.hline(5, 26, 9, bc[5])
    for sx in range(6, 27, 3):
        c.vline(sx, 10, 15, bc[3])

    # --- CRIB INTERIOR: Pastel Baby Mattress, Pillow, Patchwork Blanket & Tiny Plush Bear! ---
    c.rect(5, 13, 26, 25, wh[6])
    c.hline(5, 26, 13, cr[3])

    # Tiny soft baby pillow on left (x=6..14, y=11..16)
    draw_pillow(c, 6, 11, 14, 16, wh)
    c.set(10, 13, yl[4])

    # Adorable Tiny Honey-Brown Plush Teddy Bear sitting on right! (x=17..24, y=9..18)
    # Round bear ears
    c.rect(17, 9, 18, 10, bc[4])
    c.set(17, 9, wd[1])
    c.rect(23, 9, 24, 10, bc[4])
    c.set(24, 9, wd[1])
    # Plump bear head (x=18..23, y=10..14)
    c.box(18, 10, 23, 14, bc[4], wd[1])
    c.hline(19, 22, 10, bc[5])
    c.set(19, 12, wd[0])           # left eye
    c.set(22, 12, wd[0])           # right eye
    c.rect(20, 12, 21, 13, cr[5])  # cream muzzle
    c.set(20, 12, wd[1])           # tiny nose
    # Chubby bear tummy & paws (y=15..19)
    c.rect(18, 15, 23, 19, bc[3])
    c.rect(20, 16, 21, 18, cr[4])
    c.set(17, 16, bc[4])
    c.set(24, 16, bc[3])

    # Pastel Mint & Pink Patchwork Baby Quilt (x=5..26, y=17..25 — visible through front slats!)
    c.rect(5, 17, 26, 25, pk[4])
    c.hline(5, 26, 17, wh[6])
    c.rect(5, 18, 11, 21, tl[5])
    c.rect(12, 18, 18, 21, pk[5])
    c.rect(19, 18, 26, 21, yl[5])
    c.rect(5, 22, 11, 25, pk[4])
    c.rect(12, 22, 18, 25, yl[4])
    c.rect(19, 22, 26, 25, tl[4])

    # --- FRONT SLATTED BEECH CRIB RAIL & POSTS (Class C open bars! y=15..27) ---
    for px0, lit in ((3, cr[5]), (27, bc[5])):
        c.rect(px0, 8, px0 + 1, 30, bc[4])
        c.vline(px0, 8, 30, wd[1])
        c.vline(px0 + 1, 9, 29, lit)
        c.set(px0 + 1, 8, cr[6])
        c.hline(px0, px0 + 1, 30, R["kuro"][1])

    # Crisp 2px front top beech rail (x=4..27, y=15..16)
    c.rect(4, 15, 27, 16, bc[5])
    c.hline(4, 27, 15, cr[6])
    c.hline(5, 26, 16, bc[4])

    # Open 1px vertical beech slats (y=17..25)
    for sx in (7, 10, 13, 16, 19, 22, 25):
        c.vline(sx, 17, 25, cr[5] if sx < 18 else bc[5])

    # Bottom beech mattress frame rail (x=4..27, y=26..27)
    c.box(4, 26, 27, 27, bc[4], wd[1])
    c.hline(5, 26, 26, cr[5])

    # --- DELICATE CURVED MOBILE ARM & HANGING PASTEL STAR MOBILE (x=5..22, y=1..8) ---
    c.vline(5, 3, 8, cr[5])
    c.hline(6, 9, 2, cr[6])
    c.hline(10, 17, 1, cr[6])
    c.set(16, 2, bc[5])  # mobile hanger tip
    c.hline(11, 21, 3, R["stone"][4])  # delicate cross-bar

    # 1) Left hanging yellow star (x=10..12, y=5..7)
    c.set(11, 4, R["stone"][3])
    c.set(11, 5, yl[5])
    c.hline(10, 12, 6, yl[5])
    c.set(11, 6, wh[6])
    c.set(11, 7, yl[4])

    # 2) Center hanging pastel-pink star (x=15..17, y=6..8)
    c.vline(16, 4, 5, R["stone"][3])
    c.set(16, 6, pk[5])
    c.hline(15, 17, 7, pk[5])
    c.set(16, 7, wh[6])
    c.set(16, 8, pk[4])

    # 3) Right hanging pastel-blue star (x=20..22, y=5..7)
    c.set(21, 4, R["stone"][3])
    c.set(21, 5, bl[5])
    c.hline(20, 22, 6, bl[5])
    c.set(21, 6, wh[6])
    c.set(21, 7, bl[4])

    return c.save("mo2k-c03-bed-crib-baby")


def build_preview_4x(paths: list[Path]) -> Path:
    """Render a crisp 4x nearest-neighbor inspection contact sheet."""
    cols = 5
    rows = (len(paths) + cols - 1) // cols
    cell_w, cell_h = 288, 296
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (30, 34, 44, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        cx, cy = (idx % cols) * cell_w, (idx // cols) * cell_h
        draw.rectangle(
            [cx + 6, cy + 24, cx + cell_w - 6, cy + cell_h - 6],
            fill=(46, 52, 66, 255),
            outline=(78, 88, 108, 255),
        )
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        title = f"{idx + 1}. {p.stem.replace('mo2k-c03-', '')} ({w}x{h})"
        draw.text((cx + 10, cy + 6), title, fill=(235, 240, 248, 255))
        up = im.resize((w * 4, h * 4), Image.NEAREST)
        ox = cx + (cell_w - up.width) // 2
        oy = cy + 24 + ((cell_h - 30) - up.height) // 2
        sheet.alpha_composite(up, (ox, oy))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    builders = [
        gen_queen_oak,
        gen_king_hotel,
        gen_single_wood,
        gen_single_iron,
        gen_bunk_wood,
        gen_loft_desk,
        gen_low_floor,
        gen_futon_floor,
        gen_canopy_mod,
        gen_crib_baby,
    ]
    paths = [fn() for fn in builders]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites in {PIECES_DIR}")
    print(f"4x preview written to {preview}")


if __name__ == "__main__":
    main()
