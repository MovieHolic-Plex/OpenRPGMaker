#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Farm Valley batch fm01_b08.

Slug: fm01_crops_orchard_greenhouse / Batch: fm01_b08
Title: 시골 마을 광장·직거래 장터·수확 축제 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (25-45% top plane + front elevation, top-left daylight)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if self.buf[y, x, 3] == 0:
                    dx = (x - cx) / max(rx, 0.1)
                    dy = (y - cy) / max(ry, 0.1)
                    if dx * dx + dy * dy <= 1.0:
                        self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared Craftsmanship Helpers (Pumpkins, Hay Bales, Awnings, Crates)
# ---------------------------------------------------------------------------
def draw_pumpkin(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    body_ramp: list[tuple[int, int, int, int]],
    stem_col: tuple[int, int, int, int],
    stem_hi: tuple[int, int, int, int],
) -> None:
    """Sculpted ribbed 3/4 harvest pumpkin with soft dark-ramp outline & top-left highlight."""
    # Outer dark outline lobe
    c.ellipse(cx, cy, rx + 0.4, ry + 0.4, body_ramp[1])
    # Side lobes
    c.ellipse(cx - rx * 0.45, cy, rx * 0.62, ry * 0.92, body_ramp[3])
    c.ellipse(cx + rx * 0.45, cy, rx * 0.62, ry * 0.92, body_ramp[2])
    # Top-left lit side lobe
    c.ellipse(cx - rx * 0.42, cy - ry * 0.15, rx * 0.48, ry * 0.68, body_ramp[5])
    # Rib creases separating center lobe
    rib_l = max(cx - max(2, rx // 2), cx - rx + 1)
    rib_r = min(cx + max(2, rx // 2), cx + rx - 1)
    c.vline(rib_l, cy - ry + 2, cy + ry - 1, body_ramp[2])
    c.vline(rib_r, cy - ry + 2, cy + ry - 1, body_ramp[1])
    # Prominent center lobe
    c.ellipse(cx, cy, max(1.5, rx * 0.46), ry * 0.96, body_ramp[4])
    c.ellipse(cx - 0.5, cy - ry * 0.22, max(1.0, rx * 0.32), max(1.0, ry * 0.56), body_ramp[5])
    if len(body_ramp) > 6 and rx >= 4:
        c.px(cx - 1, cy - ry + 2, body_ramp[6])
        c.px(cx - max(2, rx // 2) - 1, cy - ry + 3, body_ramp[6])
    # Bottom shadow curve
    c.hline(cx - rx + 2, cx + rx - 2, cy + ry, body_ramp[1])
    # Stem socket & curled woody vine stem
    c.px(cx, cy - ry + 1, body_ramp[2])
    c.vline(cx, cy - ry - 1, cy - ry, stem_col)
    c.px(cx - 1, cy - ry - 1, stem_hi)
    if rx >= 5:
        c.px(cx + 1, cy - ry - 2, stem_hi)


def draw_hay_bale(c: Canvas, x0: int, y0: int, x1: int, y1: int, top_h: int = 5) -> None:
    """3/4 rectangular twine-bound golden straw bale with wispy edges."""
    stw = R["straw"]
    yel = R["yellow"]
    wod = R["wood"]
    cha = R["cha"]

    # Soft outline with organic straw notches
    c.rect(x0, y0, x1, y1, stw[1])
    # Top 3/4 sunlit plane (y0+1 .. y0+top_h)
    c.rect(x0 + 1, y0 + 1, x1 - 1, y0 + top_h, yel[4])
    c.hline(x0 + 1, x1 - 1, y0 + 1, stw[4])
    c.hline(x0 + 1, x1 - 1, y0 + top_h, yel[5])  # crisp front lip highlight
    # Straw fiber texture on top plane
    for ty in range(y0 + 2, y0 + top_h):
        for tx in range(x0 + 2, x1 - 1, 3):
            c.px(tx + (ty % 2), ty, stw[3] if (tx + ty) % 2 == 0 else yel[5])

    # Front elevation (y0+top_h+1 .. y1-1)
    c.rect(x0 + 1, y0 + top_h + 1, x1 - 1, y1 - 1, yel[3])
    c.hline(x0 + 1, x1 - 1, y0 + top_h + 1, stw[2])
    c.hline(x0 + 1, x1 - 1, y1 - 1, stw[1])
    for fy in range(y0 + top_h + 2, y1 - 1):
        for fx in range(x0 + 2, x1 - 1, 2):
            if (fx + fy * 3) % 4 == 0:
                c.px(fx, fy, stw[2])
            elif (fx + fy) % 5 == 0:
                c.px(fx, fy, yel[4])

    # Two hemp twine binding straps wrapping top & front
    w = x1 - x0
    t1 = x0 + max(3, w // 4)
    t2 = x1 - max(3, w // 4)
    for tx in (t1, t2):
        c.vline(tx, y0 + 1, y0 + top_h, cha[4])
        c.vline(tx, y0 + top_h + 1, y1 - 1, wod[2])
        c.px(tx + 1, y0 + top_h, cha[6])

    # Wispy protruding straw tufts on corners
    c.px(x0 - 1, y0 + 2, yel[4])
    c.px(x1 + 1, y0 + 3, stw[3])
    c.px(x0 - 1, y1 - 2, stw[2])
    c.px(x1 + 1, y1 - 1, stw[2])


def draw_striped_awning(
    c: Canvas,
    x_top0: int,
    x_top1: int,
    x_bot0: int,
    x_bot1: int,
    y_top: int,
    y_eave: int,
    stripe_a: list[tuple[int, int, int, int]],  # [outline, dark, mid, lit, hi]
    stripe_b: list[tuple[int, int, int, int]],
    num_stripes: int = 9,
    valance_style: str = "scallop",
) -> None:
    """Render a sloped 3/4 trapezoidal striped market awning with eave valance."""
    h_slope = max(1, y_eave - y_top)
    for y in range(y_top, y_eave + 1):
        t = (y - y_top) / h_slope
        lx = int(round(x_top0 + (x_bot0 - x_top0) * t))
        rx = int(round(x_top1 + (x_bot1 - x_top1) * t))
        span = max(1, rx - lx + 1)
        for x in range(lx, rx + 1):
            u = (x - lx) / span
            s_idx = min(num_stripes - 1, int(u * num_stripes))
            pal = stripe_a if (s_idx % 2 == 0) else stripe_b
            if x == lx or x == rx or y == y_top:
                col = pal[0]
            elif y == y_top + 1:
                col = pal[2]
            elif y == y_eave:
                col = pal[4]  # sunlit front fold crease
            elif t < 0.42:
                col = pal[3] + () if u < 0.65 else pal[2]
            elif t < 0.80:
                col = pal[4] if u < 0.55 else pal[3]
            else:
                col = pal[3]
            # Subtle seam line between stripes
            prev_idx = min(num_stripes - 1, int(max(0.0, (x - 1 - lx) / span) * num_stripes))
            if x > lx and prev_idx != s_idx and y not in (y_top, y_eave):
                col = pal[1]
            c.px(x, y, col)

    # Front hanging valance flap (y_eave+1 .. y_eave+4)
    span_bot = max(1, x_bot1 - x_bot0 + 1)
    for x in range(x_bot0, x_bot1 + 1):
        u = (x - x_bot0) / span_bot
        s_idx = min(num_stripes - 1, int(u * num_stripes))
        pal = stripe_a if (s_idx % 2 == 0) else stripe_b
        # Local coordinate within this stripe [0..1]
        s_u0 = s_idx / num_stripes
        s_u1 = (s_idx + 1) / num_stripes
        local_u = (u - s_u0) / max(0.01, s_u1 - s_u0)
        dist_center = abs(local_u - 0.5) * 2.0  # 0 at center, 1 at stripe edge

        if valance_style == "pennon":
            drop = 4 if dist_center < 0.28 else (3 if dist_center < 0.62 else 2)
        else:
            drop = 3 if dist_center < 0.55 else 2

        for dy in range(1, drop + 1):
            vy = y_eave + dy
            if x in (x_bot0, x_bot1) or dy == drop:
                c.px(x, vy, pal[0] if dy == drop else pal[1])
            elif dy == 1:
                c.px(x, vy, pal[2])
            else:
                c.px(x, vy, pal[3])


# ---------------------------------------------------------------------------
# 1. fm-w01-mkt-stall-a (4x3 = 64x48, Class A)
# Cheerful red-and-white awning farmers market stall stocked with fresh
# vegetables and price slate.
# ---------------------------------------------------------------------------
def make_mkt_stall_a() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    red = R["red"]
    wht = R["white"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    kur = R["kuro"]
    cre = R["cream"]
    stw = R["straw"]
    rft = R["rooftile"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.shadow_under(6, 61, 44, 46, asp[0])
    c.shadow_under(3, 62, 45, 47, asp[1])

    # Main stall timber frame posts (x=6..9 and x=54..57, y=15..44)
    for px0 in (6, 54):
        c.rect(px0, 15, px0 + 3, 44, wod[1])
        c.vline(px0 + 1, 16, 43, ced[4])
        c.vline(px0 + 2, 16, 43, ced[3])
    # Dark interior recess behind produce & upper backboard shelf (x=10..53, y=16..24)
    c.rect(10, 16, 53, 24, dkw[1])
    c.hline(10, 53, 19, wod[2])  # rear timber rail
    c.hline(10, 53, 20, ced[3])
    # Hanging garlic braids & herb bundles under the awning eave!
    for gx in (14, 24):
        c.vline(gx, 17, 21, stw[3])
        c.px(gx - 1, 19, cre[5])
        c.px(gx + 1, 20, cre[4])
        c.px(gx, 21, cre[6])
    for hx in (40, 48):
        c.vline(hx, 17, 18, cha[4])
        c.rect(hx - 1, 19, hx + 1, 21, fol[3])
        c.px(hx - 1, 19, grn[4])

    # Top ridge timber beam & brass finials (x=6..57, y=2..4)
    c.rect(7, 2, 56, 4, wod[1])
    c.hline(8, 55, 3, ced[5])
    for fx in (6, 57):
        c.rect(fx, 1, fx + 1 if fx == 6 else fx, 4, cha[3])
        c.px(fx, 2, cha[6])

    # Sloped 3/4 Red-and-White striped canvas awning (y=4..15 + scalloped valance y=16..18)
    stripe_red = [red[0], red[1], red[2], red[3], red[4]]
    stripe_wht = [wht[1], wht[2], wht[4], wht[5], wht[6]]
    draw_striped_awning(c, 7, 56, 3, 60, 4, 15, stripe_red, stripe_wht, num_stripes=9, valance_style="scallop")

    # Slanted 3/4 wooden produce counter top (x=5..58, y=22..33 -> 12px deep 3/4 plane)
    c.rect(5, 22, 58, 34, wod[1])
    c.rect(6, 23, 57, 32, ced[3])
    c.hline(6, 57, 33, ced[5])  # front counter lip catching sun
    c.hline(6, 57, 34, wod[1])

    # 4 Tilted Wooden Veggie Crates brimming with colorful farm produce (y=22..32)
    crate_spans = [(7, 18), (20, 31), (32, 43), (45, 56)]
    for cx0, cx1 in crate_spans:
        c.frame(cx0, 23, cx1, 32, wod[2])
        c.rect(cx0 + 1, 24, cx1 - 1, 31, dkw[2])
        c.hline(cx0, cx1, 32, ced[4])

    # Crate 1 (x=7..18): Plump layered emerald cabbages & curly lettuce
    for bx, by in [(10, 26), (15, 26), (10, 29), (15, 29), (12, 28)]:
        c.ellipse(bx, by, 2.4, 2.0, fol[2])
        c.ellipse(bx - 0.4, by - 0.4, 1.6, 1.3, grn[3])
        c.px(bx - 1, by - 1, grn[5])
        c.px(bx + 1, by, fol[5])

    # Crate 2 (x=20..31): Bright orange carrots with green feathery tops + red radishes
    for cy_row in (26, 29):
        for cx_c in range(22, 28, 2):
            c.px(cx_c, cy_row - 1, grn[4])
            c.px(cx_c, cy_row, aka[5])
            c.px(cx_c + 1, cy_row + 1, org[3])
    # Bunch of red-and-white radishes on right side of crate 2
    for rx_r, ry_r in [(29, 26), (28, 28), (30, 29)]:
        c.px(rx_r, ry_r - 1, grn[3])
        c.px(rx_r, ry_r, red[4])
        c.px(rx_r, ry_r + 1, wht[6])

    # Crate 3 (x=32..43): Glossy crimson tomatoes & sunny yellow bell peppers
    for tx, ty in [(34, 26), (37, 25), (35, 29), (38, 29)]:
        c.ellipse(tx, ty, 1.6, 1.5, red[2])
        c.px(tx, ty, red[3])
        c.px(tx - 1, ty - 1, red[5])
        c.px(tx, ty - 1, grn[3])
    for px_p, py_p in [(40, 26), (41, 29), (39, 30)]:
        c.rect(px_p - 1, py_p - 1, px_p, py_p, yel[3])
        c.px(px_p - 1, py_p - 1, yel[5])
        c.px(px_p, py_p - 2, grn[3])

    # Crate 4 (x=45..56): Deep-purple eggplants & white-purple turnips
    for ex, ey in [(47, 26), (50, 26), (48, 29)]:
        c.ellipse(ex, ey, 1.5, 2.0, rft[1])
        c.px(ex - 1, ey, rft[3])
        c.px(ex - 1, ey - 1, rft[5])
        c.px(ex, ey - 2, grn[3])
    for ux, uy in [(53, 26), (54, 29), (51, 30)]:
        c.ellipse(ux, uy, 1.5, 1.4, wht[5])
        c.px(ux, uy - 1, rft[3])
        c.px(ux - 1, uy - 1, wht[6])

    # Front counter vertical timber apron (x=6..57, y=35..44)
    c.rect(6, 35, 57, 44, wod[1])
    c.rect(7, 35, 56, 43, flw[2])
    for vx in range(10, 56, 4):
        c.vline(vx, 35, 43, wod[2])
        c.vline(vx + 1, 35, 43, flw[3])
    c.hline(7, 56, 35, wod[1])  # shadow under counter lip
    c.hline(7, 56, 43, flw[1])  # bottom trim rail

    # Hanging Chalkboard Price Slate mounted on front apron (x=23..40, y=35..43)
    c.rect(23, 35, 40, 43, cha[2])
    c.frame(23, 35, 40, 43, cha[5])
    c.hline(23, 40, 43, cha[2])
    c.rect(25, 37, 38, 41, kur[1])
    # Tiny veggie icon + chalk price marks on slate
    c.px(26, 38, aka[5])
    c.px(27, 38, grn[4])
    c.hline(29, 33, 38, cre[6])
    c.hline(35, 37, 38, yel[5])
    c.px(26, 40, red[4])
    c.hline(29, 34, 40, cre[5])
    c.hline(36, 37, 40, yel[4])

    # Overflowing Wicker Potato/Pumpkin Basket & Burlap Sack at front-left & front-right!
    # Left wicker basket of golden potatoes (x=1..11, y=37..45)
    c.ellipse(6, 41, 5.0, 3.8, wod[1])
    c.ellipse(6, 40, 4.2, 2.4, cha[5])
    for px_pot, py_pot in [(4, 39), (6, 38), (8, 39), (5, 40), (7, 40)]:
        c.px(px_pot, py_pot, yel[4])
        c.px(px_pot + 1, py_pot, cha[6])
    c.rect(3, 41, 9, 44, stw[2])
    for wx in range(3, 10, 2):
        c.px(wx, 42, cha[5])
        c.px(wx + 1, 43, cha[4])
    c.hline(3, 9, 41, cha[6])

    # Right mini harvest pumpkin & cabbage box breaking right post corner (x=52..61, y=37..45)
    draw_pumpkin(c, 57, 41, 4, 3, aka, grn[2], grn[4])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w01-mkt-stall-b (4x3 = 64x48, Class A)
# Green-and-cream striped market booth displaying apples, berries, pies,
# and honey jars.
# ---------------------------------------------------------------------------
def make_mkt_stall_b() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    grn = R["green"]
    fol = R["foliage"]
    cre = R["cream"]
    yel = R["yellow"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    wht = R["white"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    stw = R["straw"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(5, 61, 44, 46, asp[0])
    c.shadow_under(3, 62, 45, 47, asp[1])

    # Warm honey-oak booth posts (x=6..9 and x=54..57, y=15..44)
    for px0 in (6, 54):
        c.rect(px0, 15, px0 + 3, 44, wod[1])
        c.vline(px0 + 1, 16, 43, cha[6])
        c.vline(px0 + 2, 16, 43, cha[4])

    # Back interior & upper honey shelf (x=10..53, y=16..25)
    c.rect(10, 16, 53, 25, dkw[1])
    c.rect(10, 21, 53, 24, flw[3])
    c.hline(10, 53, 21, ced[5])

    # Glowing Amber Honey Jars with white cloth bonnets + mini beehive on upper shelf (y=17..22)
    for jx in (14, 19, 24, 42, 47):
        c.rect(jx, 18, jx + 2, 21, cha[5])
        c.px(jx, 19, yel[5])      # sunlit amber honey glow
        c.px(jx + 2, 20, cha[3])  # shaded amber side
        c.hline(jx, jx + 2, 17, wht[6])  # white cloth jar lid
        c.px(jx + 1, 18, red[3])  # red twine bow
    # Mini pastel cream beehive box on upper shelf center-right (x=31..38, y=16..22)
    c.rect(31, 16, 38, 22, wod[2])
    c.rect(32, 17, 37, 21, yel[5])
    c.hline(31, 38, 16, cre[6])
    c.hline(32, 37, 19, cha[4])
    c.hline(34, 35, 21, dkw[0])  # tiny bee slot

    # Sloped 3/4 Green-and-Cream striped awning (y=4..15)
    stripe_grn = [fol[0], fol[1], fol[3], grn[3], grn[4]]
    stripe_cre = [cre[1], cre[2], cre[4], cre[5], yel[5]]
    draw_striped_awning(c, 7, 56, 3, 60, 4, 15, stripe_grn, stripe_cre, num_stripes=9, valance_style="scallop")

    # Ornate Center Honeycomb Gable Crest Sign atop the awning ridge (x=24..39, y=1..6)
    c.rect(8, 3, 55, 4, wod[2])
    c.ellipse(31.5, 4.0, 7.5, 3.2, wod[1])
    c.ellipse(31.5, 4.0, 6.4, 2.3, cha[5])
    c.hline(27, 36, 3, yel[5])
    # Tiny hex honeycomb motif & bee dot on crest
    for hx in (29, 31, 33):
        c.px(hx, 4, cha[3])
        c.px(hx + 1, 4, yel[5])

    # Main 3/4 Slanted Orchard & Bakery Display Counter (x=5..58, y=24..34)
    c.rect(5, 24, 58, 34, wod[1])
    c.rect(6, 25, 57, 32, ced[4])
    c.hline(6, 57, 33, ced[6])
    c.hline(6, 57, 34, wod[1])

    # Left Display (x=8..22): Wicker basket overflowing with glossy red & green apples
    c.rect(8, 25, 21, 31, wod[2])
    c.rect(9, 26, 20, 30, stw[2])
    c.hline(8, 21, 31, cha[5])
    apple_pts = [
        (10, 26, red), (13, 25, red), (16, 26, grn), (19, 26, red),
        (11, 29, grn), (14, 28, red), (17, 29, red), (19, 29, grn),
    ]
    for ax, ay, aramp in apple_pts:
        c.rect(ax, ay, ax + 1, ay + 1, aramp[3])
        c.px(ax, ay, aramp[5])
        c.px(ax + 1, ay + 1, aramp[2])

    # Center Display (x=23..38): 4 Berry Punnets (ruby strawberries & deep blueberries)
    punnets = [(24, 25, True), (31, 25, False), (24, 29, False), (31, 29, True)]
    for bx, by, is_straw in punnets:
        c.rect(bx, by, bx + 5, by + 2, ced[5])
        for dx in range(bx + 1, bx + 5):
            if is_straw:
                c.px(dx, by, red[4] if dx % 2 == 0 else red[3])
                c.px(dx, by + 1, red[2] if dx % 2 == 1 else grn[4])
            else:
                c.px(dx, by, blu[3] if dx % 2 == 0 else nav[3])
                c.px(dx, by + 1, nav[1] if dx % 2 == 1 else blu[4])

    # Right Display (x=40..56): Red-white gingham cloth holding 2 golden lattice fruit pies!
    c.rect(40, 25, 56, 31, wht[5])
    for gy in range(25, 32):
        for gx in range(40, 57):
            if (gx + gy) % 2 == 0:
                c.px(gx, gy, red[4])
    # Two round lattice-crust berry/apple pies on tin plates
    for px_pie in (44, 52):
        c.ellipse(px_pie, 28, 3.2, 2.4, stl[4])
        c.ellipse(px_pie, 28, 2.5, 1.8, cha[5])
        c.px(px_pie - 1, 28, red[3])
        c.px(px_pie + 1, 28, red[2])
        c.px(px_pie, 27, cha[7])
        c.px(px_pie, 28, aka[6])

    # Front Country Cream Wainscoting Counter Skirt (x=6..57, y=35..44)
    c.rect(6, 35, 57, 44, wod[1])
    c.rect(7, 35, 56, 43, flw[3])
    for panel_x in (11, 25, 39):
        c.rect(panel_x, 36, panel_x + 11, 42, cre[4])
        c.hline(panel_x, panel_x + 11, 36, cre[2])
        c.hline(panel_x + 1, panel_x + 10, 41, cre[6])
        c.rect(panel_x + 1, 37, panel_x + 10, 40, cre[5])
    # Decorative honey-jar & apple emblem painted on middle panel (x=27..34)
    c.rect(29, 38, 31, 40, cha[5])
    c.px(29, 38, yel[5])
    c.rect(33, 38, 34, 40, red[3])
    c.px(33, 38, red[5])

    # Rustic Oak Apple Barrel with Iron Hoops standing at front-left (x=1..10, y=34..45)
    c.ellipse(5.5, 39.5, 4.6, 5.2, wod[1])
    c.rect(2, 36, 9, 43, flw[2])
    c.vline(3, 36, 43, flw[4])
    c.vline(5, 36, 43, flw[3])
    c.vline(7, 36, 43, wod[3])
    # Steel barrel hoops
    c.hline(2, 9, 37, stl[3])
    c.px(3, 37, stl[5])
    c.hline(2, 9, 42, stl[2])
    c.px(3, 42, stl[4])
    # Top 3/4 rim of barrel heaped with shiny red apples
    c.ellipse(5.5, 35.5, 4.2, 2.0, ced[5])
    c.ellipse(5.5, 35.5, 3.2, 1.3, dkw[1])
    for ax, ay in [(4, 35), (6, 34), (7, 35), (5, 36)]:
        c.px(ax, ay, red[4])
        c.px(ax - 1, ay, red[5])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w01-mkt-stall-c (4x3 = 64x48, Class A)
# Blue-and-white awning artisan booth filled with golden cheese wheels
# and rustic loaves.
# ---------------------------------------------------------------------------
def make_mkt_stall_c() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    blu = R["blue"]
    nav = R["navy"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    stn = R["stone"]
    ibu = R["ibushi"]
    stw = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(5, 62, 44, 46, asp[0])
    c.shadow_under(3, 62, 45, 47, asp[1])

    # Dark-oak timber side posts with side latticework (x=5..9 and x=54..58, y=15..44)
    for px0 in (5, 54):
        c.rect(px0, 15, px0 + 3, 44, dkw[1])
        c.vline(px0 + 1, 16, 43, wod[5])
        c.vline(px0 + 2, 16, 43, wod[3])

    # Back baker's wall & upright baguette wicker basket (x=9..53, y=16..24)
    c.rect(9, 16, 53, 24, dkw[1])
    c.hline(9, 53, 20, wod[3])
    # Tall wicker basket on back-right packed with diagonal golden baguettes (x=42..51, y=16..24)
    c.rect(43, 20, 51, 24, stw[2])
    c.hline(43, 51, 21, cha[5])
    for bx in (44, 47, 50):
        c.line(bx, 20, bx - 1, 16, cha[6])
        c.px(bx - 1, 17, yel[5])
        c.px(bx, 19, cha[4])
    # Hanging golden pretzel / bread wreath emblem on back-left (x=15..20, y=17..21)
    c.frame(15, 17, 19, 20, cha[5])
    c.px(16, 17, cha[7])
    c.px(17, 19, cha[4])

    # Framed Mansard Timber Crown + Royal Blue & White Striped Awning (y=2..18)
    c.rect(6, 2, 57, 4, dkw[1])
    c.hline(7, 56, 3, wod[5])
    # Brass corner brackets on awning header
    for bx in (7, 55):
        c.rect(bx, 2, bx + 1, 3, cha[6])
    stripe_blu = [nav[0], nav[2], blu[2], blu[3], blu[4]]
    stripe_wht = [cwh[0], cwh[2], cwh[4], wht[5], wht[6]]
    draw_striped_awning(c, 7, 56, 3, 60, 4, 15, stripe_blu, stripe_wht, num_stripes=9, valance_style="pennon")

    # Wide 3/4 Butcher-Block & Slate Countertop (x=5..58, y=23..34)
    c.rect(5, 23, 58, 34, dkw[1])
    c.rect(6, 24, 57, 32, ced[5])
    c.hline(6, 57, 33, ced[6])
    c.hline(6, 57, 34, dkw[1])

    # Left Counter Section: Dark Slate Fromagerie Board (x=7..31, y=25..31) with Cheese Wheels!
    c.rect(7, 25, 31, 31, ibu[1])
    c.hline(7, 31, 25, ibu[3])
    # Big Golden Waxed Gouda/Gruyere Wheel with cut wedge (x=9..19, y=24..30)
    c.ellipse(14, 28, 4.8, 2.8, cha[3])
    c.ellipse(14, 26.5, 4.6, 2.2, yel[4])
    c.ellipse(13.5, 26.2, 3.4, 1.4, yel[5])
    # Cut-out wedge notch showing creamy Swiss interior
    c.rect(15, 27, 18, 29, cre[6])
    c.px(16, 28, cha[4])  # cheese eye hole
    c.px(14, 27, dkw[2])
    # Red-wax Edam Cheese Round & Golden Cheese Wedges (x=21..30, y=24..31)
    c.ellipse(24, 27, 3.0, 2.2, red[2])
    c.ellipse(23.7, 26.3, 2.2, 1.4, red[4])
    c.px(23, 26, red[5])
    # Sliced golden wedge in front
    c.rect(26, 28, 30, 30, yel[4])
    c.hline(26, 30, 28, yel[5])
    c.px(28, 29, cha[4])

    # Right Counter Section: Kinari Linen Cloth (x=33..56, y=25..31) with Rustic Breads!
    c.rect(33, 25, 56, 31, kin[4])
    c.hline(33, 56, 31, kin[2])
    # Two plump flour-scored sourdough country boules
    for lx, ly in [(37, 27), (44, 28)]:
        c.ellipse(lx, ly, 3.2, 2.3, cha[3])
        c.ellipse(lx - 0.3, ly - 0.5, 2.4, 1.6, cha[5])
        c.line(lx - 1, ly - 1, lx + 1, ly, cre[6])  # flour-dusted baker's score slash
    # Crusty baguettes & golden croissants on right (x=48..55)
    c.line(48, 26, 55, 28, cha[5])
    c.line(48, 25, 55, 27, cha[6])
    c.px(50, 26, cre[6])
    c.px(53, 27, cre[6])
    c.line(48, 30, 54, 30, aka[5])
    c.hline(49, 53, 29, aka[6])

    # Front Counter Elevation: Rustic Timber Panels above River-Stone Plinth (x=6..57, y=35..44)
    c.rect(6, 35, 57, 44, dkw[1])
    # Upper dark-oak fluted counter front (y=35..39)
    c.rect(7, 35, 56, 39, wod[3])
    for vx in range(9, 55, 5):
        c.rect(vx, 36, vx + 3, 38, ced[3])
        c.hline(vx, vx + 3, 36, ced[4])
    # Lower river-stone masonry base plinth (y=40..43)
    c.rect(7, 40, 56, 43, stn[2])
    c.hline(7, 56, 40, stn[4])
    for sx in range(11, 54, 6):
        c.vline(sx, 40, 43, stn[1])
        c.px(sx + 2, 41, stn[5])

    # Leaning Tied Cream Wheat-Flour Sack at front-right corner (x=51..61, y=35..45)
    c.ellipse(56, 41, 4.6, 3.8, cre[1])
    c.ellipse(56, 40.5, 3.8, 3.0, cre[4])
    c.ellipse(55.2, 39.8, 2.6, 2.0, cre[6])
    # Tied sack neck & red twine + blue wheat stencil mark
    c.rect(55, 35, 57, 36, cre[5])
    c.hline(54, 58, 35, cre[6])
    c.hline(55, 57, 37, red[3])
    c.px(56, 40, blu[3])
    c.px(55, 41, blu[3])
    c.px(57, 41, blu[3])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w01-mkt-sign (3x3 = 48x48, Class A)
# Shingle-roofed village notice board pinned with harvest festival posters
# and market hours.
# ---------------------------------------------------------------------------
def make_mkt_sign() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    rft = R["rooftile"]
    stn = R["stone"]
    cre = R["cream"]
    yel = R["yellow"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    pnk = R["pink"]
    grn = R["green"]
    fol = R["foliage"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadows under twin stone post footings
    c.shadow_ellipse(10, 44.5, 5.5, 2.2, asp[0])
    c.shadow_ellipse(39, 44.5, 5.5, 2.2, asp[0])
    c.shadow_under(11, 39, 44, 45, asp[1])

    # Heavy Square Timber Posts (x=7..11 and x=36..40, y=14..43)
    for px0 in (7, 36):
        c.rect(px0, 14, px0 + 4, 40, dkw[1])
        c.vline(px0 + 1, 15, 39, ced[4])
        c.vline(px0 + 2, 15, 39, flw[3])
        c.vline(px0 + 3, 15, 39, wod[2])
        # Diagonal knee brace under roof eave
        if px0 == 7:
            c.line(12, 18, 15, 15, wod[3])
            c.line(12, 19, 16, 15, dkw[2])
        else:
            c.line(35, 18, 32, 15, wod[3])
            c.line(35, 19, 31, 15, dkw[2])
        # Cut-stone pedestal collar footing (y=39..44)
        c.rect(px0 - 1, 39, px0 + 5, 44, stn[0])
        c.rect(px0, 40, px0 + 4, 43, stn[3])
        c.hline(px0, px0 + 4, 39, stn[5])
        c.vline(px0, 40, 43, stn[4])
        c.px(px0 + 3, 42, mos[3])

    # Tiny wildflower & grass tufts around post bases
    for gx, fc in [(5, yel[5]), (13, red[4]), (34, pnk[4]), (42, yel[4])]:
        c.px(gx, 43, fol[3])
        c.px(gx + 1, 44, grn[3])
        c.px(gx, 42, fc)

    # Framed Cork Notice Board Cabinet (x=11..36, y=15..36)
    c.rect(11, 15, 36, 36, dkw[1])
    c.frame(12, 16, 35, 35, ced[4])
    c.hline(12, 35, 16, wod[2])  # eave shadow
    # Warm corkboard interior (x=13..34, y=17..33)
    c.rect(13, 17, 34, 33, cha[3])
    for cy in range(18, 33, 3):
        for cx in range(14, 34, 4):
            c.px(cx + (cy % 2), cy, cha[4])

    # Poster 1 (Left, x=14..22, y=18..29): Cream Harvest Festival Poster with pumpkin icon!
    c.rect(15, 19, 23, 30, cha[2])  # paper drop shadow
    c.rect(14, 18, 22, 29, cre[6])
    c.hline(15, 21, 19, red[3])     # festive red title bar
    c.px(18, 18, red[4])            # red thumbtack
    # Mini pixel pumpkin illustration on poster
    c.rect(17, 22, 19, 24, aka[5])
    c.px(17, 22, aka[6])
    c.px(18, 21, grn[3])
    # Text lines
    c.hline(15, 21, 26, stn[2])
    c.hline(15, 19, 28, stn[3])

    # Poster 2 (Top-Right, x=24..33, y=18..25): Market Hours Yellow Schedule
    c.rect(25, 19, 33, 26, cha[2])
    c.rect(24, 18, 32, 25, yel[5])
    c.hline(25, 31, 19, blu[3])     # blue header
    c.px(28, 18, blu[4])            # blue tack
    for ty in (21, 23):
        c.px(25, ty, red[3])
        c.hline(27, 31, ty, stn[2])

    # Poster 3 (Bottom-Right, x=25..33, y=27..32): Pastel Pink Community Note
    c.rect(25, 27, 33, 32, pnk[5])
    c.px(29, 27, grn[4])            # green tack
    c.hline(26, 31, 29, pnk[2])
    c.hline(26, 30, 31, pnk[3])

    # Protruding 3/4 Timber Ledge Tray at bottom of board (x=9..38, y=34..37)
    c.rect(9, 34, 38, 37, dkw[1])
    c.hline(10, 37, 35, ced[6])     # sunlit 3/4 top shelf surface
    c.hline(10, 37, 36, flw[3])
    # Cute mini harvest gourd perched on left ledge corner (x=10..13, y=32..35)
    c.rect(10, 33, 12, 34, aka[5])
    c.px(10, 33, aka[6])
    c.px(11, 32, grn[3])

    # 3/4 Gabled Cedar-Shingle Roof Overhang (x=3..44, y=2..15 -> ~30% top plane!)
    # Ridge cap beam (x=5..42, y=2..4)
    c.rect(5, 2, 42, 4, dkw[1])
    c.hline(6, 41, 3, ced[6])
    c.hline(6, 41, 4, ced[4])
    # Sloped 3/4 Shingle Courses (3 overlapping courses from y=5..14)
    for y in range(5, 15):
        inset = max(0, (13 - y) // 3)
        lx, rx = 3 + inset, 44 - inset
        c.px(lx, y, dkw[1])
        c.px(rx, y, dkw[1])
        course = (y - 5) // 3
        shingle_off = (course % 2) * 3
        for x in range(lx + 1, rx):
            is_seam = ((x + shingle_off) % 5 == 0)
            if y in (7, 10, 13):  # bottom scalloped lip of shingle row
                col = dkw[2] if is_seam else rft[2]
            elif is_seam:
                col = rft[1]
            elif y < 8:
                col = rft[4] if x < 28 else rft[3]
            elif y < 11:
                col = rft[5] if x < 26 else rft[4]
            else:
                col = rft[4] if x < 24 else rft[3]
            c.px(x, y, col)
    # Scalloped shingle teeth along front eave (y=14..15)
    for x in range(4, 44):
        if x % 5 == 0:
            c.px(x, 14, dkw[1])
        else:
            c.px(x, 14, rft[4])
            c.px(x, 15, dkw[1])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w01-mkt-bunt (4x1 = 64x16, Class A, hang=true)
# Festive overhead bunting rope strung with pastel triangle flags.
# Mounts cleanly overhead or along building facades/archways.
# ---------------------------------------------------------------------------
def make_mkt_bunt() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    stw = R["straw"]
    wod = R["wood"]
    cha = R["cha"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    grn = R["green"]
    tel = R["teal"]
    blu = R["blue"]
    aka = R["aka"]
    cre = R["cream"]
    wht = R["white"]

    def rope_y(x: int) -> int:
        # Smooth catenary sag from y=1 at mounts (x=0,63) to y=5 at center (x=31..32)
        u = (x - 31.5) / 31.5
        return int(round(5.2 - 3.8 * (u * u)))

    # 9 Festive Pastel & Harvest Pennant Flags hanging along the catenary rope
    # Each tuple: (center_x, palette_ramp [outline, dark, mid, hi], dot_col)
    flags = [
        (6, [red[1], red[2], red[4], red[5]], wht[6]),
        (12, [yel[1], yel[2], yel[4], yel[5]], cha[6]),
        (19, [tel[1], tel[2], tel[4], tel[5]], wht[6]),
        (25, [pnk[1], pnk[2], pnk[4], pnk[5]], cre[6]),
        (32, [blu[1], blu[2], blu[4], blu[5]], wht[6]),
        (38, [aka[2], aka[4], aka[6], aka[7]], yel[5]),
        (45, [grn[1], grn[2], grn[4], grn[5]], yel[5]),
        (51, [cre[1], cre[2], cre[5], cre[6]], red[4]),
        (57, [yel[1], cha[4], cha[6], cha[7]], wht[6]),
    ]

    for fcx, fp, dot_c in flags:
        ry_top = rope_y(fcx) + 1
        flag_h = 9
        for dy in range(flag_h):
            y = ry_top + dy
            if y >= 16:
                break
            # Taper half-width from 2.6px at top down to 0px sharp tip
            hw = int(round(2.6 * (1.0 - dy / (flag_h - 0.5))))
            x0, x1 = fcx - hw, fcx + hw
            for x in range(x0, x1 + 1):
                if dy == flag_h - 1 or x == x0 or x == x1:
                    col = fp[0] if x == x1 or dy == flag_h - 1 else fp[1]
                elif dy == 0:
                    col = fp[2]
                elif x < fcx:
                    col = fp[3]  # top-left daylight catch
                else:
                    col = fp[2]
                c.px(x, y, col)
        # Cute stitched festive dot motif in center of pennant
        if ry_top + 2 < 15:
            c.px(fcx, ry_top + 2, dot_c)

    # Braided Hemp Rope drawn cleanly across top of flags (x=0..63)
    for x in range(0, 64):
        ry = rope_y(x)
        c.px(x, ry, stw[4] if x % 2 == 0 else cha[6])
        c.px(x, ry + 1, wod[2])

    # Ribbon bows tied at intervals along the rope
    for bx, bcol in [(15, red[4]), (28, yel[5]), (35, pnk[4]), (48, blu[4])]:
        by = rope_y(bx)
        c.px(bx - 1, by, bcol)
        c.px(bx + 1, by, bcol)
        c.px(bx, by, wht[6])
        c.px(bx - 1, by + 2, bcol)
        c.px(bx + 1, by + 2, bcol)

    # Turned Wood & Brass Wall/Post Mounting Rosettes at both ends (x=0..2 and x=61..63)
    for mx0 in (0, 61):
        c.rect(mx0, 1, mx0 + 2, 4, wod[1])
        c.px(mx0 + 1, 2, cha[6])
        c.px(mx0 + 1, 3, cha[4])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w01-mkt-stage (4x2 = 64x32, Class A)
# Low timber village festival stage decorated with pumpkins, hay bales,
# and garlands.
# ---------------------------------------------------------------------------
def make_mkt_stage() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    red = R["red"]
    cre = R["cream"]
    fol = R["foliage"]
    grn = R["green"]
    mpl = R["maple"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(4, 61, 28, 30, asp[0])
    c.shadow_under(24, 40, 30, 31, asp[1])

    # Stage Main 3/4 Plank Deck (x=6..57, y=4..18 -> 15px visible top plane!)
    c.rect(6, 4, 57, 19, dkw[1])
    c.rect(7, 5, 56, 17, ced[4])
    # Horizontal timber stage floorboards + staggered plank joints & nail dots
    for py_idx, py in enumerate(range(5, 18, 3)):
        c.hline(7, 56, py, flw[2] if py > 5 else wod[3])
        if py + 1 <= 17:
            c.hline(7, 56, py + 1, ced[5])
        if py + 2 <= 17:
            c.hline(7, 56, py + 2, flw[4])
        offset = (py_idx * 9) % 14
        for jx in range(12 + offset, 54, 14):
            if py + 1 <= 17:
                c.vline(jx, py + 1, min(17, py + 2), wod[2])
                c.px(jx - 1, py + 1, dkw[2])
                c.px(jx + 1, py + 1, ced[6])

    # Festive Woven Harvest Sun-Crest Rug / Emblem in center of stage deck (x=23..40, y=8..15)
    c.ellipse(31.5, 11.5, 8.2, 3.6, red[2])
    c.ellipse(31.5, 11.5, 6.8, 2.7, cre[5])
    c.ellipse(31.5, 11.5, 4.0, 1.6, cha[6])
    c.px(31, 11, yel[5])
    c.px(32, 11, yel[5])

    # Crisp sunlit front timber bullnose nosing along deck edge (y=18)
    c.hline(6, 57, 18, ced[6])
    c.hline(6, 57, 19, dkw[1])

    # Rear-corner Peeled Log Bollard Posts with cut end-grain rings (x=6..9 and x=54..57, y=1..9)
    for bx0 in (6, 54):
        c.rect(bx0, 2, bx0 + 3, 9, dkw[1])
        c.rect(bx0 + 1, 4, bx0 + 2, 8, wod[4])
        c.hline(bx0 + 1, bx0 + 2, 2, ced[6])  # sunlit cut log top
        c.hline(bx0 + 1, bx0 + 2, 3, cha[5])

    # Vertical Half-Log Palisade Front Stage Skirt (x=7..56, y=20..28)
    for lx in range(7, 56, 3):
        c.vline(lx, 20, 28, dkw[1])
        if lx + 1 <= 56:
            c.vline(lx + 1, 20, 27, ced[4])
            c.px(lx + 1, 28, dkw[1])
        if lx + 2 <= 56:
            c.vline(lx + 2, 20, 27, flw[2])
            c.px(lx + 2, 28, dkw[1])
        c.hline(lx + 1, min(56, lx + 2), 20, wod[1])  # under-lip shadow

    # Draped Autumn Leaf & Berry Swag Garlands on Left (x=9..23) & Right (x=40..54) Skirt!
    for gx0, gx1 in [(9, 23), (40, 54)]:
        mid = (gx0 + gx1) // 2
        for x in range(gx0, gx1 + 1):
            u = (x - mid) / ((gx1 - gx0) / 2.0)
            gy = int(round(23.2 - 2.2 * (u * u)))
            c.px(x, gy, fol[2])
            c.px(x, gy + 1, grn[3] if x % 2 == 0 else mpl[4])
            if x % 3 == 0:
                c.px(x, gy, aka[5] if (x // 3) % 2 == 0 else yel[5])
        # Red ribbon bows at garland ends
        for rx in (gx0, gx1):
            c.px(rx, 20, red[4])
            c.px(rx, 21, red[3])

    # Jutting 2-Step Center Timber Staircase (x=25..38, y=20..30)
    # Upper step (y=20..24)
    c.rect(25, 20, 38, 25, dkw[1])
    c.rect(26, 21, 37, 22, ced[5])
    c.hline(26, 37, 23, ced[6])
    c.hline(26, 37, 24, flw[2])
    # Lower protruding step (y=25..29)
    c.rect(24, 25, 39, 30, dkw[1])
    c.rect(25, 26, 38, 27, ced[5])
    c.hline(25, 38, 28, ced[6])
    c.hline(25, 38, 29, flw[2])

    # Left Flanking Harvest Prop Cluster: Golden Hay Bale + Ribbed Pumpkin (x=1..12, y=14..29)
    draw_hay_bale(c, 1, 18, 11, 28, top_h=4)
    draw_pumpkin(c, 6, 16, 3, 3, aka, grn[2], grn[4])

    # Right Flanking Harvest Prop Cluster: Big Orange Pumpkin + Cream Squash (x=52..62, y=18..29)
    draw_pumpkin(c, 57, 23, 4, 4, aka, grn[2], grn[4])
    draw_pumpkin(c, 52, 26, 3, 2, cre, fol[2], grn[4])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w01-mkt-pumpk (3x2 = 48x32, Class A)
# Festive farm display of stacked hay bales, prize pumpkins, sunflowers,
# and cornstalks.
# ---------------------------------------------------------------------------
def make_mkt_pumpk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stw = R["straw"]
    yel = R["yellow"]
    aka = R["aka"]
    cha = R["cha"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    red = R["red"]
    blu = R["blue"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow & scattered golden straw wisps
    c.shadow_under(4, 45, 28, 30, asp[0])
    c.shadow_under(15, 38, 30, 31, asp[1])
    for sx, sy in [(3, 28), (16, 30), (35, 30), (44, 28), (45, 27)]:
        c.px(sx, sy, yel[4])

    # Rear Bundled Cornstalk Sheaves (Left x=7..15 and Right x=32..40, y=1..18)
    for scx in (11, 36):
        for dx, top_y in [(-3, 4), (-2, 2), (-1, 1), (0, 2), (1, 1), (2, 3), (3, 5)]:
            col = stw[4] if dx <= 0 else stw[3]
            c.vline(scx + dx, top_y, 16, col)
            c.px(scx + dx, top_y, yel[5] if dx <= 0 else cha[5])
        # Corn leaves & red binding ribbon
        c.line(scx - 4, 7, scx - 2, 9, mos[4])
        c.line(scx + 4, 8, scx + 2, 10, mos[3])
        c.hline(scx - 2, scx + 2, 10, red[3])
        c.px(scx, 10, red[5])

    # Elevated Rear Hay Bale (x=14..33, y=7..19) & Stepped Left Hay Bale (x=3..18, y=15..27)
    draw_hay_bale(c, 14, 7, 33, 19, top_h=4)
    draw_hay_bale(c, 3, 15, 18, 27, top_h=4)

    # Rustic Wooden Harvest Ribbon Plaque atop Rear Bale (x=18..29, y=3..9)
    c.rect(18, 3, 29, 9, dkw[1])
    c.rect(19, 4, 28, 8, ced[5])
    c.hline(19, 28, 4, ced[6])
    # Tiny golden wheat/star & red banner strip on plaque
    c.hline(20, 27, 5, red[3])
    c.hline(21, 26, 7, wod[2])

    # 4 Bright Golden Sunflowers framing the hay bales!
    def draw_sunflower(sx: int, sy: int) -> None:
        # Stem & green leaves
        c.vline(sx, sy + 2, sy + 6, grn[2])
        c.px(sx - 2, sy + 4, fol[4])
        c.px(sx - 1, sy + 4, grn[4])
        c.px(sx + 1, sy + 5, fol[3])
        # Golden petals ring
        for pdx, pdy in [(-2, 0), (2, 0), (0, -2), (0, 2), (-2, -1), (2, -1), (-1, -2), (1, -2), (-1, 2), (1, 2), (-2, 1), (2, 1)]:
            pcol = yel[5] if (pdx <= 0 and pdy <= 0) else (yel[4] if pdx <= 0 else cha[6])
            c.px(sx + pdx, sy + pdy, pcol)
        # Dark brown seed disk center
        c.rect(sx - 1, sy - 1, sx + 1, sy + 1, dkw[2])
        c.px(sx - 1, sy - 1, wod[3])

    draw_sunflower(14, 7)
    draw_sunflower(33, 7)
    draw_sunflower(8, 12)
    draw_sunflower(39, 13)

    # Secondary Gourds: Dark-green Kabocha (right, x=34..44, y=18..28) & Golden Squash + Cream Mini
    draw_pumpkin(c, 39, 23, 5, 4, fol, cha[4], cha[6])
    draw_pumpkin(c, 11, 25, 4, 3, cha, grn[2], grn[4])
    draw_pumpkin(c, 35, 27, 3, 2, cre, grn[2], grn[4])

    # Centerpiece GIANT Prize Harvest Pumpkin (cx=24, cy=22, rx=8, ry=7 -> 17x15px!)
    draw_pumpkin(c, 24, 22, 8, 7, aka, grn[2], grn[4])
    # Extra lush curly vine tendril & leaf on giant pumpkin crown
    c.rect(23, 12, 25, 14, grn[2])
    c.px(23, 12, grn[4])
    c.px(24, 11, grn[5])
    c.px(26, 13, fol[4])
    c.px(27, 14, grn[4])
    # Blue 1st-Prize Rosette Ribbon pinned on the giant pumpkin's right cheek!
    c.rect(28, 20, 30, 22, blu[3])
    c.px(29, 21, yel[5])      # gold medal center
    c.px(28, 23, red[3])      # ribbon tail 1
    c.px(30, 23, blu[2])      # ribbon tail 2

    return c


# ---------------------------------------------------------------------------
# 8. fm-w01-mkt-bench (3x2 = 48x32, Class A)
# Warm timber village square park bench flanked by blooming flower
# planter boxes.
# ---------------------------------------------------------------------------
def make_mkt_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    soi = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    blu = R["blue"]
    aka = R["aka"]
    wht = R["white"]
    asp = R["asphalt"]

    # Ground shadows under planters & open bench space
    c.shadow_under(3, 14, 28, 30, asp[0])
    c.shadow_under(35, 46, 28, 30, asp[0])
    c.shadow_under(14, 35, 27, 29, asp[1])

    # Center Village Timber Park Bench (x=13..34, y=7..28)
    # Cast-iron dark-green side frame legs & armrests (x=14..15 and x=32..33)
    for lx in (14, 32):
        c.vline(lx, 8, 28, mid[0])
        c.vline(lx + 1, 8, 28, mid[2])
        c.px(lx, 28, mid[1])

    # Arched & slatted warm oak backrest (x=13..34, y=7..16)
    c.hline(16, 31, 7, dkw[1])
    c.hline(14, 33, 8, cha[6])   # sunlit curved crest rail
    c.hline(14, 33, 9, flw[3])
    # Horizontal backrest slats with 1px gap showing daylight/air
    for sy in (11, 14):
        c.hline(15, 32, sy, cha[5])
        c.hline(15, 32, sy + 1, flw[2])
    # Vertical stiles on backrest
    for vx in range(17, 32, 4):
        c.px(vx, 10, dkw[2])
        c.px(vx, 13, dkw[2])

    # Deep 3/4 Slatted Wooden Bench Seat (x=13..34, y=16..22 -> 6px sunlit top seat!)
    c.rect(13, 16, 34, 22, dkw[1])
    c.hline(14, 33, 17, ced[5])
    c.hline(14, 33, 18, flw[3])
    c.hline(14, 33, 19, ced[6])
    c.hline(14, 33, 20, flw[4])
    c.hline(14, 33, 21, ced[6])  # bright front seat plank lip
    c.hline(14, 33, 22, wod[2])  # front apron shadow
    # Curved dark-green cast-iron armrest scrolls (x=13..15 and x=32..34, y=14..18)
    for ax in (13, 33):
        c.vline(ax, 14, 17, mid[1])
        c.px(ax, 14, mid[4])
        c.px(ax + 1, 14, mid[3])
    # Under-seat stretcher bar & front bench leg feet (y=23..28)
    c.hline(16, 31, 25, mid[1])
    for fx in (14, 32):
        c.rect(fx, 23, fx + 1, 28, mid[0])
        c.vline(fx, 23, 27, mid[3])

    # Flanking Square 3/4 Cedar Planter Boxes (Left x=2..13, Right x=34..45, y=12..28)
    for px0, is_left in [(2, True), (34, False)]:
        px1 = px0 + 11
        # Planter box 3/4 mitered top rim (y=13..17)
        c.rect(px0, 13, px1, 28, dkw[1])
        c.rect(px0 + 1, 14, px1 - 1, 17, ced[5])
        c.rect(px0 + 2, 15, px1 - 2, 16, soi[1])  # dark garden soil bed
        c.hline(px0 + 1, px1 - 1, 17, ced[6])     # front planter rim highlight
        # Front slatted cedar elevation with corner posts (y=18..27)
        c.rect(px0 + 1, 18, px1 - 1, 27, flw[3])
        c.vline(px0 + 1, 18, 27, ced[5])          # left corner post lit
        c.vline(px1 - 1, 18, 27, wod[2])          # right corner post shaded
        for hy in (20, 23, 26):
            c.hline(px0 + 2, px1 - 2, hy, wod[2])
            if hy + 1 <= 27:
                c.hline(px0 + 2, px1 - 2, hy + 1, ced[4])

        # Lush Billowing Flower Bush Crown overflowing above planter (y=5..16)!
        bcx = (px0 + px1) / 2.0
        c.ellipse(bcx, 11.5, 5.8, 4.8, fol[1])
        c.ellipse(bcx - 0.5, 11.0, 5.0, 4.0, fol[3])
        c.ellipse(bcx - 1.2, 9.8, 3.6, 2.8, grn[3])
        # Leaf highlights & trailing ivy vine over front rim
        c.px(px0 + 3, 8, grn[5])
        c.px(px0 + 6, 7, grn[4])
        c.px(px0 + 4, 17, fol[3])
        c.px(px0 + 5, 18, grn[4])
        c.px(px0 + 8, 17, fol[2])

        if is_left:
            # Crimson roses, blush pink blooms & sunny marigolds
            blooms = [
                (px0 + 3, 9, red[4], red[5]),
                (px0 + 7, 8, pnk[4], pnk[5]),
                (px0 + 5, 11, yel[4], yel[5]),
                (px0 + 9, 11, red[3], red[5]),
                (px0 + 2, 13, pnk[3], pnk[5]),
                (px0 + 7, 14, aka[5], yel[5]),
            ]
        else:
            # Sky-blue hydrangeas, white daisies & golden marigolds
            blooms = [
                (px0 + 3, 9, blu[4], blu[5]),
                (px0 + 7, 8, yel[4], wht[6]),
                (px0 + 5, 11, blu[3], blu[5]),
                (px0 + 9, 11, aka[5], aka[6]),
                (px0 + 3, 13, wht[5], yel[5]),
                (px0 + 7, 14, blu[4], blu[5]),
            ]
        for fx, fy, c_dark, c_hi in blooms:
            c.rect(fx, fy, fx + 1, fy + 1, c_dark)
            c.px(fx, fy, c_hi)

    return c


# ---------------------------------------------------------------------------
# 9. fm-w01-mkt-lamp (1x3 = 16x48, Class A)
# Charming dark-green vintage countryside street lantern with warm golden glass.
# ---------------------------------------------------------------------------
def make_mkt_lamp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    mid = R["midori"]
    fol = R["foliage"]
    grn = R["green"]
    cha = R["cha"]
    yel = R["yellow"]
    cre = R["cream"]
    red = R["red"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(9.0, 45.2, 5.2, 1.8, asp[0])

    # Top Finial Spike & Brass Acorn Ball (x=7..8, y=1..3)
    c.vline(7, 1, 2, mid[2])
    c.px(7, 1, cha[6])
    c.rect(7, 2, 8, 3, cha[5])
    c.px(7, 2, yel[5])

    # Tiered Hexagonal Dark-Green Lantern Roof Hood (x=3..12, y=4..8)
    c.hline(6, 9, 4, mid[1])
    c.hline(6, 8, 4, mid[4])
    c.hline(5, 10, 5, mid[3])
    c.px(5, 5, mid[5])
    c.hline(4, 11, 6, mid[2])
    c.hline(4, 7, 6, mid[4])
    c.hline(3, 12, 7, mid[0])   # wide eave rim
    c.hline(3, 8, 7, mid[3])
    c.px(4, 7, mid[5])

    # Glowing 4-Pane Tapered Glass Lantern Cage (x=4..11, y=8..14)
    for y in range(8, 15):
        inset = 1 if y >= 13 else 0
        lx, rx = 4 + inset, 11 - inset
        # Warm golden lantern glass fill
        for x in range(lx + 1, rx):
            c.px(x, y, yel[4] if y < 12 else cha[6])
        # Dark-green corner mullions
        c.px(lx, y, mid[1])
        c.px(rx, y, mid[0])
    # Bright glowing mantle flame core + center vertical mullion bar
    c.rect(6, 9, 9, 12, yel[5])
    c.rect(7, 10, 8, 11, cre[6])
    c.vline(7, 8, 14, mid[1])  # front vertical iron muntin bar creating 2 clear panes!

    # Lantern Brass Collar & Molded Base Cup (x=5..10, y=15..16)
    c.hline(5, 10, 15, mid[2])
    c.px(5, 15, mid[4])
    c.hline(6, 9, 16, cha[5])
    c.px(6, 16, cha[7])

    # Vintage Wrought-Iron Crossbar Ladder Rest & Hanging Flower Basket! (x=2..13, y=18..24)
    c.hline(2, 13, 18, mid[1])
    c.hline(2, 6, 18, mid[4])
    c.px(2, 17, cha[6])
    c.px(13, 17, cha[5])
    # Scrollwork curly braces under crossbar
    c.px(5, 19, mid[2])
    c.px(10, 19, mid[0])
    # Tiny hanging countryside flower basket on left arm (x=1..5, y=19..24)
    c.vline(3, 19, 20, cha[4])
    c.rect(2, 21, 4, 22, fol[3])
    c.px(1, 21, grn[4])
    c.px(2, 20, red[4])
    c.px(4, 20, pnk[5])
    c.px(3, 21, yel[5])
    c.hline(2, 4, 23, cha[5])
    c.px(3, 24, cha[3])

    # Slender Cast-Iron Lamp Column Shaft (x=6..9, y=17..37)
    for y in range(17, 38):
        c.px(6, y, mid[1])
        c.px(7, y, mid[4])  # crisp top-left cylindrical sheen
        c.px(8, y, mid[2])
        c.px(9, y, mid[0])
    # Decorative cast-iron collar rings along shaft
    for ry in (24, 32):
        c.hline(5, 10, ry, mid[3])
        c.px(5, ry, mid[5])
        c.px(10, ry, mid[0])

    # Stepped Octagonal Cast-Iron Pedestal Base (x=3..12, y=38..45)
    c.hline(5, 10, 38, mid[4])
    c.px(10, 38, mid[1])
    c.rect(5, 39, 10, 42, mid[2])
    c.vline(5, 39, 42, mid[3])
    c.vline(6, 39, 42, mid[4])
    c.vline(10, 39, 42, mid[0])
    # Lower wide plinth molding (x=4..11, y=43..45)
    c.hline(4, 11, 43, mid[4])
    c.px(11, 43, mid[1])
    c.rect(3, 44, 12, 45, mid[1])
    c.hline(4, 8, 44, mid[3])
    c.vline(12, 44, 45, mid[0])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w01-mkt-scale (2x2 = 32x32, Class A)
# Wooden market weighing stand with hanging brass produce pan and chalkboard.
# ---------------------------------------------------------------------------
def make_mkt_scale() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cre = R["cream"]
    kur = R["kuro"]
    red = R["red"]
    grn = R["green"]
    aka = R["aka"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_under(4, 29, 28, 30, asp[0])

    # Sturdy 3/4 Wooden Market Weighing Table (x=3..28, y=18..29)
    # Table legs (x=4..6 and x=25..27, y=23..29)
    for lx in (4, 25):
        c.rect(lx, 23, lx + 2, 29, dkw[1])
        c.vline(lx + 1, 23, 28, ced[4])
    # Lower wooden storage shelf holding brass counterweights & extra apples (x=7..24, y=25..28)
    c.rect(7, 25, 24, 28, dkw[1])
    c.hline(7, 24, 26, flw[3])
    c.hline(7, 24, 27, wod[2])
    # Brass calibration weights on lower shelf (x=15..20, y=23..25)
    for wx, wh in [(16, 2), (19, 1), (21, 1)]:
        c.rect(wx, 25 - wh, wx + 1, 25, cha[5])
        c.px(wx, 25 - wh, yel[5])
    # Spare produce crate corner on lower-left shelf (x=8..13, y=23..26)
    c.rect(8, 24, 13, 26, ced[4])
    c.px(9, 23, red[4])
    c.px(11, 23, grn[4])

    # Sunlit 3/4 Plank Tabletop (x=3..28, y=18..23 -> 6px top plane!)
    c.rect(3, 18, 28, 23, dkw[1])
    c.rect(4, 19, 27, 21, ced[4])
    c.hline(4, 27, 20, flw[3])
    c.hline(4, 27, 22, ced[6])  # crisp front counter lip
    c.hline(4, 27, 23, wod[2])

    # Tall Turned Oak & Iron Scale Gallows Post (x=9..12, y=2..20)
    c.rect(9, 2, 12, 20, dkw[1])
    c.vline(10, 3, 19, ced[5])
    c.vline(11, 3, 19, flw[3])
    c.px(10, 2, cha[6])  # brass finial cap

    # Wrought-Iron Cantilever Arm extending right (x=12..23, y=3..6)
    c.hline(12, 22, 3, ibu[1])
    c.hline(12, 22, 4, ibu[4])
    c.line(12, 8, 16, 4, ibu[2])  # diagonal iron gusset brace

    # Round Brass-Bezel Market Dial Scale Head (cx=20, cy=7, r=3.2)
    c.ellipse(20, 7, 3.3, 3.3, cha[3])
    c.ellipse(20, 7, 2.5, 2.5, cha[6])
    c.ellipse(20, 7, 1.8, 1.8, wht[6])
    c.px(18, 5, yel[5])           # specular glint on brass bezel
    c.px(20, 7, red[3])           # dial pivot
    c.px(21, 6, red[4])           # angled red weight indicator needle!

    # Twin Steel Suspension Chains & Gleaming Brass Produce Pan (x=14..26, y=10..19)
    c.px(20, 10, cha[5])
    for cy_ch in range(11, 16):
        dx = 1 + (cy_ch - 11)
        c.px(20 - dx, cy_ch, stl[4] if cy_ch % 2 == 0 else stl[2])
        c.px(20 + dx, cy_ch, stl[3] if cy_ch % 2 == 0 else stl[1])

    # Produce heaped inside the hanging brass pan (y=13..16): red apples, pear & carrot!
    c.rect(17, 14, 19, 16, red[3])
    c.px(17, 14, red[5])
    c.rect(20, 14, 22, 16, yel[4])
    c.px(20, 13, grn[4])
    c.px(20, 14, yel[5])
    c.rect(22, 15, 24, 16, aka[5])

    # Concave Brass Weighing Dish (x=14..26, y=16..19)
    c.hline(14, 26, 16, cha[6])
    c.px(14, 16, yel[5])
    c.hline(15, 25, 17, cha[5])
    c.hline(16, 24, 18, cha[3])
    c.hline(17, 23, 19, dkw[2])
    # Subtle pan shadow cast onto wooden tabletop directly underneath (x=16..24, y=20..21)
    c.hline(17, 23, 20, flw[2])

    # Angled Mini Chalkboard Price Sign standing on left side of tabletop (x=3..11, y=11..21)
    c.rect(3, 11, 11, 20, dkw[1])
    c.frame(4, 12, 10, 19, cha[5])
    c.rect(5, 13, 9, 18, kur[1])
    # Chalk price text & tiny apple doodle
    c.px(5, 14, red[4])
    c.hline(7, 8, 14, cre[6])
    c.hline(5, 8, 16, yel[5])
    c.hline(5, 7, 17, cre[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w01-mkt-stall-a", 4, 3, "Class A", make_mkt_stall_a),
    ("fm-w01-mkt-stall-b", 4, 3, "Class A", make_mkt_stall_b),
    ("fm-w01-mkt-stall-c", 4, 3, "Class A", make_mkt_stall_c),
    ("fm-w01-mkt-sign", 3, 3, "Class A", make_mkt_sign),
    ("fm-w01-mkt-bunt", 4, 1, "Class A (hang)", make_mkt_bunt),
    ("fm-w01-mkt-stage", 4, 2, "Class A", make_mkt_stage),
    ("fm-w01-mkt-pumpk", 3, 2, "Class A", make_mkt_pumpk),
    ("fm-w01-mkt-bench", 3, 2, "Class A", make_mkt_bench),
    ("fm-w01-mkt-lamp", 1, 3, "Class A", make_mkt_lamp),
    ("fm-w01-mkt-scale", 2, 2, "Class A", make_mkt_scale),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM01 Farm Valley - Batch fm01_b08 Village Square, Farmers Market & Harvest Festival (4x QA + 1x | farm-valley.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("fm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
