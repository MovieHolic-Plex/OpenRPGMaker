#!/usr/bin/env python3
"""
Worker V11 — farm-valley 3/4 Farm Processing, Hearth Craft & Water Systems (7 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - tiledata/farm-ogv2/pieces/fm-ogv2-cheese-butter-churn.png (coopered staves, screw press frame, iron hoops)
  - tiledata/farm-valley/ogv2-w12/pieces/fm-prop-stone-roof-well.png (cobble curb, moss, water surface & oak frame)
  - tiledata/farm-valley/ogv2-w12/pieces/fm-in-brick-fireplace.png (staggered red-brick courses, arched glowing hearth)
  - tiledata/farm-valley/ogv2-w12/pieces/fm-prop-firewood-shed.png (split cordwood log ends & timber framing)

Sprites authored (16px grid):
  1. fm-f18-prop-cider-screw-press  (2x2 = 32x32 px) — 사과즙 참나무 압착기
  2. fm-f18-prop-syrup-evaporator   (3x2 = 48x32 px) — 단풍 시럽 증발 화덕
  3. fm-f18-prop-outdoor-brick-oven (2x3 = 32x48 px) — 야외 적벽돌 화덕 오븐
  4. fm-f18-prop-grain-winnower     (2x2 = 32x32 px) — 수동 곡물 풍구 탈곡기
  5. fm-f18-prop-compost-tumbler    (3x2 = 48x32 px) — 유기농 퇴비통·나무 상자
  6. fm-f18-prop-handpump-well      (2x2 = 32x32 px) — 무쇠 수동 펌프 우물
  7. fm-f18-prop-rainwater-cistern  (2x3 = 32x48 px) — 빗물 저장 참나무 물탱크
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette as load_allowed_rgb, verify_sprite  # noqa: E402

RGBA = Tuple[int, int, int, int]
Palette = Dict[str, List[RGBA]]

DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/pieces"
DEFAULT_META_PATH = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/meta_v11.json"


# =============================================================================
# Locked Palette Loader & Crisp 1x Binary-Alpha Pixel Canvas
# =============================================================================


def load_ramps(path: Path) -> Palette:
    raw = json.loads(path.read_text(encoding="utf-8"))
    pal: Palette = {}
    for ramp_name, hex_list in raw["ramps"].items():
        cols: List[RGBA] = []
        for hx in hex_list:
            h = hx.strip().lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black #000000 forbidden in {ramp_name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        pal[ramp_name] = cols
    return pal


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic spatial hash in 0..255 for wood grain, brick & compost clods."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return ((n >> 16) ^ n) & 0xFF


class PixelCanvas:
    """Integer-grid RGBA canvas guaranteeing strict binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Dimensions {width}x{height} must be multiples of 16")
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
            for x in range(max(0, lo), min(self.w, hi + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if 0 <= x < self.w:
            lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
            for y in range(max(0, lo), min(self.h, hi + 1)):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        """Crisp integer Bresenham line."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, col: RGBA, only_empty: bool = False
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.001, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.001, rx)
                if dx * dx + dy * dy <= 1.0:
                    if only_empty:
                        self.put_if_empty(x, y, col)
                    else:
                        self.put(x, y, col)


def draw_ground_shadow(
    c: PixelCanvas, pal: Palette, cx: float, cy: float, rx: float, ry: float
) -> None:
    """Two-step opaque contact shadow shifted bottom-right for 3/4 top-left sunlight."""
    pave = pal["pavement"]
    asph = pal["asphalt"]
    c.fill_ellipse(cx + 0.8, cy + 0.5, rx, ry, pave[1], only_empty=True)
    c.fill_ellipse(cx + 0.4, cy + 0.2, rx * 0.82, ry * 0.78, asph[0], only_empty=True)


def draw_mini_apple(c: PixelCanvas, pal: Palette, x: int, y: int, green_var: bool = False) -> None:
    """Tiny 3x3 orchard apple with highlight and leaf."""
    if green_var:
        r = pal["green"]
        c.fill_rect(x, y, x + 2, y + 2, r[2])
        c.put(x, y, r[4])
        c.put(x + 1, y, r[3])
        c.put(x + 2, y + 2, r[0])
    else:
        r = pal["red"]
        c.fill_rect(x, y, x + 2, y + 2, r[2])
        c.put(x, y, r[4])
        c.put(x + 1, y, r[3])
        c.put(x + 2, y + 2, r[0])
    c.put(x + 1, y - 1, pal["foliage"][4])


# =============================================================================
# 1. fm-f18-prop-cider-screw-press (2x2 = 32x32 px) — 사과즙 참나무 압착기
# =============================================================================


def build_cider_screw_press(pal: Palette) -> PixelCanvas:
    """
    3/4 oak slatted basket press with cast-iron screw wheel, crushed apples,
    channelled oak juice tray & overflowing coopered cider tub.
    """
    c = PixelCanvas(32, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    yel = pal["yellow"]
    red = pal["red"]
    whi = pal["white"]

    # 1) Ground contact shadows under press frame & juice tub
    draw_ground_shadow(c, pal, 13.0, 28.5, 10.5, 2.3)
    draw_ground_shadow(c, pal, 24.5, 29.0, 6.2, 2.0)

    # 2) Rear press legs & under-frame stretcher (3/4 depth)
    for lx in (7, 17):
        c.vline(lx, 21, 27, dwood[0])
        c.vline(lx + 1, 21, 27, wood[2])
    c.hline(6, 18, 25, dwood[1])
    c.hline(6, 18, 24, wood[3])

    # 3) Heavy 3/4 Oak Juice Tray Bed (x=2..21, y=18..22) + Spout Lip (x=21..24, y=20..21)
    # Top 3/4 tray deck (y=18..20)
    c.fill_rect(3, 18, 20, 20, cha[5])
    c.hline(3, 20, 17, dwood[0])  # back rim outline
    c.hline(3, 20, 18, cedar[6])  # sunlit back rim top
    # Juice channel moat filled with golden cider around basket base
    c.hline(4, 19, 19, yel[4])
    c.hline(5, 19, 20, cha[6])
    # Front vertical apron of press bed (y=21..22)
    c.hline(2, 21, 20, cha[6])
    c.hline(2, 21, 21, cha[4])
    c.hline(2, 21, 22, dwood[0])
    c.vline(2, 18, 22, dwood[0])
    c.vline(21, 18, 21, dwood[0])

    # Front sturdy oak legs (x=3..5 and x=18..20, y=22..29)
    for lx in (3, 18):
        c.vline(lx, 22, 29, dwood[0])
        c.vline(lx + 1, 22, 29, cha[5])
        c.vline(lx + 2, 22, 29, wood[2])
        c.put(lx + 1, 23, cedar[6])
        c.hline(lx, lx + 2, 29, dwood[0])
        # Iron corner bolt
        c.put(lx + 1, 21, steel[4])

    # 4) Twin Upright Heavy Oak Posts (x=3..5 and x=18..20, y=5..19)
    for px in (3, 18):
        c.vline(px, 5, 19, dwood[0])
        c.vline(px + 1, 5, 19, cha[6] if px == 3 else cha[5])
        c.vline(px + 2, 5, 19, cha[3] if px == 3 else wood[2])
        c.vline(px + 3 if px == 3 else px - 1, 6, 18, dwood[1])

    # 5) Cylindrical Slatted Oak Stave Basket (x=7..16, y=9..19)
    # 3/4 elliptical open top filled with crushed red/golden apples (y=8..11)
    c.fill_ellipse(11.5, 9.5, 5.0, 1.8, dwood[0])
    c.fill_ellipse(11.5, 9.5, 4.2, 1.2, red[2])
    # Crushed apple chunks & golden pulp highlights inside basket top
    for ax, ay, acol in [
        (9, 9, red[4]),
        (10, 10, yel[4]),
        (11, 9, red[3]),
        (12, 10, red[4]),
        (13, 9, yel[5]),
        (14, 10, red[2]),
        (10, 9, whi[5]),
    ]:
        c.put(ax, ay, acol)

    # Vertical oak staves with 1px dark slits & weeping golden cider
    stave_cols = [cha[6], dwood[1], cha[7], cha[4], dwood[1], cha[5], cha[3], dwood[1], cha[4], wood[1]]
    for i, sx in enumerate(range(7, 17)):
        sc = stave_cols[i]
        c.vline(sx, 10, 19, sc)
        # Crushed red/amber apple mash visible through slits
        if sc == dwood[1]:
            c.put(sx, 11, red[3])
            c.put(sx, 15, yel[4])
            c.put(sx, 18, yel[5])
    c.vline(6, 10, 19, dwood[0])
    c.vline(17, 10, 19, dwood[0])
    c.hline(7, 16, 19, cha[3])

    # Oak follower pressing platen & blocks inside top of basket (x=8..15, y=9..10)
    c.hline(9, 14, 9, cedar[5])
    c.hline(8, 15, 10, cha[4])

    # Two riveted wrought-iron hoops around stave basket (y=12..13 and y=16..17)
    for hy in (12, 16):
        c.hline(6, 17, hy, steel[1])
        c.hline(7, 16, hy, steel[3])
        c.put(8, hy, steel[5])
        c.put(9, hy, steel[6])
        c.put(12, hy, steel[4])
        c.put(15, hy, steel[2])
        c.hline(7, 16, hy + 1, kuro[1])
        # Bright rivets
        c.put(8, hy + 1, steel[5])
        c.put(14, hy + 1, steel[4])

    # 6) Massive Oak Head Crossbeam (x=2..21, y=5..8) with 3/4 top bevel
    c.hline(3, 20, 4, dwood[0])
    c.hline(3, 20, 5, cedar[6])  # sunlit 3/4 top plane of beam
    c.hline(3, 20, 6, cha[6])
    c.hline(2, 21, 7, cha[4])    # front beam face
    c.hline(2, 21, 8, dwood[0])
    c.vline(2, 5, 8, dwood[0])
    c.vline(21, 5, 8, dwood[0])
    # Iron tie bolts & central cast-iron nut collar on beam
    c.fill_rect(10, 4, 13, 6, kuro[2])
    c.hline(10, 13, 4, steel[5])
    c.put(4, 6, steel[5])
    c.put(19, 6, steel[4])

    # 7) Cast-Iron Threaded Screw Spindle & Spoked Press Wheel (y=1..9)
    # Threaded spindle below & above crossbeam
    for sy in (3, 4, 8, 9):
        c.put(11, sy, steel[5] if sy % 2 == 1 else steel[2])
        c.put(12, sy, steel[2] if sy % 2 == 1 else kuro[1])
    # Horizontal cast-iron handwheel in 3/4 ellipse at top (x=6..17, y=1..3)
    c.hline(7, 16, 1, kuro[1])
    c.hline(8, 15, 1, steel[5])
    c.hline(6, 17, 2, steel[4])
    c.hline(7, 16, 3, kuro[0])
    c.put(6, 2, kuro[0])
    c.put(17, 2, kuro[0])
    # Wheel hub & handle knobs
    c.fill_rect(11, 1, 12, 2, steel[6])
    c.vline(6, 1, 2, red[3])   # painted cast-iron knob left
    c.vline(17, 2, 3, red[2])  # knob right

    # 8) Wooden Spout Channel & Golden Cider Stream Pouring into Coopered Tub!
    c.hline(20, 24, 20, cedar[6])
    c.hline(20, 24, 21, cha[5])
    c.hline(21, 24, 22, dwood[0])
    # Flowing golden cider stream + splash droplets (x=24..25, y=21..25)
    c.vline(24, 21, 25, yel[5])
    c.vline(25, 22, 25, cha[6])
    c.put(23, 24, whi[6])

    # Coopered Wooden Cider Tub at Lower-Right (x=19..30, y=22..30)
    # 3/4 elliptical open cider surface (y=22..25)
    c.fill_ellipse(24.5, 23.8, 5.5, 2.0, dwood[0])
    c.fill_ellipse(24.5, 23.8, 4.6, 1.3, cha[6])
    c.fill_ellipse(24.3, 23.7, 3.8, 1.0, yel[4])
    # Cider foam & bright ripples under stream
    c.hline(23, 26, 24, yel[5])
    c.put(24, 24, whi[6])
    c.put(25, 23, whi[5])

    # Tub vertical staves (y=25..29) + iron hoop (y=27)
    for tx in range(20, 30):
        dist = tx - 20
        if dist in (0, 9):
            scol = dwood[0]
        elif dist in (1, 2):
            scol = cha[6]
        elif dist in (4, 7):
            scol = dwood[1]
        elif dist < 6:
            scol = cha[5]
        else:
            scol = wood[2]
        c.vline(tx, 25, 29, scol)
    c.hline(20, 29, 27, steel[3])
    c.put(22, 27, steel[6])
    c.put(27, 27, steel[1])
    c.hline(21, 28, 30, dwood[0])

    # 9) Fresh Harvest Apples Beside Left Press Foot (x=1..7, y=26..30)
    draw_mini_apple(c, pal, 1, 27, green_var=False)
    draw_mini_apple(c, pal, 5, 28, green_var=True)

    return c


# =============================================================================
# 2. fm-f18-prop-syrup-evaporator (3x2 = 48x32 px) — 단풍 시럽 증발 화덕
# =============================================================================


def build_syrup_evaporator(pal: Palette) -> PixelCanvas:
    """
    3/4 red-brick maple-sugar firebox arch topped with a baffled stainless-steel
    steaming sap pan, iron flue stack, brass draw-off tap, syrup jug & cordwood rack.
    """
    c = PixelCanvas(48, 32)
    brick = pal["brick"]
    aka = pal["aka"]
    maple = pal["maple"]
    stone = pal["stone"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    kuro = pal["kuro"]
    whi = pal["white"]
    cwhi = pal["coolwhite"]
    cha = pal["cha"]
    yel = pal["yellow"]
    ora = pal["orange"]
    red = pal["red"]
    cedar = pal["cedar"]
    wood = pal["wood"]
    dwood = pal["darkwood"]

    # 1) Ground shadows under brick arch, syrup bucket & firewood stack
    draw_ground_shadow(c, pal, 18.0, 29.0, 16.5, 2.3)
    draw_ground_shadow(c, pal, 40.5, 28.8, 6.8, 2.2)

    # 2) Stone Hearth Foundation Pad (x=2..34, y=27..30)
    c.fill_rect(2, 27, 34, 29, stone[2])
    c.hline(2, 34, 27, stone[5])
    c.hline(2, 34, 30, stone[0])
    for sx in range(5, 33, 5):
        c.vline(sx, 27, 29, stone[1])
        c.put(sx + 1, 28, stone[4])

    # 3) 3/4 Red-Brick Evaporator Arch Body (x=3..32, y=12..27)
    # Left 3/4 side wall (x=3..9, y=11..27) angled slightly for perspective
    c.fill_rect(3, 12, 9, 27, brick[3])
    # Front long firebox wall (x=9..32, y=14..27)
    c.fill_rect(9, 14, 32, 27, brick[2])

    # Staggered masonry brick courses & mortar joints across front & side
    for by in range(13, 27):
        row_idx = (by - 13) // 2
        is_mortar = (by - 13) % 2 == 1
        for bx in range(4, 32):
            in_side = bx < 9
            if in_side and by < 12:
                continue
            if not in_side and by < 15:
                continue
            if is_mortar:
                c.put(bx, by, stone[3] if in_side else stone[2])
            else:
                joint = ((bx + (2 if row_idx % 2 else 0)) % 5 == 0)
                if joint:
                    c.put(bx, by, stone[3] if in_side else stone[2])
                else:
                    h = hnoise(bx, row_idx, 31)
                    if in_side:
                        col = aka[5] if h > 160 else (brick[4] if h > 70 else aka[4])
                    else:
                        col = brick[4] if h > 180 else (maple[4] if h > 95 else brick[2])
                    c.put(bx, by, col)

    # Crisp material outlines for masonry arch
    c.vline(3, 11, 27, brick[0])
    c.vline(9, 14, 27, brick[1])
    c.vline(32, 13, 27, brick[0])
    c.hline(3, 32, 27, brick[0])

    # 4) Arched Cast-Iron Firebox Doors & Glowing Wood Embers (x=12..22, y=18..27)
    # Brick voussoir arch header (y=17..19)
    for ax in range(11, 24):
        ay = 17 if 13 <= ax <= 20 else 18
        c.put(ax, ay, aka[5] if ax % 2 == 0 else brick[4])
    # Cast-iron double doors frame
    c.fill_rect(12, 18, 22, 27, kuro[0])
    c.fill_rect(13, 19, 21, 26, kuro[1])
    # Glowing hearth fire seen through lower draft grate & ajar center crack!
    c.fill_rect(14, 21, 20, 25, red[2])
    c.fill_rect(15, 22, 19, 25, ora[4])
    c.hline(16, 18, 23, yel[5])
    c.put(17, 24, whi[6])
    c.put(15, 24, yel[4])
    c.put(19, 24, ora[5])
    # Vertical iron grate bars over fire glow & door latches
    for gx in (14, 16, 18, 20):
        c.vline(gx, 20, 25, kuro[1])
    c.hline(13, 21, 20, steel[3])
    c.put(12, 22, steel[5])  # hinge
    c.put(22, 22, steel[4])  # hinge
    # Warm firelight reflection on stone hearth pad in front of doors
    c.hline(14, 20, 27, ora[4])
    c.hline(15, 19, 28, yel[3])

    # 5) Tall Iron Chimney Flue Pipe at Rear-Left of Arch (x=4..9, y=1..13)
    for cy in range(3, 13):
        c.put(4, cy, kuro[0])
        c.put(5, cy, steel[5])
        c.put(6, cy, steel[6] if cy < 8 else steel[4])
        c.put(7, cy, steel[3])
        c.put(8, cy, steel[1])
        c.put(9, cy, kuro[0])
    # Pipe seam bands & brick collar
    c.hline(4, 9, 7, kuro[2])
    c.put(5, 7, steel[4])
    c.hline(3, 10, 12, steel[2])
    c.hline(4, 9, 13, kuro[0])
    # Conical rain cap at top (x=3..10, y=1..2)
    c.hline(5, 8, 0, kuro[1])
    c.hline(4, 9, 1, steel[5])
    c.hline(3, 10, 2, kuro[0])
    c.put(5, 1, whi[6])

    # 6) 3/4 Baffled Stainless-Steel Steaming Sap Pan (x=8..32, y=8..15)
    # Pan outer rim in 3/4 perspective: top edge y=8, bottom front edge y=15
    c.fill_rect(8, 8, 32, 15, steel[1])
    # Stainless front vertical wall (y=13..15)
    c.hline(8, 32, 13, cwhi[5])  # gleaming front lip highlight
    c.hline(9, 31, 14, steel[4])
    c.hline(8, 32, 15, kuro[1])
    c.vline(8, 8, 15, kuro[1])
    c.vline(32, 8, 15, kuro[1])
    c.hline(8, 32, 8, steel[5])  # rear pan rim

    # Boiling Maple Sap Compartments Inside Pan (x=9..31, y=9..12)
    # Left chamber (pale golden raw sap -> boiling foam)
    c.fill_rect(9, 9, 16, 12, yel[3])
    c.hline(10, 15, 10, yel[5])
    c.put(11, 11, whi[6])
    c.put(14, 9, whi[5])
    # Middle chamber (medium golden-amber simmering sap)
    c.fill_rect(18, 9, 24, 12, cha[6])
    c.hline(19, 23, 10, yel[4])
    c.put(20, 11, whi[6])
    c.put(22, 9, yel[5])
    # Right chamber (rich Finished Amber Maple Syrup!)
    c.fill_rect(26, 9, 31, 12, cha[4])
    c.hline(27, 30, 10, ora[4])
    c.put(28, 11, yel[4])
    c.put(30, 9, ora[5])
    # Stainless baffle dividers at x=17 and x=25
    c.vline(17, 9, 12, cwhi[4])
    c.vline(25, 9, 12, cwhi[4])

    # Fragrant White Steam Puffs Rising Above Boiling Pan (y=1..7)
    steam_pixels = [
        # Left steam curl
        (13, 6, cwhi[4]), (14, 6, whi[6]), (14, 5, whi[6]), (15, 5, cwhi[4]),
        (13, 4, cwhi[3]), (14, 4, whi[5]), (15, 3, whi[6]), (16, 2, cwhi[4]),
        # Center-right steam curl
        (21, 7, whi[5]), (22, 6, whi[6]), (23, 6, cwhi[4]),
        (21, 5, cwhi[4]), (22, 5, whi[6]), (22, 4, whi[5]), (23, 3, whi[6]),
        (24, 2, cwhi[4]), (23, 2, cwhi[3]),
        # Right wisp
        (28, 6, whi[6]), (29, 5, cwhi[4]), (28, 4, whi[5]), (29, 3, cwhi[3]),
    ]
    for sx, sy, scol in steam_pixels:
        c.put(sx, sy, scol)

    # 7) Brass Syrup Draw-Off Spigot & Maple Sap/Syrup Bucket (x=31..36, y=14..28)
    # Brass valve on right end of pan
    c.hline(32, 34, 14, yel[4])
    c.put(33, 13, yel[5])  # brass T-handle
    c.put(34, 15, cha[5])
    # Amber syrup thread dripping into bucket
    c.vline(34, 16, 21, ora[4])
    c.put(34, 18, yel[5])
    # Galvanized metal syrup pail sitting on hearth ledge (x=31..36, y=21..28)
    c.fill_ellipse(33.5, 21.5, 2.6, 1.1, kuro[1])
    c.fill_ellipse(33.5, 21.5, 1.8, 0.7, cha[5])  # amber syrup inside pail
    c.put(34, 21, yel[5])
    for py in range(22, 28):
        c.put(31, py, kuro[1])
        c.put(32, py, ibushi[6])
        c.put(33, py, ibushi[5])
        c.put(34, py, ibushi[4])
        c.put(35, py, ibushi[2])
        c.put(36, py, kuro[0])
    c.hline(31, 36, 28, kuro[0])

    # 8) Stacked Split Cordwood Rack at Right (x=36..46, y=15..29)
    # Timber end posts holding cordwood stack
    for rx in (36, 45):
        c.vline(rx, 15, 29, dwood[0])
        c.vline(rx + 1, 15, 29, wood[3] if rx == 45 else cha[5])
    c.hline(36, 46, 28, dwood[1])

    # Individual cut firewood log ends (3x3 rounded faces with pale heartwood & dark bark)
    log_centers = [
        (38, 26), (41, 26), (44, 26),
        (39, 23), (42, 23),
        (38, 20), (41, 20), (44, 20),
        (39, 17), (42, 17),
    ]
    for lcx, lcy in log_centers:
        # 3/4 bark body receding top-left
        c.hline(lcx - 1, lcx + 1, lcy - 2, wood[2])
        c.hline(lcx - 1, lcx, lcy - 2, cha[4])
        # Cut end-grain face
        c.fill_rect(lcx - 1, lcy - 1, lcx + 1, lcy + 1, dwood[1])
        c.fill_rect(lcx - 1, lcy - 1, lcx, lcy, cedar[5])
        c.put(lcx - 1, lcy - 1, cedar[6])
        c.put(lcx, lcy, cha[5])
        c.put(lcx + 1, lcy, cedar[4])

    return c


# =============================================================================
# 3. fm-f18-prop-outdoor-brick-oven (2x3 = 32x48 px) — 야외 적벽돌 화덕 오븐
# =============================================================================


def build_outdoor_brick_oven(pal: Palette) -> PixelCanvas:
    """
    3/4 vaulted red-brick bread/pizza dome oven on a riverstone firewood plinth,
    with iron chimney flue, glowing hearth fire + baking loaf, and leaning wooden peel.
    """
    c = PixelCanvas(32, 48)
    brick = pal["brick"]
    roof = pal["rooftile"]
    aka = pal["aka"]
    maple = pal["maple"]
    stone = pal["stone"]
    flag = pal["flagstone"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    ora = pal["orange"]
    yel = pal["yellow"]
    red = pal["red"]
    whi = pal["white"]
    cwhi = pal["coolwhite"]

    # 1) Ground contact shadow (y=42..46)
    draw_ground_shadow(c, pal, 15.5, 44.0, 13.5, 2.8)

    # 2) Lower Riverstone / Flagstone Plinth Base (x=3..25, y=28..44)
    c.fill_rect(3, 28, 25, 43, stone[2])
    # Courser cobble/ashlar blocks across plinth
    for py in range(29, 44):
        row = (py - 29) // 3
        mortar = (py - 29) % 3 == 2
        for px in range(4, 25):
            if mortar:
                c.put(px, py, flag[1])
            else:
                joint = ((px + (3 if row % 2 else 0)) % 6 == 0)
                if joint:
                    c.put(px, py, flag[1])
                else:
                    h = hnoise(px, row, 77)
                    if px < 8:
                        sc = stone[5] if h > 140 else stone[4]
                    elif px > 20:
                        sc = flag[2] if h > 120 else stone[1]
                    else:
                        sc = stone[4] if h > 165 else (stone[3] if h > 80 else flag[3])
                    c.put(px, py, sc)
    c.vline(3, 28, 43, stone[0])
    c.vline(25, 28, 43, stone[0])
    c.hline(3, 25, 44, stone[0])

    # Arched Firewood Storage Niche Under Plinth (x=8..20, y=33..43)
    for ax in range(8, 21):
        arch_top = 33 if 10 <= ax <= 18 else (34 if 9 <= ax <= 19 else 35)
        c.put(ax, arch_top - 1, stone[5] if ax < 15 else stone[3])
        c.vline(ax, arch_top, 43, dwood[0])
    # Stacked split oak/birch logs tucked inside niche
    niche_logs = [
        (10, 41), (13, 41), (16, 41), (19, 41),
        (11, 38), (14, 38), (17, 38),
        (12, 35), (15, 35),
    ]
    for lx, ly in niche_logs:
        c.fill_rect(lx - 1, ly - 1, lx + 1, ly + 1, wood[1])
        c.fill_rect(lx - 1, ly - 1, lx, ly, cedar[5])
        c.put(lx - 1, ly - 1, cedar[6])
        c.put(lx, ly, cha[5])

    # 3) Projecting 3/4 Stone Hearth Slab Ledge (x=2..26, y=25..28)
    c.fill_rect(2, 25, 26, 26, stone[5])  # sunlit 3/4 hearth top shelf
    c.hline(2, 26, 24, stone[1])
    c.hline(3, 25, 25, stone[6])
    c.hline(2, 26, 27, stone[3])          # slab front thickness
    c.hline(2, 26, 28, stone[0])
    c.vline(2, 25, 28, stone[0])
    c.vline(26, 25, 28, stone[0])

    # 4) Vaulted 3/4 Red-Brick Beehive Dome (cx=14.0, base y=25, crown y=9)
    for y in range(9, 26):
        # Dome profile: semicircular arch from y=9 (top) to y=25 (hearth)
        t = (25.0 - y) / 16.0  # 0 at base -> 1 at crown
        half_w = 11.2 * math.sqrt(max(0.0, 1.0 - (t ** 1.85)))
        x0 = int(round(14.0 - half_w))
        x1 = int(round(14.0 + half_w))
        if x1 < x0:
            continue
        course = (y - 9) // 2
        is_mortar = (y - 9) % 2 == 1 and y > 10
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 9:
                c.put(x, y, brick[0])
                continue
            # 3D spherical dome lighting from top-left (-0.55, -0.65)
            nx = (x - 14.0) / 11.5
            ny = (y - 19.0) / 11.0
            light = -0.58 * nx - 0.62 * ny
            if is_mortar and abs(nx) < 0.85:
                c.put(x, y, roof[5] if light > 0.1 else stone[2])
            else:
                joint = ((x + (2 if course % 2 else 0)) % 4 == 0)
                if joint and y > 11:
                    c.put(x, y, brick[1] if light < 0 else stone[3])
                else:
                    h = hnoise(x, course, 19)
                    if light > 0.34:
                        col = aka[6] if h > 130 else brick[6]
                    elif light > 0.12:
                        col = aka[5] if h > 120 else brick[5]
                    elif light > -0.12:
                        col = brick[4] if h > 110 else aka[4]
                    elif light > -0.35:
                        col = brick[3] if h > 100 else maple[3]
                    else:
                        col = brick[2] if h > 90 else brick[1]
                    c.put(x, y, col)

    # 5) Iron Chimney Flue Pipe + Conical Cap + Warm Smoke Wisp (x=11..18, y=1..12)
    # Brick chimney collar at front-top of dome (y=9..12)
    c.fill_rect(11, 9, 17, 11, brick[3])
    c.hline(11, 17, 9, brick[0])
    c.hline(12, 16, 10, aka[5])
    # Iron vertical flue (x=12..16, y=3..9)
    for fy in range(3, 10):
        c.put(12, fy, kuro[0])
        c.put(13, fy, steel[5])
        c.put(14, fy, steel[4])
        c.put(15, fy, steel[2])
        c.put(16, fy, kuro[0])
    # Conical iron rain cap (x=10..18, y=1..3)
    c.hline(13, 15, 1, steel[5])
    c.hline(11, 17, 2, steel[4])
    c.put(12, 2, whi[5])
    c.hline(10, 18, 3, kuro[0])
    # Gentle warm smoke puff drifting top-right (x=18..22, y=0..3)
    c.put(18, 2, cwhi[4])
    c.put(19, 1, whi[5])
    c.put(20, 1, cwhi[3])
    c.put(21, 0, cwhi[4])

    # 6) Front Brick Tunnel Arch & Glowing Wood-Fired Hearth Interior (x=7..21, y=15..25)
    # Projecting brick tunnel hood (radial voussoirs)
    for y in range(15, 26):
        for x in range(7, 22):
            dx = x - 14.0
            dy = (y - 22.0) * 1.15
            r2 = dx * dx + dy * dy
            if y <= 22 and 16.0 <= r2 <= 32.0:
                ang_step = int((math.atan2(dy, dx) + 3.14) * 5.0)
                if ang_step % 2 == 0:
                    c.put(x, y, aka[5] if x < 15 else brick[4])
                else:
                    c.put(x, y, brick[5] if x < 15 else maple[3])
            elif y > 22 and x in (7, 8, 20, 21):
                c.put(x, y, aka[5] if x == 7 else (brick[4] if x in (8, 20) else brick[1]))
            elif (y <= 22 and r2 < 16.0) or (y > 22 and 9 <= x <= 19):
                # Deep vaulted dark oven chamber
                c.put(x, y, brick[0])

    # Glowing Wood Fire & Artisan Golden Boule Bread Inside Oven!
    # Hearth floor glow (y=23..25, x=9..19)
    c.fill_rect(9, 23, 19, 25, red[2])
    c.hline(10, 18, 24, ora[4])
    c.hline(10, 18, 25, ora[3])
    # Blazing flames on left-back of chamber (x=10..14, y=19..24)
    flame_px = [
        (11, 20, red[3]), (12, 19, ora[4]), (13, 20, red[4]),
        (10, 21, red[3]), (11, 21, ora[5]), (12, 21, yel[5]), (13, 21, ora[4]),
        (10, 22, ora[4]), (11, 22, yel[5]), (12, 22, whi[6]), (13, 22, yel[4]), (14, 22, ora[4]),
        (10, 23, ora[5]), (11, 23, whi[6]), (12, 23, whi[6]), (13, 23, yel[5]),
    ]
    for fx, fy, fcol in flame_px:
        c.put(fx, fy, fcol)
    # Crusty golden sourdough loaf baking on right side of hearth (x=15..18, y=22..24)
    c.fill_rect(15, 22, 18, 24, cha[5])
    c.hline(15, 17, 22, yel[4])  # scored golden crust highlight
    c.put(16, 22, whi[5])        # flour dusting
    c.hline(15, 18, 24, cha[2])

    # Warm orange hearth glow spilling onto front stone ledge (x=10..18, y=26)
    c.hline(10, 18, 26, ora[4])
    c.hline(11, 16, 26, yel[4])

    # 7) Long-Handled Wooden Baker's Peel Leaning at Right (x=22..30, y=12..45)
    # Wooden handle shaft leaning from top-right (24,12) down to paddle throat (26,35)
    c.line(24, 12, 26, 35, dwood[0])
    c.line(23, 12, 25, 35, cedar[6])
    c.line(24, 13, 26, 35, cha[5])
    c.put(23, 11, cha[6])  # handle knob/hanging loop tip
    # Wide beveled wooden baker's paddle blade at bottom right (x=23..30, y=35..45)
    for py in range(35, 45):
        if py == 35:
            x0, x1 = 24, 28
        elif py in (36, 44):
            x0, x1 = 23, 29
        else:
            x0, x1 = 22, 29
        for px in range(x0, x1 + 1):
            if px == x0 or px == x1 or py == 44:
                c.put(px, py, dwood[0])
            elif px == x0 + 1 or py == 36:
                c.put(px, py, cedar[6])
            elif px <= 26:
                c.put(px, py, cha[6])
            else:
                c.put(px, py, cha[4])
    # Subtle flour dusting on peel blade
    c.put(25, 39, cedar[6])
    c.put(26, 40, whi[5])

    return c


# =============================================================================
# 4. fm-f18-prop-grain-winnower (2x2 = 32x32 px) — 수동 곡물 풍구 탈곡기
# =============================================================================


def build_grain_winnower(pal: Palette) -> PixelCanvas:
    """
    Traditional heritage painted-red & golden-oak hand-cranked grain fan mill
    (풍구) with golden wheat hopper, spoked cast-iron crank wheel & brimming grain sack.
    """
    c = PixelCanvas(32, 32)
    maple = pal["maple"]
    brick = pal["brick"]
    red = pal["red"]
    cha = pal["cha"]
    cedar = pal["cedar"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    yel = pal["yellow"]
    straw = pal["straw"]
    whi = pal["white"]

    # 1) Ground shadows under timber legs & foreground grain sack
    draw_ground_shadow(c, pal, 13.0, 28.5, 11.0, 2.2)
    draw_ground_shadow(c, pal, 25.5, 29.2, 5.8, 1.9)

    # 2) Rear timber legs & lower chaff discharge chute (left/back)
    for rlx in (6, 18):
        c.vline(rlx, 21, 27, dwood[0])
        c.vline(rlx + 1, 21, 27, wood[2])
    # Left chaff outlet lip & golden chaff scatter (x=1..4, y=18..22)
    c.fill_rect(1, 16, 3, 20, cha[4])
    c.hline(1, 3, 15, cedar[5])
    c.hline(1, 3, 20, dwood[0])
    c.vline(1, 16, 20, dwood[0])
    c.put(1, 27, straw[4])
    c.put(2, 28, yel[3])

    # 3) Main Painted Barn-Red & Oak-Framed Winnower Housing (x=3..23, y=9..23)
    # Cylindrical Drum Fan Housing on Left-Center (cx=9.0, cy=16.5, r=6.5)
    c.fill_ellipse(9.0, 16.5, 6.6, 6.6, dwood[0])
    c.fill_ellipse(9.0, 16.5, 5.7, 5.7, maple[3])
    c.fill_ellipse(8.3, 15.5, 4.4, 4.4, red[2])
    c.fill_ellipse(7.6, 14.5, 2.8, 2.8, red[3])

    # Rectangular 3/4 Shaker-Sieve Box Extending Right (x=10..23, y=10..22)
    # 3/4 Top deck of shaker housing (y=9..12)
    c.fill_rect(9, 9, 22, 12, cha[6])
    c.hline(9, 22, 9, dwood[0])
    c.hline(9, 22, 10, cedar[6])
    # Barn-red side panel framed by golden oak stiles & rails (x=11..22, y=12..22)
    c.fill_rect(11, 13, 22, 21, maple[3])
    for py in range(14, 21):
        for px in range(12, 22):
            if py == 17:
                c.put(px, py, cha[5])  # mid oak rail
            else:
                c.put(px, py, red[2] if (px + py) % 5 != 0 else maple[4])
    # Golden oak structural frame posts & rails
    c.hline(10, 23, 12, cha[6])
    c.hline(10, 23, 22, dwood[0])
    c.hline(10, 22, 21, cha[5])

    # Front Left & Front Right Full-Height Oak Timber Legs (x=3..5 and x=19..21, y=11..29)
    for lx in (3, 19):
        c.vline(lx, 12, 29, dwood[0])
        c.vline(lx + 1, 12, 29, cha[6])
        c.vline(lx + 2, 12, 29, cha[3])
        c.hline(lx, lx + 2, 29, dwood[0])
    c.vline(23, 10, 23, dwood[0])

    # 4) Trapezoidal Wooden Grain Hopper on Top (x=7..20, y=1..10)
    for hy in range(2, 10):
        inset = (hy - 2) // 3
        hx0 = 7 + inset
        hx1 = 20 - inset
        for hx in range(hx0, hx1 + 1):
            if hx == hx0 or hx == hx1:
                c.put(hx, hy, dwood[0])
            elif hy <= 5:
                # 3/4 open hopper mouth brimming with golden wheat kernels!
                if hy == 2:
                    c.put(hx, hy, cedar[6])
                else:
                    h = hnoise(hx, hy, 53)
                    c.put(hx, hy, yel[5] if h > 165 else (yel[4] if h > 70 else cha[6]))
            else:
                # Sloped hopper front oak boards
                if hx < 13:
                    c.put(hx, hy, cha[6] if hx % 3 != 0 else cha[5])
                else:
                    c.put(hx, hy, cha[5] if hx % 3 != 0 else cha[3])
    c.hline(7, 20, 1, dwood[0])
    c.hline(9, 18, 9, dwood[0])
    # Heap crown of golden grain peeking slightly above hopper rim
    c.hline(10, 17, 2, yel[4])
    c.hline(11, 15, 2, yel[5])
    c.put(12, 2, whi[5])

    # 5) Cast-Iron Spoked Hand-Crank Flywheel & Wooden Handle on Fan Drum (cx=9, cy=17)
    # Outer cast-iron wheel rim (radius 4)
    wheel_rim = [
        (8, 13), (9, 13), (10, 13),
        (6, 14), (7, 14), (11, 14), (12, 14),
        (5, 15), (13, 15),
        (5, 16), (13, 16),
        (5, 17), (13, 17),
        (6, 18), (12, 18),
        (7, 19), (11, 19),
        (8, 20), (9, 20), (10, 20),
    ]
    for wx, wy in wheel_rim:
        c.put(wx, wy, steel[5] if (wx + wy) < 25 else kuro[1])
    # Spokes & brass center hub
    c.hline(6, 12, 16, steel[3])
    c.vline(9, 14, 19, steel[3])
    c.fill_rect(8, 16, 10, 17, kuro[1])
    c.put(9, 16, yel[4])  # brass center nut
    # Crank arm + wooden grip extending forward-right (x=10..15, y=17..19)
    c.line(9, 17, 13, 18, steel[5])
    c.hline(13, 15, 18, cedar[6])
    c.hline(13, 15, 19, dwood[0])

    # 6) Clean Grain Chute & Plump Burlap Grain Sack at Bottom-Right (x=21..30, y=18..30)
    # Angled galvanized metal grain spout pouring golden wheat
    c.fill_rect(21, 17, 24, 19, steel[4])
    c.hline(21, 24, 17, steel[6])
    c.vline(24, 19, 21, yel[5])  # stream of golden grain entering sack!
    c.put(25, 20, yel[4])

    # Plump burlap sack with rolled cuff brimming with golden wheat (x=21..30, y=19..30)
    # Open rolled burlap collar & golden grain mound (y=19..22)
    c.fill_ellipse(25.5, 21.0, 4.2, 2.0, wood[0])
    c.fill_ellipse(25.5, 20.8, 3.3, 1.3, yel[4])
    c.hline(24, 27, 20, yel[5])
    c.put(25, 20, whi[5])
    # Burlap sack body (y=22..30)
    for sy in range(22, 30):
        x0 = 21 if 24 <= sy <= 28 else 22
        x1 = 30 if 24 <= sy <= 28 else 29
        for sx in range(x0, x1 + 1):
            if sx == x0 or sx == x1:
                c.put(sx, sy, wood[0])
            elif sy == 22:
                # Rolled sack cuff & red twine cord tie
                c.put(sx, sy, red[3] if 23 <= sx <= 28 else straw[4])
            else:
                h = hnoise(sx, sy, 91)
                if sx <= 24:
                    col = straw[5] if h > 150 else straw[4]
                elif sx <= 27:
                    col = straw[3] if h > 110 else straw[2]
                else:
                    col = straw[2] if h > 120 else straw[1]
                c.put(sx, sy, col)
    c.hline(22, 29, 30, wood[0])
    # Sack seam & ear ties at top corners
    c.put(21, 20, straw[4])
    c.put(29, 20, straw[3])

    return c


# =============================================================================
# 5. fm-f18-prop-compost-tumbler (3x2 = 48x32 px) — 유기농 퇴비통·나무 상자
# =============================================================================


def build_compost_tumbler(pal: Palette) -> PixelCanvas:
    """
    Rotating forest-green barrel composter on steel A-frame stand beside a
    3/4 slatted cedar compost bin heaped with rich organic humus, plus a 4-tine pitchfork.
    """
    c = PixelCanvas(48, 32)
    fol = pal["foliage"]
    mid = pal["midori"]
    grn = pal["green"]
    moss = pal["moss"]
    steel = pal["steel"]
    kuro = pal["kuro"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    soil = pal["soil"]
    earth = pal["earth"]
    straw = pal["straw"]
    ora = pal["orange"]
    red = pal["red"]

    # 1) Ground shadows under tumbler A-frame & cedar compost bin
    draw_ground_shadow(c, pal, 12.0, 28.8, 10.0, 2.2)
    draw_ground_shadow(c, pal, 32.5, 29.0, 11.2, 2.3)

    # -------------------------------------------------------------------------
    # PART A: Left Rotating Barrel Compost Tumbler (x=1..20, y=5..29)
    # -------------------------------------------------------------------------
    # Rear steel A-frame legs (behind barrel)
    c.line(17, 14, 14, 27, kuro[1])
    c.line(17, 14, 20, 27, kuro[1])
    c.hline(6, 19, 26, kuro[2])  # lower stabilizer bar

    # Horizontal/3-4 Faceted Forest-Green Tumbler Barrel (x=4..19, y=5..20)
    for by in range(5, 21):
        # Rounded octagonal drum silhouette
        if by in (5, 20):
            bx0, bx1 = 7, 17
        elif by in (6, 19):
            bx0, bx1 = 5, 18
        else:
            bx0, bx1 = 4, 19
        for bx in range(bx0, bx1 + 1):
            if bx == bx0 or bx == bx1 or by in (5, 20):
                c.put(bx, by, fol[0])
                continue
            # Left 3/4 circular end-cap ellipse (x=4..8) vs cylindrical side (x=8..18)
            in_left_cap = ((bx - 6.8) ** 2) / 5.5 + ((by - 12.5) ** 2) / 48.0 <= 1.0 and bx <= 8
            if in_left_cap:
                if bx == 8:
                    c.put(bx, by, fol[1])  # crisp 3/4 rim seam
                else:
                    c.put(bx, by, mid[5] if by < 12 else mid[3])
            else:
                # Cylindrical horizontal facets lit from top-left
                if by <= 8:
                    col = fol[5] if bx < 14 else fol[4]
                elif by <= 11:
                    col = fol[4] if bx < 15 else fol[3]
                elif by == 12:
                    col = fol[2]  # octagonal rib crease
                elif by <= 16:
                    col = fol[3] if bx < 14 else fol[2]
                else:
                    col = fol[1]
                c.put(bx, by, col)

    # Galvanized steel reinforcement straps & sliding hatch door on tumbler!
    for sx in (9, 16):
        c.vline(sx, 6, 19, steel[3])
        c.put(sx, 7, steel[6])
        c.put(sx, 8, steel[5])
        c.put(sx, 18, kuro[1])
    # Center sliding hatch door with cedar latch & aeration holes (x=10..15, y=9..15)
    c.fill_rect(10, 9, 15, 15, mid[2])
    c.hline(10, 15, 9, steel[5])
    c.hline(10, 15, 15, fol[0])
    c.hline(11, 14, 12, cedar[5])  # warm handle bar
    c.put(11, 10, fol[0])          # vent dot
    c.put(14, 10, fol[0])          # vent dot
    c.put(11, 14, fol[0])
    c.put(14, 14, fol[0])

    # Front Steel Tubular A-Frame Stand & Hand Crank (x=1..12, y=12..29)
    # Axle bearing hub at center of left end-cap (x=6..7, y=12..13)
    c.fill_rect(5, 12, 7, 14, steel[4])
    c.put(6, 12, steel[6])
    # Front A-frame legs splaying down from axle (6,14) to feet (3,29) and (10,29)
    c.line(6, 14, 3, 29, kuro[0])
    c.line(7, 14, 4, 29, steel[4])
    c.line(6, 14, 10, 29, kuro[0])
    c.line(7, 14, 11, 29, steel[3])
    c.hline(4, 9, 23, steel[3])  # A-frame crossbar
    c.hline(2, 5, 29, kuro[0])
    c.hline(9, 12, 29, kuro[0])
    # Hand-turn crank arm & red grip on left of axle (x=1..5, y=13..17)
    c.vline(4, 13, 16, steel[5])
    c.hline(1, 4, 16, red[3])
    c.hline(1, 3, 17, red[1])

    # -------------------------------------------------------------------------
    # PART B: Center-Right 3/4 Slatted Cedar Compost Bin (x=21..40, y=7..29)
    # -------------------------------------------------------------------------
    # Back cedar corner posts & rear top rim (y=7..14)
    c.fill_rect(23, 7, 39, 15, soil[0])
    c.hline(23, 39, 7, dwood[0])
    c.hline(24, 38, 8, cedar[4])  # back top cedar board

    # Rich Organic Compost Mound Inside 3/4 Open Top (x=23..39, y=9..15)
    for cy in range(9, 16):
        for cx in range(23, 40):
            h = hnoise(cx, cy, 137)
            if h > 232:
                col = ora[4]    # carrot/apple peel fleck
            elif h > 205:
                col = grn[3]    # fresh garden leaf trimming
            elif h > 180:
                col = moss[3]   #wilted greens
            elif h > 155:
                col = straw[4]  # dry golden straw wisp
            elif h > 105:
                col = soil[2]
            elif h > 50:
                col = soil[1]
            else:
                col = earth[0]
            c.put(cx, cy, col)
    # Compost mound central crown rising slightly at y=8..9
    c.hline(27, 35, 8, soil[2])
    c.put(29, 8, grn[3])
    c.put(32, 8, straw[4])
    c.put(34, 9, ora[4])

    # Left 3/4 side wall of bin (x=21..24, y=8..28)
    for sy in range(9, 28):
        is_gap = (sy - 9) % 4 == 3
        c.put(22, sy, soil[0] if is_gap else cedar[5])
        c.put(23, sy, soil[0] if is_gap else cedar[4])

    # Front slatted cedar boards (x=24..39, y=15..28) with 1px dark humus air gaps!
    for fy in range(15, 29):
        rel = fy - 15
        if rel == 0:
            # Sunlit top front rail
            c.hline(23, 39, fy, cedar[6])
        elif rel % 3 == 2 and fy < 28:
            # Ventilation gap showing dark rich compost behind slats!
            for fx in range(24, 39):
                c.put(fx, fy, soil[0] if fx % 5 != 0 else moss[2])
        else:
            # Warm cedar slat with subtle wood grain
            for fx in range(24, 39):
                h = hnoise(fx, rel, 61)
                if rel % 3 == 0:
                    col = cha[6] if h > 150 else cedar[5]
                else:
                    col = cha[5] if h > 130 else cha[4]
                c.put(fx, fy, col)
    c.hline(21, 40, 29, dwood[0])

    # Four sturdy corner cedar posts (front-left x=21..23, front-right x=38..40)
    for px, hi_col, sh_col in [(21, cedar[6], cha[4]), (38, cedar[5], wood[2])]:
        c.vline(px, 9 if px == 21 else 13, 29, dwood[0])
        c.vline(px + 1, 9 if px == 21 else 13, 29, hi_col)
        c.vline(px + 2, 10 if px == 21 else 13, 29, sh_col)
        # Post cap top
        cap_y = 8 if px == 21 else 12
        c.hline(px, px + 2, cap_y, cedar[6])
        c.hline(px, px + 2, cap_y - 1, dwood[0])
    c.vline(40, 12, 29, dwood[0])

    # -------------------------------------------------------------------------
    # PART C: 4-Tine Steel Garden Pitchfork Leaning at Right (x=40..46, y=3..29)
    # -------------------------------------------------------------------------
    # Red/wood D-grip handle at top (x=42..46, y=3..7)
    c.hline(43, 46, 3, red[3])
    c.hline(43, 46, 4, red[1])
    c.vline(43, 4, 6, dwood[1])
    c.vline(46, 4, 6, wood[3])
    c.hline(43, 45, 6, cedar[5])
    # Ash wooden shaft leaning down-left from (44,7) to steel ferrule (42,21)
    c.line(44, 7, 42, 21, cedar[6])
    c.line(45, 7, 43, 21, dwood[0])
    # Steel shoulder crossbar & 4 gleaming curved tines resting at bottom (x=40..46, y=21..29)
    c.hline(40, 46, 21, kuro[1])
    c.hline(40, 46, 22, steel[5])
    for tx in (40, 42, 44, 46):
        c.vline(tx, 23, 28, steel[5] if tx <= 42 else steel[4])
        c.put(tx, 29, steel[2])
    c.put(41, 28, soil[1])  # clod of compost at fork tines
    c.put(43, 29, soil[2])

    return c


# =============================================================================
# 6. fm-f18-prop-handpump-well (2x2 = 32x32 px) — 무쇠 수동 펌프 우물
# =============================================================================


def build_handpump_well(pal: Palette) -> PixelCanvas:
    """
    Cobblestone circular well curb with moss accents, split-oak well deck,
    vintage green enameled cast-iron pitcher pump, arcing water stream & oak bucket.
    """
    c = PixelCanvas(32, 32)
    stone = pal["stone"]
    flag = pal["flagstone"]
    moss = pal["moss"]
    fol = pal["foliage"]
    grn = pal["green"]
    teal = pal["teal"]
    glass = pal["glass"]
    whi = pal["white"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    steel = pal["steel"]
    kuro = pal["kuro"]

    # 1) Circular cobble base pad & bottom-right ground shadow (y=25..30)
    draw_ground_shadow(c, pal, 16.0, 27.8, 13.5, 3.2)
    c.fill_ellipse(15.0, 27.2, 12.8, 3.0, flag[0])
    c.fill_ellipse(14.8, 27.0, 11.8, 2.4, flag[1])

    # 2) 3/4 Circular Cobblestone Well Curb (cx=14.5, y=14..28)
    # Cylindrical wall below rim (y=17..28)
    for wy in range(17, 29):
        curve_drop = 2.2 * math.sqrt(max(0.0, 1.0 - ((wy - 25.5) / 3.5) ** 2)) if wy > 25 else 0.0
        half_w = 10.5 if wy <= 25 else 7.5 + curve_drop
        wx0 = int(round(14.5 - half_w))
        wx1 = int(round(14.5 + half_w))
        course = (wy - 17) // 3
        is_mortar = (wy - 17) % 3 == 2
        for wx in range(wx0, wx1 + 1):
            if wx == wx0 or wx == wx1 or wy == 28:
                c.put(wx, wy, stone[0])
                continue
            nx = (wx - 14.5) / 10.5
            # Damp green moss creeping up lower stones (matching fm-prop-stone-roof-well.png!)
            h = hnoise(wx, wy, 211)
            if wy >= 25 and h > 115:
                c.put(wx, wy, moss[3] if nx < 0 else moss[2])
            elif wy == 24 and h > 185:
                c.put(wx, wy, moss[3])
            elif is_mortar:
                c.put(wx, wy, stone[1] if nx > 0.2 else flag[1])
            else:
                joint = ((wx + (2 if course % 2 else 0)) % 5 == 0)
                if joint:
                    c.put(wx, wy, flag[1])
                elif nx < -0.35:
                    c.put(wx, wy, stone[5] if h > 120 else stone[4])
                elif nx < 0.25:
                    c.put(wx, wy, stone[4] if h > 140 else stone[3])
                else:
                    c.put(wx, wy, flag[2] if h > 110 else stone[1])

    # 3) 3/4 Circular Stone Coping Rim & Split-Oak Plank Well Cover (y=13..19)
    c.fill_ellipse(14.5, 16.5, 10.8, 3.6, stone[0])
    c.fill_ellipse(14.5, 16.5, 9.8, 2.9, stone[5])
    c.fill_ellipse(14.8, 16.7, 9.2, 2.5, stone[4])
    # Heavy split-oak plank hatch set inside stone rim (cx=14.5, cy=16.5)
    for oy in range(15, 19):
        for ox in range(7, 23):
            dx = (ox - 14.5) / 7.8
            dy = (oy - 16.5) / 2.1
            if dx * dx + dy * dy <= 1.0:
                if oy == 16:
                    c.put(ox, oy, dwood[1])  # plank seam
                else:
                    c.put(ox, oy, cedar[5] if ox < 14 else cha[4])
    # Iron strap hinges on oak cover
    c.hline(8, 10, 15, steel[4])
    c.hline(8, 10, 17, steel[3])

    # 4) Vintage Green Enameled Cast-Iron Pitcher Hand-Pump (x=3..18, y=2..17)
    # Bolted round base flange on oak deck (x=10..15, y=15..17)
    c.hline(10, 15, 16, fol[1])
    c.hline(10, 15, 17, fol[0])
    c.put(10, 16, steel[5])  # bolt
    c.put(15, 16, steel[4])  # bolt

    # Lower pump neck (x=11..14, y=12..15)
    for py in range(12, 16):
        c.put(11, py, fol[0])
        c.put(12, py, fol[5])
        c.put(13, py, fol[3])
        c.put(14, py, fol[0])

    # Bulbous cast-iron cylinder chamber (x=10..15, y=6..12)
    for py in range(6, 12):
        c.put(10, py, fol[0])
        c.put(11, py, grn[4] if py < 9 else fol[5])  # glossy enamel highlight
        c.put(12, py, fol[4])
        c.put(13, py, fol[3])
        c.put(14, py, fol[2])
        c.put(15, py, fol[0])

    # Flared top pitcher cap & plunger rod (x=9..16, y=3..6)
    c.hline(9, 16, 4, fol[0])
    c.hline(10, 15, 5, fol[5])
    c.put(11, 5, grn[5])
    c.put(14, 5, fol[2])
    c.vline(12, 2, 4, steel[5])  # polished plunger rod
    c.put(13, 3, kuro[1])

    # Curved cast-iron pump lever handle sweeping left-down (x=3..12, y=2..11)
    # Pivot bracket on left of cap (x=8..10, y=3..4)
    c.fill_rect(8, 3, 10, 4, fol[3])
    c.put(9, 3, grn[4])
    # Sweeping curved handle arm
    handle_pts = [
        (11, 2, fol[4]), (10, 2, grn[4]), (9, 3, fol[4]),
        (8, 4, fol[4]), (7, 5, grn[4]), (6, 6, fol[4]),
        (5, 7, fol[4]), (4, 8, grn[4]), (4, 9, fol[4]), (3, 10, fol[5]),
    ]
    for hx, hy, hcol in handle_pts:
        c.put(hx, hy, hcol)
        c.put_if_empty(hx, hy + 1, fol[0])
        c.put_if_empty(hx - 1, hy, fol[0])
    c.put(3, 11, fol[1])  # weighted handle ball tip

    # Curved Pitcher Spout Extending Right (x=15..19, y=8..11)
    c.fill_rect(15, 8, 18, 10, fol[3])
    c.hline(15, 18, 8, grn[4])
    c.hline(15, 17, 10, fol[0])
    c.put(18, 9, fol[4])
    c.put(18, 10, fol[1])
    c.put(19, 10, fol[0])  # spout lip

    # 5) Sparkling Arcing Water Stream & Coopered Wooden Bucket!
    # Gushing crystal water stream from spout (18,11) into bucket (21,19)
    c.vline(18, 11, 14, whi[6])
    c.vline(19, 11, 18, glass[5])
    c.vline(20, 14, 19, whi[6])
    c.put(18, 15, glass[6])
    # Water splash droplets flying around bucket rim!
    c.put(17, 17, whi[6])
    c.put(23, 16, glass[6])
    c.put(25, 18, whi[6])

    # Coopered Oak Bucket Sitting on Front-Right Curb/Apron (x=17..26, y=18..27)
    # Arched wire bail handle behind water
    c.hline(19, 24, 16, steel[4])
    c.put(18, 17, steel[3])
    c.put(25, 17, steel[3])
    # Brimming turquoise-blue water surface inside bucket top (y=18..20)
    c.fill_ellipse(21.5, 19.2, 4.5, 1.6, dwood[0])
    c.fill_ellipse(21.5, 19.2, 3.7, 1.1, teal[4])
    c.hline(19, 23, 19, glass[6])
    c.put(20, 19, whi[6])
    c.put(21, 18, whi[6])

    # Bucket tapered oak staves (y=20..26) + two iron hoops (y=21, y=25)
    for by in range(20, 27):
        bx0 = 17 if by < 24 else 18
        bx1 = 26 if by < 24 else 25
        for bx in range(bx0, bx1 + 1):
            if bx == bx0 or bx == bx1:
                c.put(bx, by, dwood[0])
            elif by in (21, 25):
                c.put(bx, by, steel[5] if bx < 21 else steel[2])
            else:
                if bx <= 20:
                    c.put(bx, by, cha[6])
                elif bx == 22:
                    c.put(bx, by, dwood[1])  # stave seam
                elif bx <= 23:
                    c.put(bx, by, cha[5])
                else:
                    c.put(bx, by, wood[2])
    c.hline(18, 25, 27, dwood[0])

    # Wet water splash puddle glistening on front-right cobbles (x=22..28, y=27..29)
    c.hline(23, 27, 28, teal[3])
    c.hline(24, 26, 28, glass[5])
    c.put(25, 28, whi[6])
    c.put(15, 28, glass[5])

    return c


# =============================================================================
# 7. fm-f18-prop-rainwater-cistern (2x3 = 32x48 px) — 빗물 저장 참나무 물탱크
# =============================================================================


def build_rainwater_cistern(pal: Palette) -> PixelCanvas:
    """
    Tall iron-hooped coopered oak rainwater barrel elevated on a cross-braced
    timber trestle stand, with rainwater downspout inlet, shimmering water top,
    gleaming brass spigot & galvanized gardener's watering can.
    """
    c = PixelCanvas(32, 48)
    cedar = pal["cedar"]
    cha = pal["cha"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    fwood = pal["floorwood"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    kuro = pal["kuro"]
    stone = pal["stone"]
    teal = pal["teal"]
    glass = pal["glass"]
    yel = pal["yellow"]
    whi = pal["white"]

    # 1) Ground contact shadows under trestle & watering can (y=41..46)
    draw_ground_shadow(c, pal, 14.0, 43.5, 11.5, 2.5)
    draw_ground_shadow(c, pal, 24.5, 44.5, 6.2, 2.0)

    # 2) Heavy Cross-Braced Timber Trestle Stand (x=4..24, y=29..44)
    # Stone footing blocks under legs (y=42..44)
    for sx in (4, 19):
        c.fill_rect(sx, 42, sx + 4, 44, stone[3])
        c.hline(sx, sx + 4, 42, stone[5])
        c.hline(sx, sx + 4, 44, stone[0])

    # Rear trestle legs & diagonal X-brace (behind front posts)
    c.vline(8, 31, 41, dwood[1])
    c.vline(9, 31, 41, wood[2])
    c.line(7, 33, 20, 40, wood[2])
    c.line(7, 40, 20, 33, wood[3])
    c.hline(6, 21, 39, dwood[1])
    c.hline(6, 21, 38, wood[3])

    # Saddle cradle beam supporting barrel bottom (x=4..24, y=29..32)
    c.fill_rect(4, 29, 23, 32, cha[4])
    c.hline(4, 23, 29, cedar[6])
    c.hline(4, 23, 32, dwood[0])
    c.vline(4, 29, 32, dwood[0])
    c.vline(23, 29, 32, dwood[0])

    # Front left & right heavy square oak trestle posts (x=5..7 and x=20..22, y=31..43)
    for px in (5, 20):
        c.vline(px, 31, 42, dwood[0])
        c.vline(px + 1, 31, 42, cha[6] if px == 5 else cha[5])
        c.vline(px + 2, 31, 42, wood[2])
        c.put(px + 1, 31, steel[5])  # iron bracket bolt

    # 3) Tall Coopered Oak Rainwater Barrel (x=4..23, y=5..30)
    # Slightly bilged barrel profile across y=8..30
    for by in range(8, 31):
        bilge = 1 if 13 <= by <= 25 else 0
        bx0 = 5 - bilge
        bx1 = 22 + bilge
        for bx in range(bx0, bx1 + 1):
            if bx == bx0 or bx == bx1:
                c.put(bx, by, dwood[0])
                continue
            # Cylindrical lighting + crisp vertical oak stave seams every 3px
            rel_x = bx - 5
            is_seam = rel_x in (3, 7, 11, 15)
            h = hnoise(rel_x // 3, by, 307)
            if is_seam:
                col = wood[2] if bx < 13 else dwood[1]
            elif bx <= 8:
                col = cedar[6] if h > 160 else cha[6]
            elif bx <= 12:
                col = cha[6] if h > 140 else cha[5]
            elif bx <= 16:
                col = cha[5] if h > 150 else fwood[3]
            elif bx <= 19:
                col = wood[3] if h > 120 else wood[2]
            else:
                col = wood[1] if h > 100 else dwood[1]
            c.put(bx, by, col)

    # Barrel curved bottom chine resting in cradle (y=29..31)
    c.hline(5, 22, 30, wood[1])
    c.hline(6, 21, 31, dwood[0])

    # Three Riveted Wrought-Iron Barrel Hoops (y=11..12, y=18..19, y=25..26)
    for hy, bilge in [(11, 0), (18, 1), (25, 1)]:
        hx0 = 5 - bilge
        hx1 = 22 + bilge
        for hx in range(hx0, hx1 + 1):
            if hx == hx0 or hx == hx1:
                c.put(hx, hy, kuro[0])
                c.put(hx, hy + 1, kuro[0])
            else:
                if hx <= 9:
                    top_c, bot_c = steel[5], steel[3]
                elif hx <= 15:
                    top_c, bot_c = steel[4], kuro[2]
                else:
                    top_c, bot_c = steel[2], kuro[1]
                c.put(hx, hy, top_c)
                c.put(hx, hy + 1, bot_c)
        # Rivet highlights on hoops
        c.put(hx0 + 3, hy, steel[6])
        c.put(13, hy, steel[5])
        c.put(hx1 - 3, hy, steel[3])

    # 4) 3/4 Elliptical Cistern Top: Half-Deck Lid + Downspout Inlet + Shimmering Rainwater!
    # Outer oak chime rim ellipse (cx=13.5, cy=7.5, rx=9.0, ry=3.3)
    c.fill_ellipse(13.5, 7.5, 9.2, 3.4, dwood[0])
    c.fill_ellipse(13.5, 7.5, 8.2, 2.6, cedar[5])
    # Inner recessed water/lid ellipse
    for ty in range(5, 11):
        for tx in range(6, 22):
            dx = (tx - 13.5) / 7.4
            dy = (ty - 7.6) / 2.1
            if dx * dx + dy * dy <= 1.0:
                if tx <= 12:
                    # Left half: fitted oak cover planks supporting downspout collar
                    c.put(tx, ty, cedar[6] if ty % 2 == 0 else cha[5])
                elif tx == 13:
                    c.put(tx, ty, dwood[1])  # lid edge
                else:
                    # Right half: open rainwater reservoir glistening blue-teal!
                    if ty <= 6:
                        c.put(tx, ty, teal[2])
                    elif ty == 7:
                        c.put(tx, ty, teal[4])
                    else:
                        c.put(tx, ty, glass[5] if (tx + ty) % 2 == 0 else teal[4])
    # Bright water ripple highlights
    c.hline(15, 18, 8, glass[6])
    c.put(16, 8, whi[6])
    c.put(19, 7, whi[5])

    # Galvanized Metal Rainwater Downspout Elbow Pipe at Top-Left (x=6..12, y=1..8)
    # Vertical inlet pipe dropping into lid collar (x=8..11, y=2..7)
    for py in range(2, 8):
        c.put(8, py, kuro[0])
        c.put(9, py, ibushi[7])
        c.put(10, py, ibushi[5])
        c.put(11, py, kuro[1])
    # Top elbow curving from upper-left gutter (x=5..11, y=1..3)
    c.hline(5, 10, 1, ibushi[6])
    c.hline(5, 11, 2, ibushi[5])
    c.hline(5, 8, 3, kuro[1])
    c.vline(5, 1, 3, kuro[0])
    # Flanged collar on oak lid (x=7..12, y=7)
    c.hline(7, 12, 7, steel[4])
    c.put(8, 7, whi[5])

    # 5) Gleaming Brass Spigot & Water Drip into Foreground Watering Can!
    # Brass spigot mounted on lower-right front stave (x=16..20, y=26..29)
    c.fill_rect(16, 27, 19, 28, yel[3])
    c.hline(16, 18, 26, yel[5])   # brass T-valve handle
    c.put(17, 25, whi[6])         # specular glint on valve
    c.put(19, 28, cha[6])
    c.put(19, 29, yel[4])         # spout nozzle
    # Sparkling water droplet falling into watering can below!
    c.put(19, 31, whi[6])
    c.put(19, 32, glass[5])
    c.put(19, 34, whi[6])

    # 6) Galvanized Steel Gardener's Watering Can with Brass Rose (x=15..30, y=33..45)
    # Long angled spout + brass sprinkler rose pointing up-left (x=15..20, y=35..41)
    c.line(21, 41, 17, 37, ibushi[6])
    c.line(21, 42, 17, 38, kuro[1])
    # Brass rose head (x=15..17, y=35..37)
    c.fill_rect(15, 35, 17, 37, yel[4])
    c.put(15, 35, yel[5])
    c.put(15, 37, cha[4])
    c.put(16, 36, whi[6])

    # Arched top carry handle & rear D-handle on watering can
    c.hline(22, 26, 33, ibushi[6])
    c.vline(21, 34, 36, ibushi[5])
    c.vline(27, 34, 36, kuro[2])
    # Rear loop handle (x=28..30, y=37..42)
    c.hline(28, 30, 37, ibushi[5])
    c.vline(30, 38, 41, ibushi[4])
    c.hline(28, 30, 42, kuro[1])

    # Cylindrical galvanized watering can body (x=20..28, y=36..45)
    # 3/4 open top half-hooded with water shimmering inside
    c.fill_ellipse(24.0, 36.5, 4.2, 1.5, kuro[1])
    c.fill_ellipse(24.0, 36.5, 3.3, 0.9, teal[4])
    c.put(23, 36, whi[6])
    c.hline(24, 27, 36, ibushi[6])  # half-hood splash shield
    for cy in range(37, 45):
        for cx in range(20, 29):
            if cx in (20, 28):
                c.put(cx, cy, kuro[0])
            elif cy == 40:
                c.put(cx, cy, ibushi[7] if cx < 24 else ibushi[4])  # embossed rib
            elif cx <= 22:
                c.put(cx, cy, ibushi[7])
            elif cx <= 25:
                c.put(cx, cy, ibushi[5])
            else:
                c.put(cx, cy, ibushi[3])
    c.hline(21, 27, 45, kuro[0])

    return c


# =============================================================================
# Metadata Specification & Verification Runner
# =============================================================================


SPRITE_SPECS: List[Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas], Dict[str, object]]] = [
    (
        "fm-f18-prop-cider-screw-press",
        (32, 32),
        build_cider_screw_press,
        {
            "id": "fm-f18-prop-cider-screw-press",
            "name": "사과즙 참나무 압착기",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "prop",
                "cider-press",
                "apple",
                "orchard",
                "processing",
                "oak",
                "harvest",
            ],
            "description": "주철 스크류 핸드휠과 으깬 사과 과육이 가득 담긴 참나무 살대 바스켓, 황금빛 사과즙이 흘러내리는 나무 통을 갖춘 3/4 시점 사과즙 참나무 압착기.",
        },
    ),
    (
        "fm-f18-prop-syrup-evaporator",
        (48, 32),
        build_syrup_evaporator,
        {
            "id": "fm-f18-prop-syrup-evaporator",
            "name": "단풍 시럽 증발 화덕",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "prop",
                "evaporator",
                "maple-syrup",
                "firebox",
                "brick",
                "cordwood",
                "processing",
            ],
            "description": "붉은 벽돌 화덕 아치 위에 하얀 김이 피어오르는 격벽형 스테인리스 수액 증발 팬과 연통, 황동 추출 밸브 및 쪼갠 장작 더미를 갖춘 3/4 단풍 시럽 증발 화덕.",
        },
    ),
    (
        "fm-f18-prop-outdoor-brick-oven",
        (32, 48),
        build_outdoor_brick_oven,
        {
            "id": "fm-f18-prop-outdoor-brick-oven",
            "name": "야외 적벽돌 화덕 오븐",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": [
                "farm-valley",
                "prop",
                "brick-oven",
                "bakery",
                "hearth",
                "pizza-oven",
                "bread",
                "masonry",
            ],
            "description": "장작 보관 아치가 있는 강돌 기단 위에 둥근 적벽돌 돔과 철제 연통, 타오르는 화덕 불꽃 속 구워지는 빵, 긴 나무 화덕 삽(peel)을 갖춘 3/4 야외 적벽돌 화덕 오븐.",
        },
    ),
    (
        "fm-f18-prop-grain-winnower",
        (32, 32),
        build_grain_winnower,
        {
            "id": "fm-f18-prop-grain-winnower",
            "name": "수동 곡물 풍구 탈곡기",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "prop",
                "winnower",
                "fan-mill",
                "grain",
                "wheat",
                "harvest",
                "processing",
            ],
            "description": "황금 밀알이 수북한 상단 나무 호퍼와 주철 스포크 수동 크랭크 휠, 전통 붉은 도장·참나무 골조 송풍 통, 정선된 곡물이 쏟아져 담기는 마대 자루를 갖춘 3/4 수동 곡물 풍구 탈곡기.",
        },
    ),
    (
        "fm-f18-prop-compost-tumbler",
        (48, 32),
        build_compost_tumbler,
        {
            "id": "fm-f18-prop-compost-tumbler",
            "name": "유기농 퇴비통·나무 상자",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "prop",
                "compost",
                "tumbler",
                "cedar-bin",
                "pitchfork",
                "organic",
                "gardening",
            ],
            "description": "강철 A자 스탠드 위의 회전식 배럴 퇴비 텀블러와 기름진 부엽토·채소 부산물이 담긴 삼나무 통풍 살대 퇴비 상자, 4지 쇠스랑을 나란히 배치한 3/4 유기농 퇴비통 세트.",
        },
    ),
    (
        "fm-f18-prop-handpump-well",
        (32, 32),
        build_handpump_well,
        {
            "id": "fm-f18-prop-handpump-well",
            "name": "무쇠 수동 펌프 우물",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "prop",
                "well",
                "handpump",
                "cast-iron",
                "cobblestone",
                "bucket",
                "water",
            ],
            "description": "이끼 낀 원형 강돌 우물턱과 참나무 덮개 위에 설치된 초록 에나멜 무쇠 수동 펌프와 맑은 물줄기가 튀며 가득 차오르는 참나무 물통을 그린 3/4 무쇠 수동 펌프 우물.",
        },
    ),
    (
        "fm-f18-prop-rainwater-cistern",
        (32, 48),
        build_rainwater_cistern,
        {
            "id": "fm-f18-prop-rainwater-cistern",
            "name": "빗물 저장 참나무 물탱크",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": [
                "farm-valley",
                "prop",
                "cistern",
                "rainwater",
                "water-barrel",
                "trestle",
                "watering-can",
                "irrigation",
            ],
            "description": "튼튼한 X자 목재 가대 위에 얹힌 철제 테 참나무 대형 빗물 저장통과 홈통 유입관, 황동 수도꼭지, 아연도금 물뿌리개를 함께 구성한 3/4 빗물 저장 참나무 물탱크.",
        },
    ),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V11 farm-valley 3/4 farm processing & water props (7 Gold Standard sprites)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    args = parser.parse_args(argv)

    pal = load_ramps(args.palette)
    allowed_rgb = load_allowed_rgb(args.palette)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.meta_out.parent.mkdir(parents=True, exist_ok=True)

    meta_entries: List[Dict[str, object]] = []

    with tempfile.TemporaryDirectory(prefix="ogv2_v11_farm_processing_water_") as tmp_dir:
        stage_dir = Path(tmp_dir)
        staged: List[Tuple[str, Path, object]] = []

        for sprite_id, expected_dim, builder_fn, meta_dict in SPRITE_SPECS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )
            stage_png = stage_dir / f"{sprite_id}.png"
            canvas.img.save(stage_png, format="PNG")

            report = verify_sprite(
                stage_png,
                allowed_rgb,
                forbid_pure_black=True,
            )
            if not report.ok:
                raise RuntimeError(f"{sprite_id} failed verify_sprite: {report.errors}")
            if (
                report.palette_violations != 0
                or report.alpha_violations != 0
                or report.pure_black_pixels != 0
            ):
                raise RuntimeError(
                    f"{sprite_id}: pv={report.palette_violations} "
                    f"av={report.alpha_violations} pb={report.pure_black_pixels}"
                )
            staged.append((sprite_id, stage_png, report))
            meta_entries.append(dict(meta_dict))

        for sprite_id, stage_png, _ in staged:
            dest_png = args.out_dir / f"{sprite_id}.png"
            shutil.copy2(stage_png, dest_png)
            final_rep = verify_sprite(dest_png, allowed_rgb, forbid_pure_black=True)
            if not final_rep.ok:
                raise RuntimeError(f"{sprite_id} post-copy verify failed: {final_rep.errors}")
            fill_pct = 100.0 * final_rep.opaque_pixels / (final_rep.width * final_rep.height)
            print(
                f"[OK] {sprite_id}.png ({final_rep.width}x{final_rep.height}) "
                f"opaque={final_rep.opaque_pixels} ({fill_pct:.1f}%) "
                f"colors={final_rep.unique_colors} "
                f"pv={final_rep.palette_violations} av={final_rep.alpha_violations} "
                f"pb={final_rep.pure_black_pixels} sha256={final_rep.pixel_sha256[:16]}"
            )

    args.meta_out.write_text(
        json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[OK] Wrote metadata ({len(meta_entries)} entries) -> {args.meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
