#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for W01 batch w01_b08.

Slug: w01_academy_classrooms_library / Batch: w01_b08
Title: 교장실·의무실·기사갑옷·움직이는초상화 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w01-adm-hm-desk (4x2 = 64x32, Class A)
# Grand curved mahogany headmaster desk covered in silver instruments,
# scrolls, and feather quill.
# ---------------------------------------------------------------------------
def make_hm_desk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dkw = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    mid = R["midori"]
    yel = R["yellow"]
    org = R["orange"]
    stl = R["steel"]
    gls = R["glass"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    mpl = R["maple"]
    asp = R["asphalt"]

    def desk_curve(x: int) -> tuple[int, int]:
        dx = abs(x - 31.5)
        if dx >= 27.5:
            return 5, 11
        if dx >= 20.0:
            return 4, 12
        if dx >= 11.0:
            return 3, 13
        return 2, 14

    # Ground contact shadow under left/right carved pedestals & recessed center arch
    c.shadow_under(5, 21, 28, 30, asp[0])
    c.shadow_under(45, 61, 28, 30, asp[0])
    c.shadow_under(21, 45, 26, 28, asp[0])
    c.hline(6, 20, 30, asp[1])
    c.hline(46, 60, 30, asp[1])

    # --- Front Elevation: Curved Left & Right Drawer Towers + Recessed Gothic Center ---
    # Center recessed modesty front (x=20..43, y=15..26)
    c.rect(20, 15, 43, 26, dkw[0])
    c.rect(21, 16, 42, 25, dkw[2])
    # Carved gothic arched panels on center modesty screen
    for px0, px1 in ((22, 27), (29, 34), (36, 41)):
        c.rect(px0, 17, px1, 24, dkw[1])
        c.hline(px0 + 1, px1 - 1, 17, aka[3])
        c.vline(px0 + 1, 18, 23, aka[2])
        c.hline(px0 + 1, px1 - 1, 24, cha[4])
    # Golden phoenix/academy medallion emblem on center arch (x=30..33, y=18..22)
    c.rect(30, 19, 33, 22, org[2])
    c.hline(30, 33, 20, yel[4])
    c.px(31, 18, yel[5])
    c.px(32, 18, yel[4])
    c.px(31, 21, yel[5])
    # Carved lower scalloped apron & shadow under kneehole
    c.hline(21, 42, 25, cha[3])
    c.hline(23, 40, 26, dkw[0])

    # Left (x=4..19) & Right (x=44..59) Curved Mahogany Drawer Pedestals
    for px0, px1, is_left in ((4, 19, True), (44, 59, False)):
        c.rect(px0, 13, px1, 27, dkw[0])
        c.rect(px0 + 1, 14, px1 - 1, 26, aka[2] if not is_left else aka[3])
        # Fluted mahogany corner pilasters with gilded studs
        c.vline(px0 + 1, 14, 26, cha[5] if is_left else cha[3])
        c.vline(px0 + 2, 14, 26, aka[2])
        c.vline(px1 - 2, 14, 26, cha[4] if is_left else cha[2])
        c.vline(px1 - 1, 14, 26, dkw[1])
        c.px(px0 + 1, 15, yel[4])
        c.px(px1 - 2, 15, yel[3])

        # Two tiers of curved mahogany drawers
        for dy0, dy1 in ((15, 19), (21, 25)):
            c.rect(px0 + 4, dy0, px1 - 4, dy1, dkw[1])
            c.rect(px0 + 5, dy0 + 1, px1 - 5, dy1 - 1, aka[3] if is_left else aka[2])
            c.hline(px0 + 5, px1 - 5, dy0 + 1, cha[5] if is_left else cha[4])
            # Golden bail pull handle
            mx = (px0 + px1) // 2
            c.hline(mx - 1, mx + 1, dy0 + 2, yel[4])
            c.px(mx, dy0 + 2, yel[5])
            c.px(mx, dy0 + 3, org[2])

        c.hline(px0 + 3, px1 - 3, 20, dkw[0])
        # Carved gilded plinth molding & lion-claw bun feet (y=26..29)
        c.hline(px0 + 1, px1 - 1, 26, cha[4])
        c.hline(px0 + 1, px1 - 1, 27, dkw[0])
        for fx0 in (px0 + 1, px1 - 4):
            c.rect(fx0, 27, fx0 + 3, 29, dkw[0])
            c.hline(fx0 + 1, fx0 + 2, 27, yel[4])
            c.hline(fx0 + 1, fx0 + 2, 28, org[3])

    # --- Bowed 3/4 Mahogany Tabletop Plane (x=3..60, curved y=2..14) ---
    for x in range(3, 61):
        ry, fy = desk_curve(x)
        # Soft dark mahogany outer contour + under-lip overhang shadow
        c.px(x, ry, dkw[0])
        c.px(x, fy + 1, dkw[0])
        if x in (3, 60):
            c.vline(x, ry, fy, dkw[0])
            continue
        # Warm mahogany top fill graded left-to-right (top-left daylight)
        top_tone = cha[5] if x < 24 else (cha[4] if x < 44 else aka[3])
        c.vline(x, ry + 1, fy - 1, top_tone)
        # Rear carved rim highlight & front curved bullnose lip highlight
        c.px(x, ry + 1, cha[6] if x < 38 else cha[5])
        c.px(x, fy - 1, aka[4] if x < 42 else aka[3])
        c.px(x, fy, cha[6] if x < 46 else cha[5])

    # Subtle wood grain & carved inlaid gold border line following the curve
    for x in range(6, 58):
        ry, fy = desk_curve(x)
        if x % 5 != 0:
            c.px(x, ry + 2, yel[3] if x > 36 else yel[4])
        if (x + ry) % 7 == 0 and ry + 4 < fy - 1:
            c.px(x, ry + 4, aka[3])

    # Curved Emerald-Green Tooled Leather Writing Blotter in Center (x=21..42, y=5..12)
    c.rect(21, 5, 42, 12, mid[0])
    c.rect(22, 6, 41, 11, mid[2])
    c.hline(22, 41, 6, mid[3])
    for gx, gy in ((22, 6), (41, 6), (22, 11), (41, 11)):
        c.px(gx, gy, yel[4])

    # --- Headmaster Desktop Props ---
    # 1) Left Wing: Gleaming Silver Armillary / Puffing Arcane Instrument (x=7..18, y=1..11)
    # Tall silver gyroscope rings & glowing cyan core (x=7..13, y=1..10)
    c.rect(8, 9, 12, 10, stl[1])
    c.hline(9, 11, 9, stl[5])  # silver pedestal base
    c.frame(8, 3, 12, 7, stl[4])
    c.px(8, 3, None)
    c.px(12, 3, None)
    c.hline(9, 11, 2, stl[6])  # top arc of silver ring
    c.vline(7, 4, 6, stl[5])
    c.vline(13, 4, 6, stl[3])
    c.px(10, 8, stl[4])
    # Glowing arcane crystal orb suspended inside rings
    c.rect(9, 4, 11, 6, gls[4])
    c.px(10, 5, gls[6])
    c.px(9, 4, whi[6])
    # Small silver spindly puff-kettle instrument beside it (x=15..18, y=6..10)
    c.rect(15, 8, 18, 10, stl[2])
    c.rect(15, 7, 17, 9, stl[5])
    c.px(16, 7, whi[6])
    c.px(17, 6, stl[4])
    c.px(18, 4, cwh[4])  # tiny silver smoke puff
    c.px(19, 3, cwh[5])

    # 2) Center Blotter: Unrolled Parchment Scroll, Wax Seal, Inkwell & Swan Quill
    c.rect(24, 6, 32, 11, cha[2])
    c.rect(24, 7, 32, 10, cre[5])
    c.hline(23, 32, 6, cre[6])   # top rolled scroll cylinder
    c.hline(24, 33, 11, cre[4])  # bottom scroll curl
    # Tiny rune script lines & red wax seal
    c.hline(26, 30, 8, cha[3])
    c.hline(25, 29, 9, cha[3])
    c.rect(30, 9, 31, 10, red[3])
    c.px(30, 9, red[4])

    # Silver inkwell & white feather quill (x=35..41, y=2..10)
    c.rect(35, 8, 37, 10, stl[1])
    c.px(35, 8, stl[5])
    c.px(36, 8, stl[6])
    c.px(36, 9, stl[3])
    # Angled white feather quill rising up-right
    for qx, qy, qc in [
        (36, 7, cre[5]), (37, 6, whi[5]), (37, 5, whi[6]), (38, 5, whi[5]),
        (38, 4, whi[6]), (39, 4, cwh[4]), (39, 3, whi[6]), (40, 3, whi[5]), (40, 2, whi[6]),
    ]:
        c.px(qx, qy, qc)

    # 3) Right Wing: Tied Scroll Stack & Heavy Gold-Clasped Grimoire (x=45..57, y=4..11)
    # Rolled scrolls tied with crimson ribbon (x=45..50, y=5..8)
    c.rect(45, 5, 50, 7, cre[5])
    c.hline(45, 50, 5, cre[6])
    c.hline(45, 50, 7, cre[3])
    c.vline(47, 5, 7, red[3])
    c.px(47, 5, red[4])
    # Thick burgundy grimoire with gilded corners (x=51..57, y=6..10)
    c.rect(51, 6, 57, 10, mpl[0])
    c.rect(52, 6, 56, 8, mpl[3])
    c.px(52, 6, yel[4])
    c.px(56, 6, yel[4])
    c.px(54, 7, yel[5])
    c.hline(52, 56, 9, cre[5])  # gilded page fore-edge

    return c


# ---------------------------------------------------------------------------
# 2. wz-w01-adm-phoenix-pr (2x3 = 32x48, Class A)
# Ornate gilded perch stand with a scarlet-and-gold magical phoenix perched atop.
# ---------------------------------------------------------------------------
def make_phoenix_perch() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    dkw = R["darkwood"]
    pav = R["pavement"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.5, 44.2, 8.2, 2.4, asp[0])

    # --- 1) 3/4 Ornate Gilded Tripod Base & Ember Dish (y=31..45) ---
    # 3/4 Elliptical Golden Base Disc (y=38..44 -> 6px deep top disc + claw feet)
    c.ellipse(15.5, 41.2, 7.6, 2.8, yel[0])
    c.ellipse(15.5, 40.8, 6.8, 2.2, yel[3])
    c.ellipse(15.0, 40.5, 5.2, 1.5, yel[4])
    c.hline(11, 19, 42, yel[5])  # bright front rim bevel
    # 3 Sculpted golden scroll-claw feet (front-left, center, front-right)
    for fx0, fy0 in ((7, 42), (15, 43), (22, 42)):
        c.rect(fx0, fy0, fx0 + 1, fy0 + 2, yel[0])
        c.px(fx0, fy0, yel[5])
        c.px(fx0 + 1, fy0 + 1, org[3])

    # Lower turned golden column below ash dish (x=14..17, y=35..40)
    c.rect(14, 35, 17, 40, yel[0])
    c.vline(15, 35, 39, yel[5])
    c.vline(16, 35, 39, yel[3])
    c.hline(14, 17, 38, yel[4])

    # Mid-height 3/4 Golden Ash-Catching Bowl (cx=15.5, cy=33.5, rx=5.8, ry=2.2)
    c.ellipse(15.5, 33.8, 5.8, 2.3, yel[0])
    c.ellipse(15.5, 33.4, 5.0, 1.7, org[3])
    c.ellipse(15.5, 33.2, 4.0, 1.2, pav[3])  # soft phoenix ash bed inside bowl
    c.px(14, 33, pav[4])
    c.px(16, 33, org[4])  # glowing ember spark in ash
    c.px(17, 33, yel[5])
    c.hline(12, 19, 35, yel[5])  # front golden bowl lip

    # Upper turned golden baluster column (x=14..17, y=21..32)
    c.rect(14, 21, 17, 32, yel[0])
    c.vline(15, 21, 32, yel[5])
    c.vline(16, 21, 32, org[3])
    for ry in (24, 28):
        c.hline(13, 18, ry, yel[4])
        c.px(14, ry, yel[5])
        c.px(18, ry, yel[1])

    # Ornate Horizontal Golden T-Perch Bar with Scrolled Finials (x=4..27, y=18..23)
    c.rect(5, 19, 26, 21, yel[0])
    c.hline(6, 25, 19, yel[5])  # sunlit top of golden perch bar
    c.hline(6, 25, 20, yel[3])
    # Left & Right scrolled golden volute finials + delicate hanging rings
    for sx0, is_l in ((4, True), (25, False)):
        c.rect(sx0, 18, sx0 + 2, 21, yel[1])
        c.px(sx0 + (1 if is_l else 1), 18, yel[5])
        c.px(sx0 + (0 if is_l else 2), 19, yel[4])
        c.px(sx0 + 1, 20, org[3])
        # Hanging golden ring below perch end
        rx = sx0 + 2 if is_l else sx0
        c.px(rx, 22, yel[4])
        c.px(rx - 1, 23, yel[3])
        c.px(rx + 1, 23, yel[2])
        c.px(rx, 24, yel[4])

    # --- 2) Scarlet-and-Gold Magical Phoenix Perched Atop (y=2..35) ---
    # Cascading long phoenix tail plumes draping gracefully down-left in front of post (y=21..35)
    tail_pixels = [
        # Outer left plume (curving down to x=9..11, y=33)
        (12, 21, red[3]), (11, 22, red[4]), (11, 23, red[3]), (10, 24, red[4]),
        (10, 25, org[4]), (9, 26, red[3]), (9, 27, red[4]), (9, 28, org[4]),
        (8, 29, org[5]), (8, 30, yel[4]), (9, 31, yel[5]), (9, 32, org[4]),
        # Center longest royal plume (down to y=35)
        (13, 21, mpl[2]), (13, 22, red[3]), (12, 23, red[4]), (12, 24, red[3]),
        (12, 25, red[4]), (11, 26, org[3]), (11, 27, red[3]), (11, 28, red[4]),
        (11, 29, org[4]), (10, 30, red[3]), (10, 31, org[4]), (10, 32, org[5]),
        (11, 33, yel[4]), (11, 34, yel[5]), (12, 35, org[4]),
        # Right inner tail plume (draping across x=14..16, y=21..31)
        (14, 21, mpl[1]), (14, 22, mpl[3]), (14, 23, red[3]), (13, 24, mpl[2]),
        (13, 25, red[3]), (13, 26, red[2]), (13, 27, org[3]), (13, 28, org[4]),
        (12, 29, yel[4]), (13, 30, yel[5]),
    ]
    # Dark crimson outline halo behind tail ribbons
    for tx, ty, _ in tail_pixels:
        for ox, oy in ((tx - 1, ty), (tx + 1, ty), (tx, ty + 1)):
            if c.buf[oy, ox, 3] == 0:
                c.px(ox, oy, mpl[0])
    for tx, ty, tc in tail_pixels:
        c.px(tx, ty, tc)

    # Phoenix Torso & Folded Layered Wings (x=8..22, y=8..20)
    c.ellipse(15.0, 14.2, 5.2, 5.5, mpl[0])  # soft dark crimson contour
    # Proud scarlet breast & golden collar plumage
    c.ellipse(15.2, 14.0, 4.0, 4.6, red[3])
    c.ellipse(14.8, 13.0, 3.2, 3.2, red[4])
    # Radiant golden neck ruff feathers (y=9..12)
    for gx, gy, gc in [
        (13, 9, yel[5]), (14, 9, yel[5]), (15, 9, yel[4]), (16, 9, org[4]), (17, 9, org[3]),
        (12, 10, yel[4]), (13, 10, yel[5]), (14, 10, org[4]), (15, 10, yel[4]), (16, 10, org[3]),
        (13, 11, org[4]), (15, 11, org[4]), (14, 12, red[4]),
    ]:
        c.px(gx, gy, gc)

    # Left Wing (sunlit top-left, x=8..12, y=9..19)
    c.rect(8, 10, 11, 18, mpl[0])
    c.vline(9, 10, 16, org[4])
    c.vline(10, 9, 17, red[4])
    c.vline(11, 10, 18, red[3])
    c.px(9, 10, yel[5])
    c.px(10, 9, yel[5])
    c.px(9, 13, yel[4])
    c.px(10, 15, org[4])
    c.px(8, 17, org[4])
    c.px(9, 18, yel[4])

    # Right Wing (shaded, x=18..22, y=10..19)
    c.rect(19, 11, 22, 18, mpl[0])
    c.vline(19, 10, 17, red[3])
    c.vline(20, 11, 18, red[2])
    c.vline(21, 12, 17, mpl[2])
    c.px(19, 11, org[4])
    c.px(20, 14, org[3])
    c.px(21, 18, yel[4])

    # Golden talons gripping the perch bar (y=19..20)
    for gx in (12, 13, 17, 18):
        c.px(gx, 19, yel[5])
        c.px(gx, 20, org[3])

    # Phoenix Head, Sweeping Golden Crown Plumes & Hooked Beak (x=10..21, y=2..9)
    c.rect(13, 5, 18, 8, mpl[0])
    c.rect(13, 5, 17, 8, red[4])
    c.px(14, 5, org[4])
    c.px(13, 6, red[5])
    # Alert dark eye with golden brow highlight
    c.px(16, 5, yel[5])
    c.px(16, 6, ink[0])
    # Hooked golden beak facing right (x=18..20, y=6..7)
    c.px(18, 6, yel[5])
    c.px(19, 6, yel[4])
    c.px(20, 7, org[3])
    c.px(18, 7, org[2])
    # Flowing 3-feather golden crest arcing up-left (y=2..5)
    for cx_p, cy_p, cc in [
        (14, 4, org[4]), (13, 3, yel[5]), (12, 2, yel[5]), (11, 2, yel[4]), (10, 3, org[4]),
        (15, 4, yel[4]), (15, 3, yel[5]), (14, 2, org[4]),
        (12, 4, yel[4]), (11, 4, org[4]),
    ]:
        c.px(cx_p, cy_p, cc)

    # Tiny floating phoenix-fire ember sparkles
    c.px(6, 12, yel[5])
    c.px(24, 9, org[4])
    c.px(23, 15, yel[4])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w01-adm-hat-stool (2x2 = 32x32, Class A)
# Three-legged wooden stool topped with a weathered pointed patchwork
# wizard sorting hat.
# ---------------------------------------------------------------------------
def make_hat_stool() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    sol = R["soil"]
    ear = R["earth"]
    str_r = R["straw"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(16.5, 28.5, 9.2, 2.2, asp[0])

    # --- 1) Three-Legged Turned Oak Stool (y=15..29) ---
    # Rear center leg (offset higher & darker for true 3/4 depth: x=14..16, y=20..26)
    c.rect(14, 20, 16, 26, dkw[0])
    c.vline(15, 21, 25, wod[2])

    # Wooden stretcher rungs connecting the 3 legs (y=24..25)
    c.hline(8, 23, 24, dkw[1])
    c.hline(9, 22, 25, wod[3])
    c.px(15, 24, wod[2])

    # Front-Left splayed turned leg (x=6..9, y=21..29)
    for dy in range(8):
        lx = 8 - (dy // 4)
        c.rect(lx, 21 + dy, lx + 2, 21 + dy, dkw[0])
        c.px(lx + 1, 21 + dy, ced[4] if dy % 3 != 2 else ced[5])

    # Front-Right splayed turned leg (x=21..24, y=21..29)
    for dy in range(8):
        rx = 21 + (dy // 4)
        c.rect(rx, 21 + dy, rx + 2, 21 + dy, dkw[0])
        c.px(rx + 1, 21 + dy, wod[3] if dy % 3 != 2 else ced[3])

    # Thick 3/4 Elliptical Oak Seat Slab (cx=15.5, cy=18.4, rx=9.6, ry=3.4)
    c.ellipse(15.5, 19.0, 9.6, 3.3, dkw[0])  # lower thickness contour
    c.ellipse(15.5, 18.0, 9.6, 3.2, dkw[1])
    c.ellipse(15.5, 17.8, 8.8, 2.6, ced[4])  # visible wooden seat top rim
    # Crisp front seat thickness & sunlit bevel (y=20..21)
    c.hline(8, 23, 20, ced[5])
    c.hline(9, 22, 21, wod[3])

    # --- 2) Weathered Pointed Patchwork Sorting Hat (y=1..19) ---
    # Wide undulating frayed leather brim resting organically over stool seat (x=4..27, y=13..19)
    c.ellipse(15.5, 16.0, 11.2, 3.2, dkw[0])
    c.ellipse(15.5, 15.7, 10.4, 2.6, cha[2])
    c.ellipse(15.0, 15.4, 9.4, 2.2, cha[4])
    # Sculpt organic wavy brim folds & frayed notches
    for bx, by, bc in [
        (4, 15, dkw[1]), (5, 14, cha[4]), (6, 14, cha[5]), (7, 15, cha[5]),
        (11, 18, cha[5]), (12, 18, cha[4]), (13, 19, dkw[0]), (14, 19, dkw[0]),
        (15, 18, cha[3]), (16, 18, cha[4]), (17, 19, dkw[0]), (18, 18, cha[2]),
        (24, 15, cha[3]), (25, 14, cha[4]), (26, 15, dkw[1]),
    ]:
        c.px(bx, by, bc)
    # Shadow cast by hat brim onto wooden stool front edge
    c.hline(10, 21, 19, dkw[1])

    # Rumpled Conical Leather Crown (y=2..16) tapering upward + curling tip to right!
    crown_rows = [
        # (y, x0, x1)
        (16, 8, 22),
        (15, 8, 22),
        (14, 9, 21),
        (13, 9, 21),
        (12, 9, 20),
        (11, 10, 20),
        (10, 10, 19),
        (9, 10, 19),
        (8, 11, 18),
        (7, 11, 18),
        (6, 12, 18),
        (5, 13, 19),
        (4, 14, 21),
        (3, 15, 22),
        (2, 17, 23),
    ]
    for cy, x0, x1 in crown_rows:
        c.px(x0, cy, dkw[0])
        c.px(x1, cy, dkw[0])
        for cx in range(x0 + 1, x1):
            frac = (cx - x0) / max(1, (x1 - x0))
            col = cha[5] if frac < 0.32 else (cha[4] if frac < 0.68 else cha[2])
            c.px(cx, cy, col)
    # Drooping pointed hat tip curling down-right at (x=22..24, y=3..5)
    c.hline(17, 22, 1, dkw[0])
    c.px(23, 3, cha[3])
    c.px(24, 4, dkw[1])
    c.px(23, 4, cha[2])
    c.px(23, 5, dkw[0])

    # Iconic Animated Sorting-Hat Brow & Talking Mouth Leather Folds!
    # Furrowed eye-creases (y=9..10)
    c.hline(11, 13, 9, cha[6])   # sunlit left brow ridge
    c.hline(16, 18, 9, cha[5])   # right brow ridge
    c.hline(11, 13, 10, dkw[0])  # deep left eye crease
    c.hline(16, 18, 10, dkw[0])  # deep right eye crease
    c.px(14, 10, cha[3])         # pinched leather bridge

    # Deep wry talking mouth-fold slit (y=13..14)
    c.hline(11, 18, 13, dkw[0])
    c.px(10, 14, dkw[0])
    c.hline(12, 17, 14, dkw[1])
    c.px(19, 14, dkw[0])
    c.hline(11, 18, 15, cha[5])  # sunlit lower jaw-fold lip!

    # Stitched weathered patchwork squares on crown & brim
    # Patch 1 (upper crown x=13..15, y=6..7)
    c.rect(13, 6, 15, 7, str_r[2])
    c.px(13, 6, cre[4])
    c.px(15, 7, cre[4])
    # Patch 2 (left cheek x=9..10, y=11..12)
    c.rect(9, 11, 10, 12, ear[2])
    c.px(10, 11, cre[4])
    # Patch 3 (right brim x=20..22, y=15..16)
    c.rect(20, 15, 22, 16, sol[3])
    c.px(20, 15, cre[4])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w01-adm-hosp-bed (2x3 = 32x48, Class A)
# Clean white-enamel iron hospital ward bed with crisp linen sheets and
# folded blue blanket.
# ---------------------------------------------------------------------------
def make_hosp_bed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    blu = R["blue"]
    til = R["tile"]
    yel = R["yellow"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(6, 43, 28, 45, asp[0])
    c.hline(7, 27, 46, asp[1])

    # Rear caster hints peeking behind headboard posts
    c.rect(3, 13, 4, 15, stl[1])
    c.rect(27, 13, 28, 15, stl[1])

    # --- 1) Rear White-Enamel Tubular Iron Headboard (x=4..27, y=2..13) ---
    # Corner iron posts
    c.rect(4, 3, 5, 13, stl[2])
    c.vline(4, 4, 12, whi[6])
    c.rect(26, 3, 27, 13, stl[2])
    c.vline(26, 4, 12, whi[5])
    # Brass ball finials atop headboard posts
    for fx in (4, 26):
        c.rect(fx, 1, fx + 1, 2, org[2])
        c.px(fx, 1, yel[5])
        c.px(fx + 1, 1, yel[4])
    # Arched white-enamel iron top bar & spindles
    c.hline(6, 25, 2, cwh[1])
    c.hline(6, 25, 3, whi[6])
    c.hline(5, 26, 4, cwh[3])
    for sx in (8, 11, 14, 17, 20, 23):
        c.vline(sx, 4, 9, whi[5])
        c.vline(sx + 1, 4, 9, cwh[2])
    c.hline(6, 25, 8, whi[5])

    # --- 2) Expansive 3/4 Mattress, Crisp Linen Pillow & Folded Blue Blanket (y=8..37) ---
    # Strictly orthographic vertical mattress sides (x=5..26)
    c.rect(4, 10, 27, 36, cwh[0])

    # Plump white hospital pillow against headboard (x=7..24, y=7..13)
    c.rect(7, 7, 24, 13, cwh[1])
    c.rect(8, 8, 23, 12, whi[5])
    c.rect(9, 8, 21, 11, whi[6])
    c.hline(11, 20, 10, cwh[4])  # gentle head-rest crease
    c.hline(8, 23, 12, cwh[3])

    # Upper crisp white linen sheet + neatly turned-down top cuff (y=13..20)
    c.rect(5, 13, 26, 20, whi[5])
    c.rect(6, 14, 24, 17, whi[6])
    c.vline(26, 13, 20, cwh[3])
    # Turned-down sheet cuff over the blue blanket (y=18..20)
    c.hline(5, 26, 18, cwh[3])
    c.hline(5, 26, 19, whi[6])
    c.hline(5, 26, 20, whi[5])
    c.hline(5, 26, 21, blu[1])  # crisp cuff cast shadow onto blue blanket

    # Clean hospital ward blue wool blanket (x=5..26, y=22..33)
    c.rect(5, 22, 26, 33, blu[4])
    c.rect(6, 22, 18, 27, blu[5])  # top-left sunlit blanket sheen
    c.vline(5, 22, 33, til[5])
    c.vline(26, 22, 33, blu[2])

    # Extra neatly folded blue throw blanket across foot of bed (x=6..25, y=27..32)
    c.rect(6, 27, 25, 32, blu[1])
    c.rect(7, 27, 24, 30, blu[5])  # 4px 3/4 top surface of folded blanket
    c.hline(7, 24, 28, whi[5])     # clean white hospital stripe woven into blanket!
    c.hline(7, 24, 29, til[5])
    c.hline(7, 24, 31, blu[3])     # folded front thickness

    # Mattress white front fascia & steel bedframe rail visible behind footboard (y=34..38)
    c.hline(5, 26, 34, whi[5])
    c.hline(5, 26, 35, cwh[3])
    c.hline(5, 26, 37, stl[3])
    c.hline(5, 26, 38, stl[1])

    # --- 3) Front White-Enamel Tubular Iron Footboard & Casters (x=4..27, y=29..44) ---
    # Corner footboard iron posts
    for px0, hi_col in ((4, whi[6]), (26, whi[5])):
        c.rect(px0, 30, px0 + 1, 42, cwh[0])
        c.vline(px0, 31, 41, hi_col)
        c.vline(px0 + 1, 31, 41, cwh[2])
        # Brass ball finial on footboard post
        c.rect(px0, 29, px0 + 1, 30, org[2])
        c.px(px0, 29, yel[5])
        # Swivel hospital wheel caster at foot (y=42..44)
        c.rect(px0, 42, px0 + 1, 44, stl[1])
        c.px(px0, 42, stl[5])
        c.px(px0, 43, stl[3])

    # Arched white-enamel footboard top bar (y=31..33) & bottom crossbar (y=39..40)
    c.hline(6, 25, 31, cwh[0])
    c.hline(5, 26, 32, whi[6])
    c.hline(5, 26, 33, cwh[3])
    c.hline(5, 26, 39, whi[5])
    c.hline(5, 26, 40, cwh[1])

    # Vertical white iron spindles (letting blue blanket & white mattress peek between bars!)
    for sx in (8, 11, 14, 17, 20, 23):
        c.vline(sx, 33, 38, whi[5])
        c.vline(sx + 1, 33, 38, cwh[1])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w01-adm-hosp-scr (3x2 = 48x32, Class A)
# Three-panel wooden hospital privacy screen with cream cotton fabric inserts.
# ---------------------------------------------------------------------------
def make_hosp_scr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    cre = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    yel = R["yellow"]
    red = R["red"]
    til = R["tile"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Helper mapping x -> top y of zig-zag 3-panel folding screen:
    # Panel 1 (x=4..16): steps back from y=6 at x=4 to y=3 at x=16
    # Panel 2 (x=17..30): steps forward from y=3 at x=17 to y=6 at x=30
    # Panel 3 (x=31..43): steps back from y=6 at x=31 to y=3 at x=43
    def panel_top_y(x: int) -> int:
        if x <= 16:
            return 6 - ((x - 4) * 3) // 12
        if x <= 30:
            return 3 + ((x - 17) * 3) // 13
        return 6 - ((x - 31) * 3) // 12

    # Ground contact shadow following the zig-zag footprint + splayed feet
    for x in range(4, 45):
        by = panel_top_y(min(43, x)) + 21
        c.shadow_under(x + 1, x + 2, by + 1, by + 2, asp[0])

    # Splayed wooden stabilizer T-feet & tiny brass casters at the 4 hinge/end posts
    feet = [(3, 27), (15, 24), (29, 27), (41, 24)]
    for fx, fy in feet:
        c.rect(fx, fy, fx + 3, fy + 2, dkw[0])
        c.hline(fx + 1, fx + 2, fy, ced[4])
        c.px(fx + 1, fy + 2, yel[4])  # tiny brass caster wheel
        c.px(fx + 2, fy + 2, stl[3])

    # Render each of the 3 hinged wooden panels with 3/4 top rail thickness & pleated cream fabric
    panels = [
        (4, 16, True),    # Left panel (sunlit)
        (17, 30, False),  # Center panel (angled away from top-left light -> slightly deeper tone)
        (31, 43, True),   # Right panel (sunlit)
    ]
    for px0, px1, sunlit in panels:
        for x in range(px0, px1 + 1):
            ty = panel_top_y(x)
            by = ty + 20

            # Outer darkwood top & bottom contour
            c.px(x, ty, dkw[1])
            c.px(x, by, dkw[0])

            # 2px visible 3/4 wooden top rail plane + 1px front top rail fascia
            c.px(x, ty + 1, ced[5] if sunlit else ced[4])
            c.px(x, ty + 2, ced[6] if sunlit else ced[5])
            c.px(x, ty + 3, wod[3] if sunlit else wod[2])

            # Bottom wooden frame rail (by-2 .. by-1)
            c.px(x, by - 2, ced[4] if sunlit else ced[3])
            c.px(x, by - 1, wod[2] if sunlit else dkw[2])

            # Vertical wooden stiles at panel left/right edges (2px wide)
            if x in (px0, px0 + 1, px1 - 1, px1):
                stile_col = (
                    dkw[1] if x in (px0, px1)
                    else (ced[4] if (sunlit and x == px0 + 1) else wod[3])
                )
                c.vline(x, ty + 1, by - 1, stile_col)
                if x == px0 + 1:
                    c.px(x, ty + 1, ced[6] if sunlit else ced[4])
            else:
                # Taut Pleated Cream Cotton/Linen Fabric Insert (ty+4 .. by-3)
                pleat_phase = (x - px0) % 3
                if sunlit:
                    fab_col = whi[5] if pleat_phase == 0 else (cre[6] if pleat_phase == 1 else cre[4])
                else:
                    fab_col = cre[5] if pleat_phase == 0 else (kin[4] if pleat_phase == 1 else kin[3])
                c.vline(x, ty + 4, by - 3, fab_col)
                # Recessed top shadow cast by top wooden frame bar onto linen
                c.px(x, ty + 4, cre[3] if sunlit else kin[2])
                # Calm hospital ward woven blue stripe across lower-middle fabric
                c.px(x, ty + 14, til[4] if sunlit else til[3])
                # Middle slender wooden mullion bar
                c.px(x, ty + 15, wod[3] if sunlit else wod[2])

    # Small red apothecary ward cross embroidered on center panel fabric (x=23..25)
    cy_mid = panel_top_y(24) + 9
    c.hline(23, 25, cy_mid, red[3])
    c.vline(24, cy_mid - 1, cy_mid + 1, red[3])
    c.px(24, cy_mid, red[4])

    # Gleaming brass double-hinges joining panels at x=16..17 and x=30..31
    for hx, hy_off in ((16, 3), (30, 6)):
        for dy in (5, 16):
            c.rect(hx, hy_off + dy, hx + 1, hy_off + dy + 1, yel[4])
            c.px(hx, hy_off + dy, yel[5])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w01-adm-med-cart (2x2 = 32x32, Class A)
# White medical trolley lined with ruby healing vials, rolled gauze bandages,
# and mortar.
# ---------------------------------------------------------------------------
def make_med_cart() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    red = R["red"]
    pnk = R["pink"]
    grn = R["green"]
    blu = R["blue"]
    ced = R["cedar"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 28, 28, 30, asp[0])

    # Rear caster wheels (offset higher for 3/4 depth: x=6..7 and x=23..24, y=25..27)
    for rx in (6, 23):
        c.rect(rx, 25, rx + 1, 27, stl[1])
        c.px(rx, 26, stl[3])

    # Curved stainless push handle on left side (x=2..4, y=8..13)
    c.rect(2, 8, 4, 13, stl[1])
    c.vline(2, 9, 12, stl[5])
    c.px(3, 8, whi[6])
    c.px(3, 12, stl[3])

    # --- Lower 3/4 White Shelf & Medical Supplies (x=5..26, y=19..26) ---
    c.rect(5, 19, 26, 26, cwh[0])
    c.rect(6, 20, 25, 23, cwh[3])  # 4px visible 3/4 lower tray plane
    c.hline(6, 25, 24, whi[5])     # front lower lip highlight
    c.hline(6, 25, 25, cwh[2])

    # Folded sterile linen towel stack on lower-left (x=7..14, y=18..22)
    c.rect(7, 18, 14, 22, cwh[1])
    c.rect(8, 18, 13, 20, whi[5])
    c.hline(8, 13, 19, cwh[3])
    c.hline(8, 13, 21, whi[6])

    # Two cobalt-blue apothecary salve jars on lower-right (x=16..23, y=18..22)
    for jx in (16, 20):
        c.rect(jx, 18, jx + 3, 22, blu[1])
        c.rect(jx + 1, 19, jx + 2, 21, blu[4])
        c.px(jx + 1, 19, blu[5])
        c.hline(jx + 1, jx + 2, 18, cre[5])  # parchment jar lid

    # Vertical white-enamel steel corner legs & front swivel casters (x=4..5, x=25..26)
    for lx, hi in ((4, whi[6]), (25, whi[5])):
        c.rect(lx, 7, lx + 1, 26, cwh[0])
        c.vline(lx, 8, 25, hi)
        c.vline(lx + 1, 8, 25, cwh[2])
        # Front swivel caster wheel (y=27..29)
        c.rect(lx, 27, lx + 1, 29, stl[1])
        c.px(lx, 27, stl[5])
        c.px(lx, 28, stl[3])

    # --- Upper 3/4 White Tray & Front Supply Drawer (x=4..26, y=6..17) ---
    c.rect(4, 6, 26, 17, cwh[0])
    # 7px deep 3/4 white-enamel upper tray top (y=7..13)
    c.rect(5, 7, 25, 13, whi[5])
    c.hline(5, 25, 6, stl[4])   # rear stainless guard rail
    c.hline(6, 24, 8, whi[6])
    c.hline(5, 25, 13, whi[6])  # crisp front tray rim highlight
    # Front white drawer apron (y=14..16) + under-drawer shadow
    c.rect(5, 14, 25, 16, cwh[4])
    c.hline(5, 25, 16, cwh[2])
    # Red medical cross badge on left of drawer + silver pull handle in center
    c.hline(7, 9, 15, red[4])
    c.vline(8, 14, 16, red[4])
    c.hline(14, 17, 15, stl[5])
    c.hline(6, 24, 17, cwh[0])

    # --- Props Arranged on Upper 3/4 Tray ---
    # 1) Left: 3 Glowing Ruby Healing Potion Vials (x=6..13, y=4..11)
    for vx, vy in ((6, 5), (9, 4), (11, 6)):
        c.rect(vx, vy + 1, vx + 2, vy + 5, red[0])
        c.px(vx + 1, vy, ced[4])          # cork stopper
        c.px(vx + 1, vy + 2, whi[6])      # glass shoulder glint
        c.px(vx + 1, vy + 3, red[4])      # glowing ruby potion
        c.px(vx + 1, vy + 4, pnk[4])
        c.px(vx + 2, vy + 4, red[3])

    # 2) Center: White Porcelain Herb Mortar & Pestle (x=14..19, y=6..12)
    c.rect(14, 8, 18, 12, cwh[1])
    c.rect(15, 9, 17, 11, whi[5])
    c.hline(14, 18, 8, whi[6])
    c.hline(15, 17, 9, grn[3])  # crushed green dittany healing paste inside mortar!
    c.px(16, 9, grn[4])
    c.px(18, 7, whi[6])         # tilted porcelain pestle handle
    c.px(19, 6, cwh[4])

    # 3) Right: Rolled Sterile Gauze Bandages (x=20..24, y=6..12)
    for bx, by in ((20, 6), (22, 7)):
        c.rect(bx, by, bx + 2, by + 4, cwh[1])
        c.rect(bx, by + 1, bx + 1, by + 4, whi[6])
        c.px(bx + 1, by, cre[4])     # spiral roll top center
        c.px(bx, by, whi[6])
        c.hline(bx, bx + 1, by + 3, red[3])  # sterile red wrapper band

    return c


# ---------------------------------------------------------------------------
# 7. wz-w01-adm-knight-arm (2x3 = 32x48, Class A)
# Polished steel full-plate medieval suit of armor holding a halberd on a
# stone plinth.
# ---------------------------------------------------------------------------
def make_knight_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    stn = R["stone"]
    con = R["concrete"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    wod = R["wood"]
    dkw = R["darkwood"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(7, 44, 28, 46, asp[0])

    # --- 1) Carved Grey Castle Stone Plinth (x=5..26, y=37..45 -> 5px 3/4 top + riser) ---
    c.rect(5, 37, 26, 45, stn[0])
    c.rect(6, 38, 25, 41, stn[5])     # 4px sunlit 3/4 stone platform top
    c.hline(6, 25, 38, con[4])
    c.hline(6, 25, 41, stn[6])        # crisp 1px front stone bevel
    c.rect(6, 42, 25, 44, con[2])     # 3px stone plinth front elevation
    c.hline(6, 25, 42, stn[3])
    for jx in (12, 19):
        c.vline(jx, 42, 44, stn[1])
        c.vline(jx + 1, 42, 44, stn[4])

    # --- 2) Full-Plate Polished Steel Suit of Armor (x=6..23, y=3..40) ---
    # Arming sword scabbard & gilded pommel hanging at left hip (x=6..9, y=22..34)
    for sy in range(24, 34):
        sx = 8 - (sy - 24) // 3
        c.px(sx, sy, dkw[1])
        c.px(sx + 1, sy, mpl[2])
    c.px(6, 33, yel[4])  # brass scabbard chape
    c.px(9, 22, yel[5])  # gilded sword pommel
    c.hline(8, 10, 23, yel[4])

    # Armored Legs: Cuisses, Winged Poleyns (Knees), Greaves & Sabatons (y=27..40)
    for lx0, is_l in ((10, True), (16, False)):
        c.rect(lx0, 27, lx0 + 3, 40, stl[0])
        # Thigh cuisse & shin greave cylindrical steel shading
        c.vline(lx0 + 1, 27, 38, stl[6] if is_l else stl[5])
        c.vline(lx0 + 2, 27, 38, stl[4] if is_l else stl[3])
        # Bright articulated knee-cop (poleyn) at y=31..32
        c.hline(lx0, lx0 + 3, 31, whi[6] if is_l else stl[6])
        c.hline(lx0 + 1, lx0 + 2, 32, stl[3])
        # Articulated steel sabaton foot planted on stone plinth (y=38..40)
        fx0 = lx0 - 1 if is_l else lx0
        c.rect(fx0, 38, fx0 + 4, 40, stl[1])
        c.hline(fx0 + 1, fx0 + 3, 39, stl[5] if is_l else stl[4])
        c.px(fx0 + 1, 38, whi[6] if is_l else stl[6])
        c.hline(fx0, fx0 + 4, 40, stn[2])  # contact shadow on plinth top

    # Articulated Steel Tassets & Crimson Heraldic Tabard Skirt (x=10..19, y=23..27)
    c.rect(10, 23, 19, 27, stl[0])
    # Center crimson velvet tabard tail with gold trim
    c.rect(13, 23, 16, 27, mpl[2])
    c.vline(14, 23, 26, red[3])
    c.hline(13, 16, 27, yel[4])
    # Left & Right layered steel hip tassets
    c.rect(10, 23, 12, 26, stl[5])
    c.hline(10, 12, 25, stl[2])
    c.rect(17, 23, 19, 26, stl[4])
    c.hline(17, 19, 25, stl[2])

    # Globose Sculpted Steel Cuirass / Breastplate (x=10..19, y=14..22)
    c.rect(10, 14, 19, 22, stl[0])
    c.rect(11, 14, 14, 21, stl[5])
    c.rect(15, 14, 18, 21, stl[3])
    # Specular central ridge & diagonal top-left gleam
    c.vline(14, 15, 20, whi[6])
    c.px(12, 15, whi[6])
    c.px(13, 16, whi[6])
    c.px(15, 16, ibu[5])
    # Gilded belt & brass rivets at waist (y=22)
    c.hline(11, 18, 22, yel[4])
    c.px(14, 22, yel[5])
    c.px(15, 22, org[3])

    # Layered Steel Pauldrons (Shoulders) & Gauntleted Arms (x=6..23, y=13..22)
    # Left shoulder pauldron & gauntlet (x=6..10, y=13..22)
    c.rect(6, 13, 10, 22, stl[0])
    c.rect(7, 14, 9, 17, stl[6])  # rounded 3/4 top dome of pauldron
    c.px(7, 14, whi[6])
    c.hline(7, 9, 16, stl[3])
    c.px(9, 15, yel[4])
    c.rect(7, 18, 9, 21, stl[4])  # vambrace & left gauntlet
    c.px(8, 21, stl[5])

    # Right shoulder pauldron & extended gauntlet gripping halberd (x=19..24, y=13..22)
    c.rect(19, 13, 23, 21, stl[0])
    c.rect(20, 14, 22, 17, stl[4])
    c.px(20, 14, stl[6])
    c.hline(20, 22, 16, stl[2])
    c.px(20, 15, yel[4])
    c.rect(20, 18, 22, 20, stl[3])

    # Flowing Crimson Plume & Domed Steel Armet Helmet (x=9..18, y=3..13)
    # Crimson feather plume arcing behind helm (x=9..14, y=3..7)
    for px_p, py_p, pc in [
        (13, 4, red[4]), (12, 3, red[4]), (11, 3, red[3]), (10, 4, red[4]),
        (9, 5, mpl[3]), (9, 6, mpl[2]), (10, 5, red[3]), (11, 4, red[5]),
    ]:
        c.px(px_p, py_p, pc)

    # Helmet dome (3/4 rounded steel crown + visor + gorget)
    c.rect(11, 5, 18, 13, stl[0])
    c.hline(12, 17, 5, stl[5])
    c.rect(12, 6, 17, 8, stl[5])
    c.px(12, 6, whi[6])
    c.px(13, 6, whi[6])
    c.px(17, 7, stl[3])
    # Pointed visor with dark eye-slit & brass brow stud
    c.hline(12, 17, 9, stl[0])   # dark horizontal visor slit
    c.px(11, 9, yel[4])
    c.rect(12, 10, 17, 11, stl[4])
    c.px(14, 10, whi[6])
    c.px(16, 11, stl[1])         # breathing vent dot
    c.hline(12, 17, 12, stl[3])  # chin bevor
    c.hline(11, 18, 13, yel[4])  # gilded gorget collar rim

    # --- 3) Tall Steel Halberd Held Upright (x=21..29, y=1..40) ---
    # Polished ash pole shaft (x=23..24, y=11..40)
    c.vline(23, 11, 40, wod[4])
    c.vline(24, 11, 40, dkw[2])
    # Right steel gauntlet fingers wrapped over shaft at y=20..21
    c.rect(22, 20, 24, 21, stl[5])
    c.px(23, 20, whi[6])

    # Gleaming Steel Halberd Head (y=1..12): Spear tip + Crescent Axe Blade + Rear Spike
    # Vertical spear tip (x=23..24, y=1..6)
    c.vline(23, 1, 10, whi[6])
    c.vline(24, 2, 10, stl[4])
    c.px(23, 8, yel[4])  # brass socket collar
    c.px(24, 8, org[3])
    # Rear beak spike (x=21..22, y=7..8)
    c.px(22, 7, stl[5])
    c.px(21, 8, stl[4])
    # Broad curved crescent battle-axe blade (x=25..29, y=4..11)
    blade_rows = [
        (4, 26, 28),
        (5, 25, 29),
        (6, 25, 28),
        (7, 25, 28),
        (8, 25, 28),
        (9, 25, 28),
        (10, 25, 29),
        (11, 26, 28),
    ]
    for by, bx0, bx1 in blade_rows:
        c.hline(bx0, bx1, by, stl[4])
        c.px(bx0, by, stl[2])
        c.px(bx1, by, whi[6])  # razor-bright outer crescent bevel
        if bx1 - 1 >= bx0:
            c.px(bx1 - 1, by, stl[6])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w01-adm-gargoyle (2x3 = 32x48, Class A)
# Crouching winged granite gargoyle statue guarding a carved stone spiral pedestal.
# ---------------------------------------------------------------------------
def make_gargoyle() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    pav = R["pavement"]
    con = R["concrete"]
    mos = R["moss"]
    str_r = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(6, 44, 29, 46, asp[0])

    # --- 1) Carved Stone Spiral Pedestal (x=4..27, y=26..45) ---
    # Stepped octagonal granite base plinth (x=4..27, y=41..45)
    c.rect(4, 41, 27, 45, pav[0])
    c.rect(5, 41, 26, 42, stn[5])  # 2px 3/4 plinth top ledge
    c.hline(5, 26, 42, stn[6])
    c.rect(5, 43, 26, 44, pav[2])
    c.px(6, 44, mos[2])
    c.px(7, 43, mos[3])
    c.px(24, 44, mos[2])

    # Cylindrical carved spiral stone drum (x=7..24, y=31..40)
    c.rect(7, 31, 24, 40, pav[0])
    for x in range(8, 24):
        col = pav[5] if x < 12 else (pav[4] if x < 17 else (pav[3] if x < 21 else pav[2]))
        c.vline(x, 32, 40, col)
    # Helical spiral staircase relief bands winding diagonally down-right across drum!
    for base_y in (30, 34, 38):
        for dx in range(16):
            sy = base_y + (dx // 3)
            if 32 <= sy <= 40:
                c.px(8 + dx, sy, pav[1])
            if 32 <= sy + 1 <= 40:
                c.px(8 + dx, sy + 1, stn[5] if dx < 10 else pav[4])

    # 5px 3/4 Stone Capital Cornice Platform (x=5..26, y=26..31)
    c.rect(5, 26, 26, 31, pav[0])
    c.rect(6, 27, 25, 29, stn[5])
    c.hline(6, 25, 27, con[4])
    c.hline(6, 25, 30, stn[6])  # crisp 1px front cornice edge
    c.hline(6, 25, 31, pav[1])  # cornice dentil overhang shadow

    # --- 2) Crouching Winged Granite Gargoyle Guardian (x=2..29, y=3..29) ---
    # Twin Swept-Up Carved Bat/Dragon Stone Wings (Left x=2..11, Right x=20..29, y=3..22)
    for side in (-1, 1):
        # side=-1 is sunlit left wing; side=+1 is shaded right wing
        for wy in range(3, 22):
            if wy <= 6:
                outer = 4 - (wy - 3) // 2
                inner = 9 + (wy - 3) // 2
            elif wy <= 15:
                outer = 2
                inner = 11
            else:
                outer = 3 + (wy - 15) // 2
                inner = 10
            for wx_rel in range(outer, inner + 1):
                wx = (wx_rel if side == -1 else 31 - wx_rel)
                is_border = wx_rel in (outer, inner) or wy == 3 or (wy >= 19 and wx_rel % 3 == 0)
                if is_border:
                    c.px(wx, wy, pav[0])
                else:
                    if side == -1:
                        tone = stn[5] if wy < 8 or wx_rel == outer + 1 else pav[3]
                    else:
                        tone = pav[4] if wy < 7 else pav[2]
                    c.px(wx, wy, tone)
        # Carved diagonal wing-finger ribs + top thumb claw
        claw_x = 5 if side == -1 else 26
        c.px(claw_x, 2, stn[6] if side == -1 else pav[5])
        c.px(claw_x, 3, stn[5])
        for rib_i in range(3):
            for step in range(8):
                rx_rel = 5 + (step * (rib_i + 1)) // 4
                ry = 6 + step + rib_i * 2
                wx = rx_rel if side == -1 else 31 - rx_rel
                if 4 <= ry <= 19:
                    c.px(wx, ry, stn[5] if side == -1 else pav[4])
                    c.px(wx, ry + 1, pav[1])

    # Hunched Muscular Stone Torso, Haunches & Coiled Tail (x=9..24, y=9..28)
    c.ellipse(15.5, 18.0, 6.4, 7.8, pav[0])
    c.ellipse(15.5, 17.8, 5.4, 6.8, pav[3])
    c.ellipse(14.5, 15.0, 4.2, 4.5, stn[4])  # sunlit 3/4 hunched stone back & shoulders
    c.px(13, 11, mos[3])  # ancient moss speck on stone shoulder
    c.px(14, 11, mos[2])

    # Crouched hind haunches & coiled stone tail on right (x=22..25, y=23..27)
    c.rect(9, 19, 11, 26, pav[4])
    c.vline(9, 20, 25, pav[0])
    c.rect(20, 19, 22, 26, pav[2])
    c.rect(22, 24, 25, 27, pav[0])
    c.hline(22, 24, 25, pav[4])
    c.px(24, 26, stn[5])

    # Heavy Taloned Forepaws Gripping Over Front Lip of Pedestal (y=25..29)
    for px0, hi in ((11, stn[6]), (17, stn[5])):
        c.rect(px0, 25, px0 + 3, 29, pav[0])
        c.rect(px0 + 1, 25, px0 + 2, 27, pav[4])
        c.px(px0 + 1, 28, hi)
        c.px(px0 + 2, 28, stn[4])
        c.px(px0 + 1, 29, pav[1])  # claw tip overhanging cornice!

    # Swept-Back Stone Horns & Snarling Fanged Gargoyle Head (x=10..21, y=6..17)
    # Curved granite horns
    for hx, hy, hc in [
        (12, 8, stn[5]), (11, 7, stn[6]), (10, 6, stn[5]),
        (19, 8, pav[4]), (20, 7, stn[5]), (21, 6, pav[3]),
    ]:
        c.px(hx, hy, hc)
        c.px(hx, hy + 1, pav[1])

    # Sculpted gothic gargoyle skull & snarling snout (x=12..19, y=9..17)
    c.rect(12, 9, 19, 17, pav[0])
    c.rect(13, 10, 18, 15, pav[4])
    c.hline(13, 17, 10, stn[5])  # sunlit stone forehead
    c.hline(12, 19, 12, stn[5])  # heavy overhanging stone brow ridge
    # Recessed eyes with faint ancient amber/stone glint
    c.px(13, 13, pav[0])
    c.px(14, 13, str_r[4])
    c.px(17, 13, str_r[3])
    c.px(18, 13, pav[0])
    # Flared stone snout & fanged maw
    c.rect(14, 14, 17, 15, stn[5])
    c.hline(13, 18, 16, pav[0])  # dark open mouth cavity
    c.px(13, 16, stn[6])         # left stone fang
    c.px(18, 16, stn[5])         # right stone fang

    return c


# ---------------------------------------------------------------------------
# 9. wz-w01-adm-portrait (2x2 = 32x32, Class A, hang=true)
# Ornate gilded baroque wall painting frame depicting a bearded wizard in robes.
# ---------------------------------------------------------------------------
def make_portrait() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    yel = R["yellow"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]
    nav = R["navy"]
    ink = R["ink"]
    kin = R["kinari"]
    whi = R["white"]
    cwh = R["coolwhite"]
    str_r = R["straw"]
    ced = R["cedar"]
    tel = R["teal"]

    # Subtle tight wall-mount contact shadow (hang=true -> clean wall silhouette, no floor shadow)
    c.hline(6, 28, 29, ink[0])
    c.vline(28, 5, 29, ink[0])

    # --- 1) Ornate Baroque Gilded Frame (x=3..27, y=1..28) ---
    # Main rectangular frame backing (x=4..27, y=3..28)
    c.rect(4, 3, 27, 28, yel[0])
    # 3/4 Top gilded frame thickness bevel (y=3..4)
    c.hline(5, 26, 3, yel[5])
    c.hline(5, 26, 4, yel[4])

    # Sculpted double-molded golden border (x=5..26, y=4..27)
    c.rect(5, 5, 26, 27, yel[3])
    c.vline(5, 5, 27, yel[5])   # sunlit left frame molding
    c.vline(26, 5, 27, org[3])  # shaded right frame molding
    c.hline(5, 26, 27, org[2])
    c.frame(6, 5, 25, 26, org[2])
    c.frame(7, 6, 24, 25, yel[4])

    # Non-rectangular Baroque Acanthus Corner Flourishes jutting out 1px at all 4 corners!
    corners = [(3, 2, True), (25, 2, False), (3, 26, True), (25, 26, False)]
    for cx0, cy0, is_l in corners:
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, yel[0])
        c.px(cx0 + (1 if is_l else 1), cy0, yel[5])
        c.px(cx0 + (0 if is_l else 2), cy0 + 1, yel[4])
        c.px(cx0 + 1, cy0 + 1, org[3])
        c.px(cx0 + (2 if is_l else 0), cy0 + 2, yel[4])

    # Royal Baroque Top Crest Cartouche with Cabochon Ruby (x=12..19, y=1..4)
    c.rect(12, 1, 19, 4, yel[0])
    c.hline(13, 18, 1, yel[5])
    c.rect(13, 2, 18, 3, yel[4])
    c.rect(15, 2, 16, 3, red[4])  # gleaming ruby jewel in crest
    c.px(15, 2, red[5])

    # Bottom Gilded Brass Nameplate Plaque (x=12..19, y=26..27)
    c.rect(12, 26, 19, 27, yel[5])
    c.hline(13, 18, 27, org[3])

    # --- 2) Enchanted Oil Canvas: Moving Bearded Wizard in Robes (x=8..23, y=7..24) ---
    # Moody candlelit castle oil-painting background
    c.rect(8, 7, 23, 24, nav[1])
    c.rect(10, 9, 21, 22, nav[2])
    # Warm golden oil-paint aura behind wizard
    c.ellipse(15.5, 15.0, 5.0, 5.5, str_r[1])

    # Deep recessed inner frame rabbet shadow along top (y=7) & left (x=8)
    c.hline(8, 23, 7, ink[0])
    c.vline(8, 7, 24, ink[0])

    # Wizard's Plush Crimson & Gold Velvet Robes (x=10..21, y=17..24)
    c.rect(11, 18, 20, 24, mpl[1])
    c.rect(12, 17, 19, 24, mpl[3])
    c.vline(12, 18, 24, red[3])  # sunlit left shoulder robe fold
    # Golden ceremonial stole trim
    c.vline(13, 18, 24, yel[4])
    c.vline(18, 18, 24, yel[3])

    #Kindly Animated Wizard Face & Flowing Silver-White Beard (x=13..18, y=12..22)
    c.rect(13, 12, 17, 15, kin[4])
    c.px(13, 13, kin[5])
    # Twinkling eyes & bushy white eyebrows
    c.px(14, 12, whi[6])
    c.px(16, 12, whi[6])
    c.px(14, 13, ink[0])
    c.px(16, 13, ink[0])
    c.px(15, 14, kin[3])
    # Long flowing silver-white wizard beard tapering to y=22
    c.rect(13, 15, 17, 19, whi[5])
    c.vline(14, 15, 20, whi[6])
    c.vline(15, 15, 21, whi[6])
    c.vline(16, 16, 20, cwh[4])
    c.px(15, 22, cwh[4])

    # Pointed Midnight-Blue Wizard Hat with Gold Band (x=11..19, y=8..12)
    c.hline(11, 19, 11, nav[3])  # wide wizard hat brim
    c.hline(12, 18, 10, yel[4])  # golden hatband
    c.hline(13, 17, 9, nav[4])
    c.hline(14, 17, 8, nav[3])
    c.px(17, 8, nav[4])          # tilted hat tip

    # Raised Hand Waving / Casting a Tiny Sparking Wand (x=19..22, y=11..18)
    c.rect(19, 16, 20, 17, kin[4])  # raised hand
    c.px(20, 15, ced[4])            # oak wand
    c.px(21, 14, ced[5])
    c.px(21, 12, yel[5])            # magical wand spark!
    c.px(22, 13, tel[5])
    c.px(20, 13, tel[4])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w01-adm-mirror (2x3 = 32x48, Class A)
# Towering ornate gold-framed standing mirror with shimmering pale cyan
# arcane reflection.
# ---------------------------------------------------------------------------
def make_mirror() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    yel = R["yellow"]
    org = R["orange"]
    cha = R["cha"]
    cre = R["cream"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 44, 29, 46, asp[0])

    # --- 1) 3/4 Free-Standing Pedestal Base & Sculpted Lion-Claw Feet (x=3..28, y=39..45) ---
    c.rect(4, 39, 27, 44, cha[0])
    # 3px visible 3/4 mahogany-and-gold base platform top (y=39..41)
    c.rect(5, 39, 26, 41, cha[3])
    c.hline(5, 26, 40, yel[4])
    c.hline(5, 26, 41, yel[5])  # crisp gilded front plinth edge
    c.hline(5, 26, 42, org[2])
    # Heavy projecting golden lion-claw bracket feet at left (x=3..8) & right (x=23..28)
    for fx0, is_l in ((3, True), (23, False)):
        c.rect(fx0, 41, fx0 + 5, 45, yel[0])
        c.rect(fx0 + 1, 41, fx0 + 4, 43, yel[4] if is_l else yel[3])
        c.px(fx0 + 1, 41, yel[5])
        c.px(fx0 + 1, 44, yel[5])  # golden claw toe 1
        c.px(fx0 + 3, 44, org[3])  # golden claw toe 2

    # --- 2) Towering Gothic-Baroque Gilded Arch Pediment & Fluted Side Columns (y=2..40) ---
    # Twin Fluted Golden Side Columns (x=5..8 and x=23..26, y=10..40)
    for cx0, is_l in ((5, True), (23, False)):
        c.rect(cx0, 10, cx0 + 3, 40, yel[0])
        c.vline(cx0 + 1, 11, 39, yel[5] if is_l else yel[4])
        c.vline(cx0 + 2, 11, 39, yel[3] if is_l else org[3])
        # Carved golden column rings
        for ry in (12, 20, 29, 38):
            c.hline(cx0, cx0 + 3, ry, yel[4])
            c.px(cx0 + 1, ry, cre[6] if is_l else yel[5])
        # flanking mini gothic spire finial at column top (y=6..9)
        sx = cx0 + 1 if is_l else cx0 + 2
        c.vline(sx, 6, 9, yel[5] if is_l else yel[4])
        c.px(sx, 5, cre[6] if is_l else yel[5])

    # Stepped Gothic-Baroque Arched Gilded Crown Pediment (x=6..25, y=2..11)
    arch_spans = [
        (3, 13, 18),
        (4, 11, 20),
        (5, 9, 22),
        (6, 8, 23),
        (7, 7, 24),
        (8, 7, 24),
    ]
    for ay, ax0, ax1 in arch_spans:
        c.hline(ax0 - 1, ax1 + 1, ay, yel[0])
        c.hline(ax0, ax1, ay, yel[4])
    # 3/4 Top gilded cornice thickness highlight along upper arch steps
    c.hline(13, 18, 2, yel[0])
    c.hline(13, 18, 3, cre[6])
    c.hline(11, 12, 4, yel[5])
    c.hline(19, 20, 4, yel[5])
    c.hline(9, 10, 5, yel[5])
    c.hline(21, 22, 5, yel[4])
    # Central arcane cyan crown jewel set in crest (x=15..16, y=5..6)
    c.rect(14, 4, 17, 7, org[2])
    c.rect(15, 5, 16, 6, tel[4])
    c.px(15, 5, whi[6])
    c.px(16, 6, tel[5])

    # Carved Golden Runic Inscription Frieze Band across Arch Base (x=7..24, y=9..11)
    c.rect(7, 9, 24, 11, org[2])
    c.hline(8, 23, 9, yel[4])
    for rx in range(9, 23, 2):
        c.px(rx, 10, yel[5])
        c.px(rx + 1, 10, yel[1])  # etched arcane inscription ticks
    c.hline(8, 23, 11, yel[0])

    # --- 3) Shimmering Pale Cyan Arcane Mirror Glass (x=9..22, y=12..39) ---
    # Outer Twilight Glass Margin & Inner Recessed Bevel
    c.rect(9, 12, 22, 39, gls[2])
    c.hline(9, 22, 12, gls[0])   # recessed top frame shadow
    c.vline(9, 12, 39, gls[0])   # recessed left frame shadow
    c.hline(9, 22, 39, yel[5])   # sunlit lower gilt sight-edge
    c.vline(22, 13, 39, yel[4])  # sunlit inner-right gilt sight-edge

    # Luminous Pale-Cyan Enchanted Mirror Core (x=10..21, y=13..38)
    c.rect(10, 13, 21, 38, gls[4])
    c.rect(11, 15, 20, 36, gls[5])
    c.rect(12, 17, 19, 33, tel[5])
    # Ethereal mysterious arcane silhouette misting softly in lower reflection (x=13..18, y=24..37)
    c.ellipse(15.5, 26.0, 1.8, 1.8, gls[4])
    c.rect(14, 28, 17, 36, gls[4])
    c.vline(15, 29, 35, tel[3])
    c.vline(16, 29, 35, gls[3])

    # Diagonal Crystalline Specular Reflection Streaks & Arcane Starlight Motes
    for sx, sy, sc in [
        # Upper-left main diagonal gleam
        (11, 18, gls[6]), (12, 17, whi[6]), (13, 16, whi[6]), (14, 15, whi[6]), (15, 14, gls[6]),
        (11, 22, gls[6]), (12, 21, whi[6]), (13, 20, gls[6]), (14, 19, whi[6]), (15, 18, whi[6]),
        (16, 17, gls[6]), (17, 16, whi[6]), (18, 15, gls[6]),
        # Lower diagonal secondary shimmer
        (14, 32, gls[6]), (15, 31, whi[6]), (16, 30, whi[6]), (17, 29, gls[6]), (18, 28, whi[6]),
        # Floating arcane starlight motes
        (19, 20, whi[6]), (12, 27, whi[6]), (19, 34, gls[6]), (11, 35, tel[4]),
    ]:
        c.px(sx, sy, sc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w01-adm-hm-desk", 4, 2, "Class A", make_hm_desk),
    ("wz-w01-adm-phoenix-pr", 2, 3, "Class A", make_phoenix_perch),
    ("wz-w01-adm-hat-stool", 2, 2, "Class A", make_hat_stool),
    ("wz-w01-adm-hosp-bed", 2, 3, "Class A", make_hosp_bed),
    ("wz-w01-adm-hosp-scr", 3, 2, "Class A", make_hosp_scr),
    ("wz-w01-adm-med-cart", 2, 2, "Class A", make_med_cart),
    ("wz-w01-adm-knight-arm", 2, 3, "Class A", make_knight_arm),
    ("wz-w01-adm-gargoyle", 2, 3, "Class A", make_gargoyle),
    ("wz-w01-adm-portrait", 2, 2, "Class A (hang)", make_portrait),
    ("wz-w01-adm-mirror", 2, 3, "Class A", make_mirror),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> int:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"
    return int(len(opaque))


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W01 Wizarding Academy - Batch w01_b08 Headmaster, Infirmary, Armor & Portrait (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        opaque_cnt = verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}, opaque={opaque_cnt}, pv=0, av=0, black=0)")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} ({PREVIEW_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
