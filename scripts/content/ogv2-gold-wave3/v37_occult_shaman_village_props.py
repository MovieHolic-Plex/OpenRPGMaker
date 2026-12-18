#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V37) — Occult-Zombie Shamanic Exorcism & Cursed Mountain Village Props.

Handcrafted 3/4 top-down RPG pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/occult-zombie.json` (`pv=0`, `av=0`, `#000000=0`),
featuring material-specific dark contours (`ramp[0]`), top-left directional lighting,
2-tone opaque ground contact shadows, and ZERO text/Hanja/Hangul/numbers anywhere.

Generates 12 Occult-Zombie Folk-Horror & Shamanic Gut Props (The Wailing / Exhuma vibe):
  1.  oz-f18-prop-sotdae-spirit-poles.png   (2x4 = 32x64px, tall_furniture)
  2.  oz-f18-prop-stone-pagoda-cairn.png    (2x3 = 32x48px, tall_furniture)
  3.  oz-f18-prop-onggi-jangdokdae.png      (3x2 = 48x32px, low_furniture)
  4.  oz-f18-prop-exhuma-burial-mound.png   (4x3 = 64x48px, structure)
  5.  oz-f18-prop-bamboo-obscura-grove.png  (3x4 = 48x64px, organic)
  6.  oz-f18-prop-gut-offering-table.png    (3x2 = 48x32px, low_furniture)
  7.  oz-f18-prop-ritual-fire-brazier.png   (2x2 = 32x32px, low_furniture)
  8.  oz-f18-prop-straw-effigy-stake.png    (2x2 = 32x32px, small_prop)
  9.  oz-f18-prop-five-color-flags.png      (3x3 = 48x48px, tall_furniture)
  10. oz-f18-prop-cursed-scarecrow.png      (2x3 = 32x48px, tall_furniture)
  11. oz-f18-prop-granite-tombstone-pair.png(3x2 = 48x32px, low_furniture)
  12. oz-f18-prop-salt-ash-ward-line.png    (3x1 = 48x16px, ground_deco, place=ground)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v37.json"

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
    """Pixel-exact RGBA canvas locked to occult-zombie palette colors."""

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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        im.putdata(flat)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# Shared Folk-Horror Material & Geometry Helpers
# ---------------------------------------------------------------------------


def draw_ground_shadow_ellipse(
    cv: Canvas, cx: float, cy: float, rx: float, ry: float
) -> None:
    """2-tone opaque ground contact shadow shifted bottom-right for top-left lighting."""
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(cv.w - 1, int(math.ceil(cx + rx + 2)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(cv.h - 1, int(math.ceil(cy + ry + 2)))
    for y in range(y0, y1 + 1):
        dy = (y - cy) / max(0.5, ry)
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(0.5, rx)
            d2 = dx * dx + dy * dy
            if d2 <= 0.72:
                cv.p(x, y, C("asphalt", 0))
            elif d2 <= 1.05:
                cv.p(x, y, C("pavement", 0))


def draw_cobble_34(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    ramp: str = "stone",
    mossy: bool = False,
    seed: int = 0,
) -> None:
    """Render a 3/4 rounded cobble/boulder with bright top-left facet & dark bottom contour."""
    for y in range(cy - ry, cy + ry + 1):
        dy = (y - cy) / max(1.0, float(ry))
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / max(1.0, float(rx))
            d2 = dx * dx + dy * dy
            if d2 > 1.08:
                continue
            if d2 > 0.76:
                # Outer contour: slightly lighter at top-left, dark ramp[0] at bottom-right
                cv.p(x, y, C(ramp, 1 if (dx + dy < -0.35) else 0))
            else:
                n = _hnoise(x, y, seed)
                if mossy and dy < 0.05 and n > 155:
                    cv.p(x, y, C("moss", 3 if dx < 0 else 2))
                elif dx + dy < -0.45:
                    cv.p(x, y, C(ramp, 5))
                elif dx + dy < 0.05:
                    cv.p(x, y, C(ramp, 4 if (n & 3) else 3))
                elif dx + dy < 0.48:
                    cv.p(x, y, C(ramp, 2))
                else:
                    cv.p(x, y, C(ramp, 1))


def draw_geumjul_band(
    cv: Canvas, x0: int, x1: int, y_mid: int, sag: int = 1, papers: bool = True
) -> None:
    """Twisted Korean straw geumjul cord with optional white hanji strips (ZERO text)."""
    span = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
        t = (x - x0) / span
        s = int(round(math.sin(t * math.pi) * sag))
        y = y_mid + s
        twist = (x // 2) % 2
        cv.p(x, y - 1, C("straw", 1))
        cv.p(x, y, C("yellow", 4 if twist == 0 else 2))
        cv.p(x, y + 1, C("straw", 3 if twist == 1 else 0))
    if papers and span >= 8:
        for px in range(x0 + 3, x1 - 2, 5):
            t = (px - x0) / span
            py = y_mid + int(round(math.sin(t * math.pi) * sag)) + 1
            cv.p(px, py + 1, C("white", 6))
            cv.p(px + 1, py + 1, C("white", 4))
            cv.p(px, py + 2, C("white", 5))
            cv.p(px + 1, py + 3, C("white", 3))


def draw_talisman_slip(
    cv: Canvas, x0: int, y0: int, w: int, h: int, yellow_paper: bool = True
) -> None:
    """Blank shamanic talisman slip with pure centered geometric cinnabar dots (ZERO text/digits)."""
    pr = "yellow" if yellow_paper else "white"
    cv.rect(x0, y0, x0 + w - 1, y0 + h - 1, C(pr, 1))
    if w >= 3 and h >= 4:
        cv.rect(x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2, C(pr, 5))
        cv.p(x0 + 1, y0 + 1, C(pr, 5 if yellow_paper else 6))
        # Pure symmetric vertical cinnabar seal dots (never resembles digits or letters)
        mx = x0 + (w - 1) // 2
        cv.p(mx, y0 + 2, C("red", 3))
        if h >= 6:
            cv.p(mx, y0 + h - 3, C("red", 2))


# ---------------------------------------------------------------------------
# 1. oz-f18-prop-sotdae-spirit-poles (2x4 = 32x64px, tall_furniture)
# ---------------------------------------------------------------------------


def _draw_carved_duck(
    cv: Canvas, px: int, py: int, facing_right: bool = True, crown_ribbon: bool = False
) -> None:
    """Carved wooden Sotdae duck in 3/4 view with body top facet & skyward neck/beak."""
    d = 1 if facing_right else -1
    # Wooden perch saddle on top of pole
    cv.rect(px - 2, py + 3, px + 2, py + 4, C("darkwood", 1))
    # Duck body (ellipsoid wood grain: cedar/cha top-left, wood/darkwood bottom-right)
    for dy in range(-2, 4):
        for dx in range(-4, 5):
            if dx * dx * 0.6 + dy * dy * 1.4 <= 6.2:
                bx = px + dx
                by = py + dy
                if dy == -2:
                    cv.p(bx, by, C("cedar", 5 if dx <= 0 else 4))
                elif dy == 3 or abs(dx) == 4:
                    cv.p(bx, by, C("darkwood", 0))
                elif dy <= 0 and dx * d <= 1:
                    cv.p(bx, by, C("cha", 6 if dy == -1 else 5))
                else:
                    cv.p(bx, by, C("wood", 3 if dy <= 1 else 1))
    # Upturned carved wooden tail feathers
    tx = px - 4 * d
    cv.p(tx, py - 2, C("cedar", 4))
    cv.p(tx - d, py - 3, C("cedar", 5))
    cv.p(tx - d, py - 2, C("darkwood", 1))
    cv.p(tx, py - 1, C("wood", 2))
    # Skyward-curved neck & carved duck head
    nx = px + 3 * d
    for step, ny in enumerate((py - 1, py - 2, py - 3, py - 4, py - 5)):
        cx = nx + (d if step >= 2 else 0)
        cv.p(cx - d, ny, C("darkwood", 1))
        cv.p(cx, ny, C("cha", 6 if step >= 3 else 5))
        cv.p(cx + d, ny, C("darkwood", 0))
    # Head crown & skyward-tilted flat wooden bill
    hx = nx + d
    hy = py - 6
    cv.p(hx - d, hy, C("cedar", 5))
    cv.p(hx, hy, C("cha", 7))
    cv.p(hx + d, hy, C("wood", 3))
    cv.p(hx, hy - 1, C("cedar", 4))
    # Skyward duck bill
    cv.p(hx + 2 * d, hy - 1, C("yellow", 4))
    cv.p(hx + 3 * d, hy - 2, C("yellow", 5))
    cv.p(hx + 2 * d, hy, C("cha", 3))
    # Tiny carved dot eye
    cv.p(hx, hy, C("darkwood", 0))
    if crown_ribbon:
        # Red/blue silk thread knotted at neck
        cv.p(nx, py - 2, C("red", 3))
        cv.p(nx - d, py - 1, C("red", 4))
        cv.p(nx - 2 * d, py, C("blue", 4))


def build_sotdae_spirit_poles() -> Canvas:
    cv = Canvas(32, 64)

    # 1) 2-Tone Opaque Ground Contact Shadow (`y=52..62`)
    draw_ground_shadow_ellipse(cv, 16.5, 57.0, 12.5, 4.8)

    # 2) Back layer of Dangsan stone base cairn (`y=45..55`)
    draw_cobble_34(cv, 10, 49, 5, 3, "stone", mossy=True, seed=11)
    draw_cobble_34(cv, 21, 49, 5, 3, "flagstone", mossy=True, seed=17)
    draw_cobble_34(cv, 16, 47, 6, 3, "stone", mossy=True, seed=23)

    # 3) Three tall peeled-timber Sotdae poles (`left x=6..9`, `center x=14..17`, `right x=22..25`)
    poles = [
        (7, 17, 51, -1),   # left medium pole
        (23, 14, 51, 1),   # right medium-tall pole
        (15, 10, 52, 0),   # center tallest pole
    ]
    for x_mid, y_top, y_bot, sway in poles:
        for y in range(y_top, y_bot + 1):
            ox = 0
            if sway != 0 and y < 34:
                ox = sway if y < 24 else 0
            lx = x_mid - 1 + ox
            cv.p(lx - 1, y, C("darkwood", 0))
            # Cylindrical wood grain + subtle knot every ~11px
            is_knot = ((y + x_mid) % 11 == 0)
            cv.p(lx, y, C("cedar", 3 if is_knot else 5))
            cv.p(lx + 1, y, C("wood", 2 if is_knot else 4))
            cv.p(lx + 2, y, C("darkwood", 1))

    # 4) Foreground Dangsan base stones wedging the three poles (`y=50..59`)
    draw_cobble_34(cv, 8, 54, 4, 3, "flagstone", mossy=True, seed=31)
    draw_cobble_34(cv, 23, 54, 5, 3, "stone", mossy=True, seed=37)
    draw_cobble_34(cv, 15, 55, 5, 3, "stone", mossy=True, seed=41)
    draw_cobble_34(cv, 12, 57, 4, 2, "flagstone", mossy=False, seed=43)
    draw_cobble_34(cv, 19, 57, 4, 2, "stone", mossy=True, seed=47)

    # 5) Twisted straw geumjul binding the trio of poles & base (`y=39..51`)
    draw_geumjul_band(cv, 5, 26, 40, sag=2, papers=True)
    draw_geumjul_band(cv, 4, 27, 48, sag=1, papers=False)

    # Colored shamanic silk ribbons fluttering from the upper geumjul knot (`x=4..29, y=40..51`)
    # Red ribbon (left)
    for dy, dx in enumerate((0, -1, -2, -2, -3, -3, -4)):
        cv.p(7 + dx, 41 + dy, C("red", 4 if dy < 4 else 2))
        cv.p(8 + dx, 41 + dy, C("red", 2 if dy < 4 else 0))
    # Yellow & Blue ribbons (center)
    for dy in range(0, 8):
        sw = 1 if (dy // 2) % 2 == 0 else 0
        cv.p(14 - sw, 42 + dy, C("yellow", 5 if dy < 5 else 3))
        cv.p(17 + sw, 42 + dy, C("blue", 4 if dy < 5 else 2))
    # Green & White ribbons (right)
    for dy, dx in enumerate((0, 1, 1, 2, 3, 3, 4)):
        cv.p(24 + dx, 41 + dy, C("green", 4 if dy < 4 else 2))
        cv.p(23 + dx, 42 + dy, C("white", 5 if dy < 4 else 3))

    # 6) Three carved wooden ducks atop the poles facing skyward
    _draw_carved_duck(cv, 6, 15, facing_right=False, crown_ribbon=False)
    _draw_carved_duck(cv, 24, 12, facing_right=True, crown_ribbon=False)
    _draw_carved_duck(cv, 15, 8, facing_right=True, crown_ribbon=True)

    return cv


# ---------------------------------------------------------------------------
# 2. oz-f18-prop-stone-pagoda-cairn (2x3 = 32x48px, tall_furniture)
# ---------------------------------------------------------------------------


def build_stone_pagoda_cairn() -> Canvas:
    cv = Canvas(32, 48)

    # 1) Ground shadow (`y=36..46`)
    draw_ground_shadow_ellipse(cv, 16.5, 41.0, 13.0, 5.0)

    # 2) Conical stacked Seonangdang stone cairn (`돌탑`, bottom-to-top for natural 3/4 overlap)
    # Tier 0: Wide stone foundation ring (`y=34..42`)
    for cx, cy, rx, ry, rmp, s in (
        (7, 38, 4, 3, "flagstone", 1),
        (24, 38, 4, 3, "stone", 2),
        (12, 40, 5, 3, "stone", 3),
        (20, 40, 5, 3, "flagstone", 4),
        (16, 41, 5, 3, "stone", 5),
    ):
        draw_cobble_34(cv, cx, cy, rx, ry, rmp, mossy=True, seed=s)

    # Tier 1 (`y=29..36`)
    for cx, cy, rx, ry, rmp, s in (
        (9, 33, 4, 3, "stone", 10),
        (22, 33, 4, 3, "ibushi", 11),
        (15, 35, 5, 3, "flagstone", 12),
        (19, 34, 4, 3, "stone", 13),
    ):
        draw_cobble_34(cv, cx, cy, rx, ry, rmp, mossy=True, seed=s)

    # Tier 2 (`y=24..31`)
    for cx, cy, rx, ry, rmp, s in (
        (10, 28, 4, 2, "flagstone", 20),
        (21, 28, 4, 2, "stone", 21),
        (15, 29, 4, 3, "stone", 22),
    ):
        draw_cobble_34(cv, cx, cy, rx, ry, rmp, mossy=True, seed=s)

    # Tier 3 (`y=18..25`)
    for cx, cy, rx, ry, rmp, s in (
        (11, 23, 4, 2, "stone", 30),
        (20, 23, 4, 2, "ibushi", 31),
        (16, 24, 4, 2, "flagstone", 32),
    ):
        draw_cobble_34(cv, cx, cy, rx, ry, rmp, mossy=False, seed=s)

    # Tier 4 (`y=13..19`)
    for cx, cy, rx, ry, rmp, s in (
        (13, 17, 3, 2, "flagstone", 40),
        (19, 17, 3, 2, "stone", 41),
        (16, 18, 4, 2, "stone", 42),
    ):
        draw_cobble_34(cv, cx, cy, rx, ry, rmp, mossy=False, seed=s)

    # Tier 5 (`y=8..14`) & Upright Wish Capstone (`y=2..9`)
    draw_cobble_34(cv, 14, 12, 3, 2, "stone", mossy=False, seed=50)
    draw_cobble_34(cv, 17, 12, 3, 2, "ibushi", mossy=False, seed=51)
    draw_cobble_34(cv, 15, 9, 3, 2, "stone", mossy=False, seed=52)
    # Pointed upright wish stone finial (`x=14..17, y=2..8`)
    for y in range(2, 8):
        w = 1 if y <= 3 else 2
        for x in range(16 - w, 16 + w):
            if x == 16 - w and y > 2:
                cv.p(x, y, C("stone", 5))
            elif x == 16 + w - 1 or y == 2:
                cv.p(x, y, C("stone", 0 if x > 15 else 3))
            else:
                cv.p(x, y, C("stone", 3))

    # 3) Five-Color Shamanic Silk Cloth Strips (오방색 천) wrapped around mid-cairn (`y=16..34`)
    obang_bands = [
        (17, 11, 20, "yellow"),
        (20, 10, 21, "red"),
        (23, 9, 22, "blue"),
        (26, 8, 23, "white"),
        (29, 8, 23, "green"),
    ]
    for y_base, x_l, x_r, rmp in obang_bands:
        for x in range(x_l, x_r + 1):
            t = (x - x_l) / max(1, x_r - x_l)
            dy = int(round(math.sin(t * math.pi) * 1.4))
            y = y_base + dy
            shade = 5 if t < 0.35 else (4 if t < 0.72 else 2)
            cv.p(x, y, C(rmp, shade))
            cv.p(x, y + 1, C(rmp, max(0, shade - 2)))

    # Knotted Obang silk bow & fluttering tails on right side (`x=21..29, y=20..36`)
    cv.rect(21, 21, 24, 24, C("red", 1))
    cv.p(22, 22, C("red", 4))
    cv.p(23, 22, C("yellow", 5))
    tails = [
        (23, 24, "red", 1, 9),
        (24, 24, "yellow", 2, 10),
        (22, 25, "blue", 0, 8),
        (25, 23, "white", 3, 9),
        (21, 25, "green", -1, 7),
    ]
    for sx, sy, rmp, drift, length in tails:
        for i in range(length):
            tx = sx + int(round((i / max(1, length)) * drift)) + (1 if (i % 4 == 2) else 0)
            ty = sy + i
            cv.p(tx, ty, C(rmp, 4 if i < length - 2 else 2))
            if i % 2 == 0:
                cv.p(tx + 1, ty, C(rmp, 1))

    # 4) Two small brass offering bowls (`놋그릇`) at cairn front base (`y=39..45`)
    # Left brass bowl with white mounded offering rice (`x=8..14, y=40..45`)
    cv.rect(8, 42, 14, 44, C("cha", 1))
    cv.hline(9, 13, 44, C("cha", 4))
    cv.hline(9, 13, 43, C("yellow", 4))
    cv.p(9, 42, C("yellow", 5))
    # Mounded white rice top
    cv.hline(9, 13, 41, C("white", 5))
    cv.hline(10, 12, 40, C("white", 6))
    cv.p(11, 39, C("white", 6))

    # Right brass bowl with clear spring water (`정화수`) + tiny red candle (`x=18..24, y=40..45`)
    cv.rect(18, 42, 24, 44, C("cha", 1))
    cv.hline(19, 23, 44, C("cha", 4))
    cv.hline(19, 23, 43, C("yellow", 4))
    cv.hline(19, 23, 41, C("glass", 4))
    cv.p(20, 41, C("glass", 6))
    # Tiny lit red offering candle beside bowl (`x=25..26, y=38..43`)
    cv.vline(25, 40, 43, C("red", 3))
    cv.vline(26, 40, 43, C("red", 1))
    cv.p(25, 39, C("aka", 7))
    cv.p(25, 38, C("aka", 5))

    return cv


# ---------------------------------------------------------------------------
# 3. oz-f18-prop-onggi-jangdokdae (3x2 = 48x32px, low_furniture)
# ---------------------------------------------------------------------------


def _draw_onggi_jar(
    cv: Canvas,
    cx: int,
    y_top: int,
    y_bot: int,
    rx_max: int,
    has_geumjul: bool = True,
    lid_seal: bool = False,
) -> None:
    """Glazed dark-brown Korean Onggi earthenware jar with clear 3/4 round overhanging lid."""
    h = max(6, y_bot - y_top)
    lid_h = max(4, int(round(h * 0.30)))
    body_top = y_top + lid_h - 1

    # 1) Plump Onggi glazed earthenware belly (`body_top .. y_bot`)
    for y in range(body_top, y_bot + 1):
        v = (y - body_top) / max(1, y_bot - body_top)
        # Classic Korean Onggi profile: narrow neck, wide high shoulder, tapered foot
        bulge = math.sin(min(1.0, v * 0.92 + 0.12) * math.pi)
        rx = max(2, int(round((rx_max - 1.5) + 1.8 * bulge)))
        if y == y_bot:
            rx = max(2, rx - 1)
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / max(1.0, float(rx))
            if x in (cx - rx, cx + rx) or y == y_bot:
                cv.p(x, y, C("darkwood", 0))
            elif -0.62 <= dx <= -0.25 and 0.18 <= v <= 0.45:
                # Signature glossy dark-brown Onggi ceramic specular highlight!
                cv.p(x, y, C("cha", 6 if (-0.5 <= dx <= -0.35 and v < 0.32) else 4))
            elif dx < -0.15:
                cv.p(x, y, C("cha", 3 if v < 0.65 else 2))
            elif dx < 0.35:
                cv.p(x, y, C("cha", 2 if v < 0.55 else 1))
            else:
                cv.p(x, y, C("darkwood", 1))

    # 2) Clear round 3/4 overhanging Onggi ceramic lid (`y_top .. y_top + lid_h`)
    lid_rx = rx_max
    lid_cy = y_top + lid_h // 2 + 1
    lid_ry = max(2, lid_h // 2 + 1)
    for y in range(y_top, y_top + lid_h + 1):
        dy = (y - lid_cy) / max(1.0, float(lid_ry))
        for x in range(cx - lid_rx, cx + lid_rx + 1):
            dx = (x - cx) / max(1.0, float(lid_rx))
            d2 = dx * dx + dy * dy
            if d2 > 1.05:
                continue
            if d2 > 0.72:
                # Overhanging ceramic lid rim bevel
                cv.p(x, y, C("cha", 4) if dy < -0.2 else C("darkwood", 0))
            elif dy < 0.0 and dx < 0.15:
                cv.p(x, y, C("cha", 5 if dx < -0.2 else 4))
            elif dy < 0.35:
                cv.p(x, y, C("cha", 3))
            else:
                cv.p(x, y, C("darkwood", 2))

    # Central ceramic lid knob (`꼭지`)
    cv.p(cx - 1, y_top + 1, C("cha", 6))
    cv.p(cx, y_top + 1, C("cha", 4))
    cv.p(cx, y_top + 2, C("darkwood", 1))

    # 3) Shamanic straw geumjul cord & white hanji talisman seal
    if has_geumjul:
        gy = body_top + 3
        for x in range(cx - rx_max + 1, cx + rx_max):
            cv.p(x, gy, C("yellow", 4 if (x % 2 == 0) else 2))
            cv.p(x, gy + 1, C("straw", 1))
        # White hanji talisman strip tucked under geumjul on belly (ZERO text)
        draw_talisman_slip(cv, cx - 2, gy + 1, 4, 6, yellow_paper=False)
        # Tiny red chili & charcoal charm hung beside talisman
        cv.p(cx + 3, gy + 2, C("red", 4))
        cv.p(cx + 3, gy + 3, C("red", 2))
        cv.p(cx - 4, gy + 2, C("kuro", 0))
    if lid_seal:
        # Crossed white hanji seal over small crock lid
        cv.hline(cx - 2, cx + 2, lid_cy, C("white", 5))
        cv.vline(cx, lid_cy - 1, lid_cy + 3, C("white", 6))
        cv.p(cx, lid_cy, C("red", 3))


def build_onggi_jangdokdae() -> Canvas:
    cv = Canvas(48, 32)

    # 1) 2-Tone Opaque Ground Contact Shadow (`x=2..46, y=25..30`)
    for y in range(25, 31):
        for x in range(2, 47):
            if y == 30 and (x < 5 or x > 44):
                continue
            cv.p(x, y, C("pavement", 0) if (y >= 29 or x >= 45) else C("asphalt", 0))

    # 2) Raised Stone Jangdokdae Terrace (`x=2..44, y=13..28`)
    # 3/4 Top stone slab platform (`y=13..21`)
    cv.rect(2, 13, 44, 21, C("stone", 0))
    for y in range(14, 21):
        for x in range(3, 44):
            # Flagstone joints (8px wide slabs, staggered rows)
            row_idx = (y - 14) // 4
            joint_x = (x + row_idx * 4) % 9 == 0
            joint_y = (y - 14) == 3
            if joint_x or joint_y:
                cv.p(x, y, C("flagstone", 2))
            else:
                n = _hnoise(x, y, 71)
                cv.p(x, y, C("stone", 5 if (y == 14 or (n > 190 and x < 30)) else 4))
    # Bright front stone curb edge (`y=21`)
    cv.hline(3, 43, 21, C("stone", 5))

    # Front stone masonry riser wall (`y=22..28`)
    cv.rect(2, 22, 44, 28, C("stone", 0))
    for y in range(22, 28):
        r_row = 0 if y < 25 else 1
        for x in range(3, 44):
            mortar = (y == 25) or ((x + r_row * 5) % 9 == 0)
            if mortar:
                cv.p(x, y, C("stone", 1))
            else:
                n = _hnoise(x, y, 83)
                if y >= 26 and n > 185:
                    cv.p(x, y, C("moss", 2 if n > 220 else 1))
                elif y == 22:
                    cv.p(x, y, C("stone", 3))
                else:
                    cv.p(x, y, C("flagstone", 3 if (n & 1) else 2))

    # Contact shadows of Onggi jars on the stone terrace
    for jcx, jcy, jrx in ((10, 18, 6), (24, 18, 7), (37, 18, 6), (16, 21, 5), (31, 21, 5)):
        cv.ellipse_fill(jcx + 1, jcy, jrx, 1.8, C("stone", 1))

    # 3) Back row: Three large sealed Onggi earthenware jars (`대독`)
    _draw_onggi_jar(cv, 10, 3, 18, rx_max=6, has_geumjul=True, lid_seal=False)
    _draw_onggi_jar(cv, 37, 3, 18, rx_max=6, has_geumjul=True, lid_seal=False)
    _draw_onggi_jar(cv, 24, 1, 18, rx_max=7, has_geumjul=True, lid_seal=False)

    # 4) Front row: Two smaller sealed Onggi crocks (`소독/단지`) with hanji lid seals
    _draw_onggi_jar(cv, 16, 11, 21, rx_max=4, has_geumjul=False, lid_seal=True)
    _draw_onggi_jar(cv, 31, 11, 21, rx_max=4, has_geumjul=False, lid_seal=True)

    return cv


# ---------------------------------------------------------------------------
# 4. oz-f18-prop-exhuma-burial-mound (4x3 = 64x48px, structure)
# ---------------------------------------------------------------------------


def build_exhuma_burial_mound() -> Canvas:
    cv = Canvas(64, 48)

    # 1) Outer Opaque Ground Shadow & Disturbed Earth Footprint (`y=26..45`)
    draw_ground_shadow_ellipse(cv, 32.0, 35.5, 28.5, 10.0)

    # 2) Ritual White Coarse Salt Ward Circle around the grave (`x=3..60, y=24..46`)
    for deg in range(0, 360, 2):
        rad = math.radians(deg)
        sx = int(round(31.0 + math.cos(rad) * 27.5))
        sy = int(round(33.5 + math.sin(rad) * 11.2))
        # Leave small disturbed break at front-right where dirt was shoveled out
        if 20 <= deg <= 48:
            continue
        if 0 <= sx < 64 and 18 <= sy < 47:
            n = _hnoise(sx, sy, 91)
            cv.p(sx, sy, C("white", 6 if (n & 1) else 4))
            if n > 110:
                cv.p(sx + (1 if sx < 31 else -1), sy, C("coolwhite", 3))
            if n > 205:
                # Scattered red adzuki bean specks along salt circle
                cv.p(sx, min(46, sy + 1), C("red", 3))

    # 3) Half-Excavated Grassy Korean Grave Mound Dome (`봉분`, `x=6..53, y=4..35`)
    for y in range(4, 36):
        dy = (y - 22.0) / 17.5
        for x in range(6, 54):
            dx = (x - 29.0) / 23.0
            # Dome silhouette equation
            dome_d = dx * dx + (dy * (1.05 if dy < 0 else 1.55)) ** 2
            if dome_d > 1.0:
                continue
            n = _hnoise(x, y, 105)
            # Outer turf contour
            if dome_d > 0.86:
                cv.p(x, y, C("foliage", 0) if dy >= -0.2 else C("moss", 1))
            else:
                # Top-left cold mountain light across eerie turf grass blades
                light = -dx * 0.55 - dy * 0.75
                if light > 0.35:
                    cv.p(x, y, C("moss", 4 if (n & 3) else 5))
                elif light > -0.05:
                    cv.p(x, y, C("moss", 3 if (n & 1) else 2))
                elif light > -0.35:
                    cv.p(x, y, C("foliage", 2 if (n & 1) else 1))
                else:
                    cv.p(x, y, C("moss", 0))
            # Withered autumn mountain grass blades (`억새/마른 잔디`)
            if dome_d < 0.80 and (n % 19 == 0):
                cv.p(x, y, C("straw", 3 if dy < 0 else 2))

    # 4) Cut-Open Excavated Grave Pit Cross-Section (`파묘 구덩이`, `x=16..44, y=13..39`)
    for y in range(13, 40):
        dy = (y - 26.5) / 13.0
        for x in range(16, 45):
            dx = (x - 30.0) / 14.2
            jagged = ((_hnoise(x, y, 113) % 5) - 2) * 0.04
            d2 = dx * dx + dy * dy + jagged
            if d2 > 1.0:
                continue
            if d2 > 0.80:
                # Raw cut turf lip & dark earth rim
                cv.p(x, y, C("soil", 3) if dy < -0.25 else C("soil", 0))
            elif dy < -0.15:
                # Exposed vertical red-ochre mountain clay wall (`황토 단면`)
                n = _hnoise(x, y, 119)
                cv.p(x, y, C("cha", 2) if (n > 170) else C("soil", 2 if (n & 1) else 1))
            else:
                # Deep shadowy grave floor pit
                cv.p(x, y, C("darkwood", 0) if d2 < 0.55 else C("soil", 0))

    # Exposed severed white roots hanging from cut grave wall
    for rx, ry in ((19, 17), (20, 18), (39, 16), (40, 17), (24, 15)):
        cv.p(rx, ry, C("cedar", 4))
        cv.p(rx, ry + 1, C("wood", 3))

    # 5) Dark Vertical/Angled Iron-Bound Wooden Coffin (`세워진 흉지 목관`, `x=22..38, y=11..38`)
    # Steeply tilted 3/4 coffin rising ominously out of the pit (*Exhuma* iconic vertical burial!)
    # Coffin top rectangular end-cap (`y=11..17, x=24..36` — clear 3/4 top face!)
    cv.rect(24, 11, 36, 17, C("darkwood", 0))
    cv.rect(25, 12, 35, 16, C("wood", 3))
    cv.hline(25, 35, 12, C("cedar", 4))
    cv.vline(25, 12, 16, C("cedar", 3))
    cv.rect(27, 13, 33, 15, C("wood", 2))

    # Coffin front lid face (`x=24..34, y=17..37`) + right side depth plane (`x=35..37, y=15..36`)
    for y in range(17, 38):
        # Slight perspective taper into pit
        y_mud = y >= 34
        for x in range(24, 38):
            if x in (24, 34, 37) or y == 37:
                cv.p(x, y, C("darkwood", 0))
            elif x < 34:
                # Front coffin plank face with vertical wood grain
                grain = _hnoise(x, y // 3, 131)
                if y_mud and grain > 120:
                    cv.p(x, y, C("soil", 1))
                elif x in (25, 26):
                    cv.p(x, y, C("wood", 3 if grain > 100 else 2))
                elif x == 29:
                    cv.p(x, y, C("darkwood", 1))
                else:
                    cv.p(x, y, C("wood", 2 if grain > 140 else 1))
            else:
                # Shaded right side plane of coffin
                cv.p(x, y, C("darkwood", 2 if x == 35 else 1))

    # Heavy black-iron straps & rivets binding the coffin (`y=20..21`, `y=26..27`, `y=32..33`)
    for by in (20, 26, 32):
        cv.hline(24, 37, by, C("steel", 2))
        cv.hline(24, 37, by + 1, C("steel", 0))
        cv.p(26, by, C("steel", 4))
        cv.p(32, by, C("steel", 4))
        cv.p(36, by - 1, C("steel", 1))

    # Crimson & twisted straw burial sealing cords X-lashed around coffin + blank yellow talisman
    cv.line(25, 22, 33, 25, C("red", 3))
    cv.line(33, 22, 25, 25, C("straw", 4))
    draw_talisman_slip(cv, 28, 22, 3, 5, yellow_paper=True)

    # Fresh dirt clods overlapping bottom of coffin rim (`y=36..40`)
    for cx, cy, rx in ((25, 38, 4), (31, 39, 5), (37, 38, 4)):
        draw_cobble_34(cv, cx, cy, rx, 2, "soil", mossy=False, seed=cx)

    # 6) Rusted Iron Feng-Shui Stake (`일제 쇠말뚝 / 혈침`, `x=13..16, y=18..34`) at left edge of pit
    for y in range(19, 34):
        cv.p(13, y, C("steel", 0))
        cv.p(14, y, C("steel", 3 if (y % 3) else 4))
        cv.p(15, y, C("cha", 2 if (y % 2 == 0) else 3))
        cv.p(16, y, C("steel", 0))
    # Flattened hammered iron stake head (`y=18..19`) + dark blood/rust drip at base
    cv.hline(13, 16, 18, C("steel", 5))
    cv.p(14, 24, C("red", 2))
    cv.p(14, 25, C("red", 1))
    cv.hline(12, 17, 34, C("soil", 0))

    # Blank mossy broken marker stone on far left (`x=6..11, y=27..37`, ZERO text/Hanja!)
    cv.rect(6, 28, 11, 37, C("stone", 0))
    cv.rect(7, 27, 10, 29, C("stone", 4))
    cv.rect(7, 30, 10, 36, C("stone", 2))
    cv.p(7, 31, C("moss", 3))
    cv.p(8, 32, C("moss", 2))

    # 7) Dug-out Mound of Fresh Red-Brown Grave Dirt & Shovel on Right (`x=44..59, y=24..41`)
    draw_cobble_34(cv, 49, 35, 6, 4, "soil", mossy=False, seed=151)
    draw_cobble_34(cv, 54, 37, 5, 3, "soil", mossy=False, seed=157)
    draw_cobble_34(cv, 47, 38, 5, 3, "soil", mossy=False, seed=163)
    # Wooden shovel stuck into the dirt heap (`x=52..58, y=18..35`)
    cv.line(56, 19, 52, 31, C("cedar", 4))
    cv.line(57, 19, 53, 31, C("darkwood", 1))
    # Shovel T-handle (`y=18..19`) & steel spade blade (`x=50..54, y=31..35`)
    cv.hline(55, 58, 18, C("wood", 4))
    cv.rect(50, 31, 54, 34, C("steel", 3))
    cv.vline(54, 31, 34, C("steel", 0))

    return cv


# ---------------------------------------------------------------------------
# 5. oz-f18-prop-bamboo-obscura-grove (3x4 = 48x64px, organic)
# ---------------------------------------------------------------------------


def _draw_bamboo_culm(
    cv: Canvas,
    x_base: int,
    y_top: int,
    y_bot: int,
    width: int,
    lean: float,
    foreground: bool = True,
) -> None:
    """Segmented mountain bamboo stalk with crisp horizontal node rings."""
    ramp = "foliage" if foreground else "green"
    for y in range(y_top, y_bot + 1):
        t = (y_bot - y) / max(1, y_bot - y_top)
        cx = x_base + int(round(t * lean))
        is_node = ((y + x_base * 3) % 8 == 0)
        if is_node:
            # Raised bamboo culm node ring (`마디`)
            cv.hline(cx - 1, cx + width, y, C("midori", 5) if foreground else C("foliage", 3))
            cv.hline(cx - 1, cx + width, min(y_bot, y + 1), C("foliage", 0))
            continue
        cv.p(cx - 1, y, C("foliage", 0))
        for dx in range(width):
            if dx == 0:
                cv.p(cx + dx, y, C(ramp, 5 if foreground else 2))
            elif dx == width - 1:
                cv.p(cx + dx, y, C(ramp, 2 if foreground else 1))
            else:
                cv.p(cx + dx, y, C(ramp, 4 if foreground else 2))
        cv.p(cx + width, y, C("foliage", 0))


def _draw_bamboo_leaf_fan(
    cv: Canvas, cx: int, cy: int, bright: bool = True, seed: int = 0
) -> None:
    """Sharp lance-shaped bamboo leaf spray (5 pointed blades fanning downward-outward)."""
    blades = [
        (-6, -2),
        (-5, 3),
        (-1, 5),
        (5, 3),
        (6, -1),
    ]
    for idx, (vx, vy) in enumerate(blades):
        steps = max(abs(vx), abs(vy))
        for s in range(steps + 1):
            px = cx + int(round(vx * s / steps))
            py = cy + int(round(vy * s / steps))
            if s == steps:
                c = C("foliage", 0)
            elif bright and idx in (0, 1, 4) and s <= steps - 1:
                c = C("foliage", 5 if s <= 2 else 4)
            else:
                c = C("foliage", 3 if (s + seed + idx) % 2 == 0 else 2)
            cv.p(px, py, c)
            if 1 <= s <= steps - 2:
                cv.p(px, py + 1, C("foliage", 1 if not bright else 2))


def build_bamboo_obscura_grove() -> Canvas:
    cv = Canvas(48, 64)

    # 1) Ground Contact Shadow & Cold Mist-Moss Boulders (`y=48..62`)
    draw_ground_shadow_ellipse(cv, 24.5, 56.5, 20.5, 6.0)

    # Fallen dry bamboo leaves & cold mist wisps on forest floor
    for i in range(18):
        lx = 6 + (_hnoise(i, 1, 201) % 36)
        ly = 52 + (_hnoise(i, 2, 203) % 9)
        cv.hline(lx, lx + 2, ly, C("straw", 3 if (i & 1) else 2))

    # Back-row shadowed bamboo culms (`y=8..55`)
    for bx, yt, yb, w, ln in (
        (9, 10, 54, 2, -2.0),
        (17, 7, 54, 2, -1.0),
        (25, 6, 55, 3, 0.5),
        (33, 9, 54, 2, 1.5),
        (39, 12, 55, 2, 2.5),
    ):
        _draw_bamboo_culm(cv, bx, yt, yb, w, ln, foreground=False)

    # Rear shadowy bamboo canopy sprays (`y=3..24`)
    for fx, fy, s in ((11, 10, 1), (19, 6, 2), (27, 7, 3), (36, 10, 4), (15, 17, 5), (32, 18, 6)):
        _draw_bamboo_leaf_fan(cv, fx, fy, bright=False, seed=s)

    # Mid-ground mist-moss stones nestled among stalks (`y=49..59`)
    draw_cobble_34(cv, 11, 54, 6, 3, "stone", mossy=True, seed=211)
    draw_cobble_34(cv, 36, 55, 6, 3, "flagstone", mossy=True, seed=223)

    # Foreground crisp segmented bamboo culms (`y=9..58`)
    for bx, yt, yb, w, ln in (
        (13, 9, 57, 3, -1.5),
        (21, 5, 58, 3, -0.5),
        (29, 8, 58, 3, 1.0),
        (36, 11, 57, 2, 2.0),
    ):
        _draw_bamboo_culm(cv, bx, yt, yb, w, ln, foreground=True)

    # Foreground moss-covered base rock & roots (`y=53..60`)
    draw_cobble_34(cv, 24, 57, 6, 3, "stone", mossy=True, seed=229)
    # Pale blue-teal mountain mist highlights between lower culms (`teal[2..3]`, opaque!)
    for mx, my in ((17, 48), (18, 48), (26, 49), (27, 49), (33, 47)):
        cv.p(mx, my, C("teal", 3))

    # Shamanic cord stretched between bamboo stalks (`x=11..38, y=31..39`) with talismans
    draw_geumjul_band(cv, 12, 37, 32, sag=2, papers=False)
    # Fluttering white & yellow ritual paper strips tied along the cord (ZERO text!)
    draw_talisman_slip(cv, 15, 33, 4, 7, yellow_paper=False)
    draw_talisman_slip(cv, 24, 34, 4, 8, yellow_paper=True)
    draw_talisman_slip(cv, 32, 33, 4, 7, yellow_paper=False)
    # Small shamanic brass bell (`방울`) hanging at center knot (`x=20..21, y=34..36`)
    cv.rect(20, 34, 21, 35, C("yellow", 5))
    cv.p(20, 36, C("cha", 3))
    # Additional lone yellow talisman nailed to left foreground bamboo culm (`x=12..15, y=41..46`)
    draw_talisman_slip(cv, 12, 41, 4, 6, yellow_paper=True)

    # Rich layered top & side bamboo leaf sprays (`y=2..28`)
    for fx, fy, br, s in (
        (8, 14, True, 10),
        (15, 8, True, 11),
        (23, 4, True, 12),
        (31, 7, True, 13),
        (40, 13, False, 14),
        (12, 21, True, 15),
        (21, 15, True, 16),
        (29, 17, False, 17),
        (38, 22, False, 18),
        (7, 26, True, 19),
        (41, 27, False, 20),
    ):
        _draw_bamboo_leaf_fan(cv, fx, fy, bright=br, seed=s)

    return cv


# ---------------------------------------------------------------------------
# 6. oz-f18-prop-gut-offering-table (3x2 = 48x32px, low_furniture)
# ---------------------------------------------------------------------------


def build_gut_offering_table() -> Canvas:
    cv = Canvas(48, 32)

    # 1) Ground Contact Shadow & Woven Straw Mat (`돗자리`, `x=2..46, y=22..30`)
    for y in range(23, 31):
        for x in range(2, 47):
            if y == 30 and (x < 5 or x > 44):
                continue
            cv.p(x, y, C("pavement", 0) if y >= 29 else C("asphalt", 0))

    # Straw ritual mat edge visible beneath table (`x=4..43, y=24..28`)
    for y in range(24, 29):
        for x in range(4, 44):
            if x in (4, 43) or y in (24, 28):
                cv.p(x, y, C("straw", 0))
            else:
                cv.p(x, y, C("straw", 3 if ((x + y) % 2 == 0) else 2))

    # 2) Traditional Korean Dark-Lacquered Wooden Ritual Table (`굿판 제물상`, `x=3..44, y=9..29`)
    # 3/4 Tabletop (`x=3..44, y=9..20`)
    cv.rect(3, 9, 44, 20, C("darkwood", 0))
    # Raised outer mitered frame rim (`변죽`)
    cv.hline(4, 43, 10, C("wood", 5))
    cv.vline(4, 10, 19, C("wood", 4))
    cv.vline(43, 10, 19, C("darkwood", 2))
    # Lacquered tabletop surface (`x=5..42, y=11..19`)
    for y in range(11, 20):
        for x in range(5, 43):
            cv.p(x, y, C("wood", 3 if (x + y < 38) else 2))
    cv.hline(4, 43, 19, C("wood", 4))

    # White ceremonial hanji runner cloth laid across center of table (`x=13..34, y=10..22`)
    cv.rect(13, 10, 34, 19, C("white", 4))
    cv.hline(14, 33, 10, C("white", 6))
    # Front overhanging runner flap (`y=20..22`)
    cv.rect(14, 20, 33, 22, C("white", 3))
    cv.hline(14, 33, 22, C("white", 1))

    # Carved front wooden apron (`초엽`, `y=21..23`) & four cabriole legs (`호족 다리`, `y=21..29`)
    for x in range(4, 44):
        if 14 <= x <= 33:
            continue
        cv.p(x, 21, C("darkwood", 2))
        cv.p(x, 22, C("darkwood", 0))
    for lx in (5, 40):
        # Front corner legs (`y=21..29`)
        for y in range(21, 30):
            dx = -1 if (y in (24, 25) and lx < 24) else (1 if (y in (24, 25) and lx > 24) else 0)
            cv.p(lx + dx, y, C("darkwood", 0))
            cv.p(lx + 1 + dx, y, C("wood", 3))
            cv.p(lx + 2 + dx, y, C("darkwood", 1))
    for rlx in (10, 35):
        # Rear legs peeking underneath (`y=22..26`)
        cv.vline(rlx, 22, 26, C("darkwood", 1))
        cv.vline(rlx + 1, 22, 26, C("darkwood", 0))

    # 3) Brass Candlesticks (`놋촛대`) on Left (`x=6..9`) & Right (`x=38..41`)
    for cx in (7, 39):
        # Brass saucer foot (`y=15..17`) & stem (`y=11..15`)
        cv.hline(cx - 2, cx + 2, 16, C("cha", 2))
        cv.hline(cx - 1, cx + 1, 15, C("yellow", 4))
        cv.vline(cx, 11, 15, C("yellow", 5))
        cv.hline(cx - 1, cx + 1, 11, C("cha", 5))
        # White wax candle (`y=6..10`)
        cv.vline(cx, 6, 10, C("white", 6))
        cv.vline(cx + 1, 6, 10, C("white", 3))
        # Flickering flame (`y=2..5`)
        cv.p(cx, 5, C("white", 6))
        cv.p(cx, 4, C("aka", 7))
        cv.p(cx + 1, 4, C("aka", 5))
        cv.p(cx, 3, C("aka", 6))
        cv.p(cx, 2, C("red", 3))

    # 4) Stacked Red Apples (`사과 고임`, `x=11..17, y=6..14`) in brass footed dish
    cv.hline(11, 17, 14, C("cha", 3))
    cv.hline(12, 16, 13, C("yellow", 4))
    for ax, ay in ((12, 11), (15, 11), (14, 11), (13, 9), (15, 9), (14, 7)):
        cv.rect(ax - 1, ay - 1, ax + 1, ay + 1, C("red", 3))
        cv.p(ax - 1, ay - 1, C("red", 5))
        cv.p(ax + 1, ay + 1, C("red", 1))

    # 5) Stacked Golden Pears (`배 고임`, `x=30..36, y=6..14`) in brass footed dish
    cv.hline(30, 36, 14, C("cha", 3))
    cv.hline(31, 35, 13, C("yellow", 4))
    for px, py in ((31, 11), (34, 11), (33, 11), (32, 9), (34, 9), (33, 7)):
        cv.rect(px - 1, py - 1, px + 1, py + 1, C("cha", 6))
        cv.p(px - 1, py - 1, C("cha", 7))
        cv.p(px + 1, py + 1, C("cha", 4))

    # 6) Center-Back High Mounded Rice Bowl (`고봉 메밥`) with Upright Spoon (`꽂은 숟가락`, `x=20..27, y=1..13`)
    # Brass bowl (`y=10..13`)
    cv.rect(20, 10, 27, 12, C("cha", 2))
    cv.hline(21, 26, 11, C("yellow", 4))
    cv.hline(21, 26, 13, C("cha", 1))
    # High dome of white steamed rice (`y=6..9`)
    cv.hline(20, 27, 9, C("white", 4))
    cv.hline(21, 26, 8, C("white", 5))
    cv.hline(21, 26, 7, C("white", 6))
    cv.hline(22, 25, 6, C("white", 6))
    # Upright silver spoon stuck straight into the rice mound (`x=23..24, y=1..6`)
    cv.vline(23, 3, 6, C("steel", 5))
    cv.vline(24, 3, 6, C("steel", 2))
    cv.rect(23, 1, 24, 2, C("steel", 6))

    # 7) Front-Center Dried Pollack (`통북어` bound with white cotton thread) & Brass Cup (`x=15..32, y=14..18`)
    # Wooden/brass tray under dried pollack
    cv.rect(15, 15, 28, 18, C("wood", 1))
    cv.rect(16, 15, 27, 17, C("cedar", 3))
    # Dried whole pollack lying horizontally (`head at x=16..18`, `body x=19..24`, `tail fin x=25..27`)
    cv.rect(16, 15, 18, 17, C("yellow", 4))
    cv.p(16, 16, C("darkwood", 0))  # open dried mouth
    cv.p(17, 15, C("darkwood", 0))  # hollow fish eye
    cv.hline(19, 24, 16, C("yellow", 5))
    cv.hline(19, 24, 17, C("cha", 4))
    # White cotton thread (`명주실`) coiled around pollack midsection (`x=20..22`)
    cv.vline(21, 15, 17, C("white", 6))
    cv.vline(22, 15, 17, C("white", 5))
    # Split tail fin (`x=25..27`)
    cv.p(25, 16, C("yellow", 4))
    cv.p(26, 15, C("yellow", 5))
    cv.p(26, 17, C("yellow", 3))
    # Small brass ritual liquor cup (`제주잔`, `x=30..32, y=15..18`)
    cv.rect(30, 15, 32, 17, C("yellow", 5))
    cv.p(31, 15, C("white", 6))
    cv.hline(30, 32, 18, C("cha", 2))

    return cv


# ---------------------------------------------------------------------------
# 7. oz-f18-prop-ritual-fire-brazier (2x2 = 32x32px, low_furniture)
# ---------------------------------------------------------------------------


def build_ritual_fire_brazier() -> Canvas:
    cv = Canvas(32, 32)

    # 1) Ground Contact Shadow & Fallen White Ash / Ember Specks (`y=23..30`)
    draw_ground_shadow_ellipse(cv, 16.0, 27.0, 11.5, 3.8)
    for ax, ay, c in (
        (6, 27, C("concrete", 4)),
        (7, 28, C("concrete", 3)),
        (24, 28, C("concrete", 4)),
        (25, 27, C("aka", 5)),
        (12, 29, C("yellow", 4)),  # unburnt corner of talisman
    ):
        cv.p(ax, ay, c)

    # 2) Three-Legged Cast-Iron Shamanic Brazier (`무쇠 삼발이 화로`, `x=3..28, y=13..30`)
    # Three stout curved cast-iron legs (`left x=6..8`, `center-front x=15..17`, `right x=23..25`)
    for lx, ly_bot in ((7, 29), (24, 29), (16, 30)):
        for y in range(24, ly_bot + 1):
            cv.p(lx - 1, y, C("kuro", 0))
            cv.p(lx, y, C("steel", 2 if y < ly_bot else 1))
            cv.p(lx + 1, y, C("kuro", 0))

    # Rounded cast-iron cauldron belly (`x=5..26, y=17..26`)
    for y in range(17, 27):
        v = (y - 17) / 9.0
        inset = 0 if v < 0.55 else (1 if v < 0.8 else 3)
        x0, x1 = 5 + inset, 26 - inset
        for x in range(x0, x1 + 1):
            dx = (x - 15.5) / 11.0
            if x in (x0, x1) or y == 26:
                cv.p(x, y, C("kuro", 0))
            elif y == 21:
                # Embossed cast-iron belly ring band
                cv.p(x, y, C("steel", 3 if dx < 0 else 1))
            elif dx < -0.35:
                cv.p(x, y, C("steel", 3 if y < 21 else 2))
            elif dx < 0.25:
                cv.p(x, y, C("kuro", 2 if y < 22 else 1))
            else:
                cv.p(x, y, C("kuro", 1))

    # Forged side ring handles (`x=3..5` & `x=26..28, y=18..22`)
    for hx0, hx1 in ((3, 5), (26, 28)):
        cv.rect(hx0, 18, hx1, 21, C("kuro", 0))
        cv.p((hx0 + hx1) // 2, 18, C("steel", 3))
        cv.p((hx0 + hx1) // 2, 19, C("asphalt", 0))

    # Wide 3/4 circular cast-iron rim & glowing ash/ember basin (`x=5..26, y=13..19`)
    for y in range(13, 20):
        dy = (y - 16.0) / 3.2
        for x in range(5, 27):
            dx = (x - 15.5) / 10.8
            d2 = dx * dx + dy * dy
            if d2 > 1.06:
                continue
            if d2 > 0.72:
                # Warm fire-lit inner cast-iron rim
                cv.p(x, y, C("cha", 4) if dy < 0 else C("steel", 3 if dx < 0 else 1))
            else:
                # Bed of white ritual paper ash + glowing red-orange charcoal embers
                n = _hnoise(x, y, 307)
                if d2 < 0.35:
                    cv.p(x, y, C("aka", 6 if (n & 1) else 4))
                elif n > 150:
                    cv.p(x, y, C("red", 3))
                else:
                    cv.p(x, y, C("concrete", 4 if (n & 1) else 2))

    # 3) Burning Yellow Soji Talisman Papers & Eerie Asymmetric Crimson-Orange Flames (`x=8..23, y=1..17`)
    # Asymmetric multi-tongue shamanic exorcism fire (`x=9..21, y=3..16`)
    flame_rows = [
        (16, 10, 21),
        (15, 9, 21),
        (14, 10, 20),
        (13, 10, 20),
        (12, 11, 19),
        (11, 10, 19),
        (10, 11, 18),
        (9, 12, 19),
        (8, 12, 17),
        (7, 13, 16),
        (6, 13, 15),
        (5, 14, 15),
        (4, 14, 14),
    ]
    for y, xl, xr in flame_rows:
        for x in range(xl, xr + 1):
            dist_edge = min(x - xl, xr - x)
            if dist_edge == 0 and y <= 13:
                cv.p(x, y, C("red", 2 if y < 8 else 3))
            elif dist_edge <= 1 and y <= 11:
                cv.p(x, y, C("maple", 5 if (x + y) % 2 == 0 else 4))
            elif y >= 13 and 13 <= x <= 16:
                cv.p(x, y, C("white", 6 if y >= 14 else 5))
            else:
                cv.p(x, y, C("aka", 7 if dist_edge >= 2 else 6))

    # Distinct detached left & right flame tongues (`left x=9..11, y=7..10`, `right x=19..21, y=8..12`)
    for fx, fy, c in (
        (10, 9, C("aka", 6)),
        (10, 8, C("maple", 4)),
        (9, 7, C("red", 3)),
        (20, 11, C("aka", 6)),
        (20, 10, C("maple", 5)),
        (21, 9, C("red", 3)),
    ):
        cv.p(fx, fy, c)

    # Curling yellow soji talisman paper sheets burning visibly in foreground & side of flames!
    for tx, ty, ci in (
        (8, 15, 4), (9, 14, 5), (10, 14, 5), (9, 13, 5), (10, 13, 4), (8, 13, 3),
        (19, 15, 4), (20, 14, 5), (21, 14, 4), (21, 13, 5), (22, 13, 3),
        (14, 12, 5), (15, 11, 5), (16, 12, 4),
    ):
        cv.p(tx, ty, C("yellow", ci))
    cv.p(9, 14, C("red", 3))
    cv.p(20, 14, C("red", 3))
    cv.p(8, 12, C("kuro", 1))   # charred curling paper corner
    cv.p(22, 12, C("kuro", 1))

    # Rising glowing ash sparks & smoke curls (`y=1..6`)
    for sx, sy, c in (
        (12, 5, C("aka", 6)),
        (18, 5, C("aka", 5)),
        (15, 2, C("aka", 7)),
        (13, 3, C("red", 4)),
        (17, 2, C("concrete", 4)),
        (16, 1, C("concrete", 3)),
        (11, 2, C("aka", 5)),
    ):
        cv.p(sx, sy, c)

    return cv


# ---------------------------------------------------------------------------
# 8. oz-f18-prop-straw-effigy-stake (2x2 = 32x32px, small_prop)
# ---------------------------------------------------------------------------


def _draw_jeung_effigy(
    cv: Canvas,
    cx: int,
    y_stake_top: int,
    y_stake_bot: int,
    large: bool = True,
) -> None:
    """Sinister woven Korean straw effigy doll (제웅) bound to wooden stake with red thread & brass pins."""
    # 1) Sharpened wooden stake driven into ground (`darkwood`/`wood`/`cedar`)
    for y in range(y_stake_top, y_stake_bot + 1):
        cv.p(cx - 1, y, C("darkwood", 0))
        cv.p(cx, y, C("cedar", 4) if y <= y_stake_top + 2 else C("wood", 3))
        cv.p(cx + 1, y, C("darkwood", 1))
    # 3/4 slanted cut top of wooden stake
    cv.p(cx, y_stake_top, C("cedar", 5))
    cv.p(cx - 1, y_stake_top + 1, C("cedar", 4))

    if large:
        # 2) Braided straw effigy head (`y = y_stake_top+3 .. y_stake_top+8`)
        hy = y_stake_top + 5
        for y in range(hy - 2, hy + 3):
            for x in range(cx - 3, cx + 4):
                if abs(x - cx) == 3 and abs(y - hy) == 2:
                    continue
                if abs(x - cx) == 3 or abs(y - hy) == 2:
                    cv.p(x, y, C("straw", 0))
                else:
                    cv.p(x, y, C("yellow", 4 if (x + y) % 2 == 0 else 3))
        # Hollow dark stitched eye pricks
        cv.p(cx - 1, hy, C("darkwood", 0))
        cv.p(cx + 1, hy, C("darkwood", 0))

        # 3) Outstretched bound straw arms (`x = cx-7 .. cx+7, y = hy+3 .. hy+6`)
        ay = hy + 4
        for x in range(cx - 7, cx + 8):
            splay = 1 if abs(x - cx) >= 6 else 0
            cv.p(x, ay - 1 + splay, C("straw", 0))
            cv.p(x, ay + splay, C("yellow", 4 if (x % 2 == 0) else 2))
            cv.p(x, ay + 1 + splay, C("straw", 2 if abs(x - cx) < 5 else 3))
            cv.p(x, ay + 2 + splay, C("straw", 0))

        # 4) Woven straw torso & splayed straw legs (`y = ay+1 .. ay+11`)
        for y in range(ay + 1, ay + 7):
            for x in range(cx - 3, cx + 4):
                if x in (cx - 3, cx + 3):
                    cv.p(x, y, C("straw", 0))
                else:
                    cv.p(x, y, C("yellow", 3 if (x + y) % 2 == 0 else 2))
        # Splayed straw bundle legs tied around stake (`y = ay+7 .. ay+11`)
        for dy in range(7, 12):
            off = 1 + (dy - 7) // 2
            for side in (-1, 1):
                lx = cx + side * off
                cv.p(lx - 1, ay + dy, C("straw", 0))
                cv.p(lx, ay + dy, C("yellow", 3 if side < 0 else 2))
                cv.p(lx + 1, ay + dy, C("straw", 0))

        # 5) Criss-crossing blood-red shamanic binding thread (`홍실`) & blank white chest slip
        cv.line(cx - 2, ay, cx + 2, ay + 4, C("red", 3))
        cv.line(cx + 2, ay, cx - 2, ay + 4, C("red", 4))
        cv.hline(cx - 2, cx + 2, ay + 5, C("red", 2))
        # Tiny blank white hanji curse slip tucked under red thread
        cv.rect(cx - 1, ay + 2, cx, ay + 4, C("white", 6))
        cv.p(cx, ay + 3, C("red", 3))

        # 6) Gleaming brass curse pins/needles driven into heart & temple!
        # Heart pin sticking out up-left (`x = cx-4..cx-1`)
        cv.p(cx - 1, ay + 2, C("red", 2))
        cv.p(cx - 2, ay + 1, C("yellow", 5))
        cv.p(cx - 3, ay, C("white", 6))
        # Head pin sticking out up-right
        cv.p(cx + 2, hy - 1, C("yellow", 5))
        cv.p(cx + 3, hy - 2, C("cha", 7))
    else:
        # Smaller secondary tilted straw effigy on right stake
        hy = y_stake_top + 4
        cv.rect(cx - 2, hy - 1, cx + 2, hy + 1, C("straw", 0))
        cv.rect(cx - 1, hy - 1, cx + 1, hy, C("yellow", 3))
        ay = hy + 3
        cv.hline(cx - 4, cx + 4, ay - 1, C("straw", 0))
        cv.hline(cx - 4, cx + 4, ay, C("yellow", 3))
        cv.hline(cx - 4, cx + 4, ay + 1, C("straw", 1))
        cv.rect(cx - 2, ay + 1, cx + 2, ay + 5, C("straw", 2))
        cv.vline(cx - 2, ay + 1, ay + 5, C("straw", 0))
        cv.vline(cx + 2, ay + 1, ay + 5, C("straw", 0))
        # Red thread X-binding + brass pin glint
        cv.line(cx - 1, ay, cx + 1, ay + 3, C("red", 3))
        cv.line(cx + 1, ay, cx - 1, ay + 3, C("red", 4))
        cv.p(cx + 2, ay - 1, C("white", 6))


def build_straw_effigy_stake() -> Canvas:
    cv = Canvas(32, 32)

    # 1) Ground Contact Shadow & Dark Disturbed Ritual Soil (`y=21..30`)
    draw_ground_shadow_ellipse(cv, 16.0, 26.0, 13.0, 4.5)
    cv.ellipse_fill(16.0, 25.5, 10.5, 3.2, C("soil", 0))

    # 2) Elliptical White Coarse Salt & Red Adzuki Bean Ward Ring (`x=3..29, y=21..30`)
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        sx = int(round(16.0 + math.cos(rad) * 11.8))
        sy = int(round(25.5 + math.sin(rad) * 4.0))
        n = _hnoise(sx, sy, 409)
        cv.p(sx, sy, C("white", 6 if (n & 1) else 4))
        if (deg // 5) % 4 == 0:
            cv.p(sx + (1 if sx < 16 else -1), sy, C("red", 3))
        elif n > 140:
            cv.p(sx, max(20, sy - 1), C("coolwhite", 3))

    # 3) Secondary smaller straw effigy stake at back-right (`x=22, y=8..25`)
    _draw_jeung_effigy(cv, 22, 8, 25, large=False)

    # 4) Primary sinister woven straw effigy stake at front-left/center (`x=12, y=2..27`)
    _draw_jeung_effigy(cv, 12, 2, 27, large=True)

    return cv


# ---------------------------------------------------------------------------
# 9. oz-f18-prop-five-color-flags (3x3 = 48x48px, tall_furniture)
# ---------------------------------------------------------------------------


def _draw_obang_banner(
    cv: Canvas,
    pole_x: int,
    pole_y_top: int,
    pole_y_bot: int,
    flag_y0: int,
    flag_h: int,
    flag_w: int,
    ramp: str,
    trim_ramp: str,
    trim_idx: int,
    dark_banner: bool = False,
) -> None:
    """Single bamboo flagpole with brass finial & fluttering silk Obang banner (ZERO text)."""
    # 1) Bamboo flagpole (`pole_x .. pole_x+1`)
    for y in range(pole_y_top + 3, pole_y_bot + 1):
        is_node = (y % 7 == 0)
        cv.p(pole_x, y, C("yellow", 4 if is_node else 3))
        cv.p(pole_x + 1, y, C("straw", 1))

    # Brass spear/trident finial (`장군기 창끝`, `pole_y_top .. pole_y_top+3`) + white paper tassel
    cv.p(pole_x, pole_y_top, C("white", 6))
    cv.hline(pole_x - 1, pole_x + 2, pole_y_top + 1, C("yellow", 5))
    cv.hline(pole_x, pole_x + 1, pole_y_top + 2, C("cha", 5))
    cv.p(pole_x - 1, pole_y_top + 3, C("red", 4))
    cv.p(pole_x - 2, pole_y_top + 4, C("white", 5))

    # 2) Fluttering rectangular silk banner (`pole_x+1 .. pole_x+flag_w`, `flag_y0 .. flag_y0+flag_h`)
    # Top horizontal bamboo hanger rod
    cv.hline(pole_x, pole_x + flag_w + 1, flag_y0, C("wood", 4))
    for dy in range(1, flag_h + 1):
        wave = int(round(math.sin(dy * 0.35 + pole_x * 0.25) * 1.0))
        y = flag_y0 + dy
        x_start = pole_x + 1
        x_end = pole_x + flag_w + wave
        for x in range(x_start, x_end + 1):
            dx = x - x_start + 1
            span = max(2, x_end - x_start + 1)
            # Notched swallowtail / serrated pennon edge at bottom
            if dy == flag_h and (dx % 3 == 0):
                continue
            if x == x_end or dy == flag_h:
                cv.p(x, y, C(ramp, 0))
            elif x == x_start or dy == 1 or x == x_end - 1:
                cv.p(x, y, C(trim_ramp, trim_idx))
            else:
                # Smooth silk cloth fold + single centered geometric diamond dot (ZERO letters)
                cdx = abs(dx - (span // 2 + 1))
                cdy = abs(dy - (flag_h // 2 + 1))
                if cdx + cdy <= 1:
                    cv.p(x, y, C(trim_ramp, trim_idx))
                else:
                    fold = math.sin(dx * 0.65 + dy * 0.22)
                    if dark_banner:
                        cv.p(x, y, C("navy", 2) if fold > 0.2 else C(ramp, 3 if fold > -0.25 else 1))
                    else:
                        cv.p(x, y, C(ramp, 5 if fold > 0.25 else (4 if fold > -0.25 else 3)))


def build_five_color_flags() -> Canvas:
    cv = Canvas(48, 48)

    # 1) Ground Contact Shadow (`y=36..46`)
    draw_ground_shadow_ellipse(cv, 24.5, 41.5, 17.5, 4.8)

    # 2) Back row of 2 Obang Shinjanggi banners (`Blue` left, `Dark-Ink` right)
    # Blue flag (청신장기, East)
    _draw_obang_banner(
        cv, pole_x=5, pole_y_top=5, pole_y_bot=37,
        flag_y0=9, flag_h=18, flag_w=8,
        ramp="blue", trim_ramp="white", trim_idx=5, dark_banner=False,
    )
    # Dark-Ink flag (흑신장기, North — kuro/navy, zero #000000!)
    _draw_obang_banner(
        cv, pole_x=35, pole_y_top=5, pole_y_bot=37,
        flag_y0=9, flag_h=18, flag_w=8,
        ramp="kuro", trim_ramp="white", trim_idx=5, dark_banner=True,
    )

    # 3) Center tallest Yellow banner (`황신장기`, Center)
    _draw_obang_banner(
        cv, pole_x=20, pole_y_top=1, pole_y_bot=38,
        flag_y0=5, flag_h=19, flag_w=9,
        ramp="yellow", trim_ramp="red", trim_idx=3, dark_banner=False,
    )

    # 4) Front row of 2 Obang banners (`Red` front-left, `White` front-right)
    # Red flag (홍신장기, South)
    _draw_obang_banner(
        cv, pole_x=12, pole_y_top=7, pole_y_bot=40,
        flag_y0=11, flag_h=18, flag_w=8,
        ramp="red", trim_ramp="yellow", trim_idx=5, dark_banner=False,
    )
    # White flag (백신장기, West)
    _draw_obang_banner(
        cv, pole_x=28, pole_y_top=7, pole_y_bot=40,
        flag_y0=11, flag_h=18, flag_w=8,
        ramp="white", trim_ramp="blue", trim_idx=3, dark_banner=False,
    )

    # 5) Heavy 3/4 Bamboo & Timber Flag Stand Rack (`오방기 꽂이틀`, `x=8..40, y=33..45`)
    # Top 3/4 rectangular frame (`y=33..37`) with 5 socket holes gripping the poles
    cv.rect(9, 33, 39, 37, C("darkwood", 0))
    cv.rect(10, 34, 38, 36, C("wood", 4))
    cv.hline(10, 38, 34, C("cedar", 5))
    for sx in (5, 12, 20, 28, 35):
        if 10 <= sx <= 37:
            cv.rect(sx, 34, sx + 1, 35, C("yellow", 3))

    # Front vertical timber box & cross-rails (`y=38..44`) weighted with anchor stones
    cv.rect(9, 38, 39, 44, C("darkwood", 0))
    for y in range(38, 44):
        for x in range(10, 39):
            if y in (38, 41):
                cv.p(x, y, C("wood", 3 if x < 28 else 2))
            elif x in (10, 11, 23, 24, 37, 38):
                cv.p(x, y, C("wood", 4 if x in (10, 23, 37) else 2))
            else:
                cv.p(x, y, C("darkwood", 1))
    # Heavy grey granite ballast stones resting on lower cross-shelf (`x=14..21` & `x=27..35`)
    draw_cobble_34(cv, 17, 42, 4, 2, "stone", mossy=False, seed=501)
    draw_cobble_34(cv, 31, 42, 4, 2, "flagstone", mossy=False, seed=509)
    # Twisted straw geumjul cord tied across front rail of stand
    draw_geumjul_band(cv, 10, 38, 38, sag=1, papers=True)

    return cv


# ---------------------------------------------------------------------------
# 10. oz-f18-prop-cursed-scarecrow (2x3 = 32x48px, tall_furniture)
# ---------------------------------------------------------------------------


def build_cursed_scarecrow() -> Canvas:
    cv = Canvas(32, 48)

    # 1) Ground Contact Shadow & Dead Withered Field Stubble (`y=37..46`)
    draw_ground_shadow_ellipse(cv, 16.5, 42.5, 11.5, 4.2)
    draw_cobble_34(cv, 15, 42, 6, 2, "soil", mossy=False, seed=601)
    # Dead broken crop stalks around base (`x=5..26, y=38..44`)
    for sx, sy in ((6, 42), (8, 40), (10, 43), (21, 43), (23, 40), (25, 42)):
        cv.vline(sx, sy - 2, sy, C("straw", 2))
        cv.p(sx + 1, sy - 3, C("straw", 3))

    # 2) Central Wooden Stake (`x=14..17, y=31..44`) & Crooked Crossbar Arms (`x=2..29, y=15..19`)
    for y in range(31, 44):
        cv.p(14, y, C("darkwood", 0))
        cv.p(15, y, C("wood", 3))
        cv.p(16, y, C("wood", 2))
        cv.p(17, y, C("darkwood", 0))

    # Slightly tilted wooden crossbar (`y=16..18` on left, `y=17..19` on right)
    for x in range(2, 30):
        yc = 16 if x < 16 else 17
        cv.p(x, yc - 1, C("darkwood", 0))
        cv.p(x, yc, C("cedar", 4) if x < 16 else C("wood", 3))
        cv.p(x, yc + 1, C("darkwood", 1))
    # Frayed straw tufts bursting out of left (`x=2..7`) & right (`x=24..29`) sleeves
    for sx, sy in ((2, 15), (3, 17), (4, 18), (5, 15), (25, 16), (27, 18), (28, 16), (29, 19)):
        cv.p(sx, sy, C("yellow", 4))
        cv.p(sx, sy + 1, C("straw", 2))

    # 3) Torn Dark Raincoat / Oilskin Poncho (`찢어진 비옷`, `x=6..25, y=15..36`)
    for y in range(15, 36):
        # Sleeve span at `y=15..20`, ragged coat body below `y=20..35`
        if y <= 20:
            xl, xr = 6, 25
        else:
            flare = (y - 20) // 4
            xl, xr = 10 - flare, 21 + flare
        for x in range(xl, xr + 1):
            # Ragged torn bottom tatters (`y >= 31`)
            if y >= 31:
                tatter = (x * 3 + 1) % 4
                if y > 31 + tatter:
                    continue
            if x in (xl, xr) or y == 15:
                cv.p(x, y, C("kuro", 0))
            else:
                # Wet vinyl raincoat sheen (`tile` cold slate-blue + `kuro` folds)
                fold = math.sin((x - 15) * 0.65 + y * 0.15)
                if x < 14 and fold > 0.25:
                    cv.p(x, y, C("tile", 4 if y < 24 else 3))
                elif fold > -0.2:
                    cv.p(x, y, C("tile", 2))
                else:
                    cv.p(x, y, C("kuro", 1))

    # Straw waist rope cinching the tattered raincoat (`y=25..26`)
    draw_geumjul_band(cv, 10, 21, 25, sag=1, papers=False)

    # 4) Yellow Shamanic Talisman Pinned to Scarecrow Chest (`x=13..17, y=18..24`, ZERO text!)
    draw_talisman_slip(cv, 13, 18, 5, 7, yellow_paper=True)
    # Iron nail head pinning talisman
    cv.p(15, 19, C("steel", 5))

    # 5) Tilted Burlap Sack Head (`x=11..20, y=7..15`) & Tattered Conical Straw Hat (`삿갓`, `x=6..25, y=2..10`)
    for y in range(8, 16):
        for x in range(11, 20):
            if x in (11, 19) or y == 15:
                cv.p(x, y, C("wood", 0))
            else:
                cv.p(x, y, C("kinari", 3 if x < 16 else 1))
    # Stitched eerie burlap eyes & crooked seam mouth
    cv.p(13, 12, C("darkwood", 0))
    cv.p(17, 12, C("darkwood", 0))
    cv.hline(14, 17, 14, C("wood", 1))

    # Conical tattered straw hat (`패랭이/삿갓`, `y=2..10`) showing 3/4 woven cone & frayed brim
    hat_rows = [
        (2, 15, 16),
        (3, 13, 18),
        (4, 12, 19),
        (5, 10, 21),
        (6, 9, 22),
        (7, 7, 24),
        (8, 6, 25),
        (9, 7, 24),
    ]
    for y, xl, xr in hat_rows:
        for x in range(xl, xr + 1):
            # Torn notch on right brim
            if y >= 8 and x in (21, 22):
                continue
            if x in (xl, xr) or y == 2:
                cv.p(x, y, C("straw", 0))
            elif y == 9:
                cv.p(x, y, C("darkwood", 1))
            elif x < 16:
                cv.p(x, y, C("yellow", 4 if ((x + y) % 2 == 0) else 3))
            else:
                cv.p(x, y, C("straw", 3 if ((x + y) % 2 == 0) else 2))

    # 6) Perched Black Crow on Scarecrow's Left Shoulder (`x=3..10, y=9..16`, zero #000000!)
    # Tail feathers (`x=3..5, y=14..16`)
    cv.p(3, 15, C("kuro", 0))
    cv.p(4, 14, C("kuro", 1))
    cv.p(4, 15, C("navy", 1))
    # Sleek crow body & folded iridescent wing (`x=5..9, y=11..15`)
    for y in range(11, 16):
        for x in range(5, 10):
            if (x == 5 and y == 11) or (x == 9 and y == 15):
                continue
            if x in (5, 9) or y == 15:
                cv.p(x, y, C("kuro", 0))
            elif x in (6, 7) and y in (12, 13):
                cv.p(x, y, C("navy", 2))  # cold blue-black feather sheen
            else:
                cv.p(x, y, C("kuro", 1))
    # Crow head (`x=7..10, y=9..11`), crimson-glint eye & sharp beak (`x=10..11, y=10`)
    cv.rect(7, 9, 9, 11, C("kuro", 1))
    cv.p(7, 9, C("navy", 2))
    cv.p(8, 10, C("red", 4))     # ominous red crow eye
    cv.p(10, 10, C("yellow", 3))  # sharp hooked beak
    cv.p(11, 10, C("straw", 2))

    return cv


# ---------------------------------------------------------------------------
# 11. oz-f18-prop-granite-tombstone-pair (3x2 = 48x32px, low_furniture)
# ---------------------------------------------------------------------------


def _draw_capped_stele(cv: Canvas, x0: int, y0: int) -> None:
    """Left weathered Korean granite stele with roof cap (가첨석) & geometric frame ONLY (ZERO text)."""
    # Pedestal lotus/stone base (`x0..x0+14, y0+18..y0+23`)
    cv.rect(x0, y0 + 18, x0 + 14, y0 + 23, C("stone", 0))
    cv.rect(x0 + 1, y0 + 18, x0 + 13, y0 + 19, C("stone", 5))  # 3/4 top ledge
    cv.rect(x0 + 1, y0 + 20, x0 + 12, y0 + 22, C("stone", 3))
    cv.vline(x0 + 13, y0 + 19, y0 + 22, C("stone", 1))
    # Moss creeping over pedestal base
    for mx, my in ((x0 + 2, y0 + 21), (x0 + 3, y0 + 22), (x0 + 9, y0 + 22), (x0 + 10, y0 + 21)):
        cv.p(mx, my, C("moss", 2))

    # Upright granite shaft (`비신`, `x0+2..x0+12, y0+6..y0+18`)
    # Front face `x0+3..x0+10`, 3/4 right side thickness `x0+11..x0+12`
    cv.rect(x0 + 2, y0 + 6, x0 + 12, y0 + 18, C("stone", 0))
    for y in range(y0 + 7, y0 + 18):
        for x in range(x0 + 3, x0 + 11):
            n = _hnoise(x, y, 701)
            cv.p(x, y, C("stone", 4 if (x < x0 + 7 and n > 90) else 3))
        # Right 3/4 side plane
        cv.p(x0 + 11, y, C("stone", 2))
        cv.p(x0 + 12, y, C("stone", 0))

    # Recessed geometric border rectangle ONLY (strictly empty plain interior — ZERO characters!)
    cv.hline(x0 + 4, x0 + 9, y0 + 8, C("stone", 2))
    cv.hline(x0 + 4, x0 + 9, y0 + 16, C("stone", 5))
    cv.vline(x0 + 4, y0 + 8, y0 + 16, C("stone", 2))
    cv.vline(x0 + 9, y0 + 8, y0 + 16, C("stone", 5))
    # Natural diagonal weather crack & damp green moss patch on corner
    cv.p(x0 + 3, y0 + 14, C("moss", 3))
    cv.p(x0 + 4, y0 + 15, C("moss", 2))
    cv.p(x0 + 3, y0 + 16, C("moss", 1))
    cv.p(x0 + 8, y0 + 11, C("stone", 2))
    cv.p(x0 + 9, y0 + 12, C("stone", 1))

    # Carved granite roof cap (`가첨석/옥개석`, `x0-1..x0+15, y0..y0+6`)
    cap_rows = [
        (0, x0 + 4, x0 + 10),
        (1, x0 + 2, x0 + 12),
        (2, x0 + 1, x0 + 13),
        (3, x0, x0 + 14),
        (4, x0 - 1, x0 + 15),
        (5, x0, x0 + 14),
    ]
    for dy, xl, xr in cap_rows:
        y = y0 + dy
        for x in range(xl, xr + 1):
            if x in (xl, xr) or dy == 0:
                cv.p(x, y, C("rooftile", 0))
            elif dy == 5:
                cv.p(x, y, C("rooftile", 1))
            elif dy == 4:
                cv.p(x, y, C("stone", 5 if x < x0 + 10 else 3))
            elif x < x0 + 8:
                cv.p(x, y, C("rooftile", 4 if dy <= 2 else 5))
            else:
                cv.p(x, y, C("rooftile", 2))
    # Moss patches on granite roof slope
    cv.p(x0 + 3, y0 + 2, C("moss", 4))
    cv.p(x0 + 4, y0 + 3, C("moss", 3))
    cv.p(x0 + 10, y0 + 3, C("moss", 2))


def _draw_rounded_stele(cv: Canvas, x0: int, y0: int) -> None:
    """Right shorter weathered rounded-crown stele (원수비) with moss & border ONLY (ZERO text)."""
    # Pedestal (`x0..x0+12, y0+14..y0+18`)
    cv.rect(x0, y0 + 14, x0 + 12, y0 + 18, C("stone", 0))
    cv.hline(x0 + 1, x0 + 11, y0 + 14, C("stone", 5))
    cv.rect(x0 + 1, y0 + 15, x0 + 10, y0 + 17, C("flagstone", 3))
    cv.vline(x0 + 11, y0 + 15, y0 + 17, C("stone", 1))

    # Rounded-crown granite shaft (`x0+1..x0+11, y0..y0+14`)
    for dy in range(0, 15):
        y = y0 + dy
        inset = 2 if dy == 0 else (1 if dy == 1 else 0)
        xl, xr = x0 + 1 + inset, x0 + 11 - inset
        for x in range(xl, xr + 1):
            # Chipped weathered notch at upper-right (`dy in 2,3`)
            if dy in (2, 3) and x == xr:
                continue
            if x in (xl, xr) or dy == 0:
                cv.p(x, y, C("stone", 0))
            elif dy in (1, 2) and x < xr - 1:
                # Bright 3/4 rounded granite crown bevel
                cv.p(x, y, C("stone", 5 if x < x0 + 7 else 4))
            elif x >= xr - 1:
                # 3/4 side thickness
                cv.p(x, y, C("stone", 1))
            else:
                cv.p(x, y, C("flagstone", 4 if x < x0 + 6 else 3))

    # Recessed empty border frame ONLY (ZERO characters/strokes inside!)
    cv.hline(x0 + 3, x0 + 8, y0 + 4, C("flagstone", 2))
    cv.hline(x0 + 3, x0 + 8, y0 + 12, C("stone", 5))
    cv.vline(x0 + 3, y0 + 4, y0 + 12, C("flagstone", 2))
    cv.vline(x0 + 8, y0 + 4, y0 + 12, C("stone", 5))

    # Heavy damp mountain moss creeping diagonally across lower half
    for mx, my, mi in (
        (x0 + 2, y0 + 11, 3),
        (x0 + 2, y0 + 12, 2),
        (x0 + 3, y0 + 12, 3),
        (x0 + 2, y0 + 13, 2),
        (x0 + 3, y0 + 13, 1),
        (x0 + 4, y0 + 13, 3),
        (x0 + 8, y0 + 13, 2),
        (x0 + 9, y0 + 12, 2),
    ):
        cv.p(mx, my, C("moss", mi))


def build_granite_tombstone_pair() -> Canvas:
    cv = Canvas(48, 32)

    # 1) Ground Contact Shadow (`y=22..30`) + Overgrown Dead Weeds & Moss Tufts
    for y in range(23, 31):
        for x in range(3, 46):
            if y == 30 and (x < 7 or x > 42):
                continue
            cv.p(x, y, C("pavement", 0) if y >= 29 else C("asphalt", 0))

    # Rear dead grass tufts peeking behind steles
    for wx, wy in ((4, 22), (5, 20), (22, 20), (24, 19), (42, 21), (43, 23)):
        cv.vline(wx, wy, wy + 3, C("moss", 2))
        cv.p(wx, wy - 1, C("straw", 3))

    # 2) Two Weathered Mossy Korean Granite Steles (`left x=6, y=2`, `right x=29, y=6`)
    _draw_capped_stele(cv, 6, 2)
    _draw_rounded_stele(cv, 29, 6)

    # 3) Front-Center Stone Offering Table (`상석`, `x=15..33, y=19..28`) & Stone Incense Block (`향로석`)
    # Drum-shaped stone legs (`고석`, `x=17..20` & `x=28..31, y=24..28`)
    for lx in (17, 28):
        cv.rect(lx, 24, lx + 3, 28, C("stone", 0))
        cv.rect(lx + 1, 25, lx + 2, 27, C("stone", 2))
    # Rectangular 3/4 granite Sangseok slab (`x=15..33, y=19..25`)
    cv.rect(15, 19, 33, 25, C("stone", 0))
    # Flat 3/4 top stone plane (`y=20..22`) with moss fleck & weathered cup mark
    for y in range(20, 23):
        for x in range(16, 33):
            cv.p(x, y, C("stone", 5 if (y == 20 or x < 26) else 4))
    cv.p(18, 21, C("moss", 3))
    cv.p(19, 21, C("moss", 4))
    cv.p(30, 22, C("moss", 3))
    # Front vertical edge of stone slab (`y=23..24`)
    cv.hline(16, 32, 23, C("stone", 3))
    cv.hline(16, 32, 24, C("stone", 1))

    # Small square stone incense pedestal (`향로석`, `x=22..26, y=25..30`) in front of Sangseok
    cv.rect(22, 25, 26, 30, C("stone", 0))
    cv.hline(23, 25, 26, C("stone", 5))
    cv.hline(23, 25, 27, C("concrete", 4))  # cold incense ash hollow
    cv.rect(23, 28, 25, 29, C("stone", 2))

    return cv


# ---------------------------------------------------------------------------
# 12. oz-f18-prop-salt-ash-ward-line (3x1 = 48x16px, ground_deco, place=ground)
# ---------------------------------------------------------------------------


def build_salt_ash_ward_line() -> Canvas:
    cv = Canvas(48, 16)

    # Walkable flat 3/4 threshold ward line across dirt/stone (`x=1..46, y=2..13`):
    # Top & bottom rows (`y=0..1, 14..15`) stay mostly transparent (`alpha=0`) with ragged organic edges
    # so it blends seamlessly over any doorway, village path, or shrine entrance!

    # 1) Damp Packed Dirt & Threshold Ash Scuff Band (`y=3..12, x=1..46`)
    for y in range(3, 13):
        for x in range(1, 47):
            edge_n = _hnoise(x, y, 809)
            if y in (3, 12) and (edge_n < 95 or x in (1, 46)):
                continue
            if x in (1, 46) and edge_n < 110:
                continue
            if y in (3, 12) or x in (1, 46):
                cv.p(x, y, C("soil", 1))
            else:
                # Low-contrast packed earth & grey ritual wood-ash bed
                cv.p(x, y, C("concrete", 2) if (5 <= y <= 10 and edge_n > 130) else C("soil", 2))

    # 2) Poured Grey Wood-Ash & Charcoal Ward Track (`재 결계줄`, `y=5..10`)
    for x in range(2, 46):
        wy = int(round(math.sin(x * 0.24) * 0.8))
        for dy in (-2, -1, 0, 1, 2):
            y = 8 + wy + dy
            n = _hnoise(x, y, 821)
            if abs(dy) == 2 and n < 120:
                continue
            cv.p(x, y, C("concrete", 3 if dy <= 0 else 1))
        # Tiny black-charcoal flecks (`숯 조각`, `kuro[1]`, zero #000000!)
        if x % 7 == 3:
            cv.p(x, 9 + wy, C("kuro", 1))

    # 3) Continuous Poured Coarse White Salt Piles (`굵은소금 더미줄`, `x=3..44, y=4..10`)
    # Three slightly mounded overlapping salt heaps (left `x=9`, center `x=24`, right `x=38`) joined in a continuous line
    for x in range(3, 45):
        wy = int(round(math.sin(x * 0.24) * 0.7))
        # Mound swell at x=9, 24, 38
        swell = 0
        for mcx in (9, 24, 38):
            if abs(x - mcx) <= 4:
                swell = max(swell, 1 if abs(x - mcx) >= 3 else 2)
        y_top = 6 + wy - (1 if swell == 2 else 0)
        y_bot = 8 + wy + (1 if swell >= 1 else 0)
        for y in range(y_top, y_bot + 1):
            n = _hnoise(x, y, 839)
            if y == y_top:
                cv.p(x, y, C("white", 6 if (n & 1) else 5))
            elif y == y_bot:
                cv.p(x, y, C("coolwhite", 2 if (n & 1) else 3))
            else:
                cv.p(x, y, C("white", 5 if n > 100 else 4))

    # Scattered individual salt crystals along north/south edges
    for i in range(22):
        sx = 3 + (_hnoise(i, 3, 853) % 42)
        sy = 4 if (i & 1) == 0 else 11
        cv.p(sx, sy, C("white", 5 if (i % 3 == 0) else 3))

    # 4) Scattered Red Adzuki Beans (`붉은 팥알`, `red[1..4]` / `brick[2..4]`) poured across the salt & ash
    bean_coords = [
        (5, 8), (7, 6), (8, 9), (11, 7), (13, 9), (15, 6),
        (17, 8), (19, 10), (21, 7), (23, 5), (25, 9), (27, 7),
        (29, 9), (31, 6), (33, 8), (35, 10), (37, 6), (39, 9),
        (41, 7), (43, 8),
    ]
    for idx, (bx, by) in enumerate(bean_coords):
        # 2px plump red adzuki bean with tiny specular highlight
        cv.p(bx, by, C("red", 3 if (idx & 1) == 0 else 4))
        cv.p(bx + 1, by, C("red", 1 if (idx & 1) == 0 else 2))

    return cv


# ---------------------------------------------------------------------------
# Metadata & Atomic Verification Runner
# ---------------------------------------------------------------------------


METADATA_V37 = [
    {
        "id": "oz-f18-prop-sotdae-spirit-poles",
        "name": "당산 솟대 세 기둥",
        "type": "tall_furniture",
        "w": 2,
        "h": 4,
        "tags": [
            "occult-zombie",
            "shaman",
            "sotdae",
            "village",
            "shrine",
            "totem",
            "folk-horror",
        ],
        "description": "이끼 낀 당산 돌무더기 기단 위에 새끼 금줄과 오방색 명주 천으로 묶어 세우고 하늘을 향해 솟은 목각 오리 세 마리를 얹은 당산 솟대 세 기둥.",
    },
    {
        "id": "oz-f18-prop-stone-pagoda-cairn",
        "name": "서낭당 돌탑·오방천",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "occult-zombie",
            "shaman",
            "cairn",
            "seonangdang",
            "obang",
            "shrine",
            "mountain",
        ],
        "description": "고갯마루 자연석을 층층이 쌓아 올리고 붉은·노란·파란·흰·초록 오방색 무속 천을 감아 매듭지은 뒤 하단에 메밥·정화수 놋그릇과 촛불을 바친 서낭당 돌탑.",
    },
    {
        "id": "oz-f18-prop-onggi-jangdokdae",
        "name": "부적 봉인 장독대 옹기열",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "onggi",
            "jangdokdae",
            "talisman",
            "village",
            "sealed",
            "jars",
        ],
        "description": "이끼 낀 화강석 장독대 석축 위에 뚜껑이 선명한 유약 옹기 대독 3개와 소독 2개를 배치하고 새끼 금줄·숯·고추와 무문자 백지 봉인 부적으로 밀봉한 장독대 옹기열.",
    },
    {
        "id": "oz-f18-prop-exhuma-burial-mound",
        "name": "파묘된 흉지 봉분과 목관",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": [
            "occult-zombie",
            "exhuma",
            "grave",
            "burial-mound",
            "coffin",
            "stake",
            "salt-circle",
        ],
        "description": "절개된 산소 잔디 봉분과 황토 구덩이 위로 흑철 띠와 붉은 줄에 묶인 기괴한 경사 목관과 녹슨 쇠말뚝, 파헤쳐진 흙더미·삽, 굵은소금 결계 원이 드러난 파묘 흉지 봉분(비석 무문자).",
    },
    {
        "id": "oz-f18-prop-bamboo-obscura-grove",
        "name": "부적 걸린 음산한 대나무 숲",
        "type": "organic",
        "w": 3,
        "h": 4,
        "tags": [
            "occult-zombie",
            "bamboo",
            "grove",
            "forest",
            "talisman",
            "mist",
            "mountain",
        ],
        "description": "짙은 녹색 마디가 선명한 산중 왕대나무 군락 사이로 새끼줄에 매단 무문자 백지·황지 부적과 무당 방울이 흔들리고 하단에 냉기 어린 이끼 바위가 깔린 음산한 대나무 숲.",
    },
    {
        "id": "oz-f18-prop-gut-offering-table",
        "name": "야외 굿판 제물상",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "gut",
            "ritual",
            "offering-table",
            "shaman",
            "exorcism",
            "altar",
        ],
        "description": "돗자리 위 교자상에 촛불 켜진 쌍촛대, 사과·배 고임 접시, 수직으로 숟가락을 꽂은 고봉 메밥, 명주실 감은 통북어와 제주잔을 차린 3/4 야외 굿판 제물상.",
    },
    {
        "id": "oz-f18-prop-ritual-fire-brazier",
        "name": "퇴마 소지 무쇠 화로",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": [
            "occult-zombie",
            "brazier",
            "fire",
            "exorcism",
            "talisman",
            "ritual",
            "iron",
        ],
        "description": "세 발 달린 묵직한 무쇠 화로 안에서 노란 무문자 부적 소지가 기괴한 주홍·진홍 불길에 말려 타오르며 잿더미와 불티가 피어오르는 퇴마 소지 무쇠 화로.",
    },
    {
        "id": "oz-f18-prop-straw-effigy-stake",
        "name": "주술 짚인형(제웅) 말뚝",
        "type": "small_prop",
        "w": 2,
        "h": 2,
        "tags": [
            "occult-zombie",
            "effigy",
            "straw-doll",
            "jeung",
            "curse",
            "stake",
            "shaman",
        ],
        "description": "굵은소금과 팥을 두른 결계 고리 안쪽 나무 말뚝에 붉은 명주실과 놋쇠 침으로 결박해 꽂아 둔 불길한 주술 짚인형(제웅) 쌍.",
    },
    {
        "id": "oz-f18-prop-five-color-flags",
        "name": "무당 오방신장기 꽂이",
        "type": "tall_furniture",
        "w": 3,
        "h": 3,
        "tags": [
            "occult-zombie",
            "shaman",
            "flags",
            "obang",
            "banners",
            "gut",
            "ritual",
        ],
        "description": "돌로 눌러 고정한 목재·대나무 꽂이틀에 청·홍·황·백·흑 오방색 무문자 비단 신장기 다섯 자루가 산바람에 나부끼는 무당 오방신장기 꽂이.",
    },
    {
        "id": "oz-f18-prop-cursed-scarecrow",
        "name": "폐경지 기괴한 허수아비",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "occult-zombie",
            "scarecrow",
            "cursed",
            "crow",
            "field",
            "village",
            "talisman",
        ],
        "description": "메마른 폐경지 위에 찢어진 삿갓과 어두운 비옷을 걸치고 가슴에 무문자 노란 부적이 못 박힌 채 어깨에 붉은 눈 까마귀가 내려앉은 기괴한 허수아비.",
    },
    {
        "id": "oz-f18-prop-granite-tombstone-pair",
        "name": "이끼 낀 무연고 비석 쌍",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "occult-zombie",
            "tombstone",
            "stele",
            "grave",
            "moss",
            "granite",
            "abandoned",
        ],
        "description": "가첨석 지붕 비석과 모서리가 깨진 원수비 한 쌍에 무문자 기하 테두리 홈과 이끼만 남고 앞쪽에 낮은 화강석 상석과 향로석을 놓은 무연고 비석 쌍.",
    },
    {
        "id": "oz-f18-prop-salt-ash-ward-line",
        "name": "굵은소금·팥 결계선",
        "type": "ground_deco",
        "place": "ground",
        "w": 3,
        "h": 1,
        "tags": [
            "occult-zombie",
            "salt",
            "adzuki",
            "ward",
            "threshold",
            "ground",
            "exorcism",
        ],
        "description": "악귀와 부정한 기운의 침입을 막기 위해 문턱과 길목의 흙·잿더미 위로 하얀 굵은소금 무더기와 붉은 팥알을 길게 뿌려 놓은 보행 가능 결계선.",
    },
]

BUILDERS = [
    ("oz-f18-prop-sotdae-spirit-poles.png", build_sotdae_spirit_poles, (32, 64)),
    ("oz-f18-prop-stone-pagoda-cairn.png", build_stone_pagoda_cairn, (32, 48)),
    ("oz-f18-prop-onggi-jangdokdae.png", build_onggi_jangdokdae, (48, 32)),
    ("oz-f18-prop-exhuma-burial-mound.png", build_exhuma_burial_mound, (64, 48)),
    ("oz-f18-prop-bamboo-obscura-grove.png", build_bamboo_obscura_grove, (48, 64)),
    ("oz-f18-prop-gut-offering-table.png", build_gut_offering_table, (48, 32)),
    ("oz-f18-prop-ritual-fire-brazier.png", build_ritual_fire_brazier, (32, 32)),
    ("oz-f18-prop-straw-effigy-stake.png", build_straw_effigy_stake, (32, 32)),
    ("oz-f18-prop-five-color-flags.png", build_five_color_flags, (48, 48)),
    ("oz-f18-prop-cursed-scarecrow.png", build_cursed_scarecrow, (32, 48)),
    ("oz-f18-prop-granite-tombstone-pair.png", build_granite_tombstone_pair, (48, 32)),
    ("oz-f18-prop-salt-ash-ward-line.png", build_salt_ash_ward_line, (48, 16)),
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
        help="Destination path for meta_v37.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    assert len(METADATA_V37) == 12 and len(BUILDERS) == 12
    for m, (fname, _, (ew, eh)) in zip(METADATA_V37, BUILDERS):
        assert fname == f"{m['id']}.png", f"ID mismatch: {fname} vs {m['id']}"
        assert (m["w"] * 16, m["h"] * 16) == (ew, eh), f"Size mismatch for {m['id']}"
        assert m["id"].isascii(), f"Non-ASCII id detected: {m['id']}"

    # Stage inside out_dir.parent so os.replace is guaranteed same-filesystem atomic
    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v37_", dir=str(out_dir.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_pngs: list[tuple[Path, Path]] = []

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
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pb={rep.pure_black_pixels}"
            )
            if not rep.ok:
                return 1
            staged_pngs.append((stage_path, out_dir / filename))

        stage_meta = stage_dir / meta_out.name
        stage_meta.write_text(
            json.dumps(METADATA_V37, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Atomic os.replace into final destinations
        for src, dst in staged_pngs:
            os.replace(src, dst)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                with Image.open(dst) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(pdir / dst.name)

        os.replace(stage_meta, meta_out)
        print(f"[META] Atomically wrote {len(METADATA_V37)} entries -> {meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
