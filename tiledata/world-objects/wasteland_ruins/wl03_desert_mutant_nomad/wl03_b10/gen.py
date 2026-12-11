#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl03_b10.

World: wasteland_ruins / Wave: wl03_desert_mutant_nomad / Batch: wl03_b10
Title: 종말 교단·고철 성소·기념비 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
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
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for p_cand in (HARNESS_ROOT, HARNESS_ROOT / "src"):
    if p_cand.exists() and str(p_cand) not in sys.path:
        sys.path.insert(0, str(p_cand))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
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

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j]))
                xb = int(math.floor(xs[j + 1]))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_cogwheel(c: Canvas, cx: int, cy: int, r_outer: float, r_ring: float, r_hole: float, teeth: int, ramp: list[RGBA]) -> None:
    """Draw a crisp toothed wasteland cogwheel with top-left metallic lighting."""
    ink = R["ink"]
    for i in range(teeth):
        ang = (2.0 * math.pi * i) / teeth
        tx = int(round(cx + math.cos(ang) * r_outer))
        ty = int(round(cy + math.sin(ang) * r_outer))
        c.rect(tx - 1, ty - 1, tx + 1, ty + 1, ink[0])
    c.ellipse(cx, cy, r_ring + 1.0, r_ring + 1.0, ink[0])
    for i in range(teeth):
        ang = (2.0 * math.pi * i) / teeth
        tx = int(round(cx + math.cos(ang) * (r_outer - 0.5)))
        ty = int(round(cy + math.sin(ang) * (r_outer - 0.5)))
        t_col = ramp[5] if (tx <= cx and ty <= cy) else ramp[3]
        c.px(tx, ty, t_col)
    c.ellipse(cx, cy, r_ring, r_ring, ramp[3])
    c.ellipse(cx - 0.4, cy - 0.4, r_ring - 0.8, r_ring - 0.8, ramp[5])
    c.ellipse(cx + 0.4, cy + 0.4, r_ring - 1.0, r_ring - 1.0, ramp[3])
    if r_hole >= 1.2:
        c.ellipse(cx, cy, r_hole + 0.8, r_hole + 0.8, ink[0])
        c.ellipse(cx, cy, r_hole, r_hole, None)


def draw_candle(c: Canvas, x: int, y_base: int, h: int) -> None:
    """Draw a wax votive candle with warm flame & dripping wax tick."""
    yel = R["yellow"]
    crm = R["cream"]
    red = R["red"]
    org = R["orange"]
    wht = R["white"]
    y_top = y_base - h + 1
    c.rect(x - 1, y_top, x + 1, y_base, R["ink"][0])
    c.vline(x, y_top, y_base, crm[5])
    c.px(x, y_top, yel[4])
    # Melted drip
    c.px(x - 1, y_top + 1, yel[4])
    # Bright flame
    c.px(x, y_top - 1, wht[6])
    c.px(x, y_top - 2, yel[5])
    c.px(x - 1, y_top - 1, org[5])
    c.px(x + 1, y_top - 1, red[4])


# ---------------------------------------------------------------------------
# 1. wl-w03-clt-alt — 48x48px (3x3, Class A)
# 기어와 철골 종말 제단 — Ceremonial wasteland altar welded from giant gears, chains, and candles.
# ---------------------------------------------------------------------------
def make_clt_alt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    brk = R["brick"]
    mpl = R["maple"]
    red = R["red"]
    yel = R["yellow"]
    con = R["concrete"]

    # Ground shadow & stepped concrete/I-beam altar dais (y=38..45)
    c.rect(3, 42, 44, 45, ink[1])
    c.rect(4, 38, 43, 44, ink[0])
    c.rect(5, 39, 42, 40, con[3])
    c.hline(5, 42, 39, con[4])
    c.rect(5, 41, 42, 43, con[1])

    # Twin welded vertical exhaust-pipe pillars behind altar table (x=9..12, x=35..38, y=10..27)
    for px0 in (9, 35):
        c.rect(px0, 10, px0 + 3, 27, ink[0])
        c.vline(px0 + 1, 11, 26, stl[5])
        c.vline(px0 + 2, 11, 26, cha[3])

    # Giant Upright Sun-Cogwheel Halo welded behind altar top (cx=23, cy=14, r=10)
    draw_cogwheel(c, 23, 14, 10.5, 8.2, 4.0, 12, ibu)
    # Welded cross-spokes & glowing brass inner sun-eye inside giant gear!
    c.hline(16, 30, 14, cha[4])
    c.vline(23, 7, 21, cha[4])
    c.ellipse(23, 14, 2.8, 2.8, ink[0])
    c.ellipse(23, 14, 1.9, 1.9, cha[6])
    c.px(23, 14, yel[5])

    # Hanging iron ritual chains draping from giant gear to pillars
    for cx_p, cy_p in ((12, 16), (14, 18), (16, 19), (30, 19), (32, 18), (34, 16)):
        c.px(cx_p, cy_p, ink[0])
        c.px(cx_p, cy_p + 1, stl[4])

    # Heavy Welded Steel Altar Table Block (x=6..41, y=23..39)
    c.rect(6, 23, 41, 39, ink[0])
    # Distinct 3/4 steel slab tabletop plane (y=24..29)
    c.rect(7, 24, 40, 29, ibu[4])
    c.hline(7, 40, 24, stl[6])
    # Front vertical welded steel plate skirt (y=30..38) with side cog reliefs
    c.rect(7, 30, 40, 38, ibu[2])
    c.hline(7, 40, 30, stl[4])
    for gx in (11, 36):
        c.ellipse(gx, 34, 2.5, 2.5, ink[0])
        c.ellipse(gx, 34, 1.6, 1.6, cha[4])

    # Crimson cult ceremonial runner cloth draped across center of top plane & hanging down front!
    c.rect(17, 24, 30, 29, brk[3])
    c.hline(17, 30, 24, brk[4])
    c.poly([(17, 30), (30, 30), (29, 38), (23, 40), (18, 38)], mpl[1])
    c.poly([(18, 30), (29, 30), (28, 37), (23, 39), (19, 37)], brk[2])
    # Golden brass cog sigil stitched onto front altar cloth
    c.ellipse(23.5, 34, 2.4, 2.4, cha[6])
    c.px(23, 34, mpl[1])
    c.px(24, 34, mpl[1])

    # Lit wax candles & brass chalice/skull offering arranged on 3/4 altar tabletop
    draw_candle(c, 9, 26, 4)
    draw_candle(c, 13, 27, 5)
    draw_candle(c, 34, 27, 5)
    draw_candle(c, 38, 26, 4)
    # Central brass offering bowl on crimson cloth
    c.rect(21, 25, 26, 28, ink[0])
    c.hline(22, 25, 26, cha[7])
    c.hline(22, 25, 27, cha[5])
    c.px(23, 25, red[4])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w03-clt-crt — 48x48px (3x3, Class A)
# 고장난 모니터 성상탑 — Stacked dead CRT monitors wired into an eerie glowing totem shrine.
# ---------------------------------------------------------------------------
def make_clt_crt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    crm = R["cream"]
    kin = R["kinari"]
    stn = R["stone"]
    gls = R["glass"]
    fol = R["foliage"]
    tel = R["teal"]
    grn = R["green"]
    red = R["red"]
    wod = R["wood"]
    dwd = R["darkwood"]

    # Scrap wooden pallet & concrete pedestal base (x=5..42, y=38..45)
    c.rect(4, 42, 43, 45, ink[1])
    c.rect(5, 38, 42, 44, dwd[0])
    c.rect(6, 39, 41, 40, wod[5])
    c.rect(6, 41, 41, 43, wod[3])
    for hole_x in (11, 22, 34):
        c.rect(hole_x, 42, hole_x + 3, 43, ink[0])

    def draw_crt(x0: int, y0: int, w: int, h: int, top_h: int, mode: str) -> None:
        """Draw a 3/4 boxy retro CRT monitor casing with recessed screen."""
        c.rect(x0, y0, x0 + w - 1, y0 + h - 1, ink[0])
        # 3/4 top plastic shell plane with cooling louver slots
        c.rect(x0 + 1, y0 + 1, x0 + w - 2, y0 + top_h, crm[4])
        c.hline(x0 + 1, x0 + w - 2, y0 + 1, crm[5])
        for vx in range(x0 + 3, x0 + w - 3, 2):
            c.px(vx, y0 + 2, kin[1])
        # Front monitor bezel
        fy0 = y0 + top_h + 1
        fy1 = y0 + h - 2
        c.rect(x0 + 1, fy0, x0 + w - 2, fy1, kin[2])
        c.hline(x0 + 1, x0 + w - 2, fy0, crm[4])
        # Recessed glass CRT tube
        sx0, sy0 = x0 + 2, fy0 + 1
        sx1, sy1 = x0 + w - 3, fy1 - 2
        c.rect(sx0, sy0, sx1, sy1, ink[0])
        if mode == "dead":
            c.rect(sx0 + 1, sy0 + 1, sx1, sy1, gls[0])
            c.line(sx0 + 1, sy0 + 1, sx0 + 3, sy0 + 3, gls[3])  # diagonal glass glint
            c.px(x0 + w - 3, fy1, red[2])
        elif mode == "cracked":
            c.rect(sx0 + 1, sy0 + 1, sx1, sy1, stn[1])
            c.line(sx0 + 1, sy0 + 1, sx1 - 1, sy1 - 1, ink[0])
            c.line(sx1 - 1, sy0 + 1, sx0 + 2, sy1 - 1, ink[0])
        elif mode == "eye":
            # Eerie glowing cyan-green phosphor sacred eye / scanlines!
            c.rect(sx0 + 1, sy0 + 1, sx1, sy1, fol[2])
            for sy in range(sy0 + 1, sy1 + 1, 2):
                c.hline(sx0 + 1, sx1, sy, fol[4])
            mx, my = (sx0 + sx1 + 1) // 2, (sy0 + sy1 + 1) // 2
            c.ellipse(mx, my, 3.2, 2.0, fol[6])
            c.vline(mx, my - 1, my + 1, ink[0])  # slit pupil
            c.px(x0 + w - 3, fy1, grn[5])
        elif mode == "bars":
            c.rect(sx0 + 1, sy0 + 1, sx1, sy1, tel[1])
            for sy in range(sy0 + 1, sy1 + 1, 2):
                c.hline(sx0 + 1, sx1, sy, tel[4])
            c.hline(sx0 + 2, sx1 - 1, (sy0 + sy1) // 2, R["white"][6])
            c.px(x0 + w - 3, fy1, grn[4])

    # Bottom tier: 3 CRT monitors (left dead, right cracked, center larger glowing!)
    draw_crt(6, 26, 12, 13, 3, "dead")
    draw_crt(30, 26, 12, 13, 3, "cracked")
    draw_crt(16, 24, 16, 15, 3, "eye")

    # Middle tier: 2 angled/offset CRT monitors (x=10..23, x=24..37, y=13..25)
    draw_crt(10, 14, 13, 12, 3, "bars")
    draw_crt(24, 14, 13, 12, 3, "dead")

    # Apex crown CRT monitor totem head with rabbit-ear antennas (x=16..31, y=4..15)
    draw_crt(16, 5, 15, 11, 2, "eye")
    # V-shaped rabbit-ear wire antennas & red cult talisman tag at crown
    c.line(21, 5, 15, 1, R["steel"][4])
    c.line(25, 5, 31, 1, R["steel"][4])
    c.px(15, 1, red[4])
    c.px(31, 1, red[4])

    # Tangled red & black power/video cables looping down totem sides
    c.line(16, 10, 8, 26, ink[0])
    c.line(31, 11, 39, 26, red[3])
    c.line(23, 25, 13, 38, red[4])
    c.line(27, 25, 35, 38, ink[0])

    # Tiny votive candles burning on pallet corners in homage to the CRT idol
    draw_candle(c, 8, 39, 3)
    draw_candle(c, 39, 39, 3)

    return c


# ---------------------------------------------------------------------------
# 3. wl-w03-clt-cnd — 32x32px (2x2, Class C)
# 촛농 흐르는 드럼통 단 — Rusted drum covered in dripping wax candles and offerings.
# ---------------------------------------------------------------------------
def make_clt_cnd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    cha = R["cha"]
    aka = R["aka"]
    ibu = R["ibushi"]
    yel = R["yellow"]
    crm = R["cream"]
    red = R["red"]

    # Ground shadow & pooled wax droplets around base
    c.ellipse(15.5, 28, 10.5, 2.8, ink[1])
    c.px(8, 28, crm[4])
    c.px(23, 28, yel[4])

    # Cylindrical rusted 55-gallon steel drum (x=7..24, y=10..28)
    for y in range(11, 28):
        is_rib = y in (16, 22)
        for x in range(7, 25):
            nx = (x - 15.5) / 8.5
            if abs(nx) > 0.88:
                col = ink[0]
            else:
                if nx < -0.4:
                    col = cha[5] if is_rib else cha[4]
                elif nx < 0.2:
                    col = cha[4] if is_rib else cha[3]
                elif nx < 0.6:
                    col = aka[3] if is_rib else cha[2]
                else:
                    col = cha[1]
            c.px(x, y, col)
    # Painted white/crimson cult gear stripe on front of drum
    c.rect(12, 18, 19, 21, red[2])
    c.frame(14, 19, 17, 20, yel[4])

    # Bottom rim
    c.hline(8, 23, 28, ink[0])

    # 3/4 Elliptical Top Drum Lid (cx=15.5, cy=11, rx=8.5, ry=3.0)
    c.ellipse(15.5, 11, 8.6, 3.2, ink[0])
    c.ellipse(15.5, 11, 7.6, 2.3, ibu[3])
    # Thick encrusted pool of creamy melted candle wax covering drum lid & dripping down front!
    c.ellipse(15.5, 11, 6.5, 1.9, yel[4])
    c.ellipse(15.0, 10.8, 4.8, 1.3, crm[5])
    wax_drips = [(9, 16), (11, 20), (13, 17), (16, 23), (18, 18), (21, 19), (22, 15)]
    for wx, wy_end in wax_drips:
        c.vline(wx, 12, wy_end, yel[4] if wx > 15 else crm[5])
        c.px(wx, wy_end, yel[5])

    # Cluster of 5 lit ritual candles of varied heights + small red offering bowl on lid
    draw_candle(c, 10, 11, 4)
    draw_candle(c, 13, 10, 6)
    draw_candle(c, 16, 10, 7)
    draw_candle(c, 19, 11, 5)
    draw_candle(c, 22, 11, 3)

    # Tiny brass cog offering resting in front wax
    c.rect(14, 12, 16, 13, cha[7])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w03-clt-sta — 48x64px (3x4, Class A)
# 녹슨 구문명 동상 좌대 — Weathered stone plinth holding a headless corroded bronze statue.
# ---------------------------------------------------------------------------
def make_clt_sta() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    stn = R["stone"]
    con = R["concrete"]
    fol = R["foliage"]
    mos = R["moss"]
    tel = R["teal"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow
    c.rect(6, 58, 42, 61, ink[1])

    # Stepped Weathered Granite Plinth (x=8..39, y=35..60)
    # Lower wider step (x=7..40, y=54..60)
    c.rect(7, 54, 40, 60, stn[0])
    c.rect(8, 55, 39, 56, con[4])
    c.rect(8, 57, 39, 59, stn[2])
    # Main plinth shaft & 3/4 top cornice slab (x=10..37, y=35..54)
    c.rect(9, 35, 38, 41, stn[0])
    c.rect(10, 36, 37, 38, con[5])  # distinct 3/4 top stone surface
    c.hline(10, 37, 36, con[6])
    c.rect(10, 39, 37, 40, stn[3])
    # Plinth vertical column body (x=11..36, y=41..54)
    c.rect(11, 41, 36, 54, stn[0])
    c.rect(12, 42, 35, 53, stn[3])
    c.vline(12, 42, 53, con[4])
    # Recessed bronze dedication plaque + red cult painted cog graffiti over it!
    c.frame(15, 44, 32, 51, stn[1])
    c.rect(16, 45, 31, 50, cha[2])
    for lx in range(18, 30, 3):
        c.px(lx, 46, mos[4])
    # Stark red cult cog-eye painted across plinth
    c.ellipse(24, 48, 2.5, 2.2, red[4])
    c.px(24, 48, yel[5])
    # Diagonal fracture crack in stone plinth
    c.line(31, 40, 34, 47, stn[0])
    c.line(34, 47, 33, 52, stn[1])

    # Bronze Statue Foot Pedestal Plate on top of stone cornice (x=14..33, y=33..37)
    c.rect(14, 33, 33, 37, ink[0])
    c.rect(15, 34, 32, 36, cha[3])
    c.hline(15, 32, 34, mos[4])

    # Headless Corroded Verdigris-Bronze Civic Statue (x=14..34, y=7..34)
    # Flowing draped bronze greatcoat / Classical robes (x=16..31, y=13..34)
    c.poly([(17, 13), (30, 13), (32, 33), (15, 33)], ink[0])
    for y in range(14, 33):
        for x in range(17, 31):
            # Top-left verdigris patina (teal/foliage/moss) blending into dark oxidized bronze (cha)
            if x < 21:
                col = mos[5] if (x + y) % 4 == 0 else tel[4]
            elif x < 25:
                col = mos[3] if (x * 2 + y) % 3 == 0 else fol[3]
            elif x < 28:
                col = cha[3] if y % 3 == 0 else mos[2]
            else:
                col = cha[2]
            c.px(x, y, col)
    # Vertical robe fold ridges & dark creases
    for fx, col_f in ((20, tel[5]), (23, ink[1]), (26, mos[4]), (28, ink[0])):
        c.vline(fx, 17, 32, col_f)

    # Broad bronze shoulders & jagged broken headless neck stump (y=10..15)
    c.rect(15, 12, 32, 16, ink[0])
    c.rect(16, 13, 31, 15, tel[4])
    c.hline(16, 26, 13, mos[5])
    # Jagged severed neck hollow at (21..26, 10..12)
    c.rect(21, 10, 26, 13, ink[0])
    c.px(22, 11, cha[4])
    c.px(24, 11, mos[4])
    # Wasteland cult modification: Rusted iron cog-halo welded onto headless neck stump! (y=4..11)
    draw_cogwheel(c, 23, 7, 4.5, 3.2, 1.4, 8, cha)
    c.vline(23, 10, 12, R["steel"][4])

    # Left arm (viewer's left, x=12..17, y=14..24) raised holding a welded gear-torch scepter!
    c.rect(12, 14, 16, 22, ink[0])
    c.rect(13, 15, 15, 21, tel[4])
    # Iron scepter rod & small burning votive torch in statue's raised fist (x=11..15, y=5..24)
    c.vline(13, 8, 24, ink[0])
    c.vline(14, 8, 24, cha[5])
    c.px(13, 6, yel[5])
    c.px(14, 6, red[5])
    c.px(13, 5, R["orange"][5])

    # Right arm (viewer's right, x=30..34) broken off cleanly at elbow!
    c.rect(31, 14, 34, 20, ink[0])
    c.rect(32, 15, 33, 19, cha[2])

    # Fallen corroded bronze head/arm rubble fragment & votive candle at base of plinth!
    c.rect(37, 54, 43, 59, ink[0])
    c.rect(38, 55, 42, 58, mos[3])
    c.hline(38, 41, 55, tel[4])
    draw_candle(c, 11, 55, 4)

    return c


# ---------------------------------------------------------------------------
# 5. wl-w03-clt-chm — 48x48px (3x3, Class A)
# 쇠사슬·파이프 풍경 틀 — Scrap archway hanging clanging steel pipes and cogwheels.
# ---------------------------------------------------------------------------
def make_clt_chm() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    brk = R["brick"]

    # Ground contact shadow & bolted iron tripod foot-shoes
    c.rect(4, 42, 43, 45, ink[1])
    for fx in (5, 36):
        c.rect(fx, 40, fx + 6, 44, ink[0])
        c.rect(fx + 1, 41, fx + 5, 43, cha[3])
        c.hline(fx + 1, fx + 5, 41, stl[4])

    # Left & Right tall scrap-pipe archway posts (x=7..10, x=37..40, y=7..42)
    for px0 in (7, 37):
        c.rect(px0, 7, px0 + 3, 42, ink[0])
        c.vline(px0 + 1, 8, 41, stl[5] if px0 < 24 else stl[4])
        c.vline(px0 + 2, 8, 41, ibu[3])
        # Welded pipe coupling collars
        for cy_c in (16, 28):
            c.rect(px0 - 1, cy_c, px0 + 4, cy_c + 2, ink[0])
            c.hline(px0, px0 + 3, cy_c + 1, cha[4])

    # Diagonal corner knee-braces
    c.line(10, 16, 16, 10, cha[3])
    c.line(37, 16, 31, 10, cha[3])

    # Double-crossbar scrap torii/archway header (y=4..12)
    # Upper curved/angled iron beam
    c.rect(3, 5, 44, 8, ink[0])
    c.hline(4, 43, 6, stl[5])
    c.hline(4, 43, 7, cha[4])
    # Lower parallel tie-bar
    c.rect(6, 10, 41, 12, ink[0])
    c.hline(7, 40, 11, ibu[4])
    # Central welded gear crest crowning top center (cx=23, cy=5)
    draw_cogwheel(c, 23, 5, 4.2, 3.0, 1.2, 8, cha)

    # Tattered crimson prayer ribbons fluttering from outer ends of top beam
    c.line(4, 8, 3, 15, red[3])
    c.line(5, 8, 4, 14, brk[4])
    c.line(43, 8, 44, 15, red[3])

    # Hanging Wind-Chime Array: 5 graduated hollow steel pipes + dangling chains & 2 cogwheels!
    chimes = [
        (13, 27, "pipe"),
        (18, 33, "cog"),
        (23, 36, "pipe"),
        (29, 32, "cog"),
        (34, 26, "pipe"),
    ]
    for cx_i, y_end, kind in chimes:
        # Thin iron suspension chain from lower crossbar (y=12..17)
        for cy_ch in range(12, 18):
            c.px(cx_i, cy_ch, stl[4] if cy_ch % 2 == 0 else ink[0])
        if kind == "pipe":
            c.rect(cx_i - 1, 18, cx_i + 1, y_end, ink[0])
            c.vline(cx_i, 18, y_end - 1, stl[6])
            c.px(cx_i, 21, cha[4])
        else:
            # Hanging iron rod with clanging brass cogwheel at bottom!
            c.vline(cx_i, 18, y_end - 4, ink[0])
            c.vline(cx_i + 1, 18, y_end - 4, stl[4])
            draw_cogwheel(c, cx_i, y_end - 2, 3.6, 2.5, 0.0, 6, cha)
            c.px(cx_i, y_end - 2, ink[0])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w03-clt-brd — 48x48px (3x3, Class A)
# 예언 낙서 함석 게시판 — Corrugated metal panel painted with stark apocalyptic symbols.
# ---------------------------------------------------------------------------
def make_clt_brd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    red = R["red"]
    wht = R["white"]
    yel = R["yellow"]

    # Ground shadow & braced timber feet + offering stones/candle
    c.rect(4, 42, 43, 45, ink[1])
    for lx in (7, 37):
        c.rect(lx, 34, lx + 3, 44, dwd[0])
        c.vline(lx + 1, 35, 43, ced[4])
        c.vline(lx + 2, 35, 43, wod[3])
        # Front foot skid
        c.rect(lx - 2, 41, lx + 5, 44, dwd[0])
        c.hline(lx - 1, lx + 4, 42, wod[4])

    # Framed Corrugated Sheet-Metal Prophecy Board (x=5..42, y=6..36)
    # 3/4 Slanted tin rain-hood overhang across top (y=4..8)
    c.poly([(6, 4), (41, 4), (43, 8), (4, 8)], ink[0])
    c.poly([(7, 5), (40, 5), (42, 7), (5, 7)], cha[4])
    c.hline(7, 40, 5, cha[6])

    # Outer welded angle-iron & timber frame (x=5..42, y=8..36)
    c.rect(5, 8, 42, 36, dwd[0])
    c.frame(6, 9, 41, 35, cha[3])

    # Corrugated dark galvanized metal panel interior (x=7..40, y=10..34)
    for x in range(7, 41):
        rib = (x - 7) % 3
        col = ibu[3] if rib == 0 else ibu[2] if rib == 1 else ibu[1]
        c.vline(x, 10, 34, col)
    # Rust patches on tin sheets
    c.rect(8, 11, 13, 15, cha[2])
    c.rect(34, 27, 39, 33, cha[2])

    # Stark Painted Apocalyptic Symbols on Corrugated Tin!
    # 1) Giant Crimson & White Radiating Gear-Eye in center (cx=23, cy=21)
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        x1 = int(round(23 + math.cos(rad) * 5))
        y1 = int(round(21 + math.sin(rad) * 5))
        x2 = int(round(23 + math.cos(rad) * 9))
        y2 = int(round(21 + math.sin(rad) * 8))
        c.line(x1, y1, x2, y2, red[4])
    c.ellipse(23, 21, 5.5, 4.5, wht[5])
    c.ellipse(23, 21, 3.8, 2.8, red[3])
    c.ellipse(23, 21, 2.0, 1.8, yel[5])
    c.vline(23, 20, 22, ink[0])  # vertical apocalyptic eye pupil

    # 2) Top-left yellow hazard triangle / radiation warning glyph (x=9..15, y=12..17)
    c.poly([(12, 12), (15, 17), (9, 17)], yel[4])
    c.px(12, 15, ink[0])

    # 3) Right-side white tally marks & doomsday rune bars (x=33..39, y=12..21)
    for tx in (34, 36, 38):
        c.vline(tx, 12, 16, wht[5])
    c.line(33, 15, 39, 13, red[4])

    # 4) Pinned yellowed parchment prophecy flyers at bottom-left (x=9..16, y=25..33)
    c.rect(9, 25, 15, 33, ink[0])
    c.rect(10, 26, 14, 32, yel[4])
    c.px(12, 26, red[4])  # red wax seal / nail
    c.hline(11, 13, 28, ink[1])
    c.hline(11, 13, 30, ink[1])

    # Lit votive candle placed at right base foot
    draw_candle(c, 33, 43, 4)

    return c


# ---------------------------------------------------------------------------
# 7. wl-w03-clt-rel — 32x48px (2x3, Class A)
# 유물 봉안 철망 케이지 — Padlocked wire pedestal enclosing a glowing pre-war tech core.
# ---------------------------------------------------------------------------
def make_clt_rel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    con = R["concrete"]
    gls = R["glass"]
    tel = R["teal"]
    wht = R["white"]
    red = R["red"]
    yel = R["yellow"]

    # Ground shadow & heavy bolted concrete/iron shrine plinth (x=5..26, y=27..45)
    c.rect(4, 42, 27, 45, ink[1])
    c.rect(5, 39, 26, 44, ink[0])
    c.rect(6, 40, 25, 41, con[4])
    c.rect(6, 42, 25, 43, con[2])

    # Steel pedestal trunk (x=7..24, y=26..39)
    c.rect(7, 26, 24, 39, ink[0])
    # 3/4 Pedestal top collar plate (y=26..29)
    c.rect(8, 27, 23, 29, stl[5])
    # Pedestal front rusted iron panel (y=30..38) with painted red cult cog & purity seal
    c.rect(8, 30, 23, 38, ibu[2])
    c.hline(8, 23, 30, stl[4])
    c.ellipse(15.5, 34, 2.5, 2.5, red[3])
    c.px(15, 34, yel[4])
    # Red wax seal + parchment strip hanging on left
    c.px(10, 31, red[4])
    c.vline(10, 32, 35, yel[4])

    # 3/4 Welded Angle-Iron & Wire-Mesh Reliquary Cage on top of pedestal (x=6..25, y=5..27)
    # 3/4 Cage flat steel cap roof (x=6..25, y=5..10)
    c.rect(6, 5, 25, 10, ink[0])
    c.rect(7, 6, 24, 9, ibu[4])
    c.hline(7, 24, 6, stl[6])
    # Small brass spire / finial on cage roof
    c.rect(14, 2, 17, 6, ink[0])
    c.rect(15, 3, 16, 5, cha[6])

    # Dark interior behind wire mesh (x=7..24, y=10..26)
    c.rect(7, 10, 24, 26, ink[0])
    c.rect(8, 11, 23, 25, gls[0])

    # Glowing Pre-War Tech Core suspended in brass cradle prongs inside cage (cx=15.5, cy=18)
    # Brass cradle prongs rising from pedestal floor
    c.line(12, 25, 11, 19, cha[5])
    c.line(19, 25, 20, 19, cha[5])
    c.rect(13, 23, 18, 25, cha[4])
    # Pulsing cyan-blue fusion orb!
    c.ellipse(15.5, 18, 4.5, 4.5, gls[3])
    c.ellipse(15.5, 18, 3.4, 3.4, tel[4])
    c.ellipse(15.2, 17.7, 2.2, 2.2, gls[6])
    c.rect(15, 17, 16, 18, wht[6])

    # Foreground diagonal wire-mesh lattice bars overlaid across cage front (y=11..25)
    for y in range(11, 26):
        for x in range(8, 24):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                # Wire mesh catches bright cyan core glow near center!
                dist = abs(x - 15.5) + abs(y - 18)
                c.px(x, y, gls[5] if dist < 6 else stl[3])

    # Heavy outer steel corner bars of cage & front locking hasp + brass padlock
    c.vline(7, 10, 26, stl[5])
    c.vline(24, 10, 26, stl[3])
    c.hline(7, 24, 26, stl[4])
    # Heavy brass padlock locking cage door at bottom-center (x=14..17, y=24..29)
    c.rect(13, 24, 18, 29, ink[0])
    c.rect(14, 25, 17, 28, cha[6])
    c.px(14, 25, yel[5])
    c.px(15, 27, ink[0])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w03-clt-brz — 32x48px (2x3, Class A)
# 성소 화로 기둥 — Tall welded iron brazier stand burning bright orange flames.
# ---------------------------------------------------------------------------
def make_clt_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    wht = R["white"]

    # Ground shadow & splayed 3-legged welded scrap-iron tripod feet (y=36..45)
    c.rect(5, 42, 26, 45, ink[1])
    # Left tripod leg
    c.line(13, 30, 6, 43, ink[0])
    c.line(14, 30, 7, 43, stl[4])
    c.rect(5, 42, 8, 44, ink[0])
    c.px(6, 43, cha[4])
    # Right tripod leg
    c.line(18, 30, 25, 43, ink[0])
    c.line(17, 30, 24, 43, stl[3])
    c.rect(23, 42, 26, 44, ink[0])
    # Center-front tripod leg
    c.rect(14, 30, 17, 44, ink[0])
    c.vline(15, 31, 43, stl[5])
    c.vline(16, 31, 43, cha[3])

    # Tall central welded pipe column with ceremonial cog collar (x=13..18, y=21..33)
    c.rect(13, 21, 18, 33, ink[0])
    c.vline(14, 22, 32, stl[4])
    c.vline(15, 22, 32, cha[4])
    c.vline(16, 22, 32, ibu[2])
    c.vline(17, 22, 32, kur[2])
    # Horizontal gear-tooth collar ring around shaft at y=28..30 + hanging chain loops
    c.rect(10, 28, 21, 30, ink[0])
    for gx in range(11, 21, 2):
        c.px(gx, 29, cha[6])
    c.px(11, 31, stl[4])
    c.px(20, 31, stl[3])

    # Spiked Gear-Rimmed Iron Brazier Fire Bowl (x=5..26, y=14..22)
    c.poly([(5, 15), (26, 15), (22, 22), (9, 22)], ink[0])
    c.poly([(6, 16), (25, 16), (21, 21), (10, 21)], kur[2])
    # Warm firelight illuminating upper iron spikes & gear rim
    for sx in range(6, 26, 3):
        c.vline(sx, 13, 17, ink[0])
        c.px(sx, 14, cha[6])
        c.px(sx, 16, stl[4])
    # 3/4 Glowing ember bed visible inside top mouth of bowl (x=7..24, y=14..16)
    c.ellipse(15.5, 15, 8.0, 2.0, red[3])
    c.ellipse(15.5, 15, 6.2, 1.3, org[5])

    # Roaring Jagged Layered Sanctuary Flames (y=3..15) + rising ember sparks!
    # Outer deep crimson-red flame silhouette
    c.poly([(8, 15), (7, 10), (11, 12), (12, 6), (15, 9), (16, 3), (19, 8), (21, 6), (24, 11), (23, 15)], red[3])
    # Mid bright orange-red flame tongues
    c.poly([(9, 15), (9, 11), (12, 8), (15, 10), (16, 5), (18, 9), (20, 8), (22, 12), (21, 15)], red[5])
    # Inner golden-yellow hot core
    c.poly([(11, 15), (12, 10), (16, 7), (19, 11), (19, 15)], yel[5])
    # White-hot center heart just above coals
    c.rect(14, 12, 17, 14, wht[6])
    # Floating sparks
    c.px(10, 4, org[5])
    c.px(21, 3, yel[5])
    c.px(14, 1, red[4])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w03-clt-bnc — 48x32px (3x2, Class B)
# 타이어·판자 예배 벤치 — Crude congregation bench made from planks over halved tires.
# ---------------------------------------------------------------------------
def make_clt_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    brk = R["brick"]
    red = R["red"]
    cha = R["cha"]

    # Ground contact shadow
    c.rect(4, 25, 43, 28, ink[1])

    # Left & Right Halved Heavy Truck Tires serving as arch legs (y=15..27)
    for tx_c in (11, 36):
        # Outer rubber tire arch
        for y in range(15, 28):
            for x in range(tx_c - 6, tx_c + 7):
                dx = (x - tx_c) / 6.0
                dy = (y - 26.5) / 10.5
                r2 = dx * dx + dy * dy
                if 0.30 <= r2 <= 1.0:
                    if r2 > 0.84 or r2 < 0.40 or y == 27:
                        col = ink[0]
                    else:
                        # Knobby rubber tire tread ribs!
                        tread = (x + y) % 3 == 0
                        if dx < -0.2:
                            col = kur[4] if tread else asp[3]
                        else:
                            col = kur[2] if tread else asp[1]
                    c.px(x, y, col)

    # Crude Two-Plank Bench Seat lashed across tire crowns (x=3..44, y=9..18)
    # Back plank (3/4 top plane y=9..12)
    c.rect(4, 9, 43, 13, dwd[0])
    c.rect(5, 10, 42, 12, flw[4])
    c.hline(5, 42, 10, ced[5])
    # Narrow gap between front & back planks
    c.hline(4, 43, 13, dwd[0])
    # Front plank (3/4 top plane y=14..16 + front vertical board edge y=17..18)
    c.rect(3, 13, 44, 19, dwd[0])
    c.rect(4, 14, 43, 16, ced[4])
    c.hline(4, 43, 14, ced[5])
    c.rect(4, 17, 43, 18, wod[3])
    # Wood grain knots & iron nail heads over tire mounts
    for nx in (9, 13, 34, 38):
        c.px(nx, 11, stl[5])
        c.px(nx, 15, stl[5])
    # Steel strapping bands clamping planks to rubber tires
    for sx in (11, 36):
        c.vline(sx, 10, 18, cha[4])
        c.px(sx, 10, stl[5])

    # Small crimson cult prayer cloth & painted white gear mark draped over right end of bench (x=27..33)
    c.rect(27, 10, 32, 16, brk[3])
    c.hline(27, 32, 10, brk[4])
    c.poly([(27, 17), (32, 17), (31, 22), (28, 21)], brk[2])
    c.px(29, 13, R["yellow"][5])
    c.px(30, 13, red[5])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w03-clt-cir — 48x32px (3x2, Class D decal)
# 분필 의식 마법진 바닥 — Flat chalk-drawn radial gear ritual symbol decal.
# ---------------------------------------------------------------------------
def make_clt_cir() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ear = R["earth"]
    crm = R["cream"]
    kin = R["kinari"]
    rft = R["rooftile"]
    cha = R["cha"]

    cx, cy = 23.5, 15.5
    rx_out, ry_out = 18.5, 10.5  # Foreshortened 3/4 perspective floor circle!

    # Subtle smudged ash/dust floor base inside ritual ring (low-contrast ground feel)
    for y in range(3, 29):
        for x in range(3, 45):
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 0.96:
                if (x + y * 3) % 5 != 0:
                    c.px(x, y, ear[1] if d < 0.72 else ear[2])

    # 12 Foreshortened Chalk Gear Teeth radiating around outer ring
    for i in range(12):
        ang = (2.0 * math.pi * i) / 12.0
        for r_step in (0.95, 1.04, 1.10):
            tx = int(round(cx + math.cos(ang) * rx_out * r_step))
            ty = int(round(cy + math.sin(ang) * ry_out * r_step))
            c.rect(tx - 1, ty, tx + 1, ty, crm[4] if r_step < 1.05 else kin[3])

    # Outer & Inner concentric chalk ellipses
    for deg in range(0, 360, 2):
        rad = math.radians(deg)
        ox = int(round(cx + math.cos(rad) * (rx_out * 0.88)))
        oy = int(round(cy + math.sin(rad) * (ry_out * 0.88)))
        c.px(ox, oy, crm[5] if (deg // 10) % 2 == 0 else kin[3])

        ix = int(round(cx + math.cos(rad) * (rx_out * 0.54)))
        iy = int(round(cy + math.sin(rad) * (ry_out * 0.54)))
        c.px(ix, iy, crm[4])

    # 8 Radial Gear Spokes & Ochre-Crimson Rune Marks between rings
    for i in range(8):
        ang = (2.0 * math.pi * i) / 8.0
        x1 = int(round(cx + math.cos(ang) * (rx_out * 0.25)))
        y1 = int(round(cy + math.sin(ang) * (ry_out * 0.25)))
        x2 = int(round(cx + math.cos(ang) * (rx_out * 0.85)))
        y2 = int(round(cy + math.sin(ang) * (ry_out * 0.85)))
        c.line(x1, y1, x2, y2, kin[3])
        # Dried crimson/ochre ritual dot between spokes
        ang_mid = ang + math.pi / 8.0
        rx_m = int(round(cx + math.cos(ang_mid) * (rx_out * 0.70)))
        ry_m = int(round(cy + math.sin(ang_mid) * (ry_out * 0.70)))
        c.px(rx_m, ry_m, rft[4])
        c.px(rx_m + 1, ry_m, cha[5])

    # Central Apocalyptic All-Seeing Cog Eye glyph at heart of circle
    c.ellipse(cx, cy, 4.5, 2.6, crm[5])
    c.ellipse(cx, cy, 2.8, 1.6, rft[3])
    c.vline(int(cx), int(cy) - 1, int(cy) + 1, crm[6])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w03-clt-alt", 3, 3, "Class A", make_clt_alt),
    ("wl-w03-clt-crt", 3, 3, "Class A", make_clt_crt),
    ("wl-w03-clt-cnd", 2, 2, "Class C", make_clt_cnd),
    ("wl-w03-clt-sta", 3, 4, "Class A", make_clt_sta),
    ("wl-w03-clt-chm", 3, 3, "Class A", make_clt_chm),
    ("wl-w03-clt-brd", 3, 3, "Class A", make_clt_brd),
    ("wl-w03-clt-rel", 2, 3, "Class A", make_clt_rel),
    ("wl-w03-clt-brz", 2, 3, "Class A", make_clt_brz),
    ("wl-w03-clt-bnc", 3, 2, "Class B", make_clt_bnc),
    ("wl-w03-clt-cir", 3, 2, "Class D (decal)", make_clt_cir),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl03_desert_mutant_nomad - Batch wl03_b10 Doomsday Cult & Scrap Shrine (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(62, 72, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
