#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 — Batch c11_b03.

Category: c11_civic_police / c11_b03 (Fire Station & 119 Rescue Gear — 10 items)
Palette:  harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, #000000=0px)
View:     Strict 3/4 orthographic physical-depth perspective (Form-Class A/B/C)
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

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)


def _hex_rgba(h: str) -> Color:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [_hex_rgba(c) for c in cols] for k, cols in raw["ramps"].items()}


R = load_ramps()
ALLOWED_RGB = {c[:3] for ramp in R.values() for c in ramp}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never exist in locked palette"


class Canvas:
    """Pixel-exact RGBA canvas strictly locked to fable-city.json."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        x0 = max(0, int(cx - rx - 1))
        x1 = min(self.w - 1, int(cx + rx + 1))
        y0 = max(0, int(cy - ry - 1))
        y1 = min(self.h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px[x, y] = c

    def save(self, out_path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation {(r,g,b)} at ({x},{y})"
        self.img.save(out_path)


# ---------------------------------------------------------------------------
# 1. mo2k-c11-fire-gear-rack (3x3 = 48x48, Class C)
# Red wire firehouse turnout-gear rack neatly hanging yellow-striped bunker
# coats, red helmets, and rubber fire boots
# ---------------------------------------------------------------------------
def gen_fire_gear_rack() -> Canvas:
    c = Canvas(48, 48)
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]
    navy = R["navy"]
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    glass = R["glass"]
    pave = R["pavement"]
    cream = R["cream"]

    # Ground contact shadow (offset down-right under open wire frame & casters)
    c.rect(5, 43, 45, 45, pave[1])
    c.rect(6, 44, 46, 46, pave[0])

    # Back red wire grid mesh (open wire bars between 3 bays, Class C open depth)
    for bx in range(6, 42, 3):
        for y in range(11, 40, 2):
            c.set(bx, y, maple[2])
    for hy in (15, 22, 29, 36):
        c.hline(5, 42, hy, maple[2])

    # Rear vertical red posts (shifted higher/darker for 3/4 open-frame depth)
    for px in (5, 17, 29, 41):
        c.vline(px, 7, 41, maple[1])

    # Top open wire shelf (3px 3/4 depth wire grate: y=7..9 + 1px bright front bar y=10)
    c.rect(4, 7, 43, 9, red[2])
    for gx in range(6, 42, 2):
        c.vline(gx, 7, 9, maple[1])
    c.hline(4, 43, 6, maple[0])
    c.hline(4, 43, 10, red[4])
    c.hline(5, 42, 11, maple[1])

    # Bottom open wire boot shelf (y=39..41 + front bar y=42)
    c.rect(4, 39, 43, 41, red[2])
    for gx in range(6, 42, 2):
        c.vline(gx, 39, 41, maple[1])
    c.hline(4, 43, 42, red[4])
    c.hline(4, 43, 43, maple[0])

    # Front vertical red tubular steel posts (y=8..43, cleanly framing the 3 locker bays)
    for px in (16, 30):
        c.vline(px, 8, 42, maple[0])
        c.vline(px + 1, 8, 42, red[3])
    c.vline(3, 7, 43, maple[0])
    c.vline(4, 7, 43, red[4])
    c.vline(43, 7, 43, red[3])
    c.vline(44, 7, 43, maple[0])

    # 3 Iconic Red Fire Helmets resting proudly on top wire grate (y=2..9, bays x=10, 23, 36)
    for i, cx in enumerate((10, 23, 36)):
        # Wide firefighter rear/side brim resting on grate (y=7..8)
        c.hline(cx - 4, cx + 4, 8, maple[0])
        c.hline(cx - 4, cx + 4, 7, red[3])
        c.set(cx - 4, 7, red[4])
        c.set(cx + 4, 7, red[2])
        # Helmet dome crown (y=2..6)
        c.rect(cx - 3, 4, cx + 3, 6, red[3])
        c.hline(cx - 2, cx + 2, 3, red[4])
        c.hline(cx - 2, cx + 2, 2, maple[0])
        c.vline(cx - 3, 4, 6, maple[0])
        c.vline(cx + 3, 4, 6, maple[0])
        # Warm top-left specular gleam
        c.set(cx - 2, 4, red[5])
        c.set(cx - 1, 3, red[5])
        # Brass/white leather front shield badge ("119") + clear flip visor
        shield_col = cw[5] if i == 1 else yel[4]
        c.rect(cx - 1, 4, cx + 1, 6, shield_col)
        c.set(cx, 5, red[3] if i == 1 else yel[2])
        c.hline(cx - 2, cx + 2, 7, glass[5])

    # Coat hook rail under top shelf
    c.hline(5, 42, 12, steel[3])
    for cx in (10, 23, 36):
        c.set(cx, 12, cw[5])

    # 3 Tailored Turnout Bunker Coats hanging neatly in each bay (y=13..33)
    for i, cx in enumerate((10, 23, 36)):
        # Sloped shoulders & open red thermal collar
        c.hline(cx - 3, cx + 3, 14, navy[2])
        c.hline(cx - 2, cx + 2, 13, navy[3])
        c.hline(cx - 1, cx + 1, 13, red[3])  # high-vis red collar lining
        # Torso body (cx-3..cx+3, y=15..32) + distinct hanging sleeves (cx-4, cx+4, y=15..29)
        c.rect(cx - 3, 15, cx + 3, 32, navy[1])
        c.vline(cx - 4, 16, 29, navy[2])     # left lit sleeve
        c.vline(cx - 5, 16, 29, navy[0])     # left sleeve outline
        c.vline(cx + 4, 16, 29, navy[0])     # right shaded sleeve
        # 1px armpit/sleeve crease ticks so sleeves read separate from torso
        c.vline(cx - 3, 20, 29, kuro[0])
        c.vline(cx + 3, 20, 29, kuro[0])
        # Center storm-flap & brass snaps
        c.vline(cx, 15, 32, navy[2])
        c.vline(cx + 1, 15, 32, kuro[1])
        for sy in (17, 21, 26, 31):
            c.set(cx, sy, steel[5])

        # Hi-vis NFPA triple-trim reflective stripes (yellow-silver-yellow)
        # Chest band + sleeve cuff bands
        for ry, col in ((21, yel[4]), (22, cw[5]), (23, yel[3])):
            c.hline(cx - 2, cx + 2, ry, col)
        c.set(cx - 4, 26, yel[4])
        c.set(cx - 4, 27, cw[5])
        c.set(cx + 4, 26, yel[2])
        c.set(cx + 4, 27, cw[3])
        # Lower skirt hem band (y=28..30)
        for ry, col in ((28, yel[4]), (29, cw[5]), (30, yel[3])):
            c.hline(cx - 2, cx + 2, ry, col)
        c.hline(cx - 3, cx + 3, 33, kuro[0])

        # Chest right-angle survivor flashlight / mic detail
        if i != 1:
            c.rect(cx + 1, 17, cx + 2, 19, yel[5])
            c.set(cx + 1, 17, cream[6])
        else:
            c.rect(cx + 1, 17, cx + 2, 19, kuro[2])
            c.set(cx + 2, 16, steel[4])
            c.set(cx + 1, 18, R["green"][4])

    # 3 Pairs of Rubber Fireman Boots on bottom wire shelf (y=35..41)
    for cx in (10, 23, 36):
        for bx in (cx - 3, cx + 1):
            c.rect(bx, 35, bx + 1, 40, kuro[2])
            c.vline(bx, 35, 40, kuro[3])
            c.hline(bx, bx + 1, 35, yel[4])  # yellow top trim & pull loops
            c.set(bx, 40, yel[4])            # yellow steel-toe cap
            c.set(bx + 1, 40, kuro[0])

    # 4 Swivel caster wheels under posts
    for wx in (4, 16, 30, 43):
        c.rect(wx, 43, wx + 1, 43, steel[4])
        c.rect(wx, 44, wx + 1, 45, kuro[1])
        c.set(wx, 44, kuro[3])

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c11-fire-pole-brass (1x4 = 16x64, Class C)
# Iconic gleaming vertical brass fire-station sliding pole anchored into a
# circular red-and-yellow floor landing pad
# ---------------------------------------------------------------------------
def gen_fire_pole_brass() -> Canvas:
    c = Canvas(16, 64)
    yel = R["yellow"]
    org = R["orange"]
    cream = R["cream"]
    red = R["red"]
    maple = R["maple"]
    kuro = R["kuro"]
    steel = R["steel"]
    pave = R["pavement"]

    # Ground contact shadow beneath circular landing mat (down-right)
    c.ellipse_fill(8.5, 57.5, 6.8, 4.8, pave[0])

    # 3/4 Circular floor safety landing mat (x=1..14, y=49..61)
    c.ellipse_fill(7.5, 56.5, 6.6, 4.4, maple[0])
    c.ellipse_fill(7.5, 55.8, 6.2, 4.0, red[1])
    for y in range(49, 60):
        for x in range(1, 15):
            dx = (x - 7.5) / 6.3
            dy = (y - 54.5) / 4.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.82:
                    c.set(x, y, maple[0] if y >= 55 else yel[1])
                elif d2 > 0.42:
                    sector = ((x - 2) // 3 + (0 if y < 55 else 1)) % 2
                    if sector == 0:
                        c.set(x, y, red[4] if (x + y) < 62 else red[3])
                    else:
                        c.set(x, y, yel[5] if (x + y) < 62 else yel[4])
                else:
                    c.set(x, y, kuro[3] if x < 8 and y < 55 else kuro[2])

    for x in range(3, 13):
        c.set(x, 60, maple[0])
        c.set(x, 59, yel[3] if x in (4, 5, 8, 9, 12) else red[2])

    # Brass floor anchor flange collar around pole base (x=5..10, y=53..56)
    c.rect(5, 54, 10, 56, yel[2])
    c.hline(6, 9, 53, yel[4])
    c.hline(6, 9, 56, yel[0])
    c.set(6, 54, cream[6])
    c.set(9, 55, yel[1])

    # Top 2nd-floor ceiling drop-hole safety flange & red trim ring (x=2..13, y=1..8)
    c.ellipse_fill(7.5, 4.5, 5.8, 3.2, maple[0])
    c.ellipse_fill(7.5, 4.5, 5.0, 2.5, red[3])
    c.ellipse_fill(7.5, 4.2, 4.5, 2.0, red[4])
    c.ellipse_fill(7.5, 4.8, 3.6, 1.6, kuro[0])
    c.set(3, 4, steel[5])
    c.set(12, 4, steel[4])
    c.hline(6, 9, 2, red[5])

    # Gleaming cylindrical vertical brass pole (x=6..9, y=4..54, 4px cylinder)
    for y in range(4, 55):
        c.set(6, y, yel[1])
        c.set(7, y, yel[5])
        c.set(8, y, yel[3])
        c.set(9, y, org[1])

    for gy in (10, 11, 22, 23, 35, 36, 46, 47):
        c.set(7, gy, cream[6])
        c.set(8, gy + 1, yel[4])
    c.hline(5, 10, 7, yel[3])
    c.set(6, 7, cream[6])
    c.set(10, 7, yel[0])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c11-scba-air-rack (2x3 = 32x48, Class A)
# Fire-station yellow cylinder storage rack loaded with high-pressure yellow
# SCBA air tanks and full-face masks
# ---------------------------------------------------------------------------
def gen_scba_air_rack() -> Canvas:
    c = Canvas(32, 48)
    yel = R["yellow"]
    org = R["orange"]
    cream = R["cream"]
    steel = R["steel"]
    kuro = R["kuro"]
    red = R["red"]
    glass = R["glass"]
    green = R["green"]
    pave = R["pavement"]

    c.rect(5, 45, 29, 46, pave[0])
    c.vline(29, 8, 45, pave[1])

    c.rect(3, 3, 28, 45, yel[0])

    # Class A Top Horizontal 3/4 Deck (y=4..9 = 6px deep flat yellow steel top)
    c.rect(4, 4, 27, 8, yel[4])
    c.hline(4, 27, 4, yel[3])
    c.rect(5, 5, 18, 7, yel[5])
    c.rect(6, 2, 13, 5, steel[2])
    c.rect(7, 3, 12, 4, steel[4])
    c.set(8, 3, cream[6])
    c.set(10, 3, green[4])
    c.hline(6, 13, 1, steel[0])
    c.rect(21, 5, 25, 7, org[3])
    c.set(22, 6, kuro[1])
    c.set(24, 6, kuro[1])

    c.hline(4, 27, 9, cream[6])
    c.hline(4, 27, 10, yel[1])

    c.rect(4, 10, 5, 43, yel[4])
    c.rect(26, 10, 27, 43, yel[2])
    for hy in range(13, 41, 4):
        c.set(4, hy, kuro[1])
        c.set(5, hy + 1, kuro[1])
        c.set(26, hy, kuro[1])
        c.set(27, hy + 1, kuro[1])

    c.rect(6, 11, 25, 42, kuro[1])
    c.hline(6, 25, 11, kuro[0])

    for sy in (21, 32):
        c.hline(5, 26, sy, yel[4])
        c.hline(6, 25, sy + 1, yel[1])

    # Tier 1: 3 Full-Face SCBA Respirator Masks
    for mx in (9, 16, 22):
        c.rect(mx - 2, 13, mx + 2, 19, kuro[2])
        c.hline(mx - 1, mx + 1, 12, kuro[3])
        c.rect(mx - 1, 14, mx + 1, 16, glass[4])
        c.set(mx - 1, 14, glass[6])
        c.set(mx + 1, 16, glass[2])
        c.rect(mx - 1, 17, mx, 18, red[4])
        c.set(mx + 1, 18, steel[5])

    # Tier 2 & Tier 3: 2x4 High-Pressure Yellow SCBA Air Tanks
    for ty in (23, 34):
        for tx in (8, 13, 18, 23):
            c.rect(tx - 1, ty + 2, tx + 1, ty + 8, yel[3])
            c.vline(tx - 1, ty + 3, ty + 7, yel[5])
            c.vline(tx, ty + 2, ty + 8, yel[4])
            c.vline(tx + 1, ty + 3, ty + 7, org[2])
            c.set(tx, ty + 1, steel[5])
            c.set(tx - 1, ty + 1, red[4])
            c.set(tx + 1, ty + 2, cream[6])
            c.hline(tx - 1, tx + 1, ty + 5, kuro[1])
            c.set(tx, ty + 5, R["white"][5])

    c.hline(4, 27, 43, steel[3])
    c.hline(4, 27, 44, kuro[1])
    c.hline(3, 28, 45, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c11-fire-hose-dryer (2x2 = 32x32, Class C)
# Red steel firehouse mobile hose rack stacked with neatly coiled
# white-and-crimson fire hoses and brass nozzles
# ---------------------------------------------------------------------------
def gen_fire_hose_dryer() -> Canvas:
    c = Canvas(32, 32)
    red = R["red"]
    maple = R["maple"]
    white = R["white"]
    cream = R["cream"]
    yel = R["yellow"]
    steel = R["steel"]
    kuro = R["kuro"]
    pave = R["pavement"]

    c.rect(4, 28, 29, 30, pave[0])
    c.rect(5, 27, 28, 29, pave[1])

    c.hline(4, 27, 3, maple[1])
    c.hline(4, 27, 14, maple[1])
    c.hline(4, 27, 24, maple[1])
    c.vline(5, 3, 25, maple[1])
    c.vline(26, 3, 25, maple[1])

    def draw_hose_coil(x0: int, y0: int, kind: str) -> None:
        if kind == "white":
            dark, mid, lit, hi, stripe = white[1], white[3], white[5], white[6], red[3]
        else:
            dark, mid, lit, hi, stripe = maple[1], red[2], red[4], red[5], yel[4]
        c.rect(x0, y0 + 1, x0 + 3, y0 + 7, mid)
        c.hline(x0 + 1, x0 + 2, y0, hi)
        c.hline(x0, x0 + 3, y0 + 1, lit)
        c.hline(x0, x0 + 3, y0 + 2, hi)
        c.vline(x0, y0 + 1, y0 + 7, lit)
        c.vline(x0 + 3, y0 + 1, y0 + 7, dark)
        c.hline(x0 + 1, x0 + 2, y0 + 4, stripe)
        c.hline(x0 + 1, x0 + 2, y0 + 8, dark)
        c.set(x0 + 1, y0 + 6, yel[5])
        c.set(x0 + 2, y0 + 6, yel[3])

    for hx, hkind in ((6, "white"), (11, "red"), (16, "white"), (21, "white")):
        draw_hose_coil(hx, 5, hkind)

    for hx, hkind in ((6, "red"), (11, "white"), (16, "red"), (21, "white")):
        draw_hose_coil(hx, 16, hkind)

    for by in (14, 25):
        c.hline(3, 27, by, red[4])
        c.hline(3, 27, by + 1, maple[0])

    c.vline(2, 4, 26, maple[0])
    c.vline(3, 3, 26, red[4])
    c.set(4, 2, red[5])
    c.set(3, 2, maple[0])

    c.vline(26, 3, 26, red[3])
    c.vline(27, 4, 26, maple[0])
    c.set(25, 2, red[4])
    c.set(26, 2, maple[0])

    for ny in (8, 18):
        c.rect(27, ny, 29, ny + 3, yel[3])
        c.vline(28, ny - 1, ny + 2, yel[5])
        c.set(28, ny - 1, cream[6])
        c.set(29, ny + 2, red[3])
        c.set(27, ny + 3, kuro[1])

    for rx in (6, 24):
        c.rect(rx, 26, rx + 1, 27, kuro[1])
    for fx in (3, 26):
        c.rect(fx, 27, fx + 1, 27, steel[5])
        c.rect(fx, 28, fx + 1, 29, kuro[2])
        c.set(fx, 28, kuro[4])
        c.set(fx + 1, 29, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c11-rescue-jaws-table (3x2 = 48x32, Class A)
# Red-steel firehouse rescue bench displaying hydraulic jaws-of-life spreader,
# circular rescue saw, axe, and rope coils
# ---------------------------------------------------------------------------
def gen_rescue_jaws_table() -> Canvas:
    c = Canvas(48, 32)
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]
    org = R["orange"]
    cream = R["cream"]
    steel = R["steel"]
    cw = R["coolwhite"]
    kuro = R["kuro"]
    cedar = R["cedar"]
    white = R["white"]
    pave = R["pavement"]

    # Ground contact shadow (down-right)
    c.rect(4, 29, 46, 30, pave[0])
    c.vline(46, 8, 29, pave[1])

    # Strictly vertical Class A heavy workbench silhouette (x=2..45, y=5..29)
    c.rect(2, 5, 45, 29, maple[0])

    # --- Deep 9px 3/4 Brushed Dark-Steel & Stainless Tabletop (y=6..14) ---
    c.rect(3, 6, 44, 13, steel[3])
    c.hline(3, 44, 6, steel[2])
    c.rect(4, 7, 25, 11, steel[4])
    # Dark rubber anti-slip work mat under hydraulic spreader on left
    c.rect(4, 7, 18, 12, kuro[1])
    # Crisp 1px bright stainless front bevel lip (y=14) + 1px under-eave shadow (y=15)
    c.hline(3, 44, 14, cw[5])
    c.hline(3, 44, 15, maple[0])

    # --- Distinct, High-Readability Tabletop Rescue Tools ---
    # (A) Hydraulic Jaws-of-Life Spreader (x=4..17, y=4..12)
    c.hline(5, 9, 5, cw[5])
    c.hline(6, 10, 6, steel[5])
    c.set(4, 4, cw[5])
    c.set(5, 5, cw[5])
    c.hline(5, 9, 10, cw[4])
    c.hline(6, 10, 9, steel[4])
    c.set(4, 11, cw[5])
    c.rect(9, 6, 11, 9, steel[2])
    c.set(10, 7, cw[5])
    # Yellow/crimson hydraulic cylinder + black loop handle
    c.rect(12, 6, 16, 9, yel[4])
    c.hline(12, 16, 6, yel[5])
    c.hline(12, 16, 9, yel[1])
    c.rect(15, 7, 16, 8, red[4])
    c.hline(12, 15, 4, kuro[2])
    c.set(12, 5, kuro[1])
    c.set(17, 8, yel[4])

    # (B) Circular K12 Rescue Rotary Saw (x=19..29, y=3..11) — crisp silver disc + yellow/black engine
    c.ellipse_fill(21.8, 7.5, 3.3, 3.0, kuro[0])
    c.ellipse_fill(21.8, 7.5, 2.7, 2.4, cw[5])
    c.set(20, 7, steel[4])
    c.set(23, 8, steel[4])
    c.set(22, 7, kuro[1])          # arbor bolt
    c.rect(24, 5, 25, 10, kuro[2]) # blade guard
    c.rect(26, 6, 29, 10, yel[4])  # hi-vis yellow motor block (cleanly distinct from red axe!)
    c.hline(26, 28, 6, yel[5])
    c.rect(27, 7, 28, 8, kuro[1])
    c.hline(25, 28, 4, kuro[1])

    # (C) Fireman's Pickhead Axe (x=31..37, y=5..13) — vivid crimson head, silver edge, light ash handle
    c.rect(31, 6, 33, 9, red[3])
    c.hline(31, 33, 6, red[4])
    c.vline(30, 6, 9, cw[5])       # gleaming steel cutting edge
    c.set(34, 7, red[4])           # rear pick spike
    for i in range(5):
        c.set(32 + i, 9 + (i // 2), cream[5])
        c.set(32 + i, 10 + (i // 2), cedar[4])

    # (D) Coiled White-and-Crimson Rescue Kernmantle Rope (x=38..43, y=5..11)
    c.ellipse_fill(40.5, 8.0, 3.2, 2.6, kuro[1])
    c.ellipse_fill(40.5, 7.8, 2.5, 2.0, white[5])
    c.set(39, 7, white[6])
    c.set(40, 6, white[6])
    c.set(41, 6, red[4])           # crimson tracer fleck
    c.set(39, 9, red[3])           # crimson tracer fleck
    c.set(42, 8, white[4])
    c.rect(40, 7, 41, 8, kuro[2])  # open coil center hole

    # --- Front Crimson Heavy-Duty Tool Cabinet Base (y=16..28) ---
    c.rect(3, 16, 44, 27, red[3])
    c.vline(3, 16, 27, red[4])
    c.vline(44, 16, 27, red[1])

    for dy in (17, 21, 25):
        c.rect(5, dy, 16, dy + 2, red[2])
        c.hline(5, 16, dy, red[4])
        c.hline(8, 13, dy + 1, cw[4])

    c.rect(18, 17, 29, 26, kuro[2])
    c.frame(18, 17, 29, 26, red[1])
    for hx in range(19, 29):
        c.set(hx, 18, yel[4] if hx % 2 == 0 else kuro[1])
    c.rect(20, 20, 21, 21, cream[6])
    c.rect(23, 20, 24, 21, cream[6])
    c.rect(26, 20, 27, 21, red[4])
    c.rect(20, 23, 27, 25, yel[3])
    c.hline(20, 27, 23, yel[5])

    c.rect(31, 17, 42, 26, red[2])
    c.frame(31, 17, 42, 26, maple[1])
    c.vline(32, 18, 25, steel[5])
    c.hline(36, 38, 21, white[6])
    c.vline(37, 20, 22, white[6])

    c.hline(3, 44, 28, kuro[1])

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c11-fire-dispatch-brd (3x2 = 48x32, Class B)
# Fire-station wall dispatch board showing glowing city sector alarm map,
# unit status lights, and red bell strobe
# ---------------------------------------------------------------------------
def gen_fire_dispatch_brd() -> Canvas:
    c = Canvas(48, 32)
    steel = R["steel"]
    kuro = R["kuro"]
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]
    org = R["orange"]
    green = R["green"]
    glass = R["glass"]
    blue = R["blue"]
    white = R["white"]
    cw = R["coolwhite"]
    pave = R["pavement"]

    c.rect(4, 29, 46, 30, pave[0])
    c.vline(46, 7, 29, pave[1])

    # Top Fire Alarm Gong Bell + Flashing Red Strobe Beacon (x=18..29, y=1..5)
    c.rect(18, 2, 22, 5, red[3])
    c.hline(19, 21, 1, red[4])
    c.set(19, 2, red[5])
    c.set(20, 3, cw[5])
    c.set(23, 3, steel[4])
    c.rect(25, 2, 29, 4, red[4])
    c.hline(26, 28, 1, red[5])
    c.rect(26, 2, 27, 3, yel[5])
    c.hline(25, 29, 5, steel[4])

    # Class B Slim Wall-Panel Frame (x=2..45, y=5..28)
    c.hline(2, 45, 5, kuro[0])
    c.hline(3, 44, 6, cw[4])
    c.rect(2, 7, 45, 28, kuro[0])
    c.rect(3, 7, 44, 26, kuro[2])
    c.vline(3, 7, 26, steel[4])
    c.vline(44, 7, 26, kuro[1])

    # Left/Center Panel (x=5..30, y=8..24): Glowing City Sector Alarm GIS Map
    c.rect(5, 8, 30, 24, glass[0])
    c.frame(5, 8, 30, 24, kuro[1])
    for gx in (11, 17, 23):
        c.vline(gx, 9, 23, glass[1])
    for gy in (13, 18):
        c.hline(6, 29, gy, glass[1])
    river_pts = [(6, 20), (7, 20), (8, 19), (9, 19), (10, 18), (11, 17), (12, 17),
                 (13, 16), (14, 16), (15, 15), (16, 15), (17, 15), (18, 14), (19, 14),
                 (20, 13), (21, 13), (22, 12), (23, 12), (24, 11), (25, 11), (26, 10), (27, 10), (28, 9)]
    for rx, ry in river_pts:
        c.set(rx, ry, glass[3])
        if ry + 1 <= 23:
            c.set(rx, ry + 1, glass[2])
    c.hline(6, 29, 16, steel[2])
    c.vline(15, 9, 23, steel[2])
    c.vline(25, 9, 23, steel[2])
    for dx, dy in ((15, 15), (15, 14), (15, 13), (15, 12), (16, 12), (17, 12), (18, 12), (19, 11), (20, 11)):
        c.set(dx, dy, org[4])
    c.rect(14, 15, 16, 17, blue[4])
    c.set(15, 16, white[6])
    c.rect(19, 10, 23, 13, red[2])
    c.rect(20, 10, 22, 12, red[4])
    c.set(21, 11, yel[5])
    c.set(9, 11, green[4])
    c.set(9, 22, green[4])
    c.set(27, 20, yel[4])
    c.set(26, 14, green[5])
    c.rect(6, 9, 11, 10, red[3])
    c.set(7, 9, white[6])
    c.set(9, 9, white[6])
    c.set(10, 9, yel[5])

    # Right Panel (x=32..42, y=8..24): Unit Status Matrix & Digital 119 Readout
    c.rect(32, 8, 42, 24, kuro[1])
    c.rect(33, 9, 41, 12, maple[1])
    c.vline(34, 9, 11, yel[5])
    c.vline(36, 9, 11, yel[5])
    c.rect(38, 9, 40, 10, red[5])
    c.vline(40, 9, 11, red[5])
    c.set(39, 9, yel[5])

    unit_leds = [
        (14, red[4], red[5], cw[4]),
        (17, red[4], yel[4], cw[4]),
        (20, green[4], green[5], cw[3]),
        (23, yel[4], green[4], cw[3]),
    ]
    for ry, led1, led2, label_c in unit_leds:
        c.hline(33, 36, ry, label_c)
        c.set(38, ry, led1)
        c.set(39, ry, led2)
        c.set(41, ry, green[4] if led1 == green[4] else red[4])

    c.hline(3, 44, 26, cw[4])
    c.hline(3, 44, 27, steel[3])
    c.rect(7, 25, 12, 26, red[4])
    c.set(7, 26, red[2])
    c.set(12, 26, red[2])

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c11-fire-ext-cabinet (2x3 = 32x48, Class A)
# Recessed crimson indoor building fire-hydrant hose cabinet with red alarm
# beacon, push button, and hose reel icon
# ---------------------------------------------------------------------------
def gen_fire_ext_cabinet() -> Canvas:
    c = Canvas(32, 48)
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    kuro = R["kuro"]
    glass = R["glass"]
    pave = R["pavement"]

    c.rect(6, 45, 28, 46, pave[0])
    c.vline(28, 9, 45, pave[1])

    c.rect(4, 5, 27, 45, maple[0])

    # Class A Top Horizontal 3/4 Deck (y=6..10 = 5px flat top + 1px front lip y=11 + eave y=12)
    c.rect(5, 6, 26, 10, red[3])
    c.hline(5, 26, 6, red[2])
    c.rect(6, 7, 18, 9, red[4])
    c.hline(5, 26, 11, red[5])
    c.hline(5, 26, 12, maple[1])

    # Red Dome Fire Alarm Beacon Lamp centered on top deck (x=13..18, y=1..7)
    c.rect(13, 6, 18, 7, cw[4])
    c.hline(13, 18, 7, steel[2])
    c.rect(13, 3, 18, 5, red[3])
    c.hline(14, 17, 2, red[4])
    c.hline(14, 17, 1, maple[0])
    c.vline(12, 3, 6, maple[0])
    c.vline(19, 3, 6, maple[0])
    c.rect(14, 3, 15, 4, yel[5])
    c.set(16, 3, red[5])

    c.rect(5, 13, 26, 42, red[3])
    c.vline(5, 13, 42, red[4])
    c.vline(26, 13, 42, maple[1])

    # Upper Transmitter & Bell Section (y=13..20)
    c.rect(7, 14, 24, 19, red[2])
    c.hline(7, 24, 13, maple[1])
    c.hline(7, 24, 20, red[4])
    c.rect(9, 15, 12, 18, white[5])
    c.rect(10, 16, 11, 17, red[4])
    c.set(10, 16, red[5])
    for gx in (15, 17, 19):
        for gy in (15, 17):
            c.set(gx, gy, maple[0])
    c.set(16, 16, maple[0])
    c.set(18, 16, maple[0])
    c.hline(21, 23, 15, white[6])
    c.hline(21, 23, 17, white[4])
    c.set(22, 18, yel[5])

    # Lower Hydrant Hose Door (y=22..41)
    c.frame(7, 22, 24, 41, maple[1])
    c.vline(8, 23, 40, red[4])

    c.frame(9, 24, 20, 36, steel[4])
    c.rect(10, 25, 19, 35, glass[1])
    c.ellipse_fill(14.5, 30.5, 3.8, 3.8, white[2])
    c.ellipse_fill(14.5, 30.5, 3.0, 3.0, white[5])
    c.ellipse_fill(14.5, 30.5, 1.8, 1.8, red[3])
    c.set(14, 30, yel[4])
    c.vline(18, 26, 33, yel[4])
    c.set(18, 26, red[4])
    for i in range(4):
        c.set(10 + i, 28 - i, glass[5])

    c.hline(9, 20, 38, white[6])
    c.hline(9, 15, 39, yel[4])

    c.rect(22, 29, 23, 33, cw[5])
    c.vline(23, 29, 33, steel[3])
    c.set(22, 31, kuro[1])

    c.rect(5, 43, 26, 44, kuro[2])
    c.hline(5, 26, 43, steel[2])

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c11-hazmat-barrel-kit (2x2 = 32x32, Class A)
# Bright yellow hazmat spill-response wheeled bin beside folded yellow
# protective chemical suit and hazard cones
# ---------------------------------------------------------------------------
def gen_hazmat_barrel_kit() -> Canvas:
    c = Canvas(32, 32)
    yel = R["yellow"]
    org = R["orange"]
    cream = R["cream"]
    red = R["red"]
    blue = R["blue"]
    white = R["white"]
    kuro = R["kuro"]
    steel = R["steel"]
    glass = R["glass"]
    pave = R["pavement"]

    # Ground contact shadow tying wheeled drum, spill crate, and cones together
    c.rect(4, 28, 30, 30, pave[0])
    c.rect(3, 27, 29, 29, pave[1])

    # --- (A) Left: Bright Yellow Hazmat Spill-Response Wheeled Overpack Drum (x=2..16, y=2..28) ---
    # Rear dark wheel peeking out at lower back-right (x=15..16, y=24..27)
    c.rect(15, 24, 16, 27, kuro[1])
    c.set(16, 25, steel[4])

    # Helper for cylindrical 1px front curve offset across x=3..15
    def cyl_arc(x: int) -> int:
        if x in (3, 15):
            return 0
        if x in (4, 5, 13, 14):
            return 1
        return 2

    # Strictly vertical drum walls (x=2..16, y=6..26) — zero trapezoid taper!
    for y in range(6, 27):
        c.set(2, y, yel[0])
        c.set(3, y, yel[4])
        c.set(4, y, yel[5])
        c.set(5, y, yel[5])
        c.rect(6, y, 11, y, yel[4])
        c.rect(12, y, 14, y, yel[3])
        c.set(15, y, yel[2])
        c.set(16, y, yel[0])

    # Curved 3/4 cylindrical bottom rim (y=26 + cyl_arc)
    for x in range(3, 16):
        by = 26 + cyl_arc(x)
        c.set(x, by - 1, yel[2])
        c.set(x, by, yel[0])

    # True 3/4 Elliptical Screw-Top Lid (y=2..9 — matching view34-guide OK barrel!)
    c.ellipse_fill(9.0, 5.5, 7.2, 3.4, yel[0])
    c.ellipse_fill(9.0, 5.3, 6.2, 2.6, yel[4])
    c.ellipse_fill(8.5, 4.9, 4.6, 1.8, yel[5])
    # Molded twist-lock cross handle on top of drum lid
    c.hline(5, 13, 5, cream[6])
    c.hline(6, 12, 6, yel[2])
    # Elliptically curved front lid lip + under-shadow!
    for x in range(3, 16):
        ly = 7 + cyl_arc(x)
        c.set(x, ly, cream[6] if x <= 12 else yel[4])
        c.set(x, ly + 1, yel[1])

    # Curved cylindrical structural rib & black-yellow hazard chevron band
    for x in range(3, 16):
        ry = 19 + (1 if 5 <= x <= 13 else 0)
        c.set(x, ry, yel[5] if x <= 11 else yel[3])
        c.set(x, ry + 1, yel[2])
        hy = 11 + (1 if 5 <= x <= 13 else 0)
        c.set(x, hy, kuro[1] if x % 2 == 0 else yel[5])
        c.set(x, hy + 1, kuro[1] if x % 2 == 1 else yel[4])

    # NFPA 704 4-color Hazmat diamond placard on front belly (cx=9, cy=16)
    c.set(9, 15, red[4])
    c.set(8, 16, blue[4])
    c.set(10, 16, yel[5])
    c.set(9, 16, white[6])
    c.set(9, 17, org[4])

    # --- (B) Right-Back: Steel Spill Crate + Folded Yellow Level-A Chemical Suit (x=17..29, y=8..25) ---
    c.rect(17, 15, 29, 25, kuro[0])
    c.rect(18, 16, 28, 18, steel[3])
    c.hline(18, 28, 19, steel[5])
    c.rect(18, 20, 28, 24, kuro[2])

    # Folded bright-yellow protective chemical suit + visor hood + blue gloves (x=18..28, y=8..16)
    c.rect(18, 9, 28, 16, yel[0])
    c.rect(19, 9, 27, 12, yel[5])     # 3/4 top folded layer
    c.set(19, 9, cream[6])
    c.rect(20, 10, 23, 11, glass[5])  # folded chemical hood visor
    c.set(20, 10, glass[6])
    c.hline(19, 27, 13, yel[2])       # fold crease between torso & sleeve stack
    c.rect(19, 14, 27, 15, yel[4])    # lower folded layer
    # Blue butyl chemical gloves resting neatly on right of folded suit
    c.rect(24, 11, 27, 13, blue[4])
    c.set(25, 11, blue[5])

    # --- (C) Front-Right: Twin Crisp Orange-and-White Safety Cones with dark outlines (x=18..30, y=18..29) ---
    for cx, by in ((21, 27), (27, 28)):
        # Dark outline silhouette so cones pop cleanly against steel crate behind them
        c.rect(cx - 3, by, cx + 3, by + 1, kuro[0])
        c.rect(cx - 2, by - 3, cx + 2, by, kuro[0])
        c.rect(cx - 1, by - 6, cx + 1, by - 3, kuro[0])
        c.set(cx, by - 7, kuro[0])
        # Orange square base + cone body + white reflective collar
        c.hline(cx - 2, cx + 2, by, org[2])
        c.hline(cx - 1, cx + 1, by - 1, org[3])
        c.set(cx - 1, by - 2, org[4])
        c.set(cx, by - 2, org[3])
        c.set(cx + 1, by - 2, org[2])
        # White reflective band
        c.hline(cx - 1, cx + 1, by - 3, white[4])
        c.set(cx - 1, by - 3, white[6])
        c.set(cx, by - 4, white[6])
        # Orange cone apex
        c.set(cx, by - 5, org[4])
        c.set(cx, by - 6, org[5])

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c11-fire-bunk-dorm (3x3 = 48x48, Class A)
# Sturdy navy-steel firehouse crew bunk bed with crisp red-stripe blankets
# and quick-step rubber boots below
# ---------------------------------------------------------------------------
def gen_fire_bunk_dorm() -> Canvas:
    c = Canvas(48, 48)
    navy = R["navy"]
    red = R["red"]
    maple = R["maple"]
    white = R["white"]
    yel = R["yellow"]
    steel = R["steel"]
    cw = R["coolwhite"]
    kuro = R["kuro"]
    pave = R["pavement"]

    # Ground contact shadow beneath bunk posts and quick-step boots
    c.rect(5, 43, 45, 45, pave[1])
    c.rect(6, 44, 46, 46, pave[0])

    # Rear corner navy-steel posts (x=6..7 and x=40..41, y=2..41)
    for px in (6, 40):
        c.vline(px, 2, 41, navy[0])
        c.vline(px + 1, 2, 41, navy[2])
    c.hline(5, 42, 3, navy[2])
    c.hline(5, 42, 4, navy[0])

    # Wall/Headboard Red Emergency Night-Dispatch Strobe Lamp (x=9..13, y=1..4)
    c.rect(9, 1, 13, 3, maple[0])
    c.rect(10, 2, 12, 3, red[4])
    c.set(10, 2, yel[5])
    c.set(11, 2, red[5])

    # --- UPPER BUNK (Class A Deep 9px 3/4 Mattress Plane: y=6..14 + Front Overhang y=15) ---
    c.rect(6, 6, 41, 14, white[4])
    c.hline(6, 41, 6, white[2])
    # Plump white crew pillow at head (x=7..15, y=5..12)
    c.rect(7, 6, 15, 12, white[5])
    c.rect(8, 6, 14, 10, white[6])
    c.hline(7, 15, 5, white[2])
    c.hline(8, 14, 12, white[3])

    # Crisp dark-navy firehouse blanket with clean horizontal lengthwise crimson-red stripes!
    c.rect(18, 6, 41, 14, navy[2])
    c.rect(18, 7, 36, 12, navy[3])
    # Folded white sheet turn-down cuff at x=16..17
    c.vline(16, 6, 15, white[6])
    c.vline(17, 6, 15, white[3])
    # Twin bold horizontal crimson-red stripes running lengthwise along the blanket (y=8..9 and y=12..13)
    c.hline(18, 41, 8, red[4])
    c.hline(18, 35, 8, red[5])
    c.hline(18, 41, 9, red[3])
    c.hline(18, 41, 12, red[4])
    c.hline(18, 41, 13, red[2])
    # Front 1px mattress/blanket overhang lip (y=15)
    c.hline(6, 15, 15, white[3])
    c.hline(18, 41, 15, navy[1])

    # Upper bunk navy-steel front frame beam (y=16..18) + sleek front safety guardrail (x=15..33, y=13..16)
    c.rect(5, 16, 42, 18, navy[2])
    c.hline(5, 42, 16, navy[4])
    c.hline(5, 42, 18, navy[0])
    c.hline(15, 33, 13, cw[4])
    c.vline(15, 13, 15, steel[4])
    c.vline(33, 13, 15, steel[3])

    # --- LOWER BUNK (3/4 Mattress Plane y=25..33 shaded under upper bunk + Front Rail y=34..36) ---
    c.rect(6, 19, 41, 25, kuro[1])
    c.rect(6, 25, 41, 33, white[3])
    c.rect(7, 25, 15, 31, white[5])
    c.rect(8, 26, 13, 29, white[6])
    c.hline(8, 14, 31, white[2])
    c.vline(16, 25, 33, white[5])
    c.vline(17, 25, 33, white[2])
    c.rect(18, 25, 41, 33, navy[1])
    c.rect(18, 26, 34, 31, navy[2])
    # Matching horizontal crimson-red blanket stripes on lower bunk (y=27..28 and y=31..32)
    c.hline(18, 41, 27, red[3])
    c.hline(18, 34, 27, red[4])
    c.hline(18, 41, 28, red[2])
    c.hline(18, 41, 31, red[3])
    c.hline(18, 41, 32, maple[2])

    c.rect(5, 34, 42, 36, navy[2])
    c.hline(5, 42, 34, navy[4])
    c.hline(5, 42, 36, navy[0])

    # Strictly vertical front navy-steel corner posts (x=3..5 and x=42..44, y=3..44)
    for px, hi, mid in ((3, navy[4], navy[3]), (42, navy[3], navy[2])):
        c.vline(px, 3, 43, navy[0])
        c.vline(px + 1, 3, 43, hi)
        c.vline(px + 2, 3, 43, navy[0] if px == 42 else mid)
        c.hline(px, px + 2, 3, navy[4])
        c.hline(px, px + 2, 2, navy[0])
        c.hline(px, px + 2, 44, kuro[0])

    # Brushed chrome access ladder on right front (x=35..40, y=14..43)
    c.vline(35, 14, 43, steel[2])
    c.vline(36, 14, 43, cw[5])
    c.vline(39, 14, 43, cw[4])
    c.vline(40, 14, 43, steel[1])
    for ry in (17, 22, 27, 32, 37, 41):
        c.hline(36, 39, ry, cw[5])
        c.hline(36, 39, ry + 1, steel[2])

    # Two Distinct Pairs of Firefighter Quick-Step Rubber Boots below lower bunk (y=38..45)
    for bx in (9, 22):
        # Left boot & right boot (3px wide foot + 2px shaft, unmistakable boot silhouette!)
        for sx in (bx, bx + 5):
            # Boot shaft
            c.rect(sx + 1, 38, sx + 2, 43, kuro[2])
            c.vline(sx + 1, 38, 43, kuro[3])
            c.hline(sx + 1, sx + 2, 38, yel[4])  # yellow pull-rim collar
            # Forward-pointing yellow steel-toe boot vamp (y=43..44)
            c.rect(sx, 43, sx + 2, 44, kuro[1])
            c.set(sx, 43, yel[5])
            c.set(sx, 44, yel[3])
            c.hline(sx, sx + 2, 45, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c11-fire-helmet-shelf (2x2 = 32x32, Class C)
# Fire-safety training corner displaying three red fire extinguishers,
# demo smoke alarm, and safety instruction board
# ---------------------------------------------------------------------------
def gen_fire_helmet_shelf() -> Canvas:
    c = Canvas(32, 32)
    red = R["red"]
    maple = R["maple"]
    yel = R["yellow"]
    white = R["white"]
    steel = R["steel"]
    cw = R["coolwhite"]
    kuro = R["kuro"]
    green = R["green"]
    blue = R["blue"]
    pave = R["pavement"]

    # Ground contact shadow under open tubular training stand
    c.rect(4, 28, 29, 30, pave[0])
    c.rect(5, 27, 28, 29, pave[1])

    # Rear support legs (higher & darker steel for Class C 3/4 frame depth)
    c.vline(5, 13, 27, steel[1])
    c.vline(26, 13, 27, steel[1])

    # --- Upper Safety Instruction & Demo Smoke-Alarm Board (x=3..28, y=1..13) ---
    c.rect(3, 1, 28, 13, steel[1])
    c.hline(4, 27, 1, cw[4])
    c.rect(4, 2, 27, 12, white[6])
    c.vline(27, 2, 12, white[3])
    c.hline(4, 27, 12, white[3])

    # Red fire-safety header banner across top of board ("FIRE SAFETY / 119")
    c.rect(5, 3, 26, 4, red[3])
    c.hline(6, 10, 3, white[6])
    c.hline(12, 15, 3, yel[5])

    # Left of board (x=6..17, y=6..11): P.A.S.S. mini extinguisher diagram & colored step bars
    c.rect(6, 7, 7, 11, red[4])
    c.set(6, 6, steel[4])
    c.set(8, 7, blue[4])
    c.set(9, 6, blue[5])
    c.set(9, 8, blue[5])
    c.hline(11, 17, 6, red[3])
    c.hline(11, 16, 8, R["orange"][4])
    c.hline(11, 17, 10, blue[3])

    # Right of board (x=19..26, y=5..11): Circular White Demo Smoke Detector Alarm with blinking red LED!
    c.ellipse_fill(22.5, 8.5, 3.2, 3.0, white[2])
    c.ellipse_fill(22.5, 8.2, 2.6, 2.4, white[5])
    c.set(21, 7, white[6])
    c.set(22, 7, white[6])
    c.hline(21, 23, 10, steel[3])
    c.set(22, 8, steel[4])
    c.set(24, 8, red[4])
    c.set(24, 7, yel[5])

    # --- Open Tubular Steel Stand Frame & Slotted Base Platform (clean 2px air gap y=14..15!) ---
    c.rect(4, 24, 27, 26, red[2])
    c.hline(4, 27, 27, red[4])
    c.hline(4, 27, 28, maple[0])
    # Front slender steel legs (x=3..4 and x=27..28, y=2..29)
    c.vline(3, 2, 29, steel[0])
    c.vline(4, 2, 28, cw[4])
    c.vline(27, 2, 28, steel[3])
    c.vline(28, 2, 29, steel[0])
    c.rect(3, 28, 4, 29, kuro[1])
    c.rect(27, 28, 28, 29, kuro[1])

    # --- Three Crisp Red ABC Fire Extinguishers standing cleanly in front of open frame (y=15..26) ---
    for idx, ex in enumerate((7, 14, 21)):
        # Cylinder body (4px wide: ex..ex+3, y=19..26)
        c.rect(ex, 19, ex + 3, 26, red[3])
        c.vline(ex, 20, 26, red[4])
        c.set(ex + 1, 20, red[5])
        c.vline(ex + 2, 19, 26, red[2])
        c.vline(ex + 3, 20, 26, maple[1])
        # Rounded dome shoulder (y=18)
        c.hline(ex + 1, ex + 2, 18, red[4])
        # Chrome squeeze lever valve + yellow pull-pin + green pressure gauge (y=16..17)
        c.set(ex + 1, 17, cw[5])
        c.set(ex + 2, 16, cw[4])
        c.set(ex + 1, 16, yel[5])
        c.set(ex + 2, 17, green[4])
        # Crisp white & blue/amber classification label band (y=22..23)
        c.hline(ex + 1, ex + 2, 22, white[6])
        c.set(ex + 1, 23, blue[4] if idx != 1 else yel[4])
        c.set(ex + 2, 23, white[4])
        # Black rubber discharge hose & flared CO2 horn on middle unit
        c.vline(ex - 1, 18, 24, kuro[1])
        c.set(ex, 17, kuro[2])
        if idx == 1:
            c.rect(ex - 1, 22, ex, 24, kuro[2])

    return c


SPRITES = [
    ("mo2k-c11-fire-gear-rack", "3x3 (48x48) | Class C", "Turnout Gear Rack", gen_fire_gear_rack),
    ("mo2k-c11-fire-pole-brass", "1x4 (16x64) | Class C", "Brass Fire Pole", gen_fire_pole_brass),
    ("mo2k-c11-scba-air-rack", "2x3 (32x48) | Class A", "SCBA Air Tank Rack", gen_scba_air_rack),
    ("mo2k-c11-fire-hose-dryer", "2x2 (32x32) | Class C", "Fire Hose Cart", gen_fire_hose_dryer),
    ("mo2k-c11-rescue-jaws-table", "3x2 (48x32) | Class A", "Rescue Jaws Bench", gen_rescue_jaws_table),
    ("mo2k-c11-fire-dispatch-brd", "3x2 (48x32) | Class B", "119 Dispatch Board", gen_fire_dispatch_brd),
    ("mo2k-c11-fire-ext-cabinet", "2x3 (32x48) | Class A", "Hydrant Hose Cabinet", gen_fire_ext_cabinet),
    ("mo2k-c11-hazmat-barrel-kit", "2x2 (32x32) | Class A", "Hazmat Spill Kit", gen_hazmat_barrel_kit),
    ("mo2k-c11-fire-bunk-dorm", "3x3 (48x48) | Class A", "Crew Bunk Bed", gen_fire_bunk_dorm),
    ("mo2k-c11-fire-helmet-shelf", "2x2 (32x32) | Class C", "Safety Training Set", gen_fire_helmet_shelf),
]


def build_preview_sheet(rendered: list[tuple[str, str, str, Image.Image]]) -> None:
    """Render a clean labeled 4x + 1x QA contact sheet at c11_b03/preview_4x.png."""
    cols = 5
    rows = 2
    card_w, card_h = 252, 320
    pad = 16
    header_h = 46
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - Batch c11_b03 (Fire Station & 119 Rescue Gear - 10 Sprites) | 4x QA Sheet [fable-city locked]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, meta, label, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * (card_w + pad)
        cy = header_h + pad + row * (card_h + pad)

        draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=8, fill=(36, 36, 50, 255), outline=(72, 74, 88, 255))
        stage_x0, stage_y0 = cx + 12, cy + 12
        stage_w, stage_h = card_w - 24, 244
        tile = 16
        for ty in range(stage_y0, stage_y0 + stage_h, tile):
            for tx in range(stage_x0, stage_x0 + stage_w, tile):
                even = ((tx - stage_x0) // tile + (ty - stage_y0) // tile) % 2 == 0
                c_bg = (52, 52, 68, 255) if even else (44, 44, 58, 255)
                draw.rectangle([tx, ty, min(tx + tile - 1, stage_x0 + stage_w), min(ty + tile - 1, stage_y0 + stage_h)], fill=c_bg)

        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        ux = stage_x0 + (stage_w - up.width) // 2
        uy = stage_y0 + (stage_h - up.height) // 2
        sheet.alpha_composite(up, (ux, uy))

        draw.rectangle([stage_x0 + stage_w - img.width - 8, stage_y0 + 4, stage_x0 + stage_w - 4, stage_y0 + img.height + 8], fill=(28, 28, 40, 255))
        sheet.alpha_composite(img, (stage_x0 + stage_w - img.width - 6, stage_y0 + 6))

        draw.text((cx + 12, cy + 264), sid, fill=(248, 236, 160, 255), font=font)
        draw.text((cx + 12, cy + 282), f"{label}  |  {meta}", fill=(196, 202, 214, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for sid, meta, label, fn in SPRITES:
        canvas = fn()
        out_file = PIECES_DIR / f"{sid}.png"
        canvas.save(out_file)
        rendered.append((sid, meta, label, canvas.img))
        print(f"Wrote {out_file.relative_to(REPO_ROOT)} ({canvas.w}x{canvas.h})")
    build_preview_sheet(rendered)
    print(f"Wrote {PREVIEW_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
