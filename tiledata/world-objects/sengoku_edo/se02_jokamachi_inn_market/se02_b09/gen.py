#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se02_b09.

World: sengoku_edo / Category: se02_jokamachi_inn_market / Batch: se02_b09
Title: 에도 서민 골목(나가야)·우물가·방화수·빨래 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
"""
from __future__ import annotations

import json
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


def draw_foliage_puffs(
    c: Canvas,
    lobes: list[tuple[float, float, float, float]],
    ramp: list[tuple[int, int, int, int]],
    accent_ramp: list[tuple[int, int, int, int]] | None = None,
) -> None:
    """Render organic, irregular, multi-lobed foliage clusters with top-left lighting.

    lobes: list of (cx, cy, rx, ry) overlapping sub-puffs forming an asymmetric silhouette.
    """
    acc = accent_ramp if accent_ramp is not None else ramp
    # 1. Deep shadow base silhouette across all overlapping lobes
    for cx, cy, rx, ry in lobes:
        c.ellipse(cx, cy + 0.6, rx, ry, ramp[0])
        c.ellipse(cx, cy, rx, ry, ramp[1])

    # 2. Mid-dark and mid-bright interior leaf clusters shifted toward top-left
    for idx, (cx, cy, rx, ry) in enumerate(lobes):
        c.ellipse(cx - 0.35, cy - 0.35, max(1.0, rx - 0.7), max(1.0, ry - 0.6), ramp[2])
        if rx >= 2.2 and ry >= 1.8:
            c.ellipse(
                cx - 0.7,
                cy - 0.6,
                max(1.0, rx * 0.65),
                max(1.0, ry * 0.62),
                acc[3] if idx % 2 == 0 else ramp[3],
            )
        # Carve tiny dark leaf-crevice notches between overlapping lobes
        if idx > 0:
            px_n = int(round(cx + rx * 0.45))
            py_n = int(round(cy + ry * 0.35))
            c.px(px_n, py_n, ramp[0])

    # 3. Sunlit top-left leaf puffs & crisp 2px leaf-tip highlights (no single-px noise)
    for idx, (cx, cy, rx, ry) in enumerate(lobes):
        hx = int(round(cx - rx * 0.35))
        hy = int(round(cy - ry * 0.38))
        c4 = acc[4] if (idx % 2 == 1 and len(acc) > 4) else ramp[4]
        c5 = acc[5] if (idx % 2 == 1 and len(acc) > 5) else ramp[5]
        c.px(hx, hy, c4)
        c.px(hx + 1, hy, c4)
        c.px(hx, hy + 1, c4)
        if rx >= 2.4:
            c.px(hx, hy, c5)
            c.px(hx + 1, hy, c5)


# ---------------------------------------------------------------------------
# 1. se-w02-aly-well (3x3 = 48x48, Class A)
# 골목 공동 우물(이도)·나무 빨래판·물통
# Communal square-timber Edo alley well surrounded by cedar wash tubs and laundry board.
# ---------------------------------------------------------------------------
def make_aly_well() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ced = R["cedar"]
    wd = R["wood"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    stn = R["stone"]
    flg = R["flagstone"]
    gls = R["glass"]
    til = R["tile"]
    mos = R["moss"]
    yel = R["yellow"]
    cha = R["cha"]
    whi = R["white"]
    nav = R["navy"]
    stl = R["steel"]
    asp = R["asphalt"]

    # --- 1) Damp Stone Alley Well Apron (nagashi-ba flagstones, x=3..44, y=23..46) ---
    c.ellipse(24, 35, 21.0, 11.2, asp[0])
    c.ellipse(24, 34.5, 20.0, 10.4, flg[1])
    for sy in range(25, 45):
        for sx in range(4, 44):
            dx = (sx - 24.0) / 19.8
            dy = (sy - 34.5) / 10.0
            if dx * dx + dy * dy <= 1.0:
                col = flg[3] if (sx + sy) % 7 < 4 else stn[3]
                if sy > 39:
                    col = flg[2]
                if sx < 14 and sy < 32:
                    col = stn[4]
                # Mortar stone joints
                if sy in (29, 35, 40) or (sx in (12, 22, 33) and sy % 2 == 0):
                    col = flg[0]
                c.px(sx, sy, col)

    # Splashed damp water sheen & moss pockets on flagstones
    c.ellipse(21, 38, 6.5, 2.3, til[1])
    c.ellipse(20, 38, 4.5, 1.4, gls[2])
    c.hline(18, 21, 38, gls[4])
    for mx, my in ((9, 28), (10, 29), (37, 29), (38, 30), (26, 36), (27, 36)):
        c.px(mx, my, mos[2])
        c.px(mx + 1, my, mos[3])

    # --- 2) Square Interlocked Timber Edo Well Crib (Ido-gawa, x=11..36, y=6..36) ---
    # Cast shadow on stone apron around well base
    c.rect(12, 34, 37, 36, asp[0])

    # Front vertical plank crib wall (x=13..34, y=18..34)
    c.rect(13, 18, 34, 34, dwd[1])
    for tier_idx, (ty0, ty1) in enumerate(((19, 23), (24, 28), (29, 33))):
        base_c = ced[3] if tier_idx == 0 else (ced[2] if tier_idx == 1 else wd[2])
        hi_c = ced[4] if tier_idx == 0 else (ced[3] if tier_idx == 1 else wd[3])
        sh_c = wd[2] if tier_idx < 2 else wd[1]
        c.rect(14, ty0, 33, ty1, base_c)
        c.hline(14, 28, ty0, hi_c)
        # Right-side receding vertical plank shading
        c.rect(29, ty0, 33, ty1, sh_c)
        c.hline(13, 34, ty1 + 1, dwd[0])
        # Vertical plank grain seams
        for vx in (18, 24, 29):
            c.vline(vx, ty0, ty1, dwd[1])

    # Protruding interlocked log-join corners (iguchi-gumi) on left & right edges
    for ty0 in (19, 24, 29):
        c.rect(11, ty0, 13, ty0 + 3, ced[3])
        c.hline(11, 13, ty0, ced[5])
        c.hline(11, 13, ty0 + 3, wd[1])
        c.rect(34, ty0, 36, ty0 + 3, wd[2])
        c.hline(34, 36, ty0, ced[3])
        c.hline(34, 36, ty0 + 3, dwd[0])

    # Iron corner straps & damp green moss creeping up bottom planks
    for ry in (20, 26, 31):
        c.rect(14, ry, 15, ry + 1, stl[2])
        c.px(14, ry, stl[4])
        c.rect(32, ry, 33, ry + 1, stl[1])
    for mx in range(14, 34):
        if mx % 3 != 0:
            c.px(mx, 33, mos[1] if mx > 26 else mos[2])
        if mx in (15, 16, 21, 22, 27):
            c.px(mx, 32, mos[3])

    # 3/4 Top Square Coping Rim Frame (x=11..36, y=6..18)
    c.rect(12, 6, 35, 18, dwd[0])
    # Top-back horizontal beam (y=7..9) with protruding ends (x=11..36)
    c.rect(11, 7, 36, 9, ced[5])
    c.hline(11, 34, 7, ced[6])
    c.hline(11, 36, 9, ced[3])
    # Front horizontal coping beam (y=16..18) with protruding ends
    c.rect(11, 16, 36, 18, ced[4])
    c.hline(11, 33, 16, ced[6])
    c.hline(11, 36, 18, wd[2])
    # Left & right transverse coping beams (x=12..15, x=32..35, y=6..18)
    c.rect(12, 6, 15, 18, fwd[4])
    c.vline(12, 6, 18, ced[6])
    c.vline(15, 9, 16, wd[2])
    c.rect(32, 6, 35, 18, fwd[3])
    c.vline(32, 9, 16, wd[1])
    c.vline(35, 6, 18, wd[2])

    # Deep Well Shaft Interior & Glistening Water (x=16..31, y=10..15)
    c.rect(16, 10, 31, 12, dwd[0])
    c.hline(16, 31, 11, wd[1])
    c.rect(16, 13, 31, 15, gls[0])
    c.rect(17, 13, 29, 15, gls[1])
    c.hline(18, 25, 14, gls[3])
    c.hline(20, 23, 14, gls[5])
    c.px(26, 15, gls[4])

    # --- 3) Tsurube Wooden Well Bucket, Coiled Rope & Bamboo Ladle on Rim ---
    # Coiled hemp rope on right coping corner (x=25..30, y=15..18)
    c.hline(25, 29, 16, yel[3])
    c.hline(26, 30, 17, cha[5])
    c.px(26, 16, yel[4])
    c.vline(27, 18, 22, yel[2])
    c.px(27, 20, yel[4])

    # Wooden draw-bucket perched on back-right well corner (x=27..35, y=2..11)
    c.rect(28, 4, 34, 11, dwd[0])
    c.rect(28, 5, 34, 10, fwd[3])
    c.vline(29, 5, 10, fwd[5])
    c.vline(33, 5, 10, wd[2])
    c.hline(28, 34, 7, cha[4])  # bamboo hoop
    c.hline(28, 34, 9, cha[3])  # lower bamboo hoop
    # Bucket water top
    c.rect(28, 3, 34, 4, ced[5])
    c.hline(29, 33, 4, gls[4])
    c.px(30, 4, gls[6])
    # Wooden crossbar & iron bail arch above bucket
    c.hline(28, 34, 2, wd[2])
    c.px(31, 1, stl[4])
    c.px(31, 2, stl[5])

    # Long bamboo water ladle (hishaku) resting diagonally on left rim (x=10..21, y=9..16)
    c.line(10, 14, 19, 11, yel[4])
    c.line(10, 15, 19, 12, cha[4])
    c.rect(18, 9, 21, 12, ced[4])
    c.rect(19, 10, 20, 11, gls[4])
    c.px(18, 9, ced[6])

    # --- 4) Foreground-Left Cedar Wash Tub (Tarai) & Ribbed Washboard (x=2..19, y=25..45) ---
    c.ellipse(10.5, 40.5, 8.5, 4.2, asp[0])
    # Tub front curved wooden staves (y=35..43)
    c.ellipse(10.5, 39.2, 8.0, 4.0, wd[1])
    c.rect(3, 35, 18, 40, ced[3])
    for tx in range(3, 19):
        if tx in (3, 18):
            c.vline(tx, 35, 40, dwd[1])
        elif tx < 9:
            c.vline(tx, 35, 41, ced[4] if tx % 2 == 0 else ced[3])
        elif tx > 14:
            c.vline(tx, 35, 41, wd[2])
        else:
            c.vline(tx, 35, 42, ced[3] if tx % 3 != 0 else wd[3])
    # Braided golden bamboo tub hoops
    c.hline(4, 17, 38, yel[3])
    c.hline(5, 13, 38, yel[4])
    c.hline(5, 16, 41, cha[4])

    # 3/4 Elliptical open top of wash tub filled with soapy water
    c.ellipse(10.5, 34.5, 8.0, 3.6, ced[5])
    c.ellipse(10.5, 34.6, 6.8, 2.7, gls[3])
    c.ellipse(10.0, 34.4, 5.2, 1.9, gls[4])
    # Foamy white soap suds clusters
    for sx, sy in ((8, 34), (9, 34), (12, 35), (13, 35), (14, 34), (11, 33)):
        c.px(sx, sy, whi[5])
    c.px(9, 33, whi[6])
    c.px(13, 34, whi[6])

    # Slanted ribbed wooden washboard (sentaku-ita) leaning out of tub (x=4..11, y=26..35)
    for step in range(9):
        wy = 26 + step
        wx0 = 4 + (step // 3)
        wx1 = wx0 + 5
        c.px(wx0, wy, wd[2])
        c.px(wx1, wy, dwd[1])
        rib_col = fwd[5] if step % 2 == 0 else wd[3]
        c.hline(wx0 + 1, wx1 - 1, wy, rib_col)
    c.hline(4, 9, 26, ced[6])

    # Wet indigo cotton cloth draped over front-right rim of wash tub (x=13..17, y=36..42)
    c.rect(14, 36, 17, 41, nav[2])
    c.vline(14, 36, 40, nav[4])
    c.px(15, 36, nav[5])
    c.px(16, 39, whi[5])

    # --- 5) Foreground-Right Smaller Cedar Water Pail (Teoke, x=35..44, y=31..43) ---
    c.ellipse(39.5, 42.0, 4.8, 2.0, asp[0])
    c.rect(36, 35, 43, 41, ced[3])
    c.vline(36, 35, 41, dwd[1])
    c.vline(37, 35, 41, ced[5])
    c.vline(42, 35, 41, wd[2])
    c.vline(43, 35, 41, dwd[1])
    c.hline(37, 42, 42, ced[2])
    c.hline(36, 43, 38, yel[3])
    c.hline(37, 40, 38, yel[4])
    # Top water surface & wooden crossbar handle
    c.ellipse(39.5, 34.5, 4.0, 1.8, ced[5])
    c.ellipse(39.5, 34.5, 2.8, 1.1, gls[4])
    c.px(39, 34, gls[6])
    c.vline(37, 31, 34, wd[3])
    c.vline(42, 31, 34, wd[2])
    c.hline(36, 43, 31, ced[5])

    return c


# ---------------------------------------------------------------------------
# 2. se-w02-aly-wash (3x3 = 48x48, Class A)
# 대나무 장대 걸린 기모노·천 빨래 건조대
# Wooden alley drying posts strung with bamboo poles holding indigo and white kimono.
# ---------------------------------------------------------------------------
def make_aly_wash() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ced = R["cedar"]
    wd = R["wood"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    stn = R["stone"]
    yel = R["yellow"]
    cha = R["cha"]
    mid = R["midori"]
    nav = R["navy"]
    blu = R["blue"]
    whi = R["white"]
    crm = R["cream"]
    aka = R["aka"]
    red = R["red"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # Ground contact shadows under posts, hanging kimono sway, and laundry basket
    c.rect(2, 43, 12, 45, asp[0])
    c.rect(35, 43, 45, 45, asp[0])
    c.ellipse(23.5, 43.5, 9.5, 2.6, asp[0])

    # --- 1) Left & Right Monohoshi-dai Cedar Drying Posts & Stone-Weighted Bases ---
    for px0 in (5, 40):
        bx0 = px0 - 3
        # Rear cross-foot (3/4 depth)
        c.rect(bx0 + 1, 38, bx0 + 8, 40, wd[2])
        c.hline(bx0 + 1, bx0 + 7, 38, ced[4])
        # Smooth grey river ballast stone weighing down the rear foot
        c.ellipse(bx0 + 6.5, 37.5, 2.4, 1.6, stn[2])
        c.ellipse(bx0 + 6.2, 37.2, 1.6, 1.0, stn[4])
        c.px(bx0 + 6, 37, stn[5])
        # Front cross-foot
        c.rect(bx0, 42, bx0 + 8, 44, wd[1])
        c.hline(bx0, bx0 + 7, 42, ced[4])
        c.hline(bx0, bx0 + 8, 43, ced[2])
        # Connecting side timber & diagonal knee braces
        c.rect(px0, 38, px0 + 2, 43, wd[3])
        c.line(px0 - 2, 42, px0, 36, wd[3])
        c.line(px0 + 4, 42, px0 + 2, 36, wd[2])

        # Tall vertical square cedar post (y=5..42)
        c.rect(px0, 5, px0 + 2, 42, wd[2])
        c.vline(px0, 5, 42, ced[5])
        c.vline(px0 + 1, 5, 42, ced[3])
        c.vline(px0 + 2, 5, 42, dwd[1])
        c.hline(px0, px0 + 2, 5, ced[6])

        # Angled 3/4 cross-arm support bar (ude-ki) holding rear (y=8) & front (y=14) poles
        c.line(px0 - 2, 8, px0 + 3, 15, wd[2])
        c.line(px0 - 2, 7, px0 + 3, 14, ced[4])
        c.px(px0 - 2, 8, dwd[1])
        c.px(px0 + 3, 15, dwd[1])

    # --- 2) Rear Jointed Green-Gold Bamboo Pole (y=7..8) ---
    c.hline(1, 46, 7, mid[5])
    c.hline(1, 46, 8, mid[3])
    for jx in (4, 13, 23, 33, 43):
        c.vline(jx, 7, 8, mid[2])
        c.px(jx + 1, 7, yel[4])

    # --- 3) Spread-Sleeved Indigo Cotton Kimono / Yukata on Rear Pole (x=9..32, y=6..36) ---
    # Sleeves threaded straight along the rear bamboo pole (x=9..32, y=6..16)
    c.rect(9, 6, 32, 15, nav[0])
    c.rect(10, 7, 31, 14, nav[2])
    c.hline(10, 17, 6, nav[4])
    c.hline(24, 31, 6, nav[4])
    # Hanging sleeve cuffs (tamoto pouches) on left (x=9..14) and right (x=27..32)
    c.rect(9, 7, 14, 17, nav[0])
    c.rect(10, 7, 13, 16, nav[3])
    c.vline(10, 7, 15, nav[4])
    c.rect(27, 7, 32, 17, nav[0])
    c.rect(28, 7, 31, 16, nav[2])
    c.vline(31, 7, 16, nav[1])

    # Main kimono body hanging vertically (x=14..27, y=10..35)
    c.rect(14, 10, 27, 35, nav[0])
    c.rect(15, 10, 26, 34, nav[2])
    # Soft vertical cloth folds & top-left sunlit fabric sheen
    c.vline(15, 11, 33, nav[4])
    c.vline(16, 11, 33, nav[3])
    c.vline(19, 15, 34, nav[1])
    c.vline(21, 15, 34, nav[3])
    c.vline(24, 12, 34, nav[1])
    # Slight wave at bottom hem (y=34..35)
    c.px(14, 35, None)
    c.px(27, 35, None)
    c.hline(16, 19, 35, nav[3])
    c.hline(22, 25, 34, nav[3])

    # Crisp white cotton collar (eri) overlapping in classic V-neck (x=18..23, y=7..15)
    c.line(18, 7, 21, 14, whi[5])
    c.line(23, 7, 20, 14, whi[4])
    c.px(20, 15, whi[3])
    c.hline(19, 22, 7, nav[0])  # back neck opening shadow

    # Traditional Edo white shibori / kasuri diamond pattern across indigo kimono
    for kx, ky in (
        (11, 11),
        (12, 14),
        (16, 18),
        (17, 25),
        (16, 31),
        (22, 20),
        (23, 28),
        (25, 17),
        (25, 32),
        (29, 12),
    ):
        c.px(kx, ky, whi[5])
        c.px(kx + 1, ky, blu[4])
        c.px(kx, ky + 1, blu[4])

    # --- 4) Front Lower Golden Bamboo Pole (y=13..14, shifted forward in 3/4!) ---
    c.hline(2, 46, 13, yel[4])
    c.hline(2, 46, 14, cha[4])
    for jx in (7, 16, 26, 36, 44):
        c.vline(jx, 13, 14, cha[2])
        c.px(jx + 1, 13, yel[5])

    # --- 5) Towels & Terracotta Cloth Hanging from Front Bamboo Pole ---
    # (a) Crisp white tenugui hand towel on front-left (x=9..15, y=13..26), overlapping kimono
    c.rect(9, 13, 15, 26, crm[1])
    c.rect(10, 13, 14, 25, whi[5])
    c.hline(10, 14, 13, whi[6])
    c.vline(10, 13, 24, whi[6])
    c.vline(14, 14, 25, crm[3])
    # Dyed blue Edo wave/spiral motif & red seal stamp on towel
    c.hline(11, 13, 18, blu[3])
    c.px(11, 19, blu[4])
    c.px(13, 19, blu[2])
    c.hline(11, 13, 20, blu[3])
    c.px(13, 23, red[3])
    # Decorative tenugui frayed fringe bottom
    for fx in (10, 12, 14):
        c.px(fx, 26, crm[4])

    # (b) Warm persimmon-striped cotton haori/obi cloth on front-right (x=28..37, y=13..31)
    c.rect(28, 13, 37, 31, aka[1])
    c.rect(29, 13, 36, 30, aka[4])
    c.hline(29, 36, 13, aka[6])
    for sx in range(29, 37):
        if sx in (31, 34):
            c.vline(sx, 14, 30, crm[4])
            c.px(sx, 13, whi[5])
        elif sx == 29:
            c.vline(sx, 13, 29, aka[5])
        elif sx in (33, 36):
            c.vline(sx, 14, 30, aka[2])

    # (c) Small sky-blue washcloth draped near right post (x=38..41, y=13..22)
    c.rect(38, 13, 41, 22, blu[1])
    c.rect(38, 13, 40, 21, blu[4])
    c.hline(38, 40, 13, blu[5])
    c.vline(38, 13, 20, blu[5])

    # --- 6) Woven Bamboo Laundry Basket (Kago) Beneath Rack (x=16..30, y=36..44) ---
    c.ellipse(23.0, 41.5, 6.8, 3.0, cha[2])
    c.rect(17, 38, 29, 42, cha[3])
    for by in range(38, 43):
        for bx in range(17, 30):
            if bx in (17, 29):
                c.px(bx, by, cha[1])
            elif (bx + by) % 2 == 0:
                c.px(bx, by, yel[3] if bx < 24 else cha[4])
            else:
                c.px(bx, by, cha[5] if bx < 22 else cha[2])
    # Basket 3/4 rim & folded fresh pink + white laundry inside
    c.ellipse(23.0, 38.0, 6.5, 2.2, yel[4])
    c.ellipse(21.5, 37.5, 3.5, 1.5, whi[5])
    c.hline(20, 23, 37, whi[6])
    c.ellipse(25.0, 37.8, 2.8, 1.3, pnk[3])
    c.hline(24, 26, 37, pnk[4])

    return c


# ---------------------------------------------------------------------------
# 3. se-w02-aly-fire (3x2 = 48x32, Class A)
# 화재 대비 방화수 통(텐스이오케)·사다리
# Tall hooped wooden rainwater fire-prevention barrel beside a propped bamboo fire ladder.
# ---------------------------------------------------------------------------
def make_aly_fire() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wd = R["wood"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    stn = R["stone"]
    gls = R["glass"]
    yel = R["yellow"]
    cha = R["cha"]
    mid = R["midori"]
    kin = R["kinari"]
    ink = R["ink"]
    red = R["red"]
    whi = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow across barrel, fire bucket, and ladder feet
    c.rect(3, 28, 44, 30, asp[0])
    c.hline(5, 42, 31, asp[1])

    # --- 1) Twin Cut-Granite Foundation Blocks Beneath Barrel (x=4..22, y=26..29) ---
    for sx0 in (5, 16):
        c.rect(sx0, 26, sx0 + 5, 29, stn[1])
        c.rect(sx0, 26, sx0 + 4, 28, stn[3])
        c.hline(sx0, sx0 + 4, 26, stn[5])

    # --- 2) Tall Hooped Edo Tensuioke Fire-Water Barrel (x=4..22, y=4..27) ---
    # Slightly tapered cylindrical coopered cedar body (y=7..26)
    for by in range(7, 27):
        taper = 1 if by >= 22 else 0
        x0 = 4 + taper
        x1 = 22 - taper
        for bx in range(x0, x1 + 1):
            if bx == x0 or bx == x1:
                col = dwd[0]
            elif bx <= x0 + 2:
                col = ced[3]
            elif bx <= x0 + 6:
                col = ced[4] if bx != x0 + 4 else ced[5]
            elif bx <= x0 + 11:
                col = ced[2] if (bx - x0) % 3 != 0 else wd[3]
            elif bx <= x1 - 3:
                col = wd[2]
            else:
                col = wd[1]
            # Vertical stave seams every 3px
            if bx not in (x0, x1) and (bx - 4) % 3 == 0 and by % 2 == 0:
                col = wd[1] if bx < 16 else dwd[1]
            c.px(bx, by, col)

    # Bottom curved stave rim (y=26..27)
    c.hline(6, 20, 27, dwd[0])
    c.hline(7, 17, 26, wd[2])

    # Three thick braided bamboo / iron barrel hoops (y=11..12, y=18..19, y=23..24)
    for hy, taper in ((11, 0), (18, 0), (23, 1)):
        hx0, hx1 = 4 + taper, 22 - taper
        c.hline(hx0, hx1, hy, cha[5])
        c.hline(hx0 + 2, hx0 + 8, hy, yel[4])
        c.hline(hx1 - 4, hx1 - 1, hy, cha[2])
        c.hline(hx0, hx1, hy + 1, cha[2])
        c.px(hx0, hy, dwd[0])
        c.px(hx1, hy, dwd[0])

    # Traditional Edo white fire-prevention plaque/emblem ("水" / fire mark) on barrel front
    c.rect(10, 13, 16, 17, wd[1])
    c.rect(11, 13, 15, 17, kin[5])
    c.px(11, 17, kin[3])
    c.px(15, 17, kin[3])
    # Crisp brush-ink "水" / "火" glyph strokes inside white plaque
    c.vline(13, 14, 16, ink[0])
    c.px(11, 15, ink[0])
    c.px(12, 14, red[2])
    c.px(14, 14, red[2])
    c.px(15, 15, ink[0])

    # 3/4 Elliptical Open Top Rim Brimming with Reflective Rainwater (y=4..9)
    c.ellipse(13.0, 6.8, 9.0, 3.2, dwd[1])
    c.ellipse(13.0, 6.7, 8.3, 2.7, ced[5])
    c.ellipse(13.0, 6.9, 7.2, 2.0, gls[1])
    c.ellipse(12.6, 6.9, 5.8, 1.5, gls[3])
    c.hline(9, 14, 6, gls[5])
    c.hline(10, 12, 6, gls[6])
    c.hline(8, 16, 4, ced[6])

    # --- 3) Center Edo Hikeshi Fire Bucket (Hi-oke) Ready Beside Barrel (x=23..31, y=18..29) ---
    c.rect(24, 21, 30, 28, dwd[0])
    c.rect(25, 21, 29, 27, fwd[3])
    c.vline(25, 21, 27, fwd[5])
    c.vline(29, 21, 27, wd[2])
    # Red-and-white Edo fire-brigade identification band around bucket
    c.hline(24, 30, 24, whi[5])
    c.hline(24, 30, 25, red[3])
    c.px(25, 25, red[4])
    c.hline(24, 30, 27, kur[2])
    # Bucket top rim, water, and rope handle
    c.ellipse(27.0, 20.5, 3.3, 1.4, ced[5])
    c.hline(26, 28, 20, gls[4])
    c.px(25, 19, yel[3])
    c.hline(26, 28, 18, yel[4])
    c.px(29, 19, cha[4])

    # --- 4) Propped Edo Bamboo Fire-Watch Ladder (Hashigo) & Tobiguchi Pike (x=31..46, y=1..29) ---
    # Cast shadow / rear slant indicator
    c.line(35, 3, 32, 28, asp[1])
    c.line(44, 3, 41, 28, asp[1])

    # Five horizontal bamboo rungs tied between the twin slanted rails
    for ry, rx_off in ((5, 3), (10, 2), (15, 2), (20, 1), (25, 0)):
        lx = 33 + rx_off
        rx = 41 + rx_off
        c.hline(lx, rx, ry, yel[4])
        c.hline(lx, rx, ry + 1, cha[4])

    # Left & right seasoned green-gold bamboo ladder side rails (slanted 3px over 27px height)
    for base_x in (33, 41):
        for ly in range(2, 29):
            shift = (28 - ly) // 8
            rx_cur = base_x + shift
            c.px(rx_cur, ly, yel[5] if ly % 6 != 0 else cha[2])
            c.px(rx_cur + 1, ly, mid[5] if ly % 6 != 0 else cha[1])
            c.px(rx_cur + 2, ly, dwd[1])
        # Black hemp lashing knots where rungs meet rails
        for ry, rx_off in ((5, 3), (10, 2), (15, 2), (20, 1), (25, 0)):
            kx = base_x + rx_off
            c.rect(kx, ry, kx + 1, ry + 1, kur[1])

    # Fireman's long Tobiguchi iron-beaked pike pole propped alongside (x=30..33, y=2..28)
    c.line(32, 5, 30, 28, cha[5])
    c.line(33, 5, 31, 28, wd[2])
    # Gleaming steel collar & curved fire-hook beak at top (y=2..5)
    c.rect(32, 2, 33, 5, stl[3])
    c.px(32, 2, stl[6])
    c.px(31, 3, stl[5])
    c.px(30, 4, stl[4])
    c.px(34, 3, stl[4])

    return c


# ---------------------------------------------------------------------------
# 4. se-w02-aly-plan (3x2 = 48x32, Class A)
# 처마 밑 나팔꽃·분재 화분 놓인 나무 선반
# Tiered rustic alley flower shelf blooming with blue morning glories and clay pots.
# ---------------------------------------------------------------------------
def make_aly_plan() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wd = R["wood"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    brk = R["brick"]
    soi = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    blu = R["blue"]
    nav = R["navy"]
    til = R["tile"]
    tel = R["teal"]
    pnk = R["pink"]
    whi = R["white"]
    yel = R["yellow"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow across flower stand & side stool/watering jug
    c.rect(2, 28, 45, 30, asp[0])

    # --- 1) Two-Tiered Rustic Cedar Flower Shelf (Hana-dai, x=3..35, y=13..29) ---
    # Rear & front trestle legs
    for lx in (5, 18, 31):
        c.rect(lx, 17, lx + 2, 29, wd[1])
        c.vline(lx, 17, 29, wd[3])
    c.hline(5, 33, 26, wd[1])  # lower cross stretcher

    # Upper rear shelf plank (x=4..34, y=13..16)
    c.rect(4, 13, 34, 15, ced[4])
    c.hline(4, 33, 13, ced[6])
    c.hline(4, 34, 16, wd[2])
    c.px(4, 13, dwd[1])
    c.px(34, 16, dwd[0])

    # Lower stepped front shelf plank (x=2..35, y=20..23)
    c.rect(2, 20, 35, 22, fwd[4])
    c.hline(2, 34, 20, ced[6])
    c.hline(2, 35, 23, wd[2])
    c.hline(2, 35, 24, dwd[1])
    for vx in (11, 21, 29):
        c.vline(vx, 20, 22, wd[3])

    # Front short legs under lower stepped shelf (y=24..29)
    for lx in (3, 17, 32):
        c.rect(lx, 24, lx + 2, 29, wd[2])
        c.vline(lx, 24, 29, ced[4])

    # --- 2) Upper-Left Cobalt Ceramic Pot & Trellised Blue Morning Glories (x=5..16, y=1..14) ---
    # Glazed dark-blue clay pot (x=7..14, y=10..14)
    c.rect(8, 11, 13, 14, nav[1])
    c.rect(8, 11, 12, 13, til[3])
    c.vline(8, 11, 13, til[5])
    c.hline(7, 14, 10, til[5])
    c.hline(8, 13, 10, soi[1])
    # Slender bamboo hoop trellis (andon-zukuri) rising from pot
    c.vline(8, 3, 10, yel[3])
    c.vline(13, 3, 10, cha[4])
    c.hline(8, 13, 4, yel[4])
    c.hline(8, 13, 7, yel[3])

    # Organic irregular clustered multi-lobed puffs of morning-glory foliage
    draw_foliage_puffs(
        c,
        [
            (8.2, 6.8, 3.0, 2.4),
            (11.8, 5.2, 3.4, 2.6),
            (13.6, 8.0, 2.8, 2.3),
            (9.8, 3.6, 2.8, 2.2),
            (10.5, 8.6, 3.0, 2.0),
        ],
        fol,
        grn,
    )
    # Vivid blue Asagao trumpet blossoms with crisp white star throats
    for fx, fy in ((8, 4), (13, 5), (10, 8)):
        c.rect(fx - 1, fy - 1, fx + 1, fy + 1, blu[3])
        c.px(fx - 1, fy - 1, blu[5])
        c.px(fx, fy - 1, blu[4])
        c.px(fx + 1, fy + 1, blu[1])
        c.px(fx, fy, whi[6])

    # --- 3) Upper-Right Sculpted Dwarf Pine Bonsai in Celadon Tray (x=23..34, y=2..14) ---
    # Shallow rectangular celadon stoneware bonsai tray (x=24..33, y=11..14)
    c.rect(24, 12, 33, 14, tel[1])
    c.rect(25, 12, 32, 13, tel[3])
    c.hline(24, 33, 11, tel[4])
    c.hline(25, 32, 11, soi[2])
    c.px(25, 14, dwd[1])
    c.px(32, 14, dwd[1])
    # Gnarled twisted aged pine trunk & branches
    c.line(28, 11, 27, 8, wd[3])
    c.line(29, 11, 28, 7, wd[1])
    c.line(27, 8, 25, 7, cha[4])
    c.line(28, 7, 31, 6, wd[2])
    c.px(28, 5, cha[4])
    # Asymmetric multi-lobed pine needle cloud pads
    draw_foliage_puffs(
        c,
        [
            (25.2, 6.8, 2.9, 1.9),
            (31.4, 6.2, 3.0, 1.9),
            (28.3, 3.8, 3.5, 2.1),
            (26.6, 4.4, 2.4, 1.7),
        ],
        fol,
        mid,
    )

    # --- 4) Lower-Left Terracotta Pot withLush Leafy Herb & Pink Blossoms (x=3..12, y=13..21) ---
    c.rect(5, 18, 10, 21, brk[2])
    c.rect(5, 18, 9, 20, brk[4])
    c.vline(5, 18, 20, brk[5])
    c.hline(4, 11, 17, brk[5])
    c.hline(5, 10, 17, soi[1])
    draw_foliage_puffs(
        c,
        [
            (5.8, 15.2, 2.6, 2.0),
            (8.8, 14.6, 2.8, 2.2),
            (7.4, 13.4, 2.4, 1.9),
        ],
        grn,
        fol,
    )
    for px_b, py_b in ((6, 14), (9, 15)):
        c.rect(px_b, py_b, px_b + 1, py_b + 1, pnk[3])
        c.px(px_b, py_b, pnk[5])
        c.px(px_b + 1, py_b, whi[6])

    # --- 5) Lower-Center Terracotta Pot with Cascading Blue & Pink Morning Glories (x=14..26, y=8..21) ---
    c.rect(17, 17, 22, 21, brk[2])
    c.rect(17, 17, 21, 20, brk[4])
    c.vline(17, 17, 20, brk[6])
    c.hline(16, 23, 16, brk[5])
    c.hline(17, 22, 16, soi[1])
    # Bamboo stakes
    c.vline(17, 10, 16, yel[4])
    c.vline(22, 10, 16, cha[4])
    draw_foliage_puffs(
        c,
        [
            (17.2, 13.4, 3.0, 2.3),
            (21.6, 13.0, 3.1, 2.4),
            (19.5, 10.6, 3.3, 2.4),
            (16.0, 15.2, 2.2, 1.8),
        ],
        fol,
        grn,
    )
    # Morning-glory blooms (2 blue, 1 pink)
    for fx, fy, rmp in ((18, 11, blu), (22, 13, blu), (16, 14, pnk)):
        c.rect(fx - 1, fy - 1, fx + 1, fy + 1, rmp[3])
        c.px(fx - 1, fy - 1, rmp[5])
        c.px(fx + 1, fy + 1, rmp[1])
        c.px(fx, fy, whi[6])

    # Small trailing fern pot on lower-right shelf (x=27..33, y=15..21)
    c.rect(28, 18, 32, 21, cha[2])
    c.rect(28, 18, 31, 20, cha[4])
    c.hline(27, 33, 17, cha[5])
    draw_foliage_puffs(
        c,
        [
            (28.8, 15.8, 2.3, 1.7),
            (31.4, 16.0, 2.3, 1.8),
            (30.0, 14.8, 2.0, 1.6),
        ],
        mid,
        fol,
    )

    # --- 6) Ground Right: Low Wooden Block & Earthenware Watering Pitcher (x=36..45, y=18..29) ---
    c.rect(37, 24, 44, 29, wd[1])
    c.rect(37, 24, 43, 25, ced[4])
    c.hline(37, 43, 24, ced[5])
    # Spouted glazed stoneware watering jug (mizusashi)
    c.ellipse(40.5, 21.5, 2.8, 2.6, cha[2])
    c.ellipse(40.2, 21.2, 2.2, 2.0, cha[4])
    c.px(39, 20, cha[6])
    c.hline(39, 42, 19, cha[5])
    c.line(38, 21, 36, 19, cha[5])  # pouring spout on left
    c.px(43, 20, cha[3])  # ear handle on right
    c.px(43, 21, cha[2])

    return c


# ---------------------------------------------------------------------------
# 5. se-w02-aly-gate (4x3 = 64x48, Class A)
# 골목 입구 목재 기둥·야간 통행 목책문(기도)
# Traditional Edo neighborhood wooden security gate frame with side watchman shutter.
# ---------------------------------------------------------------------------
def make_aly_gate() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ced = R["cedar"]
    wd = R["wood"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    stn = R["stone"]
    flg = R["flagstone"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    kur = R["kuro"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    kin = R["kinari"]
    ink = R["ink"]
    stl = R["steel"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadow & stone threshold sill across entire gate footprint
    c.rect(2, 44, 61, 46, asp[0])
    c.rect(2, 41, 61, 44, flg[1])
    c.hline(2, 61, 41, stn[4])
    c.hline(19, 44, 42, stn[3])  # walkable stone threshold track under central portal
    for sx in (10, 22, 32, 42, 53):
        c.vline(sx, 41, 44, flg[0])

    # --- 1) Left Flanking Watchman Booth Wall (Ban'ya Shutter Wing, x=2..14, y=13..42) ---
    c.rect(2, 16, 14, 41, dwd[1])
    # Dark charred-cedar vertical plank siding
    for wx in range(3, 14):
        col = kur[2] if wx % 3 != 0 else dwd[0]
        if wx == 4 or wx == 8:
            col = dwd[3]
        c.vline(wx, 17, 40, col)
    c.hline(2, 14, 29, dwd[3])  # middle horizontal rail
    c.hline(2, 14, 30, dwd[1])
    # Barred watchman window (x=4..12, y=19..27) glowing softly inside
    c.rect(4, 19, 12, 27, dwd[0])
    c.frame(4, 19, 12, 27, ced[3])
    c.rect(5, 20, 11, 26, org[3])
    c.rect(6, 21, 10, 25, org[4])
    c.rect(7, 22, 9, 24, yel[5])
    # Vertical wooden lattice bars across watchman window
    for bx in (6, 8, 10):
        c.vline(bx, 20, 26, dwd[1])
    c.hline(4, 12, 27, ced[5])  # sunlit window sill

    # Sloped Ibushi tile wing roof over watchman side (x=1..14, y=12..16)
    c.rect(1, 12, 14, 16, ibu[2])
    c.hline(1, 14, 12, ibu[6])
    c.hline(1, 14, 13, ibu[4])
    for rx in range(2, 14, 3):
        c.vline(rx, 13, 15, kaw[1])
        c.px(rx + 1, 15, ibu[5])
    c.hline(1, 14, 16, kur[0])

    # --- 2) Right Flanking Palisade Wing with Kugurido Night Wicket & Notice Plaque (x=49..61, y=13..42) ---
    c.rect(49, 16, 61, 41, dwd[1])
    for wx in range(50, 61):
        c.vline(wx, 17, 40, dwd[2] if wx % 2 == 0 else kur[1])
    # Sloped Ibushi tile wing roof on right (x=49..62, y=12..16)
    c.rect(49, 12, 62, 16, ibu[2])
    c.hline(49, 62, 12, ibu[5])
    c.hline(49, 62, 13, ibu[3])
    for rx in range(50, 62, 3):
        c.vline(rx, 13, 15, kaw[1])
        c.px(rx + 1, 15, ibu[4])
    c.hline(49, 62, 16, kur[0])

    # Low wooden night pass-door (kugurido, x=51..59, y=25..41)
    c.rect(51, 25, 59, 41, dwd[0])
    c.frame(51, 25, 59, 41, ced[3])
    for kx in range(52, 59):
        c.vline(kx, 26, 40, ced[2] if kx % 2 == 0 else wd[2])
    c.hline(52, 58, 30, wd[3])
    c.hline(52, 58, 36, wd[3])
    c.rect(52, 32, 53, 34, stl[3])  # iron slide bolt latch
    c.px(52, 32, stl[5])

    # Small wooden neighborhood notice board (kosatsu plaque, x=52..58, y=18..23)
    c.rect(52, 18, 58, 23, wd[2])
    c.rect(53, 19, 57, 22, kin[4])
    c.px(54, 20, ink[0])
    c.px(54, 21, ink[1])
    c.px(56, 20, ink[0])
    c.px(56, 21, ink[0])

    # --- 3) Main Tall Kidomon Gateposts, Plinth Stones & Lintel Roof (x=11..52, y=2..44) ---
    # Carved granite foundation plinth blocks (tsuka-ishi)
    for gx0 in (14, 45):
        c.rect(gx0, 39, gx0 + 4, 44, stn[1])
        c.rect(gx0, 39, gx0 + 3, 43, stn[3])
        c.hline(gx0, gx0 + 3, 39, stn[5])
        c.px(gx0 + 1, 43, mos[2])

    # Heavy vertical cedar gateposts (x=15..18 and x=45..48, y=8..39)
    for gx0 in (15, 45):
        c.rect(gx0, 8, gx0 + 3, 39, wd[2])
        c.vline(gx0, 8, 39, ced[4])
        c.vline(gx0 + 1, 8, 39, ced[3])
        c.vline(gx0 + 3, 8, 39, dwd[0])
        # Iron post bands near base & top
        for iy in (12, 36):
            c.hline(gx0, gx0 + 3, iy, stl[2])
            c.px(gx0, iy, stl[4])

    # Thick horizontal Kabuki lintel beam (x=12..51, y=8..11)
    c.rect(12, 8, 51, 11, wd[2])
    c.hline(12, 50, 8, ced[5])
    c.hline(12, 51, 9, ced[3])
    c.hline(12, 51, 11, dwd[0])
    # Iron end-cap fittings on lintel ends
    c.rect(12, 8, 13, 11, stl[2])
    c.px(12, 8, stl[5])
    c.rect(50, 8, 51, 11, stl[1])

    # Crowning 3/4 Ibushi Ceramic Tile Gate Roof Cap (x=10..53, y=2..7)
    c.rect(11, 2, 52, 3, ibu[6])  # bright top ridge roll (marugawara)
    c.hline(12, 48, 2, ibu[7])
    c.hline(11, 52, 3, ibu[4])
    # End ridge demon-tile caps (onigawara finials)
    c.rect(10, 2, 11, 5, kaw[3])
    c.px(10, 2, ibu[6])
    c.rect(52, 2, 53, 5, kaw[2])
    # Sloped ribbed tile plane (y=4..6) + scalloped front drip eaves (y=7)
    c.rect(10, 4, 53, 6, ibu[3])
    for tx in range(11, 53):
        if (tx - 11) % 4 == 0:
            c.vline(tx, 4, 6, kaw[1])
            c.px(tx, 7, kaw[1])
        elif (tx - 11) % 4 == 1:
            c.vline(tx, 4, 6, ibu[5])
            c.px(tx, 7, ibu[5])
        else:
            c.px(tx, 7, kaw[2])

    # --- 4) Central Double Palisade Gate Leaves (Left Closed, Right Slightly Ajar!) ---
    # Left closed palisade gate leaf (x=19..31, y=12..40)
    # Horizontal framing rails (top y=13..14, mid y=25..26, bottom y=38..39)
    for ry in (13, 25, 38):
        c.rect(19, ry, 31, ry + 1, wd[2])
        c.hline(19, 30, ry, ced[4])
    # Vertical thick wooden bars with crisp 1px see-through gaps!
    for bx in (19, 22, 25, 28, 30):
        w_bar = 1 if bx == 30 else 2
        c.rect(bx, 12, bx + w_bar - 1, 40, fwd[3])
        c.vline(bx, 12, 40, ced[5])
        if w_bar == 2:
            c.vline(bx + 1, 12, 40, wd[2])
        for ry in (13, 25, 38):
            c.px(bx, ry, stl[3])

    # Open 2px pass-through gap at x=32..33 (transparent above stone sill!)

    # Right palisade gate leaf swung slightly ajar forward in 3/4 (x=34..44, y=13..42)
    for ry in (14, 26, 39):
        c.rect(34, ry, 44, ry + 1, wd[2])
        c.hline(34, 43, ry, ced[4])
    for bx in (34, 37, 40, 43):
        c.rect(bx, 13, bx + 1, 41, fwd[3])
        c.vline(bx, 13, 41, ced[4])
        c.vline(bx + 1, 13, 41, wd[1])
        for ry in (14, 26, 39):
            c.px(bx, ry, stl[2])
    c.rect(34, 42, 43, 43, asp[0])  # swung leaf shadow on stone sill

    # --- 5) Hanging Edo Gate Paper Lantern Mounted on Left Gatepost (x=12..16, y=21..29) ---
    c.hline(13, 15, 21, dwd[2])  # iron/wood hanger arm
    c.hline(12, 15, 22, kur[1])  # lantern top rim
    c.rect(12, 23, 15, 27, org[4])
    c.rect(13, 24, 14, 26, yel[5])
    c.px(13, 25, ink[0])  # tiny kanji stroke on lantern
    c.hline(12, 15, 28, kur[1])  # lantern bottom rim
    # Warm amber bounce light on adjacent post edge
    c.vline(16, 23, 27, cha[6])

    return c


# ---------------------------------------------------------------------------
# 6. se-w02-aly-bnch (3x2 = 48x32, Class A)
# 여름밤 마실용 골목 나무 평상(엔다이)
# Low slatted wooden summer alley bench topped with a paper fan and tea pitcher.
# ---------------------------------------------------------------------------
def make_aly_bnch() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wd = R["wood"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    yel = R["yellow"]
    cha = R["cha"]
    whi = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    red = R["red"]
    aka = R["aka"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadow under bench & wooden geta clogs
    c.rect(3, 25, 44, 28, asp[0])
    c.rect(15, 28, 25, 30, asp[0])

    # --- 1) Rear & Front Trestle Legs + Stretcher Bars (y=19..27) ---
    # Rear legs (visible beneath slatted deck in 3/4)
    for rx in (7, 23, 38):
        c.rect(rx, 20, rx + 1, 24, dwd[1])
    c.hline(6, 41, 24, dwd[2])  # rear/side stretcher shadow
    # Front sturdy square cedar legs (x=5..7, x=23..25, x=40..42)
    for fx in (5, 23, 40):
        c.rect(fx, 20, fx + 2, 27, wd[2])
        c.vline(fx, 20, 27, ced[4])
        c.vline(fx + 2, 20, 27, dwd[1])
    # Horizontal leg tie-bars between front & back legs
    c.hline(7, 23, 24, wd[2])
    c.hline(25, 40, 24, wd[2])

    # --- 2) Slatted 3/4 Cedar Endai Bench Top Deck (x=3..44, y=8..21) ---
    # Outer dark silhouette border
    c.rect(3, 8, 44, 21, dwd[0])

    # 4 parallel seasoned cedar slats (y=9..10, 12..13, 15..16, 18..19) with 1px dark slat gaps
    for sy0 in (9, 12, 15, 18):
        c.hline(6, 41, sy0, ced[5] if sy0 < 16 else fwd[5])
        c.hline(6, 41, sy0 + 1, fwd[3] if sy0 < 16 else ced[3])
        # Subtle woodgrain & plank knot accents
        for gx in range(8, 40, 7):
            c.px(gx + (sy0 % 3), sy0 + 1, wd[3])

    # Left & right mortised end-cleat framing boards (x=3..5 and x=42..44, y=8..19)
    c.rect(3, 8, 5, 19, ced[4])
    c.vline(3, 8, 19, ced[6])
    c.vline(5, 8, 19, wd[2])
    c.rect(42, 8, 44, 19, ced[3])
    c.vline(42, 8, 19, ced[5])
    c.vline(44, 8, 19, wd[1])

    # Front vertical apron skirt & exposed wooden tenon pegs (y=20..21)
    c.hline(3, 44, 20, wd[3])
    c.hline(3, 44, 21, dwd[1])
    for px_t in (6, 24, 41):
        c.px(px_t, 20, cha[6])

    # --- 3) Left Prop: Round Woven Straw Enza Cushion (x=7..16, y=10..17) ---
    c.ellipse(11.5, 14.0, 4.6, 3.0, dwd[1])
    c.ellipse(11.5, 13.6, 4.3, 2.7, cha[4])
    c.ellipse(11.3, 13.4, 3.4, 2.0, yel[3])
    c.ellipse(11.2, 13.3, 2.0, 1.2, yel[4])
    c.px(11, 13, cha[5])  # central spiral knot

    # --- 4) Center Prop: Round Paper Uchiwa Summer Paddle Fan (x=18..26, y=11..18) ---
    # Slender bamboo fan handle pointing front-left
    c.line(18, 17, 20, 15, yel[4])
    c.px(18, 18, cha[4])
    # Round white paper fan blade with crisp indigo morning-glory / wave print
    c.ellipse(22.5, 13.8, 3.3, 2.3, crm[2])
    c.ellipse(22.5, 13.6, 2.9, 2.0, whi[5])
    c.px(21, 13, whi[6])
    c.px(22, 13, blu[3])
    c.px(23, 13, blu[4])
    c.px(23, 14, blu[2])
    c.px(24, 14, blu[3])
    c.px(21, 14, red[3])

    # --- 5) Right Prop: Red-Lacquer Tray with Barley-Tea Kettle & Two Cups (x=28..40, y=5..17) ---
    # Rectangular vermilion-lacquered tray (x=28..40, y=10..17)
    c.rect(28, 10, 40, 17, dwd[0])
    c.rect(29, 11, 39, 16, aka[2])
    c.frame(29, 11, 39, 16, red[3])
    c.hline(29, 38, 11, red[4])

    # Glazed earthenware mugicha teapot (dobin, x=30..35, y=6..14)
    c.ellipse(32.5, 11.5, 2.6, 2.2, cha[2])
    c.ellipse(32.3, 11.2, 2.1, 1.8, cha[4])
    c.px(31, 10, cha[6])
    c.hline(31, 34, 9, cha[5])
    c.px(32, 9, dwd[1])  # lid knob
    c.px(29, 11, cha[5])  # short spout
    # Arched rattan kettle handle over top (y=6..8)
    c.hline(31, 34, 6, yel[4])
    c.vline(30, 7, 9, yel[3])
    c.vline(35, 7, 9, cha[5])

    # Two small celadon ceramic teacups on right side of tray
    for cx_t, cy_t in ((37, 11), (36, 14)):
        c.rect(cx_t, cy_t, cx_t + 2, cy_t + 1, tel[4])
        c.px(cx_t + 1, cy_t, cha[2])  # tea inside cup
        c.px(cx_t, cy_t, tel[5])

    # --- 6) Pair of Wooden Geta Sandals Neatly Kicked Off in Front (x=15..24, y=25..30) ---
    for gx0, gy0 in ((15, 25), (20, 26)):
        c.rect(gx0, gy0, gx0 + 3, gy0 + 3, wd[1])
        c.rect(gx0, gy0, gx0 + 3, gy0 + 2, ced[4])
        c.hline(gx0, gx0 + 2, gy0, ced[5])
        # Crimson hanao V-straps
        c.px(gx0 + 1, gy0 + 1, red[4])
        c.px(gx0, gy0 + 2, red[3])
        c.px(gx0 + 2, gy0 + 2, red[2])

    return c


# ---------------------------------------------------------------------------
# 7. se-w02-aly-cat (2x2 = 32x32, Class A)
# 햇볕 쬐는 골목 나무 상자·삼색 고양이 방석
# Weathered alley merchant crate topped with a worn straw cushion and ceramic dish.
# ---------------------------------------------------------------------------
def make_aly_cat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ced = R["cedar"]
    wd = R["wood"]
    dwd = R["darkwood"]
    fwd = R["floorwood"]
    yel = R["yellow"]
    cha = R["cha"]
    crm = R["cream"]
    whi = R["white"]
    org = R["orange"]
    kur = R["kuro"]
    kin = R["kinari"]
    ink = R["ink"]
    blu = R["blue"]
    red = R["red"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow beneath crate and ceramic saucer
    c.rect(2, 26, 25, 28, asp[0])
    c.ellipse(25.0, 27.5, 5.0, 2.2, asp[0])

    # --- 1) Weathered 3/4 Edo Merchant Wooden Shipping Crate (x=2..23, y=8..27) ---
    # Outer dark outline
    c.rect(2, 8, 23, 26, dwd[0])
    c.px(2, 8, None)
    c.px(23, 8, None)

    # 3/4 Top plank lid plane (x=3..22, y=9..15)
    c.rect(3, 9, 22, 15, ced[4])
    c.hline(3, 21, 9, ced[6])
    c.vline(3, 9, 15, ced[5])
    # Horizontal plank seams across top lid
    c.hline(3, 22, 11, wd[3])
    c.hline(3, 22, 13, wd[3])
    c.hline(3, 19, 15, ced[5])  # crisp front arris edge of crate top

    # Right receding side wall of crate (x=20..22, y=10..25) for 3/4 box volume
    c.rect(20, 10, 22, 25, wd[1])
    c.vline(20, 15, 25, wd[2])
    c.hline(20, 22, 18, dwd[1])
    c.hline(20, 22, 22, dwd[1])

    # Front vertical framed crate face (x=3..19, y=16..25)
    c.rect(3, 16, 19, 25, ced[2])
    # Horizontal planks inside front frame
    c.hline(5, 17, 19, wd[2])
    c.hline(5, 17, 22, wd[2])
    # Outer front batten frame & diagonal brace
    c.rect(3, 16, 4, 25, ced[3])
    c.vline(3, 16, 25, ced[4])
    c.rect(18, 16, 19, 25, wd[3])
    c.hline(3, 19, 16, ced[3])
    c.hline(3, 19, 25, wd[2])
    c.line(5, 24, 17, 17, ced[3])
    c.line(5, 25, 17, 18, wd[2])
    # Iron nail heads at crate corners
    for nx, ny in ((3, 17), (18, 17), (3, 24), (18, 24)):
        c.px(nx, ny, stl[3])

    # Faded sumi-ink shipping paper tag pasted on front-left of crate (x=6..10, y=18..22)
    c.rect(6, 18, 10, 22, kin[4])
    c.px(10, 22, kin[2])
    c.vline(8, 19, 21, ink[0])
    c.px(7, 20, ink[1])
    c.px(9, 19, red[3])  # tiny red merchant hanko seal

    # --- 2) Plump Braided-Straw & Calico-Patchwork Cat Cushion on Crate Top (x=5..19, y=5..14) ---
    # Soft cushion cast shadow on crate lid
    c.ellipse(12.5, 11.2, 7.0, 3.3, wd[2])
    # Thick braided golden-straw outer bolster rim (neko-zabuton)
    c.ellipse(12.0, 10.2, 6.8, 3.4, cha[3])
    c.ellipse(12.0, 9.8, 6.5, 3.1, yel[3])
    for sx in range(6, 19, 2):
        c.px(sx, 12, cha[5])
        c.px(sx, 7, yel[4])

    # Quilted calico-patterned inner cushion pad (warm cream + persimmon orange + charcoal patches!)
    c.ellipse(12.0, 9.6, 4.8, 2.2, crm[5])
    c.px(9, 9, whi[6])
    c.px(10, 8, whi[6])
    # Persimmon-orange calico patch on top-right of cushion
    c.rect(13, 8, 15, 9, org[4])
    c.px(13, 8, org[5])
    c.px(15, 10, org[3])
    # Kuro charcoal calico patch on bottom-left of cushion
    c.rect(9, 10, 11, 11, kur[2])
    c.px(9, 10, kur[3])
    # Tiny stitched tuft center
    c.px(12, 9, cha[4])

    # --- 3) Foreground-Right Blue-and-White Ceramic Dish & Toy Bell (x=17..29, y=22..29) ---
    # Ceramic feeding saucer (x=21..29, y=23..28)
    c.ellipse(25.0, 26.2, 4.2, 2.2, blu[2])
    c.ellipse(25.0, 25.8, 3.8, 1.9, whi[5])
    c.ellipse(25.0, 25.8, 2.6, 1.2, crm[3])
    # Blue Imari rim accents
    for bx, by in ((22, 25), (25, 24), (28, 25), (24, 27), (27, 27)):
        c.px(bx, by, blu[3])
    # Little golden-silver dried fish (niboshi) treat resting in the dish
    c.hline(24, 26, 25, stl[5])
    c.px(23, 26, cha[5])
    c.px(27, 26, stl[3])

    # Tiny red-and-brass cat bell ball sitting in front of the crate (x=16..18, y=27..29)
    c.rect(16, 27, 17, 28, red[3])
    c.px(16, 27, red[4])
    c.px(18, 28, org[5])

    return c


# ---------------------------------------------------------------------------
# 8. se-w02-aly-lamp (1x3 = 16x48, Class A)
# 골목 모퉁이 처마 기둥 나무 등롱(츠지도)
# Slim weathered cedar street-corner lantern post casting a cozy warm amber glow.
# ---------------------------------------------------------------------------
def make_aly_lamp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ced = R["cedar"]
    wd = R["wood"]
    dwd = R["darkwood"]
    stn = R["stone"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(2, 45, 13, 46, asp[0])
    c.hline(4, 11, 47, asp[1])

    # --- 1) Carved Granite Foundation Plinth Block (x=3..12, y=39..45) ---
    c.rect(3, 39, 12, 45, stn[1])
    c.rect(4, 40, 11, 44, stn[3])
    c.hline(3, 11, 39, stn[5])
    c.vline(3, 39, 44, stn[4])
    c.vline(12, 40, 45, stn[0])
    # Damp moss touches at alley corner base
    c.px(4, 44, mos[2])
    c.px(5, 44, mos[3])
    c.px(10, 44, mos[1])

    # --- 2) Slim Weathered Cedar Upright Post & Knee Braces (x=4..11, y=18..39) ---
    # Base wooden collar & angled foot braces (y=36..39)
    c.rect(5, 37, 10, 39, wd[2])
    c.hline(5, 9, 37, ced[4])
    c.px(4, 38, wd[3])
    c.px(11, 38, dwd[1])

    # Main vertical cedar post (x=6..9, y=18..37)
    c.vline(6, 18, 37, ced[4])
    c.vline(7, 18, 37, ced[3])
    c.vline(8, 18, 37, wd[2])
    c.vline(9, 18, 37, dwd[1])
    # Warm golden bounce light near top of post beneath lantern
    c.vline(6, 19, 23, cha[6])
    c.vline(7, 19, 22, cha[5])

    # Cantilevered angled bracket arms supporting lantern housing (y=18..21)
    c.line(3, 18, 6, 21, ced[4])
    c.line(12, 18, 9, 21, wd[2])

    # --- 3) Lantern Wooden Platform Sill (x=2..13, y=16..18) ---
    c.rect(2, 16, 13, 17, wd[2])
    c.hline(2, 12, 16, cha[6])  # warm amber reflection on top sill
    c.hline(3, 12, 18, dwd[1])

    # --- 4) Glowing Paper Shoji & Cedar Lattice Lantern Chamber (x=3..12, y=7..15) ---
    c.rect(3, 7, 12, 15, dwd[1])
    # Radiant warm amber shoji paper fill (bright oil-wick core -> soft amber edges)
    c.rect(4, 8, 11, 14, org[3])
    c.rect(5, 9, 10, 14, org[4])
    c.rect(5, 10, 10, 13, org[5])
    c.rect(6, 11, 9, 13, yel[5])
    # Crisp dark cedar corner stiles & cross muntin lattice bars
    c.vline(3, 7, 15, wd[2])
    c.vline(12, 7, 15, dwd[0])
    c.vline(7, 8, 14, wd[2])
    c.hline(4, 11, 11, wd[2])
    c.px(6, 12, yel[5])
    c.px(8, 12, yel[5])

    # --- 5) Hipped 3/4 Ibushi Tile Lantern Roof Cap (x=1..14, y=1..7) ---
    # Top finial knob (giboshi / hoju)
    c.rect(7, 1, 8, 2, ibu[5])
    c.px(7, 1, ibu[7])
    # Upper pyramid slope (y=3..4)
    c.hline(4, 11, 3, ibu[4])
    c.hline(4, 8, 3, ibu[6])
    c.hline(2, 13, 4, ibu[3])
    c.hline(2, 8, 4, ibu[5])
    # Wide overhanging eaves & ribbed drip edge (y=5..6)
    c.hline(1, 14, 5, ibu[4])
    c.hline(1, 7, 5, ibu[6])
    for rx in range(1, 15):
        c.px(rx, 6, kaw[1] if rx % 2 == 0 else ibu[3])
    c.hline(2, 13, 7, dwd[0])  # eaves shadow line

    return c


# ---------------------------------------------------------------------------
# 9. se-w02-aly-fenc (4x2 = 64x32, Class A)
# 검은 탄화 삼나무(야키스기) 판자 담장
# Charred dark-cedar plank residential Edo alley fence topped with small grey tiles.
# ---------------------------------------------------------------------------
def make_aly_fenc() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    stn = R["stone"]
    flg = R["flagstone"]
    mos = R["moss"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(1, 29, 62, 30, asp[0])

    # --- 1) Cut-Stone Foundation Curb (Kiso-ishi, x=1..62, y=24..28) ---
    c.rect(1, 24, 62, 28, flg[1])
    # 3/4 Sunlit stone top ledge (y=24)
    c.hline(1, 61, 24, stn[4])
    for sx in range(2, 62):
        for sy in range(25, 28):
            col = stn[2] if (sx + sy) % 5 != 0 else flg[3]
            if sy == 27:
                col = flg[1]
            c.px(sx, sy, col)
    # Stone block vertical mortar joints
    for jx in (13, 26, 39, 51):
        c.vline(jx, 24, 28, flg[0])
        c.px(jx + 1, 24, stn[5])
    # Damp alley moss patches along stone foundation
    for mx in (5, 6, 14, 15, 28, 41, 42, 55):
        c.px(mx, 27, mos[2])
        c.px(mx + 1, 28, mos[1])
        if mx in (6, 41):
            c.px(mx, 26, mos[3])

    # --- 2) Vertical Charred-Cedar (Yakisugi) Plank Wall (x=2..61, y=9..23) ---
    c.rect(2, 9, 61, 23, kur[0])
    # Individual 4px-wide charred yakisugi boards with subtle woodgrain sheen
    for px0 in range(4, 60, 4):
        p_idx = (px0 // 4) % 3
        b_main = kur[1] if p_idx != 1 else dwd[1]
        b_hi = kur[2] if p_idx == 0 else (dwd[2] if p_idx == 1 else kur[3])
        c.vline(px0, 10, 23, b_hi)
        c.vline(px0 + 1, 10, 23, b_main)
        c.vline(px0 + 2, 10, 23, dwd[1] if p_idx == 0 else kur[1])
        c.vline(px0 + 3, 10, 23, kur[0])  # crisp 1px board joint
        # Subtle vertical charred woodgrain streaks
        for gy in range(11, 23, 3):
            if (px0 + gy) % 2 == 0:
                c.px(px0 + 1, gy, dwd[3] if p_idx == 1 else kur[2])

    # Three structural fence posts (left end x=2..4, center x=30..33, right end x=59..61)
    for fx0, fw in ((2, 3), (30, 4), (59, 3)):
        c.rect(fx0, 9, fx0 + fw - 1, 23, dwd[1])
        c.vline(fx0, 9, 23, dwd[4])
        c.vline(fx0 + 1, 9, 23, dwd[2])
        c.vline(fx0 + fw - 1, 9, 23, kur[0])

    # Two horizontal Nuki batten rails pinned across the yakisugi planks (y=13..14, y=19..20)
    for ry in (13, 19):
        c.hline(2, 61, ry, dwd[4])
        c.hline(2, 61, ry + 1, dwd[1])
        # Tiny iron nail heads at every plank crossing
        for nx in range(6, 59, 4):
            c.px(nx, ry, stl[3])
        # Post tenon detail
        for fx0 in (2, 30, 59):
            c.px(fx0 + 1, ry, ced[3])

    # Deep 1px overhang shadow directly beneath the tile coping eaves
    c.hline(2, 61, 9, kur[0])
    c.hline(2, 61, 10, dwd[0])

    # --- 3) Narrow 3/4 Sloped Ibushi Grey Ceramic Roof-Tile Coping (x=0..63, y=2..8) ---
    # Top cylindrical ridge roll (marugawara crest, y=2..3)
    c.hline(1, 62, 2, ibu[6])
    c.hline(2, 56, 2, ibu[7])
    c.hline(1, 62, 3, ibu[4])
    for rx in range(5, 60, 6):
        c.vline(rx, 2, 3, kaw[2])  # ridge collar joints

    # Left & right end-cap tiles (y=2..7)
    c.rect(0, 3, 1, 7, kaw[3])
    c.px(0, 3, ibu[6])
    c.rect(62, 3, 63, 7, kaw[2])

    # Sloped 3/4 pantile course (y=4..6) + scalloped front drip eaves (y=7..8)
    for tx in range(1, 63):
        mod = (tx - 1) % 4
        if mod == 0:
            # Raised convex marugawara tile roll
            c.px(tx, 4, ibu[6])
            c.px(tx, 5, ibu[5])
            c.px(tx, 6, ibu[4])
            c.px(tx, 7, ibu[6])  # bright round tile end-disc
            c.px(tx, 8, kaw[1])
        elif mod == 1:
            # Shadow side of tile roll
            c.vline(tx, 4, 7, kaw[1])
            c.px(tx, 8, kur[0])
        else:
            # Concave hiragawara pan between rolls
            c.px(tx, 4, ibu[4])
            c.px(tx, 5, ibu[3])
            c.px(tx, 6, kaw[3])
            c.px(tx, 7, kaw[2])
            c.px(tx, 8, kur[0])

    return c


# ---------------------------------------------------------------------------
# 10. se-w02-aly-drn (3x1 = 48x16, Class C decal)
# 골목 중앙 나무 덮개 배수로(도부이타)(바닥)
# Walkable weathered wooden plank alley drain covers set into packed grey earth.
# ---------------------------------------------------------------------------
def make_aly_drn() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ced = R["cedar"]
    wd = R["wood"]
    fwd = R["floorwood"]
    pav = R["pavement"]
    flg = R["flagstone"]
    stn = R["stone"]
    gls = R["glass"]
    mos = R["moss"]
    asp = R["asphalt"]

    # --- 1) Feathered Packed Grey Alley Earth Outer Edge (calm Class C decal contrast) ---
    for y in range(1, 15):
        for x in range(1, 47):
            # Organic notched corners & ends so decal blends seamlessly onto alley ground
            if (x in (1, 46) and y in (1, 2, 13, 14)) or (x in (2, 45) and y in (1, 14)):
                continue
            if y in (1, 14) and (x * 5 + y) % 7 == 0:
                continue
            c.px(x, y, pav[2] if (x + y) % 3 != 0 else pav[1])

    # --- 2) Rough-Cut Stone Gutter Curb Borders (y=2..3 and y=12..13, x=2..45) ---
    for x in range(2, 46):
        c.px(x, 2, stn[2] if x % 8 != 0 else flg[0])
        c.px(x, 3, flg[2] if x % 8 != 0 else flg[1])
        c.px(x, 12, flg[1] if (x + 4) % 9 != 0 else flg[0])
        c.px(x, 13, flg[2] if (x + 4) % 9 != 0 else flg[1])
    # Subtle damp moss flecks tucked along stone gutter seam
    for mx, my in ((6, 3), (7, 3), (21, 12), (22, 12), (37, 3), (41, 12)):
        c.px(mx, my, mos[1])

    # --- 3) Recessed Dark Drainage Channel Beneath Planks (x=3..44, y=4..11) ---
    c.rect(3, 4, 44, 11, asp[0])
    # Subtle damp water glint visible in the gaps between board sections (x=16..17, x=30..31)
    for gx in (16, 17, 30, 31):
        c.vline(gx, 5, 10, gls[1])
        c.px(gx, 7, gls[2])

    # --- 4) Three Removable Weathered Wooden Dobuita Plank Covers (calm mid-tone wood) ---
    sections = ((3, 15), (18, 29), (32, 44))
    for s_idx, (sx0, sx1) in enumerate(sections):
        # Three horizontal weathered cedar slats per section: y=4..5, y=7..8, y=10..11
        for b_idx, by0 in enumerate((4, 7, 10)):
            top_c = ced[2] if (s_idx + b_idx) % 2 == 0 else fwd[2]
            bot_c = wd[3] if (s_idx + b_idx) % 2 == 0 else ced[1]
            for bx in range(sx0, sx1 + 1):
                if bx == sx0:
                    c.px(bx, by0, ced[3])
                    c.px(bx, by0 + 1, wd[3])
                elif bx == sx1:
                    c.px(bx, by0, wd[2])
                    c.px(bx, by0 + 1, wd[1])
                else:
                    grain = wd[2] if (bx + by0 * 3) % 6 == 0 else top_c
                    c.px(bx, by0, grain)
                    c.px(bx, by0 + 1, bot_c)
            # Weathered nail heads pinning planks to underside cleats near left & right ends
            c.px(sx0 + 1, by0 + 1, wd[1])
            c.px(sx1 - 1, by0 + 1, wd[1])

        # Narrow 1px slat drainage slits between boards (y=6 and y=9)
        for slit_y in (6, 9):
            c.hline(sx0, sx1, slit_y, wd[1])
            # Underside cross-cleats faintly visible at sx0+1 and sx1-1
            c.px(sx0 + 1, slit_y, wd[2])
            c.px(sx1 - 1, slit_y, wd[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w02-aly-well", 3, 3, "Class A", make_aly_well),
    ("se-w02-aly-wash", 3, 3, "Class A", make_aly_wash),
    ("se-w02-aly-fire", 3, 2, "Class A", make_aly_fire),
    ("se-w02-aly-plan", 3, 2, "Class A", make_aly_plan),
    ("se-w02-aly-gate", 4, 3, "Class A", make_aly_gate),
    ("se-w02-aly-bnch", 3, 2, "Class A", make_aly_bnch),
    ("se-w02-aly-cat", 2, 2, "Class A", make_aly_cat),
    ("se-w02-aly-lamp", 1, 3, "Class A", make_aly_lamp),
    ("se-w02-aly-fenc", 4, 2, "Class A", make_aly_fenc),
    ("se-w02-aly-drn", 3, 1, "Class C (decal)", make_aly_drn),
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
        "Sengoku/Edo se02_jokamachi_inn_market - Batch se02_b09 Edo Nagaya Alley, Well & Laundry (4x QA + 1x | sengoku-edo.json)",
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

        short_id = item_id.replace("se-w02-", "")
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
