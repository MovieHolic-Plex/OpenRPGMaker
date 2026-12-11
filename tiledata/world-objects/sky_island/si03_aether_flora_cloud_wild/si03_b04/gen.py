#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI03 batch si03_b04.

Slug: si03_aether_flora_cloud_wild / Batch: si03_b04
Title: 공중 부유 암석·수정 박힌 하늘 바위·부유 징검돌 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down floating rock islets, glowing blue levitation
crystals, hovering stepping disks, wind-carved arches, chained floatstones, and orbiting lodestones.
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "si03_b04"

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
    """Crisp pixel-art canvas strictly locked to sky-island.json RGBA tuples."""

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
# Pale Sky-Limestone & Aether Crystal Helpers
# ---------------------------------------------------------------------------
def draw_sky_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    asp = R["asphalt"]
    ink = R["ink"]
    x_min = max(0, int(cx - rx - 2))
    x_max = min(c.w - 1, int(cx + rx + 2))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if c.buf[y, x, 3] != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.08 * math.sin(ang * 10.0 + seed) + 0.05 * math.cos(ang * 7.0 - seed)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.72 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[1])


def draw_faceted_boulder(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    seed: int = 1,
    flat_top: float = 0.2,
) -> None:
    """Draw a sculpted 3/4 pale sky-limestone boulder with distinct sunlit top plane & faceted front."""
    stn = R["stone"]
    crm = R["cream"]
    wht = R["white"]

    pad = 4
    x_min = max(0, int(cx - rx - pad))
    x_max = min(c.w - 1, int(cx + rx + pad))
    y_min = max(0, int(cy - ry - pad))
    y_max = min(c.h - 1, int(cy + ry + pad))

    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            if dy < 0:
                dy /= max(0.55, 1.0 - flat_top * 0.45)
            ang = math.atan2(dy, dx)
            crag = 0.13 * math.sin(ang * 5.0 + seed * 1.7) + 0.08 * math.cos(ang * 9.0 + seed * 2.9)
            if math.hypot(dx, dy) <= 1.0 + crag:
                mask.add((x, y))

    for x, y in mask:
        edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if edge:
            if dy < -0.35 and dx < 0.35:
                c.px(x, y, stn[2])
            else:
                c.px(x, y, stn[0])
            continue

        # Distinct 3/4 top sun-table vs front cleaved cliff planes
        ridge_y = -0.18 + 0.14 * math.sin(dx * 3.5 + seed)
        strata = ((y + int(dx * 2) + seed) % 5) == 0
        if dy < ridge_y:
            # Top sunlit limestone surface
            col = wht[6] if (dx < -0.15 and not strata) else (crm[6] if dx < 0.3 else crm[4])
        elif abs(dy - ridge_y) < 0.13:
            # Crisp bright bevel lip between top plane and front cliff
            col = wht[6] if dx < 0.25 else crm[5]
        else:
            # Front/side faceted elevation
            if dx < -0.25:
                col = crm[5] if not strata else crm[3]
            elif dx < 0.22:
                col = crm[3] if not strata else stn[3]
            elif dx < 0.58:
                col = stn[3] if not strata else stn[2]
            else:
                col = stn[1]
        c.px(x, y, col)


def draw_crystal_prism(
    c: Canvas,
    x_base: int,
    y_base: int,
    x_tip: int,
    y_tip: int,
    half_w: float,
) -> None:
    """Draw a faceted glowing cyan/blue hexagonal crystal prism."""
    gls = R["glass"]
    blu = R["blue"]
    wht = R["white"]
    dx = x_tip - x_base
    dy = y_tip - y_base
    length = max(1.0, math.hypot(dx, dy))
    nx = -dy / length
    ny = dx / length

    p_l = (x_base + nx * half_w, y_base + ny * half_w)
    p_r = (x_base - nx * half_w, y_base - ny * half_w)
    p_tl = (x_base + dx * 0.68 + nx * (half_w * 0.72), y_base + dy * 0.68 + ny * (half_w * 0.72))
    p_tr = (x_base + dx * 0.68 - nx * (half_w * 0.72), y_base + dy * 0.68 - ny * (half_w * 0.72))
    p_tip = (float(x_tip), float(y_tip))
    p_mid = (x_base + dx * 0.72, y_base + dy * 0.72)

    # Full crystal silhouette
    c.polygon([p_l, p_tl, p_tip, p_tr, p_r], blu[2])
    # Sunlit facet half
    c.polygon([p_l, p_tl, p_tip, p_mid, (float(x_base), float(y_base))], gls[5])
    # Shaded facet half
    c.polygon([(float(x_base), float(y_base)), p_mid, p_tip, p_tr, p_r], gls[3])
    # Dark outer crystal edge + glowing white central ridge
    c.line(int(round(p_r[0])), int(round(p_r[1])), int(round(p_tr[0])), int(round(p_tr[1])), blu[1])
    c.line(int(round(p_tr[0])), int(round(p_tr[1])), x_tip, y_tip, blu[1])
    c.line(int(round(p_l[0])), int(round(p_l[1])), int(round(p_tl[0])), int(round(p_tl[1])), gls[6])
    c.line(x_base, y_base, x_tip, y_tip, wht[6])
    c.px(x_tip, y_tip, gls[6])


def draw_moss_cap(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    """Scalloped emerald grass/moss cap draping over top of sky-stone."""
    fol = R["foliage"]
    grn = R["green"]
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            scallop = 0.20 * math.sin(ang * 7.0 + seed) + 0.14 * math.cos(ang * 11.0 - seed)
            dist = math.hypot(dx, dy)
            if dist <= 1.0 + scallop:
                if dist > 0.80 + scallop:
                    col = fol[0] if dy > 0.1 else fol[2]
                elif dx + dy < -0.35:
                    col = grn[5]
                elif dx + dy < 0.15:
                    col = grn[4]
                else:
                    col = fol[4]
                c.px(x, y, col)


# ---------------------------------------------------------------------------
# 10 Floating Rock & Sky-Monolith Generators (si03_b04)
# ---------------------------------------------------------------------------
def gen_rck_flt() -> Canvas:
    """si-w03-rck-flt (3x4 = 48x64): Hovering mini sky-island rock islet with bottom blue crystal."""
    c = Canvas(3, 4)
    # Small detached levitation shadow far below rock islet (clear hovering air gap y=49..54!)
    draw_sky_shadow(c, 24, 58, 11, 3.0, seed=11)

    # Bottom glowing blue levitation crystal spires pointing downward from under the islet!
    draw_crystal_prism(c, 20, 38, 17, 46, 2.2)
    draw_crystal_prism(c, 28, 38, 31, 45, 2.2)
    draw_crystal_prism(c, 24, 39, 24, 49, 3.4)

    # Inverted tapered craggy pale-limestone floating islet body (y=13..41)
    stn = R["stone"]
    crm = R["cream"]
    wht = R["white"]
    for y in range(14, 42):
        t = (y - 14) / 27.0  # 0 at top rim, 1 at bottom cone tip
        crag_l = 1.6 * math.sin(y * 0.55)
        crag_r = 1.6 * math.cos(y * 0.48)
        hw = (16.5 * (1.0 - 0.72 * (t ** 1.35)))
        x0 = int(round(24 - hw + crag_l))
        x1 = int(round(24 + hw + crag_r))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 41:
                c.px(x, y, stn[0])
                continue
            u = (x - x0) / span
            facet = ((y // 4) + int(u * 4)) % 2 == 0
            if u < 0.28:
                col = crm[6] if facet else crm[5]
            elif u < 0.56:
                col = crm[4] if facet else stn[4]
            elif u < 0.80:
                col = stn[3] if facet else stn[2]
            else:
                col = stn[1]
            c.px(x, y, col)

    # Lush emerald grass plateau cap on top of islet + trailing vines
    draw_moss_cap(c, 24, 13.5, 16.5, 5.2, seed=12)
    # Tiny golden & pink wildflowers on top grass
    c.px(16, 12, R["orange"][5])
    c.px(17, 12, R["yellow"][5])
    c.px(30, 13, R["pink"][5])
    c.px(22, 10, wht[6])

    # Hanging emerald vines draping down the floating cliff face
    for vx, vy0, vy1 in [(13, 17, 29), (15, 18, 25), (32, 18, 31), (25, 19, 27)]:
        for vy in range(vy0, vy1 + 1):
            c.px(vx + (vy % 2 if vx < 20 else 0), vy, R["foliage"][4] if vy < vy1 - 1 else R["green"][5])
            if vy % 3 == 0:
                c.px(vx - 1, vy, R["foliage"][1])

    # Floating cyan levitation sparkles in the air gap below the crystal!
    for mx, my in [(24, 52), (18, 49), (30, 50), (10, 36), (38, 34)]:
        c.px(mx, my, wht[6])
        c.px(mx, my + 1, R["glass"][5])
    return c


def gen_rck_cry() -> Canvas:
    """si-w03-rck-cry (3x3 = 48x48): Sunlit pale limestone boulder studded with glowing cyan crystals."""
    c = Canvas(3, 3)
    draw_sky_shadow(c, 24, 39, 18, 5.0, seed=21)

    # Back-angled protruding cyan crystals
    draw_crystal_prism(c, 16, 19, 9, 8, 2.8)
    draw_crystal_prism(c, 33, 20, 40, 10, 2.6)

    # Main sunlit faceted pale limestone boulder + secondary side stone
    draw_faceted_boulder(c, 24, 28, 15.5, 10.5, seed=22, flat_top=0.3)
    draw_faceted_boulder(c, 13, 33, 6.5, 4.8, seed=23, flat_top=0.2)

    # Dramatic hero cyan levitation crystals erupting from top & front clefts
    draw_crystal_prism(c, 23, 21, 21, 6, 3.6)
    draw_crystal_prism(c, 28, 23, 34, 12, 2.8)
    draw_crystal_prism(c, 19, 25, 12, 16, 2.4)
    draw_crystal_prism(c, 33, 31, 41, 26, 2.2)

    # Moss tufts & glowing crystal sparkles
    draw_moss_cap(c, 15, 36, 4.5, 1.8, seed=24)
    draw_moss_cap(c, 31, 37, 4.5, 1.8, seed=25)
    for mx, my in [(15, 6), (27, 5), (42, 16), (7, 15)]:
        c.px(mx, my, R["white"][6])
        c.px(mx + 1, my, R["glass"][5])
    return c


def draw_hover_disk(c: Canvas, cx: int, cy: int, rx: float, ry: float, seed: int) -> None:
    """One hovering moss-topped stone stepping disk with crystal nub & detached ground shadow."""
    # Detached ground shadow 9px below
    draw_sky_shadow(c, cx, 27, rx * 0.78, 2.0, seed=seed)
    # Tiny cyan crystal nub under disk
    c.polygon([(cx - 2, cy + 2), (cx + 2, cy + 2), (cx, cy + 6)], R["glass"][4])
    c.vline(cx, cy + 2, cy + 5, R["white"][6])
    # Stone disk body
    draw_faceted_boulder(c, cx, cy, rx, ry, seed=seed, flat_top=0.45)
    # Mossy emerald top pad
    draw_moss_cap(c, cx, cy - ry * 0.45, rx * 0.85, ry * 0.52, seed=seed + 5)


def gen_rck_stp() -> Canvas:
    """si-w03-rck-stp (4x2 = 64x32): Three staggered moss-topped stone disks hovering above sparkles."""
    c = Canvas(4, 2)
    draw_hover_disk(c, 13, 13, 7.5, 4.2, seed=31)
    draw_hover_disk(c, 32, 16, 8.2, 4.5, seed=32)
    draw_hover_disk(c, 51, 11, 7.2, 4.0, seed=33)

    # Faint blue sparkles hovering in the air beneath the disks
    for mx, my in [(10, 21), (16, 22), (28, 23), (36, 23), (48, 19), (54, 20)]:
        c.px(mx, my, R["white"][6])
        c.px(mx, my + 1, R["glass"][5])
    return c


def gen_rck_arc() -> Canvas:
    """si-w03-rck-arc (4x3 = 64x48): Wind-carved pale limestone natural arch draped in grass & flowers."""
    c = Canvas(4, 3)
    # Ground shadows under left & right arch pillars ONLY (open sky under center arch!)
    draw_sky_shadow(c, 14, 41, 10, 3.5, seed=41)
    draw_sky_shadow(c, 50, 41, 10, 3.5, seed=42)

    stn = R["stone"]
    crm = R["cream"]
    wht = R["white"]

    # Carve arch mask: outer arch dome minus open inner arch tunnel!
    mask: set[tuple[int, int]] = set()
    for y in range(7, 43):
        for x in range(5, 59):
            # Outer arch boundary
            dx_o = (x - 32.0) / 26.5
            dy_o = (y - 39.0) / 31.0
            crag = 0.06 * math.sin(x * 0.45) + 0.04 * math.cos(y * 0.5)
            in_outer = (y <= 41) and (math.hypot(dx_o, dy_o) <= 1.0 + crag)
            # Inner transparent arch opening (x=21..43, y=21..43)
            dx_i = (x - 32.0) / 11.2
            dy_i = (y - 40.0) / 18.5
            in_hole = (y >= 21) and (math.hypot(dx_i, dy_i) <= 1.0)
            # Taper outer pillar bases nicely
            if x < 9 and y > 39:
                in_outer = False
            if x > 55 and y > 39:
                in_outer = False
            if in_outer and not in_hole:
                mask.add((x, y))

    for x, y in mask:
        edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if edge:
            c.px(x, y, stn[0] if y > 16 else stn[2])
            continue
        # Inner arch soffit shadow (underside of arch span)
        under_arch = (20 <= x <= 44) and (18 <= y <= 25) and ((x, y + 3) not in mask)
        flute = ((y + x // 5) % 4) == 0
        if under_arch:
            col = stn[1]
        elif y < 15:
            col = wht[6] if x < 36 else crm[5]
        elif x < 22:
            col = crm[5] if (x < 14 and not flute) else crm[3]
        elif x > 42:
            col = crm[3] if (x < 49 and not flute) else stn[2]
        else:
            col = crm[5] if not flute else crm[3]
        c.px(x, y, col)

    # Lush emerald grass mantle draping across top of natural arch + pillar bases
    draw_moss_cap(c, 32, 10.5, 18.0, 3.2, seed=43)
    draw_moss_cap(c, 15, 16.0, 6.5, 2.5, seed=44)
    draw_moss_cap(c, 48, 16.0, 6.5, 2.5, seed=45)
    draw_moss_cap(c, 13, 41.0, 6.0, 1.8, seed=46)
    draw_moss_cap(c, 50, 41.0, 6.0, 1.8, seed=47)

    # Trailing emerald vines & tiny sky blossoms hanging into the open arch!
    for vx, vy0, vy1, flower_col in [
        (25, 21, 28, R["pink"][5]),
        (29, 20, 26, R["glass"][6]),
        (36, 20, 29, R["pink"][5]),
        (40, 22, 27, R["orange"][5]),
    ]:
        c.vline(vx, vy0, vy1, R["foliage"][4])
        c.px(vx, vy1 + 1, flower_col)
        c.px(vx + 1, vy1, R["green"][5])
    return c


def gen_rck_spi() -> Canvas:
    """si-w03-rck-spi (2x4 = 32x64): Sculpted pale-cream weathered sky-rock pinnacle with wind flutes."""
    c = Canvas(2, 4)
    draw_sky_shadow(c, 16, 58, 11, 3.5, seed=51)

    stn = R["stone"]
    crm = R["cream"]
    wht = R["white"]

    # Tall wind-fluted limestone spire tapering from wide base (y=57) to sharp weathered pinnacle (y=6)
    for y in range(6, 58):
        t = (y - 6) / 51.0  # 0 tip -> 1 base
        # Wind-carved horizontal step flutes
        ledge = 1.1 * math.sin(y * 0.42)
        cx = 16.0 + 1.2 * math.sin(t * 4.2)
        hw = 1.2 + 8.8 * (t ** 0.85) + max(0.0, ledge) * (0.3 + 0.7 * t)
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (6, 57):
                c.px(x, y, stn[0] if x == x1 or y == 57 else stn[2])
                continue
            u = (x - x0) / span
            is_flute_groove = (y + int(u * 2)) % 6 == 0
            if is_flute_groove:
                col = stn[3] if u < 0.5 else stn[1]
            elif u < 0.32:
                col = wht[6]
            elif u < 0.60:
                col = crm[5]
            elif u < 0.82:
                col = crm[3]
            else:
                col = stn[2]
            c.px(x, y, col)

    # Small side rubble stone + wind-ledge emerald moss accents
    draw_faceted_boulder(c, 9, 54, 4.5, 3.2, seed=52)
    draw_moss_cap(c, 15, 31, 4.2, 1.4, seed=53)
    draw_moss_cap(c, 18, 45, 5.0, 1.5, seed=54)
    draw_moss_cap(c, 16, 57, 8.5, 1.6, seed=55)
    return c


def gen_rck_clt() -> Canvas:
    """si-w03-rck-clt (3x2 = 48x32): Cluster of sunlit pale grey-cream boulders with moss & blooms."""
    c = Canvas(3, 2)
    draw_sky_shadow(c, 24, 26, 19, 4.8, seed=61)

    # 4 overlapping faceted pale boulders (back-left large, back-right medium, front-center, front-left)
    draw_faceted_boulder(c, 18, 16, 10.5, 8.2, seed=62, flat_top=0.35)
    draw_faceted_boulder(c, 34, 18, 8.5, 6.8, seed=63, flat_top=0.30)
    draw_faceted_boulder(c, 25, 22, 7.2, 5.2, seed=64, flat_top=0.30)
    draw_faceted_boulder(c, 11, 22, 5.5, 4.2, seed=65, flat_top=0.25)

    # Lush emerald moss cushions in clefts & tiny sky blooms
    draw_moss_cap(c, 17, 10, 6.0, 2.0, seed=66)
    draw_moss_cap(c, 33, 13, 4.8, 1.8, seed=67)
    draw_moss_cap(c, 20, 25, 7.0, 1.8, seed=68)

    for fx, fy, col in [(16, 9, R["glass"][6]), (34, 12, R["pink"][5]), (21, 24, R["orange"][5]), (18, 25, R["white"][6])]:
        c.px(fx, fy, col)
    return c


def draw_iron_chain(c: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Draw heavy forged iron chain links between anchor and hovering floatstone."""
    stl = R["steel"]
    steps = max(4, int(math.hypot(x1 - x0, y1 - y0)))
    for s in range(0, steps + 1, 3):
        t = s / steps
        cx = int(round(x0 + (x1 - x0) * t))
        cy = int(round(y0 + (y1 - y0) * t))
        if (s // 3) % 2 == 0:
            # Open-face chain link (3x3 ring)
            c.rect(cx - 1, cy - 1, cx + 1, cy + 1, stl[1])
            c.px(cx - 1, cy - 1, stl[5])
            c.px(cx, cy - 1, stl[6])
            c.px(cx, cy, stl[0])
        else:
            # Edge-on link bar
            c.vline(cx, cy - 1, cy + 1, stl[5])
            c.vline(cx + 1, cy - 1, cy + 1, stl[1])


def gen_rck_chn() -> Canvas:
    """si-w03-rck-chn (3x4 = 48x64): Hovering crystal-veined rock tethered by heavy forged iron chains."""
    c = Canvas(3, 4)
    draw_sky_shadow(c, 24, 57, 15, 4.2, seed=71)

    # Heavy ground stone anchor slab & iron rings at bottom (y=50..58)
    draw_faceted_boulder(c, 24, 54, 12.5, 4.2, seed=72, flat_top=0.5)
    draw_moss_cap(c, 13, 56, 4.0, 1.6, seed=73)
    draw_moss_cap(c, 35, 56, 4.0, 1.6, seed=74)
    # Iron anchor staples
    c.rect(16, 49, 18, 51, R["steel"][2])
    c.px(17, 49, R["steel"][6])
    c.rect(30, 49, 32, 51, R["steel"][2])
    c.px(31, 49, R["steel"][6])

    # Taut heavy forged iron chains pulling down the buoyant rock!
    draw_iron_chain(c, 17, 49, 15, 32)
    draw_iron_chain(c, 31, 49, 33, 33)

    # Buoyant hovering crystal-veined boulder aloft (y=8..35)
    draw_faceted_boulder(c, 24, 21, 14.5, 12.0, seed=75, flat_top=0.25)
    # Iron harness band & chain shackles bolted around lower rock waist
    c.hline(12, 36, 26, R["steel"][1])
    c.hline(12, 35, 25, R["steel"][4])
    c.hline(14, 26, 25, R["steel"][6])

    # Pulsing glowing cyan floatstone crystal veins cracking across the tethered boulder
    veins = [
        [(16, 15), (21, 18), (25, 16), (30, 19)],
        [(21, 18), (23, 23)],
        [(26, 13), (29, 10)],
    ]
    for pts in veins:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], R["glass"][5])
            c.px(pts[i][0], pts[i][1], R["white"][6])
    draw_crystal_prism(c, 28, 13, 33, 6, 2.4)
    draw_crystal_prism(c, 18, 14, 14, 7, 2.0)

    # Upward buoyant motes
    for mx, my in [(9, 18), (39, 17), (24, 39)]:
        c.px(mx, my, R["white"][6])
        c.px(mx, my + 1, R["glass"][5])
    return c


def gen_rck_bnc() -> Canvas:
    """si-w03-rck-bnc (3x2 = 48x32): Broad sun-warmed pale stone outcrop ledge."""
    c = Canvas(3, 2)
    draw_sky_shadow(c, 24, 26, 20, 4.5, seed=81)

    # Broad flat-topped pale limestone bench/outcrop (3/4 sun-warmed table + stratified front)
    stn = R["stone"]
    crm = R["cream"]
    wht = R["white"]
    # Front cliff face polygon
    c.polygon([(5, 15), (43, 15), (41, 25), (28, 26), (16, 26), (7, 24)], stn[2])
    for y in range(16, 26):
        for x in range(7, 41):
            if c.buf[y, x, 3] == 0:
                continue
            col = crm[3] if x < 20 else (stn[3] if x < 33 else stn[1])
            if y % 3 == 0:
                col = stn[1] if x > 22 else stn[3]
            c.px(x, y, col)
    # Outline cliff base
    c.line(5, 15, 7, 24, stn[0])
    c.line(7, 24, 16, 26, stn[0])
    c.hline(16, 28, 26, stn[0])
    c.line(28, 26, 41, 25, stn[0])
    c.line(41, 25, 43, 15, stn[0])

    # Broad flat sun-warmed 3/4 top stone table (y=8..17)
    top_pts = [(10, 9), (38, 9), (43, 15), (35, 18), (13, 18), (5, 15)]
    c.polygon(top_pts, crm[5])
    c.polygon([(11, 10), (35, 10), (39, 14), (32, 16), (13, 16), (7, 14)], crm[6])
    c.hline(12, 34, 11, wht[6])
    c.hline(9, 28, 13, wht[6])
    # Top rim outline & subtle stone fissure
    for i in range(len(top_pts)):
        p1 = top_pts[i]
        p2 = top_pts[(i + 1) % len(top_pts)]
        c.line(p1[0], p1[1], p2[0], p2[1], stn[2] if p1[1] <= 10 and p2[1] <= 10 else stn[1])
    c.line(22, 11, 26, 14, crm[3])

    # Emerald moss cushions hugging left & right corners
    draw_moss_cap(c, 9, 15, 4.2, 2.2, seed=82)
    draw_moss_cap(c, 39, 24, 4.8, 1.8, seed=83)
    c.px(9, 14, R["yellow"][5])
    c.px(40, 23, wht[6])
    return c


def draw_mini_pebble(c: Canvas, px_c: int, py_c: int, big: bool = True) -> None:
    """Tiny orbiting pebble with sunlit top-left pixel."""
    if big:
        c.rect(px_c - 1, py_c - 1, px_c + 1, py_c + 1, R["stone"][1])
        c.px(px_c - 1, py_c - 1, R["white"][6])
        c.px(px_c, py_c - 1, R["cream"][5])
        c.px(px_c - 1, py_c, R["cream"][4])
    else:
        c.rect(px_c, py_c, px_c + 1, py_c + 1, R["stone"][1])
        c.px(px_c, py_c, R["white"][6])


def gen_rck_orb() -> Canvas:
    """si-w03-rck-orb (2x3 = 32x48): Crackling blue-veined lodestone surrounded by orbiting pebbles."""
    c = Canvas(2, 3)
    draw_sky_shadow(c, 16, 43, 9, 3.0, seed=91)

    # Back half of tilted 3/4 magnetic orbit arc + back orbiting pebbles
    for ang_deg in range(200, 345, 22):
        rad = math.radians(ang_deg)
        ox = int(round(16 + math.cos(rad) * 12.5))
        oy = int(round(24 + math.sin(rad) * 5.5))
        c.px(ox, oy, R["blue"][3])
    draw_mini_pebble(c, 7, 20, big=False)
    draw_mini_pebble(c, 25, 20, big=False)

    # Central hovering magnetic lodestone monolith (darker slate-stone veined with glowing blue-cyan!)
    stn = R["stone"]
    c.polygon([(16, 10), (23, 16), (24, 29), (19, 38), (13, 38), (8, 29), (9, 16)], stn[0])
    c.polygon([(16, 11), (22, 16), (22, 28), (16, 36), (10, 28), (10, 16)], stn[2])
    c.polygon([(16, 11), (16, 36), (10, 28), (10, 16)], stn[4])
    c.line(10, 16, 16, 11, R["cream"][5])

    # Crackling electric-blue & cyan magnetic veins across lodestone core
    for x0, y0, x1, y1 in [(13, 17, 17, 23), (17, 23, 14, 30), (17, 23, 21, 26), (16, 13, 19, 18)]:
        c.line(x0, y0, x1, y1, R["glass"][5])
    for gx, gy in [(17, 23), (14, 20), (15, 29)]:
        c.px(gx, gy, R["white"][6])

    # Front half of tilted 3/4 orbital arc + 4 foreground orbiting pebbles!
    for ang_deg in range(15, 168, 18):
        rad = math.radians(ang_deg)
        ox = int(round(16 + math.cos(rad) * 12.5))
        oy = int(round(25 + math.sin(rad) * 5.8))
        c.px(ox, oy, R["glass"][5] if ang_deg % 36 == 15 else R["blue"][4])

    draw_mini_pebble(c, 4, 25, big=True)
    draw_mini_pebble(c, 12, 30, big=True)
    draw_mini_pebble(c, 21, 30, big=False)
    draw_mini_pebble(c, 28, 25, big=True)
    return c


def gen_rck_hol() -> Canvas:
    """si-w03-rck-hol (3x3 = 48x48): Curved porous wind-eroded white limestone monolith with sky hole."""
    c = Canvas(3, 3)
    draw_sky_shadow(c, 24, 41, 17, 4.8, seed=101)

    stn = R["stone"]
    crm = R["cream"]
    wht = R["white"]

    # Sculptural curved porous monolith mask with a large central wind-window hole + smaller upper pore!
    mask: set[tuple[int, int]] = set()
    for y in range(6, 42):
        for x in range(7, 41):
            dx = (x - 24.0) / 15.8
            dy = (y - 25.0) / 17.5
            wave = 0.14 * math.sin(math.atan2(dy, dx) * 4.0 + 1.2)
            in_body = (y <= 41) and (math.hypot(dx, dy) <= 1.0 + wave)
            # Large wind-eroded window framing the sky (center x=24, y=23, rx=5.6, ry=6.4)
            in_main_hole = math.hypot((x - 24.0) / 5.6, (y - 23.0) / 6.4) <= 1.0
            # Secondary small wind pore at lower-right
            in_sub_hole = math.hypot((x - 32.0) / 2.2, (y - 32.0) / 2.2) <= 1.0
            if in_body and not in_main_hole and not in_sub_hole:
                mask.add((x, y))

    for x, y in mask:
        edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if edge:
            c.px(x, y, stn[0] if (x > 24 or y > 36) else stn[2])
            continue

        # 3/4 inner hole rim thickness (shaded inside upper-left wall of main hole, lit inside bottom-right rim)
        near_hole = math.hypot((x - 24.0) / 7.4, (y - 23.0) / 8.2) <= 1.0
        if near_hole:
            if x > 24 and y > 22:
                col = wht[6]
            elif y < 21:
                col = stn[2]
            else:
                col = crm[4]
        else:
            illum = -((x - 24.0) / 16.0 * 0.55 + (y - 24.0) / 17.0 * 0.65)
            if illum > 0.35:
                col = wht[6]
            elif illum > 0.05:
                col = crm[6]
            elif illum > -0.25:
                col = crm[4]
            else:
                col = stn[3]
        c.px(x, y, col)

    # Moss cushions at crest & base
    draw_moss_cap(c, 21, 8.5, 6.0, 2.0, seed=102)
    draw_moss_cap(c, 16, 40.5, 6.5, 1.8, seed=103)
    draw_moss_cap(c, 33, 40.5, 5.5, 1.6, seed=104)
    c.px(20, 7, R["glass"][6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w03-rck-flt", 3, 4, "A", gen_rck_flt),
    ("si-w03-rck-cry", 3, 3, "A", gen_rck_cry),
    ("si-w03-rck-stp", 4, 2, "B", gen_rck_stp),
    ("si-w03-rck-arc", 4, 3, "A", gen_rck_arc),
    ("si-w03-rck-spi", 2, 4, "A", gen_rck_spi),
    ("si-w03-rck-clt", 3, 2, "B", gen_rck_clt),
    ("si-w03-rck-chn", 3, 4, "A", gen_rck_chn),
    ("si-w03-rck-bnc", 3, 2, "B", gen_rck_bnc),
    ("si-w03-rck-orb", 2, 3, "A", gen_rck_orb),
    ("si-w03-rck-hol", 3, 3, "A", gen_rck_hol),
]


# ---------------------------------------------------------------------------
# Strict 1-Pass Validation & 4x QA Sheet Renderer
# ---------------------------------------------------------------------------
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
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(64, max_sp_h + 20)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI03 Aether Flora & Cloud Wild - Batch si03_b04 Floating Rock Islets, Crystal Boulders & Monoliths (4x QA)",
        fill=(235, 242, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 35, 46, 255),
            outline=(62, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 50, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 60, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(92, 104, 128, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2
        if iy <= stage_y + sp4.height + 3:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 48, 60, 255),
            outline=(92, 104, 128, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w03-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 244, 252, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 174, 196, 255))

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
