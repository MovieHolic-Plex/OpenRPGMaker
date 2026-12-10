#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for SF02 batch sf02_b06.

Slug: sf02_hangar_cargo_outpost / Batch: sf02_b06
Title: 네온 우주 항구 상가·자판기·간판·노점 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w02-mkt-noodle (4x3 = 64x48, Class A)
# Compact cyber-station street noodle kiosk with glowing cyan sign, steam hood, and stools.
# ---------------------------------------------------------------------------
def make_mkt_noodle() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow under kiosk & barstools
    c.rect(7, 38, 60, 40, asp[0])
    c.hline(8, 59, 41, asp[1])

    # --- 1) 3/4 Steam Hood & Roof Canopy Plane (x=3..59, y=2..16 -> 15px 3/4 upper volume) ---
    c.rect(3, 4, 59, 16, kur[1])
    # Chamfered outer corners for sculpted sci-fi silhouette
    for cx, cy in ((3, 4), (4, 4), (3, 5), (59, 4), (58, 4), (59, 5)):
        c.px(cx, cy, None)

    # Flat brushed-titanium 3/4 roof deck (y=5..14)
    c.rect(5, 5, 57, 13, ibu[4])
    c.hline(5, 57, 5, ibu[3])      # rear edge bevel
    c.hline(4, 58, 6, ibu[5])      # top-left sunlit roof shoulder
    c.vline(4, 6, 14, ibu[5])
    c.vline(58, 6, 14, stl[2])
    # Roof seam ribs & bolts
    for sx in (22, 40):
        c.vline(sx, 5, 13, stl[2])
        c.vline(sx + 1, 5, 13, ibu[5])
    for bx in (8, 25, 43, 55):
        c.px(bx, 7, ibu[6])

    # Rooftop Steam Exhaust Fan & Duct Unit on top-left (x=7..19, y=1..9)
    c.rect(7, 1, 17, 8, kur[1])
    c.px(7, 1, None)
    c.px(17, 1, None)
    c.rect(8, 2, 16, 4, ibu[5])    # fan unit 3/4 top lid
    c.hline(8, 16, 4, ibu[6])
    c.rect(9, 5, 15, 7, stl[3])    # fan front housing
    # Dark circular exhaust fan louver on top-front
    c.rect(10, 2, 14, 3, kur[1])
    c.hline(11, 13, 3, stl[4])
    # Duct elbow pipe feeding right into roof (x=17..20, y=4..8)
    c.rect(17, 4, 20, 7, kur[1])
    c.hline(17, 19, 5, ibu[5])
    c.hline(17, 19, 6, stl[3])
    # Faint pale-cyan steam puff above exhaust
    c.px(11, 0, gls[5])
    c.px(13, 0, whi[5])

    # Front eave stainless fascia & overhang shadow (y=14..16)
    c.hline(4, 58, 14, ibu[6])
    c.hline(4, 58, 15, stl[3])
    c.hline(4, 58, 16, kur[0])

    # Proud Neon Cyan Signboard mounted across front roof brow (x=18..53, y=7..15)
    c.rect(18, 7, 53, 15, nav[0])
    c.frame(19, 8, 52, 14, gls[5])
    c.hline(19, 46, 8, gls[6])     # bright top-left neon tube glow
    c.vline(19, 8, 13, gls[6])
    # Left sign icon: glowing ramen bowl & chopsticks (x=21..27, y=9..13)
    c.hline(22, 26, 9, whi[6])     # chopsticks
    c.px(23, 10, gls[6])
    c.px(25, 10, gls[6])
    c.hline(21, 27, 11, org[5])    # bowl rim
    c.rect(22, 12, 26, 13, org[4]) # bowl base
    # Right sign neon cyber-glyphs ("NOODLE" stylized geometric strokes, x=30..50, y=10..13)
    glyph_cyan = [
        (30, 10), (30, 11), (30, 12), (31, 11), (32, 10), (32, 11), (32, 12),
        (35, 10), (36, 10), (37, 10), (35, 11), (37, 11), (35, 12), (36, 12), (37, 12),
        (40, 10), (41, 10), (42, 10), (41, 11), (41, 12), (40, 12), (42, 12),
    ]
    for gx, gy in glyph_cyan:
        c.px(gx, gy, whi[6] if gy == 10 else gls[6])
    # Amber accent stamp on far right of sign (x=45..49, y=10..12)
    c.rect(45, 10, 49, 12, org[3])
    c.px(46, 10, org[5])
    c.px(48, 11, org[5])
    c.px(46, 12, cha[7])

    # Twin glowing amber capsule lanterns hanging under front canopy corners (x=7..10, x=52..55)
    for lx in (7, 52):
        c.rect(lx, 16, lx + 3, 21, cha[1])
        c.hline(lx + 1, lx + 2, 16, stl[4])
        c.rect(lx + 1, 17, lx + 2, 20, org[4])
        c.px(lx + 1, 18, org[5])
        c.px(lx + 1, 19, cha[7])

    # --- 2) Recessed Kiosk Kitchen Interior (x=5..57, y=17..26) ---
    # Side stainless enclosure pillars
    c.rect(5, 16, 8, 27, kur[1])
    c.rect(6, 17, 7, 26, stl[4])
    c.rect(54, 16, 57, 27, kur[1])
    c.rect(55, 17, 56, 26, stl[2])

    # Dark kitchen interior & stainless back wall
    c.rect(9, 17, 53, 26, kur[0])
    c.rect(11, 19, 51, 25, kur[2])
    c.hline(11, 51, 20, stl[2])

    # Cyber-noren split valence cloth strips under hood (x=12..50, y=17..19)
    for nx0 in range(12, 48, 8):
        c.rect(nx0, 17, nx0 + 6, 18, blu[2])
        c.hline(nx0, nx0 + 6, 19, gls[4])
        c.px(nx0 + 2, 18, gls[5])
        c.px(nx0 + 4, 18, whi[5])

    # Simmering noodle boiler vats on left (x=13..26, y=22..25) + rising steam wisps
    c.rect(13, 22, 26, 25, stl[3])
    c.hline(13, 26, 22, ibu[5])
    c.rect(15, 23, 19, 24, org[3])  # hot broth vat 1
    c.rect(21, 23, 25, 24, tea[3])  # noodle basket vat 2
    for sx, sy, scol in [(16, 21, whi[6]), (17, 20, gls[5]), (22, 21, whi[5]), (23, 20, gls[6])]:
        c.px(sx, sy, scol)

    # Backlit cyber menu screen in center-back (x=29..40, y=20..24)
    c.rect(29, 20, 40, 24, nav[0])
    c.rect(30, 21, 39, 23, blu[1])
    c.hline(31, 35, 21, gls[6])
    c.hline(31, 34, 22, tea[4])
    c.px(37, 21, org[5])
    c.px(37, 22, org[4])

    # Stacked noodle bowls & sauce dispensers on right (x=42..50, y=21..25)
    c.rect(43, 22, 46, 25, red[3])
    c.hline(43, 46, 22, whi[5])
    c.hline(43, 46, 24, whi[5])
    c.rect(48, 22, 49, 25, tea[4])
    c.px(48, 21, whi[6])

    # --- 3) 3/4 Wrap-Around Stainless Serving Counter (x=4..58, y=26..38) ---
    c.rect(4, 26, 58, 38, kur[1])
    # 4px deep 3/4 flat stainless counter top (y=26..29)
    c.rect(5, 26, 57, 29, ibu[5])
    c.hline(5, 57, 26, stl[4])
    c.hline(5, 57, 29, whi[6])     # crisp sunlit front lip
    c.hline(5, 57, 30, kur[0])     # under-lip overhang shadow

    # Served ramen bowls & condiment caddy sitting on counter top
    for bx in (14, 30):
        c.hline(bx, bx + 4, 26, whi[6])
        c.hline(bx, bx + 4, 27, red[4])
        c.px(bx + 2, 26, org[4])   # soft-boiled egg / topping
        c.px(bx + 5, 27, cha[6])   # chopsticks
    # Napkin & spice dispenser on right counter (x=46..49, y=25..28)
    c.rect(46, 25, 49, 28, kur[2])
    c.rect(47, 25, 48, 26, whi[6])
    c.px(50, 27, red[4])

    # Ribbed dark-titanium counter front apron (y=31..38)
    c.rect(5, 31, 57, 37, kur[2])
    # Glowing cyan neon accent strip under counter lip
    c.hline(6, 56, 31, gls[5])
    c.hline(8, 38, 31, gls[6])
    c.hline(6, 56, 32, tea[2])
    # Vertical structural ribs & armored corner bumpers
    for rx in range(11, 55, 7):
        c.vline(rx, 33, 37, kur[1])
        c.vline(rx + 1, 33, 37, kur[3])
    c.rect(5, 31, 7, 37, stl[3])
    c.vline(5, 31, 37, stl[4])
    c.rect(55, 31, 57, 37, stl[2])

    # --- 4) Three 3/4 Round Cyber Barstools in Front (cx = 15, 31, 47, y=33..45) ---
    for scx in (15, 31, 47):
        # Stool floor contact shadow (bottom-right)
        c.rect(scx - 2, 44, scx + 4, 46, asp[0])
        # 3/4 floor disc base (y=43..44)
        c.rect(scx - 3, 43, scx + 3, 44, kur[1])
        c.hline(scx - 2, scx + 2, 43, stl[4])
        c.px(scx - 1, 43, ibu[6])
        # Chrome pedestal & footrest bar (y=38..42)
        c.rect(scx - 1, 38, scx + 1, 42, kur[1])
        c.vline(scx, 38, 42, ibu[5])
        c.hline(scx - 2, scx + 2, 40, stl[4])
        # 3/4 Round cushioned stool seat (y=33..37)
        c.rect(scx - 3, 34, scx + 3, 37, kur[1])
        c.hline(scx - 2, scx + 2, 33, cha[2])
        c.rect(scx - 2, 34, scx + 2, 35, org[4])
        c.hline(scx - 2, scx + 1, 34, org[5])  # top-left cushion highlight
        c.hline(scx - 2, scx + 2, 36, org[3])  # cushion front rim
        c.hline(scx - 2, scx + 2, 37, gls[5])  # glowing cyan under-seat ring

    return c


# ---------------------------------------------------------------------------
# 2. sf-w02-mkt-vend-a (2x3 = 32x48, Class A)
# Sleek metallic vending machine displaying backlit blue cans and energy bars.
# ---------------------------------------------------------------------------
def make_mkt_vend_a() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cwh = R["coolwhite"]
    whi = R["white"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    tea = R["teal"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(6, 44, 29, 46, asp[0])
    c.hline(7, 28, 47, asp[1])

    # Main chassis silhouette (x=3..27, y=3..44) with rounded/chamfered sci-fi shoulders
    c.rect(3, 3, 27, 44, nav[0])
    for cx, cy in ((3, 3), (4, 3), (3, 4), (27, 3), (26, 3), (27, 4)):
        c.px(cx, cy, None)
    # Recessed toe-kick notches at bottom corners
    c.px(3, 44, None)
    c.px(27, 44, None)

    # --- 1) 3/4 Top Plane (y=4..14 -> 11px deep visible top = 27% of height) ---
    # Side sapphire armor cheeks on top plane
    c.rect(4, 5, 6, 13, blu[3])
    c.vline(4, 5, 13, blu[4])
    c.rect(24, 5, 26, 13, blu[2])
    # Central brushed cool-white top deck
    c.rect(7, 4, 23, 12, cwh[4])
    c.hline(7, 23, 4, cwh[3])
    c.hline(7, 19, 5, cwh[5])
    # Recessed cooling louver grate on rear-top (x=9..21, y=6..8)
    c.rect(9, 6, 21, 8, stl[2])
    c.hline(10, 20, 6, kur[1])
    c.hline(10, 20, 8, kur[1])
    # Glowing top-front sapphire/cyan header marquee lip (y=12..14)
    c.hline(4, 26, 12, whi[6])
    c.hline(4, 26, 13, gls[6])
    c.hline(4, 26, 14, blu[3])
    c.hline(4, 26, 15, nav[0])  # 1px brow shadow

    # --- 2) Front Elevation (y=16..43) ---
    c.rect(4, 16, 26, 42, cwh[4])
    c.vline(4, 16, 42, cwh[5])     # sunlit left chassis rib
    c.vline(5, 16, 42, blu[4])     # sapphire vertical pinstripe
    c.vline(26, 16, 42, cwh[2])    # shaded right chassis rib

    # Backlit Blue Display Showcase Window (x=6..19, y=17..33)
    c.rect(6, 17, 19, 33, nav[0])
    c.rect(7, 18, 18, 32, blu[1])
    # Bright top LED backlight bar inside glass
    c.hline(7, 18, 18, gls[6])

    # Shelf 1 (y=19..21): Glowing cyan & sapphire drink cans
    c.hline(7, 18, 22, ibu[5])
    for cx_can, col_top, col_body in [(8, whi[6], gls[5]), (11, whi[6], gls[6]), (14, gls[6], blu[4]), (16, whi[6], blu[5])]:
        c.rect(cx_can, 19, cx_can + 1, 21, col_body)
        c.px(cx_can, 19, col_top)

    # Shelf 2 (y=24..26): Teal electrolyte & crimson boost battery cans
    c.hline(7, 18, 27, ibu[5])
    for cx_can, col_top, col_body in [(8, whi[6], tea[4]), (11, tea[5], tea[3]), (14, whi[6], red[4]), (16, gls[6], blu[4])]:
        c.rect(cx_can, 24, cx_can + 1, 26, col_body)
        c.px(cx_can, 24, col_top)

    # Shelf 3 (y=29..31): Amber & gold energy ration bars
    c.hline(7, 18, 32, ibu[5])
    for bx_bar, col_bar, col_hi in [(8, org[4], org[5]), (12, cha[6], cha[7]), (15, org[3], org[5])]:
        c.rect(bx_bar, 29, bx_bar + 2, 31, col_bar)
        c.px(bx_bar, 29, col_hi)

    # Diagonal glass reflection glint across display window
    c.px(8, 20, whi[6])
    c.px(9, 21, gls[6])

    # Right Control & Payment Column (x=20..25, y=17..33)
    c.rect(20, 17, 25, 33, kur[1])
    c.rect(21, 18, 24, 20, gls[1])  # OLED price display
    c.hline(21, 23, 19, gls[6])
    # Illuminated selection buttons
    for by in (22, 24, 26):
        c.px(21, by, gls[5])
        c.px(23, by, tea[4] if by != 26 else org[4])
    # Contactless credit tap pad (y=28..30) & chip slot (y=32)
    c.rect(21, 28, 24, 30, tea[1])
    c.rect(22, 29, 23, 29, tea[5])
    c.hline(22, 23, 32, stl[5])

    # Lower Dispensing Chute & Armored Plinth (y=35..43)
    c.hline(6, 25, 34, cwh[2])
    c.rect(7, 35, 23, 40, kur[0])
    c.rect(8, 36, 22, 39, kur[2])   # push flap
    c.hline(9, 21, 36, gls[5])      # cyan retrieval light bar
    c.hline(8, 22, 39, stl[3])
    # Base plinth & leveled feet + subtle cyan floor glow
    c.rect(4, 42, 26, 43, kur[2])
    c.rect(5, 43, 8, 44, kur[1])
    c.rect(22, 43, 25, 44, kur[1])
    c.hline(10, 20, 44, gls[2])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w02-mkt-vend-b (2x3 = 32x48, Class A)
# Dark-titanium street kiosk dispensing glowing hardware modules and data chips.
# ---------------------------------------------------------------------------
def make_mkt_vend_b() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    fol = R["foliage"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(6, 44, 29, 46, asp[0])

    # External left armored power conduit rib (x=2..4, y=18..37) for asymmetric silhouette
    c.rect(2, 18, 4, 37, kur[0])
    c.vline(3, 19, 36, stl[3])
    for ry in (21, 27, 33):
        c.hline(2, 3, ry, org[3])

    # Main heavy chamfered dark-titanium body (x=4..28, y=4..44)
    c.rect(4, 4, 28, 44, kur[0])
    for cx, cy in ((4, 4), (5, 4), (4, 5), (28, 4), (27, 4), (28, 5)):
        c.px(cx, cy, None)

    # Top-left telemetry stub & glowing amber status beacon (x=6..9, y=1..5)
    c.rect(6, 2, 9, 5, kur[0])
    c.vline(7, 1, 2, stl[5])
    c.rect(7, 3, 8, 4, org[5])
    c.px(8, 4, org[3])

    # --- 1) 3/4 Armored Titanium Top Deck (y=5..15 -> 11px visible top = 26% height) ---
    c.rect(5, 5, 27, 13, kur[3])
    c.hline(6, 26, 5, kur[2])
    c.hline(5, 22, 6, kur[4])
    c.vline(5, 6, 13, kur[4])
    # Bolted octagonal access hatch on top plane (x=11..23, y=7..11)
    c.rect(11, 7, 23, 11, kur[1])
    c.rect(12, 8, 22, 10, stl[3])
    for bx, by in ((12, 8), (22, 8), (12, 10), (22, 10)):
        c.px(bx, by, ibu[6])

    # Chamfered overhanging top brow with amber hazard chevrons & cyan scanner (y=13..15)
    c.hline(5, 27, 13, kur[5])
    c.hline(5, 27, 14, kur[2])
    for hx in range(6, 14, 2):
        c.px(hx, 14, org[4])
    for hx in range(19, 27, 2):
        c.px(hx, 14, org[4])
    c.hline(15, 17, 14, gls[6])
    c.hline(5, 27, 15, kur[0])

    # --- 2) Front Elevation (y=16..43) ---
    c.rect(5, 16, 27, 42, kur[2])
    c.vline(5, 16, 42, kur[4])
    c.vline(27, 16, 42, kur[1])

    # Capsule & Chip Matrix Showcase Window (x=6..19, y=17..33)
    c.rect(6, 17, 19, 33, nav[0])
    # 3x3 precision rack dividers
    for gx in (10, 15):
        c.vline(gx, 18, 32, kur[2])
    for gy in (22, 27):
        c.hline(7, 18, gy, stl[2])

    # Row 1 (y=18..21): Glowing neural data chips
    for cx0 in (7, 11, 16):
        c.rect(cx0, 19, cx0 + 2, 21, tea[3])
        c.px(cx0 + 1, 19, gls[6])
        c.hline(cx0, cx0 + 2, 21, org[4])  # gold contact pins

    # Row 2 (y=23..26): Glowing amber hardware power capsules
    for cx0 in (7, 11, 16):
        c.hline(cx0, cx0 + 2, 23, ibu[5])
        c.rect(cx0, 24, cx0 + 2, 25, org[4])
        c.px(cx0 + 1, 24, org[5])
        c.hline(cx0, cx0 + 2, 26, stl[3])

    # Row 3 (y=28..31): Cybernetic optics & logic modules
    c.rect(7, 29, 9, 31, ibu[4])
    c.px(8, 30, red[4])
    c.rect(11, 29, 14, 31, blu[3])
    c.px(12, 29, gls[6])
    c.rect(16, 29, 18, 31, ibu[4])
    c.px(17, 30, tea[5])

    # Right Diagnostic Screen & Keypad Terminal (x=20..26, y=17..33)
    c.rect(20, 17, 26, 33, kur[1])
    # Schematic CRT/OLED display (x=21..25, y=18..22)
    c.rect(21, 18, 25, 22, fol[0])
    c.px(22, 19, tea[5])
    c.px(23, 20, fol[5])
    c.px(24, 19, tea[5])
    c.hline(22, 24, 21, tea[3])
    # Metal keypad (y=24..28)
    for ky in (24, 26, 28):
        for kx in (21, 23, 25):
            c.px(kx, ky, stl[5])
    # Biometric amber scanner & data port (y=30..32)
    c.rect(21, 30, 23, 32, org[2])
    c.px(22, 31, org[5])
    c.px(25, 31, gls[5])

    # Lower Rotary Airlock Dispenser Drum & Cooling Louvers (y=35..41)
    c.rect(6, 35, 19, 41, stl[2])
    c.frame(6, 35, 19, 41, kur[1])
    c.rect(8, 36, 17, 40, kur[0])
    c.hline(8, 17, 36, stl[4])
    # Dispensed glowing chip module visible inside airlock tray
    c.rect(11, 38, 14, 39, gls[5])
    c.px(12, 38, whi[6])
    c.px(14, 39, org[4])
    # Side exhaust louvers (x=21..25, y=36..40)
    for ly in (36, 38, 40):
        c.hline(21, 25, ly, kur[0])
        c.hline(21, 25, ly + 1, kur[3])

    # Heavy bolted skid feet (y=42..44)
    c.rect(5, 42, 10, 44, kur[1])
    c.rect(6, 42, 9, 43, stl[4])
    c.rect(22, 42, 27, 44, kur[1])
    c.rect(23, 42, 26, 43, stl[3])

    return c


# ---------------------------------------------------------------------------
# 4. sf-w02-mkt-holo-ad (2x3 = 32x48, Class A)
# Metallic street projector plinth casting a vivid translucent cyan-and-gold holo banner.
# ---------------------------------------------------------------------------
def make_mkt_holo_ad() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    cha = R["cha"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow under octagonal projector plinth
    c.rect(6, 45, 28, 46, asp[0])

    # --- 1) Lower 3/4 Metallic Projector Plinth (x=4..27, y=30..45) ---
    c.rect(4, 31, 27, 45, kur[0])
    # Octagonal corner chamfers
    for cx, cy in ((4, 31), (5, 31), (26, 31), (27, 31), (4, 45), (27, 45)):
        c.px(cx, cy, None)

    # 3/4 Emitter Deck Top Plane (y=31..37 -> 7px deep flat top surface)
    c.rect(6, 31, 25, 36, stl[3])
    c.rect(5, 32, 26, 36, stl[4])
    c.hline(6, 25, 37, ibu[6])     # sunlit front chamfer lip
    # Recessed glowing elliptical holo-emitter lens in center (x=9..22, y=32..36)
    c.rect(9, 33, 22, 35, blu[1])
    c.hline(11, 20, 32, blu[2])
    c.hline(11, 20, 36, blu[2])
    c.rect(11, 33, 20, 35, gls[5])
    c.hline(13, 18, 34, whi[6])    # blazing projector core
    # 4 corner metallic emitter prongs with gold coils
    for px0, py0 in ((6, 29), (24, 29), (5, 34), (25, 34)):
        c.rect(px0, py0, px0 + 1, py0 + 2, ibu[5])
        c.px(px0, py0, org[4])

    # Plinth Front Elevation (y=38..45)
    c.rect(5, 38, 26, 43, kur[2])
    c.vline(5, 38, 43, kur[4])
    c.vline(26, 38, 43, kur[1])
    # Armored panel seams & glowing cyan power bar
    c.vline(10, 38, 43, kur[1])
    c.vline(21, 38, 43, kur[1])
    c.rect(12, 40, 19, 41, gls[5])
    c.hline(13, 17, 40, whi[6])
    # Stepped granite/steel anchor base (y=43..44)
    c.hline(5, 26, 43, con[3])
    c.hline(5, 26, 44, con[1])

    # --- 2) Upward Projection Light Rays (y=26..33) ---
    for lx, ly, lcol in [
        (10, 31, gls[4]), (9, 29, gls[3]), (8, 27, gls[4]),
        (13, 32, whi[6]), (12, 30, gls[5]), (11, 28, gls[4]),
        (16, 32, whi[6]), (16, 30, gls[6]), (16, 28, whi[6]),
        (18, 32, whi[6]), (19, 30, gls[5]), (20, 28, gls[4]),
        (21, 31, gls[4]), (22, 29, gls[3]), (23, 27, gls[4]),
    ]:
        c.px(lx, ly, lcol)

    # --- 3) Floating 3/4 Volumetric Hologram Banner (x=5..26, y=2..26) ---
    # Floating 3/4 Top Holographic Ring Prism (y=2..7 -> 6px 3/4 holo top!)
    c.hline(9, 22, 2, gls[4])
    c.hline(7, 24, 3, gls[6])
    c.rect(8, 4, 23, 5, blu[1])
    c.hline(10, 21, 4, org[4])     # inner gold holo crown ring
    c.hline(11, 20, 5, org[5])
    c.hline(7, 24, 6, whi[6])      # front lip of top holo ring

    # Main Holographic Field (x=6..25, y=8..25) with open scanline edge notches
    for hy in range(8, 26):
        inset = 1 if (hy % 4 == 0) else 0
        row_bg = blu[1] if (hy % 2 == 0) else gls[1]
        c.hline(7 + inset, 24 - inset, hy, row_bg)
        # Luminous cyan vertical edge rails
        c.px(6 + inset, hy, gls[5] if hy % 2 == 0 else gls[3])
        c.px(25 - inset, hy, gls[4] if hy % 2 == 0 else blu[3])

    # Detached floating gold holo corner brackets around banner
    for bx, dx in ((4, 1), (27, -1)):
        c.vline(bx, 7, 10, org[5])
        c.px(bx + dx, 7, org[5])
        c.vline(bx, 23, 26, org[5])
        c.px(bx + dx, 26, org[5])

    # Center Holo Graphic: Golden Ringed Planet & Starport Emblem (y=9..17)
    c.ellipse(15.5, 13.0, 3.6, 3.2, org[3])
    c.ellipse(15.2, 12.7, 2.5, 2.2, org[5])
    c.px(14, 12, whi[6])
    # Diagonal cyan orbital ring sweeping in front of planet
    ring_pts = [
        (9, 15, gls[5]), (10, 15, gls[6]), (11, 14, whi[6]), (12, 14, whi[6]),
        (13, 14, gls[6]), (14, 13, whi[6]), (15, 13, whi[6]), (16, 13, gls[6]),
        (17, 12, whi[6]), (18, 12, whi[6]), (19, 11, gls[6]), (20, 11, gls[5]),
        (21, 10, tea[5]), (22, 10, gls[4]),
    ]
    for rx, ry, rcol in ring_pts:
        c.px(rx, ry, rcol)

    # Lower Holo Ad Cyber-Typography & Gold Promo Bar (y=19..25)
    c.hline(9, 22, 19, whi[6])
    for gx in (9, 11, 14, 15, 18, 20, 22):
        c.px(gx, 20, gls[6])
    c.rect(9, 22, 15, 23, tea[4])
    c.px(10, 22, whi[6])
    c.rect(17, 22, 22, 23, org[4])
    c.hline(18, 21, 22, org[5])
    c.hline(8, 23, 25, gls[6])     # bottom holo frame beam

    return c


# ---------------------------------------------------------------------------
# 5. sf-w02-mkt-stall (3x2 = 48x32, Class A)
# Canopied metal bazaar counter piled with circuit boards, optics, and glowing power cells.
# ---------------------------------------------------------------------------
def make_mkt_stall() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    til = R["tile"]
    tar = R["tarmac"]
    gls = R["glass"]
    tea = R["teal"]
    fol = R["foliage"]
    blu = R["blue"]
    org = R["orange"]
    pnk = R["pink"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(5, 29, 46, 31, asp[0])

    # --- 1) 3/4 Sloped Corrugated Metal Bazaar Canopy (x=2..45, y=1..10 -> 10px 3/4 roof) ---
    c.rect(2, 1, 45, 10, kur[0])
    c.px(2, 1, None)
    c.px(45, 1, None)
    # Left two-thirds brushed corrugated steel (x=3..30), right third patched blue-slate sheet (x=31..44)
    c.rect(3, 2, 30, 8, stl[4])
    c.hline(3, 30, 2, stl[3])
    c.rect(31, 2, 44, 8, til[3])
    c.hline(31, 44, 2, til[2])
    # Corrugation ribs across 3/4 awning slope
    for rx in range(5, 30, 4):
        c.vline(rx, 2, 8, ibu[6])
        c.vline(rx + 1, 2, 8, stl[2])
    for rx in range(33, 44, 4):
        c.vline(rx, 2, 8, til[5])
        c.vline(rx + 1, 2, 8, til[1])
    # Patch seam bolts at x=30..31
    c.vline(30, 2, 8, kur[1])
    c.px(31, 4, ibu[6])
    c.px(31, 7, ibu[6])
    # Front eave lip (y=9..10)
    c.hline(3, 44, 9, ibu[5])
    c.hline(3, 44, 10, kur[1])

    # Improvised black-market neon chip tag clamped to front-left eave (x=6..18, y=7..11)
    c.rect(6, 7, 18, 11, kur[0])
    c.frame(7, 8, 17, 10, pnk[4])
    c.hline(8, 11, 9, org[5])
    c.hline(13, 16, 9, gls[6])

    # --- 2) Telescopic Poles & Shaded Under-Canopy Space (y=11..15) ---
    c.rect(6, 11, 41, 15, kur[0])
    # Left & right telescopic steel support poles
    for px0 in (4, 42):
        c.rect(px0, 11, px0 + 1, 16, kur[1])
        c.vline(px0, 11, 16, ibu[5])
    # Hanging braided cables & work bulb under canopy
    for hx, hy, hcol in [(12, 12, blu[3]), (13, 13, blu[4]), (14, 12, blu[3]), (33, 12, org[3]), (34, 13, org[4])]:
        c.px(hx, hy, hcol)
    c.rect(24, 11, 25, 12, org[5])  # warm hanging bulb
    c.px(24, 13, whi[6])

    # --- 3) 3/4 Metal Bazaar Counter Tabletop & Contraband Hardware (x=3..44, y=15..22) ---
    c.rect(3, 15, 44, 29, kur[0])
    # 8px deep 3/4 tabletop (y=15..22)
    c.rect(4, 15, 43, 21, stl[3])
    c.rect(6, 16, 28, 20, tar[1])  # dark anti-static tech mat
    c.hline(4, 43, 21, ibu[5])     # sunlit front tabletop rim
    c.hline(4, 43, 22, stl[2])

    # Pile A (Left, x=7..17, y=15..20): Green printed circuit boards & gold IC pins
    c.rect(7, 16, 13, 19, fol[3])
    c.hline(7, 13, 16, fol[5])
    c.rect(9, 17, 10, 18, kur[1])  # black IC chip
    c.px(8, 18, org[5])
    c.px(12, 17, org[4])
    c.rect(12, 18, 17, 20, fol[4])
    c.px(14, 19, kur[1])
    c.hline(13, 16, 20, org[5])    # gold edge connector

    # Pile B (Center, x=19..29, y=14..20): Bionic optic lenses & chrome servo module
    c.rect(19, 15, 24, 19, ibu[5])
    c.hline(19, 24, 15, whi[6])
    c.rect(20, 16, 21, 17, red[4]) # crimson laser optic
    c.px(20, 16, red[5])
    c.px(23, 17, gls[6])           # cyan secondary lens
    # Small precision lens cylinders & ribbon wire
    c.rect(26, 17, 28, 19, stl[4])
    c.px(27, 17, gls[6])
    c.hline(25, 28, 20, org[4])

    # Pile C (Right, x=31..41, y=13..20): Open crate of glowing cyan plasma power cells
    c.rect(31, 15, 41, 20, kur[1])
    c.hline(31, 41, 20, stl[4])
    for cx_cell in (32, 35, 38):
        c.hline(cx_cell, cx_cell + 1, 13, ibu[6])  # cell cap
        c.rect(cx_cell, 14, cx_cell + 1, 18, gls[5])
        c.px(cx_cell, 15, whi[6])                  # bright plasma core
        c.px(cx_cell + 1, 17, tea[4])

    # --- 4) Counter Front Elevation (x=4..43, y=23..29) ---
    c.rect(4, 23, 43, 28, kur[2])
    # Vertical bolted steel straps
    for sx in (4, 17, 42):
        c.vline(sx, 23, 28, stl[4])
    # Left panel: stenciled amber hazard stripes (x=6..15, y=25..26)
    for hx in range(6, 16):
        col_h = org[4] if ((hx // 2) % 2 == 0) else kur[1]
        c.px(hx, 25, col_h)
        c.px(hx, 26, org[3] if col_h == org[4] else kur[1])
    # Right recessed under-counter storage bay (x=19..40, y=24..28)
    c.rect(19, 24, 40, 28, kur[0])
    # Red mechanic parts case + coiled teal conduit inside shelf
    c.rect(21, 25, 28, 28, red[2])
    c.hline(21, 28, 25, red[4])
    c.px(24, 26, ibu[6])
    c.rect(31, 25, 38, 28, stl[2])
    c.hline(32, 37, 26, tea[4])

    return c


# ---------------------------------------------------------------------------
# 6. sf-w02-mkt-phone (2x3 = 32x48, Class A)
# Curved glass-and-chrome public holo-comm booth with glowing cyan keypad inside.
# ---------------------------------------------------------------------------
def make_mkt_phone() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ibu = R["ibushi"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(6, 44, 29, 46, asp[0])

    # Subspace transceiver fin on top-left of dome (x=7..10, y=1..5)
    c.rect(7, 1, 10, 5, kur[1])
    c.px(10, 1, None)
    c.vline(8, 2, 4, ibu[6])
    c.px(8, 1, gls[6])

    # --- 1) 3/4 Curved Chrome & Sapphire Glass Dome Canopy (x=4..27, y=3..15 -> 13px = 30%) ---
    c.rect(4, 3, 27, 15, kur[1])
    # Arched dome silhouette clipping
    for cx, cy in [
        (4, 3), (5, 3), (6, 3), (4, 4), (5, 4), (4, 5),
        (27, 3), (26, 3), (25, 3), (27, 4), (26, 4), (27, 5),
    ]:
        c.px(cx, cy, None)

    # Brushed chrome dome ribs & tinted sapphire skylight
    c.rect(7, 4, 24, 11, ibu[5])
    c.rect(5, 6, 26, 11, ibu[5])
    c.vline(5, 6, 11, ibu[6])
    c.vline(26, 6, 11, stl[3])
    # Recessed curved sapphire skylight pane (x=8..23, y=5..10)
    c.rect(8, 5, 23, 10, gls[2])
    c.rect(9, 5, 19, 8, gls[3])
    c.hline(10, 15, 6, gls[5])
    c.hline(11, 13, 6, whi[6])     # specular dome highlight
    c.vline(15, 5, 10, ibu[5])     # central chrome dome rib

    # Illuminated front COMM visor band (y=12..14)
    c.rect(5, 12, 26, 14, nav[0])
    c.hline(5, 26, 11, ibu[7])     # upper chrome trim
    c.hline(7, 21, 13, gls[6])     # glowing cyan comm bar
    c.px(9, 13, whi[6])
    c.px(12, 13, whi[6])
    c.px(23, 13, org[5])           # amber subspace link LED
    c.hline(5, 26, 15, kur[1])

    # --- 2) Curved Glass & Chrome Booth Body (x=4..27, y=16..41) ---
    # Left & right brushed chrome structural pillars
    c.rect(4, 16, 7, 41, kur[1])
    c.rect(5, 16, 6, 40, ibu[6])
    c.vline(7, 16, 40, stl[3])
    c.rect(24, 16, 27, 41, kur[1])
    c.rect(25, 16, 26, 40, ibu[4])
    c.vline(26, 16, 40, stl[2])
    for jy in (24, 33):
        c.hline(5, 6, jy, stl[3])
        c.hline(25, 26, jy, kur[2])

    # Tinted Glass Enclosure & Visible Holo-Comm Interior (x=8..23, y=16..40)
    c.rect(8, 16, 23, 40, gls[0])
    # Curved metallic rear wall visible inside
    c.rect(9, 17, 22, 38, gls[1])

    # Inside: Subspace Video Holo-Screen (x=11..21, y=18..24)
    c.rect(11, 18, 21, 24, nav[0])
    c.rect(12, 19, 20, 23, blu[2])
    # Holographic caller head/shoulders silhouette & signal wave on screen
    c.rect(15, 20, 17, 21, gls[6])
    c.hline(14, 18, 22, gls[5])
    c.px(16, 20, whi[6])
    c.px(13, 20, tea[5])
    c.px(19, 20, tea[5])

    # Inside: Armored handset & coiled cord on left (x=9..10, y=20..28)
    c.rect(9, 20, 10, 24, ibu[5])
    for cy_cord in (25, 27):
        c.px(9, cy_cord, kur[2])
        c.px(10, cy_cord + 1, stl[4])

    # Inside: Angled 3/4 Glowing Cyan Keypad Shelf (x=10..21, y=26..30)
    c.rect(10, 26, 21, 30, stl[2])
    c.rect(11, 27, 20, 29, tea[2])
    for kx in range(12, 20, 2):
        c.px(kx, 27, gls[6])
        c.px(kx, 28, tea[5])
    c.px(19, 28, org[5])

    # Lower interior pedestal column (x=13..18, y=31..39)
    c.rect(13, 31, 18, 39, kur[1])
    c.vline(14, 31, 39, stl[3])

    # Front Glass Door Seam, Chrome Handle & Specular Glass Reflections!
    c.vline(8, 16, 40, gls[3])
    c.vline(23, 16, 40, gls[2])
    c.vline(16, 16, 40, gls[2])    # glass door split
    c.rect(17, 27, 18, 30, ibu[6]) # vertical chrome door pull
    # Crisp diagonal glass highlights
    for d in range(4):
        c.px(9 + d, 17 + d, gls[5])
        c.px(19 + d, 32 + d, gls[4])

    # --- 3) Stepped Chrome Floor Threshold Platform (x=4..27, y=41..44) ---
    c.rect(4, 41, 27, 44, kur[1])
    c.px(4, 44, None)
    c.px(27, 44, None)
    c.hline(5, 26, 41, ibu[6])     # 3/4 threshold step top
    c.hline(8, 23, 42, gls[5])     # glowing cyan step strip
    c.hline(5, 26, 43, stl[3])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w02-mkt-atm (2x2 = 32x32, Class A)
# Compact armored financial kiosk with backlit blue screen and card slot.
# ---------------------------------------------------------------------------
def make_mkt_atm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cwh = R["coolwhite"]
    whi = R["white"]
    ibu = R["ibushi"]
    stl = R["steel"]
    kur = R["kuro"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    tea = R["teal"]
    fol = R["foliage"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(6, 29, 29, 31, asp[0])

    # --- 1) Overhanging 3/4 Armored Privacy Hood (x=4..27, y=2..10 -> 9px = 32% height) ---
    c.rect(4, 2, 27, 10, nav[0])
    for cx, cy in ((4, 2), (5, 2), (4, 3), (27, 2), (26, 2), (27, 3)):
        c.px(cx, cy, None)

    # Brushed platinum top plane with central navy shield stripe (y=3..8)
    c.rect(5, 3, 26, 8, cwh[4])
    c.hline(6, 25, 3, cwh[3])
    c.hline(5, 19, 4, whi[6])      # sunlit top-left edge
    c.rect(11, 3, 20, 7, nav[2])   # central armored data-stripe
    c.hline(11, 20, 7, nav[3])

    # Front security brow with golden Galactic Credit emblem (y=8..10)
    c.rect(5, 8, 26, 9, nav[1])
    c.hline(6, 11, 9, gls[5])
    c.hline(20, 25, 9, gls[5])
    # Golden credit insignia in center of brow (x=14..17, y=8..9)
    c.rect(14, 8, 17, 9, org[4])
    c.px(15, 8, org[5])
    c.px(16, 9, whi[6])
    c.hline(5, 26, 10, kur[0])     # hood overhang shadow

    # --- 2) Recessed Financial Interface & Angled Keypad (x=5..26, y=11..21) ---
    c.rect(5, 11, 26, 29, kur[0])
    # Armored platinum side privacy cheeks (x=5..6 and x=25..26)
    c.rect(6, 11, 7, 21, cwh[5])
    c.rect(24, 11, 25, 21, cwh[2])
    c.rect(8, 11, 23, 18, kur[1])

    # Backlit Sapphire Financial Screen (x=8..18, y=12..17)
    c.rect(8, 12, 18, 17, blu[1])
    c.rect(9, 13, 17, 16, blu[3])
    c.hline(9, 16, 13, gls[6])     # crisp UI header bar
    c.px(10, 14, org[5])           # credit icon
    c.hline(12, 16, 14, whi[6])    # balance digits
    c.hline(10, 15, 15, gls[5])

    # Card Reader & Contactless Module (x=19..23, y=12..17)
    c.rect(19, 12, 23, 17, kur[2])
    c.px(21, 12, gls[6])           # pinhole security cam
    c.hline(20, 22, 14, fol[5])    # glowing green card slot
    c.hline(20, 22, 15, kur[0])
    c.rect(20, 16, 22, 17, tea[3]) # contactless tap pad

    # 3/4 Angled Metallic PIN Pad & Dispenser Shelf (x=7..24, y=18..21)
    c.rect(7, 18, 24, 20, ibu[5])
    c.hline(7, 24, 21, ibu[6])     # sunlit front shelf lip
    # PIN keys + Enter/Cancel
    for kx in (9, 11, 13):
        c.px(kx, 19, kur[2])
        c.px(kx, 20, stl[3])
    c.px(15, 19, fol[5])           # confirm key
    c.px(15, 20, red[4])           # cancel key
    # Cash / credit-chit dispenser slot on right of shelf
    c.hline(18, 22, 19, kur[0])
    c.hline(18, 22, 20, gls[5])

    # --- 3) Lower Armored Vault Base (x=5..26, y=22..29) ---
    c.rect(6, 22, 25, 28, kur[2])
    c.vline(6, 22, 27, gls[5])     # left cyan edge LED
    c.vline(25, 22, 27, gls[4])    # right cyan edge LED
    # Heavy bolted vault door (x=9..22, y=23..27)
    c.rect(9, 23, 22, 27, stl[3])
    c.frame(9, 23, 22, 27, kur[1])
    for bx, by in ((10, 24), (21, 24), (10, 26), (21, 26)):
        c.px(bx, by, ibu[6])
    # Floor anchor plinth
    c.rect(4, 28, 27, 29, kur[1])
    c.hline(5, 26, 28, stl[3])

    return c


# ---------------------------------------------------------------------------
# 8. sf-w02-mkt-sign-v (1x3 = 16x48, Class A, hang=true)
# Slim vertical futuristic glowing cyan-and-amber storefront neon sign.
# Mounts cleanly on wall (left brackets, 3/4 top housing, ZERO ground shadow).
# ---------------------------------------------------------------------------
def make_mkt_sign_v() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    nav = R["navy"]
    gls = R["glass"]
    tea = R["teal"]
    org = R["orange"]
    cha = R["cha"]
    whi = R["white"]

    # --- 1) Left Wall-Mounting Flanges & Heavy Steel Strut Arms (x=0..3) ---
    for by in (9, 35):
        # Bolted wall plate at x=0..1
        c.rect(0, by - 1, 1, by + 4, kur[1])
        c.vline(0, by, by + 3, stl[4])
        c.px(1, by, ibu[6])
        c.px(1, by + 3, ibu[6])
        # Projecting 3/4 steel strut arm at x=1..3
        c.hline(1, 3, by + 1, ibu[5])  # sunlit top of bracket arm
        c.hline(1, 3, by + 2, stl[2])  # shaded underside of arm

    # Coiled power umbilical from upper wall mount into transformer top (x=1..3, y=5..7)
    c.px(1, 7, kur[2])
    c.px(2, 6, org[3])
    c.px(3, 5, org[4])

    # --- 2) 3/4 Top Transformer Housing & Beacon Cap (x=3..14, y=1..12 -> 11px = 25%) ---
    # Top glowing amber beacon fin (x=7..10, y=1..3)
    c.rect(7, 1, 10, 3, kur[1])
    c.hline(8, 9, 2, org[5])
    c.px(8, 1, whi[6])

    # 3/4 Rectangular Top Plate of Lightbox Casing (x=3..14, y=3..11)
    c.rect(3, 3, 14, 11, kur[1])
    c.px(3, 3, None)
    c.px(14, 3, None)
    # Sunlit 3/4 flat top metal plate (y=4..8)
    c.rect(4, 4, 13, 8, stl[4])
    c.hline(4, 13, 4, stl[3])
    c.hline(4, 11, 5, ibu[6])
    # Transformer heat-sink grooves on top plate
    for gx in (6, 9, 11):
        c.vline(gx, 5, 7, kur[2])
    # Front upper metallic collar & power status pip (y=9..11)
    c.hline(4, 13, 9, ibu[6])
    c.hline(4, 13, 10, kur[2])
    c.px(6, 10, gls[6])
    c.px(11, 10, org[5])
    c.hline(3, 14, 11, kur[0])

    # --- 3) Vertical Glowing Cyan-and-Amber Neon Lightbox Blade (x=3..14, y=12..42) ---
    c.rect(3, 12, 14, 42, kur[1])
    # Recessed obsidian sign face
    c.rect(5, 12, 12, 41, nav[0])

    # Exposed vertical neon side tubes: Left = Vivid Cyan, Right = Warm Amber
    c.vline(4, 12, 41, gls[5])
    c.vline(4, 13, 26, gls[6])
    c.vline(13, 12, 41, org[4])
    c.vline(13, 13, 26, org[5])
    # Chrome tube clamp rings at y=21 and y=32
    for cy_clamp in (21, 32):
        c.hline(3, 4, cy_clamp, ibu[5])
        c.hline(13, 14, cy_clamp, stl[4])

    # Glyph 1 (y=14..19): Cyan Cyber-Starport Emblem
    for gx, gy, gcol in [
        (8, 14, whi[6]), (9, 14, gls[6]),
        (6, 15, gls[5]), (7, 15, whi[6]), (8, 15, whi[6]), (9, 15, gls[6]), (10, 15, gls[5]),
        (7, 16, gls[6]), (10, 16, gls[6]),
        (6, 17, whi[6]), (7, 17, gls[6]), (8, 17, tea[4]), (9, 17, gls[6]), (11, 17, gls[5]),
        (8, 18, whi[6]), (9, 18, gls[5]),
    ]:
        c.px(gx, gy, gcol)

    # Glyph 2 (y=23..28): Amber Futuristic Katakana-Style Neon Character
    c.hline(6, 11, 23, org[5])
    c.px(7, 23, whi[6])
    c.vline(10, 24, 26, org[5])
    c.hline(7, 10, 25, org[4])
    c.px(7, 26, org[5])
    c.hline(6, 9, 28, cha[7])

    # Glyph 3 (y=30..35): Cyan Geometric Market Character
    c.hline(6, 11, 30, whi[6])
    c.vline(6, 31, 34, gls[6])
    c.vline(11, 31, 34, gls[5])
    c.hline(7, 10, 32, tea[5])
    c.hline(6, 11, 35, gls[6])

    # Glyph 4 (y=37..40): Amber Double-Chevron Arrow
    c.hline(6, 11, 37, org[4])
    c.hline(7, 10, 38, org[5])
    c.hline(8, 9, 40, whi[6])

    # --- 4) Tapered Hanging Bottom Fin Cap (x=4..13, y=43..45) — NO ground shadow ---
    c.rect(4, 43, 13, 44, kur[1])
    c.hline(5, 12, 43, stl[4])
    c.rect(6, 45, 11, 45, kur[2])
    c.hline(8, 9, 45, gls[6])      # bottom neon indicator pip

    return c


# ---------------------------------------------------------------------------
# 9. sf-w02-mkt-bench (3x2 = 48x32, Class A)
# Modern cantilevered dark-steel plaza bench casting a clean cyan underglow.
# ---------------------------------------------------------------------------
def make_mkt_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # --- 1) Ground Contact & Clean Cyan Underglow Pool (x=4..44, y=23..29) ---
    # Soft outer dark contact rim (shifted slightly bottom-right)
    c.rect(6, 25, 44, 29, asp[0])
    c.px(6, 29, None)
    c.px(44, 29, None)
    # Concentric stepped cyan underglow cast across deck beneath cantilevered wings
    c.rect(6, 24, 42, 28, tea[0])
    c.rect(7, 24, 41, 27, gls[2])
    c.rect(8, 24, 16, 26, gls[4])  # bright left-wing underglow pool
    c.rect(31, 24, 39, 26, gls[4]) # bright right-wing underglow pool
    c.hline(9, 15, 24, gls[5])
    c.hline(32, 38, 24, gls[5])

    # --- 2) Central Recessed Cantilever Pedestal (x=17..30, y=21..27) ---
    c.rect(17, 21, 30, 27, kur[0])
    c.rect(18, 22, 29, 26, kur[2])
    c.vline(18, 22, 26, stl[3])    # sunlit left bevel of pedestal
    c.hline(19, 28, 26, stl[2])    # anchor flange
    c.hline(21, 26, 24, gls[5])    # flush cyan status slit on pedestal

    # Under-seat cyan LED diffuser bars beneath cantilevered wings (y=22)
    c.hline(6, 16, 22, gls[6])
    c.hline(8, 14, 22, whi[6])
    c.hline(31, 41, 22, gls[6])
    c.hline(33, 39, 22, whi[6])

    # --- 3) Wide 3/4 Cantilevered Dark-Steel Seat Plane (x=3..44, y=13..21 -> 8px top + 2px fascia) ---
    c.rect(3, 13, 44, 21, kur[0])
    for cx, cy in ((3, 13), (44, 13), (3, 21), (44, 21)):
        c.px(cx, cy, None)

    # Left & right sculpted dark-titanium end bolsters (x=4..6 and x=41..43)
    c.rect(4, 14, 6, 19, kur[3])
    c.vline(4, 14, 19, ibu[5])
    c.px(5, 16, gls[6])            # flush cyan accent pip
    c.rect(41, 14, 43, 19, kur[2])
    c.px(42, 16, gls[5])

    # 3 Parallel brushed-steel & gunmetal seating slats across 3/4 seat top (x=7..40, y=14..19)
    c.hline(7, 40, 14, stl[4])
    c.hline(7, 40, 15, kur[3])
    c.hline(7, 40, 16, kur[1])     # slat groove 1
    c.hline(7, 40, 17, stl[4])
    c.hline(7, 40, 18, kur[1])     # slat groove 2
    c.hline(7, 40, 19, ibu[5])     # sunlit front seat slat edge
    c.hline(8, 25, 19, ibu[6])
    # Ergonomic bay expansion seams
    for jx in (18, 29):
        c.vline(jx, 14, 19, kur[1])

    # Front vertical seat fascia (y=20..21)
    c.hline(4, 43, 20, kur[2])
    c.hline(5, 42, 21, kur[1])

    # --- 4) Low Futuristic Backrest Rail & Spine Struts (x=7..40, y=7..13) ---
    # Rear spine brackets joining backrest to seat
    for sx in (14, 32):
        c.rect(sx, 11, sx + 1, 13, kur[1])
        c.px(sx, 12, stl[3])

    c.rect(7, 7, 40, 11, kur[0])
    c.px(7, 7, None)
    c.px(40, 7, None)
    # Backrest 3/4 top bevel (y=8..9) + front rail (y=10)
    c.hline(8, 39, 8, ibu[5])
    c.hline(8, 28, 8, ibu[6])
    c.hline(8, 39, 9, stl[3])
    c.hline(8, 39, 10, kur[2])
    c.hline(12, 35, 9, gls[4])     # sleek cyan inlay line along backrest

    return c


# ---------------------------------------------------------------------------
# 10. sf-w02-mkt-grate-dc (2x2 = 32x32, Class C, decal=true)
# Walkable metallic walkway decal with glowing cyan-and-amber puddle reflection.
# Flat ground decal: organic silhouette, zero upright elevation, zero drop shadow.
# ---------------------------------------------------------------------------
def make_mkt_grate_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    tar = R["tarmac"]
    asp = R["asphalt"]
    stl = R["steel"]
    gls = R["glass"]
    tea = R["teal"]
    nav = R["navy"]
    org = R["orange"]
    cha = R["cha"]

    # --- 1) Flush Recessed Metallic Walkway Grate Plate (top-left, x=4..17, y=4..14) ---
    c.rect(4, 4, 17, 14, tar[1])
    c.px(4, 4, None)
    c.px(17, 4, None)
    c.px(4, 14, None)
    c.hline(5, 16, 4, tar[3])      # flush top bevel
    c.vline(4, 5, 13, tar[3])      # flush left bevel
    c.rect(5, 5, 16, 13, stl[2])
    # Parallel drainage slots (every 2px)
    for gx in range(6, 16, 2):
        c.vline(gx, 6, 12, asp[0])
        c.vline(gx + 1, 6, 12, stl[3])
        c.px(gx + 1, 6, stl[4])
    c.hline(5, 16, 9, stl[3])      # cross-bar

    # --- 2) Organic Multi-Lobed Rain Puddle (flat on deck, x=3..29, y=7..28) ---
    # Outer 1px wet-deck damp meniscus rim
    lobes = [
        (16.0, 18.0, 11.5, 8.2),
        (10.5, 21.0, 7.2, 5.5),
        (22.0, 15.5, 6.8, 5.8),
        (20.5, 22.0, 7.5, 5.2),
    ]
    for lcx, lcy, lrx, lry in lobes:
        c.ellipse(lcx, lcy, lrx, lry, asp[1])

    # Mirror-flat dark puddle water interior
    for lcx, lcy, lrx, lry in lobes:
        c.ellipse(lcx, lcy, lrx - 1.1, lry - 1.0, gls[0])
    c.ellipse(16.0, 18.0, 9.2, 6.4, nav[0])

    # Faint submerged grate corner visible under shallow water (x=10..15, y=9..13)
    for gx in (10, 12, 14):
        c.vline(gx, 10, 12, asp[0])
        c.vline(gx + 1, 10, 12, gls[1])

    # --- 3) Shimmering Cyan Neon Sign Reflection (left-center of puddle, x=7..17, y=12..25) ---
    cyan_ripples = [
        (12, 10, 14, gls[2]),
        (13, 9, 15, gls[4]),
        (14, 10, 16, gls[5]),
        (15, 11, 15, gls[2]),
        (16, 8, 16, gls[4]),
        (17, 9, 15, tea[4]),
        (18, 11, 14, gls[5]),
        (19, 8, 14, gls[2]),
        (20, 7, 15, gls[4]),
        (21, 9, 13, gls[5]),
        (22, 8, 14, gls[3]),
        (23, 9, 12, gls[4]),
        (24, 10, 12, gls[2]),
    ]
    for ry, rx0, rx1, rcol in cyan_ripples:
        c.hline(rx0, rx1, ry, rcol)
    # Brightest cyan specular neon glints on water surface
    c.hline(11, 13, 14, gls[6])
    c.hline(10, 13, 17, gls[6])
    c.hline(9, 11, 21, tea[5])

    # --- 4) Shimmering Amber-Gold Neon Sign Reflection (right of puddle, x=18..26, y=12..24) ---
    amber_ripples = [
        (12, 20, 23, cha[2]),
        (13, 19, 25, org[2]),
        (14, 20, 25, org[4]),
        (15, 19, 24, cha[2]),
        (16, 18, 25, org[3]),
        (17, 19, 24, org[4]),
        (18, 20, 23, org[5]),
        (19, 18, 24, cha[2]),
        (20, 19, 25, org[3]),
        (21, 18, 24, org[4]),
        (22, 19, 23, org[2]),
        (23, 20, 23, org[3]),
    ]
    for ry, rx0, rx1, rcol in amber_ripples:
        c.hline(rx0, rx1, ry, rcol)
    c.px(22, 14, org[5])
    c.px(21, 17, org[5])
    c.px(21, 21, cha[7])

    # Subtle horizontal water-surface ripple threads tying reflections together
    c.hline(14, 19, 15, gls[1])
    c.hline(13, 19, 19, gls[2])

    # Two tiny satellite raindrop beads on deck beside main puddle
    c.rect(26, 8, 27, 9, asp[1])
    c.px(26, 8, gls[3])
    c.rect(4, 23, 5, 24, asp[1])
    c.px(5, 23, gls[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w02-mkt-noodle", 4, 3, "Class A", make_mkt_noodle),
    ("sf-w02-mkt-vend-a", 2, 3, "Class A", make_mkt_vend_a),
    ("sf-w02-mkt-vend-b", 2, 3, "Class A", make_mkt_vend_b),
    ("sf-w02-mkt-holo-ad", 2, 3, "Class A", make_mkt_holo_ad),
    ("sf-w02-mkt-stall", 3, 2, "Class A", make_mkt_stall),
    ("sf-w02-mkt-phone", 2, 3, "Class A", make_mkt_phone),
    ("sf-w02-mkt-atm", 2, 2, "Class A", make_mkt_atm),
    ("sf-w02-mkt-sign-v", 1, 3, "Class A (hang)", make_mkt_sign_v),
    ("sf-w02-mkt-bench", 3, 2, "Class A", make_mkt_bench),
    ("sf-w02-mkt-grate-dc", 2, 2, "Class C (decal)", make_mkt_grate_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF02 Hangar, Cargo & Outpost - Batch sf02_b06 Neon Spaceport Market & Kiosks (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 34, 48, 255), outline=(56, 68, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(50, 58, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(82, 96, 122, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 48, 64, 255), outline=(86, 100, 128, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(152, 168, 192, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
