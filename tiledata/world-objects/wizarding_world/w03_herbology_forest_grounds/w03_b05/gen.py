#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Wizarding World W03 batch w03_b05.

Slug: w03_herbology_forest_grounds / Batch: w03_b05
Title: 퀴디치 경기장·락커룸·응원깃발·벤치 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane 25-45%, front elevation, top-left light)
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

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            x = int(round(x0 + (x1 - x0) * i / steps))
            y = int(round(y0 + (y1 - y0) * i / steps))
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
# 1. wz-w03-st-scoreboard (4x3 = 64x48, Class A)
# Tall timber stadium scoreboard framed with brass trim and flipping
# house-score panels.
# ---------------------------------------------------------------------------
def make_scoreboard() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    kur = R["kuro"]
    stn = R["stone"]
    mos = R["moss"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Soft bottom-right ground contact shadows under twin stone pedestals & bell
    c.rect(5, 45, 19, 46, asp[0])
    c.rect(47, 45, 61, 46, asp[0])
    c.hline(20, 46, 45, asp[1])

    # --- Twin Carved Stone Footing Pedestals (x=4..16 and x=47..59, y=40..45) ---
    for px0, px1 in ((4, 16), (47, 59)):
        c.rect(px0, 40, px1, 45, stn[0])
        c.rect(px0 + 1, 41, px1 - 1, 42, stn[5])  # 3/4 stone plinth top ledge
        c.hline(px0 + 1, px1 - 1, 42, stn[6])     # crisp sunlit front stone lip
        c.rect(px0 + 1, 43, px1 - 1, 44, stn[3])  # front stone face
        c.vline(px0 + 1, 41, 44, stn[5])
        c.vline(px1 - 1, 42, 44, stn[2])
        c.px(px0 + 2, 44, mos[2])
        c.px(px0 + 3, 44, mos[3])

    # Heavy lower timber truss & diagonal knee-braces (leaves air gap below board)
    # Left & Right main timber legs extending into stone pedestals
    for lx0 in (7, 52):
        c.rect(lx0, 37, lx0 + 4, 42, dkw[0])
        c.rect(lx0 + 1, 37, lx0 + 3, 41, wod[4])
        c.vline(lx0 + 1, 37, 41, ced[4])
        c.hline(lx0 + 1, lx0 + 3, 41, yel[3])  # brass boot collar

    # Diagonal oak knee braces under lower beam
    for d in range(5):
        c.rect(12 + d, 39 + (d // 2), 13 + d, 40 + (d // 2), wod[3])
        c.px(12 + d, 39 + (d // 2), ced[4])
        c.rect(50 - d, 39 + (d // 2), 51 - d, 40 + (d // 2), wod[2])
        c.px(50 - d, 39 + (d // 2), wod[4])

    # Hanging Brass Match-End Bell suspended under center cross-beam (x=29..34, y=39..44)
    c.rect(30, 39, 33, 40, dkw[1])
    c.rect(30, 40, 33, 43, yel[2])
    c.rect(31, 40, 32, 42, yel[4])
    c.px(31, 40, yel[5])
    c.hline(29, 34, 43, yel[4])
    c.px(29, 43, yel[5])
    c.px(31, 44, org[3])  # bell clapper

    # --- Main Timber Scoreboard Cabinet Body (x=5..58, y=14..39) ---
    c.rect(5, 14, 58, 39, dkw[0])
    # Outer oak posts (left x=6..9, right x=54..57) & top/bottom beams
    c.rect(6, 15, 9, 38, wod[3])
    c.vline(6, 15, 38, ced[4])
    c.vline(9, 15, 38, dkw[2])
    c.rect(54, 15, 57, 38, wod[2])
    c.vline(54, 15, 38, ced[3])
    c.vline(57, 15, 38, dkw[1])

    # Bottom oak beam & brass trim bar (y=37..38)
    c.hline(6, 57, 37, ced[4])
    c.hline(6, 57, 38, wod[2])

    # Riveted Brass Corner Plates on frame corners
    for bx0, by0 in ((6, 15), (55, 15), (6, 36), (55, 36)):
        c.rect(bx0, by0, bx0 + 2, by0 + 2, yel[2])
        c.px(bx0, by0, yel[5])
        c.px(bx0 + 1, by0, yel[4])
        c.px(bx0, by0 + 1, yel[4])

    # --- Recessed Dark-Wood Scoreboard Face (x=10..53, y=15..36) ---
    c.rect(10, 15, 53, 36, dkw[1])
    # Inner brass molding frame
    c.frame(10, 15, 53, 36, yel[3])
    c.hline(10, 52, 15, yel[4])
    c.vline(10, 15, 35, yel[4])

    # Upper Header Strip (y=16..19): 3 Quidditch Brass Goal-Hoop Emblems + Filigree
    c.rect(11, 16, 52, 19, dkw[2])
    c.hline(11, 52, 16, dkw[0])  # under-eave shadow inside frame
    for hx in (27, 31, 35):
        c.frame(hx, 17, hx + 2, 18, yel[4])
        c.px(hx, 17, yel[5])
    # Brass scrollwork flanking hoops
    for sx in (14, 16, 19, 22, 40, 43, 46, 48):
        c.px(sx, 18, yel[4])
        c.px(sx + 1, 17, org[3])
    c.hline(11, 52, 20, yel[3])  # brass divider under header

    # --- 4 House Flip-Score Columns (x=11..52, y=21..35) ---
    # Column widths: 11..19 (9px), 22..30 (9px), 33..41 (9px), 44..52 (9px)
    # Brass/oak vertical dividers at x=20..21, 31..32, 42..43
    for dx in (20, 31, 42):
        c.vline(dx, 21, 35, dkw[0])
        c.vline(dx + 1, 21, 35, yel[3])

    houses = [
        # (x0, crest_ramp, accent_col, top_digits, bot_digits)
        (11, red, yel[5], "17", "0"),   # Crimson Lion: 170
        (22, grn, cwh[5], "12", "0"),   # Emerald Serpent: 120
        (33, blu, org[4], "09", "0"),   # Sapphire Eagle: 090
        (44, yel, kur[1], "06", "0"),   # Golden Badger: 060
    ]

    def draw_mini_digit(ox: int, oy: int, ch: str, fg: tuple[int, int, int, int]) -> None:
        glyphs = {
            "0": [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2)],
            "1": [(1, 0), (0, 1), (1, 1), (1, 2)],
            "2": [(0, 0), (1, 0), (1, 1), (0, 2), (1, 2)],
            "6": [(0, 0), (0, 1), (1, 1), (0, 2), (1, 2)],
            "7": [(0, 0), (1, 0), (1, 1), (1, 2)],
            "9": [(0, 0), (1, 0), (0, 1), (1, 1), (1, 2)],
        }
        for gx, gy in glyphs.get(ch, []):
            c.px(ox + gx, oy + gy, fg)
        if ch == "0":
            c.px(ox, oy + 1, fg)
            c.px(ox + 1, oy + 1, fg)

    for cx0, h_ramp, acc, d_top, d_bot in houses:
        cx1 = cx0 + 8
        # 1) House Shield Header Tile (y=21..24)
        c.rect(cx0, 21, cx1, 24, h_ramp[2])
        c.hline(cx0, cx1, 21, h_ramp[4])
        c.vline(cx0, 21, 24, h_ramp[4])
        c.hline(cx0, cx1, 24, h_ramp[0])
        # Tiny heraldic emblem in center of house header
        c.rect(cx0 + 3, 22, cx0 + 5, 23, acc)
        c.px(cx0 + 4, 22, whi[6] if h_ramp is not yel else kur[0])

        # 2) Upper Split-Flap Hundreds/Tens Score Card (y=26..30)
        c.rect(cx0, 26, cx1, 30, cre[5])
        c.hline(cx0, cx1, 26, whi[6])     # sunlit card top edge
        c.hline(cx0, cx1, 28, cre[2])     # mechanical horizontal split-flap seam!
        c.hline(cx0, cx1, 30, cre[3])
        # Brass flip-ring pins at left/right
        c.px(cx0, 26, yel[4])
        c.px(cx1, 26, yel[3])
        # Crisp dark ink numerals
        draw_mini_digit(cx0 + 2, 27, d_top[0], ink[0])
        draw_mini_digit(cx0 + 5, 27, d_top[1], ink[0])
        # Keep interior of '0' open cream
        if d_top[0] == "0":
            c.px(cx0 + 2, 28, cre[4])
        if d_top[1] == "0":
            c.px(cx0 + 5, 28, cre[4])

        # 3) Lower Split-Flap Units Score Card + Flag Pennant Pip (y=32..35)
        c.rect(cx0 + 1, 32, cx1 - 1, 35, cre[4])
        c.hline(cx0 + 1, cx1 - 1, 32, cre[6])
        c.hline(cx0 + 1, cx1 - 1, 34, cre[2])
        c.rect(cx0 + 3, 32, cx0 + 5, 34, ink[0])
        c.px(cx0 + 4, 33, cre[5])  # open zero center

    # --- Prominent 3/4 Pitched Dark-Slate & Brass Canopy Roof (x=2..61, y=1..14) ---
    # 13px deep top roof + winged Golden Snitch brass finial crest (29% top plane!)
    # Roof outer dark slate contour (strictly orthographic parallel vertical gable ends x=3..60)
    c.rect(3, 4, 60, 13, kaw[0])
    c.rect(2, 11, 61, 14, dkw[0])

    # Slate shingle courses graded from sunlit upper ridge (y=5) to lower eave (y=12)
    for ry in range(5, 13):
        tone = 5 if ry <= 6 else (4 if ry <= 9 else 3)
        c.hline(4, 59, ry, kaw[tone])
        # Cedar & brass gable verge trim on left & right edges
        c.px(4, ry, ced[5])
        c.px(5, ry, ced[3])
        c.px(58, ry, ced[3])
        c.px(59, ry, wod[2])

    # Overlapping slate course step lines & vertical slate joints
    for sy in (7, 10):
        c.hline(6, 57, sy, kaw[1])
        c.hline(6, 57, sy + 1, ibu[5])
    for jx in range(9, 56, 6):
        c.vline(jx, 5, 7, kaw[2])
        c.vline(jx + 3, 8, 10, kaw[2])
        c.vline(jx + 1, 11, 12, kaw[1])

    # Brass Ridge Cresting Bar (y=4..5) & Corner Finials
    c.hline(4, 59, 4, yel[3])
    c.hline(5, 58, 5, yel[5])
    # Left & Right corner brass finials
    for fx in (4, 59):
        c.px(fx, 2, yel[5])
        c.px(fx, 3, yel[4])

    # Center Ornate Golden Snitch & Crossed-Brooms Brass Crest (x=25..38, y=1..5)
    # Outspread silver-white Snitch wings
    c.hline(25, 29, 2, whi[6])
    c.hline(26, 29, 3, cwh[4])
    c.hline(34, 38, 2, whi[5])
    c.hline(34, 37, 3, cwh[3])
    # Gleaming golden Snitch sphere at center (x=30..33, y=1..4)
    c.rect(30, 1, 33, 4, yel[2])
    c.rect(30, 2, 32, 3, yel[4])
    c.px(31, 1, yel[5])
    c.px(31, 2, whi[6])  # specular gold highlight

    # Front Eave Cedar Fascia & Brass Trim + Deep Eave Shadow (y=12..15)
    c.hline(3, 60, 12, ibu[5])
    c.hline(3, 60, 13, ced[5])   # sunlit front cedar fascia board
    c.hline(3, 60, 14, yel[4])   # gleaming brass eave drip molding
    c.hline(5, 58, 15, dkw[0])   # crisp 1px eave cast shadow

    return c


# ---------------------------------------------------------------------------
# 2. wz-w03-st-commentary (3x3 = 48x48, Class A)
# Canopied wooden commentator box with brass megaphone horn and draped
# house bunting.
# ---------------------------------------------------------------------------
def make_commentary() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    red = R["red"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    org = R["orange"]
    grn = R["green"]
    blu = R["blue"]
    kur = R["kuro"]
    stn = R["stone"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 45, 45, 46, asp[0])
    c.hline(6, 44, 47, asp[1])

    # Stone foundation blocks under booth corners (y=42..45)
    c.rect(3, 42, 43, 45, stn[0])
    c.rect(4, 43, 42, 44, stn[3])
    c.hline(4, 42, 43, stn[5])
    for jx in (13, 23, 33):
        c.vline(jx, 43, 44, stn[1])

    # --- Lower Timber Booth Balustrade (x=4..42, y=27..42) ---
    c.rect(4, 27, 42, 42, dkw[0])
    c.rect(5, 29, 41, 41, wod[3])
    # Vertical oak plank seams & Gothic recessed panels
    for px_col in range(5, 42, 4):
        c.vline(px_col, 29, 41, ced[3])
        c.vline(px_col + 3, 29, 41, dkw[2])
    # Bottom timber sill rail (y=40..41)
    c.hline(5, 41, 40, ced[4])
    c.hline(5, 41, 41, wod[2])

    # --- Open Commentator Gallery & 3/4 Oak Desk Counter (x=4..42, y=16..28) ---
    # Dark interior cabin back wall
    c.rect(5, 16, 41, 26, dkw[1])
    c.rect(8, 17, 38, 25, dkw[0])
    # Rear match-roster chalkboard / parchment chart on back wall (x=13..25, y=18..22)
    c.rect(13, 18, 25, 22, wod[2])
    c.rect(14, 19, 24, 21, cre[4])
    c.hline(15, 19, 19, red[3])
    c.hline(15, 22, 20, dkw[2])
    # Hanging brass booth lantern inside upper-left (x=9..11, y=17..20)
    c.rect(9, 18, 11, 20, yel[4])
    c.px(10, 19, yel[5])

    # Corner Cedar Support Posts (left x=4..7, right x=39..42)
    for px0 in (4, 39):
        c.rect(px0, 16, px0 + 3, 42, dkw[0])
        c.rect(px0 + 1, 16, px0 + 2, 41, ced[3])
        c.vline(px0 + 1, 16, 41, ced[5])

    # 3/4 Oak Commentator Counter Ledge (x=3..43, y=25..28 -> 4px deep flat counter!)
    c.rect(3, 25, 43, 28, dkw[0])
    c.rect(4, 25, 42, 27, ced[4])
    c.hline(4, 42, 27, ced[6])   # sunlit front edge of oak desk
    c.hline(4, 42, 28, wod[2])   # under-counter molding

    # Props on Commentator Desk:
    # 1) Unrolled parchment match notes & feathered quill (x=11..19, y=24..27)
    c.rect(11, 25, 18, 26, cre[5])
    c.hline(12, 17, 25, cre[6])
    c.px(13, 26, dkw[2])
    c.px(15, 26, dkw[2])
    # White feather quill in inkpot (x=20..22, y=22..26)
    c.rect(20, 25, 21, 26, kur[1])
    c.px(21, 24, whi[5])
    c.px(22, 23, whi[6])
    c.px(22, 22, whi[6])
    # 2) Tabletop brass speaking microphone / brass horn pickup (x=27..31, y=22..26)
    c.rect(28, 25, 30, 26, yel[2])
    c.vline(29, 23, 25, yel[4])
    c.rect(28, 22, 31, 23, yel[5])
    c.px(31, 22, org[3])

    # --- Draped 4-House Scalloped Fabric Bunting across Front Balustrade (y=29..36) ---
    swags = [
        (6, 14, red, yel[4]),    # Crimson & Gold
        (15, 23, grn, cwh[5]),   # Emerald & Silver
        (24, 32, blu, org[4]),   # Sapphire & Bronze
        (33, 40, yel, kur[1]),   # Gold & Black
    ]
    for sx0, sx1, sramp, trim_col in swags:
        mid = (sx0 + sx1) / 2.0
        half = max((sx1 - sx0) / 2.0, 1.0)
        for x in range(sx0, sx1 + 1):
            dx = abs(x - mid) / half
            drop = int(round(5.2 * (1.0 - dx * dx * 0.72)))
            y_bot = 29 + drop
            for y in range(29, y_bot + 1):
                if y == 29:
                    c.px(x, y, sramp[4])
                elif y == y_bot:
                    c.px(x, y, trim_col)
                elif y == y_bot - 1:
                    c.px(x, y, sramp[2])
                else:
                    # Pleated vertical cloth shading
                    shade = 4 if (x - sx0) < (sx1 - sx0) // 2 else 3
                    c.px(x, y, sramp[shade])
            # Cast shadow directly under swag onto oak wainscoting
            c.px(x, y_bot + 1, dkw[0])

    # Golden rosette knots & hanging ribbon tails at bunting junctions
    for rx in (6, 15, 24, 33, 40):
        c.rect(rx - 1, 28, rx, 29, yel[4])
        c.px(rx - 1, 28, yel[5])
        c.vline(rx, 30, 33, yel[3])

    # --- Prominent 3/4 Striped Stadium Canopy Awning Roof (x=2..44, y=2..16) ---
    # 14px deep 3/4 sloped canopy plane (~31% of sprite height!)
    c.rect(2, 3, 44, 15, dkw[0])
    # Top oak ridge beam & brass end finials (y=2..4)
    c.rect(3, 3, 43, 4, ced[3])
    c.hline(4, 42, 3, ced[5])
    for fx in (3, 23, 43):
        c.px(fx, 1, yel[5])
        c.px(fx, 2, yel[4])

    # 7 alternating Crimson & Warm Cream awning stripes running front-to-back (y=5..13)
    for x in range(3, 44):
        stripe_idx = (x - 3) // 6
        is_crimson = (stripe_idx % 2 == 0)
        for ry in range(5, 14):
            if is_crimson:
                tone = 5 if ry <= 7 else (4 if ry <= 10 else 3)
                col = red[tone]
            else:
                tone = 6 if ry <= 7 else (5 if ry <= 10 else 4)
                col = cre[tone]
            # Subtle stitched seam between stripes
            if (x - 3) % 6 == 0 and x > 3:
                col = red[2] if is_crimson else cre[3]
            c.px(x, ry, col)

    # Scalloped front valance flaps & golden fringe hanging from canopy eave (y=14..16)
    for x in range(3, 44):
        stripe_idx = (x - 3) // 6
        is_crimson = (stripe_idx % 2 == 0)
        flap_col = red[3] if is_crimson else cre[4]
        c.px(x, 14, red[5] if is_crimson else whi[6])  # crisp sunlit front awning crease
        c.px(x, 15, flap_col)
        if ((x - 3) % 6) in (1, 2, 3, 4):
            c.px(x, 16, yel[4])  # scalloped golden fringe bottom
        else:
            c.px(x, 16, dkw[0])

    # --- Giant Magical Brass Broadcast Megaphone Horn on Upper-Right (x=34..47, y=11..21) ---
    # Wrought-iron mounting bracket clamped to right post
    c.rect(38, 17, 42, 19, stl[2])
    c.hline(39, 41, 17, stl[4])
    # Tapered brass megaphone cone angling outward to the right (x=35..46)
    for dx in range(11):
        hx = 35 + dx
        half_h = 1 + (dx * 4) // 10
        hy_mid = 15 + (dx // 4)
        for hy in range(hy_mid - half_h, hy_mid + half_h + 1):
            if hy == hy_mid - half_h:
                c.px(hx, hy, yel[5])      # bright sunlit top brass edge
            elif hy == hy_mid - half_h + 1:
                c.px(hx, hy, yel[4])
            elif hy == hy_mid + half_h:
                c.px(hx, hy, org[1])      # dark brass underside outline
            else:
                c.px(hx, hy, yel[3] if hy <= hy_mid else org[3])
    # Flared acoustic bell mouth at x=45..47, y=12..20
    c.vline(46, 12, 20, yel[5])
    c.vline(47, 13, 19, org[2])
    c.vline(45, 14, 18, dkw[0])  # dark hollow horn interior!
    c.px(45, 13, yel[4])
    c.px(45, 19, org[3])

    return c


# ---------------------------------------------------------------------------
# Shared helper for the 4 Distinct House Stadium Pennant Flagpoles (1x3 = 16x48)
# Each house has unique colors, unique pole-top brass/silver finial sculpture,
# unique heraldic emblem & stripe geometry, and distinct tail wave!
# ---------------------------------------------------------------------------
def _draw_flagpole_base_and_mast(
    c: Canvas,
    finial_kind: str,
    collar_col: tuple[int, int, int, int],
) -> None:
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    stn = R["stone"]
    stl = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    cwh = R["coolwhite"]
    whi = R["white"]
    cre = R["cream"]
    kur = R["kuro"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Ground contact shadow (bottom-right)
    c.rect(3, 45, 13, 46, asp[0])
    c.hline(4, 12, 47, asp[1])

    # Carved octagonal stone stadium socket base (x=1..10, y=39..45)
    c.rect(1, 40, 10, 45, stn[0])
    c.hline(2, 9, 39, stn[0])
    # 3/4 stone plinth flat top surface (y=40..41)
    c.rect(2, 40, 9, 41, stn[5])
    c.hline(2, 9, 41, stn[6])  # sunlit front bevel
    # Front stone pedestal facets (y=42..44)
    c.rect(2, 42, 9, 44, stn[3])
    c.vline(2, 42, 44, stn[5])
    c.vline(3, 42, 44, stn[4])
    c.vline(8, 42, 44, stn[2])
    c.vline(9, 42, 44, stn[1])
    c.px(2, 44, mos[3])
    c.px(7, 44, mos[2])

    # Iron/Brass mast socket collar at y=38..40
    c.rect(3, 38, 7, 40, stl[1])
    c.hline(4, 6, 38, collar_col)
    c.hline(4, 6, 39, stl[4])

    # Tall turned timber flagpole mast (x=4..6, y=6..38)
    for y in range(6, 38):
        c.px(3, y, dkw[0])   # crisp left darkwood outline
        c.px(4, y, ced[5])   # sunlit left timber highlight
        c.px(5, y, wod[4])   # mid oak core
        c.px(6, y, dkw[2])   # shaded right edge
    # Brass mast bands & halyard cleat
    for by in (7, 20, 32):
        c.hline(4, 6, by, collar_col)
    # Coiled halyard rope & cleat on lower mast (y=33..36)
    c.px(3, 34, yel[4])
    c.px(3, 35, cre[5])
    c.px(4, 35, cre[4])

    # Distinct sculpted pole-top finial (y=1..5) + 3/4 horizontal banner gaff arm (x=5..14, y=6..7)
    if finial_kind == "lion":
        # Gold orb + proud crimson-maned golden lion crest finial
        c.rect(4, 2, 6, 5, yel[3])
        c.px(4, 1, yel[5])
        c.px(5, 1, yel[5])
        c.px(6, 2, org[4])
        c.px(3, 3, yel[4])
        c.px(4, 3, whi[6])
        c.hline(4, 6, 5, org[3])
    elif finial_kind == "serpent":
        # Gleaming silver crescent & coiled S-serpent finial
        c.px(5, 1, whi[6])
        c.px(4, 2, whi[6])
        c.px(5, 2, cwh[4])
        c.px(6, 3, cwh[5])
        c.px(5, 3, stl[4])
        c.px(4, 4, cwh[5])
        c.px(5, 4, stl[3])
        c.hline(4, 6, 5, stl[5])
    elif finial_kind == "eagle":
        # Spread-wing warm bronze eagle finial
        c.px(5, 1, yel[5])
        c.hline(2, 8, 2, org[4])
        c.px(2, 1, yel[4])
        c.px(8, 1, org[3])
        c.rect(4, 3, 6, 4, org[3])
        c.px(4, 3, yel[5])
        c.hline(4, 6, 5, org[2])
    else:
        # Badger: Faceted gold-and-iron heraldic spearhead shield finial
        c.px(5, 1, yel[5])
        c.hline(4, 6, 2, yel[4])
        c.hline(3, 7, 3, kur[2])
        c.px(5, 3, yel[5])
        c.hline(4, 6, 4, yel[3])
        c.hline(4, 6, 5, kur[1])


# ---------------------------------------------------------------------------
# 3. wz-w03-st-banner-red (1x3 = 16x48, Class A)
# Tall wooden stadium flagpole flying a bold crimson-and-gold pennant.
# ---------------------------------------------------------------------------
def make_banner_red() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    red = R["red"]
    mapl = R["maple"]
    yel = R["yellow"]
    org = R["orange"]
    whi = R["white"]
    dkw = R["darkwood"]

    _draw_flagpole_base_and_mast(c, "lion", yel[4])

    # 3/4 Top wooden crossbar gaff arm & gold rings (x=6..14, y=6..8)
    c.hline(6, 14, 6, dkw[1])
    c.hline(6, 14, 7, yel[4])
    c.px(14, 7, yel[5])  # brass end knob

    # Bold fluttering Crimson-and-Gold swallowtail vertical stadium pennant (x=6..14, y=8..35)
    for y in range(8, 34):
        # Gentle sinusoidal wind wave shifting x rightwards
        shift = 1 if (13 <= y <= 18 or 26 <= y <= 31) else 0
        x_left = 6
        # Taper slightly toward bottom swallowtail
        w_row = 8 if y < 22 else (7 if y < 28 else 6)
        x_right = min(15, x_left + w_row - 1 + shift)

        for x in range(x_left, x_right + 1):
            # Swallowtail V-notch cutout at bottom (y >= 29)
            mid_x = (x_left + x_right) // 2
            if y >= 29 and abs(x - mid_x) <= (y - 29) // 2:
                continue

            if x == x_right:
                c.px(x, y, mapl[0])  # dark crimson cloth contour
            elif x == x_left or x == x_right - 1:
                c.px(x, y, yel[4] if y < 29 else yel[3])  # gold vertical border trim
            else:
                # Cloth wave lighting: sunlit upper/left folds, shaded valleys
                fold_tone = 4 if ((y // 4 + shift) % 2 == 0) else 3
                if x == x_left + 1:
                    fold_tone = min(5, fold_tone + 1)
                c.px(x, y, red[fold_tone])

    # Golden Heraldic Lion-Crown Emblem in upper crimson field (y=10..15)
    for gx, gy, gc in [
        (8, 10, yel[5]), (10, 10, yel[5]), (12, 10, yel[4]),
        (8, 11, yel[5]), (9, 11, yel[4]), (10, 11, whi[6]), (11, 11, yel[4]), (12, 11, org[4]),
        (9, 12, yel[5]), (10, 12, yel[4]), (11, 12, yel[4]),
        (8, 13, yel[4]), (9, 13, org[4]), (10, 13, yel[5]), (11, 13, org[3]),
        (9, 14, yel[4]), (10, 14, yel[3]),
    ]:
        c.px(gx, gy, gc)

    # Twin bold Gold Chevron Bars across mid banner (y=18..20 and y=23..25)
    for base_y in (18, 23):
        c.px(8, base_y + 1, yel[5])
        c.px(9, base_y, yel[5])
        c.px(10, base_y, whi[6])
        c.px(11, base_y + 1, yel[4])
        c.px(12, base_y + 2, org[4])
        c.px(9, base_y + 1, org[3])
        c.px(10, base_y + 1, yel[4])

    # Golden tassels at tips of twin swallowtails
    c.px(7, 34, yel[5])
    c.px(13, 34, yel[4])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w03-st-banner-grn (1x3 = 16x48, Class A)
# Tall wooden stadium flagpole flying a bold emerald-and-silver pennant.
# ---------------------------------------------------------------------------
def make_banner_grn() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    grn = R["green"]
    fol = R["foliage"]
    cwh = R["coolwhite"]
    whi = R["white"]
    stl = R["steel"]
    dkw = R["darkwood"]

    _draw_flagpole_base_and_mast(c, "serpent", cwh[5])

    # 3/4 Top silver-bound gaff crossbar (x=6..14, y=6..7)
    c.hline(6, 14, 6, stl[1])
    c.hline(6, 14, 7, cwh[5])
    c.px(14, 7, whi[6])

    # Fluttering Tapered Emerald-and-Silver Triangular/Pointed Stadium Pennant (x=6..15, y=8..35)
    for y in range(8, 36):
        # Smooth S-curve wave down to a sharp silver-tasseled serpent tail point
        wave = 1 if (11 <= y <= 16 or 23 <= y <= 29) else 0
        span = max(2, 9 - max(0, (y - 16) * 7 // 19))
        x0 = 6 + (1 if y >= 31 else 0)
        x1 = min(15, x0 + span - 1 + wave)

        for x in range(x0, x1 + 1):
            if x == x1:
                c.px(x, y, grn[0])
            elif x == x0 or (x == x1 - 1 and span >= 4):
                c.px(x, y, cwh[5] if y < 26 else cwh[4])  # silver border trim
            else:
                tone = 3 if ((y // 5 + wave) % 2 == 0) else 2
                if x == x0 + 1:
                    tone += 1
                c.px(x, y, grn[tone])

    # Gleaming Silver Coiled-Serpent 'S' Crest in upper emerald field (y=10..17)
    for sx, sy, sc in [
        (9, 10, whi[6]), (10, 10, whi[6]), (11, 10, cwh[4]),
        (8, 11, whi[6]), (9, 11, cwh[4]),
        (9, 12, whi[6]), (10, 12, cwh[5]),
        (11, 13, whi[6]), (12, 13, cwh[4]),
        (11, 14, cwh[5]), (12, 14, stl[4]),
        (8, 15, cwh[5]), (9, 15, whi[6]), (10, 15, cwh[4]),
    ]:
        c.px(sx, sy, sc)

    # Silver diamond band & diagonal stripe accents (y=20..25)
    for sx, sy, sc in [
        (9, 19, whi[6]), (8, 20, whi[6]), (9, 20, grn[4]), (10, 20, cwh[5]),
        (9, 21, cwh[4]),
        (8, 24, whi[6]), (9, 25, cwh[5]), (10, 26, stl[4]),
    ]:
        c.px(sx, sy, sc)

    # Silver tail drop tassel at bottom tip
    c.px(8, 35, whi[6])
    c.px(8, 36, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w03-st-banner-blu (1x3 = 16x48, Class A)
# Tall wooden stadium flagpole flying a bold sapphire-and-bronze pennant.
# ---------------------------------------------------------------------------
def make_banner_blu() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    blu = R["blue"]
    nav = R["navy"]
    org = R["orange"]
    ced = R["cedar"]
    yel = R["yellow"]
    whi = R["white"]
    dkw = R["darkwood"]

    _draw_flagpole_base_and_mast(c, "eagle", org[4])

    # 3/4 Top bronze-bound crossbar arm (x=6..14, y=6..7)
    c.hline(6, 14, 6, dkw[1])
    c.hline(6, 14, 7, org[4])
    c.px(14, 7, yel[5])

    # Fluttering Sapphire-and-Bronze Asymmetric Wing-Cut Heraldic Banner (x=6..15, y=8..34)
    for y in range(8, 35):
        wave = 1 if (10 <= y <= 14 or 21 <= y <= 26) else 0
        x0 = 6
        # Wing-feather stepped diagonal tail from y=25..34 (longer outer right streamer)
        if y < 25:
            x1 = min(15, 13 + wave)
        else:
            x1 = min(15, 14 - (y - 25) // 3)

        for x in range(x0, x1 + 1):
            # Asymmetric inner notch creating soaring wing-tail silhouette
            if y >= 28 and x <= 7 + (y - 28) // 2:
                continue
            if x == x1:
                c.px(x, y, nav[0])
            elif x == x0 or x == x1 - 1:
                c.px(x, y, org[4] if y < 26 else org[3])  # warm bronze trim
            else:
                tone = 4 if ((y // 4 + wave) % 2 == 0) else 3
                if x == x0 + 1:
                    tone = 5
                c.px(x, y, blu[tone])

    # Soaring Bronze Eagle-Wing Emblem in upper sapphire field (y=10..16)
    for ex, ey, ec in [
        (11, 10, yel[5]), (12, 10, org[4]),
        (9, 11, yel[5]), (10, 11, org[5]), (11, 11, org[4]),
        (8, 12, yel[4]), (9, 12, org[4]), (10, 12, org[3]), (12, 12, org[4]),
        (8, 13, org[4]), (9, 13, yel[5]), (11, 13, org[3]),
        (9, 14, org[4]), (10, 14, ced[5]),
    ]:
        c.px(ex, ey, ec)

    # Twin horizontal/wave Bronze Bars across mid-lower banner (y=18..19 and y=22..23)
    for by in (18, 22):
        c.hline(7, 12, by, org[4])
        c.px(8, by, yel[5])
        c.px(9, by, yel[5])
        c.hline(7, 12, by + 1, org[2])

    # Bronze tassel bead at wing-tail tip
    c.px(11, 34, yel[4])
    c.px(11, 35, org[4])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w03-st-banner-ylw (1x3 = 16x48, Class A)
# Tall wooden stadium flagpole flying a bold gold-and-black pennant.
# ---------------------------------------------------------------------------
def make_banner_ylw() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    yel = R["yellow"]
    org = R["orange"]
    kur = R["kuro"]
    whi = R["white"]
    dkw = R["darkwood"]

    _draw_flagpole_base_and_mast(c, "badger", yel[4])

    # 3/4 Top charcoal-iron & brass gaff arm (x=6..14, y=6..7)
    c.hline(6, 14, 6, kur[0])
    c.hline(6, 14, 7, yel[4])
    c.px(14, 7, yel[5])

    # Fluttering Gold-and-Charcoal Rounded-Shield & Twin-Ribbon Stadium Banner (x=6..15, y=8..35)
    for y in range(8, 35):
        wave = 1 if (14 <= y <= 19 or 27 <= y <= 32) else 0
        x0 = 6
        x1 = min(15, (13 if y < 26 else 12) + wave)

        for x in range(x0, x1 + 1):
            # Split twin-ribbon tails below y=28
            if y >= 28 and x in (9, 10):
                continue
            if x == x1:
                c.px(x, y, kur[0])  # deep charcoal contour (strictly #14121f, zero #000000!)
            elif x == x0 or x == x1 - 1:
                c.px(x, y, kur[2])  # charcoal border piping
            else:
                # Diagonal black-and-gold stadium stripes below y=18
                if y >= 18 and y <= 26 and ((x + y) % 4 in (0, 1)):
                    c.px(x, y, kur[2] if x == x0 + 1 else kur[1])
                else:
                    tone = 4 if ((y // 4 + wave) % 2 == 0) else 3
                    if x == x0 + 1:
                        tone = 5
                    c.px(x, y, yel[tone])

    # Charcoal-and-White Badger Stripe Shield Crest in upper golden field (y=10..15)
    for bx, by, bc in [
        (8, 10, kur[1]), (9, 10, whi[6]), (10, 10, kur[1]), (11, 10, whi[5]), (12, 10, kur[1]),
        (8, 11, kur[2]), (9, 11, whi[6]), (10, 11, kur[0]), (11, 11, whi[5]), (12, 11, kur[1]),
        (8, 12, kur[1]), (9, 12, kur[2]), (10, 12, whi[6]), (11, 12, kur[1]), (12, 12, kur[0]),
        (9, 13, kur[1]), (10, 13, kur[0]), (11, 13, kur[1]),
        (10, 14, org[3]),
    ]:
        c.px(bx, by, bc)

    # Gold & charcoal fringe tips on twin ribbons
    c.px(7, 35, yel[5])
    c.px(8, 35, kur[1])
    c.px(12, 35, yel[4])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w03-st-locker (3x3 = 48x48, Class A)
# Row of slatted oak team lockers storing broomsticks, pads, and folded
# team robes.
# ---------------------------------------------------------------------------
def make_locker() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    strw = R["straw"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    whi = R["white"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow under locker cabinet & leaning outer broomstick
    c.rect(4, 45, 46, 46, asp[0])
    c.hline(5, 45, 47, asp[1])

    # --- Main 3-Bay Oak Locker Cabinet Body (x=2..41, y=5..45) ---
    c.rect(2, 5, 41, 43, dkw[0])

    # Carved short oak feet at left, mid-left, mid-right, right (y=43..45, open air gap between feet!)
    for fx in (3, 15, 28, 38):
        c.rect(fx, 43, fx + 2, 45, dkw[0])
        c.px(fx + 1, 43, ced[3])
        c.px(fx + 1, 44, wod[2])

    # 1) Prominent 3/4 Flat Oak Cabinet Top Plane (y=6..14 -> 9px deep + top gear = 27% top plane!)
    c.rect(3, 6, 40, 13, ced[4])
    c.hline(3, 40, 6, wod[3])     # rear bevel
    # Wood plank seams across top surface
    for py in (8, 11):
        c.hline(3, 40, py, ced[3])
    c.hline(3, 40, 13, ced[6])    # crisp sunlit front cornice lip
    c.hline(3, 40, 14, wod[2])    # cornice molding fascia
    c.hline(3, 40, 15, dkw[0])    # 1px cornice overhang shadow

    # Gear Stored on 3/4 Locker Roof Top:
    # (a) Dimpled Crimson Leather Quaffle Ball resting on wood ring (x=6..12, y=2..9)
    c.rect(6, 7, 12, 9, dkw[1])   # cast shadow on cabinet top
    c.ellipse(8.8, 5.2, 3.2, 3.0, red[1])
    c.ellipse(8.5, 4.9, 2.5, 2.3, red[3])
    c.px(7, 3, red[5])            # sunlit leather highlight
    c.px(8, 3, red[5])
    c.px(8, 4, red[4])
    c.px(10, 5, red[2])           # grip seam dimple
    # (b) Strapped Leather Bludger Trunk Box on right of cabinet top (x=25..37, y=3..10)
    c.rect(25, 3, 37, 10, dkw[0])
    c.rect(26, 4, 36, 6, cha[5])  # box 3/4 lid top
    c.hline(26, 36, 6, cha[6])
    c.rect(26, 7, 36, 9, cha[3])  # box front face
    # Brass buckle straps across Bludger box
    for sx in (28, 34):
        c.vline(sx, 4, 9, yel[4])
        c.px(sx, 7, yel[5])

    # --- Front Elevation: 3 Oak Locker Bays (y=16..42) ---
    # Structural vertical oak stiles at x=3..4, 15..16, 28..29, 39..40
    for sx in (3, 15, 28, 39):
        c.rect(sx, 16, sx + 1, 42, wod[3])
        c.vline(sx, 16, 42, ced[4])
    # Bottom oak plinth rail (y=41..42)
    c.hline(3, 40, 41, ced[4])
    c.hline(3, 40, 42, wod[2])

    # BAY 1 (Left, x=5..14, y=16..40): Closed Slatted Oak Locker Door
    c.rect(5, 16, 14, 40, wod[4])
    c.vline(5, 16, 40, ced[5])    # sunlit door stile
    c.vline(14, 16, 40, dkw[2])   # door gap shadow
    # Brass player number plaque ("07") at y=18..20
    c.rect(8, 18, 11, 20, yel[4])
    c.px(8, 18, yel[5])
    c.px(9, 19, dkw[1])
    c.px(10, 19, dkw[1])
    # Upper & lower oak ventilation louvers
    for ly in (22, 24, 26, 34, 36, 38):
        c.hline(6, 13, ly, dkw[1])
        c.hline(6, 13, ly + 1, ced[4])
    # Brass door latch handle on right of Bay 1 door
    c.rect(12, 29, 13, 31, yel[4])
    c.px(12, 29, yel[5])
    # Small red house pennant sticker on door middle
    c.rect(7, 29, 9, 31, red[4])
    c.px(7, 29, yel[5])

    # BAY 2 (Center, x=17..27, y=16..40): Open Locker Revealing Broomstick, Robes & Pads!
    c.rect(17, 16, 27, 40, dkw[1])
    c.rect(18, 16, 26, 39, dkw[0])  # deep recessed locker shadow
    # Upper cubby shelf (y=21..22) holding neatly folded Crimson & Gold team robes (y=17..20)
    c.hline(17, 27, 21, ced[4])
    c.hline(17, 27, 22, wod[2])
    c.rect(18, 18, 25, 20, red[3])
    c.hline(18, 25, 18, red[4])
    c.hline(18, 25, 19, yel[4])     # gold team stripe on folded robe
    c.rect(19, 16, 24, 17, cre[5])  # folded cream undershirt / towel on top
    # Leather shin/arm protective pads hanging on left hook (x=18..21, y=25..33)
    c.px(19, 24, stl[4])            # iron coat hook
    c.rect(18, 25, 21, 32, cha[3])
    c.vline(18, 25, 32, cha[5])
    for py in (27, 29, 31):
        c.hline(18, 21, py, cha[2])
        c.px(20, py, yel[4])        # brass pad buckles
    # Polished Racing Broomstick standing inside right side of Bay 2 (x=23..26, y=23..39)
    c.vline(24, 23, 32, ced[5])     # sleek broom shaft
    c.vline(25, 23, 32, wod[3])
    c.hline(23, 26, 33, yel[4])     # upper brass tail binding
    # Bound golden-twig broom tail (y=34..39)
    c.rect(23, 34, 26, 38, strw[2])
    c.vline(23, 34, 38, strw[4])
    c.vline(24, 34, 39, strw[3])
    c.px(25, 39, strw[1])
    c.hline(23, 26, 36, yel[3])     # lower brass tail band
    # Locker floor sill
    c.hline(17, 27, 40, ced[4])

    # BAY 3 (Right, x=30..38, y=16..40): Half-Door Gear Cubby + Buckled Flying Boots
    # Upper closed louvered gear door (y=16..27)
    c.rect(30, 16, 38, 27, wod[4])
    c.vline(30, 16, 27, ced[5])
    c.rect(33, 18, 35, 20, yel[4])  # brass plaque
    for ly in (22, 24):
        c.hline(31, 37, ly, dkw[1])
        c.hline(31, 37, ly + 1, ced[4])
    c.hline(30, 38, 27, dkw[1])
    c.hline(30, 38, 28, ced[4])     # middle cubby shelf
    # Lower open boot cubby (y=29..40) with pair of brown leather flying boots
    c.rect(30, 29, 38, 39, dkw[0])
    for bx in (31, 35):
        c.rect(bx, 33, bx + 2, 39, cha[3])
        c.vline(bx, 33, 39, cha[5])
        c.px(bx + 2, 38, cha[4])    # boot toe
        c.px(bx + 1, 35, yel[4])    # brass ankle buckle
    c.hline(30, 38, 40, ced[4])

    # --- Extra Racing Broomstick Leaning Against Outer Right Side (x=41..46, y=15..45) ---
    # Breaks rectangular cabinet silhouette with crisp diagonal wizard-sport storytelling!
    for step in range(18):
        bx = 41 + (step * 3) // 17
        by = 15 + step
        c.px(bx, by, ced[5])
        c.px(bx + 1, by, wod[2])
    # Flared twig broom tail resting on floor at x=42..46, y=33..45
    c.hline(43, 45, 33, yel[4])  # brass collar
    for ty in range(34, 45):
        half_w = 2 if ty < 42 else 1
        cx_t = 44
        for tx in range(cx_t - half_w, cx_t + half_w + 1):
            if tx == cx_t - half_w:
                c.px(tx, ty, strw[4])
            elif tx == cx_t + half_w:
                c.px(tx, ty, dkw[1])
            else:
                c.px(tx, ty, strw[3] if (tx + ty) % 2 == 0 else strw[2])
    c.hline(43, 45, 37, yel[3])  # lower brass binding ring

    return c


# ---------------------------------------------------------------------------
# 8. wz-w03-st-team-bench (4x2 = 64x32, Class A)
# Long covered timber sideline team bench with water jug and spare beater bats.
# ---------------------------------------------------------------------------
def make_team_bench() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    kaw = R["kawara"]
    ibu = R["ibushi"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    til = R["tile"]
    gls = R["glass"]
    whi = R["white"]
    cre = R["cream"]
    stl = R["steel"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadow beneath dugout bench & beater-bat rack
    c.rect(4, 28, 62, 30, asp[0])

    # --- 1) Covered Dugout Backrest & Side Timber Frame (x=3..54, y=11..28) ---
    c.rect(3, 11, 54, 25, dkw[0])
    # Slatted dark-oak windbreak back wall inside shelter (x=5..52, y=12..19)
    c.rect(5, 12, 52, 19, wod[2])
    c.hline(5, 52, 12, dkw[0])  # deep eave shadow
    c.hline(5, 52, 13, dkw[1])
    for sy in (15, 17):
        c.hline(5, 52, sy, dkw[1])
        c.hline(5, 52, sy + 1, wod[3])
    # Vertical support posts (left x=3..5, center x=28..29, right x=52..54)
    for px0, pw in ((3, 3), (28, 2), (52, 3)):
        c.rect(px0, 12, px0 + pw - 1, 28, dkw[0])
        c.vline(px0 + 1, 12, 27, ced[4])
        if pw == 3:
            c.vline(px0 + 2, 12, 27, wod[2])

    # --- 2) Long 3/4 Slatted Oak Sideline Bench Seat (x=4..53, y=19..28) ---
    # 5px visible 3/4 flat plank seat plane (y=19..23)
    c.rect(4, 19, 53, 24, dkw[0])
    c.rect(5, 20, 52, 22, ced[4])
    c.hline(5, 52, 21, wod[3])   # lengthwise seat plank gap
    c.hline(5, 52, 23, ced[6])   # bright sunlit front edge of bench seat!
    c.hline(5, 52, 24, wod[2])   # front seat apron
    # Bench timber legs & stretcher rail (y=25..29)
    for lx in (6, 19, 36, 49):
        c.rect(lx, 25, lx + 2, 29, dkw[0])
        c.vline(lx + 1, 25, 28, ced[3])

    # Props on Bench Seat:
    # (a) Ceramic & Copper Team Water Jug Cooler + Tin Cups on Left (x=8..18, y=13..22)
    c.rect(8, 14, 14, 22, til[0])
    c.rect(9, 14, 13, 15, whi[6])   # white ceramic lid 3/4 top
    c.px(11, 13, yel[5])            # brass lid knob
    c.rect(9, 16, 13, 21, gls[4])   # glazed blue-cyan water jug body
    c.vline(9, 16, 21, gls[6])      # sunlit left highlight
    c.hline(9, 13, 18, yel[4])      # brass band around jug
    c.px(11, 20, yel[5])            # front brass tap spigot
    c.px(11, 21, gls[5])
    # Two stacked tin drinking cups next to jug (x=16..18, y=19..21)
    c.rect(16, 19, 18, 21, stl[2])
    c.hline(16, 17, 19, whi[6])
    c.px(16, 20, stl[5])

    # (b) Draped Crimson-and-Gold Player Towel / Warmup Cloak over Mid-Right Seat (x=33..41, y=19..26)
    c.rect(33, 19, 41, 25, red[1])
    c.rect(34, 19, 40, 22, red[4])  # top plane across seat
    c.hline(34, 40, 20, yel[4])     # gold trim stripe
    c.rect(34, 23, 40, 25, red[3])  # hanging front fold over bench edge
    c.hline(34, 40, 25, yel[4])

    # --- 3) Prominent 3/4 Sloped Timber-and-Slate Dugout Shelter Roof (x=2..55, y=2..11) ---
    # 10px deep 3/4 top plane (~32% of sprite height!)
    c.rect(2, 2, 55, 11, dkw[0])
    # Top oak ridge beam (y=2..3)
    c.hline(3, 54, 2, wod[2])
    c.hline(3, 54, 3, ced[5])
    # Weatherproofed slate-and-timber roof deck (y=4..9)
    for ry in range(4, 10):
        tone = 4 if ry <= 5 else (3 if ry <= 7 else 2)
        c.hline(3, 54, ry, kaw[tone])
        # Cedar gable bargeboards at left & right edges
        c.px(3, ry, ced[5])
        c.px(4, ry, ced[3])
        c.px(53, ry, ced[3])
        c.px(54, ry, wod[2])
    # Timber batten ribs & iron straps across roof top every 8px
    for rx_rib in range(10, 50, 8):
        c.vline(rx_rib, 4, 9, ibu[5])
        c.vline(rx_rib + 1, 4, 9, kaw[1])
    c.hline(5, 52, 7, kaw[1])  # horizontal shingle overlap seam
    # Sunlit front cedar fascia & brass gutter drip (y=10..11)
    c.hline(3, 54, 10, ced[5])
    c.hline(3, 54, 11, wod[2])

    # --- 4) Spare Beater Bats Rack at Right End of Bench (x=55..62, y=13..29) ---
    # Open oak side-crate / bat stand attached to right post (x=55..61, y=20..28)
    c.rect(55, 20, 61, 28, dkw[0])
    c.rect(56, 21, 60, 22, dkw[1])  # open 3/4 crate mouth
    c.rect(56, 23, 60, 27, wod[3])  # crate front planks
    c.hline(56, 60, 25, stl[3])     # iron hoop strap

    # Two heavy club-shaped dark-ash Quidditch Beater Bats leaning out of crate!
    # Bat 1 (upright-left, x=56..58, y=13..22): thick club barrel at top, taped grip below
    c.rect(56, 13, 58, 18, dkw[1])
    c.vline(56, 14, 17, cha[5])     # sunlit polished ash club barrel
    c.vline(57, 13, 18, cha[3])
    c.hline(56, 58, 15, yel[4])     # brass reinforcement band on bat barrel!
    c.vline(57, 19, 22, cre[5])     # white/cream leather grip tape
    # Bat 2 (angled right, x=59..62, y=14..22)
    for dy in range(6):
        bx = 61 - (dy // 3)
        by = 14 + dy
        c.px(bx - 1, by, cha[4])
        c.px(bx, by, cha[2])
        c.px(bx + 1, by, dkw[0])
    c.hline(60, 61, 16, yel[4])     # brass barrel band
    c.px(59, 20, cre[5])
    c.px(59, 21, cre[4])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w03-st-chalk-box (2x2 = 32x32, Class A)
# Two-wheeled wooden field line-marker cart filled with white chalk powder.
# ---------------------------------------------------------------------------
def make_chalk_box() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    stl = R["steel"]
    yel = R["yellow"]
    lwn = R["lawn"]
    asp = R["asphalt"]

    # Ground contact shadow + fresh white chalk test streak under marker wheel!
    c.rect(7, 27, 29, 29, asp[0])
    # Freshly laid crisp white chalk line trail behind/under dispenser (x=4..16, y=26..27)
    c.hline(3, 15, 27, whi[5])
    c.hline(4, 14, 26, cwh[4])
    c.px(3, 26, lwn[3])
    c.px(9, 28, cwh[3])

    # --- Rear Wheel (partially visible behind hopper at x=9..16, y=15..22) ---
    c.ellipse(12.5, 19.0, 3.5, 3.5, stl[1])
    c.ellipse(12.5, 19.0, 2.3, 2.3, wod[2])

    # --- Twin Angled Oak Push-Handles extending Up-Left (x=1..11, y=3..13) ---
    # Upper handle grip bar connecting twin shafts (x=2..6, y=3..6)
    c.line(2, 5, 5, 3, dkw[1])
    c.line(2, 6, 6, 4, ced[5])
    # Rear shaft (upper, from (5,3) to (11,9))
    for i in range(7):
        c.px(5 + i, 3 + i, ced[4])
        c.px(5 + i, 4 + i, wod[2])
    # Front shaft (lower, from (2,6) to (10,13))
    for i in range(9):
        hx = 2 + i
        hy = 6 + (i * 7) // 8
        c.px(hx, hy - 1, dkw[1])
        c.px(hx, hy, ced[5])
        c.px(hx, hy + 1, wod[3])

    # Front Wooden Support Kickstand Leg on Right (x=25..27, y=20..28)
    c.rect(25, 20, 27, 28, dkw[0])
    c.vline(26, 21, 27, ced[4])
    c.hline(25, 27, 27, stl[3])  # iron foot shoe

    # --- 3/4 Open Wooden Chalk Hopper Box (x=9..27, y=7..22) ---
    c.rect(9, 7, 27, 22, dkw[0])

    # 1) Wide 3/4 Open Top Rim & Brimming White Chalk Powder Mound (y=7..14 -> 8px top plane!)
    # Oak hopper rim frame
    c.rect(10, 8, 26, 14, ced[4])
    c.hline(10, 26, 8, wod[3])
    # Interior brimming mound of bright white pitch-marking chalk powder (x=11..25, y=7..13)
    c.rect(11, 9, 25, 13, cwh[4])
    c.ellipse(18.0, 10.2, 6.8, 3.2, whi[5])
    c.ellipse(17.2, 9.6, 4.8, 2.4, whi[6])  # bright sunlit chalk peak!
    c.px(14, 8, whi[6])
    c.px(19, 8, whi[6])
    c.px(22, 11, cwh[3])
    # Small brass hand scoop tucked into the chalk mound on top-right (x=20..24, y=7..10)
    c.rect(21, 8, 23, 9, yel[4])
    c.px(21, 8, yel[5])
    c.px(24, 7, wod[4])  # wooden scoop handle

    # Sunlit front oak rim lip of hopper (y=14)
    c.hline(10, 26, 14, ced[6])

    # 2) Hopper Sloped Front Oak Plank Elevation & Iron Corner Straps (y=15..21)
    c.rect(10, 15, 26, 21, wod[4])
    c.hline(10, 26, 15, ced[4])
    c.hline(10, 26, 18, dkw[2])  # horizontal plank seam
    c.hline(10, 26, 19, ced[3])
    # Wrought-iron corner straps & rivets
    for sx in (10, 25):
        c.vline(sx, 14, 21, stl[2])
        c.px(sx, 15, stl[5])
        c.px(sx, 20, stl[4])
    # Powdery white chalk dust smudges spilled on front oak planks!
    for cx_d, cy_d, cc in [
        (14, 15, whi[6]), (15, 15, whi[5]), (15, 16, cwh[4]),
        (19, 15, whi[5]), (22, 17, cwh[4]), (23, 20, whi[5]),
    ]:
        c.px(cx_d, cy_d, cc)

    # Bottom chalk-dispensing chute roller under hopper (x=13..18, y=22..25)
    c.rect(13, 22, 17, 25, stl[2])
    c.rect(14, 23, 16, 25, whi[6])  # chalk-coated transfer roller

    # --- Prominent Front Iron-Rimmed Spoked Wheel (x=14..24, y=18..28) ---
    # Outer dark-iron tire rim
    c.ellipse(19.0, 23.0, 5.2, 5.2, stl[0])
    c.ellipse(19.0, 23.0, 4.3, 4.3, stl[4])
    # Carve dark wheel interior between spokes, then draw oak rim & spokes
    c.ellipse(19.0, 23.0, 3.3, 3.3, dkw[1])
    # Oak inner wheel felloe & 4 spokes
    c.hline(16, 22, 23, ced[4])
    c.vline(19, 20, 26, ced[4])
    c.px(17, 21, ced[5])
    c.px(21, 25, wod[3])
    c.px(21, 21, ced[3])
    c.px(17, 25, wod[3])
    # Gleaming brass axle hubcap at center (19, 23)
    c.rect(18, 22, 20, 24, yel[3])
    c.px(19, 23, yel[5])
    c.px(18, 22, yel[4])
    # White chalk dust coating bottom tread of tire!
    c.hline(17, 21, 28, whi[5])
    c.px(16, 27, cwh[4])
    c.px(22, 27, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w03-st-pitch-ln (3x3 = 48x48, Class C, decal=True)
# Walkable crisp white chalk center-circle marking for a grass Quidditch pitch.
# ---------------------------------------------------------------------------
def make_pitch_ln() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]
    lwn = R["lawn"]
    mos = R["moss"]

    # Flat walkable pitch decal (formClass=C): ZERO vertical walls, ZERO drop shadows.
    # Transparent exterior & interior grass spaces so underlying pitch grass tiles show
    # seamlessly, with crisp lime-chalk lines + subtle grass-blade chalk feathering!
    cx, cy = 23.5, 23.5
    # Slightly foreshortened 3/4 pitch circle (rx=20.2, ry=18.2)
    rx_out, ry_out = 20.2, 18.2
    rx_in, ry_in = 6.8, 6.2

    for y in range(48):
        for x in range(48):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy) / ry_out
            dist_o = math.sqrt(dx_o * dx_o + dy_o * dy_o)

            dx_i = (x - cx) / rx_in
            dy_i = (y - cy) / ry_in
            dist_i = math.sqrt(dx_i * dx_i + dy_i * dy_i)

            # deterministic turf/chalk grain hash
            h = ((x * 37) ^ (y * 73) ^ (x * y * 11)) & 15

            # 1) Outer Center-Circle Chalk Ring (dist_o in ~0.88..1.03)
            if 0.90 <= dist_o <= 1.00:
                c.px(x, y, whi[6] if h < 10 else whi[5])
            elif 0.86 <= dist_o < 0.90 or 1.00 < dist_o <= 1.04:
                if h < 7:
                    c.px(x, y, cwh[4] if h < 4 else whi[4])
                elif h < 11:
                    c.px(x, y, mos[4] if h % 2 == 0 else lwn[4])

            # 2) Horizontal Pitch Halfway Chalk Line spanning x=0..47 at y=22..25
            #    (gracefully interrupted inside the inner release ring so center emblem reads crisp!)
            if dist_i > 1.06:
                if y in (23, 24):
                    c.px(x, y, whi[6] if (x + y) % 3 != 0 else whi[5])
                elif y in (22, 25):
                    if h < 6:
                        c.px(x, y, cwh[4])
                    elif h < 9:
                        c.px(x, y, lwn[3] if y == 25 else mos[4])

            # 3) Inner Quidditch Referee Release Ring (dist_i in ~0.76..1.04)
            if 0.80 <= dist_i <= 1.00:
                c.px(x, y, whi[6] if h < 11 else cre[6])
            elif 0.72 <= dist_i < 0.80 or 1.00 < dist_i <= 1.07:
                if h < 6:
                    c.px(x, y, cwh[4])
                elif h < 9:
                    c.px(x, y, mos[4])

    # 4) Four Cardinal Chalk Alignment Ticks around outer/inner circle (N, S, E, W)
    # Top & bottom vertical alignment ticks inside circle
    for ty in (7, 8, 39, 40):
        c.px(23, ty, whi[5])
        c.px(24, ty, whi[6])
    # Diagonal Quidditch quadrant cross-ticks radiating gently from inner ring
    for sign_x in (-1, 1):
        for sign_y in (-1, 1):
            for step in (6, 7):
                tx = int(round(cx + sign_x * step * 0.85))
                ty = int(round(cy + sign_y * step * 0.78))
                c.px(tx, ty, cwh[5])

    # 5) Crisp Central Chalk Kickoff / Ball-Release Spot at (22..25, 22..25)
    c.ellipse(23.5, 23.5, 2.3, 2.1, cwh[4])
    c.ellipse(23.5, 23.5, 1.6, 1.5, whi[6])
    c.px(23, 23, cre[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w03-st-scoreboard", 4, 3, "Class A", make_scoreboard),
    ("wz-w03-st-commentary", 3, 3, "Class A", make_commentary),
    ("wz-w03-st-banner-red", 1, 3, "Class A", make_banner_red),
    ("wz-w03-st-banner-grn", 1, 3, "Class A", make_banner_grn),
    ("wz-w03-st-banner-blu", 1, 3, "Class A", make_banner_blu),
    ("wz-w03-st-banner-ylw", 1, 3, "Class A", make_banner_ylw),
    ("wz-w03-st-locker", 3, 3, "Class A", make_locker),
    ("wz-w03-st-team-bench", 4, 2, "Class A", make_team_bench),
    ("wz-w03-st-chalk-box", 2, 2, "Class A", make_chalk_box),
    ("wz-w03-st-pitch-ln", 3, 3, "Class C (decal)", make_pitch_ln),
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
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wizarding World W03 - Batch w03_b05 Quidditch Stadium, Lockers, House Pennants & Bench (4x QA + 1x | fable-city.json)",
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

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("wz-w03-", "")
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
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
