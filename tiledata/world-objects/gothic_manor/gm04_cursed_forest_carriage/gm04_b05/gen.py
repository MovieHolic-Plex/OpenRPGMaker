#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM04 batch gm04_b05.

Slug: gm04_cursed_forest_carriage / Batch: gm04_b05
Title: 저택 정원 조각상·대리석 파고라·해시계·철제 아치·까마귀 횃대 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible dais/pedestal/table top planes + front elevations,
climbing crimson roses & warm lantern glows drawn AFTER outlining).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "gm04_b05"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to gothic-manor.json RGBA tuples."""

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
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Gothic Estate Garden, Wrought-Iron & Rose Helpers
# ---------------------------------------------------------------------------
def draw_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    asp = R["asphalt"]
    ink = R["ink"]
    for y in range(max(0, int(cy - ry - 1)), min(c.h - 1, int(cy + ry + 1)) + 1):
        for x in range(max(0, int(cx - rx - 1)), min(c.w - 1, int(cx + rx + 1)) + 1):
            if c.buf[y, x, 3] != 0:
                continue
            d = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if d <= 0.78:
                c.px(x, y, ink[0])
            elif d <= 1.0:
                c.px(x, y, asp[0])


def draw_vine_tuft(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    """Multi-lobed scalloped dark-emerald rose foliage tuft (no smooth circles!)."""
    ink = R["ink"]
    fol = R["foliage"]
    grn = R["green"]
    p1 = (seed * 1.91) % 6.28
    p2 = (seed * 3.37) % 6.28
    mask: set[tuple[int, int]] = set()
    for y in range(max(0, int(cy - ry - 3)), min(c.h - 1, int(cy + ry + 3)) + 1):
        for x in range(max(0, int(cx - rx - 3)), min(c.w - 1, int(cx + rx + 3)) + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            sc = 0.16 * abs(math.sin(ang * 4.5 + p1)) - 0.08 + 0.12 * math.cos(ang * 11.0 + p2)
            if math.hypot(dx, dy) <= 1.0 + sc:
                mask.add((x, y))
    for x, y in mask:
        edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if edge:
            c.px(x, y, fol[1] if (dx + dy < -0.4) else ink[0])
        else:
            illum = -(dx * 0.5 + dy * 0.6) + (((x * 19 + y * 13 + seed) % 7) / 14.0 - 0.25)
            c.px(x, y, fol[4] if illum > 0.35 else (fol[2] if illum > 0.0 else grn[0]))


def draw_rose(c: Canvas, rx: int, ry: int, dark: bool = False, large: bool = True) -> None:
    """Crisp swirled crimson or velvety dark-burgundy rose drawn AFTER outlining."""
    rd = R["red"]
    mp = R["maple"]
    kr = R["kuro"]
    if dark:
        if large:
            c.rect(rx - 1, ry - 1, rx + 1, ry + 1, kr[0])
            c.px(rx - 1, ry - 1, mp[2])
            c.px(rx, ry - 1, mp[3])
            c.px(rx, ry, mp[1])
        else:
            c.px(rx, ry, mp[2])
            c.px(rx + 1, ry, kr[0])
    else:
        if large:
            c.rect(rx - 1, ry - 1, rx + 2, ry + 1, rd[1])
            c.px(rx, ry - 2, rd[3])
            c.px(rx - 1, ry - 1, rd[4])
            c.px(rx, ry - 1, rd[5])
            c.px(rx, ry, rd[3])
            c.px(rx + 1, ry + 1, rd[0])
        else:
            c.rect(rx, ry, rx + 1, ry + 1, rd[2])
            c.px(rx, ry, rd[4])


def draw_perched_raven(c: Canvas, rx: int, ry: int, facing: int = -1) -> None:
    """Glossy black estate raven facing left (-1) or right (+1)."""
    kr = R["kuro"]
    ink = R["ink"]
    c.rect(rx - 1, ry, rx + 1, ry + 2, kr[1])
    c.px(rx - facing, ry, kr[3])
    c.px(rx, ry + 1, kr[2])
    c.px(rx + facing, ry + 2, ink[0])
    # Tail angled down-back
    c.px(rx - 2 * facing, ry + 2, kr[1])
    c.px(rx - 2 * facing, ry + 3, kr[0])
    c.px(rx - 3 * facing, ry + 4, ink[0])
    # Head, amber eye & sharp silver-grey beak
    hx = rx + facing
    c.rect(hx - (1 if facing < 0 else 0), ry - 2, hx + (0 if facing < 0 else 1), ry - 1, kr[1])
    c.px(hx, ry - 2, kr[4])
    c.px(hx, ry - 1, R["orange"][4])
    c.px(hx + facing, ry - 1, kr[5])
    c.px(hx + 2 * facing, ry - 1, kr[6])


# ---------------------------------------------------------------------------
# 10 Gothic Estate Garden & Ironwork Generators (gm04_b05)
# ---------------------------------------------------------------------------
def make_gdn_gzb() -> Canvas:
    """gm-w04-gdn-gzb (4x4 = 64x64): Ornate black wrought-iron gothic gazebo with climbing crimson roses."""
    c = Canvas(4, 4)
    draw_ground_shadow(c, 32.0, 52.0, 28.0, 8.5)

    ink = R["ink"]
    st = R["stone"]
    kr = R["kuro"]
    ch = R["cha"]
    fol = R["foliage"]
    org = R["orange"]

    # 1) Back-half Wrought-Iron Columns & Balustrade (drawn BEHIND floor edge & front columns for 3D depth!)
    for bx in (16, 47):
        c.vline(bx, 20, 44, kr[1])
        c.vline(bx + 1, 20, 44, ink[0])
    # Back iron railing (x=17..46, y=38..43)
    c.hline(17, 46, 38, kr[2])
    c.hline(17, 46, 43, kr[1])
    for rx in range(19, 46, 3):
        c.vline(rx, 38, 43, kr[1])

    # 2) Octagonal 3/4 Carved Limestone Gazebo Dais Floor & Front Steps (cx=32, cy=48, rx=25, ry=7.5)
    # Stone dais front curb skirt (y=48..56)
    for y in range(44, 57):
        for x in range(7, 57):
            dx = (x - 32.0) / 25.0
            d_top = math.hypot(dx, (y - 47.5) / 7.2)
            d_bot = math.hypot(dx, (y - 51.5) / 7.2)
            if y >= 47 and d_bot <= 1.02 and d_top > 0.94:
                c.px(x, y, ink[0] if d_bot >= 0.94 else (st[3] if dx < -0.2 else (st[2] if dx < 0.3 else st[1])))

    # 3/4 Octagonal Checkered Stone Floor Plane (cy=47.5, rx=25, ry=7.2)
    for y in range(40, 56):
        for x in range(7, 57):
            dx = (x - 32.0) / 25.0
            dy = (y - 47.5) / 7.2
            d = math.hypot(dx, dy)
            if d <= 1.02:
                if d >= 0.94:
                    c.px(x, y, ink[0])
                elif d >= 0.84:
                    c.px(x, y, st[5] if dx + dy < -0.2 else st[3])
                else:
                    tile_chk = ((x // 4) + (y // 2)) % 2 == 0
                    c.px(x, y, st[4] if tile_chk else st[2])

    # Two Inviting Front Entrance Stone Steps at center (x=23..40, y=53..58)
    c.rect(22, 53, 41, 58, ink[0])
    c.hline(23, 40, 53, st[5])
    c.hline(23, 40, 54, st[3])
    c.hline(23, 40, 55, ink[0])
    c.hline(22, 41, 56, st[4])
    c.hline(22, 41, 57, st[2])

    # 3) Four Foreground Fluted Black Wrought-Iron Columns (x=9, 21, 42, 54) + Side Balustrades
    for cx_col in (9, 21, 42, 54):
        y_bot = 50 if cx_col in (9, 54) else 53
        c.rect(cx_col, 20, cx_col + 2, y_bot, ink[0])
        c.vline(cx_col + 1, 20, y_bot - 1, kr[4] if cx_col < 32 else kr[3])
        c.hline(cx_col, cx_col + 2, y_bot - 1, kr[4])  # column base shoe

    # Left (x=11..21) & Right (x=44..54) Foreground Filigree Iron Balustrades (leaving center entrance open!)
    for rx0, rx1 in [(11, 20), (44, 53)]:
        c.hline(rx0, rx1, 43, kr[4])
        c.hline(rx0, rx1, 44, ink[0])
        c.hline(rx0, rx1, 50, kr[3])
        for px_b in range(rx0 + 1, rx1, 2):
            c.vline(px_b, 44, 50, kr[2])
            if px_b % 4 == 0:
                c.px(px_b, 47, ch[5])  # brass rail rosette

    # Upper Gothic Filigree Spandrel Arches between all front columns (y=20..27)
    c.hline(8, 56, 20, kr[4])
    c.hline(8, 56, 21, ink[0])
    for ax0, ax1 in [(11, 20), (23, 41), (44, 53)]:
        mid_x = (ax0 + ax1) / 2.0
        hw = (ax1 - ax0) / 2.0
        for x in range(ax0, ax1 + 1):
            u = abs(x - mid_x) / max(1.0, hw)
            ay = int(round(22.0 + 4.5 * (u * u)))
            c.px(x, ay, kr[3])
            c.px(x, ay + 1, ink[0])

    # 4) Open-Ribbed Wrought-Iron Ogee Dome Crown (y=3..20) + Hanging Warm Brass Chandelier!
    # Suspended interior warm amber gazebo lantern (x=31..33, y=22..27)
    c.vline(32, 18, 22, ch[5])
    c.rect(30, 23, 34, 27, ink[0])
    c.hline(31, 33, 22, ch[6])
    c.rect(31, 24, 33, 26, org[4])
    c.px(32, 25, org[5])

    # Open curved wrought-iron dome ribs converging from eave (y=20) to spire ring (x=29..35, y=8)
    rib_starts = [9, 16, 23, 32, 41, 48, 55]
    for idx, rs_x in enumerate(rib_starts):
        steps = 20
        for s in range(steps + 1):
            t = s / steps
            # S-curved ogee dome profile
            cur_y = int(round(20.0 - 12.0 * t))
            bell = math.sin(t * math.pi) * 2.5 * ((rs_x - 32.0) / 23.0)
            cur_x = int(round(rs_x + (32.0 - rs_x) * (t ** 1.25) + bell))
            c.px(cur_x, cur_y, kr[5] if rs_x <= 32 else kr[3])
            c.px(cur_x + 1, cur_y, ink[0])
    # Horizontal concentric iron purlin rings across dome (y=15 and y=11)
    c.hline(15, 49, 15, kr[3])
    c.hline(15, 49, 16, ink[0])
    c.hline(23, 41, 11, kr[4])
    # Gilded Dome Crown Cupola & Spire Finial (x=29..35, y=2..9)
    c.rect(29, 7, 35, 9, ink[0])
    c.hline(30, 34, 8, ch[6])
    c.vline(32, 2, 7, ch[7])
    c.vline(33, 4, 7, ink[0])
    c.hline(30, 34, 4, ch[6])

    # 5) Climbing Dark-Emerald Rose Vines & Crimson Roses draped up columns & dome eaves (AFTER ironwork!)
    vine_tufts = [
        (10.0, 36.0, 3.8, 4.5, 11),
        (11.0, 26.0, 4.5, 4.5, 12),
        (15.0, 19.0, 5.8, 4.0, 13),
        (23.0, 17.5, 5.2, 3.6, 14),
        (46.0, 19.0, 5.6, 4.0, 15),
        (53.5, 25.0, 4.4, 4.5, 16),
        (54.0, 34.0, 3.6, 4.2, 17),
    ]
    for vx, vy, rx, ry, sd in vine_tufts:
        draw_vine_tuft(c, vx, vy, rx, ry, seed=sd)
    # Spiraling vine stem tendrils down left & right outer columns
    for y in range(38, 50):
        c.px(10 + (y % 2), y, fol[3])
        c.px(54 + (y % 2), y, fol[2])

    for rx, ry, is_dk, is_lg in [
        (10, 35, False, True), (12, 25, False, True), (15, 18, False, True),
        (21, 18, True, True), (25, 17, False, False), (44, 18, False, True),
        (49, 19, True, True), (53, 25, False, True), (54, 33, False, False),
    ]:
        draw_rose(c, rx, ry, dark=is_dk, large=is_lg)
    return c


def make_gdn_arc() -> Canvas:
    """gm-w04-gdn-arc (4x4 = 64x64): Pointed gothic wrought-iron garden trellis arch heavy with crimson roses."""
    c = Canvas(4, 4)
    draw_ground_shadow(c, 15.0, 58.0, 8.5, 3.0)
    draw_ground_shadow(c, 49.0, 58.0, 8.5, 3.0)

    ink = R["ink"]
    st = R["stone"]
    kr = R["kuro"]
    ch = R["cha"]
    fol = R["foliage"]

    # 1) Twin 3/4 Carved Stone Plinth Footings (Left x=9..19, Right x=45..55, y=52..58)
    for px0 in (9, 45):
        c.rect(px0, 52, px0 + 10, 58, ink[0])
        c.hline(px0 + 1, px0 + 9, 52, st[5])  # 3/4 stone plinth top plane
        c.hline(px0 + 1, px0 + 9, 53, st[4])
        c.rect(px0 + 1, 54, px0 + 9, 57, st[2])
        c.vline(px0 + 1, 54, 57, st[3])

    # 2) 3/4 Double-Depth Wrought-Iron Lattice Side Trellises (y=24..52)
    for lx0, is_left in [(10, True), (46, False)]:
        # Front vertical iron post (lx0), Back 3/4 depth iron post (lx0 + 8)
        c.vline(lx0, 24, 52, kr[4] if is_left else kr[3])
        c.vline(lx0 + 1, 24, 52, ink[0])
        c.vline(lx0 + 7, 22, 52, kr[2])
        c.vline(lx0 + 8, 22, 52, ink[0])
        # Horizontal & diamond cross-lattice bars between front & back posts!
        for hy in range(26, 52, 5):
            c.hline(lx0 + 1, lx0 + 7, hy, kr[3])
            c.hline(lx0 + 1, lx0 + 7, hy + 1, ink[0])
            c.line(lx0 + 1, hy, lx0 + 7, hy + 5, kr[2])
            c.line(lx0 + 7, hy, lx0 + 1, hy + 5, kr[2])

    # 3) Pointed Gothic Lancet Arch Vault spanning x=10..54, peaking at x=32, y=7!
    # Back arch rib (offset 4px right/up for clear 3/4 arch vault depth!) & Front arch rib
    for is_back in (True, False):
        x_off = 3 if is_back else 0
        y_off = -2 if is_back else 0
        rib_hi = kr[2] if is_back else kr[5]
        rib_mid = kr[1] if is_back else kr[3]
        for x in range(10, 55):
            u = abs(x - 32.0) / 22.0  # 0 at gothic apex, 1 at imposts
            # Pointed gothic lancet curve (linear-quadratic blend gives crisp pointed gothic apex!)
            ay = int(round(8.0 + 16.0 * (0.45 * u + 0.55 * (u * u)))) + y_off
            ax = x + x_off
            c.px(ax, ay, rib_hi if x < 32 else rib_mid)
            c.px(ax, ay + 1, ink[0])
            # Inner concentric gothic tracery rib 4px lower
            ay_in = ay + 4
            if u < 0.88:
                c.px(ax, ay_in, rib_mid)
                if not is_back and x % 4 == 0:
                    c.vline(ax, ay + 1, ay_in, kr[2])  # radial iron tracery bars!

    # Transverse 3/4 vault tie-bars connecting front & back gothic arch ribs
    for tx, ty in [(16, 17), (24, 11), (32, 8), (40, 11), (48, 17)]:
        c.line(tx, ty, tx + 3, ty - 2, kr[3])

    # Ornate Gothic Fleur-de-Lis Cross Finial crowning Apex (x=31..33, y=2..7)
    c.vline(32, 2, 7, ch[7])
    c.vline(33, 3, 7, ink[0])
    c.hline(30, 34, 4, ch[6])

    # 4) Lush Multi-Lobed Dark-Emerald Climbing Rose Foliage & Blood-Crimson Roses (AFTER ironwork!)
    foliage_clusters = [
        (13.0, 44.0, 4.8, 5.2, 21),
        (12.5, 34.0, 5.2, 5.5, 22),
        (14.0, 24.0, 6.2, 5.5, 23),
        (20.0, 16.0, 6.5, 5.0, 24),
        (27.0, 11.5, 5.8, 4.5, 25),
        (38.0, 12.0, 6.0, 4.6, 26),
        (45.0, 17.5, 6.5, 5.2, 27),
        (50.5, 26.0, 6.0, 5.5, 28),
        (51.0, 36.5, 5.0, 5.2, 29),
        (50.0, 45.5, 4.5, 4.8, 30),
    ]
    for vx, vy, rx, ry, sd in foliage_clusters:
        draw_vine_tuft(c, vx, vy, rx, ry, seed=sd)

    # Hanging vine tendrils inside upper gothic arch opening
    for hx, hy0, hy1 in [(21, 18, 23), (26, 14, 18), (39, 15, 20), (44, 19, 24)]:
        for yy in range(hy0, hy1 + 1):
            c.px(hx, yy, fol[3] if yy < hy1 else ink[0])

    # Rich Swirled Crimson & Ink-Burgundy Roses blooming all over trellis arch!
    arch_roses = [
        (12, 45, False, True), (15, 39, True, False), (11, 33, False, True),
        (14, 24, False, True), (18, 18, True, True), (22, 14, False, True),
        (28, 10, False, True), (36, 11, True, True), (41, 14, False, True),
        (46, 18, False, True), (51, 25, True, True), (52, 34, False, True),
        (49, 41, False, False), (51, 46, False, True),
    ]
    for rx, ry, is_dk, is_lg in arch_roses:
        draw_rose(c, rx, ry, dark=is_dk, large=is_lg)

    # Scattered fallen crimson rose petals along garden path between plinths
    for px_p, py_p in [(22, 56), (26, 58), (35, 57), (41, 56)]:
        c.px(px_p, py_p, R["red"][3])
    return c


def make_gdn_sun() -> Canvas:
    """gm-w04-gdn-sun (2x3 = 32x48): Carved mossy gothic stone pedestal with patinated brass sundial."""
    c = Canvas(2, 3)
    draw_ground_shadow(c, 16.0, 44.0, 10.5, 3.0)

    ink = R["ink"]
    st = R["stone"]
    ms = R["moss"]
    ch = R["cha"]
    fol = R["foliage"]

    # Stepped 3/4 Mossy Octagonal Stone Plinth Base (x=7..24, y=38..44)
    c.rect(7, 41, 24, 44, ink[0])
    c.hline(8, 23, 41, st[4])
    c.rect(8, 42, 23, 43, st[2])
    c.rect(9, 38, 22, 40, ink[0])
    c.hline(10, 21, 38, st[4])
    c.hline(10, 21, 39, st[2])
    for mx, my in [(9, 42), (10, 43), (11, 43), (20, 40), (21, 42)]:
        c.px(mx, my, ms[3] if mx % 2 == 0 else ms[2])

    # Carved Fluted Gothic Baluster Column (x=11..20, y=20..37)
    for y in range(20, 38):
        bulge = 1 if 26 <= y <= 33 else 0
        x0, x1 = 12 - bulge, 19 + bulge
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            flute = (x % 2 == 0)
            if y in (21, 35):
                col = st[4] if u < 0.5 else st[2]
            elif u < 0.30:
                col = st[4] if flute else st[3]
            elif u < 0.70:
                col = st[3] if flute else st[2]
            else:
                col = st[1]
            c.px(x, y, col)
    # Creeping moss vine on pedestal waist
    for mx, my in [(12, 29), (13, 30), (13, 31), (14, 32)]:
        c.px(mx, my, ms[3])

    # Wide 3/4 Octagonal Stone Capital Table (x=7..24, y=14..19)
    c.polygon([(9, 14), (22, 14), (24, 17), (24, 19), (7, 19), (7, 17)], ink[0])
    c.rect(9, 15, 22, 17, st[5])  # 3/4 capital top plane
    c.hline(8, 23, 18, st[3])

    # Circular Patinated Antique-Brass & Verdigris Sundial Plate (cx=15.5, cy=15.5, rx=6.5, ry=2.6)
    c.ellipse(15.5, 15.5, 6.6, 2.7, ink[0])
    c.ellipse(15.5, 15.5, 5.6, 2.0, ch[5])
    # Verdigris patina patches + golden compass rim highlights
    c.px(11, 15, ch[7])
    c.px(12, 14, ch[6])
    c.px(18, 16, fol[3])  # patinated verdigris green
    c.px(19, 15, fol[4])
    # Crisp dark shadow cast across dial toward bottom-right by moonlight!
    c.line(15, 15, 20, 16, ch[2])

    # Pierced Triangular Antique-Brass Gnomon Fin rising cleanly above dial (x=14..18, y=8..15)
    c.polygon([(14, 15), (14, 8), (19, 15)], ink[0])
    c.polygon([(15, 14), (15, 9), (18, 14)], ch[6])
    c.vline(14, 8, 14, ch[7])  # bright moonlit leading edge of brass gnomon!
    c.px(13, 8, ink[0])
    c.px(16, 13, ink[0])  # gothic pierced hole inside gnomon fin
    return c


def make_gdn_stt() -> Canvas:
    """gm-w04-gdn-stt (3x4 = 48x64): Weathered limestone gothic statue of hooded lady holding inverted sword."""
    c = Canvas(3, 4)
    draw_ground_shadow(c, 24.0, 59.0, 16.5, 3.6)

    ink = R["ink"]
    st = R["stone"]
    cw = R["coolwhite"]
    stl = R["steel"]
    ms = R["moss"]

    # 1) Tiered 3/4 Mossy Ashlar Limestone Pedestal Plinth (x=11..36, y=43..59)
    c.rect(10, 55, 37, 59, ink[0])
    c.hline(11, 36, 55, st[4])
    c.rect(11, 56, 36, 58, st[2])
    # Main pedestal block (x=12..35, y=43..54)
    c.rect(12, 43, 35, 54, ink[0])
    c.hline(13, 34, 43, st[5])  # 3/4 pedestal top plane catching moonlight!
    c.hline(13, 34, 44, st[4])
    c.rect(13, 45, 34, 53, st[3])
    c.vline(13, 45, 53, st[4])
    c.vline(34, 45, 53, st[1])
    # Recessed gothic arch relief panel on front of pedestal
    c.rect(16, 47, 31, 52, ink[0])
    c.rect(17, 48, 30, 51, st[1])
    c.hline(17, 30, 51, st[3])
    # Moss patches creeping up weathered pedestal
    for mx, my in [(12, 56), (13, 55), (14, 54), (15, 53), (32, 45), (33, 46), (31, 57)]:
        c.px(mx, my, ms[3] if (mx + my) % 2 == 0 else ms[2])

    # 2) Sculpted Weathered-Limestone Hooded Lady (x=15..32, y=6..43)
    # Flowing pleated gothic stone gown & mantle flaring at base (y=23..43)
    for y in range(23, 44):
        t = (y - 23) / 20.0
        hw = int(round(5.0 + 3.2 * (t ** 1.2)))
        x0, x1 = 24 - hw, 23 + hw
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            # Vertical carved drapery pleats
            pleat_shadow = x in (20, 26, 29)
            pleat_ridge = x in (18, 21, 25)
            if pleat_shadow:
                col = st[1]
            elif u < 0.28:
                col = cw[4] if pleat_ridge else st[5]
            elif u < 0.65:
                col = st[4] if pleat_ridge else st[3]
            else:
                col = st[2] if y < 36 else st[1]
            c.px(x, y, col)

    # Draped Shoulders & Clasped Sleeves (x=17..30, y=15..24)
    c.polygon([(19, 14), (28, 14), (31, 20), (30, 24), (17, 24), (16, 20)], ink[0])
    for y in range(15, 24):
        for x in range(18, 30):
            u = (x - 18) / 11.0
            c.px(x, y, cw[4] if u < 0.25 else (st[4] if u < 0.60 else st[2]))
    # Diagonal sleeve folds converging to clasped hands at chest (x=22..25, y=21..23)
    c.line(18, 19, 22, 22, st[1])
    c.line(29, 19, 25, 22, ink[0])

    # Deeply Cowled Gothic Mourning Hood & Bowed Face (x=19..28, y=5..15)
    c.polygon([(23, 5), (25, 5), (28, 9), (28, 15), (19, 15), (19, 9)], ink[0])
    for y in range(6, 15):
        hw = 2 if y == 6 else (3 if y <= 8 else 4)
        for x in range(24 - hw, 24 + hw):
            c.px(x, y, cw[5] if x <= 22 else (st[4] if x <= 25 else st[2]))
    # Shadowed hollow cowl interior & serene pale bowed chin (x=22..25, y=9..14)
    c.rect(22, 9, 25, 12, ink[0])
    c.rect(22, 12, 24, 13, st[4])  # pale stone chin emerging beneath dark hood shadow!
    c.px(25, 13, st[2])

    # 3) Long Vertical Inverted Broadsword held at Center (x=21..26, y=19..43)
    # Round pommel above clasped hands (y=18..19)
    c.rect(23, 18, 24, 19, stl[6])
    # Sculpted stone hands clasped around hilt (x=22..25, y=21..23)
    c.rect(22, 21, 25, 23, cw[4])
    c.px(25, 22, st[2])
    # Wide gothic cruciform crossguard at y=24
    c.hline(20, 27, 24, stl[5])
    c.hline(20, 27, 25, ink[0])
    c.px(20, 24, stl[6])
    # Vertical double-edged steel/stone blade pointing straight down to pedestal top (y=25..43)!
    c.vline(23, 25, 42, stl[6])  # moonlit left blade fuller
    c.vline(24, 25, 42, stl[3])  # shaded right blade bevel
    c.vline(25, 25, 41, ink[0])
    c.px(23, 43, stl[5])         # sword point resting on pedestal!

    # Single fresh blood-crimson offering rose resting on pedestal beside statue's robe!
    c.hline(15, 17, 43, R["foliage"][3])
    draw_rose(c, 18, 42, dark=False, large=False)
    return c


def make_gdn_bth() -> Canvas:
    """gm-w04-gdn-bth (2x2 = 32x32): Mossy carved stone birdbath reflecting moonlight with perched raven."""
    c = Canvas(2, 2)
    draw_ground_shadow(c, 16.0, 27.5, 10.5, 3.0)

    ink = R["ink"]
    st = R["stone"]
    ms = R["moss"]
    gl = R["glass"]
    cw = R["coolwhite"]

    # Molded 3/4 Mossy Stone Base & Carved Baluster Stem (x=9..22, y=16..28)
    c.ellipse(16.0, 26.5, 6.8, 2.2, ink[0])
    c.ellipse(16.0, 26.2, 5.8, 1.5, st[3])
    for y in range(16, 26):
        hw = 2 if y < 19 else (3 if y < 24 else 4)
        c.px(16 - hw - 1, y, ink[0])
        c.px(15 + hw + 1, y, ink[0])
        for x in range(16 - hw, 16 + hw):
            u = (x - (16 - hw)) / max(1, 2 * hw - 1)
            c.px(x, y, st[4] if u < 0.35 else (st[3] if u < 0.72 else st[1]))
    # Moss patches on stem & base
    for mx, my in [(11, 26), (12, 26), (14, 21), (15, 22), (19, 25)]:
        c.px(mx, my, ms[3] if mx % 2 == 0 else ms[2])

    # Shallow Scalloped 3/4 Stone Birdbath Basin (cx=16, cy=13, rx=10.8, ry=4.4)
    # Lower curved underside of bowl
    c.ellipse(16.0, 14.4, 9.8, 4.0, ink[0])
    c.ellipse(16.0, 14.0, 8.8, 3.2, st[2])
    # Upper rim & moonlit water mirror!
    for y in range(8, 19):
        for x in range(4, 28):
            dx = (x - 16.0) / 10.6
            dy = (y - 12.6) / 4.0
            d = math.hypot(dx, dy)
            if d <= 1.04:
                if d >= 0.93:
                    c.px(x, y, ink[0])
                elif d >= 0.74:
                    c.px(x, y, st[5] if dx + dy < -0.2 else st[3])
                else:
                    c.px(x, y, gl[2] if dy < -0.2 else gl[3])

    # Shimmering Silver-White Full Moon Reflection on Birdbath Water!
    c.rect(16, 12, 18, 13, gl[5])
    c.px(17, 12, cw[5])
    c.px(14, 13, gl[4])
    c.px(20, 13, gl[4])
    c.px(22, 14, ms[3])  # moss on outer rim

    # Tiny Glossy-Black Raven perched on Left Rim peering into Moonlit Water (facing right = +1)!
    draw_perched_raven(c, 9, 8, facing=1)
    return c


def make_gdn_swg() -> Canvas:
    """gm-w04-gdn-swg (3x3 = 48x48): Vine-draped filigree wrought-iron garden swing with burgundy velvet."""
    c = Canvas(3, 3)
    draw_ground_shadow(c, 24.0, 43.0, 20.5, 3.6)

    ink = R["ink"]
    kr = R["kuro"]
    stl = R["steel"]
    ch = R["cha"]
    mp = R["maple"]
    rd = R["red"]

    # 1) Back Legs of Left & Right Wrought-Iron A-Frames (drawn first for true 3/4 depth!)
    c.line(10, 10, 14, 40, kr[1])
    c.line(11, 10, 15, 40, ink[0])
    c.line(37, 10, 41, 40, kr[1])
    c.line(38, 10, 42, 40, ink[0])
    # Back suspension chains (x=15 and x=33, y=10..25)
    for cy in range(10, 25):
        c.px(15, cy, stl[3] if cy % 2 == 0 else kr[1])
        c.px(33, cy, stl[3] if cy % 2 == 0 else kr[1])

    # 2) Suspended Filigree Black-Iron Swing Bench & Tufted Burgundy Velvet Cushions (x=12..35, y=21..35)
    # Scrolled iron backrest lattice (x=13..34, y=21..28)
    c.rect(13, 21, 34, 28, ink[0])
    c.hline(14, 33, 21, kr[4])  # curved top crest rail of swing bench
    for vx in range(14, 34, 2):
        c.vline(vx, 22, 27, kr[2])
    # Plush Burgundy-Crimson Velvet Back Cushion & 3/4 Seat Cushion!
    c.rect(15, 23, 32, 28, mp[2])
    c.hline(15, 32, 23, rd[3])
    # Tufted diamond buttons on velvet backrest
    for tx in (18, 23, 29):
        c.px(tx, 25, mp[0])
        c.px(tx, 24, rd[4])
    # 3/4 Foreshortened Velvet Seat Top Plane (x=12..35, y=29..33)
    c.polygon([(14, 29), (33, 29), (35, 32), (35, 34), (12, 34), (12, 32)], ink[0])
    c.hline(14, 33, 30, rd[3])
    c.hline(13, 34, 31, rd[4])  # bright velvet front roll
    c.hline(13, 34, 32, mp[2])
    c.hline(13, 34, 33, kr[3])  # scrolled iron front seat apron
    # Scrolled iron armrests on swing bench ends (x=12..14 and x=33..35)
    c.rect(12, 26, 14, 31, kr[3])
    c.rect(33, 26, 35, 31, kr[2])

    # Foreground Suspension Chains connecting top canopy bar to front bench armrests!
    for cy in range(11, 27):
        c.px(13, cy, stl[5] if cy % 2 == 0 else kr[2])
        c.px(34, cy, stl[4] if cy % 2 == 0 else kr[2])

    # 3) Foreground Wrought-Iron A-Frame Standards & Scrolled Gothic Canopy Arch (y=4..43)
    # Left front A-leg (x=10,y=10 -> x=5,y=43) & cross-brace
    c.line(10, 10, 5, 43, kr[4])
    c.line(11, 10, 6, 43, ink[0])
    c.hline(7, 13, 35, kr[2])
    # Right front A-leg (x=37,y=10 -> x=34,y=43) & cross-brace
    c.line(37, 10, 34, 43, kr[3])
    c.line(38, 10, 35, 43, ink[0])
    c.hline(35, 40, 35, kr[2])

    # Ornate Scrolled Gothic Canopy Crest Bar across Top (x=8..40, y=5..11)
    c.hline(8, 40, 10, kr[4])
    c.hline(8, 40, 11, ink[0])
    for x in range(10, 39):
        u = abs(x - 24.0) / 14.0
        ay = int(round(6.0 + 4.0 * (u * u)))
        c.px(x, ay, kr[4] if x < 24 else kr[3])
        c.px(x, ay + 1, ink[0])
        if x % 4 == 0:
            c.vline(x, ay + 1, 10, kr[2])
    # Brass finials on frame corners & center peak
    for fx, fy in [(9, 8), (24, 4), (38, 8)]:
        c.px(fx, fy, ch[7])
        c.px(fx, fy + 1, ch[5])

    # 4) Climbing Dark Ivy & Crimson Roses twining up Left A-Frame & Canopy Corner (AFTER ironwork!)
    draw_vine_tuft(c, 8.5, 24.0, 3.5, 4.8, seed=41)
    draw_vine_tuft(c, 10.5, 14.5, 4.2, 4.2, seed=42)
    draw_vine_tuft(c, 16.5, 9.5, 4.8, 3.2, seed=43)
    draw_rose(c, 8, 24, dark=False, large=True)
    draw_rose(c, 11, 14, dark=False, large=True)
    draw_rose(c, 16, 9, dark=True, large=False)
    return c


def make_gdn_crw() -> Canvas:
    """gm-w04-gdn-crw (2x3 = 32x48): Twisted iron falconry/raven perch stand with brass bell & feathers."""
    c = Canvas(2, 3)
    draw_ground_shadow(c, 16.0, 43.5, 10.0, 3.0)

    ink = R["ink"]
    kr = R["kuro"]
    stl = R["steel"]
    ch = R["cha"]
    wd = R["wood"]

    # Fallen glossy blue-black raven feathers lying on ground below perch!
    c.line(8, 44, 11, 43, kr[2])
    c.px(9, 44, R["navy"][2])
    c.line(20, 44, 23, 45, kr[1])
    c.px(21, 44, kr[3])

    # Scrolled 3/4 Tripod Wrought-Iron Base (x=7..24, y=37..44)
    c.line(15, 37, 8, 43, kr[4])
    c.line(15, 38, 8, 44, ink[0])
    c.px(7, 42, kr[4])  # curled scroll foot left
    c.line(16, 37, 23, 43, kr[3])
    c.line(16, 38, 23, 44, ink[0])
    c.px(24, 42, kr[3])  # curled scroll foot right
    c.vline(15, 38, 44, kr[3])
    c.vline(16, 38, 44, ink[0])
    c.hline(13, 18, 37, ch[5])  # brass base collar

    # Spiraled Twisted Wrought-Iron Central Shaft (x=15..16, y=24..37)
    for y in range(24, 37):
        twist = (y % 3 == 0)
        c.px(15, y, kr[5] if twist else kr[3])
        c.px(16, y, kr[2] if twist else ink[0])

    # Ornate Iron Falconry Ring Hoop (cx=15.5, cy=18, r=5.5) beneath T-Perch Bar
    for y in range(13, 25):
        for x in range(9, 23):
            d = math.hypot(x - 15.5, y - 18.5)
            if 4.6 <= d <= 5.7:
                c.px(x, y, kr[4] if (x < 16 and y < 19) else (kr[2] if x < 18 else ink[0]))

    # Dangling Fine Steel Tethering Swivel Chain & Tiny Golden Falconry Bell!
    for cy in range(15, 22):
        c.px(14, cy, stl[5] if cy % 2 == 0 else kr[2])
    # Tiny golden brass bell hanging under left perch arm (x=8..10, y=15..18)
    c.px(9, 15, ch[5])
    c.rect(8, 16, 10, 17, ch[6])
    c.px(8, 16, ch[7])
    c.px(9, 18, ink[0])  # bell clapper

    # Horizontal Leather-Wrapped Perch Bar (x=6..25, y=12..14) with Brass End Finials
    c.rect(6, 12, 25, 14, ink[0])
    for x in range(7, 25):
        c.px(x, 12, wd[4] if x % 2 == 0 else wd[3])  # corded leather grip wrap
        c.px(x, 13, wd[2])
    c.rect(5, 12, 6, 14, ch[6])
    c.px(5, 12, ch[7])
    c.rect(25, 12, 26, 14, ch[5])
    c.px(25, 12, ch[6])

    # Proud Glossy-Black Manor Raven perched atop T-bar (x=17, y=9, facing left = -1)!
    draw_perched_raven(c, 17, 9, facing=-1)
    return c


def make_gdn_urn() -> Canvas:
    """gm-w04-gdn-urn (2x3 = 32x48): Twin-lion carved grey-stone estate terrace urn overflowing with dark roses."""
    c = Canvas(2, 3)
    draw_ground_shadow(c, 16.0, 44.0, 11.0, 3.0)

    ink = R["ink"]
    st = R["stone"]
    ms = R["moss"]
    ch = R["cha"]
    fol = R["foliage"]

    # 1) Tall Square 3/4 Carved Ashlar Limestone Terrace Pedestal (x=8..23, y=30..44)
    c.rect(7, 41, 24, 44, ink[0])
    c.hline(8, 23, 41, st[4])
    c.rect(8, 42, 23, 43, st[2])
    # Pedestal shaft (x=9..22, y=31..40) + 3/4 cap cornice (y=29..31)
    c.rect(9, 31, 22, 40, ink[0])
    c.rect(10, 32, 21, 39, st[3])
    c.vline(10, 32, 39, st[4])
    c.vline(21, 32, 39, st[1])
    c.rect(12, 33, 19, 38, ink[0])
    c.rect(13, 34, 18, 37, st[2])
    c.rect(8, 29, 23, 31, ink[0])
    c.hline(9, 22, 29, st[5])  # 3/4 pedestal cornice top
    c.hline(9, 22, 30, st[3])
    c.px(10, 42, ms[3])
    c.px(11, 43, ms[2])

    # 2) Fluted Medici Stone Amphora Urn Body (y=15..28) + Twin Lion-Head Ring Handles!
    # Urn foot & stem (y=25..28)
    c.rect(11, 27, 20, 28, st[3])
    c.rect(13, 25, 18, 26, st[2])
    c.vline(12, 25, 27, ink[0])
    c.vline(19, 25, 27, ink[0])
    # Fluted stone chalice body (y=16..24)
    for y in range(16, 25):
        hw = 8 - max(0, (y - 18))
        x0, x1 = 16 - hw, 15 + hw
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            flute = (y >= 20 and x % 2 == 0)
            if u < 0.30:
                c.px(x, y, st[5] if not flute else st[4])
            elif u < 0.70:
                c.px(x, y, st[3] if not flute else st[2])
            else:
                c.px(x, y, st[1])

    # Twin Sculpted Stone Lion-Head Handles on Left (x=6..8) & Right (x=23..25) Shoulders + Brass Rings!
    c.rect(6, 18, 8, 20, st[4])
    c.px(6, 20, ink[0])
    c.rect(6, 21, 7, 22, ch[6])  # left hanging ring
    c.rect(23, 18, 25, 20, st[2])
    c.px(25, 20, ink[0])
    c.rect(24, 21, 25, 22, ch[5])  # right hanging ring

    # Wide Carved Stone Urn Rim (x=6..25, y=14..16)
    c.rect(6, 14, 25, 16, ink[0])
    c.hline(7, 24, 14, st[5])
    c.hline(7, 24, 15, st[3])

    # 3) Overflowing Multi-Lobed Dark Foliage & Trailing Crimson/Ink-Dark Roses (AFTER stone outlining!)
    for vx, vy, rx, ry, sd in [
        (11.0, 12.0, 5.5, 4.5, 51),
        (20.5, 12.5, 5.5, 4.5, 52),
        (16.0, 9.0, 6.2, 4.6, 53),
        (9.5, 16.5, 3.6, 3.8, 54),
        (22.0, 17.5, 3.6, 4.2, 55),
    ]:
        draw_vine_tuft(c, vx, vy, rx, ry, seed=sd)
    # Trailing thorny vine tendrils cascading down front of urn to y=26
    for tx, ty0, ty1 in [(10, 19, 25), (15, 15, 22), (21, 20, 27)]:
        for yy in range(ty0, ty1 + 1):
            c.px(tx + (yy % 2), yy, fol[3] if yy < ty1 else ink[0])

    for rx, ry, is_dk, is_lg in [
        (12, 10, False, True), (17, 7, True, True), (20, 11, False, True),
        (15, 13, False, True), (9, 17, True, False), (22, 18, False, True),
        (11, 22, False, False), (21, 24, True, False),
    ]:
        draw_rose(c, rx, ry, dark=is_dk, large=is_lg)
    return c


def make_gdn_chs() -> Canvas:
    """gm-w04-gdn-chs (2x2 = 32x32): Carved dark-and-pale checkered marble gothic garden chess table."""
    c = Canvas(2, 2)
    draw_ground_shadow(c, 16.0, 27.5, 11.5, 3.2)

    ink = R["ink"]
    st = R["stone"]
    kr = R["kuro"]
    cw = R["coolwhite"]
    cr = R["cream"]
    ch = R["cha"]
    ms = R["moss"]

    # Stepped 3/4 Octagonal Carved Stone Base & Fluted Pedestal Column (x=8..23, y=17..28)
    c.polygon([(10, 25), (21, 25), (23, 27), (23, 28), (8, 28), (8, 27)], ink[0])
    c.hline(10, 21, 26, st[4])
    c.hline(9, 22, 27, st[2])
    c.rect(12, 17, 19, 25, ink[0])
    for y in range(18, 26):
        c.px(13, y, st[4])
        c.px(14, y, st[3])
        c.px(15, y, st[3])
        c.px(16, y, st[2])
        c.px(17, y, st[2])
        c.px(18, y, st[1])
    c.px(10, 27, ms[3])
    c.px(11, 27, ms[2])

    # 3/4 Foreshortened Octagonal Marble Table Top (x=4..27, y=8..18)
    c.polygon([(8, 8), (23, 8), (27, 12), (27, 16), (23, 18), (8, 18), (4, 16), (4, 12)], ink[0])
    # Molded front table apron skirt (y=16..17)
    c.hline(5, 26, 16, st[2])
    c.hline(8, 23, 17, st[3])
    # Polished pale-stone outer table border plane (y=9..15)
    c.polygon([(8, 9), (23, 9), (26, 12), (26, 15), (5, 15), (5, 12)], st[4])
    c.hline(8, 23, 9, cw[4])

    # Inlaid 3/4 Checkered Obsidian & Pale-Moonlight Marble Chessboard (x=8..23, y=10..15)!
    c.rect(8, 10, 23, 15, ink[0])
    for row_idx, y in enumerate(range(10, 15)):
        for col_idx in range(7):
            sq_x = 9 + col_idx * 2
            is_pale = (row_idx + col_idx) % 2 == 0
            sq_col = (cw[5] if col_idx < 4 else cw[4]) if is_pale else (kr[2] if col_idx < 4 else kr[1])
            c.px(sq_x, y, sq_col)
            c.px(sq_x + 1, y, sq_col)

    # Standing Tiny Ivory & Dark-Onyx Gothic Chess Pieces mid-endgame (drawn AFTER board!)
    # White King (x=12, y=7..11), White Knight/Queen (x=15, y=9..12), White Pawn (x=10, y=11..13)
    c.vline(12, 8, 11, cr[6])
    c.px(12, 7, ch[7])  # golden crown tip on White King
    c.vline(13, 9, 11, ink[0])

    c.vline(15, 9, 12, cr[5])
    c.px(15, 9, cr[6])
    c.px(10, 12, cr[6])
    c.px(10, 13, cw[3])

    # Black Onyx King (x=20, y=7..11), Black Bishop (x=18, y=10..13), Black Pawn (x=22, y=11..13)
    c.vline(20, 8, 11, kr[0])
    c.px(20, 7, R["red"][4])  # crimson ruby finial on Black King!
    c.px(19, 9, kr[4])

    c.vline(18, 10, 13, kr[1])
    c.px(18, 10, kr[4])
    c.px(22, 12, kr[1])
    c.px(22, 11, kr[3])
    return c


def make_gdn_lnt() -> Canvas:
    """gm-w04-gdn-lnt (1x3 = 16x48): Pointed gothic stone path lantern glowing soft amber."""
    c = Canvas(1, 3)
    draw_ground_shadow(c, 8.0, 44.0, 6.0, 2.2)
    # Soft warm amber light touch on ground shadow
    c.px(7, 44, R["orange"][2])
    c.px(8, 44, R["orange"][3])

    ink = R["ink"]
    st = R["stone"]
    kr = R["kuro"]
    ms = R["moss"]
    org = R["orange"]

    # Mossy 3/4 Octagonal Carved Stone Plinth Base (x=3..12, y=37..44)
    c.rect(3, 40, 12, 44, ink[0])
    c.hline(4, 11, 40, st[4])
    c.rect(4, 41, 11, 43, st[2])
    c.px(4, 42, ms[3])
    c.px(5, 43, ms[2])
    c.rect(4, 37, 11, 39, ink[0])
    c.hline(5, 10, 37, st[4])
    c.hline(5, 10, 38, st[2])

    # Slender Chamfered Gothic Stone Shaft (x=5..10, y=23..36) + Carved Collar Ring
    for y in range(23, 37):
        is_collar = y == 29
        c.px(5, y, ink[0])
        c.px(6, y, st[5] if is_collar else st[4])
        c.px(7, y, st[4] if is_collar else st[3])
        c.px(8, y, st[3] if is_collar else st[2])
        c.px(9, y, st[2] if is_collar else st[1])
        c.px(10, y, ink[0])

    # Flared Stone Lantern Chamber Shelf (x=3..12, y=21..23)
    c.rect(3, 21, 12, 23, ink[0])
    c.hline(4, 11, 21, st[5])
    c.hline(4, 11, 22, st[3])

    # Stone Lantern Housing with Pointed Lancet Leaded-Glass Windows (x=3..12, y=12..20)
    c.rect(3, 12, 12, 20, ink[0])
    # Left, Center & Right stone corner mullions
    c.vline(4, 12, 20, st[4])
    c.vline(11, 12, 20, st[2])

    # Steep Pointed Gothic Stone Spire Roof & Crocket Finial (x=2..13, y=3..12)
    c.hline(2, 13, 12, ink[0])
    c.hline(3, 12, 11, st[5])
    for y in range(5, 11):
        hw = 1 + (y - 5) // 2 + (1 if y >= 9 else 0)
        x0, x1 = 8 - hw, 7 + hw
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])
        for x in range(x0, x1 + 1):
            c.px(x, y, st[5] if x < 8 else (st[3] if x == 8 else st[2]))
        # Gothic stone crocket spurs jutting 1px on spire ribs
        if y in (7, 9):
            c.px(x0 - 1, y, st[4])
    # Pointed stone finial tip (y=2..4)
    c.vline(7, 2, 4, st[5])
    c.vline(8, 3, 4, ink[0])

    # Soft Warm Amber Leaded-Glass Glow inside Lancet Panes (drawn AFTER outlining!)
    c.rect(5, 14, 10, 20, org[3])
    c.hline(6, 9, 13, org[3])  # pointed gothic arch window top
    c.rect(6, 15, 9, 19, org[4])
    c.px(7, 16, org[5])
    c.px(7, 17, org[5])
    c.px(8, 17, org[5])
    # Delicate dark lead-came cross mullion over glowing glass
    c.vline(8, 13, 20, kr[2])
    c.hline(5, 10, 17, kr[2])
    c.px(7, 17, org[5])  # keep candle core bright left of mullion
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w04-gdn-gzb", 4, 4, "Class A", make_gdn_gzb),
    ("gm-w04-gdn-arc", 4, 4, "Class A", make_gdn_arc),
    ("gm-w04-gdn-sun", 2, 3, "Class A", make_gdn_sun),
    ("gm-w04-gdn-stt", 3, 4, "Class A", make_gdn_stt),
    ("gm-w04-gdn-bth", 2, 2, "Class B", make_gdn_bth),
    ("gm-w04-gdn-swg", 3, 3, "Class A", make_gdn_swg),
    ("gm-w04-gdn-crw", 2, 3, "Class A", make_gdn_crw),
    ("gm-w04-gdn-urn", 2, 3, "Class A", make_gdn_urn),
    ("gm-w04-gdn-chs", 2, 2, "Class B", make_gdn_chs),
    ("gm-w04-gdn-lnt", 1, 3, "Class A", make_gdn_lnt),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(62, max_sp_h + 18)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM04 Cursed Forest & Carriage - Batch gm04_b05 Estate Rose Gazebo, Trellis Arch, Sundial, Statue & Raven Perch (4x QA)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 31, 44, 255),
            outline=(58, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 46, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 56, 72, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(88, 98, 122, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(38, 44, 58, 255),
            outline=(90, 100, 124, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w04-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(236, 240, 248, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 168, 190, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
