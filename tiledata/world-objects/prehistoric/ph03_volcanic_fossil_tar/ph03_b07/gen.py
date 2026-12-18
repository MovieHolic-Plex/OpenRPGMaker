#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH03 batch ph03_b07.

Slug: ph03_volcanic_fossil_tar / Batch: ph03_b07
Title: 석회 동굴 종유석·석순·석주·동굴 수정 군락 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, crystal/glow highlights AFTER outline)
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
            rgb: RGBA = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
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

    def disk(self, cx: float, cy: float, r: float, col: RGBA) -> None:
        x_min = max(0, int(math.floor(cx - r - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + r + 1)))
        y_min = max(0, int(math.floor(cy - r - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + r + 1)))
        rr = r * r
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rr:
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
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j]))
                xb = int(math.floor(xs[j + 1]))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def poly_outline(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        for i in range(len(pts)):
            p0 = pts[i]
            p1 = pts[(i + 1) % len(pts)]
            self.line(p0[0], p0[1], p1[0], p1[1], col)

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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w03-cav-stm (2x3 = 32x48, Class A)
# Cluster of ridged cream-and-stone limestone stalagmites dripping pale mineral sheen.
# ---------------------------------------------------------------------------
def make_cav_stm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    crm = R["cream"]
    stw = R["straw"]
    stn = R["stone"]
    kur = R["kuro"]
    gls = R["glass"]
    asp = R["asphalt"]
    whi = R["white"]

    # Wet flowstone cave-floor base & tiny drip puddle (x=3..28, y=35..45)
    c.ellipse(16.0, 41.0, 12.5, 4.2, kur[1])
    c.ellipse(15.5, 40.2, 11.5, 3.4, stn[2])
    c.ellipse(15.0, 39.8, 9.5, 2.5, crm[3])
    c.hline(17, 23, 42, gls[4])
    c.px(19, 42, gls[6])

    def draw_stalagmite(cx: int, y_top: int, y_bot: int, r_base: float) -> None:
        h = max(1, y_bot - y_top)
        # Outer dark stone silhouette pass
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / h
            # Stacked dripstone bell tiers
            tier_bulge = 0.55 * math.sin(t * math.pi * 5.0) ** 2
            rad = 1.1 + (r_base - 1.1) * (t ** 0.78) + tier_bulge
            x0 = int(round(cx - rad - 1))
            x1 = int(round(cx + rad + 1))
            c.hline(x0, x1, y, kur[1])

        # Shaded tiered limestone body pass
        for y in range(y_top + 1, y_bot):
            t = (y - y_top) / h
            tier_bulge = 0.55 * math.sin(t * math.pi * 5.0) ** 2
            rad = 1.0 + (r_base - 1.0) * (t ** 0.78) + tier_bulge
            x0 = int(round(cx - rad))
            x1 = int(round(cx + rad))
            is_lip = ((y - y_top) % 6 == 0)
            for x in range(x0, x1 + 1):
                rel = (x - cx) / max(rad, 0.8)
                if is_lip and rel < 0.35:
                    col = stw[2]
                elif rel < -0.35:
                    col = crm[5]
                elif rel < 0.15:
                    col = crm[4]
                elif rel < 0.55:
                    col = stw[3]
                else:
                    col = stn[2]
                c.px(x, y, col)
        # Rounded wet calcite dome cap at top (3/4 top surface)
        c.ellipse(cx, y_top + 1.5, 1.4, 1.2, crm[6])

    # Back-right medium spire, tall main center-left spire, front-left short cone
    draw_stalagmite(22, 13, 41, 4.5)
    draw_stalagmite(13, 4, 42, 5.8)
    draw_stalagmite(8, 24, 43, 3.5)

    # Glistening wet mineral sheen drips AFTER outlining
    for hx, hy in [(12, 5), (11, 11), (11, 18), (10, 26), (21, 14), (20, 21), (7, 25)]:
        c.px(hx, hy, whi[6])
        c.px(hx, hy + 1, gls[6])

    c.shadow_under(16.5, 43.0, 12.8, 3.2, asp[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w03-cav-pil (2x4 = 32x64, Class A)
# Massive fluted cavern limestone column formed by fused stalactite and stalagmite.
# ---------------------------------------------------------------------------
def make_cav_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    crm = R["cream"]
    stw = R["straw"]
    stn = R["stone"]
    kur = R["kuro"]
    gls = R["glass"]
    asp = R["asphalt"]
    whi = R["white"]

    # Broad stepped 3/4 flowstone pedestal skirt at cave floor (y=52..61)
    c.ellipse(16.0, 57.5, 13.0, 4.2, kur[1])
    c.ellipse(16.0, 56.8, 12.0, 3.5, stn[2])
    c.ellipse(15.5, 55.8, 10.2, 2.8, crm[3])

    # Upper ceiling rock collar (3/4 cavern ceiling root, y=1..6)
    c.ellipse(16.0, 4.0, 12.5, 3.0, kur[1])
    c.ellipse(16.0, 3.8, 11.5, 2.3, stn[2])

    # Hourglass Fused Stalactite-Stalagmite Fluted Column (y=4..57)
    # Outline pass
    for y in range(4, 58):
        # Hourglass waist near y=29
        dy = (y - 29.0) / 27.0
        rad = 5.2 + 5.8 * (dy * dy) + 0.4 * math.sin(y * 0.7)
        c.hline(int(round(16.0 - rad - 1)), int(round(16.0 + rad + 1)), y, kur[1])

    # Fluted limestone body pass (vertical organ-pipe draperies)
    for y in range(4, 57):
        dy = (y - 29.0) / 27.0
        rad = 5.0 + 5.6 * (dy * dy) + 0.4 * math.sin(y * 0.7)
        x0 = int(round(16.0 - rad))
        x1 = int(round(16.0 + rad))
        for x in range(x0, x1 + 1):
            rel = (x - 16.0) / max(rad, 1.0)
            flute = math.sin((x - 6) * 1.45)
            if flute < -0.55:
                # Deep vertical flute groove
                col = stw[2] if rel < 0 else stn[1]
            elif rel < -0.4:
                col = crm[6] if flute > 0.2 else crm[5]
            elif rel < 0.15:
                col = crm[4] if flute > 0.0 else stw[3]
            elif rel < 0.6:
                col = stw[2]
            else:
                col = stn[2]
            c.px(x, y, col)

    # Hanging stalactite icicle tips around upper drapery & waist (x=7..24)
    for ix, iy0, iy1, hi_c in [(8, 7, 17, crm[5]), (12, 10, 23, crm[6]), (20, 10, 22, stw[3]), (23, 7, 16, stn[3])]:
        c.vline(ix, iy0, iy1, hi_c)
        c.px(ix, iy1 + 1, kur[1])

    # Wet mineral sheen & water droplets AFTER outlining
    for hx, hy in [(12, 15), (12, 23), (13, 30), (11, 39), (10, 48), (16, 28)]:
        c.px(hx, hy, whi[6])
        c.px(hx, hy + 1, gls[6])

    c.shadow_under(16.5, 59.5, 13.2, 3.2, asp[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w03-cav-flw (3x3 = 48x48, Class A)
# Rippled amber-and-cream drapery of wet cave flowstone formations.
# ---------------------------------------------------------------------------
def make_cav_flw() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cha = R["cha"]
    org = R["orange"]
    flw = R["floorwood"]
    crm = R["cream"]
    stn = R["stone"]
    kur = R["kuro"]
    wd = R["wood"]
    asp = R["asphalt"]
    whi = R["white"]

    # Backing Dark Cavern Rock Cliff with 6px 3/4 Upper Ledge Plane (x=4..43, y=3..43)
    rock_back = [
        (10, 4), (26, 3), (38, 5), (43, 11), (43, 39),
        (37, 44), (10, 44), (4, 39), (5, 11),
    ]
    c.poly(rock_back, kur[1])
    c.poly([(10, 4), (26, 3), (38, 5), (41, 9), (36, 11), (11, 11), (7, 9)], stn[3])
    c.poly([(11, 5), (25, 4), (34, 6), (31, 9), (12, 9)], cha[6])
    c.hline(11, 36, 10, crm[5])  # top flowstone lip

    # Three Cascading Tiers of Bulbous Organ-Pipe Amber Flowstone Curtains
    tiers = [
        # (y_top, y_bot, x_left, x_right, lobe_w)
        (30, 43, 7, 40, 5),   # bottom broad rimstone cascade
        (19, 33, 9, 38, 4),   # middle drapery cascade
        (9, 22, 11, 36, 4),   # upper bacon-drapery cascade
    ]
    for t_idx, (yt, yb, xl, xr, lw) in enumerate(tiers):
        # 3/4 top shelf of each cascade tier
        c.ellipse((xl + xr) / 2.0, yt + 1.5, (xr - xl) / 2.0, 2.2, crm[5] if t_idx == 2 else cha[6])
        n_lobes = max(3, (xr - xl) // lw)
        for li in range(n_lobes):
            lx0 = xl + li * lw
            lx1 = min(xr, lx0 + lw)
            drop = (li * 7 + t_idx * 3) % 3
            lyb = yb + drop - 1
            # Rounded drapery lobe
            c.rect(lx0, yt + 1, lx1, lyb - 1, cha[4])
            c.vline(lx0, yt + 1, lyb - 1, wd[1])  # flute shadow crease
            if lx0 + 1 <= lx1:
                c.vline(lx0 + 1, yt + 1, lyb - 2, crm[5] if li < n_lobes // 2 + 1 else cha[6])
            if lx0 + 2 <= lx1:
                c.vline(lx0 + 2, yt + 1, lyb - 1, org[4] if (li + t_idx) % 2 == 0 else flw[4])
            if lx1 > lx0 + 2:
                c.vline(lx1, yt + 2, lyb - 1, cha[2])
            # Rounded drip tip at bottom of lobe
            c.hline(lx0 + 1, max(lx0 + 1, lx1 - 1), lyb, wd[1])
            c.px(lx0 + 1, lyb - 1, cha[5])

    c.poly_outline(rock_back, kur[0])

    # Wet calcite specular glints & mineral droplets AFTER outlining
    for hx, hy in [(13, 12), (17, 14), (22, 11), (15, 22), (24, 24), (30, 21), (12, 33), (20, 35), (29, 34)]:
        c.px(hx, hy, whi[6])
        c.px(hx, hy + 1, crm[6])

    c.shadow_under(24.5, 44.0, 20.0, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w03-cav-pol (3x2 = 48x32, Class B)
# Shallow scalloped rimstone cave pool holding crystal-clear cyan subterranean water.
# ---------------------------------------------------------------------------
def make_cav_pol() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    crm = R["cream"]
    stw = R["straw"]
    cha = R["cha"]
    wd = R["wood"]
    tel = R["teal"]
    gls = R["glass"]
    stn = R["stone"]
    kur = R["kuro"]
    asp = R["asphalt"]
    whi = R["white"]

    def rimstone_basin(cx: float, cy: float, rx: float, ry: float, wall_h: int) -> None:
        # Fluted vertical front travertine dam wall
        for dy in range(wall_h, 0, -1):
            c.ellipse(cx, cy + dy, rx + 0.6, ry + 0.5, wd[1] if dy == wall_h else cha[3])
        # Fluted vertical ridges along front dam face
        for fx in range(int(cx - rx + 2), int(cx + rx - 1), 3):
            fy = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - ((fx - cx) / rx) ** 2))))
            c.vline(fx, fy, fy + wall_h - 1, stw[4])
            c.vline(fx + 1, fy, fy + wall_h - 1, cha[2])
        # Scalloped 3/4 rimstone lip
        c.ellipse(cx, cy, rx + 0.5, ry + 0.4, wd[1])
        c.ellipse(cx, cy, rx - 0.3, ry - 0.3, crm[5])
        # Crystal-clear cyan subterranean pool interior
        c.ellipse(cx, cy + 0.2, rx - 2.0, ry - 1.5, tel[1])
        c.ellipse(cx, cy + 0.4, rx - 2.8, ry - 2.0, tel[3])
        c.ellipse(cx - 0.6, cy + 0.5, rx - 4.5, max(1.5, ry - 2.8), gls[5])

    # Upper-right feeding terraced gour pool + broad foreground gour pool
    rimstone_basin(30.0, 10.5, 13.0, 5.5, 4)
    rimstone_basin(21.0, 17.5, 17.0, 7.2, 5)

    # Small wet stalagmite nubs on back-left & right rim
    for nx, ny_t, ny_b in [(8, 8, 14), (41, 10, 17)]:
        c.poly([(nx - 2, ny_b), (nx, ny_t), (nx + 2, ny_b)], crm[4])
        c.vline(nx - 1, ny_t + 1, ny_b, crm[6])
        c.line(nx - 2, ny_b, nx, ny_t, wd[1])
        c.line(nx + 2, ny_b, nx, ny_t, wd[1])

    # Crisp water ripple rings & specular glints AFTER outlining
    c.hline(14, 19, 17, gls[6])
    c.hline(22, 26, 20, whi[6])
    c.hline(27, 32, 10, gls[6])
    c.px(29, 10, whi[6])
    c.px(16, 17, whi[6])

    c.shadow_under(24.0, 27.0, 20.5, 3.5, asp[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w03-cav-qtz (2x3 = 32x48, Class A)
# Prismatic cluster of glowing cyan-teal cave crystals erupting from dark rock.
# ---------------------------------------------------------------------------
def make_cav_qtz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    gls = R["glass"]
    tel = R["teal"]
    kur = R["kuro"]
    stn = R["stone"]
    asp = R["asphalt"]
    whi = R["white"]

    # Dark Cavern Basalt-Limestone Matrix Base bathed in cyan bounce light (y=30..45)
    c.ellipse(16.0, 40.5, 12.8, 4.5, kur[0])
    base_rock = [(4, 37), (10, 32), (22, 32), (28, 37), (27, 43), (16, 45), (5, 43)]
    c.poly(base_rock, kur[2])
    c.poly([(6, 36), (11, 33), (21, 33), (25, 37), (16, 39)], tel[1])  # cyan bounce-lit top plane
    c.poly_outline(base_rock, kur[0])

    def draw_hex_crystal(
        bx: int,
        by: int,
        tx: int,
        ty: int,
        hw: int,
    ) -> list[tuple[int, int]]:
        """Draw a faceted hexagonal crystal prism with pyramidal cap; returns highlight coords."""
        # Direction & perpendicular
        dx = tx - bx
        dy = ty - by
        ln = max(1.0, math.hypot(dx, dy))
        px_u = -dy / ln
        py_u = dx / ln
        # Shoulder below pyramidal tip
        sx = int(round(tx - dx * 0.22))
        sy = int(round(ty - dy * 0.22))

        bl = (int(round(bx - px_u * hw)), int(round(by - py_u * hw)))
        br = (int(round(bx + px_u * hw)), int(round(by + py_u * hw)))
        sl = (int(round(sx - px_u * hw)), int(round(sy - py_u * hw)))
        sr = (int(round(sx + px_u * hw)), int(round(sy + py_u * hw)))
        sm = (sx, sy + 2)
        bm = (bx, by + 1)
        tip = (tx, ty)

        # Left sunlit shaft facet, right shaded shaft facet, pyramidal left/right termination facets
        c.poly([bl, sl, sm, bm], tel[4])
        c.poly([bm, sm, sr, br], gls[3])
        c.poly([sl, tip, sm], gls[6])
        c.poly([sm, tip, sr], tel[3])

        # Dark teal-sapphire crystal outline FIRST
        c.poly_outline([bl, sl, tip, sr, br, bm], tel[0])
        return [tip, sl, sm, bm]

    # 5 Splayed Prismatic Crystals (back -> main tall -> foreground)
    hi_pts: list[tuple[int, int]] = []
    hi_pts.extend(draw_hex_crystal(10, 35, 4, 13, 3))    # leaning left crystal
    hi_pts.extend(draw_hex_crystal(21, 35, 27, 11, 3))   # leaning right crystal
    hi_pts.extend(draw_hex_crystal(15, 36, 15, 3, 4))    # towering central prism
    hi_pts.extend(draw_hex_crystal(10, 40, 7, 25, 3))    # foreground left shard
    hi_pts.extend(draw_hex_crystal(21, 40, 24, 24, 3))   # foreground right shard

    # Foreground dark rock teeth gripping crystal bases
    for rx, ry in [(7, 41), (15, 42), (23, 41)]:
        c.poly([(rx - 3, ry + 2), (rx, ry - 2), (rx + 3, ry + 2)], kur[2])
        c.px(rx, ry - 1, tel[2])

    # Radiant internal facet-ridge highlights & apex sparkles DRAWN AFTER OUTLINING!
    c.line(15, 5, 15, 34, whi[6])
    c.line(14, 7, 14, 28, gls[6])
    c.line(5, 15, 9, 32, gls[6])
    c.line(26, 13, 22, 31, tel[5])
    c.line(8, 26, 10, 37, whi[6])
    c.line(23, 25, 21, 37, gls[6])
    for hx, hy in [(15, 4), (13, 10), (5, 14), (26, 12), (7, 26), (24, 25)]:
        c.px(hx, hy, whi[6])

    c.shadow_under(16.5, 42.5, 13.0, 3.2, asp[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w03-cav-amb (2x2 = 32x32, Class B)
# Chunky translucent golden-orange calcite crystals studded on grey limestone.
# ---------------------------------------------------------------------------
def make_cav_amb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    org = R["orange"]
    rft = R["rooftile"]
    flw = R["floorwood"]
    cha = R["cha"]
    stn = R["stone"]
    kur = R["kuro"]
    asp = R["asphalt"]
    whi = R["white"]

    # Grey Cavern Limestone Matrix Base (x=3..28, y=16..28)
    rock = [(4, 20), (11, 16), (22, 16), (28, 20), (27, 26), (16, 28), (5, 26)]
    c.poly(rock, stn[2])
    c.poly([(6, 20), (12, 17), (21, 17), (25, 20), (16, 23)], stn[4])
    c.poly_outline(rock, kur[1])

    def calcite_rhomb(x0: int, y0: int, w: int, h: int, skew: int) -> None:
        """Draw a chunky 3/4 rhombohedral golden calcite crystal block."""
        top_f = [(x0 + skew, y0), (x0 + w + skew, y0 + 1), (x0 + w, y0 + 4), (x0, y0 + 3)]
        left_f = [(x0, y0 + 3), (x0 + w // 2 + 1, y0 + 4), (x0 + w // 2 + 1, y0 + h), (x0, y0 + h - 2)]
        right_f = [(x0 + w // 2 + 1, y0 + 4), (x0 + w, y0 + 4), (x0 + w, y0 + h - 1), (x0 + w // 2 + 1, y0 + h)]
        c.poly(left_f, org[4])
        c.poly(right_f, org[2])
        c.poly(top_f, org[5])
        c.poly_outline(
            [(x0 + skew, y0), (x0 + w + skew, y0 + 1), (x0 + w, y0 + 4), (x0 + w, y0 + h - 1), (x0 + w // 2 + 1, y0 + h), (x0, y0 + h - 2), (x0, y0 + 3)],
            cha[1],
        )

    # Cluster of 4 interlocking chunky golden-orange calcite rhombohedrons
    calcite_rhomb(6, 9, 7, 13, 2)
    calcite_rhomb(18, 10, 7, 12, -1)
    calcite_rhomb(11, 4, 8, 17, 1)
    calcite_rhomb(13, 14, 7, 11, 1)

    # Internal golden cleavage glow & crisp facet-edge highlights AFTER outlining
    for lx, ly0, ly1 in [(15, 8, 19), (9, 12, 20), (21, 13, 20), (16, 17, 23)]:
        c.vline(lx, ly0, ly1, org[5])
    for hx, hy in [(12, 5), (14, 7), (15, 8), (8, 10), (20, 11), (14, 15), (16, 17)]:
        c.px(hx, hy, whi[6])
    c.px(13, 6, rft[6])
    c.px(17, 16, flw[5])

    c.shadow_under(16.5, 27.5, 13.0, 2.8, asp[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w03-cav-bat (2x2 = 32x32, Class B)
# Dark cave-floor mound of guano dotted with pale tiny bones and glowing cave fungi.
# ---------------------------------------------------------------------------
def make_cav_bat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    sol = R["soil"]
    dwd = R["darkwood"]
    ear = R["earth"]
    crm = R["cream"]
    stw = R["straw"]
    stn = R["stone"]
    kur = R["kuro"]
    tel = R["teal"]
    fol = R["foliage"]
    asp = R["asphalt"]
    whi = R["white"]

    # Cave stone rim & dark textured guano mound (x=3..28, y=8..28)
    c.ellipse(16.0, 23.0, 12.5, 5.2, stn[1])
    mound_bot = [(4, 23), (7, 15), (13, 9), (19, 9), (25, 15), (28, 23), (23, 27), (9, 27)]
    c.poly(mound_bot, dwd[1])
    c.poly([(6, 22), (9, 14), (14, 10), (18, 10), (23, 15), (25, 22), (16, 25)], sol[1])
    c.poly([(8, 19), (11, 13), (15, 10), (19, 13), (18, 19), (12, 21)], sol[2])
    c.ellipse(15.0, 12.0, 3.5, 1.8, ear[1])
    c.poly_outline(mound_bot, dwd[0])

    # Tiny Bleached Prehistoric Bat/Rodent Skulls & Delicate Wing Bones scattered on mound
    # Tiny skull 1 (left)
    c.rect(10, 17, 12, 18, crm[5])
    c.px(11, 18, dwd[0])
    c.px(10, 17, whi[6])
    # Tiny rib/wing fragments
    c.line(15, 20, 18, 22, crm[5])
    c.line(16, 23, 20, 21, stw[4])
    c.line(13, 14, 16, 15, crm[4])
    c.rect(20, 17, 21, 18, crm[5])

    # Glowing Bioluminescent Cyan-Emerald Cave Fungi Sprouts (drawn AFTER mound outline!)
    fungi = [(8, 21), (18, 13), (23, 20), (13, 24)]
    for fx, fy in fungi:
        c.vline(fx, fy, fy + 2, tel[3])
        c.hline(fx - 1, fx + 1, fy - 1, tel[4])
        c.px(fx, fy - 2, fol[6])
        c.px(fx - 1, fy - 1, whi[6])

    c.shadow_under(16.5, 26.8, 13.0, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w03-cav-msh (2x2 = 32x32, Class B)
# Delicate pale-blue luminescent cavern mushrooms sprouting around wet stalagmites.
# ---------------------------------------------------------------------------
def make_cav_msh() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    stn = R["stone"]
    kur = R["kuro"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Wet cave floor rock & twin damp stalagmite nubs (x=3..28, y=14..28)
    c.ellipse(16.0, 24.0, 12.5, 4.5, kur[1])
    c.ellipse(16.0, 23.2, 11.2, 3.6, stn[2])
    # Wet limestone stalagmite nubs on left-back & right-back
    for sx, sy_t in [(8, 14), (24, 15)]:
        nub = [(sx - 3, 24), (sx - 1, sy_t), (sx + 1, sy_t), (sx + 3, 24)]
        c.poly(nub, crm[3])
        c.vline(sx - 1, sy_t + 1, 23, crm[5])
        c.poly_outline(nub, kur[1])
    c.px(11, 25, mos[3])
    c.px(20, 25, mos[4])

    def glow_mushroom(bx: int, by: int, cx_cap: int, cy_cap: int, rx: int, ry: int) -> None:
        # Slender curved translucent stem
        c.line(bx + 1, by, cx_cap + 1, cy_cap + 1, nav[1])
        c.line(bx, by, cx_cap, cy_cap + 1, cwh[4])
        # Underneath gill glow
        c.hline(cx_cap - rx + 1, cx_cap + rx - 1, cy_cap + 1, gls[5])
        # 3/4 Bell/Parasol luminescent blue cap
        cap_pts = [
            (cx_cap - rx, cy_cap + 1),
            (cx_cap - rx + 1, cy_cap - ry + 1),
            (cx_cap, cy_cap - ry),
            (cx_cap + rx - 1, cy_cap - ry + 1),
            (cx_cap + rx, cy_cap + 1),
        ]
        c.poly(cap_pts, blu[3])
        c.poly(
            [
                (cx_cap - rx + 1, cy_cap),
                (cx_cap - rx + 1, cy_cap - ry + 1),
                (cx_cap, cy_cap - ry),
                (cx_cap + 1, cy_cap),
            ],
            blu[5],
        )
        c.poly_outline(cap_pts, nav[1])

    # 4 Graceful Luminescent Pale-Blue Cavern Mushrooms
    glow_mushroom(15, 24, 15, 9, 5, 4)    # tall main center mushroom
    glow_mushroom(12, 24, 10, 15, 4, 3)   # medium left mushroom
    glow_mushroom(19, 24, 21, 13, 4, 3)   # medium right mushroom
    glow_mushroom(16, 26, 17, 20, 3, 2)   # small front mushroom

    # Radiant pale-blue crown luminescence & spore sparkles AFTER outlining!
    for gx, gy in [(14, 6), (15, 6), (13, 7), (9, 13), (20, 11), (16, 19)]:
        c.px(gx, gy, gls[6])
    for wx, wy in [(14, 6), (9, 13), (20, 11), (17, 19), (6, 10), (25, 9)]:
        c.px(wx, wy, whi[6])

    c.shadow_under(16.5, 26.8, 13.0, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w03-cav-brn (3x3 = 48x48, Class A)
# Tall cave boulder scarred with deep parallel prehistoric cave-bear claw marks.
# ---------------------------------------------------------------------------
def make_cav_brn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    pav = R["pavement"]
    kur = R["kuro"]
    crm = R["cream"]
    stw = R["straw"]
    sol = R["soil"]
    wd = R["wood"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Tall Rugged 3/4 Cavern Dolomite-Limestone Boulder (x=5..42, y=4..43)
    boulder = [
        (12, 4), (27, 3), (38, 6), (42, 13), (42, 38),
        (37, 43), (11, 43), (5, 38), (5, 13), (8, 7),
    ]
    c.poly(boulder, stn[2])
    # 8px-deep 3/4 Craggy Top Plane (y=4..12)
    top_p = [(12, 4), (27, 3), (38, 6), (40, 11), (34, 13), (12, 13), (7, 10)]
    c.poly(top_p, stn[4])
    c.poly([(12, 4), (26, 4), (31, 9), (26, 12), (12, 12), (8, 9)], stn[5])
    c.hline(12, 34, 13, stn[6])  # crisp 1px front lip
    c.hline(11, 35, 14, stn[1])

    # Left sunlit cheek & right shaded cheek of front boulder face
    c.poly([(6, 11), (13, 13), (13, 41), (6, 38)], pav[4])
    c.poly([(35, 12), (41, 13), (41, 38), (35, 41)], stn[1])
    c.poly_outline(boulder, kur[1])

    # Primary Set of 4 Deep Parallel Diagonal Cave-Bear Claw Marks (x=14..33, y=16..34)
    for idx in range(4):
        ox = idx * 4
        x0, y0 = 15 + ox, 16 + (idx % 2)
        x1, y1 = 21 + ox, 33 + (idx % 2)
        # Freshly gouged pale chalky limestone rim on bottom-left/right of furrow
        c.line(x0 + 1, y0, x1 + 1, y1, crm[5])
        c.line(x0 - 1, y0 + 1, x1 - 1, y1 + 1, stn[4])
        # Deep dark claw furrow
        c.line(x0, y0, x1, y1, kur[0])
        c.line(x0, y0 + 1, x1, y1 + 1, sol[0])
        c.px(x0 + 1, y0 + 1, crm[6])

    # Secondary shorter horizontal rake scar near lower-left (x=10..20, y=31..37)
    for sy_off in (0, 3, 6):
        c.line(10, 31 + sy_off, 18, 29 + sy_off, kur[1])
        c.line(10, 32 + sy_off, 18, 30 + sy_off, crm[4])

    # Small gnawed prehistoric marrow bone & cave moss at boulder base
    c.line(16, 42, 23, 43, wd[1])
    c.line(16, 41, 23, 42, crm[5])
    c.px(15, 41, whi[6])
    c.px(24, 42, crm[6])
    for mx, my in [(9, 41), (31, 42), (38, 40)]:
        c.px(mx, my, mos[3])
        c.px(mx - 1, my - 1, mos[5])

    c.shadow_under(24.5, 43.8, 20.0, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w03-cav-pit (3x2 = 48x32, Class B, decal=True)
# Ragged limestone sinkhole opening ringed by stalagmite nubs and hanging roots.
# ---------------------------------------------------------------------------
def make_cav_pit() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (FLAT FLOOR SINKHOLE OPENING DECAL)
    stn = R["stone"]
    kur = R["kuro"]
    ink = R["ink"]
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    ced = R["cedar"]
    mos = R["moss"]

    # Ragged karst limestone floor collar around sinkhole (1-2px ground-hugging rim)
    outer_rim = [
        (11, 3), (25, 2), (38, 4), (45, 10), (45, 20),
        (39, 27), (25, 29), (10, 27), (3, 21), (3, 10),
    ]
    c.poly(outer_rim, stn[2])
    c.poly([(12, 4), (25, 3), (37, 5), (43, 11), (42, 19), (37, 25), (11, 25), (5, 19), (5, 11)], stn[4])
    c.poly_outline(outer_rim, kur[1])

    # Deep Karst Sinkhole Mouth (x=7..40, y=6..25)
    pit_mouth = [
        (12, 6), (25, 5), (36, 7), (41, 12), (40, 20),
        (34, 24), (23, 25), (12, 24), (7, 19), (7, 11),
    ]
    # Pitch-dark subterranean abyss (using kuro[0] #0d141f & ink[0] #101722, ZERO #000000!)
    c.poly(pit_mouth, kur[0])

    # Visible 3/4 Northern Inner Vertical Limestone Cliff Wall descending into darkness (y=6..18)
    north_wall = [
        (12, 6), (25, 5), (36, 7), (40, 11),
        (38, 16), (25, 14), (11, 16), (8, 11),
    ]
    c.poly(north_wall, kur[2])
    c.poly([(12, 6), (25, 5), (35, 7), (34, 11), (24, 10), (12, 11)], stn[2])
    # Vertical karst fissures on inner cliff wall
    for vx in (14, 20, 27, 33):
        c.vline(vx, 7, 15, kur[0])
        c.vline(vx + 1, 7, 12, stn[3])
    # Deeper abyss core below north cliff
    c.ellipse(24.0, 19.5, 13.0, 4.8, ink[0])
    c.poly_outline(pit_mouth, kur[0])

    # Twisted Pale-Brown Prehistoric Roots dangling over northern sinkhole lip into the pit
    roots = [
        [(16, 4), (17, 8), (16, 13), (18, 17)],
        [(25, 3), (24, 8), (26, 13), (25, 18)],
        [(32, 5), (31, 9), (33, 14)],
    ]
    for r_pts in roots:
        for i in range(len(r_pts) - 1):
            x0, y0 = r_pts[i]
            x1, y1 = r_pts[i + 1]
            c.line(x0 + 1, y0, x1 + 1, y1, wd[1])
            c.line(x0, y0, x1, y1, ced[4] if i == 0 else wd[4])

    # Ring of Jagged Cream Stalagmite Nubs & Teeth around sinkhole edge
    for nx, ny, up in [(9, 19, True), (15, 24, True), (23, 25, True), (32, 24, True), (39, 19, True), (11, 7, False), (36, 8, False)]:
        dy = -3 if up else 3
        c.poly([(nx - 1, ny), (nx + 1, ny), (nx, ny + dy)], crm[4])
        c.px(nx, ny + (dy // 2), crm[6])

    c.px(8, 9, mos[4])
    c.px(39, 23, mos[3])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w03-cav-stm", 2, 3, "Class A", make_cav_stm),
    ("ph-w03-cav-pil", 2, 4, "Class A", make_cav_pil),
    ("ph-w03-cav-flw", 3, 3, "Class A", make_cav_flw),
    ("ph-w03-cav-pol", 3, 2, "Class B", make_cav_pol),
    ("ph-w03-cav-qtz", 2, 3, "Class A", make_cav_qtz),
    ("ph-w03-cav-amb", 2, 2, "Class B", make_cav_amb),
    ("ph-w03-cav-bat", 2, 2, "Class B", make_cav_bat),
    ("ph-w03-cav-msh", 2, 2, "Class B", make_cav_msh),
    ("ph-w03-cav-brn", 3, 3, "Class A", make_cav_brn),
    ("ph-w03-cav-pit", 3, 2, "Class B (decal)", make_cav_pit),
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


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 336, 368
    stage_box_h = 264
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH03 Volcanic, Fossil & Tar - Batch ph03_b07 Limestone Caverns, Speleothems & Crystals (4x QA | prehistoric.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_box_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 16
        iy = y0 + cell_h - sh - 14
        if iy - 4 <= stage_y + sp4.height:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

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
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
