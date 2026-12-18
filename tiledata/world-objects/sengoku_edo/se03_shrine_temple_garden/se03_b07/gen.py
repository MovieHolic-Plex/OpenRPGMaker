#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se03_b07.

World: sengoku_edo / Category: se03_shrine_temple_garden / Batch: se03_b07
Title: 광산·채석장·목탄 가마·벌목장 (10)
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
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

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

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b, a = self.buf[y, x]
            return (int(r), int(g), int(b), int(a))
        return (0, 0, 0, 0)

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

    def poly(self, pts: list[tuple[float, float]], col: tuple[int, int, int, int]) -> None:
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
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. se-w03-min-kiln (4x3 = 64x48, Class A)
# 연기 피어오르는 돔형 전통 숯가마(스미가마)
# Mud-and-stone domed Japanese charcoal kiln glowing dimly at its arched firing mouth.
# ---------------------------------------------------------------------------
def make_min_kiln() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    soi = R["soil"]
    ear = R["earth"]
    brk = R["brick"]
    cha = R["cha"]
    kur = R["kuro"]
    asp = R["asphalt"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    mos = R["moss"]
    rft = R["rooftile"]
    cwh = R["coolwhite"]
    whi = R["white"]
    stl = R["steel"]
    wod = R["wood"]
    ibu = R["ibushi"]

    # Ground contact shadow & compacted ash/earth firing apron
    c.ellipse(30.5, 37.0, 27.5, 8.2, asp[0])
    c.ellipse(28.0, 42.5, 16.0, 3.8, asp[1])
    c.ellipse(27.5, 42.0, 11.5, 2.5, pav[0])

    # --- 1) Rear Clay Smoke Chimney Flue (x=46..53, y=9..23) ---
    c.rect(47, 11, 52, 23, soi[0])
    c.rect(48, 12, 51, 22, soi[2])
    c.vline(48, 12, 21, ear[3])
    c.vline(49, 12, 21, soi[3])
    c.vline(51, 12, 21, soi[1])
    # Flue collar rim & dark soot mouth
    c.ellipse(49.5, 11.0, 3.2, 1.6, soi[1])
    c.hline(47, 51, 10, ear[3])
    c.hline(48, 51, 11, kur[0])
    c.hline(48, 50, 12, asp[1])

    # --- 2) 3/4 Turtle-Back Baked-Clay Dome & Dry-Stone Retaining Collar (x=5..54, y=8..39) ---
    cx_d, cy_d = 29.5, 25.5
    rx_d, ry_d = 24.5, 16.5
    for y in range(8, 40):
        for x in range(5, 55):
            dx = (x - cx_d) / rx_d
            # Slightly flatter bottom skirt, arched dome crown
            dy = (y - cy_d) / (17.5 if y < cy_d else 13.0)
            dist = dx * dx + dy * dy
            if dist > 1.0:
                continue

            # Outer 1px silhouette outline
            dx_o = (x - cx_d) / (rx_d - 1.1)
            dy_o = (y - cy_d) / ((17.5 if y < cy_d else 13.0) - 1.1)
            if dx_o * dx_o + dy_o * dy_o > 1.0:
                c.px(x, y, soi[0] if y < 27 else stn[0])
                continue

            # Lower stone masonry retaining wall band around front & sides
            stone_top_y = int(round(27.5 - 3.5 * (1.0 - min(1.0, abs(dx)))))
            if y >= stone_top_y:
                # Chiseled fieldstone masonry blocks
                row_idx = (y - stone_top_y) // 4
                joint_x = (x + (row_idx * 4)) % 7
                joint_y = (y - stone_top_y) % 4
                if joint_y == 0 or joint_x == 0:
                    scol = stn[0] if dx > 0.2 else stn[1]
                else:
                    lit = -dx * 0.65 - (y - stone_top_y) * 0.04
                    if lit > 0.22:
                        scol = stn[4] if joint_y == 1 else stn[3]
                    elif lit > -0.15:
                        scol = flg[3] if (x + y) % 3 != 0 else stn[2]
                    else:
                        scol = pav[1] if joint_y > 1 else flg[1]
                    # Occasional moss cushion in cool stone crevices on lower sides
                    if abs(dx) > 0.55 and joint_y == 1 and (x * 3 + y) % 11 == 0:
                        scol = mos[2] if dx > 0 else mos[3]
                c.px(x, y, scol)
            else:
                # Upper baked mud-and-clay turtle-back dome (3/4 top plane)
                # Top-left directional sun vector
                nx = dx
                ny = (y - 23.0) / 15.0
                illum = -0.62 * nx - 0.72 * ny
                # Heat/soot darkening near crown vent & chimney side
                soot = max(0.0, 1.0 - (((x - 45.0) / 11.0) ** 2 + ((y - 16.0) / 8.0) ** 2))
                val = illum - 0.35 * soot
                checker = ((x * 5 + y * 3) % 7 == 0)
                straw_fleck = ((x * 11 + y * 7) % 23 == 0)

                if val > 0.42:
                    mcol = cha[6] if straw_fleck else (ear[5] if not checker else cha[5])
                elif val > 0.18:
                    mcol = ear[4] if not checker else brk[5]
                elif val > -0.06:
                    mcol = ear[2] if not checker else soi[3]
                elif val > -0.28:
                    mcol = soi[2] if not checker else ear[1]
                else:
                    mcol = soi[1] if not checker else wod[1]
                c.px(x, y, mcol)

    # Crisp stone ledge cap highlight along stone-collar to mud-dome seam
    for x in range(8, 52):
        dx = (x - cx_d) / rx_d
        if abs(dx) < 0.90:
            sy = int(round(27.5 - 3.5 * (1.0 - min(1.0, abs(dx)))))
            c.px(x, sy, stn[5] if x < 28 else (stn[3] if x < 42 else flg[2]))

    # Authentic baked-clay thermal hairline cracks & clay vent bungs on dome top
    for lx0, ly0, lx1, ly1 in ((18, 14, 22, 18), (22, 18, 21, 21), (34, 13, 38, 17), (38, 17, 41, 18)):
        c.line(lx0, ly0, lx1, ly1, soi[1])
    # Top clay inspection plug (cx=28, cy=14)
    c.rect(27, 13, 30, 15, stn[2])
    c.hline(27, 29, 13, stn[4])

    # --- 3) Drifting Pale Blue-Grey Charcoal Smoke Plume from Flue (x=48..60, y=1..10) ---
    smoke_blobs = [
        (50, 9, 1.8, 1.2, rft[3]),
        (51, 7, 2.4, 1.6, rft[4]),
        (53, 5, 2.8, 1.8, rft[5]),
        (56, 3, 3.0, 1.7, cwh[4]),
        (58, 2, 2.0, 1.2, whi[5]),
    ]
    for sx, sy, srx, sry, scol in smoke_blobs:
        c.ellipse(sx, sy, srx, sry, scol)
    c.px(52, 6, cwh[4])
    c.px(54, 4, whi[5])
    c.px(50, 8, rft[5])

    # --- 4) Projecting Stone Wing Buttresses & Arched Glowing Firing Mouth (x=15..40, y=24..43) ---
    # Left stone wing buttress (x=15..20, y=26..42)
    c.rect(15, 27, 20, 42, stn[0])
    c.rect(16, 27, 19, 30, stn[5])   # 3/4 sunlit top cap stone
    c.hline(16, 19, 30, whi[4])      # crisp top-front arris
    c.rect(16, 31, 19, 41, stn[3])
    c.hline(16, 19, 35, stn[1])
    c.hline(16, 19, 39, stn[1])

    # Right stone wing buttress (x=35..40, y=26..42)
    c.rect(35, 27, 40, 42, stn[0])
    c.rect(36, 27, 39, 30, stn[4])   # 3/4 top cap stone
    c.hline(36, 39, 30, stn[5])
    c.rect(36, 31, 39, 41, flg[2])
    c.hline(36, 39, 35, stn[1])
    c.hline(36, 39, 39, stn[1])

    # Heavy granite lintel & radial arch voussoirs spanning x=20..35, y=25..42
    c.rect(20, 25, 35, 29, stn[0])
    c.rect(21, 26, 34, 28, stn[4])
    c.hline(21, 31, 26, stn[5])
    # Radial arch stones framing mouth (cx=27.5, cy=36, rx=7.5, ry=8.0)
    for y in range(29, 42):
        for x in range(20, 36):
            dx = (x - 27.5) / 7.2
            dy = (y - 37.5) / 8.5
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.56 and y < 40:
                    # Arch ring voussoir stones + soot smudge at crown
                    if int(round(math.atan2(dy, dx) * 5)) % 2 == 0:
                        c.px(x, y, stn[1] if y < 33 else stn[3])
                    else:
                        c.px(x, y, asp[2] if y < 32 else flg[2])
                else:
                    # Deep soot-blackened firing throat
                    c.px(x, y, kur[0] if y < 36 else mapl[0])

    # Dimly glowing charcoal ember bed inside firing mouth (x=23..32, y=36..41)
    c.rect(23, 37, 32, 41, mapl[1])
    c.rect(24, 38, 31, 40, red[2])
    for ex, ey, ecol in (
        (25, 38, org[4]), (26, 39, yel[5]), (27, 38, org[5]), (28, 39, org[4]),
        (29, 38, red[3]), (30, 39, org[4]), (26, 40, org[3]), (28, 40, red[3]),
        (25, 37, red[3]), (29, 37, mapl[3]),
    ):
        c.px(ex, ey, ecol)

    # Warm ember bounce-light on stone threshold sill (y=41..43)
    c.hline(22, 33, 41, brk[3])
    c.hline(24, 31, 41, org[3])
    c.hline(21, 34, 42, stn[2])

    # Half-aside clay/stone damper door slab leaning against left buttress (x=17..22, y=35..44)
    c.rect(18, 35, 22, 43, stn[0])
    c.rect(19, 36, 21, 42, ear[3])
    c.vline(19, 36, 42, cha[5])
    c.px(20, 38, stl[4])  # iron pull-ring

    # --- 5) Foreground Craft Props: Binchotan Charcoal Pile (Left) & Iron Poker + Oak Logs (Right) ---
    # Woven straw cooling mat & finished glossy black binchotan charcoal sticks (x=4..14, y=38..45)
    c.poly([(4, 42), (12, 40), (15, 43), (7, 45)], cha[5])
    c.hline(5, 11, 41, cha[6])
    for bx0, by0, bx1, by1, hi in (
        (6, 41, 11, 40, ibu[4]),
        (7, 42, 13, 41, kur[3]),
        (6, 43, 12, 42, ibu[5]),
        (8, 40, 12, 39, kur[4]),
    ):
        c.line(bx0, by0, bx1, by1, kur[0])
        c.px((bx0 + bx1) // 2, (by0 + by1) // 2, hi)
        c.px(bx0, by0, kur[2])

    # Long iron kiln rake/poker & two split oak billets on right (x=41..58, y=38..45)
    c.line(41, 43, 55, 39, wod[3])
    c.line(41, 44, 55, 40, wod[1])
    c.rect(40, 42, 42, 45, stl[2])
    c.px(40, 42, stl[5])
    # Two split oak firewood logs
    c.rect(46, 42, 56, 45, wod[0])
    c.hline(47, 55, 42, cha[6])
    c.hline(47, 55, 43, wod[4])
    c.hline(47, 55, 44, wod[2])
    c.px(46, 43, cha[7])

    return c


# ---------------------------------------------------------------------------
# 2. se-w03-min-cart (3x2 = 48x32, Class A)
# 은광석·금광석 실은 목재 광산 수레
# Heavy timber ore barrow overflowing with dark rock veined with gleaming silver and gold.
# ---------------------------------------------------------------------------
def make_min_cart() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    rft = R["rooftile"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    cha = R["cha"]

    # Ground contact shadow beneath ore barrow wheels & legs
    c.ellipse(21.0, 27.5, 19.0, 3.0, asp[0])
    c.hline(6, 38, 29, asp[1])

    # --- 1) Rear Wheel Rim & Rear Push Handle (3/4 depth behind hopper) ---
    # Rear wheel peeking behind front-left corner (cx=15, cy=21, r=4.5)
    c.ellipse(15.0, 21.5, 4.5, 4.5, kur[0])
    c.ellipse(15.0, 21.5, 3.3, 3.3, dwd[2])
    # Rear right wooden push-handle shaft (x=33..44, y=11..13)
    c.line(33, 13, 44, 10, dwd[1])
    c.line(33, 12, 44, 9, wod[4])
    c.px(44, 9, ced[5])

    # --- 2) Overflowing Heap of Silver- & Gold-Veined Iwami/Sado Ore Rock (x=6..34, y=2..15) ---
    # Base dark slate/quartz ore mass inside hopper rim
    c.ellipse(20.0, 10.0, 13.5, 5.8, kur[0])
    c.ellipse(20.0, 9.5, 12.5, 5.0, kur[2])

    # Individual faceted 3/4 ore boulders heaped above the hopper rim
    ore_chunks = [
        # (cx, cy, rx, ry, base_c, top_c, vein_kind)
        (11.5, 9.5, 4.2, 3.4, kur[1], stn[2], "silver"),
        (16.5, 7.2, 4.8, 3.8, asp[1], kur[3], "gold"),
        (22.5, 6.8, 5.2, 4.0, kur[1], rft[2], "silver"),
        (28.5, 8.8, 4.6, 3.6, asp[1], stn[2], "gold"),
        (14.5, 11.2, 4.2, 2.8, kur[2], stn[3], "gold"),
        (20.5, 10.8, 4.8, 3.0, asp[2], rft[3], "silver"),
        (26.5, 11.2, 4.4, 2.8, kur[1], kur[3], "gold"),
    ]
    for ocx, ocy, orx, ory, bcol, tcol, _ in ore_chunks:
        c.ellipse(ocx, ocy, orx + 0.6, ory + 0.6, kur[0])
        for y in range(int(ocy - ory), int(ocy + ory) + 1):
            for x in range(int(ocx - orx), int(ocx + orx) + 1):
                dx = (x - ocx) / orx
                dy = (y - ocy) / ory
                if dx * dx + dy * dy <= 1.0:
                    # Crisp 3/4 top-left rock facet plane vs shaded front-right facet
                    if dx + dy < -0.25:
                        c.px(x, y, tcol)
                    elif dx + dy < 0.35:
                        c.px(x, y, bcol)
                    else:
                        c.px(x, y, kur[0] if (x + y) % 2 == 0 else asp[0])

    # Gleaming Native Gold Veins & Nuggets slashing across ore chunks
    gold_pixels = [
        # Upper-left-center gold vein cluster (x=14..18, y=5..12)
        (15, 5, yel[5]), (16, 6, org[5]), (17, 6, cha[7]), (16, 7, yel[4]), (17, 8, org[4]),
        (13, 10, org[5]), (14, 11, yel[5]), (15, 11, cha[7]), (15, 12, org[4]),
        # Right gold-ore nugget & vein cluster (x=25..31, y=7..12)
        (27, 7, yel[5]), (28, 7, org[5]), (28, 8, yel[5]), (29, 8, cha[7]), (30, 9, org[4]),
        (25, 10, org[4]), (26, 11, yel[5]), (27, 11, org[5]), (27, 12, cha[6]),
    ]
    # Gleaming Native Silver Veins & Crystalline Flashes
    silver_pixels = [
        # Left silver vein (x=9..13, y=8..11)
        (10, 8, whi[6]), (11, 8, cwh[4]), (11, 9, ibu[6]), (12, 10, cwh[5]), (10, 9, ibu[5]),
        # Center crown silver vein (x=19..24, y=4..12)
        (21, 4, whi[6]), (22, 5, cwh[5]), (23, 5, ibu[6]), (22, 6, whi[6]), (23, 7, ibu[5]),
        (19, 10, cwh[5]), (20, 10, whi[6]), (21, 11, ibu[6]), (22, 11, cwh[4]), (20, 12, ibu[5]),
    ]
    for gx, gy, gcol in gold_pixels + silver_pixels:
        c.px(gx, gy, gcol)

    # --- 3) Heavy 3/4 Sloped Timber Hopper Box & Forged Iron Straps (x=4..36, y=10..24) ---
    # Left angled end-board of hopper (x=4..8, y=10..22) in 3/4 view
    c.poly([(4, 11), (8, 14), (9, 23), (5, 20)], dwd[0])
    c.poly([(5, 12), (8, 14), (8, 22), (6, 19)], wod[3])
    c.line(4, 11, 8, 14, ced[5])    # sunlit 3/4 top rim of left board

    # Front sloped cedar hopper side wall (x=8..35, y=13..23)
    c.poly([(8, 13), (35, 13), (33, 23), (9, 23)], dwd[0])
    c.poly([(9, 14), (34, 14), (32, 22), (10, 22)], wod[3])

    # Crisp sunlit 3/4 top rim timber rail along front lip (y=13..14) & right lip (x=33..36, y=10..14)
    c.hline(8, 35, 13, ced[5])
    c.hline(9, 34, 14, wod[4])
    c.line(35, 13, 33, 10, ced[4])
    c.line(36, 13, 34, 10, dwd[1])

    # Horizontal plank seam & woodgrain along front hopper side
    c.hline(10, 33, 18, dwd[1])
    c.hline(10, 33, 19, ced[4])
    c.hline(10, 32, 22, wod[1])

    # Three heavy forged-iron vertical corner/rib straps with bright steel rivets
    for sx in (10, 21, 32):
        c.vline(sx, 13, 23, kur[1])
        c.vline(sx + 1, 13, 23, stl[2])
        c.px(sx, 13, stl[5])
        c.px(sx + 1, 16, stl[5])
        c.px(sx + 1, 21, stl[4])

    # --- 4) Front Push Handle, Iron-Shod Rest Leg & Spoked Iron-Tyred Mine Wheel ---
    # Front timber push handle projecting right (x=33..45, y=15..18)
    c.line(33, 16, 45, 14, ced[5])
    c.line(33, 17, 45, 15, wod[3])
    c.line(33, 18, 44, 16, dwd[0])
    c.vline(45, 14, 15, cha[6])     # worn grip end

    # Stout iron-shod wooden support leg under right end (x=29..33, y=23..28)
    c.rect(29, 23, 32, 28, dwd[0])
    c.vline(30, 23, 27, wod[4])
    c.vline(31, 23, 27, wod[2])
    c.hline(29, 32, 28, stl[3])     # iron shoe
    # Diagonal iron brace strut
    c.line(25, 23, 29, 27, stl[2])

    # Heavy iron-rimmed wooden mine wheel in foreground left (cx=14, cy=24, r=5.2)
    c.ellipse(14.0, 24.0, 5.3, 5.3, kur[0])
    c.ellipse(14.0, 24.0, 4.4, 4.4, stl[3])   # iron tyre band
    c.ellipse(14.0, 24.0, 3.5, 3.5, dwd[1])   # inner wheel rim
    c.ellipse(14.0, 24.0, 2.7, 2.7, wod[4])   # wooden disk/spokes
    # Cross spokes & iron hub
    c.hline(11, 17, 24, dwd[0])
    c.vline(14, 21, 27, dwd[0])
    c.rect(13, 23, 15, 25, stl[4])
    c.px(13, 23, whi[5])
    # Top-left highlight arc on iron wheel tyre
    for wx, wy in ((11, 20), (12, 19), (13, 19), (14, 19), (10, 21)):
        c.px(wx, wy, stl[5])

    # Small spilled gold-veined ore rock chunk on ground right (x=36..41, y=25..28)
    c.ellipse(38.5, 26.8, 2.6, 1.8, kur[0])
    c.rect(37, 26, 40, 27, stn[2])
    c.px(38, 26, yel[5])
    c.px(39, 26, org[5])

    return c


# ---------------------------------------------------------------------------
# 3. se-w03-min-prop (4x3 = 64x48, Class A)
# 갱도 입구 통나무 버팀목·기름 등불
# Sturdy dark-pine mine-shaft timber entrance frame hung with a warm oil lantern.
# ---------------------------------------------------------------------------
def make_min_prop() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    strw = R["straw"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    stl = R["steel"]
    kur = R["kuro"]
    ink = R["ink"]
    asp = R["asphalt"]
    mos = R["moss"]
    mid = R["midori"]
    whi = R["white"]

    # Ground contact shadow & mine adit threshold earth/sleepers
    c.rect(4, 41, 59, 45, asp[0])
    c.hline(7, 56, 46, asp[1])

    # --- 1) Chiseled Mountain Rock Face & Mossy Brow Flanking Mine Adit (x=3..60, y=3..43) ---
    rock_masses = [
        # Left rock crag shoulder
        (9.5, 34.0, 7.2, 8.5),
        (10.5, 23.0, 6.8, 8.0),
        (13.0, 14.0, 6.0, 6.5),
        # Upper rock brow spanning above timber cap beam
        (22.0, 7.5, 8.5, 4.8),
        (32.0, 6.8, 9.0, 4.5),
        (42.0, 7.8, 8.5, 4.8),
        # Right rock crag shoulder
        (51.0, 14.5, 6.2, 6.5),
        (53.0, 23.5, 7.0, 8.0),
        (54.0, 34.0, 7.2, 8.5),
    ]
    for rcx, rcy, rrx, rry in rock_masses:
        c.ellipse(rcx, rcy, rrx + 0.8, rry + 0.8, stn[0])
    for rcx, rcy, rrx, rry in rock_masses:
        for y in range(max(0, int(rcy - rry)), min(47, int(rcy + rry) + 1)):
            for x in range(max(0, int(rcx - rrx)), min(63, int(rcx + rrx) + 1)):
                dx = (x - rcx) / rrx
                dy = (y - rcy) / rry
                if dx * dx + dy * dy <= 1.0:
                    lit = -0.6 * dx - 0.7 * dy
                    # Stepped rock strata lines
                    if (y + x // 5) % 6 == 0 and lit < 0.25:
                        rcol = stn[1]
                    elif lit > 0.35:
                        rcol = stn[4] if (x + y) % 4 != 0 else flg[4]
                    elif lit > 0.0:
                        rcol = stn[3] if (x * 3 + y) % 5 != 0 else flg[3]
                    elif lit > -0.35:
                        rcol = flg[2]
                    else:
                        rcol = pav[1]
                    c.px(x, y, rcol)

    # Mountain moss tufts perched on sunlit upper rock ledges
    moss_patches = [(14, 4, 5), (27, 3, 6), (44, 4, 5), (6, 25, 3), (56, 26, 3)]
    for mx, my, mw in moss_patches:
        c.hline(mx, mx + mw, my, mos[3])
        c.hline(mx + 1, mx + mw - 1, my - 1, mid[4])
        c.hline(mx, mx + mw, my + 1, mos[1])

    # --- 2) Pitch-Dark Receding Mine Adit Tunnel & Recessed Inner Timber Frame (x=18..45, y=14..42) ---
    c.rect(18, 14, 45, 42, ink[0])
    c.rect(20, 15, 43, 41, kur[0])

    # Recessed second timber set inside tunnel (3/4 perspective depth!)
    c.rect(22, 17, 41, 19, dwd[2])      # inner cap beam
    c.hline(22, 41, 17, wod[2])
    c.rect(22, 19, 24, 40, dwd[1])      # inner left post
    c.vline(24, 19, 40, dwd[2])
    c.rect(39, 19, 41, 40, dwd[1])      # inner right post
    c.vline(39, 19, 40, wod[2])         # warm lantern bounce on inner right post!

    # Deepest dark tunnel void inside inner timber set (x=25..38, y=20..40)
    c.rect(25, 20, 38, 40, ink[0])

    # Mine floor threshold gravel & wooden cart-track sleepers emerging from tunnel (y=39..45)
    c.rect(17, 40, 46, 45, pav[1])
    for sy, sx0, sx1 in ((39, 24, 39), (41, 21, 42), (44, 18, 45)):
        c.rect(sx0, sy, sx1, sy + 1, dwd[1])
        c.hline(sx0 + 1, sx1 - 1, sy, wod[3] if sy < 44 else ced[3])
    # Twin narrow wooden mine-barrow guide rails emerging from tunnel
    c.line(26, 38, 23, 45, ced[4])
    c.line(37, 38, 40, 45, cha[5])     # lit by hanging lantern above!

    # --- 3) Heavy 3/4 Dark-Pine Portal Frame: Cap Log, Posts, Knee Braces & Rope Lashings ---
    # Diagonal timber knee braces under cap beam
    for dx in range(6):
        # Left brace (x=19..24, y=15..20)
        c.hline(19, 21, 20 - dx, dwd[2])
        c.px(19 + dx, 15 + (5 - dx), wod[3])
        # Right brace (x=39..44, y=15..20) - illuminated on left face by lantern!
        c.px(39 + dx, 15 + dx, cha[5])
        c.px(40 + dx, 15 + dx, wod[3])
    c.line(19, 21, 25, 15, wod[3])
    c.line(19, 22, 26, 15, dwd[1])
    c.line(44, 21, 38, 15, cha[5])
    c.line(44, 22, 37, 15, wod[3])

    # Left batter-angled heavy pine post (x=13..19, y=14..44)
    c.poly([(14, 14), (19, 14), (18, 44), (12, 44)], dwd[0])
    c.poly([(15, 14), (18, 14), (17, 43), (13, 43)], wod[2])
    c.line(14, 14, 13, 43, wod[4])      # top-left lit pine bark ridge
    c.line(16, 15, 15, 43, dwd[2])      # longitudinal bark grain groove
    # Flat stone plinth pad under left post
    c.rect(11, 43, 19, 45, stn[0])
    c.hline(12, 18, 43, stn[4])
    c.hline(12, 18, 44, flg[2])

    # Right batter-angled heavy pine post (x=44..50, y=14..44)
    c.poly([(44, 14), (49, 14), (51, 44), (45, 44)], dwd[0])
    c.poly([(45, 14), (48, 14), (50, 43), (46, 43)], wod[2])
    # Warm golden lantern bounce-light along inner-left edge of right post (y=17..31)!
    c.line(44, 16, 45, 31, cha[5])
    c.line(45, 18, 46, 28, aka[5])
    c.line(47, 15, 49, 43, dwd[2])
    # Flat stone plinth pad under right post
    c.rect(44, 43, 52, 45, stn[0])
    c.hline(45, 51, 43, stn[3])
    c.hline(45, 51, 44, flg[2])

    # Massive Horizontal Hewn Pine Cap Log (x=9..54, y=7..15)
    c.rect(9, 7, 54, 15, dwd[0])
    # 3/4 Top plane of cap log (y=8..10) - sunlit bark & hewn timber
    c.rect(12, 8, 53, 10, wod[4])
    c.hline(13, 48, 8, ced[5])          # bright top-left sunlit log crown
    c.hline(13, 52, 10, ced[4])         # crisp top-front arris
    # Front vertical face of cap log (y=11..14)
    c.rect(12, 11, 53, 14, wod[2])
    c.hline(13, 52, 12, dwd[3])
    c.hline(13, 52, 14, dwd[1])
    # Circular sawn log end-grain on left projecting butt (x=9..12, y=8..14)
    c.ellipse(10.5, 11.0, 2.0, 3.2, dwd[0])
    c.rect(10, 9, 11, 13, cha[5])
    c.px(10, 10, cha[7])
    c.px(11, 11, aka[4])

    # Thick crisis-cross hemp rope lashings & iron dogs at both post-to-cap joints
    for jx in (14, 44):
        c.rect(jx, 9, jx + 4, 15, strw[2])
        for ry in (9, 11, 13):
            c.hline(jx, jx + 4, ry, cha[6] if jx == 14 else cha[5])
        c.hline(jx, jx + 4, 10, strw[4])
        c.hline(jx, jx + 4, 12, strw[3])
        # Forged iron timber staple dog below rope
        c.vline(jx + 2, 14, 17, stl[4])
        c.px(jx + 2, 14, whi[5])

    # Wooden mine safety/tally plaque (fuda) nailed to left post (x=14..17, y=23..29)
    c.rect(14, 23, 17, 29, dwd[1])
    c.rect(15, 24, 16, 28, ced[6])
    c.px(15, 25, ink[1])
    c.px(16, 27, ink[1])

    # --- 4) Hanging Warm Iron-and-Wood Oil Lantern (Kantera, x=36..42, y=15..28) ---
    # Iron bracket hook extending from right inner knee-brace
    c.hline(38, 43, 17, stl[3])
    c.px(38, 18, stl[4])
    # Pyramid iron lantern roof cap (x=36..41, y=19..21)
    c.hline(38, 39, 19, stl[5])
    c.hline(37, 40, 20, kur[2])
    c.hline(36, 41, 21, kur[1])
    # Glowing oil-lamp cage body (x=37..40, y=22..26)
    c.rect(36, 22, 41, 26, kur[0])
    c.rect(37, 22, 40, 25, org[4])
    c.rect(38, 23, 39, 25, yel[5])      # bright warm flame core
    c.px(38, 22, org[5])
    c.px(39, 25, red[3])                # oil wick glow
    # Lantern base pan
    c.hline(36, 41, 27, kur[2])
    c.hline(37, 40, 28, cha[5])

    # --- 5) Leaning Iron Miner's Pickaxe (Tsuruhashi) at Left Base (x=6..13, y=31..45) ---
    # Curved double-pointed forged steel pick head (x=6..13, y=32..35)
    c.line(6, 34, 9, 32, stl[4])
    c.line(9, 32, 13, 33, stl[5])
    c.px(6, 35, stl[2])
    c.px(9, 32, whi[5])
    # Sturdy oak handle leaning down to ground at (11, 45)
    c.line(9, 33, 11, 45, cha[6])
    c.line(10, 33, 12, 45, wod[2])

    return c


# ---------------------------------------------------------------------------
# 4. se-w03-min-logs (4x2 = 64x32, Class A)
# 벌목장 묶어 쌓은 거대 삼나무 통나무 더미
# Pyramidal stack of freshly felled reddish-bark cedar logs lashed with thick hemp rope.
# ---------------------------------------------------------------------------
def make_min_logs() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    brk = R["brick"]
    aka = R["aka"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    strw = R["straw"]
    asp = R["asphalt"]
    kur = R["kuro"]

    # Ground contact shadow & twin notched timber ground-skids under the pile
    c.ellipse(32.0, 27.5, 28.5, 3.2, asp[0])
    c.hline(7, 57, 29, asp[1])
    for sx in (17, 45):
        c.rect(sx, 26, sx + 4, 29, dwd[0])
        c.hline(sx + 1, sx + 3, 27, wod[4])
        c.hline(sx + 1, sx + 3, 28, wod[2])

    def draw_cedar_log(x0: int, x1: int, yc: int, rad: int, rear_shade: bool = False) -> None:
        """Draw a single 3/4 horizontal Japanese Sugi cedar trunk with left end-grain & reddish bark."""
        # Cylindrical reddish-bark trunk body from x0 to x1
        for y in range(yc - rad, yc + rad + 1):
            dy = y - yc
            for x in range(x0, x1 + 1):
                if dy == -rad or dy == rad:
                    bcol = dwd[0]
                elif dy == -rad + 1:
                    # Sunlit 3/4 top bark highlight plane
                    bcol = brk[4] if rear_shade else (aka[5] if (x * 3 + yc) % 5 != 0 else brk[5])
                elif dy <= 0:
                    # Upper-mid 3/4 reddish cedar bark plane with fibrous longitudinal grooves
                    groove = ((x + yc * 3) % 7 == 0)
                    if rear_shade:
                        bcol = wod[2] if groove else brk[2]
                    else:
                        bcol = wod[3] if groove else (brk[4] if dy == -1 else brk[3])
                elif dy < rad - 1:
                    # Lower front shaded bark curvature
                    bcol = wod[1] if (x + y) % 4 == 0 else brk[1]
                else:
                    # Deep underside crevice bounce/shadow
                    bcol = dwd[1]
                c.px(x, y, bcol)

        # Rounded right bark butt end at x1..x1+2
        for dy in range(-rad + 1, rad):
            rx_end = x1 + (1 if abs(dy) < rad - 1 else 0)
            c.px(rx_end, yc + dy, brk[2] if dy <= 0 else dwd[1])
            c.px(rx_end + 1, yc + dy, dwd[0])

        # Oval freshly-sawn cedar end-grain cross-section facing front-left at cx=x0
        erx = max(2.6, rad * 0.78)
        ery = float(rad)
        for y in range(yc - rad, yc + rad + 1):
            for x in range(int(x0 - erx - 1), int(x0 + erx + 2)):
                dx = (x - x0) / erx
                dy = (y - yc) / ery
                r2 = dx * dx + dy * dy
                if r2 <= 1.0:
                    if r2 > 0.74:
                        # Reddish bark outer rim
                        ecol = dwd[0] if dx > 0.3 or dy > 0.5 else brk[2]
                    elif r2 > 0.46:
                        # Pale cream-golden cedar sapwood ring!
                        ecol = cha[7] if (dx + dy) < 0.2 else ced[5]
                    elif r2 > 0.16:
                        # Warm pinkish-red Sugi cedar heartwood ring
                        ecol = aka[5] if (x + y) % 2 == 0 else brk[5]
                    else:
                        # Dark pith center
                        ecol = brk[3]
                    c.px(x, y, ecol)

    # --- Paint 6 massive Sugi cedar logs back-to-front in 3/4 pyramidal tiers ---
    # Tier 1 (Rear-bottom & Mid-bottom logs peeking behind in 3/4 depth)
    draw_cedar_log(13, 57, 15, 4, rear_shade=True)   # Rear-bottom log
    draw_cedar_log(10, 56, 19, 4, rear_shade=False)  # Mid-bottom log

    # Tier 2 (Rear-middle log)
    draw_cedar_log(14, 55, 10, 4, rear_shade=True)

    # Tier 1 Foreground (Front-bottom massive cedar log, y=19..27)
    draw_cedar_log(7, 54, 23, 4, rear_shade=False)

    # Tier 2 Foreground (Front-middle cedar log nestled in saddle, y=12..20)
    draw_cedar_log(10, 55, 16, 4, rear_shade=False)

    # Tier 3 Apex (Grand sunlit crown cedar log at top of pyramid, y=5..13)
    draw_cedar_log(13, 53, 9, 4, rear_shade=False)

    # Crisp cedar bark knots on sunlit front/crown trunks
    for kx, ky in ((28, 9), (38, 16), (25, 22), (47, 23)):
        c.px(kx, ky, dwd[2])
        c.px(kx + 1, ky, aka[4])

    # --- Thick Braided Hemp Binding Ropes & Wooden Chock Wedges ---
    for rx in (22, 43):
        # Rope wrapping over crown (y=5), down front slope (y=6..27)
        for y in range(5, 28):
            x_shift = 0 if y > 13 else (1 if y < 9 else 0)
            px_x = rx + x_shift
            c.px(px_x - 1, y, dwd[1])
            # Braided diagonal hemp strand texture
            c.px(px_x, y, cha[7] if y % 2 == 0 else strw[4])
            c.px(px_x + 1, y, cha[5] if y % 2 == 1 else strw[3])
            c.px(px_x + 2, y, dwd[0])
        # Heavy square lash knot perched atop crown log
        c.rect(rx, 4, rx + 2, 6, cha[6])
        c.px(rx + 1, 4, yel[5])

    # Wooden triangular chock wedges driven under front-bottom log on the skids
    for wx in (16, 44):
        c.poly([(wx, 28), (wx + 3, 25), (wx + 4, 28)], cha[6])
        c.hline(wx, wx + 4, 28, wod[2])

    return c


# ---------------------------------------------------------------------------
# 5. se-w03-min-saw (3x2 = 48x32, Class A)
# 대형 톱(오가)·도끼·쐐기 벌목 작업대
# Rustic timber saw-horse supporting a half-cut cedar plank beside a broad Japanese saw.
# ---------------------------------------------------------------------------
def make_min_saw() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    stl = R["steel"]
    whi = R["white"]
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow & bright pile of fresh cedar sawdust beneath saw cut
    c.ellipse(23.5, 27.5, 20.5, 3.0, asp[0])
    c.ellipse(24.0, 27.0, 6.5, 2.0, cha[5])
    c.ellipse(24.0, 26.8, 4.5, 1.3, cha[7])
    c.px(23, 26, yel[5])
    c.px(25, 27, ced[6])

    # --- 1) Rustic X-Legged Timber Sawhorse Trestle (x=7..35, y=14..28) ---
    # Rear legs of X-trestles (darker for 3/4 depth)
    for lx in (12, 30):
        c.line(lx + 2, 15, lx - 2, 26, dwd[1])
        c.line(lx + 3, 15, lx - 1, 26, wod[2])
    # Horizontal lower mortised stretcher rail connecting left & right trestles
    c.rect(10, 21, 32, 23, dwd[0])
    c.hline(11, 31, 22, wod[3])

    # Front X-frame legs on left (x=8..15) & right (x=27..34)
    for lx in (9, 28):
        c.line(lx, 15, lx + 5, 28, dwd[0])
        c.line(lx + 1, 15, lx + 6, 28, wod[4])
        c.line(lx + 2, 15, lx + 6, 27, wod[2])
        c.line(lx + 5, 15, lx, 28, dwd[0])
        c.line(lx + 4, 15, lx - 1, 27, ced[4])
        c.px(lx + 2, 21, cha[6])        # wooden joinery peg at X-crossing

    # --- 2) Thick Squared Cedar Timber Balk / Half-Cut Plank on Top (x=3..37, y=8..18) ---
    # Main balk silhouette
    c.rect(3, 8, 37, 17, dwd[0])

    # Left vertical sawn end-grain face (x=4..5, y=9..16)
    c.rect(4, 9, 5, 16, aka[4])
    c.vline(4, 9, 15, cha[6])
    c.px(5, 12, aka[6])

    # Broad 3/4 Sunlit Planed Top Face of Cedar Plank (x=6..36, y=9..13)
    for y in range(9, 14):
        for x in range(6, 37):
            grain = ((x + y * 4) % 7 == 0)
            if y == 9:
                pcol = cha[7] if x < 28 else ced[6]
            elif y == 13:
                pcol = cha[7]           # crisp sunlit front-top arris
            else:
                pcol = aka[5] if grain else (ced[6] if (x + y) % 3 == 0 else cha[6])
            c.px(x, y, pcol)

    # Front Vertical Thickness Face of Cedar Plank (x=6..36, y=14..16)
    c.rect(6, 14, 36, 16, ced[3])
    c.hline(6, 36, 15, flw[2])
    c.hline(6, 36, 16, wod[2])

    # Carpenter's Sumitsubo black ink snap-line & half-sawn kerf split (y=11)
    c.hline(6, 21, 11, ink[1])          # uncut black ink guide line on left half
    c.hline(22, 37, 11, dwd[0])         # open sawn kerf slot splitting right half!
    c.hline(24, 37, 12, wod[1])         # kerf wall shadow
    c.vline(36, 11, 16, dwd[0])         # split seam at right end

    # Iron splitting wedge (kusabi) tapped into right kerf opening (x=35..38, y=10..12)
    c.rect(35, 10, 38, 11, stl[4])
    c.px(37, 10, whi[5])
    c.px(38, 11, stl[2])

    # --- 3) Broad Japanese Two-Man Whaleback Rip-Saw (Maebiki-Oga) Engaged in Kerf ---
    # Curved wooden two-hand tiller handle above plank (x=15..20, y=2..8)
    c.line(15, 4, 20, 2, cha[6])
    c.line(15, 5, 20, 3, wod[3])
    c.line(18, 3, 21, 8, wod[4])
    c.line(19, 3, 22, 8, dwd[1])

    # Broad belly-curved forged steel oga blade cutting down through kerf at x=21..25!
    # Upper blade section above kerf (y=6..11)
    poly_top_blade = [(20, 7), (24, 6), (25, 11), (21, 11)]
    c.poly(poly_top_blade, stl[4])
    c.line(20, 7, 21, 11, kur[1])
    c.line(24, 6, 25, 11, whi[5])       # gleaming toothed edge
    c.px(23, 8, stl[6])

    # Lower blade nose emerging below cedar plank front (x=22..26, y=17..23)
    c.poly([(22, 17), (26, 17), (25, 23), (23, 22)], stl[3])
    c.line(26, 17, 25, 23, whi[5])      # serrated rip-saw teeth glint
    for ty in (18, 20, 22):
        c.px(26 if ty < 21 else 25, ty, stl[1])

    # --- 4) Cedar Chopping Block & Broad Logging Axe (Masakari) on Right (x=37..46, y=12..29) ---
    # Round upright cedar chopping block (x=37..44, y=20..28)
    c.rect(37, 21, 44, 28, dwd[0])
    c.ellipse(40.5, 21.0, 3.8, 1.8, cha[6])  # 3/4 top wood end-grain
    c.px(40, 21, aka[5])
    # Reddish cedar bark vertical cylinder
    for vx in range(38, 44):
        c.vline(vx, 23, 27, aka[3] if vx < 41 else wod[2])
    c.hline(38, 43, 22, cha[7])

    # Broad flared forged-iron Masakari logging axe bitten into chopping block top!
    c.poly([(38, 19), (42, 17), (43, 21), (39, 21)], kur[1])
    c.poly([(39, 19), (42, 18), (42, 20), (39, 20)], stl[4])
    c.hline(39, 42, 21, whi[5])         # keen steel bit embedded in wood
    # Curved oak axe handle rising to upper-right (45, 12)
    c.line(41, 18, 45, 12, cha[6])
    c.line(42, 18, 46, 12, wod[3])

    return c


# ---------------------------------------------------------------------------
# 6. se-w03-min-pan (3x2 = 48x32, Class A)
# 사금 채취용 나무 물통·사금 접시(유리이타)
# Creek-side wooden sluice trough beside curved gold-panning trays and river gravel.
# ---------------------------------------------------------------------------
def make_min_pan() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    cha = R["cha"]
    mid = R["midori"]
    stn = R["stone"]
    pav = R["pavement"]
    ear = R["earth"]
    asp = R["asphalt"]
    kur = R["kuro"]

    # Wet creek-bank shadow & gravel footprint
    c.ellipse(15.0, 26.5, 13.0, 3.5, asp[0])
    c.ellipse(35.5, 25.5, 10.5, 4.0, asp[0])

    # --- 1) Creek-Side River Gravel Heap & Bamboo Scoop at Rear-Right (x=31..45, y=8..20) ---
    c.ellipse(38.0, 15.5, 7.2, 4.5, stn[0])
    for y in range(11, 20):
        for x in range(31, 46):
            dx = (x - 38.0) / 6.8
            dy = (y - 15.5) / 4.0
            if dx * dx + dy * dy <= 1.0:
                h = (x * 7 + y * 11) % 7
                if dy < -0.2 and h < 4:
                    gcol = stn[4] if h % 2 == 0 else ear[4]
                elif h == 0:
                    gcol = pav[1]
                elif h < 4:
                    gcol = stn[3] if (x + y) % 2 == 0 else ear[2]
                else:
                    gcol = pav[2]
                c.px(x, y, gcol)
    # Small woven bamboo gravel scoop resting on gravel heap (x=37..42, y=10..13)
    c.rect(37, 10, 41, 12, cha[5])
    c.hline(37, 40, 10, cha[7])
    c.line(41, 11, 43, 9, wod[3])

    # --- 2) Cedar Settling Water Tub (Oke) on Left (x=2..18, y=13..28) ---
    # Cylindrical stave body (x=3..17, y=16..27)
    c.ellipse(10.0, 26.0, 7.2, 2.6, dwd[0])
    c.rect(3, 16, 17, 26, dwd[0])
    for vx in range(4, 17):
        if vx in (6, 10, 14):
            scol = wod[2]               # vertical cedar stave seam
        elif vx < 9:
            scol = ced[5] if vx < 7 else ced[4]
        elif vx < 14:
            scol = flw[3]
        else:
            scol = wod[2]
        c.vline(vx, 17, 26, scol)

    # Two braided green-bamboo cooperage hoops around tub staves (y=20, y=24)
    for hy in (20, 24):
        c.hline(4, 16, hy, mid[4])
        c.hline(9, 16, hy, mid[2])
        c.px(5, hy, mid[5])

    # 3/4 Top Rim & Rippling Creek Water Surface in Tub (cx=10, cy=16, rx=7.5, ry=3.5)
    c.ellipse(10.0, 16.0, 7.6, 3.6, dwd[0])
    c.ellipse(10.0, 16.0, 6.8, 2.9, ced[5])     # wooden tub rim thickness
    c.ellipse(10.0, 16.2, 5.8, 2.1, gls[3])     # clear creek water
    c.ellipse(10.5, 16.3, 4.2, 1.4, tel[3])
    # Sparkling water splash rings where sluice discharges
    c.hline(11, 14, 15, cwh[5])
    c.px(12, 16, whi[6])
    c.px(8, 16, gls[5])
    # Sunken fine gold flecks glimmering at bottom of tub water
    c.px(9, 17, yel[4])
    c.px(11, 17, org[4])

    # --- 3) Inclined Wooden Riffle Sluice Trough (Neko-nagashi, x=13..33, y=5..22) ---
    # Rear wooden A-frame trestle prop holding upper end of sluice at x=28..32, y=11..22
    c.line(29, 11, 27, 22, dwd[1])
    c.line(30, 11, 32, 22, wod[3])
    c.line(31, 11, 33, 22, dwd[0])

    # Inclined 3/4 sluice box descending from upper-right (x=32, y=6..10) to tub lip (x=13, y=13..16)
    # Back raised wooden rim board
    c.poly([(13, 12), (31, 5), (32, 7), (14, 14)], dwd[0])
    c.line(13, 12, 31, 5, ced[5])

    # Wet sluice bed filled with rushing creek water, black magnetite sand & wooden riffle slats!
    c.poly([(14, 14), (31, 7), (33, 10), (15, 17)], asp[1])
    c.line(15, 14, 31, 8, gls[4])
    c.line(15, 15, 32, 9, tel[3])

    # Four transverse wooden riffle bars trapping bright placer gold dust!
    for rx, ry in ((18, 13), (22, 11), (26, 10), (29, 8)):
        c.line(rx, ry, rx + 1, ry + 2, wod[4])
        # Gleaming yellow-gold placer flecks caught immediately upstream of each riffle!
        c.px(rx + 1, ry, yel[5])
        c.px(rx + 2, ry + 1, org[5])
    # Water waterfall cascade pouring off sluice lip into tub (x=13..15, y=14..17)
    c.vline(13, 14, 16, whi[6])
    c.vline(14, 14, 17, cwh[4])

    # Front wooden side board of sluice trough (3/4 front plane)
    c.poly([(15, 15), (33, 8), (33, 11), (15, 18)], dwd[0])
    c.line(15, 15, 33, 8, cha[6])       # sunlit top edge of front sluice wall
    c.line(15, 16, 33, 9, ced[4])
    c.line(15, 17, 32, 10, wod[2])

    # --- 4) Traditional Curved Darkwood Gold-Panning Trays (Yuri-ita) in Foreground Right ---
    # Secondary leaning yuri-ita dish behind right (x=38..45, y=16..24)
    c.poly([(39, 16), (45, 18), (44, 24), (38, 22)], kur[0])
    c.poly([(40, 17), (44, 18), (43, 23), (39, 21)], dwd[2])
    c.line(39, 16, 45, 18, wod[4])
    c.px(41, 20, yel[5])

    # Primary foreground Japanese Yuri-ita gold-panning tray (x=24..40, y=19..28)
    # Dark charred-cedar / black-lacquer shallow dish so bright gold nuggets pop vividly!
    c.poly([(24, 21), (36, 18), (40, 24), (28, 28)], kur[0])
    c.poly([(25, 21), (36, 19), (39, 24), (28, 27)], kur[1])
    # Sunlit wooden rim bevels around dish
    c.line(24, 21, 36, 18, ced[5])
    c.line(24, 22, 28, 28, wod[4])
    c.line(28, 28, 40, 24, wod[3])

    # Wet water sheen, dark black-sand crescent & rich bright gold nuggets inside panning tray!
    c.poly([(27, 22), (35, 20), (37, 23), (29, 25)], asp[1])
    c.line(28, 24, 33, 24, gls[4])
    c.px(29, 23, cwh[4])
    # Crescent pay-streak of gleaming placer gold dust & nuggets!
    for gx, gy, gcol in (
        (31, 21, yel[5]), (32, 21, yel[5]), (33, 21, org[5]), (34, 21, cha[7]),
        (30, 22, org[5]), (31, 22, yel[5]), (32, 22, org[4]), (34, 22, yel[5]),
        (33, 23, yel[4]), (35, 22, org[5]),
    ):
        c.px(gx, gy, gcol)

    return c


# ---------------------------------------------------------------------------
# 7. se-w03-min-quar (3x2 = 48x32, Class A)
# 석공이 쪼개던 대형 화강암 석재·정·망치
# Chiseled grey granite castle-wall stone block marked with iron splitting wedges.
# ---------------------------------------------------------------------------
def make_min_quar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    flg = R["flagstone"]
    pav = R["pavement"]
    ibu = R["ibushi"]
    whi = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow & scattered pale granite spalls
    c.ellipse(23.5, 27.0, 21.0, 3.8, asp[0])
    c.hline(6, 42, 29, asp[1])

    # Twin round timber roller skids beneath main castle-wall granite block (x=8..11, x=24..27)
    for rx in (8, 24):
        c.rect(rx, 26, rx + 3, 28, dwd[0])
        c.hline(rx + 1, rx + 2, 27, wod[4])
        c.px(rx, 27, cha[6])

    # --- 1) Massive Dressed Ishigaki Castle-Wall Granite Ashlar Block (x=4..33, y=5..26) ---
    # Outer 3D hexahedron silhouette
    # Top 3/4 face: (4, 11) -> (9, 5) -> (33, 5) -> (29, 14)
    # Front face:   (4, 11) -> (29, 14) -> (29, 26) -> (4, 24)
    # Right face:   (29, 14) -> (33, 5) -> (33, 21) -> (29, 26)
    c.poly([(4, 11), (9, 5), (33, 5), (33, 21), (29, 26), (4, 24)], stn[0])

    # Right receding shaded granite side plane
    c.poly([(29, 14), (32, 6), (32, 20), (29, 25)], pav[1])
    c.line(30, 14, 32, 8, flg[2])

    # Front vertical chiseled granite face (x=5..28, y=13..25)
    c.poly([(5, 12), (28, 14), (28, 25), (5, 23)], stn[2])
    for y in range(13, 25):
        for x in range(5, 29):
            if c.get(x, y) == stn[2]:
                # Drafted chiseled border margin + rough quarry boss center
                is_margin = (x <= 6 or x >= 27 or y <= 14 or y >= 23)
                speck = (x * 7 + y * 5) % 9
                if is_margin:
                    c.px(x, y, stn[3] if x < 20 else flg[2])
                else:
                    if speck == 0:
                        c.px(x, y, stn[4])
                    elif speck in (1, 2):
                        c.px(x, y, flg[1])
                    elif speck == 3:
                        c.px(x, y, ibu[3])

    # Broad 3/4 Sunlit Dressed Granite Top Plane
    c.poly([(5, 11), (9, 6), (32, 6), (28, 13)], stn[5])
    for y in range(6, 14):
        for x in range(5, 33):
            if c.get(x, y) == stn[5]:
                speck = (x * 11 + y * 3) % 10
                if speck == 0:
                    c.px(x, y, whi[4])          # bright feldspar/quartz glint
                elif speck in (1, 2):
                    c.px(x, y, con[4])
                elif speck == 3:
                    c.px(x, y, stn[3])          # dark biotite mica fleck
    # Crisp sunlit front-top arris highlight ridge
    c.line(5, 11, 28, 13, whi[5])
    c.line(5, 10, 9, 6, whi[4])

    # --- 2) Scored Splitting Groove, Row of Iron Wedges (Ya) & Cleaving Fracture Crack ---
    # Splitting line running front-to-back across top plane from (18, 12) to (21, 6)
    c.line(18, 12, 21, 6, stn[1])
    c.line(19, 12, 22, 6, stn[3])
    # 4 forged iron splitting wedges (ya) driven into carved ya-ana wedge pockets!
    for wx, wy in ((21, 6), (20, 8), (19, 10), (18, 12)):
        c.rect(wx, wy - 1, wx + 1, wy, kur[1])
        c.px(wx, wy - 1, whi[5])        # hammered steel wedge head glint
        c.px(wx + 1, wy - 1, stl[4])
        c.px(wx + 2, wy, con[5])        # pale crushed granite dust around pocket

    # Jagged vertical fracture crack splitting down the front granite face (x=18..19, y=13..25)
    crack_pts = [(18, 13), (18, 15), (19, 16), (19, 19), (18, 20), (18, 23), (19, 25)]
    for i in range(len(crack_pts) - 1):
        c.line(crack_pts[i][0], crack_pts[i][1], crack_pts[i + 1][0], crack_pts[i + 1][1], stn[0])
    for cx_k, cy_k in ((17, 14), (18, 17), (17, 21)):
        c.px(cx_k, cy_k, stn[5])        # fresh chipped lip along fracture

    # Two forged steel stone-chisels (nomi) laid neatly on sunlit left top plane (x=9..15, y=8..10)
    c.line(9, 8, 14, 8, stl[5])
    c.line(9, 9, 14, 9, stl[2])
    c.px(14, 8, whi[6])
    c.line(10, 10, 15, 10, stl[4])

    # --- 3) Freshly Split Companion Stone Block Showing Yatsume Wedge-Marks (x=34..45, y=15..27) ---
    c.poly([(34, 19), (38, 15), (45, 17), (45, 25), (41, 27), (34, 25)], stn[0])
    # Sunlit top face
    c.poly([(35, 19), (38, 16), (44, 17), (41, 20)], stn[5])
    # Cleaved front-left face showing dark rectangular yatsume wedge-tooth scars along top edge!
    c.poly([(35, 20), (41, 21), (41, 26), (35, 24)], stn[3])
    for yx, yy in ((36, 19), (38, 20), (40, 20)):
        c.px(yx, yy, stn[0])            # iconic castle-stone yatsume tooth notch!
        c.px(yx, yy + 1, stn[1])
    # Shaded right face of split stone
    c.poly([(42, 21), (44, 18), (44, 24), (42, 26)], flg[1])

    # --- 4) Heavy Stonemason's Iron Sledgehammer (Ishiyama-Genno) Leaning Against Main Block ---
    # Thick octagonal dark-forged iron hammerhead resting on ground at (28..33, 24..28)
    c.rect(28, 24, 33, 28, kur[0])
    c.rect(29, 25, 32, 27, stl[2])
    c.hline(29, 32, 25, stl[5])         # top bevel highlight
    c.px(29, 25, whi[5])
    # Long smooth oak handle leaning diagonally up-left against block face to (24, 11)
    c.line(30, 24, 24, 11, cha[6])
    c.line(31, 24, 25, 11, wod[3])

    # Scattered pale granite chips on ground
    for sx, sy, sc in ((12, 27, con[5]), (15, 28, stn[4]), (21, 27, whi[4]), (36, 28, stn[4])):
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 8. se-w03-min-crn (3x4 = 48x64, Class A)
# 무거운 돌 들어 올리는 목재 도르래 기중기
# Tall braced Edo timber tripod hoist fitted with hemp block-and-tackle pulley.
# ---------------------------------------------------------------------------
def make_min_crn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]
    strw = R["straw"]
    stl = R["steel"]
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    con = R["concrete"]
    whi = R["white"]
    asp = R["asphalt"]

    # --- 1) Ground Contact Shadows: 3 Tripod Foot Pads + Hovering Stone Drop-Shadow ---
    # Rear tripod leg pad shadow (further back in 3/4 depth at y=46..49)
    c.ellipse(24.0, 47.5, 4.5, 1.8, asp[0])
    # Suspended stone block cast drop-shadow on ground (y=55..58, leaving clear hover gap y=52..54!)
    c.ellipse(23.5, 56.5, 8.5, 2.2, asp[0])
    c.ellipse(23.5, 56.5, 6.0, 1.4, kur[0])
    # Front-left & front-right tripod sole-plate shadows (y=58..61)
    c.ellipse(8.0, 59.5, 5.5, 2.0, asp[0])
    c.ellipse(39.5, 59.5, 5.5, 2.0, asp[0])

    # --- 2) Rear Center Tripod Leg (Planted at (24, 46) -> Apex (24, 7)) ---
    c.rect(21, 45, 27, 48, dwd[0])      # rear timber sole plate
    c.hline(22, 26, 46, wod[3])
    c.rect(23, 8, 25, 46, dwd[1])       # rear pine pole in shadow
    c.vline(23, 8, 45, wod[2])

    # --- 3) Upper Horizontal Collar Beam & Lower Wooden Windlass Drum (Rokuro) ---
    # Upper collar brace at y=18..20
    c.rect(15, 18, 32, 20, dwd[0])
    c.hline(16, 31, 18, ced[4])
    c.hline(16, 31, 19, wod[2])

    # Horizontal windlass winch drum at y=28..31 spanning between front legs (x=11..36)
    c.rect(11, 28, 36, 31, dwd[0])
    c.hline(12, 35, 28, ced[5])
    c.hline(12, 35, 29, wod[3])
    c.hline(12, 35, 30, wod[1])
    # Tightly coiled hemp hoisting rope wrapped around center-right of windlass barrel (x=25..31)
    for rx in range(25, 32):
        c.vline(rx, 27, 31, cha[6] if rx % 2 == 0 else strw[4])
        c.px(rx, 27, yel[4] if rx % 2 == 0 else cha[5])

    # --- 4) Double Block-and-Tackle Hemp Pulley Rig & Suspended Dressed Granite Block ---
    # Hauling rope running diagonally from upper pulley (25, 15) down to windlass coil (29, 27)
    c.line(25, 15, 29, 27, strw[3])

    # Upper iron-bound wooden pulley sheave block suspended below apex (x=21..26, y=12..17)
    c.vline(23, 10, 12, stl[4])         # forged iron clevis shackle
    c.vline(24, 10, 12, kur[1])
    c.rect(21, 12, 26, 17, dwd[0])
    c.rect(22, 13, 25, 16, wod[4])
    c.vline(23, 13, 16, stl[4])         # grooved iron pulley wheel
    c.px(22, 13, stl[5])

    # Three taut vertical hemp tackle lines between upper block (y=17) and lower block (y=24)
    c.vline(22, 17, 24, cha[6])
    c.vline(24, 17, 24, strw[4])
    c.vline(25, 17, 24, cha[5])

    # Lower travelling pulley block & heavy forged-iron hoist hook (x=21..26, y=24..31)
    c.rect(21, 24, 26, 28, dwd[0])
    c.rect(22, 25, 25, 27, wod[4])
    c.vline(23, 25, 27, stl[4])
    # Iron swivel hook at y=28..31
    c.vline(23, 28, 30, stl[5])
    c.px(24, 30, stl[3])

    # Braided rope & iron pinch-dog grapple sling gripping the suspended granite block (y=30..44)
    c.line(23, 30, 16, 40, cha[6])
    c.line(24, 30, 31, 40, cha[5])
    c.line(22, 31, 15, 40, dwd[1])
    c.line(25, 31, 32, 40, dwd[1])

    # Hovering Dressed Grey Granite Castle Block (x=15..32, y=36..51) — visibly floating above y=55 shadow!
    c.poly([(15, 40), (18, 36), (32, 36), (32, 48), (29, 51), (15, 51)], stn[0])
    # 3/4 Sunlit granite top face (y=37..40)
    c.poly([(16, 40), (18, 37), (31, 37), (29, 40)], stn[5])
    c.hline(16, 29, 40, whi[5])         # crisp top-front stone arris
    c.px(20, 38, whi[4])
    c.px(26, 38, con[5])
    # Chiseled front granite face (x=16..28, y=41..50)
    c.rect(16, 41, 28, 50, stn[3])
    c.frame(17, 42, 27, 49, flg[2])
    c.px(19, 44, stn[4])
    c.px(24, 46, stn[1])
    # Shaded right side plane of stone block (x=29..31, y=38..50)
    c.poly([(29, 41), (31, 38), (31, 48), (29, 50)], flg[1])
    # Forged iron caliper dog-hooks biting into left & right stone notches
    c.rect(14, 40, 16, 44, kur[1])
    c.vline(15, 40, 43, stl[5])
    c.rect(31, 40, 33, 44, kur[1])
    c.vline(32, 40, 43, stl[3])
    # Hemp guide tagline dangling slightly on left of stone
    c.line(16, 44, 14, 52, strw[3])

    # --- 5) Heavy Front-Left & Front-Right Peeled Pine Tripod Shear-Legs + Apex Lashing ---
    #Timber sole-plates with iron spikes at bottom left (x=3..12, y=56..60) & right (x=35..44, y=56..60)
    for sx0, lit_side in ((3, True), (35, False)):
        c.rect(sx0, 57, sx0 + 9, 60, dwd[0])
        c.hline(sx0 + 1, sx0 + 8, 57, ced[5] if lit_side else ced[4])
        c.hline(sx0 + 1, sx0 + 8, 58, wod[3])
        c.hline(sx0 + 1, sx0 + 8, 59, wod[1])
        c.vline(sx0 + 2, 56, 58, stl[4])    # iron anchor pin
        c.vline(sx0 + 7, 56, 58, stl[3])

    # Front-Left Heavy Pine Tripod Leg from sole-plate (7, 57) up to crossed apex horn (26, 3)
    for step in range(55):
        t = step / 54.0
        yc = int(round(57 - step))
        xc = int(round(7.0 * (1.0 - t) + 25.5 * t))
        c.px(xc - 2, yc, dwd[0])
        c.px(xc - 1, yc, ced[5])            # sunlit top-left pine face
        c.px(xc, yc, wod[4])
        c.px(xc + 1, yc, wod[2])
        c.px(xc + 2, yc, dwd[0])

    # Front-Right Heavy Pine Tripod Leg from sole-plate (40, 57) up to crossed apex horn (21, 3)
    for step in range(55):
        t = step / 54.0
        yc = int(round(57 - step))
        xc = int(round(40.0 * (1.0 - t) + 21.5 * t))
        c.px(xc - 2, yc, dwd[0])
        c.px(xc - 1, yc, ced[4])            # top-left bevel
        c.px(xc, yc, wod[3])
        c.px(xc + 1, yc, wod[1])
        c.px(xc + 2, yc, dwd[0])

    # Circular sawn log end-grain tips on crossed top tripod horns (y=2..4)
    c.rect(20, 2, 22, 4, cha[6])
    c.px(20, 2, cha[7])
    c.rect(25, 2, 27, 4, cha[5])
    c.px(26, 2, cha[7])

    # Heavy multi-turn braided hemp apex lashing & iron band at tripod crown (x=20..27, y=6..10)
    c.rect(20, 6, 27, 10, dwd[0])
    for ly in range(6, 11):
        for lx in range(21, 27):
            c.px(lx, ly, cha[7] if (lx + ly) % 2 == 0 else strw[4])
    c.hline(20, 27, 10, stl[3])         # forged iron collar ring

    # Rope lashings & projecting handspike capstan bars at windlass joints (y=27..33)
    for jx in (14, 33):
        c.rect(jx - 1, 28, jx + 2, 31, cha[6])
        c.hline(jx - 1, jx + 2, 29, strw[4])
    # Projecting wooden capstan lever spikes on right windlass head (x=35..40, y=24..34)
    c.line(35, 29, 39, 24, cha[7])
    c.line(36, 29, 40, 25, wod[3])
    c.line(35, 30, 39, 34, cha[5])
    c.line(36, 30, 40, 33, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 9. se-w03-min-sack (2x2 = 32x32, Class A)
# 포장된 숯 가마니(스미다와라) 4개 묶음
# Tightly woven cylindrical straw charcoal bales tied neatly with black twine.
# ---------------------------------------------------------------------------
def make_min_sack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cha = R["cha"]
    yel = R["yellow"]
    ear = R["earth"]
    strw = R["straw"]
    wod = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    kur = R["kuro"]
    ink = R["ink"]
    ibu = R["ibushi"]
    asp = R["asphalt"]

    # Ground contact shadow under the 4-bale cluster
    c.ellipse(16.0, 27.2, 13.5, 3.0, asp[0])
    c.hline(5, 27, 29, asp[1])

    def draw_horiz_bale(x0: int, x1: int, yc: int, rad: int, shaded: bool = False) -> None:
        """Draw one cylindrical woven-straw Sumidawara bale with black twine cinches & charcoal end-cap."""
        twine_xs = [x0 + 4, (x0 + x1) // 2 + 1, x1 - 2]
        for x in range(x0, x1 + 1):
            is_twine = x in twine_xs
            # Slight waist pinch at black twine bands!
            r_loc = rad - 1 if (is_twine and rad >= 4) else rad
            for y in range(yc - rad, yc + rad + 1):
                dy = y - yc
                if abs(dy) > r_loc:
                    continue
                if abs(dy) == r_loc:
                    col = kur[0] if is_twine else dwd[0]
                elif is_twine:
                    col = kur[2] if dy < 0 else kur[0]
                else:
                    # Tightly woven miscanthus/rice-straw mat texture
                    weave = ((x * 3 + y * 5) % 4 == 0)
                    if dy <= -r_loc + 1:
                        col = cha[5] if shaded else (yel[4] if weave else cha[7])
                    elif dy <= 0:
                        col = ear[3] if shaded else (cha[6] if not weave else cha[5])
                    elif dy < r_loc - 1:
                        col = ear[1] if shaded else (cha[4] if not weave else ear[2])
                    else:
                        col = wod[1]
                c.px(x, y, col)

        # Rounded woven straw rear butt on right
        for dy in range(-rad + 1, rad):
            c.px(x1 + 1, yc + dy, ear[2] if dy <= 0 else dwd[1])
            c.px(x1 + 2, yc + dy, dwd[0])

        # Front-left oval end-cap showing radial straw spokes & glossy black binchotan charcoal ends!
        erx = 2.6
        ery = float(rad)
        for y in range(yc - rad, yc + rad + 1):
            for x in range(int(x0 - erx - 1), int(x0 + erx + 1)):
                dx = (x - x0) / erx
                dy = (y - yc) / ery
                r2 = dx * dx + dy * dy
                if r2 <= 1.0:
                    if r2 > 0.62:
                        # Crimped golden straw rim collar
                        ecol = dwd[0] if dy > 0.6 else (cha[7] if dy < 0 else cha[5])
                    else:
                        # Glossy black charcoal stick ends peeking between radial straw cords!
                        if (x + y) % 3 == 0:
                            ecol = cha[6]       # radial straw tie spoke
                        else:
                            ecol = ibu[3] if (dx < 0 and dy < 0) else kur[1]
                    c.px(x, y, ecol)

    # --- 1) Bale 1: Upright Woven Straw Charcoal Bale on Left (x=2..11, y=7..27) ---
    c.rect(2, 8, 11, 26, dwd[0])
    c.ellipse(6.5, 26.0, 4.5, 1.8, dwd[0])
    for y in range(9, 27):
        is_twine = y in (13, 18, 23)
        x_L = 3 if is_twine else 2
        x_R = 10 if is_twine else 11
        if is_twine:
            c.px(2, y, None)
        for x in range(x_L, x_R + 1):
            if x == x_L or x == x_R:
                col = kur[0] if is_twine else dwd[0]
            elif is_twine:
                col = kur[2] if x < 7 else kur[0]
            else:
                weave = ((x + y * 2) % 3 == 0)
                if x <= 5:
                    col = yel[4] if weave else cha[7]
                elif x <= 8:
                    col = cha[6] if not weave else cha[5]
                else:
                    col = ear[2]
            c.px(x, y, col)

    # 3/4 Oval Top Rosette of Upright Bale 1 (cx=6.5, cy=8.0, rx=4.5, ry=2.6) showing black charcoal!
    c.ellipse(6.5, 8.0, 4.6, 2.6, dwd[0])
    c.ellipse(6.5, 8.0, 3.8, 1.9, cha[6])
    c.ellipse(6.5, 8.0, 2.8, 1.3, kur[1])
    # Glossy charcoal stick glints & cross straw tie cords on top
    c.px(5, 8, ibu[4])
    c.px(7, 7, kur[3])
    c.px(6, 8, cha[7])
    c.px(8, 8, ibu[3])

    # --- 2) Bales 2, 3, 4: Stacked 3-Bale Pyramid on Right (Total = 4 Sumidawara Bales!) ---
    # Bale 2: Rear-bottom horizontal bale (x=14..28, yc=18, rad=4)
    draw_horiz_bale(14, 28, 18, 4, shaded=True)

    # Bale 3: Front-bottom horizontal bale (x=10..26, yc=23, rad=4)
    draw_horiz_bale(10, 26, 23, 4, shaded=False)

    # Bale 4: Top-nested horizontal crown bale (x=12..27, yc=13, rad=4)
    draw_horiz_bale(12, 27, 13, 4, shaded=False)

    # Master black tarred twine loop binding the stacked bales together + wooden mokkan tag!
    for y in range(9, 27):
        c.px(20, y, kur[0] if y > 16 else kur[2])
    c.rect(19, 8, 21, 9, kur[1])        # top binding knot
    # Small pale cedar shipping tally tag (mokkan) tucked under front twine (x=18..20, y=15..19)
    c.rect(18, 15, 19, 19, ced[6])
    c.px(18, 16, ink[1])
    c.px(19, 18, ink[1])

    return c


# ---------------------------------------------------------------------------
# 10. se-w03-min-chip (3x2 = 48x32, Class C, decal=True)
# 벌목장 흩어진 대팻밥·석재 부스러기(바닥)
# Walkable earthy quarry workpad strewn with pale wood chips and chiselled granite dust.
# ---------------------------------------------------------------------------
def make_min_chip() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ear = R["earth"]
    soi = R["soil"]
    flg = R["flagstone"]
    stn = R["stone"]
    pav = R["pavement"]
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]
    cha = R["cha"]

    # Walkable low-contrast organic earthy quarry-and-logging workpad footprint
    # Scalloped multi-ellipse mask so edges blend cleanly onto ground tiles with binary alpha
    lobes = [
        (15.0, 16.0, 13.0, 11.5),
        (25.0, 15.5, 14.5, 12.2),
        (34.0, 16.5, 11.5, 10.8),
        (20.0, 20.5, 12.0, 8.0),
        (30.0, 11.5, 11.0, 7.5),
    ]
    for y in range(2, 30):
        for x in range(2, 46):
            val = max(1.0 - (((x - lx) / lrx) ** 2 + ((y - ly) / lry) ** 2) for lx, ly, lrx, lry in lobes)
            # Subtle deterministic edge scallop
            wobble = (((x * 13 + y * 7) % 11) - 5) * 0.018
            if val + wobble <= 0.0:
                continue

            # Smooth transition from compacted earthy logging pad (left) to grey quarry grit pad (right)
            blend = (x - 16) / 16.0 + (((x * 5 + y * 9) % 7) - 3) * 0.06
            h = (x * 17 + y * 23) % 13

            if val + wobble < 0.14:
                # Calm outer earth/grit rim (no dark outline on walkable floor decal!)
                col = soi[2] if blend < 0.45 else pav[2]
            elif blend < 0.35:
                # Left compacted logging earth
                if h in (0, 1):
                    col = ear[2]
                elif h in (2, 3, 4):
                    col = soi[3]
                else:
                    col = ear[1]
            elif blend < 0.75:
                # Center mixed earth & quarry grit
                col = flg[2] if h < 6 else ear[1]
            else:
                # Right compacted stonemason quarry grit
                if h in (0, 1):
                    col = flg[3]
                elif h in (2, 3, 4):
                    col = pav[2]
                else:
                    col = flg[2]
            c.px(x, y, col)

    # --- 1) Flush Worn Timber Sleeper Plank Embedded in Left Logging Earth (x=8..21, y=12..16) ---
    c.rect(8, 12, 21, 16, wod[2])
    c.rect(9, 13, 20, 15, flw[2])
    c.hline(9, 19, 13, flw[3])
    c.hline(10, 18, 14, wod[3])
    c.px(12, 14, flw[4])
    c.px(17, 13, ced[3])

    # Curled pale cedar wood-shavings (kannakuzu) & wood chips strewn calmly across left/center
    shaving_curls = [
        # (x, y, col_hi, col_mid)
        (7, 9, ced[4], flw[3]),
        (11, 8, cha[5], flw[3]),
        (15, 9, ced[4], flw[2]),
        (19, 10, flw[4], ear[3]),
        (6, 15, flw[4], ear[2]),
        (10, 18, cha[5], flw[3]),
        (14, 19, ced[4], flw[3]),
        (18, 18, flw[4], flw[2]),
        (22, 15, ced[4], ear[3]),
        (21, 22, flw[4], ear[2]),
        (12, 22, ced[3], ear[3]),
        (16, 24, flw[3], ear[2]),
        (24, 12, flw[3], ear[2]),
    ]
    for sx, sy, c_hi, c_mid in shaving_curls:
        c.px(sx, sy, c_hi)
        c.px(sx + 1, sy, c_mid)
        c.px(sx + 1, sy + 1, c_hi)
    # Single-pixel scattered sawdust flecks
    for fx, fy in ((9, 11), (13, 17), (17, 21), (8, 20), (23, 19), (20, 8), (25, 16)):
        c.px(fx, fy, ear[4] if (fx + fy) % 2 == 0 else flw[3])

    # --- 2) Flush Half-Buried Granite Dressing Slab & Chiseled Stone Spalls on Right (x=26..42) ---
    # Flat embedded granite work slab (x=28..38, y=13..19)
    c.poly([(28, 15), (31, 13), (38, 14), (39, 18), (35, 19), (28, 18)], flg[1])
    c.poly([(29, 15), (31, 14), (37, 14), (38, 17), (35, 18), (29, 17)], stn[3])
    c.hline(30, 36, 14, stn[4])
    # Subtle mason's wedge-mark ticks on embedded slab
    c.px(32, 16, flg[2])
    c.px(35, 16, flg[2])

    # Chiseled pale granite dust drifts & small flat stone spalls
    stone_spalls = [
        (27, 9, stn[4], flg[3]),
        (33, 8, stn[4], stn[3]),
        (38, 10, flg[4], flg[3]),
        (26, 21, stn[4], flg[3]),
        (31, 21, flg[4], stn[3]),
        (36, 22, stn[4], flg[3]),
        (40, 16, flg[4], pav[3]),
        (34, 24, stn[3], flg[2]),
        (28, 24, flg[3], pav[3]),
    ]
    for gx, gy, g_hi, g_mid in stone_spalls:
        c.px(gx, gy, g_hi)
        c.px(gx + 1, gy, g_mid)
    for dx_p, dy_p in ((30, 11), (36, 12), (41, 13), (27, 17), (39, 20), (32, 23), (41, 19)):
        c.px(dx_p, dy_p, stn[3] if (dx_p + dy_p) % 2 == 0 else flg[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w03-min-kiln", 4, 3, "Class A", make_min_kiln),
    ("se-w03-min-cart", 3, 2, "Class A", make_min_cart),
    ("se-w03-min-prop", 4, 3, "Class A", make_min_prop),
    ("se-w03-min-logs", 4, 2, "Class A", make_min_logs),
    ("se-w03-min-saw", 3, 2, "Class A", make_min_saw),
    ("se-w03-min-pan", 3, 2, "Class A", make_min_pan),
    ("se-w03-min-quar", 3, 2, "Class A", make_min_quar),
    ("se-w03-min-crn", 3, 4, "Class A", make_min_crn),
    ("se-w03-min-sack", 2, 2, "Class A", make_min_sack),
    ("se-w03-min-chip", 3, 2, "Class C (decal)", make_min_chip),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 320, 348
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se03_shrine_temple_garden - Batch se03_b07 Mine, Quarry, Charcoal Kiln & Logging (4x QA + 1x | sengoku-edo.json)",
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
        stage_y = y0 + 12 + (264 - sp4.height) // 2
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

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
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
