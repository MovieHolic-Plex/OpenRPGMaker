#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH03 batch ph03_b04.

Slug: ph03_volcanic_fossil_tar / Batch: ph03_b04
Title: 거대 공룡 두개골·척추·갈비뼈·발톱 화석군 (10)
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
            rgb: RGBA = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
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
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if self.buf[y, x, 3] == 0:
                    dx = (x - cx) / max(rx, 0.1)
                    dy = (y - cy) / max(ry, 0.1)
                    if dx * dx + dy * dy <= 1.0:
                        self.px(x, y, col)

    def outline_mask(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    has_nb = (
                        (x > 0 and snap[y, x - 1] > 0)
                        or (x + 1 < self.w and snap[y, x + 1] > 0)
                        or (y > 0 and snap[y - 1, x] > 0)
                        or (y + 1 < self.h and snap[y + 1, x] > 0)
                    )
                    if has_nb:
                        self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w03-fos-trx (4x3 = 64x48, Class A)
# Massive weathered cream-ivory tyrannosaur skull with gaping serrated jaws half-buried in ochre dirt.
# ---------------------------------------------------------------------------
def make_fos_trx() -> Canvas:
    c = Canvas(4, 3)
    crm = R["cream"]
    stw = R["straw"]
    yel = R["yellow"]
    whi = R["white"]
    cha = R["cha"]
    sol = R["soil"]
    dkw = R["darkwood"]
    kur = R["kuro"]

    # Ochre badlands dirt mound cradling the half-buried skull (x=5..58, y=28..43)
    c.ellipse(31.5, 36.5, 26.5, 6.8, sol[1])
    c.ellipse(31.0, 35.5, 24.5, 5.8, cha[3])
    c.ellipse(30.0, 34.5, 21.5, 4.8, cha[4])

    # Recessed dark interior oral cavity between gaping upper & lower jaws
    c.poly([(22, 24), (50, 21), (51, 33), (24, 36)], dkw[0])

    # Half-buried massive T-Rex lower mandible (dentary + angular, x=12..52, y=27..39)
    c.poly([(11, 29), (26, 33), (51, 31), (53, 34), (47, 37), (22, 38), (10, 34)], stw[3])
    c.hline(25, 50, 32, crm[4])
    # Lower jaw serrated teeth pointing upward
    for tx, ty, th in [(33, 31, 3), (37, 31, 4), (41, 31, 3), (45, 31, 4), (49, 31, 3)]:
        c.vline(tx, ty - th, ty, whi[5])
        c.px(tx + 1, ty - 1, crm[4])

    # Massive upper T-Rex cranium & maxilla facing front-right (x=8..55, y=6..28)
    c.poly(
        [
            (8, 22), (9, 10), (19, 6), (31, 8), (47, 11),
            (55, 15), (55, 23), (42, 24), (26, 25), (17, 29),
        ],
        crm[3],
    )
    # Broad 3/4 rugose dorsal nasal bridge & skull roof top plane (y=6..15)
    c.poly([(10, 11), (19, 6), (31, 8), (47, 11), (53, 14), (45, 16), (28, 14), (13, 14)], crm[5])
    c.line(18, 8, 46, 12, whi[5])
    # Pronounced lacrimal brow horn boss over the orbit
    c.poly([(24, 7), (29, 7), (30, 10), (24, 10)], whi[5])

    # Four authentic T-Rex cranial fenestrae carved cleanly with 3/4 inner bone wall rim:
    # 1) Lateral temporal fenestra (back, x=13..18, y=14..23)
    c.poly([(13, 15), (18, 14), (18, 23), (13, 22)], dkw[0])
    c.vline(13, 15, 22, stw[2])
    # 2) Keyhole orbital eye socket (x=22..27, y=13..21)
    c.poly([(22, 13), (27, 13), (26, 21), (22, 20)], dkw[0])
    c.hline(22, 26, 21, crm[5])
    # 3) Large D-shaped antorbital fenestra (mid-snout, x=31..41, y=14..21)
    c.poly([(31, 15), (40, 15), (41, 21), (31, 21)], dkw[0])
    c.hline(31, 40, 21, crm[5])
    # 4) External naris nostril (snout tip, x=46..51, y=15..18)
    c.rect(46, 15, 50, 18, dkw[0])

    # Weathered fossil suture lines & warm ochre mineral staining
    c.line(20, 10, 20, 25, stw[2])
    c.line(29, 11, 29, 23, stw[2])
    c.hline(14, 38, 37, cha[4])

    # Long gleaming banana-shaped serrated maxillary teeth overhanging the gap!
    upper_teeth = [(29, 25, 4), (33, 24, 5), (37, 24, 6), (41, 24, 5), (45, 23, 6), (49, 23, 5), (53, 23, 3)]
    for tx, ty, th in upper_teeth:
        c.poly([(tx - 1, ty), (tx + 1, ty), (tx, ty + th)], crm[4])
        c.vline(tx, ty, ty + th, whi[6])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(32.0, 40.5, 27.5, 4.8, kur[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w03-fos-tri (4x3 = 64x48, Class A)
# Broad frilled ceratopsian skull with three sweeping ivory horns resting among ferns.
# ---------------------------------------------------------------------------
def make_fos_tri() -> Canvas:
    c = Canvas(4, 3)
    crm = R["cream"]
    stw = R["straw"]
    kin = R["kinari"]
    yel = R["yellow"]
    whi = R["white"]
    fol = R["foliage"]
    mos = R["moss"]
    dkw = R["darkwood"]
    kur = R["kuro"]

    # Forest fern & mossy earth bed cradling the ceratopsian skull
    c.ellipse(31.0, 36.5, 25.5, 6.5, fol[1])
    for fx, fy, r in [(11, 35, 4), (20, 38, 4), (44, 37, 4), (52, 34, 3), (32, 39, 4)]:
        c.ellipse(fx, fy, r + 1, r * 0.7, fol[2])
        c.ellipse(fx - 0.6, fy - 0.6, r * 0.8, r * 0.55, fol[4] if fx % 2 == 0 else mos[4])

    # Expansive 3/4 fan-shaped Triceratops parietal bone shield frill (x=7..35, y=5..34)
    c.ellipse(21.0, 19.5, 14.2, 13.8, stw[3])
    c.ellipse(20.5, 18.8, 12.8, 12.2, crm[4])
    c.ellipse(19.5, 17.5, 10.5, 9.8, crm[5])
    # Scalloped triangular epoccipital spikes around the outer frill rim
    for i in range(11):
        ang = math.pi * (0.58 + 1.08 * i / 10.0)
        ex = int(round(21.0 + 14.5 * math.cos(ang)))
        ey = int(round(19.5 + 13.8 * math.sin(ang)))
        c.rect(ex - 1, ey - 1, ex + 1, ey + 1, whi[5] if ey < 22 else kin[3])
    # Vascular bone impressions on frill shield
    c.line(14, 15, 23, 18, stw[2])
    c.line(13, 21, 22, 22, stw[2])
    c.line(16, 11, 24, 15, whi[5])

    # Facial skull block, orbital socket & curved parrot-like rostral beak facing front-right (x=24..52, y=18..38)
    c.poly([(24, 18), (38, 19), (49, 25), (52, 33), (47, 36), (34, 36), (23, 31)], crm[3])
    # 3/4 Sunlit facial bridge top plane
    c.poly([(25, 18), (38, 19), (48, 25), (43, 27), (27, 23)], crm[5])
    # Deep dark eye orbit & large naris cavity behind beak
    c.ellipse(31.0, 24.0, 2.5, 2.5, dkw[0])
    c.ellipse(43.0, 28.5, 2.8, 2.2, dkw[0])
    # Hooked ceratopsian rostral beak tip
    c.poly([(47, 27), (53, 31), (51, 36), (47, 33)], yel[3])
    c.line(48, 27, 52, 31, crm[5])

    # THREE iconic sweeping ivory horns!
    # 1) Back-right postorbital brow horn (x=33..54, y=10..19)
    for i in range(20):
        t = i / 19.0
        hx = 34 + 19 * t
        hy = 18 - 6 * math.sin(t * 1.3) - 3 * t
        c.ellipse(hx, hy, max(0.8, 1.8 * (1 - 0.6 * t)), max(0.8, 1.6 * (1 - 0.6 * t)), crm[4])
    # 2) Foreground left postorbital brow horn (x=28..51, y=13..22)
    for i in range(22):
        t = i / 21.0
        hx = 29 + 21 * t
        hy = 20 - 5.5 * math.sin(t * 1.25) - 3.5 * t
        rad = max(0.9, 2.2 * (1 - 0.6 * t))
        c.ellipse(hx, hy + 0.4, rad, rad, stw[3])
        c.ellipse(hx - 0.3, hy - 0.2, rad * 0.78, rad * 0.78, crm[5])
        c.px(int(round(hx)), int(round(hy - 0.6)), whi[6])
    # 3) Upward nasal horn above snout (x=46..50, y=19..26)
    c.poly([(46, 26), (49, 19), (51, 26)], crm[5])
    c.line(47, 25, 49, 19, whi[6])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(31.5, 40.5, 26.5, 4.8, kur[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w03-fos-rib (5x3 = 80x48, Class A)
# Curving ribcage cage of massive bleached prehistoric ribs forming a dramatic natural tunnel.
# ---------------------------------------------------------------------------
def make_fos_rib() -> Canvas:
    c = Canvas(5, 3)
    crm = R["cream"]
    stw = R["straw"]
    whi = R["white"]
    cha = R["cha"]
    sol = R["soil"]
    fol = R["foliage"]
    dkw = R["darkwood"]
    kur = R["kuro"]

    # Back & front ochre earth banks anchoring the giant sauropod rib tunnel
    c.ellipse(40.0, 32.5, 34.0, 4.8, sol[1])
    c.ellipse(40.0, 39.5, 35.5, 5.2, cha[3])

    rib_xs = [13, 23, 33, 44, 55, 65]

    # 1) Far-side (back) ribs curving down into the rear earth bank (darker depth-shaded!)
    for idx, rx0 in enumerate(rib_xs):
        crown_y = 9 + int(round(2.5 * ((idx - 2.5) / 2.5) ** 2))
        for s in range(22):
            t = s / 21.0
            bx = rx0 - 3 - 4.5 * math.sin(t * 1.4)
            by = crown_y + 22.5 * (t ** 1.15)
            c.rect(int(bx) - 1, int(by), int(bx) + 1, int(by) + 1, stw[1])
            c.px(int(bx), int(by), stw[3])

    # 2) Articulated dorsal vertebral column running along top of ribcage arch (x=8..71)
    for x in range(9, 71):
        norm = (x - 40.0) / 31.0
        sy = int(round(9.0 + 3.5 * (norm * norm)))
        c.rect(x, sy, x, sy + 3, stw[3])
        c.px(x, sy, crm[5])
        c.px(x, sy + 1, crm[4])
        # Prominent vertical neural spine fins every 5px
        if (x - 10) % 5 in (0, 1):
            c.vline(x, sy - 3, sy, crm[5])
            c.px(x, sy - 3, whi[6])

    # 3) Massive foreground ribs sweeping forward and down to create an open 3/4 natural tunnel!
    for idx, rx0 in enumerate(rib_xs):
        crown_y = 10 + int(round(2.5 * ((idx - 2.5) / 2.5) ** 2))
        for s in range(28):
            t = s / 27.0
            fx = rx0 + 5.5 * math.sin(t * 1.65)
            fy = crown_y + 30.0 * (t ** 1.1)
            ix, iy = int(round(fx)), int(round(fy))
            c.rect(ix - 1, iy, ix + 2, iy + 1, stw[3])
            c.rect(ix - 1, iy, ix + 1, iy, crm[5])
            if t < 0.65:
                c.px(ix, iy - 1, whi[5])
        # Ochre soil clump & tiny fern sprout where each foreground rib pierces the earth
        foot_x = int(round(rx0 + 5.5 * math.sin(1.65)))
        c.ellipse(foot_x, 40.5, 3.6, 2.0, cha[4])
        if idx in (1, 4):
            c.rect(foot_x - 2, 39, foot_x, 40, fol[3])
            c.px(foot_x - 1, 38, fol[5])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(40.5, 42.0, 36.0, 4.5, kur[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w03-fos-spn (4x2 = 64x32, Class B)
# Articulated curving row of massive sun-bleached dinosaur vertebrae emerging from earth.
# ---------------------------------------------------------------------------
def make_fos_spn() -> Canvas:
    c = Canvas(4, 2)
    crm = R["cream"]
    stw = R["straw"]
    whi = R["white"]
    cha = R["cha"]
    sol = R["soil"]
    dkw = R["darkwood"]
    kur = R["kuro"]

    # Sinuous ochre earth bed along the half-buried spine
    for x in range(6, 58):
        cy = 19.5 + 2.8 * math.sin((x - 6) * 0.12)
        c.ellipse(x, cy + 2.5, 3.2, 4.2, sol[1])
        c.ellipse(x, cy + 1.8, 2.5, 3.4, cha[3])

    # 8 articulated massive dinosaur vertebrae along S-curve
    for i in range(8):
        vx = 9 + i * 6.5
        vy = 17.5 + 2.8 * math.sin((vx - 6) * 0.12)
        scale = 1.0 - 0.04 * abs(i - 3)
        rx = 2.8 * scale
        ry = 3.6 * scale
        ix, iy = int(round(vx)), int(round(vy))

        # Spool-shaped vertebral centrum body + 3/4 oval articular face
        c.rect(ix - 2, int(iy - ry), ix + 2, int(iy + ry), stw[3])
        c.hline(ix - 2, ix + 2, int(iy - ry), crm[5])
        # Lateral pleurocoel hollow pit on centrum side
        c.rect(ix - 1, iy, ix + 1, iy + 1, stw[1])
        # Transverse lateral wing process jutting forward-down
        c.line(ix, iy - 1, ix + 2, iy + 2, crm[4])
        # Tall dorsal neural spine crest rising from top of vertebra
        spine_h = int(round(5.0 * scale))
        c.poly([(ix - 1, int(iy - ry)), (ix, int(iy - ry) - spine_h), (ix + 2, int(iy - ry))], crm[5])
        c.vline(ix, int(iy - ry) - spine_h, int(iy - ry), whi[6])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(32.0, 26.0, 27.5, 4.5, kur[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w03-fos-stg (3x2 = 48x32, Class B)
# Row of diamond-shaped fossilized stegosaur dorsal plates and tail spikes embedded in stone.
# ---------------------------------------------------------------------------
def make_fos_stg() -> Canvas:
    c = Canvas(3, 2)
    stn = R["stone"]
    ear = R["earth"]
    cha = R["cha"]
    crm = R["cream"]
    stw = R["straw"]
    yel = R["yellow"]
    whi = R["white"]
    dkw = R["darkwood"]
    kur = R["kuro"]

    # 3/4 Sedimentary sandstone matrix block embedding the stegosaur spine (x=4..44, y=16..28)
    c.poly([(4, 24), (11, 18), (38, 17), (44, 22), (41, 27), (9, 27)], ear[1])
    c.poly([(7, 22), (12, 18), (37, 17), (41, 21), (36, 23), (11, 23)], ear[3])
    c.hline(11, 36, 23, stn[4])

    # Four diamond/pentagonal kite-shaped Stegosaurus dorsal plates at alternating 3/4 angles
    plates = [
        (11, 20, 4, 9, stw[3], crm[4]),   # back-row plate 1
        (17, 22, 5, 13, crm[4], crm[6]),  # hero foreground plate 2
        (24, 20, 5, 11, stw[3], crm[4]),  # back-row plate 3
        (30, 22, 4, 9, crm[4], crm[5]),   # foreground plate 4
    ]
    for cx, base_y, hw, hh, c_shd, c_lit in plates:
        pts = [
            (cx - hw + 1, base_y),
            (cx - hw - 1, base_y - hh // 2),
            (cx, base_y - hh),
            (cx + hw + 1, base_y - hh // 2 + 1),
            (cx + hw - 1, base_y),
        ]
        c.poly(pts, c_shd)
        # Sunlit top-left half of kite osteoderm plate + branching vascular grooves
        c.poly([pts[0], pts[1], pts[2], (cx, base_y)], c_lit)
        c.line(pts[1][0], pts[1][1], pts[2][0], pts[2][1], whi[6])
        c.line(cx, base_y - 1, cx - 2, base_y - hh // 2, yel[3])
        c.line(cx, base_y - 2, cx + 2, base_y - hh // 2, stw[2])

    # Paired sharp conical thagomizer tail spikes jutting up-right on the right end (x=35..44)
    spikes = [
        [(35, 20), (41, 10), (38, 21)],
        [(37, 22), (44, 13), (40, 23)],
    ]
    for p0, tip, p1 in spikes:
        c.poly([p0, tip, p1], crm[4])
        c.line(p0[0], p0[1], tip[0], tip[1], whi[6])

    # Ochre stone matrix overlap along embedded plate bases
    c.hline(9, 40, 22, cha[4])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(24.5, 26.5, 20.5, 4.0, kur[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w03-fos-clw (2x2 = 32x32, Class B)
# Giant articulated three-toed fossilized raptor foot with sickle-shaped claw.
# ---------------------------------------------------------------------------
def make_fos_clw() -> Canvas:
    c = Canvas(2, 2)
    cha = R["cha"]
    sol = R["soil"]
    stn = R["stone"]
    crm = R["cream"]
    stw = R["straw"]
    whi = R["white"]
    dkw = R["darkwood"]
    kur = R["kuro"]

    # Ochre sandstone & gravel base (x=4..28, y=18..28)
    c.ellipse(16.0, 23.5, 12.0, 4.8, sol[1])
    c.ellipse(15.5, 22.8, 10.5, 4.0, cha[3])
    c.ellipse(15.0, 22.0, 8.2, 3.0, cha[4])

    # Articulated metatarsal ankle shaft descending from top-left (x=7..14, y=6..19)
    c.poly([(7, 7), (10, 6), (15, 18), (11, 19)], stw[3])
    c.line(8, 7, 13, 18, crm[5])
    c.ellipse(8.5, 7.0, 2.2, 1.5, whi[5])  # proximal joint condyle

    # Outer weight-bearing Toe IV (back-right, x=14..25, y=18..22)
    c.line(14, 18, 22, 19, crm[4])
    c.line(22, 19, 26, 21, whi[5])
    # Middle weight-bearing Toe III (foreground, x=13..25, y=19..26)
    c.poly([(12, 19), (19, 22), (24, 24), (22, 25), (12, 21)], crm[5])
    c.line(23, 24, 26, 26, whi[6])

    # Iconic hyper-extended Digit II raptor sickle killing claw arching high in center! (x=13..24, y=7..19)
    c.line(13, 17, 16, 13, crm[5])  # raised phalanx joint
    c.ellipse(16.0, 13.0, 1.6, 1.5, crm[5])
    # Sweeping crescent sickle talon
    steps = 18
    for i in range(steps + 1):
        t = i / steps
        ang = math.pi * (1.15 - 0.92 * t)
        cx = 19.5 + 4.8 * math.cos(ang)
        cy = 13.8 + 5.2 * math.sin(ang)
        rad = max(0.6, 1.8 * (1.0 - 0.72 * t))
        c.ellipse(cx, cy, rad, rad, stw[3])
        c.px(int(round(cx)), int(round(cy - 0.5)), whi[6] if t > 0.2 else crm[5])

    # Small sandstone pebble beside heel
    c.ellipse(8.5, 23.0, 2.2, 1.4, stn[3])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(16.5, 25.5, 12.2, 3.8, kur[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w03-fos-fem (3x2 = 48x32, Class B)
# Crossed massive bleached prehistoric thigh bones resting beside ochre rocks.
# ---------------------------------------------------------------------------
def make_fos_fem() -> Canvas:
    c = Canvas(3, 2)
    crm = R["cream"]
    stw = R["straw"]
    kin = R["kinari"]
    whi = R["white"]
    cha = R["cha"]
    brk = R["brick"]
    mos = R["moss"]
    dkw = R["darkwood"]
    kur = R["kuro"]

    # Ochre rocks & dry scrub tuft at back-right and front-left
    c.poly([(29, 13), (36, 9), (42, 13), (41, 19), (30, 19)], brk[2])
    c.poly([(31, 12), (36, 9), (40, 12), (36, 14)], cha[5])
    c.ellipse(12.0, 23.5, 4.2, 2.4, cha[4])
    c.rect(39, 20, 42, 22, mos[3])
    c.px(40, 19, mos[4])

    def draw_femur(x0: int, y0: int, x1: int, y1: int, c_lo: RGBA, c_mid: RGBA, c_hi: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            t = s / steps
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            # Slight anatomical femur shaft waisting in middle
            rad = 2.1 + 0.9 * ((2 * t - 1) ** 2)
            c.ellipse(px, py + 0.8, rad, rad * 0.78, c_lo)
            c.ellipse(px, py, rad * 0.9, rad * 0.72, c_mid)
            c.px(int(round(px)), int(round(py - rad * 0.45)), c_hi)
        # Twin bulbous condyle joint knuckles at both ends
        for ex, ey in [(x0, y0), (x1, y1)]:
            c.ellipse(ex - 1.2, ey - 1.0, 2.6, 2.0, c_mid)
            c.ellipse(ex + 1.2, ey + 1.0, 2.6, 2.0, c_lo)
            c.px(int(ex - 2), int(ey - 2), c_hi)
            c.px(int(ex + 1), int(ey), c_hi)

    # Bottom femur (top-right to bottom-left)
    draw_femur(37, 11, 10, 23, stw[2], kin[3], crm[5])
    # Top crossing massive sauropod femur (top-left to bottom-right)
    draw_femur(9, 10, 39, 24, stw[3], crm[5], whi[6])
    # Hairline fossilization fracture line across upper shaft
    c.line(23, 15, 22, 18, stw[2])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(24.5, 26.0, 20.5, 4.2, kur[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w03-fos-tal (4x2 = 64x32, Class B, decal=True)
# Long tapering curve of prehistoric tail vertebrae half-buried in sand.
# ---------------------------------------------------------------------------
def make_fos_tal() -> Canvas:
    c = Canvas(4, 2)
    yel = R["yellow"]
    stw = R["straw"]
    cha = R["cha"]
    crm = R["cream"]
    whi = R["white"]
    sol = R["soil"]

    # Flat windswept ochre sand matrix patch embedding the whip tail (decal: true)
    pts: list[tuple[float, float, float]] = []
    n_verts = 15
    for i in range(n_verts):
        t = i / (n_verts - 1)
        vx = 8.0 + 48.0 * t
        vy = 18.0 - 5.5 * math.sin(t * math.pi * 1.45)
        rad = max(0.8, 3.4 * ((1.0 - t) ** 0.78))
        pts.append((vx, vy, rad))

    # Soft sand drift apron underneath the fossil curve
    for vx, vy, rad in pts:
        c.ellipse(vx, vy + 1.0, rad + 4.2, rad * 0.8 + 3.0, cha[4])
        c.ellipse(vx - 0.4, vy + 0.5, rad + 2.8, rad * 0.7 + 2.0, yel[3])

    # Articulated tapering caudal vertebrae half-submerged in the sand
    for idx, (vx, vy, rad) in enumerate(pts):
        ix, iy = int(round(vx)), int(round(vy))
        if rad >= 1.8:
            w_seg = max(1, int(round(rad * 0.85)))
            h_seg = max(1, int(round(rad)))
            c.rect(ix - w_seg, iy - h_seg, ix + w_seg, iy + h_seg, sol[1])
            c.rect(ix - w_seg, iy - h_seg, ix + w_seg - 1, iy + h_seg - 1, stw[3])
            c.hline(ix - w_seg, ix + w_seg - 1, iy - h_seg, crm[5])
            if idx < 7:
                c.px(ix, iy - h_seg - 1, whi[5])  # caudal neural spine nub
        else:
            # Delicate whip-tail terminal ossicles on the right
            c.rect(ix, iy, ix + 1, iy + 1, stw[2])
            c.px(ix, iy, crm[5])

    return c


# ---------------------------------------------------------------------------
# 9. ph-w03-fos-egg (2x2 = 32x32, Class B)
# Stone-embedded cluster of mineralized fossil dinosaur eggs cracked in cross-section.
# ---------------------------------------------------------------------------
def make_fos_egg() -> Canvas:
    c = Canvas(2, 2)
    stn = R["stone"]
    ear = R["earth"]
    cha = R["cha"]
    crm = R["cream"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    dkw = R["darkwood"]
    kur = R["kuro"]

    # 3/4 Sedimentary mudstone matrix slab holding the fossilized clutch (x=4..28, y=13..27)
    c.poly([(4, 22), (9, 14), (23, 13), (28, 20), (25, 26), (8, 26)], ear[1])
    c.poly([(7, 20), (10, 15), (22, 14), (25, 19), (21, 23), (9, 23)], stn[3])

    # Intact mineralized dark-ochre tuberculate fossil dinosaur eggs
    intact_eggs = [(12.0, 13.5, 3.8, 4.8), (20.5, 14.0, 3.6, 4.5), (10.0, 19.0, 3.5, 4.2)]
    for ex, ey, rx, ry in intact_eggs:
        c.ellipse(ex, ey, rx, ry, cha[2])
        c.ellipse(ex - 0.4, ey - 0.4, rx * 0.82, ry * 0.82, cha[4])
        c.ellipse(ex - 0.9, ey - 1.1, rx * 0.48, ry * 0.48, cha[6])
        # Cracked mineralized shell craze lines
        c.line(int(ex - 1), int(ey), int(ex + 1), int(ey + 1), dkw[1])

    # Foreground fossil egg split open in 3/4 cross-section revealing gleaming calcite/amber crystals!
    cx, cy = 18.5, 19.5
    c.ellipse(cx, cy, 4.8, 4.2, cha[2])
    c.ellipse(cx, cy - 0.3, 4.0, 3.3, crm[5])   # pale calcified eggshell ring
    c.ellipse(cx, cy - 0.2, 3.0, 2.4, org[3])   # mineralized amber calcite core
    c.ellipse(cx - 0.5, cy - 0.5, 1.8, 1.4, yel[5])
    c.px(18, 18, whi[6])
    c.px(19, 19, org[5])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(16.5, 25.0, 12.5, 4.2, kur[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w03-fos-pil (3x2 = 48x32, Class B)
# Jumbled graveyard heap of sun-bleached prehistoric skulls, ribs, and limb bones.
# ---------------------------------------------------------------------------
def make_fos_pil() -> Canvas:
    c = Canvas(3, 2)
    crm = R["cream"]
    stw = R["straw"]
    kin = R["kinari"]
    whi = R["white"]
    cha = R["cha"]
    sol = R["soil"]
    dkw = R["darkwood"]
    kur = R["kuro"]

    # Dusty ochre bonebed earth mound base (x=4..43, y=15..27)
    c.ellipse(24.0, 22.0, 19.5, 5.8, sol[1])
    c.ellipse(23.5, 21.0, 17.5, 4.8, cha[3])

    # Protruding limb bones & pelvis blocks at sides
    c.line(6, 21, 17, 15, stw[3])
    c.line(6, 20, 17, 14, crm[4])
    c.ellipse(6.5, 20.5, 2.0, 1.5, crm[5])
    c.line(31, 14, 41, 21, stw[3])
    c.line(31, 13, 41, 20, kin[4])
    c.ellipse(41.0, 20.5, 2.2, 1.5, crm[5])

    # Jumbled arching ribs across center-right of the graveyard pile
    for rx0, h_arch in [(21, 10), (25, 12), (29, 11), (33, 9)]:
        for s in range(15):
            t = s / 14.0
            px = rx0 + 4.5 * math.sin(t * 2.2)
            py = 22 - h_arch * math.sin(t * math.pi * 0.85)
            c.px(int(px), int(py) + 1, stw[2])
            c.px(int(px), int(py), crm[5] if s < 9 else kin[3])

    # Weathered dinosaur skull fragment perched on left-front of heap (x=11..23, y=10..22)
    c.poly([(11, 16), (14, 10), (21, 11), (24, 16), (22, 21), (13, 21)], stw[3])
    c.poly([(13, 14), (14, 10), (21, 11), (22, 14)], crm[5])
    c.rect(16, 14, 18, 16, dkw[0])  # dark eye socket
    c.px(21, 16, dkw[0])            # nostril
    # Tiny scattered teeth & vertebral discs in front
    for tx in (18, 20, 22):
        c.px(tx, 21, whi[5])
    c.ellipse(28.0, 22.5, 2.8, 1.8, crm[4])
    c.px(28, 22, dkw[0])

    c.outline_mask(dkw[0])
    c.shadow_ellipse(24.5, 25.5, 20.2, 4.2, kur[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w03-fos-trx", 4, 3, "Class A", make_fos_trx),
    ("ph-w03-fos-tri", 4, 3, "Class A", make_fos_tri),
    ("ph-w03-fos-rib", 5, 3, "Class A", make_fos_rib),
    ("ph-w03-fos-spn", 4, 2, "Class B", make_fos_spn),
    ("ph-w03-fos-stg", 3, 2, "Class B", make_fos_stg),
    ("ph-w03-fos-clw", 2, 2, "Class B", make_fos_clw),
    ("ph-w03-fos-fem", 3, 2, "Class B", make_fos_fem),
    ("ph-w03-fos-tal", 4, 2, "Class B (decal)", make_fos_tal),
    ("ph-w03-fos-egg", 2, 2, "Class B", make_fos_egg),
    ("ph-w03-fos-pil", 3, 2, "Class B", make_fos_pil),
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
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly separated 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 356, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH03 Volcanic, Fossil & Tar - Batch ph03_b04 Giant Dinosaur Skulls, Ribs & Fossils (4x QA | prehistoric.json)",
        fill=(238, 236, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 30, 38, 255), outline=(70, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)

        stage_area_h = 232
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_area_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 44, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(56, 54, 68, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(76, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(76, 72, 92, 255))

        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(list(box4), outline=(98, 94, 118, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        footer_top = y0 + 12 + stage_area_h + 10
        ix = x0 + cell_w - sw - 16
        iy = footer_top + max(0, (64 - sh) // 2)
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap = not (box1[2] < box4[0] or box1[0] > box4[2] or box1[3] < box4[1] or box1[1] > box4[3])
        if overlap:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x sprite box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 40, 52, 255), outline=(102, 96, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w03-", "")
        draw.text((x0 + 14, footer_top + 12), f"{idx + 1}. {short_id}", fill=(242, 240, 248, 255))
        draw.text((x0 + 14, footer_top + 30), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(174, 168, 194, 255))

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
