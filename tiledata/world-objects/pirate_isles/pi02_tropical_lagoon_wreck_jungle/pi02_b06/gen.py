#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI02 batch pi02_b06.

Slug: pi02_tropical_lagoon_wreck_jungle / Batch: pi02_b06
Title: 해적 비밀 동굴 보물산·해골·종유석·황금성배·수레 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top-left lighting, hang/decal respected)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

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
# 1. pi-w02-cav-hord (4x3 = 64x48, Class C)
# Gleaming mountain of gold doubloons, ruby goblets, jeweled crowns, and spilled chests in a treasure cave.
# ---------------------------------------------------------------------------
def make_cav_hord() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    fl = R["foliage"]
    bl = R["blue"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]
    wh = R["white"]

    # Base broad mounds of gold coins (overlapping organic 3/4 dunes)
    c.ellipse(32, 34, 27, 10, og[2])
    c.ellipse(22, 31, 18, 9, og[3])
    c.ellipse(42, 32, 16, 8, og[2])
    c.ellipse(33, 25, 19, 10, og[3])
    c.ellipse(32, 19, 13, 8, og[4])
    c.ellipse(30, 15, 8, 5, rt[5])

    # Coin cluster texture across mound (sunlit top-left gold vs warm bronze shadow bottom-right)
    for y in range(11, 44):
        for x in range(5, 60):
            if c.get_alpha(x, y) == 255:
                h = (x * 11 + y * 17) % 9
                sunlit = (x - 32) + (y - 26) < -2
                if h in (0, 1):
                    c.px(x, y, rt[6] if sunlit else og[4])
                elif h in (2, 3):
                    c.px(x, y, og[5] if sunlit else rt[4])
                elif h == 4 and (x + y) % 2 == 0:
                    c.px(x, y, yl[4] if sunlit else og[2])
                elif y > 39 and h >= 6:
                    c.px(x, y, og[1])

    # Open spilled treasure chest embedded in left slope (x=8..22, y=21..36)
    # Tilted open lid behind
    c.poly([(8, 23), (20, 20), (21, 25), (9, 27)], dw[2])
    c.line(8, 23, 20, 20, og[4])  # brass lid band
    c.line(13, 22, 14, 26, st[3])
    # Chest interior brimming with gems & gold
    c.poly([(9, 27), (21, 25), (22, 29), (10, 31)], og[5])
    c.px(13, 27, rd[4])
    c.px(14, 27, rd[5])
    c.px(17, 26, fl[5])
    c.px(18, 27, bl[4])
    # Chest front & side box
    c.poly([(9, 28), (19, 28), (19, 36), (9, 35)], wd[3])
    c.poly([(19, 28), (22, 26), (22, 34), (19, 36)], dw[2])
    c.frame(9, 28, 19, 35, st[2])
    c.rect(13, 30, 15, 32, og[4])  # brass lockplate
    # Pearl necklace draping out of chest onto gold
    for px0, py0 in ((11, 31), (12, 33), (13, 35), (15, 36), (17, 36), (18, 34)):
        c.px(px0, py0, wh[5])

    # Jeweled Royal Crown perched atop hoard apex (x=27..37, y=7..14)
    c.rect(28, 11, 36, 14, og[4])
    c.hline(28, 36, 14, og[2])
    c.hline(28, 36, 11, rt[6])
    # Crown points
    for cx_pt in (28, 30, 32, 34, 36):
        c.vline(cx_pt, 8 if cx_pt == 32 else 9, 11, og[5] if cx_pt <= 32 else og[3])
    c.rect(30, 9, 34, 11, rd[3])  # velvet cap inside crown
    c.px(30, 12, rd[4])
    c.px(32, 12, tl[4])
    c.px(34, 12, rd[4])

    # Stacked gold bullion ingots in center-front (x=25..35, y=33..39)
    for ix, iy in ((26, 36), (31, 36), (28, 34)):
        c.rect(ix, iy, ix + 4, iy + 2, og[4])
        c.hline(ix, ix + 4, iy, rt[6])
        c.vline(ix + 4, iy, iy + 2, og[2])

    # Ornate ruby-set golden goblet/chalice on right slope (x=43..49, y=22..31)
    c.ellipse(46, 23, 3, 1.5, rt[6])
    c.ellipse(46, 23, 2, 0.8, rd[2])
    c.poly([(43, 23), (49, 23), (47, 27), (45, 27)], og[4])
    c.vline(46, 27, 30, og[3])
    c.hline(44, 48, 30, og[4])
    c.px(45, 25, rd[4])
    c.px(47, 25, rd[3])

    # Scattered large cut gemstones embedded in gold pile
    gems = [
        (24, 21, rd[3], rd[5]),
        (38, 19, fl[4], fl[6]),
        (37, 29, bl[3], bl[5]),
        (51, 33, rd[3], rd[5]),
        (21, 39, tl[3], tl[5]),
        (42, 38, fl[4], fl[6]),
    ]
    for gx, gy, c_base, c_hi in gems:
        c.rect(gx, gy, gx + 1, gy + 1, c_base)
        c.px(gx, gy, c_hi)

    c.shadow_ellipse(32, 43, 27, 3, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline brilliant treasure sparkle glints
    for sx, sy, scol in (
        (32, 7, wh[6]),
        (29, 11, rt[6]),
        (16, 21, rt[6]),
        (27, 24, wh[6]),
        (34, 22, rt[6]),
        (45, 23, wh[6]),
        (29, 34, wh[6]),
        (38, 19, wh[6]),
        (12, 33, wh[6]),
    ):
        c.px_if_opaque(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 2. pi-w02-cav-skl (2x2 = 32x32, Class B)
# Seated bleached pirate skeleton wearing a tattered tricorn hat clutching a rusty cutlass and treasure map.
# ---------------------------------------------------------------------------
def make_cav_skl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    cr = R["cream"]
    nv = R["navy"]
    rd = R["red"]
    og = R["orange"]
    st = R["steel"]
    br = R["brick"]
    dw = R["darkwood"]

    # Tattered crimson pirate frock coat draped behind seated torso (x=9..22, y=15..27)
    c.poly([(10, 15), (21, 15), (23, 26), (8, 26)], rd[1])
    c.poly([(10, 15), (14, 15), (12, 26), (8, 26)], rd[2])
    c.px(11, 22, og[3])  # brass coat button
    c.px(11, 24, og[3])

    # Seated bleached pelvis & crossed leg bones / boots at base (y=22..28)
    c.ellipse(15.5, 24, 4, 2, cr[3])
    # Left & right bent femur/tibia bones
    c.line(12, 24, 7, 27, cr[4])
    c.line(12, 25, 8, 28, cr[3])
    c.rect(6, 26, 8, 28, dw[2])  # tattered boot
    c.line(18, 24, 23, 27, cr[4])
    c.line(18, 25, 22, 28, cr[2])
    c.rect(22, 26, 24, 28, dw[1])

    # Ribcage & spine (x=12..19, y=15..22)
    c.vline(15, 15, 23, cr[4])
    c.vline(16, 15, 23, cr[2])
    for ry in (16, 18, 20):
        c.hline(12, 19, ry, cr[5] if ry == 16 else cr[4])
        c.px(15, ry, ink)

    # Left bony arm clutching rolled parchment treasure map (x=4..11, y=17..24)
    c.line(11, 16, 8, 20, cr[4])
    # Rolled map scroll angled on lap/knee
    c.poly([(4, 19), (11, 18), (12, 22), (5, 23)], cr[4])
    c.hline(5, 11, 19, cr[5])
    c.px(8, 20, rd[3])  # red X mark on map!
    c.px(9, 21, rd[3])
    c.px(9, 20, rd[3])
    c.px(8, 21, rd[3])
    c.px(8, 19, cr[6])  # bony fingers

    # Right bony arm resting on rusted cutlass planted into cave floor (x=19..27, y=14..28)
    c.line(19, 16, 23, 18, cr[3])
    # Brass D-guard hilt (x=22..26, y=15..18)
    c.rect(23, 15, 24, 18, dw[3])
    c.hline(22, 25, 18, og[4])
    c.vline(25, 15, 18, og[3])
    c.px(23, 17, cr[5])  # bony hand gripping hilt
    # Curved rusted iron cutlass blade planted diagonally down
    c.line(23, 19, 26, 27, st[3])
    c.line(24, 19, 27, 26, st[4])
    c.px(24, 22, br[3])  # rust spot
    c.px(25, 24, br[2])

    # Bleached Pirate Skull (x=11..19, y=8..15)
    c.ellipse(15, 11.5, 4, 3.3, cr[5])
    c.ellipse(14.5, 10.5, 3, 2.2, cr[6])
    c.rect(13, 13, 17, 15, cr[4])  # jaw & teeth
    for tx in (13, 15, 17):
        c.px(tx, 14, cr[2])
    # Hollow dark eye sockets & nasal cavity
    c.rect(13, 11, 14, 12, ink)
    c.rect(16, 11, 17, 12, ink)
    c.px(15, 13, ink)

    # Red bandana strip under tricorn hat
    c.hline(11, 19, 9, rd[3])
    c.px(20, 10, rd[2])
    c.px(21, 11, rd[3])

    # Tattered Tricorn Hat tilted slightly right (x=8..22, y=3..9)
    c.poly([(11, 4), (19, 4), (22, 8), (8, 8)], nv[1])
    c.poly([(8, 8), (15, 5), (22, 8), (15, 9)], nv[0])
    # Upturned tricorn brim gold edging + tattered notch
    c.line(8, 8, 14, 5, og[4])
    c.line(15, 5, 22, 8, og[3])
    c.px(19, 6, None)  # weathered notch in brim

    c.shadow_under(6, 26, 28, 29, R["kuro"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. pi-w02-cav-stl (2x3 = 32x48, Class B)
# Layered wet limestone sea-cave stalagmite rock spire glistening with turquoise mineral streaks.
# ---------------------------------------------------------------------------
def make_cav_stl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    cr = R["cream"]
    sn = R["stone"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]

    # Wet cave limestone base puddle apron (x=3..28, y=39..44)
    c.ellipse(15.5, 41.5, 12, 3, sn[1])
    c.ellipse(15.5, 41, 10.5, 2.3, tl[1])

    # Main central terraced stalagmite spire (cx=16, y=4..42)
    for y in range(4, 43):
        t = (y - 4) / 38.0
        half_w = int(round(1.2 + t * 6.8 + 0.7 * math.sin(y * 0.85)))
        cx = 16 - (1 if y < 16 else 0)
        for x in range(cx - half_w, cx + half_w + 1):
            rel = (x - (cx - half_w)) / max(1, 2 * half_w)
            # Ribbed dripstone fluting + top-left cave light
            terrace = (y % 5 == 0)
            if rel < 0.28:
                col = cr[5] if terrace else cr[4]
            elif rel < 0.58:
                col = cr[3] if not terrace else cr[4]
            elif rel < 0.82:
                col = sn[3] if terrace else cr[1]
            else:
                col = sn[1]
            c.px(x, y, col)

    # Secondary shorter stalagmite column on left-front (cx=9, y=23..42)
    for y in range(23, 43):
        t = (y - 23) / 19.0
        half_w = int(round(1.0 + t * 3.8 + 0.4 * math.sin(y)))
        for x in range(9 - half_w, 9 + half_w + 1):
            rel = (x - (9 - half_w)) / max(1, 2 * half_w)
            col = cr[4] if rel < 0.35 else (cr[2] if rel < 0.7 else sn[2])
            c.px(x, y, col)

    # Small third mineral cone on right-front (cx=23, y=30..42)
    for y in range(30, 43):
        t = (y - 30) / 12.0
        half_w = int(round(0.8 + t * 2.8))
        for x in range(23 - half_w, 23 + half_w + 1):
            col = cr[3] if x <= 23 else sn[1]
            c.px(x, y, col)

    # Wet turquoise mineral flowstone streaks cascading down terraces
    streaks = [
        (14, 9, 17),
        (15, 13, 26),
        (17, 19, 34),
        (13, 24, 38),
        (8, 26, 37),
        (22, 32, 40),
    ]
    for sx, y0, y1 in streaks:
        for y in range(y0, y1 + 1):
            wx = sx + ((y // 4) % 2)
            if c.get_alpha(wx, y) == 255:
                c.px(wx, y, tl[4] if (y - y0) < 4 else (tl[3] if y % 3 != 0 else gl[4]))

    c.shadow_under(5, 26, 43, 44, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline glistening water droplets & mineral sheen
    for gx, gy, gcol in (
        (15, 5, wh[6]),
        (14, 11, gl[6]),
        (15, 18, tl[5]),
        (14, 27, gl[6]),
        (8, 25, wh[6]),
        (9, 31, tl[5]),
        (18, 41, tl[4]),
    ):
        c.px_if_opaque(gx, gy, gcol)
    return c


# ---------------------------------------------------------------------------
# 4. pi-w02-cav-chs (2x2 = 32x32, Class B)
# Dark iron-bound cursed pirate treasure chest wrapped in heavy chains oozing eerie glowing cyan mist.
# ---------------------------------------------------------------------------
def make_cav_chs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    kr = R["kuro"]
    st = R["steel"]
    cr = R["cream"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]
    wh = R["white"]

    # Ground ectoplasmic mist pool around base (drawn into silhouette, brightened post-outline)
    c.ellipse(15.5, 26.5, 12, 3, tl[1])
    c.ellipse(8, 27, 4, 2, tl[2])
    c.ellipse(23, 27, 4, 2, tl[2])

    # Lower chest body in 3/4 view (front x=5..22, y=16..26; right side x=23..26, y=14..24)
    c.rect(5, 16, 22, 26, dw[2])
    c.hline(5, 22, 17, dw[3])
    c.hline(5, 22, 21, dw[1])
    c.poly([(22, 16), (26, 13), (26, 23), (22, 26)], dw[1])

    # Heavy blackened-iron corner brackets & straps on lower body
    for sx in (5, 6, 10, 17, 21, 22):
        c.vline(sx, 16, 26, kr[2] if sx in (6, 10, 17, 21) else st[2])
    c.hline(5, 22, 26, kr[1])

    # Eerie glowing cyan crack where cursed lid is slightly forced ajar (y=15..16)
    c.hline(6, 21, 15, fl[5])
    c.hline(7, 20, 16, tl[5])
    c.line(22, 15, 25, 13, tl[4])

    # Vaulted 3/4 curved chest lid above crack (x=5..26, y=6..14)
    c.poly([(5, 14), (22, 14), (26, 11), (9, 11)], dw[3])
    c.poly([(6, 11), (22, 11), (25, 8), (9, 8)], dw[4])
    c.hline(8, 23, 7, dw[4])
    c.poly([(22, 14), (26, 11), (25, 8), (21, 10)], dw[2])
    # Iron lid straps
    for lx0, lx1 in ((6, 9), (10, 13), (17, 20), (21, 24)):
        c.line(lx0, 14, lx1, 8, st[3])

    # Heavy criss-crossing iron chains binding the chest
    # Diagonal chain 1 & 2 across lid and front
    for t in range(17):
        cx1 = 6 + t
        cy1 = 10 + (t * 15) // 16
        c.px(cx1, cy1, st[4] if t % 2 == 0 else kr[2])
        c.px(cx1, cy1 + 1, kr[1])
        cx2 = 22 - t
        cy2 = 9 + (t * 16) // 16
        c.px(cx2, cy2, st[5] if t % 2 == 0 else st[2])

    # Skull-shaped cursed padlock sealing center chains (x=12..16, y=16..21)
    c.rect(12, 17, 16, 20, cr[4])
    c.hline(13, 15, 16, cr[5])
    c.hline(13, 15, 21, cr[3])

    # Floating spectral mist wisps rising left and right of lid
    c.poly([(4, 15), (6, 11), (5, 8)], tl[3])
    c.poly([(24, 14), (27, 10), (26, 6)], tl[3])

    c.outline_silhouette(ink)

    # Post-outline eerie cyan glow: padlock eyes, lid seam blaze, and curling ectoplasm!
    c.px(13, 18, fl[6])
    c.px(15, 18, fl[6])
    c.hline(8, 19, 15, wh[6])
    c.hline(6, 21, 16, fl[6])
    for mx, my, mcol in (
        (5, 14, fl[5]),
        (5, 11, tl[5]),
        (5, 9, gl[6]),
        (25, 12, fl[5]),
        (26, 9, tl[5]),
        (26, 7, gl[6]),
        (9, 26, fl[5]),
        (14, 27, tl[5]),
        (19, 26, fl[5]),
    ):
        c.px_if_opaque(mx, my, mcol)
    return c


# ---------------------------------------------------------------------------
# 5. pi-w02-cav-crt (2x2 = 32x32, Class B)
# Rusted iron-wheeled cave smuggling minecart heaped high with gleaming gold bars and emerald gems.
# ---------------------------------------------------------------------------
def make_cav_crt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    st = R["steel"]
    kr = R["kuro"]
    br = R["brick"]
    dw = R["darkwood"]
    wd = R["wood"]
    og = R["orange"]
    rt = R["rooftile"]
    fl = R["foliage"]
    rd = R["red"]
    wh = R["white"]

    # Short cave rail sleepers & iron rail bars at bottom (x=3..28, y=26..29)
    for tx in (6, 14, 22):
        c.rect(tx, 27, tx + 3, 29, dw[2])
    c.hline(3, 28, 26, st[2])
    c.hline(3, 28, 28, st[3])

    # Minecart dark inner tub opening (3/4 top plane y=10..15)
    c.poly([(5, 13), (24, 13), (27, 10), (8, 10)], kr[1])

    # Heaped gleaming gold bullion bars & emerald/ruby gems overflowing top (x=7..25, y=5..13)
    ingots = [
        (8, 10, 5), (14, 10, 5), (19, 9, 5),
        (10, 8, 5), (16, 7, 5), (13, 6, 4),
    ]
    for ix, iy, iw in ingots:
        c.rect(ix, iy, ix + iw, iy + 2, og[4])
        c.hline(ix, ix + iw, iy, rt[6])
        c.vline(ix + iw, iy, iy + 2, og[2])
    # Vivid green emeralds & crimson ruby wedged among gold bars
    c.rect(9, 11, 11, 12, fl[4])
    c.px(9, 11, fl[6])
    c.rect(20, 10, 22, 12, fl[5])
    c.px(20, 10, fl[6])
    c.rect(15, 11, 16, 12, rd[4])

    # Minecart 3/4 trapezoidal riveted iron body (front x=5..23, y=13..23; right side x=23..27, y=10..21)
    c.poly([(4, 13), (23, 13), (21, 23), (6, 23)], st[2])
    c.poly([(23, 13), (27, 10), (25, 20), (21, 23)], kr[2])
    # Thick rolled steel top lip rim
    c.hline(4, 23, 13, st[4])
    c.line(23, 13, 27, 10, st[3])
    # Center vertical reinforcing rib + rust patches + iron rivets
    c.vline(13, 14, 23, st[3])
    c.vline(14, 14, 23, kr[1])
    c.rect(7, 17, 9, 20, br[2])   # warm cave rust patch
    c.rect(17, 15, 19, 17, br[3])
    for rx_riv, ry_riv in ((6, 15), (6, 21), (21, 15), (20, 21)):
        c.px(rx_riv, ry_riv, st[5])

    # Under-chassis beam & bumper hook
    c.rect(7, 23, 22, 24, wd[2])
    c.px(4, 22, st[3])

    # Twin flanged cast-iron minecart wheels (cx=9, cy=25 and cx=19, cy=25)
    for wx in (9, 19):
        c.ellipse(wx, 25, 3, 3, kr[2])
        c.ellipse(wx, 25, 2, 2, st[3])
        c.px(wx, 25, og[3])
        c.px(wx - 1, 24, st[5])

    c.outline_silhouette(ink)

    # Post-outline treasure & emerald glints
    c.px_if_opaque(14, 6, wh[6])
    c.px_if_opaque(17, 7, rt[6])
    c.px_if_opaque(20, 10, wh[6])
    c.px_if_opaque(9, 11, fl[6])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w02-cav-cry (2x3 = 32x48, Class B)
# Jagged cluster of luminous translucent turquoise sea-cave crystals sprouting from dark basalt.
# ---------------------------------------------------------------------------
def make_cav_cry() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kr = R["kuro"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]
    wh = R["white"]

    # Craggy dark volcanic basalt boulder base (x=4..27, y=33..44)
    c.poly([(4, 41), (7, 34), (16, 32), (25, 34), (28, 41), (25, 44), (7, 44)], kr[2])
    c.poly([(7, 34), (16, 32), (14, 38), (5, 40)], kr[3])
    c.poly([(17, 33), (25, 34), (28, 41), (20, 43)], kr[1])

    def draw_crystal(
        tip_x: int, tip_y: int, base_x: int, base_y: int, half_w: int, tilt: float
    ) -> None:
        """Draw a faceted hexagonal crystal prism with sunlit left and translucent right faces."""
        h = max(1, base_y - tip_y)
        shoulder_y = tip_y + max(3, h // 4)
        sx_mid = int(round(tip_x + tilt * (shoulder_y - tip_y)))
        bx_mid = base_x
        # Left bright facet
        c.poly(
            [
                (tip_x, tip_y),
                (sx_mid - half_w, shoulder_y),
                (bx_mid - half_w, base_y),
                (bx_mid, base_y),
                (sx_mid, shoulder_y),
            ],
            tl[4],
        )
        # Right deep translucent facet
        c.poly(
            [
                (tip_x, tip_y),
                (sx_mid, shoulder_y),
                (bx_mid, base_y),
                (bx_mid + half_w, base_y),
                (sx_mid + half_w, shoulder_y),
            ],
            gl[3],
        )
        # Upper tip crown highlight
        c.poly([(tip_x, tip_y), (sx_mid - half_w, shoulder_y), (sx_mid, shoulder_y)], gl[5])
        # Base bounce glow from rock
        c.hline(bx_mid - half_w + 1, bx_mid + half_w - 1, base_y - 1, fl[3])

    # Back-left angled crystal
    draw_crystal(6, 13, 10, 36, 3, 0.18)
    # Back-right tall angled crystal
    draw_crystal(24, 10, 20, 36, 3, -0.18)
    # Tallest central sovereign crystal spire
    draw_crystal(15, 3, 15, 37, 4, 0.0)
    # Two foreground short jagged shards
    draw_crystal(9, 25, 11, 40, 2, 0.1)
    draw_crystal(23, 24, 21, 40, 2, -0.1)

    c.shadow_under(6, 26, 44, 45, kr[0])
    c.outline_silhouette(ink)

    # Post-outline luminous crystal ridges, apex gleams & basalt cyan reflection!
    c.vline(15, 4, 34, gl[6])
    c.vline(14, 8, 28, fl[6])
    c.line(6, 14, 10, 33, tl[5])
    c.line(24, 11, 20, 32, gl[5])
    for gx, gy, gcol in (
        (15, 4, wh[6]),
        (15, 5, wh[6]),
        (6, 14, wh[6]),
        (24, 11, wh[6]),
        (9, 26, gl[6]),
        (23, 25, gl[6]),
        (13, 16, wh[6]),
        (12, 38, tl[4]),
        (19, 39, tl[4]),
    ):
        c.px_if_opaque(gx, gy, gcol)
    return c


# ---------------------------------------------------------------------------
# 7. pi-w02-cav-lan (1x2 = 16x32, Class A, hang=true)
# Iron piton driven into cave stone holding a warm flickering glass smugglers lantern.
# ---------------------------------------------------------------------------
def make_cav_lan() -> Canvas:
    c = Canvas(1, 2)  # 16x32 (wall-mounted hang=true: NO ground drop shadow)
    ink = R["ink"][0]
    sn = R["stone"]
    st = R["steel"]
    kr = R["kuro"]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    wh = R["white"]

    # Chiseled cave-wall stone mounting boss at top (x=4..11, y=3..8)
    c.rect(5, 3, 10, 8, sn[2])
    c.hline(5, 10, 3, sn[4])
    c.vline(5, 3, 8, sn[3])

    # Driven forged-iron piton spike & curved lantern arm (x=6..11, y=5..11)
    c.rect(6, 5, 10, 7, kr[2])
    c.hline(6, 10, 5, st[4])
    c.line(7, 7, 9, 10, st[2])  # diagonal brace
    c.vline(10, 6, 10, st[3])
    # Hanging iron ring (x=7..9, y=9..12)
    c.frame(7, 9, 9, 12, st[4])
    c.px(8, 10, None)

    # Conical brass-and-iron storm lantern hood (x=4..12, y=12..15)
    c.hline(6, 10, 13, og[3])
    c.poly([(4, 15), (12, 15), (10, 13), (6, 13)], kr[3])
    c.hline(4, 12, 15, og[4])

    # Glowing glass lantern cage (x=5..11, y=16..23)
    c.rect(5, 16, 11, 23, og[3])
    c.rect(6, 17, 10, 22, og[4])
    # Protective vertical iron cage bars
    c.vline(5, 16, 23, kr[2])
    c.vline(11, 16, 23, kr[1])
    c.vline(8, 16, 23, kr[2])

    # Brass oil font base & bottom drip finial (x=5..11, y=24..27)
    c.rect(5, 24, 11, 25, og[3])
    c.hline(5, 11, 24, og[4])
    c.hline(6, 10, 26, kr[2])
    c.px(8, 27, og[3])

    c.outline_silhouette(ink)

    # Post-outline warm flickering smuggler flame & brass glow
    c.rect(7, 18, 9, 21, rt[6])
    c.px(7, 19, wh[6])
    c.px(9, 19, yl[5])
    c.px(6, 17, og[5])
    c.px(10, 17, og[5])
    c.px_if_opaque(6, 15, rt[6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w02-cav-bar (3x2 = 48x32, Class B)
# Hidden smuggler cavern stash of rum barrels and spice crates concealed under knotted canvas netting.
# ---------------------------------------------------------------------------
def make_cav_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    sw = R["straw"]
    cr = R["cream"]
    fl = R["foliage"]
    og = R["orange"]
    rd = R["red"]

    # Rear-center stacked smuggler spice & gunpowder crates (x=17..33, y=5..24)
    # Upper crate 3/4
    c.poly([(18, 8), (29, 8), (32, 5), (21, 5)], cd[5])
    c.rect(18, 9, 29, 16, cd[3])
    c.poly([(29, 8), (32, 5), (32, 13), (29, 16)], wd[2])
    c.frame(18, 9, 29, 16, wd[3])
    c.line(19, 10, 28, 15, wd[4])
    # Red contraband stencil stamp on crate
    c.rect(22, 11, 25, 13, rd[3])

    # Lower crate peeking beneath
    c.rect(17, 17, 31, 25, wd[3])
    c.frame(17, 17, 31, 25, dw[3])

    # Left upright oak rum barrel with iron hoops (x=5..18, y=9..27)
    c.ellipse(11.5, 18, 6.2, 8.5, wd[3])
    c.ellipse(10.5, 18, 4.5, 8.0, cd[4])
    # Barrel top lid (3/4 ellipse)
    c.ellipse(11.5, 10, 5.5, 2.5, cd[5])
    c.ellipse(11.5, 10, 4.2, 1.7, wd[4])
    c.px(13, 10, dw[1])  # bung plug
    # Barrel vertical stave lines & iron hoops
    for vx in (8, 11, 14):
        c.vline(vx, 12, 25, dw[2])
    for hy in (13, 22):
        c.hline(6, 17, hy, st[2])
        c.hline(7, 15, hy, st[4])

    # Right-front horizontal laid rum cask (x=25..42, y=14..27)
    c.ellipse(33, 20.5, 7.5, 5.5, wd[3])
    c.ellipse(33, 19.0, 6.5, 3.5, cd[4])
    for vx_h in (29, 37):
        c.vline(vx_h, 15, 25, st[3])
    # Circular front barrel head facing right-front
    c.ellipse(39, 21, 3.2, 5.0, cd[3])
    c.ellipse(39, 21, 2.2, 3.8, wd[4])
    c.px(39, 21, og[4])  # brass tap spigot

    # Green glass smuggler rum bottle tucked front-center (x=19..22, y=20..28)
    c.rect(19, 23, 22, 28, fl[2])
    c.vline(20, 23, 28, fl[4])
    c.rect(20, 20, 21, 22, fl[3])
    c.px(20, 19, og[4])  # cork

    # Knotted hemp & canvas camouflage cargo netting draped over stash (x=7..42, y=5..27)
    for k in range(-2, 6):
        x_start = 10 + k * 6
        c.line(max(7, x_start), 7, min(42, x_start + 14), 25, sw[3])
        c.line(min(41, x_start + 12), 6, max(6, x_start - 2), 25, sw[4])
    # Rope knots & canvas patch + edge weights
    c.poly([(22, 6), (31, 6), (34, 11), (25, 11)], cr[3])
    for kx, ky in ((14, 12), (20, 14), (27, 16), (33, 18), (11, 20), (37, 24), (42, 26)):
        c.px(kx, ky, sw[5])

    c.shadow_under(5, 42, 28, 29, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline glass bottle & brass spigot glints
    c.px_if_opaque(20, 24, fl[6])
    c.px_if_opaque(39, 21, og[5])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w02-cav-bon (3x2 = 48x32, Class B, decal=true)
# Flat cave-floor scatter of scattered gold coins, broken blade hilt, and small sun-bleached bones.
# ---------------------------------------------------------------------------
def make_cav_bon() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat floor decal=true: NO tall elevation, NO drop shadow box)
    cr = R["cream"]
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]

    # 1) Small bleached skull fragment & crossed bones on upper-left (x=6..19, y=6..18)
    # Soft dark-bone contour + bleached bone top
    c.ellipse(11, 10, 4.2, 3.4, cr[0])
    c.ellipse(11, 9.5, 3.2, 2.5, cr[4])
    c.ellipse(10.5, 9, 2.0, 1.5, cr[5])
    c.px(10, 10, kr[0])  # eye socket
    c.px(12, 10, kr[0])
    # Small scattered femur/rib bones with dark outline pixels
    for bx0, by0, bx1, by1 in ((6, 15, 14, 17), (15, 13, 20, 18)):
        c.line(bx0, by0 + 1, bx1, by1 + 1, cr[0])
        c.line(bx0, by0, bx1, by1, cr[4])
        c.px(bx0, by0, cr[5])
        c.px(bx1, by1, cr[5])

    # 2) Snapped rusted pirate cutlass hilt & broken half-blade in center-right (x=22..40, y=13..24)
    # Dark steel underside contour
    c.line(23, 21, 27, 19, dw[1])
    c.line(28, 19, 39, 15, kr[1])
    # Leather grip + brass basket guard
    c.line(23, 20, 26, 19, dw[4])
    c.px(22, 21, og[4])  # pommel
    c.line(26, 17, 28, 21, og[4])  # brass crossguard
    c.line(23, 18, 26, 17, og[3])  # brass knuckle bow
    # Snapped jagged steel half-blade
    c.line(28, 18, 38, 14, st[4])
    c.line(28, 19, 37, 16, st[2])
    c.px(39, 14, st[5])
    # Separate snapped blade tip shard nearby (x=35..41, y=21..24)
    c.poly([(35, 22), (41, 21), (39, 24)], kr[1])
    c.line(36, 22, 40, 21, st[4])

    # 3) Scattered glinting gold doubloons & loose gems across floor
    coins = [
        (17, 7), (19, 8), (21, 7), (18, 10),
        (26, 9), (29, 11),
        (11, 21), (14, 22), (13, 24), (16, 23),
        (25, 24), (28, 25), (30, 23),
        (41, 11), (42, 17),
    ]
    for cx, cy in coins:
        c.rect(cx, cy, cx + 1, cy + 1, og[2])
        c.px(cx, cy, rt[6] if (cx + cy) % 2 == 0 else og[5])
        c.px(cx + 1, cy, og[4])

    # Stray ruby & turquoise gem among coins
    c.rect(20, 22, 21, 23, rd[2])
    c.px(20, 22, rd[4])
    c.rect(33, 11, 34, 12, tl[2])
    c.px(33, 11, tl[5])
    c.px(17, 7, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w02-cav-pdl (3x2 = 48x32, Class B, decal=true)
# Flat shallow sea-cave saltwater puddle glowing softly with bioluminescent cyan flecks.
# ---------------------------------------------------------------------------
def make_cav_pdl() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat sea-cave water puddle decal=true)
    kr = R["kuro"]
    nv = R["navy"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    wh = R["white"]

    # Organic multi-lobed lagoon puddle shape built from overlapping ellipses (no harsh box)
    lobes = [
        (17, 16, 12.5, 8.0),
        (28, 15, 10.5, 7.2),
        (23, 19, 10.0, 6.5),
        (39, 22, 4.5, 3.0),  # smaller satellite splash puddle on bottom-right
    ]
    # 1) Damp dark basalt wet-verge outer rim
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, rx, ry, kr[1])
    # 2) Deep midnight saltwater basin
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy, max(1.5, rx - 1.2), max(1.2, ry - 1.0), gl[1])
    # 3) Mid-depth cool ocean indigo core
    for cx, cy, rx, ry in lobes[:3]:
        c.ellipse(cx, cy, rx - 3.0, ry - 2.2, nv[1])
    c.ellipse(22, 16, 9.0, 4.2, gl[2])

    # Soft inner turquoise shoreline glow & subtle concentric water ripples
    c.ellipse_ring(18, 15, 8.5, 4.8, tl[2], 48)
    c.ellipse_ring(27, 15, 7.0, 4.0, gl[3], 40)
    c.hline(14, 21, 12, tl[3])
    c.hline(24, 31, 18, tl[3])

    # Swirling bioluminescent cyan plankton flecks & bright pinpoint sparkles
    plankton_mid = [
        (9, 15), (11, 13), (13, 18), (16, 14), (19, 19), (21, 13),
        (24, 16), (26, 12), (29, 17), (32, 14), (34, 16), (22, 22),
        (38, 22), (40, 21),
    ]
    for px0, py0 in plankton_mid:
        c.px(px0, py0, fl[5])
        if c.get_alpha(px0 + 1, py0) == 255:
            c.px(px0 + 1, py0, tl[3])

    plankton_bright = [
        (12, 16, gl[6]),
        (17, 15, wh[6]),
        (23, 14, fl[6]),
        (27, 16, wh[6]),
        (31, 13, gl[6]),
        (20, 20, tl[5]),
        (39, 22, gl[6]),
    ]
    for bx, by, bcol in plankton_bright:
        c.px(bx, by, bcol)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w02-cav-hord", 4, 3, "Class C", make_cav_hord),
    ("pi-w02-cav-skl", 2, 2, "Class B", make_cav_skl),
    ("pi-w02-cav-stl", 2, 3, "Class B", make_cav_stl),
    ("pi-w02-cav-chs", 2, 2, "Class B", make_cav_chs),
    ("pi-w02-cav-crt", 2, 2, "Class B", make_cav_crt),
    ("pi-w02-cav-cry", 2, 3, "Class B", make_cav_cry),
    ("pi-w02-cav-lan", 1, 2, "Class A (hang)", make_cav_lan),
    ("pi-w02-cav-bar", 3, 2, "Class B", make_cav_bar),
    ("pi-w02-cav-bon", 3, 2, "Class B (decal)", make_cav_bon),
    ("pi-w02-cav-pdl", 3, 2, "Class B (decal)", make_cav_pdl),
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
    cell_w, cell_h = 336, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI02 Pirate Isles Lagoon/Wreck/Jungle - Batch pi02_b06 Treasure Cave & Hoard (4x QA | pirate-isles.json)",
        fill=(235, 242, 250, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 48, 255),
            outline=(65, 84, 106, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 324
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
        draw.rectangle(list(box4), outline=(96, 120, 146, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 60, 255), outline=(104, 130, 156, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 245, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 184, 204, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("pi02_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
