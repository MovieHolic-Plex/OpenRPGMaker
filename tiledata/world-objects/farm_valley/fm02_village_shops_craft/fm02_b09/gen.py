#!/usr/bin/env python3
"""1-Pass pixel-art generator for FM02 batch fm02_b09.

World: farm_valley
Wave: fm02_village_shops_craft / Batch: fm02_b09
Title: 시골 박물관·도서관·학교 교실 소품 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, warm top-left key light;
             formClass=C decal lies flat and walkable on ground).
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
    """Crisp pixel-art canvas strictly locked to palette RGBA tuples."""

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

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_wood_top_plank(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    warm: bool = True,
    plank_step: int = 3,
) -> None:
    """Render a sunlit 3/4 horizontal oak/pine top plane with subtle plank seams."""
    cha = R["cha"]
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]

    out = wod[1]
    c.rect(x0, y0, x1, y1, out)
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            if warm:
                if y == y0 + 1 or x == x0 + 1:
                    col = cha[7] if (x + y) % 4 != 0 else cha[6]
                elif y == y1 - 1:
                    col = cha[5]
                elif (y - y0) % plank_step == 0:
                    col = flw[2] if (x % 6 != 0) else cha[4]
                else:
                    col = cha[6] if ((x * 3 + y) % 5 != 0) else flw[4]
            else:
                if y == y0 + 1 or x == x0 + 1:
                    col = ced[5]
                elif (y - y0) % plank_step == 0:
                    col = wod[3]
                else:
                    col = ced[4] if ((x + y) % 3 != 0) else flw[3]
            c.px(x, y, col)
    # Bright front-top lip highlight before dropping down to front face
    c.hline(x0 + 1, x1 - 1, y1 - 1, cha[7] if warm else ced[6])


# ---------------------------------------------------------------------------
# 1. fm-w02-edu-desk.png — 32x32 (2x2, Class A)
# Warm vintage wooden schoolroom double desk with slate tablet and textbook.
# ---------------------------------------------------------------------------
def make_edu_desk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    kur = R["kuro"]
    gls = R["glass"]
    whi = R["white"]
    crm = R["cream"]
    red = R["red"]
    yel = R["yellow"]
    blu = R["blue"]
    grn = R["green"]
    pnk = R["pink"]

    # Ground contact shadow beneath desk & front attached bench
    c.rect(4, 24, 28, 29, dkw[0])
    c.hline(5, 27, 30, dkw[0])
    c.px(4, 24, None)
    c.px(28, 24, None)

    # Wrought-iron side leg brackets (classic country schoolhouse desk frame)
    for lx in (3, 27):
        c.vline(lx, 14, 27, kur[1])
    c.vline(4, 14, 26, kur[2])
    c.vline(28, 14, 26, kur[0])

    # Under-desk twin book cubby box (x=4..27, y=14..20)
    c.rect(4, 14, 27, 20, wod[1])
    # Dark cubby recesses (left & right bays)
    c.rect(6, 15, 14, 18, dkw[1])
    c.rect(17, 15, 25, 18, dkw[1])
    # Center divider & cubby floor ledge
    c.rect(15, 15, 16, 19, cha[3])
    c.hline(6, 14, 19, flw[2])
    c.hline(17, 25, 19, flw[2])
    # Stored notebooks/pencil box peeking from cubbies
    c.hline(7, 12, 18, blu[3])
    c.hline(8, 13, 17, crm[5])
    c.hline(19, 24, 18, grn[3])
    c.hline(18, 22, 17, yel[4])

    # Desk rear wooden legs visible behind bench
    c.rect(5, 20, 6, 25, wod[2])
    c.rect(25, 20, 26, 25, wod[1])

    # 3/4 Sloped Double Desktop Plane (x=2..29, y=3..14)
    draw_wood_top_plank(c, 2, 3, 29, 14, warm=True, plank_step=4)
    # Rounded top corners for handmade oak charm
    c.px(2, 3, None)
    c.px(29, 3, None)
    c.px(3, 3, wod[1])
    c.px(28, 3, wod[1])
    # Desktop front thickness lip (y=14)
    c.hline(3, 28, 14, cha[4])
    c.hline(3, 28, 15, wod[1])

    # Recessed pencil rail & twin glass inkwells along upper desktop (y=5)
    c.hline(6, 13, 5, flw[2])
    c.hline(18, 25, 5, flw[2])
    for ix in (10, 21):
        c.rect(ix, 4, ix + 1, 5, gls[1])
        c.px(ix, 4, gls[5])

    # Left Student Spot: Wooden-framed dark slate tablet (x=5..13, y=7..12) + chalk stick
    c.rect(5, 7, 13, 12, flw[1])
    c.outline_rect(5, 7, 13, 12, cha[5])
    c.px(5, 7, cha[7])
    c.rect(6, 8, 12, 11, kur[1])
    # Tiny chalk arithmetic / ABC marks on slate
    c.px(7, 9, whi[6])
    c.px(8, 9, whi[4])
    c.px(10, 9, whi[5])
    c.px(7, 10, whi[5])
    c.px(9, 10, yel[5])
    c.px(11, 10, whi[6])
    # Little white chalk stick beside slate
    c.hline(14, 15, 11, whi[6])

    # Right Student Spot: Open/closed crimson textbook & yellow pencil (x=17..26, y=7..12)
    c.rect(17, 7, 24, 12, red[1])
    c.rect(18, 7, 23, 11, red[3])
    c.hline(18, 22, 7, red[4])
    c.vline(18, 7, 11, red[4])
    # Cream page block on bottom/right of textbook + gold bookmark ribbon
    c.hline(18, 23, 11, crm[6])
    c.vline(23, 8, 11, crm[5])
    c.px(20, 9, yel[4])
    c.px(21, 9, yel[5])
    c.px(20, 12, yel[4])
    # Yellow pencil with pink eraser on right edge
    c.vline(26, 8, 11, yel[4])
    c.px(26, 7, pnk[4])
    c.px(26, 12, cha[6])

    # Attached Front 2-Seater School Bench (x=4..27, y=20..29)
    # Shadow cast by bench onto cubby front
    c.hline(5, 26, 20, dkw[1])
    # 3/4 Bench seat top plane (y=20..23)
    draw_wood_top_plank(c, 4, 20, 27, 24, warm=True, plank_step=3)
    # Bench front thickness apron (y=24..25)
    c.hline(4, 27, 24, cha[4])
    c.hline(4, 27, 25, wod[1])
    # Sturdy front bench legs + wrought-iron braces (y=26..29)
    for lx in (5, 24):
        c.rect(lx, 26, lx + 2, 29, wod[1])
        c.vline(lx + 1, 26, 28, cha[4])
    # Center iron support stretcher under bench
    c.hline(8, 23, 27, kur[2])
    c.rect(15, 26, 16, 28, kur[1])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w02-edu-board.png — 64x32 (4x2, Class A)
# Framed classic green schoolhouse blackboard with chalk drawings and wooden tray.
# ---------------------------------------------------------------------------
def make_edu_board() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    fol = R["foliage"]
    mid = R["midori"]
    grn = R["green"]
    whi = R["white"]
    crm = R["cream"]
    yel = R["yellow"]
    pnk = R["pink"]
    red = R["red"]
    blu = R["blue"]
    kur = R["kuro"]

    # Ground contact shadow under freestanding trestle feet
    c.hline(4, 13, 30, dkw[0])
    c.hline(50, 59, 30, dkw[0])
    c.hline(10, 53, 29, dkw[0])

    # Lower oak trestle feet & stretcher bar (y=25..29)
    for fx in (6, 54):
        c.rect(fx, 25, fx + 3, 29, wod[1])
        c.vline(fx + 1, 26, 28, cha[5])
        c.vline(fx + 2, 26, 28, cha[3])
        # Projecting 3/4 floor foot pad
        c.rect(fx - 1, 28, fx + 4, 29, wod[1])
        c.hline(fx, fx + 3, 28, cha[5])
    # Lower horizontal oak stretcher shelf
    c.rect(10, 27, 53, 28, wod[2])
    c.hline(10, 53, 27, cha[4])

    # Main Oak Frame Outer Body (x=3..60, y=2..24)
    # 3/4 Top Crown Molding (y=2..4: sunlit top edge y=2..3, front bevel y=4)
    c.rect(3, 2, 60, 4, wod[1])
    c.hline(4, 59, 2, cha[7])
    c.hline(4, 59, 3, cha[5])
    c.hline(4, 59, 4, flw[2])

    # Cute central schoolhouse pediment badge / clock-crest at top center (x=28..35, y=1..4)
    c.rect(28, 1, 35, 4, wod[1])
    c.hline(29, 34, 1, cha[7])
    c.rect(29, 2, 34, 3, cha[5])
    c.rect(31, 2, 32, 3, yel[4])  # little brass school crest

    # Side Oak Frame Posts (x=4..6 and x=57..59, y=5..22)
    c.rect(4, 5, 6, 22, wod[1])
    c.vline(5, 5, 21, cha[6])
    c.vline(6, 5, 21, cha[4])

    c.rect(57, 5, 59, 22, wod[1])
    c.vline(57, 5, 21, cha[4])
    c.vline(58, 5, 21, flw[2])

    # Classic Matte Green Slate Blackboard Surface (x=7..56, y=5..21)
    for y in range(5, 22):
        for x in range(7, 57):
            # Subtle 3/4 inner frame shadow along top (y=5) and left (x=7)
            if y == 5 or x == 7:
                col = fol[0]
            elif y == 6 and x < 36:
                col = mid[2]
            else:
                # Matte dark-green slate with gentle chalk-erased dusty patches
                dust = ((x - 16) ** 2 + (y - 12) ** 2 < 26) or ((x - 36) ** 2 + (y - 13) ** 2 < 30)
                if dust and (x + y) % 2 == 0:
                    col = mid[2]
                elif (x * 5 + y * 3) % 11 == 0:
                    col = fol[2]
                else:
                    col = mid[1]
            c.px(x, y, col)

    # --- Chalk Illustrations & Lessons on the Green Slate ---
    # 1) Left Lesson (x=10..22): Farm sprout & turnip diagram + soil line + sun
    c.hline(10, 21, 17, whi[4])  # chalk soil line
    # Little chalk turnip root under/on line
    c.rect(14, 15, 16, 17, pnk[4])
    c.px(14, 15, whi[6])
    c.px(15, 18, pnk[3])
    # Sprouting green chalk leaves
    c.px(15, 14, grn[4])
    c.px(14, 13, grn[5])
    c.px(13, 12, grn[5])
    c.px(16, 13, grn[4])
    c.px(17, 12, grn[5])
    # Chalk sun in top-left of diagram
    c.rect(10, 8, 11, 9, yel[5])
    c.px(9, 8, yel[4])
    c.px(12, 9, yel[4])
    c.px(10, 11, yel[4])
    # Label lines under diagram
    c.hline(11, 15, 19, whi[5])
    c.hline(17, 20, 19, whi[4])

    # 2) Center Lesson (x=25..41): Crisp pixel "A B C" & "1 + 2 = 3"
    # "A" (x=26..28, y=8..11)
    c.vline(26, 9, 11, whi[6])
    c.vline(28, 9, 11, whi[6])
    c.px(27, 8, whi[6])
    c.px(27, 10, whi[5])
    # "B" (x=31..33, y=8..11)
    c.vline(31, 8, 11, yel[5])
    c.px(32, 8, yel[5])
    c.px(32, 10, yel[5])
    c.px(32, 11, yel[5])
    c.px(33, 9, yel[4])
    c.px(33, 11, yel[4])
    # "C" (x=36..38, y=8..11)
    c.vline(36, 9, 10, pnk[5])
    c.hline(37, 38, 8, pnk[5])
    c.hline(37, 38, 11, pnk[5])

    # Lower row: "1 + 2 = 3" (y=14..17)
    c.vline(26, 14, 17, whi[6])  # 1
    c.px(29, 15, whi[5])         # +
    c.hline(28, 30, 16, whi[5])
    c.px(29, 17, whi[5])
    c.hline(32, 33, 14, blu[5])  # 2
    c.px(33, 15, blu[5])
    c.px(32, 16, blu[5])
    c.hline(32, 33, 17, blu[5])
    c.hline(35, 36, 15, whi[5])  # =
    c.hline(35, 36, 17, whi[5])
    c.hline(38, 39, 14, yel[5])  # 3
    c.px(39, 15, yel[5])
    c.hline(38, 39, 16, yel[4])
    c.hline(38, 39, 17, yel[5])

    # 3) Right Section (x=44..54): Pinned cream notice sheet + chalk star & music note
    c.rect(47, 7, 54, 14, crm[2])
    c.rect(47, 7, 53, 13, crm[6])
    c.hline(48, 52, 9, kur[3])
    c.hline(48, 51, 11, kur[4])
    c.px(50, 7, red[3])  # red magnet pin!
    # Little chalk star & geometric triangle at bottom-right of board
    c.px(45, 17, yel[5])
    c.hline(44, 46, 18, yel[5])
    c.px(45, 19, yel[4])
    c.line(49, 19, 53, 19, whi[5])
    c.line(49, 19, 51, 16, whi[5])
    c.line(51, 16, 53, 19, whi[4])

    # 3/4 Projecting Oak Chalk Tray / Ledge (x=2..61, y=22..25)
    c.rect(2, 22, 61, 25, wod[1])
    c.hline(3, 60, 22, cha[6])  # visible top tray back edge
    c.hline(3, 60, 23, flw[2])  # recessed chalk groove
    c.hline(3, 60, 24, cha[7])  # sunlit front lip of projecting tray
    c.hline(3, 60, 25, wod[1])

    # Props sitting in the 3/4 chalk tray:
    # Felt & wood blackboard eraser (x=13..18, y=21..23)
    c.rect(13, 21, 18, 22, cha[5])
    c.hline(13, 18, 21, cha[7])
    c.hline(13, 18, 23, kur[2])
    c.px(14, 23, whi[5])  # chalk dust on felt
    # Colored chalk sticks in groove
    c.hline(23, 25, 23, whi[6])
    c.hline(28, 30, 23, yel[5])
    c.hline(32, 33, 23, pnk[5])
    # Wooden teacher pointer stick resting on right side of tray
    c.hline(40, 54, 23, cha[6])
    c.px(40, 23, red[3])  # red pointer tip

    return c


# ---------------------------------------------------------------------------
# 3. fm-w02-edu-globe.png — 32x32 (2x2, Class A)
# Teacher oak lectern paired with a colorful painted wooden desk globe.
# ---------------------------------------------------------------------------
def make_edu_globe() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    crm = R["cream"]
    whi = R["white"]
    red = R["red"]
    pnk = R["pink"]
    grn = R["green"]
    fol = R["foliage"]
    blu = R["blue"]
    tea = R["teal"]
    yel = R["yellow"]
    ink = R["ink"]

    # Unified ground contact shadow beneath paired oak lectern & globe pedestal
    c.rect(3, 27, 29, 30, dkw[0])
    c.px(3, 30, None)
    c.px(29, 30, None)

    # --- LEFT: Teacher Oak Lectern / Podium (x=2..18, y=8..29) ---
    # Stepped plinth base (x=3..18, y=26..29)
    c.rect(3, 26, 18, 29, wod[1])
    c.hline(4, 17, 26, cha[6])
    c.hline(4, 17, 27, cha[4])
    c.hline(4, 17, 28, flw[2])

    # Paneled vertical lectern column (x=4..17, y=15..25)
    c.rect(4, 15, 17, 25, wod[1])
    c.vline(5, 16, 25, cha[5])
    c.vline(16, 16, 25, flw[2])
    # Recessed decorative front oak panel (x=6..15, y=17..24)
    c.rect(6, 17, 15, 24, wod[2])
    c.rect(7, 18, 14, 23, cha[4])
    c.hline(7, 14, 18, flw[2])
    c.vline(7, 18, 23, flw[2])
    c.hline(7, 14, 23, cha[6])
    # Shadow directly beneath overhanging slanted book desk
    c.hline(4, 17, 16, dkw[1])

    # 3/4 Slanted Reading Desk Top (x=2..19, y=8..15)
    draw_wood_top_plank(c, 2, 8, 19, 15, warm=True, plank_step=3)
    # Book-stop lip along front of slanted lectern top
    c.hline(3, 18, 14, cha[7])
    c.hline(2, 19, 15, wod[1])

    # Open Teacher Lesson Book on slanted lectern (x=4..14, y=9..13)
    c.rect(4, 9, 14, 13, red[2])  # burgundy hardcover border
    # Left & right open cream pages
    c.rect(5, 9, 8, 12, crm[6])
    c.rect(10, 9, 13, 12, crm[5])
    c.vline(9, 9, 12, crm[2])     # center book spine crease
    # Tiny ink script lines & red ribbon bookmark
    c.hline(6, 7, 10, ink[2])
    c.hline(6, 8, 11, ink[2])
    c.hline(11, 12, 10, ink[2])
    c.hline(10, 12, 11, ink[2])
    c.vline(9, 13, 15, red[4])    # bookmark hanging over lip!

    # Shiny red apple for the teacher on upper-right lectern corner (x=15..17, y=7..9)
    c.rect(15, 7, 17, 9, red[1])
    c.rect(15, 7, 16, 8, red[4])
    c.px(15, 7, pnk[5])
    c.px(16, 6, grn[4])

    # --- RIGHT: Paired Side-Pedestal & Colorful Painted Wooden Globe (x=18..29, y=3..29) ---
    # Turned oak pedestal table/stand matching lectern (x=18..28, y=18..29)
    c.rect(18, 18, 28, 21, wod[1])
    c.hline(19, 27, 18, cha[7])
    c.hline(19, 27, 19, cha[5])
    c.hline(19, 27, 20, flw[2])
    # Turned central column & flared base (y=21..29)
    c.rect(21, 21, 25, 26, wod[1])
    c.vline(22, 21, 26, cha[5])
    c.vline(23, 21, 26, cha[4])
    c.rect(19, 26, 27, 29, wod[1])
    c.hline(20, 26, 26, cha[6])
    c.hline(20, 26, 27, ced[4])

    # Globe wooden/brass base cup on top of pedestal (x=21..25, y=16..18)
    c.hline(21, 25, 17, cha[6])
    c.hline(22, 24, 16, yel[4])

    # Colorful Painted Globe Sphere (cx=23, cy=10, r=5.3 -> y=4..15, x=17..28)
    cx, cy, rad = 22.5, 9.8, 5.2
    for y in range(4, 16):
        for x in range(17, 29):
            dx = (x - cx) / rad
            dy = (y - cy) / rad
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 > 0.78:
                    # Crisp warm navy/wood outer contour
                    col = blu[0] if dx + dy < 0.3 else wod[1]
                else:
                    # Ocean base shaded from top-left sunlit teal/sky to deep blue bottom-right
                    lit = (-dx * 0.65 - dy * 0.65)
                    if dy < -0.62:
                        # North polar ice cap
                        col = whi[6] if dx <= 0 else whi[4]
                    else:
                        # Painted green & warm ochre continents!
                        is_land = (
                            (-0.55 <= dx <= -0.05 and -0.45 <= dy <= 0.35)
                            or (0.18 <= dx <= 0.68 and -0.25 <= dy <= 0.45)
                            or (-0.25 <= dx <= 0.15 and 0.42 <= dy <= 0.72)
                        )
                        if is_land:
                            if lit > 0.2:
                                col = grn[5] if dy < 0 else cha[7]
                            elif lit > -0.2:
                                col = grn[4] if (x + y) % 3 != 0 else cha[5]
                            else:
                                col = fol[2]
                        else:
                            if lit > 0.35:
                                col = tea[4]
                            elif lit > -0.1:
                                col = blu[4]
                            elif lit > -0.45:
                                col = blu[3]
                            else:
                                col = blu[1]
                c.px(x, y, col)

    # Specular glossy highlight on painted wooden globe
    c.px(20, 7, whi[6])
    c.px(21, 7, tea[5])

    # Tilted Golden-Brass Meridian C-Arc wrapping north pole -> right -> south pole
    meridian_pts = [
        (22, 3, yel[5]), (23, 3, yel[5]), (24, 4, yel[4]), (26, 5, yel[4]),
        (27, 6, yel[4]), (28, 7, yel[3]), (29, 9, yel[4]), (29, 10, yel[3]),
        (29, 11, cha[5]), (28, 13, yel[3]), (27, 14, cha[5]), (25, 15, yel[4]),
        (23, 16, yel[4]), (22, 16, cha[5]),
    ]
    for mx, my, mcol in meridian_pts:
        c.px(mx, my, mcol)
    # Brass north-pole finial pin
    c.px(22, 2, yel[5])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w02-edu-fossil.png — 32x32 (2x2, Class A)
# Glass-topped oak display case showcasing a spiral fossil shell and polished minerals.
# ---------------------------------------------------------------------------
def make_edu_fossil() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    gls = R["glass"]
    whi = R["white"]
    crm = R["cream"]
    strw = R["straw"]
    yel = R["yellow"]
    stn = R["stone"]
    rft = R["rooftile"]
    red = R["red"]
    pnk = R["pink"]
    tea = R["teal"]

    # Ground contact shadow
    c.rect(4, 27, 28, 30, dkw[0])
    c.px(4, 30, None)
    c.px(28, 30, None)

    # --- Lower 3/4 Oak Museum Pedestal Cabinet (x=3..28, y=17..29) ---
    c.rect(3, 17, 28, 29, wod[1])
    # Projecting oak waist molding (y=17..18)
    c.hline(4, 27, 17, cha[7])
    c.hline(4, 27, 18, cha[4])
    c.hline(4, 27, 19, dkw[1])
    # Paneled cabinet front (y=20..27)
    c.rect(5, 20, 26, 27, cha[4])
    c.rect(6, 21, 25, 26, flw[2])
    c.rect(7, 22, 24, 25, cha[5])
    # Brass museum specimen nameplate in center of oak cabinet (x=13..18, y=22..24)
    c.rect(12, 22, 19, 24, wod[2])
    c.rect(13, 22, 18, 23, yel[4])
    c.px(13, 22, yel[5])
    c.px(18, 23, cha[4])
    # Corner cabinet feet (y=28..29)
    c.rect(8, 28, 23, 29, dkw[0])
    for fx in (4, 25):
        c.rect(fx, 28, fx + 2, 29, wod[1])
        c.px(fx + 1, 28, cha[4])

    # --- Upper 3/4 Glass Vitrine Case (x=4..27, y=3..16) ---
    # Outer glass-and-oak frame silhouette
    c.rect(4, 3, 27, 16, gls[1])
    # Deep burgundy museum velvet display mat inside vitrine (x=6..25, y=6..15)
    c.rect(6, 6, 25, 15, rft[0])
    c.rect(6, 7, 25, 14, rft[1])
    c.hline(7, 24, 7, rft[2])

    # --- HERO SPECIMEN 1: Spiral Ammonite Fossil Shell (cx=12, cy=11) ---
    # Limestone matrix rock bed under fossil
    c.ellipse(12.5, 11.5, 5.2, 4.0, stn[1])
    c.ellipse(12.2, 11.2, 4.6, 3.6, strw[2])
    # Outer golden-ochre fossil whorl
    c.ellipse(12.0, 11.0, 4.2, 3.3, strw[4])
    c.ellipse(11.6, 10.6, 3.5, 2.7, yel[4])
    # Crisp pixel spiral coil & chamber ribs!
    spiral_dark = [
        (12, 8), (14, 8), (15, 9), (15, 11), (14, 13), (12, 13),
        (10, 13), (9, 11), (10, 9), (11, 9), (13, 10), (13, 11), (12, 12), (11, 11),
    ]
    for sx, sy in spiral_dark:
        c.px(sx, sy, strw[1])
    spiral_lit = [
        (11, 8), (13, 8), (14, 9), (14, 10), (14, 12), (13, 12),
        (11, 12), (10, 12), (10, 10), (12, 9), (12, 10), (12, 11),
    ]
    for sx, sy in spiral_lit:
        c.px(sx, sy, yel[5] if sy <= 10 else strw[4])
    # Fossil chamber suture ribs radiating on outer whorl
    c.px(9, 10, strw[5])
    c.px(11, 7, yel[5])
    c.px(15, 10, strw[3])
    c.px(13, 13, strw[3])

    # --- HERO SPECIMEN 2: Polished Turquoise & Amethyst/Ruby Minerals (x=19..24, y=8..14) ---
    # Sparkling teal-emerald crystal cluster (x=19..22, y=8..11)
    c.rect(19, 9, 22, 11, tea[1])
    c.vline(20, 8, 11, tea[4])
    c.vline(21, 9, 11, tea[3])
    c.px(20, 8, whi[6])
    c.px(19, 9, tea[5])
    # Polished rose-ruby geode mineral (x=21..24, y=11..14)
    c.rect(21, 11, 24, 14, red[1])
    c.rect(21, 11, 23, 13, pnk[3])
    c.px(22, 12, pnk[5])
    c.px(21, 11, whi[6])
    # Tiny white museum specimen card inside case (x=18..20, y=14)
    c.hline(17, 19, 14, crm[6])

    # --- 3/4 Glass Vitrine Top & Front Frame Mullions + Reflections ---
    # Top glass face back & front horizontal oak/brass rails (y=3, y=7, y=16)
    c.hline(4, 27, 3, wod[2])
    c.hline(5, 26, 4, cha[6])
    # Top glass plane subtle tint & reflection (y=5..6)
    for x in range(5, 27):
        if x in (8, 9, 18):
            c.px(x, 5, whi[6])
        elif x % 2 == 0:
            c.px(x, 5, gls[5])
    c.hline(4, 27, 7, cha[5])  # 3/4 front-top mullion bar!
    c.px(5, 7, yel[4])         # tiny brass corner joints
    c.px(26, 7, yel[4])

    # Vertical corner mullions (x=4, x=27)
    c.vline(4, 3, 16, wod[1])
    c.vline(5, 4, 15, cha[5])
    c.vline(27, 3, 16, wod[1])
    c.vline(26, 4, 15, wod[3])
    c.hline(4, 27, 16, wod[2])

    # Crisp diagonal glass reflection streaks on front pane (non-obscuring!)
    c.line(7, 9, 9, 11, gls[6])
    c.px(7, 8, whi[6])
    c.line(23, 8, 25, 10, gls[5])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w02-edu-bug.png — 48x32 (3x2, Class A)
# Naturalist wooden display table holding glass cases of colorful pinned butterflies.
# ---------------------------------------------------------------------------
def draw_specimen_case(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    kind: int,
) -> None:
    """Draw a 3/4 angled mahogany-and-glass entomology box with pinned insects."""
    wod = R["wood"]
    cha = R["cha"]
    crm = R["cream"]
    kin = R["kinari"]
    gls = R["glass"]
    whi = R["white"]
    blu = R["blue"]
    tea = R["teal"]
    nav = R["navy"]
    yel = R["yellow"]
    aka = R["aka"]
    ora = R["orange"]
    grn = R["green"]
    fol = R["foliage"]
    pnk = R["pink"]
    kur = R["kuro"]

    # Box outer shadow & 3/4 wooden case thickness
    c.rect(x0, y0, x1, y1, wod[1])
    c.hline(x0 + 1, x1 - 1, y0, cha[6])      # top frame edge
    c.vline(x0 + 1, y0 + 1, y1 - 2, cha[5])  # left frame edge
    c.hline(x0 + 1, x1 - 1, y1 - 1, cha[4])  # front lip thickness
    # Cream pinning board interior
    c.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, crm[5])
    c.hline(x0 + 2, x1 - 2, y0 + 2, kin[3])  # inner frame shadow

    mx = (x0 + x1) // 2
    if kind == 0:
        # Case 1: Blue Morpho butterfly (top) + Golden Swallowtail (bottom)
        by = y0 + 5
        c.vline(mx, by - 1, by + 1, kur[1])
        # Left & right vivid blue morpho wings
        for dx in (-3, -2, -1, 1, 2, 3):
            c.px(mx + dx, by - 1, blu[4] if abs(dx) < 3 else nav[1])
            c.px(mx + dx, by, tea[4] if abs(dx) == 2 else blu[5])
            if abs(dx) <= 2:
                c.px(mx + dx, by + 1, blu[3])
        c.px(mx - 2, by - 1, whi[6])
        # Lower small yellow swallowtail
        sy = y0 + 9
        c.vline(mx, sy, sy + 1, kur[1])
        for dx in (-2, -1, 1, 2):
            c.px(mx + dx, sy, yel[5])
            c.px(mx + dx, sy + 1, yel[4] if abs(dx) == 1 else kur[2])
    elif kind == 1:
        # Case 2 (Center Hero): Large Scarlet/Orange Monarch + Emerald Luna Moth
        by = y0 + 5
        c.vline(mx, by - 1, by + 2, kur[1])
        for dx in (-3, -2, -1, 1, 2, 3):
            c.px(mx + dx, by - 1, aka[5] if abs(dx) < 3 else wod[1])
            c.px(mx + dx, by, ora[4] if abs(dx) == 2 else aka[6])
            if abs(dx) <= 2:
                c.px(mx + dx, by + 1, aka[4])
        c.px(mx - 3, by - 1, whi[6])
        c.px(mx + 3, by - 1, whi[6])
        # Emerald Luna Moth below
        ly = y0 + 10
        c.vline(mx, ly - 1, ly + 1, cha[4])
        for dx in (-2, -1, 1, 2):
            c.px(mx + dx, ly - 1, grn[5])
            c.px(mx + dx, ly, grn[4])
        c.px(mx - 1, ly + 1, fol[4])
        c.px(mx + 1, ly + 1, fol[4])
    else:
        # Case 3: Rosy Silk Moth + Golden Stag Beetle
        by = y0 + 5
        c.vline(mx - 1, by - 1, by + 1, wod[2])
        for dx in (-2, -1, 1, 2):
            c.px(mx - 1 + dx, by - 1, pnk[4])
            c.px(mx - 1 + dx, by, pnk[5] if abs(dx) == 1 else pnk[3])
        # Stag beetle on lower-right of board
        gx, gy = mx + 1, y0 + 9
        c.rect(gx - 1, gy, gx + 1, gy + 2, cha[2])
        c.px(gx, gy, cha[4])
        c.px(gx - 1, gy - 1, cha[1])  # left antler mandible
        c.px(gx + 1, gy - 1, cha[1])  # right antler mandible
        # Tiny pinned label strip
        c.hline(x0 + 3, x0 + 5, y1 - 3, kin[2])

    # Crisp diagonal glass cover glint
    c.px(x0 + 3, y0 + 3, whi[6])
    c.px(x0 + 4, y0 + 4, gls[6])
    c.px(x1 - 3, y1 - 3, gls[5])


def make_edu_bug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    yel = R["yellow"]
    crm = R["cream"]
    gls = R["glass"]
    grn = R["green"]

    # Ground contact shadow beneath 4 table legs
    c.rect(3, 26, 44, 29, dkw[0])
    c.hline(4, 8, 30, dkw[0])
    c.hline(39, 43, 30, dkw[0])

    # Lower stretcher shelf between table legs (x=6..41, y=24..27)
    c.rect(6, 24, 41, 27, wod[1])
    c.hline(7, 40, 25, flw[2])
    c.hline(7, 40, 26, wod[3])
    # Field specimen jars & rolled botanical chart on lower shelf
    c.rect(11, 23, 14, 25, gls[3])
    c.px(12, 24, gls[6])
    c.hline(11, 14, 22, cha[5])
    c.rect(17, 23, 19, 25, gls[4])
    c.px(18, 24, grn[4])
    c.rect(28, 24, 36, 25, crm[5])
    c.vline(31, 24, 25, cha[4])

    # Four sturdy turned oak table legs (front legs x=4..6 & x=41..43, y=20..29)
    for lx in (4, 41):
        c.rect(lx, 20, lx + 2, 29, wod[1])
        c.vline(lx + 1, 21, 28, cha[5])
        c.px(lx + 1, 29, flw[2])

    # Front table apron with twin naturalist index drawers (x=3..44, y=19..23)
    c.rect(3, 19, 44, 23, wod[1])
    c.hline(4, 43, 19, dkw[1])  # under-top overhang shadow
    # Left drawer (x=7..22, y=20..22) & Right drawer (x=25..40, y=20..22)
    for dx0, dx1 in ((7, 22), (25, 40)):
        c.rect(dx0, 20, dx1, 22, cha[4])
        c.hline(dx0, dx1, 20, cha[5])
        mx = (dx0 + dx1) // 2
        c.rect(mx - 2, 21, mx - 1, 21, crm[6])  # museum drawer card frame
        c.px(mx + 2, 21, yel[4])                # brass pull knob

    # 3/4 Wide Naturalist Oak Tabletop Plane (x=2..45, y=9..18)
    draw_wood_top_plank(c, 2, 9, 45, 18, warm=True, plank_step=3)
    c.hline(3, 44, 18, cha[4])

    # Three Glass-Topped Butterfly & Beetle Cases propped at 3/4 angle across table
    draw_specimen_case(c, 4, 4, 15, 16, kind=0)
    draw_specimen_case(c, 18, 3, 29, 15, kind=1)  # Center hero slightly elevated
    draw_specimen_case(c, 31, 5, 42, 16, kind=2)

    # Brass magnifying loupe & open field notebook detail on front table margin
    c.rect(16, 15, 17, 17, crm[6])
    c.ellipse(42.5, 16.0, 1.8, 1.5, yel[4])
    c.px(42, 16, gls[6])
    c.line(40, 17, 41, 17, wod[2])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w02-edu-fish.png — 64x32 (4x2, Class A)
# Illuminated timber-framed freshwater aquarium brimming with pond weeds and trout.
# ---------------------------------------------------------------------------
def draw_river_fish(c: Canvas, x: int, y: int, facing_right: bool, variant: int) -> None:
    """Draw a crisp 16-bit freshwater trout / golden char / minnow."""
    mid = R["midori"]
    pnk = R["pink"]
    crm = R["cream"]
    ink = R["ink"]
    ora = R["orange"]
    yel = R["yellow"]
    aka = R["aka"]
    blu = R["blue"]
    tea = R["teal"]

    if variant == 0:
        # Rainbow Trout (9x4 px): olive-silver back, rosy lateral stripe, cream belly, tail fin
        if facing_right:
            c.hline(x + 2, x + 6, y, mid[4])
            c.hline(x + 1, x + 7, y + 1, pnk[4])
            c.hline(x + 2, x + 6, y + 2, crm[5])
            c.px(x + 7, y, mid[5])
            c.px(x + 8, y + 1, crm[4])
            c.px(x + 6, y + 1, ink[0])   # eye
            c.px(x + 4, y - 1, mid[3])   # dorsal fin
            # Forked tail fin on left
            c.px(x, y, mid[4])
            c.px(x - 1, y - 1, pnk[3])
            c.px(x, y + 2, mid[3])
            c.px(x - 1, y + 2, mid[4])
        else:
            c.hline(x + 2, x + 6, y, mid[4])
            c.hline(x + 1, x + 7, y + 1, pnk[4])
            c.hline(x + 2, x + 6, y + 2, crm[5])
            c.px(x + 2, y + 1, ink[0])
            c.px(x + 8, y, mid[4])
            c.px(x + 8, y + 2, mid[3])
    elif variant == 1:
        # Golden River Char / Koi-Trout facing left (8x4 px)
        c.hline(x + 1, x + 5, y, aka[5])
        c.hline(x, x + 6, y + 1, ora[4])
        c.hline(x + 1, x + 5, y + 2, yel[5])
        c.px(x + 1, y + 1, ink[0])       # eye
        c.px(x + 3, y, yel[5])           # sunlit golden dorsal gleam
        c.px(x + 3, y - 1, ora[4])       # dorsal fin
        c.px(x + 7, y, ora[4])           # forked tail upper
        c.px(x + 7, y + 2, aka[4])       # forked tail lower
    else:
        # Darting River Minnow / Bluegill (6x2 px)
        c.hline(x + 1, x + 4, y, tea[5])
        c.hline(x + 1, x + 4, y + 1, blu[4])
        c.px(x + 4, y, ink[0])
        c.px(x, y, blu[5])
        c.px(x, y + 1, tea[4])


def make_edu_fish() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    gls = R["glass"]
    tea = R["teal"]
    whi = R["white"]
    yel = R["yellow"]
    stn = R["stone"]
    flg = R["flagstone"]
    strw = R["straw"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    crm = R["cream"]

    # Ground contact shadow under 4-tile timber tank cabinet
    c.rect(3, 28, 61, 30, dkw[0])
    c.px(3, 30, None)
    c.px(61, 30, None)

    # --- Lower Timber Aquarium Cabinet Stand (x=2..61, y=22..29) ---
    c.rect(2, 22, 61, 29, wod[1])
    c.hline(3, 60, 22, cha[7])  # projecting tank waist ledge
    c.hline(3, 60, 23, cha[4])
    # 3 recessed oak cabinet doors across base
    for dx0, dx1 in ((5, 20), (23, 40), (43, 58)):
        c.rect(dx0, 24, dx1, 28, flw[2])
        c.rect(dx0 + 1, 25, dx1 - 1, 27, cha[4])
    # Brass door pulls + center museum species plaque
    c.px(18, 26, yel[4])
    c.px(45, 26, yel[4])
    c.rect(29, 25, 34, 26, crm[6])
    c.hline(30, 33, 25, yel[4])

    # --- Panoramic Freshwater Glass Tank Body (x=3..60, y=2..21) ---
    # Timber corner mullions & top illuminated canopy hood
    c.rect(3, 2, 60, 7, wod[1])
    c.hline(4, 59, 2, cha[7])
    c.hline(4, 59, 3, cha[5])
    # Warm aquarium light bar glow inside hood (y=4)
    c.hline(7, 56, 4, yel[4])
    for lx in range(10, 55, 6):
        c.hline(lx, lx + 2, 4, yel[5])
        c.px(lx + 1, 4, whi[6])

    # 3/4 Visible Shimmering Top Water Surface Plane (x=6..57, y=5..6)
    for y in (5, 6):
        for x in range(6, 58):
            if (x + y * 3) % 7 == 0:
                col = whi[6]
            elif (x + y) % 3 == 0:
                col = gls[6]
            else:
                col = tea[4] if y == 5 else tea[3]
            c.px(x, y, col)
    # Front upper timber & brass rim separating 3/4 water top from front glass (y=7)
    c.hline(3, 60, 7, cha[5])
    c.px(5, 7, yel[4])
    c.px(31, 7, yel[4])
    c.px(32, 7, yel[4])
    c.px(58, 7, yel[4])

    # Underwater Diorama Backdrop (x=6..57, y=8..21)
    for y in range(8, 22):
        for x in range(6, 58):
            # Diagonal warm sunbeams slanting down-right through clear pond water
            beam1 = -3 <= (x - y) - 4 <= 1
            beam2 = -3 <= (x - y) - 24 <= 1
            if y <= 10:
                col = tea[3] if (beam1 or beam2) else gls[3]
            elif y <= 15:
                col = tea[2] if (beam1 or beam2) else gls[2]
            else:
                col = gls[2] if (beam1 or beam2) else gls[1]
            c.px(x, y, col)

    # Riverbed Substrate (y=19..21): sandy gravel + rounded river stones
    for x in range(6, 58):
        c.px(x, 21, strw[2] if x % 3 == 0 else stn[2])
        c.px(x, 20, strw[4] if (x * 3) % 4 != 0 else strw[3])
        if x % 5 == 0:
            c.px(x, 19, strw[4])
    # Rounded river cobbles along tank bottom
    for rx, ry, rw in ((9, 20, 3), (19, 20, 4), (35, 20, 3), (46, 20, 4), (53, 20, 3)):
        c.rect(rx, ry - 1, rx + rw, ry + 1, stn[1])
        c.hline(rx, rx + rw - 1, ry - 1, stn[4])
        c.px(rx + 1, ry - 1, stn[5])
        c.hline(rx + 1, rx + rw, ry, flg[2])

    # Sunken sculpted bogwood driftwood branch (x=24..36, y=15..20)
    c.line(24, 20, 31, 16, wod[2])
    c.line(25, 20, 32, 16, cha[4])
    c.line(31, 17, 36, 20, wod[1])
    c.line(29, 17, 27, 14, cha[5])

    # Lush swaying freshwater pond weeds (left, center, right clusters)
    weed_stalks = [
        (8, 20, 9), (10, 20, 11), (12, 20, 10),
        (22, 20, 12), (33, 19, 11),
        (49, 20, 9), (51, 20, 10), (54, 20, 11), (56, 20, 13),
    ]
    for wx, wy_bot, wy_top in weed_stalks:
        for y in range(wy_top, wy_bot + 1):
            sway = 1 if ((y + wx) % 4 >= 2) else 0
            col = grn[4] if y <= wy_top + 2 else (lwn[4] if y % 2 == 0 else fol[3])
            c.px(wx + sway, y, col)
            if y % 3 == 1 and wx + sway - 1 >= 6:
                c.px(wx + sway - 1, y, grn[5] if y < 14 else fol[4])

    # Three crisp freshwater fish swimming at varied depths!
    draw_river_fish(c, 14, 11, facing_right=True, variant=0)   # Rainbow Trout
    draw_river_fish(c, 39, 10, facing_right=False, variant=1)  # Golden River Char
    draw_river_fish(c, 28, 13, facing_right=True, variant=2)   # Bluegill Minnow

    # Tiny rising air bubbles
    for bx, by in ((24, 10), (25, 8), (38, 9), (13, 9), (52, 8)):
        c.px(bx, by, whi[6] if by <= 8 else gls[6])

    # Heavy outer timber side posts & subtle center vertical mullion + front glass glints
    for px0 in (3, 58):
        c.rect(px0, 2, px0 + 2, 21, wod[1])
        c.vline(px0 + 1, 3, 21, cha[5])
    # Center slim brass tension mullion
    c.vline(31, 7, 21, wod[2])
    # Diagonal front-glass reflections
    c.line(8, 9, 11, 12, gls[6])
    c.px(8, 8, whi[6])
    c.line(45, 15, 48, 18, gls[5])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w02-edu-bell.png — 32x48 (2x3, Class A)
# Timber belfry post mounting a gleaming brass school bell with pull rope.
# ---------------------------------------------------------------------------
def make_edu_bell() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    rft = R["rooftile"]
    stn = R["stone"]
    flg = R["flagstone"]
    yel = R["yellow"]
    strw = R["straw"]
    kur = R["kuro"]
    stl = R["steel"]
    grn = R["green"]
    fol = R["foliage"]
    whi = R["white"]

    # Ground contact shadow around stone plinth base
    c.ellipse(16.5, 44.0, 11.5, 2.8, dkw[0])

    # --- 3/4 Stepped River-Stone Masonry Plinth Base (x=5..26, y=38..45) ---
    c.rect(6, 38, 25, 44, stn[0])
    c.rect(5, 41, 26, 45, stn[0])
    c.px(5, 45, None)
    c.px(26, 45, None)
    # Upper stone collar top plane (y=38..39)
    c.hline(7, 24, 38, stn[5])
    c.hline(7, 24, 39, stn[4])
    # Individual dressed cobblestones on front elevation (y=40..44)
    stones = [(7, 40, 11, 41, stn[4]), (13, 40, 18, 41, stn[3]), (20, 40, 24, 41, flg[3]),
              (6, 42, 10, 44, stn[4]), (12, 42, 19, 44, flg[3]), (21, 42, 25, 44, stn[2])]
    for sx0, sy0, sx1, sy1, scol in stones:
        c.rect(sx0, sy0, sx1, sy1, scol)
        c.hline(sx0, sx1 - 1, sy0, stn[5] if scol == stn[4] else stn[4])

    # Tiny cheerful clover & dandelion tuft growing against stone base (x=6..9, y=42..45)
    c.px(6, 44, fol[2])
    c.px(7, 43, grn[4])
    c.px(8, 44, grn[3])
    c.px(7, 42, yel[5])

    # --- Heavy Timber Belfry Post & Upper Yoke Frame (y=11..38) ---
    # Main central square oak post (x=12..18, y=25..38) with 3/4 lit left face & shaded right face
    c.rect(12, 25, 18, 38, wod[1])
    c.rect(13, 25, 15, 38, cha[5])
    c.vline(13, 25, 38, cha[6])
    c.rect(16, 25, 17, 38, flw[2])

    # Crossbeam cradle platform at y=24..26 (x=7..24) + diagonal timber knee braces
    c.rect(7, 24, 24, 26, wod[1])
    c.hline(8, 23, 24, cha[6])
    c.hline(8, 23, 25, cha[4])
    # Left & right diagonal knee braces under cradle
    c.line(9, 27, 11, 29, cha[5])
    c.line(9, 28, 11, 30, wod[2])
    c.line(22, 27, 19, 30, flw[2])
    c.line(22, 28, 19, 31, wod[1])

    # Twin upper belfry posts framing the open bell chamber (x=7..9 and x=22..24, y=11..24)
    for px0, lit_c in ((7, cha[6]), (22, cha[4])):
        c.rect(px0, 11, px0 + 2, 24, wod[1])
        c.vline(px0 + 1, 12, 23, lit_c)

    # --- Wrought-Iron Bell Yoke, Side Wheel & Gleaming Cast-Brass School Bell (y=13..23) ---
    # Horizontal iron axle & side pull-wheel on right (x=20..25, y=14..18)
    c.hline(10, 21, 14, kur[2])
    c.rect(14, 13, 17, 15, kur[1])
    c.px(15, 13, stl[4])
    # Right iron ringer wheel/lever arm (x=21..25, y=14..18)
    c.outline_rect(21, 14, 25, 18, kur[2])
    c.px(25, 16, stl[4])

    # Flared Golden-Brass Bell (x=10..21, y=15..23)
    bell_rows = [
        (15, 14, 17),
        (16, 13, 18),
        (17, 13, 18),
        (18, 12, 19),
        (19, 12, 19),
        (20, 11, 20),
        (21, 10, 21),
        (22, 10, 21),
    ]
    for by, bx0, bx1 in bell_rows:
        for bx in range(bx0, bx1 + 1):
            if bx == bx0 or bx == bx1:
                col = cha[2]
            elif bx == bx0 + 1:
                col = yel[5]
            elif bx <= 15:
                col = yel[4] if by < 21 else yel[5]
            elif bx <= 17:
                col = cha[6]
            else:
                col = cha[4]
            c.px(bx, by, col)
    # Bright specular spark on brass shoulder + flared bottom lip + dark bronze clapper ball
    c.px(13, 17, whi[6])
    c.hline(10, 21, 22, cha[2])
    c.hline(11, 20, 21, yel[5])
    c.rect(15, 22, 16, 23, cha[2])
    c.px(15, 23, yel[4])  # clapper gleam!

    # --- Braided Hemp Pull Rope hanging down right side (x=24..25, y=18..38) ---
    for ry in range(18, 38):
        rx = 25 if (ry < 23) else 21
        if ry == 23:
            c.line(25, 22, 21, 25, strw[4])
            continue
        if ry >= 25:
            c.px(rx, ry, strw[5] if ry % 2 == 0 else cha[6])
            c.px(rx + 1, ry, wod[2])
    # Knotted rope tassel pull-handle at bottom (x=20..22, y=36..38)
    c.rect(20, 36, 22, 38, cha[3])
    c.px(21, 36, strw[5])
    c.px(21, 37, yel[4])

    # --- 3/4 Shingled Mini-Gable Belfry Canopy Roof (x=3..28, y=1..13) ---
    # Brass finial spire at peak (x=15..16, y=1..3)
    c.vline(15, 1, 3, yel[5])
    c.vline(16, 2, 3, cha[5])
    # Pitched shingle roof Courses widening from y=3..11
    for ry in range(3, 12):
        half = 3 + int((ry - 3) * 1.2)
        lx, rx = 15 - half, 16 + half
        for x in range(lx, rx + 1):
            if x == lx or x == rx or ry == 3:
                col = rft[0]
            elif x < 15:
                # Sunlit left roof pitch with shingle courses
                col = rft[4] if (ry % 2 == 1 and x % 3 != 0) else rft[3]
                if x == lx + 1:
                    col = rft[5]
            elif x in (15, 16):
                # Ridge cap tiles
                col = cha[6] if x == 15 else cha[4]
            else:
                # Shaded right roof pitch
                col = rft[2] if (ry % 2 == 1 and x % 3 != 0) else rft[1]
            c.px(x, ry, col)
    # Wooden eave fascia trim & dark soffit shadow (y=11..12)
    c.hline(4, 27, 11, cha[6])
    c.hline(5, 26, 12, dkw[1])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w02-edu-shelf.png — 48x32 (3x2, Class A)
# Low honey-pine classroom shelving filled with colorful picture books and blocks.
# ---------------------------------------------------------------------------
def draw_book_row(c: Canvas, x0: int, x1: int, y_top: int, y_bot: int, seed: int) -> None:
    """Fill a shelf bay with colorful varied-height picture books & spine labels."""
    book_palettes = [
        (R["red"][4], R["red"][2]),
        (R["blue"][4], R["blue"][2]),
        (R["yellow"][4], R["cha"][5]),
        (R["green"][4], R["foliage"][2]),
        (R["pink"][4], R["pink"][2]),
        (R["teal"][4], R["teal"][2]),
        (R["orange"][4], R["aka"][3]),
    ]
    crm = R["cream"]
    x = x0
    idx = seed
    while x <= x1 - 1:
        w = 2 if (idx % 3 != 0 or x + 2 > x1) else 3
        top_offset = (idx * 3 + seed) % 2
        lit, shd = book_palettes[idx % len(book_palettes)]
        c.rect(x, y_top + top_offset, min(x1, x + w - 1), y_bot, shd)
        c.vline(x, y_top + top_offset, y_bot, lit)
        c.px(x, y_top + top_offset, crm[5])  # top page edge glint
        if y_bot - (y_top + top_offset) >= 4:
            c.px(x, y_bot - 2, crm[6])       # tiny spine sticker
        x += w
        idx += 1


def make_edu_shelf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    strw = R["straw"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    grn = R["green"]
    tea = R["teal"]
    aka = R["aka"]
    crm = R["cream"]

    # Ground contact shadow
    c.rect(3, 28, 45, 30, dkw[0])
    c.px(3, 30, None)
    c.px(45, 30, None)

    # --- Low Honey-Pine 3-Bay Bookcase Body (x=2..45, y=7..29) ---
    # 3/4 Sunlit Top Display Shelf Plane (x=2..45, y=7..13)
    draw_wood_top_plank(c, 2, 7, 45, 13, warm=True, plank_step=3)

    # Front Bookcase Frame, Middle Shelf & 3 Cubby Bays (x=3..44, y=13..29)
    c.rect(3, 13, 44, 28, wod[1])
    c.hline(3, 44, 13, cha[5])  # top shelf front thickness
    # Outer vertical pine side walls (x=4..5 and x=42..43) + two inner dividers (x=16..17, x=30..31)
    for vx in (4, 16, 30, 42):
        c.vline(vx, 14, 27, cha[6])
        c.vline(vx + 1, 14, 27, cha[4])
    # Horizontal middle shelf (y=20..21) & bottom plinth rail (y=27..28)
    c.hline(4, 43, 20, cha[6])
    c.hline(4, 43, 21, wod[2])
    c.hline(4, 43, 27, cha[6])
    c.hline(4, 43, 28, cha[4])
    # Short corner feet (y=29)
    for fx in (4, 41):
        c.rect(fx, 28, fx + 2, 29, wod[1])
        c.px(fx + 1, 28, cha[5])

    # Dark recessed cubby interiors (3 columns x 2 rows)
    bays = [(6, 15), (18, 29), (32, 41)]
    for bx0, bx1 in bays:
        c.rect(bx0, 14, bx1, 19, dkw[1])
        c.rect(bx0, 22, bx1, 26, dkw[1])

    # Populate Upper Cubbies with bright picture books!
    draw_book_row(c, 6, 14, 15, 19, seed=0)
    draw_book_row(c, 18, 27, 15, 19, seed=3)
    # Leaning book at end of middle bay
    c.line(28, 15, 29, 19, red[4])
    draw_book_row(c, 32, 41, 15, 19, seed=5)

    # Populate Lower Cubbies:
    # Left lower bay: flat stacked oversized picture albums + upright books
    c.hline(6, 11, 26, blu[3])
    c.hline(6, 11, 25, yel[4])
    c.hline(6, 11, 24, red[4])
    draw_book_row(c, 12, 15, 23, 26, seed=2)
    # Center lower bay: woven straw classroom toy bin brimming with blocks!
    c.rect(19, 23, 28, 26, cha[3])
    for y in range(23, 27):
        for x in range(19, 29):
            c.px(x, y, strw[4] if (x + y) % 2 == 0 else cha[5])
    c.hline(19, 28, 23, strw[5])
    c.rect(21, 22, 22, 22, red[4])
    c.rect(24, 22, 26, 22, blu[4])
    # Right lower bay: encyclopedias & workbooks
    draw_book_row(c, 32, 41, 22, 26, seed=1)

    # --- Classroom Props & Manipulatives on the 3/4 Top Shelf Surface (y=2..11) ---
    # 1) Left (x=6..14, y=4..10): Wooden Bead Counting Abacus!
    c.vline(6, 5, 10, wod[1])
    c.vline(7, 5, 10, cha[6])
    c.vline(14, 5, 10, wod[1])
    c.hline(6, 14, 4, cha[6])
    c.hline(6, 14, 10, wod[2])
    # 3 abacus wire rows with colorful sliding beads
    c.hline(8, 13, 6, strw[3])
    c.px(8, 6, red[4])
    c.px(9, 6, red[5])
    c.px(12, 6, red[4])
    c.hline(8, 13, 8, strw[3])
    c.px(9, 8, yel[5])
    c.px(10, 8, yel[4])
    c.px(11, 8, yel[5])
    c.px(8, 9, blu[4])
    c.px(12, 9, grn[4])

    # 2) Center (x=19..29, y=4..11): Stacked Wooden Toy Geometry Blocks!
    # Red square block
    c.rect(19, 7, 22, 10, red[1])
    c.rect(19, 7, 21, 9, red[4])
    c.px(20, 8, crm[6])
    # Green block beside it
    c.rect(24, 7, 27, 10, grn[1])
    c.rect(24, 7, 26, 9, grn[4])
    # Yellow roof triangle/cube stacked on top!
    c.rect(21, 4, 25, 6, cha[3])
    c.rect(21, 4, 24, 6, yel[5])
    c.px(25, 9, blu[4])
    c.rect(27, 8, 29, 10, blu[3])

    # 3) Right (x=33..42, y=3..11): Propped Illustrated Storybook + Cup of Crayons
    # Propped teal picture book with golden star cover
    c.rect(33, 4, 38, 10, tea[1])
    c.rect(34, 4, 37, 9, tea[4])
    c.hline(34, 37, 4, crm[6])
    c.px(35, 6, yel[5])
    c.px(36, 7, yel[4])
    # Terracotta pencil/crayon cup at x=40..42, y=5..10
    c.rect(40, 7, 42, 10, aka[2])
    c.rect(40, 7, 41, 9, aka[5])
    c.px(40, 5, red[4])
    c.px(40, 6, red[3])
    c.px(41, 4, yel[5])
    c.px(41, 5, yel[4])
    c.px(41, 6, grn[4])
    c.px(42, 5, blu[4])
    c.px(42, 6, blu[3])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w02-edu-easel.png — 32x48 (2x3, Class A)
# Wooden tripod painter easel holding a sunny pastoral landscape canvas and palette.
# ---------------------------------------------------------------------------
def make_edu_easel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    flw = R["floorwood"]
    ced = R["cedar"]
    crm = R["cream"]
    whi = R["white"]
    blu = R["blue"]
    tea = R["teal"]
    gls = R["glass"]
    yel = R["yellow"]
    grn = R["green"]
    lwn = R["lawn"]
    fol = R["foliage"]
    red = R["red"]
    aka = R["aka"]
    strw = R["straw"]

    # Ground contact shadows under the 3 splaying tripod feet
    c.ellipse(7.0, 44.5, 3.0, 1.3, dkw[0])
    c.ellipse(25.0, 44.5, 3.0, 1.3, dkw[0])
    c.ellipse(18.5, 41.0, 2.5, 1.2, dkw[0])
    c.line(8, 44, 18, 41, dkw[0])
    c.line(19, 41, 24, 44, dkw[0])

    # --- Rear 3rd Tripod Support Leg (x=16..19, y=27..41) shaded deeper for 3D depth ---
    c.line(16, 27, 19, 41, wod[1])
    c.line(15, 27, 18, 41, wod[3])

    # --- Front Splaying A-Frame Oak Legs & Central Mast (y=2..44) ---
    # Upper central mast & top canvas clamp (x=14..17, y=2..8)
    c.rect(14, 2, 17, 8, wod[1])
    c.vline(15, 2, 7, cha[6])
    c.vline(16, 2, 7, cha[4])
    # Top sliding canvas clamp block (x=13..18, y=6..8)
    c.rect(13, 6, 18, 8, wod[1])
    c.hline(14, 17, 6, cha[7])
    c.px(16, 7, yel[4])  # brass wingnut!

    # Lower central mast spine below tray (x=15..16, y=29..37)
    c.vline(15, 29, 37, cha[5])
    c.vline(16, 29, 37, wod[1])

    # Front-left splaying tripod leg (from (11,28) down to (5,44))
    for step in range(17):
        ly = 28 + step
        lx = 11 - (step * 6) // 16
        c.px(lx - 1, ly, wod[1])
        c.px(lx, ly, cha[6])
        c.px(lx + 1, ly, wod[2])

    # Front-right splaying tripod leg (from (20,28) down to (26,44))
    for step in range(17):
        ly = 28 + step
        rx = 20 + (step * 6) // 16
        c.px(rx - 1, ly, wod[2])
        c.px(rx, ly, cha[5])
        c.px(rx + 1, ly, wod[1])

    # Horizontal lower cross-brace shelf (x=8..23, y=35..36) + wooden field paintbox!
    c.rect(8, 35, 23, 36, wod[1])
    c.hline(9, 22, 35, cha[6])
    # Little mahogany sketch/paint box resting on lower brace (x=11..18, y=32..34)
    c.rect(11, 32, 18, 34, aka[2])
    c.hline(12, 17, 32, aka[5])
    c.hline(12, 17, 33, aka[4])
    c.px(15, 33, yel[5])  # tiny brass clasp

    # --- Framed Stretched Canvas with Sunny Pastoral Landscape Painting (x=5..26, y=8..25) ---
    # 3/4 Canvas wooden stretcher thickness visible on top (y=8) and left (x=5..6)
    c.rect(5, 8, 26, 25, wod[2])
    c.hline(6, 25, 8, crm[6])   # top canvas thickness edge
    c.vline(6, 9, 24, crm[5])   # left 3/4 canvas edge

    # Painted Pastoral Farm-Valley Landscape (x=7..25, y=9..24)
    # 1) Spring blue sky (y=9..15)
    c.rect(7, 9, 25, 15, blu[5])
    c.hline(7, 25, 9, blu[4])
    c.hline(7, 25, 14, gls[6])
    # Golden sun in upper-right sky (x=21..23, y=10..12)
    c.rect(21, 10, 23, 12, yel[4])
    c.rect(21, 10, 22, 11, yel[5])
    # Fluffy white cloud in upper-left sky (x=9..14, y=11..12)
    c.hline(10, 13, 11, whi[6])
    c.hline(9, 14, 12, whi[6])
    c.px(14, 12, crm[4])

    # 2) Distant teal-emerald mountain ridge (y=14..17)
    for x in range(7, 26):
        ridge_y = 15 - (1 if 10 <= x <= 14 else (1 if 18 <= x <= 22 else 0))
        for y in range(ridge_y, 18):
            c.px(x, y, tea[4] if y == ridge_y else tea[3])

    # 3) Rolling sunny green pasture hills (y=17..24)
    for y in range(17, 25):
        for x in range(7, 26):
            if y == 17:
                col = grn[5] if x < 18 else grn[4]
            elif y <= 20:
                col = grn[4] if (x + y) % 3 != 0 else lwn[4]
            else:
                col = lwn[3] if (x + y) % 2 == 0 else fol[3]
            c.px(x, y, col)

    # 4) Tiny red-roofed country cottage/barn & winding golden path in painting!
    # Little cottage at x=10..13, y=16..19
    c.hline(10, 13, 16, red[4])
    c.hline(9, 14, 17, red[3])
    c.rect(10, 18, 13, 19, crm[6])
    c.px(11, 19, wod[3])
    # Little pine/oak tree beside cottage (x=15..16, y=16..19)
    c.rect(15, 16, 16, 18, fol[2])
    c.px(15, 16, grn[4])
    c.px(15, 19, wod[2])
    # Winding golden dirt lane from cottage to foreground (y=20..24)
    c.hline(12, 13, 20, strw[4])
    c.hline(13, 15, 21, strw[5])
    c.hline(15, 17, 22, strw[5])
    c.hline(16, 19, 23, strw[4])
    c.hline(17, 20, 24, strw[5])

    # --- Projecting 3/4 Wooden Easel Shelf Ledge, Palette & Brush Jar (x=3..28, y=25..28) ---
    c.rect(3, 25, 28, 28, wod[1])
    c.hline(4, 27, 25, cha[6])
    c.hline(4, 27, 26, flw[2])
    c.hline(4, 27, 27, cha[7])

    # Oval Wooden Painter's Palette resting on left side of ledge (x=4..13, y=24..28)
    c.ellipse(8.5, 26.0, 4.5, 2.2, wod[1])
    c.ellipse(8.5, 25.8, 3.8, 1.6, ced[5])
    c.px(6, 26, wod[1])   # thumbhole!
    c.px(8, 25, red[4])   # crimson paint dab
    c.px(10, 25, yel[5])  # yellow paint dab
    c.px(11, 26, blu[4])  # cobalt paint dab
    c.px(9, 27, grn[4])   # emerald paint dab

    # Glass Water Jar with 2 Paintbrushes on right side of ledge (x=21..25, y=21..27)
    c.rect(21, 24, 25, 27, gls[2])
    c.rect(22, 25, 24, 26, tea[4])
    c.px(22, 24, whi[6])
    # Brushes sticking up out of jar
    c.line(22, 24, 20, 21, cha[6])
    c.px(20, 20, red[4])  # red paint tip
    c.line(24, 24, 25, 21, cha[5])
    c.px(25, 20, blu[4])  # blue paint tip

    return c


# ---------------------------------------------------------------------------
# 10. fm-w02-edu-chalk.png — 32x48 (2x3, Class C, decal=true)
# Walkable playground decal of playful white chalk hopscotch squares.
# ---------------------------------------------------------------------------
def draw_chalk_stroke_px(c: Canvas, x: int, y: int, core: RGBA, dust: RGBA) -> None:
    """Place a textured chalk pixel with subtle 1px dusty edge grain for any-ground legibility."""
    c.px(x, y, core)
    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + y + ox) % 3 == 0:
            c.px_if_empty(x + ox, y + oy, dust)


def draw_chalk_box(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    bright: RGBA,
    mid: RGBA,
    dust: RGBA,
) -> None:
    """Draw a hand-sketched schoolyard chalk hopscotch square (transparent inside!)."""
    for x in range(x0, x1 + 1):
        col_t = bright if (x % 4 != 2) else mid
        col_b = bright if ((x + 1) % 4 != 0) else mid
        draw_chalk_stroke_px(c, x, y0, col_t, dust)
        draw_chalk_stroke_px(c, x, y1, col_b, dust)
    for y in range(y0, y1 + 1):
        col_l = bright if (y % 3 != 1) else mid
        col_r = mid if (y % 3 == 0) else bright
        draw_chalk_stroke_px(c, x0, y, col_l, dust)
        draw_chalk_stroke_px(c, x1, y, col_r, dust)


def draw_chalk_digit(c: Canvas, x: int, y: int, digit: int, col: RGBA, dust: RGBA) -> None:
    """Draw crisp 3x5 pixel chalk numerals 1..8 centered inside a hopscotch square."""
    glyphs: dict[int, list[str]] = {
        1: [".#.", "##.", ".#.", ".#.", "###"],
        2: ["###", "..#", "###", "#..", "###"],
        3: ["###", "..#", ".##", "..#", "###"],
        4: ["#.#", "#.#", "###", "..#", "..#"],
        5: ["###", "#..", "###", "..#", "###"],
        6: ["###", "#..", "###", "#.#", "###"],
        7: ["###", "..#", ".#.", ".#.", ".#."],
        8: ["###", "#.#", "###", "#.#", "###"],
    }
    rows = glyphs[digit]
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == "#":
                c.px(x + dx, y + dy, col)
                if (dx + dy) % 2 == 0:
                    c.px_if_empty(x + dx + 1, y + dy, dust)


def make_edu_chalk() -> Canvas:
    c = Canvas(2, 3)  # 32x48 — Class C walkable flat decal (transparent ground!)
    whi = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    pnk = R["pink"]
    blu = R["blue"]
    grn = R["green"]
    stn = R["stone"]

    dust_w = stn[2]
    dust_c = cwh[1]

    # --- Top Semicircular "SKY / 8" Dome Arch (x=9..22, y=4..10) ---
    cx, cy_base, rx, ry = 15.5, 10.0, 6.5, 5.8
    for deg in range(180, 361, 6):
        rad = math.radians(deg)
        px = int(round(cx + rx * math.cos(rad)))
        py = int(round(cy_base + ry * math.sin(rad)))
        col = pnk[5] if (deg // 18) % 2 == 0 else whi[6]
        draw_chalk_stroke_px(c, px, py, col, dust_c)
    for x in range(9, 23):
        draw_chalk_stroke_px(c, x, 10, whi[5], dust_w)
    # Numeral 8 inside top dome + little yellow chalk crown rays above arch
    draw_chalk_digit(c, 14, 5, 8, yel[5], dust_w)
    for sx, sy in ((12, 2), (15, 1), (19, 2)):
        c.px(sx, sy, yel[5])
        c.px_if_empty(sx, sy + 1, yel[3])

    # --- Row 2 (y=10..17): Twin Squares "6" (left x=6..15) & "7" (right x=16..25) ---
    draw_chalk_box(c, 6, 10, 15, 17, blu[5], whi[5], dust_c)
    draw_chalk_box(c, 16, 10, 25, 17, whi[6], blu[5], dust_c)
    draw_chalk_digit(c, 9, 12, 6, whi[6], dust_w)
    draw_chalk_digit(c, 19, 12, 7, blu[5], dust_c)

    # --- Row 3 (y=17..24): Single Center Square "5" (x=11..20) ---
    draw_chalk_box(c, 11, 17, 20, 24, yel[5], whi[6], dust_w)
    draw_chalk_digit(c, 14, 19, 5, yel[5], dust_w)

    # --- Row 4 (y=24..31): Twin Squares "3" (left x=6..15) & "4" (right x=16..25) ---
    draw_chalk_box(c, 6, 24, 15, 31, pnk[5], whi[6], dust_c)
    draw_chalk_box(c, 16, 24, 25, 31, grn[5], whi[5], dust_c)
    draw_chalk_digit(c, 9, 26, 3, pnk[5], dust_w)
    draw_chalk_digit(c, 18, 26, 4, whi[6], dust_w)

    # Flat Smooth Hopscotch Marker Pebble tossed inside Square 4 (x=21..23, y=28..29)
    c.rect(21, 28, 23, 29, stn[1])
    c.px(21, 28, stn[5])
    c.px(22, 28, stn[4])
    c.px(22, 29, stn[3])

    # --- Row 5 (y=31..38): Single Center Square "2" (x=11..20) ---
    draw_chalk_box(c, 11, 31, 20, 38, whi[6], cwh[4], dust_w)
    draw_chalk_digit(c, 14, 33, 2, blu[5], dust_c)

    # --- Row 6 (y=38..45): Bottom Starting Square "1" (x=11..20) ---
    draw_chalk_box(c, 11, 38, 20, 45, whi[6], whi[4], dust_w)
    draw_chalk_digit(c, 14, 40, 1, whi[6], dust_w)

    # --- Playful Flat Schoolyard Chalk Doodles & Dropped Chalk Sticks ---
    # Little chalk daisy on left margin (x=4..6, y=19..21)
    c.px(5, 20, yel[5])
    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        c.px(5 + ox, 20 + oy, pnk[5])
    # Little chalk star on lower-left (x=5..7, y=34..36)
    c.px(6, 34, yel[5])
    c.hline(5, 7, 35, yel[5])
    c.px(6, 36, yel[4])
    # Little chalk swirl/heart on middle-right (x=24..26, y=19..21)
    c.px(24, 19, pnk[5])
    c.px(26, 19, pnk[5])
    c.hline(24, 26, 20, pnk[4])
    c.px(25, 21, pnk[5])
    # Two stubby sidewalk chalk sticks lying flat near start square (x=23..26, y=41..43)
    c.hline(23, 25, 41, whi[6])
    c.hline(23, 25, 42, stn[2])
    c.px(25, 43, pnk[5])
    c.px(26, 43, pnk[4])
    c.px(26, 44, stn[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w02-edu-desk", 2, 2, "Class A", make_edu_desk),
    ("fm-w02-edu-board", 4, 2, "Class A", make_edu_board),
    ("fm-w02-edu-globe", 2, 2, "Class A", make_edu_globe),
    ("fm-w02-edu-fossil", 2, 2, "Class A", make_edu_fossil),
    ("fm-w02-edu-bug", 3, 2, "Class A", make_edu_bug),
    ("fm-w02-edu-fish", 4, 2, "Class A", make_edu_fish),
    ("fm-w02-edu-bell", 2, 3, "Class A", make_edu_bell),
    ("fm-w02-edu-shelf", 3, 2, "Class A", make_edu_shelf),
    ("fm-w02-edu-easel", 2, 3, "Class A", make_edu_easel),
    ("fm-w02-edu-chalk", 2, 3, "Class C (decal)", make_edu_chalk),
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
    cell_w, cell_h = 304, 296
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM02 Farm Valley Village Shops & Craft - Batch fm02_b09 Museum, Library & Schoolhouse (4x QA + 1x | farm-valley.json)",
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
        stage_y = y0 + 12 + (212 - sp4.height) // 2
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
