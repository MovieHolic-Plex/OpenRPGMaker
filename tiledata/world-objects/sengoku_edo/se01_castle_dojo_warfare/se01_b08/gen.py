#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Sengoku/Edo batch se01_b08.

World: sengoku_edo / Category: se01_castle_dojo_warfare / Batch: se01_b08
Title: 무사 가옥 부엌(도마)·아궁이·쌀창고 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic Japanese Sengoku/Edo RPG top-down (distinct top plane + front face, top-left directional light)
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
TOOLKIT_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(TOOLKIT_ROOT) not in sys.path:
    sys.path.insert(0, str(TOOLKIT_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = TOOLKIT_ROOT / "palettes" / "sengoku-edo.json"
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_steam_puff(c: Canvas, cx: int, cy: int, rad: int) -> None:
    """Crisp opaque pixel steam puff with coolwhite shadow & pure white highlight."""
    wht = R["white"]
    cwh = R["coolwhite"]
    if rad <= 1:
        c.rect(cx - 1, cy, cx + 1, cy + 1, cwh[3])
        c.px(cx, cy - 1, wht[5])
        c.px(cx - 1, cy, wht[6])
        c.px(cx, cy, wht[5])
        return
    c.ellipse(cx, cy, rad + 0.4, rad * 0.72 + 0.3, cwh[2])
    c.ellipse(cx, cy - 0.3, rad - 0.3, rad * 0.65, wht[4])
    c.ellipse(cx - 0.5, cy - 0.5, max(1.0, rad - 1.0), max(0.8, rad * 0.48), wht[6])


# ---------------------------------------------------------------------------
# 1. se-w01-kit-kama — 64x32px (4x2, Class A)
# 무쇠 솥 2구 얹힌 회반죽 카마도(아궁이)
# Traditional plastered Japanese kamado hearth stove with two steaming iron rice pots.
# ---------------------------------------------------------------------------
def make_kit_kama() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    stn = R["stone"]
    kin = R["kinari"]
    crm = R["cream"]
    wht = R["white"]
    cha = R["cha"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    org = R["orange"]
    red = R["red"]
    aka = R["aka"]

    # Ground contact shadow & granite ash apron slabs under twin fireboxes
    c.rect(3, 27, 60, 30, kur[0])
    c.px(3, 30, None)
    c.px(60, 30, None)
    for ax0, ax1 in ((10, 26), (37, 53)):
        c.rect(ax0, 27, ax1, 30, kur[1])
        c.rect(ax0 + 1, 27, ax1 - 1, 29, stn[2])
        c.hline(ax0 + 1, ax1 - 1, 27, stn[3])
    # Warm fire glow spilled onto left stone hearth apron
    c.hline(15, 21, 28, aka[5])
    c.hline(16, 20, 29, aka[4])
    c.hline(43, 47, 28, aka[3])

    # --- Main Plastered Earthen Kamado Body (x=3..60, y=8..28) ---
    # Dark stone foundation plinth (y=25..28)
    c.rect(3, 9, 60, 28, kur[1])
    c.rect(4, 26, 59, 27, stn[2])
    c.hline(4, 59, 25, stn[1])

    # 3/4 Top Counter Plane of Plastered Kamado (x=4..59, y=8..17)
    # Surrounded by classic protective hardwood collar frame (카마도 나무 테두리, y=16..18)
    for y in range(9, 17):
        for x in range(5, 59):
            # Subtle central expansion seam between left & right stove bays at x=31..32
            if x == 31:
                col = kin[2]
            elif x == 32:
                col = crm[5]
            elif y == 9:
                col = wht[6] if x < 46 else crm[5]
            elif x <= 6:
                col = wht[5]
            elif x >= 57:
                col = kin[2]
            else:
                # Warm lime-plaster texture (회반죽 질감)
                base = crm[5] if (x + y < 48) else kin[4]
                if (x * 3 + y * 5) % 13 == 0:
                    base = kin[3]
                elif (x * 7 + y * 2) % 17 == 0:
                    base = wht[5]
                col = base
            c.px(x, y, col)

    # Small rear vent flues behind each pot (연기 구멍, x=25..27 and x=53..55, y=7..9)
    for vx in (26, 53):
        c.rect(vx - 1, 7, vx + 2, 9, kur[1])
        c.hline(vx, vx + 1, 7, ibu[5])
        c.px(vx, 8, kur[0])
        c.px(vx + 1, 8, ibu[2])

    # Protective Polished Zelkova Timber Rim Collar along front & side top edges (y=16..18)
    c.rect(3, 16, 60, 18, dwd[0])
    c.hline(4, 59, 16, cha[6])
    c.hline(4, 34, 16, cha[7])
    c.hline(4, 59, 17, cha[4])
    c.vline(4, 9, 16, cha[6])
    c.vline(59, 9, 16, cha[3])

    # --- Front Vertical Plastered Elevation (x=4..59, y=19..25) ---
    for y in range(19, 26):
        for x in range(4, 60):
            if x in (4, 5):
                col = kin[3]
            elif x in (58, 59):
                col = kin[0]
            elif x == 31:
                col = kin[1]
            elif y == 19:
                col = kin[2]  # shadow under wooden collar lip
            else:
                col = kin[3] if x < 38 else kin[2]
                # Slight warm soot smudge above firebox arches
                if y in (19, 20) and (13 <= x <= 23 or 40 <= x <= 50):
                    col = kin[1] if y == 20 else kin[2]
            c.px(x, y, col)

    # --- Twin Arched Firebox Mouths (아궁이 불구멍 2구) ---
    def draw_firebox(cx_f: int, active_blaze: bool) -> None:
        # Brick/iron arch surround (x=cx_f-6..cx_f+6, y=20..26)
        c.rect(cx_f - 6, 21, cx_f + 6, 26, kur[2])
        c.hline(cx_f - 5, cx_f + 5, 20, kur[2])
        c.hline(cx_f - 4, cx_f + 4, 20, ibu[3])
        c.vline(cx_f - 6, 21, 26, ibu[4])
        c.vline(cx_f + 6, 21, 26, kur[1])
        # Deep dark firebox interior
        c.rect(cx_f - 4, 21, cx_f + 4, 26, kur[0])
        if active_blaze:
            # Split burning oak logs + bright roaring embers
            c.hline(cx_f - 3, cx_f + 3, 25, aka[3])
            c.hline(cx_f - 2, cx_f + 2, 24, org[4])
            c.hline(cx_f - 1, cx_f + 1, 23, org[5])
            c.px(cx_f - 2, 23, red[4])
            c.px(cx_f + 2, 24, red[3])
            c.px(cx_f, 22, org[5])
            c.px(cx_f - 3, 26, dwd[2])
            c.px(cx_f + 3, 26, dwd[1])
        else:
            # Simmering bed of crimson charcoal & cast-iron draft door ajar
            c.hline(cx_f - 3, cx_f + 2, 25, red[2])
            c.hline(cx_f - 2, cx_f + 1, 25, org[4])
            c.px(cx_f - 1, 24, org[5])
            # Iron firebox door leaf pivoted to right side
            c.rect(cx_f + 2, 21, cx_f + 5, 26, kur[1])
            c.vline(cx_f + 3, 22, 25, stl[2])
            c.px(cx_f + 4, 23, stl[4])

    draw_firebox(18, True)
    draw_firebox(45, False)

    # Small bamboo fire-blowing tube (히후키다케) & iron tongs resting at center divider (x=30..33, y=20..27)
    c.vline(30, 20, 27, dwd[1])
    c.vline(31, 20, 27, cha[6])
    c.px(31, 22, cha[4])
    c.px(31, 25, cha[4])

    # --- Twin Cast-Iron Hagama Rice Cauldrons with Thick Wooden Kama-buta Lids ---
    def draw_hagama(cx_p: float, cy_p: float, steaming: bool) -> None:
        # Seated iron stove ring shadow on plaster counter
        c.ellipse(cx_p, cy_p + 1.8, 9.2, 4.3, kin[1])
        # Wide flanged iron wing collar (하가마 날개 테두리 tsuba, rx=8.8, ry=3.8)
        c.ellipse(cx_p, cy_p + 1.2, 8.8, 3.8, kur[0])
        for y in range(int(cy_p - 3), int(cy_p + 6)):
            for x in range(int(cx_p - 9), int(cx_p + 10)):
                dx = (x - cx_p) / 8.2
                dy = (y - (cy_p + 1.1)) / 3.2
                if dx * dx + dy * dy <= 1.0:
                    if dx + dy < -0.35:
                        col = stl[4]
                    elif dx < 0.25:
                        col = ibu[3]
                    else:
                        col = kur[2]
                    c.px(x, y, col)

        # Upper cast-iron pot belly rising above wing flange (rx=7.2, ry=3.4)
        c.ellipse(cx_p, cy_p - 0.3, 7.3, 3.5, kur[0])
        for y in range(int(cy_p - 4), int(cy_p + 4)):
            for x in range(int(cx_p - 7), int(cx_p + 8)):
                dx = (x - cx_p) / 6.6
                dy = (y - (cy_p - 0.3)) / 2.9
                if dx * dx + dy * dy <= 1.0:
                    if dx < -0.35:
                        col = stl[4] if dy < 0 else stl[3]
                    elif dx < 0.2:
                        col = stl[2]
                    else:
                        col = kur[1]
                    c.px(x, y, col)

        # Thick round cypress Kama-buta wooden lid (두꺼운 나무 솥뚜껑, rx=6.4, ry=2.9)
        c.ellipse(cx_p, cy_p - 1.5, 6.4, 2.9, dwd[0])
        for y in range(int(cy_p - 5), int(cy_p + 2)):
            for x in range(int(cx_p - 6), int(cx_p + 7)):
                dx = (x - cx_p) / 5.7
                dy = (y - (cy_p - 1.6)) / 2.2
                if dx * dx + dy * dy <= 1.0:
                    if dy > 0.55:
                        col = cha[4]  # thick lid front wood edge
                    elif dx + dy < -0.25:
                        col = cha[7]
                    elif (x + y) % 4 == 0:
                        col = ced[5]
                    else:
                        col = cha[6] if dx < 0.3 else cha[5]
                    c.px(x, y, col)

        # Classic parallel twin-bar wooden handle across kama-buta lid!
        ix = int(cx_p)
        iy = int(cy_p - 2)
        c.rect(ix - 3, iy - 2, ix + 3, iy + 1, dwd[1])
        c.hline(ix - 3, ix + 3, iy - 2, cha[7])
        c.hline(ix - 3, ix + 3, iy - 1, cha[5])
        # Transverse grip bar in center
        c.rect(ix - 1, iy - 3, ix + 1, iy + 1, dwd[0])
        c.vline(ix, iy - 3, iy, cha[7])

        if steaming:
            # Rich rising white rice-steam puffs from under left pot rim
            draw_steam_puff(c, int(cx_p - 5), int(cy_p - 5), 2)
            draw_steam_puff(c, int(cx_p - 2), int(cy_p - 7), 2)
            draw_steam_puff(c, int(cx_p + 2), int(cy_p - 8), 1)

    draw_hagama(18.0, 11.5, True)
    draw_hagama(45.0, 11.5, False)

    return c


# ---------------------------------------------------------------------------
# 2. se-w01-kit-sink — 48x32px (3x2, Class A)
# 나무 물통·국자·도마 놓인 옛 부엌 조리대
# Weathered cedar kitchen prep counter with fish cleaver, wooden tub, and ceramic jugs.
# ---------------------------------------------------------------------------
def make_kit_sink() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]
    brk = R["brick"]
    tel = R["teal"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]

    # Ground contact shadow
    c.rect(3, 28, 44, 30, kur[0])
    c.px(3, 30, None)
    c.px(44, 30, None)

    # --- Lower Cedar Frame, Corner Posts & Slatted Pot Shelf (x=2..45, y=18..29) ---
    # Dark under-counter recess
    c.rect(4, 19, 43, 27, dwd[0])
    # Slatted lower storage shelf (y=24..26)
    c.rect(5, 24, 42, 26, dwd[1])
    for sx in range(6, 41, 3):
        c.hline(sx, sx + 1, 24, ced[3])
        c.hline(sx, sx + 1, 25, wod[2])

    # Props stored on lower shelf: stacked white ceramic bowls (left) + spare wooden bucket (right)
    c.rect(9, 21, 14, 24, kur[1])
    c.hline(10, 13, 21, wht[5])
    c.hline(10, 13, 22, crm[3])
    c.hline(10, 13, 23, tel[3])
    c.rect(31, 20, 37, 24, dwd[0])
    c.rect(32, 21, 36, 24, cha[4])
    c.hline(32, 36, 22, org[3])  # bamboo hoop on lower bucket

    # Front horizontal apron beam (y=18..20) & 3 sturdy cedar legs (x=3..6, x=20..22, x=41..44)
    c.rect(2, 17, 45, 20, dwd[0])
    c.hline(3, 44, 18, ced[4])
    c.hline(3, 24, 18, ced[5])
    c.hline(3, 44, 19, wod[3])
    for lx, lw in ((3, 3), (20, 2), (42, 3)):
        c.rect(lx, 18, lx + lw, 29, dwd[0])
        c.vline(lx + 1, 19, 28, ced[4] if lx < 30 else ced[3])
        if lw == 3:
            c.vline(lx + 2, 19, 28, wod[3])

    # --- 3/4 Top Counter Plane (x=2..45, y=5..17) ---
    c.rect(2, 5, 45, 17, dwd[0])
    # Outer weathered cedar frame rim
    c.hline(3, 44, 6, ced[6])
    c.hline(3, 44, 17, ced[4])
    c.vline(3, 6, 17, ced[5])
    c.vline(44, 6, 17, wod[3])

    # LEFT HALF: Recessed Wet Nagashi Wooden Sink Basin (x=4..20, y=7..16)
    c.rect(4, 7, 20, 16, dwd[1])
    # Inner wet dark-wood walls & slatted bamboo drainage duckboard
    c.hline(5, 19, 7, dwd[0])
    c.vline(4, 7, 16, dwd[0])
    for y in range(8, 16):
        for x in range(5, 20):
            col = wod[2] if (y % 2 == 0) else dwd[2]
            if x in (7, 11, 15, 18):
                col = flw[2]  # bamboo drain slats
            c.px(x, y, col)
    # Divider curb between wet sink and dry prep counter (x=20..21)
    c.vline(20, 6, 17, ced[5])
    c.vline(21, 6, 17, dwd[1])

    # Round Hooped Cypress Water Tub (타라이/물통) inside wet sink (cx=11.5, cy=11.5)
    c.ellipse(11.5, 12.2, 5.6, 3.8, dwd[0])
    # Tub wooden stave wall
    for y in range(9, 16):
        for x in range(6, 18):
            dx = (x - 11.5) / 5.0
            dy = (y - 12.3) / 3.2
            if dx * dx + dy * dy <= 1.0:
                col = cha[6] if dx < -0.2 else (cha[5] if dx < 0.35 else cha[3])
                if y == 13:
                    col = org[4] if dx < 0.2 else org[2]  # copper/bamboo hoop
                c.px(x, y, col)
    # Tub top rim + clear brimming water
    c.ellipse(11.5, 10.6, 5.2, 2.7, dwd[1])
    c.ellipse(11.5, 10.6, 4.4, 2.1, cha[7])
    c.ellipse(11.5, 10.7, 3.6, 1.5, gls[4])
    c.hline(10, 12, 10, gls[6])
    c.px(11, 10, wht[6])

    # Bamboo Water Ladle (히샤쿠 국자) resting diagonally across tub rim!
    c.line(13, 10, 19, 6, cha[7])
    c.line(13, 11, 19, 7, dwd[1])
    c.ellipse(12.5, 10.5, 1.8, 1.3, cha[6])
    c.px(12, 10, gls[5])

    # RIGHT HALF: Dry Cedar Kitchen Prep Counter Deck (x=22..43, y=7..16)
    for y in range(7, 17):
        for x in range(22, 44):
            if y in (10, 13):
                col = wod[3]  # plank seam
            else:
                col = ced[5] if (x < 35 and y < 13) else ced[4]
                if (x + y * 3) % 9 == 0:
                    col = flw[3]
            c.px(x, y, col)

    # Thick Pale-Hinoki Cutting Board (마나이타 도마, x=23..35, y=9..15)
    c.rect(23, 10, 35, 15, dwd[1])  # board drop shadow & thickness
    c.rect(23, 9, 35, 13, cha[7])
    c.hline(24, 34, 9, crm[6])      # bright clean cypress top edge
    c.hline(23, 35, 14, cha[5])     # thick front bevel of cutting board
    # Freshly sliced red-fleshed fish fillet & white daikon rounds on board
    c.rect(25, 10, 28, 12, red[3])
    c.hline(25, 27, 10, red[5])
    c.px(26, 11, wht[6])  # fish marbling
    c.px(29, 10, wht[6])
    c.px(29, 11, crm[4])

    # Japanese Broad Steel Deba Fish Cleaver (데바 식칼) resting on board (x=30..35, y=10..13)
    c.rect(30, 10, 33, 12, stl[5])
    c.hline(30, 33, 10, stl[6])  # gleaming blade spine/bevel
    c.hline(30, 32, 12, stl[3])
    c.px(33, 13, dwd[1])
    c.line(33, 12, 35, 14, cha[6])  # magnolia wood handle

    # Pair of Glazed Ceramic Soy / Sake Jugs at Back-Right Corner (x=37..43, y=3..12)
    # Tall brown-glazed shoyu bottle (x=37..40, y=3..11)
    c.ellipse(38.5, 9.0, 2.3, 2.4, dwd[0])
    c.ellipse(38.5, 8.8, 1.6, 1.8, brk[3])
    c.px(38, 8, brk[5])
    c.rect(38, 4, 39, 7, dwd[0])
    c.px(38, 5, brk[5])
    c.px(38, 3, cha[7])  # wooden cork stopper
    # Smaller celadon/white ceramic sake/vinegar jar (x=40..43, y=7..13)
    c.ellipse(41.5, 10.5, 2.1, 2.0, kur[1])
    c.ellipse(41.5, 10.3, 1.4, 1.4, tel[4])
    c.px(41, 9, tel[5])
    c.px(41, 8, wht[6])

    return c


# ---------------------------------------------------------------------------
# 3. se-w01-kit-cupb — 48x48px (3x3, Class A)
# 격자 미닫이문 미즈야단스(식기 찬장)
# Warm dark-wood mizuya-dansu kitchen cupboard displaying stacked lacquered bowls and dishes.
# ---------------------------------------------------------------------------
def make_kit_cupb() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    wht = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    tel = R["teal"]
    yel = R["yellow"]

    # Ground contact shadow
    c.rect(4, 44, 43, 46, kur[0])
    c.px(4, 46, None)
    c.px(43, 46, None)

    # --- Main Dark-Wood Mizuya-Dansu Case Silhouette (x=3..44, y=4..45) ---
    c.rect(3, 4, 44, 45, dwd[0])
    # Recessed kick-base cutout at bottom center so left/right stiles form sturdy bracket feet
    c.rect(10, 45, 37, 45, kur[0])

    # --- 3/4 Top Plane of Cupboard (x=3..44, y=4..10) ---
    for y in range(5, 10):
        for x in range(4, 44):
            if y == 5:
                col = flw[4] if x < 34 else flw[3]
            elif x == 4:
                col = flw[4]
            elif x == 43:
                col = wod[2]
            else:
                col = wod[4] if (x + y < 38) else wod[3]
                if (x + y * 4) % 9 == 0:
                    col = flw[3]
            c.px(x, y, col)
    # Front top cornice molding (y=10..11)
    c.hline(3, 44, 10, flw[4])
    c.hline(4, 28, 10, ced[5])
    c.hline(3, 44, 11, dwd[0])

    # Small woven tea-caddy basket & blue-and-white porcelain jar atop right corner (x=31..41, y=1..8)
    # Woven bamboo basket (x=30..35, y=4..8)
    c.rect(30, 4, 35, 8, dwd[0])
    c.rect(31, 5, 34, 7, yel[3])
    c.hline(31, 34, 4, yel[4])
    c.px(32, 5, cha[6])
    # Porcelain lidded jar (x=37..41, y=2..8)
    c.ellipse(39.0, 5.5, 2.4, 2.6, kur[1])
    c.ellipse(39.0, 5.3, 1.7, 1.9, wht[5])
    c.px(38, 4, wht[6])
    c.px(39, 5, blu[3])
    c.px(40, 6, blu[4])
    c.px(39, 2, blu[4])  # lid knob

    # Outer vertical case stiles (x=4..5 and x=42..43, y=12..44)
    c.vline(4, 12, 44, wod[4])
    c.vline(5, 12, 44, wod[3])
    c.vline(42, 12, 44, wod[3])
    c.vline(43, 12, 44, dwd[2])

    # --- UPPER SECTION: Lattice Sliding Doors & Open Dish Display (x=6..41, y=12..27) ---
    c.rect(6, 12, 41, 27, dwd[0])

    # Left Sliding Lattice Door (코시도 격자 미닫이문, x=6..23, y=12..27)
    c.rect(6, 12, 23, 27, dwd[2])
    c.frame(6, 12, 23, 27, flw[3])
    c.hline(6, 23, 12, flw[4])
    c.vline(6, 12, 27, flw[4])
    # Interior dim silhouette of bowls visible behind fine wooden lattice!
    c.rect(8, 14, 21, 25, dwd[1])
    c.hline(10, 14, 18, red[1])
    c.hline(16, 19, 18, crm[1])
    c.hline(10, 15, 24, crm[1])
    # Crisp vertical & horizontal hinoki lattice muntins (격자살)
    for lx in (10, 13, 16, 19):
        c.vline(lx, 13, 26, cha[5])
    for ly in (16, 20, 23):
        c.hline(7, 22, ly, cha[4])
    # Lower wood kick panel of lattice door (y=24..26)
    c.rect(7, 24, 22, 26, wod[3])
    c.hline(7, 22, 24, flw[3])
    # Recessed black-iron oval finger pull (히키테)
    c.vline(21, 19, 21, kur[0])

    # Right Open Shelf Bay (미닫이문이 열려 보이는 칠기 그릇·백자 접시 선반, x=24..41, y=12..27)
    c.rect(24, 12, 41, 27, dwd[1])
    # Middle wooden shelf plank inside upper bay (y=19..20)
    c.hline(24, 41, 19, flw[3])
    c.hline(24, 41, 20, dwd[0])
    # Bottom runner track (y=27)
    c.hline(6, 41, 27, flw[2])

    # Top Shelf Dishes (y=13..18):
    # Stack of vermilion-and-black lacquered miso soup bowls (x=26..31, y=14..18)
    c.rect(26, 14, 31, 18, kur[0])
    c.hline(27, 30, 14, red[4])
    c.hline(26, 31, 15, red[3])
    c.hline(27, 30, 16, kur[2])
    c.hline(26, 31, 17, red[3])
    c.hline(27, 30, 18, red[2])
    c.px(27, 14, red[5])
    # Upright decorative celadon/blue-white serving plate leaning at back + stacked white dishes (x=33..39, y=13..18)
    c.ellipse(36.0, 15.5, 2.8, 2.6, blu[2])
    c.ellipse(36.0, 15.5, 2.0, 1.8, wht[5])
    c.px(35, 14, wht[6])
    c.px(36, 15, blu[4])

    # Second Shelf Dishes (y=21..26):
    # Two neat stacks of white porcelain chawan rice bowls (x=25..30 and x=31..35)
    for bx in (26, 31):
        c.rect(bx, 22, bx + 3, 26, kur[1])
        c.hline(bx, bx + 3, 22, wht[6])
        c.hline(bx, bx + 3, 23, blu[4])
        c.hline(bx, bx + 3, 24, wht[5])
        c.hline(bx, bx + 3, 25, crm[3])
    # Small red lacquer sake tokuri/cup box at right (x=36..40, y=22..26)
    c.rect(36, 22, 40, 26, red[1])
    c.rect(37, 23, 39, 25, red[3])
    c.hline(37, 39, 22, red[4])

    # Horizontal divider waist rail (y=28..29)
    c.hline(4, 43, 28, flw[4])
    c.hline(4, 43, 29, dwd[0])

    # --- MIDDLE SECTION: 3 Utensil Drawers with Forged Iron Warabite Pulls (y=30..34) ---
    for dx0, dx1 in ((6, 16), (18, 29), (31, 41)):
        c.rect(dx0, 30, dx1, 34, wod[3])
        c.hline(dx0, dx1, 30, flw[3])
        c.hline(dx0, dx1, 34, dwd[2])
        mx = (dx0 + dx1) // 2
        # Black iron lock plate & curved iron bail pull
        c.rect(mx - 1, 31, mx + 1, 33, kur[1])
        c.hline(mx - 1, mx + 1, 32, stl[4])
        c.px(mx, 31, stl[5])

    # Horizontal rail below drawers (y=35)
    c.hline(4, 43, 35, dwd[0])

    # --- LOWER SECTION: Twin Solid Zelkova Sliding Cupboard Doors (x=6..41, y=36..43) ---
    for lx0, lx1, is_l in ((6, 23, True), (24, 41, False)):
        c.rect(lx0, 36, lx1, 43, dwd[1])
        c.frame(lx0, 36, lx1, 43, wod[4] if is_l else wod[3])
        c.rect(lx0 + 2, 37, lx1 - 2, 42, wod[3] if is_l else wod[2])
        c.hline(lx0 + 2, lx1 - 2, 37, flw[3] if is_l else wod[3])
        # Subtle horizontal wood grain streak
        c.hline(lx0 + 3, lx1 - 4, 39, flw[3])
        # Iron oval finger pull
        px_pull = lx1 - 2 if is_l else lx0 + 2
        c.vline(px_pull, 39, 40, kur[0])
        c.px(px_pull, 39, stl[3])

    # Heavy Iron Dansu Corner Brackets (금구 장식)
    for cx_b in (4, 42):
        for cy_b in (12, 28, 43):
            c.rect(cx_b, cy_b, cx_b + 1, cy_b + 1, kur[1])
            c.px(cx_b, cy_b, stl[3])

    # Bottom base molding (y=44)
    c.hline(4, 43, 44, wod[3])

    return c


# ---------------------------------------------------------------------------
# 4. se-w01-kit-rice — 48x32px (3x2, Class A)
# 짚으로 묶은 쌀가마니(코메다와라) 4개 더미
# Classic cylindrical straw-bound Japanese rice bales stacked neatly on timber planks.
# ---------------------------------------------------------------------------
def make_kit_rice() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    ert = R["earth"]
    soi = R["soil"]
    kur = R["kuro"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]

    # Ground shadow beneath raised storehouse timber pallet
    c.rect(2, 28, 45, 30, kur[0])
    c.px(2, 30, None)
    c.px(45, 30, None)

    # --- Low Storehouse Timber Pallet / Duckboard (x=2..45, y=24..29) ---
    # 3 heavy cross-skid blocks (x=5..8, x=22..25, x=39..42, y=26..29)
    for kx in (5, 22, 39):
        c.rect(kx, 26, kx + 3, 29, dwd[0])
        c.rect(kx + 1, 27, kx + 2, 28, wod[3])
    # Slatted pallet plank deck (x=2..45, y=24..27)
    c.rect(2, 24, 45, 27, dwd[0])
    c.hline(3, 44, 25, flw[4])
    c.hline(3, 44, 26, flw[2])
    for gx in (11, 20, 28, 36):
        c.px(gx, 25, dwd[1])
        c.px(gx, 26, dwd[0])

    def draw_kome_dawara(x0: int, y0: int, w_b: int, h_b: int, shade_bias: int = 0) -> None:
        """Draw one plump 3/4 cylindrical straw rice bale with circular end-cap & 3 rope cinch bands."""
        x1 = x0 + w_b - 1
        y1 = y0 + h_b - 1
        # Outer dark straw outline with rounded barrel corners
        c.rect(x0, y0, x1, y1, yel[0])
        for cx_c, cy_c in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            c.px(cx_c, cy_c, None)

        # Left circular woven straw end-cap (산다와라 둥근 마구리, x=x0..x0+5)
        cap_cx = x0 + 3.0
        cap_cy = (y0 + y1) / 2.0
        cap_rx = 2.8
        cap_ry = (h_b - 2) / 2.0

        # Cylindrical straw mat body (x=x0+4..x1-1)
        rope_xs = [
            x0 + 6,
            x0 + (w_b // 2) + 1,
            x1 - 3,
        ]
        for y in range(y0 + 1, y1):
            # Normalized vertical position (-1 top .. +1 bottom) for 3/4 cylinder shading
            vn = (y - cap_cy) / max(cap_ry, 1.0)
            for x in range(x0 + 1, x1):
                # Slight waist pinch at rope cinch columns
                if x in rope_xs and (y == y0 + 1 or y == y1 - 1):
                    c.px(x, y, yel[0])
                    continue

                if x <= x0 + 5:
                    # Woven circular end-cap face
                    dx = (x - cap_cx) / cap_rx
                    if dx * dx + vn * vn <= 1.15:
                        # Radial star-laced rope spokes on end cap
                        if abs(int(x - cap_cx)) <= 1 and abs(int(y - cap_cy)) <= 1:
                            col = soi[2]  # central knot
                        elif (x + y) % 2 == 0:
                            col = yel[4 - shade_bias] if vn < 0.2 else yel[3 - shade_bias]
                        else:
                            col = cha[6 - shade_bias] if vn < 0 else ert[3]
                        c.px(x, y, col)
                    else:
                        c.px(x, y, yel[0])
                else:
                    # Braided straw cinch bands (3 tight vertical rope bindings)
                    if x in rope_xs:
                        if vn < -0.35:
                            col = cha[7] if shade_bias == 0 else cha[6]
                        elif vn < 0.35:
                            col = cha[5]
                        else:
                            col = soi[2]
                        if y % 2 == 0 and vn < 0.4:
                            col = yel[4]  # rope twist highlight
                    else:
                        # Horizontal woven rice-straw cylinder texture
                        weave = (x + (y % 2) * 2) % 4
                        if vn < -0.45:
                            col = yel[5] if (weave != 0 and shade_bias == 0) else yel[4]
                        elif vn < 0.05:
                            col = yel[4] if weave < 2 else cha[6]
                            if shade_bias > 0:
                                col = yel[3] if weave < 2 else cha[5]
                        elif vn < 0.55:
                            col = yel[3] if weave != 3 else ert[3]
                        else:
                            col = yel[1] if weave == 0 else ert[1]
                    c.px(x, y, col)

        # Crisp dark ring outline separating left circular cap from cylinder body
        for y in range(y0 + 2, y1 - 1):
            c.px(x0 + 5, y, ert[1] if y > cap_cy else ert[2])
        # Right rounded bale butt shadow
        for y in range(y0 + 2, y1 - 1):
            c.px(x1 - 1, y, yel[1] if y > cap_cy else yel[2])

    # --- 4 Clearly Countable Stacked Kome-Dawara Rice Bales ---
    # Bale 1 (Rear-left upper base / back row, slightly tucked behind): x=6..24, y=10..20
    draw_kome_dawara(6, 10, 19, 11, shade_bias=1)
    # Bale 2 (Rear-right back row): x=25..43, y=10..20
    draw_kome_dawara(25, 10, 19, 11, shade_bias=1)

    # Cast shadow across front pallet before front row
    c.hline(4, 43, 24, dwd[0])

    # Bale 3 (Front-left prime bale on pallet): x=3..23, y=14..25
    draw_kome_dawara(3, 14, 21, 12, shade_bias=0)
    # Bale 4 (Front-right prime bale on pallet, Wait — let's make it a 3-base + 1-crest pyramid OR
    # 2 front + 1 rear + 1 top crest so all 4 bales are 100% distinct and pyramid-stacked!):
    # Wait: if we do 2 front bales (Bale 1 front-left x=3..23 y=14..25, Bale 2 front-right x=24..44 y=14..25)
    # AND 2 upper-tier bales stacked right on top (Bale 3 top-left x=5..23 y=4..15, Bale 4 top-right x=24..42 y=4..15),
    # then ALL FOUR circular end-caps and ALL FOUR full cylindrical bodies are 100% visible & instantly countable as 4!
    # Let's redraw cleanly as a 2x2 double-tier stack (2 bottom bales + 2 top bales, slightly offset in 3/4 depth)!
    c.rect(3, 3, 44, 23, None)  # clear test area above pallet

    # Bottom Tier (2 heavy bales side-by-side on pallet, y=14..25):
    draw_kome_dawara(3, 14, 21, 12, shade_bias=0)   # Bottom-Left Bale (#1)
    draw_kome_dawara(24, 14, 21, 12, shade_bias=0)  # Bottom-Right Bale (#2)

    # Contact shadow in valley under upper tier bales
    c.hline(6, 41, 14, soi[0])
    c.hline(6, 41, 15, ert[1])

    # Upper Tier (2 bales nestled neatly above in 3/4 perspective, y=4..15):
    draw_kome_dawara(5, 4, 19, 11, shade_bias=0)    # Top-Left Bale (#3)
    draw_kome_dawara(24, 4, 19, 11, shade_bias=0)   # Top-Right Bale (#4)

    # Small wooden kura rice-tax tally tag (목패/공납 꼬리표) tied with red cord on front-left bale!
    c.px(16, 18, red[4])
    c.rect(15, 19, 17, 22, crm[5])
    c.px(16, 20, kur[1])
    c.px(16, 21, kur[2])

    return c


# ---------------------------------------------------------------------------
# 5. se-w01-kit-miso — 48x32px (3x2, Class A)
# 된장·간장 숙성 삼나무 대형 나무통 3개
# Row of bamboo-hooped cedar miso and soy-sauce fermentation barrels weighted with stones.
# ---------------------------------------------------------------------------
def make_kit_miso() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    mid = R["midori"]
    yel = R["yellow"]
    stn = R["stone"]
    crm = R["cream"]
    wht = R["white"]
    kur = R["kuro"]
    red = R["red"]

    # Ground contact shadow & low timber cellar sleepers
    c.rect(2, 28, 45, 30, kur[0])
    c.px(2, 30, None)
    c.px(45, 30, None)
    c.rect(3, 26, 44, 28, dwd[0])
    c.hline(4, 43, 27, wod[3])

    def draw_miso_barrel(cx_b: float, variant: int) -> None:
        """Draw a tapered 3/4 cedar fermentation barrel with braided bamboo hoops & pressing stone."""
        # Barrel spans y=8..27, top rx=6.5, bottom rx=5.5
        for y in range(10, 28):
            t = (y - 10) / 17.0
            rx = 6.4 - t * 0.9
            x0 = int(math.ceil(cx_b - rx))
            x1 = int(math.floor(cx_b + rx))
            c.px(x0 - 1, y, dwd[0])
            c.px(x1 + 1, y, dwd[0])
            is_hoop = y in (14, 15, 22, 23)
            for x in range(x0, x1 + 1):
                nx = (x - cx_b) / max(rx, 1.0)
                if y == 27:
                    col = dwd[0]
                elif is_hoop:
                    # Braided split-bamboo hoop (대나무 타가 테)
                    twist = ((x + y) % 2 == 0)
                    if nx < -0.35:
                        col = mid[6] if twist else yel[4]
                    elif nx < 0.25:
                        col = mid[5] if twist else yel[3]
                    else:
                        col = mid[3]
                else:
                    # Vertical reddish-cedar staves
                    stave_seam = ((x - int(cx_b)) % 3 == 0)
                    if stave_seam:
                        col = wod[2] if nx < 0.3 else dwd[2]
                    elif nx < -0.4:
                        col = flw[4]
                    elif nx < 0.15:
                        col = flw[3] if variant != 1 else ced[4]
                    elif nx < 0.55:
                        col = wod[3]
                    else:
                        col = dwd[2]
                c.px(x, y, col)

        if variant < 2:
            # Open cedar rim + recessed wooden pressing lid (오시부타) + heavy river stone weight!
            c.ellipse(cx_b, 10.0, 6.6, 3.1, dwd[0])
            c.ellipse(cx_b, 10.0, 5.8, 2.5, ced[5])
            # Recessed dark miso/tamari rim gap & wooden pressing lid
            c.ellipse(cx_b, 10.3, 4.9, 1.9, dwd[1])
            c.ellipse(cx_b, 10.5, 4.3, 1.6, cha[5])
            # Wooden cross-batten handle across pressing lid
            ix = int(cx_b)
            c.hline(ix - 3, ix + 3, 10, cha[6])
            # Heavy smooth grey granite pressing stone (오모시 누름돌) resting on lid!
            c.ellipse(cx_b, 9.0, 3.3, 2.1, kur[1])
            c.ellipse(cx_b, 8.8, 2.6, 1.5, stn[4])
            c.ellipse(cx_b - 0.6, 8.4, 1.4, 0.9, stn[6])
            if variant == 1:
                # Second smaller river stone stacked/nestled beside first on center barrel
                c.ellipse(cx_b + 1.6, 9.6, 1.8, 1.2, kur[1])
                c.ellipse(cx_b + 1.5, 9.5, 1.2, 0.8, stn[5])
        else:
            # Third barrel (Shoyu / aged miso): tied cream cloth/washi fermentation cover + cord + label!
            c.ellipse(cx_b, 10.2, 6.8, 3.3, dwd[1])
            # Draped pleated cloth skirt overhanging top rim (y=9..13)
            for y in range(8, 14):
                for x in range(int(cx_b - 6), int(cx_b + 7)):
                    dx = (x - cx_b) / 6.3
                    dy = (y - 10.2) / 2.8
                    if dx * dx + dy * dy <= 1.08:
                        if y >= 12 and (x % 2 == 0):
                            col = crm[3]  # cloth pleat ruffle
                        elif dx + dy < -0.2:
                            col = wht[6]
                        elif dx < 0.3:
                            col = crm[5]
                        else:
                            col = crm[3]
                        c.px(x, y, col)
            # Hemp tie rope cinching cloth cover under rim (y=12)
            c.hline(int(cx_b - 5), int(cx_b + 5), 12, yel[3])
            # Small round pressing stone atop cloth cover
            c.ellipse(cx_b, 8.8, 2.6, 1.7, kur[1])
            c.ellipse(cx_b, 8.6, 1.9, 1.1, stn[4])
            c.px(int(cx_b - 1), 8, stn[6])

        # Pasted white washi brewery/vintage label on front stave of middle barrel (variant == 1)
        if variant == 1:
            ix = int(cx_b)
            c.rect(ix - 2, 17, ix + 1, 20, crm[6])
            c.px(ix - 1, 18, kur[1])
            c.px(ix, 19, kur[2])
            c.px(ix, 17, red[3])  # red hanko seal stamp

    draw_miso_barrel(9.5, 0)
    draw_miso_barrel(23.5, 1)
    draw_miso_barrel(37.5, 2)

    return c


# ---------------------------------------------------------------------------
# 6. se-w01-kit-mort — 32x32px (2x2, Class A)
# 떡 찧는 통나무 절구(우스)·나무 떡메
# Carved tree-trunk mochi pounding mortar filled with white rice cake and wooden mallet.
# ---------------------------------------------------------------------------
def make_kit_mort() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    ert = R["earth"]
    wht = R["white"]
    crm = R["cream"]
    kur = R["kuro"]

    # --- Woven Straw Pounding Mat under Mortar (짚 자리, x=2..29, y=24..30) ---
    c.rect(3, 28, 29, 30, kur[0])
    c.px(3, 30, None)
    c.px(29, 30, None)
    for y in range(24, 29):
        for x in range(3, 29):
            if (x in (3, 28)) and (y in (24, 28)):
                continue
            if x == 3 or x == 28 or y == 24 or y == 28:
                col = ert[1]
            else:
                col = yel[3] if (x + y) % 2 == 0 else ert[3]
                if x < 10 and y == 25:
                    col = yel[4]
            c.px(x, y, col)

    # --- Carved Zelkova Tree-Trunk Usu Mortar (통나무 절구, cx=12.5, y=8..27) ---
    cx_u = 12.5
    # Mortar ground shadow on straw mat
    c.ellipse(cx_u, 26.5, 8.8, 2.3, dwd[0])

    # Contoured hourglass/barrel tree-trunk body (y=11..26)
    for y in range(11, 27):
        t = (y - 11) / 15.0
        # Slight waist cinch around middle (t=0.55) like authentic Japanese zelkova usu
        waist = 0.9 * math.sin(t * math.pi)
        rx = 8.4 - waist
        x0 = int(math.ceil(cx_u - rx))
        x1 = int(math.floor(cx_u + rx))
        c.px(x0 - 1, y, dwd[0])
        c.px(x1 + 1, y, dwd[0])
        for x in range(x0, x1 + 1):
            nx = (x - cx_u) / max(rx, 1.0)
            if y == 26:
                col = dwd[1]
            else:
                # Carved vertical wood grain & subtle adze facets
                grain = ((x * 3 + y) % 7 == 0)
                if nx < -0.45:
                    col = cha[6] if not grain else cha[5]
                elif nx < 0.1:
                    col = cha[5] if not grain else flw[3]
                elif nx < 0.55:
                    col = flw[2] if not grain else wod[3]
                else:
                    col = dwd[2]
            c.px(x, y, col)

    # Carved side carrying handle recesses on waist (y=18..19)
    c.rect(5, 18, 6, 19, dwd[1])
    c.rect(19, 18, 20, 19, dwd[0])

    # Thick 3/4 Circular Top Rim of Usu Mortar (cx=12.5, cy=10.5, rx=8.6, ry=4.1)
    c.ellipse(cx_u, 10.5, 8.7, 4.2, dwd[0])
    for y in range(6, 15):
        for x in range(4, 22):
            dx = (x - cx_u) / 7.9
            dy = (y - 10.5) / 3.5
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.50:
                    # Pale sanded end-grain wood rim
                    if dx + dy < -0.25:
                        col = yel[5]
                    elif dx < 0.3:
                        col = cha[7]
                    else:
                        col = cha[5]
                    c.px(x, y, col)
                else:
                    # Deep carved inner bowl shadow
                    c.px(x, y, flw[2] if dy < 0 else cha[4])

    # Plump Glossy White Freshly Pounded Mochi Rice-Cake Mound inside Bowl! (cx=12.5, cy=10.2)
    c.ellipse(cx_u, 10.3, 5.2, 2.4, crm[3])
    c.ellipse(cx_u, 10.0, 4.6, 2.1, wht[5])
    c.ellipse(cx_u - 0.8, 9.5, 3.0, 1.4, wht[6])
    # Soft pillowy fold highlight on mochi dough
    c.hline(10, 14, 9, wht[6])
    c.px(15, 11, crm[4])

    # --- Heavy T-Headed Wooden Kine Mochi Mallet (나무 떡메) Resting Beside & Leaning on Mortar ---
    # Long smooth hardwood shaft leaning from mallet head at bottom-right (23, 24) up-left to (27, 4)!
    # Wait: leaning up-right from (22, 23) to (28, 4) keeps shaft clean and sturdy!
    for step in range(20):
        sy = 23 - step
        sx = 22 + (step * 6) // 19
        c.rect(sx - 1, sy, sx + 1, sy, dwd[0])
        c.px(sx, sy, cha[7] if step > 10 else cha[6])
        if sy % 2 == 0:
            c.px(sx - 1, sy, cha[7])
    # Rounded handle pommel at (28, 4)
    c.px(28, 3, dwd[0])
    c.px(28, 4, yel[5])

    # Heavy cylindrical hardwood Kine hammer head resting on straw mat (x=17..28, y=21..27)
    c.rect(17, 21, 28, 27, dwd[0])
    c.px(17, 21, None)
    c.px(28, 21, None)
    c.px(17, 27, ert[1])
    c.px(28, 27, ert[1])
    for y in range(22, 27):
        for x in range(18, 28):
            if x <= 19:
                # Striking face dusted with sticky white mochi flour!
                col = wht[6] if y <= 24 else crm[4]
            elif x == 20 or x == 26:
                # Reinforcing dark wood/iron compression band
                col = dwd[2] if y >= 25 else wod[4]
            else:
                if y == 22:
                    col = cha[7]
                elif y <= 24:
                    col = cha[6]
                elif y == 25:
                    col = cha[4]
                else:
                    col = flw[2]
            c.px(x, y, col)

    return c


# ---------------------------------------------------------------------------
# 7. se-w01-kit-fish — 48x32px (3x2, Class A)
# 처마 밑 말린 생선·무·버섯 나무 건조 틀
# Timber pantry drying frame hung with split dried fish, white daikon, and herb bundles.
# ---------------------------------------------------------------------------
def make_kit_fish() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    mid = R["midori"]
    grn = R["green"]
    mos = R["moss"]
    til = R["tile"]
    stl = R["steel"]
    aka = R["aka"]
    brk = R["brick"]
    red = R["red"]
    wht = R["white"]
    crm = R["cream"]
    kur = R["kuro"]

    # Ground contact shadows under trestle feet & lower drying basket
    c.rect(3, 28, 10, 30, kur[0])
    c.rect(37, 28, 44, 30, kur[0])
    c.rect(11, 27, 36, 29, kur[0])

    # --- Lower Slatted Bamboo Cross-Rack & Woven Zaru Drying Tray (x=7..40, y=20..27) ---
    c.rect(6, 22, 41, 25, dwd[0])
    c.hline(7, 40, 23, cha[5])
    c.hline(7, 40, 24, flw[2])

    # Two oval woven bamboo zaru winnowing trays on lower rack (left: shiitake mushrooms, right: red chilies)
    # Left Zaru (cx=16.5, cy=23.5)
    c.ellipse(16.5, 23.5, 6.2, 3.0, dwd[0])
    c.ellipse(16.5, 23.4, 5.4, 2.3, yel[4])
    c.ellipse(16.5, 23.5, 4.4, 1.7, yel[3])
    # Dried brown shiitake mushroom caps with pale scored tops
    for mx, my in ((14, 23), (17, 22), (19, 24), (16, 24)):
        c.rect(mx, my, mx + 1, my + 1, wod[2])
        c.px(mx, my, cha[6])

    # Right Zaru (cx=31.0, cy=23.5)
    c.ellipse(31.0, 23.5, 6.0, 3.0, dwd[0])
    c.ellipse(31.0, 23.4, 5.2, 2.3, yel[4])
    c.ellipse(31.0, 23.5, 4.2, 1.7, yel[3])
    # Bright crimson dried togarashi chili peppers & sliced lotus/ginger
    for rx_p, ry_p in ((28, 23), (30, 22), (32, 24), (33, 23)):
        c.hline(rx_p, rx_p + 1, ry_p, red[4])
        c.px(rx_p, ry_p, red[5])

    # --- Timber A-Frame Trestle Uprights at Left & Right Ends (x=3..9 and x=38..44, y=3..29) ---
    for side_x, is_l in ((5, True), (40, False)):
        # Rear angled trestle leg
        for dy in range(25):
            y = 4 + dy
            x = side_x + (dy * 2) // 24
            c.rect(x, y, x + 2, y, dwd[0])
            c.px(x + 1, y, wod[3])
        # Front angled trestle leg
        for dy in range(26):
            y = 4 + dy
            x = side_x - (dy * 2) // 25
            c.rect(x, y, x + 2, y, dwd[0])
            c.px(x + 1, y, cha[6] if is_l else cha[5])

    # --- Top Horizontal Green-Gold Bamboo Drying Pole (x=2..45, y=4..6) ---
    c.rect(2, 4, 45, 6, dwd[0])
    c.hline(3, 44, 5, yel[4])
    c.hline(3, 26, 5, yel[5])
    # Bamboo node rings & hemp lashing knots at trestle tops
    for nx in (12, 21, 30, 38):
        c.px(nx, 5, mid[4])
    for kx in (5, 6, 40, 41):
        c.vline(kx, 4, 6, cha[4])

    # --- Hanging Pantry Items Along Upper Bamboo Pole ---
    # 1) LEFT (x=9..19, y=6..18): Pair of Butterfly-Split Salted Fish (히모노 굴비/전갱이)
    for fx in (10, 16):
        # Straw twine loop + V-shaped tail fin at top (y=6..8)
        c.px(fx + 1, 6, yel[4])
        c.px(fx, 7, til[5])
        c.px(fx + 2, 7, til[4])
        c.hline(fx, fx + 2, 8, kur[1])
        c.px(fx + 1, 8, stl[5])
        # Plump split oval fish body (y=9..16, x=fx-1..fx+3)
        c.rect(fx - 1, 9, fx + 3, 16, kur[1])
        c.px(fx - 1, 9, None)
        c.px(fx + 3, 9, None)
        c.px(fx - 1, 16, None)
        c.px(fx + 3, 16, None)
        # Left half: salted amber-salmon split meat + central white backbone; Right edge: silver-blue skin
        c.vline(fx, 9, 15, aka[6])
        c.vline(fx + 1, 9, 15, crm[5])   # central spine bone gleam
        c.vline(fx + 2, 9, 15, til[5])   # silver-blue fish skin rim
        c.px(fx, 11, brk[5])
        c.px(fx, 13, brk[5])
        # Pointed fish snout & eye at bottom (y=16..17)
        c.hline(fx, fx + 2, 16, til[4])
        c.px(fx + 1, 17, kur[1])
        c.px(fx + 1, 15, kur[0])  # dark fish eye

    # 2) CENTER (x=22..31, y=6..19): Trio of Hanging White Daikon Radishes with Green Tops!
    daikon_specs = [(23, 7, 17), (26, 8, 19), (29, 7, 16)]
    # Braided straw hanger rope across top
    c.hline(23, 30, 6, yel[4])
    for dx_r, y_top, y_bot in daikon_specs:
        # Leafy green daikon crown (y_top..y_top+2)
        c.rect(dx_r - 1, y_top, dx_r + 1, y_top + 2, grn[1])
        c.px(dx_r, y_top, grn[4])
        c.px(dx_r - 1, y_top + 1, grn[5])
        c.px(dx_r + 1, y_top + 1, mid[4])
        # Plump white radish root tapering to tip (y_top+2..y_bot)
        c.rect(dx_r - 1, y_top + 2, dx_r + 1, y_bot - 1, crm[2])
        c.vline(dx_r - 1, y_top + 3, y_bot - 2, wht[6])
        c.vline(dx_r, y_top + 2, y_bot - 1, wht[5])
        c.vline(dx_r + 1, y_top + 3, y_bot - 2, crm[3])
        c.px(dx_r, y_bot, crm[4])

    # 3) RIGHT (x=33..39, y=6..17): Hanging Herb & Dried Mushroom String Bundles
    # Herb bundle (x=33..35, y=6..15)
    c.px(34, 6, red[4])  # red string tie
    c.rect(33, 7, 35, 14, mos[0])
    c.vline(33, 8, 13, mos[4])
    c.vline(34, 7, 14, mid[5])
    c.vline(35, 8, 13, mos[2])
    c.px(33, 15, mos[3])
    c.px(35, 15, mos[2])
    # Threaded dried mushroom & persimmon/gourd skewer (x=37..39, y=6..16)
    c.vline(38, 6, 16, yel[3])
    for sy in (8, 11, 14):
        c.rect(37, sy, 39, sy + 1, dwd[1])
        c.hline(37, 38, sy, aka[6] if sy == 11 else cha[6])

    return c


# ---------------------------------------------------------------------------
# 8. se-w01-kit-well — 48x48px (3x3, Class A)
# 부엌 옆 지붕 달린 목재 우물·두레박
# Square timber-curbed Edo courtyard well with pulley wheel and wooden water bucket.
# ---------------------------------------------------------------------------
def make_kit_well() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    stn = R["stone"]
    flg = R["flagstone"]
    gls = R["glass"]
    yel = R["yellow"]
    org = R["orange"]
    wht = R["white"]
    crm = R["cream"]
    kur = R["kuro"]
    stl = R["steel"]

    # --- Wet Granite Stone Well Apron Base (x=3..44, y=35..46) ---
    c.rect(4, 44, 43, 46, kur[0])
    c.px(4, 46, None)
    c.px(43, 46, None)
    c.rect(3, 35, 44, 45, flg[0])
    c.px(3, 35, None)
    c.px(44, 35, None)
    c.px(3, 45, None)
    c.px(44, 45, None)
    for y in range(36, 45):
        for x in range(4, 44):
            if y in (39, 43) or (x + (y // 4) * 5) % 9 == 0:
                col = flg[1]  # flagstone joint mortar
            else:
                col = stn[4] if (x + y < 60) else flg[3]
            # Wet dark splash puddle on front-right stones under bucket!
            if 27 <= x <= 39 and 38 <= y <= 43 and ((x - 33) ** 2) / 30.0 + ((y - 40.5) ** 2) / 6.0 <= 1.0:
                col = gls[2] if (x + y) % 3 != 0 else gls[4]
            c.px(x, y, col)
    c.hline(4, 43, 44, flg[1])

    # --- Square Stacked-Timber Edo Well Curb (이즈츠 井筒, x=8..39, y=24..42) ---
    # Log-cabin interlocking beam ends stick out 2px at corners (x=8..9 and x=38..39)!
    # Rear top beam (y=24..26, x=8..39)
    c.rect(8, 24, 39, 32, dwd[0])
    c.hline(9, 38, 25, cha[7])
    c.hline(9, 38, 26, cha[5])

    # Deep dark water shaft inside well curb (x=13..34, y=27..31)
    for y in range(27, 32):
        for x in range(13, 35):
            if y == 27:
                col = dwd[1]  # inner shadow of back timber wall
            elif y == 28:
                col = gls[0]
            else:
                col = gls[1] if (x + y) % 5 != 0 else gls[3]
            c.px(x, y, col)
    # Subtle water reflection glint deep inside well
    c.hline(17, 21, 30, gls[4])
    c.px(18, 30, gls[5])

    # Left & Right 3/4 side beams of top curb rim (x=10..12 and x=35..37, y=25..32)
    c.rect(10, 25, 12, 32, cha[6])
    c.vline(10, 25, 32, cha[7])
    c.vline(12, 26, 32, dwd[1])
    c.rect(35, 25, 37, 32, cha[5])
    c.vline(35, 26, 32, dwd[2])
    c.vline(37, 25, 32, cha[4])

    # Front stacked timber face: 3 thick horizontal interlocking cypress tiers (y=31..42)
    tier_specs = [(31, 34, True), (35, 38, False), (39, 42, True)]
    for ty0, ty1, bright_top in tier_specs:
        c.rect(8, ty0, 39, ty1, dwd[0])
        # Main front beam (x=10..37)
        c.hline(10, 37, ty0, cha[7] if ty0 == 31 else cha[6])
        c.hline(10, 37, ty0 + 1, cha[5] if bright_top else ced[4])
        c.hline(10, 37, ty0 + 2, cha[4] if bright_top else wod[3])
        # Projecting interlocking cross-beam end-grain blocks at left (x=8..11) & right (x=36..39)
        for ex0, is_el in ((8, True), (36, False)):
            c.rect(ex0, ty0, ex0 + 3, ty1, dwd[0])
            c.rect(ex0 + 1, ty0 + 1, ex0 + 2, ty1 - 1, yel[4] if is_el else cha[5])
            c.px(ex0 + 1, ty0 + 1, yel[5] if is_el else cha[6])

    # --- Twin Sturdy Upright Cedar Roof Posts (x=10..12 and x=35..37, y=12..31) ---
    # Rear-left post & right post rising out of curb sides up to eaves
    for px0, is_l in ((10, True), (35, False)):
        c.rect(px0, 12, px0 + 2, 26, dwd[0])
        c.vline(px0 + 1, 13, 25, cha[6] if is_l else cha[4])
        if is_l:
            c.px(px0, 14, dwd[0])
    # Upper horizontal tie beam under roof (x=9..38, y=12..14)
    c.rect(9, 12, 38, 14, dwd[0])
    c.hline(10, 37, 13, cha[5])

    # --- Iron Pulley Wheel (츠루베구루마 도르래), Hemp Rope & Wooden Water Bucket ---
    # Iron bracket + pulley wheel hanging at center (cx=23.5, cy=16.5)
    c.vline(23, 14, 15, kur[1])
    c.vline(24, 14, 15, stl[3])
    c.ellipse(23.5, 17.0, 2.8, 2.8, kur[0])
    c.ellipse(23.5, 17.0, 1.9, 1.9, stl[3])
    c.px(23, 16, stl[5])
    c.px(23, 17, kur[0])  # axle pin

    # Left rope descending straight down into dark water shaft (x=21, y=17..30)
    c.vline(21, 17, 30, yel[4])
    c.vline(20, 18, 30, dwd[1])

    # Right rope descending to wooden tsurube bucket perched/suspended at front-right (x=26, y=17..22)
    c.vline(26, 17, 22, yel[4])
    # Brimming Wooden Tsurube Bucket (두레박, x=23..30, y=21..29)
    c.rect(24, 21, 29, 23, dwd[0])  # wooden bail handle bar
    c.hline(25, 28, 21, cha[6])
    c.rect(23, 23, 30, 29, dwd[0])
    # Bucket staves + twin bamboo/copper hoops
    for by in range(24, 29):
        for bx in range(24, 30):
            col = cha[6] if bx <= 25 else (cha[5] if bx <= 27 else cha[3])
            if by in (25, 27):
                col = org[4] if bx <= 27 else org[2]
            c.px(bx, by, col)
    # Brimming clear well water inside bucket top (y=23..24)
    c.hline(24, 29, 23, gls[5])
    c.hline(25, 27, 23, wht[6])

    # --- Pitched Kawara Grey-Tiled Gabled Well Roof (기와 우물 지붕, x=4..43, y=2..13) ---
    # Main ridge beam (무네가와라 용마루, x=5..42, y=2..4)
    c.rect(5, 2, 42, 4, kur[0])
    c.hline(6, 41, 3, ibu[6])
    c.hline(6, 26, 3, ibu[7])
    c.hline(6, 41, 4, kaw[3])
    # Decorative oni-gawara ridge end caps at x=5..6 and x=41..42
    for ox in (5, 41):
        c.rect(ox, 1, ox + 1, 4, kur[0])
        c.px(ox, 2, ibu[6])
        c.px(ox + 1, 3, kaw[4])

    # Sloping 3/4 Front Kawara Tile Roof Pitch (y=5..12, flaring slightly from x=5..42 to x=3..44)
    for y in range(5, 13):
         flare = (y - 5) // 3
         rx0 = 5 - flare
         rx1 = 42 + flare
         c.px(rx0, y, kur[0])
         c.px(rx1, y, kur[0])
         for x in range(rx0 + 1, rx1):
             # Vertical rounded kawara tile ribs every 3px
             rib = (x % 3)
             if y == 12:
                 # Scalloped eave nose tiles (노키마루가와라) with crisp white plaster dots!
                 col = crm[5] if rib == 1 else kur[1]
             elif rib == 0:
                 col = kaw[2]  # concave pan shadow
             elif rib == 1:
                 col = ibu[6] if (y < 9 and x < 30) else ibu[5]  # convex tile ridge highlight
             else:
                 col = kaw[4] if y < 10 else kaw[3]
             c.px(x, y, col)
    # Bottom eave shadow line (y=13)
    c.hline(4, 43, 13, kur[0])

    return c


# ---------------------------------------------------------------------------
# 9. se-w01-kit-wood — 32x32px (2x2, Class A)
# 가지런히 쌓은 참나무 장작·도끼질 통나무
# Neat stack of split stove firewood beside a scarred chopping block and iron hatchet.
# ---------------------------------------------------------------------------
def make_kit_wood() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    ert = R["earth"]
    kur = R["kuro"]
    stl = R["steel"]

    # Ground contact shadows under firewood rack & chopping block
    c.rect(2, 27, 20, 29, kur[0])
    c.ellipse(23.5, 28.5, 6.2, 2.0, kur[0])

    # --- LEFT: Neat Crib Stack of Split Oak Firewood (참나무 장작 더미, x=2..19, y=7..28) ---
    # Rear/top 3/4 receding bark cylinders of top firewood layer (x=4..18, y=7..14)
    c.rect(3, 7, 18, 15, dwd[0])
    log_cols = [(4, 7), (8, 11), (12, 14), (15, 17)]
    for lx0, lx1 in log_cols:
        for y in range(8, 15):
            for x in range(lx0, lx1 + 1):
                if x == lx0:
                    col = wod[4] if y < 12 else wod[3]
                elif x == lx1:
                    col = dwd[2]
                else:
                    col = wod[3] if (x + y) % 3 != 0 else flw[2]
                c.px(x, y, col)

    # Front Face of Stacked Split Firewood End-Grains (3 tiers of triangular/half-round split billets, y=14..27)
    c.rect(3, 14, 18, 27, dwd[0])
    billets = [
        # Bottom tier (y=23..26)
        (4, 7, 23, 26), (9, 12, 23, 26), (14, 17, 23, 26),
        # Middle tier (y=19..22)
        (4, 8, 19, 22), (10, 13, 19, 22), (15, 17, 19, 22),
        # Upper front tier (y=14..18)
        (4, 7, 14, 17), (9, 12, 14, 17), (14, 17, 14, 17),
    ]
    for bx0, bx1, by0, by1 in billets:
        for y in range(by0, by1 + 1):
            for x in range(bx0, bx1 + 1):
                if y == by0 and x < bx1:
                    col = yel[5]  # bright pale split oak heartwood edge
                elif x == bx0:
                    col = cha[7]
                elif y == by1 or x == bx1:
                    col = cha[5]
                else:
                    col = yel[4] if (x + y) % 2 == 0 else cha[6]
                c.px(x, y, col)
        # Small dark pith core dot in center of split log face
        c.px((bx0 + bx1) // 2, (by0 + by1) // 2 + 1, flw[2])

    # Twin upright wooden stake posts retaining the firewood stack (x=2..3 and x=18..19, y=8..28)
    for px0, is_l in ((2, True), (18, False)):
        c.rect(px0, 8, px0 + 1, 28, dwd[0])
        c.vline(px0 + (1 if is_l else 0), 9, 27, wod[4] if is_l else wod[3])
        c.px(px0 + (1 if is_l else 0), 8, yel[4])  # cut stake top

    # --- RIGHT: Scarred Oak Chopping Block Stump + Embedded Iron Hatchet (x=17..29, y=6..29) ---
    cx_s = 23.5
    # Rough bark vertical trunk of chopping stump (x=18..29, y=18..28)
    c.ellipse(cx_s, 27.0, 5.8, 2.2, dwd[0])
    for y in range(18, 28):
        for x in range(18, 30):
            nx = (x - cx_s) / 5.5
            if abs(nx) <= 1.0:
                if x == 18 or x == 29:
                    col = dwd[0]
                else:
                    bark_furrow = ((x * 2 + (y // 3)) % 3 == 0)
                    if bark_furrow:
                        col = dwd[1]
                    elif nx < -0.3:
                        col = wod[4]
                    elif nx < 0.35:
                        col = wod[3]
                    else:
                        col = dwd[2]
                c.px(x, y, col)

    # 3/4 Circular Sawed Top Face of Stump with Concentric Growth Rings & Axe Scars (cy=17.5)
    c.ellipse(cx_s, 17.5, 5.8, 2.8, dwd[0])
    for y in range(15, 21):
        for x in range(18, 30):
            dx = (x - cx_s) / 4.9
            dy = (y - 17.5) / 2.1
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if 0.32 <= r2 <= 0.52:
                    col = cha[5]  # growth ring
                elif dx + dy < -0.2:
                    col = yel[5]
                else:
                    col = yel[4] if dx < 0.3 else cha[6]
                c.px(x, y, col)
    # Dark chop scar notches on stump surface
    c.hline(21, 22, 18, flw[2])
    c.px(25, 18, flw[2])

    # Forged Japanese Iron Ono / Hatchet Embedded into Top of Stump!
    # Bearded dark-iron & gleaming steel axe blade embedded at x=21..25, y=11..17
    c.rect(21, 12, 25, 17, kur[0])
    c.vline(22, 13, 17, stl[5])  # sharp beveled steel cutting edge biting into wood
    c.px(22, 17, stl[6])
    c.vline(23, 12, 16, stl[3])
    c.vline(24, 12, 15, kur[2])
    c.hline(22, 24, 12, stl[4])  # top spine of axe head
    # Hardwood hatchet handle angling up-right from axe eye (24, 13) -> (29, 7)
    for step in range(7):
        hx = 24 + (step * 5) // 6
        hy = 13 - step
        c.rect(hx, hy - 1, hx + 1, hy + 1, dwd[0])
        c.px(hx, hy, cha[7])
        c.px(hx + 1, hy, cha[5])

    # Freshly split golden wood chips & billet scattered at front base (x=12..17, y=27..30)
    c.rect(12, 27, 16, 29, dwd[0])
    c.hline(13, 15, 28, yel[5])
    c.px(17, 29, yel[4])
    c.px(20, 29, yel[5])

    return c


# ---------------------------------------------------------------------------
# 10. se-w01-kit-flr — 48x32px (3x2, Class C, decal=true)
# 전통 흙바닥(도마) 납작 디딤돌(바닥)
# Walkable hard-packed grey-brown earthen kitchen doma floor with flat entry stone.
# ---------------------------------------------------------------------------
def make_kit_flr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ert = R["earth"]
    soi = R["soil"]
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]
    dwd = R["darkwood"]
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]

    # Walkable Class C decal: low-contrast, calm figure-ground, zero upright obstacles!
    # Organic hand-tamped earthen doma pad (x=1..46, y=1..30) with gentle feathered corner steps
    for y in range(1, 31):
        for x in range(1, 47):
            # Rounded irregular hand-packed earthen perimeter corners
            corner_dist = 0
            if x <= 3 and y <= 3:
                corner_dist = (4 - x) + (4 - y)
            elif x >= 44 and y <= 3:
                corner_dist = (x - 43) + (4 - y)
            elif x <= 4 and y >= 27:
                corner_dist = (5 - x) + (y - 26)
            elif x >= 43 and y >= 27:
                corner_dist = (x - 42) + (y - 26)
            if corner_dist >= 5:
                continue

            # Soft outer earthen edge bevel
            is_edge = (
                x == 1 or x == 46 or y == 30
                or (y == 29 and (x % 7 in (0, 1)))
                or corner_dist == 4
            )
            if is_edge:
                c.px(x, y, soi[2])
                continue

            # Hard-packed grey-brown tataki doma earth texture (calm smooth midtones)
            h = (x * 17 + y * 31 + (x // 4) * 7) % 19
            if h in (0, 1):
                col = pav[2]   # cool grey lime-clay pebble fleck
            elif h in (2, 3):
                col = ced[2]   # warm grey-brown tamped clay
            elif h == 4:
                col = ert[1]   # slightly richer earth grain
            else:
                col = soi[2] if (x + y > 54) else ced[2]
                if (x // 6 + y // 5) % 2 == 0 and h < 12:
                    col = wod[3]
            c.px(x, y, col)

    # --- Flush Weathered Cedar Threshold Sill Beam along North Edge (아가리카마치 경계목, x=3..44, y=2..5) ---
    c.rect(3, 2, 44, 5, wod[1])
    for x in range(4, 44):
        c.px(x, 2, flw[3] if x < 34 else ced[3])
        c.px(x, 3, flw[2] if (x % 11 != 0) else wod[2])
        c.px(x, 4, wod[2])
    # Subtle plank joint lines on flush sill
    for jx in (16, 31):
        c.vline(jx, 2, 4, wod[1])

    # --- Flat Natural Granite Kutsu-nugi-ishi Entry Stepping Stone (납작 디딤돌, x=14..33, y=8..18) ---
    # Set flush into the tamped earth (only 1px subtle stone rim, smooth walkable top!)
    for y in range(8, 19):
        for x in range(14, 34):
            dx = (x - 23.5) / 9.8
            dy = (y - 13.0) / 5.3
            # Squarish natural river-granite slab (superellipse)
            r4 = (dx * dx) ** 1.6 + (dy * dy) ** 1.6
            if r4 <= 1.05:
                if r4 >= 0.78:
                    # Flush granite bevel seated into doma earth
                    col = flg[1] if (dy > 0.2 or dx > 0.4) else flg[3]
                else:
                    # Calm, smooth dressed grey granite top face
                    speck = (x * 13 + y * 23) % 17
                    if dx + dy < -0.35:
                        col = flg[4] if speck != 0 else stn[4]
                    elif speck == 1:
                        col = flg[2]
                    else:
                        col = flg[3]
                c.px(x, y, col)

    # Smaller secondary flat round stepping stone toward kitchen path (x=34..41, y=19..25)
    for y in range(19, 26):
        for x in range(34, 42):
            dx = (x - 37.5) / 3.8
            dy = (y - 22.0) / 2.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.05:
                if r2 >= 0.72:
                    col = flg[1] if (dy > 0.2 or dx > 0.3) else flg[3]
                else:
                    col = flg[4] if (dx + dy < -0.2) else flg[3]
                c.px(x, y, col)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w01-kit-kama", 4, 2, "Class A", make_kit_kama),
    ("se-w01-kit-sink", 3, 2, "Class A", make_kit_sink),
    ("se-w01-kit-cupb", 3, 3, "Class A", make_kit_cupb),
    ("se-w01-kit-rice", 3, 2, "Class A", make_kit_rice),
    ("se-w01-kit-miso", 3, 2, "Class A", make_kit_miso),
    ("se-w01-kit-mort", 2, 2, "Class A", make_kit_mort),
    ("se-w01-kit-fish", 3, 2, "Class A", make_kit_fish),
    ("se-w01-kit-well", 3, 3, "Class A", make_kit_well),
    ("se-w01-kit-wood", 2, 2, "Class A", make_kit_wood),
    ("se-w01-kit-flr", 3, 2, "Class C (decal)", make_kit_flr),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se01_castle_dojo_warfare - Batch se01_b08 Samurai Kitchen, Kamado & Rice Granary (4x QA + 1x | sengoku-edo.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed strict palette/alpha verify: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
