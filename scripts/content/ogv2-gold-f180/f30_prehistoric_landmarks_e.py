#!/usr/bin/env python3
"""
Worker F30 — prehistoric Final 3 Landmarks & Props E (Completing +81 -> 180 exact!)
Target palette: harness/object-gen-v2/palettes/prehistoric.json (strict pv=0, av=0, zero #000000, zero text)

Sprites authored (16px grid):
  1. pr-f18-prop-pterosaur-cliff-perch.png (4x4 = 64x64 px, prop)      — Craggy Limestone & Lashed-Log Sky-Rider Perch Tower
  2. pr-f18-prop-obsidian-sun-sundial.png  (3x3 = 48x48 px, prop)      — Ancient Tribal Basalt & Obsidian Gnomon Sun-Calendar Circle
  3. pr-f18-in-elder-council-ring.png      (4x3 = 64x48 px, furniture) — Semicircular 4 Fur-Draped Stump & Mammoth-Vertebrae Elder Council Seats
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
Palette = Dict[str, List[RGBA]]

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
DEFAULT_OUT = REPO_ROOT / "tiledata/prehistoric/ogv2-f180/pieces"


# =============================================================================
# Palette & Low-Level Pixel Canvas Primitives (Zero Flat Box Macros)
# =============================================================================


def load_palette(path: Path) -> Tuple[Palette, set[Tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    pal: Palette = {}
    allowed: set[Tuple[int, int, int]] = set()
    for ramp_name, hex_list in data["ramps"].items():
        ramp_cols: List[RGBA] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black found in palette ramp {ramp_name}")
            allowed.add(rgb)
            ramp_cols.append((rgb[0], rgb[1], rgb[2], 255))
        pal[ramp_name] = ramp_cols
    return pal, allowed


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer spatial hash in 0..255 for rock, bark, fur, and bone grain."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return ((n >> 16) ^ n) & 0xFF


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def hspan(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if y < 0 or y >= self.h:
            return
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for x in range(xa, xb + 1):
            self.px[x, y] = col

    def vspan(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if x < 0 or x >= self.w:
            return
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px[x, y] = col

    def fill_ellipse_if_empty(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.put_if_empty(x, y, col)

    def fill_poly(self, pts: Sequence[Tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: List[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    self.px[x, y] = col


def draw_log_beam(
    c: PixelCanvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    radius: float,
    ramp: Sequence[RGBA],
    seed: int = 11,
) -> None:
    """Sculpt a cylindrical debarked cedar/redwood log with sunlit NW ridge and bark grain."""
    dx = x1 - x0
    dy = y1 - y0
    length = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    # Light comes from top-left (-0.65, -0.76)
    n_align = nx * (-0.65) + ny * (-0.76)
    if n_align < 0:
        nx, ny = -nx, -ny

    xmin = max(0, int(min(x0, x1) - radius - 2))
    xmax = min(c.w - 1, int(max(x0, x1) + radius + 2))
    ymin = max(0, int(min(y0, y1) - radius - 2))
    ymax = min(c.h - 1, int(max(y0, y1) + radius + 2))

    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            px, py = x - x0, y - y0
            proj = px * ux + py * uy
            if proj < -0.6 or proj > length + 0.6:
                continue
            perp = px * nx + py * ny
            if abs(perp) > radius + 0.35:
                continue
            rel = perp / max(0.75, radius)  # +1 toward NW light, -1 toward SE shadow
            grain = (hnoise(int(proj * 0.7), int((perp + 6) * 2), seed) % 3) - 1
            if abs(perp) >= radius - 0.55:
                idx = 1 if rel > 0.2 else 0
            elif rel > 0.45:
                idx = min(len(ramp) - 1, 5 + max(0, grain))
            elif rel > 0.05:
                idx = min(len(ramp) - 1, 4 + grain)
            elif rel > -0.45:
                idx = max(1, 2 + grain)
            else:
                idx = 1
            c.put(x, y, ramp[idx])


def draw_rawhide_lashing(c: PixelCanvas, cx: int, cy: int, pal: Palette, wide: bool = True) -> None:
    """Crisp X-crossed rawhide cord binding over timber joints."""
    straw = pal["straw"]
    cha = pal["cha"]
    wood = pal["wood"]
    r = 2 if wide else 1
    for d in range(-r, r + 1):
        c.put(cx + d, cy + d, straw[4] if d <= 0 else cha[5])
        c.put(cx + d, cy - d, straw[5] if d <= 0 else cha[4])
    c.put(cx - r, cy, wood[1])
    c.put(cx + r, cy, wood[0])
    c.put(cx, cy, straw[5])
    if wide:
        c.put(cx - 1, cy - 2, straw[3])
        c.put(cx + 1, cy + 2, cha[3])


def verify_canvas(c: PixelCanvas, allowed: set[Tuple[int, int, int]], name: str) -> Dict[str, int]:
    pv = 0
    av = 0
    pb = 0
    opaque = 0
    for y in range(c.h):
        for x in range(c.w):
            r, g, b, a = c.px[x, y]
            if a == 0:
                continue
            opaque += 1
            if a != 255:
                av += 1
            if (r, g, b) == (0, 0, 0):
                pb += 1
            if (r, g, b) not in allowed:
                pv += 1
    if pv or av or pb:
        raise RuntimeError(f"{name} failed check: pv={pv} av={av} pure_black={pb}")
    if opaque < 60:
        raise RuntimeError(f"{name} has too few opaque pixels ({opaque})")
    return {"opaque": opaque, "pv": pv, "av": av, "pb": pb}


# =============================================================================
# Sprite 1: pr-f18-prop-pterosaur-cliff-perch (4x4 = 64x64 px, prop)
# Craggy Limestone & Lashed-Log Sky-Rider Perch Tower with Giant Twig Nest,
# Woven Fish Basket & Feather Wind-Fetish
# =============================================================================


def build_pterosaur_cliff_perch(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 64)
    ink = pal["ink"]
    asphalt = pal["asphalt"]
    stone = pal["stone"]
    cream = pal["cream"]
    straw = pal["straw"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    darkwood = pal["darkwood"]
    cha = pal["cha"]
    moss = pal["moss"]
    foliage = pal["foliage"]
    green = pal["green"]
    red = pal["red"]
    orange = pal["orange"]
    yellow = pal["yellow"]
    teal = pal["teal"]
    glass = pal["glass"]
    tile = pal["tile"]
    white = pal["white"]

    # 1. Grounded bottom-right 3/4 contact shadow beneath craggy limestone base & ladder foot
    c.fill_ellipse_if_empty(33, 58, 25, 4.5, ink[1])
    c.fill_ellipse_if_empty(31, 57, 22, 3.8, ink[0])
    c.fill_ellipse_if_empty(45, 59, 13, 3.2, asphalt[1])

    # 2. Craggy stratified limestone & cliff-rock outcrop base (y=37..59, x=7..55)
    boulders = [
        # (cx, cy, rx, ry, top_cut, seed, highlight_boost)
        (18, 49, 11.5, 8.5, 42, 31, 0),
        (42, 49, 12.0, 8.5, 42, 47, -1),
        (30, 46, 15.0, 9.5, 38, 63, 1),
        (15, 53, 8.5, 5.5, 49, 79, 0),
        (46, 54, 8.5, 5.0, 50, 91, -1),
        (29, 53, 12.5, 6.0, 48, 105, 0),
    ]
    for bx, by, brx, bry, top_y, bseed, hboost in boulders:
        x0 = max(4, int(bx - brx - 1))
        x1 = min(59, int(bx + brx + 1))
        y0 = max(35, int(by - bry - 1))
        y1 = min(60, int(by + bry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - bx) / brx
                dy = (y - by) / bry
                crag = ((hnoise(x // 2, y // 2, bseed) % 9) - 4) * 0.045
                d2 = dx * dx + dy * dy + crag
                if d2 > 1.0:
                    continue
                if d2 > 0.84:
                    # Material-colored limestone/slate contour
                    c.put(x, y, stone[1] if (x < bx and y < by) else stone[0])
                    continue
                # Top-down limestone shelf plane vs cleaved vertical cliff face
                if y <= top_y + int(abs(dx) * 2.2):
                    n = hnoise(x, y, bseed + 3) % 5
                    idx = min(6, max(3, 4 + hboost + (1 if x < bx else 0) - (1 if n == 0 else 0)))
                    c.put(x, y, cream[idx])
                else:
                    # Horizontal limestone bedding strata + vertical cleavage cracks
                    strata = ((y + (x // 5)) % 4 == 0)
                    fissure = ((x * 3 + bseed) % 13 == 0 and y > top_y + 2)
                    if fissure:
                        c.put(x, y, stone[1])
                    elif strata:
                        c.put(x, y, straw[2] if x < bx + 2 else stone[2])
                    else:
                        lit = 1 if x < bx - 1 else (0 if x < bx + 4 else -1)
                        nt = (hnoise(x, y, bseed + 9) % 3) - 1
                        if lit > 0:
                            c.put(x, y, cream[max(1, min(4, 3 + nt))])
                        elif lit == 0:
                            c.put(x, y, straw[max(1, min(4, 2 + nt))])
                        else:
                            c.put(x, y, stone[max(1, min(3, 2 + nt))])

    # Moss tufts tucked into limestone crevices + painted ochre sky-spiral petroglyph on cliff face
    moss_patches = [(11, 47), (13, 48), (21, 41), (22, 42), (38, 42), (40, 43), (47, 50), (49, 51)]
    for mx, my in moss_patches:
        c.put(mx, my, moss[3])
        c.put(mx + 1, my, moss[4])
        c.put(mx, my + 1, foliage[2])
        c.put(mx - 1, my + 1, moss[2])

    # Small red-ochre sun-wing glyph (pure geometric spiral/rays, zero text) on right-center boulder
    gx, gy = 38, 49
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-2, -1), (2, -1)]:
        c.put(gx + dx, gy + dy, red[3])
    c.put(gx, gy, orange[4])
    c.put(gx - 3, gy - 2, red[2])
    c.put(gx + 3, gy - 2, red[2])

    # 3. Lashed-Log Timber Perch Tower Frame rising from the craggy limestone shelf
    # Back-left and back-right A-frame legs (drawn first so front structure overlaps cleanly)
    draw_log_beam(c, 19, 41, 21, 19, 1.7, wood, seed=14)
    draw_log_beam(c, 41, 42, 38, 19, 1.7, wood, seed=18)
    # Back diagonal cross-brace X
    draw_log_beam(c, 20, 37, 39, 24, 1.1, darkwood, seed=21)
    draw_log_beam(c, 39, 37, 20, 24, 1.1, darkwood, seed=25)
    draw_rawhide_lashing(c, 29, 30, pal, wide=False)

    # Front-left and front-right main heavy cedar support logs
    draw_log_beam(c, 14, 46, 17, 22, 2.1, cedar, seed=33)
    draw_log_beam(c, 45, 47, 42, 22, 2.1, cedar, seed=39)
    # Horizontal mid-girt beam + knee braces
    draw_log_beam(c, 15, 34, 44, 34, 1.5, wood, seed=44)
    draw_log_beam(c, 16, 33, 22, 24, 1.2, wood, seed=48)
    draw_log_beam(c, 43, 33, 37, 24, 1.2, wood, seed=52)
    draw_rawhide_lashing(c, 16, 34, pal, wide=True)
    draw_rawhide_lashing(c, 43, 34, pal, wide=True)

    # 4. Cantilevered 3/4 Lashed-Log Roost Platform Deck (y=18..27, x=10..50)
    # Transverse floor logs arranged in 3/4 depth
    for row_i, py in enumerate(range(18, 27, 2)):
        lx0 = 12 - (row_i % 2)
        lx1 = 48 + (row_i % 2)
        for x in range(lx0, lx1 + 1):
            plank_sep = ((x - lx0) % 4 == 0)
            if plank_sep:
                c.put(x, py, darkwood[1])
                c.put(x, py + 1, wood[1])
            else:
                tone = 5 if row_i <= 1 else (4 if row_i == 2 else 3)
                grain = (hnoise(x, py, 71) % 2)
                c.put(x, py, cedar[min(6, tone + grain)])
                c.put(x, py + 1, wood[max(2, tone - 1)])
        # Rounded log-end butts along left and right edges of deck
        c.put(lx0 - 1, py, wood[1])
        c.put(lx0 - 1, py + 1, cedar[5])
        c.put(lx1 + 1, py, wood[0])
        c.put(lx1 + 1, py + 1, wood[2])

    # Front rim fascia log under roost deck + rawhide corner lashings
    draw_log_beam(c, 11, 26, 49, 26, 1.6, cedar, seed=61)
    draw_rawhide_lashing(c, 17, 25, pal, wide=True)
    draw_rawhide_lashing(c, 42, 25, pal, wide=True)

    # 5. Jutting Gnarled Pterosaur Landing T-Perch Bar on the upper-right (x=39..60, y=11..19)
    draw_log_beam(c, 40, 21, 54, 14, 1.8, cedar, seed=82)
    # Curved bleached crossbar roost with talon scratch marks & rawhide grip wraps
    draw_log_beam(c, 49, 10, 60, 18, 1.8, cream, seed=88)
    draw_rawhide_lashing(c, 53, 14, pal, wide=True)
    # Bright claw-worn ivory-bark highlights on top of landing perch
    for px, py in [(50, 10), (52, 11), (55, 13), (57, 15), (59, 16)]:
        c.put(px, py, cream[6])
        c.put(px, py + 1, straw[3])

    # 6. Front Lashed Climbing Ladder leaning from rock toe up to deck lip (x=24..34, y=25..58)
    draw_log_beam(c, 25, 57, 27, 25, 1.2, cedar, seed=93)
    draw_log_beam(c, 33, 57, 34, 25, 1.2, cedar, seed=97)
    for ry in range(29, 56, 4):
        shift = (57 - ry) // 14
        rx0 = 25 + shift
        rx1 = 33 + (shift // 2)
        c.hspan(rx0, rx1, ry, cedar[5])
        c.hspan(rx0, rx1, ry + 1, wood[1])
        c.put(rx0, ry, straw[4])
        c.put(rx1, ry, straw[3])

    # 7. Giant 3/4 Woven Twig Sky-Rider Nest (cx=26, cy=14, rx=14.5, ry=7.8)
    ncx, ncy, nrx, nry = 26.0, 14.5, 14.2, 7.6
    for y in range(5, 24):
        for x in range(10, 43):
            dx = (x - ncx) / nrx
            dy = (y - ncy) / nry
            r2 = dx * dx + dy * dy
            twig_jit = ((hnoise(x, y, 121) % 7) - 3) * 0.05
            if r2 + twig_jit > 1.05:
                continue
            # Inner concave nest bowl vs thick woven outer twig torus
            inner_dx = (x - ncx) / (nrx * 0.62)
            inner_dy = (y - (ncy - 0.7)) / (nry * 0.54)
            in_bowl = (inner_dx * inner_dx + inner_dy * inner_dy) <= 1.0
            if in_bowl:
                # Lush emerald fern-frond lining inside shadowed twig hollow
                fn = hnoise(x, y, 137) % 6
                if inner_dy < -0.25:
                    c.put(x, y, darkwood[1] if fn < 2 else foliage[2])
                elif fn == 0:
                    c.put(x, y, green[4])
                elif fn <= 2:
                    c.put(x, y, foliage[4])
                else:
                    c.put(x, y, foliage[3] if y > ncy - 1 else moss[2])
            else:
                # Crisscrossed woven sticks & dry reeds around 3/4 rim
                weave = (x + y * 2 + (hnoise(x, y, 149) % 3)) % 4
                lit_rim = (y < ncy and x < ncx + 5)
                if r2 + twig_jit > 0.88:
                    c.put(x, y, wood[1] if lit_rim else darkwood[0])
                elif weave == 0:
                    c.put(x, y, straw[4] if lit_rim else straw[2])
                elif weave == 1:
                    c.put(x, y, cha[5] if lit_rim else cha[3])
                elif weave == 2:
                    c.put(x, y, cedar[4] if lit_rim else wood[2])
                else:
                    c.put(x, y, wood[3] if lit_rim else darkwood[2])

    # Protruding crooked dry sticks around nest silhouette so it reads as rough twigs, not an oval!
    twig_spurs = [
        (12, 13, 9, 11, cha[4]),
        (13, 17, 9, 19, wood[3]),
        (17, 20, 14, 22, straw[3]),
        (37, 19, 41, 21, wood[2]),
        (39, 14, 42, 13, cha[3]),
        (22, 7, 19, 5, straw[4]),
        (32, 7, 35, 5, cedar[4]),
    ]
    for x0, y0, x1, y1, tcol in twig_spurs:
        c.line(x0, y0, x1, y1, tcol)

    # Two speckled pale-ivory & teal-spotted pterosaur eggs nestled in the fern bowl
    for ecx, ecy in [(23, 14), (29, 15)]:
        c.fill_ellipse(ecx, ecy, 2.7, 3.2, cream[4])
        c.fill_ellipse(ecx - 0.5, ecy - 0.6, 1.8, 2.2, cream[6])
        c.put(ecx - 1, ecy - 2, white[6])
        c.put(ecx + 1, ecy, teal[3])
        c.put(ecx - 1, ecy + 1, moss[3])
        c.put(ecx + 2, ecy + 1, stone[1])

    # 8. Braided Reed Fish Basket overflowing with silver-blue prehistoric fish (x=41..52, y=17..26)
    c.fill_ellipse(46.5, 22.5, 5.2, 3.8, wood[1])
    for y in range(19, 26):
        for x in range(42, 52):
            if abs(x - 46.5) > 4.8 - (0.6 if y >= 24 else 0.0):
                continue
            if x == 42 or x == 51 or y == 25:
                c.put(x, y, wood[1])
            else:
                checker = (x + y) % 2
                c.put(x, y, yellow[4 if x < 47 else 2] if checker == 0 else cha[4 if x < 47 else 2])
    # Braided basket rim
    c.hspan(42, 51, 19, straw[4])
    c.put(41, 19, wood[2])
    c.put(52, 19, wood[1])
    # Three glistening prehistoric fish tails & heads sticking out of the basket
    fish_pts = [
        # Left fish leaning NW
        [(43, 18, glass[5]), (44, 18, white[6]), (43, 17, tile[4]), (42, 16, red[4]), (44, 16, red[3])],
        # Center salmon-belly fish tail up
        [(46, 18, glass[4]), (47, 18, red[4]), (47, 17, glass[6]), (46, 15, tile[5]), (48, 15, tile[4]), (47, 16, white[5])],
        # Right fish head peeking NE
        [(49, 18, tile[4]), (50, 18, glass[5]), (50, 17, white[6]), (51, 17, glass[3]), (49, 17, orange[4])],
    ]
    for fgrp in fish_pts:
        for fx, fy, fcol in fgrp:
            c.put(fx, fy, fcol)

    # 9. Tall Lashed Feather & Bone Wind-Fetish Standard on the NW corner post (x=6..18, y=2..26)
    draw_log_beam(c, 11, 25, 10, 4, 1.0, cedar, seed=160)
    # Bleached bird-skull / bone finial at pole apex
    c.put(10, 2, cream[6])
    c.put(9, 3, cream[5])
    c.put(10, 3, white[6])
    c.put(11, 3, cream[4])
    c.put(12, 3, straw[3])
    draw_rawhide_lashing(c, 10, 6, pal, wide=False)

    # Streaming turquoise, scarlet, and amber wind-feathers blowing rightwards in cliff updraft
    banners = [
        (6, [(11, 5, red[4]), (12, 5, red[5]), (13, 6, orange[4]), (14, 6, orange[5]), (15, 7, cream[5]), (16, 7, red[3])]),
        (9, [(11, 8, teal[4]), (12, 8, teal[5]), (13, 9, foliage[5]), (14, 9, teal[3]), (15, 10, cream[6]), (16, 10, teal[2])]),
        (12, [(11, 11, orange[4]), (12, 12, orange[5]), (13, 12, red[4]), (14, 13, cream[5]), (15, 13, red[2])]),
        (7, [(9, 6, teal[3]), (8, 7, teal[4]), (7, 8, red[4]), (6, 9, cream[5])]),
    ]
    for _, pts in banners:
        for bx, by, bcol in pts:
            c.put(bx, by, bcol)
            c.put_if_empty(bx, by + 1, wood[1])

    # Dangling hollow bone wind-chimes under the fetish crossbar
    for cx_bone, len_b in [(7, 4), (9, 5), (13, 4)]:
        c.put(cx_bone, 10, straw[3])
        for dy in range(1, len_b + 1):
            c.put(cx_bone, 10 + dy, cream[5] if dy < len_b else straw[2])

    return c


# =============================================================================
# Sprite 2: pr-f18-prop-obsidian-sun-sundial (3x3 = 48x48 px, prop)
# Ancient Tribal Basalt & Obsidian Gnomon Sun-Calendar Circle inlaid with
# 12 White Shell / Amber Hour Stones
# =============================================================================


def build_obsidian_sun_sundial(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    ink = pal["ink"]
    asphalt = pal["asphalt"]
    pavement = pal["pavement"]
    kuro = pal["kuro"]
    stone = pal["stone"]
    ibushi = pal["ibushi"]
    tarmac = pal["tarmac"]
    cream = pal["cream"]
    straw = pal["straw"]
    white = pal["white"]
    coolwhite = pal["coolwhite"]
    red = pal["red"]
    aka = pal["aka"]
    orange = pal["orange"]
    rooftile = pal["rooftile"]
    yellow = pal["yellow"]
    moss = pal["moss"]
    foliage = pal["foliage"]
    glass = pal["glass"]
    tile = pal["tile"]
    navy = pal["navy"]

    cx, cy = 24.0, 24.5

    # 1. Grounded elliptical contact shadow shifted SE under the heavy basalt plinth & cardinal lugs
    c.fill_ellipse_if_empty(25.5, 34.2, 21.0, 11.4, ink[1])
    c.fill_ellipse_if_empty(24.5, 33.4, 19.8, 10.6, ink[0])
    c.fill_ellipse_if_empty(28.2, 35.8, 17.8, 9.6, asphalt[0])
    # Cardinal lug shadow projections (W, E, S)
    c.fill_ellipse_if_empty(5.5, 29.5, 3.0, 2.2, ink[1])
    c.fill_ellipse_if_empty(43.5, 29.8, 3.2, 2.4, ink[0])
    c.fill_ellipse_if_empty(24.8, 43.8, 4.5, 2.0, ink[0])

    # 2. Four Cardinal Solstice Alignment Basalt Lugs (N, E, S, W buttress blocks)
    # West solstice sighting block
    for y in range(23, 31):
        for x in range(2, 7):
            if x == 2 or y == 30:
                c.put(x, y, kuro[1])
            elif y <= 25:
                c.put(x, y, stone[4] if x < 5 else pavement[4])
            else:
                c.put(x, y, pavement[3] if x < 5 else pavement[2])
    c.hspan(3, 6, 24, red[3])
    # East equinox sighting block
    for y in range(23, 31):
        for x in range(41, 46):
            if x == 45 or y == 30:
                c.put(x, y, kuro[0])
            elif y <= 25:
                c.put(x, y, pavement[3] if x < 44 else pavement[2])
            else:
                c.put(x, y, asphalt[2] if x < 44 else asphalt[1])
    c.hspan(41, 44, 24, red[2])

    # 3. Lower Stepped Basalt Curb Wall (3/4 cylindrical drum, +8px vertical front masonry face)
    base_rx, base_ry = 19.5, 12.2
    for depth in range(8, 0, -1):
        yd = cy + depth
        for y in range(int(yd - base_ry - 1), int(yd + base_ry + 2)):
            for x in range(int(cx - base_rx - 1), int(cx + base_rx + 2)):
                dx = (x - cx) / base_rx
                dy = (y - yd) / base_ry
                r2 = dx * dx + dy * dy
                if r2 > 1.0:
                    continue
                # Polygonal dressed basalt masonry joints around vertical drum face
                ang = math.atan2(dy, dx)
                wedge = int((ang + math.pi) / (math.pi / 8.0))
                joint = (abs(((ang + math.pi) / (math.pi / 8.0)) - wedge) < 0.08) or (depth in (4, 8))
                if r2 > 0.90 or depth == 8:
                    c.put(x, y, kuro[0] if x >= cx else kuro[1])
                elif joint:
                    c.put(x, y, kuro[1] if x >= cx else pavement[1])
                else:
                    # Top-left lit stone blocks vs bottom-right shadowed basalt blocks
                    lit = -dx * 0.65 - dy * 0.35
                    nt = (hnoise(x, y, 203) % 3) - 1
                    if lit > 0.25:
                        c.put(x, y, pavement[min(5, max(3, 4 + nt))])
                    elif lit > -0.20:
                        c.put(x, y, pavement[max(2, 3 + nt)])
                    else:
                        c.put(x, y, asphalt[max(1, min(4, 2 + nt))])

    # South front solstice keystone step jutting at bottom-center (x=20..28, y=36..44)
    for y in range(36, 44):
        for x in range(20, 29):
            if x in (20, 28) or y == 43:
                c.put(x, y, kuro[0] if x >= 24 else kuro[1])
            elif y <= 38:
                c.put(x, y, stone[4] if x < 25 else pavement[3])
            elif y == 40 and 22 <= x <= 26:
                c.put(x, y, red[3] if x != 24 else orange[4])
            else:
                c.put(x, y, pavement[3] if x < 24 else asphalt[2])

    # Carved red-ochre tribal chevron band along the visible front basalt curb wall (y ~ 35..41)
    for deg in range(25, 160, 14):
        if 76 <= deg <= 104:
            continue
        rad = math.radians(deg)
        bx = int(round(cx + math.cos(rad) * (base_rx - 1.2)))
        by = int(round(cy + 4.2 + math.sin(rad) * (base_ry - 1.0)))
        c.put(bx, by, red[3] if deg < 95 else aka[2])
        c.put(bx, by - 1, orange[3] if deg < 90 else red[2])

    # Crevice moss clusters clinging to the cool shaded outer basalt base stones
    for mx, my in [(6, 29), (7, 30), (9, 35), (10, 36), (17, 41), (31, 41), (39, 35), (40, 34), (42, 28)]:
        c.put(mx, my, moss[3])
        c.put(mx + 1, my, foliage[3] if mx < 24 else moss[2])
        c.put(mx, my + 1, moss[1])

    # 4. Upper Circular 3/4 Sun-Calendar Dial Face (cx=24, cy=24.5, rx=18.2, ry=11.4)
    dial_rx, dial_ry = 18.2, 11.4
    for y in range(11, 38):
        for x in range(4, 44):
            dx = (x - cx) / dial_rx
            dy = (y - cy) / dial_ry
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue
            r = math.sqrt(r2)
            ang = math.atan2(dy, dx)
            # Outer beveled basalt lip
            if r > 0.91:
                nw_bevel = (dx + dy) < -0.15
                c.put(x, y, stone[5] if nw_bevel else (pavement[3] if dx < 0.2 else kuro[1]))
            # Hour-stone recessed track band (r in 0.68 .. 0.91)
            elif r > 0.68:
                n = hnoise(x, y, 221) % 4
                c.put(x, y, tarmac[2 if n == 0 else (4 if (dx + dy < 0) else 3)])
            # Engraved inner ring boundary
            elif r > 0.62:
                c.put(x, y, kuro[2] if (dx + dy) > 0 else ibushi[5])
            # Radial solstice/equinox basalt slab field (r in 0.34 .. 0.62)
            elif r > 0.34:
                # 12 radial hour grooves carved from center out to the 12 stones
                sector = ((ang + math.pi) / (math.pi / 6.0))
                frac = abs(sector - round(sector))
                if frac < 0.08:
                    c.put(x, y, kuro[1])
                else:
                    lit = 1 if (dx + dy < -0.1) else 0
                    nt = hnoise(x, y, 239) % 3
                    c.put(x, y, ibushi[min(5, 3 + lit + (1 if nt == 2 else 0))])
            # Central sunken red-ochre & amber solar medallion around gnomon socket
            else:
                ray = int(((ang + math.pi) / (math.pi / 4.0)) * 2) % 2
                if r > 0.28:
                    c.put(x, y, red[2])
                elif ray == 0:
                    c.put(x, y, orange[3] if (dx + dy < 0) else red[3])
                else:
                    c.put(x, y, red[2] if (dx + dy > 0) else aka[4])

    # Carved inner lunar-phase bone dots midway between the solar medallion and outer hour track
    lunar_rx, lunar_ry = 9.2, 5.7
    for q in range(8):
        ltheta = math.radians(-67.5 + q * 45.0)
        lx = int(round(cx + math.cos(ltheta) * lunar_rx))
        ly = int(round(cy + math.sin(ltheta) * lunar_ry))
        c.put(lx, ly, cream[4] if q % 2 == 0 else orange[3])

    # 5. Crisp Diagonal Gnomon Shadow + Sunlit Pinhole Spot cast SE across the dial face
    for step in range(1, 15):
        sx = int(round(cx + step * 1.05))
        sy = int(round(cy + step * 0.42))
        for w_off in (-1, 0, 1):
            px_s, py_s = sx, sy + w_off
            dx = (px_s - cx) / dial_rx
            dy = (py_s - cy) / dial_ry
            if dx * dx + dy * dy <= 0.90:
                if abs(w_off) == 1 and step > 9:
                    continue
                c.put(px_s, py_s, kuro[0] if w_off == 0 else tarmac[0])
    # Focused golden sun-spot projected through the gnomon's upper pinhole eyelet!
    c.put(32, 28, rooftile[6])
    c.put(33, 28, orange[5])
    c.put(32, 27, orange[4])

    # 6. Twelve Inlaid White Sea-Shell & Golden Amber Hour Stones around the 3/4 Ring
    ring_rx, ring_ry = 14.3, 8.9
    for hr in range(12):
        # Angle 0 at 12 o'clock (-90 deg), advancing clockwise by 30 deg per hour
        theta = math.radians(-90.0 + hr * 30.0)
        hx = int(round(cx + math.cos(theta) * ring_rx))
        hy = int(round(cy + math.sin(theta) * ring_ry))
        is_cardinal = (hr % 3 == 0)  # N, E, S, W solstice/equinox amber stones

        # Dark carved stone socket bezel around each inlay so every stone pops cleanly
        for bdx, bdy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)]:
            c.put(hx + bdx, hy + bdy, kuro[1])

        if is_cardinal:
            # Larger glowing golden fossil-amber cabochon in bleached bone collar
            c.put(hx - 1, hy - 1, cream[4])
            c.put(hx + 1, hy + 1, orange[2])
            c.put(hx - 1, hy, orange[4])
            c.put(hx + 1, hy, orange[3])
            c.put(hx, hy - 1, rooftile[6])
            c.put(hx, hy + 1, orange[3])
            c.put(hx, hy, yellow[5])
        else:
            # Pearlescent white nacre / sea-shell hour stone (2x2 crisp inlay)
            c.put(hx, hy, white[6])
            c.put(hx - 1, hy, coolwhite[4])
            c.put(hx, hy + 1, cream[4])
            c.put(hx - 1, hy + 1, coolwhite[2])

    # 7. Carved Mammoth-Ivory & Ochre Collar Socket + Chert Wedges anchoring the Gnomon at (24, 24)
    c.fill_ellipse(24.0, 24.4, 4.6, 2.9, stone[1])
    c.fill_ellipse(24.0, 23.7, 3.9, 2.3, cream[3])
    c.hspan(21, 27, 23, cream[5])
    c.put(20, 24, straw[4])
    c.put(28, 24, straw[2])
    c.put(21, 24, red[3])
    c.put(27, 24, red[2])
    c.put(24, 25, cream[4])

    # 8. Towering Knapped-Obsidian Shark-Fin Gnomon Blade (y=4..23, x=19..28)
    for y in range(4, 24):
        t = (y - 4) / 19.0  # 0.0 at sharp apex -> 1.0 at wide base
        x_left = int(round(22.5 - t * 2.8))
        scallop = 1 if (y in (8, 9, 13, 14, 18, 19)) else 0
        x_right = int(round(23.5 + t * 4.2)) - scallop
        for x in range(x_left, x_right + 1):
            if x == x_left:
                # Sunlit razor-sharp NW obsidian arris glinting icy blue-white
                c.put(x, y, coolwhite[5] if y % 3 != 0 else glass[5])
            elif x == x_left + 1:
                # Translucent volcanic glass facet catching sky reflection
                c.put(x, y, glass[4] if y < 13 else tile[4])
            elif x == x_right:
                # Dark obsidian trailing contour
                c.put(x, y, kuro[0])
            elif x == x_right - 1:
                # Conchoidal ripple flake highlight along knapped edge
                c.put(x, y, tile[3] if (y % 4 in (1, 2)) else navy[1])
            else:
                # Deep glossy obsidian core with diagonal glassy banding
                band = (x + y) % 5
                if band == 0:
                    c.put(x, y, glass[2])
                elif band == 1:
                    c.put(x, y, navy[1])
                else:
                    c.put(x, y, kuro[1] if x < 24 else glass[0])

    # Ceremonial sinew plumb-line & amber bead hanging off the NW notch of the gnomon (x=18..19, y=12..19)
    c.put(20, 12, straw[4])
    c.vspan(19, 13, 17, straw[2])
    c.put(19, 18, orange[5])
    c.put(19, 19, red[3])

    # Apex point + golden-rimmed solar pinhole eyelet near top of gnomon (23, 10)
    c.put(23, 3, coolwhite[5])
    c.put(23, 4, white[6])
    c.put(23, 10, rooftile[6])
    c.put(22, 10, orange[4])
    c.put(24, 10, orange[3])
    c.put(23, 9, orange[5])
    c.put(23, 11, red[3])

    # Rawhide & ochre binding cord around the base of the obsidian blade
    c.hspan(20, 27, 22, red[3])
    c.put(21, 22, orange[4])
    c.put(23, 22, cream[5])
    c.put(25, 22, orange[3])

    return c


# =============================================================================
# Sprite 3: pr-f18-in-elder-council-ring (4x3 = 64x48 px, furniture)
# Semicircular Arrangement of 4 Fur-Draped Tree-Stump & Mammoth-Vertebrae
# Elder Council Seats around a Sacred Ember Bowl
# =============================================================================


def draw_elder_throne_seat(
    c: PixelCanvas,
    cx: int,
    cy: int,
    pal: Palette,
    fur_style: str,
    facing: str,
    tall_spine: bool,
) -> None:
    """
    Sculpt one 3/4 fur-draped tree-stump & mammoth-vertebrae elder council seat.
    Combines:
      - Flared rooted ancient cedar/oak tree-stump base with vertical bark furrows
      - Carved mammoth-vertebrae transverse wing processes & dorsal neural spine backrest
      - Curved mammoth-tusk armrests on High Elder seats
      - Plush animal pelt drape (spotted snow-leopard, dark wolf/bear, or ochre saber-tiger)
    """
    ink = pal["ink"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    darkwood = pal["darkwood"]
    floorwood = pal["floorwood"]
    cream = pal["cream"]
    kinari = pal["kinari"]
    straw = pal["straw"]
    cha = pal["cha"]
    soil = pal["soil"]
    stone = pal["stone"]
    moss = pal["moss"]
    orange = pal["orange"]
    red = pal["red"]

    # Local seat contact shadow
    c.fill_ellipse_if_empty(cx + 1, cy + 7, 7.8, 3.8, ink[1])
    c.fill_ellipse_if_empty(cx, cy + 6.5, 6.8, 3.2, ink[0])

    # 1. Mammoth-Vertebrae Dorsal Spine & Transverse Wing Backrest (drawn behind/above seat)
    back_dx = -2 if facing == "SE" else (2 if facing == "SW" else 0)
    bx = cx + back_dx
    by_top = cy - (11 if tall_spine else 8)

    # Transverse costal/wing processes jutting left and right like bone horns
    for side in (-1, 1):
        for step in range(1, 7):
            wx = bx + side * (2 + step)
            wy = cy - 4 - (step // 2)
            c.put(wx, wy, cream[5 if side < 0 else 4])
            c.put(wx, wy + 1, straw[3 if side < 0 else 2])
            c.put_if_empty(wx, wy - 1, stone[1])
        # Knobbed articular bone tip with ochre band
        tip_x = bx + side * 8
        tip_y = cy - 7
        c.put(tip_x, tip_y, cream[6 if side < 0 else 4])
        c.put(tip_x, tip_y + 1, cream[3])
        c.put(tip_x - side, tip_y, red[3])

    # Tall neural arch & spinous process column rising behind the fur cushion
    for y in range(by_top, cy - 1):
        t = (y - by_top) / max(1.0, (cy - 1 - by_top))
        half_w = 1 if t < 0.25 else (2 if t < 0.65 else 3)
        for x in range(bx - half_w, bx + half_w + 1):
            if x == bx - half_w:
                c.put(x, y, cream[5] if y > by_top else stone[2])
            elif x == bx + half_w:
                c.put(x, y, straw[1])
            elif x == bx and 0.45 < t < 0.80:
                # Neural canal hollow + vertical bone ridge
                c.put(x, y, darkwood[2])
            else:
                c.put(x, y, cream[6] if x <= bx else kinari[4])
    # Rounded ivory knob finial at top of mammoth vertebra spine + rawhide binding
    c.hspan(bx - 1, bx + 1, by_top - 1, cream[6])
    c.put(bx, by_top - 2, cream[5])
    c.hspan(bx - 2, bx + 2, cy - 4, red[3])
    c.put(bx, cy - 4, straw[5])

    # 2. Rooted Ancient Tree-Stump Cylinder & Buttress Roots (y = cy..cy+7)
    for y in range(cy, cy + 8):
        flare = 1 if y >= cy + 5 else (2 if y == cy + 7 else 0)
        rx = 5 + flare
        for x in range(cx - rx, cx + rx + 1):
            rel = x - cx
            # Root notches at very bottom row so stump looks organically rooted, never flat-boxed
            if y == cy + 7 and (abs(rel) in (2, 5)):
                continue
            if x == cx - rx or x == cx + rx:
                c.put(x, y, darkwood[1] if x < cx else darkwood[0])
            else:
                furrow = ((x + (y // 3)) % 3 == 0)
                if furrow:
                    c.put(x, y, wood[1] if rel > 0 else wood[2])
                elif rel < -1:
                    c.put(x, y, cedar[4] if y < cy + 5 else wood[4])
                elif rel <= 2:
                    c.put(x, y, wood[3] if y < cy + 6 else wood[2])
                else:
                    c.put(x, y, darkwood[3] if y < cy + 5 else darkwood[2])

    # Tiny mossy root-flare accent on outer base of stump
    moss_x = cx - 5 if cx < 32 else cx + 4
    c.put(moss_x, cy + 6, moss[3])
    c.put(moss_x + 1, cy + 6, moss[2])

    # Exposed pale concentric cut-wood rim peeking on sides under the pelt
    c.fill_ellipse(cx, cy, 5.6, 3.1, floorwood[4])
    c.fill_ellipse(cx, cy, 4.6, 2.4, cedar[5])

    # 3. Thick Fur Pelt Cushion & Shaggy Hanging Apron Draped over the Stump Seat
    for y in range(cy - 3, cy + 5):
        for x in range(cx - 5, cx + 6):
            dx = (x - cx) / 5.4
            dy = (y - (cy + 0.2)) / 3.4
            # Shaggy hanging fur fringe tabs along the front-center of the seat
            in_fringe = (y >= cy + 2 and abs(x - (cx - back_dx)) <= 3 and (x + y) % 2 == 0)
            if dx * dx + dy * dy > 1.0 and not in_fringe:
                continue
            lit = (x <= cx and y <= cy + 1)
            spot = hnoise(x, y, 307 + cx) % 7
            if fur_style == "leopard":
                if spot == 0:
                    col = darkwood[2]
                elif spot == 1:
                    col = cha[3]
                else:
                    col = cream[5] if lit else (cha[6] if y <= cy + 1 else cha[4])
            elif fur_style == "saber":
                if spot == 0:
                    col = darkwood[1]
                elif spot <= 2:
                    col = red[3] if not lit else orange[4]
                else:
                    col = orange[5] if lit else orange[3]
            else:  # "wolf" / silver-bear pelt
                if spot == 0:
                    col = stone[1]
                elif spot <= 2:
                    col = soil[4] if lit else soil[2]
                else:
                    col = stone[5] if lit else stone[3]
            c.put(x, y, col)

    # Curved bleached ivory tusk armrests on the two High Elder seats
    if tall_spine:
        for side in (-1, 1):
            ax = cx + side * 6
            c.put(ax, cy - 1, cream[6 if side < 0 else 4])
            c.put(ax, cy, cream[5 if side < 0 else 3])
            c.put(ax - side, cy + 1, straw[4 if side < 0 else 2])
            c.put(ax, cy + 1, red[3])

    # Warm ember rim-light kissing the inner bottom edge facing the central fire bowl
    inner_x = cx + (2 if cx < 32 else -2)
    c.put(inner_x, cy + 4, orange[4])
    c.put(inner_x + (1 if cx < 32 else -1), cy + 3, red[4])


def build_elder_council_ring(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 48)
    ink = pal["ink"]
    asphalt = pal["asphalt"]
    pavement = pal["pavement"]
    kuro = pal["kuro"]
    stone = pal["stone"]
    straw = pal["straw"]
    yellow = pal["yellow"]
    cha = pal["cha"]
    wood = pal["wood"]
    cream = pal["cream"]
    red = pal["red"]
    aka = pal["aka"]
    orange = pal["orange"]
    rooftile = pal["rooftile"]
    teal = pal["teal"]

    # 1. Braided Reed & Ochre-Bordered Semicircular Council Floor Mat (cx=32, cy=31, rx=20, ry=11)
    mcx, mcy, mrx, mry = 32.0, 31.0, 19.5, 10.5
    c.fill_ellipse_if_empty(32.5, 32.2, 20.2, 10.8, ink[1])
    for y in range(20, 43):
        for x in range(11, 53):
            dx = (x - mcx) / mrx
            dy = (y - mcy) / mry
            r2 = dx * dx + dy * dy
            if r2 > 1.0:
                continue
            r = math.sqrt(r2)
            if r > 0.90:
                # Stitched rawhide & dark reed outer binding
                fringe = ((x + y) % 3 == 0)
                c.put(x, y, straw[3] if fringe else wood[1])
            elif r > 0.78:
                # Woven red-ochre & bone-dyed tribal border band
                zig = (x + y) % 3
                c.put(x, y, aka[3] if zig == 0 else (cha[5] if zig == 1 else straw[2]))
            else:
                # Subtle low-contrast herringbone woven rush mat warmed near center ember bowl
                weave = ((x // 2) + y) % 3
                if r < 0.45:
                    c.put(x, y, cha[5] if weave == 0 else cha[4])
                else:
                    c.put(x, y, straw[3] if weave == 0 else (yellow[2] if weave == 1 else straw[2]))

    # 2. Back Pair of High Elder Council Thrones (#2 N-NW & #3 N-NE, drawn back-to-front)
    draw_elder_throne_seat(c, cx=22, cy=16, pal=pal, fur_style="leopard", facing="S", tall_spine=True)
    draw_elder_throne_seat(c, cx=42, cy=16, pal=pal, fur_style="leopard", facing="S", tall_spine=True)

    # 3. Outer Wing Elder Council Seats (#1 W-NW & #4 E-NE, completing the 4-seat semicircle)
    draw_elder_throne_seat(c, cx=10, cy=28, pal=pal, fur_style="saber", facing="SE", tall_spine=False)
    draw_elder_throne_seat(c, cx=54, cy=28, pal=pal, fur_style="wolf", facing="SW", tall_spine=False)

    # 4. Ceremonial Council Relics placed around the Sacred Mat
    # (a) Carved feathered bone talking-staff lying at front-left (x=16..24, y=37..42)
    c.line(16, 41, 23, 38, cream[5])
    c.line(16, 42, 23, 39, straw[2])
    c.put(15, 41, cream[6])
    c.put(23, 38, red[4])
    c.put(24, 37, orange[4])
    c.put(24, 38, teal[4])
    # (b) Small basalt herb-incense mortar between left & back-left seats (x=18..21, y=27..30)
    c.fill_ellipse(19.5, 29.0, 2.0, 1.4, pavement[2])
    c.put(19, 28, stone[4])
    c.put(20, 27, cream[5])
    # (c) Ochre libation gourd & curved ivory drinking horn at front-right (x=41..48, y=37..42)
    c.fill_ellipse(44, 40, 2.3, 2.0, aka[3])
    c.put(43, 39, aka[5])
    c.put(44, 38, cream[4])
    c.put(45, 41, red[1])
    c.line(47, 40, 49, 38, cream[5])
    c.put(48, 40, straw[3])

    # 5. Central Carved Basalt & Mammoth-Tooth Sacred Ember Bowl (cx=32, cy=32)
    bcx, bcy = 32.0, 32.0
    # Bowl contact shadow + warm firelight halo on reed mat
    c.fill_ellipse(32.5, 35.8, 9.4, 4.5, wood[0])
    for hx, hy in [(22, 32), (23, 35), (41, 35), (42, 32), (32, 38)]:
        c.put(hx, hy, orange[3])

    # Three squat basalt claw-feet supporting the bowl
    for fx, fy in [(25, 35), (32, 37), (39, 35)]:
        c.fill_ellipse(fx, fy, 2.0, 1.5, kuro[1])
        c.put(fx - 1, fy - 1, pavement[3])

    # Sculpted 3/4 basalt basin body (y=28..36, x=23..41)
    for y in range(28, 37):
        for x in range(23, 42):
            dx = (x - bcx) / 8.8
            dy = (y - (bcy + 1.2)) / 4.8
            if dx * dx + dy * dy > 1.0:
                continue
            if abs(dx) > 0.86 or dy > 0.82:
                c.put(x, y, kuro[0] if x > bcx else kuro[1])
            elif y == 32 and (x % 3 == 0):
                # Inlaid bleached mammoth-tooth triangles & ochre band around bowl belly
                c.put(x, y, cream[5])
                c.put(x, y + 1, red[3])
            else:
                lit = 1 if x < bcx - 1 else (0 if x < bcx + 3 else -1)
                c.put(x, y, pavement[3 + lit] if lit >= 0 else asphalt[2])

    # Thick stone rim of the ember bowl + warm firelit inner bevel
    c.fill_ellipse(bcx, bcy - 0.5, 8.4, 4.2, pavement[4])
    c.fill_ellipse(bcx, bcy - 0.5, 7.2, 3.4, asphalt[1])
    for x in range(25, 40):
        c.put(x, 28 if abs(x - 32) < 5 else 29, stone[4] if x < 33 else pavement[2])

    # Bed of dark charcoal chunks + glowing crimson/amber/white-gold live embers
    ember_map = [
        (27, 31, red[3]), (28, 30, orange[4]), (29, 31, rooftile[6]), (30, 29, red[4]),
        (30, 31, orange[5]), (31, 30, rooftile[6]), (32, 30, yellow[5]), (32, 31, orange[5]),
        (33, 29, orange[4]), (33, 31, rooftile[6]), (34, 30, red[4]), (35, 31, orange[4]),
        (36, 30, red[3]), (28, 32, red[2]), (31, 32, red[4]), (34, 32, aka[4]),
        (29, 29, asphalt[2]), (35, 29, asphalt[1]), (27, 30, kuro[1]), (37, 31, kuro[1]),
    ]
    for ex, ey, ecol in ember_map:
        c.put(ex, ey, ecol)

    # Rising glowing sparks above the ember bowl (strictly over the reed mat, zero stray floating grey dots)
    c.put(31, 26, orange[5])
    c.put(34, 25, red[4])
    c.put(29, 25, orange[3])
    c.put(32, 24, rooftile[5])

    return c


# =============================================================================
# CLI Entrypoint — Stage in tempfile.TemporaryDirectory, Verify, and Install
# =============================================================================


SPRITE_BUILDERS: List[Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas]]] = [
    ("pr-f18-prop-pterosaur-cliff-perch", (64, 64), build_pterosaur_cliff_perch),
    ("pr-f18-prop-obsidian-sun-sundial", (48, 48), build_obsidian_sun_sundial),
    ("pr-f18-in-elder-council-ring", (64, 48), build_elder_council_ring),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F30 prehistoric final 3 landmarks & props E (completing 180 exact)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--preview-4x-dir", type=Path, default=None)
    args = parser.parse_args(argv)

    pal, allowed_rgb = load_palette(args.palette)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.preview_4x_dir is not None:
        args.preview_4x_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f30_stage_") as tmp_dir:
        stage_root = Path(tmp_dir)
        staged_files: List[Tuple[str, Path, Dict[str, int], Tuple[int, int]]] = []

        for sprite_id, expected_dim, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )
            stats = verify_canvas(canvas, allowed_rgb, sprite_id)
            stage_png = stage_root / f"{sprite_id}.png"
            canvas.img.save(stage_png, format="PNG")

            # Reload staged PNG from disk and re-verify palette/alpha/pure-black 100%
            reloaded = Image.open(stage_png).convert("RGBA")
            rpx = reloaded.load()
            for y in range(reloaded.height):
                for x in range(reloaded.width):
                    r, g, b, a = rpx[x, y]
                    if a == 0:
                        continue
                    if a != 255:
                        raise RuntimeError(f"{sprite_id}: disk reload alpha={a} at ({x},{y})")
                    if (r, g, b) == (0, 0, 0):
                        raise RuntimeError(f"{sprite_id}: disk reload #000000 at ({x},{y})")
                    if (r, g, b) not in allowed_rgb:
                        raise RuntimeError(
                            f"{sprite_id}: disk reload palette violation {(r, g, b)} at ({x},{y})"
                        )
            staged_files.append((sprite_id, stage_png, stats, expected_dim))

        # Copy verified 1x PNGs from tempfile staging directory to final destination
        for sprite_id, stage_png, stats, (w, h) in staged_files:
            dest_png = args.out / f"{sprite_id}.png"
            shutil.copy2(stage_png, dest_png)
            digest = hashlib.sha256(dest_png.read_bytes()).hexdigest()
            fill_pct = 100.0 * stats["opaque"] / (w * h)
            if args.preview_4x_dir is not None:
                im = Image.open(dest_png).convert("RGBA")
                im4 = im.resize((w * 4, h * 4), resample=Image.Resampling.NEAREST)
                im4.save(args.preview_4x_dir / f"{sprite_id}_4x.png", format="PNG")
            print(
                f"[OK] {sprite_id}.png ({w}x{h}) "
                f"opaque={stats['opaque']} ({fill_pct:.1f}%) "
                f"pv={stats['pv']} av={stats['av']} pb={stats['pb']} sha256={digest}"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
