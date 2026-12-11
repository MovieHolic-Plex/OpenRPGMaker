#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH02 batch ph02_b08.

Slug: ph02_jurassic_flora_jungle / Batch: ph02_b08
Title: 밀림 계곡 폭포 바위·이끼 징검돌·옹달샘·담수 웅덩이 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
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
                raise ValueError(f"Pure black forbidden in palette ramp {name}")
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 64) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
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
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def outline(self, col: RGBA) -> None:
        orig = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if orig[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and orig[ny, nx] == 255:
                            self.px(x, y, col)
                            break

    def shadow_under(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.px(x, y, col)

    def foliage_lobe(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        ramp: list[RGBA],
        seed: float = 0.0,
    ) -> None:
        x_min = max(0, int(cx - rx - 3))
        x_max = min(self.w - 1, int(cx + rx + 3))
        y_min = max(0, int(cy - ry - 3))
        y_max = min(self.h - 1, int(cy + ry + 3))
        n = len(ramp)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                ang = math.atan2(dy, dx)
                rad = math.hypot(dx, dy)
                jag = (
                    1.0
                    + 0.17 * math.sin(5.0 * ang + seed)
                    + 0.13 * math.cos(8.0 * ang - seed * 1.4)
                    + 0.09 * math.sin(13.0 * ang + seed * 2.1)
                )
                if rad <= jag:
                    if rad > jag - 0.19 and dy > 0.12:
                        idx = 0
                    else:
                        lit = -0.55 * dx - 0.65 * dy + 0.12 * math.sin(x * 1.7 + y * 1.3 + seed)
                        if lit < -0.35:
                            idx = 1
                        elif lit < -0.05:
                            idx = min(2, n - 1)
                        elif lit < 0.25:
                            idx = min(3, n - 1)
                        elif lit < 0.52:
                            idx = min(4, n - 1)
                        else:
                            idx = min(5, n - 1)
                    self.px(x, y, ramp[idx])

    def fern_sprig(
        self,
        x0: float,
        y0: float,
        ang_deg: float,
        length: int,
        arch: float,
        ramp: list[RGBA],
    ) -> None:
        rad = math.radians(ang_deg)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        for i in range(length + 1):
            t = i / max(1, length)
            px_f = x0 + cos_a * i
            py_f = y0 + sin_a * i + arch * (t * t) * length * 0.25
            ix, iy = int(round(px_f)), int(round(py_f))
            c_stem = ramp[min(4, len(ramp) - 1)] if t < 0.7 else ramp[min(5, len(ramp) - 1)]
            self.px(ix, iy, c_stem)
            if 1 <= i < length and i % 2 == 1:
                wing = max(1, int(round((1.0 - t * 0.7) * 2.3)))
                nx = -sin_a
                ny = cos_a
                for w in range(1, wing + 1):
                    lx = int(round(px_f + nx * w))
                    ly = int(round(py_f + ny * w))
                    rx_p = int(round(px_f - nx * w))
                    ry_p = int(round(py_f - ny * w))
                    self.px(lx, ly, ramp[min(3 + (w == 1), len(ramp) - 1)])
                    self.px(rx_p, ry_p, ramp[min(1 + (w == 1), len(ramp) - 1)])

    def rock_blob(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        ramp: list[RGBA],
        seed: int = 0,
    ) -> None:
        """Draw a faceted 3D boulder/cobble shaded from top-left."""
        x_min = max(0, int(cx - rx - 2))
        x_max = min(self.w - 1, int(cx + rx + 2))
        y_min = max(0, int(cy - ry - 2))
        y_max = min(self.h - 1, int(cy + ry + 2))
        n = len(ramp)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                ang = math.atan2(dy, dx)
                jag = 1.0 + 0.08 * math.sin(4.0 * ang + seed) + 0.05 * math.cos(7.0 * ang - seed)
                if math.hypot(dx, dy) <= jag:
                    lit = -0.55 * dx - 0.65 * dy
                    if lit > 0.42:
                        idx = min(n - 1, 5)
                    elif lit > 0.14:
                        idx = min(n - 1, 4)
                    elif lit > -0.15:
                        idx = min(n - 1, 3)
                    elif lit > -0.42:
                        idx = min(n - 1, 2)
                    else:
                        idx = min(n - 1, 1)
                    self.px(x, y, ramp[idx])

    def pointed_leaf(
        self,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        half_w: float,
        col_dark: RGBA,
        col_mid: RGBA,
        col_hi: RGBA,
    ) -> None:
        dx = x1 - x0
        dy = y1 - y0
        dist = max(1.0, math.hypot(dx, dy))
        nx = -dy / dist
        ny = dx / dist
        p_left = (x0 + dx * 0.45 + nx * half_w, y0 + dy * 0.45 + ny * half_w)
        p_right = (x0 + dx * 0.45 - nx * half_w, y0 + dy * 0.45 - ny * half_w)
        self.polygon([(x0, y0), p_left, (x1, y1), p_right], col_mid)
        self.polygon([(x0, y0), p_left, (x1, y1)], col_hi if ny + nx < 0 else col_dark)
        self.line(int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1)), col_dark)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w02-wat-fll (3x4 = 48x64, Class A)
# 이끼 절벽 작은 폭포 바위 — Tiered mossy basalt rockfall cascading foamy cyan-white water.
# ---------------------------------------------------------------------------
def make_wat_fll() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    stn = R["stone"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    tel = R["teal"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]

    # Sculpted 3-tiered basalt cliff body (x=5..42, y=6..58)
    c.polygon([(6, 54), (7, 25), (12, 8), (36, 8), (41, 25), (42, 54), (36, 59), (12, 59)], kur[2])
    # Left tiered basalt cheek planes (sunlit top-left)
    c.rock_blob(13.0, 17.0, 6.8, 8.5, stn, seed=1)
    c.rock_blob(11.5, 34.0, 7.2, 9.5, stn, seed=2)
    c.rock_blob(10.5, 49.0, 6.5, 6.5, stn, seed=3)
    # Right tiered basalt cheek planes (shaded right)
    c.rock_blob(35.0, 17.5, 6.8, 8.5, kur, seed=4)
    c.rock_blob(36.5, 34.5, 7.2, 9.5, kur, seed=5)
    c.rock_blob(37.5, 49.0, 6.5, 6.5, kur, seed=6)

    # Upper source rock pool at summit (y=8..14, x=17..30)
    c.ellipse(24.0, 11.0, 7.5, 3.2, tel[2])
    c.ellipse(24.0, 11.2, 6.0, 2.2, gls[4])
    c.hline(19, 28, 12, gls[6])

    # Upper waterfall drop (y=13..28, x=18..29) + mid basalt step pool (y=27..31) + lower drop (y=30..49)
    for y in range(13, 50):
        spread = 0 if y < 30 else (y - 30) // 7
        x0 = 18 - spread
        x1 = 29 + spread
        for x in range(x0, x1 + 1):
            # Vertical foaming water ribbon texture
            lane = (x - 18) % 4
            if y in (13, 14, 29, 30):
                col = whi[6] if (x + y) % 2 == 0 else gls[6]  # lip crest foam!
            elif 27 <= y <= 28:
                col = gls[5] if (x % 2 == 0) else tel[3]      # mid-ledge plunge shelf
            elif lane == 0:
                col = whi[5] if (y % 3 != 0) else gls[6]
            elif lane == 1:
                col = gls[5] if (y % 2 == 0) else tel[4]
            elif lane == 2:
                col = tel[3] if (y % 4 != 0) else gls[6]
            else:
                col = gls[4] if (y % 3 == 0) else tel[2]
            c.px(x, y, col)

    # Lower stone-rimmed splash basin at base (cx=24, cy=52, rx=15.5, ry=6.2)
    c.ellipse(24.0, 52.5, 16.0, 6.2, kur[2])
    c.ellipse(24.0, 52.2, 13.8, 4.8, tel[1])
    c.ellipse(24.0, 52.0, 11.8, 3.8, tel[3])
    c.ellipse(24.0, 51.5, 9.2, 2.6, gls[4])
    # Billowing white splash foam cloud at waterfall impact zone (y=46..51)
    for fx, fy, fr in ((20, 49, 2.4), (24, 48, 3.0), (28, 49, 2.4), (22, 50, 2.0), (26, 50, 2.0)):
        c.ellipse(fx, fy, fr, 1.8, gls[6])
        c.ellipse(fx - 0.3, fy - 0.3, fr * 0.65, 1.2, whi[6])
    # Concentric foam ripple rings in lower basin + stone front rim cobbles
    c.hline(15, 33, 53, gls[6])
    c.hline(18, 30, 55, tel[4])
    for rx_c in (12, 18, 24, 30, 36):
        c.rock_blob(rx_c, 57.5, 3.6, 2.2, stn if rx_c < 25 else kur, seed=rx_c)

    # Lush multi-lobed emerald moss cushions & water ferns clinging to wet cliff ledges
    c.foliage_lobe(13.0, 10.5, 5.5, 3.5, fol, seed=0.6)
    c.foliage_lobe(35.0, 11.0, 5.5, 3.5, mos, seed=1.8)
    c.foliage_lobe(11.5, 26.5, 5.8, 3.8, grn, seed=2.9)
    c.foliage_lobe(36.5, 27.0, 5.8, 3.8, fol, seed=4.1)
    c.foliage_lobe(9.5, 45.0, 5.0, 3.2, mos, seed=5.2)
    c.foliage_lobe(38.5, 45.5, 5.0, 3.2, grn, seed=0.3)
    c.fern_sprig(11, 26, 195, 6, 0.5, grn)
    c.fern_sprig(37, 27, -15, 6, 0.5, fol)

    c.outline(kur[0])
    c.shadow_under(24.5, 60.2, 18.5, 2.5, fol[0])

    # Sparkling mist spray droplets around plunge pool AFTER outline!
    for sx, sy, sc in ((15, 46, whi[6]), (33, 45, whi[6]), (16, 43, cwh[5]), (32, 42, gls[6]), (24, 46, whi[6])):
        c.px(sx, sy, sc)
    return c


# ---------------------------------------------------------------------------
# 2. ph-w02-wat-pol (3x3 = 48x48, Class B)
# 맑은 에메랄드 밀림 옹달샘 — Stone-rimmed jungle spring brimming with translucent teal water.
# ---------------------------------------------------------------------------
def make_wat_pol() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    kur = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    tel = R["teal"]
    gls = R["glass"]
    cha = R["cha"]
    whi = R["white"]

    # Back fern sprays & mossy jungle rim behind spring
    c.fern_sprig(13, 12, 210, 8, 0.4, grn)
    c.fern_sprig(35, 12, -30, 8, 0.4, fol)
    c.foliage_lobe(24.0, 11.5, 11.0, 4.5, fol, seed=1.1)

    # Outer ring of mossy river boulders enclosing the spring basin
    back_rocks = [(13, 16, 6.2, 4.2), (24, 14, 6.8, 3.8), (35, 16, 6.2, 4.2), (8, 24, 5.5, 4.8), (40, 24, 5.5, 4.8)]
    for rx, ry, rrx, rry in back_rocks:
        c.rock_blob(rx, ry, rrx, rry, stn if rx <= 24 else kur, seed=int(rx))

    # Translucent emerald-teal spring water basin (cx=24, cy=25.5, rx=15.5, ry=9.5)
    c.ellipse(24.0, 24.5, 15.5, 9.2, kur[1])   # submerged 3/4 north stone wall
    c.ellipse(24.0, 26.0, 15.0, 8.2, tel[3])   # shallow turquoise shelf
    c.ellipse(24.0, 26.2, 12.2, 6.5, tel[2])   # mid emerald depth
    c.ellipse(24.0, 26.4, 8.5, 4.4, gls[2])    # deep spring eye
    # Submerged smooth pebbles visible through crystal-clear water!
    for px_p, py_p, pc in ((16, 25, stn[3]), (18, 28, cha[3]), (29, 24, stn[2]), (31, 27, tel[1]), (22, 29, stn[2])):
        c.rect(px_p, py_p, px_p + 1, py_p, pc)
    # Bubbling spring shimmer & water surface specular ripples
    c.hline(18, 25, 23, gls[5])
    c.hline(23, 30, 26, tel[5])
    c.ellipse_ring(24.0, 25.5, 5.5, 2.5, tel[4], steps=32)

    # Front rim of mossy boulders & emerald moss cushions overlapping front water edge
    front_rocks = [(10, 32, 5.8, 4.0), (19, 36, 6.2, 3.8), (29, 36, 6.2, 3.8), (38, 32, 5.8, 4.0)]
    for rx, ry, rrx, rry in front_rocks:
        c.rock_blob(rx, ry, rrx, rry, stn if rx < 25 else kur, seed=int(rx + 10))
    c.foliage_lobe(14.0, 15.0, 4.8, 2.8, mos, seed=0.5)
    c.foliage_lobe(34.5, 15.5, 4.8, 2.8, grn, seed=2.2)
    c.foliage_lobe(24.0, 36.0, 5.5, 2.8, mos, seed=3.7)

    c.outline(kur[0])
    c.shadow_under(24.5, 40.5, 19.5, 3.0, fol[0])

    # Crisp pure-white water surface sparkle pips AFTER outline
    for sx, sy in ((21, 23), (24, 25), (27, 26)):
        c.px(sx, sy, whi[6])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w02-wat-stp (3x2 = 48x32, Class B, decal: true)
# 이끼 낀 계곡 징검돌 열 — Four flat mossy stepping stones across damp shallow stream bed.
# ---------------------------------------------------------------------------
def make_wat_stp() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat shallow-stream stepping stone decal!)
    stn = R["stone"]
    con = R["concrete"]
    kur = R["kuro"]
    mos = R["moss"]
    fol = R["foliage"]
    tel = R["teal"]
    gls = R["glass"]

    # 4 staggered flat-topped river stepping stones arranged in an S-curve
    stones = [
        (9.5, 18.0, 5.2, 3.8),
        (19.0, 13.5, 5.5, 4.0),
        (29.0, 18.5, 5.6, 4.0),
        (38.5, 14.0, 5.2, 3.8),
    ]
    for idx, (cx_s, cy_s, rx_s, ry_s) in enumerate(stones):
        # Shallow stream water ripple ring hugging base of each stone
        c.ellipse(cx_s, cy_s + 1.4, rx_s + 1.2, ry_s + 0.8, tel[3])
        c.ellipse_ring(cx_s, cy_s + 1.4, rx_s + 1.2, ry_s + 0.8, gls[5], steps=36)
        # 2px wet dark stone side skirt (3/4 thickness)
        c.ellipse(cx_s, cy_s + 1.2, rx_s, ry_s, kur[2])
        # Flat worn walkable stone slab top plane
        c.ellipse(cx_s, cy_s - 0.4, rx_s, ry_s - 0.4, stn[3])
        c.ellipse(cx_s - 0.4, cy_s - 0.7, rx_s - 1.2, ry_s - 1.1, con[5])
        # Crisp front slab edge highlight
        c.hline(int(cx_s - rx_s + 2), int(cx_s + rx_s - 2), int(cy_s + ry_s - 1), stn[5])
        # Upstream wet emerald moss pad clinging to north/left rim of stone
        mx = cx_s - rx_s * 0.45 if idx % 2 == 0 else cx_s + rx_s * 0.35
        c.foliage_lobe(mx, cy_s - ry_s * 0.55, 2.6, 1.6, mos if idx % 2 == 0 else fol, seed=idx * 1.3)

    # Crisp dark stream-contact decal outline
    c.outline(kur[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w02-wat-mos (3x2 = 48x32, Class B)
# 물보라 젖은 이끼 바위군 — Dark glistening river boulders draped in lush emerald moss & water ferns.
# ---------------------------------------------------------------------------
def make_wat_mos() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    cwh = R["coolwhite"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    tel = R["teal"]

    # Wet river-edge fern tufts & damp sheen base
    c.ellipse(24.0, 24.5, 18.5, 4.2, tel[0])
    c.fern_sprig(10, 22, 195, 7, 0.4, fol)
    c.fern_sprig(38, 22, -15, 7, 0.4, grn)

    # 3 interlocking dark glistening river basalt boulders
    c.rock_blob(32.5, 18.5, 9.0, 6.8, kur, seed=3)   # right boulder
    c.rock_blob(17.5, 16.5, 10.5, 8.2, kur, seed=1)  # hero left-center boulder
    c.rock_blob(25.0, 22.5, 6.2, 4.2, stn, seed=5)   # low front cobble

    # Lush multi-lobed emerald moss saddles blanketing the wet boulder crowns
    c.foliage_lobe(17.0, 11.0, 8.2, 4.5, fol, seed=0.7)
    c.foliage_lobe(14.5, 10.2, 5.8, 3.4, grn, seed=1.9)
    c.foliage_lobe(32.5, 14.0, 6.8, 3.8, mos, seed=3.1)
    c.foliage_lobe(24.5, 19.5, 5.0, 2.8, grn, seed=4.2)
    c.fern_sprig(18, 9, -110, 5, 0.5, grn)

    c.outline(kur[0])
    c.shadow_under(24.5, 27.8, 19.5, 2.5, fol[0])

    # Wet glistening water-spray specular highlights on dark basalt rock cheeks AFTER outline!
    for wx0, wx1, wy in ((10, 13, 15), (11, 14, 17), (29, 32, 18), (22, 24, 22)):
        c.hline(wx0, wx1, wy, cwh[4])
        c.px(wx0, wy, cwh[5])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w02-wat-dri (3x2 = 48x32, Class B)
# 계곡 표류 유목·자갈 무더기 — Bleached tangled driftwood limbs jammed against smooth river cobbles.
# ---------------------------------------------------------------------------
def make_wat_dri() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    crm = R["cream"]
    kin = R["kinari"]
    stw = R["straw"]
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    mos = R["moss"]
    fol = R["foliage"]

    # Bed of smooth pale rounded river cobbles & gravel (y=17..26)
    cobbles = [
        (11, 22, 4.5, 3.0, stn), (18, 23, 4.8, 3.2, crm), (26, 23, 5.0, 3.2, kin),
        (34, 22, 4.8, 3.2, stn), (39, 20, 3.8, 2.6, crm), (15, 19, 4.0, 2.8, kin),
        (23, 19, 4.5, 3.0, stn), (31, 19, 4.2, 2.8, crm),
    ]
    for cx_c, cy_c, rx_c, ry_c, rmp in cobbles:
        c.rock_blob(cx_c, cy_c, rx_c, ry_c, rmp, seed=cx_c)

    # Sun-bleached silver-cream tangled driftwood limbs jammed across cobble bar
    # Back angled driftwood branch
    for i in range(28):
        t = i / 27.0
        x = int(round(12 + t * 28))
        y = int(round(20 - t * 9 + 1.2 * math.sin(t * 4.0)))
        c.rect(x, y, x + 1, y + 2, stw[4] if i % 3 != 0 else ced[4])
        c.px(x, y, crm[5])
    # Main hero gnarled bleached driftwood log with forked root prongs (x=6..38, y=10..22)
    for i in range(32):
        t = i / 31.0
        x = int(round(7 + t * 30))
        y = int(round(12 + t * 8 + 1.5 * math.sin(t * math.pi)))
        c.rect(x, y, x + 1, y + 3, crm[4])
        c.px(x, y, crm[6])
        c.px(x, y + 3, wod[3])
    # Bleached forked root prongs on left end & snagged upper twig
    c.line(7, 13, 4, 9, crm[5])
    c.line(7, 15, 4, 18, stw[4])
    c.line(21, 16, 18, 9, crm[5])
    c.line(22, 16, 25, 10, stw[3])

    # Trapped floodwater river-moss & water-weed wisps snagged on driftwood
    c.foliage_lobe(22.0, 18.0, 4.2, 2.4, mos, seed=1.4)
    c.foliage_lobe(30.0, 21.0, 3.8, 2.2, fol, seed=2.7)

    c.outline(dwd[0])
    c.shadow_under(24.5, 27.5, 19.5, 2.5, fol[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w02-wat-spg (2x2 = 32x32, Class B)
# 바위 틈 솟아오르는 약수샘 — Mossy rock cleft pouring a crisp sparkling rivulet into fern hollow.
# ---------------------------------------------------------------------------
def make_wat_spg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stn = R["stone"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    tel = R["teal"]
    gls = R["glass"]
    whi = R["white"]

    # Split twin-shoulder mossy rock outcrop (y=6..21, x=5..26)
    c.rock_blob(11.0, 13.5, 6.2, 6.8, stn, seed=2)
    c.rock_blob(21.0, 14.0, 6.2, 6.8, kur, seed=5)
    # Dark V-shaped central rock cleft (x=14..18, y=9..18)
    c.polygon([(13, 9), (19, 9), (18, 19), (14, 19)], kur[0])

    # Fern-lined catch hollow & emerald spring pool at base (y=19..27)
    c.foliage_lobe(9.0, 22.5, 5.0, 3.4, fol, seed=0.8)
    c.foliage_lobe(23.0, 22.5, 5.0, 3.4, grn, seed=2.1)
    c.foliage_lobe(11.0, 8.5, 4.5, 2.8, mos, seed=3.4)
    c.foliage_lobe(21.0, 9.0, 4.2, 2.6, fol, seed=4.5)
    c.ellipse(16.0, 23.0, 7.8, 3.8, tel[2])
    c.ellipse(16.0, 23.0, 5.8, 2.6, gls[4])

    # Sparkling cyan-white spring rivulet pouring out of rock cleft into pool (y=11..23)
    for y in range(11, 23):
        c.px(15, y, whi[6] if y % 2 == 0 else gls[6])
        c.px(16, y, gls[5] if y % 2 == 0 else tel[4])
        c.px(17, y, tel[3])
    c.hline(13, 19, 22, gls[6])

    c.outline(kur[0])
    c.shadow_under(16.5, 28.0, 12.0, 2.2, fol[0])

    # Crisp sparkling water pips AFTER outline
    c.px(15, 22, whi[6])
    c.px(17, 23, whi[6])
    c.px(13, 24, gls[6])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w02-wat-rck (4x3 = 64x48, Class A)
# 계곡물 깎인 아치 돌다리 — Water-carved natural limestone arch draped with wet moss & hanging ferns.
# ---------------------------------------------------------------------------
def make_wat_rck() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    con = R["concrete"]
    crm = R["cream"]
    kur = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]

    # Sculpted natural limestone arch spanning left bank (x=4..19) to right bank (x=44..59)
    # leaving center water-channel arch opening (x=20..43, y=23..43) completely transparent!
    for x in range(5, 59):
        # Outer top deck contour (gently crowned flat walkable arch bridge y=9..13)
        y_top = int(round(9.5 + 2.5 * (((x - 31.5) / 27.0) ** 2)))
        # Inner arch soffit vault vs solid stone piers
        dx_arch = (x - 31.5) / 13.5
        if abs(dx_arch) < 1.0:
            y_bot = int(round(21.5 + 17.5 * (1.0 - math.sqrt(max(0.0, 1.0 - dx_arch * dx_arch)))))
            y_bot = min(41, y_bot)
        else:
            y_bot = 41 - int(abs(x - 31.5) > 24) * 3

        for y in range(y_top, y_bot + 1):
            if y <= y_top + 4:
                # 5px visible 3/4 walkable limestone top deck
                col = crm[4] if y <= y_top + 1 else (con[5] if x < 34 else stn[4])
            elif y == y_top + 5:
                col = crm[5] if x < 36 else con[5]  # crisp front bridge brow lip
            else:
                # Sedimentary horizontal water-eroded limestone strata bands
                band = (y // 3 + x // 11) % 3
                if x < 22:
                    col = stn[4] if band == 0 else (con[4] if band == 1 else stn[3])
                elif x > 41:
                    col = stn[2] if band == 0 else (kur[3] if band == 1 else kur[2])
                else:
                    col = stn[3] if band == 0 else stn[2]
                # Dark underside vault shadow lining the arch soffit
                if abs(dx_arch) < 1.0 and y >= y_bot - 2:
                    col = kur[1]
            c.px(x, y, col)

    # Wet emerald moss cushions & hanging ferns draped along arch shoulders & soffit
    c.foliage_lobe(14.0, 11.5, 6.8, 3.2, mos, seed=0.8)
    c.foliage_lobe(49.0, 12.0, 6.8, 3.2, fol, seed=2.1)
    c.foliage_lobe(28.0, 16.5, 5.5, 2.6, grn, seed=3.4)
    c.foliage_lobe(11.5, 39.5, 6.0, 3.0, fol, seed=4.5)
    c.foliage_lobe(52.5, 39.5, 6.0, 3.0, mos, seed=5.3)
    # Hanging maidenhair fern tendrils dangling under arch keystone
    for vx, vy0, vy1 in ((22, 22, 28), (27, 20, 26), (37, 20, 25), (41, 22, 28)):
        c.vline(vx, vy0, vy1, fol[3])
        c.px(vx - 1, vy1 - 2, grn[4])
        c.px(vx, vy1, mos[4])

    c.outline(kur[0])
    # Contact shadows only under left and right stone piers!
    c.shadow_under(12.0, 43.2, 8.5, 2.2, fol[0])
    c.shadow_under(51.5, 43.2, 8.5, 2.2, fol[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w02-wat-snd (3x2 = 48x32, Class B, decal: true)
# 강가 자갈·조개 모래톱 — Low riverbank gravel bar dotted with smooth pebbles & freshwater shells.
# ---------------------------------------------------------------------------
def make_wat_snd() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat riverbank gravel-bar decal!)
    yel = R["yellow"]
    stw = R["straw"]
    crm = R["cream"]
    cha = R["cha"]
    stn = R["stone"]
    til = R["tile"]
    pnk = R["pink"]
    whi = R["white"]
    grn = R["green"]
    fol = R["foliage"]

    # Organic crescent-oval riverbank sand & gravel shoal
    c.ellipse(24.0, 17.0, 19.5, 8.5, cha[4])   # wet damp outer sand skirt
    c.ellipse(23.5, 16.5, 17.5, 7.2, stw[3])
    c.ellipse(16.0, 17.2, 10.5, 5.8, stw[4])
    c.ellipse(31.0, 16.2, 10.5, 5.8, yel[4])
    c.ellipse(23.5, 15.8, 12.5, 4.8, crm[5])   # sunlit dry sand crest

    # Stippled gravel grain texture
    for y in range(10, 24):
        for x in range(7, 41):
            if c.buf[y, x, 3] == 255 and (x * 11 + y * 17) % 9 == 0:
                c.px(x, y, stw[2] if y > 18 else crm[6])

    # Smooth rounded river pebbles in blue-slate & warm gray clusters
    pebbles = [
        (12, 16, 2.4, 1.6, stn), (15, 18, 2.0, 1.4, til), (33, 15, 2.5, 1.7, stn),
        (36, 17, 1.9, 1.3, til), (22, 20, 2.2, 1.5, stn), (28, 13, 1.8, 1.2, stn),
    ]
    for px_p, py_p, rx_p, ry_p, rmp in pebbles:
        c.rock_blob(px_p, py_p, rx_p, ry_p, rmp, seed=px_p)

    # Tiny riverside sedge tuft on upper-left shoal edge
    c.line(10, 13, 8, 9, grn[4])
    c.line(11, 13, 11, 9, fol[4])
    c.line(12, 13, 14, 10, grn[5])

    # Crisp flat ground-contact decal outline
    c.outline(cha[1])

    # 3 pearly freshwater shells (spiral & fan bivalves) gleaming on sandbar AFTER outline!
    for sx, sy, is_pink in ((19, 15, True), (27, 18, False), (31, 16, True)):
        c.rect(sx, sy, sx + 2, sy + 1, pnk[4] if is_pink else crm[5])
        c.px(sx, sy, whi[6])
        c.px(sx + 2, sy + 1, pnk[2] if is_pink else stw[3])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w02-wat-plt (2x2 = 32x32, Class B)
# 수변 갈대·물양치 군락 — Tight streamside clump of glossy broad water-plantain leaves & reeds.
# ---------------------------------------------------------------------------
def make_wat_plt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mos = R["moss"]
    tel = R["teal"]
    crm = R["cream"]
    pnk = R["pink"]

    # Wet stream-edge moss & shallow water base (y=22..27)
    c.ellipse(16.0, 25.0, 11.5, 3.2, tel[1])
    c.foliage_lobe(16.0, 23.5, 10.0, 3.5, mos, seed=0.9)

    # Low feathery water-fern fronds splaying left & right
    c.fern_sprig(13, 22, 195, 7, 0.4, fol)
    c.fern_sprig(19, 22, -15, 7, 0.4, fol)

    # Upright rush reeds & delicate flower stalks behind/among broad leaves
    for rx_r, y_top in ((12, 7), (16, 5), (20, 8), (23, 11)):
        c.vline(rx_r, y_top, 21, grn[3] if rx_r >= 16 else grn[4])

    # 6 glossy broad spoon-shaped water-plantain (Alisma) leaves radiating in rosette!
    leaves = [
        (15, 21, 5, 14, 3.2, fol[1], grn[3], grn[5]),
        (17, 21, 27, 15, 3.2, fol[1], lwn[3], grn[4]),
        (15, 20, 9, 10, 2.8, fol[1], grn[4], grn[5]),
        (17, 20, 23, 10, 2.8, fol[1], fol[3], lwn[5]),
        (15, 22, 8, 22, 2.6, fol[0], fol[3], grn[4]),
        (17, 22, 25, 22, 2.6, fol[0], fol[2], fol[4]),
    ]
    for x0, y0, x1, y1, hw, cd, cm, ch in leaves:
        c.pointed_leaf(x0, y0, x1, y1, hw, cd, cm, ch)

    c.outline(fol[0])
    c.shadow_under(16.5, 28.0, 12.0, 2.0, fol[0])

    # Delicate tiny white-pink water-plantain panicle blossoms at stalk tips AFTER outline!
    for bx, by in ((16, 5), (14, 7), (18, 7), (12, 8), (20, 8)):
        c.px(bx, by, crm[6])
        c.px(bx, by + 1, pnk[4])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w02-wat-bsh (3x3 = 48x48, Class A)
# 물가 늘어진 태고 버들관목 — Drooping prehistoric streamside willow shrub with trailing leaf curtains.
# ---------------------------------------------------------------------------
def make_wat_bsh() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    tel = R["teal"]
    mos = R["moss"]

    # Mossy streamside root bank & multi-stemmed twisted willow trunk (y=26..43)
    c.foliage_lobe(24.0, 41.5, 13.5, 3.8, fol, seed=1.1)
    c.foliage_lobe(18.0, 42.0, 6.5, 2.8, mos, seed=2.4)
    for step in range(17):
        t = step / 16.0
        # Left & right arching willow trunks
        lx = int(round(22 - t * 7))
        rx_t = int(round(26 + t * 7))
        yy = 41 - step
        c.rect(lx, yy, lx + 2, yy + 1, ced[3] if step > 6 else wod[3])
        c.rect(rx_t - 2, yy, rx_t, yy + 1, wod[2] if step > 6 else dwd[2])
    c.rect(22, 26, 25, 41, wod[3])
    c.vline(22, 27, 41, ced[4])

    # Multi-lobed clustered upper willow bough domes (NO smooth oval!)
    c.foliage_lobe(14.5, 17.0, 9.0, 5.8, fol, seed=0.5)
    c.foliage_lobe(33.5, 17.5, 9.0, 5.8, fol, seed=1.7)
    c.foliage_lobe(24.0, 12.0, 10.5, 6.2, grn, seed=2.9)
    c.foliage_lobe(18.5, 14.5, 8.0, 5.0, grn, seed=4.0)
    c.foliage_lobe(29.5, 15.0, 8.0, 5.0, mid, seed=5.1)

    # Cascading weeping willow leaf curtains trailing vertically to staggered heights (y=17..40)!
    tresses = [
        (7, 19, 36, grn[4], fol[3]),
        (10, 17, 39, mid[5], fol[3]),
        (13, 18, 35, grn[5], grn[3]),
        (16, 16, 40, tel[4], fol[2]),
        (19, 18, 34, mid[5], grn[3]),
        (24, 17, 37, grn[5], fol[3]),
        (28, 18, 34, tel[4], fol[2]),
        (31, 16, 40, mid[5], fol[3]),
        (34, 18, 36, grn[4], fol[2]),
        (37, 17, 39, tel[4], fol[2]),
        (40, 19, 35, fol[4], fol[2]),
    ]
    for tx, y0, y1, c_hi, c_sh in tresses:
        for y in range(y0, y1 + 1):
            wx = tx + (1 if (y // 4) % 2 == 1 else 0)
            c.px(wx, y, c_hi if y % 2 == 0 else c_sh)
            if y % 3 == 0 and y < y1 - 1:
                c.px(wx - 1, y, c_hi)

    c.outline(dwd[0])
    c.shadow_under(24.5, 44.5, 16.5, 2.5, fol[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w02-wat-fll", 3, 4, "Class A", make_wat_fll),
    ("ph-w02-wat-pol", 3, 3, "Class B", make_wat_pol),
    ("ph-w02-wat-stp", 3, 2, "Class B (decal)", make_wat_stp),
    ("ph-w02-wat-mos", 3, 2, "Class B", make_wat_mos),
    ("ph-w02-wat-dri", 3, 2, "Class B", make_wat_dri),
    ("ph-w02-wat-spg", 2, 2, "Class B", make_wat_spg),
    ("ph-w02-wat-rck", 4, 3, "Class A", make_wat_rck),
    ("ph-w02-wat-snd", 3, 2, "Class B (decal)", make_wat_snd),
    ("ph-w02-wat-plt", 2, 2, "Class B", make_wat_plt),
    ("ph-w02-wat-bsh", 3, 3, "Class A", make_wat_bsh),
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
            raise ValueError(f"{name}: pure #000000 pixel!")
        if rgb in allowed_rgbs:
            continue
        raise ValueError(f"{name}: off-palette RGB {rgb}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly separated 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 340, 384
    stage_area_h = 280
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH02 Jurassic Flora & Jungle - Batch ph02_b08 Waterfalls, Emerald Springs, Stepping Stones & Limestone Arch (4x QA | prehistoric.json)",
        fill=(228, 238, 234, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(26, 34, 38, 255), outline=(54, 72, 76, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_area_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 48, 52, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(46, 58, 62, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(62, 78, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(62, 78, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(82, 106, 112, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap = not (box1[2] < box4[0] or box4[2] < box1[0] or box1[3] < box4[1] or box4[3] < box1[1])
        if overlap:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x sprite box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 50, 255), outline=(88, 112, 118, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(235, 244, 240, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(152, 176, 172, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
