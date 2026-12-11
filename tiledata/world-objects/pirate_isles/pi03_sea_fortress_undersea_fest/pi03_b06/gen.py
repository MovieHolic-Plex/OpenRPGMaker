#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI03 batch pi03_b06.

Slug: pi03_sea_fortress_undersea_fest / Batch: pi03_b06
Title: 부두 야생동물 조형·거대 크라켄 촉수·해적 보물함 변형 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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
# 1. pi-w03-sea-krk (3x4 = 48x64, formClass C)
# Massive curling crimson-and-violet kraken sea-monster tentacle studded with pale suction cups rising menacingly.
# ---------------------------------------------------------------------------
def make_sea_krk() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"][0]
    rd = R["red"]
    pk = R["pink"]
    cr = R["cream"]
    tl = R["teal"]
    wh = R["white"]
    wd = R["wood"]
    cd = R["cedar"]

    # Churning turquoise ocean vortex & shattered dock planks around base (y=48..60)
    c.ellipse(24, 54, 17.5, 5.2, tl[1])
    c.ellipse(24, 54, 15.0, 4.2, tl[3])
    c.ellipse(24, 53.5, 11.5, 3.0, tl[4])
    # Shattered pier timber splinters thrust outward left & right
    c.poly([(6, 51), (13, 48), (14, 51), (7, 54)], wd[3])
    c.line(6, 51, 13, 48, cd[5])
    c.poly([(34, 49), (42, 52), (41, 55), (33, 52)], wd[2])
    c.line(34, 49, 41, 52, cd[4])

    # Colossal S-curving Kraken Tentacle spine from base (y=54) to curled whip tip (y=5..13)
    # Spine sampled across 46 steps
    steps = 52
    spine: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps  # 0.0 at base -> 1.0 at curled tip
        if t <= 0.80:
            u = t / 0.80
            cy = 53.0 - u * 47.0
            cx = 23.0 - 7.5 * math.sin(u * math.pi * 1.35) + 3.0 * u
            rad = 9.0 * (1.0 - 0.72 * (u ** 0.9))
        else:
            # Tight menacing hook curl at tip (t in 0.80..1.0)
            v = (t - 0.80) / 0.20
            ang = -math.pi * 0.55 + v * math.pi * 1.25
            cx = 30.5 + 5.0 * math.cos(ang)
            cy = 10.5 + 4.5 * math.sin(ang)
            rad = max(1.1, 2.5 * (1.0 - 0.6 * v))
        spine.append((cx, cy, rad))

    # Paint muscular crimson-and-violet dorsal cylinder
    for cx, cy, rad in spine:
        r_int = int(math.ceil(rad)) + 1
        for dy in range(-r_int, r_int + 1):
            for dx in range(-r_int, r_int + 1):
                dist = math.hypot(dx, dy)
                if dist <= rad:
                    px_x, px_y = int(round(cx + dx)), int(round(cy + dy))
                    # Top-left lighting + pale pink ventral underside on right/front
                    nx = dx / max(rad, 0.5)
                    ny = dy / max(rad, 0.5)
                    if nx > 0.25:
                        # Ventral suction-cup muscle band on right-front edge
                        col = pk[4] if ny < 0.2 else pk[2]
                    elif nx < -0.42 and ny < 0.25:
                        col = rd[4]
                    elif nx < 0.0:
                        col = rd[3]
                    elif ny > 0.45:
                        col = rd[0]  # Deep violet-crimson shadow
                    else:
                        col = rd[2]
                    c.px(px_x, px_y, col)

    # Dorsal mottled violet-crimson kraken skin bands
    for idx in range(4, len(spine) - 10, 5):
        cx, cy, rad = spine[idx]
        c.px_if_opaque(int(round(cx - rad * 0.4)), int(round(cy)), rd[1])
        c.px_if_opaque(int(round(cx - rad * 0.6)), int(round(cy - 1)), rd[5])

    # Double staggered row of raised pale cream suction cups along ventral curve
    sucker_indices = [4, 8, 12, 16, 20, 24, 28, 32, 36, 40]
    for k, idx in enumerate(sucker_indices):
        cx, cy, rad = spine[idx]
        off_x = int(round(cx + rad * (0.55 if k % 2 == 0 else 0.28)))
        off_y = int(round(cy))
        if rad >= 4.2:
            c.rect(off_x - 1, off_y - 1, off_x + 1, off_y + 1, cr[5])
            c.px(off_x, off_y, rd[1])
            c.px(off_x - 1, off_y - 1, wh[6])
        else:
            c.rect(off_x, off_y, off_x + 1, off_y + 1, cr[5])
            c.px(off_x, off_y, pk[1])

    # Frothy white seafoam cresting over front base of tentacle (y=50..58)
    for fx, fy, fr in ((12, 54, 2.5), (17, 56, 3.0), (23, 57, 3.5), (29, 56, 3.0), (35, 54, 2.5)):
        c.ellipse(fx, fy, fr, 1.6, wh[5])
        c.px(int(fx), int(fy - 1), wh[6])

    c.outline_silhouette(ink)

    # Post-outline wet ocean slime & spray glints
    for idx in (10, 18, 26, 34):
        cx, cy, rad = spine[idx]
        c.px_if_opaque(int(round(cx - rad * 0.55)), int(round(cy)), pk[5])
    c.px_if_opaque(8, 49, wh[6])
    c.px_if_opaque(38, 50, tl[5])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w03-sea-jaw (4x3 = 64x48, formClass C)
# Colossal sun-bleached whalebone ribcage archway curving dramatically over pirate cove sand.
# ---------------------------------------------------------------------------
def make_sea_jaw() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    cr = R["cream"]
    kn = R["kinari"]
    yl = R["yellow"]
    st = R["straw"]
    wh = R["white"]
    rd = R["red"]

    # Left & Right cove sand mounds anchoring the colossal ribs (leaving clear walkable center x=20..43)
    for mx, rx in ((12, 8.5), (51, 8.5)):
        c.ellipse(mx, 40, rx, 4.2, yl[2])
        c.ellipse(mx, 39.2, rx - 1.2, 3.2, cr[3])
        c.ellipse(mx - 1, 38.5, rx - 3.0, 2.0, cr[4])
    # Tiny coral starfish & drift skull/shell on sand bases
    c.px(8, 40, rd[4])
    c.px(9, 40, rd[3])
    c.px(54, 40, R["orange"][4])

    def draw_rib_pair(x_span_bot: float, x_span_mid: float, y_top: float, y_bot: float, thick: float, shade_bias: int) -> None:
        """Draw a symmetric 3/4 arched pair of giant whalebone ribs."""
        n_pts = 44
        for side in (-1, 1):
            for i in range(n_pts + 1):
                t = i / n_pts  # 0 at dorsal spine -> 1 at sand base
                ang = t * math.pi * 0.58
                rx_curr = x_span_bot + (x_span_mid - x_span_bot) * math.sin(t * math.pi * 0.75)
                px_c = 31.5 + side * (3.0 + rx_curr * math.sin(ang))
                py_c = y_top + (y_bot - y_top) * (1.0 - math.cos(ang * 0.88))
                r_b = thick * (1.05 - 0.35 * abs(t - 0.45))
                ri = int(math.ceil(r_b))
                for dy in range(-ri, ri + 1):
                    for dx in range(-ri, ri + 1):
                        if dx * dx + dy * dy <= r_b * r_b:
                            # Sunlit top-left bleached ivory bone shading
                            if dy < -0.3 * r_b and (dx <= 0.2 * r_b):
                                idx_c = min(6, 5 + shade_bias)
                            elif dx < 0 or dy < 0.2 * r_b:
                                idx_c = max(1, min(6, 4 + shade_bias))
                            else:
                                idx_c = max(1, min(6, 2 + shade_bias))
                            c.px(int(round(px_c + dx)), int(round(py_c + dy)), cr[idx_c])

    # 3 staggered pairs of colossal ribs (rear pair -> middle pair -> bold foreground arch)
    draw_rib_pair(14.0, 17.0, 10.0, 36.0, 1.5, -1)
    draw_rib_pair(18.0, 21.5, 7.0, 38.0, 1.9, 0)
    draw_rib_pair(21.5, 25.5, 4.5, 40.0, 2.3, 1)

    # Massive interlocking dorsal whale vertebrae ridge blocks crowning the arch (x=25..38, y=3..11)
    for vx, vy, vw in ((29, 9, 5), (30, 6, 6), (29, 3, 7)):
        c.ellipse(31.5, vy + 1.5, vw * 0.75, 2.2, kn[2])
        c.ellipse(31.5, vy + 1.0, vw * 0.65, 1.7, cr[5])
        c.px(31, vy, wh[6])
        # Lateral vertebral spinous wings
        c.hline(int(31 - vw), int(32 + vw), vy + 1, cr[4])

    # Weathered bone-crack striations & hanging tattered pirate red pennant on front-left rib
    c.line(10, 23, 12, 24, cr[1])
    c.line(52, 24, 54, 23, cr[1])
    # Hemp rope & crimson tattered pennant hanging inside left arch (x=14..18, y=14..23)
    c.vline(16, 13, 16, st[3])
    c.poly([(15, 16), (18, 16), (17, 22), (15, 20)], rd[3])
    c.vline(15, 16, 20, rd[4])
    # Hanging brass pirate lantern on right inner rib (x=46..48, y=14..20)
    c.vline(47, 13, 16, st[3])
    c.rect(46, 17, 48, 19, yl[3])

    c.shadow_under(4, 20, 43, 44, R["stone"][1])
    c.shadow_under(43, 59, 43, 44, R["stone"][1])
    c.outline_silhouette(ink)

    # Sun-bleached bone crest & lantern glow highlights
    c.px_if_opaque(31, 4, wh[6])
    c.px_if_opaque(18, 9, wh[6])
    c.px_if_opaque(47, 18, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w03-sea-trl (3x2 = 48x32, formClass B)
# Oversized ornate octopus-clasped legendary pirate captain chest brimming with jewels and gold crowns.
# ---------------------------------------------------------------------------
def make_sea_trl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    fl = R["foliage"]
    bl = R["blue"]
    wh = R["white"]

    # Open tilted-back vaulted dark-mahogany & gilded-ribbed lid (x=8..39, y=3..13)
    c.poly([(10, 3), (37, 3), (40, 11), (7, 11)], dw[2])
    c.rect(8, 5, 39, 12, wd[2])
    c.hline(10, 37, 3, yl[4])
    c.hline(9, 38, 4, ch[5])
    # Gilded vertical arch straps on open lid
    for gx in (9, 18, 29, 38):
        c.vline(gx, 4, 12, yl[4])
        c.vline(gx + 1, 4, 12, og[3])
    # Crimson velvet inner lid lining
    c.rect(11, 7, 17, 11, rd[1])
    c.rect(20, 7, 28, 11, rd[1])
    c.rect(31, 7, 37, 11, rd[1])

    # Overflowing pile of legendary pirate gold coins, royal crown, gems & pearls (x=8..39, y=9..17)
    c.ellipse(23.5, 14.5, 15.0, 3.5, og[3])
    c.ellipse(23.5, 14.0, 13.5, 2.8, yl[4])
    for gx in range(10, 38, 2):
        c.px(gx, 13 + (gx % 3), yl[5])
    # Jeweled Golden Royal Crown perched left-of-center inside treasure mound (x=13..20, y=8..13)
    c.rect(13, 11, 20, 13, yl[4])
    c.hline(13, 20, 12, og[3])
    for cx_pt in (13, 16, 20):
        c.vline(cx_pt, 9, 11, yl[5])
    c.px(15, 12, rd[4])   # Crown ruby
    c.px(18, 12, fl[5])   # Crown emerald
    # Giant cut ruby, sapphire & emerald jewels on right side of hoard
    c.rect(26, 11, 28, 13, rd[3])
    c.px(26, 11, rd[5])
    c.rect(31, 12, 33, 14, bl[4])
    c.px(31, 12, bl[5])
    c.rect(22, 13, 24, 14, tl[4])

    # 3/4 Ornate lower chest hull (x=6..41, y=16..27)
    c.hline(6, 41, 16, yl[4])  # Gilded rim lip
    c.rect(7, 17, 40, 27, wd[2])
    # Gilded corner pillars & flared claw feet
    for fx in (6, 39):
        c.rect(fx, 16, fx + 2, 28, ch[5])
        c.vline(fx, 16, 28, yl[4])
    c.hline(8, 39, 27, ch[4])
    # String of white pearls draped over front-right chest edge (x=32..36, y=15..22)
    for px_p, py_p in ((32, 15), (33, 17), (34, 19), (35, 20), (36, 18), (36, 16)):
        c.px(px_p, py_p, wh[5])

    # Centerpiece Sculpted Golden Octopus Clasp & 6 Curling Bronze Tentacles across front (cx=23.5, cy=20)
    # Octopus bulbous mantle head
    c.ellipse(23.5, 19.0, 3.2, 2.8, yl[4])
    c.ellipse(23.0, 18.2, 2.0, 1.8, yl[5])
    # Glowing emerald gem eyes in octopus clasp
    c.px(22, 20, fl[5])
    c.px(25, 20, fl[5])
    # Six curling gilded tentacles gripping outward across chest panels
    tentacles = [
        [(21, 21), (16, 20), (12, 22), (10, 20)],
        [(21, 22), (17, 24), (13, 26), (11, 25)],
        [(22, 22), (20, 26), (18, 27)],
        [(25, 22), (27, 26), (29, 27)],
        [(26, 22), (30, 24), (34, 26), (36, 25)],
        [(26, 21), (31, 20), (35, 22), (37, 20)],
    ]
    for pts in tentacles:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1] + 1, pts[i + 1][0], pts[i + 1][1] + 1, og[2])
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], yl[4])

    c.shadow_under(6, 41, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline dazzling jewel, pearl & golden octopus glints
    c.px_if_opaque(16, 9, wh[6])
    c.px_if_opaque(26, 11, wh[6])
    c.px_if_opaque(31, 12, wh[6])
    c.px_if_opaque(23, 18, wh[6])
    c.px_if_opaque(22, 20, fl[6])
    c.px_if_opaque(25, 20, fl[6])
    c.px_if_opaque(34, 19, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w03-sea-shk (2x3 = 32x48, formClass B)
# Timber harbor weigh-station gallows suspending a huge fierce trophy great-white shark catch by its tail.
# ---------------------------------------------------------------------------
def make_sea_shk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    tl = R["tile"]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    rd = R["red"]
    sw = R["straw"]

    # Heavy timber dock base plinth (x=3..26, y=41..44)
    c.poly([(5, 41), (25, 41), (26, 43), (3, 43)], cd[3])
    c.rect(3, 43, 26, 44, wd[2])
    c.hline(5, 25, 41, cd[4])

    # Tall weathered oak gallows upright post on left + top cantilever arm (x=5..25, y=3..43)
    c.rect(5, 3, 8, 43, wd[3])
    c.vline(5, 3, 43, cd[4])
    c.vline(8, 3, 43, dw[1])
    # Diagonal timber knee-brace
    c.line(8, 12, 15, 5, cd[4])
    c.line(8, 13, 16, 5, wd[2])
    # Top horizontal weigh-beam
    c.rect(4, 3, 25, 5, wd[3])
    c.hline(4, 25, 3, cd[5])
    # Iron bolt straps & brass spring-scale dial hanging at x=19, y=6..10
    c.rect(5, 14, 8, 15, st[2])
    c.rect(5, 32, 8, 33, st[2])
    c.vline(19, 5, 7, st[4])
    c.ellipse(19, 8.5, 2.0, 2.0, yl[4])
    c.px(19, 8, wh[6])
    # Heavy knotted hemp tail-rope (y=10..15)
    c.rect(18, 10, 20, 15, sw[4])
    c.hline(17, 21, 15, sw[3])

    # Suspended Trophy Great-White Shark hanging vertically head-down (x=10..28, y=10..40)
    # Crescent caudal tail fin lashed at top (x=13..25, y=10..16)
    c.poly([(19, 15), (13, 10), (16, 15)], tl[3])
    c.poly([(19, 15), (25, 11), (22, 15)], tl[2])
    c.vline(14, 11, 13, tl[4])

    # Sweeping pectoral fins (left x=10..15, y=26..31; right x=23..29, y=26..32) + dorsal fin (x=23..28, y=20..24)
    c.poly([(15, 26), (10, 31), (15, 30)], tl[4])
    c.poly([(23, 26), (29, 32), (23, 30)], tl[2])
    c.poly([(22, 20), (27, 22), (22, 24)], tl[2])

    # Muscular torpedo shark torso (y=16..39, counter-shaded: slate blue-grey dorsal right/back, stark white belly left-front)
    for y in range(16, 40):
        if y < 22:
            hw = 1.8 + (y - 16) * 0.55
        elif y <= 31:
            hw = 5.2
        else:
            hw = max(1.5, 5.2 - (y - 31) * 0.45)
        x_l = int(round(19.0 - hw))
        x_r = int(round(19.0 + hw))
        for x in range(x_l, x_r + 1):
            # Jagged Great-White counter-shading line down center
            zig = (y % 2)
            if x < 18 + zig:
                col = wh[6] if x <= x_l + 1 else cw[5]
            elif x == 18 + zig:
                col = tl[4]
            elif x < x_r - 1:
                col = tl[3]
            else:
                col = tl[1]
            c.px(x, y, col)

    # 5 dark gill slits on flank (y=29..33)
    for gy in (29, 31, 33):
        c.hline(19, 21, gy, st[1])

    # Fierce gaping crimson shark jaws bristling with white serrated teeth + dark eye (y=34..39)
    c.poly([(16, 35), (21, 35), (20, 38), (17, 38)], rd[2])
    for tx in (16, 18, 20):
        c.px(tx, 35, wh[6])
        c.px(tx + 1, 37, wh[5])
    c.px(21, 36, ink)  # Menacing black-blue shark eye

    c.shadow_under(3, 26, 45, 45, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(19, 8, wh[6])
    c.px_if_opaque(16, 26, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w03-sea-pel (2x2 = 32x32, formClass B)
# Weathered harbor timber piling topped with a plump white coastal pelican and perched seagull.
# ---------------------------------------------------------------------------
def make_sea_pel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    sw = R["straw"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    ms = R["moss"]

    # Twin weathered timber mooring pilings (tall left x=6..15, y=15..29; shorter right x=17..25, y=20..29)
    for px0, px1, py0 in ((6, 15, 15), (17, 25, 20)):
        c.rect(px0, py0 + 1, px1, 29, wd[3])
        c.vline(px0, py0 + 1, 29, cd[4])
        c.vline(px0 + 1, py0 + 1, 29, cd[3])
        c.vline(px1, py0 + 1, 29, wd[1])
        c.vline(px0 + 4, py0 + 2, 28, wd[2])  # Weathering split crack
        # 3/4 Circular end-grain piling cap
        cx_p = 0.5 * (px0 + px1)
        c.ellipse(cx_p, py0 + 1, (px1 - px0) * 0.52, 1.8, cd[4])
        c.hline(px0 + 1, px1 - 1, py0, cd[5])

    # Coiled mooring hawser rope lashing the two pilings + green tidal sea-moss at waterline base
    for ry in (22, 23, 24):
        c.hline(6, 25, ry, sw[4 if ry == 22 else 3])
    for mx in (7, 9, 13, 18, 22, 24):
        c.vline(mx, 27, 29, ms[3 if mx % 2 == 0 else 2])

    # Plump Coastal Pelican perched atop tall left piling facing right (x=5..19, y=3..15)
    # Webbed orange feet gripping piling cap
    c.hline(9, 12, 15, og[4])
    # Plump white body & folded slate-tipped wing (x=5..13, y=9..14)
    c.ellipse(9.5, 11.8, 4.2, 2.8, cw[4])
    c.ellipse(9.0, 11.2, 3.4, 2.2, wh[6])
    c.poly([(6, 11), (11, 10), (12, 13), (5, 13)], st[4])
    c.hline(5, 7, 13, st[2])  # Dark primary wingtips & tail
    # Proud S-curved white neck & head (x=10..13, y=4..9)
    c.rect(10, 5, 12, 9, wh[5])
    c.vline(10, 4, 9, wh[6])
    c.ellipse(11.5, 4.5, 2.0, 1.8, wh[6])
    c.px(11, 3, yl[4])  # Pale yellow crown tuft
    c.px(12, 4, ink)    # Pelican eye
    # Signature long golden-orange pelican upper bill & deep amber throat pouch (x=13..19, y=4..8)
    c.hline(13, 19, 4, yl[5])
    c.poly([(13, 5), (19, 5), (17, 8), (13, 7)], og[4])
    c.hline(14, 17, 7, og[3])

    # Small Harbor Seagull perched atop shorter right piling facing left (x=18..26, y=13..20)
    c.px(21, 20, yl[4])
    c.ellipse(22.0, 17.5, 3.0, 1.8, wh[6])
    c.poly([(21, 17), (25, 16), (26, 18), (22, 18)], st[4])
    c.px(26, 18, st[1])  # Black wingtip
    c.ellipse(20.0, 15.2, 1.6, 1.5, wh[6])
    c.px(20, 15, ink)
    c.hline(17, 18, 15, yl[4])  # Seagull beak pointing left

    c.shadow_under(6, 25, 30, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(15, 4, yl[5])
    c.px_if_opaque(10, 4, wh[6])
    c.px_if_opaque(20, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w03-sea-crb (2x2 = 32x32, formClass B)
# Large vivid crimson island reef king-crab perched defensively atop a mossy tide rock.
# ---------------------------------------------------------------------------
def make_sea_crb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    sn = R["stone"]
    ms = R["moss"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]

    # 3/4 Wet volcanic reef tide-rock base with emerald sea-moss & barnacles (x=4..27, y=18..29)
    c.poly([(8, 18), (23, 18), (27, 23), (26, 28), (5, 28), (4, 23)], sn[2])
    c.poly([(8, 18), (21, 18), (23, 22), (6, 22)], sn[3])
    c.hline(9, 19, 18, sn[4])
    # Moss tufts & pale barnacles on rock
    c.ellipse(9, 25, 3.0, 1.6, ms[3])
    c.px(8, 24, ms[4])
    c.ellipse(22, 26, 2.5, 1.4, ms[2])
    c.px(15, 26, cr[4])
    c.px(17, 27, cr[3])

    # Six jointed spiny crimson walking legs gripping the tide rock (3 left, 3 right)
    left_legs = [
        ((10, 15), (5, 16), (3, 21)),
        ((10, 17), (5, 19), (4, 24)),
        ((11, 18), (7, 21), (7, 26)),
    ]
    right_legs = [
        ((21, 15), (26, 16), (28, 21)),
        ((21, 17), (26, 19), (27, 24)),
        ((20, 18), (24, 21), (24, 26)),
    ]
    for (x0, y0), (x1, y1), (x2, y2) in left_legs + right_legs:
        c.line(x0, y0, x1, y1, rd[3])
        c.line(x1, y1, x2, y2, rd[2])
        c.px(x1, y1, og[4])  # Orange spiny knee joint
        c.px(x2, y2, cr[4])  # Sharp claw tip

    # Broad armored crimson reef king-crab carapace (cx=15.5, cy=14.5, rx=6.2, ry=4.4)
    c.ellipse(15.5, 14.5, 6.2, 4.4, rd[2])
    c.ellipse(15.0, 14.0, 5.0, 3.5, rd[3])
    c.ellipse(14.2, 13.2, 3.2, 2.2, rd[4])
    # Spiny carapace tubercles & ridge grooves
    for sx, sy in ((10, 12), (21, 12), (13, 14), (18, 14), (15, 16)):
        c.px(sx, sy, og[4])
    # Stalked dark crab eyes on front rostrum
    c.vline(13, 9, 10, rd[3])
    c.vline(18, 9, 10, rd[3])
    c.px(13, 9, ink)
    c.px(18, 9, ink)

    # Twin massive raised crimson pincer claws (left x=4..11, y=4..11; right x=20..27, y=4..11)
    # Left cheliped arm & big crusher claw
    c.line(11, 12, 7, 10, rd[3])
    c.ellipse(7.5, 7.0, 3.2, 2.6, rd[3])
    c.ellipse(7.0, 6.5, 2.2, 1.8, rd[4])
    # Open pincer gap & serrated cream crushing teeth pointing inward-up
    c.line(8, 5, 11, 5, cr[5])
    c.line(8, 8, 11, 7, cr[4])
    c.px(10, 6, sn[1])  # Open claw gap

    # Right cheliped arm & big cutter claw
    c.line(20, 12, 24, 10, rd[2])
    c.ellipse(23.5, 7.0, 3.2, 2.6, rd[2])
    c.ellipse(23.0, 6.5, 2.2, 1.8, rd[3])
    c.line(20, 5, 23, 5, cr[5])
    c.line(20, 7, 23, 8, cr[4])
    c.px(21, 6, sn[1])

    c.shadow_under(4, 27, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Wet shell specular glints
    c.px_if_opaque(6, 6, R["white"][6])
    c.px_if_opaque(23, 6, rd[5])
    c.px_if_opaque(13, 12, R["white"][6])
    c.px_if_opaque(14, 12, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w03-sea-tut (2x2 = 32x32, formClass B)
# Peaceful giant patterned-shell green sea turtle resting on warm lagoon beach sand.
# ---------------------------------------------------------------------------
def make_sea_tut() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    gn = R["green"]
    md = R["midori"]
    fl = R["foliage"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]

    # Warm beach sand cushion beneath resting sea turtle (x=4..28, y=18..28)
    c.ellipse(16.5, 23.0, 12.0, 5.2, yl[2])
    c.ellipse(16.0, 22.5, 10.5, 4.2, cr[3])

    # Far-left front flipper & hind right flipper on sand
    c.poly([(8, 12), (4, 9), (3, 11), (7, 15)], md[4])
    c.poly([(23, 19), (28, 21), (27, 23), (22, 22)], md[3])

    # High domed 3/4 oval sea-turtle carapace (cx=17.5, cy=16.0, rx=8.5, ry=6.5)
    c.ellipse(17.5, 16.0, 8.5, 6.5, fl[1])
    c.ellipse(17.5, 15.8, 7.6, 5.6, gn[2])
    c.ellipse(16.8, 15.0, 6.2, 4.4, gn[3])
    # Golden-olive hexagonal scute plates across domed shell
    scutes = [
        (14, 13, 3, 2, ch[5], yl[4]),
        (18, 13, 3, 2, ch[4], gn[4]),
        (22, 14, 2, 2, ch[3], gn[3]),
        (12, 16, 3, 2, gn[4], yl[4]),
        (16, 16, 4, 2, ch[4], ch[6]),
        (21, 17, 3, 2, gn[3], ch[4]),
        (15, 19, 4, 1, gn[3], yl[3]),
    ]
    for sx, sy, sw_s, sh_s, c_main, c_hi in scutes:
        c.rect(sx, sy, sx + sw_s - 1, sy + sh_s - 1, c_main)
        c.px(sx, sy, c_hi)
    # Pale golden marginal rim scutes along front-bottom edge of shell
    for mx in range(11, 25, 2):
        c.px(mx, 21 if 13 <= mx <= 22 else 20, yl[4])

    # Gentle scaled sea-turtle head extending front-left (x=4..10, y=14..20)
    c.ellipse(7.2, 17.0, 3.4, 2.6, md[4])
    c.ellipse(6.8, 16.3, 2.4, 1.8, md[5])
    c.px(6, 16, ink)    # Calm dark turtle eye
    c.px(5, 18, md[3])  # Gentle beak line
    c.px(8, 15, gn[4])  # Head scale plate

    # Sweeping foreground paddle flipper resting across sand (x=9..18, y=20..27)
    c.poly([(11, 20), (15, 21), (18, 26), (14, 27), (9, 23)], md[4])
    c.line(11, 21, 16, 26, md[5])
    for fx, fy in ((12, 22), (14, 24), (16, 25)):
        c.px(fx, fy, fl[2])  # Flipper scale plates

    c.shadow_under(5, 28, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(14, 13, yl[5])
    c.px_if_opaque(6, 15, md[6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w03-sea-srl (2x1 = 32x16, formClass A)
# Corked thick sea-green glass drift bottle resting on sand with a rolled parchment map visible inside.
# ---------------------------------------------------------------------------
def make_sea_srl() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    ink = R["ink"][0]
    tl = R["teal"]
    gl = R["glass"]
    cr = R["cream"]
    yl = R["yellow"]
    rd = R["red"]
    cd = R["cedar"]
    wh = R["white"]

    # Wet beach sand ripple bed cradling half-buried drift bottle (x=3..28, y=10..13)
    c.ellipse(15.5, 11.8, 12.5, 2.2, yl[2])
    c.hline(5, 26, 11, cr[3])
    c.hline(7, 23, 12, cr[4])

    # Thick sea-green glass bottle body resting slightly tilted (x=5..24, y=3..11)
    # Rounded bottle base & cylindrical barrel (x=5..19, y=3..10)
    c.rect(6, 3, 18, 10, tl[2])
    c.vline(5, 4, 9, tl[3])
    c.hline(6, 18, 3, tl[4])
    c.hline(6, 18, 4, gl[4])
    c.hline(6, 19, 10, tl[1])
    # Tapered glass shoulder & lipped bottle neck (x=19..24, y=5..9)
    c.poly([(18, 3), (21, 5), (21, 9), (18, 10)], tl[2])
    c.line(18, 4, 21, 5, tl[4])
    c.rect(21, 5, 23, 8, tl[3])
    c.vline(24, 4, 9, tl[4])  # Thick blown-glass mouth ring

    # Protruding weathered cork stopper & crimson wax seal drip (x=25..27, y=5..8)
    c.rect(25, 5, 27, 8, cd[4])
    c.hline(25, 27, 5, cd[5])
    c.px(24, 5, rd[3])
    c.px(25, 6, rd[4])

    # Rolled parchment treasure map clearly visible inside glass belly (x=8..17, y=5..8)
    c.rect(8, 5, 17, 8, cr[5])
    c.hline(8, 17, 5, cr[6])
    c.hline(8, 17, 8, yl[3])
    # Spiral scroll end on left + crimson silk ribbon tied around middle (x=13)
    c.vline(8, 6, 7, cd[3])
    c.vline(13, 5, 8, rd[3])
    c.px(13, 6, rd[4])

    c.outline_silhouette(ink)

    # Crisp blown-glass specular reflection streak AFTER outline
    c.hline(8, 15, 4, wh[6])
    c.px_if_opaque(17, 4, gl[6])
    c.px_if_opaque(22, 5, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w03-sea-skp (3x3 = 48x48, formClass B)
# Weathered volcanic stone skull-shaped pirate island landmark boulder with glowing amber eye hollows.
# ---------------------------------------------------------------------------
def make_sea_skp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    sn = R["stone"]
    kr = R["kuro"]
    ms = R["moss"]
    fl = R["foliage"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    wh = R["white"]

    # Rugged volcanic rock apron & jungle moss tufts at base (x=4..43, y=35..43)
    c.poly([(8, 35), (39, 35), (43, 40), (41, 43), (6, 43), (4, 40)], kr[2])
    c.poly([(7, 36), (15, 35), (16, 42), (6, 42)], sn[2])
    c.poly([(32, 35), (40, 36), (41, 42), (31, 42)], kr[1])
    # Tropical emerald fern/moss clusters flanking base rocks
    for fx, fy in ((7, 39), (10, 41), (37, 40), (40, 39)):
        c.ellipse(fx, fy, 2.4, 1.5, fl[3])
        c.px(fx - 1, fy - 1, fl[5])

    # Colossal 3/4 Carved Volcanic Skull Cranium Dome (x=8..39, y=4..29)
    c.ellipse(23.5, 16.5, 14.5, 12.0, sn[2])
    c.ellipse(22.5, 15.5, 12.8, 10.5, sn[3])
    c.ellipse(20.5, 13.0, 9.8, 7.5, sn[4])
    c.ellipse(18.0, 10.5, 6.0, 4.2, sn[5])
    # Shaded right volcanic temple & mossy crown crack
    for y in range(6, 29):
        for x in range(31, 39):
            if c.get_alpha(x, y) == 255:
                c.px(x, y, kr[2] if x > 34 else sn[1])
    # Deep weathered fissure crack & moss patch on upper right cranium
    c.line(27, 6, 24, 12, kr[1])
    c.line(24, 12, 26, 15, kr[1])
    c.ellipse(15, 7, 3.0, 1.4, ms[3])
    c.px(14, 7, ms[4])

    # Sculpted cheekbones, sunken temples & heavy upper jaw arch (x=10..37, y=20..36)
    c.poly([(10, 22), (37, 22), (35, 31), (12, 31)], sn[3])
    c.poly([(10, 22), (20, 22), (18, 30), (11, 29)], sn[4])
    c.poly([(31, 22), (37, 22), (35, 31), (30, 30)], kr[2])
    # Heavy furrowed stone brow ridge above eye sockets (y=17..19)
    c.hline(12, 34, 18, sn[4])
    c.hline(13, 21, 17, sn[5])
    c.hline(26, 33, 17, sn[3])

    # Twin deep cavernous eye hollows harboring blazing amber beacon flames
    for ecx in (17, 30):
        c.ellipse(ecx, 23.0, 4.2, 3.4, kr[0])
        c.ellipse(ecx, 23.5, 3.2, 2.4, rd[1])
        c.ellipse(ecx, 23.8, 2.2, 1.8, og[3])
        c.rect(ecx - 1, 23, ecx + 1, 24, og[4])
        # Stone lower orbital rim catch-light
        c.hline(ecx - 3, ecx + 3, 27, sn[4])

    # Sunken dark triangular nasal cavity (x=22..25, y=25..30)
    c.poly([(23.5, 25), (21, 30), (26, 30)], kr[0])

    # Massive carved stone upper teeth & dark cave-mouth recess below (x=14..33, y=32..42)
    c.rect(15, 35, 32, 42, kr[0])  # Dark grotto hollow under teeth
    for tx in (15, 19, 23, 27, 30):
        c.rect(tx, 32, tx + 2, 37, sn[3] if tx < 27 else sn[2])
        c.vline(tx, 32, 36, sn[4] if tx < 27 else sn[3])
        c.vline(tx + 3, 32, 38, kr[0])

    c.shadow_under(5, 42, 43, 44, kr[1])
    c.outline_silhouette(ink)

    # Post-outline blazing amber-gold eye fire cores
    for ecx in (17, 30):
        c.px_if_opaque(ecx, 23, wh[6])
        c.px_if_opaque(ecx - 1, 24, yl[5])
        c.px_if_opaque(ecx + 1, 24, yl[5])
        c.px_if_opaque(ecx, 22, og[5])
    c.px_if_opaque(16, 9, sn[6])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w03-sea-wve (4x2 = 64x32, formClass B, decal=True)
# Flat frothy white seafoam wave-wash edge curling over turquoise shallows and wet sand.
# ---------------------------------------------------------------------------
def make_sea_wve() -> Canvas:
    c = Canvas(4, 2)  # 64x32, decal: true (flat beach surf overlay, NO dark ink border!)
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    pk = R["pink"]

    def crest_y(x: int) -> float:
        """Organic multi-lobed beach swash wave front across 64px width."""
        return (
            18.5
            + 3.2 * math.sin((x - 4) * math.pi / 15.0)
            + 1.6 * math.cos(x * math.pi / 9.0)
        )

    # 1) Upper turquoise lagoon shallows + wet sand glaze margin ahead of surf (x=3..60)
    for x in range(3, 61):
        # Taper wave ends smoothly to clean lobes at left & right edges
        edge_taper = min(1.0, (x - 2) / 6.0, (61 - x) / 6.0)
        cy = crest_y(x)
        y_top = int(round(cy - (9.0 + 2.0 * math.sin(x * 0.22)) * edge_taper))
        y_foam_top = int(round(cy - 3.2 * edge_taper))
        y_crest = int(round(cy))
        y_wet = int(round(cy + 3.5 * edge_taper))

        # Turquoise translucent-looking shallow water sheet
        for y in range(y_top, y_foam_top):
            if y <= y_top + 1:
                c.px(x, y, tl[3])
            elif (x + y * 2) % 5 == 0:
                c.px(x, y, gl[5])
            else:
                c.px(x, y, tl[4] if y < y_top + 4 else tl[5])

        # Thick curling frothy white seafoam crest band
        for y in range(y_foam_top, y_crest + 1):
            if y == y_crest:
                c.px(x, y, cw[4])
            elif y == y_crest - 1:
                c.px(x, y, wh[6])
            else:
                c.px(x, y, wh[5] if (x + y) % 3 != 0 else gl[6])

        # Glazed wet-sand swash margin below foam lip
        for y in range(y_crest + 1, y_wet + 1):
            c.px(x, y, cr[3] if y < y_wet else yl[3])

    # 2) Lacy trailing seafoam cellular webs inside turquoise water
    for wx in range(8, 56, 4):
        wy = int(round(crest_y(wx))) - 5 - (wx % 3)
        c.hline(wx, wx + 2, wy, gl[6])
        c.px(wx + 1, wy + 1, wh[5])

    # 3) Bubbling foam droplets & tiny pink conch shell left on wet sand swash
    for bx in (10, 17, 26, 33, 44, 52):
        by = int(round(crest_y(bx))) + 2
        c.px(bx, by, wh[6])
        c.px(bx + 1, by, cw[4])
    # Tiny washed-up pink seashell on wet sand
    sy_shell = int(round(crest_y(38))) + 2
    c.rect(38, sy_shell, 39, sy_shell + 1, pk[4])
    c.px(38, sy_shell, pk[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w03-sea-krk", 3, 4, "Class C", make_sea_krk),
    ("pi-w03-sea-jaw", 4, 3, "Class C", make_sea_jaw),
    ("pi-w03-sea-trl", 3, 2, "Class B", make_sea_trl),
    ("pi-w03-sea-shk", 2, 3, "Class B", make_sea_shk),
    ("pi-w03-sea-pel", 2, 2, "Class B", make_sea_pel),
    ("pi-w03-sea-crb", 2, 2, "Class B", make_sea_crb),
    ("pi-w03-sea-tut", 2, 2, "Class B", make_sea_tut),
    ("pi-w03-sea-srl", 2, 1, "Class A", make_sea_srl),
    ("pi-w03-sea-skp", 3, 3, "Class B", make_sea_skp),
    ("pi-w03-sea-wve", 4, 2, "Class B (decal)", make_sea_wve),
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
    cell_w, cell_h = 320, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI03 Sea Fortress, Undersea & Fest - Batch pi03_b06 Kraken, Whalebone Arch, Wildlife & Skull Landmark (4x QA | pirate-isles.json)",
        fill=(235, 240, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 48, 255),
            outline=(68, 86, 108, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 88, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 88, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 126, 150, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 60, 255), outline=(108, 132, 156, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 242, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 184, 204, 255))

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

    verify_against_catalog("pi03_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
