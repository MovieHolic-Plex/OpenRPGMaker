#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH02 batch ph02_b07.

Slug: ph02_jurassic_flora_jungle / Batch: ph02_b07
Title: 공룡 보금자리·둥지·알 부화터·어린 개체 은신처 (10)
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

    def dino_egg(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        shell_ramp: list[RGBA],
        speck_dark: RGBA,
        speck_light: RGBA,
        seed: int = 0,
    ) -> None:
        """Draw a 3D ovoid speckled dinosaur egg (narrower apex, fuller base, top-left lit)."""
        x_min = max(0, int(cx - rx - 2))
        x_max = min(self.w - 1, int(cx + rx + 2))
        y_min = max(0, int(cy - ry - 2))
        y_max = min(self.h - 1, int(cy + ry + 2))
        n = len(shell_ramp)
        for y in range(y_min, y_max + 1):
            dy = (y - cy) / max(0.5, ry)
            # Egg taper: narrower near top (dy < 0), rounder near bottom (dy > 0)
            taper = 1.0 + 0.16 * dy
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(0.5, rx * taper)
                r2 = dx * dx + dy * dy
                if r2 <= 1.0:
                    if r2 > 0.80 and (dx > 0.2 or dy > 0.3):
                        col = shell_ramp[max(0, min(1, n - 1))]
                    else:
                        lit = -0.58 * dx - 0.62 * dy
                        if lit > 0.48:
                            col = shell_ramp[min(n - 1, 6)]
                        elif lit > 0.18:
                            col = shell_ramp[min(n - 1, 5)]
                        elif lit > -0.15:
                            col = shell_ramp[min(n - 1, 4)]
                        elif lit > -0.45:
                            col = shell_ramp[min(n - 1, 2)]
                        else:
                            col = shell_ramp[min(n - 1, 1)]
                        # Organic eggshell speckles
                        h_val = (x * 13 + y * 29 + seed * 17) % 11
                        if h_val == 0:
                            col = speck_dark
                        elif h_val == 4 and lit > -0.1:
                            col = speck_light
                    self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w02-nst-big (4x3 = 64x48, Class B)
# 거대 용각류 진흙 알 둥지 — Wide circular mound of packed clay & ferns cradling 6 sauropod eggs.
# ---------------------------------------------------------------------------
def make_nst_big() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cha = R["cha"]
    sol = R["soil"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    crm = R["cream"]

    # Outer radiating fern fronds around perimeter of giant sauropod nest mound
    for ang, ln in ((195, 10), (160, 10), (225, 8), (-15, 10), (20, 10), (-45, 8), (110, 7), (70, 7)):
        rad = math.radians(ang)
        sx = 32.0 + math.cos(rad) * 20.0
        sy = 25.0 + math.sin(rad) * 11.0
        c.fern_sprig(sx, sy, ang, ln, 0.35, fol if ang > 0 else grn)

    # Sculpted circular volcano-crater mud mound (cx=32, cy=26, rx=26, ry=14.5)
    for y in range(11, 43):
        for x in range(5, 59):
            dx = (x - 32.0) / 26.0
            dy = (y - 26.5) / 14.5
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                lit = -0.45 * dx - 0.65 * dy
                if lit > 0.25:
                    col = cha[5]
                elif lit > -0.10:
                    col = cha[4]
                elif lit > -0.40:
                    col = sol[2]
                else:
                    col = sol[1]
                if (x * 5 + y * 3) % 7 == 0:
                    col = cha[3] if lit > 0 else sol[0]
                c.px(x, y, col)

    # Sunken inner nest crater bowl (cx=32, cy=24, rx=18.5, ry=9.5)
    c.ellipse(32.0, 23.5, 18.5, 9.2, sol[0])
    c.ellipse(32.0, 24.5, 17.2, 8.2, fol[1])
    # Crushed emerald fern & moss bedding lining the inner bowl
    c.foliage_lobe(23.0, 24.5, 8.5, 4.8, fol, seed=0.8)
    c.foliage_lobe(41.0, 24.5, 8.5, 4.8, mos, seed=2.1)
    c.foliage_lobe(32.0, 26.5, 10.5, 5.0, grn, seed=3.4)

    # 6 large speckled spherical-ovoid sauropod eggs arranged in depth order!
    eggs = [
        (25.0, 19.5, 4.2, 4.8, 1),  # back-left egg
        (32.5, 18.8, 4.3, 4.9, 2),  # back-center egg
        (39.8, 19.8, 4.2, 4.8, 3),  # back-right egg
        (21.5, 24.5, 4.4, 5.0, 4),  # front-left egg
        (36.5, 25.2, 4.4, 5.0, 5),  # front-right egg
        (29.0, 25.8, 4.6, 5.2, 6),  # front-center hero egg
    ]
    for ex, ey, erx, ery, sd in eggs:
        c.ellipse(ex + 0.8, ey + ery * 0.72, erx * 0.9, 1.8, fol[0])  # contact shadow in fern bowl
        c.dino_egg(ex, ey, erx, ery, crm, cha[3], mos[3], seed=sd)

    # Front mud crater rim overlapping bottom of front eggs slightly for true 3/4 depth!
    for x in range(16, 49):
        ry_rim = int(round(32.5 + 2.6 * math.sin((x - 16) / 33.0 * math.pi)))
        c.px(x, ry_rim, cha[5] if x < 34 else cha[4])
        c.px(x, ry_rim + 1, cha[3])

    c.outline(dwd[0])
    c.shadow_under(32.5, 41.8, 26.5, 3.5, fol[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w02-nst-rap (3x2 = 48x32, Class B)
# 수각류 깃털·가지 공룡 둥지 — Twisted twig-and-fern bowl nest holding 4 teal-speckled raptor eggs.
# ---------------------------------------------------------------------------
def make_nst_rap() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    ced = R["cedar"]
    stw = R["straw"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    brk = R["brick"]
    crm = R["cream"]

    # Fern sprigs & mossy forest litter base
    c.foliage_lobe(24.0, 22.5, 16.5, 5.5, fol, seed=0.6)
    c.fern_sprig(9, 21, 195, 7, 0.3, grn)
    c.fern_sprig(39, 21, -15, 7, 0.3, fol)

    # Woven twig & dry reed bowl (cx=24, cy=19.5, rx=16.5, ry=7.8)
    c.ellipse(24.0, 19.8, 16.2, 7.6, wod[2])
    c.ellipse(24.0, 19.2, 15.2, 6.8, ced[3])
    # Crisscrossed woven sticks & protruding twig ends around bowl
    for i in range(18):
        ang = 2.0 * math.pi * i / 18
        x0 = int(round(24 + 14.5 * math.cos(ang)))
        y0 = int(round(19.5 + 6.5 * math.sin(ang)))
        x1 = int(round(24 + 16.5 * math.cos(ang + 0.35)))
        y1 = int(round(19.5 + 7.4 * math.sin(ang + 0.35)))
        c.line(x0, y0, x1, y1, stw[4] if i % 2 == 0 else ced[4])

    # Deep dark fern-and-down inner nest hollow
    c.ellipse(24.0, 18.2, 11.5, 4.8, dwd[1])
    c.ellipse(24.0, 18.8, 10.2, 4.0, fol[1])

    # Tucked colorful shed raptor proto-feathers sticking out of woven rim!
    c.line(12, 17, 7, 13, brk[4])
    c.px(6, 12, crm[5])
    c.line(36, 17, 41, 13, tel[4])
    c.px(42, 12, crm[5])
    c.line(15, 23, 11, 26, crm[5])

    # 4 elongated teal-speckled theropod/raptor eggs upright in cluster
    raptor_eggs = [
        (20.5, 14.5, 2.8, 4.4, 2),
        (27.5, 14.5, 2.8, 4.4, 5),
        (17.5, 17.5, 2.9, 4.5, 8),
        (24.0, 17.8, 3.1, 4.8, 11),
    ]
    for ex, ey, erx, ery, sd in raptor_eggs:
        c.dino_egg(ex, ey, erx, ery, tel, fol[0], crm[5], seed=sd)

    # Woven front twig lip overlapping base of eggs
    for x in range(13, 36):
        wy = 22 + ((x // 3) % 2)
        c.px(x, wy, stw[4] if x % 2 == 0 else ced[3])
        c.px(x, wy + 1, wod[2])

    c.outline(dwd[0])
    c.shadow_under(24.5, 27.8, 18.0, 2.8, fol[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w02-nst-htc (3x2 = 48x32, Class B)
# 부화 중인 깨진 공룡알 둥지 — Mossy fern nest with half-cracked cream eggshells & claw prints.
# ---------------------------------------------------------------------------
def make_nst_htc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sol = R["soil"]
    cha = R["cha"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    crm = R["cream"]
    kin = R["kinari"]
    pnk = R["pink"]

    # Damp clay apron around nest so fresh hatchling claw prints read clearly (cx=24, cy=19.5)
    c.ellipse(24.0, 20.0, 19.5, 8.8, sol[2])
    c.ellipse(24.0, 19.5, 18.0, 7.8, cha[4])
    # Mossy fern nest bowl in center
    c.foliage_lobe(24.0, 17.5, 13.0, 6.0, fol, seed=1.2)
    c.foliage_lobe(18.0, 18.0, 7.5, 4.2, mos, seed=2.5)
    c.foliage_lobe(30.0, 18.0, 7.5, 4.2, grn, seed=3.6)
    c.ellipse(24.0, 17.5, 9.8, 4.2, fol[1])

    # 1) Back-left trembling unhatched egg with dark zigzag fracture crack!
    c.dino_egg(19.0, 13.5, 3.6, 4.4, crm, cha[3], mos[3], seed=3)
    c.px(18, 12, dwd[0])
    c.px(19, 13, dwd[0])
    c.px(18, 14, dwd[0])
    c.px(20, 14, dwd[0])

    # 2) Center freshly hatched open lower shell cup (showing concave pinkish-cream interior!)
    c.dino_egg(26.5, 17.0, 4.2, 3.8, crm, cha[3], mos[3], seed=7)
    # Carve jagged broken top & paint concave inner shell hollow
    c.ellipse(26.5, 15.2, 3.4, 1.8, kin[1])
    c.hline(25, 28, 15, pnk[3])
    for jx in (23, 25, 27, 29):
        c.px(jx, 13, crm[6])
        c.px(jx + 1, 14, kin[2])

    # 3) Toppled broken upper cap shell half lying on right side (cx=33, cy=15)
    c.dino_egg(33.0, 15.5, 3.0, 2.6, crm, cha[3], mos[3], seed=9)
    c.ellipse(31.8, 16.2, 1.8, 1.4, dwd[1])

    # Scattered tiny white shell shards on mud rim
    for sx, sy in ((15, 21), (22, 22), (31, 21), (36, 19)):
        c.px(sx, sy, crm[6])

    # Fresh tiny 3-toed baby dinosaur claw prints stamped on muddy rim & exit trail (right-front)!
    for px_c, py_c in ((10, 20), (14, 24), (25, 25), (35, 23), (40, 20)):
        c.px(px_c, py_c, dwd[1])
        c.px(px_c - 1, py_c - 1, sol[0])
        c.px(px_c, py_c - 2, sol[0])
        c.px(px_c + 1, py_c - 1, sol[0])

    c.outline(dwd[0])
    c.shadow_under(24.5, 28.2, 19.5, 2.5, fol[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w02-nst-ptr (3x2 = 48x32, Class B)
# 절벽 위 익룡 나뭇가지 둥지 — Rugged rocky perch crowned with woven branches, feathers & eggs.
# ---------------------------------------------------------------------------
def make_nst_ptr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    kur = R["kuro"]
    con = R["concrete"]
    wod = R["wood"]
    ced = R["cedar"]
    stw = R["straw"]
    whi = R["white"]
    crm = R["cream"]
    yel = R["yellow"]
    cha = R["cha"]

    # Craggy faceted cliff-top rock outcrop pedestal (x=5..42, y=15..28)
    c.polygon([(5, 24), (9, 16), (38, 15), (43, 23), (39, 28), (9, 28)], kur[2])
    c.polygon([(6, 23), (10, 16), (25, 17), (23, 27), (9, 27)], stn[3])
    c.polygon([(10, 16), (37, 15), (35, 19), (12, 19)], con[4])  # flat rock ledge top
    c.line(24, 18, 22, 27, kur[0])  # rock fissure
    c.line(13, 21, 18, 25, stn[1])
    # Pale chalky cliff-perch streaks on front rock lip
    c.vline(16, 19, 23, crm[5])
    c.vline(31, 19, 22, crm[4])

    # Windswept woven stick & driftwood aerie perched atop rock crag (cx=24, cy=15)
    c.ellipse(24.0, 15.8, 13.8, 5.2, wod[2])
    c.ellipse(24.0, 15.0, 12.8, 4.5, stw[3])
    for sx0, sy0, sx1, sy1 in (
        (9, 16, 17, 18), (31, 18, 40, 15), (11, 13, 19, 12),
        (29, 12, 38, 14), (15, 18, 33, 18),
    ):
        c.line(sx0, sy0, sx1, sy1, ced[4] if sx0 < 24 else wod[3])

    # Soft pale down/pycnofiber feather lining inside nest
    c.ellipse(24.0, 14.5, 8.8, 3.0, whi[3])
    for fx, fy in ((14, 14), (13, 13), (34, 14), (35, 13), (20, 17), (28, 17)):
        c.px(fx, fy, whi[6])

    # 3 leathery buff-yellow brown-spotted pterosaur eggs
    c.dino_egg(20.5, 12.5, 2.8, 3.4, yel, cha[3], crm[6], seed=4)
    c.dino_egg(27.5, 12.8, 2.8, 3.4, yel, cha[3], crm[6], seed=8)
    c.dino_egg(24.0, 14.0, 3.0, 3.6, crm, cha[3], yel[5], seed=12)

    c.outline(kur[0])
    c.shadow_under(24.5, 28.5, 19.0, 2.5, kur[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w02-nst-mnd (3x3 = 48x48, Class B)
# 발효 낙엽 공룡 부화 둔덕 — Steaming compost-mound incubator nest with rotting ferns & buried eggs.
# ---------------------------------------------------------------------------
def make_nst_mnd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    sol = R["soil"]
    cha = R["cha"]
    aka = R["aka"]
    stw = R["straw"]
    dwd = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    whi = R["white"]

    # Fresh green jungle ferns framing base of warm compost mound
    c.fern_sprig(9, 36, 195, 7, 0.4, fol)
    c.fern_sprig(39, 36, -15, 7, 0.4, fol)

    # Dome-shaped fermenting leaf-litter & humus mound (x=5..42, y=16..42)
    for y in range(16, 43):
        t = (y - 16) / 26.0
        hw = int(round(9.0 + 10.5 * math.sin(t * math.pi * 0.58)))
        for x in range(24 - hw, 24 + hw + 1):
            nx = (x - 24.0) / max(1.0, float(hw))
            lit = -0.5 * nx - 0.5 * (1.0 - t)
            # Rich patchwork of decomposing amber-rust fern mulch, dark humus & straw
            patch = (x * 7 + y * 11) % 9
            if patch in (0, 1):
                col = aka[4] if lit > 0 else aka[2]
            elif patch in (2, 3):
                col = stw[3] if lit > -0.1 else stw[1]
            elif patch == 4:
                col = mos[3] if lit > 0 else fol[2]
            else:
                col = cha[4] if lit > 0.1 else (sol[2] if lit > -0.2 else sol[1])
            c.px(x, y, col)

    # Mossy clumps & decomposing fern fronds draped across mound slopes
    c.foliage_lobe(13.5, 34.0, 6.0, 3.5, mos, seed=1.1)
    c.foliage_lobe(34.5, 34.5, 6.0, 3.5, fol, seed=2.4)
    c.fern_sprig(17, 29, 175, 6, 0.4, grn)

    # Dug central incubation vent pocket at summit (cx=24, cy=19.5) revealing half-buried eggs!
    c.ellipse(24.0, 19.5, 8.2, 4.0, dwd[1])
    c.dino_egg(21.0, 18.2, 2.8, 3.4, crm, cha[3], stw[4], seed=2)
    c.dino_egg(27.0, 18.4, 2.8, 3.4, crm, cha[3], stw[4], seed=5)
    c.dino_egg(24.0, 19.2, 3.0, 3.5, crm, cha[3], stw[4], seed=9)
    # Warm compost mulch tucked over lower half of buried eggs
    for x in range(17, 32):
        c.px(x, 21 + (x % 2), aka[3] if x % 3 == 0 else cha[3])
        c.px(x, 22 + (x % 2), sol[1])

    c.outline(dwd[0])
    c.shadow_under(24.5, 43.2, 19.5, 2.8, fol[0])

    # Delicate fermentation steam wisps curling upward from warm nest crater AFTER outline!
    steam = [
        (20, 13, cwh[4]), (19, 11, cwh[5]), (20, 9, whi[6]), (19, 7, cwh[4]),
        (25, 12, cwh[5]), (26, 10, whi[6]), (25, 8, cwh[5]), (26, 6, cwh[4]),
        (29, 14, cwh[4]), (30, 12, cwh[5]),
    ]
    for sx, sy, sc in steam:
        c.px(sx, sy, sc)
    return c


# ---------------------------------------------------------------------------
# 6. ph-w02-nst-shl (2x2 = 32x32, Class B)
# 깨진 거대 공룡알 껍질 무더기 — Scatter of jagged bleached-and-speckled hatched eggshell halves.
# ---------------------------------------------------------------------------
def make_nst_shl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    sol = R["soil"]
    fol = R["foliage"]
    mos = R["moss"]
    grn = R["green"]
    crm = R["cream"]
    kin = R["kinari"]
    cha = R["cha"]
    dwd = R["darkwood"]

    # Mossy dirt & small fern tufts bed
    c.ellipse(16.0, 21.5, 12.2, 6.2, sol[1])
    c.foliage_lobe(11.5, 20.5, 6.5, 4.0, mos, seed=0.8)
    c.foliage_lobe(21.0, 21.5, 6.5, 4.0, fol, seed=2.2)
    c.fern_sprig(10, 18, 205, 5, 0.3, grn)

    # 1) Back-left large convex speckled eggshell dome half (cx=12, cy=15)
    c.dino_egg(12.0, 15.5, 4.8, 4.2, crm, cha[3], mos[3], seed=4)
    # Jagged broken bottom rim
    c.polygon([(8, 18), (10, 16), (12, 19), (14, 17), (16, 19), (16, 20), (8, 20)], sol[1])

    # 2) Right upturned concave eggshell cup showing shaded inner hollow (cx=21, cy=17.5)
    c.dino_egg(21.0, 18.0, 4.6, 3.8, crm, cha[3], mos[3], seed=8)
    c.ellipse(21.0, 16.8, 3.5, 2.0, kin[1])
    c.ellipse(21.2, 17.2, 2.5, 1.3, kin[0])
    for jx in (17, 19, 22, 24):
        c.px(jx, 15, crm[6])

    # 3) Front-center jagged broken shell shard & smaller chips
    c.polygon([(11, 22), (15, 20), (18, 23), (14, 25)], crm[5])
    c.px(13, 22, cha[3])
    c.px(15, 23, crm[3])
    for cx_s, cy_s in ((7, 22), (25, 22), (19, 25), (10, 25)):
        c.rect(cx_s, cy_s, cx_s + 1, cy_s, crm[6])

    c.outline(dwd[0])
    c.shadow_under(16.5, 27.5, 12.2, 2.2, fol[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w02-nst-den (4x3 = 64x48, Class A)
# 바위 밑 육식공룡 은신 굴 — Low mossy basalt overhang shadowed inside with gnawed bones outside.
# ---------------------------------------------------------------------------
def make_nst_den() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    kur = R["kuro"]
    asp = R["asphalt"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    crm = R["cream"]
    whi = R["white"]
    ink = R["ink"]

    # Trampled dirt apron before the predator lair (y=34..43)
    c.ellipse(32.0, 38.5, 24.5, 5.2, sol[1])
    c.ellipse(32.0, 39.0, 19.5, 4.0, sol[2])

    # Rugged multi-faceted volcanic basalt rock bluff & overhang (x=5..58, y=7..38)
    c.polygon([(6, 36), (9, 17), (20, 9), (45, 9), (56, 18), (58, 36), (49, 39), (14, 39)], kur[2])
    # Top-left sunlit basalt table & brow facets
    c.polygon([(10, 17), (20, 9), (43, 10), (38, 19), (15, 20)], stn[4])
    c.polygon([(7, 35), (10, 17), (18, 20), (16, 38)], stn[3])
    c.polygon([(43, 10), (55, 18), (57, 35), (47, 38), (44, 21)], kur[1])
    # Chiseled rock strata cracks & brow rim highlight
    c.hline(19, 43, 20, stn[5])
    c.line(12, 24, 17, 27, kur[0])
    c.line(48, 23, 55, 27, kur[0])

    # Pitch-dark predator den cavern mouth underneath basalt overhang (x=17..46, y=22..38)
    c.polygon([(17, 38), (19, 24), (27, 21), (38, 21), (45, 25), (46, 38)], asp[0])
    c.polygon([(19, 38), (21, 25), (28, 23), (37, 23), (43, 26), (44, 38)], ink[0])

    # Lush multi-lobed emerald moss & jungle fern mantle draping over top of basalt bluff
    c.foliage_lobe(23.0, 10.5, 10.5, 5.0, fol, seed=0.7)
    c.foliage_lobe(36.0, 11.0, 10.5, 5.0, grn, seed=1.9)
    c.foliage_lobe(14.0, 15.0, 7.0, 4.2, mos, seed=3.1)
    c.foliage_lobe(49.0, 16.0, 7.0, 4.2, fol, seed=4.2)
    c.fern_sprig(11, 14, 200, 7, 0.5, grn)
    c.fern_sprig(52, 15, -20, 7, 0.5, fol)

    # Scattered bleached ivory gnawed dinosaur bones outside cavern mouth!
    # Curved rib cage fragment on left apron (x=18..25, y=36..41)
    for dx in range(6):
        c.px(19 + dx, 37 - (1 if 1 <= dx <= 4 else 0), whi[5])
        c.px(21 + dx, 39 - (1 if 1 <= dx <= 4 else 0), crm[5])
    # Heavy gnawed dinosaur femur bone on right-front apron (x=35..45, y=38..41)
    c.hline(36, 43, 39, whi[5])
    c.hline(36, 43, 40, crm[3])
    c.rect(35, 38, 36, 41, whi[6])  # left condyle knob
    c.rect(43, 38, 44, 41, crm[5])  # right condyle knob

    c.outline(kur[0])
    c.shadow_under(32.5, 43.2, 26.5, 3.0, fol[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w02-nst-rub (3x2 = 48x32, Class B)
# 초식공룡 등 긁는 거대 바위 — Smoothly polished granite boulder surrounded by scales & trampled ferns.
# ---------------------------------------------------------------------------
def make_nst_rub() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    sol = R["soil"]
    cha = R["cha"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    yel = R["yellow"]

    # Trampled dirt rubbing ring & flattened fern shoots around boulder base
    c.ellipse(24.0, 23.0, 19.5, 5.8, sol[2])
    c.ellipse(24.0, 22.8, 17.5, 4.8, sol[1])
    c.fern_sprig(9, 23, 190, 6, 0.2, fol)
    c.fern_sprig(39, 23, -10, 6, 0.2, grn)
    c.fern_sprig(15, 26, 165, 5, 0.2, grn)

    # Massive rounded granite rubbing boulder (x=10..37, y=5..24)
    for y in range(5, 25):
        t = (y - 5) / 19.0
        hw = int(round(13.5 * math.sin(max(0.12, min(0.96, t * 0.85 + 0.12)) * math.pi)))
        for x in range(24 - hw, 24 + hw + 1):
            nx = (x - 24.0) / max(1.0, float(hw))
            ny = (y - 14.0) / 10.0
            lit = -0.55 * nx - 0.60 * ny
            # Smooth glossy polished rubbing belt across mid-flank (y=13..19)!
            if 13 <= y <= 19 and -0.75 < nx < 0.65:
                col = cwh[5] if lit > 0.15 else (con[5] if lit > -0.2 else stn[4])
                if y in (15, 17) and (x + y) % 5 == 0:
                    col = cha[4]  # mud-rubbed hide streak
            else:
                col = con[5] if lit > 0.38 else (stn[4] if lit > 0.05 else (stn[2] if lit > -0.3 else kur[2]))
                if (x * 7 + y * 3) % 8 == 0:
                    col = stn[3] if lit < 0 else con[6]
            c.px(x, y, col)

    # Small moss tuft surviving only on very top out-of-reach crown
    c.foliage_lobe(23.0, 6.5, 4.5, 2.0, fol, seed=1.5)

    c.outline(kur[0])
    c.shadow_under(24.5, 28.0, 19.5, 2.5, fol[0])

    # Shed turquoise-emerald & amber dinosaur osteoderm scales scattered on trampled dirt AFTER outline
    for sx, sy, sc in ((11, 24, tel[4]), (12, 24, tel[5]), (19, 26, yel[4]), (29, 26, tel[5]), (35, 24, tel[4]), (24, 25, yel[5])):
        c.px(sx, sy, sc)
    return c


# ---------------------------------------------------------------------------
# 9. ph-w02-nst-wal (4x3 = 64x48, Class B, decal: true)
# 공룡 진흙 목욕 웅덩이 — Wide sunken mud-wallow puddle ringed by giant three-toed footprints.
# ---------------------------------------------------------------------------
def make_nst_wal() -> Canvas:
    c = Canvas(4, 3)  # 64x48 (flat sunken ground decal!)
    sol = R["soil"]
    cha = R["cha"]
    dwd = R["darkwood"]
    tel = R["teal"]
    stw = R["straw"]
    mos = R["moss"]
    fol = R["foliage"]

    # Wide organic multi-lobed trampled mud wallow apron
    c.ellipse(32.0, 24.0, 26.5, 16.5, sol[2])
    c.ellipse(19.0, 25.0, 14.5, 12.0, sol[2])
    c.ellipse(45.0, 23.5, 14.5, 12.0, cha[3])
    c.foliage_lobe(11.0, 14.5, 4.8, 3.0, mos, seed=0.8)
    c.foliage_lobe(53.0, 33.0, 5.0, 3.0, fol, seed=2.4)

    # Sunken central mud-bath basin (3/4 dark north mud bank + glossy wet mud/water pool)
    c.ellipse(32.0, 23.0, 18.5, 10.2, dwd[1])
    c.ellipse(32.0, 24.6, 17.8, 8.8, sol[0])
    c.ellipse(31.5, 25.0, 14.5, 6.8, tel[0])
    c.ellipse(30.5, 25.2, 10.5, 4.6, tel[1])
    # Muddy wallow roll ridges & water sheen highlights inside puddle
    c.hline(22, 36, 23, sol[1])
    c.hline(25, 39, 27, tel[2])
    c.hline(27, 33, 25, stw[3])
    c.px(28, 24, tel[4])
    c.px(35, 26, tel[3])

    def stamp_dino_track(cx: int, cy: int, dx_dir: float, dy_dir: float) -> None:
        """Stamp an oversized 3-toed dinosaur footprint filled with rainwater."""
        ang = math.atan2(dy_dir, dx_dir)
        # Heel pad
        c.ellipse(cx, cy, 2.2, 1.8, dwd[0])
        # Three splayed toes
        for off in (-0.52, 0.0, 0.52):
            ta = ang + off
            tx = int(round(cx + math.cos(ta) * 4.2))
            ty = int(round(cy + math.sin(ta) * 3.2))
            c.line(cx, cy, tx, ty, dwd[0])
            c.px(tx, ty, sol[0])
        c.px(cx, cy, tel[2])  # rainwater glint inside deep footprint

    # 5 giant 3-toed dinosaur footprints stamped around the muddy wallow rim!
    stamp_dino_track(11, 25, 1.0, -0.2)
    stamp_dino_track(18, 36, 0.8, -0.5)
    stamp_dino_track(33, 38, 0.2, -1.0)
    stamp_dino_track(49, 26, -1.0, 0.2)
    stamp_dino_track(43, 12, -0.7, 0.7)

    # Crisp flat ground-contact decal outline
    c.outline(dwd[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w02-nst-cch (3x2 = 48x32, Class B)
# 육식공룡 먹이 숨김 덤불 — Crushed fern hollow partly covering giant bleached ribs & mossy stones.
# ---------------------------------------------------------------------------
def make_nst_cch() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sol = R["soil"]
    stn = R["stone"]
    kur = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    stw = R["straw"]
    crm = R["cream"]
    whi = R["white"]
    mpl = R["maple"]
    red = R["red"]

    # Scraped dirt hollow & mossy stones flanking the cache (y=16..27)
    c.ellipse(24.0, 22.0, 19.0, 6.2, sol[1])
    # Left & right mossy stones weighing down the fern cover
    c.ellipse(11.0, 21.5, 4.8, 3.4, stn[2])
    c.ellipse(10.5, 20.8, 3.6, 2.4, stn[4])
    c.foliage_lobe(10.5, 19.5, 3.5, 2.0, mos, seed=0.6)
    c.ellipse(37.5, 22.0, 4.5, 3.2, kur[2])
    c.ellipse(37.0, 21.2, 3.4, 2.2, stn[3])

    # Back crushed fern mound
    c.foliage_lobe(24.0, 15.5, 13.0, 5.5, fol, seed=1.4)

    # Partially hidden giant dinosaur carcass rib cage & maroon meaty spine peeking out!
    c.ellipse(24.0, 19.5, 8.5, 3.6, mpl[1])
    c.ellipse(23.5, 19.2, 6.5, 2.6, red[2])
    # 4 curved giant bleached ivory ribs arching upward out of the fern pile
    for rx_rib in (17, 21, 25, 29):
        for dy in range(7):
            bx = rx_rib + (1 if 1 < dy < 5 else 0)
            by = 14 + dy
            c.px(bx, by, whi[6] if dy < 3 else crm[5])
            c.px(bx + 1, by, crm[3])

    # Hastily heaped crushed emerald & wilted golden-straw fern fronds draped across middle of ribs!
    c.foliage_lobe(21.0, 20.5, 6.5, 3.5, grn, seed=2.8)
    c.foliage_lobe(29.0, 21.0, 6.0, 3.2, fol, seed=3.9)
    c.fern_sprig(22, 18, 175, 8, 0.3, grn)
    c.fern_sprig(25, 19, 12, 8, 0.3, fol)
    # Wilted broken straw-brown fern stems crisscrossed on top
    c.line(16, 21, 27, 17, stw[4])
    c.line(23, 23, 33, 18, stw[3])

    c.outline(kur[0])
    c.shadow_under(24.5, 28.0, 19.2, 2.5, fol[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w02-nst-big", 4, 3, "Class B", make_nst_big),
    ("ph-w02-nst-rap", 3, 2, "Class B", make_nst_rap),
    ("ph-w02-nst-htc", 3, 2, "Class B", make_nst_htc),
    ("ph-w02-nst-ptr", 3, 2, "Class B", make_nst_ptr),
    ("ph-w02-nst-mnd", 3, 3, "Class B", make_nst_mnd),
    ("ph-w02-nst-shl", 2, 2, "Class B", make_nst_shl),
    ("ph-w02-nst-den", 4, 3, "Class A", make_nst_den),
    ("ph-w02-nst-rub", 3, 2, "Class B", make_nst_rub),
    ("ph-w02-nst-wal", 4, 3, "Class B (decal)", make_nst_wal),
    ("ph-w02-nst-cch", 3, 2, "Class B", make_nst_cch),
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
    cell_w, cell_h = 340, 360
    stage_area_h = 250
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH02 Jurassic Flora & Jungle - Batch ph02_b07 Dinosaur Nests, Speckled Eggs, Dens & Mud Wallows (4x QA | prehistoric.json)",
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
