#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se03_b10.

World: sengoku_edo / Category: se03_shrine_temple_garden / Batch: se03_b10
Title: 에도 야외 화원·다실 정자·산길 쉼터 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for cand in (OBJGEN_ROOT / "src", OBJGEN_ROOT):
    if cand.exists() and str(cand) not in sys.path:
        sys.path.insert(0, str(cand))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def paint_clustered_puff(
    c: Canvas,
    lobes: list[tuple[float, float, float, float]],
    cols: list[tuple[int, int, int, int]],
    *,
    outline: bool = True,
) -> None:
    """Paint an organic irregular multi-lobed cluster puff with top-left lighting.

    cols: [dark_edge, deep_shade, mid_shade, mid_lit, bright_lit] (5 palette colors).
    """
    mask: set[tuple[int, int]] = set()
    min_x, max_x = c.w, -1
    min_y, max_y = c.h, -1
    for cx, cy, rx, ry in lobes:
        x0 = max(0, int(cx - rx - 1))
        x1 = min(c.w - 1, int(cx + rx + 1))
        y0 = max(0, int(cy - ry - 1))
        y1 = min(c.h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    mask.add((x, y))
                    if x < min_x:
                        min_x = x
                    if x > max_x:
                        max_x = x
                    if y < min_y:
                        min_y = y
                    if y > max_y:
                        max_y = y

    if not mask:
        return

    span_x = max(1.0, float(max_x - min_x))
    span_y = max(1.0, float(max_y - min_y))

    for x, y in mask:
        is_border = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        nx = (x - min_x) / span_x
        ny = (y - min_y) / span_y

        # Local lobe crown boost so individual puffs read as 3D layered botanical clusters
        best_lobe_light = -2.0
        for cx, cy, rx, ry in lobes:
            dx = (x - cx) / max(rx, 0.1)
            dy = (y - cy) / max(ry, 0.1)
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                # Top-left side of each individual lobe gets sunlit boost
                ll = (1.0 - d2) * 0.45 - 0.38 * dx - 0.52 * dy
                if ll > best_lobe_light:
                    best_lobe_light = ll

        global_light = 0.65 - 0.42 * nx - 0.58 * ny
        score = 0.52 * global_light + 0.48 * best_lobe_light

        if outline and is_border:
            # Top-left silhouette edge uses deep shade rather than heavy dark border
            if nx + ny < 0.72 and (x, y - 1) not in mask:
                c.px(x, y, cols[2])
            elif ny > 0.72 or nx > 0.80:
                c.px(x, y, cols[0])
            else:
                c.px(x, y, cols[1])
        else:
            if score > 0.44:
                c.px(x, y, cols[4])
            elif score > 0.22:
                c.px(x, y, cols[3])
            elif score > 0.02:
                c.px(x, y, cols[2])
            else:
                c.px(x, y, cols[1])


# ---------------------------------------------------------------------------
# 1. se-w03-pav-tea (4x3 = 64x48, Class A)
# 초가 지붕 정원 다실 정자(아즈마야) 기둥·좌석
# Rustic thatched-roof garden tea arbor with curved cedar bench overlooking garden paths.
# ---------------------------------------------------------------------------
def make_pav_tea() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    stw = R["straw"]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    fol = R["foliage"]
    mid = R["midori"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    kur = R["kuro"]
    whi = R["white"]
    pnk = R["pink"]
    org = R["orange"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Raked Stone Arbor Base Pad (x=4..59, y=31..46) ---
    c.ellipse(31.5, 41.0, 27.5, 5.5, asp[0])
    c.rect(7, 36, 56, 45, asp[0])

    # Circular/octagonal stone-paved arbor floor pad (3/4 top plane y=30..44)
    for y in range(30, 45):
        half_w = 24 - abs(y - 37) // 2
        x0, x1 = 32 - half_w, 31 + half_w
        for x in range(x0, x1 + 1):
            if y == 44 or x == x0 or x == x1:
                c.px(x, y, flg[1])
            elif y == 43:
                c.px(x, y, stn[2])
            else:
                # Subtle flagstone joints & raked pebble court texture
                if (x + 2) % 9 == 0 or (y - 30) % 4 == 0:
                    c.px(x, y, flg[2])
                elif (x * 3 + y * 5) % 7 == 0:
                    c.px(x, y, stn[4] if x < 34 else stn[3])
                else:
                    c.px(x, y, flg[3] if x < 36 else flg[2])

    # Center natural flat hearth/stepping boulder in arbor floor (x=26..37, y=38..42)
    c.ellipse(31.5, 40.0, 5.5, 2.2, stn[2])
    c.ellipse(31.5, 39.5, 4.8, 1.7, stn[4])
    c.hline(28, 33, 39, stn[5])

    # Organic moss tufts hugging the outer corner stone plinths
    paint_clustered_puff(
        c,
        [(7.5, 43.0, 3.2, 2.0), (10.5, 43.8, 2.5, 1.6)],
        [mos[0], mos[1], mos[2], mos[3], mos[4]],
    )
    paint_clustered_puff(
        c,
        [(55.5, 43.0, 3.0, 2.0), (52.5, 43.8, 2.4, 1.6)],
        [mos[0], mos[1], mos[2], mos[3], mos[4]],
    )

    # --- 2) Rear Cedar Posts & Low Lattice Backrest Rail (y=20..36) ---
    for rx in (15, 47):
        # Mossy foundation stone under rear post
        c.rect(rx - 1, 34, rx + 3, 36, stn[1])
        c.hline(rx, rx + 2, 34, stn[3])
        # Rear peeled cedar pillar
        c.vline(rx, 20, 34, dwd[2])
        c.vline(rx + 1, 20, 34, wod[3])
        c.vline(rx + 2, 20, 34, dwd[1])

    # Low open bamboo-and-cedar garden backrest rail across rear & sides (x=11..52, y=24..28)
    c.hline(15, 48, 24, ced[3])
    c.hline(15, 48, 25, dwd[2])
    c.hline(15, 48, 27, wod[2])
    for bx in range(18, 47, 4):
        c.vline(bx, 25, 27, ced[2])

    # --- 3) Curved Cedar Arbor Bench Draped with Edo Scarlet Mosen Tea Cloth (x=11..52, y=27..40) ---
    # Rear curved bench section (x=15..48, y=28..35) + Left & Right curved wing benches
    # Bench timber legs & shadow underneath
    c.rect(15, 34, 48, 36, asp[0])
    for lx in (17, 26, 37, 46):
        c.rect(lx, 33, lx + 2, 36, dwd[1])
        c.vline(lx, 33, 35, wod[3])

    # Cedar bench plank top & front edge (x=14..49, y=28..33)
    c.rect(14, 28, 49, 33, dwd[1])
    c.rect(15, 28, 48, 31, flw[4])
    c.hline(15, 46, 28, ced[5])
    c.hline(15, 48, 32, wod[3])

    # Curved left & right forward wing extensions of the cedar bench (x=10..16 and x=47..53, y=31..39)
    for side, wx0, wx1 in (("L", 10, 16), ("R", 47, 53)):
        c.rect(wx0, 31, wx1, 38, dwd[1])
        c.rect(wx0 + 1, 31, wx1 - 1, 35, flw[4] if side == "L" else flw[3])
        c.hline(wx0 + 1, wx1 - 1, 31, ced[5] if side == "L" else ced[4])
        c.rect(wx0 + 1, 38, wx0 + 3, 40, dwd[1])

    # Vibrant Scarlet/Crimson Edo Teahouse Wool Cloth (hi-mosen) draped over the bench!
    # Main red mosen runner across center-left & right bench seats (x=17..45, y=28..35)
    c.rect(17, 28, 45, 34, mapl[0])
    c.rect(18, 28, 44, 31, red[3])
    c.hline(18, 38, 28, red[4])       # sunlit top-left wool felt edge
    c.hline(18, 44, 31, red[4])       # crisp 3/4 bench front fold highlight
    c.rect(18, 32, 44, 34, red[2])    # hanging vertical front skirt of red cloth
    c.hline(18, 44, 34, mapl[2])
    # Golden tea-crest / woven hem border along hanging red mosen skirt
    for gx in range(20, 44, 3):
        c.px(gx, 33, cha[6])
    # Red mosen cloth mat on left wing bench too (x=10..15, y=32..37)
    c.rect(11, 32, 15, 37, red[2])
    c.rect(11, 32, 14, 35, red[3])
    c.hline(11, 14, 32, red[4])
    c.px(13, 36, cha[6])

    # --- 4) Matcha Tea Service & Hanami Dango Tray on the Red Cloth Bench (x=25..38, y=27..31) ---
    # Glossy black-lacquered tea tray (x=26..36, y=28..31)
    c.rect(26, 28, 36, 31, kur[0])
    c.rect(27, 28, 35, 30, kur[2])
    c.hline(27, 34, 28, cha[5])       # gold rimmed tray edge
    # Green ceramic matcha chawan bowl (x=28..30, y=27..29)
    c.rect(28, 27, 30, 29, mid[2])
    c.hline(28, 30, 27, fol[5])       # frothy jade matcha foam top
    c.px(29, 28, mid[4])
    # Sanshoku 3-color dango skewer plate (pink, white, green dumplings at x=32..35, y=28..29)
    c.hline(32, 35, 29, whi[4])
    c.px(32, 28, pnk[4])
    c.px(33, 28, whi[6])
    c.px(34, 28, fol[4])
    # Round woven straw zabuton seat cushion on right wing (x=48..52, y=32..35)
    c.ellipse(50.0, 33.5, 2.2, 1.5, cha[4])
    c.ellipse(50.0, 33.2, 1.6, 1.0, yel[4])

    # --- 5) Front Peeled Cedar Corner Pillars & Stone Plinths (x=7..10, x=53..56, y=19..43) ---
    for side, px0 in (("L", 7), ("R", 53)):
        # Carved natural river-stone plinth (tsuka-ishi)
        c.rect(px0 - 1, 40, px0 + 4, 43, stn[1])
        c.rect(px0, 40, px0 + 3, 42, stn[3] if side == "L" else stn[2])
        c.hline(px0, px0 + 2, 40, stn[5] if side == "L" else stn[4])
        # Sturdy round cedar pillar
        c.vline(px0, 20, 40, wod[4] if side == "L" else dwd[2])
        c.vline(px0 + 1, 20, 40, ced[5] if side == "L" else wod[4])
        c.vline(px0 + 2, 20, 40, wod[3] if side == "L" else wod[2])
        c.vline(px0 + 3, 20, 40, dwd[1])
        # Under-eave shadow band at top of pillar
        c.rect(px0, 20, px0 + 3, 22, dwd[0])

    # Small hanging bronze/glass wind-bell (furin) + paper tanzaku strip under left eave (x=12..13, y=21..26)
    c.px(12, 21, kur[2])
    c.rect(12, 22, 13, 23, R["glass"][5])
    c.px(12, 22, whi[6])
    c.vline(12, 24, 26, whi[5])
    c.px(12, 25, red[3])

    # --- 6) Rustic 3/4 Pyramidal/Hip Kaya-buki Thatched Roof (x=2..61, y=1..22) ---
    # Deep dark under-eave soffit & bamboo rafter tips along y=19..22
    c.rect(4, 20, 59, 21, dwd[0])
    c.hline(6, 57, 22, dwd[1])
    for rx in range(7, 57, 4):
        c.px(rx, 21, cha[5] if rx < 34 else wod[3])  # exposed bamboo rafter ends

    # Layered thick thatched roof mass tapering from eave (y=19, x=2..61) up to ridge (y=3, x=23..40)
    for y in range(3, 20):
        t = (y - 3) / 16.0  # 0 at ridge, 1 at eave
        half_span = int(round(9 + t * 20.5))
        lx = 32 - half_span
        rx = 31 + half_span

        # Hip ridge lines separating left sunlit slope, front slope, and right shaded slope
        left_hip = int(round(23 - t * 18))
        right_hip = int(round(40 + t * 18))

        for x in range(lx, rx + 1):
            # Outer outline & stepped shaggy thatch silhouette
            if x == lx or x == rx:
                c.px(x, y, dwd[1] if x == rx else wod[2])
                continue

            if y >= 17:
                # Thick cut kaya-reed bundle cross-section brow (nokisaki thickness, 3px thick!)
                if y == 17:
                    c.px(x, y, yel[4] if x < 34 else cha[5])
                elif y == 18:
                    c.px(x, y, cha[4] if (x % 2 == 0) else wod[3])
                else:
                    c.px(x, y, dwd[2] if (x % 3 == 0) else wod[2])
                continue

            # Roof slope shading: left slope brightest, front slope warm golden-straw, right slope shaded
            reed_grain = ((x * 3 + y * 2) % 5 == 0)
            tier_step = (y in (8, 13))  # subtle horizontal layered thatch courses

            if x < left_hip:
                base = yel[4] if y < 11 else yel[3]
                if reed_grain:
                    base = yel[5]
                elif tier_step:
                    base = cha[5]
            elif x <= right_hip:
                if x < 32:
                    base = cha[6] if not reed_grain else yel[4]
                else:
                    base = cha[5] if not reed_grain else stw[3]
                if tier_step:
                    base = wod[4] if x >= 32 else cha[4]
            else:
                base = cha[3] if not reed_grain else stw[2]
                if tier_step or x > rx - 3:
                    base = wod[2]

            # Subtle green moss patch growing gently on shaded right-upper thatch
            if 9 <= y <= 14 and right_hip + 2 <= x <= right_hip + 6 and (x + y) % 2 == 0:
                base = mos[2] if y > 11 else mos[3]

            # Emphasize diagonal hip seams
            if x == left_hip:
                base = yel[5]
            elif x == right_hip:
                base = cha[4]

            c.px(x, y, base)

    # Traditional bamboo & crossed cedar ridge cap (karasu-odori / iraka-osae) at apex (x=21..42, y=1..5)
    c.rect(22, 3, 41, 5, wod[2])
    c.hline(22, 41, 3, ced[5])
    c.hline(21, 42, 4, cha[6])
    c.hline(22, 41, 5, dwd[1])
    # Crossed X-shaped cedar ridge finials (chigi/katsuogi-style rustic bindings) & black rope lashing
    for kx in (24, 29, 34, 39):
        c.vline(kx, 2, 5, kur[1])
        c.px(kx - 1, 1, ced[5])
        c.px(kx + 1, 1, ced[4])
        c.px(kx, 2, cha[7])

    return c


# ---------------------------------------------------------------------------
# 2. se-w03-pav-well (2x2 = 32x32, Class A)
# 이끼 낀 정원 대나무 뚜껑 쓰쿠바이(손씻는 물)
# Low mossy carved-stone garden tsukubai water basin with resting bamboo ladle.
# ---------------------------------------------------------------------------
def make_pav_well() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    gls = R["glass"]
    tel = R["teal"]
    yel = R["yellow"]
    cha = R["cha"]
    wod = R["wood"]
    whi = R["white"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # --- 1) Sunken Gorota-ishi River Pebble Drainage Pit & Companion Stones (x=2..29, y=7..30) ---
    c.ellipse(15.5, 20.5, 13.5, 9.5, asp[0])
    c.ellipse(15.5, 19.8, 12.5, 8.5, flg[1])

    # Individual wet river pebbles in sunken drainage bed
    pebbles = [
        (8, 25, pav[3]), (10, 26, stn[3]), (13, 27, pav[2]), (16, 27, stn[3]),
        (19, 27, pav[3]), (22, 26, flg[2]), (24, 24, pav[2]), (7, 22, flg[3]),
        (25, 21, stn[2]), (12, 25, stn[4]), (18, 26, flg[3]),
    ]
    for px, py, pcol in pebbles:
        c.rect(px, py, px + 1, py + 1, pcol)
        c.px(px, py, stn[4] if pcol == stn[3] else pcol)

    # Organic irregular multi-lobed velvet moss cushions framing the tsukubai pit
    paint_clustered_puff(
        c,
        [(5.5, 16.0, 3.8, 3.2), (7.5, 12.0, 3.5, 2.8), (4.8, 20.5, 3.0, 2.5)],
        [mos[0], mos[1], mos[2], mos[4], fol[5]],
    )
    paint_clustered_puff(
        c,
        [(25.5, 14.5, 3.8, 3.0), (26.5, 19.0, 3.2, 2.8), (23.0, 11.0, 3.0, 2.2)],
        [mos[0], mos[1], mos[2], mos[3], mos[4]],
    )
    paint_clustered_puff(
        c,
        [(9.0, 27.5, 3.5, 2.0), (22.5, 27.5, 3.5, 2.0)],
        [mos[0], mos[1], mos[2], mos[3], mos[4]],
    )

    # Companion stones: Teshoku-ishi (left flat stone), Yuoke-ishi (right stone), Mae-ishi (front stepping stone)
    # Mae-ishi front stone (x=11..20, y=26..30)
    c.ellipse(15.5, 28.2, 5.0, 2.0, stn[1])
    c.ellipse(15.5, 27.6, 4.4, 1.5, stn[4])
    c.hline(13, 17, 27, stn[5])

    # Right Yuoke-ishi flat stone (x=23..29, y=19..24)
    c.ellipse(26.0, 21.8, 3.2, 2.3, stn[1])
    c.ellipse(26.0, 21.0, 2.7, 1.7, stn[3])
    c.hline(25, 27, 20, stn[4])

    # --- 2) Carved Natural Granite Tsukubai Water Basin Boulder (x=8..23, y=9..25) ---
    # Chiseled boulder silhouette & front vertical rock elevation (y=17..25)
    c.ellipse(15.5, 18.0, 7.8, 6.8, stn[0])
    c.ellipse(15.5, 17.5, 7.2, 6.2, stn[2])
    # Rough front granite face shading & mossy lower pockets (y=19..24)
    for y in range(19, 25):
        for x in range(9, 23):
            if c.get_a(x, y) > 0:
                dx = x - 15.5
                if abs(dx) < 6.8 and y <= 23:
                    if y >= 22 and (x + y) % 3 == 0:
                        c.px(x, y, mos[2])
                    elif dx < -1.5:
                        c.px(x, y, stn[3])
                    elif dx < 2.5:
                        c.px(x, y, stn[2])
                    else:
                        c.px(x, y, stn[1])

    # Broad 3/4 Top Rim Plane of Tsukubai Boulder (x=9..22, y=9..19)
    c.ellipse(15.5, 14.2, 6.8, 4.8, stn[4])
    c.ellipse(15.0, 13.8, 6.0, 4.1, stn[5])
    c.hline(12, 18, 10, stn[6])  # top-left sunlit granite rim
    # Velvet moss patches clinging naturally to rear-right & left rim of boulder
    c.rect(19, 10, 21, 12, mos[3])
    c.px(20, 11, mos[4])
    c.rect(9, 15, 10, 17, mos[3])

    # Deep Carved Square-Rounded Water Cavity (kagami / water well, x=12..19, y=12..17)
    c.rect(12, 12, 19, 17, stn[1])
    c.rect(12, 13, 19, 17, gls[2])
    c.rect(13, 13, 18, 16, tel[2])
    c.hline(13, 17, 14, gls[4])
    c.hline(14, 16, 15, gls[5])
    c.px(13, 13, whi[6])         # crisp water surface specular sparkle

    # --- 3) Rear Bamboo Kakei Water Spout & Trickling Water Stream (x=3..13, y=2..13) ---
    # Vertical bamboo upright support post at rear-left (x=6..8, y=2..12)
    c.rect(6, 2, 8, 12, fol[1])
    c.vline(6, 3, 11, grn[4])
    c.vline(7, 3, 11, grn[3])
    c.hline(6, 8, 2, yel[4])     # cut bamboo top ring
    c.hline(6, 8, 7, fol[2])     # bamboo node joint
    # Horizontal bamboo spout pipe jutting forward-right over basin (x=7..13, y=7..10)
    c.line(7, 7, 12, 9, grn[4])
    c.line(7, 8, 12, 10, grn[3])
    c.line(7, 9, 11, 10, fol[1])
    c.px(8, 8, kur[1])           # black shuro-nawa twine binding at joint
    c.px(8, 7, kur[1])
    c.px(13, 10, yel[4])         # beveled bamboo spout lip
    # Sparkling falling water thread & splash ripple in basin (x=13..14, y=11..14)
    c.px(13, 11, gls[6])
    c.px(13, 12, whi[6])
    c.px(14, 13, gls[6])

    # --- 4) Woven Green-Bamboo Tsarubuta Half-Lid & Resting Pale Bamboo Hishaku Ladle ---
    # Four parallel green bamboo slats resting across right side of basin rim (x=16..21, y=11..18)
    for bx in (17, 19, 21):
        c.vline(bx, 11, 18, grn[3])
        c.px(bx, 11, grn[5])
        c.px(bx, 18, fol[1])
    # Black twine cross-tie holding the bamboo rack bars
    c.hline(17, 21, 12, kur[1])
    c.hline(17, 21, 17, kur[1])

    # Pale seasoned-bamboo Hishaku water ladle resting diagonally across the bamboo rack
    # Cup at (x=14..17, y=14..17), slender handle extending to (x=24, y=10)
    c.line(17, 15, 24, 10, cha[6])
    c.line(17, 16, 24, 11, wod[3])
    c.px(24, 10, yel[5])
    # Cylindrical bamboo ladle cup (x=14..17, y=14..17)
    c.rect(14, 14, 17, 17, cha[4])
    c.rect(14, 14, 16, 16, yel[4])
    c.px(15, 15, cha[2])         # hollow interior of bamboo cup
    c.px(14, 14, yel[5])         # sunlit top-left rim of cup

    return c


# ---------------------------------------------------------------------------
# 3. se-w03-pav-gate (4x3 = 64x48, Class A)
# 붉은 칠 정원 대문·기와 지붕(카부키몬)
# Classic timber garden gateway with heavy crossbeam and dark grey curved clay roof tiles.
# ---------------------------------------------------------------------------
def make_pav_gate() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ibu = R["ibushi"]
    kaw = R["kawara"]
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    fol = R["foliage"]
    stl = R["steel"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Pale Granite Threshold Stepping Slab (y=41..46) ---
    c.rect(1, 43, 62, 45, asp[0])
    c.hline(12, 51, 46, asp[1])

    # Clean chiseled pale-granite threshold slab spanning between main gate posts (x=15..48, y=41..45)
    c.rect(15, 41, 48, 45, stn[1])
    c.rect(16, 41, 47, 43, stn[5])
    c.hline(16, 45, 41, stn[6])
    c.hline(16, 47, 44, stn[3])
    # Subtle stone block joints in threshold
    for jx in (24, 32, 40):
        c.vline(jx, 41, 44, stn[3])

    # --- 2) Flanking Edo Garden Shikkui-and-Bamboo Wing Walls (Sode-bei, x=1..14 & x=49..62, y=20..44) ---
    for side, wx0, wx1 in (("L", 1, 14), ("R", 49, 62)):
        # Stone foundation curb (x=wx0..wx1, y=39..43)
        c.rect(wx0, 39, wx1, 43, flg[1])
        c.hline(wx0 + 1, wx1 - 1, 39, stn[4] if side == "L" else stn[3])
        for sx in range(wx0 + 2, wx1 - 1, 4):
            c.vline(sx, 40, 42, flg[2])

        # White shikkui plaster upper wall + woven bamboo dado wainscoting (y=24..38)
        c.rect(wx0, 24, wx1, 38, dwd[1])
        # Crisp white plaster upper panel (y=25..32)
        c.rect(wx0 + 1, 25, wx1 - 1, 32, whi[5] if side == "L" else crm[4])
        c.hline(wx0 + 1, wx1 - 1, 25, crm[2])  # eave shadow under coping tiles
        # Cedar lattice bamboo dado panel (y=33..38)
        c.hline(wx0 + 1, wx1 - 1, 33, wod[3])
        for bx in range(wx0 + 1, wx1):
            c.vline(bx, 34, 38, cha[5] if (bx % 2 == 0) else ced[3])
        c.hline(wx0 + 1, wx1 - 1, 36, kur[1])  # black twine tie bar

        # Small pitched ibushi-kawara coping tile roof on wing wall (y=20..24)
        c.rect(wx0, 20, wx1, 24, kaw[0])
        c.hline(wx0 + 1, wx1 - 1, 20, ibu[5] if side == "L" else ibu[4])
        for tx in range(wx0 + 1, wx1):
            rib = (tx % 2 == 0)
            c.px(tx, 21, ibu[5] if rib else kaw[2])
            c.px(tx, 22, ibu[4] if rib else kaw[1])
            c.px(tx, 23, ibu[6] if rib else kaw[0])  # round drip-tile dots

    # Lush garden moss & bamboo/shrub puffs hugging wing-wall bases
    paint_clustered_puff(
        c,
        [(3.5, 42.5, 2.8, 1.8), (6.5, 43.2, 2.2, 1.5)],
        [mos[0], mos[1], mos[2], mos[3], fol[4]],
    )
    paint_clustered_puff(
        c,
        [(59.5, 42.5, 2.8, 1.8), (56.5, 43.2, 2.2, 1.5)],
        [mos[0], mos[1], mos[2], mos[3], mos[4]],
    )

    # --- 3) Recessed Double Cedar & Vermilion Lattice Garden Doors (x=19..44, y=22..41) ---
    # Deep doorway reveal & dark garden greenery glimpsed through upper lattice bars
    c.rect(19, 22, 44, 41, dwd[0])
    for door_side, dx0, dx1 in (("L", 20, 31), ("R", 32, 43)):
        # Door outer stiles & rails in warm aged red-cedar / vermilion lacquer
        c.rect(dx0, 22, dx1, 41, mapl[1])
        # Upper vertical open lattice window (renji-ko, y=24..31) revealing garden foliage behind
        c.rect(dx0 + 2, 24, dx1 - 2, 31, fol[0])
        for lx in range(dx0 + 2, dx1 - 1):
            if (lx - dx0) % 2 == 0:
                c.vline(lx, 24, 31, aka[4] if door_side == "L" else aka[3])
            else:
                # Glimpse of sunlit garden greenery behind gate bars
                c.px(lx, 26, fol[2])
                c.px(lx, 28, mos[2])
        # Mid rail with black iron stud plates (y=32..33)
        c.rect(dx0 + 1, 32, dx1 - 1, 33, red[2] if door_side == "L" else mapl[2])
        c.px(dx0 + 3, 32, kur[2])
        c.px(dx1 - 3, 32, kur[2])
        # Lower solid planked red-lacquer panel (y=34..40)
        for px in range(dx0 + 2, dx1 - 1):
            col_p = red[2] if (px % 3 != 0) else mapl[2]
            if door_side == "R" and col_p == red[2]:
                col_p = mapl[3]
            c.vline(px, 34, 40, col_p)
        c.frame(dx0 + 1, 23, dx1 - 1, 40, red[3] if door_side == "L" else red[2])

    # Center meeting stile seam & ornate black-iron + brass ring pulls (x=29..34, y=31..35)
    c.vline(31, 22, 41, kur[0])
    c.vline(32, 22, 41, kur[1])
    c.rect(29, 32, 30, 34, kur[1])
    c.px(29, 33, cha[6])
    c.rect(33, 32, 34, 34, kur[1])
    c.px(34, 33, cha[6])

    # --- 4) Iconic Vermilion-Lacquered Kabukimon Main Posts & Heavy Overhanging Crossbeam ---
    # Heavy granite pillar plinth blocks (tsuka-ishi, x=14..19 & x=44..49, y=40..45)
    for px0 in (14, 44):
        c.rect(px0, 40, px0 + 5, 45, stn[0])
        c.rect(px0 + 1, 40, px0 + 4, 44, stn[3])
        c.hline(px0 + 1, px0 + 3, 40, stn[5])

    # Massive squared vermilion-lacquered main gate posts (x=15..18 & x=45..48, y=15..40)
    for side, px0 in (("L", 15), ("R", 45)):
        c.rect(px0, 15, px0 + 3, 40, mapl[0])
        c.vline(px0, 16, 39, aka[5] if side == "L" else red[3])
        c.vline(px0 + 1, 16, 39, red[3] if side == "L" else red[2])
        c.vline(px0 + 2, 16, 39, mapl[2])
        # Black iron base & mid collar bands (kanagu) with golden rivets
        for ky in (23, 38):
            c.hline(px0, px0 + 3, ky, kur[1])
            c.px(px0 + 1, ky, cha[6])

    # Heavy projecting Kabuki lintel crossbeam (x=11..52, y=17..21) piercing through both posts!
    c.rect(11, 17, 52, 21, mapl[0])
    c.hline(12, 51, 17, aka[5])       # sunlit 3/4 top edge of massive crossbeam
    c.hline(12, 51, 18, red[3])
    c.hline(12, 51, 19, red[2])
    c.hline(12, 51, 20, mapl[2])
    # Black-iron & copper end caps (kibana-kakushi) on projecting crossbeam ends
    for ex0 in (11, 50):
        c.rect(ex0, 17, ex0 + 2, 21, kur[1])
        c.px(ex0 + 1, 18, cha[6])
        c.px(ex0 + 1, 19, stl[4])
    # Central wooden garden nameplate plaque (hengaku) mounted on the crossbeam (x=29..34, y=16..20)
    c.rect(29, 16, 34, 20, kur[0])
    c.rect(30, 17, 33, 19, ced[5])
    c.px(31, 18, kur[1])
    c.px(32, 18, kur[1])

    # Short upper king-posts / brackets supporting the tiled roof above the lintel (y=14..16)
    for bx in (16, 25, 38, 46):
        c.rect(bx, 14, bx + 1, 16, dwd[1])
        c.px(bx, 15, red[2])

    # --- 5) Grand 3/4 Curved Dark-Grey Ibushi-Kawara Clay Tile Roof (x=9..54, y=2..15) ---
    # Deep shadow soffit under roof eaves (y=15)
    c.hline(10, 53, 15, kaw[0])

    # Pitched 3/4 front clay-tile slope with alternating convex marugawara & concave hiragawara rows (y=6..14)
    for y in range(6, 15):
        t = (y - 6) / 8.0
        flare = int(round(t * 3.5))  # graceful Japanese eave curve flaring outward at bottom
        lx = 12 - flare
        rx = 51 + flare
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                # Curved gable bargeboard trim (hafu)
                c.px(x, y, kaw[0])
                continue
            if x == lx + 1 or x == rx - 1:
                c.px(x, y, ibu[5] if x == lx + 1 else ibu[2])
                continue

            rib = ((x - 12) % 3 == 0)
            lit_half = (x < 33)
            if y == 14:
                # Crisp round nokimaru-gawara eaves-end medallions with pale tomoe glint!
                c.px(x, y, ibu[7] if rib else kaw[1])
            elif y == 13:
                c.px(x, y, ibu[5] if rib else kaw[2])
            else:
                if rib:
                    c.px(x, y, (ibu[6] if y < 10 else ibu[5]) if lit_half else ibu[4])
                else:
                    # Subtle horizontal tile overlap joints every 3px
                    if y in (8, 11):
                        c.px(x, y, kaw[1])
                    else:
                        c.px(x, y, kaw[3] if lit_half else kaw[2])

    # Elevated Layered Main Ridge Beam (O-mune, x=12..51, y=3..5) & Sculpted Onigawara End Finials!
    c.rect(12, 3, 51, 5, kaw[0])
    c.hline(13, 50, 3, ibu[6])        # crisp silver-white top ridge highlight
    c.hline(13, 50, 4, ibu[3])
    for rx in range(14, 50, 2):
        c.px(rx, 4, ibu[5])           # stacked noshigawara ridge courses
    c.hline(13, 50, 5, kaw[1])

    # Twin sculpted Onigawara demon/cloud ridge-end tiles rising at left (x=11..13) & right (x=50..52, y=1..5)
    for side, ox in (("L", 11), ("R", 50)):
        c.rect(ox, 2, ox + 2, 5, kaw[1])
        c.px(ox + 1, 1, ibu[6] if side == "L" else ibu[4])
        c.px(ox, 2, ibu[7] if side == "L" else ibu[5])
        c.px(ox + 1, 3, ibu[5])
        c.px(ox + 1, 4, cha[6])       # small gilded crest boss

    return c


# ---------------------------------------------------------------------------
# 4. se-w03-pav-stne (2x2 = 32x32, Class A)
# 정원 다실 입구 묶은 검은 돌(세키모리이시)
# Smooth river stone cross-tied with black fern twine marking a private garden path.
# ---------------------------------------------------------------------------
def make_pav_stne() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    kin = R["kinari"]
    mos = R["moss"]
    fol = R["foliage"]
    kur = R["kuro"]
    ink = R["ink"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # --- 1) Organic Multi-Lobed Roji Moss Bed & Edge Pebbles (x=2..29, y=11..30) ---
    paint_clustered_puff(
        c,
        [
            (9.0, 22.0, 6.5, 5.2),
            (22.5, 22.5, 6.5, 5.0),
            (15.5, 24.5, 8.5, 4.8),
            (7.0, 17.5, 4.2, 3.2),
            (24.5, 17.0, 4.0, 3.0),
        ],
        [mos[0], mos[1], mos[2], mos[4], fol[5]],
    )
    # Tiny fallen sakura petal resting on the moss bed for Edo tea-garden poetry
    c.px(6, 23, pnk[5])
    c.px(7, 23, pnk[3])

    # --- 2) Broad Flat Chiseled Pale-Granite Tobi-ishi Stepping Stone Base (x=5..26, y=13..27) ---
    # Ambient contact shadow around base of stepping stone in moss
    c.ellipse(15.5, 22.0, 10.8, 5.8, asp[0])
    # Front 3/4 vertical chiseled granite thickness (y=20..26)
    c.ellipse(15.5, 21.2, 10.2, 5.3, stn[1])
    c.ellipse(15.5, 20.5, 9.8, 4.9, stn[2])
    # Broad flat walkable pale-granite top plane (y=13..23)
    c.ellipse(15.5, 18.4, 9.6, 4.8, stn[4])
    c.ellipse(15.2, 18.0, 8.6, 4.1, stn[5])
    c.ellipse(14.0, 17.0, 5.8, 2.5, kin[4])
    # Crisp granite mineral speckles & sunlit front-left rim bevel
    for sx, sy, scol in ((9, 18, stn[6]), (11, 16, stn[6]), (20, 19, stn[3]), (22, 18, stn[3]), (13, 21, stn[3])):
        c.px(sx, sy, scol)

    # --- 3) Plump Smooth River Cobble (Sekimori-ishi) Centered on the Stepping Stone (x=9..22, y=6..20) ---
    # Drop shadow cast by the round barrier stone onto the pale granite slab (bottom-right)
    c.ellipse(16.5, 18.8, 6.2, 2.5, stn[2])
    c.ellipse(16.2, 18.5, 5.4, 2.0, stn[1])

    # Plump 3D rounded smooth river stone body (warm slate-grey dome)
    rx, ry = 6.2, 5.8
    cx_s, cy_s = 15.5, 13.2
    for y in range(7, 20):
        for x in range(9, 23):
            dx = (x - cx_s) / rx
            dy = (y - cy_s) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.80:
                    col = pav[1] if (dx + dy > 0.1) else pav[2]
                else:
                    # Smooth spherical river-stone shading with top-left daylight
                    light = 0.45 - 0.50 * dx - 0.58 * dy
                    if light > 0.52:
                        col = stn[6]
                    elif light > 0.28:
                        col = pav[5]
                    elif light > 0.04:
                        col = pav[4]
                    elif light > -0.22:
                        col = pav[3]
                    else:
                        col = pav[2]
                c.px(x, y, col)

    # --- 4) Crisp Black Shuro-nawa Palm/Fern Twine Cross-Binding & Top Square Knot ---
    # Horizontal-girth black twine belt wrapping smoothly around the stone's equator (y=13..15)
    for x in range(10, 22):
        # Curve downward slightly in front for 3/4 perspective!
        arch = 1 if 12 <= x <= 19 else 0
        yb = 13 + arch
        if c.get_a(x, yb) > 0:
            c.px(x, yb, kur[0])
            c.px(x, yb + 1, kur[1] if x < 16 else ink[0])

    # Front-to-back vertical black twine belt wrapping over the crown (x=15..16, y=8..19)
    for y in range(8, 19):
        if c.get_a(15, y) > 0:
            c.px(15, y, kur[1] if y < 14 else kur[0])
        if c.get_a(16, y) > 0:
            c.px(16, y, kur[0])

    # Traditional neat square cross-knot & two short trimmed black fern-twine ears at crown (y=5..10)
    c.rect(14, 8, 17, 10, kur[0])
    c.px(14, 8, kur[2])               # top-left twine fiber sheen on knot
    c.px(15, 9, kur[2])
    c.px(16, 8, ink[1])
    # Left & right stiff trimmed shuro-nawa knot ears flaring upward (y=5..7)
    c.px(13, 7, kur[1])
    c.px(12, 6, kur[0])
    c.px(13, 6, kur[2])
    c.px(18, 7, kur[0])
    c.px(19, 6, kur[0])
    c.px(18, 6, kur[1])

    return c


# ---------------------------------------------------------------------------
# 5. se-w03-pav-iris (3x2 = 48x32, Class B)
# 연못가 보라·흰색 꽃창포(하나쇼부) 군락
# Lush lakeside cluster of tall green sword-leaves topped with purple and white iris blooms.
# ---------------------------------------------------------------------------
def make_pav_iris() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    tel = R["teal"]
    gls = R["glass"]
    stn = R["stone"]
    nav = R["navy"]
    blu = R["blue"]
    pnk = R["pink"]
    whi = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    org = R["orange"]

    # --- 1) Waterside Pond Rim, Clear Rippled Shallows & Mossy Bank Stones (y=21..30) ---
    # Shallow pond water pool gleaming around the iris roots (x=3..44, y=23..30)
    c.ellipse(23.5, 26.5, 20.5, 4.0, tel[0])
    c.ellipse(23.5, 26.2, 19.2, 3.3, gls[2])
    c.hline(8, 22, 28, gls[4])        # calm water ripple glint left
    c.hline(28, 39, 27, gls[4])       # calm water ripple glint right
    c.hline(13, 18, 29, gls[5])

    # Wet mossy shoreline stones anchoring the iris rhizomes
    for cx_r, cy_r, rx_r, ry_r in ((8.5, 25.5, 4.2, 2.2), (39.0, 25.5, 4.5, 2.2), (23.0, 27.0, 5.0, 2.0)):
        c.ellipse(cx_r, cy_r, rx_r, ry_r, stn[1])
        c.ellipse(cx_r, cy_r - 0.5, rx_r - 0.7, ry_r - 0.5, stn[3])
        c.hline(int(cx_r - 2), int(cx_r + 1), int(cy_r - 1), mos[3])

    # --- 2) Organic Irregular Multi-Lobed Basal Foliage Puffs (Lush Clumped Sheaves) ---
    # Back-layer deep emerald foliage cluster puffs
    paint_clustered_puff(
        c,
        [
            (13.0, 19.5, 6.2, 5.5),
            (23.5, 17.5, 7.5, 6.5),
            (34.5, 19.5, 6.2, 5.5),
            (18.0, 22.5, 6.0, 4.2),
            (29.5, 22.5, 6.0, 4.2),
        ],
        [fol[0], fol[1], fol[2], fol[3], fol[4]],
    )
    # Front-layer sunlit multi-lobed leaf tufts
    paint_clustered_puff(
        c,
        [
            (10.5, 22.0, 4.8, 3.6),
            (19.5, 21.0, 5.2, 4.2),
            (28.0, 21.5, 5.0, 4.0),
            (36.5, 22.2, 4.5, 3.5),
        ],
        [fol[1], fol[2], grn[2], grn[3], grn[4]],
    )

    # --- 3) Sweeping Arching Sword-Leaf Ribbons (Broad 2-3px Clustered Blades, Zero Spiky Noise) ---
    def draw_sword_blade(x_base: int, y_base: int, x_tip: int, y_tip: int, bend_x: float, lit: bool) -> None:
        steps = max(abs(x_tip - x_base), abs(y_tip - y_base), 1) + 4
        c_hi = grn[4] if lit else fol[4]
        c_mid = grn[3] if lit else fol[3]
        c_sh = fol[1] if lit else fol[0]
        for i in range(steps + 1):
            t = i / steps
            # Quadratic Bezier curve for graceful arching iris sword-leaf
            xm = 0.5 * (x_base + x_tip) + bend_x
            ym = 0.5 * (y_base + y_tip) - 2.0
            bx = int(round((1 - t) ** 2 * x_base + 2 * (1 - t) * t * xm + t ** 2 * x_tip))
            by = int(round((1 - t) ** 2 * y_base + 2 * (1 - t) * t * ym + t ** 2 * y_tip))
            if t < 0.78:
                c.px(bx - 1, by, c_hi)
                c.px(bx, by, c_mid)
                c.px(bx + 1, by, c_sh)
            else:
                c.px(bx, by, c_hi if t < 0.92 else c_mid)

    blades = [
        # Left clump arching outward & upward
        (11, 24, 5, 11, -2.0, True),
        (13, 23, 9, 7, -1.0, True),
        (15, 23, 15, 6, -0.5, True),
        (17, 23, 19, 9, 1.0, False),
        # Center tall clump
        (21, 23, 18, 5, -1.0, True),
        (23, 23, 24, 4, 0.0, True),
        (25, 23, 28, 6, 1.2, False),
        (27, 24, 31, 9, 1.5, False),
        # Right clump arching outward
        (32, 24, 30, 8, -1.0, True),
        (34, 24, 37, 7, 1.2, True),
        (36, 24, 42, 11, 2.2, False),
        (38, 25, 44, 15, 2.0, False),
    ]
    for xb, yb, xt, yt, bnd, lit in blades:
        draw_sword_blade(xb, yb, xt, yt, bnd, lit)

    # --- 4) Sculpted Multi-Petal Royal Purple & Pure White Hanashobu Iris Blooms ---
    def draw_iris_bloom(cx: int, cy: int, kind: str) -> None:
        """Draw a rich 3-4px-lobed Japanese Hanashobu iris flower with drooping falls & golden signal."""
        # Short flower stem below calyx
        c.vline(cx, cy + 2, cy + 5, grn[3])
        c.px(cx, cy + 2, grn[4])

        if kind == "purple":
            # Deep royal Edo murasaki-indigo petals with violet-rose sheen & golden throat
            # Three broad drooping outer 'fall' petals (left, right, front-down)
            c.rect(cx - 3, cy, cx - 1, cy + 1, nav[3])
            c.px(cx - 3, cy - 1, nav[4])
            c.px(cx - 2, cy + 2, nav[1])

            c.rect(cx + 1, cy, cx + 3, cy + 1, nav[2])
            c.px(cx + 2, cy - 1, nav[3])
            c.px(cx + 2, cy + 2, nav[0])

            c.rect(cx - 1, cy + 1, cx + 1, cy + 2, nav[2])
            c.px(cx, cy + 3, nav[1])

            # Upright inner 'standard' petals catching top-left light
            c.rect(cx - 1, cy - 2, cx + 1, cy, nav[4])
            c.px(cx - 1, cy - 2, nav[5])
            c.px(cx, cy - 3, pnk[3])  # delicate violet-magenta iris crest tip

            # Signature golden-yellow nectar signal streak in center of falls!
            c.px(cx, cy, yel[5])
            c.px(cx - 1, cy, org[4])
        elif kind == "violet":
            # Soft orchid-lavender Hanashobu variety
            c.rect(cx - 2, cy, cx + 2, cy + 1, pnk[2])
            c.px(cx - 3, cy, pnk[3])
            c.px(cx + 3, cy, nav[2])
            c.rect(cx - 1, cy - 2, cx + 1, cy - 1, pnk[4])
            c.px(cx, cy - 2, pnk[5])
            c.px(cx, cy + 2, pnk[1])
            c.px(cx, cy, yel[5])
        else:
            # Pure snowy-white Hanashobu variety with cool-lavender shadow & yellow signal
            c.rect(cx - 3, cy, cx - 1, cy + 1, whi[5])
            c.px(cx - 3, cy, whi[6])
            c.px(cx - 2, cy + 2, cwh[3])

            c.rect(cx + 1, cy, cx + 3, cy + 1, cwh[4])
            c.px(cx + 2, cy + 2, cwh[2])

            c.rect(cx - 1, cy - 2, cx + 1, cy + 1, whi[6])
            c.px(cx, cy + 2, cwh[3])
            c.px(cx, cy, yel[5])
            c.px(cx + 1, cy, yel[3])

    # Organic asymmetrical bouquet rhythm across the 3 clumps (7 blooms + 2 unopened buds)
    blooms = [
        (8, 10, "purple"),
        (14, 6, "white"),
        (19, 12, "violet"),
        (24, 5, "purple"),
        (30, 9, "white"),
        (36, 7, "purple"),
        (41, 13, "violet"),
    ]
    for bx, by, bkind in blooms:
        draw_iris_bloom(bx, by, bkind)

    # Two slender pointed purple/white iris buds poised to open
    c.vline(11, 13, 15, nav[4])
    c.px(11, 12, pnk[4])
    c.vline(27, 13, 15, whi[6])
    c.px(27, 15, grn[4])

    return c


# ---------------------------------------------------------------------------
# 6. se-w03-pav-sign (2x3 = 32x48, Class A)
# 산길 찻집 안내 나무 팻말·등롱 기둥
# Weathered wayside timber post pointing toward the mountain pass teahouse with paper lamp.
# ---------------------------------------------------------------------------
def make_pav_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kin = R["kinari"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    kur = R["kuro"]
    ink = R["ink"]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # --- 1) Mountain Trail Ground Shadow, Mossy Rocks & Milestone Stone (y=36..46) ---
    c.ellipse(15.0, 44.0, 11.5, 2.8, asp[0])

    # Organic mountain fern & moss cluster around base of signpost
    paint_clustered_puff(
        c,
        [(8.5, 41.5, 4.2, 3.0), (19.5, 42.0, 4.5, 2.8), (13.5, 43.2, 5.0, 2.2)],
        [mos[0], mos[1], mos[2], mos[4], fol[5]],
    )

    # Weathered wayside mountain rocks & small carved stone Jizo/milestone marker at base (x=5..11, y=38..45)
    c.ellipse(8.5, 42.5, 3.5, 2.5, stn[1])
    c.ellipse(8.2, 41.8, 2.8, 2.0, stn[4])
    c.px(7, 41, stn[5])
    # Right bracing boulder (x=16..22, y=40..45)
    c.ellipse(18.8, 43.0, 3.2, 2.0, flg[1])
    c.ellipse(18.5, 42.4, 2.5, 1.5, stn[3])
    c.px(18, 42, mos[3])

    # --- 2) Heavy Squared Weathered Cedar Wayside Post (x=12..16, y=6..44) ---
    c.rect(12, 6, 16, 44, dwd[1])
    c.vline(12, 7, 43, ced[5])        # sunlit left timber edge
    c.vline(13, 7, 43, ced[4])
    c.vline(14, 7, 43, wod[4])
    c.vline(15, 7, 43, wod[3])
    c.vline(16, 7, 43, dwd[1])
    # Woodgrain checks & mossy weathering near lower trunk
    for gy in (14, 23, 31, 37):
        c.px(14, gy, wod[2])
    c.px(12, 41, mos[3])
    c.px(13, 42, mos[2])
    # Warm amber lantern light reflected onto right face of cedar post (y=17..28)
    c.vline(16, 18, 27, cha[5])
    c.vline(15, 19, 25, cha[6])

    # Carved vertical road-distance inscriptions directly on front of lower post (y=26..36)
    for ky in (27, 29, 31, 33, 35):
        c.px(13, ky, ink[0])
        if ky % 4 == 3:
            c.px(14, ky, ink[1])

    # Small pitched wooden weather-roof cap (kasagi) atop the main post (x=10..18, y=3..7)
    c.hline(13, 15, 3, dwd[2])
    c.hline(12, 16, 4, ced[5])
    c.hline(11, 17, 5, wod[4])
    c.hline(10, 18, 6, dwd[1])
    c.px(11, 5, ced[6])

    # --- 3) Pointing Wooden Mountain-Teahouse Signboard on Left (x=2..14, y=12..19) ---
    # Arrow-shaped weathered plank pointing left along the mountain pass!
    for y in range(12, 20):
        dy = abs(y - 15.5)
        tip_x = 2 + int(dy * 1.1)
        for x in range(tip_x, 15):
            if y == 12:
                c.px(x, y, ced[6])    # sunlit 3/4 top edge of plank
            elif y == 19 or x == tip_x:
                c.px(x, y, dwd[1])
            else:
                c.px(x, y, kin[4] if x < 11 else kin[3])

    # Wooden tenon peg & iron strap fastening sign to post (x=13..14, y=14..17)
    c.rect(13, 14, 14, 17, kur[1])
    c.px(13, 15, cha[6])

    # Sumi-ink teahouse kanji & red dango/teacup icon painted on signboard (x=5..11, y=14..17)
    # Red teacup / dango dot emblem near arrow tip
    c.rect(5, 15, 6, 16, red[3])
    c.px(5, 14, aka[5])
    # Crisp sumi-ink characters ("茶屋")
    for ix, iy in ((8, 14), (9, 14), (8, 15), (9, 16), (8, 17), (11, 14), (11, 16), (11, 17)):
        c.px(ix, iy, ink[0])

    # --- 4) Projecting Right Timber Cross-Arm, Brace & Glowing Paper Lantern (x=16..29, y=9..30) ---
    # Horizontal timber arm (x=16..27, y=9..11) + diagonal knee brace (x=16..21, y=12..16)
    c.rect(16, 9, 27, 11, dwd[1])
    c.hline(16, 26, 9, ced[5])
    c.hline(16, 26, 10, wod[4])
    c.line(17, 16, 21, 12, wod[3])
    c.line(17, 17, 22, 12, dwd[1])

    # Wrought-iron lantern hook & chain at x=24, y=12..14
    c.vline(24, 12, 14, kur[1])
    c.px(23, 13, kur[3])

    # Hanging Wooden-Hooded Wayside Paper Lantern (Chochin / Tsuri-Andon, x=19..29, y=14..30)
    # Small pitched dark-lacquer rain hood over the paper lamp (x=18..30, y=14..17)
    c.hline(22, 26, 14, kur[3])
    c.hline(20, 28, 15, kur[2])
    c.hline(18, 30, 16, kur[1])
    c.hline(19, 29, 17, kur[0])
    c.px(20, 15, kur[5])              # top-left lacquer glint

    # Plump warm glowing oiled-paper chochin lantern body (x=20..28, y=18..28)
    for y in range(18, 29):
        w_off = 0 if 20 <= y <= 26 else 1
        x0, x1 = 20 + w_off, 28 - w_off
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, org[2])
            else:
                # Warm radiant inner candle core around (24, 23)
                dist = abs(x - 24) + abs(y - 23)
                if y % 3 == 0:
                    # Fine bamboo ribs encircling the paper chochin
                    c.px(x, y, org[3] if dist <= 3 else cha[4])
                elif dist <= 1:
                    c.px(x, y, yel[5])
                elif dist <= 3:
                    c.px(x, y, org[5])
                else:
                    c.px(x, y, aka[6] if x < 25 else org[4])

    # Bold vermilion/ink teahouse crest ("茶") painted on glowing lantern front
    c.px(23, 21, red[2])
    c.px(25, 21, red[2])
    c.hline(23, 25, 22, ink[0])
    c.vline(24, 22, 25, ink[0])
    c.px(23, 24, red[2])

    # Bottom black-lacquer lantern ring & swaying crimson silk tassel (y=29..32)
    c.hline(21, 27, 29, kur[1])
    c.hline(22, 26, 30, kur[0])
    c.px(24, 31, red[3])
    c.px(24, 32, red[4])

    return c


# ---------------------------------------------------------------------------
# 7. se-w03-pav-seat (3x1 = 48x16, Class A)
# 고개 쉼터 통나무 긴 의자·차 쟁반
# Sturdy split-log mountain rest bench holding a clay teapot and two straw hats.
# ---------------------------------------------------------------------------
def make_pav_seat() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    mapl = R["maple"]
    brk = R["brick"]
    tel = R["teal"]
    mid = R["midori"]
    nav = R["navy"]
    kur = R["kuro"]
    mos = R["moss"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow & Stump Supports (y=11..15) ---
    c.rect(3, 14, 44, 15, asp[0])
    c.hline(5, 42, 13, asp[0])

    # Three notched round log-stump legs (left x=6..10, center x=22..25, right x=37..41, y=10..14)
    for lx0, lx1 in ((6, 10), (22, 25), (37, 41)):
        c.rect(lx0, 10, lx1, 14, dwd[0])
        c.vline(lx0 + 1, 11, 13, wod[3])
        c.vline(lx0 + 2, 11, 13, wod[2])
        if lx1 - lx0 >= 4:
            c.vline(lx0 + 3, 11, 13, dwd[2])
    # Tiny trail moss tufts hugging outer stump feet
    c.px(5, 14, mos[3])
    c.px(6, 14, mos[2])
    c.px(42, 14, mos[2])

    # --- 2) Heavy Split-Log Mountain Bench Plank (3/4 Top + Bark Front Plane, x=2..45, y=4..11) ---
    # Outline & rough dark-bark rounded front face (y=9..11)
    c.rect(2, 5, 45, 11, dwd[1])
    c.px(2, 5, None)
    c.px(45, 5, None)
    c.px(2, 11, None)
    c.px(45, 11, None)

    # Planed warm golden-cedar heartwood 3/4 top seat plane (x=4..43, y=5..8)
    c.rect(4, 5, 43, 8, flw[4])
    c.hline(4, 41, 5, ced[6])         # sunlit top-left split-log bevel
    # Natural horizontal wood-grain streaks across the planed seat
    for gx in range(6, 42):
        if (gx * 3) % 7 == 0:
            c.px(gx, 6, ced[5])
            c.px(gx + 1, 7, flw[3])
        elif (gx + 2) % 9 == 0:
            c.px(gx, 8, flw[5])

    # Rough dark cedar-bark front edge (y=9..10) + half-round growth-ring end-grain on left/right ends
    for x in range(4, 44):
        c.px(x, 9, wod[3] if (x % 4 != 0) else wod[4])
        c.px(x, 10, dwd[2] if (x % 3 != 0) else dwd[1])
    # Visible semi-circular log end-grain at left (x=2..4, y=6..10) & right (x=43..45)
    c.rect(3, 6, 4, 9, cha[6])
    c.px(3, 7, cha[4])
    c.rect(43, 6, 44, 9, cha[4])
    c.px(44, 7, wod[2])

    # --- 3) Folded Crimson Mosen Seat Cloth on Left End (x=5..12, y=5..10) ---
    c.rect(5, 5, 12, 8, red[3])
    c.hline(5, 11, 5, red[4])
    c.rect(5, 9, 12, 10, red[2])
    c.hline(6, 11, 10, mapl[2])
    c.px(8, 9, cha[6])

    # --- 4) Dark Wooden Tea Tray, Glazed Clay Teapot (Kyusu) & Twin Cups (x=15..27, y=1..8) ---
    # Low rimmed cedar tea tray (x=15..26, y=4..8)
    c.rect(15, 4, 26, 8, kur[0])
    c.rect(16, 5, 25, 7, dwd[3])
    c.hline(16, 25, 4, wod[4])

    # Plump terracotta-brown clay kyusu teapot on left of tray (x=16..20, y=1..6)
    c.rect(17, 3, 20, 6, brk[2])
    c.rect(17, 3, 19, 5, brk[4])
    c.px(18, 2, cha[6])               # lid knob
    c.hline(17, 19, 2, brk[3])        # teapot lid
    c.px(16, 4, dwd[1])               # side wooden kyusu handle jutting left
    c.px(15, 4, cha[5])
    c.px(21, 4, brk[4])               # short spout jutting right

    # Two celadon-green ceramic yunomi teacups on right of tray (x=22..25, y=4..6)
    for cx_t in (22, 24):
        c.rect(cx_t, 4, cx_t + 1, 6, tel[2])
        c.px(cx_t, 4, mid[6])         # sunlit rim & hot green tea glint
        c.px(cx_t + 1, 4, tel[4])

    # --- 5) Two Overlapping Woven Straw Traveler Hats (Sugegasa) Resting on Right (x=29..43, y=1..8) ---
    def draw_straw_hat(cx: int, cy_peak: int, tie_col: tuple[int, int, int, int]) -> None:
        # Conical woven sedge hat seen in 3/4 view (5px tall cone)
        rows = [
            (0, 0, yel[5], cha[6]),
            (1, 2, yel[4], cha[6]),
            (2, 3, yel[4], cha[5]),
            (3, 4, cha[6], cha[4]),
            (4, 4, cha[4], wod[3]),
        ]
        for dy, hw, col_l, col_r in rows:
            y = cy_peak + dy
            for dx in range(-hw, hw + 1):
                x = cx + dx
                if dy == 4 and abs(dx) == hw:
                    continue
                if dx < 0:
                    col = yel[5] if (dx == -hw + 1 and dy < 3) else col_l
                elif dx == 0:
                    col = tie_col if dy == 0 else col_l
                else:
                    col = col_r if (dx + dy) % 2 == 0 else cha[3]
                c.px(x, y, col)
        # Chin-cord ribbon peeking beneath hat brim
        c.px(cx - 1, cy_peak + 4, tie_col)
        c.px(cx, cy_peak + 4, tie_col)

    # Rear-left straw hat with indigo cord, overlapping front-right straw hat with crimson cord
    draw_straw_hat(33, 2, nav[3])
    draw_straw_hat(38, 3, red[3])

    return c


# ---------------------------------------------------------------------------
# 8. se-w03-pav-bask (2x2 = 32x32, Class A)
# 산나물·송이버섯 가득 담긴 대나무 등짐 바구니
# Woven bamboo mountain-forager's back basket heaped with fresh matsutake mushrooms and greens.
# ---------------------------------------------------------------------------
def make_pav_bask() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    yel = R["yellow"]
    ert = R["earth"]
    stw = R["straw"]
    crm = R["cream"]
    whi = R["white"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    org = R["orange"]
    red = R["red"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadow, Mossy Forest Patch & Extra Foraged Mushroom Beside Base ---
    c.ellipse(16.0, 28.0, 10.5, 2.8, asp[0])
    paint_clustered_puff(
        c,
        [(7.0, 26.5, 3.5, 2.0), (24.5, 27.0, 3.0, 1.8)],
        [mos[0], mos[1], mos[2], mos[3], fol[4]],
    )

    # One freshly picked Matsutake mushroom resting on the moss at front-left (x=4..9, y=24..28)
    # Thick pale-cream stem lying diagonally right + rich chestnut-brown cap on left
    c.rect(6, 26, 9, 27, crm[5])
    c.px(7, 26, whi[6])
    c.rect(4, 24, 6, 27, wod[2])
    c.rect(4, 24, 5, 26, cha[4])
    c.px(4, 24, cha[6])

    # --- 2) Braided Hemp/Straw Backpack Shoulder Straps (Seoi-himo, x=6..10 & x=24..26, y=13..27) ---
    # Left looped braided shoulder strap resting cleanly against basket side
    strap_l = [
        (9, 13), (8, 14), (7, 15), (6, 16), (6, 17), (6, 18), (6, 19),
        (6, 20), (7, 21), (7, 22), (8, 23), (9, 24), (10, 25),
    ]
    for idx_s, (sx, sy) in enumerate(strap_l):
        c.px(sx, sy, yel[4] if idx_s % 2 == 0 else cha[5])
        c.px(sx + 1, sy, dwd[2])
    # Right shoulder strap peek (x=24..26, y=14..24)
    for sy in range(14, 24):
        sx = 25 if 16 <= sy <= 21 else 24
        c.px(sx, sy, cha[4] if sy % 2 == 0 else ert[1])
        c.px(sx + 1, sy, dwd[1])

    # --- 3) Tall Flared Woven Bamboo Back-Basket Body (Seoi-kago, x=9..24, y=10..28) ---
    for y in range(11, 29):
        # Slight upward flare typical of Japanese mountain seoi-kago
        t = (y - 11) / 17.0
        inset = 1 if t > 0.72 else 0
        x0 = 9 + inset
        x1 = 24 - inset
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28:
                c.px(x, y, dwd[1] if x == x1 or y == 28 else wod[2])
                continue

            # Vertical structural bamboo ribs at x=12, 17, 21
            if x in (12, 17, 21):
                col = cha[6] if x == 12 else (cha[5] if x == 17 else cha[3])
                if y % 4 == 0:
                    col = wod[3]
                c.px(x, y, col)
                continue

            # Crisp basketry herringbone / cross-weave pattern with top-left cylindrical lighting
            weave = ((x + y) % 2 == 0)
            if x < 14:
                col = yel[4] if weave else cha[6]
            elif x < 19:
                col = cha[6] if weave else cha[4]
            else:
                col = cha[4] if weave else wod[3]

            # Horizontal braided reinforcing hoop mid-basket (y=19..20)
            if y == 19:
                col = yel[4] if x < 17 else cha[5]
            elif y == 20:
                col = wod[3] if x < 17 else dwd[2]

            c.px(x, y, col)

    # Thick braided bamboo mouth rim of the basket in 3/4 perspective (x=8..25, y=9..13)
    c.ellipse(16.5, 10.5, 8.5, 3.0, dwd[1])
    c.ellipse(16.5, 10.2, 7.8, 2.4, cha[5])

    # --- 4) Overflowing Organic Multi-Lobed Sansai Greens & Prized Matsutake Mushrooms (y=2..12) ---
    # Lush clustered puffs of wild mountain sansai herbs, warabi fiddleheads & bamboo leaves
    paint_clustered_puff(
        c,
        [
            (11.5, 8.5, 3.8, 3.2),
            (16.5, 7.0, 4.5, 3.5),
            (21.8, 8.8, 3.8, 3.0),
            (14.0, 10.2, 3.5, 2.4),
            (19.5, 10.2, 3.5, 2.4),
        ],
        [fol[0], fol[1], fol[3], grn[4], grn[5]],
    )

    # Curled emerald fiddlehead fern shoots (zenmai/warabi) rising playfully at left & right
    for fx, fy, fcol in ((9, 6, grn[4]), (8, 5, grn[5]), (9, 4, grn[4]), (23, 6, grn[3]), (24, 5, grn[4])):
        c.px(fx, fy, fcol)

    # Three plump prized Matsutake mushrooms nestled in the greens (chestnut caps + cream stems)!
    def draw_matsutake(mx: int, my: int, tilt: int) -> None:
        # Thick white-cream stem
        c.rect(mx, my + 2, mx + 2, my + 4, crm[5])
        c.vline(mx, my + 2, my + 4, whi[6])
        c.px(mx + 2, my + 3, stw[3])
        # Domed dark chestnut-brown fibrous cap
        cx_cap = mx + 1 + tilt
        c.rect(cx_cap - 2, my, cx_cap + 2, my + 2, dwd[1])
        c.rect(cx_cap - 2, my, cx_cap + 1, my + 1, wod[3])
        c.hline(cx_cap - 1, cx_cap + 1, my - 1, wod[4])
        c.px(cx_cap - 1, my, cha[5])   # sunlit chestnut sheen

    draw_matsutake(12, 5, 0)           # tall left-center matsutake
    draw_matsutake(17, 4, 0)           # hero center-top matsutake
    draw_matsutake(19, 7, 1)           # lower-right nestled matsutake

    # Bright wild mountain persimmon / red autumn berry cluster accent on front-left rim (x=10..12, y=9..11)
    c.rect(10, 9, 11, 10, org[4])
    c.px(10, 9, org[5])
    c.px(12, 10, red[3])

    # Re-establish front lip of braided bamboo basket rim overlapping lower greens (y=12..13)
    for x in range(9, 25):
        ry = 13 if 12 <= x <= 21 else 12
        c.px(x, ry, yel[4] if (x < 17 and x % 2 == 0) else cha[5])
        c.px(x, ry + 1, wod[2] if x < 18 else dwd[1])

    return c


# ---------------------------------------------------------------------------
# 9. se-w03-pav-fall (3x3 = 48x48, Class B)
# 바위 절벽 작은 정원 인공 폭포·이끼 수조
# Layered mossy grey garden boulders spilling a crisp white cascade into a clear pool.
# ---------------------------------------------------------------------------
def make_pav_fall() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]
    cwh = R["coolwhite"]
    mapl = R["maple"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Helper to sculpt a 3/4 faceted garden boulder with crisp top plane + craggy front cliff face
    def draw_boulder(cx: float, cy: float, rx: float, ry: float, lit_bias: int = 0) -> None:
        x0 = max(0, int(cx - rx - 1))
        x1 = min(c.w - 1, int(cx + rx + 1))
        y0 = max(0, int(cy - ry - 1))
        y1 = min(c.h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                # Slight angular craggy modulation so boulders read as chiseled rock, not rubber balls
                crag = 0.08 * math.sin(x * 0.9 + y * 0.5)
                d2 = dx * dx + dy * dy + crag
                if d2 <= 1.0:
                    if d2 > 0.80:
                        col = stn[0] if (dy > 0.2 or dx > 0.3) else stn[1]
                    elif dy < -0.22:
                        # 3/4 Flat sunlit upper boulder table
                        idx = min(6, max(2, 5 + lit_bias - (1 if dx > 0.25 else 0)))
                        col = stn[idx]
                    else:
                        # Vertical rock cliff face with strata cracks
                        if (x + y * 2) % 9 == 0 and dy > 0.1:
                            col = flg[1]
                        elif dx < -0.15:
                            col = stn[min(5, 3 + lit_bias)]
                        elif dx < 0.30:
                            col = flg[2]
                        else:
                            col = stn[1]
                    c.px(x, y, col)

    # --- 1) Ground Contact Shadow & Lower Rock-Rimmed Garden Pool Base (y=27..46) ---
    c.ellipse(23.5, 38.0, 21.0, 8.5, asp[0])

    # Upper Cliff Headwall Boulders (y=3..24)
    draw_boulder(14.5, 11.5, 9.5, 7.5, lit_bias=1)   # tall upper-left guardian rock (shugo-seki)
    draw_boulder(32.5, 12.0, 9.0, 7.2, lit_bias=0)   # upper-right companion cliff boulder
    draw_boulder(23.5, 9.0, 7.5, 5.5, lit_bias=0)    # upper water-spill saddle rock

    # Mid-tier Flanking Wing Boulders framing the waterfall chute (y=16..35)
    draw_boulder(9.5, 23.0, 7.5, 6.5, lit_bias=1)
    draw_boulder(37.5, 23.5, 7.5, 6.5, lit_bias=0)
    # Mid-cascade splash ledge boulder (mizu-wake-ishi) dividing upper & lower drop
    draw_boulder(23.5, 21.5, 6.5, 3.8, lit_bias=0)

    # --- 2) Clear Emerald-Teal Garden Basin Water Surface (x=8..39, y=28..42) ---
    c.ellipse(23.5, 35.5, 16.0, 6.8, stn[0])
    c.ellipse(23.5, 35.5, 14.8, 5.8, gls[1])
    c.ellipse(23.5, 35.8, 13.5, 5.0, tel[1])
    c.ellipse(23.0, 36.0, 11.0, 4.0, tel[2])
    # Subtle golden-orange koi / sunlit pebble glint beneath clear pool surface (x=31..33, y=36..37)
    c.hline(31, 32, 36, org[4])
    c.px(33, 36, whi[5])

    # --- 3) Crisp Two-Tier White & Cyan Foaming Cascade (x=18..29, y=7..35) ---
    # Upper dark feed-pool notch at top saddle (x=19..27, y=6..10)
    c.ellipse(23.2, 8.0, 4.2, 1.8, gls[1])
    c.ellipse(23.2, 8.0, 3.4, 1.2, tel[3])
    c.hline(21, 24, 8, gls[5])

    # Upper waterfall drop (x=19..27, y=9..20)
    for y in range(9, 21):
        for x in range(19, 28):
            if x in (19, 27):
                c.px(x, y, gls[2] if y % 2 == 0 else tel[2])
            elif x in (21, 24):
                c.px(x, y, whi[6] if (y + x) % 3 != 0 else gls[6])
            elif x == 22:
                c.px(x, y, cwh[5] if y % 2 == 0 else tel[4])
            else:
                c.px(x, y, gls[4] if (x + y) % 2 == 0 else tel[3])

    # Mid-ledge frothy splash pool & split twin cascade streams (y=20..34)
    c.ellipse(23.5, 20.5, 5.2, 1.6, gls[5])
    for sx in (20, 22, 23, 25, 26):
        c.px(sx, 20, whi[6])

    # Lower twin-stream cascade plunging around central wet dark rock nose (y=21..34)
    # Wet dark glistening stone divider at (x=23..24, y=22..27)
    c.rect(23, 22, 24, 27, stn[0])
    c.px(23, 23, stn[3])
    for y in range(21, 34):
        # Main left-center torrent (x=18..22)
        for x in range(18, 23):
            if x == 18:
                c.px(x, y, tel[2] if y % 2 == 0 else gls[3])
            elif x in (19, 21):
                c.px(x, y, whi[6] if (y + x) % 2 == 0 else gls[6])
            else:
                c.px(x, y, cwh[4] if y % 3 == 0 else gls[4])
        # Secondary right cascade ribbon (x=25..28)
        for x in range(25, 29):
            if x == 28:
                c.px(x, y, gls[2])
            elif x == 26:
                c.px(x, y, whi[6] if y % 2 == 1 else gls[5])
            else:
                c.px(x, y, tel[3] if (x + y) % 2 == 0 else gls[4])

    # Frothy white plunge-pool foam & concentric water ripples (y=32..39)
    c.ellipse(23.0, 33.8, 6.2, 2.0, gls[5])
    c.ellipse(23.0, 33.5, 4.8, 1.3, whi[6])
    for rx_p, ry_p, rcol in ((8.5, 2.8, gls[5]), (11.2, 3.6, gls[4])):
        for ang in range(0, 360, 12):
            rad = math.radians(ang)
            px = int(round(23.0 + rx_p * math.cos(rad)))
            py = int(round(34.5 + ry_p * math.sin(rad)))
            if 32 <= py <= 39 and (ang // 12) % 2 == 0:
                c.px(px, py, rcol)

    # --- 4) Front Low Curb Boulders Enclosing the Pool Rim (y=36..45) ---
    for bx, by, brx, bry in (
        (8.0, 36.5, 4.5, 3.5),
        (14.0, 41.5, 5.0, 3.0),
        (23.5, 42.8, 5.5, 2.8),
        (33.0, 41.5, 5.0, 3.0),
        (39.5, 36.5, 4.5, 3.5),
    ):
        draw_boulder(bx, by, brx, bry, lit_bias=1 if bx < 22 else 0)

    # --- 5) Organic Multi-Lobed Moss Cushions, Ferns & Overhanging Dwarf Maple/Shrub Puffs ---
    # Lush overhanging garden greenery puff on upper-left guardian boulder (x=5..16, y=3..11)
    paint_clustered_puff(
        c,
        [(9.5, 6.5, 4.2, 3.2), (13.5, 5.5, 3.6, 2.8), (7.5, 9.2, 3.2, 2.4)],
        [fol[0], fol[1], fol[3], grn[4], grn[5]],
    )
    # Vibrant crimson dwarf-maple (momiji) accent bough overhanging right cliff (x=31..41, y=5..12)
    paint_clustered_puff(
        c,
        [(34.5, 7.5, 3.8, 2.8), (38.0, 9.0, 3.5, 2.6), (32.5, 9.5, 2.8, 2.0)],
        [mapl[0], mapl[1], mapl[3], red[3], mapl[5]],
    )
    # Velvet moss cushions draped naturally over rock ledges & front pool curb
    paint_clustered_puff(
        c,
        [(7.5, 20.0, 3.5, 2.2), (11.5, 28.0, 3.5, 2.2)],
        [mos[0], mos[1], mos[2], mos[4], fol[5]],
    )
    paint_clustered_puff(
        c,
        [(38.5, 20.5, 3.4, 2.2), (36.5, 29.0, 3.2, 2.0)],
        [mos[0], mos[1], mos[2], mos[3], mos[4]],
    )
    paint_clustered_puff(
        c,
        [(17.5, 42.5, 3.2, 1.8), (29.5, 42.5, 3.2, 1.8)],
        [mos[0], mos[1], mos[2], mos[3], mos[4]],
    )

    return c


# ---------------------------------------------------------------------------
# 10. se-w03-pav-step (3x2 = 48x32, Class C, decal=True)
# 이끼 정원 곡선 화강암 디딤돌(토비이시)(바닥)
# Walkable organic mossy garden patch set with curved pale granite stepping stones.
# ---------------------------------------------------------------------------
def make_pav_step() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    mos = R["moss"]
    mid = R["midori"]
    lwn = R["lawn"]
    stn = R["stone"]
    kin = R["kinari"]
    crm = R["cream"]
    pnk = R["pink"]

    # --- 1) Walkable Calm-Contrast Multi-Lobed Velvet Moss Carpet (Transparent Outer Silhouette) ---
    # Base wide multi-lobed moss bed following a gentle S-curve across 48x32
    base_lobes = [
        (9.5, 20.0, 7.5, 6.2),
        (17.5, 17.0, 8.8, 7.2),
        (26.5, 15.0, 9.2, 7.5),
        (35.5, 12.5, 8.5, 6.8),
        (39.0, 16.5, 6.8, 5.5),
        (13.0, 23.0, 6.8, 4.8),
        (24.0, 21.5, 7.8, 5.2),
        (32.5, 19.5, 6.8, 4.8),
    ]
    paint_clustered_puff(
        c,
        base_lobes,
        [mos[1], mos[2], mid[3], mos[3], mos[4]],
        outline=True,
    )

    # Secondary inner velvet moss pillows for rich botanical softness without high-contrast noise
    inner_puffs = [
        [(10.0, 17.5, 4.2, 3.0), (14.0, 14.0, 4.0, 2.8)],
        [(23.5, 11.0, 4.8, 2.8), (28.5, 21.5, 4.5, 2.6)],
        [(37.0, 9.5, 4.0, 2.5), (40.5, 16.5, 3.5, 2.4)],
    ]
    for grp in inner_puffs:
        paint_clustered_puff(
            c,
            grp,
            [mos[2], mid[3], mos[3], mos[4], mid[5]],
            outline=False,
        )

    # Subtle fallen pink sakura/plum petals resting quietly on the moss carpet edges
    for px, py, pcol in ((12, 12, pnk[4]), (13, 12, pnk[5]), (29, 22, pnk[4]), (39, 18, pnk[5])):
        if c.get_a(px, py) > 0:
            c.px(px, py, pcol)

    # --- 2) Four S-Curved Chiseled Pale-Granite Tobi-ishi Stepping Stones ---
    def draw_stepping_stone(cx: float, cy: float, rx: float, ry: float) -> None:
        # Soft moss-cradle contact shadow 1px below stone
        c.ellipse(cx + 0.3, cy + 1.2, rx + 0.5, ry + 0.4, mos[1])
        # Chiseled 1-2px 3/4 lower-front granite rim (stone[2..3])
        c.ellipse(cx, cy + 0.8, rx, ry, stn[2])
        # Flat calm walkable pale-granite top table (stone[4..5] + kinari[3..4])
        c.ellipse(cx, cy, rx - 0.3, ry - 0.4, stn[4])
        c.ellipse(cx - 0.3, cy - 0.2, rx - 1.1, ry - 0.9, stn[5])
        c.ellipse(cx - 0.8, cy - 0.5, rx * 0.52, ry * 0.48, kin[4])

        # Delicate low-contrast granite mineral grain specks
        ix, iy = int(round(cx)), int(round(cy))
        c.px(ix - 2, iy, stn[4])
        c.px(ix + 2, iy + 1, stn[3])
        c.px(ix - 1, iy - 1, crm[5])

    # Graceful Japanese roji chidori-gake (plover-zig-zag curve) stepping stone cadence
    stones = [
        (9.5, 21.0, 5.2, 3.2),    # 1. Left entry stepping stone
        (19.0, 17.5, 5.6, 3.5),   # 2. Center-left stone
        (29.0, 15.5, 6.2, 3.8),   # 3. Broad fumiwake-ishi central stone
        (38.5, 12.5, 5.0, 3.1),   # 4. Right upper stone continuing path
    ]
    for scx, scy, srx, sry in stones:
        draw_stepping_stone(scx, scy, srx, sry)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w03-pav-tea", 4, 3, "Class A", make_pav_tea),
    ("se-w03-pav-well", 2, 2, "Class A", make_pav_well),
    ("se-w03-pav-gate", 4, 3, "Class A", make_pav_gate),
    ("se-w03-pav-stne", 2, 2, "Class A", make_pav_stne),
    ("se-w03-pav-iris", 3, 2, "Class B", make_pav_iris),
    ("se-w03-pav-sign", 2, 3, "Class A", make_pav_sign),
    ("se-w03-pav-seat", 3, 1, "Class A", make_pav_seat),
    ("se-w03-pav-bask", 2, 2, "Class A", make_pav_bask),
    ("se-w03-pav-fall", 3, 3, "Class B", make_pav_fall),
    ("se-w03-pav-step", 3, 2, "Class C (decal)", make_pav_step),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se03_shrine_temple_garden - Batch se03_b10 Edo Flower Garden, Tea Arbor & Trail Rest (4x QA + 1x)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
