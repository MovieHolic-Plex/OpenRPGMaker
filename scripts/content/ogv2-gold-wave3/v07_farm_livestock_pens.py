#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V07) — Farm-Valley Livestock Pens & Ranch Structures.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/farm-valley.json`
with zero pure-black pixels (`#000000 = 0`, `pv = 0`, `av = 0`), material-specific
`ramp[0]` soft contours, generous 3/4 top planes (25-45% height), tactile wood/shingle/
stone/wicker/stainless-steel surface textures, opaque 2-tone ground contact shadows,
and ZERO animals drawn.

Generates 6 Farm-Valley Livestock Pen & Hutch Structures (`type`: `"structure"`):
  1. fm-f18-str-pigpen-trough.png      (4x3 tiles = 64x48px) 통나무 돼지우리·여물통
  2. fm-f18-str-sheep-shearing-pen.png (4x3 tiles = 64x48px) 양털 깎기 목책 우리
  3. fm-f18-str-duck-pond-coop.png     (3x3 tiles = 48x48px) 오리 연못 집
  4. fm-f18-str-goat-rock-pen.png      (4x3 tiles = 64x48px) 산양 바위 놀이터 우리
  5. fm-f18-prop-rabbit-hutch-pair.png (2x2 tiles = 32x32px) 나무 토끼장 한 쌍
  6. fm-f18-prop-milking-stanchion.png (3x2 tiles = 48x32px) 착유 나무 틀·우유통
"""
from __future__ import annotations

import argparse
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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "farm-valley" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "farm-valley" / "ogv2-f180" / "meta_v07.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas strictly using palette ramp colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        im.putdata(flat)
        im.save(path)


# ---------------------------------------------------------------------------
# Reusable 3/4 Ranch Material Helpers
# ---------------------------------------------------------------------------

def draw_contact_shadow_rect(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, drop_r: int = 2, drop_b: int = 2
) -> None:
    """Opaque 2-tone ground contact shadow biased to bottom-right (NW sunlight)."""
    c_outer = C("pavement", 0)
    c_core = C("ink", 0)
    for y in range(y0, y1 + drop_b + 1):
        for x in range(x0, x1 + drop_r + 1):
            if (x == x0 and y == y0) or (x == x1 + drop_r and y == y0) or (
                x == x0 and y == y1 + drop_b
            ) or (x == x1 + drop_r and y == y1 + drop_b):
                continue
            is_edge = (
                x == x0
                or x == x1 + drop_r
                or y == y0
                or y == y1 + drop_b
            )
            cv.p_under(x, y, c_outer if is_edge else c_core)


def draw_timber_post(
    cv: Canvas, x: int, y_top: int, y_bot: int, w: int = 4, ramp: str = "wood"
) -> None:
    """3/4 vertical timber post with bevelled end-grain cap and cylindrical grain."""
    # Outline vertical sides
    cv.vline(x, y_top + 1, y_bot, C(ramp, 0))
    cv.vline(x + w - 1, y_top + 1, y_bot, C(ramp, 0))
    cv.hline(x + 1, x + w - 2, y_top, C(ramp, 0))
    cv.hline(x, x + w - 1, y_bot, C(ramp, 0))

    # Top 3/4 end-grain cap (2px tall)
    for dx in range(1, w - 1):
        cv.p(x + dx, y_top + 1, C("cedar", 6 if dx == 1 else 5))
        if y_top + 2 < y_bot:
            cv.p(x + dx, y_top + 2, C(ramp, 2))

    # Vertical shaft shading (left-lit)
    for y in range(y_top + 3, y_bot):
        for dx in range(1, w - 1):
            n = _hnoise(x + dx, y, 17)
            if dx == 1:
                idx = 5 if (n & 3) != 0 else 4
            elif dx == 2 and w >= 5:
                idx = 4 if (n & 3) != 0 else 3
            else:
                idx = 2 if (n & 3) != 0 else 3
            cv.p(x + dx, y, C(ramp, idx))

    # Iron base collar / damp dark foot
    if y_bot - y_top >= 7:
        for dx in range(1, w - 1):
            cv.p(x + dx, y_bot - 1, C(ramp, 1))


def draw_split_rail_h(
    cv: Canvas, x0: int, x1: int, y: int, h: int = 3, ramp: str = "cedar", seed: int = 1
) -> None:
    """3/4 horizontal split-log rail with sunlit top edge and dark underside."""
    for x in range(x0, x1 + 1):
        n = _hnoise(x, y, seed)
        # Top highlight plane (3/4 view sees rail top)
        top_i = 5 if (n & 7) != 0 else 6
        mid_i = 3 if (n & 3) != 0 else 4
        cv.p(x, y, C(ramp, top_i))
        if h >= 2:
            cv.p(x, y + 1, C(ramp, mid_i))
        if h >= 3:
            cv.p(x, y + 2, C("wood", 0 if (n & 3) == 0 else 1))


def draw_straw_patch(
    cv: Canvas, cx: int, cy: int, rx: int, ry: int, seed: int = 31
) -> None:
    """Rich layered golden straw bedding with crisp overlapping stalk highlights."""
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            n = _hnoise(x, y, seed)
            jitter = ((n & 7) - 3) * 0.08
            dx = (x - cx) / max(1.0, float(rx))
            dy = (y - cy) / max(1.0, float(ry))
            d2 = dx * dx + dy * dy + jitter
            if d2 <= 1.05:
                if d2 > 0.84:
                    col = C("straw", 1 if dy > 0 else 2)
                else:
                    # Stalk texture biased horizontal/diagonal
                    s = _hnoise(x // 2, y, seed + 9)
                    if s > 205:
                        col = C("yellow", 5)
                    elif s > 150:
                        col = C("straw", 4)
                    elif s > 95:
                        col = C("yellow", 3)
                    else:
                        col = C("straw", 2 if dy > 0.25 else 3)
                cv.p(x, y, col)

    # Crisp protruding golden straw wisps around rim & top
    for i in range(14):
        n = _hnoise(i * 7, seed, 99)
        ang = (i / 14.0) * math.tau
        wx = int(round(cx + math.cos(ang) * (rx - 1)))
        wy = int(round(cy + math.sin(ang) * (ry - 1)))
        dx_s = 1 if math.cos(ang) >= 0 else -1
        cv.p(wx, wy, C("yellow", 4 if (n & 1) else 3))
        cv.p(wx + dx_s, wy, C("straw", 4 if wy < cy else 2))


def draw_wicker_basket(
    cv: Canvas, x0: int, y0: int, w: int, h: int
) -> None:
    """Round woven wicker basket body (matching farm-valley wool-loom basket style)."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    # Soft outer rim & curved bottom
    for y in range(y0, y1 + 1):
        inset = 1 if y >= y1 - 1 else 0
        xa = x0 + inset
        xb = x1 - inset
        for x in range(xa, xb + 1):
            if x == xa or x == xb or y == y1:
                cv.p(x, y, C("cha", 0 if x == xb or y == y1 else 1))
            elif y == y0:
                # Top braided lip
                lip_c = C("yellow", 5 if ((x - xa) % 2 == 0 and x < (xa + xb) // 2 + 2) else 3)
                cv.p(x, y, lip_c)
            elif y == y0 + 1:
                cv.p(x, y, C("cha", 2))
            else:
                # Diamond checker wicker weave shaded from left to right
                rel_x = (x - xa) / max(1.0, float(xb - xa))
                checker = ((x + y) & 1) == 0
                if rel_x < 0.35:
                    col = C("yellow", 4) if checker else C("cha", 5)
                elif rel_x < 0.72:
                    col = C("yellow", 3) if checker else C("cha", 3)
                else:
                    col = C("cha", 3) if checker else C("cha", 1)
                cv.p(x, y, col)


# ---------------------------------------------------------------------------
# 1. fm-f18-str-pigpen-trough (4x3 = 64x48px)
#    통나무 돼지우리·여물통 — split-rail timber enclosure with corner shelter roof,
#    mud puddle, wooden slop trough & straw bedding (NO animals drawn).
# ---------------------------------------------------------------------------

def build_pigpen_trough() -> Canvas:
    cv = Canvas(64, 48)

    # 1) Ground contact shadow under enclosure footprint
    draw_contact_shadow_rect(cv, 3, 10, 59, 43, drop_r=2, drop_b=2)

    # 2) Interior ranch dirt paddock floor (x=5..58, y=13..42)
    for y in range(13, 43):
        for x in range(5, 59):
            n = _hnoise(x, y, 101)
            # Subtle warm ranch soil mottling
            if y < 17:
                col = C("soil", 1 if (n & 3) == 0 else 2)
            elif n > 210:
                col = C("earth", 4)
            elif n > 140:
                col = C("earth", 2)
            elif n > 65:
                col = C("soil", 3)
            else:
                col = C("soil", 2)
            cv.p(x, y, col)

    # Cast shadow inside shelter stall (NW corner under roof)
    for y in range(14, 24):
        for x in range(6, 30):
            if y < 19 or x < 10:
                cv.p(x, y, C("soil", 1))

    # 3) Cozy golden straw bedding mound under NW corner shelter (x=7..28, y=17..30)
    draw_straw_patch(cv, cx=17, cy=23, rx=10, ry=6, seed=42)
    # Extra loose straw wisps near trough
    for wx, wy in [(12, 30), (13, 30), (20, 29), (24, 28), (25, 28), (28, 26)]:
        cv.p(wx, wy, C("yellow", 4))

    # 4) Rich glossy 3/4 mud puddle wallow on right half of yard (x=30..55, y=19..34)
    # Multi-ellipse organic mud basin
    mud_blobs = [
        (42.0, 26.5, 11.5, 6.8),
        (35.5, 28.0, 6.5, 4.8),
        (49.0, 24.5, 6.2, 4.5),
    ]
    for y in range(18, 36):
        for x in range(28, 57):
            best = 99.0
            for mcx, mcy, mrx, mry in mud_blobs:
                d = ((x - mcx) / mrx) ** 2 + ((y - mcy) / mry) ** 2
                if d < best:
                    best = d
            if best <= 1.18:
                if best > 0.96:
                    # Damp trampled mud rim
                    cv.p(x, y, C("soil", 1 if y < 26 else 3))
                elif best > 0.78:
                    # North sunken mud lip vs south wet bank
                    cv.p(x, y, C("darkwood", 1) if y < 25 else C("wood", 2))
                else:
                    n = _hnoise(x, y, 202)
                    if n > 200:
                        cv.p(x, y, C("wood", 3))
                    elif n > 95:
                        cv.p(x, y, C("soil", 1))
                    else:
                        cv.p(x, y, C("darkwood", 2))

    # Glossy wet mud puddles & specular surface ripples (unmistakable wet mud!)
    for rx0, rx1, ry in [
        (38, 44, 24),
        (35, 40, 27),
        (44, 50, 26),
        (39, 45, 30),
    ]:
        cv.hline(rx0, rx1, ry, C("wood", 4))
        cv.p(rx0 + 1, ry, C("cedar", 5))
        if rx1 - rx0 >= 4:
            cv.p(rx0 + 2, ry, C("cedar", 6))
        cv.hline(rx0, rx1, ry + 1, C("darkwood", 1))

    # 5) Back (North) Split-Rail Timber Fence (x=28..60, y=7..16)
    draw_split_rail_h(cv, 29, 58, 9, h=3, ramp="cedar", seed=11)
    draw_split_rail_h(cv, 29, 58, 13, h=3, ramp="wood", seed=12)
    draw_timber_post(cv, 29, 7, 17, w=4, ramp="wood")
    draw_timber_post(cv, 43, 7, 17, w=4, ramp="wood")
    draw_timber_post(cv, 56, 7, 17, w=4, ramp="wood")

    # 6) Left & Right 3/4 Side Split-Rail Fences
    # Left side fence below shelter (x=3..6, y=16..42)
    for y in range(17, 42):
        cv.p(3, y, C("wood", 0))
        cv.p(4, y, C("cedar", 4 if (y % 5) != 0 else 5))
        cv.p(5, y, C("wood", 2))
        cv.p(6, y, C("wood", 0))
    draw_timber_post(cv, 3, 25, 34, w=4, ramp="wood")

    # Right side fence (x=56..59, y=15..42)
    for y in range(16, 42):
        cv.p(56, y, C("wood", 0))
        cv.p(57, y, C("cedar", 4 if (y % 5) != 0 else 5))
        cv.p(58, y, C("wood", 2))
        cv.p(59, y, C("wood", 0))
    draw_timber_post(cv, 56, 22, 31, w=4, ramp="wood")

    # 7) NW Corner Lean-To Timber Shelter Roof (x=2..31, y=2..19)
    # Support posts at corners of shelter
    draw_timber_post(cv, 4, 13, 24, w=4, ramp="darkwood")
    draw_timber_post(cv, 26, 13, 23, w=4, ramp="wood")

    # Sloped 3/4 weathered wood-shingle & terracotta roof top plane (y=2..15, 14px tall!)
    xL, xR = 2, 31
    # Top ridge cap beam (y=2..4)
    cv.hline(xL + 1, xR - 1, 2, C("rooftile", 0))
    for x in range(xL + 1, xR - 1):
        cv.p(x, 3, C("cedar", 6 if x < 20 else 5))
        cv.p(x, 4, C("cedar", 3))
    cv.p(xL, 3, C("rooftile", 0))
    cv.p(xR, 3, C("rooftile", 0))
    cv.p(xL, 4, C("rooftile", 0))
    cv.p(xR, 4, C("rooftile", 0))

    # 3 courses of scalloped rustic shingles (y=5..15)
    courses = [(5, 8, 0), (9, 12, 2), (13, 15, 1)]
    for cy0, cy1, stagger in courses:
        for y in range(cy0, cy1 + 1):
            cv.p(xL, y, C("rooftile", 0))
            cv.p(xR, y, C("rooftile", 0))
            for x in range(xL + 1, xR):
                tile_i = (x + stagger) // 4
                in_seam = ((x + stagger) % 4) == 0
                n = _hnoise(tile_i, cy0, 55)
                # Left-lit warm terracotta/cedar mix with subtle moss fleck
                use_cedar = (n & 7) in (0, 1)
                ramp = "cedar" if use_cedar else "rooftile"
                sun_bias = 1 if x < 17 else 0
                if y == cy1:
                    col = C("rooftile", 1) if not use_cedar else C("wood", 1)
                elif in_seam:
                    col = C(ramp, 1 + sun_bias)
                elif y == cy0:
                    col = C(ramp, 4 + sun_bias)
                else:
                    col = C(ramp, 3 + sun_bias)
                cv.p(x, y, col)
    # Small mossy accent on shaded right roof corner
    for mx, my in [(27, 13), (28, 13), (28, 14), (29, 14)]:
        cv.p(mx, my, C("moss", 3 if mx == 27 else 2))

    # Front timber fascia eave & protruding rafter tails (y=16..18)
    cv.hline(xL, xR, 16, C("wood", 0))
    for x in range(xL + 1, xR):
        is_rafter = (x % 5) == 2
        cv.p(x, 17, C("cedar", 5 if is_rafter else 3))
        cv.p(x, 18, C("wood", 0 if not is_rafter else 2))
    cv.p(xL, 17, C("wood", 0))
    cv.p(xR, 17, C("wood", 0))

    # 8) Front South Fence: Heavy Wooden Slop Trough (left) + Split-Rail Gate (right)
    # Corner & center-gate posts
    draw_timber_post(cv, 3, 33, 44, w=4, ramp="wood")
    draw_timber_post(cv, 33, 33, 44, w=4, ramp="wood")
    draw_timber_post(cv, 55, 33, 44, w=4, ramp="wood")

    # Long 3/4 Wooden Slop Trough (x=7..32, y=32..43)
    tx0, tx1 = 7, 32
    # Back rim of trough (y=32..33)
    cv.hline(tx0, tx1, 32, C("wood", 0))
    cv.hline(tx0 + 1, tx1 - 1, 33, C("cedar", 5))
    cv.p(tx0, 33, C("wood", 0))
    cv.p(tx1, 33, C("wood", 0))

    # 3/4 Slop/mash interior surface (y=34..37) — warm grain mash & chopped root veggies!
    for y in range(34, 38):
        cv.p(tx0, y, C("wood", 0))
        cv.p(tx0 + 1, y, C("wood", 2))
        cv.p(tx1 - 1, y, C("wood", 1))
        cv.p(tx1, y, C("wood", 0))
        for x in range(tx0 + 2, tx1 - 1):
            n = _hnoise(x, y, 77)
            if y == 34:
                col = C("wood", 1)  # inner north wall shadow
            elif n > 215:
                col = C("orange", 4)  # carrot/pumpkin mash bit
            elif n > 165:
                col = C("yellow", 5)  # glossy grain highlight
            elif n > 90:
                col = C("yellow", 3)
            else:
                col = C("orange", 2)
            cv.p(x, y, col)

    # Front lip & thick chamfered wooden front wall of trough (y=38..43)
    cv.hline(tx0 + 1, tx1 - 1, 38, C("cedar", 6))
    cv.p(tx0, 38, C("wood", 0))
    cv.p(tx1, 38, C("wood", 0))
    for y in range(39, 43):
        cv.p(tx0, y, C("wood", 0))
        cv.p(tx1, y, C("wood", 0))
        for x in range(tx0 + 1, tx1):
            # Iron reinforcing bands at x=10, 20, 29
            if x in (10, 20, 29):
                cv.p(x, y, C("steel", 4 if y == 39 else (2 if y < 42 else 0)))
            else:
                plank_shade = 4 if y == 39 else (3 if y == 40 else (2 if y == 41 else 1))
                cv.p(x, y, C("wood", plank_shade))
    cv.hline(tx0, tx1, 43, C("wood", 0))

    # Right section: Hinged Split-Rail Gate with Z-brace & iron latch (x=37..54, y=35..43)
    draw_split_rail_h(cv, 37, 54, 35, h=3, ramp="cedar", seed=31)
    draw_split_rail_h(cv, 37, 54, 40, h=3, ramp="wood", seed=32)
    # Diagonal timber brace across gate
    for i in range(14):
        bx = 39 + i
        by = 36 + (i * 5) // 13
        cv.p(bx, by, C("cedar", 5))
        cv.p(bx, by + 1, C("wood", 2))
    # Iron strap hinges on right post & latch on left post
    for hy in (36, 41):
        cv.hline(51, 55, hy, C("steel", 3))
        cv.p(52, hy, C("steel", 5))
    cv.hline(36, 39, 37, C("steel", 4))
    cv.p(36, 38, C("steel", 1))

    # Wooden slop pail resting outside front-right post (x=56..62, y=36..44)
    draw_contact_shadow_rect(cv, 56, 41, 61, 44, drop_r=1, drop_b=1)
    # Top oval of bucket
    cv.hline(57, 60, 36, C("wood", 0))
    cv.p(56, 37, C("wood", 0))
    cv.p(57, 37, C("cedar", 5))
    cv.p(58, 37, C("yellow", 4))
    cv.p(59, 37, C("orange", 3))
    cv.p(60, 37, C("cedar", 4))
    cv.p(61, 37, C("wood", 0))
    cv.hline(57, 60, 38, C("cedar", 6))
    for y in range(39, 44):
        cv.p(56, y, C("wood", 0))
        cv.p(61, y, C("wood", 0))
        is_hoop = y in (40, 42)
        for x in range(57, 61):
            if is_hoop:
                cv.p(x, y, C("steel", 4 if x < 59 else 2))
            else:
                cv.p(x, y, C("cedar", 4 if x == 57 else (3 if x < 60 else 1)))
    cv.hline(57, 60, 44, C("wood", 0))

    return cv


# ---------------------------------------------------------------------------
# 2. fm-f18-str-sheep-shearing-pen (4x3 = 64x48px)
#    양털 깎기 목책 우리 — whitewashed hurdle fence pen with wooden shearing deck,
#    wool basket & hay rack (NO animals drawn).
# ---------------------------------------------------------------------------

def _draw_white_post(cv: Canvas, x: int, y0: int, y1: int, w: int = 3) -> None:
    """Whitewashed wooden hurdle post with rounded finial cap."""
    cv.hline(x, x + w - 1, y0, C("coolwhite", 0))
    for dx in range(w):
        cv.p(x + dx, y0 + 1, C("white", 6 if dx == 0 else (5 if dx == 1 else 2)))
    for y in range(y0 + 2, y1):
        cv.p(x, y, C("coolwhite", 0))
        cv.p(x + w - 1, y, C("coolwhite", 0))
        for dx in range(1, w - 1):
            n = _hnoise(x + dx, y, 61)
            cv.p(x + dx, y, C("white", 6 if (dx == 1 and (n & 3) != 0) else 4))
    cv.hline(x, x + w - 1, y1, C("coolwhite", 0))


def _draw_white_rail(cv: Canvas, x0: int, x1: int, y: int) -> None:
    """3-pixel whitewashed hurdle slat with sunlit top edge & subtle wood grain."""
    for x in range(x0, x1 + 1):
        n = _hnoise(x, y, 62)
        cv.p(x, y, C("white", 6 if (n & 7) != 0 else 5))
        cv.p(x, y + 1, C("coolwhite", 3 if (n & 3) != 0 else 2))
        cv.p(x, y + 2, C("coolwhite", 0))


def build_sheep_shearing_pen() -> Canvas:
    cv = Canvas(64, 48)

    # 1) Ground contact shadow
    draw_contact_shadow_rect(cv, 3, 10, 59, 43, drop_r=2, drop_b=2)

    # 2) Left half interior floor: pastoral packed clover-earth & scattered hay (x=6..28, y=14..41)
    for y in range(14, 42):
        for x in range(6, 58):
            n = _hnoise(x, y, 303)
            if n > 215:
                col = C("straw", 3)
            elif n > 150:
                col = C("earth", 3)
            elif n > 70:
                col = C("earth", 2)
            else:
                col = C("soil", 2)
            cv.p(x, y, col)

    # Soft straw cushion on left waiting yard (x=8..23, y=20..32)
    draw_straw_patch(cv, cx=15, cy=26, rx=7, ry=5, seed=88)

    # 3) Raised 3/4 Wooden Shearing Deck on center-right (x=25..56, y=15..38)
    dx0, dx1, dy0, dy1 = 25, 56, 15, 35
    # Deck outer bevel contour
    cv.hline(dx0, dx1, dy0, C("floorwood", 0))
    cv.vline(dx0, dy0, dy1 + 3, C("floorwood", 0))
    cv.vline(dx1, dy0, dy1 + 3, C("floorwood", 0))

    # Top horizontal ash-oak planks (5 planks, 4px tall each -> crisp 20px 3/4 top plane!)
    for y in range(dy0 + 1, dy1 + 1):
        plank_row = (y - (dy0 + 1)) % 4
        plank_idx = (y - (dy0 + 1)) // 4
        stagger = (plank_idx * 9) % 15
        for x in range(dx0 + 1, dx1):
            n = _hnoise(x, y, 404)
            is_butt_joint = ((x - dx0 + stagger) % 15) == 0
            if plank_row == 3:
                col = C("floorwood", 1)  # horizontal plank seam
            elif is_butt_joint:
                col = C("floorwood", 1)
            elif plank_row == 0:
                col = C("cedar", 6 if x < 44 else 5)
            else:
                base = 5 if (n > 170 and x < 46) else (4 if n > 65 else 3)
                col = C("cedar" if (plank_idx & 1) == 0 else "floorwood", base)
            cv.p(x, y, col)
            # Tiny iron nail dots beside butt joints
            if ((x - dx0 + stagger) % 15) in (2, 13) and plank_row == 1:
                cv.p(x, y, C("wood", 1))

    # Deck front 3/4 riser thickness & underside shadow (y=36..39)
    cv.hline(dx0 + 1, dx1 - 1, dy1 + 1, C("cedar", 6))
    for x in range(dx0 + 1, dx1):
        is_joist = (x - dx0) in (6, 16, 25)
        cv.p(x, dy1 + 2, C("floorwood", 3 if not is_joist else 4))
        cv.p(x, dy1 + 3, C("floorwood", 1 if not is_joist else 2))
    cv.hline(dx0, dx1, dy1 + 4, C("ink", 0))

    # Small wooden step-ramp on left side of shearing deck (x=21..25, y=24..31)
    for y in range(24, 32):
        for x in range(21, 26):
            if y in (24, 31) or x == 21:
                cv.p(x, y, C("wood", 0))
            else:
                cv.p(x, y, C("cedar", 5 if (x == 23 or y == 25) else 3))

    # Iron shearing hand-clippers resting cleanly on the shearing deck! (x=32..40, y=22..27)
    # Bow spring handle + twin gleaming steel blades
    cv.p(33, 25, C("steel", 1))
    cv.p(32, 24, C("steel", 2))
    cv.p(33, 23, C("steel", 3))
    cv.p(34, 24, C("steel", 3))
    cv.p(34, 26, C("steel", 2))
    # Blades pointing NE
    cv.line(35, 24, 39, 22, C("steel", 6))
    cv.line(35, 25, 40, 24, C("steel", 5))
    cv.line(35, 26, 39, 25, C("steel", 1))
    # Rolled white fleece bundle tied with twine on deck back-right (x=45..53, y=18..24)
    cv.ellipse(49.0, 21.5, 4.2, 2.8, C("coolwhite", 1))
    cv.ellipse(49.0, 21.0, 3.6, 2.2, C("white", 5))
    cv.ellipse(48.3, 20.5, 2.2, 1.3, C("white", 6))
    cv.vline(49, 19, 23, C("cha", 4))  # twine tie

    # 4) Back (North) Whitewashed Hurdle Fence (x=3..59, y=6..16)
    _draw_white_rail(cv, 5, 57, 8)
    _draw_white_rail(cv, 5, 57, 12)
    # Diagonal whitewashed hurdle braces per bay
    for bx0, bx1 in [(26, 40), (43, 55)]:
        cv.line(bx0, 13, bx1, 9, C("white", 5))
        cv.line(bx0, 14, bx1, 10, C("coolwhite", 2))
    for px in (3, 23, 40, 57):
        _draw_white_post(cv, px, 6, 16, w=4)

    # 5) Timber & Slatted Hay Rack mounted on NW Hurdle Wall (x=6..23, y=3..20)
    hx0, hx1 = 6, 23
    # Mound of fragrant golden hay & dried clover overflowing top of rack (y=3..10)
    for y in range(3, 11):
        for x in range(hx0 + 1, hx1):
            dx = (x - 14.5) / 8.5
            dy = (y - 7.5) / 4.2
            n = _hnoise(x, y, 505)
            if dx * dx + dy * dy <= 1.0 + ((n & 3) * 0.06):
                if n > 215:
                    col = C("moss", 4)  # dried green clover fleck
                elif n > 155:
                    col = C("yellow", 5)
                elif n > 95:
                    col = C("straw", 4)
                else:
                    col = C("yellow", 3 if y < 8 else 2)
                cv.p(x, y, col)
    cv.hline(hx0 + 2, hx1 - 2, 3, C("straw", 2))

    # 3/4 Slatted wooden V-manger frame (y=9..19)
    cv.hline(hx0, hx1, 9, C("wood", 0))
    cv.hline(hx0 + 1, hx1 - 1, 10, C("cedar", 5))
    cv.hline(hx0, hx1, 11, C("wood", 1))
    # Vertical angled wooden slats with golden hay peeking between bars!
    for y in range(12, 18):
        inset = (y - 12) // 3
        xa, xb = hx0 + inset, hx1 - inset
        cv.p(xa, y, C("wood", 0))
        cv.p(xb, y, C("wood", 0))
        for x in range(xa + 1, xb):
            if (x - hx0) % 3 == 0:
                cv.p(x, y, C("cedar", 4 if y < 15 else 3))
            elif (x - hx0) % 3 == 1:
                cv.p(x, y, C("wood", 1))
            else:
                # Golden hay visible inside rack
                cv.p(x, y, C("yellow", 4 if ((x + y) & 1) == 0 else 2))
    cv.hline(hx0 + 1, hx1 - 1, 18, C("cedar", 4))
    cv.hline(hx0 + 1, hx1 - 1, 19, C("wood", 0))

    # 6) West & East 3/4 Whitewashed Hurdle Side Panels
    for sx in (3, 57):
        for y in range(15, 42):
            cv.p(sx, y, C("coolwhite", 0))
            cv.p(sx + 1, y, C("white", 6 if (y % 6) != 0 else 4))
            cv.p(sx + 2, y, C("coolwhite", 3))
            cv.p(sx + 3, y, C("coolwhite", 0))
        _draw_white_post(cv, sx, 23, 32, w=4)

    # 7) Front South Whitewashed Hurdle Gate & Fence (x=3..41, y=33..44)
    _draw_white_rail(cv, 6, 22, 35)
    _draw_white_rail(cv, 6, 22, 39)
    # Hurdle gate (x=25..39) with X-slats & steel latch
    _draw_white_rail(cv, 26, 39, 35)
    _draw_white_rail(cv, 26, 39, 39)
    cv.line(27, 40, 38, 36, C("white", 5))
    cv.line(27, 36, 38, 40, C("coolwhite", 3))
    for px in (3, 22, 39):
        _draw_white_post(cv, px, 33, 44, w=4)
    # Iron gate latch at x=24..27
    cv.hline(24, 27, 36, C("steel", 4))
    cv.p(25, 37, C("steel", 1))

    # 8) Large Woven Wicker Wool Basket overflowing with Snowy Fleece (x=42..60, y=26..44)
    draw_contact_shadow_rect(cv, 43, 39, 59, 44, drop_r=2, drop_b=1)
    # Fluffy cloud-like mound of freshly shorn white wool on top (y=26..35)
    wool_puffs = [
        (51.0, 31.0, 6.8, 4.2),
        (47.2, 32.0, 4.2, 3.2),
        (54.8, 32.2, 4.2, 3.0),
        (50.5, 28.5, 4.0, 2.6),
    ]
    for y in range(25, 36):
        for x in range(42, 60):
            best = 99.0
            for wcx, wcy, wrx, wry in wool_puffs:
                d = ((x - wcx) / wrx) ** 2 + ((y - wcy) / wry) ** 2
                if d < best:
                    best = d
            if best <= 1.05:
                if best > 0.80:
                    cv.p(x, y, C("coolwhite", 0 if (y > 32 or x > 55) else 1))
                else:
                    # Curly fleece tuft shading (NW sunlit)
                    light = (51.5 - x) * 0.14 + (31.5 - y) * 0.25
                    n = _hnoise(x, y, 606)
                    if light > 0.65:
                        col = C("white", 6)
                    elif light > 0.10:
                        col = C("white", 5 if (n & 3) != 0 else 6)
                    elif light > -0.45:
                        col = C("coolwhite", 4)
                    else:
                        col = C("coolwhite", 2)
                    cv.p(x, y, col)
    # Internal soft curl creases inside wool cloud
    for cx_p, cy_p in [(48, 31), (49, 32), (52, 30), (53, 31), (50, 33)]:
        cv.p(cx_p, cy_p, C("coolwhite", 3))

    # Woven wicker basket body underneath the wool (x=43..59, y=34..44, 17x11px)
    draw_wicker_basket(cv, 43, 34, 17, 11)
    # Side rope/wicker ear handles
    for hx_h in (42, 60):
        cv.p(hx_h, 36, C("cha", 1))
        cv.p(hx_h, 37, C("yellow", 4 if hx_h == 42 else 2))
        cv.p(hx_h, 38, C("cha", 0))

    return cv


# ---------------------------------------------------------------------------
# 3. fm-f18-str-duck-pond-coop (3x3 = 48x48px)
#    오리 연못 집 — charming miniature A-frame duck house with wooden ramp
#    descending into a stone-rimmed water basin (NO animals drawn).
# ---------------------------------------------------------------------------

def build_duck_pond_coop() -> Canvas:
    cv = Canvas(48, 48)

    # 1) Ground contact shadows under raised coop & stone basin
    draw_contact_shadow_rect(cv, 4, 19, 25, 27, drop_r=2, drop_b=2)
    for y in range(22, 46):
        for x in range(10, 47):
            dx = (x - 28.5) / 17.5
            dy = (y - 34.5) / 11.2
            if dx * dx + dy * dy <= 1.04:
                cv.p_under(x, y, C("pavement", 0) if dx * dx + dy * dy > 0.88 else C("ink", 0))

    # 2) Stone-Rimmed Water Basin (x=9..45, y=20..44)
    bcx, bcy, brx, bry = 27.5, 32.5, 17.2, 11.2
    # Fill outer river-cobble stone ring & inner turquoise pond
    for y in range(20, 45):
        for x in range(9, 46):
            dx = (x - bcx) / brx
            dy = (y - bcy) / bry
            d2 = dx * dx + dy * dy
            if d2 <= 1.02:
                if d2 > 0.56:
                    # Stone basin rim base
                    cv.p(x, y, C("stone", 2))
                else:
                    # Pond interior
                    cv.p(x, y, C("teal", 2))

    # Carve 3/4 inner north vertical stone basin wall (3-4px tall drop into water!)
    for y in range(22, 41):
        for x in range(13, 43):
            dx = (x - bcx) / (brx * 0.74)
            dy = (y - (bcy + 0.8)) / (bry * 0.72)
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # North inner stone wall visible at top of water ellipse
                dy_wall = (y - (bcy + 3.4)) / (bry * 0.70)
                in_water = (dx * dx + dy_wall * dy_wall) <= 1.0 and y >= 26
                if not in_water:
                    n = _hnoise(x // 3, y, 701)
                    # Wet stone vertical face descending into water
                    if y >= 25 and ((x % 4) == 0):
                        cv.p(x, y, C("stone", 0))
                    elif (n & 3) == 0:
                        cv.p(x, y, C("moss", 2))
                    else:
                        cv.p(x, y, C("stone", 1 if y >= 25 else 2))
                else:
                    # Lush layered turquoise duck pond water!
                    depth = 1.0 - (dx * dx + dy_wall * dy_wall)
                    if y <= 27:
                        col = C("teal", 1)  # cool shadow beneath north stone curb
                    elif depth > 0.52:
                        col = C("glass", 3)
                    elif depth > 0.24:
                        col = C("teal", 3)
                    else:
                        col = C("teal", 4)
                    cv.p(x, y, col)

    # Sculpt individual rounded river cobblestones around the rim perimeter!
    num_stones = 22
    for i in range(num_stones):
        ang = (i / float(num_stones)) * math.tau
        sx = bcx + math.cos(ang) * (brx * 0.86)
        sy = bcy + math.sin(ang) * (bry * 0.86)
        srx = 2.7 if (i % 2 == 0) else 2.3
        sry = 2.0 if (i % 3 != 0) else 1.8
        is_mossy = i in (2, 7, 15, 19)
        for y in range(int(sy - 3), int(sy + 4)):
            for x in range(int(sx - 4), int(sx + 5)):
                dd = ((x - sx) / srx) ** 2 + ((y - sy) / sry) ** 2
                if dd <= 1.08:
                    if dd > 0.74:
                        cv.p(x, y, C("stone", 0))
                    else:
                        # NW sunlit rounded river cobble
                        lx = (x - sx) / srx
                        ly = (y - sy) / sry
                        sun = -lx * 0.6 - ly * 0.8
                        if is_mossy and sun > -0.1:
                            cv.p(x, y, C("moss", 4 if sun > 0.35 else 3))
                        elif sun > 0.42:
                            cv.p(x, y, C("stone", 6))
                        elif sun > 0.05:
                            cv.p(x, y, C("stone", 5 if (i & 1) == 0 else 4))
                        elif sun > -0.35:
                            cv.p(x, y, C("stone", 3))
                        else:
                            cv.p(x, y, C("stone", 1))

    # Crisp horizontal pixel water sparkles, lily pad + pink lotus bud, & cattail reeds!
    for wx0, wx1, wy, c_hi in [
        (24, 28, 29, C("glass", 6)),
        (29, 32, 32, C("teal", 5)),
        (21, 25, 36, C("glass", 6)),
        (28, 33, 38, C("white", 6)),
        (34, 37, 35, C("teal", 5)),
    ]:
        cv.hline(wx0, wx1, wy, C("teal", 5))
        cv.p(wx0 + 1, wy, c_hi)

    # Floating lily pad + pink water-lily bud at (36, 31)
    cv.ellipse(36.0, 31.5, 2.8, 1.8, C("foliage", 2))
    cv.ellipse(35.8, 31.2, 2.1, 1.3, C("foliage", 5))
    cv.p(37, 31, C("teal", 3))  # classic V-notch in lily pad
    cv.p(35, 30, C("pink", 3))
    cv.p(36, 30, C("pink", 5))
    cv.p(35, 29, C("pink", 5))

    # Small cattail reed cluster at NE stone bank (x=40..44, y=15..24)
    for rx_r, ry_top in [(41, 16), (43, 17), (44, 19)]:
        cv.vline(rx_r, ry_top, 23, C("foliage", 3 if rx_r != 43 else 4))
    # Brown velvety cattail heads
    cv.vline(41, 16, 18, C("cha", 3))
    cv.p(41, 15, C("straw", 4))
    cv.vline(43, 18, 20, C("cha", 2))

    # 3) Charming Miniature 3/4 A-Frame Duck House (x=2..28, y=2..26)
    # Short timber pilings under coop deck
    draw_timber_post(cv, 5, 21, 26, w=3, ramp="wood")
    draw_timber_post(cv, 22, 21, 25, w=3, ramp="wood")

    # Raised coop timber deck platform (x=4..26, y=21..24)
    cv.hline(4, 26, 21, C("wood", 0))
    cv.hline(5, 25, 22, C("cedar", 5))
    cv.hline(5, 25, 23, C("floorwood", 3))
    cv.hline(4, 26, 24, C("wood", 0))

    # Cozy cedar clapboard coop walls (x=6..24, y=12..21)
    for y in range(12, 22):
        cv.p(6, y, C("wood", 0))
        cv.p(24, y, C("wood", 0))
        for x in range(7, 24):
            # Left 3/4 side wall (x=7..10) vs front gable wall (x=11..23)
            if x < 11:
                col = C("cedar", 5 if (y % 3) != 0 else 3)
            elif x == 11:
                col = C("cedar", 6)  # crisp corner trim
            else:
                col = C("cedar", 4 if (y % 3) != 0 else 2)
            cv.p(x, y, col)

    # Steep 3/4 A-Frame Cottage Roof!
    # Left 3/4 roof plane (x=2..17, y=2..14) + Front gable peak centered at x=17!
    # Ridge runs from back-left (x=7, y=2) forward-right to front gable peak (x=17, y=4)
    for y in range(2, 16):
        # Back-left roof slope edge & front gable triangle
        rx_left = max(2, 7 - (y - 2) // 2 - (1 if y >= 9 else 0))
        # Ridge / right gable slope
        if y <= 4:
            ridge_x = 7 + (y - 2) * 5
            rx_right = ridge_x + 1
        else:
            gable_half = (y - 4)
            rx_right = min(27, 17 + gable_half)
            ridge_x = max(2, 17 - gable_half)

        # Fill 3/4 left roof shingle slope (x = rx_left .. ridge_x)
        for x in range(rx_left, ridge_x + 1):
            if x == rx_left or y == 2:
                cv.p(x, y, C("rooftile", 0))
            elif y == 15:
                cv.p(x, y, C("rooftile", 0))
            else:
                course = (y - 3) % 3
                seam = ((x + (y // 3) * 2) % 3) == 0
                if course == 2:
                    cv.p(x, y, C("rooftile", 1))
                elif seam:
                    cv.p(x, y, C("rooftile", 2))
                elif course == 0:
                    cv.p(x, y, C("rooftile", 5 if x < 12 else 4))
                else:
                    cv.p(x, y, C("rooftile", 4 if x < 12 else 3))

        # Fill front gable wall & white/cream bargeboard rafters (y >= 4)
        if y >= 4:
            gable_L = max(3, 17 - (y - 4))
            gable_R = min(27, 17 + (y - 4))
            # Fill cozy cedar triangle inside gable (between gable_L+2 and gable_R-2)
            if y <= 14:
                for gx in range(gable_L + 2, gable_R - 1):
                    if 6 < gx < 24:
                        cv.p(gx, y, C("cedar", 4 if (y % 2) == 0 else 3))
            # Crisp cream/white A-frame bargeboard trim along both gable slopes!
            for bx, is_left in [(gable_L, True), (gable_R, False)]:
                cv.p(bx, y, C("rooftile", 0))
                inner_x = bx + (1 if is_left else -1)
                cv.p(inner_x, y, C("white", 6 if is_left else 4))
                inner_x2 = bx + (2 if is_left else -2)
                if inner_x2 != 17 or y == 5:
                    cv.p(inner_x2, y, C("rooftile", 2 if not is_left else 3))

    # Ridge cap highlight from (7,3) to (17,4)
    cv.line(7, 3, 16, 4, C("cedar", 6))

    # Cute round attic vent hole under gable peak (center x=17, y=9)
    for vy in range(8, 11):
        for vx in range(16, 19):
            cv.p(vx, vy, C("darkwood", 0) if (vx == 17 and vy == 9) else C("white", 5))
    cv.p(17, 10, C("cedar", 2))

    # Arched Duck Doorway on front gable wall (x=14..20, y=14..21) with warm straw nest!
    for y in range(14, 22):
        for x in range(14, 21):
            if y == 14 and x in (14, 20):
                continue
            is_frame = (
                x in (14, 20)
                or (y == 14 and 15 <= x <= 19)
                or (y == 15 and x in (15, 19))
            )
            if is_frame:
                cv.p(x, y, C("cream", 5 if x <= 17 else 3))
            elif y >= 20:
                # Golden straw nest peeking out of doorway sill!
                cv.p(x, y, C("yellow", 5 if ((x + y) & 1) == 0 else 3))
            else:
                cv.p(x, y, C("darkwood", 0 if y < 18 else 1))

    # 4) Sloping Wooden Duck Ramp descending from doorway into the pond! (x=14..24, y=22..35)
    for step_i, y in enumerate(range(22, 35)):
        # Ramp shifts slightly right as it descends SE into pond
        rx0 = 15 + (step_i // 3)
        rx1 = rx0 + 6
        is_cleat = (step_i % 3) == 1
        in_water = y >= 32
        cv.p(rx0 - 1, y, C("teal", 2) if in_water else C("wood", 0))
        cv.p(rx1 + 1, y, C("teal", 1) if in_water else C("wood", 0))
        for x in range(rx0, rx1 + 1):
            if in_water and y == 34:
                # Submerged wet ramp tip + bright water ripple!
                cv.p(x, y, C("glass", 6) if x in (rx0, rx1) else C("teal", 3))
            elif in_water:
                cv.p(x, y, C("wood", 2) if not is_cleat else C("cedar", 4))
            elif is_cleat:
                cv.p(x, y, C("cedar", 6 if x < rx1 - 1 else 4))
            else:
                cv.p(x, y, C("cedar", 4 if x < rx0 + 3 else 3))
        # Cast shadow of ramp onto stone rim / shallow water on right
        if 24 <= y <= 32:
            cv.p(rx1 + 2, y, C("teal", 0) if y >= 27 else C("stone", 0))

    # Tiny white water lap ripple around submerged ramp toe
    cv.hline(18, 20, 35, C("glass", 6))
    cv.hline(25, 27, 34, C("glass", 6))

    return cv


# ---------------------------------------------------------------------------
# 4. fm-f18-str-goat-rock-pen (4x3 = 64x48px)
#    산양 바위 놀이터 우리 — timber & stone paddock with stepped climbing boulders,
#    plank bridge & salt-lick post (NO animals drawn).
# ---------------------------------------------------------------------------

def _draw_stepped_boulder_tier(
    cv: Canvas, cx: float, y_top: int, rx: float, ry_top: float, h_wall: int, seed: int
) -> None:
    """3/4 flat-topped craggy climbing boulder tier with sunlit plateau & faceted cliff."""
    y_mid = int(round(y_top + ry_top))
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))

    # 1) Vertical faceted cliff skirt below plateau
    for x in range(x0, x1 + 1):
        dx = (x - cx) / max(1.0, rx)
        if abs(dx) <= 1.0:
            arc_y = int(round(y_mid + math.sqrt(max(0.0, 1.0 - dx * dx)) * ry_top))
            bot_y = arc_y + h_wall
            for y in range(y_mid, bot_y + 1):
                if abs(dx) > 0.88 or y == bot_y:
                    cv.p(x, y, C("stone", 0))
                else:
                    # Chiseled vertical rock facets (left-lit vs right-shaded + vertical fissure)
                    facet = int((dx + 1.0) * 3.0)
                    is_crack = (abs(x - int(cx - rx * 0.2)) == 0 and y < bot_y - 1) or (
                        abs(x - int(cx + rx * 0.35)) == 0 and y > y_mid + 1
                    )
                    n = _hnoise(x, y, seed)
                    if is_crack:
                        col = C("stone", 0 if y > arc_y + 2 else 1)
                    elif facet <= 1:
                        col = C("stone", 4 if (n & 3) != 0 else 3)
                    elif facet <= 3:
                        col = C("stone", 3 if (n & 3) != 0 else 2)
                    else:
                        col = C("stone", 1 if (n & 3) != 0 else 2)
                    cv.p(x, y, col)

    # 2) Crisp 3/4 horizontal top plateau (generous sunlit flat top for climbing!)
    for y in range(y_top - 1, int(math.ceil(y_mid + ry_top + 2))):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - y_mid) / max(1.0, ry_top)
            d2 = dx * dx + dy * dy
            if d2 <= 1.04:
                if d2 > 0.80:
                    # Rim bevel: dark outer north/east contour, bright front-left rim bevel!
                    if dy < -0.15 or dx > 0.55:
                        cv.p(x, y, C("stone", 0))
                    elif dy > 0.35 and dx < 0.35:
                        cv.p(x, y, C("concrete", 6))
                    else:
                        cv.p(x, y, C("stone", 4))
                else:
                    n = _hnoise(x, y, seed + 17)
                    if dx < -0.15 and dy < 0.2:
                        col = C("concrete", 6 if (n & 3) != 0 else 5)
                    elif n > 195:
                        col = C("stone", 6)
                    elif n > 80:
                        col = C("stone", 5)
                    else:
                        col = C("stone", 4)
                    cv.p(x, y, col)


def _draw_drystone_wall_h(cv: Canvas, x0: int, x1: int, y0: int, h: int = 5) -> None:
    """Low dry-stone paddock curb wall with rounded cobble courses."""
    cv.hline(x0, x1, y0, C("stone", 0))
    for x in range(x0, x1 + 1):
        cv.p(x, y0 + 1, C("stone", 5 if ((x // 4) & 1) == 0 else 6))
    for r in range(2, h - 1):
        y = y0 + r
        stag = (r * 3) % 6
        for x in range(x0, x1 + 1):
            if ((x + stag) % 6) == 0:
                cv.p(x, y, C("stone", 0))
            else:
                cv.p(x, y, C("stone", 3 if r == 2 else 2))
    cv.hline(x0, x1, y0 + h - 1, C("stone", 0))


def build_goat_rock_pen() -> Canvas:
    cv = Canvas(64, 48)

    # 1) Ground contact shadow
    draw_contact_shadow_rect(cv, 3, 11, 59, 43, drop_r=2, drop_b=2)

    # 2) Compacted sandy mountain paddock floor (x=5..58, y=14..41)
    for y in range(14, 42):
        for x in range(5, 59):
            n = _hnoise(x, y, 808)
            if n > 220:
                col = C("stone", 4)  # small limestone pebble
            elif n > 165:
                col = C("earth", 4)
            elif n > 90:
                col = C("earth", 3)
            else:
                col = C("earth", 1 if y < 18 else 2)
            cv.p(x, y, col)

    # 3) Back (North) Stone-and-Timber Paddock Fence (x=4..59, y=8..17)
    _draw_drystone_wall_h(cv, 5, 58, 13, h=5)
    draw_split_rail_h(cv, 5, 58, 9, h=3, ramp="cedar", seed=81)
    for px in (4, 24, 41, 56):
        draw_timber_post(cv, px, 7, 17, w=4, ramp="wood")

    # Left & Right 3/4 Stone-and-Timber Side Walls
    for sx in (3, 57):
        for y in range(15, 42):
            cv.p(sx, y, C("stone", 0))
            cv.p(sx + 1, y, C("cedar", 5 if (y % 5) != 0 else 3))
            cv.p(sx + 2, y, C("stone", 3))
            cv.p(sx + 3, y, C("stone", 0))
        draw_timber_post(cv, sx, 24, 33, w=4, ramp="wood")

    # 4) Cast ground shadow beneath the suspended plank bridge (x=24..43, y=26..30)
    # Drawn BEFORE boulders so the bridge clearly floats high above the paddock!
    for y in range(27, 31):
        for x in range(24, 43):
            cv.p(x, y, C("soil", 0 if 28 <= y <= 29 else 1))

    # 5) Stepped Climbing Boulders (Left 3-Tier Crag & Right 2-Tier Crag)
    # Left Crag: lower step -> mid step -> tall peak plateau rising above back fence!
    draw_contact_shadow_rect(cv, 7, 25, 27, 33, drop_r=2, drop_b=1)
    _draw_stepped_boulder_tier(cv, cx=19.5, y_top=22, rx=7.5, ry_top=3.2, h_wall=5, seed=901)
    _draw_stepped_boulder_tier(cv, cx=13.5, y_top=14, rx=6.8, ry_top=3.0, h_wall=7, seed=902)
    _draw_stepped_boulder_tier(cv, cx=16.5, y_top=4, rx=6.5, ry_top=3.2, h_wall=8, seed=903)
    # Moss cushions tucked in Left Crag crevices
    for mx, my in [(10, 21), (11, 21), (12, 22), (22, 20), (23, 21), (14, 31), (15, 31)]:
        cv.p(mx, my, C("moss", 4 if (mx & 1) == 0 else 2))

    # Right Boulder: lower step -> bridge landing plateau
    draw_contact_shadow_rect(cv, 39, 23, 56, 32, drop_r=2, drop_b=1)
    _draw_stepped_boulder_tier(cv, cx=46.5, y_top=21, rx=7.2, ry_top=3.0, h_wall=5, seed=904)
    _draw_stepped_boulder_tier(cv, cx=48.0, y_top=11, rx=6.8, ry_top=3.2, h_wall=8, seed=905)
    for mx, my in [(42, 29), (43, 30), (52, 20), (53, 21)]:
        cv.p(mx, my, C("moss", 3))

    # 6) Suspended Wooden Plank Bridge spanning Left Crag <-> Right Boulder! (x=21..44, y=13..20)
    # Slight graceful catenary sag (+1px in middle)
    for x in range(21, 45):
        sag = 1 if 27 <= x <= 38 else 0
        by = 14 + sag
        is_gap = ((x - 21) % 3) == 2 and 23 <= x <= 42
        # North & South rope/timber stringer rails
        cv.p(x, by - 1, C("wood", 0))
        if is_gap:
            # 1px gap between transverse planks showing dark rail shadow
            cv.p(x, by, C("wood", 1))
            cv.p(x, by + 1, C("darkwood", 1))
            cv.p(x, by + 2, C("wood", 1))
            cv.p(x, by + 3, C("cedar", 3))
        else:
            # Transverse cedar deck plank (4px deep 3/4 top plane!)
            cv.p(x, by, C("cedar", 6 if x < 34 else 5))
            cv.p(x, by + 1, C("cedar", 5 if x < 34 else 4))
            cv.p(x, by + 2, C("floorwood", 4))
            cv.p(x, by + 3, C("cedar", 6))
        # Front stringer beam thickness
        cv.p(x, by + 4, C("wood", 2))
        cv.p(x, by + 5, C("wood", 0))
    # Iron anchor brackets bolting bridge ends onto rock ledges
    for ax in (21, 22, 43, 44):
        cv.p(ax, 15, C("steel", 5))
        cv.p(ax, 17, C("steel", 2))

    # 7) Mineral Salt-Lick Post in front-center yard! (x=30..38, y=24..37)
    draw_contact_shadow_rect(cv, 31, 34, 37, 37, drop_r=2, drop_b=1)
    # Sturdy oak post base & shaft
    draw_timber_post(cv, 32, 26, 37, w=4, ramp="wood")
    # Wooden tray bracket holding salt block (x=30..37, y=29..31)
    cv.hline(30, 37, 29, C("cedar", 5))
    cv.hline(30, 37, 30, C("wood", 2))
    cv.hline(30, 37, 31, C("wood", 0))
    # Chunky 3/4 Himalayan Pink Mineral Salt Block on top! (x=31..36, y=23..28)
    cv.hline(31, 36, 23, C("pink", 1))
    # 3/4 Top crystalline plane (y=24..25)
    for x in range(31, 37):
        if x in (31, 36):
            cv.p(x, 24, C("pink", 1))
            cv.p(x, 25, C("pink", 1))
        else:
            cv.p(x, 24, C("white", 6 if x <= 33 else 5))
            cv.p(x, 25, C("pink", 5))
    # Front crystalline pink salt block face (y=26..28)
    for y in range(26, 29):
        cv.p(31, y, C("pink", 1))
        cv.p(36, y, C("pink", 0))
        for x in range(32, 36):
            col = C("pink", 4 if (x <= 33 and y == 26) else (3 if x <= 34 else 2))
            cv.p(x, y, col)

    # 8) Front South Stone-and-Timber Paddock Fence & Gate (x=3..59, y=35..44)
    _draw_drystone_wall_h(cv, 5, 22, 39, h=5)
    _draw_drystone_wall_h(cv, 42, 58, 39, h=5)
    draw_split_rail_h(cv, 6, 22, 36, h=3, ramp="cedar", seed=84)
    draw_split_rail_h(cv, 42, 57, 36, h=3, ramp="cedar", seed=85)
    # Central timber hurdle gate (x=25..39, y=36..43)
    draw_split_rail_h(cv, 26, 39, 36, h=3, ramp="cedar", seed=86)
    draw_split_rail_h(cv, 26, 39, 40, h=3, ramp="wood", seed=87)
    cv.line(27, 41, 38, 37, C("cedar", 5))
    for px in (3, 22, 39, 56):
        draw_timber_post(cv, px, 34, 44, w=4, ramp="wood")
    # Iron gate latch
    cv.hline(24, 27, 37, C("steel", 4))

    return cv


# ---------------------------------------------------------------------------
# 5. fm-f18-prop-rabbit-hutch-pair (2x2 = 32x32px)
#    나무 토끼장 한 쌍 — raised 3/4 cedar hutch with wire-mesh doors,
#    shingle roof & carrot basket underneath (NO animals drawn).
# ---------------------------------------------------------------------------

def build_rabbit_hutch_pair() -> Canvas:
    cv = Canvas(32, 32)

    # 1) Opaque 2-tone ground contact shadow under legs & basket (y=26..30)
    draw_contact_shadow_rect(cv, 2, 26, 28, 29, drop_r=2, drop_b=1)

    # 2) Back cedar legs (slightly recessed: x=5..6, x=24..25, y=21..27)
    for lx in (5, 24):
        for y in range(21, 28):
            cv.p(lx, y, C("wood", 0))
            cv.p(lx + 1, y, C("wood", 1 if y < 26 else 0))

    # 3) Woven Wicker Carrot Basket tucked underneath the raised hutch! (x=9..22, y=21..29)
    # Feathery green carrot tops & bright orange tapered carrots mounded at y=20..24
    # Leafy green tops on left/center
    for gx, gy, gi in [
        (10, 21, 4), (11, 20, 5), (11, 21, 3), (12, 21, 4),
        (19, 20, 5), (20, 21, 4), (21, 21, 3), (15, 20, 4),
    ]:
        cv.p(gx, gy, C("green", gi))
    # Plump bright orange carrots heaped in basket top (x=11..20, y=21..24)
    carrot_clusters = [
        (12, 22, 5), (13, 22, 6), (14, 22, 4), (15, 22, 3),
        (13, 23, 4), (14, 23, 5), (15, 23, 3),
        (16, 21, 6), (17, 21, 5), (18, 22, 4),
        (16, 22, 5), (17, 22, 4), (18, 23, 3), (19, 23, 2),
    ]
    for cx_c, cy_c, ci in carrot_clusters:
        cv.p(cx_c, cy_c, C("aka", ci))
    # Basket outline behind carrots
    cv.hline(11, 20, 20, C("wood", 0))
    draw_wicker_basket(cv, 10, 24, 12, 6)

    # 4) Front Raised Cedar Legs (x=2..4 and x=27..29, y=21..29)
    draw_timber_post(cv, 2, 20, 29, w=3, ramp="wood")
    draw_timber_post(cv, 27, 20, 29, w=3, ramp="wood")

    # 5) Paired Cedar Hutch Cabinetry Body (x=2..29, y=10..22)
    # Outer cabinet contour & horizontal cedar frame rails
    cv.rect(2, 10, 29, 22, C("wood", 0))
    # Top & bottom cedar rails + central dividing stile (pair of twin hutches!)
    cv.hline(3, 28, 11, C("cedar", 5))
    cv.hline(3, 28, 21, C("cedar", 5))
    cv.hline(3, 28, 22, C("wood", 0))
    for y in range(11, 22):
        cv.p(3, y, C("cedar", 5))
        cv.p(15, y, C("cedar", 5))
        cv.p(16, y, C("cedar", 3))
        cv.p(28, y, C("cedar", 2))

    # Left Hutch Unit (x=4..14, y=12..20):
    # Cozy solid-wood sleeping cubby door (x=4..7) + Wire-mesh run door (x=8..14)
    for y in range(12, 21):
        for x in range(4, 8):
            if x == 7:
                cv.p(x, y, C("wood", 1))
            else:
                cv.p(x, y, C("cedar", 4 if (y % 3) != 0 else 3))
    # Cute turn-button wood latch on left sleeping door
    cv.p(6, 16, C("yellow", 5))
    cv.p(6, 17, C("wood", 0))

    # Left Wire-Mesh Door (x=8..14, y=12..20)
    for y in range(12, 21):
        for x in range(8, 15):
            if y == 12 or y == 20 or x == 8 or x == 14:
                cv.p(x, y, C("floorwood", 3 if (x < 14 and y < 20) else 1))
            elif y >= 18:
                # Warm golden straw bedding visible behind wire mesh!
                is_wire = ((x + y) & 1) == 0
                cv.p(x, y, C("steel", 4) if is_wire else C("yellow", 4 if y == 18 else 3))
            else:
                # Crisp galvanized wire-mesh grid over dark cozy interior
                is_wire = ((x + y) & 1) == 0
                cv.p(x, y, C("steel", 4 if x < 12 else 3) if is_wire else C("darkwood", 0))

    # Right Hutch Unit (x=17..27, y=12..20):
    # Wire-mesh run door (x=17..23) + Cozy solid-wood sleeping cubby door (x=24..27)
    for y in range(12, 21):
        for x in range(17, 24):
            if y == 12 or y == 20 or x == 17 or x == 23:
                cv.p(x, y, C("floorwood", 3 if (x < 23 and y < 20) else 1))
            elif y >= 18:
                is_wire = ((x + y) & 1) == 0
                cv.p(x, y, C("steel", 4) if is_wire else C("yellow", 4 if y == 18 else 3))
            else:
                is_wire = ((x + y) & 1) == 0
                cv.p(x, y, C("steel", 4 if x < 21 else 3) if is_wire else C("darkwood", 0))

    # Cute blue ceramic water-bottle clipped onto right mesh door (x=21..22, y=14..17)
    cv.p(21, 14, C("blue", 5))
    cv.p(22, 14, C("blue", 3))
    cv.p(21, 15, C("blue", 4))
    cv.p(22, 15, C("blue", 2))
    cv.p(21, 16, C("steel", 6))  # drinking spout

    # Right cozy wood cubby door (x=24..27)
    for y in range(12, 21):
        for x in range(24, 28):
            if x == 24:
                cv.p(x, y, C("wood", 1))
            else:
                cv.p(x, y, C("cedar", 4 if (y % 3) != 0 else 2))
    cv.p(25, 16, C("yellow", 5))
    cv.p(25, 17, C("wood", 0))

    # 6) Sloped 3/4 Shingle Roof spanning both hutches! (x=1..30, y=1..10 — 10px tall = 33% height!)
    # Ridge beam at y=1..2
    cv.hline(2, 29, 1, C("rooftile", 0))
    for x in range(2, 30):
        cv.p(x, 2, C("cedar", 6 if x < 20 else 5))
    cv.p(1, 2, C("rooftile", 0))
    cv.p(30, 2, C("rooftile", 0))

    # Scalloped warm terracotta shingle courses (y=3..9)
    for y in range(3, 10):
        cv.p(1, y, C("rooftile", 0))
        cv.p(30, y, C("rooftile", 0))
        course = (y - 3) // 2
        in_row = (y - 3) % 2
        stag = (course * 2) % 4
        for x in range(2, 30):
            seam = ((x + stag) % 4) == 0
            sun = 1 if x < 18 else 0
            if y == 9:
                col = C("rooftile", 1)
            elif seam:
                col = C("rooftile", 1 + sun)
            elif in_row == 0:
                col = C("rooftile", 4 + sun)
            else:
                col = C("rooftile", 3 + sun)
            cv.p(x, y, col)
    # Overhanging front cedar eave trim (y=10)
    cv.p(1, 10, C("wood", 0))
    cv.p(30, 10, C("wood", 0))
    cv.hline(2, 29, 10, C("cedar", 4))
    # Subtle divider notch shadow at center roof seam
    cv.p(15, 10, C("wood", 2))

    return cv


# ---------------------------------------------------------------------------
# 6. fm-f18-prop-milking-stanchion (3x2 = 48x32px)
#    착유 나무 틀·우유통 — timber headlock milking frame, three-legged wooden
#    stool & stainless milk pails (NO animals drawn).
# ---------------------------------------------------------------------------

def _draw_stainless_milk_can(cv: Canvas, x0: int, y0: int, w: int = 9, h: int = 16) -> None:
    """Tall gleaming stainless-steel dairy milk churn/can with blue band (farm-valley anchor style)."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    # Narrowed cylindrical neck & lid (y0 .. y0+4)
    cv.hline(x0 + 2, x1 - 2, y0, C("steel", 0))
    for x in range(x0 + 2, x1 - 1):
        cv.p(x, y0 + 1, C("coolwhite", 5 if x <= x0 + 4 else 3))
        cv.p(x, y0 + 2, C("steel", 5 if x == x0 + 3 else (3 if x <= x0 + 5 else 1)))
    cv.p(x0 + 1, y0 + 1, C("steel", 0))
    cv.p(x1 - 1, y0 + 1, C("steel", 0))
    cv.p(x0 + 1, y0 + 2, C("steel", 0))
    cv.p(x1 - 1, y0 + 2, C("steel", 0))

    # Shoulder flare + side handles (y0+3 .. y0+4)
    cv.hline(x0, x1, y0 + 3, C("steel", 1))
    for x in range(x0 + 1, x1):
        cv.p(x, y0 + 3, C("coolwhite", 5 if x <= x0 + 3 else 3))
        cv.p(x, y0 + 4, C("steel", 6 if x == x0 + 2 else (4 if x <= x0 + 4 else 2)))
    cv.p(x0, y0 + 4, C("steel", 0))
    cv.p(x1, y0 + 4, C("steel", 0))

    # Main cylindrical body with specular vertical sheen & classic dairy blue stripe!
    for y in range(y0 + 5, y1):
        cv.p(x0, y, C("steel", 0))
        cv.p(x1, y, C("steel", 0))
        is_blue_band = y in (y0 + 7, y0 + 8)
        for x in range(x0 + 1, x1):
            dx = x - (x0 + 1)
            if is_blue_band:
                b_idx = 5 if dx == 1 else (4 if dx in (0, 2, 3) else (3 if dx == 4 else 1))
                cv.p(x, y, C("blue", b_idx))
            else:
                # High-gloss cylindrical stainless reflection!
                if dx == 1:
                    col = C("white", 6)
                elif dx in (0, 2):
                    col = C("steel", 6)
                elif dx == 3:
                    col = C("steel", 5)
                elif dx == 4:
                    col = C("steel", 3)
                else:
                    col = C("steel", 1 if dx == w - 3 else 2)
                cv.p(x, y, col)
    # Bottom rolled steel rim
    cv.hline(x0 + 1, x1 - 1, y1 - 1, C("steel", 2))
    cv.hline(x0 + 1, x1 - 1, y1, C("steel", 0))


def _draw_open_milk_pail(cv: Canvas, x0: int, y0: int, w: int = 8, h: int = 11) -> None:
    """Open-top stainless milking bucket brimming with creamy white milk + wire bail."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    # Curved wire bail handle arching to the right/front
    cv.hline(x0 + 2, x1 - 2, y0 - 1, C("steel", 3))
    cv.p(x0 + 1, y0, C("steel", 4))
    cv.p(x1 - 1, y0, C("steel", 2))

    # 3/4 Top oval mouth filled with fresh white milk! (y0..y0+3)
    cv.hline(x0 + 1, x1 - 1, y0, C("steel", 0))
    cv.p(x0, y0 + 1, C("steel", 0))
    cv.p(x1, y0 + 1, C("steel", 0))
    cv.p(x0, y0 + 2, C("steel", 0))
    cv.p(x1, y0 + 2, C("steel", 0))
    for x in range(x0 + 1, x1):
        cv.p(x, y0 + 1, C("white", 6 if x < x1 - 1 else 5))
        cv.p(x, y0 + 2, C("white", 6 if x <= x0 + 3 else 5))
    cv.hline(x0 + 1, x1 - 1, y0 + 3, C("steel", 6))

    # Slightly tapered stainless bucket body (y0+4 .. y1)
    for y in range(y0 + 4, y1):
        inset = 1 if y >= y1 - 2 else 0
        xa, xb = x0 + inset, x1 - inset
        cv.p(xa, y, C("steel", 0))
        cv.p(xb, y, C("steel", 0))
        for x in range(xa + 1, xb):
            dx = x - (xa + 1)
            if dx == 0:
                col = C("white", 6)
            elif dx == 1:
                col = C("steel", 6)
            elif dx == 2:
                col = C("steel", 4)
            else:
                col = C("steel", 2 if dx == 3 else 1)
            cv.p(x, y, col)
    cv.hline(x0 + 1, x1 - 1, y1, C("steel", 0))


def build_milking_stanchion() -> Canvas:
    cv = Canvas(48, 32)

    # 1) Ground contact shadows under platform, stool, & milk pails
    draw_contact_shadow_rect(cv, 3, 21, 30, 28, drop_r=2, drop_b=2)
    draw_contact_shadow_rect(cv, 24, 26, 33, 29, drop_r=1, drop_b=1)
    draw_contact_shadow_rect(cv, 34, 24, 45, 29, drop_r=2, drop_b=1)

    # 2) Low 3/4 Scrubbed Wooden Milking Stand Deck (x=4..29, y=18..28)
    px0, px1, py0, py1 = 4, 29, 18, 25
    cv.hline(px0, px1, py0, C("floorwood", 0))
    cv.vline(px0, py0, py1 + 3, C("floorwood", 0))
    cv.vline(px1, py0, py1 + 3, C("floorwood", 0))

    # 3/4 Top horizontal planks (y=19..25, 7px top plane)
    for y in range(py0 + 1, py1 + 1):
        is_seam = y in (21, 24)
        for x in range(px0 + 1, px1):
            n = _hnoise(x, y, 951)
            if is_seam:
                col = C("floorwood", 1)
            elif y == py0 + 1:
                col = C("cedar", 6 if x < 20 else 5)
            else:
                col = C("cedar", 5 if (n > 150 and x < 22) else 4)
            cv.p(x, y, col)
    # Front timber curb riser (y=26..28)
    cv.hline(px0 + 1, px1 - 1, 26, C("cedar", 6))
    cv.hline(px0 + 1, px1 - 1, 27, C("floorwood", 3))
    cv.hline(px0, px1, 28, C("floorwood", 0))

    # Scattered clean golden straw wisps beside stand
    for sx, sy in [(6, 29), (7, 29), (19, 29), (20, 29)]:
        cv.p(sx, sy, C("yellow", 4))

    # 3) Attached Front Grain Feed Box on left of headlock (x=2..11, y=15..23)
    cv.rect(2, 15, 11, 23, C("wood", 0))
    cv.hline(3, 10, 16, C("cedar", 5))
    # Golden oats/grain inside feed box top plane (y=17..18)
    for x in range(3, 11):
        cv.p(x, 17, C("yellow", 5 if (x & 1) == 0 else 4))
        cv.p(x, 18, C("yellow", 3 if (x & 1) == 0 else 4))
    cv.hline(3, 10, 19, C("cedar", 6))
    for y in range(20, 23):
        for x in range(3, 11):
            cv.p(x, y, C("wood", 3 if y == 20 else 2))

    # 4) Tall Timber Headlock Milking Stanchion Frame! (x=6..25, y=2..25)
    # Left & Right heavy mortised oak uprights
    draw_timber_post(cv, 7, 3, 25, w=4, ramp="wood")
    draw_timber_post(cv, 20, 3, 25, w=4, ramp="wood")

    # Lower horizontal sill rail connecting uprights (x=10..20, y=21..23)
    draw_split_rail_h(cv, 10, 20, 21, h=3, ramp="wood", seed=91)

    # Diagonal timber side brace from right upright down to deck rear (x=23..28, y=12..21)
    for i in range(8):
        bx = 23 + (i * 5) // 7
        by = 12 + i
        cv.p(bx, by, C("cedar", 5))
        cv.p(bx + 1, by, C("wood", 2))
        cv.p(bx, by + 1, C("wood", 0))

    # Pivoting V-Yoke Neck Headlock Bars inside frame (x=11..19, y=6..21)
    # Left bar vertical-angled (x=12..13), Right bar pivoted open at slight V-angle!
    for y in range(6, 22):
        # Left smooth cedar neck bar (x=12..13)
        cv.p(11, y, C("wood", 0))
        cv.p(12, y, C("cedar", 6 if y < 14 else 5))
        cv.p(13, y, C("wood", 3))
        # Right movable neck bar angled outward toward top (x shifts from 16 at bottom to 18 at top!)
        rx = 18 - ((y - 6) // 6)
        cv.p(rx - 1, y, C("wood", 0))
        cv.p(rx, y, C("cedar", 5))
        cv.p(rx + 1, y, C("wood", 2))
        cv.p(rx + 2, y, C("wood", 0))

    # Heavy 3/4 Top Crossbeam of Stanchion (x=5..25, y=2..6)
    cv.hline(5, 25, 2, C("wood", 0))
    # Bright 3/4 top bevel plane of beam (y=3..4)
    for x in range(6, 25):
        cv.p(x, 3, C("cedar", 6 if x < 18 else 5))
        cv.p(x, 4, C("cedar", 4))
    cv.p(5, 3, C("wood", 0))
    cv.p(25, 3, C("wood", 0))
    cv.p(5, 4, C("wood", 0))
    cv.p(25, 4, C("wood", 0))
    # Front face of beam + iron bolt plates & headlock latch lever!
    for x in range(6, 25):
        cv.p(x, 5, C("wood", 3))
    cv.p(5, 5, C("wood", 0))
    cv.p(25, 5, C("wood", 0))
    cv.hline(5, 25, 6, C("wood", 0))

    # Forged steel corner brackets & top sliding headlock catch
    for bx in (8, 21):
        cv.rect(bx, 4, bx + 1, 5, C("steel", 4))
        cv.p(bx, 4, C("steel", 6))
    # Top iron locking latch handle above neck yoke (x=14..18, y=1..5)
    cv.hline(14, 18, 2, C("steel", 5))
    cv.p(16, 1, C("steel", 6))
    cv.p(17, 1, C("steel", 2))
    cv.vline(15, 3, 5, C("steel", 4))

    # 5) Classic Three-Legged Wooden Milking Stool! (x=23..33, y=18..29)
    # Three splayed turned legs (left leg, center-front leg, right leg)
    # Left leg (25,22)->(24,29)
    for i, y in enumerate(range(22, 30)):
        lx = 25 - (1 if i >= 4 else 0)
        cv.p(lx - 1, y, C("wood", 0))
        cv.p(lx, y, C("cedar", 5 if i < 5 else 4))
        cv.p(lx + 1, y, C("wood", 0))
    # Right leg (31,22)->(32,29)
    for i, y in enumerate(range(22, 30)):
        rx = 31 + (1 if i >= 4 else 0)
        cv.p(rx - 1, y, C("wood", 0))
        cv.p(rx, y, C("cedar", 4 if i < 5 else 2))
        cv.p(rx + 1, y, C("wood", 0))
    # Center-front third leg (x=28, y=23..30) — unmistakable 3-legged tripod silhouette!
    for y in range(23, 30):
        cv.p(27, y, C("wood", 0))
        cv.p(28, y, C("cedar", 5 if y < 27 else 3))
        cv.p(29, y, C("wood", 0))
    cv.p(28, 30, C("wood", 0))

    # Thick round 3/4 ash-oak stool seat top (cx=28, cy=20, rx=4.5, ry=2.3)
    for y in range(17, 24):
        for x in range(23, 34):
            dx = (x - 28.0) / 4.6
            dy = (y - 19.8) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 > 0.72:
                    cv.p(x, y, C("wood", 0) if dy < 0.2 else C("floorwood", 2))
                else:
                    cv.p(x, y, C("cedar", 6 if (dx < 0.2 and dy < 0.2) else 5))
    # Seat front thickness rim
    cv.hline(25, 31, 22, C("floorwood", 3))
    cv.hline(25, 31, 23, C("wood", 0))

    # 6) Gleaming Stainless-Steel Dairy Milk Can & Brimming Milk Pail (x=34..46, y=10..29)
    _draw_stainless_milk_can(cv, x0=34, y0=10, w=9, h=16)
    _draw_open_milk_pail(cv, x0=38, y0=18, w=8, h=11)

    return cv


# ---------------------------------------------------------------------------
# Metadata & CLI Entrypoint
# ---------------------------------------------------------------------------

METADATA_V07 = [
    {
        "id": "fm-f18-str-pigpen-trough",
        "name": "통나무 돼지우리·여물통",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": [
            "farm-valley",
            "structure",
            "livestock",
            "pigpen",
            "trough",
            "shelter",
            "mud",
            "ranch",
        ],
        "description": "구석의 너와 지붕 쉼터 아래 포근한 밀짚 잠자리와 윤기 나는 진흙 목욕 웅덩이, 쇠테 보강 나무 여물통·여닫이 목책 문(동물 미포함)을 갖춘 3/4 통나무 돼지우리.",
    },
    {
        "id": "fm-f18-str-sheep-shearing-pen",
        "name": "양털 깎기 목책 우리",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": [
            "farm-valley",
            "structure",
            "livestock",
            "sheep-pen",
            "shearing",
            "wool",
            "hurdle-fence",
            "ranch",
        ],
        "description": "하얗게 회칠한 목책 울타리와 향긋한 건초 시렁, 나무 양털 깎기 평상 위 가위·양털 꾸러미, 눈처럼 흰 양털이 수북한 왕골 바구니(동물 미포함)를 갖춘 양털 깎기 목책 우리.",
    },
    {
        "id": "fm-f18-str-duck-pond-coop",
        "name": "오리 연못 집",
        "type": "structure",
        "w": 3,
        "h": 3,
        "tags": [
            "farm-valley",
            "structure",
            "livestock",
            "duck-coop",
            "pond",
            "a-frame",
            "water-basin",
            "ranch",
        ],
        "description": "아담한 A자 박공 싱글 지붕 오리집 출입구에서 미끄럼 방지 나무 경사로가 둥근 강돌 연석으로 두른 청록빛 연못(수련·부들 포함, 동물 미포함)으로 내려가는 오리 연못 집.",
    },
    {
        "id": "fm-f18-str-goat-rock-pen",
        "name": "산양 바위 놀이터 우리",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": [
            "farm-valley",
            "structure",
            "livestock",
            "goat-pen",
            "boulders",
            "plank-bridge",
            "salt-lick",
            "ranch",
        ],
        "description": "돌담·통나무 목책 울타리 안에 층층이 오르는 평평한 암벽 바위 두 봉우리와 공중 널빤지 구름다리, 분홍 암염 소금 기둥(동물 미포함)을 배치한 산양 바위 놀이터 우리.",
    },
    {
        "id": "fm-f18-prop-rabbit-hutch-pair",
        "name": "나무 토끼장 한 쌍",
        "type": "structure",
        "w": 2,
        "h": 2,
        "tags": [
            "farm-valley",
            "structure",
            "livestock",
            "rabbit-hutch",
            "cedar",
            "wire-mesh",
            "carrot-basket",
            "ranch",
        ],
        "description": "따스한 싱글 지붕 아래 철망 문·물병·밀짚 침상이 나란히 놓인 한 쌍의 고상식 삼나무 토끼장과 다리 밑에 갓 수확한 당근 바구니(동물 미포함)를 둔 나무 토끼장.",
    },
    {
        "id": "fm-f18-prop-milking-stanchion",
        "name": "착유 나무 틀·우유통",
        "type": "structure",
        "w": 3,
        "h": 2,
        "tags": [
            "farm-valley",
            "structure",
            "livestock",
            "dairy",
            "milking-stanchion",
            "stool",
            "milk-pail",
            "ranch",
        ],
        "description": "사료통이 달린 원목 헤드락 착유 고정 틀과 착유 평상, 세 발 달린 나무 의자, 흰 우유가 가득 담긴 스테인리스 우유통·원유 깡통(동물 미포함)으로 구성된 착유 나무 틀.",
    },
]

BUILDERS = [
    ("fm-f18-str-pigpen-trough.png", build_pigpen_trough, (64, 48)),
    ("fm-f18-str-sheep-shearing-pen.png", build_sheep_shearing_pen, (64, 48)),
    ("fm-f18-str-duck-pond-coop.png", build_duck_pond_coop, (48, 48)),
    ("fm-f18-str-goat-rock-pen.png", build_goat_rock_pen, (64, 48)),
    ("fm-f18-prop-rabbit-hutch-pair.png", build_rabbit_hutch_pair, (32, 32)),
    ("fm-f18-prop-milking-stanchion.png", build_milking_stanchion, (48, 32)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v07.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_v07_farm_pens_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:36s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(args.preview_4x_dir / stage_path.name)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_V07, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_V07)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
