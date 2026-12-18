#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for FM02 batch fm02_b10.

Slug: fm02_village_shops_craft / Batch: fm02_b10
Title: 농가 야외 정원·퍼걸러·바비큐·파티오 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + front elevation, top-left warm key light;
             formClass=C decal lies flat and walkable on ground).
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

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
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

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def ring(self, cx: float, cy: float, rx: float, ry: float, r_in_ratio: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        r2_min = r_in_ratio * r_in_ratio
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                d2 = dx * dx + dy * dy
                if r2_min <= d2 <= 1.0:
                    self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_rose_bloom(c: Canvas, cx: int, cy: int, kind: str = "pink", big: bool = True) -> None:
    """Crisp swirled pixel garden rose in pink, crimson, or creamy white."""
    pnk = R["pink"]
    red = R["red"]
    whi = R["white"]
    crm = R["cream"]
    yel = R["yellow"]

    if kind == "pink":
        out, shd, mid, lit, hi = pnk[1], pnk[2], pnk[3], pnk[4], pnk[5]
    elif kind == "crimson":
        out, shd, mid, lit, hi = red[0], red[1], red[3], red[4], pnk[4]
    else:  # white
        out, shd, mid, lit, hi = crm[1], crm[3], whi[4], whi[5], whi[6]

    if big:
        c.ellipse(cx, cy, 2.3, 2.0, out)
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, mid)
        c.px(cx - 1, cy - 1, lit)
        c.px(cx, cy - 1, hi)
        c.px(cx - 2, cy, lit)
        c.px(cx + 1, cy + 1, shd)
        c.px(cx, cy, yel[4] if kind == "white" else shd)
        c.px(cx + 1, cy - 1, lit)
    else:
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, out)
        c.px(cx - 1, cy - 1, hi)
        c.px(cx, cy - 1, lit)
        c.px(cx - 1, cy, lit)
        c.px(cx, cy, mid)
        c.px(cx + 1, cy, shd)


def draw_leaf_cluster(c: Canvas, cx: int, cy: int, rx: float, ry: float, seed: int = 0) -> None:
    """Sunlit top-left 3/4 foliage cluster with distinct leaf tips (no pillow shading)."""
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]

    c.ellipse(cx, cy, rx + 0.5, ry + 0.5, fol[0])
    c.ellipse(cx, cy, rx, ry, fol[2])
    c.ellipse(cx + 0.5, cy + 0.6, rx * 0.78, ry * 0.75, fol[1])
    c.ellipse(cx - 0.6, cy - 0.6, rx * 0.75, ry * 0.72, grn[3])
    c.ellipse(cx - 1.0, cy - 1.0, rx * 0.45, ry * 0.45, grn[4])
    c.px(int(cx - rx * 0.35), int(cy - ry * 0.4), grn[5])
    if seed % 2 == 0:
        c.px(int(cx + rx * 0.3), int(cy - ry * 0.25), mid[5])


# ---------------------------------------------------------------------------
# 1. fm-w02-pat-pergola (4x4 = 64x64, Class A)
# Airy cedar garden pergola overhead lattice draped in blooming green vines and blossoms.
# ---------------------------------------------------------------------------
def make_pat_pergola() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    stn = R["stone"]
    stl = R["steel"]
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    blu = R["blue"]
    nav = R["navy"]
    rft = R["rooftile"]
    whi = R["white"]

    # Ground contact shadows for 4 posts + airy dappled lattice shadow spots
    for sx0, sx1, sy in [(10, 16, 45), (49, 55, 45), (5, 13, 61), (53, 60, 61)]:
        c.hline(sx0, sx1, sy, wod[0])
        c.hline(sx0 + 1, sx1 - 1, sy - 1, wod[1])
    # Subtle dappled leaf/beam shadow tufts near post bases (keeps center airy & walkable)
    for dx, dy in [(15, 44), (16, 45), (48, 44), (11, 59), (12, 60), (51, 59), (52, 60)]:
        c.px(dx, dy, stn[1])

    # --- BACK POSTS (x=11..14, x=49..52, y=10..44) ---
    for px0 in (11, 49):
        # Stone plinth base (y=41..44)
        c.rect(px0 - 1, 41, px0 + 4, 44, stn[0])
        c.rect(px0, 41, px0 + 3, 43, stn[3])
        c.hline(px0, px0 + 2, 41, stn[5])
        # Cedar post shaft (slightly deeper shade for back plane depth)
        c.rect(px0, 10, px0 + 3, 40, wod[0])
        c.vline(px0 + 1, 11, 40, ced[3])
        c.vline(px0 + 2, 11, 40, wod[3])
        # Under-beam shadow band
        c.rect(px0 + 1, 11, px0 + 2, 14, wod[1])

    # Back diagonal knee braces
    for step in range(5):
        c.rect(15 + step, 16 - step, 16 + step, 17 - step, wod[2])
        c.px(15 + step, 16 - step, ced[3])
        c.rect(47 - step, 16 - step, 48 - step, 17 - step, wod[2])
        c.px(47 - step, 16 - step, ced[3])

    # --- BACK HEADER BEAM (x=7..56, y=8..12) ---
    c.rect(7, 8, 56, 12, wod[0])
    c.hline(8, 55, 8, ced[5])
    c.hline(8, 55, 9, ced[4])
    c.hline(8, 55, 10, ced[3])
    c.hline(8, 55, 11, wod[2])
    # Stepped carved corbel beam ends
    c.px(7, 12, None)
    c.px(56, 12, None)

    # --- 3/4 OVERHEAD LATTICE ROOF PLANE (y=5..24) ---
    # 7 angled front-to-back rafters fanning slightly in 3/4 perspective from back y=7 to front y=23
    rafter_pairs = [
        (11, 7),
        (18, 16),
        (25, 24),
        (32, 32),
        (39, 40),
        (46, 48),
        (52, 56),
    ]
    for bx, fx in rafter_pairs:
        c.line(bx - 1, 6, fx - 1, 24, wod[0])
        c.line(bx, 6, fx, 24, ced[5])
        c.line(bx + 1, 6, fx + 1, 24, ced[3])
        c.line(bx + 2, 6, fx + 2, 24, wod[1])
        # Projecting front rafter tails below/in front of front header (y=24..26)
        c.rect(fx - 1, 24, fx + 2, 26, wod[0])
        c.rect(fx, 24, fx + 1, 25, ced[5])
        c.px(fx, 26, ced[3])

    # 4 horizontal cross-purlins across the top lattice (creating crisp airy daylight grid cells!)
    for py in (7, 11, 15, 19):
        t = (py - 7) / 12.0
        lx = int(7 - t * 4)
        rx = int(56 + t * 4)
        c.hline(lx, rx, py - 1, wod[0])
        c.hline(lx + 1, rx - 1, py, ced[6] if py >= 15 else ced[5])
        c.hline(lx + 1, rx - 1, py + 1, flw[3])
        # Carved purlin tips
        c.px(lx, py, ced[4])
        c.px(rx, py, wod[2])

    # --- FRONT POSTS (x=6..10, x=53..57, y=23..60) ---
    for px0 in (6, 53):
        # Carved river-stone plinth base (y=56..60)
        c.rect(px0 - 1, 56, px0 + 5, 60, stn[0])
        c.rect(px0, 57, px0 + 4, 59, stn[3])
        c.hline(px0, px0 + 3, 56, stn[5])
        c.px(px0, 57, stn[5])
        c.px(px0 + 4, 59, stn[1])

        # Sturdy warm cedar post (5px wide: outline, highlight, mid, warm core, dark edge)
        c.rect(px0, 24, px0 + 4, 55, wod[0])
        c.vline(px0 + 1, 25, 55, ced[5])
        c.vline(px0 + 2, 25, 55, flw[4])
        c.vline(px0 + 3, 25, 55, wod[3])
        # Subtle wood grain knots & post collar shadow under front beam
        c.rect(px0 + 1, 25, px0 + 3, 27, wod[1])
        c.px(px0 + 2, 36, wod[2])
        c.px(px0 + 1, 46, ced[4])

    # Front diagonal timber knee braces (left & right)
    for step in range(7):
        # Left brace from (11, 33) up-right to (17, 27)
        c.rect(11 + step, 33 - step, 12 + step, 34 - step, wod[0])
        c.px(11 + step, 33 - step, ced[5])
        c.px(12 + step, 33 - step, flw[3])
        # Right brace from (52, 33) up-left to (46, 27)
        c.rect(51 - step, 33 - step, 52 - step, 34 - step, wod[0])
        c.px(51 - step, 33 - step, ced[4])
        c.px(52 - step, 33 - step, wod[2])

    # --- FRONT MAIN HEADER BEAM (x=2..61, y=21..25) ---
    c.rect(2, 21, 61, 25, wod[0])
    c.hline(3, 60, 21, ced[6])  # Crisp sunlit top edge
    c.hline(3, 60, 22, ced[5])
    c.hline(3, 60, 23, flw[4])
    c.hline(3, 60, 24, wod[3])
    # Carved stepped corbel tails on left & right ends
    c.px(2, 24, None)
    c.px(2, 25, None)
    c.px(3, 25, None)
    c.px(61, 24, None)
    c.px(61, 25, None)
    c.px(60, 25, None)
    # Re-draw crisp rafter tail caps sitting cleanly across front beam
    for _, fx in rafter_pairs:
        c.rect(fx - 1, 23, fx + 2, 26, wod[0])
        c.hline(fx, fx + 1, 23, ced[6])
        c.hline(fx, fx + 1, 24, ced[4])
        c.hline(fx, fx + 1, 25, cha[4])
    # Iron bolt plates where front posts meet beam
    for bx in (8, 55):
        c.rect(bx - 1, 22, bx, 23, stl[1])
        c.px(bx - 1, 22, stl[4])

    # --- TWINING WOODY VINES & OVERHEAD BLOOMING FOLIAGE ---
    # Twining woody vine trunks spiraling up front-left post and back-right post
    vine_left = [(7, 54), (8, 51), (9, 48), (8, 45), (7, 42), (8, 39), (9, 36), (8, 33), (7, 30), (8, 27)]
    for vx, vy in vine_left:
        c.px(vx, vy, cha[2])
        c.px(vx + 1, vy - 1, cha[4])
        if vy % 6 == 0:
            c.px(vx - 1, vy, grn[3])
            c.px(vx + 2, vy - 1, fol[3])
    vine_right = [(54, 53), (55, 49), (56, 45), (55, 41), (54, 37), (55, 33), (56, 29)]
    for vx, vy in vine_right:
        c.px(vx, vy, cha[2])
        c.px(vx + 1, vy - 1, wod[4])
        if vy % 8 == 1:
            c.px(vx - 1, vy, grn[4])

    # Lush overhead vine mats draped organically across ~60% of roof lattice (preserving airy wooden slats!)
    canopy_blobs = [
        (13, 18, 5.2, 3.4, 1),
        (20, 14, 5.8, 3.6, 2),
        (27, 10, 5.4, 3.2, 3),
        (25, 20, 4.6, 3.0, 4),
        (36, 12, 4.8, 3.0, 5),
        (45, 16, 5.6, 3.5, 6),
        (51, 20, 5.0, 3.2, 7),
        (10, 11, 4.0, 2.6, 8),
        (51, 9, 4.2, 2.7, 9),
    ]
    for cx, cy, rx, ry, sd in canopy_blobs:
        draw_leaf_cluster(c, cx, cy, rx, ry, seed=sd)

    # Trailing green vine tendrils & hanging wisteria / grape blossom clusters below front beam!
    hanging_racemes = [
        (15, 25, 6, "wisteria"),
        (23, 25, 8, "rose"),
        (27, 25, 5, "wisteria"),
        (42, 25, 7, "wisteria"),
        (48, 25, 6, "rose"),
        (34, 13, 5, "wisteria"),  # back-beam hanging cluster visible in archway depth!
        (21, 13, 4, "wisteria"),
    ]
    for hx, hy, length, hkind in hanging_racemes:
        # Leafy cap at top of cluster
        c.hline(hx - 1, hx + 1, hy, fol[1])
        c.px(hx - 1, hy, grn[4])
        c.px(hx, hy - 1, grn[5])
        if hkind == "wisteria":
            # Tapered lavender-blue & soft pink-lilac wisteria/grape raceme
            for dy in range(1, length + 1):
                y = hy + dy
                w = 1 if dy < length - 1 else 0
                for dx in range(-w, w + 1):
                    if (dx + dy) % 2 == 0:
                        col = blu[5] if dx <= 0 else nav[4]
                    else:
                        col = pnk[4] if dy <= 3 else nav[3]
                    c.px(hx + dx, y, col)
                if dy == 1:
                    c.px(hx - 1, y, whi[6])
            c.px(hx, hy + length + 1, nav[2])
        else:
            # Blooming pink & white climbing rose cluster spilling over front beam
            draw_rose_bloom(c, hx, hy + 1, kind="pink", big=True)
            c.px(hx, hy + 4, grn[3])
            c.px(hx + 1, hy + 5, fol[3])

    # Overhead blossoms nestled across the sunlit vine canopy
    for bx, by, bkind in [
        (13, 17, "pink"), (19, 13, "white"), (26, 9, "pink"),
        (24, 19, "crimson"), (37, 11, "pink"), (45, 15, "white"), (51, 19, "pink"),
    ]:
        draw_rose_bloom(c, bx, by, kind=bkind, big=False)

    # Charming fallen blossom petals beside front stone plinths
    c.px(12, 59, pnk[4])
    c.px(14, 58, pnk[5])
    c.px(50, 59, pnk[4])
    c.px(51, 57, whi[5])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w02-pat-bbq (3x2 = 48x32, Class A)
# Red-brick backyard charcoal grill sizzling with skewers beside a wooden prep shelf.
# ---------------------------------------------------------------------------
def make_pat_bbq() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    brk = R["brick"]
    aka = R["aka"]
    kin = R["kinari"]
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]
    cha = R["cha"]
    strw = R["straw"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    grn = R["green"]
    whi = R["white"]
    crm = R["cream"]

    # Ground contact shadow
    c.hline(4, 45, 30, wod[0])
    c.hline(5, 44, 29, stn[0])

    # --- MASONRY FOUNDATION SLAB (x=3..31, y=27..29) ---
    c.rect(3, 27, 31, 29, stn[0])
    c.hline(4, 30, 27, stn[5])
    c.hline(4, 30, 28, stn[3])
    c.px(30, 28, stn[2])

    # --- RED-BRICK HEARTH BODY (x=4..30, y=6..27) ---
    # Front brick elevation (y=15..26)
    c.rect(4, 15, 30, 26, brk[0])
    for y in range(15, 27):
        course = (y - 15) // 3
        is_mortar_h = ((y - 15) % 3 == 2)
        offset = 3 if (course % 2 == 1) else 0
        for x in range(5, 30):
            if is_mortar_h or ((x + offset) % 6 == 0):
                col = kin[2] if x < 25 else kin[1]
            else:
                # Subtle multi-brick terracotta variety + top-left brick highlight
                b_idx = ((x + offset) // 6 + course * 3) % 4
                if x >= 27:
                    col = brk[2]  # Right-side 3/4 shaded return
                elif (y - 15) % 3 == 0:
                    col = brk[5] if b_idx != 1 else aka[5]
                else:
                    col = brk[4] if b_idx != 2 else aka[4]
            c.px(x, y, col)

    # Central Arched Firewood Storage Alcove (x=11..23, y=19..26)
    for y in range(19, 27):
        for x in range(11, 24):
            if y == 19 and (x <= 12 or x >= 22):
                continue
            if y == 20 and (x == 11 or x == 23):
                continue
            c.px(x, y, wod[0])
    # Brick arch header accent above alcove
    c.hline(13, 21, 18, brk[5])
    c.px(12, 19, brk[5])
    c.px(22, 19, brk[3])

    # Split firewood logs neatly stacked inside alcove (showing golden cut end-grain!)
    log_ends = [(13, 25), (17, 25), (21, 25), (15, 23), (19, 23), (17, 21)]
    for lx, ly in log_ends:
        c.rect(lx - 1, ly - 1, lx + 1, ly + 1, cha[2])
        c.px(lx, ly, strw[4])
        c.px(lx - 1, ly, cha[6])
        c.px(lx, ly - 1, cha[5])

    # --- 3/4 BRICK BACKSPLASH & SIDE WIND-WALLS AROUND FIREBOX (x=4..30, y=5..15) ---
    # Back low brick wall (x=4..30, y=5..10)
    c.rect(4, 5, 30, 10, brk[0])
    c.hline(5, 29, 6, brk[6])   # Sunlit 3/4 top brick coping!
    c.hline(5, 29, 7, brk[5])
    for x in range(9, 28, 5):
        c.vline(x, 6, 7, kin[3])  # Mortar joints across coping top
    c.hline(5, 29, 8, brk[3])
    c.hline(5, 29, 9, brk[2])

    # Left & Right 3/4 brick side cheeks framing firebox (y=7..15)
    # Left cheek (x=4..8, y=7..15)
    c.rect(4, 7, 8, 15, brk[0])
    c.rect(5, 8, 7, 14, brk[5])
    c.vline(7, 9, 14, brk[4])
    c.hline(5, 7, 11, kin[3])
    # Right cheek (x=26..30, y=7..15)
    c.rect(26, 7, 30, 15, brk[0])
    c.rect(27, 8, 29, 14, brk[4])
    c.vline(29, 8, 14, brk[2])
    c.hline(27, 29, 11, kin[2])
    # Front brick sill lip below grill grate (x=5..29, y=15)
    c.hline(5, 29, 15, brk[5])
    c.hline(5, 29, 16, brk[3])

    # --- GLOWING CHARCOAL FIREBOX & SIZZLING SKEWERS (x=8..26, y=9..14) ---
    c.rect(8, 9, 26, 14, kur[0])
    # Glowing hot charcoal embers
    ember_map = [
        (10, 11, red[3]), (11, 12, aka[5]), (12, 11, ora[4]), (13, 13, red[4]),
        (15, 11, yel[4]), (16, 12, aka[6]), (17, 13, ora[5]), (18, 10, red[3]),
        (20, 12, aka[5]), (21, 11, yel[4]), (22, 13, red[3]), (24, 12, ora[4]),
        (14, 10, kur[2]), (19, 13, kur[2]), (23, 10, red[2]),
    ]
    for ex, ey, ecol in ember_map:
        c.px(ex, ey, ecol)

    # Stainless steel grill grate bars across top plane
    for gx in range(9, 26, 2):
        c.vline(gx, 9, 14, stl[3] if gx > 20 else stl[4])
    c.hline(8, 26, 9, stl[2])
    c.hline(8, 26, 14, stl[5])

    # 3 mouthwatering BBQ skewers sizzling diagonally/vertically on the grate!
    for sk_x, offset in [(11, 0), (17, 1), (22, 0)]:
        # Bamboo skewer stick tips poking out front/back
        c.px(sk_x, 8, strw[4])
        c.px(sk_x, 15, strw[5])
        # Colorful glazed meat, red bell pepper, green veggie, golden corn/onion!
        c.rect(sk_x - 1, 9, sk_x + 1, 10, cha[4] if offset == 0 else red[4])
        c.px(sk_x - 1, 9, cha[6] if offset == 0 else red[5])
        c.rect(sk_x - 1, 11, sk_x + 1, 11, grn[4])
        c.rect(sk_x - 1, 12, sk_x + 1, 13, red[3] if offset == 0 else cha[4])
        c.px(sk_x, 12, yel[4] if offset == 1 else aka[6])

    # Crisp rising sizzle smoke puffs (100% binary alpha, airy pixel wisps)
    for sx, sy, scol in [
        (12, 5, crm[4]), (13, 4, whi[5]), (12, 2, crm[3]),
        (18, 4, whi[6]), (19, 3, whi[5]), (18, 1, crm[4]),
        (23, 5, crm[3]), (24, 3, whi[5]),
    ]:
        c.px(sx, sy, scol)

    # --- ATTACHED CEDAR WOOD PREP SHELF ON RIGHT (x=30..45, y=11..29) ---
    # Timber legs (front-right x=42..44, back-right x=39..40)
    c.rect(39, 17, 41, 27, wod[0])
    c.vline(40, 17, 26, wod[2])
    c.rect(42, 16, 44, 29, wod[0])
    c.vline(43, 17, 28, ced[4])

    # Lower slatted utensil shelf (x=31..43, y=23..25)
    c.rect(31, 23, 43, 25, wod[0])
    c.hline(31, 42, 24, flw[3])
    # Steel BBQ tongs resting on lower shelf
    c.hline(33, 39, 23, stl[5])
    c.px(39, 22, stl[4])

    # 3/4 Slatted Cedar Prep Tabletop (x=30..45, y=11..17)
    c.rect(30, 11, 45, 17, wod[0])
    # 3 horizontal cedar planks on top plane
    c.hline(31, 44, 12, ced[6])
    c.hline(31, 44, 13, ced[5])
    c.hline(31, 44, 14, wod[2])  # Plank seam
    c.hline(31, 44, 15, ced[5])
    # Front fascia edge of shelf
    c.hline(31, 44, 16, flw[3])

    # Props on prep shelf: white ceramic dish with raw marinated cuts + red BBQ sauce bottle!
    # Sauce bottle at back-right (x=41..43, y=7..12)
    c.rect(41, 8, 43, 12, red[0])
    c.rect(41, 9, 42, 11, red[3])
    c.px(41, 9, red[4])
    c.px(42, 7, whi[6])  # Bottle cap
    # White ceramic prep plate at front-left of shelf (x=33..39, y=11..14)
    c.rect(33, 11, 39, 14, crm[1])
    c.rect(34, 11, 38, 13, whi[5])
    c.px(34, 11, whi[6])
    c.rect(35, 11, 37, 12, red[4])  # Seasoned meat slice
    c.px(36, 11, whi[5])            # Marbling fleck

    return c


# ---------------------------------------------------------------------------
# 3. fm-w02-pat-firepit (3x2 = 48x32, Class A)
# Circular fieldstone backyard firepit glowing with warm logs and flanked by benches.
# ---------------------------------------------------------------------------
def make_pat_firepit() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    flg = R["flagstone"]
    kur = R["kuro"]
    sol = R["soil"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    strw = R["straw"]
    red = R["red"]
    aka = R["aka"]
    ora = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    mos = R["moss"]

    # --- LEFT & RIGHT CURVED/ANGLED TIMBER GARDEN BENCHES ---
    # Left bench (x=2..11, y=9..27), angled inward toward firepit center
    c.ellipse(7, 25, 4.5, 2.2, wod[0])  # Contact shadow
    # Back-left log leg (x=5..7, y=14..20) & front-left log leg (x=3..6, y=20..26)
    c.rect(5, 14, 8, 20, wod[0])
    c.vline(6, 15, 19, wod[3])
    c.rect(3, 20, 6, 26, wod[0])
    c.vline(4, 21, 25, ced[3])
    c.vline(5, 21, 25, cha[4])  # Warm firelight on inner side of leg!

    # Left bench curved/angled plank seat (3/4 top plane y=9..22, front lip y=22..23)
    for y in range(9, 23):
        # Slight inward curve around firepit
        shift = 2 if y <= 11 else (1 if y <= 14 else (0 if y <= 19 else 1))
        lx = 2 + shift
        rx = 8 + shift
        c.hline(lx, rx, y, wod[0])
        if y == 9 or y == 22:
            if y == 22:
                c.hline(lx + 1, rx - 1, y, flw[2])
            continue
        for x in range(lx + 1, rx):
            if x == rx - 1:
                col = ora[4] if 12 <= y <= 19 else cha[6]  # Warm golden firelight rim!
            elif x == lx + 1:
                col = ced[5]  # Daylight outer bevel
            elif (x - lx) == 3:
                col = wod[2]  # Plank split seam
            else:
                col = flw[4] if y < 18 else flw[3]
            c.px(x, y, col)

    # Right bench (x=36..45, y=9..27), mirroring inward toward firepit
    c.ellipse(41, 25, 4.5, 2.2, wod[0])
    c.rect(39, 14, 42, 20, wod[0])
    c.vline(40, 15, 19, wod[2])
    c.rect(41, 20, 44, 26, wod[0])
    c.vline(42, 21, 25, cha[5])  # Inner firelight on leg
    c.vline(43, 21, 25, wod[2])

    for y in range(9, 23):
        shift = 2 if y <= 11 else (1 if y <= 14 else (0 if y <= 19 else 1))
        lx = 39 - shift
        rx = 45 - shift
        c.hline(lx, rx, y, wod[0])
        if y == 9 or y == 22:
            if y == 22:
                c.hline(lx + 1, rx - 1, y, flw[2])
            continue
        for x in range(lx + 1, rx):
            if x == lx + 1:
                col = ora[4] if 12 <= y <= 19 else cha[6]  # Warm golden firelight rim facing fire!
            elif x == rx - 1:
                col = wod[3]
            elif (x - lx) == 3:
                col = wod[2]
            else:
                col = ced[4] if y < 18 else flw[3]
            c.px(x, y, col)

    # Cozy folded red plaid camp blanket draped over front of right bench (x=39..43, y=17..22)
    c.rect(39, 17, 43, 22, red[0])
    c.rect(40, 17, 42, 21, red[3])
    c.px(40, 17, red[4])
    c.px(41, 18, aka[5])
    c.px(40, 19, red[1])
    c.px(42, 19, red[4])

    # --- CIRCULAR FIELDSTONE FIREPIT RING (cx=24, cy=18) ---
    cx, cy = 24, 18
    # Soft outer ground shadow & warm ash skirt
    c.ellipse(cx, cy + 2, 11.4, 7.6, stn[0])

    # Back-half river boulders (drawn BEFORE fire & logs so flames overlap back stones!)
    back_stones = [
        (16, 14, 2.5, 2.0), (19, 12, 2.6, 2.0), (23, 11, 2.8, 2.0),
        (27, 11, 2.6, 2.0), (30, 12, 2.6, 2.0), (33, 14, 2.4, 2.0),
        (14, 16, 2.3, 2.2), (34, 16, 2.3, 2.2),
    ]
    for sx, sy, srx, sry in back_stones:
        c.ellipse(sx, sy, srx + 0.6, sry + 0.6, stn[0])
        c.ellipse(sx, sy, srx, sry, stn[3])
        c.ellipse(sx - 0.5, sy - 0.5, srx * 0.6, sry * 0.55, stn[5])
        # Warm orange fire-glow catching the inner bottom face of back stones!
        iy = int(sy + sry - 0.4)
        c.hline(int(sx - 1), int(sx + 1), iy, ora[3])

    # Dark charcoal & glowing ember bed inside pit (cx=24, cy=17.5, rx=8.2, ry=4.6)
    c.ellipse(cx, 17.5, 8.2, 4.6, kur[0])
    c.ellipse(cx, 17.8, 7.2, 3.8, kur[1])
    c.ellipse(cx, 18.0, 5.8, 2.8, red[2])
    for ex, ey, ecol in [
        (19, 18, red[3]), (21, 19, aka[5]), (23, 19, yel[4]), (25, 19, ora[5]),
        (27, 18, aka[4]), (29, 17, red[3]), (22, 17, ora[4]), (26, 17, yel[4]),
    ]:
        c.px(ex, ey, ecol)

    # Crossed split campfire logs resting in the pit
    # Log 1: bottom-left (19, 19) -> top-right (28, 14)
    c.line(19, 19, 28, 14, wod[1])
    c.line(19, 18, 28, 13, cha[3])
    c.px(19, 18, strw[4])
    # Log 2: bottom-right (29, 19) -> top-left (20, 13)
    c.line(29, 19, 20, 13, wod[1])
    c.line(29, 18, 20, 12, cha[4])
    c.px(29, 19, cha[6])
    # Center teepee kindling stick
    c.line(24, 18, 24, 10, cha[2])

    # Lively pixelated campfire flames dancing above the logs (y=5..18)
    # Outer crimson/amber flame silhouette
    flame_px = [
        # Outer red/aka tongues
        (21, 16, red[3]), (27, 16, red[3]), (20, 15, aka[4]), (28, 15, aka[4]),
        (21, 14, aka[5]), (27, 14, aka[5]), (21, 13, red[4]), (26, 13, aka[5]),
        (22, 11, aka[5]), (26, 12, red[3]), (23, 9, aka[5]), (25, 10, aka[5]),
        (24, 7, red[4]), (21, 11, red[3]),
        # Mid bright orange flame body
        (22, 16, ora[4]), (26, 16, ora[4]), (22, 15, ora[5]), (26, 15, ora[4]),
        (22, 14, ora[5]), (25, 14, ora[5]), (23, 12, ora[5]), (25, 12, ora[4]),
        (23, 10, ora[5]), (24, 9, ora[5]), (24, 8, ora[4]),
        # Inner sunny yellow-gold core
        (23, 17, yel[4]), (24, 17, yel[5]), (25, 17, yel[4]),
        (23, 16, yel[5]), (24, 16, whi[6]), (25, 16, yel[5]),
        (23, 15, yel[5]), (24, 15, whi[6]), (25, 15, yel[4]),
        (23, 14, yel[4]), (24, 14, yel[5]),
        (24, 13, yel[5]), (24, 12, yel[4]), (24, 11, yel[5]),
        # Tiny rising sparks above flame tip!
        (22, 6, ora[5]), (25, 5, yel[5]), (23, 3, aka[5]),
    ]
    for fx, fy, fcol in flame_px:
        c.px(fx, fy, fcol)

    # Front-half chunky 3/4 river boulders (drawn AFTER pit interior so front rim overlaps embers!)
    front_stones = [
        (15, 19, 2.5, 2.3), (33, 19, 2.5, 2.3),
        (17, 21, 2.7, 2.4), (31, 21, 2.7, 2.4),
        (21, 23, 2.9, 2.5), (27, 23, 2.9, 2.5),
        (24, 24, 3.0, 2.5),
    ]
    for idx, (sx, sy, srx, sry) in enumerate(front_stones):
        # 3/4 vertical stone thickness (base shifted +1y)
        c.ellipse(sx, sy + 1, srx + 0.6, sry + 0.5, stn[0])
        c.ellipse(sx, sy + 0.8, srx, sry * 0.9, flg[1] if idx % 2 == 0 else stn[2])
        # Sunlit + firelit upper boulder crown
        c.ellipse(sx, sy - 0.3, srx * 0.9, sry * 0.75, stn[4] if idx % 2 == 0 else flg[3])
        c.px(int(sx - 1), int(sy - 1), cha[6] if abs(sx - 24) <= 7 else stn[5])
        c.px(int(sx), int(sy - 1), stn[5])
    # Tiny moss flecks at cool outer base of front stones
    c.px(16, 23, mos[3])
    c.px(30, 23, mos[2])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w02-pat-fnt (2x3 = 32x48, Class A)
# Mossy carved stone two-tier country garden fountain sparkling with falling water.
# ---------------------------------------------------------------------------
def make_pat_fnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    flg = R["flagstone"]
    con = R["concrete"]
    mos = R["moss"]
    fol = R["foliage"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    whi = R["white"]

    cx = 15.5

    # Ground contact shadow (y=44..46)
    c.ellipse(cx + 0.5, 42.5, 13.5, 4.2, stn[0])

    # --- LOWER BASIN CARVED STONE BASE & WALL (y=28..45) ---
    # Molded bottom stone plinth ring (y=39..45)
    c.ellipse(cx, 41.0, 12.2, 4.2, stn[0])
    c.ellipse(cx, 40.5, 11.4, 3.6, stn[2])

    # Cylindrical/octagonal fluted lower basin front wall (x=3..28, y=32..42)
    for y in range(32, 43):
        # Taper slightly toward plinth
        t = max(0.0, (y - 35) / 8.0)
        rx = 13.0 - t * 1.4
        ry = 4.6
        # Draw curved front band
        lx = int(math.ceil(cx - rx))
        rx_i = int(math.floor(cx + rx))
        for x in range(lx, rx_i + 1):
            nx = (x - cx) / rx
            y_curve = int(round(y + math.sqrt(max(0.0, 1.0 - nx * nx)) * 2.4))
            if y_curve > 44:
                continue
            if x == lx or x == rx_i or y == 42:
                col = stn[0]
            else:
                # Fluted vertical stone carving + top-left key lighting
                flute = (x % 4 == 0)
                if nx < -0.35:
                    col = stn[4] if not flute else stn[2]
                elif nx < 0.25:
                    col = stn[3] if not flute else flg[2]
                else:
                    col = stn[2] if not flute else stn[1]
            c.px(x, y_curve, col)

    # Lower Basin Broad 3/4 Top Rim Ellipse (cy=32, rx=13.5, ry=5.6)
    c.ellipse(cx, 32.0, 13.6, 5.8, stn[0])
    c.ellipse(cx, 32.0, 12.8, 5.0, stn[4])
    # Top-left sunlit stone rim crescent
    c.ring(cx - 0.4, 31.7, 12.6, 4.8, 0.78, stn[5])
    c.px(6, 30, con[6])
    c.px(7, 29, con[6])
    # Inner shaded basin wall lip
    c.ellipse(cx, 32.2, 10.6, 3.8, stn[1])

    # Sparkling Turquoise-Blue Water Pool in Lower Basin (cy=32.5, rx=10.2, ry=3.4)
    c.ellipse(cx, 32.6, 10.2, 3.4, gls[2])
    c.ellipse(cx, 32.7, 9.2, 2.9, gls[3])
    c.ellipse(cx - 0.5, 32.6, 7.6, 2.3, tea[3])
    # Concentric sparkling water ripple ring
    c.ring(cx, 32.6, 8.2, 2.5, 0.80, gls[5])
    c.ring(cx, 32.6, 4.8, 1.5, 0.72, gls[6])

    # Lush green moss patches clinging organically to the weathered lower stone rim & wall!
    moss_clusters = [
        (5, 34), (6, 35), (7, 35), (6, 36),
        (11, 37), (12, 37), (12, 38), (13, 38),
        (21, 36), (22, 36), (23, 35), (22, 37),
        (9, 42), (10, 43), (20, 43), (21, 42),
    ]
    for idx, (mx, my) in enumerate(moss_clusters):
        c.px(mx, my, mos[4] if idx % 3 == 0 else (mos[3] if idx % 2 == 0 else fol[2]))

    # --- CENTRAL BALUSTER PEDESTAL (x=12..19, y=21..32) ---
    c.rect(12, 22, 19, 32, stn[0])
    c.rect(13, 22, 18, 31, stn[3])
    c.vline(13, 23, 31, stn[5])
    c.vline(14, 23, 31, stn[4])
    c.vline(18, 23, 31, stn[1])
    # Carved waist ring on pedestal (y=27..28)
    c.hline(12, 19, 27, stn[5])
    c.hline(12, 19, 28, stn[2])
    # Foam collar around pedestal base in water
    c.hline(11, 20, 32, gls[5])
    c.px(12, 33, whi[6])
    c.px(19, 33, whi[5])

    # --- UPPER TIER SCALLOPED STONE BOWL (cy=18.5, rx=8.2, ry=3.5, y=15..23) ---
    # Under-bowl curved belly (y=19..23)
    c.ellipse(cx, 20.2, 6.8, 2.8, stn[0])
    c.ellipse(cx, 19.8, 6.0, 2.3, stn[2])
    c.px(12, 21, mos[3])
    c.px(18, 21, mos[2])

    # Upper bowl rim & water pool
    c.ellipse(cx, 18.0, 8.4, 3.5, stn[0])
    c.ellipse(cx, 18.0, 7.6, 2.9, stn[5])
    c.ellipse(cx + 0.5, 18.2, 7.2, 2.6, stn[4])
    c.ellipse(cx, 18.2, 6.2, 2.0, gls[3])
    c.ellipse(cx - 0.3, 18.2, 5.0, 1.5, gls[5])
    c.px(12, 18, whi[6])
    c.px(19, 18, whi[5])

    # --- TOP CARVED FINIAL & BUBBLING WATER PLUME (x=13..18, y=3..18) ---
    # Upper baluster stem & pinecone finial (y=8..18)
    c.rect(13, 11, 18, 18, stn[0])
    c.rect(14, 11, 17, 17, stn[3])
    c.vline(14, 11, 17, stn[5])
    c.vline(17, 11, 17, stn[2])
    c.px(15, 14, mos[3])
    # Finial acorn cap (y=8..10)
    c.rect(14, 8, 17, 10, stn[0])
    c.rect(14, 9, 16, 10, stn[5])
    c.px(15, 8, con[6])

    # Bubbling top water fountain jet (y=3..9) & upper cascade into 2nd bowl (y=6..18)
    jet_pixels = [
        (15, 3, whi[6]), (16, 3, gls[6]),
        (14, 4, gls[6]), (15, 4, whi[6]), (16, 4, whi[6]), (17, 4, gls[5]),
        (13, 5, gls[5]), (14, 5, whi[6]), (15, 5, gls[6]), (16, 5, whi[5]), (17, 5, gls[6]), (18, 5, gls[4]),
        (12, 6, gls[5]), (13, 7, whi[5]), (12, 8, gls[6]), (11, 10, gls[5]), (11, 12, whi[6]), (11, 14, gls[5]), (11, 16, gls[6]), (11, 18, whi[6]),
        (19, 6, gls[5]), (18, 7, gls[6]), (19, 8, whi[5]), (20, 10, gls[5]), (20, 12, gls[6]), (20, 14, whi[5]), (20, 16, gls[5]), (20, 18, whi[6]),
    ]
    for jx, jy, jcol in jet_pixels:
        c.px(jx, jy, jcol)

    # --- 4 SPARKLING WATERFALL RIBBONS CASCADING FROM UPPER BOWL TO LOWER POOL (y=19..33) ---
    streams = [
        (9, 19, 32),
        (13, 20, 33),
        (18, 20, 33),
        (22, 19, 32),
    ]
    for idx, (sx, y0, y1) in enumerate(streams):
        for y in range(y0, y1 + 1):
            if (y + idx) % 3 == 0:
                col = whi[6]
            elif (y + idx) % 3 == 1:
                col = gls[6]
            else:
                col = gls[4] if sx > 16 else blu[5]
            c.px(sx, y, col)
        # Frothy splash crown where stream hits lower water!
        c.px(sx - 1, y1, whi[6])
        c.px(sx + 1, y1, gls[6])
        c.px(sx, y1 + 1, whi[5])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w02-pat-arch (3x3 = 48x48, Class A)
# White-painted garden lattice archway covered in climbing pink and white roses.
# ---------------------------------------------------------------------------
def make_pat_arch() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    stn = R["stone"]
    wod = R["wood"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    pnk = R["pink"]
    red = R["red"]

    # Ground contact shadows under left & right trellis bases (walkable center path x=15..32 stays clear!)
    c.rect(5, 44, 15, 45, stn[1])
    c.rect(33, 44, 43, 45, stn[1])
    c.hline(5, 11, 46, stn[0])
    c.hline(37, 43, 46, stn[0])

    # --- BACK ARCH PLANE (3/4 depth offset: y shifted -4px, x inset by 4px -> x=9..38, y=3..40) ---
    # Back-left post (x=11..13, y=14..40) & Back-right post (x=34..36, y=14..40)
    for bpx in (11, 34):
        c.rect(bpx, 14, bpx + 2, 40, cwh[0])
        c.vline(bpx + 1, 15, 39, cwh[3])
        c.rect(bpx, 39, bpx + 2, 40, stn[2])  # Stone post shoe

    # Side diagonal white diamond trellis between front & back posts (left x=7..12, right x=35..40, y=16..42)
    for side_x0, side_x1 in [(7, 12), (35, 40)]:
        # Top & bottom side rails connecting front post (y=44) to back post (y=40)
        c.line(side_x0, 42, side_x1, 38, cwh[0])
        c.line(side_x0, 41, side_x1, 37, cwh[3])
        # Crisscross diagonal white lattice laths
        for y_base in range(18, 40, 5):
            c.line(side_x0, y_base + 3, side_x1, y_base - 1, cwh[2])
            c.line(side_x0, y_base - 1, side_x1, y_base + 3, cwh[4])

    # Back curved arch rib (spanning x=11..36, apex at y=4)
    for x in range(11, 37):
        nx = (x - 23.5) / 12.5
        ay = int(round(4 + (nx * nx) * 10.0))
        c.vline(x, ay, ay + 2, cwh[0])
        c.px(x, ay + 1, cwh[3])

    # 3/4 Overhead Cross-Purlins linking back arch rib to front arch rib!
    purlin_angles = [-0.85, -0.55, -0.25, 0.0, 0.25, 0.55, 0.85]
    for ang in purlin_angles:
        bx = int(round(23.5 + ang * 12.5))
        by = int(round(4 + (ang * ang) * 10.0))
        fx = int(round(23.5 + ang * 16.5))
        fy = int(round(8 + (ang * ang) * 11.0))
        c.line(bx, by, fx, fy, cwh[0])
        c.line(bx, by + 1, fx, fy + 1, whi[5])

    # --- FRONT WHITE ARCH POSTS & CURVED ARCH RIB (x=5..42, y=7..45) ---
    for fpx in (5, 39):
        # Post base plinth molding (y=42..45)
        c.rect(fpx - 1, 42, fpx + 4, 45, crm[0])
        c.rect(fpx, 43, fpx + 3, 44, whi[4])
        c.hline(fpx, fpx + 3, 42, whi[6])

        # Crisp white-painted square post (4px wide)
        c.rect(fpx, 17, fpx + 3, 41, crm[0])
        c.vline(fpx + 1, 18, 41, whi[6])  # Bright sunlit left face
        c.vline(fpx + 2, 18, 41, whi[4])  # Soft cool-white front/right plane
        # Decorative horizontal collar moldings at y=18
        c.rect(fpx - 1, 17, fpx + 4, 19, crm[0])
        c.hline(fpx, fpx + 3, 18, whi[6])

    # Front double-rimmed white curved arch vault (x=5..42, apex y=7..10, springing from y=18)
    for x in range(5, 43):
        nx = (x - 23.5) / 17.5
        ay = int(round(7 + (nx * nx) * 11.0))
        c.vline(x, ay, ay + 3, crm[0])
        c.px(x, ay + 1, whi[6])
        c.px(x, ay + 2, cwh[4])
        # Open radial spindle struts in upper arch spandrel
        if x in (10, 15, 20, 27, 32, 37):
            c.px(x, ay - 1, whi[5])
    # Keystone cap at center apex (x=22..25, y=6..10)
    c.rect(22, 6, 25, 10, crm[0])
    c.rect(23, 7, 24, 9, whi[6])

    # --- CLIMBING GREEN ROSE VINES & BLOOMING PINK / WHITE ROSES ---
    # Twining green rose canes climbing both lattice sides (leaving bottom post shoes & white diamond windows visible!)
    for side, sx in [(-1, 8), (1, 38)]:
        for vy in range(39, 16, -3):
            vx = sx + ((vy // 3) % 2) * (1 if side < 0 else -1)
            c.rect(vx - 1, vy - 1, vx + 1, vy, fol[1])
            c.px(vx - 1, vy - 1, grn[3])
            c.px(vx, vy - 1, grn[4])

    # Rich leafy rose garlands crowning left shoulder, upper vault, and right shoulder
    foliage_tufts = [
        (8, 33, 3.0, 2.5, 1),
        (9, 26, 3.4, 2.8, 2),
        (8, 19, 3.8, 3.0, 3),
        (13, 13, 4.4, 3.2, 4),
        (19, 9, 4.2, 2.8, 5),
        (29, 9, 4.5, 3.0, 6),
        (35, 13, 4.2, 3.2, 7),
        (39, 20, 3.8, 3.0, 8),
        (38, 28, 3.3, 2.6, 9),
        (39, 35, 2.8, 2.3, 10),
    ]
    for fx, fy, frx, fry, sd in foliage_tufts:
        draw_leaf_cluster(c, fx, fy, frx, fry, seed=sd)

    # Trailing green rose tendrils & buds dangling charmingly inside the arch curve (keeping walkway clear!)
    for tx, ty0, tlen in [(14, 15, 4), (19, 12, 4), (29, 12, 5), (34, 15, 4)]:
        for dy in range(tlen):
            c.px(tx, ty0 + dy, fol[2] if dy % 2 == 0 else grn[3])
        c.px(tx, ty0 + tlen, pnk[4])  # Dangling rosebud tip!

    # Generous clusters of layered pink, crimson, and creamy-white climbing roses!
    roses = [
        (8, 34, "pink", False),
        (10, 28, "white", True),
        (7, 23, "pink", True),
        (9, 18, "crimson", False),
        (12, 14, "pink", True),
        (16, 11, "white", True),
        (20, 8, "pink", True),
        (28, 8, "white", True),
        (32, 10, "pink", True),
        (36, 14, "crimson", True),
        (40, 19, "pink", True),
        (38, 25, "white", False),
        (40, 30, "pink", True),
        (38, 36, "pink", False),
    ]
    for rx, ry, rkind, rbig in roses:
        draw_rose_bloom(c, rx, ry, kind=rkind, big=rbig)

    # Tiny fallen rose petals at base of posts
    c.px(12, 44, pnk[4])
    c.px(14, 45, whi[5])
    c.px(35, 45, pnk[4])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w02-pat-planter (3x2 = 48x32, Class A)
# Slatted cedar trough planter overflowing with bright marigolds and trailing ivy.
# ---------------------------------------------------------------------------
def draw_marigold(c: Canvas, cx: int, cy: int, gold: bool = True, big: bool = True) -> None:
    """Plump ruffled golden-orange or sunny-yellow marigold pom-pom blossom."""
    aka = R["aka"]
    ora = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]

    if gold:
        out, shd, mid, lit, hi = aka[2], aka[4], aka[5], ora[4], yel[4]
    else:
        out, shd, mid, lit, hi = cha[3], ora[3], yel[3], yel[4], yel[5]

    if big:
        c.ellipse(cx, cy, 2.5, 2.2, out)
        c.rect(cx - 2, cy - 1, cx + 1, cy + 1, mid)
        c.px(cx - 1, cy - 2, lit)
        c.px(cx, cy - 2, hi)
        c.px(cx - 2, cy - 1, hi)
        c.px(cx - 1, cy - 1, lit)
        c.px(cx, cy, shd)  # Ruffled center dimple
        c.px(cx + 1, cy - 1, lit)
        c.px(cx + 1, cy + 1, shd)
    else:
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, out)
        c.px(cx - 1, cy - 1, hi)
        c.px(cx, cy - 1, lit)
        c.px(cx - 1, cy, lit)
        c.px(cx, cy, mid)
        c.px(cx + 1, cy, shd)


def make_pat_planter() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]
    stl = R["steel"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    tea = R["teal"]
    mid = R["midori"]

    # Ground contact shadow (x=4..44, y=29..30)
    c.hline(5, 44, 30, wod[0])
    c.hline(4, 43, 29, wod[1])

    # --- SLATTED CEDAR TROUGH PLANTER BOX (x=3..44, y=11..29) ---
    # 3/4 Top rim & rich potting soil bed (x=3..44, y=11..16)
    c.rect(3, 11, 44, 16, wod[0])
    c.hline(4, 43, 12, ced[5])  # Back top cedar rim
    c.rect(5, 13, 42, 15, sol[0])
    c.hline(6, 41, 14, sol[2])  # Rich dark soil visible between plant stems
    c.hline(4, 43, 15, ced[6])  # Bright sunlit front cedar lip!
    c.hline(4, 43, 16, ced[4])

    # Front Slatted Cedar Elevation (x=6..41, y=17..27)
    c.rect(6, 17, 41, 27, wod[0])
    # 3 distinct horizontal cedar slats with recessed dark grooves
    for sy0, sy1 in [(17, 19), (21, 23), (25, 26)]:
        c.hline(7, 40, sy0, ced[5] if sy0 == 17 else ced[4])
        for y in range(sy0 + 1, sy1 + 1):
            for x in range(7, 41):
                grain = ((x * 3 + y) % 11 == 0)
                if x >= 38:
                    col = flw[2]
                else:
                    col = flw[3] if grain else flw[4]
                c.px(x, y, col)
    # Recessed horizontal slat shadow channels at y=20 and y=24
    c.hline(7, 40, 20, wod[1])
    c.hline(7, 40, 24, wod[1])

    # Sturdy Left & Right Cedar Corner Posts with raised feet (x=3..6 and x=41..44, y=12..29)
    for px0, is_left in [(3, True), (41, False)]:
        c.rect(px0, 12, px0 + 3, 29, wod[0])
        c.hline(px0 + 1, px0 + 2, 12, ced[6])  # Beveled post cap
        c.vline(px0 + 1, 13, 28, ced[5] if is_left else ced[4])
        c.vline(px0 + 2, 13, 28, flw[4] if is_left else wod[3])
        # Blackened wrought-iron corner strap brackets at y=18 and y=25
        for by in (18, 25):
            c.hline(px0 + 1, px0 + 2, by, stl[1])
            c.px(px0 + (3 if is_left else 0), by, stl[2])
            c.px(px0 + 1, by, stl[4])  # Iron rivet glint

    # Center vertical cedar batten brace (x=23..24, y=17..27)
    c.rect(23, 17, 24, 27, wod[2])
    c.vline(23, 17, 26, ced[4])

    # --- LUSH HERBS, OVERFLOWING MARIGOLDS & TRAILING IVY ---
    # Back upright aromatic rosemary & sage herb spires (y=3..12)
    rosemary_spires = [9, 12, 22, 25, 36, 39]
    for rx in rosemary_spires:
        top_y = 3 if (rx % 2 == 1) else 4
        for y in range(top_y, 13):
            c.px(rx, y, tea[2] if y > 8 else tea[4])
            if y % 2 == 0:
                c.px(rx - 1, y, mid[5] if y < 7 else tea[3])
                c.px(rx + 1, y, fol[2])

    # Plump bushy basil & marigold foliage mound (y=6..15)
    mound_tufts = [
        (8, 11, 4.0, 2.8, 1),
        (15, 10, 4.8, 3.2, 2),
        (23, 10, 5.0, 3.2, 3),
        (31, 10, 4.8, 3.2, 4),
        (39, 11, 4.0, 2.8, 5),
    ]
    for mx, my, mrx, mry, sd in mound_tufts:
        draw_leaf_cluster(c, mx, my, mrx, mry, seed=sd)

    # Cascading variegated trailing ivy vines spilling over the front cedar rim down to y=26!
    ivy_trails = [
        [(12, 15), (11, 17), (12, 19), (11, 21), (10, 23), (11, 25)],
        [(15, 15), (16, 17), (15, 19), (16, 21)],
        [(31, 15), (32, 17), (31, 19), (32, 21), (33, 23), (32, 25)],
        [(35, 15), (36, 17), (35, 19), (36, 22)],
    ]
    for trail in ivy_trails:
        for idx, (ix, iy) in enumerate(trail):
            # Crisp 3-pixel heart/star ivy leaf with pale variegated edge
            c.px(ix, iy, fol[1])
            c.px(ix - 1, iy, grn[4] if idx % 2 == 0 else mid[6])
            c.px(ix + 1, iy, fol[3])
            c.px(ix, iy + 1, fol[0])  # Tiny shadow under leaf on wood slat

    # Vibrant golden-orange & sunny-yellow marigold blossoms overflowing the trough!
    marigolds = [
        (7, 11, True, False),
        (11, 9, False, True),
        (15, 12, True, True),
        (19, 8, True, True),
        (23, 12, False, True),
        (27, 8, False, True),
        (30, 12, True, True),
        (34, 9, True, True),
        (38, 12, False, False),
        (41, 10, True, False),
    ]
    for gx, gy, is_gold, is_big in marigolds:
        draw_marigold(c, gx, gy, gold=is_gold, big=is_big)

    return c


# ---------------------------------------------------------------------------
# 7. fm-w02-pat-lamp (1x2 = 16x32, Class A)
# Low fieldstone garden bollard topped with a warm glowing glass lantern.
# ---------------------------------------------------------------------------
def make_pat_lamp() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    stn = R["stone"]
    flg = R["flagstone"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    ora = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    whi = R["white"]
    mos = R["moss"]

    # Ground contact shadow at bottom (y=28..30)
    c.hline(3, 13, 30, stn[0])
    c.hline(2, 13, 29, stn[0])

    # --- STEPPED STONE FOOTING PLINTH (x=2..13, y=25..29) ---
    c.rect(2, 26, 13, 29, stn[0])
    c.hline(3, 12, 26, stn[5])
    c.hline(3, 12, 27, stn[3])
    c.hline(3, 12, 28, stn[2])
    c.px(11, 28, stn[1])
    # Tiny moss fleck on cool lower-right plinth corner
    c.px(10, 27, mos[3])
    c.px(11, 27, mos[2])

    # --- FIELDSTONE MASONRY BOLLARD SHAFT (x=3..12, y=15..25) ---
    c.rect(3, 15, 12, 25, stn[0])
    # Fitted irregular river-fieldstone blocks with mortar seams
    # Course 1 (y=16..18)
    c.rect(4, 16, 7, 18, stn[4])
    c.px(4, 16, stn[5])
    c.rect(9, 16, 11, 18, flg[2])
    c.px(9, 16, flg[3])
    # Mortar line y=19
    c.hline(4, 11, 19, stn[1])
    # Course 2 (y=20..22)
    c.rect(4, 20, 5, 22, flg[3])
    c.px(4, 20, stn[5])
    c.rect(7, 20, 11, 22, stn[3])
    c.px(7, 20, stn[4])
    c.vline(11, 20, 22, stn[2])
    # Mortar line y=23
    c.hline(4, 11, 23, stn[1])
    # Course 3 (y=24..25)
    c.rect(4, 24, 8, 25, stn[4])
    c.rect(10, 24, 11, 25, stn[2])

    # Warm downward lantern glow kissing the overhanging stone cap slab (x=2..13, y=13..15)
    c.rect(2, 13, 13, 15, stn[0])
    c.hline(3, 12, 13, cha[6])  # Warm amber light reflected on top of stone cap!
    c.px(3, 13, stn[6])
    c.hline(3, 12, 14, stn[4])
    c.px(12, 14, stn[2])

    # --- WROUGHT-IRON & GLOWING GLASS SOLAR LANTERN HEAD (x=3..12, y=2..12) ---
    # Iron lantern base collar (x=4..11, y=12)
    c.hline(4, 11, 12, kur[1])
    c.hline(5, 10, 12, kur[2])

    # Lantern glass housing + iron corner mullions (x=4..11, y=7..11)
    c.rect(4, 7, 11, 11, kur[1])
    # Warm glowing amber-gold lantern glass panes (x=5..10, y=7..11)
    c.rect(5, 7, 10, 11, ora[4])
    c.rect(6, 7, 9, 10, yel[4])
    c.rect(7, 8, 8, 10, yel[5])
    c.px(7, 9, whi[6])  # Brilliant warm solar filament core!
    c.px(8, 9, whi[6])
    c.px(5, 11, cha[5])
    c.px(10, 11, cha[5])
    # Center slender vertical iron mullion bar
    c.vline(4, 7, 11, kur[1])
    c.vline(11, 7, 11, kur[0])

    # 3/4 Pitched Iron Roof Hood with Embedded Blue-Teal Solar Panel (x=2..13, y=3..6)
    c.hline(2, 13, 6, kur[0])
    c.hline(3, 12, 6, kur[2])
    c.hline(3, 12, 5, kur[1])
    c.hline(4, 11, 4, kur[2])
    # Embedded glossy crystalline solar cell on the 3/4 top roof slope!
    c.hline(5, 9, 4, gls[4])
    c.px(5, 4, gls[6])
    c.hline(5, 10, 5, blu[3])
    c.px(6, 5, gls[5])
    c.px(8, 5, blu[4])
    # Top iron finial cap (x=7..8, y=2..3)
    c.hline(6, 9, 3, kur[1])
    c.px(7, 3, stl[4])
    c.px(7, 2, kur[2])
    c.px(8, 2, kur[1])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w02-pat-table (3x2 = 48x32, Class A)
# Delicate white wrought-iron garden table set with floral teacups and scones.
# ---------------------------------------------------------------------------
def make_pat_table() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    stn = R["stone"]
    pnk = R["pink"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]
    grn = R["green"]

    # Ground contact shadows under left chair, central table, right chair
    c.ellipse(9, 27, 4.8, 1.8, stn[1])
    c.ellipse(24, 28, 7.5, 2.2, stn[1])
    c.ellipse(39, 27, 4.8, 1.8, stn[1])

    # --- LEFT WHITE WROUGHT-IRON BISTRO CHAIR (x=3..14, y=6..28) ---
    # Slender curved cabriole iron legs (y=19..28)
    c.line(5, 19, 4, 27, cwh[1])
    c.px(4, 27, whi[5])
    c.line(8, 19, 8, 25, cwh[2])
    c.line(12, 20, 13, 27, cwh[1])
    c.px(12, 25, whi[5])
    c.line(10, 19, 11, 25, cwh[2])

    # Lacy oval scrollwork iron backrest (x=3..9, y=6..18, airy open holes inside!)
    c.ring(6.0, 11.5, 3.0, 5.2, 0.62, cwh[1])
    c.ring(5.8, 11.3, 2.7, 4.8, 0.65, whi[6])
    # Delicate heart-scroll iron filigree bars inside open backrest
    c.px(6, 9, whi[5])
    c.px(5, 11, cwh[3])
    c.px(7, 11, whi[5])
    c.px(6, 13, whi[6])
    # Top scroll finial curls
    c.px(5, 6, whi[6])
    c.px(7, 6, whi[5])

    # Round 3/4 chair seat frame + plush rose-pink seat cushion (x=5..14, y=16..20)
    c.ellipse(9.5, 18.5, 4.6, 2.3, cwh[0])
    c.ellipse(9.5, 18.3, 4.0, 1.8, whi[5])
    # Soft rose-pink seat pad
    c.ellipse(9.5, 17.7, 3.3, 1.4, pnk[2])
    c.ellipse(9.2, 17.5, 2.6, 1.0, pnk[4])
    c.px(8, 17, pnk[5])

    # --- RIGHT WHITE WROUGHT-IRON BISTRO CHAIR (x=33..44, y=6..28) ---
    # Slender curved iron legs
    c.line(35, 20, 34, 27, cwh[1])
    c.px(35, 25, whi[5])
    c.line(37, 19, 36, 25, cwh[2])
    c.line(42, 19, 43, 27, cwh[1])
    c.px(42, 26, cwh[4])
    c.line(39, 19, 39, 25, cwh[2])

    # Lacy oval scrollwork iron backrest on right (x=38..44, y=6..18)
    c.ring(41.5, 11.5, 3.0, 5.2, 0.62, cwh[1])
    c.ring(41.3, 11.3, 2.7, 4.8, 0.65, whi[5])
    c.px(41, 9, whi[6])
    c.px(40, 11, whi[5])
    c.px(42, 11, cwh[3])
    c.px(41, 13, whi[5])
    c.px(40, 6, whi[6])
    c.px(42, 6, whi[5])

    # Seat + rose-pink cushion
    c.ellipse(38.0, 18.5, 4.6, 2.3, cwh[0])
    c.ellipse(38.0, 18.3, 4.0, 1.8, whi[5])
    c.ellipse(38.0, 17.7, 3.3, 1.4, pnk[2])
    c.ellipse(37.7, 17.5, 2.6, 1.0, pnk[4])
    c.px(37, 17, pnk[5])

    # --- CENTRAL WHITE WROUGHT-IRON FILIGREE TEA TABLE (cx=24, y=9..29) ---
    # Graceful curved cabriole iron legs + lower circular stretcher ring (y=19..29)
    # Back legs
    c.line(20, 19, 19, 26, cwh[1])
    c.line(28, 19, 29, 26, cwh[1])
    # Circular iron stretcher ring at y=24..25
    c.ring(24.0, 24.5, 4.2, 1.6, 0.55, cwh[2])
    c.px(22, 24, whi[5])
    # Front curved legs with dainty curled feet
    c.line(18, 19, 17, 28, cwh[0])
    c.line(18, 20, 17, 27, whi[5])
    c.px(16, 28, whi[6])  # Outward scroll foot
    c.line(30, 19, 31, 28, cwh[0])
    c.line(30, 20, 31, 27, cwh[4])
    c.px(32, 28, cwh[3])

    # Round 3/4 White Filigree Tabletop (cx=24, cy=15, rx=10.2, ry=5.6)
    # 2px front rim thickness
    c.ellipse(24.0, 15.8, 10.2, 5.5, cwh[0])
    c.ellipse(24.0, 15.3, 9.8, 5.1, cwh[3])
    # Top sunlit white tabletop plane with pierced lace-lattice pattern
    c.ellipse(24.0, 14.5, 9.8, 5.0, whi[5])
    c.ring(24.0, 14.5, 9.6, 4.8, 0.82, whi[6])
    # Delicate pierced floral ironwork lattice dots across tabletop
    for y in range(11, 19):
        for x in range(16, 33):
            dx = (x - 24.0) / 8.2
            dy = (y - 14.5) / 3.9
            if dx * dx + dy * dy <= 1.0 and (x + y) % 2 == 0 and (x % 2 == 0):
                c.px(x, y, cwh[2])

    # --- FLORAL PORCELAIN TEA SERVICE & GOLDEN SCONES ON TABLETOP ---
    # 1. Floral Porcelain Teapot at center-back (x=21..26, y=8..14)
    c.ellipse(23.5, 11.8, 2.6, 2.2, crm[1])
    c.ellipse(23.3, 11.6, 2.0, 1.7, whi[6])
    c.px(23, 11, pnk[3])  # Tiny painted rose motif on teapot belly!
    c.px(24, 12, grn[4])  # Tiny painted leaf!
    # Spout on left (x=20, y=10..11), handle on right (x=26, y=10..12), gold finial lid (y=8..9)
    c.px(20, 11, whi[5])
    c.px(20, 10, whi[6])
    c.px(26, 10, cwh[3])
    c.px(26, 12, cwh[3])
    c.hline(23, 24, 9, whi[6])
    c.px(23, 8, yel[4])

    # 2. Two dainty floral teacups on saucers: front-left (18, 14) & mid-right (29, 13)
    for tcx, tcy in [(18, 14), (29, 13)]:
        c.hline(tcx - 1, tcx + 2, tcy + 1, crm[2])  # Saucer shadow
        c.hline(tcx - 1, tcx + 1, tcy, whi[6])      # Saucer rim
        c.rect(tcx, tcy - 1, tcx + 1, tcy, whi[5])  # Cup body
        c.px(tcx, tcy - 1, cha[5])                  # Warm amber tea inside cup!
        c.px(tcx + 1, tcy, pnk[4])                  # Tiny floral rose dot

    # 3. Scalloped plate of golden scones with strawberry jam & clotted cream (x=22..27, y=15..18)
    c.ellipse(24.5, 16.6, 3.0, 1.6, crm[1])
    c.ellipse(24.5, 16.4, 2.4, 1.2, whi[6])
    # Two plump golden scones
    c.rect(23, 15, 24, 16, cha[6])
    c.px(23, 15, yel[4])
    c.px(24, 15, red[3])  # Ruby strawberry jam dollop!
    c.rect(25, 15, 26, 16, cha[5])
    c.px(25, 15, whi[6])  # Clotted cream dab!

    return c


# ---------------------------------------------------------------------------
# 9. fm-w02-pat-cart (2x2 = 32x32, Class A)
# Two-wheeled wooden patio serving trolley with glass lemonade pitcher and berries.
# ---------------------------------------------------------------------------
def make_pat_cart() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]
    cha = R["cha"]
    stl = R["steel"]
    strw = R["straw"]
    gls = R["glass"]
    whi = R["white"]
    crm = R["cream"]
    yel = R["yellow"]
    red = R["red"]
    pnk = R["pink"]
    blu = R["blue"]
    nav = R["navy"]
    grn = R["green"]

    # Ground contact shadow (x=5..28, y=29..30)
    c.hline(6, 27, 30, wod[0])
    c.hline(7, 26, 29, wod[1])

    # --- BACK WHEEL PEEKING IN 3/4 DEPTH (cx=22, cy=22, r=3.8) ---
    c.ring(22.5, 22.0, 3.6, 3.4, 0.65, wod[1])
    c.px(22, 19, wod[3])

    # --- WOODEN TROLLEY FRAME, HANDLE & LOWER SHELF ---
    # Push handle bar extending on left (x=2..6, y=10..14)
    c.rect(2, 10, 4, 13, wod[0])
    c.px(3, 11, ced[6])
    c.px(3, 12, ced[4])
    c.hline(4, 6, 11, cha[5])  # Brass handle bracket
    c.hline(4, 6, 13, wod[2])

    # Back corner posts (x=8, x=25, y=13..24)
    c.vline(8, 14, 24, wod[2])
    c.vline(25, 14, 23, wod[2])

    # Lower Slatted Shelf (x=7..26, y=20..24)
    c.rect(7, 20, 26, 24, wod[0])
    c.hline(8, 25, 21, ced[4])
    c.hline(8, 25, 22, flw[3])
    c.hline(8, 25, 23, wod[3])

    # Props on Lower Shelf: woven straw napkin basket (x=10..15, y=17..21) + crisp green apples
    c.rect(10, 17, 15, 21, cha[2])
    c.rect(11, 18, 14, 20, strw[3])
    c.px(11, 18, strw[5])
    c.px(13, 19, strw[4])
    c.hline(11, 13, 17, whi[6])  # Folded white linen napkins peeking out!
    # Green orchard apple beside basket (x=16..18, y=19..21)
    c.rect(16, 19, 18, 21, grn[1])
    c.px(16, 19, grn[5])
    c.px(17, 19, grn[4])
    c.px(17, 20, grn[3])

    # Front-left turned wooden support leg (handle end rests cleanly on legs: x=6..8, y=15..29)
    c.rect(6, 15, 8, 29, wod[0])
    c.vline(7, 16, 28, ced[5])
    c.px(7, 29, stl[2])  # Iron foot tip

    # Front-right post down to wheel axle (x=25..27, y=15..25)
    c.rect(25, 15, 27, 25, wod[0])
    c.vline(26, 16, 24, ced[4])

    # --- UPPER 3/4 GALLERY SERVING TRAY (x=6..28, y=9..16) ---
    c.rect(6, 9, 28, 16, wod[0])
    # Back gallery rail
    c.hline(7, 27, 9, ced[5])
    # Warm honey-wood tray bed (x=7..27, y=10..14)
    c.rect(7, 10, 27, 14, flw[4])
    c.hline(7, 27, 12, flw[3])  # Plank seam
    # Sunlit front gallery rail & tray apron (y=14..16)
    c.hline(7, 27, 14, ced[6])
    c.hline(7, 27, 15, flw[3])
    # Brass corner accents
    c.px(7, 14, cha[7])
    c.px(27, 14, cha[6])

    # --- HERO SPOKED WOODEN PATIO WHEEL ON FRONT-RIGHT (cx=21.5, cy=25.0, r=4.6) ---
    wx, wy = 21.5, 25.0
    # Outer iron tire rim + warm cedar wooden wheel rim
    c.ring(wx, wy, 4.6, 4.6, 0.58, wod[0])
    c.ring(wx, wy, 4.1, 4.1, 0.62, ced[4])
    c.px(19, 22, ced[6])
    c.px(20, 21, ced[6])
    # 4 crisp wooden spokes (horizontal, vertical, diagonal hints)
    c.hline(19, 24, 25, ced[4])
    c.vline(21, 22, 28, ced[5])
    c.px(19, 23, flw[3])
    c.px(24, 27, wod[3])
    # Gleaming brass center hub
    c.rect(21, 24, 22, 26, cha[3])
    c.px(21, 24, yel[5])
    c.px(21, 25, cha[6])

    # --- SPARKLING GLASS LEMONADE PITCHER, GLASSES & BERRY BOWL ON TOP TRAY ---
    # 1. Tall Clear Glass Lemonade Pitcher (x=9..15, y=3..13)
    # Glass outline & handle on left (x=8, y=5..9)
    c.rect(9, 4, 14, 13, gls[2])
    c.px(8, 5, gls[4])
    c.vline(7, 6, 8, gls[5])
    c.px(8, 9, gls[3])
    # Pouring lip & clear upper glass neck (y=3..7)
    c.hline(10, 14, 3, whi[6])
    c.px(15, 4, whi[6])  # Pouring spout lip!
    c.rect(10, 4, 13, 7, gls[5])
    c.vline(10, 4, 7, whi[6])  # Crisp vertical glass reflection
    # Chilled sunny-yellow lemonade filling lower 2/3 of pitcher (y=7..12)
    c.rect(10, 7, 13, 12, yel[4])
    c.vline(10, 7, 12, yel[5])
    c.vline(13, 8, 12, cha[6])
    c.px(11, 8, whi[6])  # Floating ice cube glint!
    c.px(12, 9, yel[5])  # Lemon wheel slice!

    # 2. Two Chilled Lemonade Glasses with Striped Straws (x=16..19, y=7..13)
    c.rect(16, 7, 19, 13, gls[2])
    c.hline(17, 18, 8, whi[6])
    c.rect(17, 9, 18, 12, yel[4])
    c.px(17, 9, yel[5])
    # Cute pink-and-white striped party straw sticking up at (18, 5..7)
    c.px(18, 7, whi[6])
    c.px(19, 6, pnk[4])
    c.px(19, 5, whi[6])

    # 3. White Ceramic Bowl Heaped with Strawberries & Blueberries (x=20..26, y=8..14)
    # Ceramic bowl base (y=11..14)
    c.rect(20, 11, 26, 13, crm[1])
    c.hline(21, 25, 13, whi[4])
    c.hline(20, 26, 11, whi[6])
    c.hline(21, 25, 12, whi[5])
    # Plump red strawberries + deep indigo blueberries piled above rim (y=8..11)
    # Strawberries
    c.rect(21, 9, 22, 10, red[3])
    c.px(21, 9, red[4])
    c.px(21, 8, grn[4])  # Tiny green strawberry calyx!
    c.rect(24, 9, 25, 10, red[3])
    c.px(24, 9, pnk[4])
    c.px(25, 8, grn[4])
    # Blueberries nestled between strawberries
    c.px(23, 8, blu[4])
    c.px(23, 9, nav[2])
    c.px(22, 10, nav[3])
    c.px(26, 10, blu[3])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w02-pat-brick (3x3 = 48x48, Class C, decal=true)
# Walkable circular weathered terracotta-brick garden patio inlay.
# ---------------------------------------------------------------------------
def make_pat_brick() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    brk = R["brick"]
    aka = R["aka"]
    ora = R["orange"]
    rft = R["rooftile"]
    sol = R["soil"]
    ear = R["earth"]
    strw = R["straw"]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    mid = R["midori"]

    cx, cy = 23.5, 23.5
    r_outer = 21.6
    r_border_in = 17.2
    r_ring_in = 15.8
    r_center = 3.4

    for y in range(48):
        for x in range(48):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist > r_outer:
                continue

            # 1. Subtle 1px flush earthen bedding edge around outer circle (flat walkable Class C!)
            if dist > r_outer - 1.05:
                # Slight organic pebble tooth every few degrees
                ang_idx = int((math.atan2(dy, dx) + math.pi) * 12.0)
                if (x + y + ang_idx) % 13 == 0 and dist > r_outer - 0.55:
                    continue
                c.px(x, y, sol[0] if (dx + dy) > 0 else sol[1])
                continue

            # 2. Radial Soldier-Course Terracotta Header Brick Border Ring (17.2 < r <= 20.55)
            if dist > r_border_in:
                angle = math.atan2(dy, dx)  # -pi..pi
                # 28 radial tapered wedge bricks around the circle
                sector_f = (angle + math.pi) / (2.0 * math.pi) * 28.0
                sector_id = int(math.floor(sector_f))
                frac = sector_f - sector_id
                # Mortar joint between radial bricks or outer/inner ring mortar
                if frac < 0.13 or dist > r_outer - 1.55 or dist < r_border_in + 0.55:
                    col = ear[2] if (dx + dy) < 0 else sol[2]
                else:
                    variant = (sector_id * 5 + 3) % 4
                    base_ramp = aka if (variant % 2 == 0) else brk
                    # Subtle top-left bevel within each brick (flat ground illumination, zero pillowing)
                    if frac < 0.34 and (dx + dy) < 10:
                        col = base_ramp[5] if variant != 3 else ora[4]
                    elif frac > 0.80 or dist > r_outer - 2.3:
                        col = base_ramp[3]
                    else:
                        col = base_ramp[4] if variant != 1 else rft[3]
                c.px(x, y, col)
                continue

            # 3. Thin Limestone / River-Stone Accent Inlay Band (15.8 < r <= 17.2)
            if dist > r_ring_in:
                angle = math.atan2(dy, dx)
                seg = int(((angle + math.pi) / (2.0 * math.pi)) * 16.0)
                seg_frac = (((angle + math.pi) / (2.0 * math.pi)) * 16.0) - seg
                if seg_frac < 0.10:
                    col = sol[2]
                else:
                    col = stn[5] if (dx + dy < -4) else (stn[4] if (seg % 2 == 0) else strw[3])
                c.px(x, y, col)
                continue

            # 4. Small Carved Sandstone Compass Centerpiece Medallion (r <= 3.4)
            if dist <= r_center:
                if dist > r_center - 0.85:
                    col = sol[1]
                elif abs(x - 23.5) < 0.6 or abs(y - 23.5) < 0.6:
                    col = strw[4]
                else:
                    col = stn[5] if (dx + dy <= 0) else flg[3]
                c.px(x, y, col)
                continue

            # 5. Classic Interlocking Herringbone Terracotta Brick Weave (3.4 < r <= 15.8)
            # Crisp pixel-aligned herringbone tiling on a 3x6 / 6x3 stepped zig-zag grid:
            # Using diagonal step index s = (x // 3) + (y // 3)
            # Better yet: exact L-herringbone formula on pixel grid with 6x3 bricks!
            # In a standard pixel herringbone of 6x3 bricks (each cell 3x3):
            # Let gx = x // 3, gy = y // 3, lx = x % 3, ly = y % 3.
            # Diagonal band d = (gx - gy) % 4:
            #   d in (0, 1): horizontal brick spanning 2 cells (gx-d, gy) & (gx-d+1, gy) -> 6x3 px!
            #   d in (2, 3): vertical brick spanning 2 cells:
            #     Wait: let's verify full disjoint 2-domino herringbone tiling of Z^2!
            #     Domino herringbone tiling of grid cells (gx, gy):
            #       Let k = (gx + gy) % 4:
            #       - k == 0: horizontal domino (gx, gy) + (gx+1, gy) -> wait: at (gx+1, gy), k=1!
            #         Let's check ALL 4 residues of k = (gx - gy) % 4 or (gx + 2*gy) % 4!
            #         Let's test domino tiling of (gx, gy):
            #         In a herringbone domino tiling:
            #         Consider u = gx + gy, v = gx - gy.
            #         Actually, staircase herringbone on 1x2 dominoes:
            #         For each cell (gx, gy), let m = (gx - gy) % 4:
            #           m == 0: LEFT half of horizontal domino [(gx, gy), (gx+1, gy)] -> neighbor (gx+1, gy) has m = 1!
            #           m == 1: RIGHT half of horizontal domino [(gx-1, gy), (gx, gy)] -> matches m == 0!
            #           m == 2: TOP half of vertical domino [(gx, gy), (gx, gy+1)] -> wait: at (gx, gy+1), (gx - (gy+1)) % 4 = (m - 1) % 4 = 1 (COLLISION!).
            #         Let's fix! If vertical domino is [(gx, gy), (gx, gy-1)], at (gx, gy-1) m is (2 + 1) = 3!
            #         YES! Check EVERY cell (gx, gy) with m = (gx - gy) % 4:
            #           - m == 0: pairs with (gx + 1, gy), which has ((gx + 1) - gy) % 4 = 1!
            #           - m == 1: pairs with (gx - 1, gy), which has ((gx - 1) - gy) % 4 = 0!
            #           - m == 2: pairs with (gx, gy - 1), which has (gx - (gy - 1)) % 4 = 3!
            #           - m == 3: pairs with (gx, gy + 1), which has (gx - (gy + 1)) % 4 = 2!
            #         Every single cell in Z^2 belongs to a unique 2x1 or 1x2 domino with ZERO collisions and true 45° herringbone zig-zag staircases!
            gx, gy = x // 3, y // 3
            lx, ly = x % 3, y % 3
            m = (gx - gy) % 4

            if m == 0:
                is_horiz = True
                bx, by = gx, gy
                px_in_brick, py_in_brick = lx, ly  # 0..5, 0..2
            elif m == 1:
                is_horiz = True
                bx, by = gx - 1, gy
                px_in_brick, py_in_brick = lx + 3, ly  # 0..5, 0..2
            elif m == 2:
                is_horiz = False
                bx, by = gx, gy - 1
                px_in_brick, py_in_brick = lx, ly + 3  # 0..2, 0..5
            else:  # m == 3
                is_horiz = False
                bx, by = gx, gy
                px_in_brick, py_in_brick = lx, ly  # 0..2, 0..5

            bw = 6 if is_horiz else 3
            bh = 3 if is_horiz else 6

            # 1px warm sandy mortar joint along bottom/right edge of each 6x3 or 3x6 brick
            if px_in_brick == bw - 1 or py_in_brick == bh - 1:
                col = sol[2] if ((bx + by) % 3 == 0) else ear[1]
            else:
                # Deterministic warm weathered terracotta variation per brick
                hval = (bx * 17 + by * 31 + (7 if is_horiz else 0)) % 7
                if hval in (0, 1):
                    ramp = brk
                    mid_i, hi_i, lo_i = 4, 5, 3
                elif hval in (2, 3):
                    ramp = aka
                    mid_i, hi_i, lo_i = 4, 5, 3
                elif hval == 4:
                    ramp = ora
                    mid_i, hi_i, lo_i = 3, 4, 2
                elif hval == 5:
                    ramp = rft
                    mid_i, hi_i, lo_i = 3, 4, 2
                else:
                    ramp = aka
                    mid_i, hi_i, lo_i = 5, 6, 4

                # Crisp top-left brick surface bevel (flat sunlit stone/terracotta feel)
                if px_in_brick == 0 and py_in_brick == 0:
                    col = ramp[hi_i]
                elif py_in_brick == 0 or px_in_brick == 0:
                    col = ramp[hi_i] if (hval % 2 == 0) else ramp[mid_i]
                elif px_in_brick == bw - 2 and py_in_brick == bh - 2:
                    col = ramp[lo_i]
                else:
                    col = ramp[mid_i]

            c.px(x, y, col)

    # Charming lived-in garden moss tufts tucked into a few outer mortar crevices (flat & walkable!)
    moss_spots = [
        (10, 12, mos[3]), (11, 12, mos[4]), (9, 13, mos[2]),
        (36, 13, mos[3]), (37, 14, mid[4]),
        (12, 35, mos[2]), (13, 36, mos[3]), (14, 36, mos[4]),
        (34, 35, mos[3]), (33, 36, mos[2]),
        (19, 8, mid[4]), (28, 39, mos[3]),
    ]
    for mx, my, mcol in moss_spots:
        if c.get_a(mx, my) == 255:
            c.px(mx, my, mcol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w02-pat-pergola", 4, 4, "Class A", make_pat_pergola),
    ("fm-w02-pat-bbq", 3, 2, "Class A", make_pat_bbq),
    ("fm-w02-pat-firepit", 3, 2, "Class A", make_pat_firepit),
    ("fm-w02-pat-fnt", 2, 3, "Class A", make_pat_fnt),
    ("fm-w02-pat-arch", 3, 3, "Class A", make_pat_arch),
    ("fm-w02-pat-planter", 3, 2, "Class A", make_pat_planter),
    ("fm-w02-pat-lamp", 1, 2, "Class A", make_pat_lamp),
    ("fm-w02-pat-table", 3, 2, "Class A", make_pat_table),
    ("fm-w02-pat-cart", 2, 2, "Class A", make_pat_cart),
    ("fm-w02-pat-brick", 3, 3, "Class C (decal)", make_pat_brick),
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
    cell_w, cell_h = 310, 320
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM02 Farm Valley Village Shops & Craft - Batch fm02_b10 Garden, Pergola, BBQ & Patio (4x QA + 1x | farm-valley.json)",
        fill=(228, 236, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 38, 46, 255),
            outline=(58, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (260 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 63, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 98, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(154, 168, 184, 255),
        )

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
