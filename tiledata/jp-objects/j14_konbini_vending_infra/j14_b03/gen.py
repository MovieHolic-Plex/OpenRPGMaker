#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Generator for J14 Japanese Konbini, Vending & Daily Infra — Batch j14_b03
(콘비니 외관·간판·야간 조명·주차장 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned storefront facade, bike rack, smoking stand, lockers)
  - True 3/4 top-down orthographic RPG perspective matching Form-Class A/B/C rules
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to fable-city.json."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def drop_shadow(self, x1: int, y1: int, x2: int, y2: int, c: RGBA | None = None) -> None:
        sh = c if c is not None else P["pavement"][0]
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, sh)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


def draw_tiny_24h(c: Canvas, x: int, y: int, fg: RGBA, shadow: RGBA | None = None) -> None:
    """Draw a crisp 11x5 pixel '24H' bitmap starting at (x, y)."""
    # '2' (3x5) at x..x+2
    pts_2 = [
        (0, 0), (1, 0), (2, 0),
        (2, 1),
        (0, 2), (1, 2), (2, 2),
        (0, 3),
        (0, 4), (1, 4), (2, 4),
    ]
    # '4' (3x5) at x+4..x+6
    pts_4 = [
        (4, 0), (6, 0),
        (4, 1), (6, 1),
        (4, 2), (5, 2), (6, 2),
        (6, 3),
        (6, 4),
    ]
    # 'H' (3x5) at x+8..x+10
    pts_h = [
        (8, 0), (10, 0),
        (8, 1), (10, 1),
        (8, 2), (9, 2), (10, 2),
        (8, 3), (10, 3),
        (8, 4), (10, 4),
    ]
    all_pts = pts_2 + pts_4 + pts_h
    if shadow is not None:
        for dx, dy in all_pts:
            c.set(x + dx + 1, y + dy + 1, shadow)
    for dx, dy in all_pts:
        c.set(x + dx, y + dy, fg)


# ==============================================================================
# 1. jp-j14-konbini-pole-sgn (2x4 = 32x64, Class A)
# Tall illuminated Japanese convenience-store roadside pylon sign displaying
# tri-color orange-green-red horizontal stripes and glowing '24H' badge.
# ==============================================================================
def gen_konbini_pole_sgn() -> None:
    c = Canvas(32, 64)
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    or_ = P["orange"]
    gr = P["green"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    cn = P["concrete"]

    # Bottom-right contact shadow
    c.drop_shadow(9, 59, 26, 62)

    # --- Concrete & Steel Anchor Base Pedestal (x=7..24, y=52..61, Class A 5px top) ---
    c.stroke_rect(7, 52, 24, 61, cn[0])
    # 5px 3/4 top surface (y=52..56)
    c.fill_rect(8, 53, 23, 56, cn[4])
    c.hline(8, 23, 52, cn[5])
    c.vline(8, 53, 56, cn[5])
    c.hline(8, 23, 57, cn[6])     # 1px front bevel ridge
    c.hline(8, 23, 58, cn[2])     # 1px under-lip shadow
    c.fill_rect(8, 59, 23, 60, cn[3])
    c.vline(8, 58, 60, cn[4])
    c.vline(23, 58, 60, cn[1])

    # Steel flange plate & 4 anchor bolts on pedestal top
    c.fill_rect(10, 53, 21, 56, st[3])
    c.hline(10, 21, 53, st[5])
    for bx, by in ((11, 54), (20, 54), (11, 56), (20, 56)):
        c.set(bx, by, st[1])
        c.set(bx, by - 1, st[6])

    # --- Heavy Cylindrical Steel Pylon Mast (x=13..18, y=29..55) ---
    for y in range(29, 56):
        c.set(13, y, st[1])
        c.set(14, y, st[5])
        c.set(15, y, st[6])       # left-center specular highlight
        c.set(16, y, st[4])
        c.set(17, y, st[2])
        c.set(18, y, kr[1])
    # Cast shadow right below upper lightbox & mid sub-sign
    c.hline(13, 18, 30, kr[1])
    c.hline(13, 18, 47, kr[1])

    # --- Mid-Height Illuminated Sub-Sign: ATM / 酒・たばこ / P Arrow (x=6..25, y=34..46) ---
    c.stroke_rect(6, 34, 25, 46, st[1])
    # 4px 3/4 top hood (y=34..37)
    c.fill_rect(7, 35, 24, 37, st[4])
    c.hline(7, 24, 34, st[6])
    c.hline(7, 24, 38, st[5])     # front lip
    # Glowing service sub-badges (y=39..45)
    c.fill_rect(7, 39, 24, 45, wh[6])
    # Left half: Blue 'P' parking arrow badge
    c.fill_rect(8, 40, 14, 44, bl[3])
    c.vline(9, 41, 43, wh[6])     # 'P' stem
    c.hline(10, 11, 41, wh[6])
    c.hline(10, 11, 42, wh[6])
    c.set(13, 42, yl[5])          # yellow parking arrow tip
    c.set(12, 41, yl[5])
    c.set(12, 43, yl[5])
    # Right half: Red '酒' (Liquor) & Green 'ATM' mini badges
    c.fill_rect(16, 40, 19, 44, rd[3])
    c.hline(17, 18, 41, wh[6])
    c.hline(17, 18, 43, wh[5])
    c.fill_rect(20, 40, 23, 44, gr[3])
    c.hline(21, 22, 41, wh[6])
    c.hline(21, 22, 43, yl[5])

    # --- Upper Main Illuminated Konbini Lightbox Cabinet (x=3..28, y=2..29, Class A) ---
    c.stroke_rect(3, 2, 28, 29, st[1])
    # 6px deep 3/4 top metal housing cap (y=2..7)
    c.fill_rect(4, 3, 27, 6, st[4])
    c.hline(4, 27, 2, st[5])
    c.hline(4, 27, 3, st[6])      # top-left bright bevel
    c.vline(4, 3, 6, st[5])
    c.vline(27, 3, 6, st[2])
    # Weather seam & maintenance clips on roof cap
    c.hline(6, 25, 5, st[3])
    c.set(8, 4, st[6])
    c.set(23, 4, st[6])
    # 1px crisp front brow + 1px eave shadow
    c.hline(4, 27, 7, wh[6])
    c.hline(4, 27, 8, st[2])

    # Brushed aluminum outer sign frame (y=9..28)
    c.stroke_rect(4, 9, 27, 28, st[4])
    c.vline(4, 9, 28, st[5])
    c.vline(27, 9, 28, st[2])

    # Glowing Backlit Acrylic Sign Face (x=5..26, y=10..27)
    c.fill_rect(5, 10, 26, 27, wh[6])
    c.hline(5, 26, 10, cw[4])     # inner top frame recess

    # Iconic Tri-Color Konbini Stripes + Store Emblem (y=11..19)
    # Top Orange Stripe (y=11..12)
    c.hline(5, 26, 11, or_[5])
    c.hline(5, 26, 12, or_[4])
    # White breathing line (y=13)
    c.hline(5, 26, 13, wh[6])
    # Middle Emerald Green Stripe (y=14..15)
    c.hline(5, 26, 14, gr[4])
    c.hline(5, 26, 15, gr[3])
    # White breathing line (y=16)
    c.hline(5, 26, 16, wh[6])
    # Bottom Crimson Red Stripe (y=17..18)
    c.hline(5, 26, 17, rd[4])
    c.hline(5, 26, 18, rd[3])

    # Central crisp white/gold shield emblem overlaid across tri-color bands (x=12..19, y=12..17)
    c.fill_rect(12, 12, 19, 17, wh[6])
    c.stroke_rect(12, 12, 19, 17, cw[3])
    c.fill_rect(14, 13, 17, 16, or_[4])
    c.hline(14, 17, 14, gr[3])
    c.hline(15, 16, 15, rd[3])

    # Glowing Lower '24H' Badge Section (x=6..25, y=20..26)
    c.fill_rect(6, 20, 25, 26, gr[3])
    c.hline(6, 25, 20, gr[4])
    c.hline(6, 25, 26, gr[2])
    # Draw crisp glowing '24H' centered inside badge (11x5 at x=10, y=21)
    draw_tiny_24h(c, 10, 21, wh[6], gr[1])
    # Tiny glowing yellow star/dot accent at left of 24H
    c.set(8, 23, yl[5])
    c.set(23, 23, yl[5])

    c.save("jp-j14-konbini-pole-sgn")


# ==============================================================================
# 2. jp-j14-konbini-facade-w (4x3 = 64x48, Class A)
# Clean bright Japanese convenience-store front entrance facade with tri-color
# striped fascia, glowing glass sliding doors and 'OPEN 24H' sticker. NO people.
# ==============================================================================
def gen_konbini_facade_w() -> None:
    c = Canvas(64, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    cn = P["concrete"]
    gl = P["glass"]
    or_ = P["orange"]
    gr = P["green"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    cr = P["cream"]
    pk = P["pink"]
    tl = P["teal"]

    # Bottom-right contact shadow
    c.drop_shadow(3, 44, 62, 46)

    # --- Class A 3/4 Flat Roof Canopy / Parapet Slab (x=1..61, y=2..9: 8px deep 3/4 top!) ---
    c.stroke_rect(1, 2, 61, 10, st[1])
    # Outer metal coping parapet around 3/4 roof slab
    c.fill_rect(2, 3, 60, 8, cn[3])
    c.hline(2, 60, 2, st[4])
    c.hline(2, 60, 3, st[6])      # top-left bright metal coping
    c.vline(2, 3, 8, st[5])
    c.vline(60, 3, 8, st[3])
    # Recessed waterproof roof membrane inside coping (x=4..58, y=4..7)
    c.fill_rect(4, 4, 58, 7, cn[2])
    c.hline(4, 58, 4, cn[1])      # inner parapet drop shadow
    for sx in (16, 31, 46):
        c.vline(sx, 5, 7, cn[3])  # membrane seam lines
    # Small roof drainage vent & conduit detail on roof slab
    c.fill_rect(8, 5, 11, 6, st[4])
    c.hline(8, 11, 5, st[6])
    c.fill_rect(50, 5, 54, 6, st[4])
    c.hline(50, 54, 5, st[6])
    # Crisp 1px front awning brow + 1px shadow before lit fascia
    c.hline(2, 60, 9, wh[6])
    c.hline(2, 60, 10, cw[2])

    # --- Illuminated Konbini Tri-Color Striped Fascia Awning (x=1..61, y=11..19) ---
    c.stroke_rect(1, 11, 61, 19, st[2])
    c.fill_rect(2, 11, 60, 18, wh[6])
    # Top Orange Band (y=12..13)
    c.hline(2, 60, 12, or_[5])
    c.hline(2, 60, 13, or_[4])
    # Center Bright White Signboard Band (y=14..15)
    c.hline(2, 60, 14, wh[6])
    c.hline(2, 60, 15, wh[5])
    # Lower Emerald Green Band (y=16..17)
    c.hline(2, 60, 16, gr[4])
    c.hline(2, 60, 17, gr[3])
    # Bottom Crimson Red Stripe (y=18)
    c.hline(2, 60, 18, rd[3])
    # Fascia panel vertical join ticks
    for jx in (15, 47):
        c.vline(jx, 12, 18, cw[3])

    # Central Konbini Brand Plaque on Fascia (x=22..40, y=12..17)
    c.fill_rect(22, 12, 40, 17, wh[6])
    c.stroke_rect(22, 12, 40, 17, gr[3])
    # Stylized pixel katakana/konbini wordmark inside fascia plaque
    c.fill_rect(24, 13, 26, 16, or_[4])   # mini orange mark
    for lx in (28, 31, 34, 37):
        c.hline(lx, lx + 1, 14, gr[2])
        c.set(lx, 15, gr[3])
    # Under-awning glowing LED soffit strip (y=19..20)
    c.hline(2, 60, 19, st[3])
    c.hline(3, 59, 20, yl[5])     # warm-white continuous under-eave light spill!
    for lx in range(6, 58, 6):
        c.hline(lx, lx + 2, 20, wh[6])

    # --- Storefront Left & Right White Ceramic Tile Pilasters (y=21..44) ---
    for px1, px2 in ((2, 7), (55, 60)):
        c.fill_rect(px1, 21, px2, 43, wh[5])
        c.vline(px1, 21, 43, wh[6])
        c.vline(px2, 21, 43, cw[2])
        for ty in range(24, 43, 4):
            c.hline(px1 + 1, px2 - 1, ty, cw[3])
        c.hline(px1, px2, 44, cn[2])
    c.vline(1, 21, 44, st[1])
    c.vline(61, 21, 44, st[1])

    # Left pilaster vertical konbini service sign ('ATM / 酒・たばこ')
    c.fill_rect(3, 23, 6, 36, wh[6])
    c.stroke_rect(3, 23, 6, 36, cw[2])
    c.fill_rect(4, 24, 5, 27, gr[3])
    c.set(4, 25, wh[6])
    c.fill_rect(4, 29, 5, 31, rd[3])
    c.set(5, 30, wh[6])
    c.fill_rect(4, 33, 5, 35, bl[3])

    # Right pilaster green/orange '24' mini wall plaque
    c.fill_rect(56, 24, 59, 31, gr[3])
    c.hline(57, 58, 25, wh[6])
    c.hline(57, 58, 27, yl[5])
    c.hline(57, 58, 29, or_[4])

    # --- Side Show-Windows & Tiled Knee-Walls (Left x=8..18, Right x=44..54, y=21..44) ---
    for wx1, wx2, is_left in ((8, 18, True), (44, 54, False)):
        # Dark aluminum window frame (y=21..38)
        c.stroke_rect(wx1, 21, wx2, 38, kr[2])
        # Bright glowing konbini interior visible through glass (NO people!)
        c.fill_rect(wx1 + 1, 22, wx2 - 1, 37, cr[6])
        c.hline(wx1 + 1, wx2 - 1, 22, wh[6])  # interior ceiling fluorescent tube
        c.hline(wx1 + 1, wx2 - 1, 24, cw[4])
        if is_left:
            # Left window: colorful magazine rack spines + green campaign poster
            c.fill_rect(wx1 + 2, 25, wx1 + 5, 31, gr[4])
            c.hline(wx1 + 3, wx1 + 4, 26, wh[6])
            c.hline(wx1 + 3, wx1 + 4, 28, yl[5])
            # Slanted magazine shelf inside window (y=32..37)
            c.fill_rect(wx1 + 1, 32, wx2 - 1, 37, st[4])
            for mx, mc in ((9, rd[4]), (11, yl[4]), (13, bl[4]), (15, pk[4]), (16, gr[4])):
                c.vline(mx, 33, 36, mc)
        else:
            # Right window: glowing drink cooler shelves & promotional banner inside
            c.fill_rect(wx1 + 2, 26, wx2 - 2, 36, gl[5])
            c.hline(wx1 + 2, wx2 - 2, 29, wh[6])
            c.hline(wx1 + 2, wx2 - 2, 33, wh[6])
            for dx, dc in ((46, gr[4]), (48, or_[4]), (50, bl[4]), (52, rd[4])):
                c.set(dx, 28, dc)
                c.set(dx, 32, dc)
                c.set(dx, 35, yl[4])
        # Diagonal glass reflection streak
        c.set(wx1 + 2, 24, wh[6])
        c.set(wx1 + 3, 23, wh[6])

        # Lower white ceramic bulkhead knee-wall below show window (y=39..44)
        c.hline(wx1, wx2, 39, st[4])          # aluminum window sill
        c.fill_rect(wx1, 40, wx2, 43, wh[4])
        c.hline(wx1, wx2, 40, cw[3])
        c.hline(wx1, wx2, 44, cn[2])

    # --- Center Automatic Sliding Glass Entrance Doors (x=19..43, y=21..44) ---
    # Dark anodized aluminum door portal & overhead infrared motion sensor box
    c.stroke_rect(19, 21, 43, 44, kr[2])
    c.fill_rect(19, 21, 43, 23, kr[1])
    c.fill_rect(28, 21, 34, 22, kr[0])        # automatic door motion sensor pod
    c.set(31, 22, gr[5])                      # glowing green sensor LED
    # Center vertical meeting seam of twin sliding glass doors (x=31)
    c.vline(20, 24, 43, st[3])
    c.vline(42, 24, 43, st[3])

    # Brightly lit unmanned interior visible through glass sliding doors (x=21..41, y=24..43)
    for lx1, lx2 in ((21, 30), (32, 41)):
        c.fill_rect(lx1, 24, lx2, 43, cr[5])
        # Glowing interior ceiling lights
        c.hline(lx1, lx2, 24, wh[6])
        c.hline(lx1 + 1, lx2 - 1, 26, wh[6])
        # Distant grocery gondola shelves inside (strictly unmanned!)
        c.fill_rect(lx1 + 1, 29, lx2 - 1, 37, wh[5])
        c.hline(lx1 + 1, lx2 - 1, 30, or_[4])
        c.hline(lx1 + 1, lx2 - 1, 32, gr[4])
        c.hline(lx1 + 1, lx2 - 1, 35, bl[4])
        # Clean bright tiled interior floor at bottom (y=38..43)
        c.fill_rect(lx1, 38, lx2, 43, cr[6])
        c.hline(lx1, lx2, 40, cr[4])
        # Subtle glass reflection tint along door frame edge
        c.vline(lx1, 24, 43, gl[6])

    # Center double-door rubber weatherstrip seam (x=31)
    c.vline(31, 24, 43, kr[2])

    # Horizontal waist-level tri-color automatic-door safety stripe (y=34..35)
    c.hline(21, 30, 34, gr[4])
    c.hline(32, 41, 34, gr[4])
    c.hline(21, 30, 35, or_[4])
    c.hline(32, 41, 35, or_[4])

    # Left Door Decal: 'OPEN' blue/white automatic door touch-free sticker (x=22..28, y=27..31)
    c.fill_rect(22, 27, 28, 31, bl[3])
    c.hline(23, 27, 28, wh[6])
    c.hline(23, 26, 30, tl[5])

    # Right Door Decal: Glowing '24H' sticker badge (x=33..40, y=27..31)
    c.fill_rect(33, 27, 40, 31, rd[3])
    c.hline(33, 40, 27, or_[4])
    # Tiny '24' pixel digits on door sticker
    c.hline(34, 35, 28, wh[6])
    c.set(35, 29, wh[6])
    c.hline(34, 35, 30, wh[6])
    c.set(37, 28, wh[6])
    c.set(37, 29, wh[6])
    c.hline(37, 39, 29, wh[6])
    c.vline(39, 28, 30, wh[6])

    # Entrance Threshold Step & Dark Green/Charcoal Welcome Mat Strip (x=18..44, y=44..46)
    c.hline(19, 43, 44, st[5])
    c.fill_rect(20, 45, 42, 46, kr[2])
    c.hline(21, 41, 45, gr[2])

    c.save("jp-j14-konbini-facade-w")


# ==============================================================================
# 3. jp-j14-konbini-umbrella (2x2 = 32x32, Class B)
# Metal convenience-store entrance stand filled with crisp clear plastic
# Japanese vinyl umbrellas and folded blue raincoats.
# ==============================================================================
def gen_konbini_umbrella() -> None:
    c = Canvas(32, 32)
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]

    # Bottom-right contact shadow
    c.drop_shadow(5, 28, 29, 30)

    # --- Wheeled Metal Merchandising Stand (x=4..27, y=12..29, Class B) ---
    # Left section (x=4..18): Open-grid metal umbrella stand with 5px 3/4 top frame (y=12..16)
    # Right section (x=18..27): Tiered wire basket display holding folded blue raincoats
    c.stroke_rect(4, 12, 27, 28, kr[1])

    # 3/4 Open Top Frame of Umbrella Grid (x=4..18, y=12..16)
    c.fill_rect(5, 13, 17, 15, kr[0])     # dark hollow interior behind shafts
    c.hline(4, 18, 12, st[5])             # back top bar
    c.vline(4, 12, 16, st[5])
    c.vline(18, 12, 28, st[3])            # middle divider post
    c.hline(5, 17, 14, st[3])             # inner grid crossbar
    c.vline(9, 13, 15, st[3])
    c.vline(13, 13, 15, st[3])

    # Right Side Display Shelf 3/4 Top Platform (x=18..27, y=12..16)
    c.fill_rect(19, 13, 26, 15, st[3])
    c.hline(19, 26, 12, st[5])

    # --- Crisp Clear Plastic Japanese Vinyl Umbrellas Standing in Left Grid (x=5..17, y=2..25) ---
    # 5 rolled clear vinyl umbrellas with curved white & charcoal J-hook handles!
    umb_specs = [
        # (x_col, top_y, handle_c, hook_dir, body_c1, body_c2)
        (6,  3, wh[6], -1, cw[5], gl[5]),
        (9,  2, wh[6], -1, wh[6], cw[4]),
        (12, 4, kr[2],  1, gl[6], cw[4]),
        (14, 2, wh[6],  1, cw[5], gl[5]),
        (16, 4, wh[5],  1, gl[6], cw[3]),
    ]
    for ux, uy, hc, hdir, bc1, bc2 in umb_specs:
        # Metal ferrule tip at bottom drip pan (y=25)
        c.set(ux, 25, st[5])
        # Rolled translucent clear vinyl canopy (y=uy+4 .. 24)
        for yy in range(uy + 4, 25):
            c.set(ux, yy, bc1 if (yy % 3 != 0) else bc2)
        if ux + 1 <= 17:
            for yy in range(uy + 5, 24, 2):
                c.set(ux + 1, yy, gl[4])
        # White snap button tie-band around rolled vinyl middle
        c.set(ux, 18, wh[6])
        # Thin chrome shaft neck + classic curved J-hook umbrella handle at top!
        c.vline(ux, uy + 1, uy + 3, st[4])
        c.vline(ux, uy, uy + 2, hc)
        c.set(ux + hdir, uy, hc)
        c.set(ux + hdir, uy + 1, hc)

    # Front horizontal retaining bar of umbrella rack (y=16..17, drawn in front of umbrella shafts!)
    c.hline(4, 18, 16, st[6])             # crisp 1px front top rail highlight
    c.hline(5, 17, 17, kr[1])
    # Corner vertical metal posts of left bay
    c.vline(4, 16, 27, st[4])
    c.vline(18, 16, 27, st[4])

    # --- Folded Blue Vinyl Raincoat Packets in Right Compartment (x=19..26, y=8..23) ---
    # Upper stacked blue raincoat bags (3/4 top + front packet edge, y=8..15)
    c.stroke_rect(19, 8, 26, 15, nv[1])
    c.fill_rect(20, 9, 25, 11, bl[4])     # 3px 3/4 top face of folded raincoat pack
    c.hline(20, 25, 9, bl[5])
    c.set(21, 9, wh[6])                   # clear plastic wrapper highlight
    c.hline(20, 25, 12, wh[6])            # white product header card / size label ('L')
    c.set(21, 12, rd[4])
    c.fill_rect(20, 13, 25, 14, bl[3])    # front edge of folded blue raincoat

    # Front wire retaining lip across middle shelf (y=16)
    c.hline(19, 27, 16, st[5])

    # Lower stacked navy & sky-blue raincoat packets (y=17..23)
    c.fill_rect(19, 17, 26, 19, bl[4])
    c.hline(20, 25, 18, yl[5])            # yellow 'RAINCOAT / レインコート' belly band
    c.fill_rect(19, 20, 26, 23, nv[3])
    c.hline(20, 25, 21, bl[5])
    c.set(24, 21, wh[6])

    # --- Front Promotional Price POP Sign & Drip-Tray Base (y=19..29) ---
    # Cheerful Konbini 'ビニール傘 ¥500' POP card mounted on front of umbrella rack (x=6..16, y=19..23)
    c.fill_rect(6, 19, 16, 23, wh[6])
    c.stroke_rect(6, 19, 16, 23, bl[3])
    c.hline(7, 15, 20, bl[4])
    c.hline(7, 11, 21, yl[4])
    c.hline(12, 15, 21, rd[4])            # red price highlight
    c.hline(7, 14, 22, cw[4])

    # Heavy Metal Water Drip-Tray Plinth Base (x=4..27, y=25..28)
    c.fill_rect(4, 25, 27, 28, st[2])
    c.hline(4, 27, 25, st[5])
    c.hline(5, 26, 27, st[1])
    # Tiny dark caster wheels at corners (y=29)
    for cx_ in (6, 17, 25):
        c.fill_rect(cx_, 28, cx_ + 1, 29, kr[1])

    c.save("jp-j14-konbini-umbrella")


# ==============================================================================
# 4. jp-j14-konbini-ash-bin (2x3 = 32x48, Class A)
# Tall silver outdoor Japanese convenience-store standing smoking ashtray bin
# beside a blue-and-white smoking zone placard.
# ==============================================================================
def gen_konbini_ash_bin() -> None:
    c = Canvas(32, 48)
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    or_ = P["orange"]
    gr = P["green"]
    sn = P["stone"]
    cn = P["concrete"]

    # Ground contact shadows for both units
    c.drop_shadow(5, 43, 30, 46)

    # ==========================================================================
    # LEFT UNIT: Tall Brushed-Stainless Standing Ashtray Bin (x=3..15, y=14..44)
    # ==========================================================================
    c.stroke_rect(3, 14, 15, 44, kr[1])

    # Class A 6px deep 3/4 Top Ashtray Basin Cap (x=3..15, y=14..19)
    c.fill_rect(4, 15, 14, 18, st[4])
    c.hline(4, 14, 14, st[6])     # lit back-top steel rim
    c.vline(4, 15, 18, st[6])     # lit left steel rim
    # Recessed perforated ashtray sand/grate pan inside top (x=5..13, y=15..17)
    c.fill_rect(5, 15, 13, 17, kr[1])
    c.fill_rect(6, 16, 12, 17, sn[3])     # grey silica ashtray sand
    for sx in (7, 9, 11):
        c.set(sx, 16, sn[5])
    # Tiny extinguished cigarette stub & faint warm ember speck in sand
    c.hline(8, 9, 16, wh[6])
    c.set(10, 16, or_[4])
    # Crisp 1px bright stainless front lip + 1px neck shadow
    c.hline(4, 14, 19, st[6])
    c.hline(4, 14, 20, st[1])

    # Brushed Stainless Vertical Column Body (x=4..14, y=21..41)
    for yy in range(21, 42):
        c.set(4,  yy, st[4])
        c.set(5,  yy, st[5])
        c.set(6,  yy, st[6])      # vertical cylindrical metallic sheen
        c.set(7,  yy, st[5])
        c.set(8,  yy, st[4])
        c.set(9,  yy, st[4])
        c.set(10, yy, st[3])
        c.set(11, yy, st[3])
        c.set(12, yy, st[2])
        c.set(13, yy, st[2])
        c.set(14, yy, st[1])

    # Dark recessed trash/can disposal chute window on upper column (x=6..12, y=23..26)
    c.stroke_rect(6, 23, 12, 26, st[1])
    c.fill_rect(7, 24, 11, 25, kr[0])
    c.hline(6, 12, 27, st[5])     # bottom sill of chute

    # Green/White Japanese Smoking Etiquette Emblem Sticker on mid column (x=6..12, y=30..34)
    c.fill_rect(6, 30, 12, 34, gr[3])
    c.hline(7, 11, 31, wh[6])
    c.set(11, 31, or_[4])
    c.hline(7, 10, 33, wh[5])

    # Lower maintenance door seam & weighted dark steel base plinth (y=41..44)
    c.hline(4, 14, 40, st[2])
    c.fill_rect(3, 42, 15, 44, kr[2])
    c.hline(3, 15, 42, st[4])
    c.hline(3, 15, 44, kr[0])

    # ==========================================================================
    # RIGHT UNIT: Blue-and-White '喫煙所 / SMOKING AREA' Placard Stand (x=18..29, y=6..44)
    # ==========================================================================
    # Weighted Concrete/Steel Pedestal Base (x=18..28, y=38..44: 4px 3/4 top!)
    c.stroke_rect(18, 38, 28, 44, cn[0])
    c.fill_rect(19, 39, 27, 41, cn[4])
    c.hline(19, 27, 38, cn[5])
    c.hline(19, 27, 42, cn[6])    # 1px front bevel
    c.fill_rect(19, 43, 27, 43, cn[2])

    # Chrome Support Pole (x=22..24, y=25..40)
    for yy in range(25, 41):
        c.set(22, yy, st[2])
        c.set(23, yy, st[6])
        c.set(24, yy, kr[1])

    # Placard Signboard Frame (x=17..29, y=6..25)
    c.stroke_rect(17, 6, 29, 25, nv[1])
    # 3px 3/4 top frame cap on sign box (y=6..8)
    c.fill_rect(18, 7, 28, 8, bl[4])
    c.hline(18, 28, 6, bl[5])
    c.hline(18, 28, 9, wh[6])     # crisp top front rim

    # Blue Header Band ('SMOKING AREA', y=10..12)
    c.fill_rect(18, 10, 28, 12, bl[3])
    for tx in (19, 21, 23, 25, 27):
        c.set(tx, 11, wh[6])

    # Crisp White Center Pictogram Field (x=18..28, y=13..21)
    c.fill_rect(18, 13, 28, 21, wh[6])
    # Rising stylized blue smoke wisps (y=14..16)
    c.set(25, 16, bl[4])
    c.set(26, 15, bl[4])
    c.set(25, 14, bl[5])
    c.set(23, 15, cw[3])
    c.set(24, 14, cw[3])
    # Horizontal lit cigarette pictogram (y=18)
    c.hline(19, 24, 18, bl[3])    # cigarette body icon
    c.set(20, 18, wh[6])          # filter gap
    c.set(25, 18, or_[4])         # glowing orange tip
    c.set(26, 18, or_[5])
    # Clean subtitle rule lines (y=20)
    c.hline(19, 27, 20, cw[3])

    # Lower Blue Footer Band (y=22..24)
    c.fill_rect(18, 22, 28, 24, bl[3])
    c.hline(20, 26, 23, wh[6])

    c.save("jp-j14-konbini-ash-bin")


# ==============================================================================
# 5. jp-j14-konbini-wheel-st (4x1 = 64x16, Class C)
# Walkable ground decal of twin weathered concrete Japanese parking-lot
# wheel-stop blocks with yellow reflective stripes.
# ==============================================================================
def gen_konbini_wheel_st() -> None:
    c = Canvas(64, 16)
    cn = P["concrete"]
    pv = P["pavement"]
    ap = P["asphalt"]
    st = P["steel"]
    yl = P["yellow"]
    or_ = P["orange"]

    # Twin precast Japanese parking wheel-stop blocks (left x=4..28, right x=36..60)
    for x0 in (4, 36):
        x1 = x0 + 24  # 25px wide each

        # Bottom & right opaque asphalt contact shadow (with real center drainage notch!)
        c.hline(x0 + 1, x0 + 9, 13, ap[0])
        c.hline(x0 + 15, x1 + 1, 13, ap[0])
        c.hline(x0 + 10, x0 + 14, 13, ap[1])  # shallow drainage arch shadow
        c.vline(x1 + 1, 6, 13, ap[0])

        # Outer chamfered concrete silhouette (chamfered top corners for authentic precast look)
        c.hline(x0 + 1, x1 - 1, 4, pv[2])     # back top edge
        c.vline(x0, 5, 11, pv[2])             # left vertical side
        c.vline(x1, 5, 11, pv[1])             # right shaded vertical side
        c.hline(x0, x0 + 9, 12, pv[1])        # bottom front left foot
        c.hline(x0 + 15, x1, 12, pv[1])       # bottom front right foot
        c.hline(x0 + 10, x0 + 14, 11, pv[1])  # center drainage recess under block

        # 3/4 Top Crown Surface of Concrete Block (y=5..7: 3px flat top crown + 1px back edge = 4px)
        c.fill_rect(x0 + 1, 5, x1 - 1, 7, cn[4])
        c.hline(x0 + 1, x1 - 1, 5, cn[5])     # top-left sunlit bevel
        c.set(x0 + 1, 5, cn[6])
        # Subtle weathered concrete pitting & aggregate speckles
        for wx, wy, wc in (
            (x0 + 3, 6, cn[3]),
            (x0 + 7, 7, cn[5]),
            (x0 + 12, 6, pv[3]),
            (x0 + 16, 5, cn[3]),
            (x0 + 21, 7, cn[3]),
        ):
            c.set(wx, wy, wc)

        # Recessed Steel Anchor Bolt Holes on Top Crown (left & right anchor sockets)
        for bx in (x0 + 5, x1 - 5):
            c.fill_rect(bx, 6, bx + 1, 7, pv[1])
            c.set(bx, 6, st[4])               # galvanized bolt head highlight
            c.set(bx + 1, 7, st[2])

        # Crisp 1px Chamfered Front-Top Concrete Ridge (y=8)
        c.hline(x0 + 1, x1 - 1, 8, cn[6])
        c.set(x1 - 1, 8, cn[4])

        # Sloped/Vertical Front Concrete Face (y=9..11)
        c.fill_rect(x0 + 1, 9, x1 - 1, 11, cn[3])
        c.hline(x0 + 1, x0 + 9, 11, cn[2])
        c.hline(x0 + 15, x1 - 1, 11, cn[2])

        # Inlaid Yellow Reflective Hazard Plate on Front Face (x=x0+4 .. x1-4, y=9..10)
        rx0, rx1 = x0 + 4, x1 - 4
        c.fill_rect(rx0, 9, rx1, 10, yl[4])
        c.hline(rx0, rx1, 9, yl[5])
        # Diagonal dark hazard chevrons / reflector segments across yellow plate
        for hx in range(rx0 + 2, rx1 - 1, 4):
            c.set(hx, 9, or_[2])
            c.set(hx - 1, 10, or_[2])
            c.set(hx + 1, 9, yl[5])

    c.save("jp-j14-konbini-wheel-st")


# ==============================================================================
# 6. jp-j14-konbini-bike-rk (4x2 = 64x32, Class B)
# Low metal convenience-store bicycle parking rail holding a parked cream
# Japanese mamachari basket bicycle and silver commuter bike.
# ==============================================================================
def gen_konbini_bike_rk() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    wd = P["wood"]
    cd = P["cedar"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    pv = P["pavement"]

    # Ground contact shadows under metal rack rails & parked bicycles
    c.drop_shadow(4, 27, 60, 29, pv[0])
    c.drop_shadow(12, 24, 23, 30, pv[0])
    c.drop_shadow(34, 24, 45, 30, pv[0])

    # --- Low Galvanized Steel Konbini Bicycle Parking Rack (x=3..59, y=14..28) ---
    # Rear & front horizontal steel base rails
    c.hline(4, 58, 20, st[3])     # rear lower ground rail
    c.hline(4, 58, 21, st[1])
    c.hline(4, 58, 26, st[5])     # front lower ground rail
    c.hline(4, 58, 27, st[2])
    # Raised front wheel-stopper crossbar (y=17..18)
    c.hline(5, 52, 17, st[5])
    c.hline(5, 52, 18, st[2])

    # Left & Right Tubular End Arch Posts (x=3..5 and x=57..59, y=14..27)
    for px in (3, 57):
        c.vline(px, 15, 27, st[2])
        c.vline(px + 1, 14, 27, st[5])
        c.vline(px + 2, 15, 27, kr[1])
        c.hline(px, px + 2, 27, st[1])

    # 4 Curved Wheel-Chock Loops along the rack (slots at x=9, 17, 29, 39, 48)
    for sx in (8, 16, 28, 38, 47):
        # Left & right wheel guide forks sloping from y=17 to y=26
        c.vline(sx, 17, 26, st[4])
        c.vline(sx + 4, 17, 26, st[3])
        c.hline(sx, sx + 4, 16, st[5])
        # Empty slot interior shadow on unoccupied slots (x=8, 28, 47)
        if sx in (8, 28, 47):
            c.hline(sx + 1, sx + 3, 23, pv[0])

    # Blue & White '駐輪場 / BICYCLE PARKING' Signpost on Right End of Rack (x=51..60, y=7..16)
    c.vline(55, 14, 20, st[4])
    c.vline(56, 14, 20, kr[1])
    c.stroke_rect(51, 7, 60, 14, nv[1])
    c.hline(52, 59, 7, bl[5])     # top bevel
    c.fill_rect(52, 8, 59, 13, bl[3])
    # Tiny white bicycle icon on blue sign
    c.set(53, 11, wh[6])
    c.set(54, 10, wh[6])
    c.hline(54, 57, 11, wh[6])
    c.set(56, 10, wh[6])
    c.set(58, 11, wh[6])
    c.hline(53, 58, 9, wh[5])

    # ==========================================================================
    # BICYCLE 1 (Left-Center, x=13..24, y=2..29): Cream Japanese Mamachari
    # Parked nose-in (front basket at top/north into rack, rear carrier toward viewer)
    # ==========================================================================
    # Front rubber tire locked inside slot x=16..20 (y=11..19)
    c.vline(18, 10, 19, kr[1])
    c.vline(19, 11, 19, kr[2])

    # Wire Mesh Front Shopping Basket (x=14..22, y=6..12) with white konbini bag inside!
    c.stroke_rect(14, 6, 22, 12, st[2])
    c.hline(14, 22, 6, st[5])     # basket top rim
    c.fill_rect(15, 7, 21, 11, kr[2])
    # Tiny white konbini plastic bag & orange snack peeking inside basket!
    c.fill_rect(16, 7, 20, 10, wh[6])
    c.set(17, 8, or_[4])
    c.set(19, 9, bl[4])
    # Wire lattice bars over front of basket
    for wx in (16, 18, 20):
        c.vline(wx, 7, 11, st[4])
    c.hline(15, 21, 9, st[4])
    # Warm dynamo LED headlight on right fork (x=22, y=10)
    c.set(22, 10, yl[5])

    # Swept-back Chrome Mamachari Handlebars & Brown Rubber Grips (x=12..24, y=3..6)
    c.hline(14, 22, 3, st[6])
    c.set(13, 4, st[5])
    c.set(23, 4, st[5])
    c.fill_rect(12, 5, 13, 6, wd[2])      # left brown grip
    c.fill_rect(23, 5, 24, 6, wd[2])      # right brown grip
    c.set(15, 3, st[4])                   # tiny silver bell
    c.vline(18, 4, 7, st[5])              # steering stem

    # Cream Step-Through Frame Spine (y=12..21)
    c.vline(17, 12, 20, cr[4])
    c.vline(18, 12, 21, cr[6])
    c.vline(19, 13, 21, cr[3])

    # Plump Brown Leather Spring Saddle (x=16..20, y=15..18: 3/4 top seat!)
    c.fill_rect(16, 15, 20, 17, cd[4])
    c.hline(17, 19, 15, cd[5])
    c.hline(16, 20, 18, wd[2])

    # Rear Cream Mudguard Fender, Rear Wire Carrier Rack & Rear Tire (y=19..29)
    # Rear luggage rack above fender (x=16..20, y=20..24)
    c.stroke_rect(16, 20, 20, 24, st[4])
    c.hline(16, 20, 20, st[6])
    # Cream rear fender & red tail reflector + tire below
    c.fill_rect(17, 21, 19, 26, cr[5])
    c.vline(18, 21, 25, cr[6])
    c.set(18, 26, rd[4])                  # bright red rear reflector!
    c.fill_rect(17, 27, 19, 29, kr[1])    # rear rubber tire touching ground
    c.set(18, 28, kr[2])
    # Kickstand angled down-left (x=14..16, y=23..28)
    c.set(16, 24, st[3])
    c.set(15, 26, st[3])
    c.set(14, 28, st[2])

    # ==========================================================================
    # BICYCLE 2 (Right-Center, x=34..46, y=4..29): Silver & Blue Commuter Cross-Bike
    # ==========================================================================
    # Front narrow road tire in slot x=38..42 (y=10..19)
    c.vline(40, 9, 19, kr[1])
    c.set(40, 8, kr[2])

    # Straight Sporty Flat Handlebars & Black Grips (x=34..46, y=5..6)
    c.hline(36, 44, 5, st[6])
    c.hline(34, 36, 5, kr[1])             # left sport grip
    c.hline(44, 46, 5, kr[1])             # right sport grip
    c.set(37, 4, kr[3])                   # brake lever / cycle computer
    c.set(40, 4, cw[5])                   # small white USB front light
    c.vline(40, 5, 9, kr[2])              # stem & fork crown

    # Brushed Silver & Cobalt-Blue Sport Diamond Frame (x=38..42, y=9..22)
    c.vline(39, 9, 20, bl[4])
    c.vline(40, 9, 21, st[6])             # top tube highlight
    c.vline(41, 10, 21, bl[2])
    # Pedals sticking out left & right at mid-frame (y=18..19)
    c.hline(36, 38, 19, kr[2])
    c.hline(42, 44, 18, kr[2])

    # Narrow Black Racing Saddle (x=39..41, y=14..17)
    c.fill_rect(39, 14, 41, 17, kr[2])
    c.set(40, 14, kr[4])
    c.set(40, 15, kr[3])

    # Rear Alloy Wheel, Silver Rim & Tire (y=20..29)
    c.fill_rect(39, 21, 41, 29, kr[1])
    c.vline(40, 21, 28, kr[0])
    c.set(39, 23, st[5])                  # silver alloy rim glint
    c.set(41, 25, st[4])
    c.set(40, 21, rd[4])                  # LED seatpost tail-light
    # Slim black side kickstand (x=37..38, y=24..28)
    c.set(38, 25, kr[2])
    c.set(37, 27, kr[2])
    c.set(37, 28, kr[1])

    c.save("jp-j14-konbini-bike-rk")


# ==============================================================================
# 7. jp-j14-konbini-flag-ban (2x3 = 32x48, Class A)
# Pair of vibrant convenience-store sidewalk nobori promotional flags fluttering
# on white weighted plastic water stands.
# ==============================================================================
def gen_konbini_flag_ban() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    cd = P["cedar"]
    wd = P["wood"]

    # Ground contact shadows under both weighted water bases
    c.drop_shadow(4, 41, 15, 45)
    c.drop_shadow(19, 43, 30, 47)

    # ==========================================================================
    # Weighted White Plastic Water-Tank Bases (注水台, Class A 5px 3/4 molded tops!)
    # Left base: x=2..13, y=35..43 | Right base: x=17..28, y=37..45
    # ==========================================================================
    for bx0, by0 in ((2, 35), (17, 37)):
        bx1 = bx0 + 11
        by1 = by0 + 8
        c.stroke_rect(bx0, by0, bx1, by1, cw[0])
        # 5px 3/4 molded top surface (by0..by0+4)
        c.fill_rect(bx0 + 1, by0 + 1, bx1 - 1, by0 + 4, wh[5])
        c.hline(bx0 + 1, bx1 - 1, by0, cw[3])
        c.hline(bx0 + 1, bx1 - 1, by0 + 1, wh[6])
        c.vline(bx0 + 1, by0 + 1, by0 + 4, wh[6])
        # Molded cross-rib channels on plastic tank top
        c.hline(bx0 + 2, bx1 - 2, by0 + 3, cw[3])
        # Blue screw-on water fill cap on top corner!
        c.fill_rect(bx1 - 3, by0 + 2, bx1 - 2, by0 + 3, bl[4])
        # Central vertical pole collar socket
        px_collar = bx0 + 2 if bx0 == 2 else bx1 - 2
        c.fill_rect(px_collar - 1, by0 + 1, px_collar + 1, by0 + 3, cw[2])
        c.set(px_collar, by0 + 1, wh[6])
        # 1px crisp front bevel ridge + 3px rounded front plastic tank wall
        c.hline(bx0 + 1, bx1 - 1, by0 + 5, wh[6])
        c.fill_rect(bx0 + 1, by0 + 6, bx1 - 1, by1 - 1, cw[4])
        c.hline(bx0 + 1, bx1 - 1, by1 - 1, cw[2])

    # ==========================================================================
    # FLAG 1 (Left, x=3..14, y=2..36): Hot-Snack / Karaage Red-Orange & Gold Nobori
    # Pole on left spine x=4, top horizontal arm y=2 (x=4..14)
    # ==========================================================================
    # White coated fiberglass L-pole
    c.vline(4, 2, 36, cw[4])
    c.vline(3, 2, 36, cw[1])
    c.hline(4, 14, 2, wh[6])
    c.set(4, 1, wh[6])            # white pole finial knob

    # White 'chichi' fabric pole loops along top & left spine
    for lx in (6, 9, 12, 14):
        c.set(lx, 3, wh[6])
    for ly in range(5, 31, 5):
        c.set(5, ly, wh[6])

    # Fluttering Cloth Banner Silhouette (x=5..14, y=4..31, gentle wave on right & bottom)
    for yy in range(4, 32):
        # Gentle sinusoidal flutter wave on right edge (13 or 14)
        rx_edge = 14 if ((yy // 4) % 2 == 0) else 13
        for xx in range(5, rx_edge + 1):
            # Diagonal red/orange hot-snack background gradient
            if yy < 10:
                col = yl[4] if xx < 11 else yl[3]
            elif (xx + yy) % 7 == 0:
                col = or_[5]
            else:
                col = rd[3] if xx >= 11 else or_[4]
            c.set(xx, yy, col)
        # Soft cloth edge outline on right
        c.set(rx_edge, yy, rd[1] if yy >= 10 else or_[2])
    # Fluttering bottom hem (y=31..32)
    c.hline(5, 10, 31, rd[2])
    c.hline(11, 13, 32, rd[1])

    # Top Yellow Header Burst ('アツアツ / HOT!')
    c.fill_rect(6, 5, 12, 8, yl[5])
    c.hline(7, 11, 6, rd[3])
    c.hline(8, 10, 7, rd[4])

    # Bold White Vertical Kanji/Kana Pixel Strokes down center ('からあげ / チキン', y=11..23)
    # Character 1 (y=11..14)
    c.hline(8, 11, 11, wh[6])
    c.vline(9, 10, 14, wh[6])
    c.set(11, 13, wh[6])
    # Character 2 (y=16..19)
    c.hline(8, 11, 16, wh[6])
    c.hline(8, 10, 18, wh[6])
    c.vline(10, 17, 19, wh[6])
    # Character 3 (y=21..23)
    c.set(8, 21, wh[6])
    c.set(11, 21, wh[6])
    c.hline(8, 11, 23, wh[6])
    c.set(10, 22, wh[6])

    # Golden Crispy Fried Chicken Drumstick/Nugget Icon at Bottom of Flag 1 (y=25..29)
    c.fill_rect(7, 25, 11, 28, yl[4])
    c.fill_rect(8, 26, 10, 28, or_[3])
    c.set(8, 25, yl[5])
    c.hline(7, 11, 29, wh[6])     # white paper tray rim under chicken

    # ==========================================================================
    # FLAG 2 (Right, x=18..29, y=4..38): Fresh Konbini Coffee Emerald-Green & White Nobori
    # Pole on right spine x=27, top horizontal arm y=4 (x=18..27)
    # ==========================================================================
    c.vline(27, 4, 38, wh[5])
    c.vline(28, 4, 38, cw[1])
    c.hline(18, 27, 4, wh[6])
    c.set(27, 3, wh[6])           # pole finial knob

    # White 'chichi' fabric pole loops along top & right spine
    for lx in (19, 22, 25):
        c.set(lx, 5, wh[6])
    for ly in range(7, 33, 5):
        c.set(26, ly, wh[6])

    # Fluttering Cloth Banner Silhouette (x=18..26, y=6..33)
    for yy in range(6, 34):
        lx_edge = 18 if (((yy + 2) // 4) % 2 == 0) else 19
        for xx in range(lx_edge, 27):
            if yy < 12:
                col = wh[6] if xx < 25 else cw[4]
            else:
                col = gr[4] if xx <= 22 else gr[3]
            c.set(xx, yy, col)
        c.set(lx_edge, yy, gr[1] if yy >= 12 else cw[2])
    c.hline(19, 23, 33, gr[2])
    c.hline(24, 26, 34, gr[1])

    # Red '新発売' (NEW) Circle/Square Stamp at Top of Flag 2 (x=20..24, y=7..10)
    c.fill_rect(20, 7, 24, 10, rd[3])
    c.hline(21, 23, 8, wh[6])
    c.set(22, 9, yl[5])

    # Bold White Vertical Pixel Calligraphy ('コーヒー', y=13..24)
    # 'コ' (y=13..15)
    c.hline(21, 24, 13, wh[6])
    c.vline(24, 13, 15, wh[6])
    c.hline(21, 24, 15, wh[6])
    # 'ー' vertical bar (y=17..19)
    c.vline(22, 17, 19, wh[6])
    # 'ヒ' (y=21..23)
    c.vline(21, 21, 23, wh[6])
    c.hline(21, 24, 22, wh[6])
    c.hline(21, 24, 23, wh[6])

    # Cute White Konbini Takeout Coffee Cup & Brown Sleeve Emblem at Bottom (y=26..31)
    c.hline(20, 25, 26, wh[6])            # cup lid
    c.fill_rect(21, 27, 24, 31, wh[5])    # white paper cup
    c.fill_rect(21, 28, 24, 29, cd[4])    # kraft brown coffee sleeve
    c.set(22, 25, yl[5])                  # warm aroma steam dot

    c.save("jp-j14-konbini-flag-ban")


# ==============================================================================
# 8. jp-j14-konbini-bug-zap (2x2 = 32x32, Class A)
# Glowing electric-blue UV insect zapper box mounted beneath a late-night
# Japanese convenience-store awning.
# ==============================================================================
def gen_konbini_bug_zap() -> None:
    c = Canvas(32, 32)
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gr = P["green"]
    or_ = P["orange"]
    rd = P["red"]
    yl = P["yellow"]

    # --- Overhead Konbini Awning Eave Strip & Mounting Chains (x=2..29, y=2..10) ---
    # 4px 3/4 top awning trim lip + konbini fascia accent so ceiling context reads clearly
    c.stroke_rect(2, 2, 29, 7, st[1])
    c.fill_rect(3, 3, 28, 4, cw[4])
    c.hline(3, 28, 2, wh[6])      # top-left lit awning edge
    # Signature konbini green & orange lower awning trim band (y=5..6)
    c.hline(3, 28, 5, or_[4])
    c.hline(3, 28, 6, gr[3])
    # Dark under-awning soffit shadow & mounting brackets (y=7..8)
    c.hline(3, 28, 7, kr[2])
    # Twin galvanized hanging chains (x=9 and x=22, y=7..10) + power cord (x=25)
    for cx_ in (9, 22):
        c.set(cx_, 7, st[5])
        c.set(cx_, 8, st[3])
        c.set(cx_, 9, st[6])
        c.set(cx_, 10, st[2])
    # Black insulated power cable curving up into soffit junction box
    c.set(25, 8, kr[1])
    c.set(25, 9, kr[2])
    c.set(24, 10, kr[1])

    # --- Class A Hanging Rectangular UV Bug Zapper Box (x=4..27, y=10..27) ---
    # Soft blue-tinted ambient night glow halo on immediate mounting hardware (binary alpha!)
    c.hline(6, 25, 28, nv[1])
    c.hline(9, 22, 29, nv[0])

    c.stroke_rect(4, 10, 27, 27, nv[0])

    # Class A 5px deep 3/4 Top Steel Transformer Housing (x=5..26, y=10..14)
    c.fill_rect(5, 11, 26, 14, st[4])
    c.hline(5, 26, 10, st[5])
    c.hline(5, 26, 11, st[6])     # crisp top-left lit metal edge
    c.vline(5, 11, 14, st[5])
    c.vline(26, 11, 14, st[2])
    # Eye-bolts on top surface where chains attach + yellow high-voltage sticker!
    c.set(9, 11, st[6])
    c.set(9, 12, kr[2])
    c.set(22, 11, st[6])
    c.set(22, 12, kr[2])
    c.fill_rect(14, 12, 17, 13, yl[5])    # yellow high-voltage caution decal on top
    c.set(15, 12, rd[4])

    # 1px Bright Front Bevel + 1px Upper Hood Shadow (y=15..16)
    c.hline(5, 26, 15, st[6])
    c.hline(5, 26, 16, nv[1])

    # --- Electric-Blue Glowing UV Fluorescent Chamber & Protective Wire Grille (y=17..24) ---
    # Heavy steel side cheeks (x=5..6 and x=25..26)
    c.fill_rect(5, 17, 6, 24, st[3])
    c.vline(5, 17, 24, st[4])
    c.fill_rect(25, 17, 26, 24, st[2])

    # Interior UV high-voltage chamber (x=7..24, y=17..24)
    c.fill_rect(7, 17, 24, 24, bl[2])
    c.hline(7, 24, 17, bl[3])
    c.hline(7, 24, 24, bl[3])

    # Twin Intensely Glowing Electric-Blue UV Fluorescent Tubes (y=18..19 and y=22..23)
    # Upper UV tube: brilliant cyan-white plasma core surrounded by electric blue
    c.hline(7, 24, 18, bl[5])
    c.hline(8, 23, 19, gl[6])
    for wx in (10, 11, 15, 16, 20, 21):
        c.set(wx, 19, wh[6])              # intense white-cyan UV core hot-spots!
    # Mid space electric glow between tubes (y=20..21)
    c.hline(7, 24, 20, bl[4])
    c.hline(7, 24, 21, tl[4])
    # Lower UV tube (y=22..23)
    c.hline(8, 23, 22, gl[6])
    for wx in (9, 10, 14, 15, 19, 20):
        c.set(wx, 22, wh[6])
    c.hline(7, 24, 23, bl[5])

    # Vertical Protective Metal Guard Grille Bars in front of the UV tubes!
    for gx in (9, 12, 15, 18, 21):
        c.vline(gx, 17, 24, st[2])
        c.set(gx, 19, bl[4])              # bright UV wrap-around glow across thin wire!
        c.set(gx, 22, bl[4])
    # Center horizontal grille tie wire
    for gx in range(7, 25, 2):
        c.set(gx, 20, st[3])

    # --- Removable Bottom Insect Catch-Tray & Power Switch (x=5..26, y=25..27) ---
    c.fill_rect(5, 25, 26, 26, st[3])
    c.hline(5, 26, 25, bl[5])             # electric blue light reflecting off top of tray lip!
    c.hline(6, 24, 25, st[5])
    # Manufacturer badge on left + glowing red power switch on right
    c.hline(7, 11, 26, wh[5])
    c.set(24, 26, rd[4])
    c.hline(4, 27, 27, nv[0])

    c.save("jp-j14-konbini-bug-zap")


# ==============================================================================
# 9. jp-j14-konbini-parcel-b (3x3 = 48x48, Class A)
# Modern pastel-pink and slate Japanese outdoor automated parcel pickup locker
# bank with touch screen and numbered compartment doors.
# ==============================================================================
def gen_konbini_parcel_b() -> None:
    c = Canvas(48, 48)
    pk = P["pink"]
    kw = P["kawara"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    bl = P["blue"]
    or_ = P["orange"]
    gr = P["green"]
    yl = P["yellow"]

    # Bottom-right contact shadow
    c.drop_shadow(5, 43, 46, 46)

    # --- Class A Weatherproof Overhanging Roof Canopy (x=2..45, y=3..11: 8px deep 3/4 top!) ---
    c.stroke_rect(2, 3, 45, 11, kw[0])
    # 3/4 Top Sloped/Flat Metal Rain Canopy (y=4..9)
    c.fill_rect(3, 4, 44, 8, kw[4])
    c.hline(3, 44, 3, kw[5])
    c.hline(3, 44, 4, kw[6])      # sunlit top-left slate bevel
    c.vline(3, 4, 8, kw[5])
    c.vline(44, 4, 8, kw[2])
    # Standing seam ribs on outdoor metal roof + wireless antenna puck
    for rx in (16, 31):
        c.vline(rx, 4, 8, kw[3])
        c.vline(rx + 1, 4, 8, kw[5])
    # Small white cellular antenna dome on top-right of locker roof
    c.fill_rect(37, 4, 39, 5, wh[6])
    c.set(39, 5, cw[3])

    # Pastel-Pink Front Canopy Fascia Lip (y=9..10) + Under-Eave LED Downlights (y=11)
    c.hline(3, 44, 9, pk[5])      # bright pastel-pink front canopy brow
    c.hline(3, 44, 10, pk[3])
    c.hline(3, 44, 11, kw[1])     # recessed soffit shadow under overhang
    for lx in (9, 23, 24, 38):
        c.set(lx, 11, yl[5])      # warm outdoor downlight LEDs

    # --- Main Locker Cabinet Body (x=3..44, y=12..44) ---
    c.stroke_rect(3, 12, 44, 44, kw[0])
    # Slate-navy structural chassis & vertical column dividers (x=16, x=31)
    c.fill_rect(4, 12, 43, 42, kw[2])
    c.vline(4, 12, 42, kw[4])
    c.vline(16, 12, 42, kw[1])
    c.vline(31, 12, 42, kw[1])
    c.vline(43, 12, 42, kw[1])

    def draw_locker_door(x1: int, y1: int, x2: int, y2: int, is_pink: bool, latch_left: bool) -> None:
        if is_pink:
            fill_c, hi_c, sh_c = pk[4], pk[5], pk[3]
        else:
            fill_c, hi_c, sh_c = cw[4], wh[6], cw[2]
        c.fill_rect(x1, y1, x2, y2, fill_c)
        c.hline(x1, x2, y1, hi_c)
        c.vline(x1, y1, y2, hi_c)
        c.hline(x1, x2, y2, sh_c)
        # Tiny number label plate in top-left corner
        c.hline(x1 + 1, x1 + 2, y1 + 1, wh[6] if is_pink else kw[3])
        # Recessed silver electronic latch pocket
        lx = x1 + 1 if latch_left else x2 - 2
        ly = (y1 + y2) // 2
        c.fill_rect(lx, ly, lx + 1, ly + 1, kw[2])
        c.set(lx, ly, st[6])

    # --- Left Locker Column (x=5..15, y=13..41): 5 Stacked Compartments (S, S, M, M, L) ---
    left_doors = [
        (13, 16, True),    # S1 pastel pink
        (18, 21, False),   # S2 pearl slate-white
        (23, 27, True),    # M3 pastel pink
        (29, 33, True),    # M4 pastel pink
        (35, 41, False),   # L5 pearl slate-white
    ]
    for y1, y2, is_pk in left_doors:
        draw_locker_door(5, y1, 15, y2, is_pk, latch_left=False)

    # --- Right Locker Column (x=32..42, y=13..41): 5 Stacked Compartments ---
    right_doors = [
        (13, 16, False),   # S1 pearl slate-white
        (18, 21, True),    # S2 pastel pink
        (23, 27, True),    # M3 pastel pink
        (29, 34, False),   # M4 pearl slate-white
        (36, 41, True),    # L5 pastel pink
    ]
    for y1, y2, is_pk in right_doors:
        draw_locker_door(32, y1, 42, y2, is_pk, latch_left=True)

    # --- Center Kiosk Control Column (x=17..30, y=13..41) ---
    # Upper Slate Console Faceplate (x=17..30, y=13..29)
    c.fill_rect(17, 13, 30, 29, kw[1])
    c.stroke_rect(17, 13, 30, 29, kw[3])
    # Brand header badge ('PUDO / 宅配便', x=18..29, y=14..16)
    c.fill_rect(18, 14, 29, 16, pk[4])
    c.hline(19, 24, 15, wh[6])
    c.hline(26, 28, 15, pk[5])

    # Recessed Glowing Touchscreen Display (x=19..28, y=18..23)
    c.stroke_rect(18, 17, 29, 24, kr[1])
    c.fill_rect(19, 18, 28, 23, gl[5])
    c.hline(19, 28, 18, gl[6])
    # Screen UI: Pickup & Send buttons on screen
    c.fill_rect(20, 19, 23, 21, wh[6])
    c.fill_rect(24, 19, 27, 21, pk[5])
    c.hline(20, 27, 22, bl[3])

    # Barcode / QR Code Reader Window, Security Camera Dot & Status LEDs (y=25..28)
    c.set(23, 17, kr[0])          # tiny pinhole camera above screen
    c.fill_rect(19, 25, 24, 27, kr[0])
    c.hline(20, 23, 26, or_[4])   # glowing orange-red QR laser line!
    c.set(26, 26, gr[4])          # green ready LED
    c.set(28, 26, st[5])          # receipt / keypad module

    # Lower Center Oversized Parcel Doors (y=31..35 and y=37..41)
    draw_locker_door(17, 31, 30, 35, True, latch_left=False)
    draw_locker_door(17, 37, 30, 41, False, latch_left=False)

    # Heavy Dark Slate Leveling Plinth & Anchor Feet (y=42..44)
    c.fill_rect(3, 42, 44, 44, kw[1])
    c.hline(4, 43, 42, kw[3])
    for fx in (5, 16, 31, 42):
        c.set(fx, 44, st[4])

    c.save("jp-j14-konbini-parcel-b")


# ==============================================================================
# 10. jp-j14-konbini-wheel-dc (3x2 = 48x32, Class C)
# Walkable ground decal of an asphalt rain puddle reflecting cool fluorescent
# white and tri-color convenience-store neon light.
# ==============================================================================
def gen_konbini_wheel_dc() -> None:
    c = Canvas(48, 32)
    ap = P["asphalt"]
    tm = P["tarmac"]
    nv = P["navy"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    or_ = P["orange"]
    gr = P["green"]
    rd = P["red"]
    bl = P["blue"]
    tl = P["teal"]

    # Hand-sculpted organic irregular rain puddle spans per row (y -> list of (x1, x2))
    # Includes main organic puddle with natural asphalt bays + a tiny secondary splash puddle at bottom-right!
    water_spans: dict[int, list[tuple[int, int]]] = {
        6:  [(15, 25)],
        7:  [(11, 31)],
        8:  [(9,  35)],
        9:  [(7,  38)],
        10: [(6,  40)],
        11: [(5,  41)],
        12: [(5,  42)],
        13: [(6,  42)],
        14: [(5,  41)],
        15: [(4,  40)],
        16: [(4,  38)],
        17: [(5,  37)],
        18: [(6,  39)],
        19: [(7,  40)],
        20: [(9,  39)],
        21: [(11, 37)],
        22: [(14, 34)],
        23: [(18, 30), (38, 42)],
        24: [(21, 27), (37, 43)],
        25: [(38, 43)],
        26: [(39, 41)],
    }

    # 1. Damp Dark Asphalt Wet Margin Ring (1~2px irregular damp tarmac border around water)
    for yy, spans in water_spans.items():
        for x1, x2 in spans:
            for dy in (-1, 0, 1):
                ny = yy + dy
                pad = 2 if dy == 0 else 1
                for xx in range(x1 - pad, x2 + pad + 1):
                    damp_c = ap[1] if ((xx + ny) % 3 == 0) else tm[0]
                    c.set(xx, ny, damp_c)
    # Extra organic damp asphalt fingers at left & bottom
    for dx, dy in ((3, 15), (3, 16), (35, 23), (36, 24), (16, 23)):
        c.set(dx, dy, tm[1])

    # 2. Glossy Night-Sky Water Base & Meniscus Rim inside Puddle
    for yy, spans in water_spans.items():
        for x1, x2 in spans:
            for xx in range(x1, x2 + 1):
                # Deep night mirror gradient (darker navy-glass toward top, slightly cooler toward center)
                base_c = nv[1] if yy < 11 else (gl[1] if yy < 19 else nv[0])
                c.set(xx, yy, base_c)
            # Subtle water surface meniscus rim at left/right edges
            c.set(x1, yy, ap[0])
            c.set(x2, yy, gl[2])

    # Top recessed asphalt lip shadow & bottom bright water meniscus highlights
    c.hline(15, 25, 6, ap[0])
    c.hline(11, 14, 7, ap[0])
    c.hline(26, 31, 7, ap[0])
    c.hline(19, 29, 23, gl[4])
    c.hline(21, 27, 24, gl[3])
    c.hline(38, 42, 25, gl[4])

    # 3. Upside-Down Reflection of Late-Night Konbini Storefront & Tri-Color Neon!
    # A) Cool Fluorescent White Storefront Show-Window Glow (y=8..13, x=11..35, broken by water ripples)
    c.hline(14, 31, 8, gl[4])
    c.hline(17, 28, 8, cw[4])
    c.hline(11, 34, 9, cw[4])
    c.hline(14, 31, 9, wh[6])
    # Vertical dark window-mullion breaks in the fluorescent reflection (x=19, x=26)
    c.hline(10, 36, 10, cw[5])
    c.hline(13, 33, 10, wh[6])
    c.hline(10, 35, 11, gl[5])
    c.hline(12, 32, 11, cw[5])
    c.hline(12, 34, 12, gl[4])
    c.hline(15, 29, 12, gl[6])
    for mx in (19, 26):
        c.vline(mx, 9, 12, gl[2])         # reflected dark storefront door mullions!

    # Horizontal dark water ripple interrupting reflection at y=13
    c.hline(9, 37, 13, gl[1])
    c.hline(14, 23, 13, gl[3])
    c.hline(27, 34, 13, gl[3])

    # B) Shimmering Tri-Color Konbini Fascia Neon Bands (Red -> Green -> Orange, inverted in reflection! y=14..20)
    # Crimson Red Neon Band (y=14..15)
    c.hline(9, 37, 14, rd[3])
    c.hline(13, 33, 14, rd[4])
    c.hline(17, 21, 14, rd[5])
    c.hline(8, 35, 15, rd[2])
    c.hline(14, 30, 15, rd[3])
    c.hline(22, 26, 15, gl[2])            # ripple break

    # Thin glowing white neon separator ripple (y=16)
    c.hline(10, 35, 16, cw[4])
    c.hline(15, 31, 16, wh[6])
    c.hline(19, 21, 16, gl[2])

    # Emerald Green Neon Band (y=17..18)
    c.hline(8, 35, 17, gr[3])
    c.hline(12, 32, 17, gr[4])
    c.hline(16, 27, 17, gr[5])
    c.hline(10, 36, 18, tl[3])
    c.hline(14, 33, 18, gr[3])
    c.hline(24, 27, 18, nv[1])            # ripple break

    # Warm Konbini Orange Neon Band (y=19..20)
    c.hline(10, 37, 19, or_[3])
    c.hline(13, 34, 19, or_[4])
    c.hline(18, 29, 19, or_[5])
    c.hline(12, 35, 20, or_[2])
    c.hline(16, 31, 20, or_[4])
    c.hline(21, 23, 20, nv[1])            # ripple break

    # C) Lower cool cyan/white pylon sign reflection glint (y=21..22) + secondary mini puddle glint
    c.hline(15, 32, 21, bl[3])
    c.hline(19, 28, 21, gl[5])
    c.hline(20, 26, 22, bl[4])
    # Mini splash puddle neon glint at bottom-right (x=38..42, y=24)
    c.hline(39, 41, 24, gl[5])
    c.set(40, 24, or_[4])

    # Tiny protruding wet asphalt pebbles near shallow edges for grounded realism
    for px, py in ((8, 12), (38, 11), (10, 19), (35, 19)):
        c.set(px, py, ap[1])
        c.set(px + 1, py, gl[3])

    c.save("jp-j14-konbini-wheel-dc")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j14-konbini-pole-sgn", 2, 4, "A"),
    ("jp-j14-konbini-facade-w", 4, 3, "A"),
    ("jp-j14-konbini-umbrella", 2, 2, "B"),
    ("jp-j14-konbini-ash-bin", 2, 3, "A"),
    ("jp-j14-konbini-wheel-st", 4, 1, "C"),
    ("jp-j14-konbini-bike-rk", 4, 2, "B"),
    ("jp-j14-konbini-flag-ban", 2, 3, "A"),
    ("jp-j14-konbini-bug-zap", 2, 2, "A"),
    ("jp-j14-konbini-parcel-b", 3, 3, "A"),
    ("jp-j14-konbini-wheel-dc", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 340
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J14 Konbini, Vending & Daily Infra - Batch j14_b03 Exterior, Signage, Night Glow & Parking (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j14-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_konbini_pole_sgn()
    gen_konbini_facade_w()
    gen_konbini_umbrella()
    gen_konbini_ash_bin()
    gen_konbini_wheel_st()
    gen_konbini_bike_rk()
    gen_konbini_flag_ban()
    gen_konbini_bug_zap()
    gen_konbini_parcel_b()
    gen_konbini_wheel_dc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
