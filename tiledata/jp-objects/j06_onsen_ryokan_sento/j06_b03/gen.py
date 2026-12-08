#!/usr/bin/env python3
"""
1-Pass Pixel Art Generator for Japanese Onsen, Ryokan & Sento Objects (J06)
Batch j06_b03: 병우유 냉장고·온천 탁구·안마의자·휴게실·사우나 10종

Locked strictly to harness/object-gen-v2/palettes/fable-city.json:
  pv = 0, av = 0 (binary alpha 0/255), #000000 = 0px, zero baked-in people.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is forbidden"
    return (r, g, b, 255)


with PALETTE_PATH.open("r", encoding="utf-8") as _f:
    _RAW_RAMPS = json.load(_f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in _RAW_RAMPS.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if color[3] == 0:
                self.px[x, y] = TRANSPARENT
            else:
                rgb = (color[0], color[1], color[2])
                assert rgb in ALLOWED_RGB and rgb != (0, 0, 0), f"Illegal RGB {rgb}"
                self.px[x, y] = (rgb[0], rgb[1], rgb[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, color)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. jp-j06-milk-fridge-sento (32x48, 2x3, Class A)
# Iconic Japanese post-bath glass-door beverage cooler packed with glowing rows
# of glass white-milk, coffee-milk, and fruit-milk bottles with paper caps.
# ---------------------------------------------------------------------------

def _draw_milk_bottle(
    c: Canvas,
    bx: int,
    by: int,
    body_light: tuple[int, int, int, int],
    body_dark: tuple[int, int, int, int],
    cap_col: tuple[int, int, int, int],
    label_col: tuple[int, int, int, int],
) -> None:
    """Cute 3x6 glass sento milk bottle standing on shelf (bx..bx+2, by..by+5)."""
    # Paper cap + narrow neck (2 rows)
    c.set(bx + 1, by, cap_col)
    c.set(bx + 1, by + 1, PAL["glass"][6])
    # Bottle shoulder & belly (4 rows, 3px wide)
    for dy in range(2, 6):
        c.set(bx, by + dy, body_light)
        c.set(bx + 1, by + dy, body_light if dy < 5 else body_dark)
        c.set(bx + 2, by + dy, body_dark)
    # Crisp tiny brand band in middle
    c.set(bx + 1, by + 3, label_col)


def gen_milk_fridge_sento() -> None:
    c = Canvas(32, 48)
    ku = PAL["kuro"]
    st = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    bl = PAL["blue"]
    gl = PAL["glass"]
    ch = PAL["cha"]
    or_ = PAL["orange"]
    yl = PAL["yellow"]
    pk = PAL["pink"]
    rd = PAL["red"]

    # Ground contact shadow (bottom-right biased, opaque)
    c.rect(4, 45, 29, 46, ku[1])
    c.rect(28, 10, 29, 45, ku[1])
    c.hline(5, 28, 47, ku[0])

    # Outer refrigerator silhouette (x=3..27, y=2..45)
    c.rect(3, 2, 27, 45, st[0])

    # --- 3/4 Top Surface (y=2..9, 7px deep flat top!) ---
    c.rect(4, 3, 26, 8, cw[3])
    c.hline(4, 26, 3, cw[4])
    c.hline(4, 18, 4, cw[4])
    # Top condenser service hatch & rear vent slats
    c.rect(7, 4, 23, 6, cw[2])
    for vx in range(8, 23, 3):
        c.set(vx, 5, st[2])
        c.set(vx + 1, 5, st[1])
    # Crisp 1px front ridge highlight + 1px shadow eave
    c.hline(4, 26, 8, wh[6])
    c.hline(4, 26, 9, st[2])

    # --- Illuminated Retro Sento Milk Header Sign (y=10..14) ---
    c.rect(4, 10, 26, 14, bl[2])
    c.rect(5, 11, 25, 13, wh[6])
    # Classic red/blue milk marquee accents & tiny milk-bottle icon
    c.rect(6, 11, 8, 13, bl[3])
    c.set(7, 11, rd[4])
    c.set(7, 12, wh[6])
    c.set(7, 13, wh[5])
    # Pixel lettering strokes ("MILK / 牛乳" motif)
    for lx in (10, 12, 14, 17, 19, 21):
        c.set(lx, 12, bl[3])
    c.hline(10, 14, 11, rd[3])
    c.hline(23, 24, 11, bl[4])
    c.hline(23, 24, 13, bl[4])

    # --- Double Glass-Door Showcase Body (y=15..39) ---
    c.rect(4, 15, 26, 39, cw[4])
    # Left & right door frames
    c.box_outline(4, 15, 14, 39, cw[3])
    c.box_outline(16, 15, 26, 39, cw[3])
    c.vline(15, 15, 39, st[2])  # center mullion gasket

    # Glowing chilled interior backdrop behind both glass panes
    c.rect(5, 16, 13, 38, gl[5])
    c.rect(17, 16, 25, 38, gl[5])
    # Top interior LED strip glow
    c.hline(5, 13, 16, wh[6])
    c.hline(17, 25, 16, wh[6])

    # 3 stainless wire shelves inside (y=23, y=31, y=38)
    for sy in (23, 31, 38):
        c.hline(5, 13, sy, st[5])
        c.hline(17, 25, sy, st[5])
        if sy < 38:
            c.hline(5, 13, sy + 1, gl[3])
            c.hline(17, 25, sy + 1, gl[3])

    # Shelf 1 (y=17..22): Classic White Milk bottles (blue & red paper caps clearly visible!)
    _draw_milk_bottle(c, 5, 17, wh[6], wh[4], bl[3], bl[4])
    _draw_milk_bottle(c, 9, 17, wh[6], wh[4], bl[3], bl[4])
    _draw_milk_bottle(c, 17, 17, wh[6], wh[4], rd[4], rd[3])
    _draw_milk_bottle(c, 21, 17, wh[6], wh[4], bl[3], bl[4])

    # Shelf 2 (y=25..30): Rich Coffee Milk bottles (brown body, orange/gold caps)
    _draw_milk_bottle(c, 5, 25, ch[6], ch[4], or_[4], wh[6])
    _draw_milk_bottle(c, 9, 25, ch[6], ch[4], or_[4], wh[6])
    _draw_milk_bottle(c, 17, 25, ch[5], ch[3], or_[3], wh[5])
    _draw_milk_bottle(c, 21, 25, ch[6], ch[4], or_[4], wh[6])

    # Shelf 3 (y=32..37): Fruit Milk (yellow/orange) & Strawberry Milk (pink)
    _draw_milk_bottle(c, 5, 32, yl[5], yl[3], PAL["green"][3], or_[4])
    _draw_milk_bottle(c, 9, 32, yl[5], or_[4], PAL["green"][3], wh[6])
    _draw_milk_bottle(c, 17, 32, pk[5], pk[3], rd[4], wh[6])
    _draw_milk_bottle(c, 21, 32, pk[5], pk[3], rd[4], wh[6])

    # Subtle diagonal glass reflections & chrome vertical handles
    for d in range(4):
        c.set(6 + d, 18 + d, wh[6])
        c.set(18 + d, 26 + d, wh[6])
    # Chrome handles near center mullion
    c.vline(13, 24, 29, st[6])
    c.vline(17, 24, 29, st[6])
    c.set(13, 29, st[3])
    c.set(17, 29, st[3])

    # --- Lower Compressor Grille Base (y=40..44) ---
    c.rect(4, 40, 26, 44, st[2])
    c.hline(4, 26, 40, st[4])
    for ly in (41, 43):
        c.hline(6, 21, ly, ku[1])
    # Small green thermostat power lamp & rubber feet
    c.set(24, 42, PAL["green"][4])
    c.rect(5, 45, 7, 45, ku[0])
    c.rect(23, 45, 25, 45, ku[0])

    c.save("jp-j06-milk-fridge-sento")


# ---------------------------------------------------------------------------
# 2. jp-j06-milk-crate-return (32x16, 2x1, Class C)
# Charming Japanese bathhouse lobby crate filled with rinsed empty glass milk
# bottles beside a small paper-cap bin.
# ---------------------------------------------------------------------------

def gen_milk_crate_return() -> None:
    c = Canvas(32, 16)
    ku = PAL["kuro"]
    bl = PAL["blue"]
    nv = PAL["navy"]
    gl = PAL["glass"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    st = PAL["steel"]
    or_ = PAL["orange"]
    yl = PAL["yellow"]
    pk = PAL["pink"]

    # Ground contact shadows
    c.rect(3, 14, 21, 14, ku[1])
    c.set(21, 13, ku[1])
    c.rect(23, 14, 30, 14, ku[1])

    # --- Left: Classic Royal-Blue Plastic Milk Return Crate (x=2..20, y=2..13) ---
    c.rect(2, 3, 20, 13, nv[0])
    # 3/4 open crate top rim & cell dividers (y=3..8, 6px top depth!)
    c.rect(3, 3, 19, 8, bl[4])
    c.rect(4, 4, 18, 7, nv[1])  # dark crate interior cells
    # Internal plastic grid dividers (4x2 bottle slots)
    for gx in (7, 11, 15):
        c.vline(gx, 4, 7, bl[3])
    c.hline(4, 18, 6, bl[3])
    # Front top rim highlight
    c.hline(3, 19, 8, bl[5])

    # Rinsed empty clear glass milk bottles poking out of cells (varied heights/empty slot)
    bottle_slots = [
        (5, 2, True), (8, 2, True), (12, 2, False), (16, 2, True),
        (5, 5, True), (9, 5, True), (13, 5, True), (16, 5, True),
    ]
    for sx, sy, present in bottle_slots:
        if not present:
            continue
        # Rinsed glass neck + round open mouth glint
        c.set(sx, sy, wh[6])
        c.set(sx + 1, sy, gl[6])
        c.set(sx, sy + 1, gl[5])
        c.set(sx + 1, sy + 1, gl[4])
        if sy + 2 <= 7:
            c.set(sx, sy + 2, gl[4])
            c.set(sx + 1, sy + 2, gl[3])

    # Front vertical crate wall (y=9..12) with ribbed pillars & handle slot
    c.rect(3, 9, 19, 12, bl[3])
    c.hline(3, 19, 12, bl[1])
    for rx in (3, 7, 15, 19):
        c.vline(rx, 9, 12, bl[4] if rx < 12 else bl[2])
    # Center oval handle cutout + white retro milk-brand stripe
    c.rect(9, 10, 13, 10, ku[1])
    c.hline(9, 13, 11, wh[5])

    # --- Right: Mini Enamel/Steel Paper-Cap Disposal Bin (x=22..29, y=4..13) ---
    c.rect(22, 5, 29, 13, st[0])
    # Open 3/4 elliptical top mouth (y=4..8) filled with colorful paper bottle caps!
    c.rect(23, 4, 28, 4, st[5])
    c.rect(22, 5, 29, 7, st[4])
    c.rect(23, 5, 28, 7, ku[1])
    # Tiny discarded paper caps inside (white, coffee-orange, fruit-yellow, strawberry-pink, blue)
    c.set(24, 5, bl[4])
    c.set(25, 6, or_[4])
    c.set(27, 5, yl[5])
    c.set(26, 6, pk[4])
    c.set(24, 6, wh[6])
    c.hline(23, 28, 8, wh[6])  # bright front rim
    # Cylindrical bin front body (y=9..12)
    c.rect(23, 9, 28, 12, cw[4])
    c.vline(23, 9, 12, cw[5])
    c.vline(27, 9, 12, cw[3])
    c.vline(28, 9, 12, st[3])
    # Tiny cap-icon decal on front
    c.set(25, 10, bl[3])
    c.set(26, 10, or_[4])

    c.save("jp-j06-milk-crate-return")


# ---------------------------------------------------------------------------
# 3. jp-j06-onsen-pingpong (64x48, 4x3, Class A)
# Beloved Japanese hot-spring inn tradition: classic forest-green regulation
# ping-pong table with white lines, taut net, twin red paddles, and white ball.
# ---------------------------------------------------------------------------

def gen_onsen_pingpong() -> None:
    c = Canvas(64, 48)
    ku = PAL["kuro"]
    st = PAL["steel"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    gr = PAL["green"]
    md = PAL["midori"]
    fo = PAL["foliage"]
    rd = PAL["red"]
    cd = PAL["cedar"]
    nv = PAL["navy"]

    # Ground shadow pool underneath undercarriage & table legs
    c.rect(7, 42, 58, 45, ku[1])
    c.hline(10, 55, 41, ku[1])

    # --- Undercarriage & Folding Steel Legs (y=34..45) ---
    # Rear recessed inner folding legs (darker, shifted upward for 3/4 depth)
    for lx in (16, 27, 36, 47):
        c.rect(lx, 35, lx + 1, 41, st[1])
        c.set(lx, 41, ku[0])
    # Center wheeled carriage caster assembly (foldable tournament table wheels!)
    for wx in (28, 34):
        c.rect(wx, 35, wx + 1, 43, st[2])
        c.rect(wx, 43, wx + 1, 44, ku[0])
        c.set(wx + 1, 42, rd[3])  # red wheel brake lock lever!

    # Diagonal silver folding spreader struts beneath the apron
    for i in range(6):
        c.set(12 + i, 39 - (i // 2), st[3])
        c.set(51 - i, 39 - (i // 2), st[3])
    c.hline(16, 47, 37, st[2])

    # Four sturdy outer front legs (brighter steel, reaching y=44)
    for lx in (9, 21, 41, 53):
        c.rect(lx, 35, lx + 2, 44, st[0])
        c.vline(lx + 1, 35, 43, st[4] if lx in (9, 41) else st[3])
        c.hline(lx, lx + 2, 44, ku[0])

    # --- Strict Orthographic 3/4 Table Top & Apron (x=4..59, y=6..35) ---
    # Outer dark border outline (no trapezoid, vertical sides!)
    c.rect(4, 6, 59, 35, fo[0])

    # Forest-green regulation court surface (x=5..58, y=7..31 -> 25px deep!)
    c.rect(5, 7, 58, 31, gr[2])
    # Smooth full-width matte court lighting (gentle top-to-bottom falloff, no rectangle patch)
    c.rect(6, 8, 57, 13, md[3])
    c.hline(6, 57, 30, md[2])

    # Crisp 1px white regulation outer boundary lines
    c.hline(5, 58, 7, cw[5])
    c.hline(5, 58, 31, wh[6])
    c.vline(5, 7, 31, cw[5])
    c.vline(58, 7, 31, cw[4])

    # Center horizontal white doubles line (y=19)
    c.hline(6, 57, 19, cw[5])

    # Table front thickness & dark navy/steel apron (y=32..34)
    c.hline(5, 58, 32, st[2])
    c.rect(5, 33, 58, 34, nv[1])
    # Small white table manufacturer logo mark on front apron
    c.hline(14, 17, 33, wh[5])
    c.hline(46, 49, 33, wh[5])

    # --- Taut Center Net & Clamp Posts (x=31..32, y=3..33) ---
    # Net shadow cast to the right on the green court
    for ny in range(8, 31):
        c.set(33, ny, gr[1])
        if ny % 2 == 0:
            c.set(34, ny, md[2])
    # Rear clamp post (x=31..32, y=4..7)
    c.rect(31, 4, 32, 7, st[1])
    c.set(31, 4, st[4])
    # Taut vertical net mesh & crisp white top tape (x=31..32, y=4..31)
    for ny in range(4, 31):
        c.set(31, ny, wh[6] if ny < 6 else (cw[4] if ny % 2 == 0 else st[2]))
        c.set(32, ny, cw[5] if ny < 6 else (st[2] if ny % 2 == 0 else gl_or_net(ny)))
    # Crisp sloped/stepped top white net cord from back post (y=4) to front post (y=28)
    for ny in range(5, 29):
        c.set(31, ny, wh[6] if ny % 3 != 0 else cw[4])
    # Front clamp post jutting out at bottom edge (x=30..32, y=28..33)
    c.rect(30, 29, 32, 33, st[1])
    c.vline(31, 28, 32, st[5])
    c.set(31, 28, wh[6])

    # --- Paddle 1 (Left court, red shakehand/penhold rubber + cedar handle) ---
    # Shadow
    c.rect(12, 23, 17, 26, gr[1])
    # Red rubber blade
    c.rect(12, 21, 16, 25, rd[3])
    c.rect(13, 20, 15, 25, rd[4])
    c.set(13, 21, rd[5])
    # Wooden handle angled down-left
    c.set(11, 25, cd[5])
    c.set(10, 26, cd[4])
    c.set(11, 26, cd[3])

    # --- Paddle 2 (Right court, crimson rubber + cedar handle) ---
    c.rect(46, 13, 51, 16, gr[1])
    c.rect(46, 11, 50, 15, rd[3])
    c.rect(47, 11, 49, 14, rd[4])
    c.set(47, 12, rd[5])
    # Wooden handle angled up-right
    c.set(51, 11, cd[5])
    c.set(52, 10, cd[4])
    c.set(51, 12, cd[3])

    # --- Crisp White Ping-Pong Ball mid-bounce on right court ---
    c.rect(40, 18, 41, 18, gr[1])  # contact shadow
    c.rect(39, 15, 40, 16, wh[6])
    c.set(40, 16, cw[4])

    c.save("jp-j06-onsen-pingpong")


def gl_or_net(ny: int) -> tuple[int, int, int, int]:
    return PAL["coolwhite"][3] if ny % 3 == 0 else PAL["steel"][3]


# ---------------------------------------------------------------------------
# 4. jp-j06-massage-chair-ret (32x32, 2x2, Class A)
# Retro Japanese bathhouse coin-operated caramel-brown leather massage recliner
# chair with attached silver 100-yen timer box.
# ---------------------------------------------------------------------------

def gen_massage_chair_ret() -> None:
    c = Canvas(32, 32)
    ku = PAL["kuro"]
    st = PAL["steel"]
    ch = PAL["cha"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    cd = PAL["cedar"]
    rd = PAL["red"]
    wh = PAL["white"]

    # Ground shadow under heavy steel base & coin stand
    c.rect(4, 28, 29, 30, ku[1])
    c.hline(6, 27, 31, ku[0])

    # Heavy retro tubular steel base frame under chair
    c.rect(5, 27, 23, 29, st[1])
    c.hline(6, 22, 28, st[3])

    # --- Backrest (x=6..22, y=2..15) with 5px 3/4 Top Crest! ---
    c.rect(6, 2, 22, 15, dw[0])
    # 5px 3/4 top surface of padded leather headrest/backrest (y=3..7)
    c.rect(7, 3, 21, 7, ch[5])
    c.hline(8, 20, 3, ch[6])
    c.hline(7, 21, 7, cd[6])  # bright front leather Piping ridge!
    # Vertical front backrest face (y=8..15)
    c.rect(7, 8, 21, 15, ch[4])
    # Plush caramel headrest pillow across upper backrest (y=8..10)
    c.rect(9, 8, 19, 10, ch[5])
    c.hline(9, 19, 10, ch[3])
    # Quilted side bolsters
    c.rect(7, 8, 9, 15, ch[4])
    c.vline(8, 8, 14, ch[5])
    c.rect(19, 8, 21, 15, ch[3])
    # Central stitched leather massage channel + twin kneading roller bulges (y=11..15)
    c.rect(10, 11, 18, 15, ch[2])
    # Twin rounded dark-leather massage rollers
    c.rect(11, 11, 13, 13, dw[2])
    c.set(12, 11, ch[4])
    c.rect(15, 11, 17, 13, dw[2])
    c.set(16, 11, ch[4])
    c.hline(11, 13, 14, dw[1])
    c.hline(15, 17, 14, dw[1])

    # --- Deep 3/4 Seat Cushion (x=7..21, y=16..23, 8px deep!) ---
    c.rect(7, 16, 21, 22, ch[4])
    c.rect(8, 16, 20, 17, ch[3])  # backrest crease shadow
    c.hline(8, 20, 19, dw[3])     # tufted horizontal stitch seam
    c.hline(8, 20, 20, ch[5])     # plump front cushion roll highlight
    c.hline(7, 21, 22, ch[6])     # seat front edge
    c.hline(7, 21, 23, dw[2])     # seat front thickness

    # --- Padded Leather & Teak-Wood Armrests (Left x=3..7, Right x=21..25) ---
    for ax, is_left in ((3, True), (21, False)):
        c.rect(ax, 11, ax + 4, 25, dw[0])
        # 6px 3/4 flat padded armrest top (y=12..17)
        c.rect(ax + 1, 12, ax + 3, 17, ch[5] if is_left else ch[4])
        c.hline(ax + 1, ax + 3, 12, ch[6] if is_left else ch[5])
        c.hline(ax + 1, ax + 3, 17, cd[6])
        # Wooden side panel front face (y=18..24)
        c.rect(ax + 1, 18, ax + 3, 24, wd[4] if is_left else wd[3])
        c.vline(ax + 1, 18, 24, wd[5] if is_left else wd[4])
        # Chrome armrest bracket accent
        c.set(ax + 2, 19, st[5])

    # --- Calf / Foot Massage Rest (x=8..20, y=24..29) ---
    c.rect(8, 24, 20, 29, dw[0])
    c.rect(9, 24, 19, 28, ch[3])
    # Twin dark ribbed foot/calf wells
    c.rect(10, 25, 13, 27, ku[1])
    c.hline(10, 13, 26, ku[3])
    c.rect(15, 25, 18, 27, ku[1])
    c.hline(15, 18, 26, ku[3])

    # --- Attached Silver 100-Yen Coin Timer Box on Right Pole (x=25..30, y=9..28) ---
    # Chrome mounting pipe connecting to chair frame
    c.vline(27, 19, 27, st[4])
    c.vline(28, 19, 27, st[2])
    c.hline(24, 27, 24, st[3])
    # Silver coin box (x=25..30, y=9..18) with 4px 3/4 top!
    c.rect(25, 9, 30, 18, st[0])
    c.rect(26, 10, 29, 12, st[5])
    c.hline(26, 29, 12, wh[6])
    # Front face of coin meter
    c.rect(26, 13, 29, 17, st[4])
    c.set(27, 14, rd[4])   # glowing red "100円" active indicator lamp
    c.set(28, 14, ku[0])   # vertical coin insertion slot
    c.set(28, 15, ku[0])
    c.hline(26, 28, 16, st[2])  # coin return flap

    c.save("jp-j06-massage-chair-ret")


# ---------------------------------------------------------------------------
# 5. jp-j06-hairdryer-mirror (48x32, 3x2, Class A)
# Classic Japanese sento vanity counter with twin mirrors, retro tethered hair
# dryers, coin slots, and neat lotion bottles.
# ---------------------------------------------------------------------------

def gen_hairdryer_mirror() -> None:
    c = Canvas(48, 32)
    ku = PAL["kuro"]
    st = PAL["steel"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    gl = PAL["glass"]
    wh = PAL["white"]
    rd = PAL["red"]
    bl = PAL["blue"]
    gr = PAL["green"]
    or_ = PAL["orange"]
    yl = PAL["yellow"]

    # Floor contact shadow
    c.rect(4, 29, 45, 30, ku[1])
    c.hline(5, 44, 31, ku[0])

    # --- Upper Wooden Vanity Backboard & Twin Mirrors (x=3..44, y=1..15) ---
    c.rect(3, 1, 44, 15, dw[1])
    # Top cedar cornice cap (2px slim headboard ledge)
    c.hline(4, 43, 2, cd[5])
    c.hline(4, 43, 3, cd[3])
    # Warm vanity sconce lamps above each mirror
    for lx in (11, 33):
        c.rect(lx, 2, lx + 4, 3, wh[6])
        c.hline(lx + 1, lx + 3, 1, yl[5])

    # Twin Vanity Mirrors (Left x=6..20, Right x=27..41, y=4..14)
    for mx in (6, 27):
        c.rect(mx - 1, 4, mx + 15, 14, wd[2])
        c.rect(mx, 5, mx + 14, 13, gl[5])
        # Subtle mirror depth gradient & crisp diagonal reflection streaks
        c.rect(mx, 5, mx + 14, 6, gl[4])
        c.hline(mx, mx + 14, 13, gl[6])
        for d in range(5):
            c.set(mx + 2 + d, 7 + d, wh[6])
            c.set(mx + 6 + d, 7 + d, gl[6])

    # Center pillar Coin-Operated Hairdryer Timer Unit (x=22..25, y=5..14)
    c.rect(22, 5, 25, 13, st[1])
    c.rect(23, 6, 24, 12, st[5])
    c.set(23, 7, rd[4])   # 20-yen timer lamp
    c.set(24, 7, ku[0])   # coin slot
    c.set(23, 10, rd[4])
    c.set(24, 10, ku[0])

    # Retro Tethered Pistol-Grip Hair Dryers mounted on side holsters + coiled cords!
    # Left hairdryer (classic Showa retro red barrel, x=4..7, y=9..14)
    c.rect(4, 9, 7, 11, rd[4])
    c.set(7, 10, st[5])   # chrome nozzle
    c.vline(5, 12, 13, rd[3])
    # Coiled black tether cord looping to center timer
    for cx, cy in ((5, 14), (6, 15), (19, 14), (21, 13)):
        c.set(cx, cy, ku[1])
    # Right hairdryer (classic retro cream/ivory barrel, x=40..43, y=9..14)
    c.rect(40, 9, 43, 11, cr[5])
    c.set(40, 10, st[5])  # chrome nozzle pointing left
    c.vline(42, 12, 13, cr[3])
    c.set(42, 14, ku[1])
    c.set(26, 13, ku[1])

    # --- Deep 3/4 Vanity Countertop (x=2..45, y=15..21 -> 7px deep top plane!) ---
    c.rect(2, 15, 45, 22, dw[1])
    c.rect(3, 15, 44, 20, cr[5])
    c.hline(3, 44, 15, cr[4])   # rear counter wall shadow
    c.hline(3, 44, 20, wh[6])   # bright 1px front counter edge!
    c.hline(3, 44, 21, cd[2])   # under-counter lip shadow

    # Neat Sento Amenities sitting on the 7px 3/4 Countertop:
    # Left cluster: Emerald green hair-tonic bottle + blue skin-lotion bottle
    c.rect(9, 13, 10, 17, gr[3])
    c.set(9, 13, wh[6])
    c.set(9, 15, gr[4])
    c.rect(12, 14, 13, 17, bl[4])
    c.set(12, 13, st[5])
    # Center white tissue box (x=21..26, y=15..18) with puff of white tissue!
    c.rect(21, 16, 26, 18, cw_col := PAL["coolwhite"][4])
    c.hline(21, 26, 16, wh[6])
    c.set(23, 14, wh[6])
    c.set(24, 15, wh[6])
    # Right cluster: Citrus skin milk bottle + pink lotion + comb dish
    c.rect(31, 14, 32, 17, or_[4])
    c.set(31, 13, wh[6])
    c.rect(34, 14, 35, 17, PAL["pink"][4])
    c.set(34, 13, wh[5])
    c.rect(37, 17, 40, 18, cd[4])  # small wooden comb tray

    # --- Lower Cedar Cabinet, Drawers & Open Cubby Legs (x=3..44, y=22..29) ---
    c.rect(3, 22, 44, 29, dw[1])
    # Left & right drawer boxes, open kneehole / towel-basket shelf in center
    c.rect(4, 22, 16, 27, cd[4])
    c.box_outline(5, 23, 15, 26, cd[2])
    c.hline(9, 11, 24, st[5])  # drawer pull

    c.rect(31, 22, 43, 27, cd[4])
    c.box_outline(32, 23, 42, 26, cd[2])
    c.hline(36, 38, 24, st[5])

    # Center lower slatted shelf holding folded white towels / wicker basket
    c.rect(17, 22, 30, 27, ku[1])
    c.hline(17, 30, 27, cd[3])
    # Small rattan basket of clean towels inside cubby
    c.rect(20, 24, 27, 26, PAL["straw"][3])
    c.hline(21, 26, 23, wh[5])

    # Sturdy outer & inner wooden legs touching y=29
    for lx in (4, 15, 31, 42):
        c.rect(lx, 28, lx + 1, 29, cd[3])

    c.save("jp-j06-hairdryer-mirror")


# ---------------------------------------------------------------------------
# 6. jp-j06-water-cooler-sento (16x32, 1x2, Class A)
# Clean brushed-steel Japanese bathhouse cold drinking-water fountain dispenser
# with white paper-cup tube beside it.
# ---------------------------------------------------------------------------

def gen_water_cooler_sento() -> None:
    c = Canvas(16, 32)
    ku = PAL["kuro"]
    st = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    bl = PAL["blue"]
    gl = PAL["glass"]

    # Ground contact shadow
    c.rect(3, 29, 14, 30, ku[1])
    c.hline(3, 12, 31, ku[0])

    # --- Main Brushed-Steel Fountain Column (x=2..11, y=4..29) ---
    c.rect(2, 4, 11, 29, st[0])

    # 3/4 Recessed Top Basin (y=4..10, 7px deep Class A top!)
    c.rect(3, 4, 10, 10, st[5])
    # Sunken dark stainless catch-drain basin inside top rim
    c.rect(4, 5, 9, 8, st[2])
    c.set(5, 7, ku[1])
    c.set(7, 7, ku[1])
    # Chrome arched drinking spout at top-right of basin + sparkling water arc!
    c.vline(9, 3, 5, st[6])
    c.set(8, 3, wh[6])
    c.set(7, 5, gl[6])
    c.set(6, 6, gl[5])
    # Bright blue push-water button on front-left of top deck
    c.set(4, 9, bl[4])
    # Crisp 1px front ridge highlight + 1px shadow eave
    c.hline(3, 10, 10, wh[6])
    c.hline(3, 10, 11, st[2])

    # Brushed-Steel Vertical Front Body (y=12..28)
    for y in range(12, 28):
        c.set(3, y, st[5])
        c.set(4, y, st[5] if y < 20 else st[4])
        c.set(5, y, st[4])
        c.set(6, y, st[4])
        c.set(7, y, st[4])
        c.set(8, y, st[3])
        c.set(9, y, st[3])
        c.set(10, y, st[2])

    # Classic Japanese Blue "冷水" (Cold Water) Plate (x=4..9, y=13..16)
    c.rect(4, 13, 9, 16, bl[3])
    c.set(5, 14, wh[6])
    c.set(6, 15, gl[6])
    c.set(8, 14, wh[6])
    c.set(8, 15, wh[5])

    # Lower Condenser Louver Slots (y=20..26)
    for ly in (20, 22, 24, 26):
        c.hline(4, 9, ly, st[1])
        c.hline(4, 8, ly + 1, st[3])

    # Dark rubberized plinth base (y=28..29)
    c.rect(2, 28, 11, 29, ku[1])
    c.hline(3, 10, 28, st[1])

    # --- Attached White Paper-Cup Dispenser Tube on Right Side (x=12..14, y=5..19) ---
    # Mounting bracket
    c.set(11, 9, st[3])
    c.set(11, 16, st[3])
    # Blue dust cap on top of tube (y=5..6)
    c.rect(12, 5, 14, 6, bl[3])
    c.set(12, 5, bl[4])
    # Clear cylinder packed with stacked white paper cups (y=7..17)
    for y in range(7, 18):
        c.set(12, y, wh[6] if y % 2 == 1 else gl[6])
        c.set(13, y, wh[5] if y % 2 == 1 else cw[4])
        c.set(14, y, st[3])
    # Bottom cup pull-cone poking out at y=18..19
    c.rect(12, 18, 14, 18, st[4])
    c.set(13, 19, wh[6])

    c.save("jp-j06-water-cooler-sento")


# ---------------------------------------------------------------------------
# 7. jp-j06-icecream-freezer (32x32, 2x2, Class A)
# Inviting glass-top Japanese sento lobby ice-cream chest freezer displaying
# colorful popsicles, monaka wafers, and mini price tags.
# ---------------------------------------------------------------------------

def gen_icecream_freezer() -> None:
    c = Canvas(32, 32)
    ku = PAL["kuro"]
    st = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    bl = PAL["blue"]
    gl = PAL["glass"]
    rd = PAL["red"]
    or_ = PAL["orange"]
    yl = PAL["yellow"]
    pk = PAL["pink"]
    gr = PAL["green"]
    cr = PAL["cream"]
    cd = PAL["cedar"]

    # Ground contact shadow
    c.rect(3, 29, 30, 30, ku[1])
    c.hline(4, 29, 31, ku[0])

    # --- Rear Mini Price-Tag & Flavor Header Rail (x=3..28, y=2..5) ---
    c.rect(3, 2, 28, 5, bl[2])
    c.hline(4, 27, 2, bl[4])
    # Cute mini colorful price tags along top rail (100円 / 150円 cards!)
    for tx, tc in ((5, yl[5]), (10, wh[6]), (15, pk[5]), (20, gl[6]), (24, or_[5])):
        c.rect(tx, 3, tx + 2, 4, tc)
        c.set(tx + 1, 3, rd[4] if tc == wh[6] else wh[6])

    # --- Main Chest Freezer Box (x=2..29, y=6..29) ---
    c.rect(2, 6, 29, 29, st[0])

    # --- Deep 3/4 Sliding-Glass Top Surface (y=6..18 -> 13px deep top!) ---
    # Molded sky-blue & cool-white insulated freezer collar
    c.rect(3, 6, 28, 17, bl[4])
    c.hline(3, 28, 6, bl[5])
    c.box_outline(4, 7, 27, 16, cw[5])

    # Frosty dark-chilled interior showcase well (x=5..26, y=8..15)
    c.rect(5, 8, 26, 15, gl[2])
    # White wire basket dividers splitting 4 neat treat compartments
    for dx in (10, 15, 21):
        c.vline(dx, 8, 15, cw[4])

    # Compartment 1 (x=5..9): Iconic Soda-Blue Popsicles (Garigari-kun style!)
    c.rect(6, 9, 9, 11, gl[6])
    c.rect(6, 12, 9, 14, bl[5])
    c.set(7, 14, cd[5])  # wooden popsicle stick tip

    # Compartment 2 (x=11..14): Golden Waffle-Grid Vanilla Monaka Wafers!
    c.rect(11, 9, 14, 11, cr[5])
    c.set(12, 10, cd[4])
    c.set(14, 10, cd[4])
    c.rect(11, 13, 14, 14, cr[4])
    c.set(12, 13, cr[6])

    # Compartment 3 (x=16..20): Strawberry & Melon Ice Bars
    c.rect(16, 9, 19, 11, pk[5])
    c.set(20, 10, cd[5])
    c.rect(16, 12, 19, 14, gr[4])
    c.set(17, 13, gr[5])
    c.set(20, 13, cd[5])

    # Compartment 4 (x=22..26): Mandarin Orange & Red-Bean Azuki Bars
    c.rect(22, 9, 25, 11, or_[4])
    c.set(22, 9, yl[5])
    c.rect(22, 12, 25, 14, PAL["maple"][4])
    c.set(23, 13, pk[4])

    # Twin sliding glass pane center seal & diagonal specular glass glints
    c.vline(15, 7, 16, cw[5])
    c.vline(6, 10, 13, st[4])   # left slide handle bar
    c.vline(25, 10, 13, st[4])  # right slide handle bar
    for d in range(3):
        c.set(7 + d, 9 + d, wh[6])
        c.set(18 + d, 10 + d, wh[6])

    # Crisp 1px front freezer rim highlight + 1px under-collar shadow
    c.hline(3, 28, 17, wh[6])
    c.hline(3, 28, 18, cw[2])

    # --- Front White Enamel Freezer Body (y=19..28) ---
    c.rect(3, 19, 28, 28, wh[5])
    c.vline(3, 19, 28, wh[6])
    c.vline(28, 19, 28, cw[3])
    c.hline(3, 28, 28, cw[3])

    # Cheerful Retro Blue & Red "ICE" Wave Graphic across front panel
    c.hline(5, 26, 21, bl[4])
    c.hline(7, 24, 22, bl[5])
    # Red popsicle/ice logo badge in center (x=12..19, y=22..25)
    c.rect(12, 22, 19, 25, rd[4])
    c.hline(13, 18, 23, wh[6])
    c.set(15, 24, yl[5])
    # Small corner temperature gauge & vent on bottom right
    c.rect(23, 25, 26, 27, st[2])
    c.set(24, 26, gr[4])

    # Caster wheels at bottom corners
    c.rect(4, 29, 6, 29, ku[0])
    c.rect(25, 29, 27, 29, ku[0])

    c.save("jp-j06-icecream-freezer")


# ---------------------------------------------------------------------------
# 8. jp-j06-lounge-tatami-bench (48x32, 3x2, Class A)
# Relaxing Japanese bathhouse post-soak tatami-topped wooden lounge bench with
# green-bordered rush mat and manga/magazine basket.
# ---------------------------------------------------------------------------

def gen_lounge_tatami_bench() -> None:
    c = Canvas(48, 32)
    ku = PAL["kuro"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    sw = PAL["straw"]
    ms = PAL["moss"]
    md = PAL["midori"]
    gr = PAL["green"]
    wh = PAL["white"]
    rd = PAL["red"]
    bl = PAL["blue"]
    yl = PAL["yellow"]
    or_ = PAL["orange"]

    # Ground contact shadow underneath bench & magazine basket
    c.rect(3, 27, 46, 29, ku[1])
    c.hline(5, 35, 30, ku[0])
    c.hline(38, 45, 30, ku[0])

    # --- Tatami-Topped Wooden Lounge Bench (x=2..36, y=8..28) ---
    # Recessed rear legs & slatted wooden under-shelf (3/4 depth under bench!)
    for rlx in (5, 18, 31):
        c.rect(rlx, 22, rlx + 1, 26, dw[2])
    # Wooden under-bench shoe/stretcher slats connecting front & back legs
    c.hline(6, 32, 25, wd[3])
    c.hline(6, 32, 26, dw[2])

    # Main bench top slab & cedar frame (x=2..36, y=8..22)
    c.rect(2, 8, 36, 22, dw[1])

    # --- 11px Deep 3/4 Woven Tatami Mat Top (x=3..35, y=9..19) ---
    # Rear & Front dark-green brocade Tatami-beri cloth borders (y=9..10 & y=18..19)
    for by in (9, 10, 18, 19):
        c.hline(3, 35, by, md[2] if by in (9, 18) else md[1])
    # Subtle gold/sage brocade pattern dots along the green heri border
    for hx in range(4, 35, 3):
        c.set(hx, 9, md[4])
        c.set(hx + 1, 18, md[4])

    # Continuous woven igusa rush-grass tatami field (y=11..17, subtle middle mat seam at x=19)
    for ty in range(11, 18):
        for tx in range(3, 36):
            if tx == 19:
                c.set(tx, ty, sw[3] if ty % 2 == 0 else ms[3])
                continue
            is_right_mat = tx > 19
            if (tx + ty * 2) % 5 == 0:
                col = ms[4] if not is_right_mat else sw[4]
            elif ty % 2 == 0:
                col = sw[4] if not is_right_mat else ms[5]
            else:
                col = ms[5] if not is_right_mat else sw[5]
            c.set(tx, ty, col)

    # Small round paper Uchiwa summer fan + folded white sento towel on tatami!
    c.rect(8, 13, 11, 15, wh[6])
    c.hline(9, 10, 12, wh[6])
    c.hline(9, 10, 16, wh[5])
    c.rect(9, 13, 10, 14, rd[4])  # classic red sun circle motif on uchiwa
    c.set(7, 15, cd[4])           # bamboo fan handle
    c.set(6, 16, cd[3])
    # Neatly folded white post-bath hand towel on right side of tatami
    c.rect(25, 13, 30, 15, wh[6])
    c.hline(25, 30, 15, PAL["coolwhite"][4])
    c.set(29, 14, bl[4])          # tiny blue sento crest stripe on towel

    # Warm Hinoki/Cedar Wooden Front Apron below tatami (y=20..22)
    c.hline(3, 35, 20, cd[6])  # crisp 1px front wood bevel highlight!
    c.hline(3, 35, 21, cd[4])
    c.hline(3, 35, 22, wd[2])

    # Three sturdy front square cedar legs (y=23..28)
    for flx in (4, 18, 32):
        c.rect(flx, 23, flx + 2, 28, dw[1])
        c.vline(flx, 23, 28, cd[5])
        c.vline(flx + 1, 23, 28, cd[4])
        c.hline(flx, flx + 2, 28, dw[0])

    # --- Woven Rattan Manga & Magazine Basket Stand beside bench (x=37..45, y=11..28) ---
    c.rect(37, 12, 45, 28, dw[1])
    # 6px 3/4 Open Basket Mouth (y=12..17) stuffed with colorful manga & magazines!
    c.rect(38, 12, 44, 17, dw[2])
    # Upright Showa manga tankobon spines & sento weekly magazines peeking out (y=10..16)
    # Book 1: Red spine manga
    c.rect(38, 11, 39, 16, rd[4])
    c.set(38, 11, wh[6])
    # Book 2: Blue magazine taller
    c.rect(40, 10, 41, 16, bl[4])
    c.set(40, 10, wh[5])
    c.set(41, 12, yl[5])
    # Book 3: Yellow/orange comic magazine
    c.rect(42, 11, 43, 16, yl[5])
    c.set(42, 13, or_[4])
    # Book 4: Green spine
    c.vline(44, 12, 16, gr[4])

    # Front rim of woven rattan basket (y=17)
    c.hline(38, 44, 17, cd[6])
    # Woven rattan basket front body (y=18..27) with alternating basketweave
    for by in range(18, 28):
        for bx in range(38, 45):
            if by == 22:
                c.set(bx, by, wd[3])  # horizontal braided band
            elif (bx + by) % 2 == 0:
                c.set(bx, by, cd[5] if bx < 42 else cd[4])
            else:
                c.set(bx, by, sw[3] if bx < 43 else wd[3])

    c.save("jp-j06-lounge-tatami-bench")


# ---------------------------------------------------------------------------
# 9. jp-j06-sauna-stove-wood (32x32, 2x2, Class A)
# Warm cedar-fenced Japanese bathhouse dry sauna electric stone heater piled
# with glowing dark lava rocks, wooden water ladle, and wall hourglass.
# ---------------------------------------------------------------------------

def gen_sauna_stove_wood() -> None:
    c = Canvas(32, 32)
    ku = PAL["kuro"]
    st = PAL["steel"]
    ap = PAL["asphalt"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    rd = PAL["red"]
    or_ = PAL["orange"]
    yl = PAL["yellow"]
    gl = PAL["glass"]
    wh = PAL["white"]

    # Ground shadow
    c.rect(3, 28, 30, 30, ku[1])
    c.hline(4, 29, 31, ku[0])

    # --- Cedar Corner Mounting Post & Wall-Mounted 12-Min Sauna Hourglass (x=24..29, y=1..20) ---
    # Anchored vertical cedar mounting post connecting hourglass cleanly down to stove & bucket
    c.rect(25, 1, 29, 20, dw[1])
    c.rect(26, 11, 28, 19, cd[3])
    c.vline(26, 11, 19, cd[4])
    c.hline(24, 25, 8, cd[4])  # cross-brace joining stove guard rail
    # Hourglass wooden frame (y=1..10)
    c.rect(25, 1, 29, 10, dw[2])
    c.hline(25, 29, 1, cd[5])
    c.hline(25, 29, 10, cd[5])
    c.vline(25, 2, 9, cd[4])
    c.vline(29, 2, 9, cd[3])
    # Glass hourglass bulbs & golden sand trickling
    c.rect(26, 2, 28, 4, gl[5])
    c.set(27, 4, yl[5])   # remaining sand in top bulb
    c.set(27, 5, wh[6])   # narrow glass waist
    c.rect(26, 6, 28, 9, gl[5])
    c.set(27, 6, or_[4])  # falling sand stream
    c.hline(26, 28, 8, yl[5])
    c.hline(26, 28, 9, or_[4])

    # --- Rear & Side Cedar Guard Fence Rails (behind stove, x=2..24, y=6..18) ---
    # Rear top cedar rail
    c.rect(2, 6, 24, 8, cd[4])
    c.hline(3, 23, 6, cd[5])
    # Left & right side 3/4 cedar guard rails receding back-to-front (y=6..18)
    c.rect(2, 6, 4, 28, dw[1])
    c.vline(3, 7, 17, cd[5])
    c.rect(22, 6, 24, 28, dw[1])
    c.vline(23, 7, 17, cd[4])

    # --- Electric Dry Sauna Heater Body & Glowing Lava Rock Bed (x=5..21, y=7..27) ---
    c.rect(5, 8, 21, 27, st[0])
    # 9px Deep 3/4 Open Stone Tray Top (x=5..21, y=7..15)
    c.rect(5, 7, 21, 15, st[3])
    c.rect(6, 8, 20, 14, ku[1])

    # Glowing red-orange electric heating coils deep beneath the basalt rocks
    for gx, gy, gc in (
        (8, 10, rd[4]), (9, 11, or_[4]), (10, 12, yl[5]),
        (13, 9, or_[3]), (14, 11, or_[5]), (15, 13, rd[4]),
        (17, 10, or_[4]), (18, 12, rd[3]), (11, 13, or_[4]),
    ):
        c.set(gx, gy, gc)

    # Piled dark volcanic basalt / lava rocks (varied 2x2 and 3x2 rounded stone chunks)
    lava_rocks = [
        (7, 7, ap[3], ap[2]), (10, 7, ap[4], ap[2]), (14, 7, ap[3], ku[2]), (17, 8, ap[3], ap[1]),
        (6, 9, ap[4], ap[2]), (11, 9, ap[3], ku[2]), (15, 9, ap[4], ap[2]),
        (8, 11, ap[3], ku[2]), (12, 11, ap[4], ap[2]), (16, 11, ap[3], ku[2]), (19, 10, ap[2], ku[1]),
        (7, 13, ap[2], ku[2]), (10, 13, ap[3], ap[1]), (14, 12, ap[3], ku[2]), (17, 13, ap[2], ku[1]),
    ]
    for rx, ry, r_hi, r_lo in lava_rocks:
        c.set(rx, ry, r_hi)
        c.set(rx + 1, ry, r_lo)
        if ry + 1 <= 14:
            c.set(rx, ry + 1, r_lo)

    # Steel stove front rim & dark brushed steel housing visible behind cedar slats
    c.hline(5, 21, 15, st[5])
    c.rect(6, 16, 20, 26, st[2])
    for vy in (17, 21, 25):
        c.hline(8, 18, vy, ku[1])
    # Glowing red heater-on pilot lamp & warm coil glow through lower vent
    c.set(9, 21, or_[4])
    c.set(13, 21, or_[3])
    c.set(17, 21, rd[4])

    # --- Front Protective Cedar Wood Slatted Fence (x=2..24, y=17..28) ---
    # Corner cedar posts (front-left x=2..4, front-right x=22..24) + center post x=12..13
    for px in (2, 12, 22):
        pw = 2 if px != 12 else 1
        c.rect(px, 16, px + pw, 28, dw[1])
        c.vline(px, 16, 28, cd[5])
        if pw == 2:
            c.vline(px + 1, 16, 28, cd[4])
        c.set(px, 16, cd[6])

    # Two horizontal front cedar guard rails (y=18..19 and y=23..24) leaving stove visible!
    for ry in (18, 23):
        c.hline(3, 23, ry, cd[6])
        c.hline(3, 23, ry + 1, cd[4])

    # --- Wooden Löyly Water Bucket & Ladle at Front-Right (x=21..30, y=19..29) ---
    # Wooden ladle handle jutting diagonally up-right out of the bucket!
    c.set(28, 18, cd[6])
    c.set(29, 17, cd[5])
    c.set(30, 16, cd[4])
    # Cedar bucket with 4px 3/4 elliptical water top (x=21..29, y=20..29)
    c.rect(21, 20, 29, 29, dw[1])
    c.rect(22, 20, 28, 23, cd[6])
    c.rect(23, 21, 27, 22, gl[5])  # clear water inside bucket
    c.set(26, 21, cd[5])           # ladle bowl resting in water
    # Cedar stave front & dark copper hoop bands
    for bx in range(22, 29):
        tone = cd[5] if bx < 25 else (cd[4] if bx < 27 else wd[3])
        c.vline(bx, 24, 28, tone)
    c.hline(22, 28, 25, dw[2])
    c.hline(22, 28, 28, dw[2])

    c.save("jp-j06-sauna-stove-wood")


# ---------------------------------------------------------------------------
# 10. jp-j06-cold-plunge-tub (48x32, 3x2, Class A)
# Crisp pale-blue ceramic-tiled Japanese sauna cold-plunge bath (mizuburo)
# overflowing with crystal-clear chilled water.
# ---------------------------------------------------------------------------

def gen_cold_plunge_tub() -> None:
    c = Canvas(48, 32)
    ku = PAL["kuro"]
    st = PAL["steel"]
    tl = PAL["tile"]
    gl = PAL["glass"]
    bl = PAL["blue"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]

    # Wet dark drainage grate & floor shadow around overflowing mizuburo
    c.rect(3, 29, 45, 30, st[1])
    for gx in range(4, 45, 2):
        c.set(gx, 29, st[3])
    c.hline(4, 44, 31, ku[0])

    # --- Outer Ceramic-Tiled Tub Structure (x=3..44, y=4..28) ---
    c.rect(3, 4, 44, 28, tl[0])

    # --- 3/4 Pale-Blue Mosaic Tile Coping Rim (Back y=4..6, Sides x=3..6 & 41..44, Front y=18..21) ---
    c.rect(4, 5, 43, 21, cw[5])
    # Subtle pale-blue & cool-white ceramic tile grid on top coping rim
    for ry in range(5, 22):
        for rx in range(4, 44):
            if 7 <= rx <= 40 and 7 <= ry <= 17:
                continue  # inner water basin
            is_grout = (rx % 4 == 0) or (ry % 3 == 0)
            if is_grout:
                c.set(rx, ry, tl[5])
            else:
                c.set(rx, ry, wh[6] if (rx + ry) % 5 == 0 else cw[5])

    # Inner dark tile outline framing the chilled water basin
    c.box_outline(7, 7, 40, 17, tl[2])

    # --- Crystal-Clear Chilled Water Basin (x=8..39, y=8..17 -> 10px visible water plane!) ---
    # Submerged rear tiled bench/wall visible through icy clear water (y=8..9)
    for wx in range(8, 40):
        c.set(wx, 8, tl[3] if wx % 4 != 0 else tl[2])
        c.set(wx, 9, gl[3] if wx % 4 != 0 else tl[3])

    # Crisp icy cerulean/turquoise chilled water body (y=10..17, zero hot steam!)
    for wy in range(10, 18):
        for wx in range(8, 40):
            if wy <= 11:
                col = gl[4]
            elif wy <= 14:
                col = gl[5]
            else:
                col = gl[6] if (wx + wy) % 6 == 0 else gl[5]
            # Submerged mosaic tile grid faintly refracted in clear water
            if wx % 4 == 0 and wy >= 11:
                col = gl[4] if wy < 15 else bl[5]
            c.set(wx, wy, col)

    # Crisp horizontal icy water surface glints & concentric ripples around spout
    c.hline(19, 28, 11, wh[6])
    c.hline(17, 30, 13, gl[6])
    c.hline(11, 16, 14, wh[6])
    c.hline(32, 37, 15, wh[6])
    c.hline(21, 26, 16, wh[6])

    # --- Stainless-Steel Chilled Water Box Spout at Rear Center (x=21..26, y=2..10) ---
    c.rect(21, 2, 26, 7, st[1])
    c.rect(22, 3, 25, 5, st[5])
    c.hline(22, 25, 3, wh[6])
    # Pouring icy water cascade + foamy splash at y=6..10
    c.rect(22, 6, 25, 10, gl[6])
    c.vline(23, 6, 10, wh[6])
    c.vline(24, 7, 10, wh[6])
    c.set(21, 10, wh[6])
    c.set(26, 10, wh[6])

    # --- Stainless-Steel Entry Safety Grab Rail on Left Rim (x=5..10, y=2..9) ---
    c.vline(5, 3, 8, st[5])
    c.vline(10, 4, 9, st[4])
    c.hline(5, 10, 2, wh[6])
    c.hline(5, 10, 3, st[4])
    c.set(5, 9, st[2])
    c.set(10, 10, st[2])

    # Crisp 1px wet front coping ridge highlight (y=21)
    c.hline(4, 43, 21, wh[6])

    # --- Vertical Tiled Front Exterior Wall (x=4..43, y=22..28) ---
    for fy in range(22, 29):
        for fx in range(4, 44):
            if fy == 22:
                # Cobalt-blue decorative accent mosaic border strip under rim!
                c.set(fx, fy, bl[2] if fx % 2 == 0 else bl[3])
            elif fy == 28:
                c.set(fx, fy, tl[2])
            else:
                is_grout = (fx % 4 == 0) or (fy == 25)
                if is_grout:
                    c.set(fx, fy, tl[3])
                else:
                    c.set(fx, fy, tl[6] if fy < 25 else tl[5])

    # Refreshing chilled-water overflow trickle streaks glistening down front tiles!
    for ox in (13, 23, 24, 34):
        c.vline(ox, 21, 26, gl[6])
        c.set(ox, 22, wh[6])
        c.set(ox, 28, wh[6])  # tiny splash droplet hitting drainage grate

    c.save("jp-j06-cold-plunge-tub")


# ---------------------------------------------------------------------------
# QA 4x Contact Sheet Builder (matching J06 batch layout)
# ---------------------------------------------------------------------------

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j06-milk-fridge-sento", 2, 3, "A"),
    ("jp-j06-milk-crate-return", 2, 1, "C"),
    ("jp-j06-onsen-pingpong", 4, 3, "A"),
    ("jp-j06-massage-chair-ret", 2, 2, "A"),
    ("jp-j06-hairdryer-mirror", 3, 2, "A"),
    ("jp-j06-water-cooler-sento", 1, 2, "A"),
    ("jp-j06-icecream-freezer", 2, 2, "A"),
    ("jp-j06-lounge-tatami-bench", 3, 2, "A"),
    ("jp-j06-sauna-stove-wood", 2, 2, "A"),
    ("jp-j06-cold-plunge-tub", 3, 2, "A"),
]


def build_preview_4x() -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 300, 272
    header_h = 44
    scale = 4

    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J06 Onsen, Ryokan & Sento - Batch j06_b03 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 10 + (200 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 86, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 76, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 114, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 114, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j06-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 26),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_milk_fridge_sento()
    gen_milk_crate_return()
    gen_onsen_pingpong()
    gen_massage_chair_ret()
    gen_hairdryer_mirror()
    gen_water_cooler_sento()
    gen_icecream_freezer()
    gen_lounge_tatami_bench()
    gen_sauna_stove_wood()
    gen_cold_plunge_tub()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
