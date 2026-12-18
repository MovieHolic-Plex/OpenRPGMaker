#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J20 batch j20_b07:
Autumn Persimmon Tree, Hoshigaki Rack, Yakiimo Cart, Otsukimi Stand & Harvest (10 sprites).

Locked strictly to harness/object-gen-v2/palettes/fable-city.json:
- palette_violations == 0
- alpha_violations == 0 (binary alpha 0 or 255 only)
- pure #000000 pixels == 0
- 100% unmanned, true 3/4 orthographic RPG perspective, top-left lighting.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px = np.zeros((h, w, 4), dtype=np.uint8)

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.px[y, x, 3])
        return 0

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        if xa <= xb and ya <= yb:
            self.px[ya : yb + 1, xa : xb + 1] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int], width: int = 1) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            x = int(round(x0 + (x1 - x0) * i / steps))
            y = int(round(y0 + (y1 - y0) * i / steps))
            if width <= 1:
                self.set(x, y, col)
            else:
                r = width // 2
                for dy in range(-r, width - r):
                    for dx in range(-r, width - r):
                        self.set(x + dx, y + dy, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
        y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, col)

    def ground_shadow(self, cx: float, cy: float, rx: float, ry: float) -> None:
        """Two-tier jagged pixel-art ground shadow (100% binary opaque)."""
        x0, x1 = int(math.floor(cx - rx - 2)), int(math.ceil(cx + rx + 2))
        y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d = dx * dx + dy * dy
                jag = 0.08 if ((x + y * 2) % 3 == 0) else 0.0
                if d <= 0.72 + jag * 0.5:
                    self.set(x, y, R["asphalt"][0])
                elif d <= 1.0 + jag:
                    self.set(x, y, R["asphalt"][1])

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        Image.fromarray(self.px, mode="RGBA").save(out)
        return out


def draw_leaf_tuft(c: Canvas, cx: int, cy: int, tone: list[tuple[int, int, int, int]], variant: int = 0) -> None:
    """Crisp 4x3 / 3x3 overlapping pixel leaf tuft (shunned smooth geometric circles)."""
    if variant % 3 == 0:
        pts = [
            (0, 0, 1), (-1, 0, 2), (1, 0, 1), (2, 0, 0),
            (0, -1, 2), (-1, -1, 2), (1, -1, 1),
            (0, 1, 0), (1, 1, 0), (-1, 1, 1),
        ]
    elif variant % 3 == 1:
        pts = [
            (0, 0, 1), (1, 0, 1), (-1, 0, 2), (-2, 0, 2),
            (0, -1, 2), (1, -1, 1), (-1, -1, 2),
            (-1, 1, 0), (0, 1, 0), (1, 1, 0),
        ]
    else:
        pts = [
            (0, 0, 1), (-1, 0, 2), (1, 0, 0),
            (0, -1, 2), (-1, -1, 2),
            (0, 1, 0), (-1, 1, 0), (1, 1, 0),
        ]
    for dx, dy, ti in pts:
        c.set(cx + dx, cy + dy, tone[ti])


def draw_persimmon_fruit(c: Canvas, x: int, y: int, big: bool = True) -> None:
    """Bright glowing orange kaki fruit with olive-green calyx cap on top."""
    if big:
        for dy in range(1, 4):
            for dx in range(0, 4):
                if (dx in (0, 3)) and dy == 3:
                    continue
                col = R["orange"][3]
                if dx <= 1 and dy <= 2:
                    col = R["orange"][4]
                if dx >= 2 and dy >= 2:
                    col = R["orange"][2]
                if dx == 3 and dy == 2:
                    col = R["red"][3]
                c.set(x + dx, y + dy, col)
        c.set(x + 1, y + 3, R["orange"][3])
        c.set(x + 2, y + 3, R["red"][3])
        c.set(x + 1, y + 1, R["orange"][5])  # bright top-left specular gleam
        # 4-lobed green calyx cap
        c.set(x + 1, y, R["foliage"][3])
        c.set(x + 2, y, R["moss"][2])
        c.set(x, y + 1, R["foliage"][2])
    else:
        c.rect(x, y + 1, x + 2, y + 2, R["orange"][3])
        c.set(x, y + 1, R["orange"][5])
        c.set(x + 1, y + 1, R["orange"][4])
        c.set(x + 2, y + 2, R["red"][3])
        c.set(x + 1, y, R["foliage"][3])


# ---------------------------------------------------------------------------
# 1. jp-j20-persimmon-tree (48x64, 3x4, tree-boulevard, formClass B)
# ---------------------------------------------------------------------------
def gen_persimmon_tree() -> Path:
    c = Canvas(48, 64)
    # Two-stage opaque ground shadow matching mc-c-city-tree-keyaki standard
    c.ground_shadow(24.5, 57.0, 15.5, 4.3)

    # Gnarled rural kaki trunk & flaring roots (y=32..58)
    for y in range(32, 58):
        half_w = 2 if y < 48 else (3 if y < 53 else 5)
        drift = -1 if 38 <= y <= 45 else 0
        cx = 24 + drift
        for x in range(cx - half_w, cx + half_w + 1):
            rel = x - (cx - half_w)
            span = max(1, 2 * half_w)
            if x == cx - half_w or x == cx + half_w:
                col = R["darkwood"][1]
            elif rel <= span * 0.36:
                col = R["wood"][4] if (y + x) % 4 != 0 else R["cedar"][3]
            elif rel <= span * 0.68:
                col = R["wood"][2] if (y % 3 != 0) else R["darkwood"][4]
            else:
                col = R["darkwood"][2]
            if y >= 55 and abs(x - cx) == 2:
                col = R["darkwood"][2]
            c.set(x, y, col)

    # Flaring root toes
    c.line(19, 55, 16, 58, R["darkwood"][2], 2)
    c.line(19, 55, 17, 57, R["wood"][3], 1)
    c.line(28, 55, 31, 58, R["darkwood"][1], 2)
    c.line(23, 56, 22, 59, R["wood"][2], 2)

    # Wide-spreading crooked boughs peeking between sparse late-autumn leaf clusters
    branches = [
        (24, 36, 13, 28, 3),
        (13, 28, 6, 26, 2),
        (13, 28, 10, 16, 2),
        (24, 33, 23, 17, 3),
        (23, 17, 18, 8, 2),
        (23, 17, 29, 9, 2),
        (25, 35, 35, 26, 3),
        (35, 26, 42, 28, 2),
        (35, 26, 38, 15, 2),
        (10, 16, 5, 14, 1),
        (38, 15, 43, 14, 1),
        (18, 30, 9, 34, 2),
        (29, 30, 39, 35, 2),
    ]
    for x0, y0, x1, y1, w in branches:
        c.line(x0, y0, x1, y1, R["darkwood"][1], w)
        if w >= 2:
            c.line(x0, y0 - 1, x1, y1 - 1, R["wood"][3], 1)

    # 7 distinct multi-lobed canopy sub-crowns (leaving airy gaps around central fork)
    sub_crowns = [
        (23, 9, 8, 5),    # top apex lobe
        (12, 15, 7, 5),   # upper-left lobe
        (36, 15, 7, 5),   # upper-right lobe
        (8, 24, 6, 5),    # mid-left lobe
        (24, 20, 7, 5),   # center-upper lobe
        (39, 25, 6, 5),   # mid-right lobe
        (13, 31, 6, 4),   # lower-left drooping bough
        (23, 31, 5, 3),   # lower-center pocket
        (35, 32, 6, 4),   # lower-right drooping bough
    ]
    for cx, cy, rx, ry in sub_crowns:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                d = (dx * dx) / (rx * rx + 0.5) + (dy * dy) / (ry * ry + 0.5)
                if d <= 0.96:
                    # Leave breathing sky holes at outer edge
                    if d > 0.78 and ((dx + dy * 2) % 4 == 0):
                        continue
                    c.set(cx + dx, cy + dy, R["maple"][0] if dy > 0 else R["cha"][1])

    # Layered russet, amber, crimson, and bronze-olive leaf tufts (top-left lit)
    russet_sun = [R["rooftile"][3], R["rooftile"][4], R["rooftile"][5]]
    russet_mid = [R["maple"][2], R["rooftile"][3], R["rooftile"][4]]
    crimson_shd = [R["maple"][1], R["maple"][2], R["maple"][4]]
    bronze_leaf = [R["cha"][1], R["moss"][2], R["rooftile"][3]]

    tuft_specs = [
        # Top crown
        (19, 6, russet_sun), (23, 5, russet_sun), (27, 7, russet_mid),
        (17, 9, russet_sun), (22, 9, russet_mid), (28, 10, crimson_shd),
        # Upper-left sub-crown
        (8, 13, russet_sun), (12, 12, russet_sun), (15, 14, russet_mid),
        (6, 16, russet_mid), (11, 17, crimson_shd), (15, 17, bronze_leaf),
        # Upper-right sub-crown
        (33, 12, russet_mid), (37, 12, russet_sun), (40, 15, russet_mid),
        (34, 16, crimson_shd), (39, 18, crimson_shd),
        # Mid-left & center & mid-right sub-crowns
        (5, 22, russet_sun), (9, 22, russet_mid), (12, 24, bronze_leaf), (7, 26, crimson_shd),
        (21, 17, russet_sun), (25, 18, russet_mid), (23, 21, crimson_shd),
        (36, 22, russet_mid), (40, 23, crimson_shd), (42, 26, crimson_shd), (37, 26, bronze_leaf),
        # Lower drooping boughs
        (8, 30, russet_mid), (12, 30, crimson_shd), (16, 32, crimson_shd),
        (22, 30, russet_mid), (25, 31, crimson_shd),
        (32, 31, crimson_shd), (36, 32, crimson_shd), (39, 31, bronze_leaf),
    ]
    for idx, (tx, ty, pal) in enumerate(tuft_specs):
        draw_leaf_tuft(c, tx, ty, pal, idx)

    # Dark russet leaf-cluster underside contour
    for y in range(4, 37):
        for x in range(3, 45):
            if c.get_a(x, y) > 0 and c.get_a(x, y + 1) == 0 and y < 35 and (x + y) % 2 == 0:
                c.set(x, y, R["maple"][0])

    # Fine outer twigs holding hanging ripe persimmons
    twigs = [
        (5, 15, 4, 18), (42, 16, 43, 19), (6, 27, 4, 30),
        (42, 28, 43, 31), (15, 33, 15, 35), (32, 33, 32, 35),
        (19, 22, 19, 25), (28, 21, 28, 24),
    ]
    for x0, y0, x1, y1 in twigs:
        c.line(x0, y0, x1, y1, R["darkwood"][1], 1)

    # Plump glowing orange persimmons across crown and drooping twig tips
    big_fruits = [
        (20, 7), (28, 10), (9, 14), (36, 14),
        (3, 18), (14, 19), (23, 15), (31, 18), (41, 19),
        (7, 24), (17, 24), (27, 24), (38, 25),
        (3, 30), (14, 34), (31, 34), (41, 31),
    ]
    for fx, fy in big_fruits:
        draw_persimmon_fruit(c, fx, fy, big=True)

    small_fruits = [(14, 10), (33, 11), (22, 27), (35, 29)]
    for fx, fy in small_fruits:
        draw_persimmon_fruit(c, fx, fy, big=False)

    # Fallen russet leaves & one ripe fallen persimmon on ground shadow
    for lx, ly, lcol in (
        (13, 56, R["maple"][3]), (14, 56, R["rooftile"][4]),
        (18, 59, R["rooftile"][4]), (30, 58, R["maple"][4]),
        (35, 56, R["rooftile"][3]), (27, 55, R["yellow"][3]),
    ):
        c.set(lx, ly, lcol)
    draw_persimmon_fruit(c, 31, 56, big=False)

    return c.save("jp-j20-persimmon-tree")


# ---------------------------------------------------------------------------
# 2. jp-j20-hoshigaki-rack (64x48, 4x3, formClass A)
# ---------------------------------------------------------------------------
def gen_hoshigaki_rack() -> Path:
    c = Canvas(64, 48)
    # Ground shadow under posts and lower slatted shelf
    c.rect(7, 43, 59, 45, R["asphalt"][1])
    c.rect(9, 44, 57, 45, R["asphalt"][0])
    c.rect(5, 42, 11, 45, R["asphalt"][0])
    c.rect(53, 42, 60, 45, R["asphalt"][0])

    # Back vertical support posts (darker & higher base for 3/4 depth)
    for bx in (9, 53):
        c.rect(bx, 12, bx + 2, 39, R["darkwood"][2])
        c.vline(bx, 12, 39, R["wood"][2])
        c.rect(bx - 1, 38, bx + 3, 40, R["stone"][2])
        c.hline(bx - 1, bx + 3, 38, R["stone"][4])

    # Low slatted bamboo/wood catch shelf (3/4 top plane y=35..38 + front rail y=39..40)
    c.rect(8, 35, 55, 40, R["darkwood"][1])
    for sy in range(35, 39):
        col = R["cedar"][4] if sy % 2 == 1 else R["wood"][3]
        c.hline(9, 54, sy, col)
    for sx in range(11, 54, 3):
        c.vline(sx, 35, 38, R["wood"][2])
    c.hline(8, 55, 39, R["cedar"][3])
    c.hline(8, 55, 40, R["darkwood"][2])

    # Round woven bamboo basket (zaru) on left of shelf with peeled persimmons
    c.ellipse(18, 35.5, 6.0, 2.6, R["straw"][2])
    c.ellipse(18, 35.2, 5.0, 2.0, R["straw"][4])
    for px_off, py_off, pcol in (
        (-3, 0, R["orange"][4]), (0, -1, R["orange"][4]),
        (2, 0, R["orange"][3]), (-1, 1, R["kinari"][4]),
    ):
        c.rect(17 + px_off, 34 + py_off, 18 + px_off, 35 + py_off, pcol)
        c.set(17 + px_off, 34 + py_off, R["orange"][5] if pcol != R["kinari"][4] else R["white"][5])

    # Small white-frosted finished hoshigaki mat on right of shelf
    c.rect(41, 34, 50, 37, R["straw"][2])
    c.rect(42, 34, 49, 36, R["straw"][4])
    for hx in (43, 46, 48):
        c.rect(hx, 34, hx + 1, 35, R["orange"][2])
        c.set(hx, 34, R["kinari"][4])

    # Back horizontal bamboo pole & back row of hanging hoshigaki strings
    c.hline(9, 54, 16, R["moss"][1])
    c.hline(9, 54, 17, R["moss"][2])
    for sx in (15, 21, 27, 33, 39, 45, 50):
        c.vline(sx, 17, 32, R["straw"][1])
        for fy in (20, 26):
            c.rect(sx - 1, fy, sx + 1, fy + 2, R["orange"][2])
            c.set(sx - 1, fy, R["orange"][3])
            c.set(sx, fy - 1, R["darkwood"][1])

    # Front horizontal bamboo drying pole (y=14..15)
    c.hline(7, 56, 14, R["straw"][4])
    c.hline(7, 56, 15, R["straw"][2])
    for nx in range(13, 55, 8):
        c.vline(nx, 14, 15, R["moss"][2])

    # Front row of 7 neat braided straw strings with plump glowing peeled orange persimmons
    for idx, sx in enumerate((12, 18, 24, 30, 36, 42, 48)):
        c.set(sx, 14, R["straw"][5])
        c.set(sx, 15, R["straw"][3])
        c.vline(sx, 16, 33, R["straw"][3])
        for row_i, fy in enumerate((17, 23, 29)):
            ox = sx - 1
            c.rect(ox, fy + 1, ox + 2, fy + 3, R["orange"][3])
            c.vline(ox - 1, fy + 1, fy + 2, R["orange"][4])
            c.vline(ox + 2, fy + 2, fy + 3, R["red"][3])
            c.set(ox, fy + 1, R["orange"][5])
            c.set(ox + 1, fy + 1, R["orange"][4])
            c.set(ox + 1, fy + 3, R["orange"][2])
            c.set(sx, fy, R["darkwood"][1])
            if (idx + row_i) % 4 == 0:
                c.set(ox, fy + 2, R["yellow"][4])

    # Front sturdy cedar posts + carved 3/4 stone plinths
    for fx in (5, 56):
        c.rect(fx, 12, fx + 2, 41, R["wood"][3])
        c.vline(fx, 12, 41, R["cedar"][4])
        c.vline(fx + 2, 12, 41, R["darkwood"][1])
        if fx == 5:
            c.line(8, 16, 12, 12, R["wood"][3], 2)
            c.line(8, 15, 11, 12, R["cedar"][4], 1)
        else:
            c.line(55, 16, 51, 12, R["wood"][2], 2)
        c.rect(fx - 1, 40, fx + 3, 44, R["stone"][1])
        c.rect(fx - 1, 40, fx + 3, 41, R["stone"][5])
        c.hline(fx - 1, fx + 3, 42, R["stone"][3])

    # Class A Protective Wooden Eaves Roof (strictly parallel rectangular 8px 3/4 top plane!)
    c.rect(3, 3, 60, 12, R["darkwood"][1])
    c.hline(4, 59, 3, R["cedar"][5])
    c.hline(4, 59, 4, R["wood"][3])
    for ry in range(5, 11):
        base = R["cedar"][4] if ry <= 7 else R["cedar"][3]
        c.hline(4, 59, ry, base)
    for rx in range(6, 59, 5):
        c.vline(rx, 5, 10, R["wood"][2])
        c.vline(rx + 1, 5, 10, R["cedar"][5])
    c.hline(4, 59, 8, R["wood"][3])
    c.hline(3, 60, 11, R["cedar"][5])
    c.set(3, 11, R["darkwood"][1])
    c.set(60, 11, R["darkwood"][1])
    c.hline(4, 59, 12, R["darkwood"][0])

    return c.save("jp-j20-hoshigaki-rack")


# ---------------------------------------------------------------------------
# 3. jp-j20-yakiimo-cart (64x48, 4x3, formClass A, 100% unmanned)
# ---------------------------------------------------------------------------
def gen_yakiimo_cart() -> Path:
    c = Canvas(64, 48)
    # Ground shadow
    c.rect(6, 42, 58, 45, R["asphalt"][1])
    c.rect(8, 43, 55, 45, R["asphalt"][0])

    # Back spoked wheel peeking slightly for 3/4 depth
    c.ellipse(23, 37, 6, 6, R["kuro"][1])
    c.ellipse(23, 37, 4, 4, R["steel"][1])

    # Back wooden canopy posts
    c.vline(9, 13, 24, R["darkwood"][1])
    c.vline(43, 13, 24, R["darkwood"][1])

    # Unmanned wooden pull shafts extending right + iron rest prop leg
    c.hline(47, 59, 27, R["wood"][2])
    c.hline(47, 59, 28, R["darkwood"][1])
    c.hline(47, 61, 31, R["cedar"][5])
    c.hline(47, 61, 32, R["wood"][3])
    c.line(59, 27, 61, 31, R["cedar"][4], 2)
    c.vline(54, 32, 43, R["kuro"][2])
    c.vline(55, 32, 43, R["steel"][3])
    c.hline(52, 57, 43, R["kuro"][1])

    # Hanging red-and-white paper lantern (chochin) on right eaves corner
    c.vline(51, 13, 15, R["kuro"][1])
    c.ellipse(51, 18, 2.4, 3.2, R["red"][3])
    c.hline(50, 52, 17, R["cream"][5])
    c.hline(50, 52, 18, R["cream"][6])
    c.set(51, 18, R["red"][2])
    c.hline(50, 52, 15, R["kuro"][1])
    c.hline(50, 52, 21, R["kuro"][1])

    # Class A Cart Lower Body (6px 3/4 top roasting deck y=23..28 + front wood body y=29..38)
    c.rect(5, 23, 48, 38, R["darkwood"][1])
    c.rect(6, 23, 47, 28, R["cedar"][3])
    c.hline(6, 47, 23, R["cedar"][5])
    c.hline(6, 47, 28, R["cedar"][5])

    # Cast-iron stone-roasting trough on left-center of deck (x=8..33, y=23..27)
    c.rect(8, 23, 33, 27, R["kuro"][1])
    c.rect(9, 24, 32, 26, R["asphalt"][2])
    for px in range(9, 32, 2):
        c.set(px, 24 + (px % 2), R["stone"][2])
        c.set(px + 1, 25, R["asphalt"][3])
    potatoes = [(11, 24), (16, 25), (21, 24), (26, 25), (29, 24)]
    for idx, (sx, sy) in enumerate(potatoes):
        c.rect(sx, sy, sx + 3, sy + 1, R["maple"][3])
        c.set(sx, sy, R["maple"][4])
        c.set(sx + 3, sy + 1, R["maple"][1])
        if idx in (1, 3):  # broken open revealing steaming golden flesh!
            c.set(sx + 1, sy, R["yellow"][5])
            c.set(sx + 2, sy, R["orange"][4])
    # Tiny wisps of hot sweet-potato steam above the pebbles (y=21..22)
    c.set(17, 22, R["white"][5])
    c.set(18, 21, R["cream"][5])
    c.set(27, 22, R["white"][5])

    # Right side of top deck: cedar warming chest (4px top lid) + paper bags
    c.rect(35, 21, 43, 27, R["darkwood"][2])
    c.rect(36, 21, 42, 24, R["cedar"][5])
    c.hline(36, 42, 25, R["wood"][3])
    c.rect(36, 26, 42, 27, R["wood"][2])
    c.set(39, 22, R["darkwood"][2])
    c.rect(44, 24, 46, 27, R["cream"][3])
    c.hline(44, 46, 24, R["cream"][5])

    # Front elevation of wooden cart box (y=29..38)
    for py in range(29, 38):
        col = R["wood"][3] if py in (30, 33, 36) else R["wood"][2]
        if py in (29, 32, 35):
            col = R["cedar"][3]
        c.hline(6, 47, py, col)
    c.hline(6, 47, 31, R["darkwood"][1])
    c.hline(6, 47, 34, R["darkwood"][1])
    for ix in (6, 34, 46):
        c.vline(ix, 29, 38, R["kuro"][2])

    # Cast-iron firebox door on left stove base glowing with warm wood embers
    c.rect(11, 31, 19, 37, R["kuro"][1])
    c.rect(12, 32, 18, 36, R["kuro"][2])
    c.rect(13, 34, 17, 35, R["red"][3])
    c.set(14, 34, R["orange"][5])
    c.set(15, 34, R["yellow"][5])
    c.set(16, 35, R["orange"][4])

    # White wooden price menu plaque on right cart panel
    c.rect(37, 31, 44, 36, R["cream"][5])
    c.rect(37, 31, 44, 31, R["wood"][1])
    for kx in (39, 41, 43):
        c.vline(kx, 32, 35, R["red"][2])

    # Front canopy posts
    for px in (6, 46):
        c.vline(px, 13, 23, R["cedar"][4])
        c.vline(px + 1, 13, 23, R["wood"][2])

    # Festive Red 4-panel Noren Curtain spelling crisp "や き い も" (y=13..20)
    panel_w = 9
    for p_idx in range(4):
        x0 = 8 + p_idx * (panel_w + 1)
        x1 = min(45, x0 + panel_w - 1)
        c.rect(x0, 13, x1, 20, R["red"][2])
        c.hline(x0, x1, 13, R["red"][1])
        c.hline(x0, x1, 14, R["red"][3])
        c.vline(x0, 14, 19, R["red"][3])
        c.hline(x0, x1, 20, R["red"][1])
        cx = (x0 + x1) // 2
        if p_idx == 0:  # や
            c.hline(cx - 2, cx + 2, 16, R["cream"][6])
            c.vline(cx - 1, 15, 19, R["cream"][6])
            c.set(cx + 2, 17, R["cream"][6])
            c.set(cx + 1, 15, R["cream"][5])
        elif p_idx == 1:  # き (distinct upper bars + right-leaning stem + disconnected lower-left curve)
            c.hline(cx - 2, cx + 1, 15, R["cream"][6])
            c.hline(cx - 2, cx + 2, 17, R["cream"][6])
            c.set(cx, 14, R["cream"][6])
            c.set(cx, 16, R["cream"][6])
            c.set(cx + 1, 18, R["cream"][6])
            c.hline(cx - 2, cx, 19, R["cream"][6])
        elif p_idx == 2:  # い
            c.vline(cx - 2, 15, 18, R["cream"][6])
            c.set(cx - 1, 19, R["cream"][6])
            c.vline(cx + 2, 16, 18, R["cream"][6])
        else:  # も
            c.vline(cx - 1, 15, 19, R["cream"][6])
            c.hline(cx - 2, cx + 1, 16, R["cream"][6])
            c.hline(cx - 2, cx + 1, 18, R["cream"][6])
            c.set(cx + 1, 19, R["cream"][6])

    # Class A Wooden Canopy Roof (7px parallel rectangular 3/4 top plane y=5..11 + front fascia y=12)
    c.rect(4, 5, 49, 12, R["darkwood"][1])
    for ry in range(6, 12):
        rcol = R["cedar"][4] if ry <= 8 else R["wood"][4]
        c.hline(5, 48, ry, rcol)
    c.hline(5, 48, 8, R["wood"][2])
    c.hline(5, 48, 10, R["wood"][2])
    c.hline(5, 48, 6, R["cedar"][5])
    c.hline(4, 49, 12, R["cedar"][5])
    c.set(4, 12, R["darkwood"][1])
    c.set(49, 12, R["darkwood"][1])

    # Black-iron stove chimney rising on the left + warm wood-smoke puffs
    c.rect(11, 3, 15, 10, R["kuro"][1])
    c.vline(12, 3, 10, R["kuro"][4])
    c.vline(13, 3, 10, R["kuro"][3])
    c.vline(14, 3, 10, R["kuro"][2])
    c.hline(10, 16, 10, R["kuro"][2])
    c.hline(11, 15, 2, R["kuro"][4])
    c.hline(12, 14, 3, R["kuro"][0])
    for sx, sy, scol in (
        (9, 2, R["cream"][4]), (8, 1, R["cream"][5]), (9, 1, R["white"][5]),
        (6, 1, R["cream"][4]), (6, 0, R["white"][5]), (5, 0, R["cream"][5]),
    ):
        c.set(sx, sy, scol)

    # Large Foreground Spoked Pushcart Wheel (cx=27, cy=38, r=6.5)
    wx, wy = 27, 38
    for dy in range(-7, 8):
        for dx in range(-7, 8):
            d2 = dx * dx + dy * dy
            if 30 <= d2 <= 49:
                c.set(wx + dx, wy + dy, R["kuro"][0] if dy > 0 else R["kuro"][2])
            elif 20 <= d2 < 30:
                c.set(wx + dx, wy + dy, R["steel"][4] if dx + dy < 0 else R["steel"][2])
    for step in range(-4, 5):
        c.set(wx + step, wy, R["steel"][3])
        c.set(wx, wy + step, R["steel"][3])
    for step in range(-3, 4):
        c.set(wx + step, wy + step, R["steel"][2])
        c.set(wx + step, wy - step, R["steel"][2])
    c.rect(wx - 1, wy - 1, wx + 1, wy + 1, R["steel"][5])
    c.set(wx, wy, R["kuro"][2])

    return c.save("jp-j20-yakiimo-cart")


# ---------------------------------------------------------------------------
# 4. jp-j20-leaf-bonfire (48x32, 3x2, formClass A)
# ---------------------------------------------------------------------------
def gen_leaf_bonfire() -> Path:
    c = Canvas(48, 32)
    c.ground_shadow(24.0, 24.5, 18.5, 5.2)

    # Layered 3/4 mound of raked autumn leaves with scalloped leafy silhouette
    for y in range(10, 28):
        for x in range(6, 42):
            dx = (x - 24.0) / 17.2
            dy = (y - 20.5) / 8.8
            if dy < 0:
                dy *= 0.86
            jag = 0.13 * math.sin(x * 2.1 + y * 1.7) + 0.07 * math.cos(x * 3.3 - y * 2.1)
            if dx * dx + dy * dy <= 1.0 + jag:
                cl = ((x // 2) * 7 + (y // 2) * 13) % 11
                if y >= 25 or (dx > 0.35 and dy > 0.25):
                    col = R["maple"][1] if cl < 5 else (R["cha"][1] if cl < 9 else R["brick"][2])
                elif dx + dy < -0.22:
                    col = R["yellow"][4] if cl < 3 else (R["orange"][4] if cl < 8 else R["rooftile"][5])
                elif dx + dy < 0.3:
                    col = R["orange"][3] if cl < 4 else (R["maple"][3] if cl < 8 else R["rooftile"][4])
                else:
                    col = R["maple"][2] if cl < 6 else R["rooftile"][3]
                c.set(x, y, col)

    # Leaf tufts breaking up outer mound contour so individual maple/ginkgo clusters pop
    leaf_accents = [
        (15, 12, [R["orange"][3], R["orange"][4], R["yellow"][4]]),
        (20, 10, [R["orange"][4], R["yellow"][4], R["yellow"][5]]),
        (26, 11, [R["maple"][3], R["rooftile"][4], R["orange"][4]]),
        (32, 13, [R["maple"][2], R["maple"][3], R["rooftile"][4]]),
        (10, 18, [R["rooftile"][3], R["orange"][4], R["yellow"][4]]),
        (36, 18, [R["cha"][1], R["maple"][2], R["rooftile"][3]]),
        (14, 24, [R["maple"][1], R["maple"][3], R["orange"][3]]),
        (31, 24, [R["cha"][1], R["maple"][2], R["maple"][3]]),
    ]
    for idx, (lx, ly, pal) in enumerate(leaf_accents):
        draw_leaf_tuft(c, lx, ly, pal, idx)

    # Warm smoldering ember heart in center (x=17..31, y=14..22) — vivid glowing crimson/orange/gold fire!
    c.ellipse(24.0, 18.0, 6.6, 3.5, R["darkwood"][1])
    c.ellipse(24.0, 18.0, 5.4, 2.7, R["red"][2])
    c.ellipse(24.0, 18.0, 3.8, 1.9, R["orange"][4])
    # Charred twigs
    c.line(18, 20, 29, 16, R["darkwood"][0], 1)
    c.line(20, 16, 28, 20, R["darkwood"][1], 1)
    # Bright smoldering coals & tiny lick of warm flame in center
    coals = [
        (22, 17, R["orange"][5]), (23, 17, R["yellow"][5]), (24, 17, R["yellow"][5]),
        (23, 16, R["orange"][5]), (24, 16, R["yellow"][4]), (25, 17, R["orange"][4]),
        (21, 18, R["red"][3]), (22, 18, R["orange"][4]), (24, 18, R["yellow"][5]),
        (26, 18, R["orange"][5]), (27, 18, R["red"][4]), (23, 19, R["orange"][4]),
    ]
    for ex, ey, ecol in coals:
        c.set(ex, ey, ecol)

    # Two distinct shiny aluminum-foil-wrapped sweet potato packets tucked on left & right of embers
    # Left foil packet (x=15..19, y=18..20)
    c.rect(15, 18, 19, 20, R["steel"][4])
    c.hline(16, 18, 18, R["coolwhite"][5])
    c.set(15, 19, R["steel"][5])
    c.set(17, 19, R["steel"][2])  # foil crinkle
    c.hline(16, 19, 20, R["steel"][2])

    # Right foil packet (x=27..31, y=19..21)
    c.rect(27, 19, 31, 21, R["steel"][4])
    c.hline(28, 30, 19, R["coolwhite"][5])
    c.set(27, 20, R["steel"][5])
    c.set(29, 20, R["steel"][2])
    c.hline(27, 30, 21, R["steel"][2])

    # Rustic grey hearth stones edging front perimeter
    for sx, sy, sw, sh in ((8, 24, 4, 3), (13, 26, 4, 3), (33, 26, 4, 3), (38, 23, 4, 3)):
        c.rect(sx, sy, sx + sw - 1, sy + sh - 1, R["stone"][2])
        c.hline(sx, sx + sw - 1, sy, R["stone"][5])
        c.set(sx + sw - 1, sy + sh - 1, R["stone"][1])

    # Freshly roasted purple-red sweet potato broken open golden on front edge
    c.rect(20, 25, 24, 27, R["maple"][3])
    c.hline(21, 23, 25, R["maple"][4])
    c.set(24, 26, R["yellow"][5])
    c.set(23, 26, R["orange"][4])

    # Stray fallen leaves around ground perimeter
    for sx, sy, scol in (
        (5, 22, R["orange"][4]), (6, 22, R["yellow"][4]),
        (42, 21, R["maple"][3]), (43, 22, R["rooftile"][4]),
        (10, 28, R["yellow"][4]), (26, 29, R["orange"][4]), (31, 28, R["maple"][4]),
    ):
        c.set(sx, sy, scol)

    # Gentle opaque smoke wisps curling upward from embers (y=2..14)
    smoke_pts = [
        (24, 14, R["stone"][5]), (24, 13, R["cream"][5]), (25, 12, R["white"][4]),
        (24, 11, R["cream"][5]), (23, 10, R["white"][5]), (22, 9, R["stone"][5]),
        (23, 8, R["cream"][5]), (24, 7, R["white"][5]), (25, 6, R["cream"][4]),
        (24, 5, R["white"][4]), (23, 4, R["stone"][6]), (22, 3, R["white"][5]),
    ]
    for sx, sy, scol in smoke_pts:
        c.set(sx, sy, scol)

    return c.save("jp-j20-leaf-bonfire")


# ---------------------------------------------------------------------------
# 5. jp-j20-otsukimi-stand (48x32, 3x2, formClass A)
# ---------------------------------------------------------------------------
def gen_otsukimi_stand() -> Path:
    c = Canvas(48, 32)
    c.rect(5, 27, 45, 29, R["asphalt"][1])
    c.rect(7, 28, 43, 29, R["asphalt"][0])

    # Class A Low Wooden Moon-Viewing Table (x=4..34, 6px 3/4 top plane y=16..21)
    c.rect(8, 23, 9, 26, R["darkwood"][1])
    c.rect(29, 23, 30, 26, R["darkwood"][1])
    c.rect(4, 16, 34, 23, R["darkwood"][1])
    c.rect(5, 16, 33, 21, R["darkwood"][4])
    c.rect(6, 17, 32, 20, R["wood"][3])
    c.hline(5, 33, 16, R["cedar"][4])
    c.vline(5, 16, 21, R["cedar"][4])
    c.hline(4, 34, 22, R["cedar"][4])
    c.set(4, 22, R["darkwood"][1])
    c.set(34, 22, R["darkwood"][1])
    c.hline(5, 33, 23, R["darkwood"][2])
    for lx in (5, 31):
        c.rect(lx, 23, lx + 2, 28, R["wood"][2])
        c.vline(lx, 23, 28, R["cedar"][3])
        c.vline(lx + 2, 23, 28, R["darkwood"][1])

    # Unpainted Hinoki Cypress Sanbo (三宝) ceremonial offering stand
    c.rect(11, 16, 19, 19, R["cream"][3])
    c.vline(11, 16, 19, R["cream"][5])
    c.vline(19, 16, 19, R["cream"][1])
    c.rect(14, 17, 16, 18, R["darkwood"][2])
    c.rect(8, 12, 22, 15, R["cream"][2])
    c.rect(9, 12, 21, 14, R["cream"][5])
    c.hline(8, 22, 15, R["cream"][4])

    # White Pyramid of Tsukimi Dango Dumplings
    def draw_dango(dx: int, dy: int) -> None:
        c.rect(dx, dy, dx + 2, dy + 2, R["white"][5])
        c.set(dx, dy, R["white"][6])
        c.set(dx + 2, dy + 2, R["coolwhite"][2])
        c.set(dx + 1, dy + 2, R["white"][3])
        c.set(dx + 2, dy + 1, R["white"][4])

    for bx in (11, 14, 17):
        c.rect(bx, 10, bx + 2, 11, R["coolwhite"][3])
    for dx in (10, 14, 18):
        draw_dango(dx, 11)
    for dx in (12, 16):
        draw_dango(dx, 8)
    draw_dango(14, 5)

    # Small ceramic dish on right of table with autumn persimmon & chestnut
    c.ellipse(28, 19.0, 4.2, 1.8, R["kuro"][2])
    c.ellipse(28, 18.7, 3.3, 1.3, R["kuro"][4])
    draw_persimmon_fruit(c, 25, 16, big=False)
    c.rect(29, 17, 30, 18, R["cha"][3])
    c.set(29, 17, R["cha"][5])
    c.set(30, 18, R["cream"][4])

    # Graceful arching green blades & feathery tapered golden-cream susuki pampas plumes
    blades = [
        (39, 17, 35, 9, R["moss"][3]),
        (39, 17, 37, 6, R["foliage"][3]),
        (40, 17, 42, 7, R["moss"][3]),
        (40, 17, 44, 11, R["foliage"][2]),
        (39, 17, 40, 4, R["moss"][4]),
    ]
    for x0, y0, x1, y1, bcol in blades:
        c.line(x0, y0, x1, y1, bcol, 1)

    plumes = [
        [(35, 9), (33, 7), (31, 7), (29, 8)],
        [(37, 6), (35, 4), (33, 4), (31, 5)],
        [(40, 4), (39, 2), (37, 2)],
        [(42, 7), (44, 5), (46, 5)],
        [(44, 11), (46, 9)],
    ]
    for pts in plumes:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0, x1, y1, R["cream"][6], 1)
            if i == 0:
                c.line(x0, y0 + 1, x1, y1 + 1, R["straw"][4], 1)
            else:
                c.set(x0, y0 + 1, R["straw"][4])

    # Glazed Indigo Ceramic Vase
    c.ellipse(39, 23.5, 4.2, 4.6, R["navy"][1])
    c.ellipse(38.7, 23.2, 3.2, 3.7, R["navy"][3])
    c.ellipse(37.6, 21.8, 1.5, 1.8, R["blue"][4])
    c.set(37, 21, R["glass"][5])
    c.rect(38, 17, 40, 19, R["navy"][2])
    c.hline(37, 41, 16, R["navy"][4])
    c.hline(38, 40, 17, R["navy"][0])
    c.hline(37, 41, 28, R["navy"][1])

    return c.save("jp-j20-otsukimi-stand")


# ---------------------------------------------------------------------------
# 6. jp-j20-harvest-crates (48x32, 3x2, formClass A)
# ---------------------------------------------------------------------------
def draw_wood_crate(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_h: int,
    fill_fn,
    label: bool = False,
) -> None:
    """Strict Class A 3/4 orthographic wooden harvest crate (vertical walls, parallel horizontal rims)."""
    c.rect(x0, y0, x1, y1, R["darkwood"][1])
    yt1 = y0 + top_h - 1
    c.rect(x0 + 1, y0 + 1, x1 - 1, yt1 - 1, R["darkwood"][2])
    c.hline(x0 + 1, x1 - 1, y0, R["cedar"][5])
    c.vline(x0, y0 + 1, yt1, R["cedar"][4])
    c.vline(x1, y0 + 1, yt1, R["wood"][2])

    fill_fn(c, x0 + 2, y0, x1 - 2, yt1 - 1)

    c.hline(x0, x1, yt1, R["cedar"][5])
    c.set(x0, yt1, R["darkwood"][1])
    c.set(x1, yt1, R["darkwood"][1])
    c.hline(x0 + 1, x1 - 1, yt1 + 1, R["darkwood"][2])

    yf0 = yt1 + 2
    mid_gap = (yf0 + y1) // 2
    for yy in range(yf0, y1):
        if yy == mid_gap:
            c.hline(x0 + 1, x1 - 1, yy, R["darkwood"][1])
        else:
            tone = R["cedar"][4] if yy in (yf0, mid_gap + 1) else R["cedar"][3]
            if yy == y1 - 1:
                tone = R["wood"][2]
            c.hline(x0 + 1, x1 - 1, yy, tone)

    for cx in (x0 + 1, x0 + 2, x1 - 2, x1 - 1):
        for yy in range(yf0, y1):
            c.set(cx, yy, R["wood"][3] if cx < (x0 + x1) // 2 else R["wood"][2])
    for nx in (x0 + 1, x1 - 1):
        c.set(nx, yf0 + 1, R["darkwood"][1])
        c.set(nx, y1 - 2, R["darkwood"][1])

    if label and (y1 - yf0) >= 6:
        lx0 = (x0 + x1) // 2 - 3
        c.rect(lx0, yf0 + 1, lx0 + 5, yf0 + 4, R["cream"][5])
        c.rect(lx0 + 2, yf0 + 2, lx0 + 3, yf0 + 3, R["red"][3])


def gen_harvest_crates() -> Path:
    c = Canvas(48, 32)
    c.rect(3, 27, 46, 30, R["asphalt"][1])
    c.rect(5, 28, 44, 30, R["asphalt"][0])

    # 1. Back-right stacked crate brimming with Golden Japanese Pears
    def fill_pears(cv: Canvas, xa: int, ya: int, xb: int, yb: int) -> None:
        cv.rect(xa, ya + 2, xb, yb, R["straw"][2])
        pear_centers = [
            (xa, ya + 2), (xa + 3, ya + 1), (xa + 7, ya + 1), (xa + 11, ya + 1), (xa + 14, ya + 2),
            (xa + 2, ya + 4), (xa + 5, ya + 3), (xa + 9, ya + 4), (xa + 12, ya + 3), (xa + 14, ya + 4),
        ]
        for px, py in pear_centers:
            cv.rect(px, py, px + 2, py + 2, R["yellow"][3])
            cv.set(px, py, R["yellow"][5])
            cv.set(px + 1, py, R["yellow"][4])
            cv.set(px + 2, py + 2, R["straw"][2])
            cv.set(px + 1, py - 1, R["darkwood"][2])

    draw_wood_crate(c, 19, 4, 39, 20, 7, fill_pears, label=False)

    # 2. Front-left crate overflowing with glossy Crimson Apples
    def fill_apples(cv: Canvas, xa: int, ya: int, xb: int, yb: int) -> None:
        cv.rect(xa, ya + 2, xb, yb, R["maple"][1])
        apples = [
            (xa, ya + 2), (xa + 4, ya + 1), (xa + 8, ya + 1), (xa + 12, ya + 1), (xa + 14, ya + 2),
            (xa + 2, ya + 4), (xa + 6, ya + 3), (xa + 10, ya + 4), (xa + 13, ya + 4),
        ]
        for idx, (ax, ay) in enumerate(apples):
            cv.rect(ax, ay, ax + 2, ay + 2, R["red"][3])
            cv.set(ax, ay, R["pink"][5] if idx % 2 == 0 else R["orange"][5])
            cv.set(ax + 1, ay, R["red"][4])
            cv.set(ax + 2, ay + 2, R["maple"][1])
            cv.set(ax + 1, ay + 2, R["red"][2])
            if idx in (1, 6):
                cv.set(ax + 2, ay - 1, R["foliage"][4])

    draw_wood_crate(c, 3, 10, 23, 28, 7, fill_apples, label=True)

    # 3. Front-right crate heaped with glossy Mahogany Chestnuts & Spiky Burs
    def fill_chestnuts(cv: Canvas, xa: int, ya: int, xb: int, yb: int) -> None:
        cv.rect(xa, ya + 2, xb, yb, R["cha"][1])
        nuts = [
            (xa, ya + 2), (xa + 3, ya + 1), (xa + 7, ya + 1), (xa + 11, ya + 1), (xa + 14, ya + 2),
            (xa + 2, ya + 3), (xa + 5, ya + 3), (xa + 9, ya + 3), (xa + 12, ya + 3), (xa + 14, ya + 3),
        ]
        for idx, (nx, ny) in enumerate(nuts):
            if idx in (2, 8):
                cv.rect(nx, ny, nx + 2, ny + 2, R["straw"][3])
                cv.set(nx, ny, R["straw"][5])
                cv.set(nx + 1, ny + 1, R["cha"][3])
                cv.set(nx + 2, ny, R["moss"][3])
            else:
                cv.rect(nx, ny, nx + 2, ny + 2, R["cha"][2])
                cv.set(nx, ny, R["cha"][5])
                cv.set(nx + 1, ny, R["cha"][3])
                cv.set(nx + 1, ny + 2, R["cream"][4])

    draw_wood_crate(c, 25, 13, 45, 29, 6, fill_chestnuts, label=False)

    # 2 loose shiny crimson apples resting on ground between crates
    for ax, ay in ((20, 26), (23, 27)):
        c.rect(ax, ay, ax + 2, ay + 2, R["red"][3])
        c.set(ax, ay, R["orange"][5])
        c.set(ax + 2, ay + 2, R["maple"][1])

    return c.save("jp-j20-harvest-crates")


# ---------------------------------------------------------------------------
# 7. jp-j20-warabochi-stk (48x48, 3x3, formClass B)
# ---------------------------------------------------------------------------
def gen_warabochi_stk() -> Path:
    c = Canvas(48, 48)
    c.ground_shadow(25.0, 42.0, 16.5, 4.2)

    # Center wooden pole tip rising at apex
    c.rect(23, 3, 24, 6, R["wood"][3])
    c.set(23, 3, R["cedar"][5])
    c.set(24, 3, R["cedar"][4])

    # Conical golden rice-straw sheaf stack built in 4 thatched tiers
    tiers = [
        (6, 14, 3.0, 7.5),
        (14, 23, 6.8, 11.5),
        (23, 33, 10.6, 15.0),
        (33, 42, 14.0, 17.5),
    ]
    cx = 23.5
    for t_idx, (ya, yb, r_top, r_bot) in enumerate(tiers):
        for y in range(ya, yb + 1):
            t = (y - ya) / max(1, yb - ya)
            half_w = r_top + (r_bot - r_top) * t
            x0 = int(round(cx - half_w))
            x1 = int(round(cx + half_w))
            for x in range(x0, x1 + 1):
                rel = (x - cx) / max(1.0, half_w)
                ray = int(round((x - cx) * 1.65 / max(0.42, (y - 2) / 26.0)))
                groove = (ray % 2 == 0)
                deep_groove = (ray % 4 == 0)
                if x == x0 or x == x1:
                    col = R["straw"][0] if rel > 0 else R["straw"][1]
                elif rel < -0.42:
                    col = R["straw"][3] if deep_groove else (R["straw"][4] if groove else R["cream"][5])
                elif rel < -0.04:
                    col = R["straw"][2] if deep_groove else (R["straw"][4] if groove else R["straw"][5])
                elif rel < 0.36:
                    col = R["straw"][2] if groove else R["straw"][4]
                elif rel < 0.72:
                    col = R["straw"][1] if groove else R["straw"][2]
                else:
                    col = R["straw"][0] if groove else R["straw"][1]

                if y == yb:
                    if (x + t_idx) % 2 == 0:
                        c.set(x, y + 1, R["straw"][0] if rel > 0.2 else R["straw"][2])
                    else:
                        col = R["straw"][1] if rel > 0 else R["straw"][3]
                c.set(x, y, col)
        if t_idx < 3:
            sh_w = int(round(r_bot - 0.5))
            for sx in range(int(round(cx - sh_w + 1)), int(round(cx + sh_w))):
                if (sx % 2) == 1:
                    c.set(sx, yb + 1, R["straw"][1] if sx < cx else R["straw"][0])

    # Tightly braided horizontal straw binding ropes
    for ry, hw in ((10, 5), (14, 7), (23, 11)):
        for x in range(int(cx - hw), int(cx + hw) + 1):
            rel = (x - cx) / max(1, hw)
            rcol = R["cedar"][5] if rel < -0.2 else (R["cedar"][3] if rel < 0.4 else R["wood"][2])
            if (x + ry) % 2 == 0 and abs(rel) < 0.85:
                rcol = R["straw"][4] if rel < 0 else R["straw"][2]
            c.set(x, ry, rcol)
            c.set(x, ry + 1, R["wood"][2] if rel > 0.2 else R["cedar"][2])
    c.rect(22, 10, 24, 12, R["straw"][4])
    c.set(22, 10, R["cream"][5])
    c.set(24, 12, R["wood"][2])

    for x in range(9, 39):
        if (x % 3) != 0:
            c.set(x, 42, R["darkwood"][1])

    # Small tied golden rice-straw sheaf resting at front-left base + paddy stubble
    c.rect(6, 39, 13, 42, R["straw"][3])
    c.hline(7, 12, 39, R["straw"][5])
    c.hline(6, 13, 42, R["straw"][1])
    c.vline(9, 39, 42, R["cedar"][3])

    for gx, gy in ((8, 43), (15, 44), (36, 43), (40, 41)):
        c.set(gx, gy, R["moss"][3])
        c.set(gx + 1, gy - 1, R["straw"][4])
        c.set(gx - 1, gy - 1, R["moss"][4])

    return c.save("jp-j20-warabochi-stk")


# ---------------------------------------------------------------------------
# 8. jp-j20-mountain-sign (32x48, 2x3, formClass A)
# ---------------------------------------------------------------------------
def gen_mountain_sign() -> Path:
    c = Canvas(32, 48)
    c.ground_shadow(16.5, 42.5, 11.0, 3.2)

    # Cohesive autumn mountain maple shrubs flanking the stone cairn (y=33..41)
    shrub_clusters = [
        (8, 37, [R["maple"][1], R["maple"][3], R["orange"][4]]),
        (11, 35, [R["maple"][2], R["rooftile"][4], R["yellow"][4]]),
        (9, 39, [R["maple"][1], R["maple"][3], R["rooftile"][4]]),
        (21, 35, [R["maple"][2], R["maple"][4], R["orange"][4]]),
        (24, 38, [R["cha"][1], R["maple"][2], R["orange"][3]]),
        (22, 39, [R["maple"][1], R["maple"][2], R["rooftile"][3]]),
    ]
    for idx, (bx, by, pal) in enumerate(shrub_clusters):
        draw_leaf_tuft(c, bx, by, pal, idx)

    # Square-hewn weathered cedar signpost
    c.rect(13, 7, 18, 42, R["darkwood"][1])
    c.vline(14, 8, 41, R["cedar"][4])
    c.vline(15, 8, 41, R["wood"][4])
    c.vline(16, 8, 41, R["wood"][3])
    c.vline(17, 8, 41, R["wood"][2])
    c.vline(15, 28, 35, R["cedar"][3])
    c.set(16, 31, R["darkwood"][2])

    # Class A 3/4 Miniature Pitched Wooden Post Cap
    c.rect(12, 4, 19, 7, R["darkwood"][1])
    c.hline(13, 18, 4, R["cedar"][6])
    c.hline(12, 19, 5, R["cedar"][5])
    c.hline(11, 20, 6, R["cedar"][4])
    c.hline(11, 20, 7, R["cedar"][5])
    c.set(11, 7, R["darkwood"][1])
    c.set(20, 7, R["darkwood"][1])
    c.hline(13, 18, 8, R["darkwood"][1])

    # Upper Directional Arrow Board pointing LEFT
    c.rect(6, 10, 20, 17, R["darkwood"][1])
    c.hline(6, 19, 10, R["cedar"][6])
    c.hline(6, 19, 11, R["cedar"][5])
    c.rect(6, 12, 19, 16, R["cedar"][3])
    c.hline(6, 19, 12, R["cedar"][4])
    c.vline(5, 11, 16, R["cedar"][4])
    c.set(5, 10, R["darkwood"][1])
    c.set(5, 17, R["darkwood"][1])
    c.vline(4, 12, 15, R["cedar"][4])
    c.set(4, 11, R["cedar"][6])
    c.set(4, 16, R["darkwood"][1])
    c.vline(3, 13, 14, R["cedar"][5])
    c.set(3, 12, R["darkwood"][1])
    c.set(3, 15, R["darkwood"][1])
    c.set(2, 13, R["darkwood"][1])
    c.set(2, 14, R["darkwood"][1])
    c.vline(4, 13, 14, R["red"][3])
    for kx in (8, 11, 14, 17):
        c.vline(kx, 13, 15, R["cream"][6])
        if kx in (8, 14):
            c.set(kx + 1, 14, R["cream"][5])

    # Lower Directional Arrow Board pointing RIGHT
    c.rect(11, 19, 25, 26, R["darkwood"][1])
    c.hline(12, 25, 19, R["cedar"][5])
    c.hline(12, 25, 20, R["cedar"][4])
    c.rect(12, 21, 25, 25, R["wood"][4])
    c.hline(12, 25, 21, R["cedar"][4])
    c.vline(26, 20, 25, R["wood"][4])
    c.set(26, 19, R["darkwood"][1])
    c.set(26, 26, R["darkwood"][1])
    c.vline(27, 21, 24, R["cedar"][4])
    c.set(27, 20, R["cedar"][5])
    c.set(27, 25, R["darkwood"][1])
    c.vline(28, 22, 23, R["red"][3])
    c.set(28, 21, R["darkwood"][1])
    c.set(28, 24, R["darkwood"][1])
    c.set(29, 22, R["darkwood"][1])
    c.set(29, 23, R["darkwood"][1])
    for kx in (14, 17, 20, 23):
        c.vline(kx, 22, 24, R["cream"][6])
        if kx in (14, 20):
            c.set(kx + 1, 22, R["cream"][5])

    # Mossy grey trail cairn stones bracing the post base
    cairn = [
        (8, 39, 5, 4, R["stone"][4]),
        (17, 38, 6, 5, R["stone"][3]),
        (12, 40, 6, 4, R["stone"][5]),
        (21, 41, 4, 3, R["stone"][2]),
    ]
    for sx, sy, sw, sh, top_c in cairn:
        c.rect(sx, sy, sx + sw - 1, sy + sh - 1, R["stone"][1])
        c.rect(sx + 1, sy + 1, sx + sw - 2, sy + sh - 2, R["stone"][3])
        c.hline(sx + 1, sx + sw - 2, sy, top_c)
    c.hline(9, 11, 39, R["moss"][3])
    c.hline(18, 20, 38, R["moss"][2])
    c.set(6, 43, R["maple"][4])
    c.set(7, 43, R["orange"][4])
    c.set(24, 43, R["yellow"][4])

    return c.save("jp-j20-mountain-sign")


# ---------------------------------------------------------------------------
# 9. jp-j20-bamboo-rake-w (48x32, 3x2, formClass A)
# ---------------------------------------------------------------------------
def gen_bamboo_rake_w() -> Path:
    c = Canvas(48, 32)
    c.rect(3, 23, 45, 25, R["asphalt"][1])
    c.rect(4, 24, 44, 25, R["asphalt"][0])
    c.ground_shadow(34.5, 27.5, 9.5, 2.6)
    c.ground_shadow(15.0, 27.5, 7.5, 2.0)

    # Class A Low Mossy Stone Garden Wall (6px 3/4 top coping y=4..9 + front stone courses y=10..23)
    c.rect(2, 4, 45, 23, R["stone"][0])
    c.rect(3, 4, 44, 9, R["stone"][4])
    c.hline(3, 44, 4, R["stone"][5])
    for jx in (11, 20, 30, 38):
        c.vline(jx, 4, 9, R["stone"][2])
        c.vline(jx + 1, 5, 9, R["stone"][5])
    c.hline(2, 45, 10, R["stone"][6])
    c.set(2, 10, R["stone"][0])
    c.set(45, 10, R["stone"][0])
    c.hline(3, 44, 11, R["stone"][1])

    courses = [
        (12, 15, [9, 17, 26, 35]),
        (16, 19, [6, 14, 22, 31, 40]),
        (20, 22, [10, 19, 28, 37]),
    ]
    for ya, yb, joints in courses:
        for yy in range(ya, yb + 1):
            tone = R["stone"][4] if yy == ya else (R["stone"][3] if yy < yb else R["stone"][2])
            c.hline(3, 44, yy, tone)
        if yb < 22:
            c.hline(3, 44, yb, R["stone"][1])
        for jx in joints:
            c.vline(jx, ya, yb, R["stone"][0])
            if jx + 1 <= 44:
                c.vline(jx + 1, ya, yb - 1, R["stone"][4])

    moss_patches = [(4, 5, 4, 2), (21, 7, 5, 2), (39, 5, 4, 3), (6, 15, 3, 2), (23, 19, 4, 2)]
    for mx, my, mw, mh in moss_patches:
        c.rect(mx, my, mx + mw - 1, my + mh - 1, R["moss"][2])
        c.hline(mx, mx + mw - 2, my, R["moss"][4])
    c.set(26, 6, R["maple"][4])
    c.set(27, 6, R["orange"][4])
    c.set(34, 8, R["yellow"][4])

    # Cast shadow of leaning bamboo rake on stone wall
    c.line(13, 5, 17, 20, R["stone"][1], 1)

    # Traditional Splayed Bamboo Garden Leaf Rake (kumade) leaning against left-center wall
    # Bamboo handle from (11, 2) down to neck (14, 17)
    c.line(11, 2, 14, 17, R["darkwood"][1], 3)
    c.line(11, 2, 14, 17, R["straw"][4], 1)
    c.line(12, 2, 15, 17, R["straw"][3], 1)
    for ny in (6, 11, 15):
        nx = 11 + (ny - 2) * 3 // 15
        c.hline(nx, nx + 1, ny, R["cedar"][3])

    # Graceful open triangular splayed bamboo fan tines (7 distinct tines with visible air/wall between them!)
    tine_ends = [8, 10, 12, 15, 17, 19, 21]
    for idx, tx in enumerate(tine_ends):
        tcol = R["straw"][5] if idx < 3 else R["straw"][4]
        c.line(14 + (1 if idx >= 4 else 0), 18, tx, 27, tcol, 1)
        # Curved rake claw tip at bottom
        c.set(tx, 28, R["cedar"][4])
        c.set(tx, 29, R["darkwood"][2])

    # Thin 1px woven bamboo spreader cross-tie at y=23 with tiny black twine knots
    c.hline(10, 19, 23, R["cedar"][3])
    for kx in (10, 13, 16, 19):
        c.set(kx, 23, R["kuro"][1])
    # Red twine collar at neck (y=17..18)
    c.rect(13, 17, 15, 18, R["red"][3])
    c.set(13, 17, R["red"][4])

    # Small raked pile of crimson & golden leaves caught at rake claws
    for lx, ly, lcol in (
        (9, 28, R["maple"][4]), (11, 29, R["orange"][4]),
        (14, 29, R["yellow"][4]), (18, 28, R["maple"][3]),
    ):
        c.set(lx, ly, lcol)

    # Woven Bamboo Harvest Basket overflowing with autumn leaves on foreground right
    for y in range(18, 29):
        inset = 1 if y >= 27 else 0
        for x in range(27 + inset, 43 - inset):
            if x in (27 + inset, 42 - inset) or y == 28:
                col = R["darkwood"][1]
            else:
                rel = (x - 34.5) / 7.5
                weave = ((x + y) % 2 == 0)
                if rel < -0.25:
                    col = R["straw"][4] if weave else R["cedar"][4]
                elif rel < 0.35:
                    col = R["straw"][3] if weave else R["cedar"][3]
                else:
                    col = R["cedar"][2] if weave else R["wood"][2]
            c.set(x, y, col)

    c.ellipse(34.5, 15.5, 8.5, 3.0, R["darkwood"][1])
    c.ellipse(34.5, 15.5, 7.5, 2.2, R["cedar"][4])
    basket_leaves = [
        (30, 14, [R["maple"][2], R["maple"][4], R["orange"][4]]),
        (34, 13, [R["orange"][3], R["yellow"][4], R["yellow"][5]]),
        (38, 14, [R["maple"][2], R["maple"][3], R["rooftile"][4]]),
        (32, 16, [R["rooftile"][3], R["orange"][4], R["yellow"][4]]),
        (36, 16, [R["maple"][3], R["maple"][4], R["orange"][4]]),
    ]
    for idx, (bx, by, pal) in enumerate(basket_leaves):
        draw_leaf_tuft(c, bx, by, pal, idx)
    for x in range(27, 43):
        ry = 18 if 29 <= x <= 40 else 17
        c.set(x, ry, R["straw"][4] if x < 36 else R["cedar"][3])
        c.set(x, ry + 1, R["darkwood"][2])

    return c.save("jp-j20-bamboo-rake-w")


# ---------------------------------------------------------------------------
# 10. jp-j20-acorn-pine-dc (48x32, 3x2, formClass C walkable ground decal)
# ---------------------------------------------------------------------------
def gen_acorn_pine_dc() -> Path:
    c = Canvas(48, 32)
    lobes = [
        (17.0, 16.0, 12.5, 8.5),
        (29.0, 15.5, 13.0, 9.0),
        (23.5, 19.5, 11.5, 7.5),
        (11.0, 19.0, 6.5, 4.8),
        (37.5, 18.5, 6.5, 4.8),
    ]
    for y in range(4, 29):
        for x in range(3, 45):
            best = 9.0
            for lx, ly, rx, ry in lobes:
                d = ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2
                if d < best:
                    best = d
            jag = 0.14 * math.sin(x * 1.9 + y * 2.7) + 0.08 * math.cos(x * 3.1 - y * 1.5)
            if best <= 1.0 + jag:
                pat = ((x // 2) * 5 + (y // 2) * 9 + (x + y) % 2) % 7
                if best > 0.84:
                    col = R["earth"][1] if pat < 4 else R["soil"][2]
                elif pat in (0, 1):
                    col = R["earth"][2]
                elif pat in (2, 3):
                    col = R["earth"][3]
                elif pat == 4:
                    col = R["soil"][3]
                else:
                    col = R["earth"][1]
                c.set(x, y, col)

    # Flat V-shaped dry russet pine needles across the mat
    needles = [
        (8, 15, 1), (13, 12, 0), (16, 18, 1), (21, 11, 0), (24, 17, 1),
        (27, 12, 0), (31, 19, 1), (34, 13, 0), (19, 23, 0), (29, 23, 1),
        (14, 22, 1), (36, 21, 0), (6, 20, 0), (41, 17, 1),
    ]
    for nx, ny, orient in needles:
        if orient == 0:
            c.line(nx, ny, nx + 3, ny - 1, R["earth"][4], 1)
            c.line(nx, ny, nx + 2, ny + 1, R["cha"][3], 1)
        else:
            c.line(nx, ny, nx - 3, ny - 1, R["earth"][4], 1)
            c.line(nx, ny, nx - 2, ny + 1, R["earth"][2], 1)

    # Small flat mossy twig & 2 russet oak leaves
    c.line(18, 15, 24, 13, R["wood"][2], 1)
    c.set(20, 14, R["moss"][2])
    c.set(21, 14, R["moss"][3])
    for ox, oy in ((15, 15), (33, 22)):
        c.rect(ox, oy, ox + 2, oy + 1, R["rooftile"][3])
        c.set(ox, oy, R["rooftile"][4])

    # 4 tiered brown pinecones
    def draw_pinecone(px: int, py: int) -> None:
        c.rect(px + 1, py, px + 2, py + 3, R["wood"][2])
        c.rect(px, py + 1, px + 3, py + 2, R["wood"][1])
        c.set(px + 1, py, R["cedar"][4])
        c.set(px, py + 1, R["cedar"][5])
        c.set(px + 2, py + 1, R["cedar"][3])
        c.set(px + 1, py + 2, R["cedar"][4])
        c.set(px + 3, py + 2, R["wood"][2])
        c.set(px + 2, py + 3, R["darkwood"][2])

    for px, py in ((11, 10), (28, 9), (21, 19), (36, 16)):
        draw_pinecone(px, py)

    # 6 miniature acorns (dark cupule cap + warm glossy nut)
    def draw_acorn(ax: int, ay: int, flip: bool = False) -> None:
        if not flip:
            c.rect(ax, ay, ax + 1, ay + 1, R["darkwood"][2])
            c.set(ax, ay, R["wood"][3])
            c.rect(ax + 1, ay + 1, ax + 2, ay + 2, R["cha"][4])
            c.set(ax + 1, ay + 1, R["orange"][4])
            c.set(ax + 2, ay + 2, R["cha"][2])
        else:
            c.rect(ax + 1, ay, ax + 2, ay + 1, R["darkwood"][2])
            c.set(ax + 1, ay, R["wood"][3])
            c.rect(ax, ay + 1, ax + 1, ay + 2, R["cha"][4])
            c.set(ax, ay + 1, R["orange"][4])
            c.set(ax + 1, ay + 2, R["cha"][2])

    for ax, ay, fl in (
        (17, 11, False), (24, 15, True), (9, 18, False),
        (32, 13, True), (27, 22, False), (39, 12, True),
    ):
        draw_acorn(ax, ay, fl)

    return c.save("jp-j20-acorn-pine-dc")


def build_preview_4x_with_1x_inset(out_preview: Path, pieces: Sequence[Path], cols: int = 5) -> None:
    """Render unobstructed 4x nearest-neighbor + 1x inset QA sheet into preview_4x.png."""
    cell_w, cell_h = 280, 312
    rows = (len(pieces) + cols - 1) // cols
    canvas = Image.new("RGBA", (cols * cell_w, rows * cell_h), (28, 32, 42, 255))
    draw = ImageDraw.Draw(canvas)
    for i, sp in enumerate(pieces):
        c_idx, r_idx = i % cols, i // cols
        x0, y0 = c_idx * cell_w, r_idx * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 22, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(42, 47, 60, 255),
            outline=(70, 78, 96, 255),
        )
        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        label = f"{i + 1}. {sp.stem} ({w}x{h})"
        draw.text((x0 + 8, y0 + 5), label[:36], fill=(230, 235, 245, 255))

        # Exact 4x nearest-neighbor render in main stage (y0+26 .. y0+292)
        im_4x = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - im_4x.width) // 2
        py = y0 + 24 + (cell_h - 32 - im_4x.height) // 2
        canvas.alpha_composite(im_4x, (px, py))

        # Dedicated 1x inset badge at top-right corner of cell (never overlaps 4x sprite)
        bx1 = x0 + cell_w - 10
        by0 = y0 + 26
        bx0 = bx1 - w - 6
        by1 = by0 + h + 6
        draw.rectangle([bx0, by0, bx1, by1], fill=(24, 28, 36, 255), outline=(92, 102, 124, 255))
        canvas.alpha_composite(im, (bx0 + 3, by0 + 3))
    canvas.save(out_preview)


def main() -> None:
    generators = [
        gen_persimmon_tree,
        gen_hoshigaki_rack,
        gen_yakiimo_cart,
        gen_leaf_bonfire,
        gen_otsukimi_stand,
        gen_harvest_crates,
        gen_warabochi_stk,
        gen_mountain_sign,
        gen_bamboo_rake_w,
        gen_acorn_pine_dc,
    ]
    written = [fn() for fn in generators]
    for p in written:
        im = Image.open(p)
        print(f"Generated {p.name:28s} -> {im.width}x{im.height}")


if __name__ == "__main__":
    main()
