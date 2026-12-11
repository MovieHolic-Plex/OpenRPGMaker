#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH02 batch ph02_b10.

Slug: ph02_jurassic_flora_jungle / Batch: ph02_b10
Title: 밀림 바닥 낙엽·양치 데칼·공룡 발자국·쓰러진 덩굴 길표식 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG ground decals (decal=True across all 10 floor items, top-left light)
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

    def drop_tuck(self, col: RGBA) -> None:
        """Subtle 1px ground-contact shadow directly below opaque decal pixels."""
        snap = self.buf[:, :, 3].copy()
        for y in range(1, self.h):
            for x in range(self.w):
                if snap[y, x] == 0 and snap[y - 1, x] > 0:
                    self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w02-dec-tr3 (2x2 = 32x32, Class B, decal=True)
# Deep muddy three-toed theropod dinosaur footprint stamped into dark jungle earth.
# ---------------------------------------------------------------------------
def make_dec_tr3() -> Canvas:
    c = Canvas(2, 2)
    sol = R["soil"]
    ear = R["earth"]
    dkw = R["darkwood"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]

    # Displaced soft mud rim pushed up around the giant 3-toed stamp
    c.ellipse(16.0, 21.5, 8.5, 6.2, sol[2])
    c.poly([(13, 20), (4, 10), (9, 8), (16, 17)], sol[2])   # left toe mud berm
    c.poly([(13, 18), (15, 3), (20, 4), (19, 18)], sol[2])  # middle toe mud berm
    c.poly([(16, 17), (25, 8), (29, 12), (20, 21)], sol[2]) # right toe mud berm

    # Sunlit outer mud ridge highlights (top-left light hits outer top-left & inner bottom-right)
    c.line(5, 10, 8, 8, ear[3])
    c.line(15, 3, 19, 4, ear[3])
    c.line(20, 26, 24, 22, sol[1])

    # Deep sunken three-toed theropod impression (heel + 3 diverging digits)
    # Shadowed top-left inner wall first
    c.ellipse(16.0, 21.0, 5.5, 4.2, dkw[1])
    c.poly([(13, 19), (6, 10), (9, 10), (15, 17)], dkw[1])
    c.poly([(14, 17), (16, 5), (19, 6), (18, 17)], dkw[1])
    c.poly([(17, 17), (25, 10), (27, 12), (19, 19)], dkw[1])

    # Deepest mud floor + sunlit bottom-right inner wall
    c.ellipse(16.6, 21.6, 4.5, 3.3, sol[1])
    c.line(8, 12, 14, 19, sol[3])
    c.line(18, 7, 18, 17, sol[3])
    c.line(26, 12, 20, 19, sol[3])
    c.hline(14, 19, 24, ear[2])

    # Sharp talon claw punctures at the tip of each toe
    for tx, ty, dx, dy in [(6, 10, -2, -2), (17, 5, 0, -2), (26, 10, 2, -2)]:
        c.line(tx, ty, tx + dx, ty + dy, dkw[0])
        c.px(tx + dx, ty + dy + 1, sol[2])

    # Glistening rainwater film pooled in the deepest toe & heel depressions
    c.ellipse(16.2, 21.2, 3.0, 1.8, tel[1])
    c.px(15, 21, gls[4])
    c.px(16, 21, gls[5])
    c.px(16, 12, tel[1])
    c.px(17, 12, gls[4])

    # Tiny scattered mud clods & moss specks around edge
    for mx, my, col in [(5, 19, sol[1]), (26, 22, sol[2]), (9, 26, fol[3]), (25, 7, fol[2]), (11, 6, sol[2])]:
        c.px(mx, my, col)
        c.px(mx + 1, my, sol[1])

    return c


# ---------------------------------------------------------------------------
# 2. ph-w02-dec-sau (3x2 = 48x32, Class B, decal=True)
# Massive circular mud-rimmed sauropod footprint filled with rainwater.
# ---------------------------------------------------------------------------
def make_dec_sau() -> Canvas:
    c = Canvas(3, 2)
    sol = R["soil"]
    ear = R["earth"]
    dkw = R["darkwood"]
    tel = R["teal"]
    gls = R["glass"]
    fol = R["foliage"]

    # Broad extruded mud rim around giant circular sauropod pes print
    c.ellipse(24.0, 16.5, 19.5, 11.2, sol[1])
    c.ellipse(23.8, 16.0, 18.2, 10.2, sol[2])
    # Blunt sauropod toe-claw lobes bulging on the left-front rim
    toe_lobes = [(8.5, 11.5, 4.0, 2.8), (7.0, 16.0, 4.2, 3.0), (9.5, 20.5, 4.0, 2.8), (14.5, 24.0, 4.0, 2.5)]
    for lx, ly, lrx, lry in toe_lobes:
        c.ellipse(lx, ly, lrx, lry, sol[2])
        c.ellipse(lx - 0.5, ly - 0.4, lrx * 0.7, lry * 0.7, ear[2])

    # Top-left sunlit mud crest along upper-left rim
    c.ellipse(22.5, 14.8, 16.2, 8.8, ear[2])
    c.ellipse(24.5, 16.8, 15.2, 8.5, sol[1])

    # Sunken north/top-left inner crater wall in deep mud shadow
    c.ellipse(24.2, 16.2, 13.8, 7.6, dkw[1])
    for lx, ly, _, _ in toe_lobes:
        c.ellipse(lx + 2.5, ly + 0.2, 2.6, 1.8, dkw[1])

    # Rainwater pool filling the sunken footprint basin
    c.ellipse(24.8, 17.0, 12.6, 6.6, tel[0])
    c.ellipse(25.0, 17.3, 11.2, 5.7, tel[1])
    c.ellipse(25.4, 17.6, 8.8, 4.4, gls[3])

    # Crisp concentric rainwater ripple & sky reflection glint
    c.hline(19, 29, 15, gls[4])
    c.hline(21, 27, 16, gls[5])
    c.px(23, 16, gls[6])
    c.hline(22, 31, 20, tel[2])

    # Sunlit south-east inner mud shelf + floating tiny emerald moss specks
    c.hline(20, 32, 23, ear[3])
    for fx, fy in [(18, 18), (30, 16), (38, 11), (11, 25), (36, 24)]:
        c.px(fx, fy, fol[3])
        c.px(fx + 1, fy, fol[4])

    return c


# ---------------------------------------------------------------------------
# 3. ph-w02-dec-fer (2x2 = 32x32, Class B, decal=True)
# Flat scatter of fallen emerald fern fronds and tiny forest clover.
# ---------------------------------------------------------------------------
def make_dec_fer() -> Canvas:
    c = Canvas(2, 2)
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]

    def draw_frond(x0: float, y0: float, x1: float, y1: float, ramp: list[RGBA]) -> None:
        steps = 11
        c.line(int(x0), int(y0), int(x1), int(y1), ramp[2])
        dx = x1 - x0
        dy = y1 - y0
        length = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / length, dx / length
        for i in range(1, steps):
            t = i / steps
            cx = x0 + dx * t
            cy = y0 + dy * t
            span = (1.0 - abs(t - 0.45) * 1.3) * 4.2
            if span > 1.0:
                lx = int(round(cx + nx * span))
                ly = int(round(cy + ny * span))
                rx = int(round(cx - nx * span))
                ry = int(round(cy - ny * span))
                c.line(int(round(cx)), int(round(cy)), lx, ly, ramp[4] if i % 2 == 0 else ramp[3])
                c.line(int(round(cx)), int(round(cy)), rx, ry, ramp[3] if i % 2 == 0 else ramp[2])
                if i % 2 == 1:
                    c.px(lx, ly, ramp[5])

    # Three overlapping fallen fern fronds lying flat at natural angles
    draw_frond(5, 23, 25, 8, mid)
    draw_frond(6, 9, 26, 21, fol)
    draw_frond(13, 27, 27, 15, grn)

    # Tiny 3-leaf prehistoric forest clover tufts around edges
    clovers = [(6, 16), (17, 6), (25, 25), (10, 25), (24, 10)]
    for cx, cy in clovers:
        c.px(cx, cy, mos[2])
        c.px(cx - 1, cy, fol[4])
        c.px(cx + 1, cy, fol[5])
        c.px(cx, cy - 1, grn[5])

    c.drop_tuck(fol[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w02-dec-lvs (2x2 = 32x32, Class B, decal=True)
# Warm scatter of fan-shaped golden ginkgo leaves across dark soil.
# ---------------------------------------------------------------------------
def make_dec_lvs() -> Canvas:
    c = Canvas(2, 2)
    org = R["orange"]
    rft = R["rooftile"]
    yel = R["yellow"]
    cha = R["cha"]
    sol = R["soil"]

    # Small soft humus patches underneath leaf cluster
    c.ellipse(15.5, 16.5, 10.5, 7.2, sol[1])
    c.ellipse(11.0, 13.0, 5.0, 3.5, sol[2])

    def ginkgo_fan(cx: int, cy: int, dx: int, dy: int, c_hi: RGBA, c_mid: RGBA, c_stem: RGBA) -> None:
        # Short petiole stem + bilobed fan blade
        c.px(cx - dx, cy - dy, c_stem)
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, c_mid)
        c.px(cx + dx - dy, cy + dy + dx, c_hi)
        c.px(cx + dx + dy, cy + dy - dx, c_hi)
        c.px(cx + dx * 2 - dy, cy + dy * 2 + dx, c_hi)
        c.px(cx + dx * 2 + dy, cy + dy * 2 - dx, c_mid)
        # Characteristic bilobed notch at fan center tip is left open/darker

    fans = [
        (8, 12, 1, -1, yel[5], org[4], cha[3]),
        (14, 9, 1, 0, rft[6], org[4], cha[4]),
        (21, 10, 0, 1, org[5], rft[4], cha[2]),
        (11, 17, -1, 1, org[5], org[3], cha[3]),
        (17, 15, 1, 1, yel[5], rft[5], cha[4]),
        (24, 16, 1, 0, org[4], rft[3], cha[2]),
        (9, 22, 1, 0, yel[4], cha[5], cha[2]),
        (15, 21, 0, 1, org[5], org[4], cha[3]),
        (21, 22, -1, 0, rft[6], org[4], cha[3]),
        (13, 13, 0, -1, yel[5], org[5], cha[4]),
    ]
    for args in fans:
        ginkgo_fan(*args)

    c.drop_tuck(sol[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w02-dec-mos (3x2 = 48x32, Class B, decal=True)
# Soft irregular carpet of velvety prehistoric forest moss.
# ---------------------------------------------------------------------------
def make_dec_mos() -> Canvas:
    c = Canvas(3, 2)
    fol = R["foliage"]
    lwn = R["lawn"]
    mos = R["moss"]
    mid = R["midori"]
    yel = R["yellow"]

    # Organic multi-lobed low-profile velvety moss mat (2-4px cushion clusters, gentle ground contrast)
    blobs = [
        (15.0, 16.0, 10.5, 6.8),
        (26.0, 15.0, 12.0, 7.8),
        (34.5, 18.0, 9.2, 5.8),
        (21.0, 20.5, 9.5, 5.2),
        (11.0, 19.5, 6.5, 4.0),
    ]
    for bx, by, brx, bry in blobs:
        c.ellipse(bx, by + 1.0, brx, bry, fol[1])
        c.ellipse(bx, by, brx - 0.8, bry - 0.6, fol[2])
        c.ellipse(bx - 0.5, by - 0.5, brx - 2.0, bry - 1.4, lwn[2])

    # Velvety 3-4px cushion pillows across the moss carpet
    cushions = [
        (10, 16, 3, lwn[3], lwn[4]),
        (15, 13, 4, fol[3], lwn[4]),
        (21, 12, 4, lwn[3], mid[4]),
        (27, 11, 4, fol[3], lwn[4]),
        (32, 14, 3, mos[3], mid[4]),
        (17, 18, 4, lwn[2], lwn[4]),
        (24, 16, 5, fol[3], lwn[5]),
        (30, 18, 4, lwn[3], lwn[4]),
        (37, 18, 3, mos[2], mos[3]),
        (21, 21, 3, fol[2], lwn[3]),
    ]
    for cx, cy, r, c_mid, c_hi in cushions:
        c.ellipse(cx, cy, r, max(2, r - 1), c_mid)
        c.ellipse(cx - 0.7, cy - 0.6, max(1.2, r * 0.55), max(1.0, (r - 1) * 0.55), c_hi)

    # Satellite moss islands & tiny golden sporophyte capsules
    for sx, sy in [(6, 21), (41, 15), (36, 10), (14, 24)]:
        c.ellipse(sx, sy, 2.0, 1.3, fol[2])
        c.px(sx, sy, lwn[4])
    for px, py in [(16, 12), (25, 14), (31, 17), (19, 19)]:
        c.px(px, py, yel[4])

    return c


# ---------------------------------------------------------------------------
# 6. ph-w02-dec-vin (3x1 = 48x16, Class B, decal=True)
# Twisted woody ground vine creeping horizontally with small emerald leaves.
# ---------------------------------------------------------------------------
def make_dec_vin() -> Canvas:
    c = Canvas(3, 1)
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]

    # Primary braided woody liana creeping horizontally across the 48x16 strip
    for x in range(3, 45):
        y = int(round(8.0 + 2.4 * math.sin((x - 3) * 0.21)))
        c.px(x, y - 1, ced[4])
        c.px(x, y, wod[3])
        c.px(x, y + 1, dkw[1])
        # Secondary twisted vine strand wrapping over/under
        y2 = int(round(8.2 - 1.8 * math.sin((x - 3) * 0.21 + 0.9)))
        if (x // 4) % 2 == 0:
            c.px(x, y2, ced[3])
            c.px(x, y2 + 1, wod[1])

    # Small branching tendrils curling outward
    for bx, by, dx, dy in [(9, 9, -3, 3), (18, 6, 3, -3), (28, 10, 3, 3), (38, 6, 4, -2)]:
        c.line(bx, by, bx + dx, by + dy, wod[3])
        c.px(bx + dx, by + dy, ced[4])

    # Glossy small emerald creeper leaves sprouting along the vine
    leaf_pts = [(7, 6), (13, 11), (19, 5), (24, 10), (31, 5), (36, 11), (42, 8)]
    for lx, ly in leaf_pts:
        c.rect(lx - 1, ly - 1, lx + 1, ly + 1, fol[3])
        c.px(lx - 1, ly - 1, grn[4])
        c.px(lx, ly - 1, fol[5])
        c.px(lx + 1, ly + 1, fol[1])

    return c


# ---------------------------------------------------------------------------
# 7. ph-w02-dec-flw (2x2 = 32x32, Class B, decal=True)
# Low ground tuft of tiny pale-yellow and crimson prehistoric wildflowers.
# ---------------------------------------------------------------------------
def make_dec_flw() -> Canvas:
    c = Canvas(2, 2)
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    crm = R["cream"]
    org = R["orange"]

    # Low ground rosette of broad basal leaves
    rosettes = [
        (16, 16, 7, 5), (10, 17, 5, 3.5), (22, 17, 5, 3.5),
        (14, 12, 4.5, 3.2), (18, 21, 5, 3.2),
    ]
    for rx, ry, wrx, wry in rosettes:
        c.ellipse(rx, ry + 1, wrx, wry, fol[1])
        c.ellipse(rx, ry, wrx - 0.6, wry - 0.5, fol[3])
        c.ellipse(rx - 0.6, ry - 0.5, wrx * 0.6, wry * 0.6, grn[3])

    # Radiating pointed ground leaves
    for lx, ly in [(5, 16), (26, 16), (11, 9), (21, 10), (9, 23), (23, 22)]:
        c.line(16, 16, lx, ly, fol[4])
        c.px(lx, ly, mos[4])

    # Tiny crimson & pale-yellow prehistoric cup wildflowers
    crimson_flowers = [(11, 14), (20, 13), (15, 20), (23, 18)]
    for fx, fy in crimson_flowers:
        c.px(fx - 1, fy, red[4])
        c.px(fx + 1, fy, red[3])
        c.px(fx, fy - 1, pnk[4])
        c.px(fx, fy + 1, red[2])
        c.px(fx, fy, yel[5])

    yellow_flowers = [(15, 12), (9, 19), (18, 16), (13, 17), (21, 21)]
    for fx, fy in yellow_flowers:
        c.px(fx - 1, fy, crm[5])
        c.px(fx + 1, fy, yel[4])
        c.px(fx, fy - 1, crm[6])
        c.px(fx, fy + 1, yel[3])
        c.px(fx, fy, org[4])

    c.drop_tuck(fol[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w02-dec-brn (2x2 = 32x32, Class B, decal=True)
# Natural forest-floor debris of fallen conifer cones, bark chips, and twigs.
# ---------------------------------------------------------------------------
def make_dec_brn() -> Canvas:
    c = Canvas(2, 2)
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    brk = R["brick"]
    flw = R["floorwood"]
    fol = R["foliage"]
    sol = R["soil"]

    # Fallen flaky redwood bark chips lying flat
    c.poly([(7, 18), (14, 16), (16, 20), (9, 22)], brk[2])
    c.hline(8, 13, 17, cha[4])
    c.poly([(18, 9), (25, 11), (24, 14), (17, 12)], cha[3])
    c.hline(19, 24, 10, cha[5])

    # Snapped forked conifer twigs crossing organically
    c.line(5, 12, 24, 21, wod[3])
    c.line(5, 11, 24, 20, ced[4])
    c.line(16, 17, 22, 13, ced[4])  # fork branch
    c.line(10, 24, 26, 16, wod[2])
    c.line(11, 23, 26, 15, ced[3])

    # Small fallen emerald pine needle sprays attached to twigs
    for nx, ny in [(6, 10), (8, 9), (22, 12), (24, 13), (12, 25)]:
        c.px(nx, ny, fol[3])
        c.px(nx + 1, ny - 1, fol[4])

    # Three scaly woody araucaria conifer cones
    cones = [(12, 13, 3.0, 2.2), (20, 22, 3.2, 2.2), (25, 18, 2.4, 1.8)]
    for cx, cy, rx, ry in cones:
        c.ellipse(cx, cy, rx, ry, dkw[2])
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 0.92:
                    if (x + y) % 2 == 0:
                        c.px(x, y, flw[4] if dx + dy < 0 else cha[3])
                    else:
                        c.px(x, y, cha[2])

    c.drop_tuck(sol[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w02-dec-pth (3x2 = 48x32, Class B, decal=True)
# Worn packed-mud wildlife track with crushed fern edges.
# ---------------------------------------------------------------------------
def make_dec_pth() -> Canvas:
    c = Canvas(3, 2)
    sol = R["soil"]
    ear = R["earth"]
    stw = R["straw"]
    stn = R["stone"]
    fol = R["foliage"]
    mos = R["moss"]

    # Curving worn packed-mud wildlife path across 48x32
    for x in range(2, 46):
        cy = 16.0 + 2.2 * math.sin((x - 2) * 0.14)
        half_w = 7.2 + 1.1 * math.cos(x * 0.27)
        y0 = int(round(cy - half_w))
        y1 = int(round(cy + half_w))
        for y in range(y0, y1 + 1):
            d = abs(y - cy) / max(1.0, half_w)
            if d > 0.80:
                col = sol[2] if (x + y) % 2 == 0 else ear[1]
            elif d > 0.42:
                col = ear[2] if (x * 3 + y) % 4 != 0 else sol[3]
            else:
                # Packed trampled mud core (calm low-contrast earth ramp)
                col = ear[3] if (x + y * 2) % 5 != 0 else stw[2]
            c.px(x, y, col)

    # Small three-toed wildlife track stamps pressed along the packed trail
    for tx, ty in [(13, 15), (25, 18), (36, 15)]:
        c.rect(tx - 1, ty, tx + 1, ty + 1, sol[1])
        c.px(tx - 2, ty - 1, sol[1])
        c.px(tx, ty - 2, sol[1])
        c.px(tx + 2, ty - 1, sol[1])
        c.px(tx, ty + 2, ear[4])

    # Small embedded river pebbles along track shoulder
    for px, py in [(9, 19), (20, 12), (31, 21), (41, 13)]:
        c.px(px, py, stn[3])
        c.px(px + 1, py, stn[1])

    # Crushed emerald fern & moss tufts bordering upper and lower mud edges
    border_tufts = [(7, 9), (17, 9), (29, 10), (39, 8), (11, 23), (22, 25), (34, 24), (42, 21)]
    for fx, fy in border_tufts:
        c.ellipse(fx, fy, 2.8, 1.6, fol[1])
        c.hline(fx - 2, fx + 1, fy, fol[3])
        c.px(fx - 1, fy - 1, mos[3])

    return c


# ---------------------------------------------------------------------------
# 10. ph-w02-dec-pdl (3x2 = 48x32, Class B, decal=True)
# Reflective shallow rainwater puddle rimmed with mud and floating moss.
# ---------------------------------------------------------------------------
def make_dec_pdl() -> Canvas:
    c = Canvas(3, 2)
    sol = R["soil"]
    ear = R["earth"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    grn = R["green"]

    # Organic two-lobed mud-rimmed rainwater puddle
    lobes = [(20.0, 16.5, 14.5, 8.2), (31.5, 15.5, 11.5, 7.2), (11.5, 18.0, 7.5, 4.8)]
    for lx, ly, lrx, lry in lobes:
        c.ellipse(lx, ly, lrx + 1.8, lry + 1.4, sol[2])
        c.ellipse(lx, ly + 0.3, lrx + 0.8, lry + 0.6, sol[1])

    # Shallow reflective water body
    for lx, ly, lrx, lry in lobes:
        c.ellipse(lx, ly + 0.6, lrx - 0.6, lry - 0.6, tel[1])
        c.ellipse(lx + 0.4, ly + 1.0, lrx - 2.0, lry - 1.5, gls[3])

    # Crisp 1px north mud bank lip shadow along top water edge
    for x in range(5, 43):
        for y in range(6, 18):
            if c.buf[y, x, 3] == 255 and tuple(c.buf[y, x, :3]) in {tel[1][:3], gls[3][:3]}:
                if tuple(c.buf[y - 1, x, :3]) in {sol[1][:3], sol[2][:3]}:
                    c.px(x, y, tel[0])
                break

    # Horizontal pixel water sheen & sky reflection bars
    c.hline(14, 25, 14, gls[4])
    c.hline(17, 23, 15, gls[5])
    c.px(19, 15, gls[6])
    c.hline(27, 36, 14, gls[4])
    c.hline(29, 34, 15, gls[5])
    c.hline(18, 28, 19, tel[2])

    # Floating moss & duckweed pads inside and along muddy shore
    for mx, my in [(12, 18), (25, 17), (36, 16), (15, 23), (32, 9)]:
        c.rect(mx, my, mx + 2, my + 1, fol[2])
        c.px(mx, my, fol[4])
        c.px(mx + 1, my, grn[4])

    # Damp mud pebbles along south shore
    for px, py in [(20, 24), (29, 22), (9, 14)]:
        c.px(px, py, ear[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w02-dec-tr3", 2, 2, "Class B (decal)", make_dec_tr3),
    ("ph-w02-dec-sau", 3, 2, "Class B (decal)", make_dec_sau),
    ("ph-w02-dec-fer", 2, 2, "Class B (decal)", make_dec_fer),
    ("ph-w02-dec-lvs", 2, 2, "Class B (decal)", make_dec_lvs),
    ("ph-w02-dec-mos", 3, 2, "Class B (decal)", make_dec_mos),
    ("ph-w02-dec-vin", 3, 1, "Class B (decal)", make_dec_vin),
    ("ph-w02-dec-flw", 2, 2, "Class B (decal)", make_dec_flw),
    ("ph-w02-dec-brn", 2, 2, "Class B (decal)", make_dec_brn),
    ("ph-w02-dec-pth", 3, 2, "Class B (decal)", make_dec_pth),
    ("ph-w02-dec-pdl", 3, 2, "Class B (decal)", make_dec_pdl),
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
    cell_w, cell_h = 344, 300
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 22, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH02 Jurassic Flora & Jungle - Batch ph02_b10 Jungle Floor Decals, Footprints & Trails (4x QA | prehistoric.json)",
        fill=(228, 242, 234, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(26, 34, 32, 255), outline=(56, 76, 70, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)

        stage_area_h = 196
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_area_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 48, 46, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(48, 60, 56, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 82, 76, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 82, 76, 255))

        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(list(box4), outline=(86, 110, 102, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        footer_top = y0 + 12 + stage_area_h + 10
        ix = x0 + cell_w - sw - 16
        iy = footer_top + max(0, (64 - sh) // 2)
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap = not (box1[2] < box4[0] or box1[0] > box4[2] or box1[3] < box4[1] or box1[1] > box4[3])
        if overlap:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x sprite box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 44, 255), outline=(88, 114, 104, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w02-", "")
        draw.text((x0 + 14, footer_top + 12), f"{idx + 1}. {short_id}", fill=(235, 246, 240, 255))
        draw.text((x0 + 14, footer_top + 30), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 180, 168, 255))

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
