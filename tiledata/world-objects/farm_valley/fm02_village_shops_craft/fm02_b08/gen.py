#!/usr/bin/env python3
"""1-Pass pixel-art generator for Farm Valley FM02 batch fm02_b08.

World: farm_valley / Wave: fm02_village_shops_craft / Batch: fm02_b08
Title: 목장 동물 놀이·반려동물·마당 소품 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + front elevation, top-left warm key light;
             Class C decal lies flat and walkable on ground).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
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

    def ellipse_outline(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                d2 = dx * dx + dy * dy
                if 0.68 <= d2 <= 1.08:
                    self.px(x, y, col)

    def shadow_oval(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. fm-w02-pet-cat-hs (32x32, 2x2, Class A)
# Cute little pitched-roof wooden farm cat house with soft cushion and milk saucer.
# ---------------------------------------------------------------------------
def make_pet_cat_hs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    rft = R["rooftile"]
    pnk = R["pink"]
    red = R["red"]
    blu = R["blue"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Ground contact shadows (house + milk saucer)
    c.shadow_oval(13.5, 27.5, 10.5, 2.5, dwd[0])
    c.shadow_oval(26.0, 27.5, 4.2, 2.0, dwd[0])

    # Wooden base porch deck (3/4 visible front step & side edge)
    c.rect(3, 24, 21, 27, wod[2])
    c.hline(3, 21, 24, ced[4])
    c.hline(4, 20, 25, ced[3])
    c.hline(3, 21, 27, dwd[0])
    c.vline(3, 24, 27, dwd[1])
    c.vline(21, 24, 27, dwd[0])
    for gx in (7, 11, 15, 19):
        c.vline(gx, 24, 26, wod[1])

    # Cabin walls (x=4..20, y=13..24) - horizontal warm cedar lap planks
    for y in range(13, 25):
        for x in range(4, 21):
            if x == 4:
                col = dwd[1]
            elif x == 20:
                col = dwd[0]
            elif (y - 13) % 3 == 0:
                col = wod[2]
            else:
                if x <= 7:
                    col = cha[6] if (y % 2 == 0) else ced[5]
                elif x <= 16:
                    col = cha[5] if (y % 3 == 1) else ced[4]
                else:
                    col = ced[2]
            c.px(x, y, col)

    # Cozy arched cat doorway (x=8..16, y=15..24)
    for y in range(15, 25):
        for x in range(8, 17):
            if y == 15 and (x <= 9 or x >= 15):
                continue
            if y == 16 and (x == 8 or x == 16):
                continue
            # Door trim vs dark warm interior
            is_trim = (
                (y == 15 and 10 <= x <= 14)
                or (y == 16 and x in (9, 15))
                or (y >= 17 and x in (8, 16))
            )
            if is_trim:
                c.px(x, y, ced[5] if x <= 12 else ced[3])
            else:
                c.px(x, y, dwd[0] if y <= 19 else dwd[1])

    # Plump soft pink/berry cushion spilling cozily out onto the porch (x=7..17, y=21..26)
    c.ellipse(12.0, 23.8, 5.2, 2.3, red[1])
    c.ellipse(12.0, 23.5, 4.5, 1.9, pnk[2])
    c.ellipse(11.6, 23.1, 3.6, 1.4, pnk[4])
    c.hline(10, 13, 22, pnk[5])
    c.px(12, 23, red[2])  # cute center button tuft

    # True 3/4 pitched shingle roof:
    # Ridge runs front-to-back from back peak (12, 2) down to front gable peak (12, 8)
    # Left slope (x=2..12) catches warm top-left sun; right slope (x=12..22) is shaded.
    for ry_off in range(0, 8):
        # Back-to-front depth extrusion (y_back=2 -> y_front=8, depth=6px)
        for d in range(0, 6):
            y_l = 2 + d + ry_off
            x_l = 12 - ry_off
            x_r = 12 + ry_off
            # Left sunlit shingle slope
            if 1 <= x_l <= 12 and 0 <= y_l < 32:
                shingle_band = (d + ry_off) % 3 == 0
                if ry_off == 7 or d == 0:
                    lcol = rft[0]
                elif shingle_band:
                    lcol = rft[3]
                else:
                    lcol = rft[5] if d >= 2 else rft[4]
                c.px(x_l, y_l, lcol)
            # Right shaded shingle slope
            if 12 <= x_r <= 23 and 0 <= y_l < 32:
                shingle_band = (d + ry_off) % 3 == 0
                if ry_off == 7 or d == 0:
                    rcol = rft[0]
                elif shingle_band:
                    rcol = rft[1]
                else:
                    rcol = rft[3] if d >= 3 else rft[2]
                c.px(x_r, y_l, rcol)

    # Ridge cap along top (x=12, y=2..8)
    for y in range(2, 8):
        c.px(12, y, rft[5] if y < 7 else ced[6])
    c.px(12, 2, rft[1])

    # Crisp cream/cedar front gable bargeboard trim (inverted V from (12,8) to (4,16) & (20,16))
    for i in range(0, 9):
        c.px(12 - i, 8 + i, ced[6] if i < 8 else dwd[1])
        c.px(12 + i, 8 + i, ced[4] if i < 8 else dwd[0])
        if i < 8:
            c.px(12 - i, 9 + i, wod[2])
            c.px(12 + i, 9 + i, dwd[1])

    # Fill upper front gable triangle (between y=9..14 under the bargeboards) + cute paw/heart emblem
    for y in range(10, 15):
        half = y - 9
        for x in range(12 - half, 12 + half + 1):
            c.px(x, y, cha[5] if x <= 12 else ced[3])
    # Tiny berry heart/fish tag at (12, 12)
    c.px(11, 12, red[3])
    c.px(13, 12, red[3])
    c.hline(11, 13, 13, red[4])
    c.px(12, 14, red[2])

    # Cute porcelain milk saucer on bottom-right (cx=26, cy=25)
    c.ellipse(26.0, 25.5, 4.2, 2.5, blu[0])
    c.ellipse(26.0, 25.2, 3.6, 2.0, blu[3])
    c.ellipse(26.0, 24.8, 3.3, 1.7, blu[5])
    # Creamy white milk pool inside saucer
    c.ellipse(26.0, 24.8, 2.3, 1.1, cwh[4])
    c.hline(25, 27, 24, wht[6])
    c.px(25, 25, wht[6])

    # Little colorful yarn/bell cat ball beside the porch (x=21..23, y=27..29)
    c.rect(20, 27, 22, 29, red[1])
    c.px(20, 27, red[4])
    c.px(21, 27, red[5])
    c.px(21, 28, red[3])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w02-pet-bird-hs (16x48, 1x3, Class A)
# Painted sky-blue wooden garden birdhouse mounted on a flower-twined timber post.
# ---------------------------------------------------------------------------
def make_pet_bird_hs() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    blu = R["blue"]
    rft = R["rooftile"]
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    yel = R["yellow"]
    stn = R["stone"]
    cwh = R["coolwhite"]

    # Ground contact shadow
    c.shadow_oval(8.5, 44.5, 5.5, 2.2, dwd[0])

    # Stone & mossy turf base collar (y=40..45, x=3..12)
    c.ellipse(7.5, 43.2, 4.8, 2.2, stn[0])
    c.ellipse(7.5, 42.8, 4.0, 1.7, stn[3])
    c.hline(5, 8, 42, stn[5])
    # Grass blades sprouting at base
    for gx, gy, gc in ((3, 42, fol[3]), (4, 41, grn[4]), (11, 42, fol[4]), (12, 43, fol[2]), (6, 44, grn[3])):
        c.px(gx, gy, gc)

    # Sturdy vertical timber post (x=6..9, y=22..43)
    for y in range(22, 44):
        c.px(6, y, dwd[1])
        c.px(7, y, cha[5] if y % 5 != 0 else cha[4])
        c.px(8, y, wod[4] if y % 4 != 0 else wod[3])
        c.px(9, y, dwd[0])

    # Diagonal wooden corbel braces under birdhouse platform (y=22..25)
    c.px(5, 22, wod[3])
    c.px(5, 23, dwd[1])
    c.px(10, 22, wod[2])
    c.px(10, 23, dwd[0])

    # Flower-twined climbing vine spiraling up the timber post (y=24..41)
    vine_pts = [
        (5, 40), (6, 39), (7, 38), (8, 37), (9, 36), (10, 35),
        (9, 34), (8, 33), (7, 32), (6, 31), (5, 30),
        (6, 29), (7, 28), (8, 27), (9, 26), (10, 25),
    ]
    for vx, vy in vine_pts:
        c.px(vx, vy, fol[2])
        if vx <= 7:
            c.px(vx - 1, vy, fol[4] if vy % 2 == 0 else grn[4])
        else:
            c.px(vx + 1, vy, fol[3])

    # Cheerful pastel garden blossoms along the vine
    # Pink flower 1 at (5, 36)
    c.px(5, 36, pnk[4])
    c.px(4, 36, pnk[5])
    c.px(5, 35, pnk[5])
    c.px(5, 37, pnk[2])
    # Yellow flower 2 at (10, 31)
    c.px(10, 31, yel[4])
    c.px(11, 31, yel[3])
    c.px(10, 30, yel[5])
    # Pink flower 3 at (5, 27)
    c.px(5, 27, pnk[4])
    c.px(4, 27, pnk[5])
    c.px(6, 27, yel[5])

    # 3/4 Cedar seed-feeder tray shelf encircling the base of the birdhouse (x=2..13, y=18..21)
    c.rect(2, 18, 13, 21, dwd[0])
    c.hline(3, 12, 18, ced[5])
    c.hline(3, 12, 19, cha[5])
    c.hline(3, 12, 20, wod[3])
    # Golden birdseed scattered on the visible 3/4 tray ledge!
    for sx in (3, 4, 11, 12):
        c.px(sx, 19, yel[5] if sx < 8 else yel[3])
    c.px(4, 18, yel[4])
    c.px(11, 18, cha[6])

    # Painted sky-blue wooden birdhouse cabin (x=3..12, y=9..18)
    for y in range(9, 19):
        for x in range(3, 13):
            if x == 3:
                col = blu[1]
            elif x == 12:
                col = blu[0]
            elif x <= 5:
                col = blu[5] if y % 3 != 0 else blu[4]
            elif x <= 9:
                col = blu[4] if y % 3 != 0 else blu[3]
            else:
                col = blu[2]
            c.px(x, y, col)

    # Round dark entry hole (x=6..9, y=12..14) + cute wooden perch peg
    c.rect(7, 12, 8, 14, dwd[0])
    c.px(6, 13, dwd[0])
    c.px(9, 13, dwd[0])
    c.hline(7, 8, 11, cwh[5])  # painted white ring top highlight
    # Perch peg jutting forward at y=16
    c.px(7, 16, cha[6])
    c.px(8, 16, cha[4])
    c.px(8, 17, blu[1])  # 1px cast shadow from peg onto blue front wall

    # True 3/4 pitched berry-shingle roof (back peak y=2 -> front peak y=5, slopes out to x=1..14)
    for ry in range(0, 6):
        for d in range(0, 4):
            y_pos = 2 + d + ry
            xl = 7 - ry
            xr = 8 + ry
            if 1 <= xl <= 7:
                c.px(xl, y_pos, rft[0] if (ry == 5 or d == 0) else (rft[5] if d >= 1 else rft[4]))
            if 8 <= xr <= 14:
                c.px(xr, y_pos, rft[0] if (ry == 5 or d == 0) else (rft[3] if d >= 2 else rft[2]))

    # Crisp white scalloped front gable fascia trim
    for i in range(0, 6):
        c.px(7 - i, 5 + i, cwh[5] if i < 5 else blu[1])
        c.px(8 + i, 5 + i, cwh[3] if i < 5 else blu[0])

    # Tiny finial knob on back-top roof ridge
    c.hline(7, 8, 1, ced[5])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w02-pet-rabbit (48x32, 3x2, Class A)
# Elevated slatted cedar rabbit hutch with wire mesh window and fresh carrots.
# ---------------------------------------------------------------------------
def make_pet_rabbit() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    stl = R["steel"]
    stw = R["straw"]
    wht = R["white"]
    pnk = R["pink"]
    aka = R["aka"]
    org = R["orange"]
    grn = R["green"]
    fol = R["foliage"]
    rft = R["rooftile"]

    # Ground contact shadow underneath elevated hutch + carrot cluster
    c.shadow_oval(21.0, 28.0, 18.0, 2.5, dwd[0])
    c.shadow_oval(41.0, 27.5, 5.2, 2.2, dwd[0])

    # Back legs (slightly darker, recessed in 3/4 depth)
    for lx in (7, 34):
        c.rect(lx, 22, lx + 1, 26, dwd[1])

    # Lower wooden stretcher rail under hutch
    c.hline(6, 36, 25, wod[2])
    c.hline(6, 36, 26, dwd[0])

    # Front stout cedar legs (x=4..6 and x=35..37, y=21..29)
    for lx in (4, 35):
        c.rect(lx, 21, lx + 2, 28, dwd[0])
        c.vline(lx + 1, 21, 27, cha[5])
        c.vline(lx + 2, 21, 27, wod[3])
        c.hline(lx, lx + 2, 28, dwd[0])

    # Hutch floor tray & frame (x=3..38, y=10..22)
    c.rect(3, 10, 38, 22, dwd[0])
    # Pull-out bottom tray plank (y=20..21)
    c.hline(4, 37, 20, cha[5])
    c.hline(4, 37, 21, wod[3])
    # Vertical cedar framing stiles
    for sx in (4, 17, 18, 37):
        c.vline(sx, 11, 20, cha[5] if sx in (4, 18) else wod[3])

    # LEFT COMPARTMENT (x=5..16, y=11..19): Warm slatted cedar sleeping box door
    for y in range(11, 20):
        for x in range(5, 17):
            if (y - 11) % 2 == 0:
                c.px(x, y, cha[6] if x <= 10 else ced[4])
            else:
                c.px(x, y, cha[4] if x <= 10 else wod[3])
    # Iron hinges & wooden turn-button latch
    c.hline(5, 6, 13, stl[2])
    c.hline(5, 6, 18, stl[2])
    c.rect(14, 15, 15, 16, stl[4])
    c.px(15, 16, stl[1])

    # RIGHT COMPARTMENT (x=19..36, y=11..19): Wire-mesh window with straw & peeking white bunny!
    c.rect(19, 11, 36, 19, dwd[0])
    c.rect(20, 12, 35, 18, dwd[1])
    # Golden straw bedding along bottom of cage (y=17..18)
    for x in range(20, 36):
        c.px(x, 18, stw[3] if x % 2 == 0 else stw[4])
        if x % 3 != 1:
            c.px(x, 17, stw[5] if x % 2 == 0 else cha[6])
    # Cute little white rabbit nestled inside (x=25..30, y=13..17)
    c.rect(26, 15, 30, 17, wht[5])
    c.hline(26, 29, 14, wht[6])
    c.vline(26, 12, 14, wht[6])  # left bunny ear
    c.vline(28, 12, 14, pnk[4])  # inner pink ear
    c.px(25, 16, pnk[3])         # tiny pink nose

    # Crisp galvanized steel wire-mesh overlay across x=19..36, y=11..19
    for y in range(11, 20):
        for x in range(19, 37):
            if x in (19, 36) or y in (11, 19):
                c.px(x, y, ced[3])
            elif (x + y) % 3 == 0:
                c.px(x, y, stl[4] if x < 28 else stl[3])

    # True 3/4 sloped weatherboard roof (x=2..39, y=2..10):
    # Large visible top plane (y=3..8) sloping slightly forward + 2px front fascia (y=9..10)
    c.rect(2, 2, 39, 10, rft[0])
    for y in range(3, 9):
        for x in range(3, 39):
            # Shingled/boarded roof surface catching warm top-left daylight
            plank_seam = (x % 6 == 0) or (y == 6)
            if plank_seam:
                col = rft[2]
            elif y <= 4:
                col = rft[5] if x < 28 else rft[4]
            elif y <= 7:
                col = rft[4] if x < 26 else rft[3]
            else:
                col = rft[5]  # bright front roof brow highlight
            c.px(x, y, col)
    # Front roof overhang trim (y=9..10)
    c.hline(3, 38, 9, ced[6])
    c.hline(3, 38, 10, wod[2])

    # Helper to draw crisp fresh orange carrots with leafy green tops
    def draw_carrot(ox: int, oy: int, flip: bool = False) -> None:
        if not flip:
            # Orange root pointing left-down, leafy green top on right
            c.hline(ox, ox + 4, oy, aka[5])
            c.hline(ox + 1, ox + 4, oy + 1, org[3])
            c.px(ox - 1, oy + 1, aka[4])
            c.px(ox + 2, oy, aka[6])
            # Feathery greens
            c.px(ox + 5, oy, grn[3])
            c.px(ox + 6, oy - 1, grn[5])
            c.px(ox + 6, oy + 1, fol[4])
            c.px(ox + 7, oy, grn[4])
        else:
            c.hline(ox, ox + 4, oy, aka[5])
            c.hline(ox, ox + 3, oy + 1, org[3])
            c.px(ox + 5, oy + 1, aka[4])
            c.px(ox + 1, oy, aka[6])
            c.px(ox - 1, oy, grn[3])
            c.px(ox - 2, oy - 1, grn[5])
            c.px(ox - 2, oy + 1, fol[4])

    # Woven shallow feed basket + fresh carrots on right-front ground (x=37..45, y=22..29)
    c.ellipse(41.5, 25.5, 4.5, 2.6, dwd[0])
    c.ellipse(41.5, 25.0, 3.8, 2.0, cha[4])
    c.hline(39, 44, 24, cha[6])
    draw_carrot(39, 24, flip=False)
    draw_carrot(37, 27, flip=True)
    # Bonus carrot tucked onto the hutch mesh sill!
    c.hline(22, 24, 19, aka[5])
    c.px(25, 19, grn[4])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w02-pet-pond (48x32, 3x2, Class B)
# Pebble-rimmed backyard garden pond dotted with green lily pads and orange koi fish.
# ---------------------------------------------------------------------------
def make_pet_pond() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    flg = R["flagstone"]
    tel = R["teal"]
    gls = R["glass"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    pnk = R["pink"]
    wht = R["white"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    dwd = R["darkwood"]

    # Organic kidney-bean pond equation helper
    def pond_dist(x: float, y: float) -> float:
        # Slight kidney curve: center shifts up slightly in middle, down at lobes
        bend = 1.4 * math.sin((x - 8.0) / 32.0 * math.pi)
        dx = (x - 24.0) / 19.5
        dy = (y - (16.8 - bend)) / 10.8
        return dx * dx + dy * dy

    # Soft ground contact shadow under outer stones (bottom-right)
    for y in range(6, 31):
        for x in range(4, 46):
            if pond_dist(x - 1.2, y - 1.2) <= 1.06:
                c.px(x, y, dwd[0])

    # Deep pond water basin + 3/4 submerged northern stone wall drop
    for y in range(4, 29):
        for x in range(3, 45):
            d = pond_dist(x, y)
            if d <= 0.68:
                # Check if just below northern rim -> 2px vertical submerged stone bank (3/4 depth!)
                d_above = pond_dist(x, y - 2.2)
                if d_above > 0.68:
                    c.px(x, y, stn[1] if pond_dist(x, y - 1.1) > 0.68 else tel[0])
                else:
                    # Rich teal/glass water gradient (deeper near edges/north, brighter toward sun center)
                    if d > 0.52 or y < 11:
                        c.px(x, y, tel[1] if (x + y) % 5 != 0 else gls[2])
                    elif d > 0.30:
                        c.px(x, y, tel[2] if (x * 3 + y) % 7 != 0 else gls[3])
                    else:
                        c.px(x, y, tel[3] if (x + y) % 4 != 0 else gls[4])

    # Natural rounded river pebbles & boulders forming the entire pond rim
    pebbles = [
        # Back/north arc (left to right)
        (9, 10, 3.2, 2.2, stn), (14, 7, 3.6, 2.3, flg), (20, 6, 3.8, 2.2, stn),
        (26, 6, 3.5, 2.1, flg), (32, 7, 3.8, 2.4, stn), (37, 9, 3.4, 2.3, flg),
        # Left & right ends
        (6, 14, 3.2, 2.6, flg), (5, 19, 3.4, 2.7, stn), (7, 23, 3.6, 2.4, flg),
        (41, 13, 3.4, 2.5, stn), (42, 18, 3.5, 2.7, flg), (40, 23, 3.6, 2.5, stn),
        # Front/south arc (overlapping cleanly in 3/4 foreground)
        (12, 25, 3.8, 2.4, stn), (18, 26, 4.0, 2.4, flg), (24, 26, 3.8, 2.3, stn),
        (30, 26, 4.0, 2.4, flg), (35, 25, 3.6, 2.4, stn),
    ]
    for cx, cy, rx, ry, ramp in pebbles:
        x_min, x_max = max(0, int(cx - rx - 1)), min(47, int(cx + rx + 1))
        y_min, y_max = max(0, int(cy - ry - 1)), min(31, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                r2 = nx * nx + ny * ny
                if r2 <= 1.0:
                    if r2 >= 0.72:
                        col = ramp[0]
                    elif nx + ny < -0.45:
                        col = ramp[-1] if ramp is stn else ramp[-1]
                    elif nx + ny < 0.15:
                        col = ramp[4] if len(ramp) > 5 else ramp[3]
                    elif nx + ny < 0.55:
                        col = ramp[2]
                    else:
                        col = ramp[1]
                    c.px(x, y, col)

    # Lush mossy cushions & garden wildflowers tucked among the rim stones
    moss_spots = [(11, 7), (12, 8), (34, 6), (35, 7), (6, 21), (7, 22), (39, 25), (15, 26)]
    for mx, my in moss_spots:
        c.px(mx, my, mos[3])
        c.px(mx, my - 1, mos[4])
        c.px(mx + 1, my, fol[3])
    # Cheerful yellow & pink bankside flowers at top-left (9, 7) and bottom-right (38, 24)
    c.px(10, 6, fol[4])
    c.px(10, 5, yel[5])
    c.px(11, 6, yel[4])
    c.px(39, 23, fol[4])
    c.px(40, 22, pnk[5])
    c.px(39, 22, pnk[4])

    # Delicate water surface sparkles
    for wx, wy in ((19, 12), (20, 12), (29, 18), (30, 18), (15, 19)):
        c.px(wx, wy, gls[5])

    # Two graceful orange-and-white calico koi fish swimming in clear water
    # Koi 1 (x=20..26, y=13..16, swimming top-right)
    c.hline(21, 25, 14, aka[5])
    c.hline(20, 24, 15, org[4])
    c.px(23, 14, wht[6])  # calico white patch
    c.px(24, 14, aka[6])
    c.px(25, 13, aka[5])  # head nose
    c.px(19, 15, aka[4])  # tail waist
    c.px(18, 14, org[5])  # forked tail fin
    c.px(18, 16, aka[4])

    # Koi 2 (x=15..20, y=20..22, swimming right-down)
    c.hline(16, 19, 21, org[4])
    c.hline(17, 20, 22, aka[5])
    c.px(18, 21, wht[5])
    c.px(15, 20, org[5])  # tail fin
    c.px(15, 21, aka[4])

    # Three floating notched green lily pads + blooming pink water lily
    def draw_lilypad(lx: int, ly: int, has_flower: bool = False) -> None:
        # 1px dark water drop shadow
        c.ellipse(lx + 0.5, ly + 0.8, 3.2, 2.0, tel[0])
        c.ellipse(lx, ly, 3.1, 1.9, fol[3])
        c.ellipse(lx - 0.3, ly - 0.2, 2.3, 1.3, grn[4])
        c.px(lx - 1, ly - 1, grn[5])
        # Pac-man V-notch on right side
        c.px(lx + 2, ly, tel[2])
        c.px(lx + 3, ly, tel[2])
        if has_flower:
            c.hline(lx - 1, lx + 1, ly - 1, pnk[4])
            c.hline(lx - 1, lx + 1, ly, pnk[3])
            c.px(lx, ly - 2, pnk[5])
            c.px(lx, ly - 1, yel[5])  # golden stamen center

    draw_lilypad(14, 14, has_flower=True)
    draw_lilypad(33, 13, has_flower=False)
    draw_lilypad(28, 21, has_flower=False)

    return c


# ---------------------------------------------------------------------------
# 5. fm-w02-pet-wash (32x32, 2x2, Class A)
# Iron-banded oak washtub brimming with white soapsuds and a ridged wooden washboard.
# ---------------------------------------------------------------------------
def make_pet_wash() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    pnk = R["pink"]
    blu = R["blue"]

    # Ground contact shadow
    c.shadow_oval(16.0, 28.2, 11.8, 2.8, dwd[0])

    # Tapered coopered oak barrel body (y=13..28, top rx=11 -> bottom rx=9.5 around cx=15)
    for y in range(13, 29):
        t = (y - 13) / 15.0
        half_w = int(round(11.0 - 1.6 * t))
        xl, xr = 15 - half_w, 15 + half_w
        # Slight downward curve on bottom & hoops in 3/4 perspective
        for x in range(xl, xr + 1):
            curve_y = int(round(1.6 * (1.0 - ((x - 15.0) / max(half_w, 1)) ** 2)))
            yy = min(29, y + (1 if y >= 27 and abs(x - 15) <= 6 else 0))
            if x == xl:
                col = dwd[1]
            elif x == xr or y == 28:
                col = dwd[0]
            else:
                # Cylindrical oak stave shading + vertical stave seams every 3px
                is_seam = (x - xl) % 3 == 0
                nx = (x - 15.0) / max(half_w, 1)
                if is_seam:
                    col = wod[2] if nx < 0.2 else wod[1]
                elif nx < -0.45:
                    col = cha[6]
                elif nx < 0.05:
                    col = cha[5]
                elif nx < 0.50:
                    col = cha[4]
                else:
                    col = wod[2]
            c.px(x, yy, col)

            # Two curved dark forged iron hoops wrapping around front cylinder
            hoop_y1 = 18 + (1 if curve_y >= 1 else 0)
            hoop_y2 = 24 + (1 if curve_y >= 1 else 0)
            if y in (hoop_y1, hoop_y2) and xl < x < xr:
                nx = (x - 15.0) / max(half_w, 1)
                hcol = stl[4] if nx < -0.35 else (stl[2] if nx < 0.35 else stl[1])
                c.px(x, y, hcol)
    # Iron hoop rivets
    c.px(9, 19, stl[5])
    c.px(20, 19, stl[3])
    c.px(10, 25, stl[5])
    c.px(19, 25, stl[3])

    # Side wooden handle ears on left (x=3..4, y=10..14) and right (x=26..27, y=10..14)
    c.rect(3, 10, 5, 14, dwd[1])
    c.vline(4, 11, 13, cha[6])
    c.rect(25, 10, 27, 14, dwd[0])
    c.vline(26, 11, 13, wod[3])

    # 3/4 Elliptical oak rim top (cx=15, cy=13.5, rx=11.0, ry=4.6)
    c.ellipse(15.0, 13.5, 11.2, 4.8, dwd[1])
    c.ellipse(15.0, 13.5, 10.2, 4.1, cha[5])
    # Soapy sky-blue water inside tub
    c.ellipse(15.0, 13.7, 9.0, 3.3, gls[3])
    c.ellipse(14.5, 13.5, 7.6, 2.6, gls[5])

    # Ridged wooden washboard leaning at an angle out of the tub toward top-right (x=14..25, y=2..15)
    # Draw angled washboard frame
    for wy in range(3, 16):
        shift = (15 - wy) // 4  # slight lean to right as it rises
        bx0 = 14 + shift
        bx1 = 23 + shift
        for bx in range(bx0, bx1 + 1):
            if bx == bx0:
                c.px(bx, wy, dwd[1])
            elif bx == bx1 or wy == 3:
                c.px(bx, wy, dwd[0])
            elif wy in (4, 5) or bx in (bx0 + 1, bx1 - 1):
                # Wooden frame stiles & top header bar
                c.px(bx, wy, cha[6] if bx <= bx0 + 3 else cha[4])
            else:
                # Corrugated galvanized zinc scrubbing plate!
                c.px(bx, wy, stl[5] if wy % 2 == 0 else stl[2])
                if wy % 2 == 0 and bx == bx0 + 2:
                    c.px(bx, wy, cwh[5])

    # Billowing white soapsuds brimming around the washboard base & tub rim!
    suds_puffs = [
        (9.0, 13.5, 3.2, 2.0),
        (13.0, 12.5, 3.4, 2.2),
        (17.5, 14.2, 3.5, 2.0),
        (21.5, 13.8, 2.8, 1.8),
        (12.0, 15.0, 3.6, 1.8),
    ]
    for sx, sy, srx, sry in suds_puffs:
        c.ellipse(sx, sy, srx, sry, cwh[3])
        c.ellipse(sx - 0.3, sy - 0.3, srx - 0.7, sry - 0.5, wht[5])
        c.ellipse(sx - 0.5, sy - 0.5, max(0.8, srx - 1.5), max(0.6, sry - 1.0), wht[6])
    # Iridescent soap bubble highlights + foam dab on washboard
    c.px(10, 12, pnk[5])
    c.px(15, 12, gls[6])
    c.px(18, 11, wht[6])
    c.px(19, 11, cwh[4])

    # Small blue folded cotton washcloth draped over front-left tub edge (x=6..9, y=15..20)
    c.rect(6, 16, 9, 20, blu[1])
    c.rect(6, 15, 8, 19, blu[4])
    c.vline(6, 15, 18, blu[5])
    c.hline(6, 8, 15, blu[5])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w02-pet-line (64x32, 4x2, Class A)
# Twin timber poles strung with freshly washed white sheets, overalls, and gingham shirts.
# ---------------------------------------------------------------------------
def make_pet_line() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    stw = R["straw"]
    wht = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    nvy = R["navy"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    stn = R["stone"]
    fol = R["foliage"]

    # Ground contact shadows under poles and beneath hanging laundry line
    c.shadow_oval(7.0, 28.5, 4.5, 2.0, dwd[0])
    c.shadow_oval(56.5, 28.5, 4.5, 2.0, dwd[0])
    for sx in range(11, 53):
        if sx not in (24, 25, 38, 39):
            c.px(sx, 28, dwd[0])

    # Helper to draw a 3/4 T-bar timber clothesline post
    def draw_pole(px: int) -> None:
        # Stone & turf base collar
        c.ellipse(px + 1.0, 28.0, 3.5, 1.6, stn[1])
        c.hline(px - 1, px + 3, 27, stn[4])
        c.px(px - 2, 27, fol[4])
        c.px(px + 4, 28, fol[3])
        # Vertical post (3px wide + dark outlines)
        for y in range(4, 28):
            c.px(px - 1, y, dwd[1])
            c.px(px, y, cha[6] if y % 5 != 0 else cha[5])
            c.px(px + 1, y, wod[4])
            c.px(px + 2, y, dwd[0])
        # 3/4 angled top crossbeam (back arm at y=3..4, front arm at y=6..7) showing 2 parallel lines!
        c.line(px - 3, 3, px + 4, 7, dwd[0])
        c.line(px - 3, 4, px + 4, 8, dwd[0])
        for i in range(0, 7):
            bx = px - 2 + i
            by = 3 + (i // 2)
            c.px(bx, by, cha[6] if i < 4 else cha[4])
            c.px(bx, by + 1, wod[3])

    draw_pole(6)
    draw_pole(56)

    # Back clothesline (y=4..6 sagging gently) & back towel/pillowcase layer for true 3/4 depth!
    for x in range(5, 56):
        sag = int(round(1.5 * math.sin((x - 5) / 51.0 * math.pi)))
        c.px(x, 4 + sag, stw[2])

    # Small cream/pastel-pink pillowcase hanging on the BACK line behind the gap (x=21..27, y=5..16)
    for y in range(6, 16):
        for x in range(21, 28):
            if x in (21, 27) or y == 15:
                c.px(x, y, pnk[1])
            else:
                c.px(x, y, pnk[4] if x <= 24 else pnk[3])

    # Front clothesline (y=6..8 gentle catenary sag)
    def line_y(x: int) -> int:
        return 6 + int(round(1.8 * math.sin((x - 8) / 49.0 * math.pi)))

    for x in range(8, 58):
        c.px(x, line_y(x), stw[3] if x % 2 == 0 else stw[4])

    # ITEM A on front line: Crisp freshly washed white cotton bedsheet (x=10..23, y=7..25)
    for x in range(10, 24):
        top_y = line_y(x)
        # Fluttering wave along bottom hem
        bot_y = 24 + (1 if (x in (12, 13, 18, 19, 20)) else 0)
        for y in range(top_y + 1, bot_y + 1):
            if x == 10 or y == top_y + 1:
                col = cwh[2]
            elif x == 23 or y == bot_y:
                col = cwh[1]
            elif x in (14, 19):
                # Soft vertical cloth fold shadow pleats
                col = cwh[4] if y < 20 else cwh[3]
            elif x in (11, 12, 15, 16, 20):
                col = wht[6]
            else:
                col = wht[5]
            c.px(x, y, col)
    # Wooden clothespins on sheet
    for cpx in (11, 22):
        cy = line_y(cpx)
        c.vline(cpx, cy - 1, cy + 1, cha[6])

    # ITEM B on front line: Blue denim farm overalls (x=26..37, y=8..26)
    oy = line_y(31)
    # Shoulder straps
    for sx in (28, 35):
        c.vline(sx, oy, oy + 4, nvy[1])
        c.vline(sx + 1, oy, oy + 4, blu[4])
        c.vline(sx, oy - 1, oy, cha[6])  # clothespin
    # Bib chest & waist (x=27..36, y=oy+4..oy+10)
    for y in range(oy + 4, oy + 11):
        for x in range(27, 37):
            if x in (27, 36) or y == oy + 4:
                c.px(x, y, nvy[1])
            elif y == oy + 8:
                c.px(x, y, blu[2])  # waist seam
            else:
                c.px(x, y, blu[4] if x <= 32 else blu[3])
    # Brass bib buttons & chest pocket stitching
    c.px(29, oy + 5, yel[5])
    c.px(35, oy + 5, yel[4])
    c.rect(30, oy + 6, 33, oy + 7, blu[2])
    c.hline(30, 33, oy + 6, blu[5])
    # Two separated denim pant legs (left x=27..31, right x=32..36, y=oy+11..25)
    for leg_x0, leg_x1 in ((27, 31), (32, 36)):
        for y in range(oy + 11, 26):
            for x in range(leg_x0, leg_x1 + 1):
                if x in (leg_x0, leg_x1):
                    c.px(x, y, nvy[1])
                elif y == 25:
                    c.px(x, y, nvy[1])
                elif y == 24:
                    # Rolled light-blue inner denim cuffs!
                    c.px(x, y, cwh[4] if x < leg_x1 - 1 else cwh[2])
                else:
                    c.px(x, y, blu[4] if x == leg_x0 + 1 else blu[3])

    # ITEM C on front line: Red-and-white gingham check country shirt (x=40..52, y=7..23)
    sy_top = line_y(46)
    # Outstretched short sleeves (x=39..41 and x=51..53, y=sy_top+1..sy_top+6)
    for y in range(sy_top + 1, sy_top + 7):
        for x in range(39, 54):
            if 41 <= x <= 51 or (y <= sy_top + 5):
                # Border outline
                is_edge = (
                    y == sy_top + 1
                    or (y == sy_top + 6 and (x <= 40 or x >= 52))
                    or x in (39, 53)
                )
                if is_edge:
                    c.px(x, y, red[1])
                else:
                    # Crisp 2x2 gingham woven check!
                    gx = (x // 2) % 2
                    gy = (y // 2) % 2
                    if gx == 0 and gy == 0:
                        c.px(x, y, wht[6])
                    elif gx == 1 and gy == 1:
                        c.px(x, y, red[3])
                    else:
                        c.px(x, y, pnk[4])
    # Shirt body torso (x=41..51, y=sy_top+6..22)
    for y in range(sy_top + 6, 23):
        for x in range(41, 52):
            if x in (41, 51) or y == 22:
                c.px(x, y, red[1])
            elif x == 46:
                # White button placket down center
                c.px(x, y, wht[6] if y % 3 != 0 else red[2])
            else:
                gx = (x // 2) % 2
                gy = (y // 2) % 2
                if gx == 0 and gy == 0:
                    c.px(x, y, wht[6] if x < 48 else wht[5])
                elif gx == 1 and gy == 1:
                    c.px(x, y, red[3] if x < 48 else red[2])
                else:
                    c.px(x, y, pnk[4] if x < 48 else pnk[3])
    # Crisp white shirt collar & clothespins at shoulders
    c.hline(44, 48, sy_top + 2, wht[6])
    c.vline(42, sy_top - 1, sy_top + 1, cha[6])
    c.vline(50, sy_top - 1, sy_top + 1, cha[6])

    # Cute little wicker laundry/clothespin basket beside left pole (x=9..15, y=24..29)
    c.rect(9, 25, 15, 29, dwd[0])
    c.rect(10, 25, 14, 28, cha[4])
    c.hline(9, 15, 24, cha[6])
    c.hline(10, 13, 23, wht[6])  # folded towel peeking out of basket

    return c


# ---------------------------------------------------------------------------
# 7. fm-w02-pet-tire (32x48, 2x3, Class A)
# Playful suspended rubber tire swing hung by thick hemp rope from a sturdy timber beam.
# ---------------------------------------------------------------------------
def make_pet_tire() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    stw = R["straw"]
    kur = R["kuro"]
    tar = R["tarmac"]
    asp = R["asphalt"]
    stl = R["steel"]
    stn = R["stone"]
    fol = R["foliage"]
    pnk = R["pink"]

    # Ground contact shadows: left post base, right post base, and floating tire shadow!
    c.shadow_oval(6.0, 44.0, 4.2, 2.0, dwd[0])
    c.shadow_oval(25.5, 44.0, 4.2, 2.0, dwd[0])
    c.shadow_oval(16.0, 44.2, 5.8, 2.0, dwd[0])

    # Left & right stone footing pads + grass tufts (y=41..45)
    for bx in (5, 25):
        c.ellipse(bx + 0.5, 43.2, 3.6, 1.8, stn[0])
        c.hline(bx - 2, bx + 2, 42, stn[4])
        c.hline(bx - 1, bx + 2, 43, stn[2])
    c.px(2, 43, fol[4])
    c.px(3, 42, fol[5])
    c.px(28, 43, fol[3])
    c.px(29, 42, pnk[4])

    # Sturdy vertical timber posts (left x=4..7, right x=24..27, y=7..42)
    for px0 in (4, 24):
        for y in range(7, 43):
            c.px(px0, y, dwd[1])
            c.px(px0 + 1, y, cha[6] if y % 6 != 0 else cha[5])
            c.px(px0 + 2, y, cha[4] if y % 5 != 0 else wod[4])
            c.px(px0 + 3, y, dwd[0])

    # Diagonal upper corner knee braces (y=8..13) for rock-solid carpentry craft
    for i in range(0, 5):
        # Left brace
        c.px(8 + i, 12 - i, cha[5])
        c.px(8 + i, 13 - i, dwd[0])
        # Right brace
        c.px(23 - i, 12 - i, wod[3])
        c.px(23 - i, 13 - i, dwd[0])

    # Heavy horizontal top timber header beam (x=2..29, y=2..8):
    # True 3/4 geometry: sunlit top plane (y=3..4) + front elevation face (y=5..7)
    c.rect(2, 2, 29, 8, dwd[0])
    c.hline(3, 28, 3, ced[6])
    c.hline(3, 28, 4, cha[6])
    c.hline(3, 28, 5, cha[5])
    c.hline(3, 28, 6, cha[4])
    c.hline(3, 28, 7, wod[3])
    # End-grain wood squares & forged iron brackets at beam ends
    for ex in (4, 25):
        c.rect(ex, 5, ex + 2, 7, stl[2])
        c.px(ex, 5, stl[5])

    # Thick braided hemp rope wrapped over top beam (x=14..17, y=2..8) & hanging down (y=9..22)
    for rx in range(14, 18):
        c.vline(rx, 2, 8, stw[1] if rx == 17 else (stw[5] if rx == 14 else stw[3]))
    for y in range(9, 22):
        # Twisted 2px braided hemp strand + 1px dark rope contour
        c.px(14, y, stw[1])
        c.px(15, y, stw[5] if y % 2 == 0 else stw[3])
        c.px(16, y, stw[3] if y % 2 == 0 else cha[6])
        c.px(17, y, dwd[1])
    # Heavy knotted rope hitch gripping top of tire (y=21..24)
    c.rect(13, 21, 18, 23, stw[1])
    c.rect(14, 21, 17, 23, stw[4])
    c.px(14, 21, stw[5])

    # Suspended 3/4 Rubber Tire Torus (y=22..39, x=8..23):
    # Back/right 3D tread thickness shifted (+2, -0.5) + front circular sidewall with hollow transparent center!
    tcx, tcy = 15.0, 31.0
    # Step 1: 3/4 tire tread band thickness (shifted right by +2px)
    for y in range(22, 40):
        for x in range(8, 25):
            dx = (x - (tcx + 2.0)) / 7.2
            dy = (y - tcy) / 8.2
            d2 = dx * dx + dy * dy
            if 0.24 <= d2 <= 1.0:
                if d2 >= 0.78:
                    c.px(x, y, kur[0])
                else:
                    # Chevron rubber tread ribs!
                    rib = (y + x // 2) % 3 == 0
                    c.px(x, y, kur[1] if rib else tar[2])

    # Step 2: Front tire sidewall ring (hollow center d2 < 0.22 stays transparent!)
    for y in range(22, 40):
        for x in range(7, 24):
            dx = (x - tcx) / 7.2
            dy = (y - tcy) / 8.2
            d2 = dx * dx + dy * dy
            if d2 < 0.20:
                # Clear hollow hole (except rope knot at very top)
                if y >= 25:
                    # Show inner bottom tread lip at bottom of hole for true 3/4 torus!
                    dx_in = (x - (tcx + 1.4)) / 7.2
                    d2_in = dx_in * dx_in + dy * dy
                    if d2_in >= 0.22 and y >= 32:
                        c.px(x, y, kur[1] if y < 34 else kur[0])
                    else:
                        c.px(x, y, None)
            elif d2 <= 1.0:
                if d2 >= 0.80 or d2 <= 0.30:
                    c.px(x, y, kur[0] if (dx + dy > 0) else kur[1])
                elif dx + dy < -0.45:
                    # Top-left warm rubber specular highlight arc
                    c.px(x, y, kur[5] if 0.45 <= d2 <= 0.65 else kur[4])
                elif dx + dy < 0.20:
                    c.px(x, y, asp[3])
                else:
                    c.px(x, y, asp[1])

    # Re-stamp rope loop wrapping cleanly over top rim of tire (y=22..25, x=14..17)
    for y in range(22, 26):
        c.px(14, y, stw[2])
        c.px(15, y, stw[5])
        c.px(16, y, stw[3])
        c.px(17, y, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w02-pet-sandbox (48x32, 3x2, Class A)
# Square pine backyard sandbox filled with bright sand, red pail, and plastic shovel.
# ---------------------------------------------------------------------------
def make_pet_sandbox() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    stw = R["straw"]
    red = R["red"]
    wht = R["white"]
    blu = R["blue"]

    # Bottom-right ground contact shadow
    c.rect(5, 28, 45, 29, dwd[0])
    c.vline(45, 9, 28, dwd[0])

    # Outer 3/4 square pine sandbox frame (x=3..44, y=6..28)
    c.rect(3, 6, 44, 28, dwd[0])

    # Top/back pine rim beam (y=7..8) + visible inner back board face (y=9..10)
    c.hline(4, 43, 7, ced[6])
    c.hline(4, 43, 8, cha[5])
    c.hline(6, 41, 9, wod[3])
    c.hline(6, 41, 10, wod[2])

    # Left & right side pine rim tops (x=4..6 and x=41..43, y=7..23)
    for y in range(7, 24):
        c.px(4, y, ced[6])
        c.px(5, y, cha[6])
        c.px(6, y, wod[3])
        c.px(41, y, dwd[1])
        c.px(42, y, cha[5])
        c.px(43, y, cha[4])

    # Bright warm sculpted golden sand interior (x=7..40, y=10..22)
    for y in range(10, 23):
        for x in range(7, 41):
            # Gentle dune wave contours
            wave = math.sin(x * 0.28 + y * 0.35) + 0.5 * math.cos(x * 0.17 - y * 0.4)
            if y == 10:
                col = cha[5]  # shadow tucked against back pine board
            elif wave > 0.55:
                col = yel[5]
            elif wave > -0.25:
                col = yel[4]
            elif wave > -0.85:
                col = cha[7]
            else:
                col = yel[3]
            c.px(x, y, col)

    # Molded little sandcastle turret on left side of sandbox (x=11..18, y=9..17)
    c.ellipse(14.5, 16.0, 4.2, 2.0, cha[5])
    c.rect(12, 11, 17, 16, yel[3])
    c.rect(12, 11, 15, 16, yel[4])
    c.vline(12, 11, 15, yel[5])
    # Crenelations along castle top (y=9..10)
    for cx_t in (12, 14, 16):
        c.px(cx_t, 9, yel[5])
        c.px(cx_t, 10, yel[4])
    c.hline(12, 17, 8, cha[4])  # crisp top contour against back board
    c.px(13, 9, cha[4])
    c.px(15, 9, cha[4])
    # Tiny arched sandcastle doorway
    c.vline(14, 14, 16, cha[3])
    c.vline(15, 14, 16, cha[4])

    # Front pine timber wall (3/4 front elevation: 2 stacked pine planks, y=22..27, x=4..43)
    c.hline(4, 43, 22, ced[6])  # top sunlit lip of front rim
    c.hline(4, 43, 23, cha[6])
    c.hline(4, 43, 24, dwd[1])  # crisp horizontal plank seam
    for y in range(25, 28):
        for x in range(4, 44):
            if x <= 7 or x >= 40:
                # Corner lap-joint timber blocks
                c.px(x, y, cha[5] if x <= 7 else wod[3])
            else:
                c.px(x, y, cha[5] if y == 25 else (cha[4] if y == 26 else wod[3]))

    # Four classic corner triangular bench seats on the sandbox corners!
    # Top-left seat
    for dy in range(0, 5):
        c.hline(4, 10 - dy, 7 + dy, ced[6] if dy == 0 else cha[6])
        c.px(11 - dy, 7 + dy, wod[2])
    # Top-right seat
    for dy in range(0, 5):
        c.hline(37 + dy, 43, 7 + dy, ced[5] if dy == 0 else cha[5])
        c.px(36 + dy, 7 + dy, wod[2])
    # Bottom-left seat
    for dy in range(0, 5):
        c.hline(4, 6 + dy, 19 + dy, cha[6] if dy < 4 else ced[6])
        c.px(7 + dy, 19 + dy, wod[2])
    # Bottom-right seat
    for dy in range(0, 5):
        c.hline(41 - dy, 43, 19 + dy, cha[5])
        c.px(40 - dy, 19 + dy, wod[2])

    # Bright RED toy sand pail (x=29..36, y=11..19)
    c.ellipse(32.5, 19.0, 3.8, 1.6, cha[4])  # sand shadow around pail base
    for y in range(13, 20):
        inset = 1 if y >= 18 else 0
        for x in range(29 + inset, 36 - inset + 1):
            if x == 29 + inset or x == 36 - inset or y == 19:
                c.px(x, y, red[0])
            elif x <= 31:
                c.px(x, y, red[5] if x == 30 else red[4])
            elif x <= 33:
                c.px(x, y, red[3])
            else:
                c.px(x, y, red[2])
    # Pail top rim + golden sand inside bucket
    c.ellipse(32.5, 12.5, 3.6, 1.6, red[1])
    c.ellipse(32.5, 12.5, 2.8, 1.1, yel[5])
    c.hline(30, 35, 13, red[5])
    # Curved white bucket handle resting over right side
    c.px(36, 14, wht[5])
    c.px(37, 15, wht[6])
    c.px(36, 16, wht[4])

    # Sky-blue plastic toy shovel lying diagonally in the sand (x=20..26, y=16..20)
    c.rect(20, 18, 22, 20, blu[1])  # scoop blade embedded in sand
    c.rect(20, 18, 21, 19, blu[4])
    c.px(20, 18, blu[5])
    c.line(22, 18, 25, 16, blu[3])  # shaft
    c.px(25, 15, blu[5])            # D-handle grip
    c.px(26, 16, blu[4])
    c.px(25, 17, blu[1])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w02-pet-bench (32x32, 2x2, Class A)
# Porch mudroom bench with yellow rubber rain boots underneath and sunhat on top.
# ---------------------------------------------------------------------------
def make_pet_bench() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    stw = R["straw"]
    yel = R["yellow"]
    red = R["red"]
    tel = R["teal"]
    asp = R["asphalt"]

    # Ground contact shadow under bench legs & rain boots
    c.rect(4, 27, 28, 29, dwd[0])
    c.px(4, 27, None)
    c.px(28, 29, None)

    # Back bench legs & lower slatted boot-rack shelf (y=21..26, x=5..26)
    c.vline(6, 17, 25, dwd[1])
    c.vline(25, 17, 25, dwd[0])
    c.hline(5, 26, 23, wod[3])
    c.hline(5, 26, 24, dwd[1])

    # Pair of bright yellow rubber rain boots tucked underneath the bench (x=10..21, y=19..28)
    def draw_boot(bx: int, toe_right: bool = True) -> None:
        # Dark warm outline & boot shaft (y=19..27)
        c.rect(bx, 19, bx + 3, 27, yel[0])
        c.hline(bx + 1, bx + 2, 19, dwd[1])  # dark open boot top
        for y in range(20, 27):
            c.px(bx + 1, y, yel[5] if y < 25 else yel[4])
            c.px(bx + 2, y, yel[3])
        # Boot toe foot jutting forward + dark rubber lug sole
        if toe_right:
            c.rect(bx + 1, 25, bx + 4, 27, yel[4])
            c.px(bx + 4, 25, yel[0])
            c.px(bx + 4, 26, yel[3])
            c.hline(bx, bx + 4, 27, asp[1])
            c.hline(bx, bx + 4, 28, dwd[0])
        else:
            c.rect(bx - 1, 25, bx + 2, 27, yel[4])
            c.px(bx - 1, 25, yel[5])
            c.px(bx - 2, 26, yel[0])
            c.hline(bx - 1, bx + 3, 27, asp[1])
            c.hline(bx - 1, bx + 3, 28, dwd[0])

    draw_boot(11, toe_right=False)
    draw_boot(17, toe_right=True)

    # Front stout wooden bench legs (x=4..6 and x=25..27, y=18..28)
    for lx in (4, 25):
        c.rect(lx, 18, lx + 2, 28, dwd[0])
        c.vline(lx + 1, 18, 27, cha[5])
        c.vline(lx + 2, 18, 27, wod[3])

    # Low rustic porch bench backrest rail (x=3..28, y=5..9)
    c.rect(4, 5, 5, 11, dwd[1])
    c.vline(5, 6, 10, cha[5])
    c.rect(26, 5, 27, 11, dwd[0])
    c.vline(26, 6, 10, wod[3])
    c.rect(3, 5, 28, 8, dwd[0])
    c.hline(4, 27, 6, ced[6])
    c.hline(4, 27, 7, cha[5])

    # Wide 3/4 slatted cedar plank seat (x=2..29, y=11..18)
    c.rect(2, 11, 29, 18, dwd[0])
    # 3 distinct top planks (y=12..16) + front apron fascia (y=17)
    c.hline(3, 28, 12, ced[6])
    c.hline(3, 28, 13, cha[5])
    c.hline(3, 28, 14, wod[2])  # plank gap seam
    c.hline(3, 28, 15, ced[5])
    c.hline(3, 28, 16, cha[5])
    c.hline(3, 28, 17, wod[3])  # front apron face

    # Folded sage/teal garden cloth draped over right end of bench seat (x=21..26, y=12..19)
    c.rect(21, 12, 26, 16, tel[1])
    c.rect(21, 12, 25, 15, tel[4])
    c.hline(21, 25, 12, tel[5])
    c.rect(22, 16, 26, 19, tel[0])  # hanging front flap
    c.rect(22, 16, 25, 18, tel[3])

    # Woven straw sunhat resting on left-center of bench seat (cx=12, cy=12)
    # 1px shadow on seat
    c.ellipse(12.5, 13.8, 6.2, 2.5, wod[1])
    # Wide straw brim
    c.ellipse(12.0, 13.0, 6.2, 2.6, stw[1])
    c.ellipse(12.0, 12.8, 5.5, 2.1, stw[4])
    c.ellipse(11.6, 12.6, 4.6, 1.6, yel[4])
    # Rounded woven crown + cheerful red ribbon band & bow!
    c.ellipse(12.0, 10.6, 3.4, 2.2, stw[1])
    c.ellipse(12.0, 10.8, 3.1, 1.5, red[3])  # red ribbon band
    c.ellipse(11.8, 9.8, 2.7, 1.5, stw[5])
    c.hline(11, 12, 9, yel[5])               # sunlit crown top
    # Trailing red ribbon tails on brim
    c.px(15, 12, red[4])
    c.px(16, 13, red[3])
    c.px(14, 13, red[2])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w02-pet-paw-dc (32x16, 2x1, Class C, decal=true)
# Walkable cheerful mud decal of playful dog paw prints.
# ---------------------------------------------------------------------------
def make_pet_paw_dc() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    sol = R["soil"]
    ear = R["earth"]

    def draw_paw(cx: int, cy: int, up_slant: int = 0) -> None:
        """Draw an indented muddy dog paw print traveling left-to-right.
        Main heart heel pad on left-back + 4 distinct toe beans fanned forward-right.
        Indented lighting: darker moist mud at top-left inner wall, lighter mud at bottom-right."""
        # Main kidney/heart heel pad (3x4 px)
        heel = [
            (cx - 1, cy - 1, sol[1]), (cx, cy - 1, sol[2]),
            (cx - 2, cy, sol[1]),     (cx - 1, cy, sol[2]),     (cx, cy, ear[1]),
            (cx - 1, cy + 1, sol[2]), (cx, cy + 1, ear[2]),
        ]
        for px_x, px_y, col in heel:
            c.px(px_x, px_y, col)

        # 4 playful toe beans arched ahead (rightward / slightly up-right)
        toes = [
            (cx + 1, cy - 3 + up_slant),
            (cx + 3, cy - 2 + up_slant),
            (cx + 3, cy + 1 + up_slant),
            (cx + 1, cy + 2 + up_slant),
        ]
        for tx, ty in toes:
            c.px(tx, ty, sol[1])
            c.px(tx + 1, ty, ear[1])

    # Four cheerful trotting dog paw prints across the 32x16 path
    draw_paw(4, 11, up_slant=0)
    draw_paw(11, 5, up_slant=0)
    draw_paw(19, 11, up_slant=-1)
    draw_paw(26, 5, up_slant=0)

    # Tiny organic mud flecks & playful tail-wag splatters (calm walkable contrast)
    flecks = [
        (2, 13, ear[2]), (8, 8, sol[3]), (15, 8, ear[1]),
        (16, 13, ear[2]), (23, 7, sol[3]), (30, 7, ear[2]),
    ]
    for fx, fy, fcol in flecks:
        c.px(fx, fy, fcol)

    return c


# ---------------------------------------------------------------------------
# Batch Registry, Strict Verification & 5x2 4x+1x Preview Sheet Builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w02-pet-cat-hs", 2, 2, "Class A", make_pet_cat_hs),
    ("fm-w02-pet-bird-hs", 1, 3, "Class A", make_pet_bird_hs),
    ("fm-w02-pet-rabbit", 3, 2, "Class A", make_pet_rabbit),
    ("fm-w02-pet-pond", 3, 2, "Class B", make_pet_pond),
    ("fm-w02-pet-wash", 2, 2, "Class A", make_pet_wash),
    ("fm-w02-pet-line", 4, 2, "Class A", make_pet_line),
    ("fm-w02-pet-tire", 2, 3, "Class A", make_pet_tire),
    ("fm-w02-pet-sandbox", 3, 2, "Class A", make_pet_sandbox),
    ("fm-w02-pet-bench", 2, 2, "Class A", make_pet_bench),
    ("fm-w02-pet-paw-dc", 2, 1, "Class C (decal)", make_pet_paw_dc),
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
    cell_w, cell_h = 300, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM02 Farm Valley Village, Shops & Craft - Batch fm02_b08 Pet & Backyard Props (4x QA + 1x | farm-valley.json)",
        fill=(228, 236, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 38, 46, 255),
            outline=(58, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 63, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 98, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(154, 168, 184, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
