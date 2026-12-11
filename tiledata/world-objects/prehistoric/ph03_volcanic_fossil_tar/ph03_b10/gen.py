#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH03 batch ph03_b10.

Slug: ph03_volcanic_fossil_tar / Batch: ph03_b10
Title: 화산재 균열·용암 웅덩이 데칼·화석 발자국·뼈 조각 산포 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
Perspective: Flat 3/4 RPG floor decals (all 10 items decal=True; ember/lava/obsidian highlights AFTER outline)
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w03-dec-lav (3x2 = 48x32, Class B, decal=True)
# Glowing molten orange-yellow lava puddle crusted around dark basalt edges.
# ---------------------------------------------------------------------------
def make_dec_lav() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    asp = R["asphalt"]
    red = R["red"]
    org = R["orange"]
    rft = R["rooftile"]
    whi = R["white"]

    # Ragged cooled dark basalt crust collar hugging ground
    crust = [
        (10, 4), (24, 3), (38, 4), (44, 9), (45, 19),
        (39, 26), (25, 28), (11, 27), (4, 21), (3, 11),
    ]
    c.poly(crust, kur[1])
    c.poly([(11, 5), (24, 4), (37, 5), (42, 10), (42, 18), (37, 24), (12, 25), (6, 19), (5, 11)], asp[2])
    c.poly_outline(crust, kur[0])

    # Molten Lava Basin with 2px visible 3/4 northern cooled-rock inner rim
    lava_rim = [
        (12, 7), (24, 6), (36, 7), (40, 12),
        (39, 20), (33, 24), (15, 24), (8, 19), (8, 12),
    ]
    c.poly(lava_rim, kur[0])
    lava_pool = [
        (12, 9), (24, 8), (36, 9), (39, 13),
        (38, 20), (32, 23), (15, 23), (9, 19), (9, 13),
    ]
    c.poly(lava_pool, red[2])
    c.ellipse(23.5, 16.0, 12.5, 5.5, red[4])
    c.ellipse(23.0, 16.2, 9.5, 4.0, org[4])
    c.ellipse(21.5, 16.0, 6.0, 2.5, org[5])

    # Floating dark cooled pahoehoe crust rafts on molten surface
    c.rect(28, 15, 31, 16, kur[1])
    c.rect(13, 17, 15, 18, kur[1])

    # Incandescent yellow-white magma blisters & rim glow DRAWN AFTER OUTLINING!
    c.ellipse(20.0, 15.5, 2.5, 1.3, rft[6])
    c.px(20, 15, whi[6])
    c.px(21, 15, whi[6])
    c.disk(33.0, 18.0, 1.4, org[5])
    c.px(33, 18, rft[6])
    for gx, gy in [(12, 11), (24, 8), (35, 10), (17, 22), (30, 22)]:
        c.px(gx, gy, org[4])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w03-dec-ash (3x2 = 48x32, Class B, decal=True)
# Soft charcoal volcanic ash drift scattered with pale pumice pebbles.
# ---------------------------------------------------------------------------
def make_dec_ash() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    pav = R["pavement"]
    tar = R["tarmac"]
    stn = R["stone"]
    cwh = R["coolwhite"]

    # Wind-drifted charcoal volcanic ash blanket
    drift = [
        (11, 5), (26, 3), (39, 6), (45, 12), (44, 21),
        (37, 27), (21, 28), (9, 26), (3, 19), (4, 11),
    ]
    c.poly(drift, asp[1])
    c.poly([(12, 6), (26, 5), (38, 7), (42, 13), (41, 20), (35, 25), (11, 24), (6, 18), (6, 11)], tar[1])
    c.poly_outline(drift, asp[0])

    # Curved wind-blown volcanic ash ripple crests & troughs
    for ry, x_s, x_e in [(9, 12, 34), (13, 8, 39), (17, 10, 40), (21, 13, 36)]:
        c.line(x_s, ry, (x_s + x_e) // 2, ry - 1, pav[3])
        c.line((x_s + x_e) // 2, ry - 1, x_e, ry + 1, pav[2])
        c.line(x_s + 2, ry + 1, x_e - 2, ry + 2, asp[1])

    # Scattered pitted pale-grey volcanic pumice pebbles resting in ash
    pumices = [(13, 11, 2), (28, 10, 2), (21, 16, 3), (35, 18, 2), (14, 21, 2), (27, 23, 2)]
    for px_c, py_c, pr in pumices:
        c.ellipse(px_c, py_c + 0.5, pr + 0.5, max(1.2, pr - 0.3), asp[0])
        c.ellipse(px_c, py_c, pr, max(1.0, pr - 0.5), stn[4])
        c.px(px_c - 1, py_c - 1 if pr >= 3 else py_c, cwh[4])
        c.px(px_c + 1, py_c, stn[2])  # porous pumice pit
    return c


# ---------------------------------------------------------------------------
# 3. ph-w03-dec-sul (2x2 = 32x32, Class B, decal=True)
# Bright yellow sulfur-stained stone patch around tiny steaming pinhole cracks.
# ---------------------------------------------------------------------------
def make_dec_sul() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    tar = R["tarmac"]
    yel = R["yellow"]
    rft = R["rooftile"]
    org = R["orange"]
    cwh = R["coolwhite"]

    # Flat volcanic rock patch
    patch = [(8, 4), (22, 3), (28, 9), (28, 22), (22, 28), (9, 28), (3, 22), (3, 10)]
    c.poly(patch, kur[2])
    c.poly([(9, 5), (21, 5), (26, 10), (26, 21), (21, 26), (10, 26), (5, 21), (5, 10)], tar[2])
    c.poly_outline(patch, kur[0])

    # Concentric crystalline sulfur halos around 3 fumarole pinhole cracks
    vents = [(13, 13, 5.2), (21, 17, 4.4), (12, 21, 3.6)]
    for vx, vy, vr in vents:
        c.disk(vx, vy, vr, yel[2])
        c.disk(vx, vy, vr - 1.3, yel[4])
        c.disk(vx - 0.3, vy - 0.3, max(1.2, vr - 2.4), rft[6])

    # Tiny dark steaming pinhole vents & hairline fractures + sulfur glints AFTER outline!
    c.line(10, 12, 16, 14, kur[0])
    c.line(13, 11, 13, 16, kur[0])
    c.rect(20, 16, 22, 18, kur[0])
    c.rect(11, 20, 13, 21, kur[0])
    c.px(13, 13, org[3])
    c.px(21, 17, org[2])
    # Faint steam wisps & bright lemon-yellow crystal pips
    for sx, sy in [(13, 9), (14, 7), (21, 13), (22, 11)]:
        c.px(sx, sy, cwh[5])
    for yx, yy in [(11, 11), (15, 12), (19, 15), (10, 19)]:
        c.px(yx, yy, yel[5])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w03-dec-tar (2x2 = 32x32, Class B, decal=True)
# Glossy black tar splatter pooled over cracked stone.
# ---------------------------------------------------------------------------
def make_dec_tar() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    kur = R["kuro"]
    ink = R["ink"]
    kaw = R["kawara"]
    gls = R["glass"]
    cwh = R["coolwhite"]

    # Underlying flat cracked grey stone patch
    stone_p = [(8, 4), (23, 4), (28, 10), (28, 22), (22, 28), (9, 28), (3, 22), (4, 10)]
    c.poly(stone_p, stn[2])
    c.line(5, 11, 12, 14, kur[1])
    c.line(22, 8, 26, 13, kur[1])
    c.line(8, 24, 14, 21, kur[1])
    c.poly_outline(stone_p, kur[1])

    # Multi-lobed viscous dark-ink tar splatter (kuro[0] #0d141f & ink[0] #101722, zero #000000!)
    lobes = [
        (16.0, 16.0, 7.5, 5.8),
        (10.5, 13.5, 4.2, 3.2),
        (22.0, 14.0, 4.0, 3.0),
        (19.5, 21.0, 4.5, 3.2),
        (11.0, 20.5, 3.5, 2.6),
        (25.0, 19.0, 2.0, 1.6),
        (7.0, 17.0, 1.8, 1.5),
    ]
    for lx, ly, rx, ry in lobes:
        c.ellipse(lx, ly, rx, ry, kur[0])
    for lx, ly, rx, ry in lobes[:4]:
        c.ellipse(lx, ly - 0.3, max(1.2, rx - 1.2), max(1.0, ry - 1.0), ink[1])

    # Swollen Viscous Gas Bubble + Crisp Liquid Specular Crescent Highlights AFTER outlining!
    c.disk(15.0, 14.5, 3.2, ink[0])
    c.disk(14.8, 14.2, 2.3, kaw[2])
    c.px(13, 13, gls[5])
    c.px(14, 13, cwh[5])
    # Secondary tar blister & rim wet highlights
    c.disk(20.5, 18.5, 1.8, kaw[2])
    c.px(20, 18, gls[5])
    c.hline(10, 12, 11, kaw[4])
    c.hline(18, 20, 22, kaw[3])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w03-dec-bon (2x2 = 32x32, Class B, decal=True)
# Flat scatter of bleached rib fragments, teeth, and vertebrae on dirt.
# ---------------------------------------------------------------------------
def make_dec_bon() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ear = R["earth"]
    sol = R["soil"]
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    whi = R["white"]

    # Flat dusty prehistoric dirt patch
    dirt = [(8, 4), (22, 3), (28, 9), (28, 22), (22, 28), (9, 28), (3, 22), (4, 10)]
    c.poly(dirt, ear[0])
    c.poly([(9, 6), (21, 5), (26, 10), (25, 21), (21, 26), (10, 26), (5, 20), (6, 10)], ear[2])
    c.poly_outline(dirt, sol[0])

    # 1) Two Curved Broken Rib Arcs (upper-left & lower-center)
    for pts in [
        [(7, 13), (10, 9), (15, 8), (18, 10)],
        [(11, 23), (16, 25), (21, 24), (24, 21)],
    ]:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0 + 1, x1, y1 + 1, wd[1])
            c.line(x0, y0, x1, y1, crm[5])

    # 2) Articulated 3-Vertebra Spine Segment (center-left x=8..16, y=15..19)
    for vx in (9, 12, 15):
        c.rect(vx, 16, vx + 1, 18, crm[4])
        c.px(vx, 15, crm[6])      # neural spine process
        c.px(vx + 1, 19, wd[1])

    # 3) Jagged Jawbone Fragment with 3 Gleaming Serrated Teeth (right x=18..25, y=12..18)
    c.line(18, 16, 25, 14, wd[1])
    c.line(18, 15, 25, 13, stw[4])
    for tx, ty in [(19, 13), (21, 12), (23, 12)]:
        c.px(tx, ty + 1, crm[5])
        c.px(tx, ty, whi[6])  # bright tooth enamel tips AFTER outline!

    c.px(12, 8, whi[6])
    c.px(7, 20, stw[4])
    c.px(23, 8, crm[5])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w03-dec-obs (2x2 = 32x32, Class B, decal=True)
# Glinting black obsidian chips and flint flakes scattered over basalt.
# ---------------------------------------------------------------------------
def make_dec_obs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    tar = R["tarmac"]
    kur = R["kuro"]
    nav = R["navy"]
    gls = R["glass"]
    whi = R["white"]

    # Flat dark basalt scree patch
    base = [(8, 4), (23, 4), (28, 10), (28, 22), (22, 28), (9, 28), (3, 22), (4, 10)]
    c.poly(base, asp[1])
    c.poly([(9, 6), (22, 6), (26, 11), (25, 21), (21, 26), (10, 26), (5, 20), (6, 11)], tar[1])
    c.poly_outline(base, kur[0])

    # 6 Sharp Angular Obsidian Blades & Conchoidal Flakes
    shards = [
        [(8, 11), (14, 8), (13, 13), (9, 14)],
        [(18, 8), (24, 10), (21, 14), (17, 11)],
        [(13, 16), (19, 15), (21, 19), (14, 20)],
        [(6, 18), (11, 17), (10, 23), (6, 21)],
        [(18, 22), (25, 20), (24, 25), (19, 25)],
    ]
    for sh in shards:
        c.poly([(x, y + 1) for x, y in sh], kur[0])
        c.poly(sh, nav[0])
        c.line(sh[0][0], sh[0][1], sh[1][0], sh[1][1], gls[3])

    # Razor-sharp vitreous cyan-white obsidian edge glints AFTER outlining!
    for gx, gy in [(11, 9), (13, 8), (20, 9), (16, 16), (18, 15), (8, 18), (22, 21)]:
        c.px(gx, gy, gls[5])
    for wx, wy in [(12, 9), (17, 16), (21, 9), (23, 21)]:
        c.px(wx, wy, whi[6])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w03-dec-crk (3x2 = 48x32, Class B, decal=True)
# Radiating fractures across dark volcanic rock surface.
# ---------------------------------------------------------------------------
def make_dec_crk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    ink = R["ink"]
    stn = R["stone"]

    # Flat dark basalt pavement crust
    rock = [
        (10, 4), (25, 3), (39, 5), (45, 11), (44, 21),
        (38, 27), (23, 28), (9, 27), (3, 20), (4, 10),
    ]
    c.poly(rock, asp[1])
    c.poly([(11, 5), (25, 4), (38, 6), (42, 12), (41, 20), (36, 25), (11, 25), (6, 19), (6, 11)], tar[2])
    c.poly_outline(rock, kur[0])

    # Radiating Branching Volcanic Fracture Lines from central tectonic hub (23, 15)
    rays = [
        [(23, 15), (16, 11), (9, 7)],
        [(16, 11), (12, 13), (6, 13)],
        [(23, 15), (24, 9), (27, 5)],
        [(23, 15), (32, 11), (40, 8)],
        [(32, 11), (36, 15), (42, 16)],
        [(23, 15), (31, 19), (38, 24)],
        [(23, 15), (22, 21), (20, 26)],
        [(23, 15), (15, 19), (9, 23)],
    ]
    # Chipped sunlit lower-right rock bevel lip first
    for r_pts in rays:
        for i in range(len(r_pts) - 1):
            x0, y0 = r_pts[i]
            x1, y1 = r_pts[i + 1]
            c.line(x0 + 1, y0 + 1, x1 + 1, y1 + 1, kur[5])
    # Deep dark chasm cracks (kuro[0] & ink[0], zero #000000!)
    for r_pts in rays:
        for i in range(len(r_pts) - 1):
            x0, y0 = r_pts[i]
            x1, y1 = r_pts[i + 1]
            c.line(x0, y0, x1, y1, kur[0])
    c.rect(22, 14, 24, 16, ink[0])
    c.px(25, 16, stn[4])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w03-dec-shl (2x2 = 32x32, Class B, decal=True)
# Flat gravel scatter embedded with tiny spiral fossil shells.
# ---------------------------------------------------------------------------
def make_dec_shl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    flg = R["flagstone"]
    crm = R["cream"]
    kin = R["kinari"]
    stw = R["straw"]
    wd = R["wood"]
    kur = R["kuro"]
    whi = R["white"]

    # Flat limestone gravel & fossil-sand patch
    gravel = [(8, 4), (22, 3), (28, 9), (28, 22), (22, 28), (9, 28), (3, 22), (4, 10)]
    c.poly(gravel, stn[1])
    c.poly([(9, 5), (21, 5), (26, 10), (26, 21), (21, 26), (10, 26), (5, 21), (5, 10)], flg[2])
    c.poly_outline(gravel, kur[1])

    # Small gravel pebbles
    for px_x, px_y in [(8, 9), (23, 8), (24, 21), (8, 22), (16, 15)]:
        c.rect(px_x, px_y, px_x + 1, px_y + 1, stn[3])

    def micro_spiral_shell(cx: int, cy: int, r: int) -> None:
        c.disk(cx, cy, r + 0.5, wd[1])
        c.disk(cx, cy, r - 0.2, crm[4])
        # Tiny spiral coil inside shell
        c.px(cx, cy, wd[1])
        c.px(cx - 1, cy, crm[6])
        c.px(cx, cy - 1, crm[6])
        c.px(cx + 1, cy, stw[3])
        c.px(cx, cy + 1, stw[2])

    # 3 Tiny Spiral Fossil Shells + 2 Ribbed Scallop/Brachiopod Fan Shells
    micro_spiral_shell(12, 12, 3)
    micro_spiral_shell(21, 14, 2)
    micro_spiral_shell(14, 21, 2)

    # Ribbed fan brachiopod shells
    for fx, fy in [(18, 9), (20, 21)]:
        c.poly([(fx - 2, fy + 1), (fx + 2, fy + 1), (fx, fy - 2)], kin[4])
        c.line(fx, fy - 2, fx - 2, fy + 1, crm[5])
        c.line(fx, fy - 2, fx + 2, fy + 1, stw[3])

    # Crisp shell highlights AFTER outlining
    c.px(11, 10, whi[6])
    c.px(20, 13, whi[6])
    c.px(13, 20, whi[6])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w03-dec-emb (2x2 = 32x32, Class B, decal=True)
# Smoldering orange-red ash embers glowing gently on dark earth.
# ---------------------------------------------------------------------------
def make_dec_emb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    mpl = R["maple"]
    red = R["red"]
    org = R["orange"]
    rft = R["rooftile"]
    whi = R["white"]

    # Charred volcanic earth & pale grey wood-ash ring
    bed = [(8, 4), (22, 4), (28, 10), (28, 22), (22, 28), (9, 28), (3, 22), (4, 10)]
    c.poly(bed, kur[1])
    c.ellipse(16.0, 16.0, 10.5, 9.5, asp[2])
    c.ellipse(16.0, 16.0, 8.5, 7.5, kur[0])
    c.poly_outline(bed, kur[0])

    # Pale grey ash flecks around outer ring
    for ax, ay in [(8, 11), (23, 10), (24, 20), (9, 22), (15, 25), (17, 7)]:
        c.px(ax, ay, stn[4])

    # Charred dark coal chunks + Smoldering Orange-Red Ember Bed
    coals = [(13, 14, 3.0), (19, 15, 3.2), (15, 19, 2.8), (16, 12, 2.4)]
    for cx_e, cy_e, re in coals:
        c.disk(cx_e, cy_e, re, mpl[1])
        c.disk(cx_e, cy_e, re - 0.8, red[2])
    # Dark charred charcoal crust bars overlying glowing seams
    c.line(11, 13, 16, 15, kur[1])
    c.line(17, 17, 21, 14, kur[1])
    c.line(13, 19, 18, 20, kur[1])

    # Glowing molten ember cracks & hot sparks DRAWN AFTER OUTLINING!
    for ex, ey in [(13, 14), (15, 14), (18, 15), (19, 16), (15, 18), (16, 12)]:
        c.px(ex, ey, org[4])
    for hx, hy in [(14, 14), (18, 16), (16, 18)]:
        c.px(hx, hy, rft[6])
    c.px(15, 15, whi[6])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w03-dec-och (2x2 = 32x32, Class B, decal=True)
# Powdery red-ochre and white-chalk pigment spills beside flat stone.
# ---------------------------------------------------------------------------
def make_dec_och() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    kur = R["kuro"]
    ear = R["earth"]
    red = R["red"]
    aka = R["aka"]
    mpl = R["maple"]
    crm = R["cream"]
    whi = R["white"]

    # Dusty ground base
    ground = [(7, 4), (23, 4), (28, 9), (28, 22), (22, 28), (9, 28), (3, 22), (4, 10)]
    c.poly(ground, ear[0])
    c.poly([(8, 5), (22, 5), (26, 10), (26, 21), (21, 26), (10, 26), (5, 21), (5, 10)], ear[2])
    c.poly_outline(ground, kur[1])

    # Powdery Red-Ochre Pigment Spill on lower-left (x=6..19, y=14..26)
    c.ellipse(12.5, 20.5, 6.2, 4.5, mpl[2])
    c.ellipse(12.0, 20.0, 4.8, 3.3, red[3])
    c.ellipse(11.5, 19.5, 2.8, 1.8, red[4])
    c.px(11, 19, aka[6])  # raw ochre lump

    # Powdery White-Chalk / Kaolin Pigment Smear & Lump on upper-right (x=17..26, y=7..15)
    c.ellipse(21.5, 11.0, 4.2, 3.0, crm[3])
    c.ellipse(21.0, 10.8, 3.0, 2.0, crm[5])
    c.rect(21, 10, 22, 11, whi[6])

    # Flat Prehistoric Grinding Slate Palette Slab in center (x=10..23, y=10..21)
    slate = [(12, 10), (20, 10), (23, 14), (21, 20), (13, 21), (10, 16)]
    c.poly([(x, y + 1) for x, y in slate], kur[1])
    c.poly(slate, stn[3])
    c.poly([(13, 11), (19, 11), (21, 14), (19, 18), (13, 19), (11, 15)], stn[4])
    c.poly_outline(slate, kur[1])

    # Red-ochre pigment grinding hollow & tiny prehistoric hand/foot smudge on flat stone!
    c.ellipse(16.0, 15.5, 2.5, 1.8, red[3])
    c.px(15, 15, red[4])
    # Tiny 3-fingered cave-painter pigment print on upper-left of stone
    c.px(14, 13, red[2])
    c.px(15, 12, red[2])
    c.px(17, 13, red[2])
    c.px(19, 16, whi[5])  # chalk streak on stone
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w03-dec-lav", 3, 2, "Class B (decal)", make_dec_lav),
    ("ph-w03-dec-ash", 3, 2, "Class B (decal)", make_dec_ash),
    ("ph-w03-dec-sul", 2, 2, "Class B (decal)", make_dec_sul),
    ("ph-w03-dec-tar", 2, 2, "Class B (decal)", make_dec_tar),
    ("ph-w03-dec-bon", 2, 2, "Class B (decal)", make_dec_bon),
    ("ph-w03-dec-obs", 2, 2, "Class B (decal)", make_dec_obs),
    ("ph-w03-dec-crk", 3, 2, "Class B (decal)", make_dec_crk),
    ("ph-w03-dec-shl", 2, 2, "Class B (decal)", make_dec_shl),
    ("ph-w03-dec-emb", 2, 2, "Class B (decal)", make_dec_emb),
    ("ph-w03-dec-och", 2, 2, "Class B (decal)", make_dec_och),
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
        "PH03 Volcanic, Fossil & Tar - Batch ph03_b10 Lava, Ash, Tar, Obsidian & Fossil Floor Decals (4x QA | prehistoric.json)",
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
