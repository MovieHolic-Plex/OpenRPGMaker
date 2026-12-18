#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Cyberpunk City batch cp01_b01.

World: cyberpunk_city / Wave: cp01_neon_street_market_bar / Batch: cp01_b01
Title: 네온 야시장 라멘·포장마차·길거리 푸드 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light + neon accents)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. cp-w01-mkt-ramen (4x3 = 64x48, Class A)
# Rain-slick street ramen kiosk with glowing cyan-magenta sign, steaming broth pots, and vinyl curtain.
# ---------------------------------------------------------------------------
def make_mkt_ramen() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    gls = R["glass"]
    tea = R["teal"]
    pnk = R["pink"]
    blu = R["blue"]
    nav = R["navy"]
    blu = R["blue"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]
    ced = R["cedar"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Wet ground contact shadow + faint neon puddle bounce along front base
    c.rect(5, 43, 61, 45, asp[0])
    c.hline(7, 59, 46, asp[1])
    c.hline(9, 28, 45, gls[1])
    c.hline(34, 54, 45, pnk[0])

    # --- 1) 3/4 Rain-Slick Corrugated Canopy Roof (x=2..60, y=3..17 -> 14px 3/4 upper canopy) ---
    c.rect(2, 4, 60, 17, kur[0])
    for cx, cy in ((2, 4), (3, 4), (2, 5), (60, 4), (59, 4), (60, 5)):
        c.px(cx, cy, None)

    # Sloped dark-steel corrugated roof plane (y=5..14) with wet rain sheen on top-left
    c.rect(4, 5, 58, 14, kaw[2])
    c.hline(5, 57, 5, kur[2])
    c.hline(4, 42, 6, kaw[4])
    c.vline(4, 6, 14, kaw[4])
    c.vline(58, 6, 14, kur[1])

    # Corrugated metal ribs & rain-slick specular droplets across 3/4 roof slope
    for rx in range(7, 57, 5):
        c.vline(rx, 5, 14, kur[1])
        c.vline(rx + 1, 5, 14, kaw[4] if rx < 36 else kaw[3])
    for wx, wy in ((9, 7), (14, 8), (15, 9), (24, 6), (33, 7), (48, 8)):
        c.px(wx, wy, gls[5])
    c.px(10, 7, whi[6])

    # Rooftop steam scrubber & exhaust duct on top-left (x=6..17, y=1..9)
    c.rect(6, 1, 16, 9, kur[0])
    c.px(6, 1, None)
    c.px(16, 1, None)
    c.rect(7, 2, 15, 5, stl[4])
    c.hline(7, 14, 2, ibu[6])
    c.rect(9, 3, 13, 4, kur[1])   # top exhaust grille
    c.hline(10, 12, 3, stl[3])
    c.rect(7, 6, 15, 8, kur[2])   # front housing
    c.hline(8, 14, 7, stl[3])
    # Steam wisps drifting from rooftop vent
    for sx, sy, sc in ((9, 0, whi[6]), (11, 0, gls[6]), (13, 1, gls[5])):
        c.px(sx, sy, sc)
    # Braided orange/cyan power cables snaking from vent box into neon sign
    c.hline(16, 20, 6, org[4])
    c.hline(17, 20, 7, tea[4])

    # Front eave gutter & drip lip (y=15..17)
    c.hline(3, 59, 15, kaw[5])
    c.hline(3, 59, 16, kur[2])
    c.hline(3, 59, 17, kur[0])

    # --- 2) Glowing Cyan-Magenta Neon Signboard (x=19..57, y=5..16) ---
    c.rect(19, 5, 57, 16, nav[0])
    # Outer hot-magenta neon tube frame
    c.frame(20, 6, 56, 15, pnk[4])
    c.hline(20, 44, 6, pnk[5])
    c.vline(20, 6, 13, pnk[5])
    # Inner cyan accent divider at x=31
    c.vline(31, 8, 13, gls[4])

    # Left sign emblem (x=22..29, y=7..14): Neon Cyan Ramen Bowl & Lifted Golden Noodles
    c.hline(24, 29, 8, whi[6])     # chopsticks
    c.vline(25, 9, 10, yel[5])     # lifted noodle strands
    c.vline(27, 9, 10, yel[4])
    c.hline(22, 29, 11, gls[6])    # glowing cyan bowl rim
    c.rect(23, 12, 28, 13, tea[4]) # bowl body
    c.hline(24, 27, 14, gls[5])

    # Right sign neon cyber-katakana ("ラーメン" stylized crisp strokes, x=33..54, y=8..13)
    # Glyph 1 (cyan-white)
    c.hline(34, 37, 8, whi[6])
    c.hline(33, 38, 10, gls[6])
    c.vline(37, 11, 12, gls[6])
    c.hline(34, 36, 13, tea[5])
    # Glyph 2 (magenta bar)
    c.hline(40, 43, 10, pnk[5])
    c.hline(40, 43, 11, pnk[3])
    # Glyph 3 (cyan X-stroke)
    c.line(45, 13, 48, 8, gls[6])
    c.px(46, 9, whi[6])
    c.px(48, 12, tea[5])
    # Glyph 4 (magenta-amber stamp)
    c.rect(50, 8, 54, 13, pnk[1])
    c.px(51, 9, whi[6])
    c.hline(51, 53, 12, pnk[5])
    c.px(53, 11, yel[5])

    # Hanging cyberpunk red-magenta lantern under left eave (x=4..8, y=17..24)
    c.vline(6, 17, 18, stl[4])
    c.rect(4, 18, 8, 23, ink[0])
    c.rect(5, 19, 7, 22, red[4])
    c.px(5, 19, yel[5])
    c.px(6, 20, pnk[5])
    c.hline(5, 7, 18, kur[2])
    c.hline(5, 7, 23, kur[2])

    # --- 3) Kitchen Bay, Steaming Broth Pots & Translucent Vinyl Curtain (x=5..58, y=18..28) ---
    # Structural stainless corner posts
    c.rect(5, 17, 8, 29, kur[0])
    c.rect(6, 18, 7, 28, stl[4])
    c.vline(6, 18, 28, ibu[6])
    c.rect(55, 17, 58, 29, kur[0])
    c.rect(56, 18, 57, 28, stl[2])

    # Dark tiled kitchen back wall (x=9..54, y=18..27)
    c.rect(9, 18, 54, 27, kur[0])
    c.rect(10, 19, 32, 26, kur[1])
    c.hline(10, 32, 20, kur[2])

    # Short indigo/magenta noren valence above open left window (x=9..32, y=18..20)
    for nx in (10, 18, 25):
        c.rect(nx, 18, nx + 6, 19, blu[1])
        c.hline(nx, nx + 6, 20, pnk[3])
        c.px(nx + 2, 19, gls[6])

    # Two large steaming stainless broth pots on left (x=10..29, y=22..27)
    # Pot 1: rich golden tonkotsu broth (x=10..19)
    c.rect(10, 22, 19, 27, kur[0])
    c.rect(11, 23, 18, 26, stl[4])
    c.hline(11, 18, 22, ibu[6])
    c.hline(12, 17, 23, yel[4])
    c.px(13, 23, yel[5])
    c.px(16, 23, org[4])
    # Pot 2: spicy red-amber miso broth + noodle basket handle (x=20..29)
    c.rect(20, 22, 29, 27, kur[0])
    c.rect(21, 23, 28, 26, stl[3])
    c.hline(21, 28, 22, ibu[5])
    c.hline(22, 27, 23, red[4])
    c.px(24, 23, org[5])
    c.vline(26, 20, 22, ibu[6])  # mesh strainer handle
    # Rising white & cyan steam wisps above broth pots!
    for sx, sy, sc in [
        (13, 21, whi[6]), (14, 19, cwh[4]), (16, 20, whi[5]),
        (23, 21, whi[6]), (24, 19, gls[5]), (22, 20, cwh[5]),
    ]:
        c.px(sx, sy, sc)

    # Right Half (x=33..54, y=18..27): Hanging Clear/Frosted Vinyl Rain Curtain Strips!
    # Warm magenta/amber interior kitchen glow softly diffused behind the vinyl panels
    c.rect(33, 18, 54, 27, gls[1])
    c.rect(36, 20, 51, 26, gls[2])
    # Warm interior shelf silhouettes glimpsed behind translucent vinyl
    c.rect(38, 22, 43, 25, pnk[2])
    c.hline(38, 43, 22, pnk[4])
    c.rect(46, 21, 50, 25, org[3])
    c.hline(46, 50, 21, yel[4])
    # Vertical overlapping vinyl strip seams + diagonal rain-droplet specular glints
    c.hline(33, 54, 18, stl[4])  # curtain hanger rail
    for vx in (33, 38, 43, 48, 53):
        c.vline(vx, 19, 27, gls[4])
        if vx < 53:
            c.px(vx + 1, 20, gls[6])
            c.px(vx + 2, 21, whi[6])
            c.px(vx + 3, 24, cwh[4])

    # --- 4) 3/4 Wrap-Around Serving Counter & Neon Apron (x=3..59, y=28..44) ---
    c.rect(3, 28, 59, 44, kur[0])
    # 5px deep 3/4 counter top: stainless inner prep deck + warm cedar wood guest bar
    c.rect(4, 28, 58, 29, ibu[5])
    c.rect(4, 30, 58, 31, ced[4])
    c.hline(4, 48, 30, ced[5])
    c.hline(4, 58, 32, ced[6])   # sunlit front counter lip

    # Served ramen bowls, chopsticks & condiment caddy on counter top
    for bx in (12, 26):
        c.hline(bx, bx + 4, 28, whi[6])
        c.px(bx + 1, 28, yel[4])
        c.px(bx + 2, 28, pnk[4])  # naruto swirl
        c.px(bx + 3, 28, grn[4])  # scallion
        c.hline(bx, bx + 4, 29, red[3])
        c.hline(bx + 5, bx + 6, 30, ced[6])
    # Chopstick holder & chili jar at x=42..48
    c.rect(42, 26, 44, 29, kur[2])
    c.hline(42, 44, 25, ced[6])
    c.rect(46, 27, 47, 29, red[4])
    c.px(46, 26, ibu[6])

    # Counter Front Elevation (y=33..43): dark riveted cyber-steel + dual cyan/magenta neon tube
    c.hline(4, 58, 33, kur[0])
    c.rect(4, 34, 58, 43, kur[2])
    # Dual-color under-counter neon tube (y=34..35)
    c.hline(6, 30, 34, gls[6])
    c.hline(10, 24, 34, whi[6])
    c.hline(6, 30, 35, tea[3])
    c.hline(32, 56, 34, pnk[4])
    c.hline(36, 50, 34, pnk[5])
    c.hline(32, 56, 35, pnk[1])

    # Ribbed steel paneling, corner bumpers & stenciled cyber badge
    c.rect(4, 34, 6, 43, stl[3])
    c.vline(4, 34, 43, stl[4])
    c.rect(56, 34, 58, 43, stl[2])
    for rx in range(11, 53, 7):
        c.vline(rx, 36, 42, kur[1])
        c.vline(rx + 1, 36, 42, kur[3])
    # Amber hazard badge on lower-left panel
    c.rect(14, 38, 18, 40, org[4])
    c.px(15, 39, kur[0])
    c.px(17, 39, kur[0])
    # Wet base kickplate
    c.hline(4, 58, 43, kur[1])

    return c


# ---------------------------------------------------------------------------
# 2. cp-w01-mkt-noodle-c (3x2 = 48x32, Class A)
# Compact stainless neon street cart with sizzling griddle, sauce bottles, and LED menu bar.
# ---------------------------------------------------------------------------
def make_mkt_noodle_c() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    pnk = R["pink"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]
    cha = R["cha"]
    crm = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow under cart & wheels
    c.rect(5, 28, 45, 30, asp[0])
    c.hline(8, 43, 31, asp[1])

    # --- 1) Overhead 3/4 Stainless Hood Bar & LED Menu Bar (x=5..42, y=1..8) ---
    c.rect(5, 1, 42, 8, kur[0])
    c.px(5, 1, None)
    c.px(42, 1, None)
    # 3px 3/4 top bevel of overhead menu bar (y=2..4)
    c.rect(6, 2, 41, 4, stl[4])
    c.hline(6, 35, 2, ibu[6])
    c.hline(6, 41, 4, ibu[5])
    # Dark OLED LED Menu Bar Face (y=5..7)
    c.rect(6, 5, 41, 7, nav[0])
    # Glowing LED menu icons & prices (cyan, magenta, amber)
    c.hline(8, 12, 5, pnk[5])
    c.hline(8, 11, 6, pnk[4])
    c.px(14, 5, yel[5])
    c.px(15, 6, org[4])
    c.hline(18, 24, 5, whi[6])
    c.hline(18, 23, 6, gls[6])
    c.hline(27, 32, 5, yel[5])
    c.hline(27, 31, 6, org[4])
    c.rect(35, 5, 39, 6, tea[4])
    c.px(36, 5, whi[6])

    # Chrome telescopic support poles & hanging cooking utensils (y=8..13)
    for px0 in (7, 39):
        c.rect(px0, 8, px0 + 1, 13, kur[0])
        c.vline(px0, 8, 13, ibu[6])
    # Small warm LED task strip under bar
    c.hline(14, 28, 8, yel[4])

    # Left tubular push-handle bar with magenta vinyl grip (x=1..5, y=14..19)
    c.rect(1, 14, 5, 18, kur[0])
    c.px(1, 14, None)
    c.px(1, 18, None)
    c.hline(2, 5, 15, ibu[6])
    c.vline(2, 15, 17, pnk[4])

    # --- 2) 3/4 Stainless Worktop, Sizzling Teppan Griddle & Sauce Bottles (x=5..43, y=12..20) ---
    c.rect(5, 12, 43, 27, kur[0])
    # 8px deep 3/4 brushed stainless steel cart deck (y=12..19)
    c.rect(6, 12, 42, 19, stl[4])
    c.hline(6, 42, 12, ibu[5])
    c.hline(6, 42, 19, whi[6])   # crisp sunlit stainless front lip

    # Recessed Cast-Iron Teppan Griddle (x=8..29, y=13..18)
    c.rect(8, 12, 29, 13, ibu[6])   # rear stainless grease splash guard
    c.rect(8, 13, 29, 18, kur[0])
    c.rect(9, 14, 28, 17, kur[1])
    # Heaped sizzling yakisoba noodles, cabbage, beni-shoga & spatulas!
    noodle_pixels = [
        (11, 15, cha[5]), (12, 14, org[4]), (13, 15, yel[4]), (14, 14, cha[6]),
        (15, 15, org[5]), (16, 16, cha[5]), (17, 14, grn[4]), (18, 15, yel[4]),
        (19, 16, org[4]), (20, 15, red[4]), (21, 14, cha[6]), (22, 15, grn[5]),
        (23, 16, cha[5]), (13, 16, org[4]), (15, 16, yel[4]), (18, 16, cha[4]),
    ]
    for nx, ny, ncol in noodle_pixels:
        c.px(nx, ny, ncol)
    # Twin metal teppan spatulas resting on right side of griddle
    c.hline(25, 27, 15, cwh[5])
    c.hline(25, 27, 17, ibu[6])
    # Sizzle steam wisps rising off hot iron
    c.px(14, 11, whi[6])
    c.px(19, 10, cwh[4])
    c.px(22, 11, whi[5])

    # Right Prep Station: 3 Squeeze Sauce Bottles + Takeaway Trays (x=31..41, y=10..18)
    # Red chili squeeze bottle
    c.rect(31, 12, 32, 16, red[4])
    c.px(31, 11, whi[6])
    # Yellow cyber-mayo bottle
    c.rect(34, 12, 35, 16, yel[4])
    c.px(34, 11, yel[5])
    # Dark yakisoba sauce bottle
    c.rect(37, 12, 38, 16, cha[3])
    c.px(37, 11, org[5])
    # Stack of paper boat trays at front-right corner
    c.rect(39, 15, 41, 17, crm[5])
    c.hline(39, 41, 15, whi[6])

    # --- 3) Stainless Cart Front Body, Neon Strip & Street Wheels (y=20..30) ---
    c.hline(6, 42, 20, kur[0])
    c.rect(6, 21, 42, 26, stl[4])
    c.vline(6, 21, 26, ibu[6])
    c.vline(42, 21, 26, stl[2])
    # Glowing cyan + magenta neon accent strip across front apron (y=21)
    c.hline(7, 26, 21, gls[6])
    c.hline(10, 20, 21, whi[6])
    c.hline(28, 41, 21, pnk[4])
    c.hline(31, 38, 21, pnk[5])

    # Left recessed gas burner control bay with glowing flame dials (x=9..20, y=23..25)
    c.rect(9, 23, 20, 25, kur[1])
    for kx in (11, 15, 18):
        c.px(kx, 24, org[5])
    # Right stainless sliding cabinet door & slapped pink/yellow street stickers (x=23..40, y=23..26)
    c.vline(23, 22, 26, stl[2])
    c.rect(26, 23, 30, 25, pnk[3])
    c.px(27, 24, whi[6])
    c.rect(32, 24, 34, 25, yel[4])

    # Left swivel caster wheel (x=8..12, y=26..29) & Right large cart wheel (x=33..39, y=24..29)
    c.rect(8, 26, 12, 29, kur[0])
    c.rect(9, 27, 11, 28, stl[3])
    c.px(10, 27, ibu[6])

    c.rect(33, 24, 39, 29, kur[0])
    c.px(33, 24, None)
    c.px(39, 24, None)
    c.rect(34, 25, 38, 28, kur[2])
    c.rect(35, 26, 37, 27, ibu[5])
    c.px(36, 26, whi[6])

    return c


# ---------------------------------------------------------------------------
# 3. cp-w01-mkt-sushi (4x2 = 64x32, Class A)
# Cyberpunk conveyor sushi bar counter with glowing plates and frosted glass sneeze guard.
# ---------------------------------------------------------------------------
def make_mkt_sushi() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    pnk = R["pink"]
    blu = R["blue"]
    nav = R["navy"]
    blu = R["blue"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]
    ced = R["cedar"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 61, 30, asp[0])
    c.hline(6, 59, 31, asp[1])

    # --- 1) Frosted Glass Sneeze Guard Canopy Above Track (x=4..59, y=2..10) ---
    # 3/4 sloped frosted glass top shield (y=3..7) + luminous front glass lip (y=8)
    c.rect(4, 3, 59, 8, gls[2])
    c.hline(5, 58, 2, stl[4])       # rear chrome top rail
    c.rect(5, 3, 58, 6, gls[4])     # frosted cyan-tinted glass top plane
    c.hline(6, 45, 4, gls[5])
    # Specular diagonal frosted glass glints
    for gx in (10, 11, 27, 28, 44, 45):
        c.px(gx, 4, whi[6])
        c.px(gx + 1, 5, cwh[5])
    # Front frosted glass lip & neon magenta/cyan under-shield LED wire
    c.hline(4, 59, 7, cwh[5])
    c.hline(4, 59, 8, gls[6])
    # 4 Chrome sneeze-guard arch stanchions anchoring into counter (x=5, 22, 41, 58)
    for sx in (5, 22, 41, 58):
        c.rect(sx, 2, sx + 1, 10, kur[1])
        c.vline(sx, 3, 9, ibu[6])

    # --- 2) Wide 3/4 Counter Top & Kaiten Sushi Conveyor Belt (x=2..61, y=9..19 -> 11px 3/4 top!) ---
    c.rect(2, 9, 61, 28, kur[0])
    c.px(2, 9, None)
    c.px(61, 9, None)

    # Rear dark slate counter trim (y=9..10)
    c.rect(3, 9, 60, 10, kur[3])

    # Recessed Mechanical Kaiten Conveyor Track (x=5..58, y=10..15)
    c.rect(5, 10, 58, 15, kur[0])
    c.rect(6, 11, 57, 14, kur[2])
    # Segmented metallic belt slats & glowing cyan guide rail
    for tx in range(7, 57, 3):
        c.vline(tx, 11, 14, stl[3])
    c.hline(6, 57, 15, tea[3])

    # 5 Glowing Neon Sushi Plates Riding the Conveyor Belt!
    # Plate 1 (x=8..13): Cyan-glowing plate + Neon Maguro/Salmon Nigiri
    c.rect(8, 12, 13, 14, gls[6])
    c.hline(9, 12, 13, whi[6])
    c.hline(9, 12, 11, red[4])
    c.px(10, 11, red[5])

    # Plate 2 (x=18..23): Magenta-glowing plate + Golden Tamago Nigiri
    c.rect(18, 12, 23, 14, pnk[4])
    c.hline(19, 22, 13, pnk[5])
    c.hline(19, 22, 11, yel[4])
    c.px(20, 11, yel[5])
    c.vline(21, 11, 12, kur[0])  # nori band

    # Plate 3 (x=29..34): Amber-glowing plate + Synth-Shrimp Ebi
    c.rect(29, 12, 34, 14, org[5])
    c.hline(30, 33, 13, whi[6])
    c.hline(30, 33, 11, org[4])
    c.px(31, 11, whi[6])

    # Plate 4 (x=40..45): Electric Teal plate + Glowing Ikura Gunkan Pair
    c.rect(40, 12, 45, 14, tea[5])
    c.rect(41, 11, 44, 12, kur[0])
    c.px(41, 11, org[5])
    c.px(43, 11, red[4])

    # Plate 5 (x=50..55): Hot Pink plate + Emerald Synth-Avocado Maki
    c.rect(50, 12, 55, 14, pnk[5])
    c.hline(51, 54, 12, whi[6])
    c.px(51, 11, grn[4])
    c.px(53, 11, grn[5])

    # Front Guest Dining Counter Ledge (y=16..19): sleek synthetic cedar/hinoki bar + tea cups
    c.rect(3, 16, 60, 18, ced[5])
    c.hline(3, 46, 16, ced[6])
    c.hline(3, 60, 19, ibu[6])   # brushed chrome front bumper edge
    # Green tea cups, hot water taps & ginger boxes along guest ledge
    for gx in (15, 36, 48):
        c.rect(gx, 16, gx + 1, 17, tea[4])   # tea cup
        c.px(gx, 16, tea[5])
        c.px(gx + 3, 16, ibu[6])             # chrome hot-water push tap

    # --- 3) Cyberpunk Neon Counter Front Elevation (x=3..60, y=20..28) ---
    c.hline(3, 60, 20, kur[0])
    c.rect(3, 21, 60, 27, nav[0])
    # Upper neon magenta bar (y=21) & lower neon cyan bar (y=26)
    c.hline(4, 59, 21, pnk[4])
    c.hline(6, 40, 21, pnk[5])
    c.hline(4, 59, 26, gls[5])
    c.hline(8, 38, 26, gls[6])

    # Dark fluted cyber panels & brushed chrome pilasters
    for fx in range(5, 59, 3):
        c.vline(fx, 22, 25, kur[2])
    for px0 in (3, 21, 42, 59):
        c.rect(px0, 21, px0 + 1, 27, stl[4])
        c.vline(px0, 21, 27, ibu[6])
    # Chrome footrest rail along bottom front (y=27)
    c.hline(5, 58, 27, stl[4])

    return c


# ---------------------------------------------------------------------------
# 4. cp-w01-mkt-stool (3x1 = 48x16, Class A)
# Row of three bolted chrome diner stools with worn magenta vinyl seats.
# ---------------------------------------------------------------------------
def make_mkt_stool() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    pnk = R["pink"]
    kin = R["kinari"]
    whi = R["white"]
    asp = R["asphalt"]

    # Continuous bolted dark-steel floor anchor runner & soft contact shadow (y=12..15)
    c.rect(4, 14, 45, 15, asp[0])
    c.rect(4, 13, 43, 14, kur[1])
    c.hline(5, 42, 13, stl[3])

    # Three bolted chrome swivel diner stools centered at cx = 8, 24, 40
    for idx, scx in enumerate((8, 24, 40)):
        # 1) Bolted circular chrome floor flange (x=scx-4..scx+4, y=12..14)
        c.rect(scx - 4, 12, scx + 4, 14, kur[0])
        c.hline(scx - 3, scx + 3, 12, stl[4])
        c.hline(scx - 3, scx + 3, 13, ibu[5])
        # Exposed floor bolts on left & right of flange
        c.px(scx - 3, 13, whi[6])
        c.px(scx + 3, 13, stl[2])

        # 2) Gleaming chrome pedestal column & circular footrest ring (y=8..12)
        c.rect(scx - 1, 8, scx + 1, 12, kur[0])
        c.vline(scx - 1, 8, 12, whi[6])   # bright chrome specular strip
        c.vline(scx, 8, 12, ibu[5])
        c.vline(scx + 1, 8, 12, stl[2])
        # Chrome footrest hoop (x=scx-3..scx+3, y=10)
        c.hline(scx - 3, scx + 3, 10, ibu[6])
        c.px(scx - 4, 10, kur[1])
        c.px(scx + 4, 10, kur[1])

        # 3) Plump 3/4 Swivel Diner Cushion with Worn Magenta Vinyl & Ribbed Chrome Rim (y=1..8)
        c.rect(scx - 5, 2, scx + 5, 7, kur[0])
        c.hline(scx - 4, scx + 4, 1, kur[0])
        c.hline(scx - 4, scx + 4, 8, kur[0])
        c.px(scx - 5, 2, None)
        c.px(scx + 5, 2, None)

        # 3/4 Top Vinyl Seat Plane (y=2..5)
        c.rect(scx - 4, 2, scx + 4, 5, pnk[3])
        c.hline(scx - 3, scx + 2, 2, pnk[4])
        c.hline(scx - 4, scx + 1, 3, pnk[4])
        c.px(scx - 2, 3, pnk[5])          # top-left vinyl sheen
        c.px(scx - 1, 3, whi[5])

        # Authentic street-worn scuff/patch details varying subtly per stool
        if idx == 0:
            c.px(scx + 2, 4, kin[3])      # faded vinyl wear scuff
            c.px(scx + 3, 4, pnk[2])
        elif idx == 1:
            c.hline(scx + 1, scx + 2, 4, kin[2])  # stitched tape/scuff mark
            c.px(scx, 5, pnk[2])
        else:
            c.px(scx - 3, 4, kin[3])
            c.px(scx + 2, 5, pnk[2])

        # Cushion vertical side band (y=6) + fluted chrome & neon-reflection collar (y=7)
        c.hline(scx - 4, scx + 4, 6, pnk[1])
        c.px(scx - 4, 6, pnk[2])
        c.hline(scx - 4, scx + 4, 7, ibu[6])
        c.px(scx - 2, 7, whi[6])
        c.px(scx + 1, 7, gls[5])          # cool cyan street neon reflected in chrome band
        c.px(scx + 3, 7, stl[3])

    return c


# ---------------------------------------------------------------------------
# 5. cp-w01-mkt-vend-dr (2x3 = 32x48, Class A)
# Tall glowing cyberpunk beverage vending machine stocked with neon-lit cans and holo ticker.
# ---------------------------------------------------------------------------
def make_mkt_vend_dr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    gls = R["glass"]
    tea = R["teal"]
    pnk = R["pink"]
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    yel = R["yellow"]
    fol = R["foliage"]
    grn = R["green"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow + subtle cyan floor glow
    c.rect(6, 44, 29, 46, asp[0])
    c.hline(7, 28, 47, asp[1])
    c.hline(9, 22, 45, gls[2])

    # Main tall dark-steel chassis (x=4..27, y=3..44)
    c.rect(4, 3, 27, 44, nav[0])
    for cx, cy in ((4, 3), (5, 3), (4, 4), (27, 3), (26, 3), (27, 4)):
        c.px(cx, cy, None)

    # --- 1) 3/4 Top Plane & Projecting Holo Ticker Visor (y=4..15 -> 12px upper 3/4 volume) ---
    c.rect(5, 4, 26, 10, kaw[3])
    c.hline(6, 25, 4, kaw[2])
    c.hline(5, 20, 5, kaw[5])
    c.vline(5, 5, 10, kaw[5])
    # Top exhaust chiller grate (x=9..22, y=5..7)
    c.rect(9, 5, 22, 7, kur[1])
    c.hline(10, 21, 6, stl[3])

    # Projecting Translucent Holo Ticker Band across upper brow (x=2..29, y=9..14)
    c.rect(2, 10, 3, 13, ibu[5])   # left holo emitter bracket
    c.rect(28, 10, 29, 13, stl[3]) # right holo emitter bracket
    c.rect(4, 9, 27, 14, nav[0])
    c.hline(4, 27, 9, gls[6])      # bright cyan holo top scanbeam
    c.hline(4, 27, 14, pnk[4])     # hot magenta holo bottom scanbeam
    # Scrolling neon holo ticker waveform & lightning glyph (y=10..13)
    c.rect(5, 10, 26, 13, blu[1])
    ticker_pts = [
        (6, 11, whi[6]), (7, 10, yel[5]), (7, 11, yel[5]), (8, 12, org[5]),
        (11, 11, gls[6]), (12, 11, whi[6]), (13, 12, gls[6]),
        (16, 10, pnk[5]), (17, 11, pnk[4]), (18, 12, pnk[5]),
        (21, 11, tea[5]), (22, 11, whi[6]), (24, 11, gls[6]), (25, 12, tea[4]),
    ]
    for tx, ty, tcol in ticker_pts:
        c.px(tx, ty, tcol)
    c.hline(4, 27, 15, kur[0])

    # --- 2) Front Elevation, Backlit Can Showcase & Smart Control Column (y=16..43) ---
    c.rect(5, 16, 26, 42, kur[2])
    c.vline(4, 16, 42, gls[5])     # exposed left vertical cyan neon tube
    c.vline(4, 17, 29, gls[6])
    c.vline(27, 16, 42, kur[1])

    # Backlit Neon Beverage Window (x=6..19, y=17..33)
    c.rect(6, 17, 19, 33, nav[0])
    c.rect(7, 18, 18, 32, gls[1])
    c.hline(7, 18, 18, whi[6])     # blazing top interior LED strip

    # Shelf 1 (y=19..21): Electric Cyan & Ice-Blue Energy Cans
    c.hline(7, 18, 22, ibu[5])
    for cx_can, c_top, c_body in [(8, whi[6], gls[5]), (11, whi[6], gls[6]), (14, gls[6], blu[4]), (16, whi[6], tea[4])]:
        c.rect(cx_can, 19, cx_can + 1, 21, c_body)
        c.px(cx_can, 19, c_top)

    # Shelf 2 (y=24..26): Radioactive Lime-Green & Neon Magenta Cans
    c.hline(7, 18, 27, ibu[5])
    for cx_can, c_top, c_body in [(8, whi[6], fol[5]), (11, grn[5], fol[4]), (14, pnk[5], pnk[3]), (16, whi[6], pnk[4])]:
        c.rect(cx_can, 24, cx_can + 1, 26, c_body)
        c.px(cx_can, 24, c_top)

    # Shelf 3 (y=29..31): High-Voltage Amber-Gold & Cobalt Boost Cans
    c.hline(7, 18, 32, ibu[5])
    for cx_can, c_top, c_body in [(8, yel[5], org[4]), (11, whi[6], yel[4]), (14, gls[6], blu[4]), (16, pnk[5], pnk[3])]:
        c.rect(cx_can, 29, cx_can + 1, 31, c_body)
        c.px(cx_can, 29, c_top)

    # Specular diagonal glass streak across window
    c.px(8, 20, whi[6])
    c.px(9, 21, gls[6])

    # Right Control & Holo-Preview Column (x=20..25, y=17..33)
    c.rect(20, 17, 25, 33, kur[1])
    c.rect(21, 18, 24, 22, nav[0])  # mini OLED screen
    c.vline(22, 19, 21, pnk[5])
    c.px(23, 19, gls[6])
    c.px(23, 21, yel[5])
    # Illuminated selection buttons & cred-tap pad
    for by in (24, 26, 28):
        c.px(21, by, gls[6])
        c.px(23, by, pnk[4] if by == 26 else tea[4])
    c.rect(21, 30, 24, 32, tea[1])
    c.rect(22, 31, 23, 31, tea[5])

    # Chilled Can Pickup Flap & Base Plinth (y=35..44)
    c.rect(7, 35, 24, 40, kur[0])
    c.rect(8, 36, 23, 39, kur[2])
    c.hline(9, 22, 36, gls[6])     # glowing cyan pickup light
    c.hline(8, 23, 39, stl[3])
    c.rect(5, 42, 26, 43, kur[1])
    c.rect(6, 43, 9, 44, stl[3])
    c.rect(22, 43, 25, 44, stl[2])

    return c


# ---------------------------------------------------------------------------
# 6. cp-w01-mkt-vend-fd (2x3 = 32x48, Class A)
# Chunky retro-future hot-meal vending kiosk with amber dispensing bay and kanji sticker decals.
# ---------------------------------------------------------------------------
def make_mkt_vend_fd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    con = R["concrete"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    pnk = R["pink"]
    grn = R["green"]
    gls = R["glass"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow + warm amber floor bounce
    c.rect(6, 44, 29, 46, asp[0])
    c.hline(7, 28, 47, asp[1])
    c.hline(8, 19, 45, cha[2])

    # Left side external insulated heater conduit pipe (x=2..4, y=19..37)
    c.rect(2, 19, 4, 37, kur[0])
    c.vline(3, 20, 36, stl[4])
    for ry in (22, 28, 34):
        c.hline(2, 3, ry, org[4])

    # Top-right compact steam exhaust stack (x=21..25, y=1..5)
    c.rect(21, 1, 25, 5, kur[0])
    c.rect(22, 2, 24, 4, stl[4])
    c.hline(22, 24, 2, ibu[6])
    c.px(23, 0, whi[5])            # warm food steam puff

    # Main chunky retro-future body (x=4..28, y=4..44)
    c.rect(4, 4, 28, 44, kur[0])
    for cx, cy in ((4, 4), (5, 4), (4, 5), (28, 4), (27, 4), (28, 5)):
        c.px(cx, cy, None)

    # --- 1) 3/4 Chunky Retro-Future Top Deck & Amber Marquee Brow (y=5..15 -> 11px visible top) ---
    c.rect(5, 5, 27, 12, con[4])
    c.hline(6, 26, 5, con[3])
    c.hline(5, 21, 6, con[5])
    c.vline(5, 6, 12, con[5])
    # Bolted microwave-heater service plate on top plane (x=8..19, y=7..10)
    c.rect(8, 7, 19, 10, kur[2])
    c.rect(9, 8, 18, 9, stl[3])
    c.px(9, 8, ibu[6])
    c.px(18, 8, ibu[6])

    # Glowing Amber-Orange Retro Hot-Meal Header Brow (y=12..15)
    c.rect(5, 12, 27, 14, red[1])
    c.hline(5, 27, 12, org[5])
    c.hline(6, 20, 13, yel[5])
    c.px(8, 13, whi[6])
    c.px(12, 13, whi[6])
    c.rect(22, 13, 25, 14, red[4]) # red bento seal badge
    c.px(23, 13, whi[6])
    c.hline(5, 27, 15, kur[0])

    # --- 2) Chunky Front Elevation, Bento Carousel & Amber Dispensing Bay (y=16..43) ---
    c.rect(5, 16, 27, 42, con[4])
    c.vline(5, 16, 42, con[5])     # sunlit retro cream-grey left frame
    c.vline(27, 16, 42, con[2])    # shaded right frame
    # Retro orange-red racing stripe across mid-chassis
    c.hline(5, 27, 29, org[4])

    # Upper Heated Bento & Cup-Noodle Window (x=6..18, y=17..28)
    c.rect(6, 17, 18, 28, cha[0])
    c.rect(7, 18, 17, 27, cha[2])
    c.hline(7, 17, 18, yel[5])     # warm interior filament bar
    # Tier 1 (y=19..22): Cup-noodle tubs (white/red/gold)
    c.hline(7, 17, 22, stl[4])
    for nx, col_lbl in ((8, red[4]), (11, org[4]), (14, grn[4])):
        c.rect(nx, 19, nx + 1, 21, whi[6])
        c.hline(nx, nx + 1, 20, col_lbl)
    # Tier 2 (y=24..26): Stacked synth-bento boxes
    c.hline(7, 17, 27, stl[4])
    c.rect(8, 24, 11, 26, red[3])
    c.px(9, 24, whi[6])
    c.px(10, 24, yel[5])
    c.rect(13, 24, 16, 26, org[3])
    c.px(14, 24, grn[4])
    c.px(15, 24, whi[6])

    # Right Push-Button Panel & Kanji Sticker Decals (x=19..26, y=17..28)
    c.rect(19, 17, 26, 28, kur[1])
    # Green VFD price readout
    c.rect(20, 18, 25, 20, kur[0])
    c.hline(21, 24, 19, grn[5])
    # Chunky mechanical selection buttons
    for by in (22, 24):
        c.px(20, by, org[5])
        c.px(22, by, yel[5])
        c.px(24, by, whi[5])
    # Coin & cred slot
    c.hline(21, 24, 26, stl[5])

    # Prominent Glowing Amber Hot-Meal Dispensing Bay (x=6..19, y=31..40)
    c.rect(6, 31, 19, 40, kur[0])
    c.rect(7, 32, 18, 39, org[2])
    c.hline(7, 18, 32, yel[5])     # blazing amber warming lamp
    c.hline(8, 16, 32, whi[6])
    c.rect(8, 33, 17, 38, org[4])  # warm amber chamber glow
    # Freshly heated bento tray sitting inside amber bay (x=9..15, y=36..38)
    c.rect(9, 36, 15, 38, red[3])
    c.hline(10, 14, 36, whi[6])
    c.px(12, 36, yel[5])
    c.hline(7, 18, 35, gls[5])     # half-raised glass pickup door edge

    # Slapped Kanji & Street Sticker Decals on right lower panel (x=20..26, y=31..40)
    # White vertical kanji ofuda sticker with dark ink strokes + red hanko stamp
    c.rect(21, 31, 24, 37, whi[5])
    c.px(22, 32, kur[0])
    c.px(23, 33, kur[0])
    c.px(22, 34, kur[0])
    c.px(22, 36, red[4])
    # Tilted neon pink cyber sticker overlapping below
    c.rect(20, 38, 25, 40, pnk[4])
    c.hline(21, 24, 39, whi[6])

    # Heavy bolted industrial feet (y=42..44)
    c.rect(5, 42, 27, 43, kur[2])
    c.rect(6, 43, 10, 44, kur[1])
    c.rect(22, 43, 26, 44, kur[1])

    return c


# ---------------------------------------------------------------------------
# 7. cp-w01-mkt-fryer (2x2 = 32x32, Class A)
# Countertop glass warming cabinet filled with glowing-lit skewers and fried snacks.
# ---------------------------------------------------------------------------
def make_mkt_fryer() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    pnk = R["pink"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    grn = R["green"]
    cha = R["cha"]
    crm = R["cream"]
    whi = R["white"]
    asp = R["asphalt"]

    # Contact shadow
    c.rect(5, 28, 28, 30, asp[0])

    # --- 1) 3/4 Stainless & Tempered Glass Top Canopy (x=4..27, y=3..10 -> 8px 3/4 top!) ---
    c.rect(4, 3, 27, 10, kur[1])
    c.px(4, 3, None)
    c.px(27, 3, None)
    # Brushed stainless outer top frame
    c.rect(5, 4, 26, 9, ibu[5])
    c.hline(5, 21, 4, ibu[6])
    # Top glass skylight pane revealing warm amber heat glow underneath (x=7..24, y=5..8)
    c.rect(7, 5, 24, 8, gls[2])
    c.rect(8, 6, 22, 8, org[3])
    c.hline(9, 14, 5, gls[6])      # top glass specular reflection
    c.px(10, 5, whi[6])
    c.hline(5, 26, 9, whi[6])      # sunlit front chrome rim

    # Mini glowing red-yellow "HOT" sign tag clamped on top-left (x=5..11, y=2..4)
    c.rect(5, 1, 11, 4, kur[0])
    c.rect(6, 2, 10, 3, red[4])
    c.px(7, 2, yel[5])
    c.px(9, 2, whi[6])

    # --- 2) Transparent Glass Warming Showcase Body (x=4..27, y=11..22) ---
    c.rect(4, 11, 27, 22, kur[0])
    # Chrome corner posts
    c.vline(5, 11, 22, ibu[6])
    c.vline(26, 11, 22, stl[3])

    # Warm amber-lit glass cabinet interior (x=6..25, y=11..22)
    c.rect(6, 11, 25, 22, cha[1])
    # Top glowing infrared amber heat lamp tube
    c.hline(6, 25, 11, yel[5])
    c.hline(9, 21, 11, whi[6])

    # Upper Chrome Wire Rack (y=16): 5 Glowing-Lit Skewers (x=7..24, y=12..16)
    c.hline(6, 25, 16, stl[5])
    skewer_specs = [
        (7, org[4], yel[5]),
        (10, red[4], org[5]),
        (13, org[5], grn[4]),
        (18, red[4], yel[4]),
        (21, org[4], org[5]),
    ]
    for sx, c1, c2 in skewer_specs:
        c.px(sx, 12, crm[5])       # bamboo stick tip
        c.rect(sx, 13, sx + 1, 15, c1)
        c.px(sx, 13, c2)           # hot glaze highlight
        c.px(sx + 1, 15, cha[4])

    # Lower Slanted Tray (y=18..22): Crispy Golden Tempura, Katsu & Karaage Fried Snacks!
    c.hline(6, 25, 22, ibu[5])
    # Paper tray 1 (left: crispy karaage nuggets, x=7..14, y=18..21)
    c.rect(7, 20, 14, 21, crm[5])
    c.rect(8, 18, 13, 20, org[4])
    c.px(8, 18, yel[5])
    c.px(10, 18, org[5])
    c.px(12, 19, yel[4])
    # Paper tray 2 (right: golden fried katsu cutlets, x=17..24, y=18..21)
    c.rect(17, 20, 24, 21, whi[5])
    c.rect(18, 18, 23, 20, org[5])
    c.hline(18, 22, 18, yel[5])
    c.px(21, 19, org[3])

    # Central sliding glass seam & crisp diagonal glass reflections
    c.vline(15, 12, 21, gls[4])
    c.px(7, 13, whi[6])
    c.px(8, 14, gls[6])
    c.px(23, 14, gls[5])
    c.px(24, 15, whi[6])

    # --- 3) Heated Stainless Countertop Base & Neon Trim (x=4..27, y=23..29) ---
    c.rect(4, 23, 27, 28, kur[0])
    c.rect(5, 23, 26, 27, stl[4])
    c.hline(5, 26, 23, ibu[6])
    # Neon cyan/magenta market accent stripe across base (y=24)
    c.hline(6, 16, 24, gls[6])
    c.hline(17, 25, 24, pnk[4])
    # Thermostat dial, amber heat LED & green power pip (y=26)
    c.rect(7, 25, 8, 26, kur[1])
    c.px(7, 25, org[5])
    c.px(11, 26, grn[5])
    c.hline(15, 24, 26, kur[2])    # vent slit
    # Rubberized counter feet (y=28..29)
    c.rect(5, 28, 8, 29, kur[1])
    c.rect(23, 28, 26, 29, kur[1])

    return c


# ---------------------------------------------------------------------------
# 8. cp-w01-mkt-crates (2x2 = 32x32, Class A)
# Stacked vented cyan and orange street-market polymer crates beside an insulated ice chest.
# ---------------------------------------------------------------------------
def make_mkt_crates() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    yel = R["yellow"]
    pnk = R["pink"]
    grn = R["green"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 30, 30, asp[0])

    # --- 1) Bottom-Left Vented Orange Polymer Crate (x=2..16, y=15..28) ---
    c.rect(2, 15, 16, 28, kur[0])
    c.rect(3, 16, 15, 27, org[3])
    c.vline(3, 16, 27, org[4])     # sunlit left corner rib
    c.vline(15, 16, 27, org[2])    # right corner rib
    c.hline(3, 15, 16, org[4])
    # Moulded handle cutout & vertical vented polymer slots
    c.hline(7, 11, 18, kur[0])
    for vx in (5, 7, 9, 11, 13):
        c.vline(vx, 21, 25, org[0])
    c.hline(3, 15, 27, org[2])

    # --- 2) Top-Left Stacked Vented Cyan Polymer Crate (x=3..17, y=3..16 -> shifted 1px right) ---
    c.rect(3, 3, 17, 16, kur[0])
    c.px(3, 3, None)
    c.px(17, 3, None)
    # 3/4 Open Crate Top Rim & Packed Market Ingredients (y=4..9 -> 6px 3/4 top!)
    c.rect(4, 4, 16, 9, tea[4])
    c.hline(4, 14, 4, tea[5])
    c.rect(5, 5, 15, 8, tea[0])    # recessed dark crate interior
    # Packed produce & vacuum-sealed synth-fish packs peeking out of top crate
    c.rect(6, 5, 9, 7, cwh[5])     # silver synth-protein pouch
    c.px(7, 5, whi[6])
    c.rect(10, 4, 12, 7, grn[4])   # fresh green leeks/bok choy protruding 1px
    c.px(11, 4, grn[5])
    c.rect(13, 6, 14, 7, pnk[4])   # magenta sauce/bottle cap
    c.hline(4, 16, 9, tea[5])      # crisp sunlit front top rim

    # Cyan Crate Front Face with Vented Lattice & White Barcode Tag (y=10..15)
    c.rect(4, 10, 16, 15, tea[3])
    c.vline(4, 10, 15, tea[4])
    c.hline(8, 12, 11, tea[0])     # hand-grip cutout
    for vx in (6, 8, 10, 12, 14):
        c.vline(vx, 13, 14, tea[0])
    # Slapped white market barcode label on left rib
    c.rect(5, 11, 6, 12, whi[6])

    # --- 3) Foreground Right Insulated Cyberpunk Ice Chest (x=13..29, y=12..29) ---
    c.rect(13, 12, 29, 29, kur[0])
    c.px(13, 12, None)
    c.px(29, 12, None)

    # 3/4 Hinged Cool-White Insulated Lid (y=13..18 -> 6px deep 3/4 top!)
    c.rect(14, 13, 28, 18, cwh[4])
    c.hline(14, 25, 13, whi[6])    # crisp top-left sunlit lid edge
    c.vline(14, 13, 18, whi[6])
    # Recessed cup/ice-pack indents on cooler lid
    c.rect(17, 15, 19, 16, cwh[2])
    c.rect(23, 14, 25, 16, gls[5]) # chilled cyan gel pack resting on lid
    c.px(24, 14, whi[6])
    c.hline(14, 28, 18, cwh[5])    # front lid bevel

    # Cooler Front Body (y=19..28): Cobalt/Ice-Blue Polymer + Heavy Latches + Side Handles
    c.hline(14, 28, 19, blu[1])    # lid seam
    c.rect(14, 20, 28, 28, blu[3])
    c.vline(14, 20, 28, blu[4])
    c.vline(28, 20, 28, blu[2])
    # Twin heavy black/chrome flip latches across lid seam (x=17, x=25)
    for lx in (17, 25):
        c.rect(lx, 18, lx + 1, 20, kur[1])
        c.px(lx, 19, ibu[6])
    # Moulded white side carry handles (x=13, x=29 at y=21..23)
    c.rect(12, 21, 13, 23, kur[0])
    c.px(13, 22, cwh[5])
    c.rect(29, 21, 30, 23, kur[0])
    c.px(29, 22, cwh[3])
    # Crisp cyber ice crystal / frost emblem on cooler front (x=20..22, y=22..25)
    c.vline(21, 22, 25, whi[6])
    c.hline(19, 23, 23, gls[6])
    c.px(21, 23, whi[6])
    # Orange drain plug at bottom-right
    c.px(26, 27, org[5])

    return c


# ---------------------------------------------------------------------------
# 9. cp-w01-mkt-table (2x2 = 32x32, Class A)
# Scuffed folding street table with neon cup, chopstick jar, and chili dispenser.
# ---------------------------------------------------------------------------
def make_mkt_table() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]
    pnk = R["pink"]
    red = R["red"]
    org = R["orange"]
    ced = R["cedar"]
    crm = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow pads under folding scissor legs
    c.rect(5, 27, 28, 29, asp[0])

    # --- 1) Folding Tubular Steel Scissor Legs Underneath (y=18..28) ---
    # Rear shaded legs for 3/4 depth
    c.line(8, 18, 12, 26, kur[2])
    c.line(23, 18, 19, 26, kur[2])
    # Horizontal cross-brace bar
    c.hline(8, 23, 23, stl[2])
    # Front sunlit chrome-steel X-legs on left (x=5..11) and right (x=20..26)
    c.line(6, 18, 10, 27, kur[0])
    c.line(7, 18, 11, 27, stl[4])
    c.line(10, 18, 6, 27, ibu[5])
    c.line(21, 18, 25, 27, kur[0])
    c.line(22, 18, 26, 27, stl[3])
    c.line(25, 18, 21, 27, ibu[5])
    # Rubber foot caps
    for fx in (6, 10, 21, 25):
        c.rect(fx, 27, fx + 1, 28, kur[1])

    # --- 2) 3/4 Scuffed Folding Metal Tabletop (x=3..28, y=7..18 -> 9px top + 2px folded rim) ---
    c.rect(3, 7, 28, 18, kur[0])
    for cx, cy in ((3, 7), (28, 7), (3, 18), (28, 18)):
        c.px(cx, cy, None)

    # Tabletop 3/4 plane (y=8..15): scuffed brushed gunmetal steel
    c.rect(4, 8, 27, 15, stl[4])
    c.hline(4, 22, 8, ibu[5])
    c.vline(4, 8, 15, ibu[5])
    # Authentic street scuffs, scratch lines & darker wear patches
    c.hline(12, 16, 13, stl[5])
    c.px(17, 14, ibu[6])
    c.rect(14, 10, 16, 11, stl[3])
    c.px(23, 13, stl[2])
    # Corner rivets
    for rx, ry in ((5, 9), (26, 9), (5, 15), (26, 15)):
        c.px(rx, ry, ibu[6])

    # Folded steel front apron rim (y=16..17) + peeled pink neon sticker tag
    c.hline(4, 27, 16, ibu[6])     # crisp front tabletop edge
    c.hline(4, 27, 17, stl[2])
    c.hline(8, 11, 17, pnk[4])     # tiny street sticker on table edge

    # --- 3) Tabletop Street-Food Condiments & Neon Cup (protruding in 3/4, y=3..14) ---
    # A. Chopstick Jar (top-left, x=6..10, y=3..12)
    # Fanning wooden chopsticks sticking out top
    for cx_st, cy_st, ccol in [
        (6, 4, ced[5]), (7, 3, crm[5]), (7, 4, ced[6]), (8, 3, ced[5]),
        (8, 4, crm[6]), (9, 3, ced[6]), (9, 4, ced[4]), (10, 4, crm[5]),
    ]:
        c.px(cx_st, cy_st, ccol)
    c.rect(6, 5, 10, 6, ced[5])
    # Dark stainless/ceramic cylinder body (y=7..12)
    c.rect(6, 7, 10, 12, kur[0])
    c.rect(7, 7, 9, 11, kur[2])
    c.vline(7, 7, 11, stl[4])
    c.hline(7, 9, 7, ibu[6])

    # B. Chili Oil Dispenser Jar (center, x=13..16, y=5..11)
    c.rect(13, 6, 16, 11, kur[0])
    c.hline(14, 15, 5, ibu[6])     # flip-top metal cap & tiny spoon tip
    c.px(16, 5, stl[5])
    c.hline(14, 15, 6, red[4])     # red cap collar
    c.rect(14, 7, 15, 10, red[3])  # glowing chili oil seen through glass
    c.px(14, 8, red[5])
    c.px(15, 9, org[4])

    # C. Glowing Neon Beverage Cup with Pink Straw (front-right, x=20..24, y=6..14)
    c.vline(23, 6, 8, pnk[5])      # neon pink straw
    c.px(24, 6, pnk[4])
    c.rect(20, 9, 24, 14, kur[0])
    c.hline(21, 23, 9, whi[6])     # glowing cup rim
    c.rect(21, 10, 23, 13, gls[5]) # translucent electric cyan drink
    c.vline(21, 10, 12, gls[6])
    c.px(22, 11, tea[5])

    # D. Folded white paper napkin pack (front-left, x=8..11, y=13..14)
    c.rect(8, 13, 11, 14, cwh[5])
    c.px(8, 13, whi[6])

    return c


# ---------------------------------------------------------------------------
# 10. cp-w01-mkt-puddle (3x2 = 48x32, Class C, decal=true)
# Walkable wet asphalt puddle reflecting pink and cyan neon strips with soggy flyers.
# Flat ground decal: organic silhouette, ZERO upright elevation, ZERO drop shadow.
# ---------------------------------------------------------------------------
def make_mkt_puddle() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    tar = R["tarmac"]
    stl = R["steel"]
    gls = R["glass"]
    tea = R["teal"]
    pnk = R["pink"]
    blu = R["blue"]
    nav = R["navy"]
    ink = R["ink"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    crm = R["cream"]
    kin = R["kinari"]
    cwh = R["coolwhite"]
    whi = R["white"]
    kur = R["kuro"]

    # --- 1) Organic Multi-Lobed Rain Puddle Footprint (flat on wet asphalt) ---
    lobes = [
        (23.5, 16.5, 17.5, 9.5),
        (13.0, 14.5, 9.5, 7.2),
        (34.0, 18.0, 10.2, 7.5),
        (20.0, 21.5, 10.0, 6.0),
        (29.5, 11.5, 8.5, 5.8),
    ]
    # Outer 1.3px damp asphalt meniscus edge
    for lcx, lcy, lrx, lry in lobes:
        c.ellipse(lcx, lcy, lrx, lry, asp[1])
    for lcx, lcy, lrx, lry in lobes:
        c.ellipse(lcx, lcy, lrx - 1.1, lry - 1.0, tar[0])

    # Deep mirror-dark rainwater core
    for lcx, lcy, lrx, lry in lobes:
        c.ellipse(lcx, lcy, lrx - 2.1, lry - 1.8, gls[0])
    c.ellipse(23.5, 16.5, 13.8, 6.8, nav[0])
    c.ellipse(14.5, 15.0, 6.8, 4.5, ink[0])

    # Small satellite rain splash beads on asphalt around puddle perimeter
    c.rect(4, 9, 5, 10, asp[1])
    c.px(5, 9, gls[3])
    c.rect(42, 10, 44, 11, asp[1])
    c.px(43, 10, pnk[3])
    c.rect(9, 25, 11, 26, asp[1])
    c.px(10, 25, gls[2])

    # --- 2) Shimmering Pink / Magenta Neon Strip Reflection (left-center water, x=8..23, y=9..23) ---
    pink_ripples = [
        (9, 13, 17, pnk[1]),
        (10, 11, 19, pnk[3]),
        (11, 12, 20, pnk[4]),
        (12, 10, 18, pnk[1]),
        (13, 9, 21, pnk[3]),
        (14, 11, 22, pnk[5]),
        (15, 10, 19, ink[0]),     # dark ripple break
        (16, 9, 21, pnk[4]),
        (17, 11, 20, pnk[5]),
        (18, 12, 22, pnk[2]),
        (19, 13, 21, pnk[4]),
        (20, 15, 22, pnk[3]),
        (21, 16, 21, pnk[1]),
    ]
    for ry, rx0, rx1, rcol in pink_ripples:
        c.hline(rx0, rx1, ry, rcol)
    # Blazing white-pink neon core reflections
    c.hline(14, 17, 11, pnk[5])
    c.hline(13, 17, 14, whi[6])
    c.hline(13, 16, 17, whi[5])

    # --- 3) Shimmering Electric Cyan Neon Strip Reflection (center-right water, x=23..40, y=8..24) ---
    cyan_ripples = [
        (8, 27, 32, gls[2]),
        (9, 26, 34, gls[4]),
        (10, 25, 35, gls[5]),
        (11, 27, 33, gls[1]),     # dark ripple break
        (12, 24, 36, tea[4]),
        (13, 25, 37, gls[6]),
        (14, 24, 35, gls[3]),
        (15, 23, 38, gls[5]),
        (16, 25, 39, tea[5]),
        (17, 24, 36, nav[0]),     # dark ripple break
        (18, 25, 39, gls[4]),
        (19, 26, 40, gls[6]),
        (20, 28, 38, tea[4]),
        (21, 29, 37, gls[3]),
        (22, 31, 36, gls[2]),
    ]
    for ry, rx0, rx1, rcol in cyan_ripples:
        c.hline(rx0, rx1, ry, rcol)
    # Brightest white-cyan tube reflection glints
    c.hline(28, 33, 13, whi[6])
    c.hline(28, 34, 16, whi[6])
    c.hline(30, 35, 19, gls[6])

    # Subtle warm amber lantern shimmer between the two neon strips (x=21..25, y=19..23)
    c.hline(21, 24, 20, org[3])
    c.hline(22, 25, 22, org[4])
    c.px(23, 22, yel[5])

    # --- 4) Soggy Street Flyers Stuck Flat to Wet Pavement & Puddle Edge ---
    # Flyer A (bottom-left puddle shoreline, x=12..20, y=21..26): half-soaked cream promo flyer
    c.rect(12, 22, 19, 26, crm[2])   # waterlogged dark-cream half
    c.rect(13, 21, 20, 24, crm[4])   # slightly drier upper sheet
    c.px(12, 26, None)
    c.hline(14, 18, 21, crm[5])
    c.hline(14, 18, 22, pnk[3])      # printed magenta headline bar
    c.hline(14, 17, 24, kur[2])      # fine print line
    c.px(18, 23, tea[3])

    # Flyer B (upper-right damp asphalt rim, x=34..42, y=5..10): wet cyan-white club handbill
    c.rect(34, 5, 42, 10, stl[3])    # soaked outer paper edge
    c.px(34, 5, asp[1])
    c.px(42, 10, asp[1])
    c.rect(35, 6, 41, 9, cwh[4])
    c.hline(36, 40, 6, cwh[5])
    c.hline(36, 40, 7, red[3])       # bold red promo banner
    c.rect(36, 8, 38, 9, blu[2])     # graphic block
    c.px(40, 8, kur[2])

    # Tiny torn yellow metro/lottery stub stuck near lower-right edge (x=31..34, y=24..25)
    c.rect(31, 24, 34, 25, yel[3])
    c.px(32, 24, yel[4])
    c.px(33, 25, kur[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("cp-w01-mkt-ramen", 4, 3, "Class A", make_mkt_ramen),
    ("cp-w01-mkt-noodle-c", 3, 2, "Class A", make_mkt_noodle_c),
    ("cp-w01-mkt-sushi", 4, 2, "Class A", make_mkt_sushi),
    ("cp-w01-mkt-stool", 3, 1, "Class A", make_mkt_stool),
    ("cp-w01-mkt-vend-dr", 2, 3, "Class A", make_mkt_vend_dr),
    ("cp-w01-mkt-vend-fd", 2, 3, "Class A", make_mkt_vend_fd),
    ("cp-w01-mkt-fryer", 2, 2, "Class A", make_mkt_fryer),
    ("cp-w01-mkt-crates", 2, 2, "Class A", make_mkt_crates),
    ("cp-w01-mkt-table", 2, 2, "Class A", make_mkt_table),
    ("cp-w01-mkt-puddle", 3, 2, "Class C (decal)", make_mkt_puddle),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 18, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Cyberpunk City cp01_neon_street_market_bar - Batch cp01_b01 Neon Night Market & Street Food (4x QA + 1x | fable-city.json)",
        fill=(232, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 28, 44, 255), outline=(64, 66, 96, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 42, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 52, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 70, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 70, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(90, 96, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 42, 62, 255), outline=(92, 98, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("cp-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 196, 255))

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
