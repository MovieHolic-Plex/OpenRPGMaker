#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH01 batch ph01_b09.

Slug: ph01_tribal_village_craft / Batch: ph01_b09
Title: 부족 방책·망루 소품·봉화대·뼈 문장 경계석 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "ph01_b09"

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
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to prehistoric.json RGBA tuples."""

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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: RGBA,
        steps: int = 96,
    ) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if self.buf[y, x, 3] == 0:
                    dx = (x - cx) / max(rx, 0.1)
                    dy = (y - cy) / max(ry, 0.1)
                    if dx * dx + dy * dy <= 1.0:
                        self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w01-def-spk (3x2 = 48x32, Class B)
# Angled row of fire-hardened sharpened stakes lashed to a heavy horizontal cross-log.
# ---------------------------------------------------------------------------
def make_def_spk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    kur = R["kuro"]
    stn = R["stone"]
    red = R["red"]
    asp = R["asphalt"]

    # Ground shadow
    c.shadow_ellipse(24.0, 26.5, 21.5, 4.0, asp[0])

    # Back diagonal brace props anchoring the cheval-de-frise (y=15..26)
    for bx in (10, 24, 38):
        c.line(bx, 16, bx + 3, 25, dw[0])
        c.line(bx - 1, 16, bx + 2, 25, wod[3])

    # Heavy Horizontal Cross-Log Anchor Beam (x=3..44, y=18..25)
    c.chamfer_rect(3, 18, 44, 25, 2, dw[0])
    c.hline(5, 42, 19, ced[4])   # 3/4 sunlit top crown of log
    c.hline(4, 43, 20, ced[3])
    c.hline(4, 43, 21, wod[4])
    c.hline(4, 43, 22, wod[3])
    c.hline(4, 43, 23, wod[2])
    c.hline(5, 42, 24, dw[2])
    # Circular end-grain cut face on right end of cross-log (cx=43, cy=21.5)
    c.ellipse(43.0, 21.5, 2.2, 3.2, dw[0])
    c.ellipse(43.0, 21.5, 1.4, 2.3, ced[5])
    c.px(43, 21, wod[3])

    # Row of 6 Angled Fire-Hardened Sharpened Stakes thrusting up-forward (y=4..28)
    stake_xs = [7, 13, 20, 27, 34, 40]
    for idx_s, sx in enumerate(stake_xs):
        top_y = 4 if idx_s % 2 == 0 else 5
        # Angled stake from base (sx+2, 28) up-left to fire-hardened tip (sx-2, top_y)
        pts_out = [(sx + 4, 28), (sx, 28), (sx - 3, top_y + 4), (sx - 2, top_y), (sx + 1, top_y + 4)]
        c.polygon(pts_out, dw[0])
        # Peeled cedar lower shaft
        pts_wood = [(sx + 3, 27), (sx + 1, 27), (sx - 2, top_y + 7), (sx, top_y + 7)]
        c.polygon(pts_wood, ced[4])
        c.line(sx + 1, 27, sx - 2, top_y + 7, ced[5])
        # Red-ochre tribal warning band below charred tip
        c.hline(sx - 2, sx, top_y + 8, red[3])
        c.hline(sx - 2, sx, top_y + 9, red[4])
        # Fire-hardened charred dark point at top!
        pts_char = [(sx - 2, top_y + 6), (sx - 2, top_y + 1), (sx, top_y + 5)]
        c.polygon(pts_char, kur[1])
        c.px(sx - 2, top_y + 2, wod[2])

        # Thick Braided Vine X-Lashing binding stake to horizontal cross-log (y=18..23)
        c.rect(sx - 1, 19, sx + 2, 23, strw[3])
        c.line(sx - 1, 19, sx + 2, 22, strw[5])
        c.line(sx + 2, 19, sx - 1, 22, strw[4])

    # Heavy river stones chocking the base beam
    for rx_s, ry_s in ((5, 26), (17, 27), (31, 27), (43, 26)):
        c.ellipse(rx_s, ry_s, 2.6, 1.6, kur[0])
        c.ellipse(rx_s, ry_s - 0.3, 1.8, 1.0, stn[3])
        c.px(rx_s - 1, ry_s - 1, stn[5])

    return c


# ---------------------------------------------------------------------------
# 2. ph-w01-def-bcn (3x3 = 48x48, Class A)
# Stacked basalt beacon tower topped with resinous branches and leaping orange flames.
# ---------------------------------------------------------------------------
def make_def_bcn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]
    crm = R["cream"]

    # Ground shadow
    c.shadow_ellipse(24.5, 43.0, 19.0, 4.0, asp[0])

    # Broad Battered Dry-Stone Basalt Beacon Tower Base & Shaft (x=7..40, y=19..44)
    # Flared boulder plinth (x=7..40, y=35..44)
    c.chamfer_rect(7, 35, 40, 44, 4, kur[0])
    c.chamfer_rect(8, 36, 39, 43, 3, asp[2])
    # Main tapered stone masonry drum (x=10..37, y=20..38)
    tower_pts = [(12, 20), (35, 20), (38, 38), (9, 38)]
    c.polygon(tower_pts, kur[0])
    tower_in = [(13, 21), (34, 21), (37, 37), (10, 37)]
    c.polygon(tower_in, asp[3])

    # Individual dry-stacked basalt boulder courses with top-left light & dark mortar seams
    courses = [
        (23, [12, 19, 27, 34]),
        (27, [11, 17, 24, 31, 35]),
        (31, [10, 18, 26, 33, 36]),
        (35, [9, 16, 23, 30, 37]),
        (39, [8, 15, 24, 32, 39]),
    ]
    for cy_line, joints in courses:
        c.hline(joints[0], joints[-1], cy_line, kur[0])
        for j in range(len(joints) - 1):
            xa, xb = joints[j] + 1, joints[j + 1] - 1
            if xa <= xb:
                tone = stn[3] if xa < 22 else (asp[3] if xa < 29 else asp[2])
                c.rect(xa, cy_line + 1, xb, cy_line + 3, tone)
                if xa < 24:
                    c.hline(xa, min(xb, xa + 3), cy_line + 1, stn[4])
            c.vline(joints[j], cy_line, cy_line + 3, kur[0])

    # Painted Red-Ochre & Chalk Clan Sun-Eye Beacon Glyph on front masonry (cx=23.5, cy=30.5)
    c.ellipse_ring(23.5, 30.5, 4.5, 3.0, red[4], steps=32)
    c.ellipse(23.5, 30.5, 2.2, 1.5, crm[5])
    c.px(23, 30, red[3])

    # Wide 3/4 Elliptical Basalt Fire-Cradle Rim Crown (cx=23.5, cy=20.0, rx=13.5, ry=4.8)
    c.ellipse(23.5, 20.0, 13.5, 4.8, kur[0])
    c.ellipse(23.5, 20.0, 12.4, 3.9, stn[3])
    c.hline(14, 33, 23, stn[5])  # sunlit front stone collar lip
    c.ellipse(23.5, 19.6, 10.2, 2.8, kur[1])  # glowing firebowl interior

    # Stacked Crossed Resinous Pine Branches & Charred Logs on Beacon Crown (y=15..21)
    c.line(13, 20, 33, 16, dw[0])
    c.line(13, 19, 33, 15, wod[4])
    c.line(15, 16, 34, 20, dw[0])
    c.line(15, 15, 34, 19, ced[4])
    c.line(18, 21, 29, 14, wod[2])

    # --- Roaring Multi-Tongued Signal Beacon Flames (drawn LAST, y=2..19) ---
    # Glowing ember bed
    c.ellipse(23.5, 18.8, 8.0, 2.0, red[3])
    c.ellipse(23.5, 18.8, 5.5, 1.3, org[5])
    # Outer crimson-red flame silhouette
    flame_red = [
        (15, 18), (14, 13), (17, 8), (19, 11),
        (21, 5), (24, 2), (26, 7), (29, 5),
        (32, 10), (33, 15), (31, 18),
    ]
    c.polygon(flame_red, red[3])
    # Mid orange flame tongues
    flame_org = [
        (17, 18), (16, 13), (18, 10), (21, 13),
        (22, 7), (24, 4), (26, 9), (28, 7),
        (30, 12), (29, 18),
    ]
    c.polygon(flame_org, org[4])
    # Bright golden-amber inner flame
    flame_gold = [(19, 18), (19, 13), (23, 7), (25, 10), (27, 12), (27, 18)]
    c.polygon(flame_gold, org[5])
    # White-hot & pale-yellow signal beacon core + sparks
    c.polygon([(21, 18), (22, 11), (24, 9), (25, 14), (25, 18)], yel[5])
    c.vline(23, 13, 17, whi[6])
    c.px(24, 15, whi[6])
    c.px(16, 5, org[5])
    c.px(28, 3, yel[5])
    c.px(32, 7, red[4])

    return c


# ---------------------------------------------------------------------------
# 3. ph-w01-def-twn (3x4 = 48x64, Class A)
# Elevated lashed-timber lookout platform with rung ladder and rawhide wind screen.
# ---------------------------------------------------------------------------
def make_def_twn() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    strw = R["straw"]
    red = R["red"]
    crm = R["cream"]
    stn = R["stone"]
    asp = R["asphalt"]

    # Ground contact shadows under 4 tower legs & ladder foot
    c.shadow_ellipse(24.0, 58.0, 19.5, 4.5, asp[0])
    c.shadow_ellipse(13.0, 51.0, 4.0, 1.8, asp[0])
    c.shadow_ellipse(35.0, 51.0, 4.0, 1.8, asp[0])

    # Back 2 Tall Support Log Columns (x=11..14, x=33..36, y=7..51)
    for bx in (11, 33):
        c.rect(bx, 7, bx + 3, 51, dw[0])
        c.vline(bx + 1, 8, 50, wod[3])
        c.vline(bx + 2, 8, 50, wod[2])

    # Back X-brace poles between rear legs (y=29..48)
    c.line(14, 30, 33, 47, dw[1])
    c.line(33, 30, 14, 47, dw[1])

    # --- Back Stretched Rawhide Wind-Screen Parapet above Deck (x=11..36, y=8..19) ---
    c.rect(10, 8, 37, 10, dw[0])
    c.hline(11, 36, 9, ced[4])  # back upper guardrail pole
    c.rect(12, 11, 35, 19, dw[0])
    c.rect(13, 12, 34, 18, flw[4])
    # Painted red-ochre tribal zigzag war-band across rawhide wind screen!
    for zx in range(14, 34):
        zy = 14 + abs((zx % 4) - 2)
        c.px(zx, zy, red[3])
        c.px(zx, zy + 1, red[4])

    # Side 3/4 Rawhide Wind-Screens connecting back posts to front posts (left x=7..12, right x=35..40)
    c.polygon([(7, 13), (12, 8), (12, 19), (7, 25)], dw[0])
    c.polygon([(8, 14), (11, 10), (11, 18), (8, 23)], flw[5])
    c.polygon([(35, 8), (40, 13), (40, 25), (35, 19)], dw[0])
    c.polygon([(36, 10), (39, 14), (39, 23), (36, 18)], flw[3])

    # --- Elevated 3/4 Lashed-Log Lookout Platform Deck (x=6..41, y=18..29) ---
    c.chamfer_rect(6, 18, 41, 29, 2, dw[0])
    # 9px deep visible 3/4 log deck plane (y=19..27)
    for lx in range(8, 39, 4):
        c.rect(lx, 19, lx + 2, 26, ced[4] if (lx // 4) % 2 == 0 else ced[3])
        c.vline(lx + 3, 19, 26, dw[1])
        # Cut circular log-end row along front platform rim (y=27..28)
        c.rect(lx, 27, lx + 2, 28, ced[5])
        c.px(lx + 1, 28, wod[3])
    # Front horizontal support ledger beam & vine bindings (y=29..31)
    c.rect(6, 29, 41, 31, dw[0])
    c.hline(7, 40, 30, wod[4])

    # Sentry Props on Platform: Upright Flint Spear & Ivory Horn resting on left rail
    c.vline(16, 3, 23, dw[0])
    c.vline(17, 5, 23, ced[4])
    c.polygon([(16, 5), (17, 1), (18, 5)], stn[4])
    c.px(17, 2, crm[6])

    # Front X-Bracing & Lower Stretcher Poles between front tower columns (x=7..40, y=31..58)
    c.line(9, 32, 38, 54, dw[0])
    c.line(9, 31, 38, 53, wod[4])
    c.line(38, 32, 9, 54, dw[0])
    c.line(38, 31, 9, 53, wod[3])

    # Front 2 Heavy Vertical Corner Log Columns (x=6..9, x=38..41, y=13..59)
    for fx in (6, 38):
        c.rect(fx, 13, fx + 3, 59, dw[0])
        c.vline(fx + 1, 14, 58, ced[4])
        c.vline(fx + 2, 14, 58, wod[4])
        # 3/4 cut top cap of front post
        c.hline(fx + 1, fx + 2, 13, ced[6])
        # Braided vine lashings at deck level
        c.rect(fx, 27, fx + 3, 30, strw[4])
        c.px(fx + 1, 28, strw[5])
        # Stone base chocks
        c.ellipse(fx + 1.5, 58.5, 3.2, 1.6, R["kuro"][0])
        c.ellipse(fx + 1.5, 58.3, 2.3, 1.0, stn[3])

    # Front Left Parapet Half-Rail (x=9..23, y=15..18) leaving ladder opening at x=24..37!
    c.rect(9, 15, 23, 17, dw[0])
    c.hline(10, 22, 16, ced[5])
    # Stretched hide apron on front-left rail (x=10..22, y=18..25)
    c.rect(10, 17, 22, 25, dw[0])
    c.rect(11, 18, 21, 24, flw[4])
    c.hline(12, 20, 21, red[4])

    # --- Lashed Rung Log Ladder Descending from Platform Gap (x=25..35, y=23..61) ---
    # Left & right slanted ladder stringers
    c.line(25, 23, 23, 61, dw[0])
    c.line(26, 23, 24, 61, ced[5])
    c.line(34, 23, 32, 61, dw[0])
    c.line(35, 23, 33, 61, ced[4])
    # 7 lashed horizontal wooden rungs
    for ry in range(27, 59, 5):
        shift = (ry - 23) // 18
        lx0 = 25 - shift
        lx1 = 34 - shift
        c.hline(lx0, lx1, ry, dw[0])
        c.hline(lx0, lx1, ry + 1, ced[5])
        c.px(lx0, ry + 1, strw[4])
        c.px(lx1, ry + 1, strw[4])

    return c


# ---------------------------------------------------------------------------
# 4. ph-w01-def-hrn (2x2 = 32x32, Class B)
# Notched wooden cradle supporting a massive hollowed ivory signal horn.
# ---------------------------------------------------------------------------
def make_def_hrn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    crm = R["cream"]
    red = R["red"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(16.5, 27.0, 13.0, 3.8, asp[0])

    # Sturdy 3/4 Timber Trestle Base Slab (x=5..26, y=22..28)
    c.chamfer_rect(5, 22, 26, 28, 2, dw[0])
    c.chamfer_rect(6, 23, 25, 25, 1, ced[3])  # 3px 3/4 top deck
    c.hline(6, 25, 25, ced[5])                # sunlit front lip
    c.hline(6, 25, 26, wod[3])
    c.hline(6, 25, 27, dw[2])

    # Twin Notched Y-Cradle Wooden Uprights (x=9..12, x=20..23, y=14..24)
    for ux in (9, 20):
        c.rect(ux, 15, ux + 3, 24, dw[0])
        c.vline(ux + 1, 16, 23, ced[4])
        c.vline(ux + 2, 16, 23, wod[3])

    # --- Massive Curved Mammoth-Ivory War Signal Horn (x=2..29, y=5..20) ---
    # Sweeping curve from wide bell on top-left (6,10) down belly (16,17) up to mouthpiece on right (28,10)
    pts_horn: list[tuple[float, float, float]] = []
    for i in range(28):
        t = i / 27.0
        hx = 6.5 + 22.0 * t
        hy = 10.5 + 6.8 * math.sin(t * math.pi)
        rad = 4.2 * (1.0 - 0.72 * t) + 0.8
        pts_horn.append((hx, hy, rad))

    for hx, hy, rad in pts_horn:
        c.ellipse(hx, hy, rad + 0.8, rad + 0.8, dw[0])
    for idx_h, (hx, hy, rad) in enumerate(pts_horn):
        # Ivory shading with crimson leather binding straps at idx 8 & 19
        if idx_h in (8, 9, 18, 19):
            col_b = red[3]
            col_hi = red[4]
        else:
            col_b = crm[4]
            col_hi = crm[6]
        c.ellipse(hx, hy, rad, rad, col_b)
        c.ellipse(hx - 0.3, hy - 0.4, max(0.6, rad * 0.65), max(0.6, rad * 0.65), col_hi)

    # Hanging crimson leather & bone charm tassels beneath horn bands
    for tx, ty in ((13, 19), (21, 18)):
        c.vline(tx, ty, ty + 4, red[3])
        c.px(tx, ty + 4, crm[6])
        c.px(tx, ty + 2, org[4])

    # Carved Amber-Ringed Mouthpiece Tip on Right (x=27..29, y=9..12)
    c.ellipse(28.5, 10.5, 1.6, 1.8, dw[0])
    c.px(28, 10, org[5])
    c.px(29, 10, crm[6])

    # Wide Hollowed Elliptical Ivory Bell Opening on Left (cx=6.0, cy=10.5, rx=3.6, ry=4.8)
    c.ellipse(6.0, 10.5, 3.8, 5.0, dw[0])
    c.ellipse(6.0, 10.5, 3.0, 4.1, crm[5])
    c.ellipse(5.6, 10.6, 2.0, 3.0, dw[1])  # deep dark resonant horn interior!
    c.ellipse(5.3, 10.6, 1.2, 1.9, R["ink"][0])
    c.vline(8, 8, 12, crm[6])              # crisp sunlit ivory bell rim

    # Braided Vine Tie-Down Straps over cradle notches
    c.vline(10, 15, 19, strw[4])
    c.vline(21, 14, 18, strw[4])

    return c


# ---------------------------------------------------------------------------
# 5. ph-w01-def-skl (2x3 = 32x48, Class A)
# Tall weathered stake adorned with twin horned skulls and crimson dyed leather strips.
# ---------------------------------------------------------------------------
def make_def_skl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    strw = R["straw"]
    red = R["red"]
    mpl = R["maple"]
    stn = R["stone"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground shadow & cairn stones + scattered warning bones at base (y=37..45)
    c.shadow_ellipse(16.0, 43.0, 12.5, 3.6, asp[0])
    for sx, sy, rx_s in ((10, 42, 3.5), (21, 42, 3.5), (15, 44, 4.0)):
        c.ellipse(sx, sy, rx_s + 0.6, 2.2, R["kuro"][0])
        c.ellipse(sx, sy - 0.3, rx_s, 1.5, stn[3])
        c.px(int(sx - 1), int(sy - 1), stn[5])

    # Tall Forked Weathered Cedar Boundary Stake (x=13..18, y=4..42)
    c.rect(13, 8, 18, 42, dw[0])
    c.vline(14, 9, 41, ced[4])
    c.vline(15, 9, 41, ced[3])
    c.vline(16, 9, 41, wod[4])
    c.vline(17, 9, 41, wod[2])
    # Split notched stake crown at top (y=3..9)
    c.polygon([(13, 9), (12, 3), (15, 6), (17, 3), (19, 9)], dw[0])
    c.line(13, 8, 13, 4, ced[5])
    c.line(17, 8, 17, 4, ced[4])

    # Fluttering Crimson-Dyed Fringed Leather Warning Strips (behind & beside skulls)
    # Left long streamer (x=7..12, y=16..34)
    c.polygon([(12, 16), (9, 20), (7, 31), (10, 33), (12, 23)], mpl[1])
    c.line(11, 17, 8, 31, red[3])
    c.line(10, 19, 9, 32, red[4])
    # Right streamer (x=19..25, y=15..32)
    c.polygon([(19, 15), (23, 19), (25, 30), (22, 31), (19, 21)], mpl[1])
    c.line(20, 16, 24, 29, red[3])
    c.px(23, 27, red[5])

    # --- Upper Grand Horned Beast Skull (cx=15.5, cy=13.5) ---
    # Sweeping curved horns left (x=3..11) and right (x=20..28)
    for step in range(9):
        t = step / 8.0
        lx = int(round(11 - 7.5 * t))
        rx_h = int(round(20 + 7.5 * t))
        hy = int(round(12 - 3.5 * math.sin(t * 2.3) - 2.0 * t))
        c.ellipse(lx, hy, 1.8 - 0.7 * t, 1.8 - 0.7 * t, dw[0])
        c.ellipse(rx_h, hy, 1.8 - 0.7 * t, 1.8 - 0.7 * t, dw[0])
        c.px(lx, hy, crm[5] if step % 2 == 0 else strw[3])
        c.px(rx_h, hy, crm[4] if step % 2 == 0 else strw[2])
    # Cranium & elongated nasal snout
    c.ellipse(15.5, 13.0, 4.8, 3.6, dw[0])
    c.ellipse(15.5, 12.8, 3.9, 2.8, crm[5])
    c.polygon([(13, 14), (18, 14), (17, 19), (14, 19)], dw[0])
    c.rect(14, 14, 17, 18, crm[4])
    c.vline(14, 11, 17, crm[6])
    # Dark eye sockets & red-ochre clan warpaint stripe
    c.rect(12, 13, 13, 14, ink[0])
    c.rect(18, 13, 19, 14, ink[0])
    c.vline(15, 11, 15, red[4])
    c.hline(14, 17, 12, red[3])

    # --- Lower Second Fanged Skull & Lashed Cross-Bone (cx=16.0, cy=25.5) ---
    c.hline(11, 20, 22, strw[4])  # vine lashing
    c.ellipse(16.0, 25.5, 4.2, 3.2, dw[0])
    c.ellipse(16.0, 25.3, 3.3, 2.4, crm[4])
    c.hline(14, 17, 24, crm[6])
    # Twin sabertooth fangs jutting down!
    c.vline(14, 27, 30, crm[6])
    c.vline(18, 27, 30, crm[5])
    c.px(14, 25, ink[0])
    c.px(17, 25, ink[0])
    c.px(16, 24, red[4])

    return c


# ---------------------------------------------------------------------------
# 6. ph-w01-def-bar (3x2 = 48x32, Class B)
# Improvised defensive barrier of stacked boulders, lashed logs, and thorny brush.
# ---------------------------------------------------------------------------
def make_def_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    stn = R["stone"]
    kur = R["kuro"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground shadow
    c.shadow_ellipse(24.0, 26.5, 22.0, 4.2, asp[0])

    # Bristling Jagged Thorny Briar Brushwood behind & through barrier (y=5..20)
    thorns = [
        (8, 17, 5, 7), (12, 16, 10, 5), (15, 15, 19, 6),
        (22, 15, 21, 4), (25, 15, 29, 6), (31, 16, 35, 5),
        (36, 17, 42, 7), (18, 16, 13, 8), (28, 16, 33, 8),
    ]
    for x0, y0, x1, y1 in thorns:
        c.line(x0, y0, x1, y1, dw[1])
        c.line(x0 + 1, y0, x1 + 1, y1, wod[3])
        # Sharp pale briar thorns & dry moss leaves along branches
        mx, my = (x0 + x1) // 2, (y0 + y1) // 2
        c.px(mx - 1, my, strw[5])
        c.px(x1, y1, strw[4])
        c.px(mx + 1, my + 1, mos[3])

    # Lower Horizontal Peeled Log spanning center (x=7..41, y=18..25)
    c.chamfer_rect(7, 18, 41, 25, 2, dw[0])
    c.hline(9, 39, 19, ced[4])
    c.hline(8, 40, 20, ced[3])
    c.hline(8, 40, 21, wod[4])
    c.hline(8, 40, 22, wod[3])
    c.hline(9, 39, 23, wod[2])

    # Upper Angled Crossed Log lashed over boulders (x=9..39, y=12..19)
    c.polygon([(9, 14), (38, 11), (40, 16), (10, 19)], dw[0])
    c.line(10, 15, 38, 12, ced[5])  # sunlit 3/4 log top
    c.line(10, 16, 38, 13, ced[4])
    c.line(10, 17, 39, 14, wod[4])
    c.line(10, 18, 39, 15, wod[2])
    # Cut log-end face on left (cx=9.5, cy=16.5)
    c.ellipse(9.5, 16.5, 2.0, 2.5, dw[0])
    c.ellipse(9.5, 16.5, 1.2, 1.7, ced[6])

    # Heavy Braided Vine Bindings lashing the stacked logs together
    for lx in (16, 31):
        c.rect(lx, 13, lx + 3, 24, strw[3])
        c.vline(lx + 1, 13, 23, strw[5])
        c.vline(lx + 2, 14, 23, wod[2])

    # Heavy Stacked Mossy Basalt & Granite Boulders Anchoring Left, Right & Front-Center
    boulders = [
        (7.5, 23.5, 5.2, 4.2, stn[3]),
        (14.0, 25.5, 4.2, 3.0, stn[4]),
        (39.5, 23.0, 5.5, 4.5, stn[3]),
        (33.5, 25.5, 4.0, 2.8, asp[3]),
        (23.5, 26.0, 3.5, 2.4, stn[2]),
    ]
    for bx, by, rx_b, ry_b, bcol in boulders:
        c.ellipse(bx, by, rx_b + 0.8, ry_b + 0.8, kur[0])
        c.ellipse(bx, by - 0.3, rx_b, ry_b, bcol)
        # 3/4 sunlit top rock facet
        c.ellipse(bx - 0.8, by - 1.0, rx_b * 0.65, ry_b * 0.55, stn[5])
        # Moss patch on rock crown
        c.hline(int(bx - 1), int(bx + 1), int(by - ry_b + 1), mos[3])

    # Extra front thorny twigs overlapping boulders
    c.line(20, 25, 26, 17, dw[0])
    c.px(23, 20, strw[5])
    c.px(25, 18, strw[5])

    return c


# ---------------------------------------------------------------------------
# 7. ph-w01-def-brz (1x3 = 16x48, Class A)
# Tall stone-weighted pine stake crowned with a blazing pitch-soaked torch basket.
# ---------------------------------------------------------------------------
def make_def_brz() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    stn = R["stone"]
    kur = R["kuro"]
    asp = R["asphalt"]
    cha = R["cha"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    whi = R["white"]

    # Ground contact shadow
    c.shadow_ellipse(8.0, 44.5, 6.5, 2.5, asp[0])

    # Stacked Stone-Weighted Base Cairn Collar (x=2..13, y=37..45)
    c.ellipse(8.0, 42.5, 6.0, 3.0, kur[0])
    c.ellipse(8.0, 42.2, 5.0, 2.2, stn[2])
    for sx, sy in ((5, 41), (11, 41), (8, 43), (8, 39)):
        c.ellipse(sx, sy, 2.6, 1.7, kur[0])
        c.ellipse(sx, sy - 0.2, 1.8, 1.1, stn[3])
        c.px(sx - 1, sy - 1, stn[5])

    # Tall Stout Pine Stake Shaft (x=6..9, y=18..40)
    c.rect(6, 18, 9, 40, dw[0])
    c.vline(7, 19, 39, ced[4])
    c.vline(8, 19, 39, wod[3])
    # Rawhide lashings along shaft
    for ly in (23, 31):
        c.rect(5, ly, 10, ly + 1, dw[0])
        c.hline(6, 9, ly, strw[4])
        c.px(7, ly, strw[5])

    # Flared Woven-Branch Pitch Cresset Basket (x=3..12, y=11..19)
    basket_pts = [(3, 12), (12, 12), (10, 19), (5, 19)]
    c.polygon(basket_pts, dw[0])
    # Basket ribs & glowing pitch resin chunks seen between slats
    for bx in (4, 6, 9, 11):
        c.line(bx, 12, 6 if bx < 8 else 9, 18, ced[4] if bx < 8 else wod[3])
    c.hline(4, 11, 15, strw[4])
    c.hline(5, 10, 18, strw[3])
    # 3/4 Elliptical Basket Rim filled with glowing pitch coals (cy=12.0)
    c.ellipse(7.5, 12.0, 4.8, 1.8, dw[0])
    c.ellipse(7.5, 12.0, 3.8, 1.2, cha[3])

    # --- Tall Blazing Gate Torch Flame (drawn LAST, x=3..12, y=1..13) ---
    c.px(7, 14, org[5])  # glowing ember visible between basket ribs
    c.px(8, 16, red[4])
    c.polygon([(4, 12), (3, 7), (6, 3), (8, 1), (11, 5), (12, 9), (11, 12)], red[3])
    c.polygon([(5, 12), (5, 7), (7, 3), (9, 5), (10, 9), (10, 12)], org[4])
    c.polygon([(6, 12), (6, 7), (8, 5), (9, 9), (9, 12)], org[5])
    c.vline(7, 8, 11, yel[5])
    c.vline(8, 9, 11, whi[6])
    c.px(5, 2, org[5])   # rising spark
    c.px(11, 3, yel[5])

    return c


# ---------------------------------------------------------------------------
# 8. ph-w01-def-pit (3x2 = 48x32, Class B, decal=True)
# Shallow pit disguised with crossed twigs and fern fronds over sharpened wooden spikes.
# ---------------------------------------------------------------------------
def make_def_pit() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat ground decal: decal=True)
    sol = R["soil"]
    ear = R["earth"]
    dw = R["darkwood"]
    ink = R["ink"]
    wod = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    strw = R["straw"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]

    # Flush Earthen Pit Rim (flat irregular oval ground collar, NO tall vertical box elevation)
    c.ellipse(24.0, 16.0, 20.5, 11.5, sol[1])
    c.ellipse(24.0, 16.0, 19.2, 10.4, ear[2])
    # Subtle scattered dirt clods around flush perimeter
    for dx, dy, dc in ((6, 11, ear[3]), (41, 13, sol[3]), (10, 24, ear[1]), (38, 23, sol[2]), (24, 27, ear[2])):
        c.ellipse(dx, dy, 2.2, 1.2, dc)

    # Sunken Dark Pit Cavity with 2px north interior soil wall visible in 3/4 view!
    c.ellipse(24.0, 16.2, 16.8, 8.6, sol[0])
    c.ellipse(24.0, 17.0, 15.8, 7.6, ink[0])
    # Visible 2px north earthen inner wall along top edge of pit (y=8..10) showing downward depth!
    for x in range(10, 39):
        u = (x - 24.0) / 15.5
        if abs(u) < 1.0:
            yt = int(round(16.2 - 8.2 * math.sqrt(1.0 - u * u)))
            c.px(x, yt + 1, sol[2])
            c.px(x, yt + 2, sol[1])

    # Upward-Pointing Sharpened Wooden Spikes Glinting Inside the Dark Pit!
    spikes = [(13, 19), (17, 16), (21, 21), (24, 15), (27, 20), (31, 16), (35, 19)]
    for sx, sy in spikes:
        c.polygon([(sx - 1, sy + 3), (sx, sy - 2), (sx + 1, sy + 3)], wod[3])
        c.vline(sx, sy - 1, sy + 2, ced[5])
        c.px(sx, sy - 2, crm[5])  # razor-sharp pale carved wood point

    # --- Camouflage Lattice of Crossed Twigs & Branches Laid Flat Over Pit ---
    twigs = [
        (7, 13, 39, 19, wod[4]),
        (9, 20, 40, 12, ced[3]),
        (13, 8, 31, 25, wod[3]),
        (18, 25, 35, 8, strw[3]),
        (8, 16, 26, 9, wod[4]),
    ]
    for x0, y0, x1, y1, tcol in twigs:
        c.line(x0, y0, x1, y1, dw[1])
        c.line(x0, y0 - 1, x1, y1 - 1, tcol)

    # --- Splayed Prehistoric Fern Fronds Disguising Perimeter & Center ---
    def draw_flat_fern(x0: int, y0: int, dx: int, dy: int, steps: int) -> None:
        for s in range(steps):
            fx = x0 + int(round(dx * s / max(1, steps - 1)))
            fy = y0 + int(round(dy * s / max(1, steps - 1)))
            c.px(fx, fy, grn[4] if s < steps // 2 else fol[5])
            if s % 2 == 1 and s < steps - 1:
                # Serrated pinnae leaflets perpendicular to rachis
                px_perp = -1 if dy >= 0 else 1
                c.px(fx + px_perp, fy - 1, fol[3])
                c.px(fx - px_perp, fy + 1, fol[4])
                c.px(fx + px_perp * 2, fy - 1, fol[2])

    draw_flat_fern(6, 14, 10, 2, 9)
    draw_flat_fern(11, 8, 8, 6, 8)
    draw_flat_fern(41, 15, -11, 2, 9)
    draw_flat_fern(36, 23, -10, -4, 8)
    draw_flat_fern(14, 24, 9, -4, 8)
    draw_flat_fern(27, 8, -5, 6, 7)
    # Scattered dry moss clumps on lattice
    for mx, my in ((19, 13), (29, 17), (23, 21)):
        c.hline(mx, mx + 1, my, mos[3])

    return c


# ---------------------------------------------------------------------------
# 9. ph-w01-def-wal (2x3 = 32x48, Class A)
# Vertical section of lashed bark-on palisade logs bound by thick braided vine.
# ---------------------------------------------------------------------------
def make_def_wal() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    sol = R["soil"]
    stn = R["stone"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(16.0, 43.5, 14.5, 3.2, asp[0])

    # 5 Heavy Vertical Bark-On Palisade Logs side-by-side (x=3..28, y=5..43)
    log_specs = [
        (3, 7, 6),    # (x0, x1, apex_y)
        (8, 12, 4),
        (13, 18, 5),
        (19, 23, 4),
        (24, 28, 6),
    ]
    for idx_l, (x0, x1, apex_y) in enumerate(log_specs):
        xm = (x0 + x1) // 2
        cone_base_y = apex_y + 6
        # Conical sharpened 3/4 log crown (showing chamfered sunlit left & shaded right peeled facets!)
        c.polygon([(x0, cone_base_y), (xm, apex_y), (x1, cone_base_y)], dw[0])
        c.polygon([(x0 + 1, cone_base_y), (xm, apex_y + 1), (xm, cone_base_y)], ced[5])
        c.polygon([(xm + 1, apex_y + 2), (x1 - 1, cone_base_y), (xm + 1, cone_base_y)], ced[3])
        # Peeled adze collar line separating cone point from rough bark trunk
        c.hline(x0 + 1, x1 - 1, cone_base_y, ced[6] if idx_l % 2 == 0 else ced[5])

        # Rough Bark-On Vertical Log Trunk (y=cone_base_y+1 .. 43)
        c.rect(x0, cone_base_y + 1, x1, 43, dw[0])
        for x in range(x0 + 1, x1):
            if x == x0 + 1:
                col_col = wod[4] if idx_l % 2 == 0 else ced[3]
            elif x == x1 - 1:
                col_col = dw[2]
            else:
                col_col = wod[3]
            c.vline(x, cone_base_y + 1, 42, col_col)
        # Vertical bark fissure knots & moss near bottom
        for ky in range(cone_base_y + 5, 40, 7):
            c.px(xm, ky + (idx_l % 3), dw[1])
        c.rect(x0 + 1, 39, x1 - 1, 42, mos[1] if idx_l % 2 == 1 else dw[2])

    # Upper (y=16..19) & Lower (y=32..35) Horizontal Binder Rails + Thick Braided Vine Lashings!
    for by in (16, 32):
        c.rect(2, by, 29, by + 3, dw[0])
        c.hline(3, 28, by + 1, ced[4])
        c.hline(3, 28, by + 2, wod[3])
        # Crisscross braided vine wraps over every palisade log joint
        for x0, x1, _ in log_specs:
            xm = (x0 + x1) // 2
            c.rect(xm - 1, by, xm + 1, by + 3, strw[3])
            c.line(xm - 1, by, xm + 1, by + 2, strw[5])
            c.px(xm + 1, by, strw[4])

    # Packed Earth Mound & Wedge Cobbles along palisade foot (y=42..45)
    c.ellipse(16.0, 43.5, 13.5, 2.0, sol[1])
    c.hline(5, 26, 43, sol[3])
    for sx in (6, 15, 25):
        c.ellipse(sx, 43.5, 2.5, 1.5, R["kuro"][0])
        c.ellipse(sx, 43.2, 1.7, 1.0, stn[3])
        c.px(sx - 1, 43, stn[5])

    return c


# ---------------------------------------------------------------------------
# 10. ph-w01-def-sgn (2x3 = 32x48, Class A)
# Directional wooden trail post tied with pointing jawbones and painted clan strips.
# ---------------------------------------------------------------------------
def make_def_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    strw = R["straw"]
    red = R["red"]
    org = R["orange"]
    tel = R["teal"]
    stn = R["stone"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground shadow & mossy stone cairn base (y=36..45)
    c.shadow_ellipse(16.0, 43.5, 12.0, 3.4, asp[0])
    cairns = [(11, 43, 3.8, 2.2), (20, 43, 3.8, 2.2), (15.5, 40.5, 4.5, 2.5)]
    for cx_s, cy_s, rx_s, ry_s in cairns:
        c.ellipse(cx_s, cy_s, rx_s + 0.7, ry_s + 0.6, R["kuro"][0])
        c.ellipse(cx_s, cy_s - 0.3, rx_s, ry_s, stn[3])
        c.px(int(cx_s - 1), int(cy_s - 1), stn[5])
    c.hline(13, 16, 39, mos[3])

    # Upright Notched Cedar Trail Post (x=13..18, y=5..40)
    c.rect(13, 6, 18, 40, dw[0])
    c.vline(14, 7, 39, ced[4])
    c.vline(15, 7, 39, ced[3])
    c.vline(16, 7, 39, wod[4])
    c.vline(17, 7, 39, wod[2])
    # 3/4 Elliptical Cut Wood Cap at Post Top (cy=6.0)
    c.ellipse(15.5, 6.0, 3.2, 1.8, dw[0])
    c.ellipse(15.5, 6.0, 2.3, 1.1, ced[6])
    c.px(15, 6, wod[3])

    # --- Upper Right-Pointing Beast Jawbone Directional Sign (x=12..29, y=10..17) ---
    jaw_pts = [(12, 11), (22, 11), (29, 14), (27, 16), (19, 16), (12, 15)]
    c.polygon(jaw_pts, dw[0])
    jaw_in = [(13, 12), (22, 12), (28, 14), (26, 15), (19, 15), (13, 14)]
    c.polygon(jaw_in, crm[5])
    c.hline(14, 24, 12, crm[6])
    # Row of sharp white molar/canine teeth along top edge of jawbone!
    for tx in (19, 21, 23, 25, 27):
        c.px(tx, 10 if tx < 24 else 11, crm[6])
    # Painted red-ochre directional chevrons on jawbone
    c.px(18, 13, red[4])
    c.px(21, 13, red[4])
    c.px(24, 14, red[3])
    # Hanging painted clan hide ribbon from upper sign (x=21..23, y=16..24)
    c.vline(21, 16, 23, red[3])
    c.vline(22, 16, 24, red[4])
    c.px(22, 20, crm[5])

    # --- Lower Left-Pointing Carved Wood & Antler Signboard (x=3..19, y=20..26) ---
    plank_pts = [(19, 21), (8, 21), (3, 23), (8, 26), (19, 25)]
    c.polygon(plank_pts, dw[0])
    plank_in = [(18, 22), (8, 22), (4, 23), (8, 25), (18, 24)]
    c.polygon(plank_in, ced[4])
    c.hline(8, 17, 22, ced[5])
    # Painted teal & amber-ochre clan stripes on left arrow
    c.vline(8, 22, 24, tel[4])
    c.vline(10, 22, 24, org[4])
    c.vline(11, 22, 24, org[5])
    # Hanging amber-ochre hide ribbon & bone bead below left sign
    c.vline(9, 26, 32, org[3])
    c.vline(10, 26, 31, org[4])
    c.px(9, 32, crm[6])

    # Braided Vine Cross-Lashings securing both signs to the cedar post
    for ly in (12, 22):
        c.rect(13, ly - 1, 18, ly + 2, strw[4])
        c.hline(14, 17, ly, strw[5])
        c.hline(14, 17, ly + 1, strw[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w01-def-spk", 3, 2, "Class B", make_def_spk),
    ("ph-w01-def-bcn", 3, 3, "Class A", make_def_bcn),
    ("ph-w01-def-twn", 3, 4, "Class A", make_def_twn),
    ("ph-w01-def-hrn", 2, 2, "Class B", make_def_hrn),
    ("ph-w01-def-skl", 2, 3, "Class A", make_def_skl),
    ("ph-w01-def-bar", 3, 2, "Class B", make_def_bar),
    ("ph-w01-def-brz", 1, 3, "Class A", make_def_brz),
    ("ph-w01-def-pit", 3, 2, "Class B (decal)", make_def_pit),
    ("ph-w01-def-wal", 2, 3, "Class A", make_def_wal),
    ("ph-w01-def-sgn", 2, 3, "Class A", make_def_sgn),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(62, max_sp_h + 18)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH01 Tribal Village & Craft - Batch ph01_b09 Palisades, Lookout Tower, Beacon & Boundary Markers (4x QA | prehistoric.json)",
        fill=(235, 238, 230, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 33, 41, 255),
            outline=(62, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 58, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 74, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 74, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(90, 98, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w01-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 8
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 242, 246, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
