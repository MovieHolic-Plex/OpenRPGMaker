#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI03 batch si03_b03.

Slug: si03_aether_flora_cloud_wild / Batch: si03_b03
Title: 천공 발광 꽃밭·구름 솜덤불·민들레·부유 포자 식물 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down sky-island botanicals: giant drifting dandelions,
glowing cyan clover, cotton cloud-tufts, luminescent mushrooms, lantern-fruit vines, and hydrangeas.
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
BATCH_KEY = "si03_b03"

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


def draw_leaf_blade(c: Canvas, x0: int, y0: int, x1: int, y1: int, arch: float, cols: tuple[RGBA, RGBA, RGBA]) -> None:
    """Draw an arched botanical leaf blade with dark underside & sunlit ridge."""
    c_out, c_mid, c_hi = cols
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 1.4))
    for s in range(steps + 1):
        t = s / steps
        fx = x0 + (x1 - x0) * t
        fy = y0 + (y1 - y0) * t - arch * math.sin(t * math.pi)
        ix, iy = int(round(fx)), int(round(fy))
        c.px(ix, iy + 1, c_out)
        c.px(ix, iy, c_hi if t < 0.75 else c_mid)


# ---------------------------------------------------------------------------
# 10 Sky-Island Botanical Generators (si03_b03)
# ---------------------------------------------------------------------------
def draw_dandelion_puff(c: Canvas, cx: int, cy: int, rad: float, seed: int = 1) -> None:
    """Fluffy radial cream-and-silver giant dandelion seed sphere."""
    r_int = int(math.ceil(rad + 1))
    for dy in range(-r_int, r_int + 1):
        for dx in range(-r_int, r_int + 1):
            dist = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            spoke = 0.14 * math.sin(ang * 12.0 + seed)
            if dist <= rad + spoke:
                # Fluffy airy spoke pattern
                is_rim = dist > rad - 1.1 + spoke
                checker = (dx + dy + seed) % 2 == 0
                illum = -(dx + dy) / max(1.0, rad * 1.4)
                if is_rim:
                    if not checker and dist > rad - 0.35:
                        continue
                    col = R["white"][6] if illum > 0 else R["coolwhite"][3]
                elif dist < 1.8:
                    # Warm golden receptacle core visible inside fluff
                    col = R["orange"][4] if (dx <= 0 and dy <= 0) else R["yellow"][3]
                elif illum > 0.35:
                    col = R["white"][6] if checker else R["yellow"][5]
                elif illum > -0.15:
                    col = R["white"][5] if checker else R["coolwhite"][4]
                else:
                    col = R["coolwhite"][3] if checker else R["tile"][4]
                c.px(cx + dx, cy + dy, col)


def gen_bot_dln() -> Canvas:
    """si-w03-bot-dln (2x3 = 32x48): Oversized sunlit giant sky-dandelions with drifting seed puffs."""
    c = Canvas(2, 3)
    draw_sky_shadow(c, 16, 43, 10, 3.2, seed=11)

    # Jagged dandelion basal rosette leaves at base (y=36..43)
    blade_cols = (R["foliage"][1], R["foliage"][4], R["green"][5])
    for x1, y1, arch in [(5, 39, 2.5), (7, 43, 1.5), (26, 39, 2.5), (25, 43, 1.5), (11, 44, 1.0), (21, 44, 1.0)]:
        draw_leaf_blade(c, 16, 42, x1, y1, arch, blade_cols)

    # 3 tall curving dandelion stalks
    stalks = [
        [(15, 42), (12, 33), (10, 23)],
        [(16, 42), (17, 28), (17, 13)],
        [(17, 42), (21, 35), (23, 27)],
    ]
    for pts in stalks:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], R["green"][4])
            c.line(pts[i][0] + 1, pts[i][1], pts[i + 1][0] + 1, pts[i + 1][1], R["foliage"][1])

    # 3 oversized fluffy cream dandelion spheres (back/mid/tall)
    draw_dandelion_puff(c, 23, 26, 4.6, seed=1)
    draw_dandelion_puff(c, 10, 22, 5.3, seed=2)
    draw_dandelion_puff(c, 17, 12, 6.4, seed=3)

    # Tiny detached parachute seeds drifting upward in the breeze!
    for sx, sy in [(6, 11), (26, 14), (27, 6), (8, 4)]:
        c.px(sx, sy + 2, R["orange"][3])
        c.px(sx, sy + 1, R["coolwhite"][4])
        c.hline(sx - 1, sx + 1, sy, R["white"][6])
    return c


def draw_cyan_blossom(c: Canvas, cx: int, cy: int, large: bool = True) -> None:
    """Glowing 4-5px cyan sky-blossom."""
    gls = R["glass"]
    wht = R["white"]
    blu = R["blue"]
    if large:
        for ox, oy in [(-1, -1), (0, -2), (1, -1), (-2, 0), (2, 0), (-1, 1), (0, 2), (1, 1)]:
            c.px(cx + ox, cy + oy, gls[5] if ox + oy <= 0 else blu[4])
        for ox, oy in [(0, -1), (-1, 0), (1, 0), (0, 1)]:
            c.px(cx + ox, cy + oy, gls[6])
        c.px(cx, cy, wht[6])
    else:
        c.px(cx, cy - 1, gls[6])
        c.px(cx - 1, cy, gls[6])
        c.px(cx + 1, cy, gls[4])
        c.px(cx, cy + 1, blu[4])
        c.px(cx, cy, wht[6])


def gen_bot_flw() -> Canvas:
    """si-w03-bot-flw (3x2 = 48x32): Lush patch of glowing cyan sky-blossoms & emerald clover."""
    c = Canvas(3, 2)
    draw_sky_shadow(c, 24, 25, 19, 5.0, seed=21)

    # Rich carpet of 3-leaf emerald clover clusters
    fol = R["foliage"]
    grn = R["green"]
    clovers = [
        (9, 20), (14, 16), (19, 22), (24, 15), (29, 21), (34, 16), (39, 20),
        (12, 23), (17, 13), (22, 19), (27, 13), (32, 23), (37, 14), (25, 24),
        (8, 16), (40, 17), (15, 24), (35, 23),
    ]
    for qx, qy in clovers:
        c.ellipse(qx, qy, 2.8, 2.0, fol[0])
        # Trifoliate 3-leaf clover pads
        c.rect(qx - 2, qy - 1, qx - 1, qy, grn[4])
        c.rect(qx + 1, qy - 1, qx + 2, qy, fol[4])
        c.rect(qx - 1, qy - 2, qx, qy - 1, grn[5])
        c.px(qx, qy + 1, fol[2])

    # Radiant glowing cyan sky-blossoms rising across the clover patch
    for bx, by, big in [
        (11, 17, True),
        (18, 13, False),
        (23, 18, True),
        (29, 13, True),
        (36, 18, True),
        (15, 22, False),
        (31, 22, False),
        (40, 15, False),
        (8, 21, False),
    ]:
        draw_cyan_blossom(c, bx, by, large=big)

    # Floating cyan luminescence motes
    for mx, my in [(13, 9), (26, 8), (38, 10)]:
        c.px(mx, my, R["white"][6])
        c.px(mx, my + 1, R["glass"][5])
    return c


def gen_bot_cld() -> Canvas:
    """si-w03-bot-cld (2x2 = 32x32): Soft cottony white cloud-tuft plants with golden star flowers."""
    c = Canvas(2, 2)
    draw_sky_shadow(c, 16, 26, 12, 3.8, seed=31)

    # Basal emerald leaf collar around bottom
    for lx, ly in [(8, 23), (12, 25), (16, 25), (20, 25), (24, 23), (7, 19), (25, 19)]:
        c.ellipse(lx, ly, 2.8, 1.8, R["foliage"][1])
        c.ellipse(lx, ly - 0.5, 2.0, 1.2, R["green"][4])

    # Billowy cottony white cloud-tuft puffs
    puffs = [(10, 18, 5.5, 4.5, 1), (22, 18, 5.5, 4.5, 2), (16, 13, 6.2, 5.0, 3), (16, 19, 6.5, 4.8, 4)]
    for px_c, py_c, rx, ry, sd in puffs:
        for y in range(int(py_c - ry - 2), int(py_c + ry + 2)):
            for x in range(int(px_c - rx - 2), int(px_c + rx + 2)):
                dx = (x - px_c) / rx
                dy = (y - py_c) / ry
                ang = math.atan2(dy, dx)
                bump = 0.18 * math.sin(ang * 6.0 + sd * 2.1) + 0.10 * math.cos(ang * 11.0 + sd)
                dist = math.hypot(dx, dy)
                if dist <= 1.0 + bump:
                    if dist > 0.84 + bump:
                        col = R["tile"][3] if dx + dy > 0 else R["coolwhite"][3]
                    elif dx + dy < -0.35:
                        col = R["white"][6]
                    elif dx + dy < 0.20:
                        col = R["white"][5]
                    else:
                        col = R["coolwhite"][3]
                    c.px(x, y, col)

    # Tiny golden star flowers blooming atop the cotton puffs (drawn AFTER puffs!)
    for fx, fy in [(11, 15), (17, 10), (22, 16), (15, 19)]:
        c.px(fx - 1, fy, R["orange"][4])
        c.px(fx + 1, fy, R["orange"][3])
        c.px(fx, fy - 1, R["orange"][5])
        c.px(fx, fy + 1, R["orange"][3])
        c.px(fx, fy, R["yellow"][5])
    return c


def draw_sky_mushroom(c: Canvas, sx: int, y_base: int, h_stem: int, rx_cap: float, ry_cap: float, lean: int = 0) -> None:
    """Translucent 3/4 luminescent sky-blue & cream mushroom."""
    cx = sx + lean
    cy_cap = y_base - h_stem
    # Cream curved stipe
    for y in range(cy_cap + 1, y_base + 1):
        t = (y - (cy_cap + 1)) / max(1, h_stem - 1)
        mx = int(round(cx + (sx - cx) * (t * t)))
        hw = 1 if rx_cap < 5.0 else (2 if t > 0.5 else 1)
        c.hline(mx - hw, mx + hw, y, R["cream"][4])
        c.px(mx - hw, y, R["white"][6])
        c.px(mx + hw, y, R["stone"][2])

    # 3/4 pale-teal glowing gill underside ellipse
    c.ellipse(cx, cy_cap + 1.2, rx_cap * 0.85, max(1.4, ry_cap * 0.42), R["teal"][2])
    c.ellipse(cx, cy_cap + 1.0, rx_cap * 0.72, max(1.0, ry_cap * 0.32), R["teal"][4])

    # Translucent sky-blue domed cap
    for y in range(int(cy_cap - ry_cap - 1), int(cy_cap + 2)):
        for x in range(int(cx - rx_cap - 1), int(cx + rx_cap + 2)):
            dx = (x - cx) / max(0.5, rx_cap)
            dy = (y - cy_cap) / max(0.5, ry_cap)
            if dy > 0.22:
                continue
            dist = math.hypot(dx, dy)
            if dist <= 1.0:
                if dist > 0.84:
                    col = R["blue"][1] if dx + dy > 0.1 else R["glass"][3]
                elif dx + dy < -0.45:
                    col = R["glass"][6]
                elif dx + dy < 0.05:
                    col = R["glass"][5]
                elif dx < 0.35:
                    col = R["blue"][4]
                else:
                    col = R["blue"][2]
                c.px(x, y, col)

    # Glowing cream luminescence spots on cap
    c.px(int(cx - rx_cap * 0.35), int(cy_cap - ry_cap * 0.45), R["white"][6])
    c.px(int(cx + rx_cap * 0.25), int(cy_cap - ry_cap * 0.30), R["white"][5])
    if rx_cap >= 5.0:
        c.px(int(cx), int(cy_cap - ry_cap * 0.65), R["white"][6])


def gen_bot_msh() -> Canvas:
    """si-w03-bot-msh (2x2 = 32x32): Cluster of translucent sky-blue luminescent meadow mushrooms."""
    c = Canvas(2, 2)
    draw_sky_shadow(c, 16, 27, 11, 3.5, seed=41)

    # Mossy cushion base
    c.ellipse(16, 26, 9.5, 2.6, R["foliage"][1])
    c.ellipse(16, 25.5, 8.2, 2.0, R["foliage"][3])

    # Back/side smaller mushrooms -> hero large left-center mushroom -> medium right mushroom -> baby front mushroom
    draw_sky_mushroom(c, 10, 25, 6, 3.8, 2.8, lean=-2)
    draw_sky_mushroom(c, 15, 26, 12, 6.2, 4.6, lean=-1)
    draw_sky_mushroom(c, 22, 26, 9, 4.8, 3.5, lean=2)
    draw_sky_mushroom(c, 18, 27, 4, 3.0, 2.2, lean=0)

    # Tiny glowing spore motes drifting above caps
    for mx, my in [(8, 12), (16, 6), (25, 11), (27, 19)]:
        c.px(mx, my, R["white"][6])
        c.px(mx, my + 1, R["glass"][5])
    return c


def draw_trumpet_lily(c: Canvas, x: int, y: int, face_dir: int = 1) -> None:
    """White-and-gold celestial trumpet sky-lily bloom."""
    # Trumpet bell pointing slightly left (-1) or right (+1)
    pts = [
        (x, y + 3),
        (x + face_dir * 4, y - 1),
        (x + face_dir * 3, y - 3),
        (x - face_dir * 2, y - 2),
        (x - face_dir * 1, y + 2),
    ]
    c.polygon(pts, R["coolwhite"][3])
    # Pure white sunlit upper petals
    c.hline(min(x - 1, x + face_dir * 3), max(x - 1, x + face_dir * 3), y - 2, R["white"][6])
    c.hline(min(x, x + face_dir * 4), max(x, x + face_dir * 4), y - 1, R["white"][5])
    c.px(x - face_dir * 2, y - 3, R["white"][6])
    c.px(x + face_dir * 4, y - 2, R["white"][6])
    # Golden-amber throat & stamen
    c.px(x + face_dir * 2, y - 1, R["orange"][4])
    c.px(x + face_dir * 3, y - 2, R["yellow"][5])
    c.px(x + face_dir * 4, y - 3, R["orange"][5])


def gen_bot_lil() -> Canvas:
    """si-w03-bot-lil (2x2 = 32x32): Tall graceful white-and-gold trumpet sky-lilies."""
    c = Canvas(2, 2)
    draw_sky_shadow(c, 16, 27, 10, 3.2, seed=51)

    # Slender arching green sword blades
    blade_cols = (R["foliage"][1], R["foliage"][4], R["green"][4])
    for x1, y1, arch in [(5, 20, 3.5), (7, 25, 2.0), (26, 20, 3.5), (25, 25, 2.0), (11, 16, 2.5), (21, 17, 2.5)]:
        draw_leaf_blade(c, 16, 27, x1, y1, arch, blade_cols)

    # Tall lily flower stems
    for xt, yt in [(11, 11), (16, 8), (21, 12), (14, 17)]:
        c.line(16, 27, xt, yt, R["green"][4])
        c.line(17, 27, xt + 1, yt, R["foliage"][2])

    # 4 white-and-gold trumpet lily blossoms
    draw_trumpet_lily(c, 11, 10, face_dir=-1)
    draw_trumpet_lily(c, 16, 7, face_dir=1)
    draw_trumpet_lily(c, 21, 11, face_dir=1)
    draw_trumpet_lily(c, 14, 16, face_dir=-1)
    return c


def draw_lantern_pod(c: Canvas, lx: int, ly: int) -> None:
    """Glowing golden-amber lantern-shaped sky-fruit hanging from a stem."""
    c.vline(lx, ly - 3, ly - 2, R["cedar"][3])
    # Calyx cap
    c.hline(lx - 1, lx + 1, ly - 1, R["foliage"][3])
    # Lantern pod body (5x5 ribbed golden lantern)
    for dy in range(0, 5):
        hw = 1 if dy in (0, 4) else 2
        for dx in range(-hw, hw + 1):
            if abs(dx) == 2:
                col = R["orange"][2] if dx > 0 else R["orange"][3]
            elif dx == 0 and dy in (1, 2):
                col = R["white"][6]
            elif dy <= 2:
                col = R["yellow"][5]
            else:
                col = R["orange"][4]
            c.px(lx + dx, ly + dy, col)
    c.px(lx, ly + 5, R["orange"][1])


def gen_bot_ltn() -> Canvas:
    """si-w03-bot-ltn (2x3 = 32x48): Arching vine shrub suspending glowing golden lantern fruits."""
    c = Canvas(2, 3)
    draw_sky_shadow(c, 16, 43, 11, 3.5, seed=61)

    # Arching woody vine canes rising from base and curving left & right like natural lampposts
    canes = [
        [(15, 42), (13, 30), (8, 20), (6, 22)],
        [(16, 42), (16, 24), (13, 12), (9, 14)],
        [(17, 42), (19, 28), (24, 17), (26, 19)],
        [(16, 32), (21, 26), (25, 29)],
    ]
    for pts in canes:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], R["cedar"][4])
            c.line(pts[i][0], pts[i][1] + 1, pts[i + 1][0], pts[i + 1][1] + 1, R["cedar"][1])

    # Clustered vine leaf tufts along the arching canes & base
    leaf_tufts = [(16, 40, 6, 3.5), (12, 27, 4.5, 3.2), (19, 25, 4.5, 3.2), (15, 14, 5.0, 3.5), (9, 19, 3.8, 2.8), (23, 16, 4.0, 2.8)]
    for tx, ty, rx, ry in leaf_tufts:
        c.ellipse(tx, ty, rx, ry, R["foliage"][0])
        c.ellipse(tx - 0.4, ty - 0.4, rx - 0.8, ry - 0.8, R["foliage"][3])
        c.ellipse(tx - 1.0, ty - 0.8, rx * 0.55, ry * 0.55, R["green"][4])
        c.px(int(tx - 1), int(ty - 1), R["green"][5])

    # 5 glowing golden-amber lantern fruits dangling clearly in open air below the arches!
    for lx, ly in [(6, 25), (9, 17), (26, 22), (25, 32), (16, 31)]:
        draw_lantern_pod(c, lx, ly)
    return c


def gen_bot_frn() -> Canvas:
    """si-w03-bot-frn (2x2 = 32x32): Delicate frosted blue-green radiating sky-ferns with dewdrops."""
    c = Canvas(2, 2)
    draw_sky_shadow(c, 16, 25, 12, 4.2, seed=71)

    # 8 radiating pinnate frosted blue-green fern fronds in 3/4 top-down rosette
    angles = [-155, -120, -75, -30, 15, 45, 140, 175]
    for idx, ang_deg in enumerate(angles):
        rad = math.radians(ang_deg)
        flen = 12.0 if abs(math.cos(rad)) > 0.5 else 9.5
        steps = int(flen * 1.5)
        is_lit = math.sin(rad) < 0.2
        for s in range(1, steps + 1):
            t = s / steps
            fx = 16 + math.cos(rad) * flen * t
            fy = 20 + math.sin(rad) * (flen * 0.72) * t + 2.2 * (t * t)
            ix, iy = int(round(fx)), int(round(fy))
            # Pinnate cross-leaflets perpendicular to spine
            if s % 2 == 1 and 0.18 < t < 0.92:
                px_perp = -math.sin(rad)
                py_perp = math.cos(rad) * 0.75
                w_pin = 2 if 0.3 < t < 0.75 else 1
                for k in range(-w_pin, w_pin + 1):
                    lx = int(round(fx + px_perp * k))
                    ly = int(round(fy + py_perp * k))
                    c.px(lx, ly + 1, R["teal"][0])
                    c.px(lx, ly, R["teal"][4] if is_lit else R["moss"][3])
            c.px(ix, iy, R["teal"][5] if is_lit else R["moss"][4])

    # Central unfurling silver-teal fiddlehead spirals
    for fx, fy in [(15, 18), (18, 19)]:
        c.vline(fx, fy - 3, fy + 2, R["teal"][4])
        c.rect(fx - 1, fy - 4, fx + 1, fy - 3, R["moss"][5])
        c.px(fx, fy - 4, R["white"][6])

    # Glistening dewdrop glints (drawn AFTER fronds)
    for dx, dy in [(9, 16), (23, 17), (12, 23), (21, 23), (13, 11)]:
        c.px(dx, dy, R["white"][6])
        c.px(dx + 1, dy, R["glass"][6])
    return c


def gen_bot_spg() -> Canvas:
    """si-w03-bot-spg (2x2 = 32x32): Cupped pink-and-gold sky-bloom releasing glowing pollen motes."""
    c = Canvas(2, 2)
    draw_sky_shadow(c, 16, 26, 11, 3.8, seed=81)

    # Broad emerald calyx leaves cradling the large bloom
    for ang_deg in [15, 55, 125, 165, -20, -160]:
        rad = math.radians(ang_deg)
        lx = int(round(16 + math.cos(rad) * 8.5))
        ly = int(round(22 + math.sin(rad) * 4.5))
        c.ellipse((16 + lx) / 2, (22 + ly) / 2, 3.8, 2.2, R["foliage"][1])
        c.ellipse((16 + lx) / 2, (22 + ly) / 2 - 0.4, 2.8, 1.5, R["foliage"][4])
        c.px(lx, ly, R["green"][5])

    # Large cupped pink lotus/peony sky-bloom (outer back petals, glowing gold heart, front cupped petals)
    pnk = R["pink"]
    # Back petals
    for bx, by in [(11, 16), (16, 14), (21, 16)]:
        c.ellipse(bx, by, 3.6, 3.2, pnk[1])
        c.ellipse(bx, by - 0.4, 2.8, 2.4, pnk[4])
        c.hline(bx - 1, bx + 1, by - 2, pnk[5])

    # Radiant golden-amber glowing pollen bowl inside cup
    c.ellipse(16, 18.5, 4.5, 2.6, R["orange"][3])
    c.ellipse(16, 18.2, 3.2, 1.8, R["orange"][5])
    c.hline(15, 17, 18, R["yellow"][5])
    c.px(16, 18, R["white"][6])

    # Front overlapping cupped pink petals curving around the golden heart
    for fx, fy in [(10, 20), (22, 20), (13, 21), (19, 21), (16, 22)]:
        c.ellipse(fx, fy, 3.2, 2.4, pnk[0])
        c.ellipse(fx, fy - 0.3, 2.5, 1.8, pnk[3])
        c.hline(fx - 1, fx + 1, fy - 1, pnk[5])

    # Rising spiral stream of bright glowing pollen motes drifting into the sky!
    for mx, my, is_gold in [(15, 13, True), (18, 11, False), (13, 9, True), (17, 7, True), (20, 5, False), (14, 4, True)]:
        c.px(mx, my, R["white"][6])
        c.px(mx + 1, my, R["orange"][5] if is_gold else R["glass"][6])
    return c


def draw_hydrangea_head(c: Canvas, cx: int, cy: int, rad: float, is_blue: bool, seed: int) -> None:
    """Multi-floret textured hydrangea flower dome (sky-blue or pastel-pink)."""
    cols = (
        [R["blue"][1], R["blue"][2], R["blue"][4], R["glass"][5], R["glass"][6], R["white"][6]]
        if is_blue
        else [R["pink"][1], R["pink"][2], R["pink"][3], R["pink"][4], R["pink"][5], R["white"][6]]
    )
    r_i = int(math.ceil(rad + 1))
    for dy in range(-r_i, r_i + 1):
        for dx in range(-r_i, r_i + 1):
            ang = math.atan2(dy, dx)
            bump = 0.16 * math.sin(ang * 7.0 + seed)
            dist = math.hypot(dx, dy * 1.15)
            if dist <= rad + bump:
                # 2x2 floret grid texture
                floret = ((dx + 10) % 2 == 0) ^ ((dy + 10) % 2 == 0)
                illum = -(dx * 0.5 + dy * 0.7) / max(1.0, rad)
                if dist > rad - 0.7 + bump:
                    col = cols[0] if dx + dy > 0 else cols[2]
                elif illum > 0.45:
                    col = cols[5] if floret else cols[4]
                elif illum > 0.0:
                    col = cols[4] if floret else cols[3]
                else:
                    col = cols[2] if floret else cols[1]
                c.px(cx + dx, cy + dy, col)


def gen_bot_hyd() -> Canvas:
    """si-w03-bot-hyd (3x2 = 48x32): Rich mound of sky-blue & pastel-pink hydrangea spheres."""
    c = Canvas(3, 2)
    draw_sky_shadow(c, 24, 26, 19, 4.8, seed=91)

    # Broad dark-emerald hydrangea leaves framing the mound
    for lx, ly in [(8, 22), (15, 24), (24, 25), (33, 24), (40, 22), (11, 16), (37, 16), (24, 12)]:
        c.ellipse(lx, ly, 5.2, 3.4, R["foliage"][0])
        c.ellipse(lx, ly - 0.3, 4.3, 2.6, R["foliage"][2])
        c.ellipse(lx - 0.8, ly - 0.6, 2.6, 1.6, R["foliage"][4])

    # 7 plump multi-floret hydrangea flower domes (back -> front)
    heads = [
        (16, 14, 5.2, True, 1),
        (31, 14, 5.2, False, 2),
        (10, 19, 4.8, False, 3),
        (38, 19, 4.8, True, 4),
        (24, 15, 5.6, True, 5),
        (18, 20, 5.0, False, 6),
        (30, 20, 5.0, True, 7),
    ]
    for hx, hy, hr, is_blu, sd in heads:
        draw_hydrangea_head(c, hx, hy, hr, is_blue=is_blu, seed=sd)
    return c


def gen_bot_grs() -> Canvas:
    """si-w03-bot-grs (2x2 = 32x32): Swaying plumes of sunlit silver-cream highland sky-grass."""
    c = Canvas(2, 2)
    draw_sky_shadow(c, 15, 27, 10, 3.2, seed=101)

    # Lush emerald-sage grass tussock blades at base
    mid = R["midori"]
    blade_cols = (mid[1], mid[4], mid[6])
    for x1, y1, arch in [
        (5, 21, 2.5), (7, 25, 1.5), (9, 17, 3.0), (13, 16, 2.0),
        (20, 16, 2.5), (24, 19, 3.0), (26, 24, 2.0),
    ]:
        draw_leaf_blade(c, 14, 27, x1, y1, arch, blade_cols)

    # Swaying stalks + feathery sunlit silver-cream pampas plumes sweeping rightward in the wind!
    plumes = [
        # (x_base, x_mid, y_mid, x_tip, y_tip, bright)
        (11, 10, 16, 15, 8, True),
        (13, 14, 14, 20, 6, True),
        (15, 17, 15, 24, 8, True),
        (16, 20, 18, 27, 13, False),
        (12, 8, 18, 11, 11, True),
        (17, 21, 21, 27, 18, False),
    ]
    for xb, xm, ym, xt, yt, lit in plumes:
        c.line(xb, 26, xm, ym, mid[5] if lit else mid[3])
        # Feathery silver-cream plume along (xm, ym) -> (xt, yt)
        steps = max(3, int(math.hypot(xt - xm, yt - ym) * 1.5))
        for s in range(steps + 1):
            t = s / steps
            px_f = int(round(xm + (xt - xm) * t))
            py_f = int(round(ym + (yt - ym) * t - 1.2 * math.sin(t * math.pi)))
            c.px(px_f, py_f, R["white"][6] if lit else R["cream"][5])
            c.px(px_f, py_f + 1, R["straw"][4] if lit else R["straw"][3])
            if 0.2 < t < 0.85:
                c.px(px_f - 1, py_f - 1, R["yellow"][5] if lit else R["cream"][4])
                c.px(px_f + 1, py_f + 1, R["straw"][2])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w03-bot-dln", 2, 3, "A", gen_bot_dln),
    ("si-w03-bot-flw", 3, 2, "B", gen_bot_flw),
    ("si-w03-bot-cld", 2, 2, "B", gen_bot_cld),
    ("si-w03-bot-msh", 2, 2, "B", gen_bot_msh),
    ("si-w03-bot-lil", 2, 2, "B", gen_bot_lil),
    ("si-w03-bot-ltn", 2, 3, "A", gen_bot_ltn),
    ("si-w03-bot-frn", 2, 2, "B", gen_bot_frn),
    ("si-w03-bot-spg", 2, 2, "B", gen_bot_spg),
    ("si-w03-bot-hyd", 3, 2, "B", gen_bot_hyd),
    ("si-w03-bot-grs", 2, 2, "B", gen_bot_grs),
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
    cell_w = max(280, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI03 Aether Flora & Cloud Wild - Batch si03_b03 Sky Dandelions, Glowing Clover, Mushrooms & Blooms (4x QA)",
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
