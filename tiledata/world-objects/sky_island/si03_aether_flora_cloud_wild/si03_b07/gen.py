#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI03 batch si03_b07.

Slug: si03_aether_flora_cloud_wild / Batch: si03_b07
Title: 천공 계단식 농원·구름 밀밭·황금 과수·풍차 물레방아 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def get_alpha(self, x: int, y: int) -> int:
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        """1px outer contour on transparent neighbors within bounding box."""
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. si-w03-frm-wht (3x2 = 48x32, Class B)
# Dense golden sunlit sky-wheat patch rippling gently beside low stone edging.
# ---------------------------------------------------------------------------
def make_frm_wht() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sn = R["stone"]
    cr = R["cream"]
    sl = R["soil"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    gn = R["green"]

    # Rich terrace soil bed base (x=5..42, y=12..25)
    c.chamfer_rect(5, 13, 42, 25, 2, sl[2])
    c.chamfer_rect(6, 14, 41, 24, 2, sl[1])

    # Dense back-to-front rows of rippling golden sky-wheat stalks & heavy grain heads
    rows_y = [13, 16, 19, 22]
    for r_idx, base_y in enumerate(rows_y):
        for sx in range(6 + (r_idx % 2), 42, 3):
            sway = 1 + ((sx + r_idx) % 2)
            height = 9 + ((sx * 3 + r_idx) % 3)
            top_y = base_y - height
            # Stalk stem (golden-olive near soil, warm gold higher up)
            c.line(sx, base_y, sx + sway, top_y + 3, ch[4] if r_idx == 0 else ch[5])
            if sx % 6 == 0:
                c.px(sx, base_y - 1, gn[3])
            # Plump beaded wheat ear curving right in sky breeze
            ear_x = sx + sway
            c.px(ear_x, top_y + 3, og[3])
            c.px(ear_x, top_y + 2, og[4])
            c.px(ear_x + 1, top_y + 2, og[3])
            c.px(ear_x, top_y + 1, og[5])
            c.px(ear_x + 1, top_y + 1, yl[5])
            c.px(ear_x + 1, top_y, yl[5])
            # Delicate golden awn whisker tip
            if (sx + r_idx) % 3 == 0:
                c.px(ear_x + 2, top_y - 1, yl[4])

    # Low dressed pale-limestone terrace edging curving along front & sides (y=21..28)
    # Left & right side return stones
    c.rect(4, 18, 7, 26, sn[3])
    c.hline(4, 7, 18, cr[5])
    c.rect(40, 18, 43, 26, sn[2])
    c.hline(40, 43, 18, cr[4])
    # Front stone curb blocks (y=22..28) with 2px top plane + 4px dressed stone front face
    c.chamfer_rect(4, 22, 43, 27, 1, sn[2])
    c.hline(5, 42, 22, cr[5])
    c.hline(5, 42, 23, cr[4])
    c.hline(5, 42, 24, sn[4])
    for jx in (11, 19, 28, 36):
        c.vline(jx, 22, 27, sn[1])
        c.px(jx + 1, 24, cr[5])
    # Emerald moss tuft tucked into stone joint
    c.px(19, 26, gn[3])
    c.px(20, 26, gn[4])

    c.outline_silhouette(sn[0])
    c.shadow_under(6, 43, 28, 29, sn[1])
    return c


# ---------------------------------------------------------------------------
# 2. si-w03-frm-tre (3x4 = 48x64, Class A)
# Compact orchard tree with clustered emerald foliage heavy with glowing golden sky-peaches.
# STRICT RULE: Clustered multi-lobed organic foliage (NEVER smooth ovals!).
# ---------------------------------------------------------------------------
def make_frm_tre() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    cd = R["cedar"]
    wd = R["wood"]
    kn = R["kinari"]
    fl = R["foliage"]
    gn = R["green"]
    og = R["orange"]
    yl = R["yellow"]
    pk = R["pink"]
    wh = R["white"]
    sn = R["stone"]

    # Small turf & fallen blossom-petal base pad around roots (y=53..60)
    c.ellipse(24, 57, 12, 3, fl[2])
    c.ellipse(22, 57, 9, 2, gn[3])
    c.px(16, 57, pk[4])
    c.px(30, 58, pk[5])

    # Gnarled pale-bark orchard trunk & flaring roots (y=34..58)
    # Flared roots
    c.thick_line(21, 51, 15, 57, 1, wd[3])
    c.line(20, 51, 15, 56, cd[5])
    c.thick_line(26, 51, 32, 57, 1, wd[2])
    c.line(25, 52, 24, 58, cd[4])
    # Main trunk column (x=20..27, y=35..54)
    c.rect(20, 36, 27, 54, wd[2])
    c.rect(21, 36, 25, 54, cd[4])
    c.vline(21, 37, 53, kn[4])  # sunlit pale sky-bark left highlight
    c.vline(22, 38, 53, cd[5])
    c.vline(24, 40, 52, wd[3])  # bark furrow
    c.vline(27, 37, 53, wd[1])  # right core shadow
    # Forking upper orchard boughs reaching into leaf pockets
    c.thick_line(21, 38, 13, 29, 2, wd[2])
    c.line(20, 37, 13, 28, cd[4])
    c.thick_line(26, 38, 34, 30, 2, wd[1])
    c.thick_line(23, 36, 23, 25, 2, wd[2])

    def draw_leaf_cluster(cx: int, cy: int, lobes: list[tuple[int, int, int, int]], tier: int) -> None:
        """Build an irregular multi-lobed leaf cluster from overlapping scalloped sub-tufts."""
        # Base dark under-foliage shadow mass
        for dx, dy, rx, ry in lobes:
            c.ellipse(cx + dx, cy + dy + 1, rx, ry, fl[1] if tier == 0 else fl[2])
        # Mid-tone emerald body
        for dx, dy, rx, ry in lobes:
            c.ellipse(cx + dx, cy + dy, rx, max(1, ry - 1), fl[3] if tier == 0 else fl[4])
        # Top-left sunlit scalloped leaf puffs (2..3px tufts, never smooth concentric rings)
        for idx_l, (dx, dy, rx, ry) in enumerate(lobes):
            if dy <= 1 and dx <= 2:
                hi_c = gn[4] if tier >= 1 else fl[5]
                c.ellipse(cx + dx - 1, cy + dy - 1, max(1, rx - 1), max(1, ry - 1), hi_c)
                if tier == 2 and idx_l % 2 == 0:
                    c.px(cx + dx - 1, cy + dy - 2, gn[5])
                    c.px(cx + dx, cy + dy - 2, fl[6])

    # 9 distinct multi-lobed foliage clusters arranged with organic asymmetry & deep clefts:
    # Back/lower shadow clusters (tier 0)
    draw_leaf_cluster(12, 29, [(-4, 1, 4, 3), (0, -2, 4, 3), (3, 2, 4, 3), (-2, 3, 3, 2)], 0)
    draw_leaf_cluster(36, 30, [(-3, 1, 4, 3), (1, -2, 4, 3), (4, 1, 3, 3), (0, 3, 4, 2)], 0)
    draw_leaf_cluster(24, 33, [(-5, 0, 4, 3), (0, 1, 5, 3), (5, 0, 4, 3)], 0)

    # Mid-canopy clusters (tier 1) with deep shadow pockets preserved between them
    draw_leaf_cluster(13, 20, [(-5, 1, 4, 3), (-1, -3, 4, 3), (3, -1, 4, 3), (-2, 3, 4, 2)], 1)
    draw_leaf_cluster(34, 21, [(-3, -2, 4, 3), (2, -1, 4, 3), (4, 2, 3, 3), (-1, 3, 4, 2)], 1)
    draw_leaf_cluster(23, 24, [(-4, -1, 4, 3), (1, -2, 5, 3), (4, 2, 4, 2), (-2, 2, 4, 3)], 1)

    # Upper sunlit crown clusters (tier 2) — asymmetric multi-lobed irregular silhouette
    draw_leaf_cluster(18, 12, [(-4, 1, 4, 3), (0, -3, 4, 3), (4, -1, 4, 3), (-1, 2, 4, 2)], 2)
    draw_leaf_cluster(29, 13, [(-3, -2, 4, 3), (2, -2, 4, 3), (4, 1, 3, 3), (0, 2, 4, 2)], 2)
    draw_leaf_cluster(23, 8, [(-3, 0, 4, 3), (1, -2, 4, 3), (4, 1, 3, 2)], 2)

    # Crisp dark leaf-cleft notches separating overlapping bough pockets
    for nx, ny in (
        (17, 25), (18, 26), (29, 26), (30, 25),
        (16, 17), (17, 17), (27, 18), (28, 17),
        (22, 14), (23, 15), (11, 24), (36, 25),
    ):
        c.px(nx, ny, fl[1])
        c.px(nx + 1, ny, fl[2])

    # Individual scalloped outer leaf tips breaking any smooth curve along silhouette
    leaf_spurs = [
        (6, 21, fl[5]), (7, 16, gn[4]), (12, 10, gn[5]), (19, 5, gn[5]),
        (25, 4, gn[5]), (32, 8, fl[5]), (39, 17, fl[4]), (41, 22, fl[4]),
        (7, 30, fl[3]), (41, 31, fl[2]),
    ]
    for lx, ly, lcol in leaf_spurs:
        c.px(lx, ly, lcol)
        c.px(lx + 1, ly, lcol)

    # 8 plump glowing golden sky-peaches nestled inside foliage pockets
    peach_coords = [
        (11, 23), (17, 14), (24, 10), (31, 15),
        (36, 24), (22, 22), (14, 30), (30, 29),
    ]
    for px_c, py_c in peach_coords:
        # Leaf shadow cup above peach
        c.hline(px_c - 1, px_c + 2, py_c - 2, fl[1])
        # 4x4 sculpted peach body with cleft & rosy-gold gradient
        c.rect(px_c - 1, py_c - 1, px_c + 2, py_c + 2, og[4])
        c.px(px_c - 1, py_c - 1, yl[5])
        c.px(px_c, py_c - 1, og[5])
        c.px(px_c + 2, py_c + 1, pk[3])
        c.px(px_c + 1, py_c + 2, og[3])
        c.px(px_c + 2, py_c + 2, og[2])

    # Fallen ripe golden sky-peach on the grass beside root
    c.rect(28, 55, 30, 57, og[4])
    c.px(28, 55, yl[5])

    c.outline_silhouette(fl[0])
    c.shadow_ellipse(26, 58, 14, 4, sn[1])
    # Glowing peach highlights added AFTER outline
    for px_c, py_c in peach_coords:
        c.px(px_c - 1, py_c, wh[6])
        c.px(px_c, py_c, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. si-w03-frm-tre2 (3x3 = 48x48, Class A)
# Wooden garden trellis draped with lush vines bearing clusters of bright azure sky-berries.
# ---------------------------------------------------------------------------
def make_frm_tre2() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    sl = R["soil"]
    fl = R["foliage"]
    gn = R["green"]
    bl = R["blue"]
    gl = R["glass"]
    wh = R["white"]
    sn = R["stone"]

    # 3/4 raised cream-stone & cedar planter base (x=5..42, y=35..44)
    c.chamfer_rect(5, 35, 42, 43, 1, wd[2])
    c.chamfer_rect(6, 35, 41, 39, 1, cr[4])  # 5px visible top rim plane
    c.hline(7, 40, 35, cr[6])
    c.rect(8, 36, 39, 38, sl[1])  # dark soil trough inside top plane
    c.rect(6, 40, 41, 42, cd[3])  # front elevation
    c.hline(6, 41, 40, cd[4])
    c.hline(6, 41, 42, wd[2])

    # Stout left & right cedar trellis posts (x=8..10 and x=37..39, y=8..38)
    for px0 in (8, 37):
        c.rect(px0, 8, px0 + 2, 38, wd[2])
        c.vline(px0, 8, 37, cd[5])
        c.vline(px0 + 1, 8, 37, cd[4])

    # Open wooden lattice grid between posts (x=11..36, y=11..36)
    for lx in range(13, 36, 5):
        c.vline(lx, 11, 36, cd[3])
        c.vline(lx + 1, 11, 36, wd[2])
    for ly in range(13, 35, 5):
        c.hline(11, 36, ly, cd[4])
        c.hline(11, 36, ly + 1, wd[2])

    # 3/4 projecting pergola cross-beam header at top (x=4..43, y=6..11)
    c.rect(4, 6, 43, 10, wd[2])
    c.rect(5, 6, 42, 8, cd[5])  # sunlit 3px top face of beam
    c.hline(5, 42, 6, cr[5])
    c.hline(4, 43, 9, cd[3])
    # Projecting rafter tails across front of beam
    for rx in range(7, 42, 6):
        c.rect(rx, 8, rx + 2, 11, cd[4])
        c.px(rx, 8, cr[6])

    # Lush multi-lobed emerald berry vines weaving up and across trellis
    vine_clusters = [
        (12, 33, 4, 3), (15, 26, 4, 3), (13, 18, 4, 3), (18, 12, 5, 3),
        (25, 14, 5, 3), (32, 12, 4, 3), (34, 20, 4, 3), (28, 23, 5, 3),
        (21, 28, 4, 3), (33, 32, 4, 3),
    ]
    for vx, vy, rx, ry in vine_clusters:
        c.ellipse(vx, vy + 1, rx, ry, fl[1])
        c.ellipse(vx, vy, rx, max(1, ry - 1), fl[4])
        c.ellipse(vx - 1, vy - 1, max(1, rx - 1), 1, gn[4])
        c.px(vx - 1, vy - 2, gn[5])

    # 7 hanging clusters of glowing azure sky-berries
    berry_bunches = [
        (14, 20), (20, 15), (27, 17), (33, 15),
        (17, 29), (25, 26), (33, 25),
    ]
    for bx, by in berry_bunches:
        # Grape-like triangular cluster of sky-berries
        for dx, dy, bc in (
            (-1, 0, bl[4]), (1, 0, bl[3]), (0, 0, gl[5]),
            (-1, 1, bl[3]), (0, 1, bl[4]), (1, 1, bl[2]),
            (0, 2, bl[3]), (0, 3, bl[2]),
        ):
            c.px(bx + dx, by + dy, bc)

    c.outline_silhouette(wd[0])
    c.shadow_under(6, 43, 44, 45, sn[1])
    # Bright cyan/white berry gleams added AFTER outline
    for bx, by in berry_bunches:
        c.px(bx - 1, by, gl[6])
        c.px(bx, by + 1, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. si-w03-frm-box (3x2 = 48x32, Class B)
# Raised cream-wood planter bed neatly rows of crisp sky-lettuce and pale carrots.
# ---------------------------------------------------------------------------
def make_frm_box() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    kn = R["kinari"]
    sn = R["stone"]
    sl = R["soil"]
    fl = R["foliage"]
    gn = R["green"]
    og = R["orange"]
    yl = R["yellow"]

    # 3/4 rectangular raised cream-wood planter box (x=4..43, y=7..27)
    # Outer top frame (y=7..20)
    c.chamfer_rect(4, 7, 43, 27, 1, sn[2])
    c.rect(5, 7, 42, 19, cr[5])
    c.hline(5, 42, 7, cr[6])
    c.vline(5, 7, 19, cr[6])
    # Inner dark-earth soil bed (x=7..40, y=9..18 -> 10px visible 3/4 top plane!)
    c.rect(7, 9, 40, 18, sl[1])
    for fy in (11, 15):
        c.hline(8, 39, fy, sl[2])
    # Front cream-wood plank elevation wall (y=20..27)
    c.rect(5, 20, 42, 26, cr[3])
    c.hline(5, 42, 19, cr[6])  # crisp front rim highlight
    c.hline(5, 42, 20, sn[3])  # under-lip shadow
    c.hline(5, 42, 23, kn[2])  # horizontal plank seam
    for vx in (14, 24, 33):
        c.vline(vx, 21, 26, kn[2])
        c.vline(vx + 1, 21, 26, cr[4])
    # Brass corner brackets on front corners (x=5..7 and x=40..42)
    for cx_b in (5, 40):
        c.rect(cx_b, 19, cx_b + 2, 27, og[3])
        c.vline(cx_b + 1, 19, 26, og[4])
        c.px(cx_b + 1, 19, yl[5])

    # Left half: 6 ruffled emerald sky-lettuce rosettes in 2 neat rows
    for row_y in (11, 16):
        for lx in (11, 17, 23):
            c.ellipse(lx, row_y, 2.5, 2.0, fl[3])
            c.px(lx - 1, row_y - 1, gn[4])
            c.px(lx, row_y - 1, gn[5])
            c.px(lx + 1, row_y, fl[5])
            c.px(lx, row_y, fl[6])

    # Right half: 2 neat rows of pale-golden sky-carrots with feathery green frond tops
    for row_y in (11, 16):
        for cx_c in (29, 34, 38):
            # Peeking orange-gold carrot crown in soil
            c.rect(cx_c - 1, row_y, cx_c + 1, row_y + 1, og[4])
            c.px(cx_c, row_y, yl[5])
            # Feathery green carrot leaves sprouting upward
            c.px(cx_c, row_y - 1, fl[4])
            c.px(cx_c - 1, row_y - 2, gn[5])
            c.px(cx_c + 1, row_y - 2, fl[5])
            c.px(cx_c, row_y - 3, gn[4])

    c.outline_silhouette(sn[0])
    c.shadow_under(6, 43, 28, 29, sn[1])
    return c


# ---------------------------------------------------------------------------
# 5. si-w03-frm-scr (2x3 = 32x48, Class A)
# Cheerful straw-stuffed sky-farm scarecrow wearing a blue scarf and feathered sunhat.
# ---------------------------------------------------------------------------
def make_frm_scr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    wd = R["wood"]
    st = R["straw"]
    kn = R["kinari"]
    bl = R["blue"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    wh = R["white"]
    fl = R["foliage"]
    gn = R["green"]
    sn = R["stone"]

    # Turf & stone anchor mound at foot of stake (x=9..22, y=40..45)
    c.ellipse(15.5, 42.5, 6.5, 2.5, fl[3])
    c.ellipse(14.5, 42, 4.5, 1.8, gn[4])
    c.rect(11, 41, 13, 43, sn[4])

    # Vertical cedar stake post (x=14..17, y=28..42)
    c.rect(14, 28, 17, 42, wd[2])
    c.vline(14, 28, 41, cd[5])
    c.vline(15, 28, 41, cd[4])

    # Horizontal crossbar pole & straw tufts bursting from cuffs (x=3..28, y=19..22)
    c.hline(3, 28, 19, cd[5])
    c.hline(3, 28, 20, wd[3])
    # Golden straw tufts poking out left & right sleeves
    for sx, dir_x in ((5, -1), (26, 1)):
        c.px(sx + dir_x, 18, yl[5])
        c.px(sx + 2 * dir_x, 19, og[4])
        c.px(sx + dir_x, 21, yl[4])
        c.px(sx + 2 * dir_x, 22, og[5])

    # Patched cream-linen sky-farmer tunic & sleeves (y=17..31)
    c.rect(6, 18, 25, 22, kn[3])
    c.hline(6, 25, 18, kn[5])
    c.rect(11, 18, 20, 30, kn[4])
    c.vline(11, 18, 29, kn[5])
    c.vline(20, 19, 29, kn[2])
    # Pastel-blue patch on tunic & hemp rope waist belt
    c.rect(16, 23, 18, 25, bl[4])
    c.hline(11, 20, 26, og[3])
    c.px(15, 26, yl[5])
    # Straw fringe sticking out below tunic hem (y=30..32)
    for hx in range(11, 21, 2):
        c.px(hx, 31, yl[5])
        c.px(hx + 1, 31, og[4])

    # Fluttering azure-blue neck scarf streaming in sky wind (y=16..22)
    c.hline(12, 19, 17, bl[4])
    c.hline(13, 18, 18, bl[5])
    # Streaming scarf tails to the right
    c.line(19, 17, 25, 15, bl[5])
    c.line(19, 18, 26, 17, bl[4])
    c.line(18, 19, 23, 20, bl[3])

    # Cheerful round burlap sack head (x=12..19, y=10..16)
    c.ellipse(15.5, 13, 4, 3.5, st[4])
    c.ellipse(14.5, 12.5, 2.5, 2.5, st[5])
    # Stitched eyes & friendly smile
    c.px(14, 13, wd[0])
    c.px(17, 13, wd[0])
    c.hline(14, 17, 15, wd[1])

    # Wide-brimmed golden straw sunhat (x=6..25, y=4..11)
    c.ellipse(15.5, 9.5, 9.5, 2.2, ch[5])
    c.ellipse(15.5, 9.0, 8.5, 1.8, yl[4])
    # Hat crown dome
    c.chamfer_rect(11, 5, 20, 9, 2, ch[6])
    c.chamfer_rect(11, 5, 18, 8, 2, yl[5])
    # Azure hatband
    c.hline(11, 20, 8, bl[4])
    # Sweeping white & gold griffin feather tucked into hatband (x=19..25, y=2..7)
    c.line(19, 7, 24, 2, wh[6])
    c.line(20, 7, 25, 3, yl[5])
    c.px(25, 2, og[5])

    c.outline_silhouette(wd[0])
    c.shadow_ellipse(17, 44, 8, 3, sn[1])
    return c


# ---------------------------------------------------------------------------
# 6. si-w03-frm-hay (3x2 = 48x32, Class B)
# Sunlit golden straw bales leaning against a wooden pitchfork and harvest basket.
# ---------------------------------------------------------------------------
def make_frm_hay() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    yl = R["yellow"]
    og = R["orange"]
    ch = R["cha"]
    st = R["straw"]
    cd = R["cedar"]
    wd = R["wood"]
    sl = R["steel"]
    rd = R["red"]
    sn = R["stone"]

    # Back-left larger golden straw bale (x=4..23, y=9..24) — Class A/B 3/4 rectangular bale!
    c.chamfer_rect(4, 9, 23, 24, 1, ch[4])
    c.rect(5, 9, 22, 15, yl[4])  # 7px sunlit 3/4 top face
    c.hline(5, 22, 9, yl[5])
    c.rect(5, 16, 22, 23, og[3])  # front elevation face
    c.hline(5, 22, 15, yl[5])  # 1px crisp front edge
    for tx in range(6, 22, 3):
        c.px(tx, 12, og[4])
        c.vline(tx, 17, 22, ch[5])
    # Twin binding cords around back bale
    for bx in (9, 18):
        c.vline(bx, 9, 23, st[2])
        c.px(bx, 9, st[4])

    # Front-center staggered golden straw bale (x=12..29, y=14..27)
    c.chamfer_rect(12, 14, 29, 27, 1, ch[3])
    c.rect(13, 14, 28, 19, yl[4])  # 6px sunlit top face
    c.hline(13, 28, 14, yl[5])
    c.rect(13, 20, 28, 26, og[4])
    c.hline(13, 28, 19, yl[5])
    for tx in range(14, 28, 3):
        c.px(tx, 16, og[5])
        c.vline(tx, 21, 26, ch[4])
    for bx in (16, 25):
        c.vline(bx, 14, 26, st[2])
        c.px(bx, 14, st[4])

    # Woven harvest basket at front-right (x=31..43, y=17..27)
    c.ellipse(37, 23, 6, 4, ch[3])
    c.rect(32, 19, 42, 25, ch[5])
    for wy in (20, 22, 24):
        for wx in range(32 + (wy % 2), 43, 2):
            c.px(wx, wy, st[4])
    c.ellipse(37, 19, 6, 2.5, ch[6])
    # Golden grain & ruby sky-apples heaped in basket
    c.ellipse(37, 18, 4.5, 2, yl[5])
    c.rect(35, 17, 36, 18, rd[4])
    c.px(35, 17, rd[5])
    c.rect(38, 17, 39, 18, og[5])

    # Leaning wooden-handled steel pitchfork resting against bale (x=25..33, y=3..27)
    c.line(26, 27, 31, 9, wd[2])
    c.line(25, 27, 30, 9, cd[5])
    # Forged steel fork crossbar & 3 gleaming upward tines
    c.hline(29, 33, 9, sl[4])
    for tx_off in (-2, 0, 2):
        c.line(31 + tx_off, 9, 32 + tx_off, 4, sl[5])
        c.px(32 + tx_off, 3, sl[6])

    c.outline_silhouette(wd[0])
    c.shadow_under(6, 43, 28, 29, sn[1])
    return c


# ---------------------------------------------------------------------------
# 7. si-w03-frm-ghs (3x2 = 48x32, Class B)
# Miniature brass-framed glass cold-frame greenhouse sheltering exotic glowing sky-herbs.
# ---------------------------------------------------------------------------
def make_frm_ghs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    sn = R["stone"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    fl = R["foliage"]
    tl = R["teal"]
    pk = R["pink"]
    wh = R["white"]
    sl = R["soil"]

    # Low dressed white-marble cold-frame base wall (x=4..43, y=19..27)
    c.rect(4, 19, 43, 27, sn[3])
    c.rect(5, 20, 42, 26, cr[4])
    c.hline(5, 42, 20, cr[6])
    c.hline(5, 42, 26, sn[3])
    for jx in (14, 24, 34):
        c.vline(jx, 21, 26, sn[2])

    # Interior dark soil & exotic glowing sky-herbs visible inside glass box (x=6..41, y=8..19)
    c.rect(6, 8, 41, 19, gl[2])
    c.rect(6, 16, 41, 19, sl[1])
    # Exotic glowing turquoise & pastel-pink sky-herbs inside
    herbs = [
        (10, 15, fl[5], tl[5]),
        (15, 14, fl[4], pk[5]),
        (21, 15, fl[5], tl[5]),
        (28, 14, fl[5], yl[5]),
        (34, 15, fl[4], tl[5]),
        (38, 15, fl[5], pk[4]),
    ]
    for hx, hy, leaf_c, bloom_c in herbs:
        c.ellipse(hx, hy + 1, 2, 1.5, leaf_c)
        c.px(hx - 1, hy, fl[3])
        c.px(hx, hy - 1, bloom_c)
        c.px(hx + 1, hy, bloom_c)

    # Sloped 3/4 translucent-style cyan glass panes (top slope y=7..18)
    for py in range(8, 19):
        for px_i in range(6, 42):
            # Subtle diagonal glass sheen tint while letting herbs peek through
            if (px_i + py) % 7 == 0:
                c.px(px_i, py, gl[5])
            elif (px_i + py) % 7 == 1:
                c.px(px_i, py, gl[6])

    # Ornate golden-brass cold-frame mullions & ridge bar (x=4..43, y=6..20)
    # Top ridge beam (y=6..7) & front eave bar (y=18..19)
    c.hline(5, 42, 6, yl[5])
    c.hline(5, 42, 7, og[4])
    c.hline(4, 43, 18, yl[4])
    c.hline(4, 43, 19, og[3])
    # Vertical brass sash mullions dividing 4 glass bays
    for mx in (5, 14, 24, 33, 42):
        c.vline(mx, 6, 19, og[4])
        if mx < 42:
            c.vline(mx + 1, 7, 18, og[2])
    # Propped-open hinged brass vent window on bay 3 (x=24..33, lifted 2px at front!)
    c.rect(25, 14, 32, 17, gl[1])
    c.px(28, 15, tl[5])
    c.px(29, 14, wh[6])
    c.frame(24, 5, 33, 15, yl[5])
    c.vline(32, 15, 18, og[4])  # brass prop stay rod

    c.outline_silhouette(sn[0])
    c.shadow_under(6, 43, 28, 29, sn[1])
    # Crisp white specular glass highlights AFTER outline
    for gx, gy in ((9, 10), (10, 9), (18, 11), (19, 10), (27, 8), (37, 11)):
        c.px(gx, gy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. si-w03-frm-bkt (2x2 = 32x32, Class B)
# Pair of woven harvest baskets overflowing with golden cloud-peaches and sky-apples.
# ---------------------------------------------------------------------------
def make_frm_bkt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    st = R["straw"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    pk = R["pink"]
    fl = R["foliage"]
    wh = R["white"]
    sn = R["stone"]

    def draw_fruit_basket(cx: int, cy: int, rx: int, h_wall: int, is_peach_main: bool) -> None:
        # Wicker cylinder/tapered body
        for dy in range(0, h_wall + 1):
            w_cur = rx - (dy // 4)
            c.hline(cx - w_cur, cx + w_cur, cy + dy, ch[3] if dy == h_wall else ch[4])
            for wx in range(cx - w_cur, cx + w_cur + 1):
                if (wx + dy) % 2 == 0 and wx < cx + w_cur - 1:
                    c.px(wx, cy + dy, st[4] if wx <= cx else ch[5])
        # Rolled wicker rim hoop (3/4 ellipse)
        c.ellipse(cx, cy, rx + 1, 3, ch[3])
        c.ellipse(cx, cy, rx, 2, st[4])
        # Heaped golden cloud-peaches & crimson sky-apples inside rim
        fruits = [
            (-rx + 3, -1, True),
            (0, -2, is_peach_main),
            (rx - 3, -1, not is_peach_main),
            (-rx // 2, 0, not is_peach_main),
            (rx // 2, 0, True),
        ]
        for fdx, fdy, is_peach in fruits:
            fx, fy = cx + fdx, cy + fdy
            if is_peach:
                c.ellipse(fx, fy, 2.2, 2.0, og[4])
                c.px(fx - 1, fy - 1, yl[5])
                c.px(fx + 1, fy, pk[4])
            else:
                c.ellipse(fx, fy, 2.2, 2.0, rd[3])
                c.px(fx - 1, fy - 1, rd[5])
                c.px(fx, fy - 2, fl[5])
        # Front basket rim lip overlapping lower edge of fruit heap
        c.hline(cx - rx + 1, cx + rx - 1, cy + 2, st[4])
        c.hline(cx - rx + 2, cx + rx - 2, cy + 3, ch[3])

    # Larger back-left basket (golden peaches dominant)
    draw_fruit_basket(11, 13, 7, 8, True)
    # Slightly smaller front-right basket (sky-apples & peaches)
    draw_fruit_basket(21, 17, 6, 7, False)
    # Extra spilled golden peach resting in front between baskets
    c.ellipse(13, 24, 2, 2, og[4])
    c.px(12, 23, yl[5])
    c.px(14, 23, fl[5])

    c.outline_silhouette(wd[0])
    c.shadow_ellipse(17, 26, 12, 3, sn[1])
    c.px(10, 10, wh[6])
    c.px(20, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. si-w03-frm-bee (2x2 = 32x32, Class B)
# Tiered cream-and-azure wooden sky-apiary hive surrounded by tiny blooming clover.
# ---------------------------------------------------------------------------
def make_frm_bee() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    bl = R["blue"]
    cw = R["coolwhite"]
    wh = R["white"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fl = R["foliage"]
    gn = R["green"]
    og = R["orange"]
    yl = R["yellow"]
    pk = R["pink"]
    sn = R["stone"]

    # Lush blooming clover turf base (x=3..28, y=22..28)
    c.ellipse(16, 25, 12, 3.5, fl[3])
    c.ellipse(14, 25, 9, 2.5, gn[3])
    # Tiny clover blossoms around hive legs
    for fx, fy, fc in ((6, 25, wh[6]), (9, 27, pk[5]), (23, 26, wh[6]), (26, 24, bl[5])):
        c.px(fx, fy, fc)
        c.px(fx - 1, fy, gn[5])

    # Stout 4-legged cedar hive bench (x=8..23, y=21..26)
    c.rect(8, 21, 23, 23, cd[4])
    c.rect(8, 22, 10, 26, wd[2])
    c.vline(8, 22, 25, cd[5])
    c.rect(21, 22, 23, 26, wd[2])
    # Projecting front landing board for sky-bees (x=10..21, y=21..22)
    c.hline(10, 21, 21, cr[6])
    c.hline(10, 21, 22, cr[3])

    # Lower hive box (cream wood, x=8..23, y=15..21)
    c.rect(8, 15, 23, 20, cr[4])
    c.rect(9, 15, 16, 20, cr[5])
    c.vline(8, 15, 20, wh[6])
    # Dark slot entrance at bottom center
    c.hline(13, 18, 20, dw[0])

    # Upper super hive box (pastel azure wood, x=8..23, y=10..15)
    c.rect(8, 10, 23, 14, bl[4])
    c.rect(9, 10, 16, 14, bl[5])
    c.hline(8, 23, 15, sn[3])  # tier overhang shadow
    c.hline(13, 18, 12, bl[2])  # recessed handhold grip

    # 3/4 pitched cream-and-azure gable roof (x=6..25, y=4..10)
    for ry in range(4, 10):
        spread = 4 + (ry - 4)
        rx0 = max(6, 15 - spread)
        rx1 = min(25, 16 + spread)
        c.hline(rx0, 15, ry, cw[5])
        c.hline(16, rx1, ry, bl[4])
    c.hline(6, 25, 9, bl[3])
    c.hline(6, 15, 9, wh[6])

    c.outline_silhouette(sn[0])
    c.shadow_ellipse(17, 27, 11, 2.5, fl[1])
    # Two tiny golden sky-bees hovering/landing AFTER outline
    c.px(12, 21, yl[5])
    c.px(13, 21, og[4])
    c.px(25, 13, yl[5])
    c.px(25, 12, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. si-w03-frm-whl (3x3 = 48x48, Class A)
# Charming cedar-and-brass waterwheel churning sparkling cyan sky-stream foam.
# ---------------------------------------------------------------------------
def make_frm_whl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    sn = R["stone"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]

    # Dressed pale-limestone mill raceway & stream basin base (x=4..43, y=31..44)
    c.chamfer_rect(4, 31, 43, 43, 1, sn[2])
    c.rect(5, 31, 42, 35, cr[4])  # back stone wall coping top plane
    c.hline(5, 42, 31, cr[6])
    # Sparkling cyan sky-stream flowing left-to-right through stone channel (y=35..41)
    c.rect(5, 35, 42, 41, gl[4])
    c.hline(5, 42, 36, tl[4])
    c.hline(5, 42, 38, gl[5])
    # Front low stone curb wall (y=41..43)
    c.hline(5, 42, 41, cr[5])
    c.hline(5, 42, 42, sn[3])
    for jx in (13, 24, 35):
        c.vline(jx, 41, 43, sn[1])

    # Elevated wooden aqueduct flume on left pouring water onto top of wheel (x=3..22, y=7..14)
    # Support timber trestle legs
    c.rect(6, 13, 8, 33, wd[2])
    c.vline(6, 13, 32, cd[5])
    # 3/4 flume trough with cyan water visible inside top plane!
    c.rect(3, 7, 22, 13, wd[2])
    c.rect(4, 7, 21, 9, gl[5])  # glowing cyan water channel on top plane
    c.hline(4, 21, 7, cr[5])  # back wooden rim
    c.hline(4, 21, 10, cd[5])  # front rim top edge
    c.rect(4, 11, 21, 12, cd[3])

    # Back 3/4 thickness ring of waterwheel (offset +3px right for true 3/4 drum depth!)
    cx_w, cy_w, r_out, r_in = 26, 23, 12, 9
    for ang_i in range(72):
        rad = 2.0 * math.pi * ang_i / 72
        for rr in range(r_in, r_out + 1):
            bx = int(round(cx_w + 3 + rr * math.cos(rad)))
            by = int(round(cy_w + rr * math.sin(rad)))
            c.px(bx, by, wd[2])
    # Horizontal paddle blades connecting front and back wheel rims
    for p_deg in range(0, 360, 45):
        prad = math.radians(p_deg)
        px0 = int(round(cx_w + 10.5 * math.cos(prad)))
        py0 = int(round(cy_w + 10.5 * math.sin(prad)))
        c.hline(px0, px0 + 3, py0, cd[4] if py0 < cy_w else wd[3])

    # Front sculpted cedar wheel rim & 8 radial spokes
    for s_deg in range(0, 360, 45):
        srad = math.radians(s_deg)
        sx1 = int(round(cx_w + r_in * math.cos(srad)))
        sy1 = int(round(cy_w + r_in * math.sin(srad)))
        c.line(cx_w, cy_w, sx1, sy1, cd[4])
    for ang_i in range(96):
        rad = 2.0 * math.pi * ang_i / 96
        for rr in range(r_in, r_out + 1):
            fx = int(round(cx_w + rr * math.cos(rad)))
            fy = int(round(cy_w + rr * math.sin(rad)))
            col_w = cd[5] if (fx <= cx_w and fy <= cy_w) else (cd[3] if fy <= cy_w + 4 else wd[3])
            c.px(fx, fy, col_w)
    # Brass rivets around wheel rim & central golden-brass axle hub
    for b_deg in range(0, 360, 45):
        brad = math.radians(b_deg)
        rx_b = int(round(cx_w + 10.5 * math.cos(brad)))
        ry_b = int(round(cy_w + 10.5 * math.sin(brad)))
        c.px(rx_b, ry_b, og[5])
    c.ellipse(cx_w, cy_w, 3, 3, og[3])
    c.ellipse(cx_w, cy_w, 2, 2, og[5])
    c.px(cx_w - 1, cy_w - 1, yl[5])
    # Timber A-frame axle bearing post in front of wheel hub (y=23..35)
    c.line(25, 25, 22, 34, wd[3])
    c.line(27, 25, 30, 34, wd[2])

    # Cascading cyan water pouring from aqueduct chute over left side of wheel into frothy foam!
    c.rect(19, 9, 22, 13, gl[6])
    c.vline(17, 13, 24, gl[5])
    c.vline(16, 15, 28, tl[5])
    c.vline(15, 20, 35, gl[6])
    # Churning white & cyan foam splash at bottom of wheel (x=15..34, y=34..39)
    for fx, fy, fr in ((17, 36, 3), (22, 37, 3), (28, 37, 3), (33, 36, 2)):
        c.ellipse(fx, fy, fr, 1.5, gl[6])
        c.px(fx, fy, wh[6])
        c.px(fx - 1, fy, wh[5])

    c.outline_silhouette(sn[0])
    c.shadow_under(6, 43, 44, 45, sn[1])
    # Sparkling water droplet gleams AFTER outline
    for sx, sy in ((20, 10), (16, 18), (14, 27), (19, 36), (29, 36), (37, 38)):
        c.px(sx, sy, wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w03-frm-wht", 3, 2, "B", make_frm_wht),
    ("si-w03-frm-tre", 3, 4, "A", make_frm_tre),
    ("si-w03-frm-tre2", 3, 3, "A", make_frm_tre2),
    ("si-w03-frm-box", 3, 2, "B", make_frm_box),
    ("si-w03-frm-scr", 2, 3, "A", make_frm_scr),
    ("si-w03-frm-hay", 3, 2, "B", make_frm_hay),
    ("si-w03-frm-ghs", 3, 2, "B", make_frm_ghs),
    ("si-w03-frm-bkt", 2, 2, "B", make_frm_bkt),
    ("si-w03-frm-bee", 2, 2, "B", make_frm_bee),
    ("si-w03-frm-whl", 3, 3, "A", make_frm_whl),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 376
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI03 Sky Island Aether Flora & Wild - Batch si03_b07 Terraced Farms & Orchard (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 35, 48, 255),
            outline=(64, 82, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 70, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 66, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 90, 112, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 90, 112, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 128, 156, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 62, 255), outline=(110, 136, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 184, 206, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("si03_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
