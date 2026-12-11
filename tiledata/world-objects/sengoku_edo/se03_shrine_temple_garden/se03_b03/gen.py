#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se03_b03.

World: sengoku_edo / Category: se03_shrine_temple_garden / Batch: se03_b03
Title: 가레산스이 선 정원·연못·시시오도시·석교 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for p_cand in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if p_cand.exists() and str(p_cand) not in sys.path:
        sys.path.insert(0, str(p_cand))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            px = self.buf[y, x]
            return (int(px[0]), int(px[1]), int(px[2]), int(px[3]))
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
        if len(pts) < 3:
            return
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
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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


def paint_clustered_puffs(
    c: Canvas,
    lobes: list[tuple[float, float, float, float]],
    tones: list[RGBA],
    seed_offset: int = 0,
) -> None:
    """Paint organic irregular multi-lobed moss/foliage clusters (never smooth lollipop ellipses).

    tones: [deep_crevice, dark_shadow, mid_body, lit_tuft, bright_tip] (5 tones)
    Each lobe is (cx, cy, rx, ry). Overlapping small lobes create irregular scalloped contours
    with deep crevice pockets between lobes and top-left sunlit micro-tufts.
    """
    assert len(tones) >= 5
    # Pass 1: dark base & outer scalloped pockets
    for idx, (cx, cy, rx, ry) in enumerate(lobes):
        x_min = max(0, int(cx - rx - 2))
        x_max = min(c.w - 1, int(cx + rx + 2))
        y_min = max(0, int(cy - ry - 2))
        y_max = min(c.h - 1, int(cy + ry + 2))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                # Irregular organic angular perturbation so edges are tufted, not smooth arcs
                h_n = ((x * 13 + y * 29 + idx * 17 + seed_offset) & 7) / 24.0 - 0.14
                d2 = dx * dx + dy * dy + h_n
                if d2 <= 1.05:
                    if dy > 0.45 or dx > 0.55:
                        c.px(x, y, tones[0])
                    else:
                        c.px(x, y, tones[1])

    # Pass 2: sculpted mid-body & top-left sunlit tuft clusters per lobe (preserving inter-lobe crevices)
    for idx, (cx, cy, rx, ry) in enumerate(lobes):
        x_min = max(0, int(cx - rx - 1))
        x_max = min(c.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(c.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                jitter = (((x * 19 + y * 11 + idx * 7 + seed_offset) & 3) - 1.5) * 0.08
                d2 = dx * dx + dy * dy + jitter
                if d2 <= 0.78:
                    # Top-left directional light vector
                    light = -0.58 * dx - 0.72 * dy
                    if light > 0.34 and d2 <= 0.52:
                        c.px(x, y, tones[4] if ((x + y + idx) % 3 != 0) else tones[3])
                    elif light > -0.05:
                        c.px(x, y, tones[3] if ((x * 3 + y) % 4 != 0) else tones[2])
                    elif light > -0.42:
                        c.px(x, y, tones[2])
                    else:
                        c.px(x, y, tones[1])
        # Deep inter-lobe crevice accent on lower-right edge of upper lobes
        cr_x = int(round(cx + rx * 0.45))
        cr_y = int(round(cy + ry * 0.55))
        if c.get(cr_x, cr_y)[3] == 255:
            c.px(cr_x, cr_y, tones[0])


def paint_craggy_boulder(
    c: Canvas,
    poly_base: list[tuple[float, float]],
    poly_top: list[tuple[float, float]],
    ridge_x: int,
    ramp: list[RGBA],
    seed: int = 0,
) -> None:
    """Sculpt an angular 3/4 Japanese garden rock with distinct top plateau, sunlit left face,
    shaded right face, stratified fractures, and self-colored dark contour."""
    # Ramp expects >= 7 tones (e.g. kuro[0..6], stone[0..6], ibushi[0..6])
    c.polygon(poly_base, ramp[0])

    # Shrink interior by 1px via bounding scan + neighbor check for crisp non-boxy stone contour
    xs = [int(p[0]) for p in poly_base]
    ys = [int(p[1]) for p in poly_base]
    x0, x1 = max(0, min(xs) - 1), min(c.w - 1, max(xs) + 1)
    y0, y1 = max(0, min(ys) - 1), min(c.h - 1, max(ys) + 1)

    inside: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if c.get(x, y) == ramp[0]:
                inside.add((x, y))

    for (x, y) in inside:
        # Keep 1px dark material contour around outer rock silhouette (lighter on top-left rim)
        is_edge = any((x + dx, y + dy) not in inside for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            if (x, y - 1) not in inside and x <= ridge_x + 2:
                c.px(x, y, ramp[2])
            elif (x - 1, y) not in inside:
                c.px(x, y, ramp[1])
            else:
                c.px(x, y, ramp[0])
            continue

        # Left sunlit front facet vs right shaded front facet
        if x < ridge_x:
            strata = ((y * 3 + x + seed) % 7)
            col = ramp[3] if strata not in (0, 5) else (ramp[4] if strata == 5 else ramp[2])
            if x < ridge_x - 3 and (y + seed) % 4 == 0:
                col = ramp[4]
        elif x == ridge_x:
            col = ramp[4] if (y + seed) % 3 != 0 else ramp[3]
        else:
            strata = ((y * 2 - x + seed) % 6)
            col = ramp[2] if strata in (1, 2) else (ramp[1] if strata != 0 else ramp[0])
        c.px(x, y, col)

    # Top 3/4 sunlit plateau facet
    c.polygon(poly_top, ramp[4])
    txs = [int(p[0]) for p in poly_top]
    tys = [int(p[1]) for p in poly_top]
    for y in range(max(0, min(tys)), min(c.h - 1, max(tys)) + 1):
        for x in range(max(0, min(txs)), min(c.w - 1, max(txs)) + 1):
            if c.get(x, y) == ramp[4]:
                if x <= ridge_x and ((x + y + seed) % 3 != 0):
                    c.px(x, y, ramp[5])
                if x <= ridge_x - 2 and y <= min(tys) + 2:
                    c.px(x, y, ramp[6])


# ---------------------------------------------------------------------------
# 1. se-w03-zen-rock (4x3 = 64x48, Class B)
# 선 정원 이끼 낀 삼존석 정원 바위 군락
# Harmonious Zen garden triad of weathered dark-grey boulders cradled in velvet green moss.
# ---------------------------------------------------------------------------
def make_zen_rock() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stn = R["stone"]
    ibu = R["ibushi"]
    mos = R["moss"]
    mid = R["midori"]
    fol = R["foliage"]
    crm = R["cream"]
    kin = R["kinari"]
    asp = R["asphalt"]

    # --- 1) Organic Raked White-Gravel Ripple Apron (Samon 砂紋) hugging the moss island ---
    apron_lobes = [
        (31, 32, 27, 12),
        (16, 33, 14, 10),
        (46, 34, 14, 10),
        (31, 28, 20, 11),
    ]
    for y in range(15, 46):
        for x in range(2, 62):
            d_min = min(
                math.hypot((x - cx) / rx, (y - cy) / ry)
                for cx, cy, rx, ry in apron_lobes
            )
            if d_min <= 1.06:
                ring = int(round(d_min * 11.5))
                if d_min > 0.99:
                    c.px(x, y, kin[2] if y > 33 else kin[3])
                elif ring % 2 == 0:
                    c.px(x, y, crm[6] if x < 36 else crm[5])
                else:
                    c.px(x, y, kin[3] if y > 30 else crm[4])

    # Ground contact shadow along lower-right moss island base
    for x in range(8, 56):
        y_sh = 42 + (1 if 18 <= x <= 44 else 0)
        if c.get(x, y_sh)[3] == 255:
            c.px(x, y_sh, asp[1])

    # --- 2) Multi-Lobed Velvet Green Moss Island Cushion (Sugi-goke 杉苔) ---
    moss_tones = [mos[0], mos[1], mos[2], mos[4], mid[6]]
    moss_island_lobes = [
        (14, 33, 8.5, 5.2),
        (21, 35, 9.0, 5.8),
        (31, 36, 10.5, 6.2),
        (41, 35, 9.0, 5.6),
        (49, 34, 7.8, 5.0),
        (25, 29, 8.5, 5.0),
        (37, 30, 8.5, 5.0),
        (11, 31, 5.5, 3.8),
        (53, 32, 5.2, 3.6),
    ]
    paint_clustered_puffs(c, moss_island_lobes, moss_tones, seed_offset=3)

    # --- 3) Central Tall Master Boulder (Chusonseki 中尊石, x=21..41, y=4..35) ---
    master_base = [
        (28, 4), (34, 5), (38, 11), (41, 20), (40, 32),
        (34, 35), (25, 35), (21, 29), (22, 17), (25, 9),
    ]
    master_top = [
        (28, 5), (33, 6), (36, 11), (32, 14), (26, 12), (25, 8),
    ]
    paint_craggy_boulder(c, master_base, master_top, ridge_x=31, ramp=kur[:7], seed=5)
    # Deep diagonal fissure & weathered quartz vein on master stone
    c.line(29, 13, 26, 26, kur[0])
    c.line(30, 14, 27, 25, kur[5])
    c.line(34, 15, 37, 29, kur[0])
    # Secondary sunlit shoulder shelf on master boulder
    c.polygon([(23, 18), (29, 17), (30, 21), (23, 21)], kur[5])
    c.hline(24, 28, 18, kur[6])

    # --- 4) Left Leaning Attendant Boulder (Wakiji 脇侍石, x=8..25, y=16..36) ---
    left_base = [
        (13, 16), (19, 17), (24, 22), (25, 33),
        (19, 36), (11, 35), (8, 29), (9, 21),
    ]
    left_top = [
        (13, 17), (18, 18), (22, 22), (17, 24), (11, 22),
    ]
    paint_craggy_boulder(c, left_base, left_top, ridge_x=16, ramp=stn, seed=11)
    c.line(15, 24, 13, 33, stn[0])
    c.line(16, 24, 14, 32, stn[4])

    # --- 5) Right Low Horizontal Reclining Boulder (Fushiseki 伏石, x=38..55, y=21..37) ---
    right_base = [
        (42, 21), (50, 21), (55, 25), (55, 33),
        (50, 36), (40, 36), (38, 31), (39, 24),
    ]
    right_top = [
        (42, 22), (49, 22), (53, 25), (49, 28), (41, 27), (40, 24),
    ]
    paint_craggy_boulder(c, right_base, right_top, ridge_x=46, ramp=ibu[:7], seed=19)
    c.line(45, 28, 47, 34, ibu[0])

    # --- 6) Foreground Low Companion Stone (Soe-ishi 添石, x=26..35, y=32..39) ---
    fore_base = [(28, 32), (33, 32), (35, 35), (34, 38), (27, 38), (26, 35)]
    fore_top = [(28, 33), (32, 33), (33, 35), (28, 35)]
    paint_craggy_boulder(c, fore_base, fore_top, ridge_x=30, ramp=stn, seed=23)

    # --- 7) Clustered Velvet Moss Tufts Clinging to Rock Saddles & Bases ---
    rock_moss_tones = [fol[0], mos[1], mos[3], mos[4], fol[6]]
    saddle_lobes = [
        # Saddle between left & master boulder
        (22, 33, 3.8, 2.5),
        (25, 34, 3.2, 2.3),
        (19, 35, 3.5, 2.2),
        # Crevice moss on master boulder shelf
        (33, 23, 2.8, 1.9),
        (35, 24, 2.4, 1.8),
        # Saddle between master & right reclining rock
        (38, 33, 3.6, 2.4),
        (41, 35, 3.8, 2.5),
        (36, 36, 3.2, 2.2),
        # Outer moss tufts
        (12, 34, 3.2, 2.2),
        (51, 35, 3.0, 2.1),
    ]
    paint_clustered_puffs(c, saddle_lobes, rock_moss_tones, seed_offset=29)

    return c


# ---------------------------------------------------------------------------
# 2. se-w03-zen-shis (2x2 = 32x32, Class A)
# 딱 소리 나는 대나무 시시오도시(물방아)·수반
# Tilting green bamboo shishi-odoshi water rocker tipping over a mossy carved stone basin.
# ---------------------------------------------------------------------------
def make_zen_shis() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    grn = R["green"]
    mid = R["midori"]
    fol = R["foliage"]
    mos = R["moss"]
    yel = R["yellow"]
    dwd = R["darkwood"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow & wet dark river-pebble drain bed
    c.ellipse(16, 26, 13, 4.5, asp[0])
    c.ellipse(15, 25, 12, 4.0, kur[1])
    for px_x, px_y, pcol in (
        (5, 27, kur[3]), (8, 28, stn[2]), (19, 27, kur[2]),
        (22, 28, stn[3]), (26, 27, kur[3]), (28, 25, kur[2]),
    ):
        c.rect(px_x, px_y, px_x + 1, px_y + 1, pcol)

    # --- 1) Carved Mossy Granite Tsukubai Water Basin (left-front, x=2..17, y=13..28) ---
    # Front cylindrical stone belly (y=17..28)
    c.ellipse(9.5, 23.0, 7.5, 4.8, stn[0])
    c.rect(2, 18, 17, 23, stn[0])
    for y in range(18, 27):
        for x in range(3, 17):
            if c.get(x, y)[3] == 0:
                continue
            dx = x - 9.5
            if dx < -3.5:
                col = stn[3] if (x + y) % 3 != 0 else stn[4]
            elif dx < 1.5:
                col = stn[4] if y < 23 else stn[3]
            elif dx < 4.5:
                col = stn[2]
            else:
                col = stn[1]
            c.px(x, y, col)
    # 3/4 Top thick carved granite rim (y=13..21)
    c.ellipse(9.5, 17.0, 7.5, 4.4, stn[1])
    c.ellipse(9.5, 16.8, 6.8, 3.8, stn[4])
    # Sunlit top-left stone rim arc
    for x in range(4, 14):
        c.px(x, 14 if 6 <= x <= 12 else 15, stn[6] if x < 10 else stn[5])

    # Clear deep water inside basin + concentric droplet ripple rings
    c.ellipse(9.5, 17.2, 4.8, 2.5, gls[1])
    c.ellipse(9.5, 17.5, 4.0, 2.0, tel[2])
    c.px(8, 17, gls[5])
    c.px(9, 16, whi[6])
    c.px(10, 16, gls[5])
    c.px(11, 17, gls[4])
    c.px(9, 18, gls[6])

    # Organic irregular multi-lobed moss tufts clinging to damp basin wall & rim
    basin_moss = [
        (4.0, 22.0, 2.3, 1.8),
        (6.2, 23.5, 2.5, 1.9),
        (13.8, 23.0, 2.4, 1.8),
        (15.5, 21.2, 2.0, 1.7),
    ]
    paint_clustered_puffs(c, basin_moss, [mos[0], mos[1], mos[2], mos[4], fol[6]], seed_offset=7)

    # --- 2) Striking Anvil Rock (Makura-ishi, right-rear base x=23..29, y=21..26) ---
    c.polygon([(23, 22), (28, 21), (30, 24), (29, 26), (23, 26)], kur[0])
    c.polygon([(24, 22), (28, 22), (29, 24), (24, 24)], stn[4])
    c.hline(24, 27, 22, stn[5])
    c.hline(24, 28, 25, kur[2])

    # --- 3) Tall Vertical Green Bamboo Water Supply Post & Spout (x=24..27, y=2..22) ---
    c.rect(24, 2, 27, 22, grn[0])
    c.vline(25, 3, 21, grn[4])
    c.vline(26, 3, 21, grn[2])
    # Open bamboo top cap (3/4 ellipse)
    c.hline(24, 27, 2, yel[4])
    c.hline(25, 26, 3, dwd[1])
    # Crisp bamboo culm node rings
    for ny in (7, 13, 19):
        c.hline(24, 27, ny, mid[6])
        c.hline(24, 27, ny + 1, grn[1])

    # Angled upper feed spout bamboo pipe (x=14..24, y=5..8) pouring water into rocker
    c.line(24, 5, 15, 7, grn[1])
    c.line(24, 6, 14, 8, grn[4])
    c.line(24, 7, 15, 9, grn[2])
    c.px(19, 6, mid[6])  # bamboo joint node
    c.px(14, 8, yel[4])  # cut bamboo lip
    # Falling sparkling water stream & droplets into tilting bamboo mouth (x=13..14, y=9..12)
    c.vline(13, 9, 12, gls[5])
    c.px(13, 10, whi[6])
    c.px(14, 11, gls[6])
    # Water splash pouring from rocker nose down into stone basin (x=10, y=13..16)
    c.vline(10, 13, 16, gls[5])
    c.px(10, 14, whi[6])
    c.px(9, 15, gls[6])

    # --- 4) Rear Bamboo Pivot Upright + Tilting Shishi-odoshi Rocker Tube + Front Upright ---
    # Rear upright stake (x=19..20, y=12..25)
    c.vline(19, 12, 25, grn[3])
    c.vline(20, 12, 25, grn[1])

    # Diagonal tilting green bamboo rocker arm (x=10..28, tipping left-down toward basin!)
    # Left mouth around (11, 12..14), pivot at (19, 16..18), tail above anvil stone at (27, 20..22)
    for step in range(18):
        bx = 11 + step
        by = 12 + (step * 8) // 17
        c.px(bx, by - 1, grn[0])
        c.px(bx, by, mid[6] if step % 6 == 4 else grn[4])
        c.px(bx, by + 1, grn[3] if step % 6 != 4 else grn[2])
        c.px(bx, by + 2, grn[1])
        c.px(bx, by + 3, grn[0])

    # Slanted hollow cut bamboo mouth at left tip (x=10..12, y=11..14) filled with water
    c.px(10, 12, yel[4])
    c.px(11, 11, yel[5])
    c.px(10, 13, gls[5])
    c.px(11, 12, whi[6])
    c.px(12, 12, yel[3])

    # Front bamboo pivot upright post + black shuro-nawa palm-twine cross-lashing (x=17..19, y=14..28)
    c.vline(17, 14, 27, grn[0])
    c.vline(18, 14, 27, grn[4])
    c.vline(19, 14, 27, grn[2])
    c.hline(17, 19, 14, yel[4])
    c.hline(17, 19, 22, mid[6])
    # Black palm-rope X-binding knot at pivot (x=17..20, y=16..18)
    c.rect(17, 16, 20, 18, kur[0])
    c.px(18, 16, kur[2])
    c.px(19, 17, kur[2])

    # --- 5) Small Multi-Lobed Garden Fern/Moss Tuft at Right Corner (x=25..30, y=25..30) ---
    fern_lobes = [
        (26.5, 27.5, 2.2, 1.7),
        (28.8, 28.2, 2.0, 1.6),
        (25.0, 28.8, 1.8, 1.5),
    ]
    paint_clustered_puffs(c, fern_lobes, [fol[0], fol[1], fol[3], grn[4], fol[6]], seed_offset=13)

    return c


# ---------------------------------------------------------------------------
# 3. se-w03-zen-brdg (4x3 = 64x48, Class A)
# 연못 위 주홍빛 아치형 다이코바시(북다리)
# Steeply arched vermilion-railed Japanese garden drum-bridge spanning clear pond water.
# ---------------------------------------------------------------------------
def make_zen_brdg() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    mapl = R["maple"]
    red = R["red"]
    aka = R["aka"]
    ced = R["cedar"]
    flw = R["floorwood"]
    wd = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    stn = R["stone"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    mos = R["moss"]
    fol = R["foliage"]
    whi = R["white"]
    asp = R["asphalt"]

    def arch_rise(x: int) -> int:
        """Smooth drum-bridge parabolic rise (0 at x=6/57, peaking at 11px around x=31..32)."""
        t = (x - 31.5) / 25.5
        t2 = min(1.0, t * t)
        return int(round(11.0 * (1.0 - t2)))

    # --- 1) Serene Pond Water Channel Running Vertically Under Bridge (x=14..49, y=13..46) ---
    for y in range(13, 47):
        for x in range(14, 50):
            # Scalloped natural pond shoreline curve
            edge_wobble = int(2.0 * math.sin(y * 0.35))
            if x < 16 + edge_wobble or x > 47 + edge_wobble:
                continue
            # Deep reflective emerald-teal pond water + soft crimson bridge reflection below y=33
            if y < 31:
                col = gls[0] if y < 27 else gls[1]
            elif 32 <= y <= 38 and 21 <= x <= 42 and (x + y) % 3 == 0:
                col = mapl[1] if y < 36 else gls[2]
            else:
                col = tel[1] if (x + y * 2) % 5 != 0 else gls[2]
            c.px(x, y, col)

    # Crisp horizontal pond ripples & a small orange-white koi swimming below the arch!
    for rx0, rx1, ry, rcol in (
        (22, 27, 40, gls[4]), (35, 41, 37, gls[5]),
        (25, 31, 44, gls[4]), (38, 42, 42, gls[3]),
    ):
        c.hline(rx0, rx1, ry, rcol)
    # Tiny koi at (28..33, 41..42)
    c.hline(29, 32, 41, whi[5])
    c.px(30, 41, org[4])
    c.px(31, 41, org[3])
    c.px(28, 42, whi[6])
    c.px(33, 42, gls[5])

    # --- 2) Left & Right Mossy Granite Pond Embankments & Bridge Abutments ---
    for side_x0, side_x1 in ((2, 16), (47, 61)):
        c.rect(side_x0, 24, side_x1, 44, asp[0])
        # Irregular stacked granite embankment boulders
        stones = (
            [(4, 26, 5, 4), (10, 25, 6, 5), (4, 33, 6, 5), (11, 34, 5, 6), (5, 40, 8, 4)]
            if side_x0 < 20
            else [(48, 25, 6, 5), (55, 26, 5, 4), (48, 34, 5, 6), (54, 33, 6, 5), (50, 40, 8, 4)]
        )
        for sx, sy, sw, sh in stones:
            c.rect(sx, sy, sx + sw, sy + sh, kur[0])
            c.rect(sx + 1, sy + 1, sx + sw - 1, sy + 2, stn[4])
            c.hline(sx + 1, sx + sw - 2, sy + 1, stn[5])
            c.rect(sx + 1, sy + 3, sx + sw - 1, sy + sh - 1, stn[2])

    # Multi-lobed moss tufts along both stone pond banks
    bank_moss = [
        (5.5, 24.5, 3.2, 2.2), (10.5, 23.5, 3.0, 2.0), (13.5, 39.5, 2.8, 2.0), (6.5, 42.0, 3.4, 2.1),
        (50.5, 23.5, 3.0, 2.0), (56.5, 24.5, 3.2, 2.2), (49.5, 39.5, 2.8, 2.0), (56.5, 42.0, 3.4, 2.1),
    ]
    paint_clustered_puffs(c, bank_moss, [mos[0], mos[1], mos[2], mos[4], fol[6]], seed_offset=17)

    # --- 3) Rear Vermilion Lacquered Parapet Railing (y_deck_top - 8 .. y_deck_top) ---
    post_xs = (7, 21, 32, 42, 56)
    for x in range(6, 58):
        rise = arch_rise(x)
        y_top_deck = 26 - rise
        y_rail_top = y_top_deck - 8
        y_rail_mid = y_top_deck - 4
        # Top curved kouhan handrail (vermilion sunlit top edge)
        c.px(x, y_rail_top - 1, mapl[1])
        c.px(x, y_rail_top, aka[5] if x < 36 else mapl[4])
        c.px(x, y_rail_top + 1, mapl[3])
        # Middle horizontal rail (hirageta)
        c.px(x, y_rail_mid, mapl[4])
        c.px(x, y_rail_mid + 1, mapl[2])
        # Vertical balusters every 4px
        if (x - 7) % 4 == 0:
            c.vline(x, y_rail_top + 2, y_top_deck, mapl[3])
            c.vline(x + 1, y_rail_top + 2, y_top_deck, mapl[1])

    # Rear main posts + golden bronze Giboshi (擬宝珠) onion finials
    for px_p in post_xs:
        rise = arch_rise(px_p)
        y_top_deck = 26 - rise
        y_post_top = y_top_deck - 10
        c.rect(px_p - 1, y_post_top + 2, px_p + 1, y_top_deck, mapl[1])
        c.vline(px_p, y_post_top + 2, y_top_deck, red[3])
        # Golden bronze giboshi finial
        c.rect(px_p - 1, y_post_top, px_p + 1, y_post_top + 2, cha[5])
        c.px(px_p, y_post_top - 1, yel[5])
        c.px(px_p - 1, y_post_top, cha[7])
        c.px(px_p, y_post_top, org[5])

    # --- 4) 3/4 Arched Wooden Plank Walkway Deck (10px deep top plane + transverse stepping cleats) ---
    for x in range(6, 58):
        rise = arch_rise(x)
        y0 = 26 - rise
        y1 = 35 - rise
        is_cleat = ((x - 6) % 3 == 0)
        for y in range(y0, y1 + 1):
            if y == y0:
                c.px(x, y, wd[1])
            elif is_cleat:
                # Raised transverse anti-slip cedar batten across the drum deck
                c.px(x, y, ced[5] if x < 36 else ced[4])
            else:
                plank_band = (y - y0) % 3
                if plank_band == 0:
                    c.px(x, y, ced[3])
                elif plank_band == 1:
                    c.px(x, y, flw[4] if x < 34 else flw[3])
                else:
                    c.px(x, y, flw[3] if x < 34 else ced[2])

    # Stone approach threshold steps at left (x=3..6) and right (x=57..60) ends
    for sx0, sx1 in ((3, 6), (57, 60)):
        c.rect(sx0, 27, sx1, 38, stn[0])
        c.rect(sx0 + 1, 28, sx1 - 1, 35, stn[4])
        c.hline(sx0 + 1, sx1 - 1, 28, stn[5])
        c.rect(sx0 + 1, 36, sx1 - 1, 38, stn[2])

    # --- 5) Heavy Curved Vermilion Arch Girder (Keta 桁) & Shadowed Vault Underside ---
    for x in range(6, 58):
        rise = arch_rise(x)
        y_front_edge = 36 - rise
        # Crisp sunlit deck kerb + heavy arched vermilion bridge girder (5px vertical face)
        c.px(x, y_front_edge, aka[5])
        c.px(x, y_front_edge + 1, mapl[4])
        c.px(x, y_front_edge + 2, mapl[3])
        c.px(x, y_front_edge + 3, mapl[2])
        c.px(x, y_front_edge + 4, mapl[0])
        # Deep arched timber vault soffit beneath girder
        if 12 <= x <= 51:
            c.px(x, y_front_edge + 5, dwd[0])
            if 16 <= x <= 47:
                c.px(x, y_front_edge + 6, dwd[1])

    # Decorative golden bronze kugi-kakushi rivet plates along front curved girder
    for gx in (14, 26, 37, 49):
        gy = 38 - arch_rise(gx)
        c.rect(gx, gy, gx + 1, gy + 1, cha[6])
        c.px(gx, gy, yel[5])

    # --- 6) Front Vermilion Parapet Railing + Golden Bronze Giboshi Finials ---
    for x in range(6, 58):
        rise = arch_rise(x)
        y_deck_front = 35 - rise
        y_f_top = y_deck_front - 8
        y_f_mid = y_deck_front - 4
        c.px(x, y_f_top - 1, mapl[0])
        c.px(x, y_f_top, aka[6] if x < 34 else red[3])
        c.px(x, y_f_top + 1, mapl[3])
        c.px(x, y_f_mid, red[3])
        c.px(x, y_f_mid + 1, mapl[1])
        if (x - 8) % 4 == 0:
            c.vline(x, y_f_top + 2, y_deck_front, red[3])
            c.vline(x + 1, y_f_top + 2, y_deck_front, mapl[1])

    for px_p in post_xs:
        rise = arch_rise(px_p)
        y_deck_front = 36 - rise
        y_post_top = y_deck_front - 11
        c.rect(px_p - 1, y_post_top + 3, px_p + 1, y_deck_front + 1, mapl[0])
        c.vline(px_p - 1, y_post_top + 3, y_deck_front, red[4])
        c.vline(px_p, y_post_top + 3, y_deck_front, mapl[3])
        # Gleaming golden bronze giboshi onion finial
        c.rect(px_p - 1, y_post_top + 1, px_p + 1, y_post_top + 2, cha[6])
        c.px(px_p, y_post_top, yel[5])
        c.px(px_p - 1, y_post_top + 1, yel[5])
        c.px(px_p, y_post_top + 1, org[5])
        c.px(px_p + 1, y_post_top + 2, cha[4])

    return c


# ---------------------------------------------------------------------------
# 4. se-w03-zen-stbr (4x2 = 64x32, Class A)
# 연못 위 납작 화강암 한 장 석교(이시바시)
# Minimalist single-slab curved grey granite Zen garden footbridge.
# ---------------------------------------------------------------------------
def make_zen_stbr() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stn = R["stone"]
    con = R["concrete"]
    flg = R["flagstone"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    mos = R["moss"]
    fol = R["foliage"]
    whi = R["white"]
    asp = R["asphalt"]

    def slab_rise(x: int) -> int:
        """Low Zen monolithic granite camber (0 at x=6/57, gentle 4px arch at center)."""
        t = (x - 31.5) / 25.5
        t2 = min(1.0, t * t)
        return int(round(4.2 * (1.0 - t2)))

    # --- 1) Clear Zen Garden Brook Channel Running Vertically Under the Stone Slab (x=17..46, y=2..30) ---
    for y in range(2, 30):
        wob = int(1.6 * math.sin(y * 0.42))
        x_l = 18 + wob
        x_r = 45 + wob
        for x in range(x_l, x_r + 1):
            if y < 8:
                col = tel[2] if (x + y) % 4 != 0 else gls[3]
            elif y <= 23:
                # Deep cool shadow cast on water directly beneath granite slab
                col = gls[0] if 10 <= y <= 21 else gls[1]
            else:
                col = tel[2] if (x * 2 + y) % 5 != 0 else gls[4]
            c.px(x, y, col)

    # Crisp horizontal brook water glints above & below the slab
    c.hline(25, 31, 4, gls[5])
    c.px(27, 4, whi[6])
    c.hline(34, 39, 6, gls[4])
    c.hline(23, 29, 26, gls[5])
    c.px(26, 26, whi[6])
    c.hline(33, 40, 28, gls[5])

    # --- 2) Natural Granite Brook Bank Stones & Abutment Boulders on Left & Right ---
    bank_rocks = [
        # Left bank (x=3..19)
        (11, 4, 7, 5), (5, 7, 7, 5), (12, 21, 7, 6), (4, 20, 8, 6), (9, 25, 7, 5),
        # Right bank (x=44..60)
        (45, 4, 7, 5), (51, 7, 7, 5), (44, 21, 7, 6), (51, 20, 8, 6), (47, 25, 7, 5),
    ]
    for rx, ry, rw, rh in bank_rocks:
        c.rect(rx, ry, rx + rw, ry + rh, asp[0])
        c.rect(rx, ry, rx + rw, ry + rh - 1, kur[0])
        c.rect(rx + 1, ry + 1, rx + rw - 1, ry + 2, flg[4])
        c.hline(rx + 1, rx + rw - 2, ry + 1, stn[5])
        c.rect(rx + 1, ry + 3, rx + rw - 1, ry + rh - 2, flg[2])

    # --- 3) Single-Slab Curved Chiseled Grey Granite Footbridge (Ishibashi 石橋, x=4..59) ---
    for x in range(4, 60):
        rise = slab_rise(x)
        # Taper slightly near ends for hand-dressed natural slab silhouette
        end_trim = 1 if x in (4, 5, 58, 59) else 0
        y_top = 9 - rise + end_trim
        y_front = 19 - rise - end_trim
        y_bot = y_front + 4

        # Rear dark stone contour
        c.px(x, y_top - 1, stn[1] if x < 42 else stn[0])

        # Broad 3/4 walkable hand-dressed pale-grey granite top plane (y_top .. y_front)
        for y in range(y_top, y_front + 1):
            if y == y_top:
                # Top-left sunlit chamfered bevel
                c.px(x, y, whi[5] if x < 34 else stn[6])
            elif y == y_front:
                # Crisp front sunlit upper arris before vertical slab thickness drops
                c.px(x, y, stn[6] if x < 40 else stn[5])
            else:
                # Subtle hand-chiseled nomi-giri granite grain speckles (low contrast on walking face)
                g = (x * 7 + y * 13) % 11
                if g == 0:
                    c.px(x, y, con[6] if x < 36 else stn[5])
                elif g in (3, 8):
                    c.px(x, y, stn[4])
                else:
                    c.px(x, y, stn[5] if x < 44 else con[4])

        # Rough-split thick granite front vertical face (4px slab thickness)
        c.px(x, y_front + 1, stn[3] if (x % 5 != 0) else stn[4])
        c.px(x, y_front + 2, stn[2] if (x % 4 != 0) else stn[1])
        c.px(x, y_front + 3, stn[1] if (x % 3 != 0) else kur[1])
        c.px(x, y_bot, kur[0])

    # Left & right chiseled end-faces of the monolithic slab
    for ex, sign in ((4, 1), (59, -1)):
        c.vline(ex, 10, 22, stn[3] if sign > 0 else kur[0])

    # --- 4) Organic Multi-Lobed Velvet Moss Tufts on Slab Corners & Damp Bank Rocks ---
    stbr_moss = [
        (7.5, 9.5, 2.8, 1.8), (11.0, 8.8, 2.3, 1.6),
        (54.5, 19.0, 2.8, 1.8), (51.5, 18.2, 2.2, 1.6),
        (14.5, 25.0, 3.0, 2.0), (9.5, 26.5, 2.8, 1.9),
        (48.5, 25.0, 3.0, 2.0), (53.5, 26.5, 2.8, 1.9),
        (14.0, 5.5, 2.4, 1.7), (48.5, 5.5, 2.4, 1.7),
    ]
    paint_clustered_puffs(c, stbr_moss, [mos[0], mos[1], mos[3], mos[4], fol[6]], seed_offset=31)

    return c


# ---------------------------------------------------------------------------
# 5. se-w03-zen-koi (3x2 = 48x32, Class B)
# 비단잉어·수련 떠 있는 원형 석조 연못 수반
# Wide carved mossy stone garden pond basin dotted with orange-white koi and water lilies.
# ---------------------------------------------------------------------------
def make_zen_koi() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    org = R["orange"]
    red = R["red"]
    yel = R["yellow"]
    pnk = R["pink"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow around wide carved stone pond rim
    c.ellipse(23.5, 18.0, 21.5, 12.2, asp[0])

    # --- 1) Carved Interlocked Granite Boulder Rim (3/4 Raised Garden Pond Basin) ---
    # Outer dark stone shell
    c.ellipse(23.5, 16.5, 21.0, 12.2, kur[0])
    # Sculpted granite front apron wall (y=18..28) + sunlit top boulder ring
    for y in range(4, 29):
        for x in range(2, 46):
            if c.get(x, y) != kur[0]:
                continue
            dx = (x - 23.5) / 21.0
            dy = (y - 16.5) / 12.2
            r2 = dx * dx + dy * dy
            if r2 > 0.92:
                # Outer contour: lighter on top-left, dark on bottom-right
                c.px(x, y, stn[1] if (dx < 0.2 and dy < 0.1) else kur[0])
            elif y >= 22:
                # Chiseled front exterior stone basin wall with vertical mason joints
                angle_joint = int((math.atan2(y - 15.5, x - 23.5) + 3.2) * 5.2)
                if int((x + y * 0.3)) % 8 == 0:
                    c.px(x, y, kur[1])
                elif dx < -0.15:
                    c.px(x, y, stn[3] if angle_joint % 2 == 0 else ibu[4])
                elif dx < 0.35:
                    c.px(x, y, stn[2])
                else:
                    c.px(x, y, stn[1])
            else:
                # 3/4 Top carved stone coping blocks around the pond perimeter
                seg = int((math.atan2(y - 15.5, x - 23.5) + 3.15) * 3.8)
                ang = math.atan2(y - 15.5, x - 23.5)
                if abs((ang * 3.8) - round(ang * 3.8)) < 0.11:
                    c.px(x, y, stn[1])  # radial stone block seam
                elif dx + dy < -0.25:
                    c.px(x, y, stn[6] if (x + y + seg) % 3 != 0 else stn[5])
                elif dx + dy < 0.45:
                    c.px(x, y, stn[4] if seg % 2 == 0 else ibu[5])
                else:
                    c.px(x, y, stn[3])

    # --- 2) Inner 3/4 North Retaining Wall + Deep Crystal-Clear Koi Pond Water ---
    # Inner cavity opening (x=7..40, y=8..22)
    c.ellipse(23.5, 15.2, 16.2, 7.6, kur[0])
    # North inner vertical wet stone drop wall (3..4px visible below rear coping!)
    for y in range(8, 23):
        for x in range(7, 41):
            dx = (x - 23.5) / 15.6
            dy = (y - 15.4) / 7.1
            if dx * dx + dy * dy <= 1.0:
                # Wet inner wall at north edge before water surface starts ~3px lower
                dy_w = (y - 16.5) / 6.0
                if dx * dx + dy_w * dy_w > 1.0 and y < 16:
                    c.px(x, y, stn[1] if x > 22 else stn[2])
                else:
                    # Layered emerald-indigo pond depth
                    depth = dx * dx + dy_w * dy_w
                    if y <= 12 or depth > 0.78:
                        c.px(x, y, gls[0] if y <= 11 else gls[1])
                    elif depth > 0.42:
                        c.px(x, y, tel[1] if (x + y) % 3 != 0 else gls[2])
                    else:
                        c.px(x, y, tel[2] if (x + y * 2) % 4 != 0 else gls[3])

    # --- 3) Three Graceful Swimming Nishikigoi (Koi Carp) & Water Ripples ---
    # Koi 1: Red-and-white Kohaku curving left-center (x=13..20, y=14..17)
    c.hline(14, 18, 15, whi[6])
    c.hline(15, 19, 16, whi[5])
    c.px(13, 16, whi[5])   # tail fin
    c.px(12, 17, gls[5])   # tail wake
    c.px(16, 15, org[4])   # scarlet Kohaku saddle markings
    c.px(17, 15, red[3])
    c.px(18, 16, org[4])
    c.px(19, 15, whi[6])   # head nose
    c.px(17, 14, whi[5])   # pectoral fin
    c.px(17, 17, gls[5])   # lower fin

    # Koi 2: Golden Yamabuki Ogon gliding right-center (x=26..32, y=17..19)
    c.hline(27, 31, 18, org[5])
    c.px(28, 18, yel[5])
    c.px(29, 18, yel[5])
    c.px(26, 18, org[4])   # nose
    c.px(32, 17, yel[4])   # tail fin
    c.px(29, 17, yel[4])   # dorsal/pectoral fin
    c.px(29, 19, org[3])

    # Koi 3: Small calico Taisho Sanke near upper-center (x=21..25, y=12..13)
    c.hline(22, 24, 12, whi[5])
    c.px(23, 12, org[4])
    c.px(24, 13, kur[1])
    c.px(21, 13, gls[5])

    # Subtle water surface sparkle ripples
    c.hline(19, 22, 19, gls[5])
    c.px(20, 19, whi[6])
    c.hline(25, 27, 14, gls[4])

    # --- 4) Floating Notched Water-Lily Pads (Suiren 睡蓮) & Pink Lotus Blooms ---
    # Left-rear lily pad cluster (x=10..15, y=12..14) + blooming pink flower
    c.ellipse(12.5, 13.2, 2.6, 1.5, grn[2])
    c.ellipse(12.2, 13.0, 2.0, 1.1, grn[4])
    c.px(14, 13, gls[1])   # characteristic V-notch in lily pad!
    c.px(12, 12, pnk[4])   # pink water-lily petals
    c.px(13, 12, pnk[5])
    c.px(12, 13, yel[5])   # golden stamen center

    # Right lily pad pair (x=31..38, y=14..18) + pale pink-white bloom
    c.ellipse(34.5, 15.2, 2.8, 1.6, fol[3])
    c.ellipse(34.2, 15.0, 2.1, 1.1, grn[4])
    c.px(32, 15, tel[1])   # V-notch
    c.ellipse(32.5, 17.5, 2.0, 1.2, grn[3])
    c.px(32, 17, grn[4])
    # Water-lily blossom on right pad
    c.px(34, 14, pnk[5])
    c.px(35, 14, whi[6])
    c.px(35, 15, pnk[3])
    c.px(34, 15, yel[5])

    # --- 5) Organic Multi-Lobed Velvet Moss Tufts Spanning the Carved Stone Rim ---
    rim_moss = [
        (7.5, 10.5, 3.0, 2.0), (10.5, 8.5, 2.6, 1.8),
        (37.5, 9.5, 2.8, 1.9), (40.5, 12.0, 2.6, 1.9),
        (11.5, 23.5, 3.2, 2.1), (15.0, 25.0, 2.8, 1.9),
        (34.5, 24.0, 3.0, 2.0), (38.0, 22.0, 2.6, 1.8),
    ]
    paint_clustered_puffs(c, rim_moss, [mos[0], mos[1], mos[3], mos[4], fol[6]], seed_offset=41)

    return c


# ---------------------------------------------------------------------------
# 6. se-w03-zen-bons (2x3 = 32x48, Class A)
# 정원 조각 석대 위 명품 분재 흑송
# Carved granite garden pedestal displaying a sculpted potted Japanese black-pine bonsai.
# ---------------------------------------------------------------------------
def make_zen_bons() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    kur = R["kuro"]
    til = R["tile"]
    wd = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    kin = R["kinari"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadow beneath granite pedestal
    c.ellipse(15.5, 44.5, 10.5, 2.5, asp[0])

    # --- 1) Carved Granite Garden Display Pedestal (Kadai 花台, y=26..45) ---
    # Stepped lotus plinth base (x=6..25, y=39..45)
    c.rect(6, 41, 25, 45, kur[0])
    c.rect(7, 41, 24, 42, stn[4])
    c.hline(7, 20, 41, stn[5])
    c.rect(7, 43, 24, 44, stn[2])
    c.rect(8, 39, 23, 41, stn[1])
    c.hline(9, 21, 39, stn[5])
    c.hline(9, 22, 40, stn[3])

    # Carved square/fluted granite shaft (x=10..21, y=31..39)
    c.rect(10, 31, 21, 39, kur[0])
    c.rect(11, 31, 20, 38, stn[2])
    c.rect(11, 31, 14, 38, stn[4])   # sunlit left facet
    c.vline(11, 32, 38, stn[5])
    # Recessed carved vertical panel inside shaft
    c.rect(14, 33, 18, 37, stn[1])
    c.vline(14, 33, 37, stn[3])

    # Broad 3/4 top display table slab + molded cornice (x=5..26, y=26..32)
    c.rect(5, 26, 26, 31, kur[0])
    c.px(5, 26, None)
    c.px(26, 26, None)
    # 3/4 granite tabletop (y=27..29)
    c.rect(6, 27, 25, 29, stn[5])
    c.hline(6, 22, 27, stn[6])
    c.vline(6, 27, 29, stn[6])
    # Molded front stone cornice & bracket neck (y=30..32)
    c.hline(6, 25, 30, stn[3])
    c.hline(8, 23, 31, stn[1])

    # --- 2) Glazed Deep-Indigo Ceramic Bonsai Tray Pot (Suiban/Hachi, x=8..23, y=21..28) ---
    # Pot shadow on stone tabletop
    c.hline(9, 24, 28, stn[2])
    # Ceramic pot body & tiny corner feet
    c.rect(8, 22, 23, 27, til[0])
    c.rect(12, 27, 19, 27, stn[3])  # gap between left & right ceramic pot feet!
    # 3/4 rim & velvet green moss + dark bonsai soil bed inside tray
    c.rect(9, 22, 22, 24, mos[2])
    c.hline(8, 23, 22, til[5])
    c.hline(9, 22, 24, til[4])
    # Glazed indigo stoneware front belly
    c.hline(9, 22, 25, til[3])
    c.hline(9, 17, 25, til[4])
    c.hline(9, 22, 26, til[1])

    # Multi-lobed moss mound inside bonsai pot around root flare
    pot_moss = [
        (11.5, 23.0, 2.2, 1.2),
        (19.5, 23.2, 2.3, 1.2),
        (15.5, 23.5, 2.5, 1.2),
    ]
    paint_clustered_puffs(c, pot_moss, [mos[1], mos[2], mos[3], mos[4], fol[6]], seed_offset=9)

    # --- 3) Gnarled S-Curved Black-Pine Trunk, Nebari Roots & Jin Deadwood ---
    # Flaring surface roots (nebari) gripping the moss at (x=13..18, y=21..23)
    c.line(15, 21, 12, 23, wd[3])
    c.line(16, 21, 19, 23, wd[2])
    # S-curving scaly pine trunk: sweeps right (x=17..19, y=16..21), then left (x=13..15, y=11..16), up to crown
    trunk_pts = [
        (15, 22), (16, 21), (17, 20), (18, 19), (18, 18), (17, 17),
        (16, 16), (15, 15), (14, 14), (14, 13), (15, 12), (16, 11), (16, 9),
    ]
    for tx, ty in trunk_pts:
        c.px(tx - 1, ty, wd[1])
        c.px(tx, ty, ced[4])       # sunlit bark ridge
        c.px(tx + 1, ty, wd[3])
        c.px(tx + 2, ty, dwd[1])   # shaded right bark contour

    # Horizontal bonsai branches reaching into left & right needle pads + pale bleached Jin deadwood spire
    c.line(14, 16, 8, 16, wd[3])
    c.line(14, 17, 8, 17, dwd[1])
    c.line(18, 18, 24, 15, wd[2])
    c.line(15, 12, 9, 10, wd[3])
    # Bleached white-bone Jin deadwood stub emerging at (19..20, 9..11)
    c.line(18, 11, 20, 9, kin[4])
    c.px(20, 9, kin[5])

    # --- 4) Sculpted Multi-Lobed Horizontal Pine Needle Pads (Zero Smooth Balls!) ---
    pine_tones = [fol[0], fol[1], fol[2], fol[4], fol[6]]
    # Lower-left sweeping cascade pad (x=2..13, y=13..18)
    pad_left_low = [
        (5.0, 16.0, 2.6, 1.7),
        (8.0, 15.2, 2.8, 1.8),
        (10.8, 16.0, 2.4, 1.6),
        (6.5, 14.5, 2.4, 1.5),
    ]
    paint_clustered_puffs(c, pad_left_low, pine_tones, seed_offset=51)

    # Mid-right counterbalance pad (x=18..29, y=11..16)
    pad_right_mid = [
        (21.0, 14.0, 2.6, 1.7),
        (24.2, 13.5, 3.0, 1.8),
        (27.0, 14.5, 2.4, 1.6),
        (23.0, 12.5, 2.4, 1.5),
    ]
    paint_clustered_puffs(c, pad_right_mid, pine_tones, seed_offset=57)

    # Upper-left secondary tier pad (x=5..14, y=8..12)
    pad_left_hi = [
        (7.5, 10.2, 2.5, 1.6),
        (10.5, 9.8, 2.6, 1.6),
        (9.0, 9.0, 2.2, 1.4),
    ]
    paint_clustered_puffs(c, pad_left_hi, pine_tones, seed_offset=63)

    # Apex triangular pine crown pad (x=11..23, y=3..9)
    pad_apex = [
        (13.5, 7.0, 2.6, 1.7),
        (16.8, 6.2, 3.0, 1.9),
        (19.8, 7.0, 2.6, 1.7),
        (15.5, 4.8, 2.6, 1.6),
        (17.8, 5.0, 2.2, 1.5),
    ]
    paint_clustered_puffs(c, pad_apex, pine_tones, seed_offset=71)

    # Tiny moss tuft on pedestal base corner
    paint_clustered_puffs(
        c,
        [(8.0, 43.2, 2.0, 1.4), (23.0, 43.5, 1.9, 1.3)],
        [mos[0], mos[1], mos[3], mos[4], mid[6]],
        seed_offset=77,
    )

    return c


# ---------------------------------------------------------------------------
# 7. se-w03-zen-gate (3x3 = 48x48, Class A)
# 정원 입구 대나무·초가 지붕 시오리도 정원문
# Rustic woven-bamboo garden entrance gate under a small mossy thatched roof.
# ---------------------------------------------------------------------------
def make_zen_gate() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wd = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    stw = R["straw"]
    yel = R["yellow"]
    ear = R["earth"]
    soi = R["soil"]
    cha = R["cha"]
    mid = R["midori"]
    grn = R["green"]
    fol = R["foliage"]
    mos = R["moss"]
    stn = R["stone"]
    flg = R["flagstone"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # --- 1) Ground Threshold Flagstone & Post Foundation Stones (y=40..46) ---
    c.rect(2, 42, 45, 45, asp[0])
    # Walkable stone threshold slab (nobedan) under the bamboo wicket gate
    c.rect(11, 41, 36, 45, kur[0])
    c.rect(12, 41, 35, 43, flg[4])
    c.hline(12, 32, 41, stn[5])
    c.hline(12, 35, 44, flg[2])
    # Granite post base boulders (tsukaishi) under main gateposts (x=7..12 and x=35..40)
    for bx0 in (7, 35):
        c.rect(bx0, 41, bx0 + 5, 45, kur[0])
        c.rect(bx0 + 1, 41, bx0 + 4, 43, stn[4])
        c.hline(bx0 + 1, bx0 + 3, 41, stn[5])
        c.hline(bx0 + 1, bx0 + 4, 44, stn[2])

    # --- 2) Flanking Split-Bamboo Sleeve Fences (Sodegaki 袖垣, x=2..8 & x=39..45, y=24..43) ---
    for fx0, fx1 in ((2, 8), (39, 45)):
        c.rect(fx0, 24, fx1, 43, grn[0])
        for x in range(fx0 + 1, fx1):
            col = mid[5] if x % 2 == 1 else mid[3]
            c.vline(x, 25, 42, col)
        # Top rounded bamboo coping rail + horizontal split-bamboo binders + black twine knots
        c.hline(fx0, fx1, 24, yel[4])
        c.hline(fx0, fx1, 25, mid[6])
        for ry in (29, 36):
            c.hline(fx0, fx1, ry, yel[3])
            c.px((fx0 + fx1) // 2, ry, kur[0])

    # --- 3) Round Rustic Cedar Gateposts & Overhead Crossbeam (x=8..11 & x=36..39, y=16..42) ---
    for px0 in (8, 36):
        c.rect(px0, 16, px0 + 3, 42, dwd[0])
        c.vline(px0 + 1, 17, 41, wd[4])
        c.vline(px0 + 2, 17, 41, wd[2])
    # Overhead lintel tie-beam (kabuki) beneath thatch eaves (y=17..19)
    c.rect(8, 17, 39, 19, dwd[1])
    c.hline(9, 38, 18, wd[3])
    # Note: y=20..22 between posts (x=12..35) stays open transparent transom space!

    # --- 4) Woven Bent-Bamboo Shiorido Wicket Gate (枝折戸, x=12..35, y=23..41) ---
    # Two symmetrical bent-bamboo leaves meeting at center latch (x=12..23 and x=24..35)
    for lx0, lx1 in ((12, 23), (24, 35)):
        # Rounded bent-bamboo perimeter hoop frame
        c.rect(lx0, 24, lx1, 40, cha[2])
        c.px(lx0, 24, None)
        c.px(lx1, 24, None)
        # Clear interior openings first so lattice has authentic airy bamboo see-through gaps!
        c.rect(lx0 + 2, 26, lx1 - 2, 39, None)

        # Vertical green-gold bamboo culms inside wicket leaf
        for vx in range(lx0 + 2, lx1 - 1, 3):
            c.vline(vx, 25, 40, mid[5])
            c.vline(vx + 1, 25, 40, grn[2])
            c.px(vx, 30, yel[4])  # bamboo node
            c.px(vx, 36, yel[4])

        # Horizontal & diagonal split-bamboo cross-slats
        for hy in (27, 32, 37):
            c.hline(lx0 + 1, lx1 - 1, hy, yel[4])
            c.hline(lx0 + 1, lx1 - 1, hy + 1, cha[4])
        # Diagonal bamboo brace across leaf
        if lx0 < 20:
            c.line(lx0 + 1, 39, lx1 - 1, 25, yel[4])
        else:
            c.line(lx0 + 1, 25, lx1 - 1, 39, yel[4])

        # Outer bent-bamboo U-frame highlight & black shuro-nawa palm-fiber knots
        c.hline(lx0 + 1, lx1 - 1, 23, yel[5])
        c.hline(lx0 + 1, lx1 - 1, 24, cha[5])
        c.vline(lx0, 25, 40, yel[4])
        c.vline(lx1, 25, 40, cha[3])
        c.hline(lx0 + 1, lx1 - 1, 40, cha[4])
        for kx in range(lx0 + 2, lx1 - 1, 3):
            for ky in (27, 32, 37):
                c.px(kx, ky, kur[0])

    # Center woven hemp rope loop latch (x=22..25, y=31..33)
    c.rect(22, 31, 25, 33, kur[0])
    c.px(23, 32, yel[4])
    c.px(24, 32, cha[6])

    # --- 5) Thick Rustic Mossy Thatched Roof (Kayabuki 茅葺, x=2..45, y=3..18) ---
    # 3/4 sloped hipped thatch roof silhouette
    for y in range(5, 16):
        inset = max(0, (15 - y) * 6 // 10)
        rx0 = 2 + inset
        rx1 = 45 - inset
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                c.px(x, y, soi[0])
                continue
            # Bundled vertical reed-thatch grain with top-left warm straw sunlight
            reed = (x * 3 + y * 5) % 9
            if x < 24:
                if y <= 8 and reed not in (0, 4):
                    col = cha[7] if reed in (2, 6) else yel[4]
                elif reed in (1, 5):
                    col = yel[3]
                elif reed == 0:
                    col = ear[1]
                else:
                    col = cha[6] if y < 12 else ear[3]
            else:
                # Shaded right slope of hipped thatch
                if reed in (2, 7):
                    col = yel[3]
                elif reed in (0, 4):
                    col = soi[2]
                else:
                    col = ear[2] if x < 36 else ear[0]
            c.px(x, y, col)

    # Bamboo ridge cap assembly (hari-oi / karasu-odori, x=7..40, y=3..5) lashed with black rope ties
    c.hline(8, 39, 3, soi[0])
    c.hline(7, 40, 4, yel[5])
    c.hline(7, 40, 5, cha[5])
    for bx in (11, 17, 23, 29, 35):
        c.rect(bx, 3, bx + 1, 5, kur[0])
        c.px(bx, 2, cha[6])      # crossed bamboo X-finial tips along ridge
        c.px(bx + 1, 2, yel[4])

    # Thick cut-reed front eaves fascia thickness (轩口 nokiguchi, x=2..45, y=15..17)
    c.hline(2, 45, 15, cha[6])
    for x in range(2, 46):
        c.px(x, 16, soi[2] if (x % 2 == 0) else ear[0])
        c.px(x, 17, soi[0] if (x % 3 != 0) else dwd[1])

    # --- 6) Organic Multi-Lobed Velvet Green Moss Growing on Damp Thatch Roof & Base Stones ---
    thatch_moss = [
        (13.0, 11.5, 3.4, 2.0),
        (16.5, 12.5, 2.8, 1.8),
        (31.5, 9.5, 3.6, 2.1),
        (35.0, 11.2, 3.8, 2.2),
        (38.5, 12.8, 3.0, 1.8),
        # Ground moss tufts by gatepost stones
        (6.0, 42.5, 2.4, 1.6),
        (41.0, 42.5, 2.4, 1.6),
    ]
    paint_clustered_puffs(c, thatch_moss, [mos[0], mos[1], mos[3], mos[4], fol[6]], seed_offset=83)

    return c


# ---------------------------------------------------------------------------
# 8. se-w03-zen-rake (2x2 = 32x32, Class A)
# 선 정원 모래 고르는 나무 갈퀴·빗자루 거치
# Wooden Zen garden sand rake and bamboo broom leaning neatly against a garden post.
# ---------------------------------------------------------------------------
def make_zen_rake() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    cha = R["cha"]
    soi = R["soil"]
    yel = R["yellow"]
    mid = R["midori"]
    grn = R["green"]
    mos = R["moss"]
    fol = R["foliage"]
    stn = R["stone"]
    kur = R["kuro"]
    crm = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    asp = R["asphalt"]

    # --- 1) Small Patch of Freshly Raked White Zen Gravel & Stepping Stone Base (y=23..30) ---
    c.ellipse(15.5, 27.0, 13.0, 3.6, kin[2])
    for y in range(24, 30):
        for x in range(3, 29):
            if c.get(x, y)[3] == 0:
                continue
            c.px(x, y, crm[6] if (y % 2 == 0) else kin[4])
    # Contact shadows under post bases, rake teeth, and broom fan
    c.hline(4, 28, 29, asp[1])

    # --- 2) Weathered Cedar Garden Tool-Rest Post & Crossbar Frame (x=6..25, y=7..27) ---
    # Granite post base stones at left (x=6..10) and right (x=21..25)
    for sx in (6, 21):
        c.rect(sx, 24, sx + 4, 27, kur[0])
        c.rect(sx + 1, 24, sx + 3, 25, stn[4])
        c.px(sx + 1, 24, stn[5])
        c.hline(sx + 1, sx + 3, 26, stn[2])

    # Twin square charred-cedar uprights (x=7..9 and x=22..24, y=7..24)
    for px0 in (7, 22):
        c.rect(px0, 7, px0 + 2, 24, dwd[0])
        c.vline(px0, 8, 23, wd[3])
        c.vline(px0 + 1, 8, 23, wd[2])
        c.hline(px0, px0 + 2, 7, ced[4])  # 3/4 post top plane

    # Upper notched cedar tool-rest crossbar (x=5..26, y=10..12) + lower rail (y=20..21)
    c.rect(5, 10, 26, 12, dwd[1])
    c.hline(6, 25, 10, ced[5])
    c.hline(6, 25, 11, wd[4])
    c.rect(7, 20, 24, 21, dwd[1])
    c.hline(8, 23, 20, wd[3])

    # Small multi-lobed moss tufts beside the left & right post stones
    paint_clustered_puffs(
        c,
        [(5.0, 26.0, 2.0, 1.5), (26.5, 25.8, 2.0, 1.5)],
        [mos[0], mos[1], mos[3], mos[4], fol[6]],
        seed_offset=91,
    )

    # --- 3) Wooden Karesansui Wave-Pattern Sand Rake (Sareki 砂熊手, leaning left x=3..17, y=3..29) ---
    # Long smooth hinoki shaft leaning from (13, 3) down to head center (10, 23)
    c.line(13, 3, 10, 23, dwd[1])
    c.line(12, 3, 9, 23, yel[5])
    c.line(13, 4, 10, 22, ced[4])
    c.px(12, 3, yel[5])

    # Diagonal wooden side gusset struts bracing shaft to wide rake bar
    c.line(10, 18, 5, 23, ced[3])
    c.line(11, 18, 15, 23, wd[3])

    # Broad 3/4 wooden wave-rake head bar (x=3..17, y=23..25)
    c.rect(3, 23, 17, 25, dwd[0])
    c.hline(4, 16, 23, ced[6])   # sunlit top plane of rake beam
    c.hline(4, 16, 24, ced[4])

    # 5 carved triangular wooden wave-grooving teeth along y=26..29!
    for tx in (4, 7, 10, 13, 16):
        c.px(tx, 26, ced[5])
        c.px(tx + 1, 26, wd[3])
        c.px(tx, 27, ced[4])
        c.px(tx + 1, 27, dwd[1])
        c.px(tx, 28, wd[2])

    # --- 4) Traditional Bundled Bamboo-Twig Garden Broom (Takeboki 竹箒, leaning right x=17..29, y=2..29) ---
    # Jointed green-gold bamboo handle from (20, 2) down to bound neck (22, 16)
    c.line(20, 2, 22, 16, grn[1])
    c.line(19, 2, 21, 16, mid[6])
    c.px(20, 6, yel[5])   # bamboo node rings
    c.px(21, 11, yel[5])

    # Tightly bound broom neck collar (x=20..23, y=15..17) with black twine & crimson accent cord
    c.rect(20, 15, 23, 17, kur[0])
    c.hline(20, 23, 16, red[3])

    # Splayed, multi-layered russet bamboo-twig fan (x=17..29, y=18..29) with irregular frayed tips
    ray_targets = [
        (17, 27, cha[5]), (18, 28, soi[3]), (19, 29, cha[4]), (20, 28, dwd[2]),
        (21, 29, cha[6]), (22, 29, soi[2]), (23, 28, cha[5]), (24, 29, wd[2]),
        (25, 29, cha[4]), (26, 28, soi[1]), (27, 29, cha[3]), (28, 27, dwd[1]),
    ]
    for rx_end, ry_end, rcol in ray_targets:
        c.line(21 if rx_end < 23 else 22, 18, rx_end, ry_end, rcol)
    # Mid-fan braided rattan binding band keeping the twig spray structured (y=21..22)
    c.hline(19, 25, 21, yel[4])
    c.hline(19, 25, 22, kur[0])

    return c


# ---------------------------------------------------------------------------
# 9. se-w03-zen-lnt (2x3 = 32x48, Class A)
# 연못가 이끼 낀 카스가 석등롱
# Slender hexagonal carved stone Kasuga garden lantern glowing softly at dusk.
# ---------------------------------------------------------------------------
def make_zen_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    org = R["orange"]
    yel = R["yellow"]
    aka = R["aka"]
    mos = R["moss"]
    fol = R["foliage"]
    gls = R["glass"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Subtle pondside water corner at lower-right (x=22..30, y=40..46) + ground contact shadow
    c.polygon([(22, 43), (30, 39), (30, 46), (19, 46)], tel[1])
    c.hline(24, 29, 43, gls[4])
    c.hline(23, 27, 45, gls[5])
    c.ellipse(15.5, 43.5, 10.5, 3.0, asp[0])

    # --- 1) Hexagonal Carved Granite Base Plinth (Kiso 基礎, x=6..25, y=37..44) ---
    c.polygon([(9, 37), (22, 37), (25, 40), (25, 43), (21, 44), (10, 44), (6, 43), (6, 40)], kur[0])
    # 3/4 hexagonal top bevel of base + carved lotus-petal collar (kaeribana)
    c.polygon([(10, 38), (21, 38), (24, 40), (20, 41), (11, 41), (7, 40)], stn[4])
    c.hline(10, 18, 38, stn[5])
    # Front 3 hexagonal vertical plinth panels (left sunlit, center mid, right shaded)
    c.rect(7, 41, 10, 42, stn[4])
    c.rect(11, 41, 20, 43, stn[3])
    c.rect(21, 41, 24, 42, stn[1])
    # Carved lotus pedestal ring (y=36..38) supporting cylindrical shaft
    c.rect(10, 36, 21, 38, stn[1])
    c.hline(11, 19, 36, stn[5])
    c.hline(11, 20, 37, stn[3])

    # --- 2) Slender Cylindrical Granite Shaft (Sao 竿, x=12..19, y=24..36) ---
    c.rect(12, 24, 19, 36, kur[0])
    for y in range(24, 36):
        c.px(13, y, stn[5])   # sunlit left cylinder highlight
        c.px(14, y, stn[4])
        c.px(15, y, stn[3])
        c.px(16, y, stn[3])
        c.px(17, y, stn[2])
        c.px(18, y, stn[1])   # shaded right cylinder edge
    # Carved central nodal ring belt (Naka-fushi 中節 at y=29..30)
    c.rect(11, 29, 20, 30, kur[0])
    c.hline(12, 18, 29, stn[5])
    c.hline(12, 19, 30, stn[2])

    # --- 3) Flared Hexagonal Lotus Middle Platform (Chudai 中台, x=8..23, y=20..24) ---
    c.polygon([(8, 20), (23, 20), (21, 24), (10, 24)], kur[0])
    c.hline(9, 22, 20, stn[5])
    c.hline(9, 17, 20, stn[6])
    c.hline(9, 22, 21, stn[4])
    # Carved lotus-petal reliefs on chudai underside
    for lx in (10, 13, 16, 19):
        c.px(lx, 22, stn[4])
        c.px(lx + 1, 22, stn[2])
    c.hline(11, 20, 23, stn[1])

    # --- 4) Hexagonal Carved Lattice Firebox (Hibukuro 火袋, x=9..22, y=13..19) Glowing Warmly ---
    c.rect(9, 13, 22, 19, kur[0])
    # Stone corner pillars of hexagonal firebox
    c.vline(10, 14, 19, stn[4])
    c.vline(13, 14, 19, stn[3])
    c.vline(18, 14, 19, stn[2])
    c.vline(21, 14, 19, stn[1])

    # Warm glowing dusk oil-lamp light inside central & side lattice windows!
    # Center front window (x=14..17, y=14..18)
    c.rect(14, 14, 17, 18, org[4])
    c.rect(15, 15, 16, 17, yel[5])
    c.px(15, 16, aka[7])       # bright flickering wick core
    c.hline(14, 17, 18, org[3])
    # Left angled hexagonal window (x=11..12, y=14..18)
    c.rect(11, 14, 12, 18, org[4])
    c.vline(11, 15, 17, aka[6])
    # Right angled hexagonal window (x=19..20, y=14..18)
    c.rect(19, 14, 20, 18, org[3])
    c.vline(19, 15, 17, org[4])
    # Subtle warm amber bounce glow onto chudai top shelf directly below firebox!
    c.hline(13, 18, 20, aka[6])

    # --- 5) Hexagonal Sweeping Umbrella Roof (Kasa 笠, x=3..28, y=6..13) with Warabite Scrolls ---
    for y in range(6, 13):
        half_w = 3 + (y - 6) * 9 // 6
        rx0 = 15 - half_w
        rx1 = 16 + half_w
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                c.px(x, y, kur[0])
                continue
            # Three visible hexagonal roof facets separated by ridge ribs
            rel = (x - 15.5) / max(half_w, 1)
            if rel < -0.36:
                col = stn[6] if y < 10 else stn[5]      # sunlit left facet
            elif abs(rel + 0.36) < 0.10:
                col = stn[6]                            # sunlit left hip rib
            elif rel < 0.36:
                col = stn[4] if (x + y) % 4 != 0 else ibu[5]  # front center facet
            elif abs(rel - 0.36) < 0.10:
                col = stn[3]                            # right hip rib
            else:
                col = ibu[2] if y > 9 else stn[2]       # shaded right facet
            c.px(x, y, col)

    # Iconic upturned Warabite (蕨手) corner scroll tips at eaves (y=11..13)
    # Left scroll curl (x=3..5, y=11..13)
    c.px(3, 11, stn[5])
    c.px(4, 11, stn[6])
    c.px(3, 12, kur[0])
    # Front-left & front-right rib scroll nubs (x=10, x=21 at y=13)
    c.px(10, 13, stn[5])
    c.px(21, 13, stn[3])
    # Right scroll curl (x=26..28, y=11..13)
    c.px(28, 11, stn[3])
    c.px(27, 11, stn[2])
    c.px(28, 12, kur[0])
    c.hline(5, 26, 13, kur[0])

    # --- 6) Lotus-Bud Jewel Finial (Hoju 宝珠, x=13..18, y=2..6) ---
    c.rect(13, 5, 18, 6, kur[0])
    c.hline(14, 17, 5, stn[4])
    c.rect(14, 3, 17, 4, stn[4])
    c.px(14, 3, stn[6])
    c.px(15, 2, stn[6])
    c.px(16, 2, stn[3])
    c.px(17, 4, stn[2])

    # --- 7) Organic Multi-Lobed Velvet Moss Tufts on Kasa Roof & Pondside Base ---
    lnt_moss = [
        # Damp moss patch on shaded right roof slope
        (20.5, 10.5, 2.5, 1.6),
        (23.0, 11.5, 2.2, 1.5),
        # Pondside moss clusters cradling hexagonal plinth base
        (8.0, 42.5, 2.8, 1.8),
        (11.5, 43.2, 2.4, 1.6),
        (21.0, 42.8, 2.6, 1.8),
        (23.8, 41.5, 2.2, 1.6),
    ]
    paint_clustered_puffs(c, lnt_moss, [mos[0], mos[1], mos[3], mos[4], fol[6]], seed_offset=97)

    return c


# ---------------------------------------------------------------------------
# 10. se-w03-zen-sand (4x2 = 64x32, Class C, decal=True)
# 물결 문양 고르게 긁은 백사 가레산스이(바닥)
# Walkable raked pale-white Zen gravel patterned with crisp rippling wave lines.
# ---------------------------------------------------------------------------
def make_zen_sand() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    flg = R["flagstone"]
    stn = R["stone"]
    mos = R["moss"]

    # Walkable Class C ground decal: low-contrast serene Shirakawa-suna white gravel
    # Framed top & bottom with narrow cut-granite garden curb strips (nobe-ishi) so strips align cleanly,
    # with clipped 1px outer corners matching Class C decal convention.

    # --- 1) Top & Bottom Cut-Granite Garden Curb Strips (y=1..2 and y=29..30, x=1..62) ---
    for y_curb, is_top in ((1, True), (29, False)):
        for x in range(1, 63):
            joint = (x % 16 == 0)
            if joint:
                c.px(x, y_curb, flg[2])
                c.px(x, y_curb + 1, flg[2])
            else:
                c.px(x, y_curb, stn[4] if is_top else stn[4])
                c.px(x, y_curb + 1, flg[3] if is_top else flg[2])

    # Clipped outer corners for clean decal placement
    for cx_c, cy_c in ((1, 1), (62, 1), (1, 30), (62, 30)):
        c.px(cx_c, cy_c, None)

    # Left & right subtle stone end-caps (x=1..2 and x=61..62, y=3..28)
    for y in range(3, 29):
        joint = (y % 13 == 0)
        c.px(1, y, flg[2] if joint else flg[3])
        c.px(2, y, stn[4] if not joint else flg[3])
        c.px(61, y, flg[3] if not joint else flg[2])
        c.px(62, y, flg[2])

    # --- 2) Raked Pale-White Shirakawa Gravel Bed with Flowing Kanzesui Wave Grooves (x=3..60, y=3..28) ---
    # Low-contrast serene palette: troughs = crm[3]/kin[3], slopes = kin[4]/crm[5], sunlit crests = crm[6]/whi[6]
    for y in range(3, 29):
        for x in range(3, 61):
            # Harmonious flowing Zen wave function (gentle 2.2px amplitude, 32px wavelength so 64px has 2 full waves)
            wave = 2.1 * math.sin((x - 3) * (2.0 * math.pi / 29.0)) + 0.7 * math.cos((x + y) * (2.0 * math.pi / 19.0))
            phase = (y + wave) % 4.0  # 4px rake tooth pitch!

            # Subtle natural granite-sand speckle without high-frequency noise
            grain = ((x * 17 + y * 31) % 11)
            if phase < 0.95:
                # Sunlit top-left wave crest ridge
                col = whi[6] if grain in (1, 5, 9) else crm[6]
            elif phase < 1.95:
                # Warm bright upper slope
                col = crm[5] if grain != 0 else kin[5]
            elif phase < 2.95:
                # Shaded rake groove trough (kept soft pale silver-grey so walkable contrast stays calm!)
                col = crm[3] if grain % 3 != 0 else kin[3]
            else:
                # Rising mid-tone gravel slope
                col = kin[4] if grain % 2 == 0 else crm[4]
            c.px(x, y, col)

    # --- 3) Two Iconic Concentric Swirl Medallions (Uzu-mon 渦紋) Integrated Seamlessly Into the Waves ---
    for ucx, ucy, ur_max in ((19.5, 15.5, 8.2), (44.5, 15.5, 8.2)):
        for y in range(max(4, int(ucy - ur_max - 1)), min(28, int(ucy + ur_max + 2))):
            for x in range(max(4, int(ucx - ur_max - 1)), min(60, int(ucx + ur_max + 2))):
                dist = math.hypot((x - ucx) * 0.88, y - ucy)
                if dist <= ur_max:
                    r_phase = dist % 3.0
                    if r_phase < 0.85:
                        c.px(x, y, whi[6] if (x - ucx + y - ucy) < 1.5 else crm[6])
                    elif r_phase < 1.65:
                        c.px(x, y, crm[5])
                    elif r_phase < 2.35:
                        c.px(x, y, crm[3])
                    else:
                        c.px(x, y, kin[4])

    # Tiny organic clustered moss accents tucked at inner curb corners (low-contrast moss[3..5])
    for mx, my in ((4, 3), (5, 3), (4, 4), (58, 28), (59, 28), (59, 27), (31, 3), (32, 3)):
        c.px(mx, my, mos[4] if (mx + my) % 2 == 0 else mos[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w03-zen-rock", 4, 3, "Class B", make_zen_rock),
    ("se-w03-zen-shis", 2, 2, "Class A", make_zen_shis),
    ("se-w03-zen-brdg", 4, 3, "Class A", make_zen_brdg),
    ("se-w03-zen-stbr", 4, 2, "Class A", make_zen_stbr),
    ("se-w03-zen-koi", 3, 2, "Class B", make_zen_koi),
    ("se-w03-zen-bons", 2, 3, "Class A", make_zen_bons),
    ("se-w03-zen-gate", 3, 3, "Class A", make_zen_gate),
    ("se-w03-zen-rake", 2, 2, "Class A", make_zen_rake),
    ("se-w03-zen-lnt", 2, 3, "Class A", make_zen_lnt),
    ("se-w03-zen-sand", 4, 2, "Class C (decal)", make_zen_sand),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se03_shrine_temple_garden - Batch se03_b03 Karesansui Zen Garden & Bridges (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
