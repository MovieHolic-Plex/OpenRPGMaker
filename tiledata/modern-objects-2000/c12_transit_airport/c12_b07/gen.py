#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c12_b07.

Theme: 여객선 터미널·선착장·마리나·케이블카 10종 (Harbor Ferry, Pier, Marina & Cable Car)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0).
Perspective: Form-Class A/B/C physical-depth 3/4 orthographic top-down.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_ramps(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps(PALETTE_PATH)
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Strict pixel-level RGBA canvas helper (binary alpha, locked palette)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx if rx > 0 else 0
                dy = (y - cy) / ry if ry > 0 else 0
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        """Paint ground shadow only on currently transparent pixels."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.px[x, y] = c

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx if rx > 0 else 0
                dy = (y - cy) / ry if ry > 0 else 0
                if dx * dx + dy * dy <= 1.0 and self.px[x, y][3] == 0:
                    self.px[x, y] = c


# ---------------------------------------------------------------------------
# 1. mo2k-c12-ferry-bollard-hd (2x2 = 32x32, Class C)
# Heavy weathered yellow-iron harbor dock mooring bollard wrapped with thick coiled hemp hawser rope
# ---------------------------------------------------------------------------
def gen_ferry_bollard_hd() -> Image.Image:
    c = Canvas(32, 32)
    yel = R["yellow"]
    org = R["orange"]
    stl = R["steel"]
    strw = R["straw"]
    crm = R["cream"]
    wd = R["wood"]
    pav = R["pavement"]

    # Ground contact shadow (bottom-right)
    c.shadow_ellipse(17.5, 27.0, 12.0, 3.8, pav[0])
    c.shadow_ellipse(23.5, 25.5, 6.5, 3.5, pav[0])

    # Heavy bolted cast-iron dock mounting baseplate (3/4 slab: x=3..22, y=21..28)
    # Top plane of baseplate (y=21..25)
    c.rect(4, 21, 21, 25, stl[3])
    c.hline(4, 21, 20, stl[1])
    c.vline(3, 21, 26, stl[1])
    c.vline(22, 21, 26, stl[0])
    c.hline(4, 21, 21, stl[4])
    c.rect(5, 22, 12, 24, stl[4])
    # Front vertical lip of baseplate (y=26..28)
    c.hline(4, 21, 26, stl[5])
    c.hline(4, 21, 27, stl[2])
    c.hline(4, 21, 28, stl[0])
    c.set(3, 27, stl[0])
    c.set(22, 27, stl[0])
    # 4 corner anchor bolts
    for bx, by in [(5, 22), (20, 22), (5, 25), (19, 25)]:
        c.set(bx, by, stl[5])
        c.set(bx + 1, by, stl[1])

    # Cylindrical yellow-iron bollard waist/column (x=8..17, y=10..24)
    cyl_cols = [yel[0], yel[2], yel[4], yel[5], yel[4], yel[3], yel[3], yel[2], yel[1], yel[0]]
    for i, x in enumerate(range(8, 18)):
        c.vline(x, 9, 23, cyl_cols[i])
    # Base collar flare of bollard (x=7..18, y=22..24)
    c.hline(8, 17, 24, yel[0])
    c.set(7, 23, yel[0])
    c.set(18, 23, yel[0])
    for i, x in enumerate(range(8, 18)):
        c.set(x, 23, cyl_cols[i])
    # Weathered harbor rust specks on lower yellow iron
    for rx, ry, rc in [(9, 21, org[2]), (10, 22, org[1]), (15, 22, org[1]), (16, 20, org[1]), (13, 23, org[2])]:
        c.set(rx, ry, rc)

    # Thick twin mooring horns sticking out left & right under mushroom cap (y=8..12)
    # Left horn (x=4..8, y=9..12)
    c.rect(5, 9, 8, 11, yel[3])
    c.hline(5, 7, 8, yel[0])
    c.hline(5, 7, 9, yel[5])
    c.hline(5, 7, 12, yel[0])
    c.vline(4, 9, 11, yel[0])
    # Right horn (x=17..21, y=9..12)
    c.rect(17, 9, 20, 11, yel[2])
    c.hline(18, 20, 8, yel[0])
    c.hline(18, 19, 9, yel[4])
    c.hline(18, 20, 12, yel[0])
    c.vline(21, 9, 11, yel[0])

    # Heavy mushroom bollard cap with crisp 3/4 elliptical top plane (cx=12.5, cy=6.5, rx=6.2, ry=3.5)
    c.ellipse(12.5, 7.5, 6.4, 3.6, yel[0])
    c.ellipse(12.5, 7.2, 5.6, 2.9, yel[2])
    # Elliptical sunlit top face (5px tall: y=4..8)
    c.ellipse(12.5, 6.2, 5.5, 2.7, yel[4])
    c.ellipse(11.8, 5.8, 3.8, 1.8, yel[5])
    # Rim outline & front lip highlight
    for x in range(8, 18):
        if c.get(x, 3) == CLEAR and c.get(x, 4) != CLEAR:
            c.set(x, 3, yel[0])
    c.hline(9, 15, 8, yel[3])
    c.hline(9, 16, 9, org[1])  # under-cap eave shadow
    c.set(14, 6, org[2])  # slight weathered chip on top

    # Thick braided hemp hawser rope wrapped twice around bollard waist (y=13..20)
    # Upper rope loop (y=13..16, x=6..19)
    for y, col in [(13, strw[0]), (14, crm[4]), (15, strw[3]), (16, wd[1])]:
        c.hline(7, 18, y, col)
    c.vline(6, 14, 15, strw[0])
    c.vline(19, 14, 15, strw[0])
    c.set(7, 14, strw[2])
    c.set(18, 14, strw[2])
    # Diagonal braid twist marks across upper rope
    for bx in range(8, 18, 2):
        c.set(bx, 14, crm[5])
        c.set(bx + 1, 15, strw[1])

    # Lower rope loop crossing slightly downward toward right coil (y=16..19)
    for y, col in [(16, strw[0]), (17, crm[3]), (18, strw[2]), (19, wd[1])]:
        c.hline(7, 19, y, col)
    c.vline(6, 17, 18, strw[0])
    for bx in range(9, 19, 2):
        c.set(bx, 17, crm[4])
        c.set(bx - 1, 18, strw[1])

    # Coiled hawser rope pile on dock at right-front (cx=23.5, cy=23.5)
    c.ellipse(23.5, 24.0, 5.8, 3.8, wd[1])
    c.ellipse(23.5, 23.5, 5.0, 3.1, strw[3])
    c.ellipse(23.2, 23.2, 3.8, 2.2, strw[1])
    c.ellipse(23.3, 23.2, 3.0, 1.6, crm[4])
    c.ellipse(23.3, 23.2, 1.6, 0.9, wd[1])
    # Rope lead connecting bollard wrap to dock coil (x=18..22, y=18..22)
    c.line(18, 17, 23, 20, strw[0])
    c.line(18, 18, 22, 21, crm[4])
    c.line(18, 19, 21, 22, strw[2])
    c.line(18, 20, 21, 23, wd[1])  # crisp underside shadow separating rope from baseplate
    # Braid highlights on coil
    for px, py in [(20, 23), (22, 21), (25, 21), (27, 23), (24, 25), (21, 25)]:
        c.set(px, py, crm[5])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c12-lifebuoy-stand-dk (2x2 = 32x32, Class C)
# Coastal pier white emergency post holding a bright orange-and-white striped life preserver ring and safety throw rope
# ---------------------------------------------------------------------------
def gen_lifebuoy_stand_dk() -> Image.Image:
    c = Canvas(32, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    org = R["orange"]
    red = R["red"]
    yel = R["yellow"]
    stl = R["steel"]
    navy = R["navy"]
    pav = R["pavement"]

    # Ground contact shadow
    c.shadow_ellipse(17.0, 28.0, 8.5, 2.6, pav[0])

    # Bolted steel pier baseplate (x=10..21, y=26..29)
    c.rect(11, 26, 20, 28, stl[3])
    c.hline(11, 20, 25, stl[1])
    c.hline(11, 20, 26, stl[5])
    c.hline(10, 21, 29, stl[0])
    c.vline(10, 26, 28, stl[1])
    c.vline(21, 26, 28, stl[0])
    c.set(12, 27, stl[5])
    c.set(19, 27, stl[5])

    # White coastal emergency post column behind ring (x=13..18, y=7..27)
    post_cols = [cw[0], wh[4], wh[6], wh[5], cw[3], cw[0]]
    for i, x in enumerate(range(13, 19)):
        c.vline(x, 8, 26, post_cols[i])
    # Red warning band near bottom of post
    c.hline(14, 17, 24, red[3])
    c.hline(14, 17, 25, red[2])

    # Top weatherproof red-and-white emergency shelter hood / header sign (x=9..22, y=2..8)
    # 3/4 top hood surface (4px deep: y=2..5)
    c.rect(10, 2, 21, 5, red[3])
    c.hline(10, 21, 2, red[0])
    c.hline(10, 20, 3, red[4])
    c.hline(11, 18, 4, red[5])
    c.vline(9, 3, 8, red[0])
    c.vline(22, 3, 8, red[0])
    # Front fascia plaque (y=6..8) — white safety cross header
    c.hline(10, 21, 6, wh[6])
    c.hline(10, 21, 7, wh[5])
    c.hline(10, 21, 8, cw[0])
    # Red safety cross & navy side ticks on header plaque
    c.set(15, 5, red[3])
    c.set(15, 6, red[3])
    c.hline(14, 16, 7, red[3])
    c.hline(11, 12, 6, navy[3])
    c.hline(19, 20, 6, navy[3])

    # Center hole background: dark recessed post bracket at top of hole + coiled yellow safety throw-rope below!
    c.rect(14, 13, 17, 15, cw[1])
    c.hline(14, 17, 13, stl[1])  # upper ring mounting hook
    # Coiled yellow safety throw rope hanging cleanly in lower half of ring & side hook (x=14..17, y=16..20)
    c.rect(14, 16, 17, 20, yel[3])
    c.vline(14, 16, 20, yel[5])
    c.vline(17, 16, 20, yel[1])
    c.hline(14, 16, 17, yel[5])
    c.hline(14, 16, 19, yel[4])

    # Outer grab-line beckets (white rope loops around 4 diagonal corners of ring)
    for lx, ly in [(8, 12), (23, 12), (8, 21), (23, 21)]:
        c.set(lx, ly, cw[1])
        c.set(lx, ly + (1 if ly < 16 else -1), wh[5])

    # Iconic round orange-and-white striped Life Preserver Ring (cx=15.5, cy=16.5, r_out=7.2, r_in=3.4)
    cx, cy = 15.5, 16.5
    for y in range(9, 25):
        for x in range(8, 24):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if 3.2 <= dist <= 7.3:
                is_outer_edge = dist > 6.35
                is_inner_edge = dist < 4.05
                is_white_band = (abs(dx) <= 1.55) or (abs(dy) <= 1.55)
                lit = (-dx * 0.7 - dy * 0.7) / 7.0
                if is_white_band:
                    if is_outer_edge or is_inner_edge:
                        col = cw[0] if lit < 0.1 else cw[1]
                    else:
                        col = wh[6] if lit > 0.2 else (wh[5] if lit > -0.25 else cw[3])
                else:
                    if is_outer_edge or is_inner_edge:
                        col = org[0] if lit < 0.15 else red[1]
                    else:
                        col = org[5] if lit > 0.35 else (org[4] if lit > 0.0 else (org[3] if lit > -0.35 else org[2]))
                c.set(x, y, col)

    # Coiled yellow safety throw-bag / line hanging on right side bracket (x=22..25, y=19..25)
    c.box(22, 20, 25, 25, yel[0])
    c.rect(23, 21, 24, 24, yel[4])
    c.set(23, 21, yel[5])
    c.set(23, 23, org[3])  # orange throw-bag strap

    # Steel retaining brackets gripping ring at left/right/bottom
    for bx, by in [(8, 16), (23, 16), (15, 23), (16, 23)]:
        c.set(bx, by, stl[4])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c12-ferry-ticket-ksk (3x3 = 48x48, Class A)
# Nautical navy-and-white harbor ferry ticket kiosk with anchor emblem, sailing timetable board, and service window
# ---------------------------------------------------------------------------
def gen_ferry_ticket_ksk() -> Image.Image:
    c = Canvas(48, 48)
    navy = R["navy"]
    blu = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    gls = R["glass"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    stl = R["steel"]
    ced = R["cedar"]
    teal = R["teal"]
    pav = R["pavement"]

    # Ground contact shadow (bottom-right, strictly opaque)
    c.shadow_under(6, 44, 45, 46, pav[0])
    c.shadow_under(43, 20, 45, 45, pav[0])

    # Strict Class A vertical outer bounds: roof overhang x=3..43, booth walls x=4..42 (perfectly vertical!)
    # --- 1. 3/4 Roof Top Plane (y=3..11, 9px deep!) ---
    c.box(3, 3, 43, 12, navy[0])
    # Recessed nautical striped roof deck (y=4..10)
    for x in range(4, 43):
        stripe_navy = ((x - 4) // 4) % 2 == 0
        for y in range(4, 11):
            if stripe_navy:
                col = navy[4] if y <= 5 else (navy[3] if y <= 8 else navy[2])
            else:
                col = wh[6] if y <= 5 else (wh[5] if y <= 8 else cw[4])
            c.set(x, y, col)
    # Roof parapet inner coping border
    c.hline(4, 42, 4, cw[5])
    c.vline(4, 4, 10, cw[5])
    c.vline(42, 4, 10, cw[2])
    # Small marine radar/vent dome on top-left of roof deck (x=8..14, y=5..8)
    c.rect(9, 5, 13, 8, wh[5])
    c.hline(9, 13, 5, wh[6])
    c.hline(9, 13, 8, cw[2])
    c.box(8, 5, 14, 8, stl[2])
    c.hline(9, 12, 6, wh[6])
    # Small brass harbor bell / beacon on right roof (x=35..38, y=5..8)
    c.rect(35, 5, 38, 7, stl[3])
    c.hline(36, 37, 5, yel[5])
    c.hline(36, 37, 6, yel[3])

    # Roof front cornice edge + brass trim + eave shadow
    c.hline(4, 42, 11, wh[6])     # crisp white 1px front roof edge
    c.hline(4, 42, 12, yel[4])    # nautical gold/brass trim band
    c.hline(3, 43, 13, navy[0])   # cornice bottom lip

    # --- 2. Nautical Header Fascia Sign Band (y=14..20, x=4..42) ---
    c.rect(4, 14, 42, 20, navy[2])
    c.hline(4, 42, 14, navy[0])   # eave shadow directly under roof overhang
    c.hline(5, 41, 15, navy[3])
    c.vline(4, 14, 43, navy[0])   # strict vertical left outer wall outline
    c.vline(42, 14, 43, navy[0])  # strict vertical right outer wall outline
    c.hline(5, 41, 20, navy[0])

    # Gold Anchor Emblem on left of header (x=7..13, y=15..19)
    c.set(10, 15, yel[5])
    c.hline(9, 11, 16, yel[4])
    c.vline(10, 15, 19, yel[5])
    c.set(8, 18, yel[4])
    c.set(12, 18, yel[4])
    c.hline(9, 11, 19, yel[4])

    # Crisp pixel lettering "FERRY" (x=16..37, y=15..19)
    glyphs = {
        "F": ["111", "100", "110", "100", "100"],
        "E": ["111", "100", "110", "100", "111"],
        "R": ["110", "101", "110", "101", "101"],
        "Y": ["101", "101", "010", "010", "010"],
    }
    gx = 16
    for ch in "FERRY":
        pat = glyphs[ch]
        for ry, row in enumerate(pat):
            for rx, bit in enumerate(row):
                if bit == "1":
                    c.set(gx + rx + 1, 15 + ry, navy[0])  # 1px drop shadow
                    c.set(gx + rx, 15 + ry, wh[6] if ry < 3 else cw[4])
        gx += 4
    # Mini red-white wave pennant at right of header (x=37..40, y=16..18)
    c.hline(37, 40, 16, red[4])
    c.hline(37, 39, 17, wh[6])
    c.hline(37, 40, 18, blu[4])

    # --- 3. Front Booth Facade (y=21..43, x=4..42) ---
    # White horizontal shipboard clapboard siding
    for y in range(21, 40):
        col = wh[6] if (y % 3 == 0) else (wh[5] if (y % 3 == 1) else cw[3])
        c.hline(5, 41, y, col)
    # Navy corner pilasters (x=5..6 and x=40..41)
    c.rect(5, 21, 6, 42, navy[2])
    c.vline(5, 21, 42, navy[3])
    c.rect(40, 21, 41, 42, navy[1])

    # Left-Center Service Ticket Window (x=9..23, y=22..33)
    c.box(8, 22, 24, 33, navy[1])
    c.rect(9, 23, 23, 32, gls[2])
    # Warm interior ticket booth glow + attendant silhouette & terminal
    c.rect(10, 24, 22, 31, gls[1])
    c.rect(11, 24, 15, 26, yel[3])   # interior warm ceiling lamp glow
    c.rect(18, 28, 21, 31, navy[3])  # ticket agent cap/shoulders
    c.rect(19, 26, 20, 27, crm_col := R["cream"][4])
    c.rect(11, 29, 14, 31, stl[4])   # ticket printer inside window
    # Circular speaking grille & ticket pass slot
    c.box(15, 27, 17, 29, gls[4])
    c.set(16, 28, wh[5])
    c.hline(14, 18, 32, stl[1])
    # Crisp diagonal glass sky reflection
    c.line(10, 29, 15, 24, gls[5])
    c.line(11, 29, 16, 24, wh[6])
    c.line(13, 30, 18, 25, gls[4])

    # Projecting 3/4 Teak/Cedar Ticket Counter Ledge under window (x=7..25, y=33..36)
    c.hline(7, 25, 33, ced[5])  # top back plane
    c.hline(7, 25, 34, ced[6])  # top front edge highlight
    c.hline(7, 25, 35, ced[3])  # front lip
    c.hline(8, 25, 36, navy[1]) # shadow cast under ledge
    c.set(7, 34, ced[2])
    c.set(25, 34, ced[2])
    # Small blue brochure holder & yellow ticket stub on counter
    c.rect(9, 31, 11, 33, blu[4])
    c.set(10, 32, wh[6])
    c.hline(21, 23, 33, yel[4])

    # Right Panel: Sailing Timetable & Fare Board (x=27..38, y=22..35)
    c.box(27, 22, 38, 35, stl[2])
    c.rect(28, 23, 37, 34, navy[0])
    c.hline(28, 37, 23, blu[3])  # board header bar
    c.hline(29, 32, 23, wh[6])
    c.set(36, 23, yel[4])
    # Glowing timetable departure rows
    for ry, status_col in [(25, teal[4]), (27, yel[4]), (29, teal[4]), (31, org[4]), (33, wh[5])]:
        c.hline(29, 31, ry, wh[5])
        c.hline(33, 34, ry, yel[4])
        c.hline(36, 36, ry, status_col)

    # Bottom Navy Kickplate Plinth (y=40..43) with crisp paneled wainscoting & brass porthole accents
    c.rect(5, 40, 41, 43, navy[1])
    c.hline(5, 41, 40, navy[3])
    c.hline(4, 42, 43, navy[0])
    # Clean recessed nautical baseboard molding panels under counter & timetable
    c.rect(9, 41, 23, 42, navy[2])
    c.rect(28, 41, 37, 42, navy[2])
    # Cute brass-rimmed porthole plaque centered under counter (x=14..18, y=37..39)
    c.box(14, 37, 18, 39, yel[3])
    c.hline(15, 17, 38, gls[4])
    c.set(15, 38, wh[6])
    # Mini orange-white decorative lifebuoy cleanly mounted on white wall below timetable (x=31..35, y=36..39)
    c.rect(31, 36, 35, 39, org[3])
    c.set(31, 36, cw[3])
    c.set(35, 36, cw[3])
    c.set(31, 39, cw[2])
    c.set(35, 39, cw[2])
    c.set(33, 36, wh[6])
    c.set(33, 39, wh[5])
    c.set(31, 37, wh[6])
    c.set(35, 37, wh[5])
    c.rect(32, 37, 34, 38, navy[1])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c12-marina-power-ped (1x2 = 16x32, Class A)
# Clean white-and-blue marina dock shore-power utility pedestal with coiled yellow power cable and top navigation light
# ---------------------------------------------------------------------------
def gen_marina_power_ped() -> Image.Image:
    c = Canvas(16, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    blu = R["blue"]
    navy = R["navy"]
    gls = R["glass"]
    yel = R["yellow"]
    teal = R["teal"]
    stl = R["steel"]
    pav = R["pavement"]

    # Ground contact shadow
    c.shadow_under(4, 29, 14, 30, pav[0])
    c.shadow_under(12, 26, 14, 29, pav[0])

    # Strict Class A vertical pedestal column: x=3..12 (width 10px, strictly vertical sides!)
    # --- 1. Top Navigation Light & 3/4 Blue Cap (y=3..10, 6px top assembly!) ---
    # Blue 3/4 cap collar + glowing polycarbonate beacon dome
    c.rect(4, 4, 11, 8, blu[3])
    c.hline(4, 11, 3, navy[0])
    c.vline(3, 4, 28, navy[0])   # strict vertical left border
    c.vline(12, 4, 28, navy[0])  # strict vertical right border
    # Top 3/4 plane of cap (y=4..8) with glowing beacon lens in center
    c.hline(4, 11, 4, blu[4])
    c.hline(4, 10, 5, blu[5])
    # Glowing cyan-white marina navigation beacon lens (x=6..9, y=4..7)
    c.rect(6, 4, 9, 7, gls[5])
    c.rect(6, 5, 8, 6, wh[6])
    c.set(9, 7, gls[3])
    # Front 1px lip of cap (y=8) + 1px eave shadow (y=9)
    c.hline(4, 11, 8, blu[5])
    c.set(11, 8, blu[2])
    c.hline(4, 11, 9, navy[1])

    # --- 2. White & Blue Pedestal Front Body (y=10..26) ---
    body_cols = [wh[5], wh[6], wh[6], wh[5], wh[5], cw[4], cw[3], cw[2]]
    for i, x in enumerate(range(4, 12)):
        c.vline(x, 10, 26, body_cols[i])

    # Upper Digital Meter Window (x=5..10, y=11..14)
    c.rect(5, 11, 10, 14, navy[1])
    c.rect(6, 12, 9, 13, gls[1])
    c.set(6, 12, teal[4])
    c.set(7, 12, teal[5])
    c.set(9, 13, yel[4])

    # Twin Blue Marine IEC Shore-Power Socket Covers (y=15..17)
    c.rect(5, 15, 7, 17, blu[3])
    c.set(5, 15, blu[5])
    c.rect(8, 15, 10, 17, blu[2])
    c.set(8, 15, blu[4])

    # Coiled Bright Yellow Shore-Power Cable hung on front bracket (x=4..10, y=18..24)
    c.set(7, 18, stl[3])  # stainless hanger hook
    c.ellipse(7.5, 21.5, 3.2, 2.8, yel[0])
    c.ellipse(7.5, 21.5, 2.5, 2.1, yel[4])
    c.set(6, 20, yel[5])
    c.set(7, 20, yel[5])
    c.set(5, 21, yel[5])
    # Inner hole of cable coil showing white pedestal face
    c.rect(7, 21, 8, 22, cw[4])
    c.set(7, 21, stl[1])

    # Brass Water Hose Tap Spigot on lower right (x=11..13, y=23..25)
    c.set(11, 24, yel[4])
    c.set(13, 24, yel[3])
    c.set(13, 25, blu[4])  # water drop / blue valve handle

    # Lower Blue Marina Band & Bolted Flange Base (y=25..29)
    c.hline(4, 11, 25, blu[3])
    c.hline(4, 11, 26, blu[2])
    c.rect(3, 27, 12, 28, stl[3])
    c.hline(3, 12, 27, stl[5])
    c.hline(2, 13, 29, stl[0])
    c.set(2, 28, stl[1])
    c.set(13, 28, stl[0])
    c.set(4, 28, stl[5])
    c.set(11, 28, stl[1])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c12-dock-cleat-fend (2x2 = 32x32, Class C)
# Harbor pier grouping of hanging white marine dock fenders, steel cleat, and coiled blue mooring line
# ---------------------------------------------------------------------------
def gen_dock_cleat_fend() -> Image.Image:
    c = Canvas(32, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    blu = R["blue"]
    navy = R["navy"]
    stl = R["steel"]
    ced = R["cedar"]
    wd = R["wood"]
    strw = R["straw"]
    pav = R["pavement"]

    # Ground contact shadow
    c.shadow_under(3, 27, 30, 29, pav[0])
    c.shadow_ellipse(23.5, 24.5, 6.5, 3.8, pav[0])

    # Heavy coastal pier timber curbing beam / dock edge block (x=2..27, y=7..18)
    # 3/4 top plank face of timber pier curb (y=7..11, 5px deep!)
    c.box(2, 6, 27, 17, wd[0])
    for y in range(7, 12):
        col = ced[5] if y <= 8 else (ced[4] if y <= 10 else ced[6])
        c.hline(3, 26, y, col)
    # Wood plank grain joints on top face
    c.hline(6, 14, 9, ced[3])
    c.hline(17, 24, 8, ced[3])
    c.vline(15, 7, 11, wd[2])
    # Front vertical timber beam face (y=12..16) + galvanized rub-strip
    c.hline(3, 26, 12, wd[3])
    c.hline(3, 26, 13, ced[3])
    c.hline(3, 26, 14, ced[2])
    c.hline(3, 26, 15, stl[3])  # galvanized steel rub rail
    c.hline(3, 26, 16, stl[1])
    for rx in (5, 11, 18, 24):
        c.set(rx, 15, stl[5])

    # Brushed-steel two-horn dock mooring cleat mounted on top-left of pier curb (x=5..16, y=3..9)
    # Cleat baseplate
    c.hline(8, 13, 8, stl[2])
    c.hline(8, 13, 9, stl[0])
    c.set(9, 8, stl[5])
    c.set(12, 8, stl[5])
    # Twin cleat legs
    c.vline(9, 6, 8, stl[4])
    c.vline(10, 6, 8, stl[2])
    c.vline(11, 6, 8, stl[4])
    c.vline(12, 6, 8, stl[1])
    # Top horizontal double-horn bar (x=5..16, y=4..5)
    c.hline(5, 16, 3, stl[0])
    c.hline(4, 17, 4, stl[6])
    c.hline(5, 16, 5, stl[3])
    c.set(4, 5, stl[0])
    c.set(17, 5, stl[0])
    c.set(3, 4, stl[1])
    c.set(18, 4, stl[1])

    # Blue mooring line figure-eight wrapped on cleat & routed cleanly along pier top curb before dropping over edge!
    c.hline(8, 13, 6, blu[4])
    c.hline(8, 13, 7, navy[2])
    # Rope runs along top of timber beam (x=13..21, y=7..9) then drops vertically over front edge (x=21..22, y=9..19)
    c.hline(13, 21, 8, blu[5])
    c.hline(13, 21, 9, blu[3])
    c.hline(14, 21, 10, navy[1])
    c.vline(21, 9, 19, blu[5])
    c.vline(22, 9, 19, blu[3])
    c.vline(23, 10, 19, navy[0])

    # Two plump cylindrical hanging white-and-navy marine PVC boat fenders (clean 2px gap between them!)
    def draw_fender(fx: int, fy: int) -> None:
        # fx..fx+5 (6px wide), fy..fy+13 (14px tall)
        c.set(fx + 2, fy - 2, stl[5])
        c.set(fx + 3, fy - 2, stl[1])
        c.vline(fx + 2, fy - 1, fy, strw[4])
        c.vline(fx + 3, fy - 1, fy, strw[2])
        # Outline
        c.vline(fx, fy + 2, fy + 11, cw[0])
        c.vline(fx + 5, fy + 2, fy + 11, navy[0])
        c.hline(fx + 1, fx + 4, fy, navy[0])
        c.hline(fx + 1, fx + 4, fy + 13, navy[0])
        # Top navy rubber dome cap (fy+1..fy+3)
        navy_cols = [navy[3], blu[4], blu[3], navy[1]]
        for i in range(4):
            c.vline(fx + 1 + i, fy + 1, fy + 3, navy_cols[i])
        # White ribbed cylindrical PVC body (fy+4..fy+10)
        wh_cols = [wh[5], wh[6], wh[5], cw[3]]
        for i in range(4):
            c.vline(fx + 1 + i, fy + 4, fy + 10, wh_cols[i])
        c.hline(fx + 1, fx + 4, fy + 4, cw[2])
        c.hline(fx + 1, fx + 4, fy + 10, cw[2])
        # Bottom navy rubber dome cap (fy+11..fy+12)
        for i in range(4):
            c.vline(fx + 1 + i, fy + 11, fy + 12, navy_cols[i])

    draw_fender(4, 15)
    draw_fender(12, 16)

    # Coiled royal-blue braided mooring line on right (cx=23.5, cy=22.5)
    c.ellipse(23.5, 23.0, 5.8, 4.0, navy[0])
    c.ellipse(23.5, 22.4, 5.0, 3.3, blu[3])
    c.ellipse(23.3, 22.2, 3.9, 2.4, navy[2])
    c.ellipse(23.4, 22.2, 3.1, 1.8, blu[4])
    c.ellipse(23.4, 22.2, 1.7, 1.0, navy[0])
    # Rope twist highlights
    for px, py in [(20, 21), (22, 19), (25, 20), (27, 22), (25, 24), (21, 24), (23, 21)]:
        c.set(px, py, blu[5])
    # Loosebitter end tail sticking out slightly
    c.hline(26, 29, 25, blu[4])
    c.hline(26, 29, 26, navy[1])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c12-lighthouse-mini (2x4 = 32x64, Class A)
# Charming coastal breakwater crimson-and-white harbor beacon tower with glass lantern room and steel gallery rail
# ---------------------------------------------------------------------------
def gen_lighthouse_mini() -> Image.Image:
    c = Canvas(32, 64)
    red = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    gls = R["glass"]
    yel = R["yellow"]
    org = R["orange"]
    stl = R["steel"]
    navy = R["navy"]
    con = R["concrete"]
    pav = R["pavement"]

    # Ground contact shadow (bottom-right)
    c.shadow_ellipse(17.5, 59.0, 12.5, 3.8, pav[0])

    # --- 1. Breakwater Ashlar Granite/Concrete Plinth Base (x=5..26, y=50..60) ---
    # Strict vertical sides on base tier (x=5..26), 4px visible 3/4 top ledge (y=50..53)
    c.box(5, 50, 26, 60, con[0])
    # 3/4 top stone ledge (y=50..53)
    c.rect(6, 50, 25, 53, con[4])
    c.hline(6, 25, 50, con[1])
    c.hline(6, 24, 51, con[5])
    c.hline(6, 25, 53, con[6])  # bright front stone bevel edge
    # Front stone courses (y=54..59)
    stone_cols = (
        [con[3]] * 3 + [con[4]] * 6 + [con[3]] * 6 + [con[2]] * 3 + [con[1]] * 2
    )
    for y in range(54, 60):
        for i, x in enumerate(range(6, 26)):
            c.set(x, y, stone_cols[i])
    c.hline(6, 25, 54, con[1])  # shadow under bevel
    c.hline(6, 25, 57, con[1])  # horizontal mortar joint
    for mx in (10, 16, 21):
        c.vline(mx, 55, 56, con[1])
    for mx in (8, 13, 19, 23):
        c.vline(mx, 58, 59, con[1])

    # --- 2. Cylindrical Crimson & White Banded Tower Shaft (x=8..23, y=25..51, width 16px, STRICTLY VERTICAL!) ---
    red_cyl = [
        red[0], red[2], red[4], red[5], red[5], red[4], red[4], red[3],
        red[3], red[2], red[2], red[1], red[1], red[1], red[0], red[0]
    ]
    wh_cyl = [
        cw[0], cw[3], wh[5], wh[6], wh[6], wh[5], wh[5], wh[4],
        cw[4], cw[3], cw[3], cw[2], cw[2], cw[1], cw[1], cw[0]
    ]

    # 4 horizontal nautical bands with curved 1px elliptical band seams (3/4 cylinder curvature!)
    # Band ranges: y=25..31 (red), y=32..38 (white), y=39..45 (red), y=46..51 (white)
    for y in range(25, 52):
        for i, x in enumerate(range(8, 24)):
            # Slight downward curve in center (+1px for x in 11..20) for authentic cylindrical 3/4 wrap!
            curve = 1 if 11 <= x <= 20 else 0
            eff_y = y - curve
            is_red = (eff_y < 32) or (39 <= eff_y < 46)
            c.set(x, y, red_cyl[i] if is_red else wh_cyl[i])

    # Elliptical shadow ring at foot of shaft on top of stone base (y=51..52)
    c.hline(8, 23, 51, cw[0])
    c.hline(10, 21, 52, con[2])
    # Under-gallery deep eave shadow at top of shaft (y=25..26)
    c.hline(8, 23, 25, red[0])
    c.hline(9, 22, 26, red[1])

    # Upper & Mid vertical coastal slit windows (porthole-headed)
    for wy, sill_col in [(33, stl[3]), (40, wh[6])]:
        c.box(14, wy, 17, wy + 3, navy[0])
        c.rect(15, wy + 1, 16, wy + 2, gls[2])
        c.set(15, wy + 1, gls[5])
        c.hline(14, 17, wy + 4, sill_col)  # crisp window sill

    # Heavy Navy Steel Harbor Door at base of tower (x=13..18, y=45..51) + stone threshold step
    c.box(13, 45, 18, 51, navy[0])
    c.rect(14, 46, 17, 50, navy[2])
    c.vline(14, 46, 50, navy[3])
    c.rect(15, 47, 16, 48, gls[4])  # tiny door porthole glass
    c.set(17, 49, yel[4])           # brass door latch
    c.rect(12, 52, 19, 53, con[5])  # front granite step

    # --- 3. 3/4 Circular Steel Observation Gallery Deck & Railing (x=5..26, y=18..25) ---
    # Gallery floor slab with clear 4px 3/4 elliptical top plane (y=20..24)
    c.ellipse(15.5, 22.5, 10.5, 2.8, stl[0])
    c.ellipse(15.5, 22.0, 9.8, 2.2, stl[4])
    c.hline(7, 23, 21, stl[5])
    c.hline(8, 23, 24, stl[2])  # front gallery cornice rim

    # Back gallery rail behind lantern room (y=17..19)
    c.hline(7, 24, 17, stl[2])

    # --- 4. Glass Lantern Room & Glowing Fresnel Beacon (x=10..21, y=11..21) ---
    c.vline(10, 12, 21, stl[0])
    c.vline(21, 12, 21, stl[0])
    for y in range(12, 21):
        for x in range(11, 21):
            c.set(x, y, gls[3] if x < 16 else gls[2])
    # Bright glowing Fresnel beacon core inside glass!
    c.rect(13, 14, 18, 18, org[4])
    c.rect(14, 14, 17, 18, yel[4])
    c.rect(14, 15, 16, 17, yel[5])
    c.set(15, 16, wh[6])
    # Steel vertical lantern mullions & sky reflection
    c.vline(13, 12, 21, stl[1])
    c.vline(18, 12, 21, stl[1])
    c.vline(11, 13, 19, gls[5])
    c.set(11, 13, wh[6])
    c.hline(11, 20, 21, stl[1])

    # Front 3/4 Gallery Safety Railings wrapping in front of lantern room (x=5..26, y=18..23)
    c.hline(7, 24, 19, stl[5])  # front top rail
    c.hline(6, 7, 18, stl[5])
    c.hline(24, 25, 18, stl[3])
    c.hline(8, 23, 21, stl[3])  # mid rail wire
    for sx in (6, 9, 12, 15, 19, 22, 25):
        sy_top = 18 if sx in (6, 25) else 19
        c.vline(sx, sy_top, 23, stl[1] if sx > 18 else stl[4])

    # --- 5. Crimson Cupola Dome Roof & Brass Weather Vane (y=2..12) ---
    # Brass spire & wind vane (y=2..5)
    c.vline(15, 2, 5, yel[4])
    c.set(15, 2, yel[5])
    c.hline(14, 18, 3, yel[4])
    c.set(18, 3, yel[5])
    c.set(15, 5, yel[3])
    # Rounded 3/4 crimson cupola dome (cx=15.5, y=6..12)
    dome_rows = [
        (6, 13, 18),
        (7, 11, 20),
        (8, 10, 21),
        (9, 9, 22),
        (10, 9, 22),
        (11, 8, 23),
    ]
    for y, x0, x1 in dome_rows:
        w_span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = red[0]
            else:
                t = (x - x0) / w_span
                col = red[5] if t < 0.28 else (red[4] if t < 0.55 else (red[3] if t < 0.8 else red[1]))
            c.set(x, y, col)
    c.hline(12, 19, 6, red[0])
    c.hline(9, 22, 11, red[4])   # bright front dome brim
    c.hline(8, 23, 12, red[0])   # dome eave shadow line

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c12-cablecar-cabin (3x3 = 48x48, Class A)
# Modern panoramic red-and-glass urban sightseeing cable-car gondola cabin with overhead steel suspension hanger
# ---------------------------------------------------------------------------
def gen_cablecar_cabin() -> Image.Image:
    c = Canvas(48, 48)
    red = R["red"]
    org = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    gls = R["glass"]
    stl = R["steel"]
    kur = R["kuro"]
    navy = R["navy"]
    yel = R["yellow"]
    crm = R["cream"]
    pav = R["pavement"]

    # Subtle station/hovering contact shadow beneath cabin
    c.shadow_ellipse(24.5, 45.0, 16.5, 2.0, pav[0])

    # --- 1. Overhead Haul Cable, Roller Sheave Carriage & Tubular Suspension Arm (y=1..14) ---
    # Horizontal steel haul cable across top (x=2..45, y=3..4)
    c.hline(2, 45, 3, stl[5])
    c.hline(2, 45, 4, stl[1])
    # Roller carriage beam & 4 guide wheels clamping cable (x=15..32, y=1..6)
    c.rect(16, 2, 31, 5, stl[2])
    c.hline(16, 31, 1, stl[0])
    c.hline(17, 30, 2, stl[5])
    for wx in (17, 21, 26, 30):
        c.rect(wx, 2, wx + 1, 5, kur[1])
        c.set(wx, 2, yel[4])  # safety wheel hub dot
    # Central grip clamp & curved/angled steel hanger arm descending to cabin roof center (y=5..15)
    c.rect(22, 5, 25, 7, stl[3])
    c.vline(22, 5, 7, stl[5])
    # Sturdy C-shaped / Y-fork tubular hanger arm landing squarely on roof mount (x=21..26, y=7..15)
    c.vline(22, 7, 15, stl[1])
    c.vline(23, 7, 15, stl[5])
    c.vline(24, 7, 15, stl[3])
    c.vline(25, 7, 15, stl[0])
    # Roof shock-absorber mounting plate on center of 3/4 roof (x=18..29, y=14..17)

    # --- 2. Strict Class A 3/4 Cabin Body (x=7..40, width 34px, STRICTLY VERTICAL LEFT & RIGHT WALLS!) ---
    # Cabin 3/4 Roof Top Plane (y=12..19, 8px deep!)
    c.box(7, 12, 40, 20, red[0])
    # Corner 1px bevels on top back edge only (keeps x=7 and x=40 strictly vertical from y=14..42!)
    c.set(7, 12, CLEAR)
    c.set(40, 12, CLEAR)
    c.set(8, 12, red[0])
    c.set(39, 12, red[0])

    # Crimson aerodynamic roof perimeter + recessed white solar/vent roof panel
    c.rect(8, 13, 39, 19, red[3])
    c.hline(8, 39, 13, red[4])
    c.vline(8, 13, 19, red[4])
    c.vline(39, 13, 19, red[2])
    # White roof ventilation / solar insert panel (x=11..36, y=14..18)
    c.box(11, 14, 36, 18, cw[1])
    c.rect(12, 15, 35, 17, wh[5])
    c.hline(12, 30, 15, wh[6])
    # Re-stamp central steel hanger base bracket onto center of roof panel (x=19..28, y=14..17)
    c.box(19, 14, 28, 17, stl[1])
    c.rect(20, 15, 27, 16, stl[4])
    c.hline(20, 26, 15, stl[6])
    c.vline(23, 11, 15, stl[5])
    c.vline(24, 11, 15, stl[3])
    c.vline(22, 11, 15, stl[1])
    c.vline(25, 11, 15, stl[0])

    # Crisp 1px front roof edge + 1px dark brow shadow
    c.hline(8, 39, 19, red[5])
    c.hline(10, 26, 19, org[5])
    c.hline(7, 40, 20, kur[0])

    # Strict vertical left & right cabin outer walls (x=7 and x=40, y=14..42)
    c.vline(7, 13, 42, red[0])
    c.vline(40, 13, 42, red[0])
    c.vline(8, 21, 34, red[4])   # sunlit left cabin pillar
    c.vline(39, 21, 34, red[2])  # shaded right cabin pillar

    # --- 3. Panoramic Tinted Glass Upper Cabin (y=21..34, 3 wide panes: left, sliding door center, right) ---
    c.rect(9, 21, 38, 34, gls[2])
    c.hline(9, 38, 21, gls[0])  # upper window brow shadow

    # Visible interior passenger bench backs & handrails through panoramic glass!
    # Back bench visible inside (y=28..32)
    c.rect(10, 29, 16, 33, navy[3])
    c.hline(10, 16, 29, crm[4])  # headrest trim
    c.rect(31, 29, 37, 33, navy[2])
    c.hline(31, 37, 29, crm[3])
    # Interior central ceiling grab pole
    c.vline(23, 22, 33, stl[3])
    c.hline(12, 35, 23, stl[2])

    # Diagonal sky reflections across the 3 panoramic panes
    for px0, py0 in [(10, 28), (19, 29), (25, 29), (32, 28)]:
        c.line(px0, py0, px0 + 4, py0 - 4, gls[5])
        c.line(px0 + 1, py0, px0 + 4, py0 - 3, wh[6])

    # Vertical charcoal/steel window mullions & central sliding door seam
    for mx in (17, 23, 24, 30):
        c.vline(mx, 21, 34, kur[1] if mx in (23, 24) else kur[2])
    c.vline(18, 21, 34, stl[3])
    c.vline(29, 21, 34, stl[2])

    # --- 4. Glossy Crimson Lower Cabin Skirt, White Livery Stripe & Rubber Bumper (y=35..43) ---
    c.hline(8, 39, 35, kur[1])  # window sill seal
    for y, col_l, col_m, col_r in [
        (36, red[5], red[4], red[2]),
        (37, wh[6], wh[5], cw[3]),   # crisp white sightseeing stripe
        (38, wh[5], cw[4], cw[2]),
        (39, red[4], red[3], red[2]),
        (40, red[4], red[3], red[1]),
        (41, red[3], red[2], red[1]),
    ]:
        for x in range(8, 40):
            col = col_l if x < 16 else (col_m if x < 33 else col_r)
            c.set(x, y, col)

    # Central double-door seam extending down through skirt + cabin number badge "08"
    c.vline(23, 35, 41, red[0])
    c.vline(24, 35, 41, red[1])
    # Gold badge on left panel (x=11..15, y=37..39)
    c.rect(11, 37, 14, 38, navy[2])
    c.set(12, 37, yel[5])
    c.set(13, 38, yel[4])

    # Heavy wrap-around dark rubber lower bumper (y=42..43, x=7..40)
    c.hline(7, 40, 42, kur[2])
    c.hline(8, 22, 42, kur[3])
    c.hline(8, 39, 43, kur[0])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c12-harbor-sign-tide (2x3 = 32x48, Class B)
# Weatherproof coastal pier timber-and-steel notice board displaying tide chart, wave icon, and ferry departure times
# ---------------------------------------------------------------------------
def gen_harbor_sign_tide() -> Image.Image:
    c = Canvas(32, 48)
    ced = R["cedar"]
    wd = R["wood"]
    stl = R["steel"]
    navy = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    yel = R["yellow"]
    red = R["red"]
    teal = R["teal"]
    pav = R["pavement"]

    # Ground contact shadows for twin posts
    c.shadow_under(5, 44, 11, 46, pav[0])
    c.shadow_under(23, 44, 29, 46, pav[0])
    c.shadow_under(9, 45, 25, 45, pav[1])

    # --- 1. Class B Weatherproof 3/4 Timber-and-Steel Canopy Hood (x=2..29, y=3..9, 6px top + 1px front lip!) ---
    c.box(2, 3, 29, 9, wd[0])
    # 3/4 sloped/flat cedar plank roof top (y=4..7)
    for y, col in [(4, ced[4]), (5, ced[5]), (6, ced[4]), (7, ced[6])]:
        c.hline(3, 28, y, col)
    # Vertical plank seams on canopy top
    for px in (8, 14, 20, 25):
        c.vline(px, 4, 7, ced[3])
    # Galvanized steel ridge & side flashing caps on hood
    c.hline(3, 28, 4, stl[4])
    c.vline(3, 4, 8, stl[4])
    c.vline(28, 4, 8, stl[2])
    # Crisp front drip edge (y=8) + under-hood shadow (y=10)
    c.hline(3, 28, 8, ced[3])
    c.hline(2, 29, 9, wd[0])

    # --- 2. Main Timber-and-Steel Notice Board Cabinet (x=3..28, y=10..34) ---
    c.box(3, 10, 28, 34, wd[0])
    # Cedar frame border (2px wide: x=4..5, x=26..27, y=10..11, y=33)
    c.rect(4, 10, 27, 33, ced[3])
    c.hline(4, 27, 10, wd[1])  # eave shadow from canopy hood!
    c.vline(4, 11, 33, ced[5])
    c.hline(4, 27, 33, ced[4])
    # Steel corner gusset brackets with rivets
    for gx, gy in [(4, 11), (26, 11), (4, 32), (26, 32)]:
        c.rect(gx, gy, gx + 1, gy + 1, stl[3])
        c.set(gx, gy, stl[5])

    # Interior Display Panel (x=6..25, y=12..32)
    c.rect(6, 12, 25, 32, navy[1])

    # Top Nautical Header Banner (x=6..25, y=12..16) — Wave Icon + Sun/Tide Header
    c.rect(6, 12, 25, 16, navy[2])
    c.hline(6, 25, 16, navy[0])
    # Curling cyan-white ocean wave icon on left (x=7..13, y=13..15)
    c.hline(7, 12, 15, gls[5])
    c.hline(8, 11, 14, wh[6])
    c.set(10, 13, wh[6])
    c.set(11, 13, gls[5])
    # Warm sun & header bars on right (x=15..24)
    c.rect(15, 13, 16, 14, yel[4])
    c.set(15, 13, yel[5])
    c.hline(18, 24, 13, wh[6])
    c.hline(18, 22, 15, gls[5])

    # Left Sub-Panel: Coastal Tide Chart Card (x=6..15, y=18..31)
    c.rect(6, 18, 15, 31, wh[5])
    c.hline(6, 15, 18, cw[3])
    # Light chart grid lines
    for gy in (21, 25, 29):
        c.hline(7, 14, gy, cw[3])
    # Filled blue ocean tide area under sinusoidal curve!
    tide_heights = [26, 24, 22, 21, 23, 26, 28, 27]  # x=7..14
    for i, tx in enumerate(range(7, 15)):
        ty = tide_heights[i]
        c.vline(tx, ty + 1, 30, gls[5])
        c.set(tx, ty, blu[3])
    # High-tide crimson peak dot & low-tide marker
    c.set(10, 20, red[4])
    c.set(13, 28, navy[3])

    # Center divider strip
    c.vline(16, 17, 32, navy[0])

    # Right Sub-Panel: Ferry Departure Timetable & Weather Alert (x=17..25, y=18..31)
    c.rect(17, 18, 25, 31, navy[0])
    c.hline(18, 24, 19, yel[4])  # schedule header
    for ry, st_col in [(21, teal[4]), (23, teal[4]), (25, yel[4]), (27, wh[5])]:
        c.hline(18, 21, ry, wh[6])
        c.set(23, ry, yel[5])
        c.set(24, ry, st_col)
    # Mini weather wind/anchor badge at bottom right (y=29..30)
    c.hline(18, 20, 29, gls[5])
    c.hline(22, 24, 29, red[4])
    c.hline(18, 24, 30, blu[4])

    # --- 3. Twin Sturdy Timber Posts, Lower Steel Cross-Bar & Pier Shoes (y=35..45) ---
    for px in (5, 23):
        c.vline(px, 35, 41, wd[0])
        c.vline(px + 1, 35, 41, ced[5])
        c.vline(px + 2, 35, 41, ced[3])
        c.vline(px + 3, 35, 41, wd[1])
        # Galvanized steel pier mounting shoe (y=41..44)
        c.box(px - 1, 41, px + 4, 44, stl[0])
        c.rect(px, 42, px + 3, 43, stl[3])
        c.hline(px, px + 2, 42, stl[5])
    # Horizontal steel stabilizer tie-bar between posts (y=38..39)
    c.hline(9, 22, 38, stl[4])
    c.hline(9, 22, 39, stl[1])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c12-gangway-ramp-dk (4x2 = 64x32, Class C)
# Aluminum harbor passenger boarding gangway ramp with slatted safety deck and rope-strung handrails
# ---------------------------------------------------------------------------
def gen_gangway_ramp_dk() -> Image.Image:
    c = Canvas(64, 32)
    stl = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    ced = R["cedar"]
    wd = R["wood"]
    yel = R["yellow"]
    kur = R["kuro"]
    strw = R["straw"]
    crm = R["cream"]
    pav = R["pavement"]

    # Ground contact shadow underneath ramp & dock rollers
    c.shadow_under(3, 27, 62, 29, pav[0])
    c.shadow_under(6, 29, 59, 30, pav[1])

    # --- 1. Back (North) Handrail System (y=3..11, x=6..57) — positioned higher & slightly darker for 3/4 depth! ---
    stanchion_xs = [7, 19, 31, 43, 55]
    # Back rope safety netting / twin sagged marine ropes between stanchions
    for idx in range(len(stanchion_xs) - 1):
        x_a, x_b = stanchion_xs[idx], stanchion_xs[idx + 1]
        for x in range(x_a + 1, x_b):
            t = (x - x_a) / (x_b - x_a)
            sag = 1 if 0.25 <= t <= 0.75 else 0
            c.set(x, 6 + sag, crm[3])
            c.set(x, 9 + sag, strw[3])
            # Criss-cross safety cord knot every 3px
            if (x - x_a) % 3 == 0:
                c.set(x, 8, cw[2])
    # Back aluminum top grab rail (y=3..4)
    c.hline(6, 56, 3, stl[4])
    c.hline(6, 56, 4, stl[1])
    # Back upright aluminum stanchion posts (y=3..11)
    for sx in stanchion_xs:
        c.vline(sx, 3, 11, stl[4])
        c.vline(sx + 1, 3, 11, stl[1])

    # --- 2. 3/4 Slatted Passenger Walkway Deck (y=11..21, x=2..61, 10px visible top plane!) ---
    # Back aluminum stringer curb (y=11..12)
    c.hline(4, 59, 11, stl[0])
    c.hline(4, 59, 12, stl[4])

    # Slatted anti-slip timber & aluminum safety deck surface (y=13..20, x=8..55)
    # Rich mid-dark weathered harbor teak deck so the bright front safety ropes & aluminum posts pop in crisp 3D relief!
    for y in range(13, 21):
        base_wood = wd[4] if y < 17 else wd[3]
        c.hline(8, 55, y, base_wood)
    # Transverse anti-slip tread ribs & wood plank grooves across the 3/4 deck
    for x in range(9, 55):
        mod = (x - 9) % 4
        if mod == 0:
            c.vline(x, 13, 20, ced[4])  # sunlit teak plank ridge
        elif mod == 1:
            c.vline(x, 13, 20, wd[2])   # anti-slip groove shadow
        elif mod == 3:
            c.vline(x, 13, 20, stl[2])  # subtle recessed aluminum anti-slip strip

    # Left & Right Yellow-and-Charcoal Safety Hazard Entry/Exit Threshold Apron Plates!
    # Left hinged pier apron (x=2..8, y=12..22)
    c.box(2, 12, 8, 22, stl[0])
    for y in range(13, 22):
        for x in range(3, 8):
            stripe = ((x + y) % 3 == 0)
            c.set(x, y, kur[1] if stripe else (yel[4] if y < 18 else yel[3]))
    c.vline(8, 12, 22, stl[5])  # hinge pin bar

    # Right ferry-side boarding apron (x=55..61, y=12..22)
    c.box(55, 12, 61, 22, stl[0])
    for y in range(13, 22):
        for x in range(56, 61):
            stripe = ((x + y) % 3 == 0)
            c.set(x, y, kur[1] if stripe else (yel[4] if y < 18 else yel[3]))
    c.vline(55, 12, 22, stl[5])

    # --- 3. Front (South) Structural Aluminum Side Truss Beam & Dock Rollers (y=21..27) ---
    c.hline(5, 58, 21, stl[6])  # crisp front upper stringer edge
    c.hline(5, 58, 22, stl[4])
    c.hline(5, 58, 23, stl[3])
    c.hline(5, 58, 24, stl[2])
    c.hline(5, 58, 25, stl[0])
    # Truss panel recesses & rivets along front aluminum side beam (x=8..54)
    for rx in range(9, 54, 6):
        c.rect(rx, 23, rx + 3, 24, stl[1])
        c.set(rx - 1, 22, stl[5])

    # Heavy rubber dock rollers/wheels under left & right ends so ramp rolls with tide!
    for wx in (9, 14, 51):
        c.box(wx, 25, wx + 3, 28, kur[0])
        c.rect(wx + 1, 26, wx + 2, 27, kur[3])
        c.set(wx + 1, 26, stl[5])  # axle bolt

    # --- 4. Front (South) Handrail System (y=11..22, offset +8px south of back rail for unmistakable 3/4 depth!) ---
    front_stanchions = [8, 20, 32, 44, 54]
    # Sagged white/cream marine ropes draped between front stanchions with 1px dark drop-outline for 3D separation!
    for idx in range(len(front_stanchions) - 1):
        x_a, x_b = front_stanchions[idx], front_stanchions[idx + 1]
        for x in range(x_a + 1, x_b):
            t = (x - x_a) / (x_b - x_a)
            sag = 1 if 0.22 <= t <= 0.78 else 0
            c.set(x, 14 + sag, wh[6])
            c.set(x, 15 + sag, wd[0])   # crisp dark rope underside shadow
            c.set(x, 17 + sag, crm[5])
            c.set(x, 18 + sag, wd[0])   # crisp dark rope underside shadow
    # Front upright brushed-aluminum stanchion posts bolted onto front beam (y=11..23)
    for sx in front_stanchions:
        c.vline(sx - 1, 12, 22, stl[0])
        c.vline(sx, 11, 23, stl[6])
        c.vline(sx + 1, 11, 23, stl[3])
        c.set(sx, 23, stl[5])  # flange bolt
    # Gleaming sunlit front aluminum top handrail (y=10..12, x=7..55)
    c.hline(7, 55, 10, stl[1])
    c.hline(7, 55, 11, wh[6])
    c.hline(7, 55, 12, stl[3])
    # Curved end returns of front handrail down to deck
    c.vline(6, 11, 21, stl[5])
    c.vline(5, 12, 21, stl[1])
    c.vline(56, 11, 21, stl[4])
    c.vline(57, 12, 21, stl[0])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c12-coin-bino-pier (1x2 = 16x32, Class C)
# Classic brushed-silver scenic pier/observatory coin-operated binocular telescope on sturdy cast-iron pedestal
# ---------------------------------------------------------------------------
def gen_coin_bino_pier() -> Image.Image:
    c = Canvas(16, 32)
    stl = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kur = R["kuro"]
    gls = R["glass"]
    yel = R["yellow"]
    red = R["red"]
    pav = R["pavement"]

    # Ground contact shadow
    c.shadow_ellipse(9.0, 28.5, 5.2, 2.2, pav[0])

    # --- 1. Tiered Cast-Iron Circular Baseplate (x=3..12, y=25..29) ---
    c.box(4, 26, 11, 28, kur[0])
    c.hline(3, 12, 27, kur[0])
    c.hline(3, 12, 28, kur[2])
    c.hline(4, 11, 29, kur[0])
    c.hline(4, 11, 26, kur[4])  # 3/4 upper flange highlight
    c.hline(5, 10, 25, kur[3])
    # 4 base anchor bolts
    for bx in (4, 7, 8, 11):
        c.set(bx, 27, stl[5])

    # --- 2. Fluted Cast-Iron Pedestal Column (x=6..9, y=17..25) ---
    col_shades = [kur[0], kur[4], kur[3], kur[1]]
    for i, x in enumerate(range(6, 10)):
        c.vline(x, 17, 25, col_shades[i])
    c.hline(5, 10, 24, kur[2])  # lower pedestal collar ring
    c.hline(6, 9, 20, kur[5])   # mid decorative ring

    # --- 3. Brushed-Silver Coin Mechanism Box & Swivel Yoke (x=5..10, y=11..17) ---
    c.box(5, 12, 10, 17, stl[0])
    c.rect(6, 13, 9, 16, stl[4])
    c.vline(6, 13, 16, stl[6])
    c.vline(9, 13, 16, stl[2])
    # Coin slot, red instruction plaque & brass coin-return knob
    c.set(7, 14, kur[0])  # vertical coin slot
    c.set(8, 14, red[4])  # tiny red badge
    c.set(7, 15, yel[4])  # brass return button
    # Swivel U-yoke mount (x=5..10, y=10..12)
    c.hline(5, 10, 11, stl[5])
    c.set(5, 10, stl[4])
    c.set(10, 10, stl[2])

    # --- 4. Classic Brushed-Silver Twin Binocular Head (x=2..14, y=2..10, 3/4 view showing distinct twin barrels!) ---
    # Rear (far) barrel peeking above/behind (x=4..12, y=2..5)
    c.hline(5, 11, 2, stl[0])
    c.hline(4, 12, 3, cw[5])   # far barrel sunlit top
    c.hline(4, 12, 4, stl[3])  # far barrel side
    c.hline(3, 12, 5, stl[1])  # deep valley seam between rear & front barrels!
    # Front (near) barrel (x=3..12, y=6..9)
    c.hline(3, 12, 6, wh[6])   # near barrel bright sunlit crest!
    c.hline(3, 12, 7, stl[5])
    c.hline(3, 12, 8, stl[3])
    c.hline(4, 12, 9, stl[0])
    # Central brass focusing bridge & dial across the twin barrels (x=7..8, y=4..6)
    c.set(7, 4, yel[5])
    c.set(8, 4, yel[4])
    c.set(7, 5, yel[3])
    c.set(8, 5, stl[2])

    # Left side: Twin Dark-Rubber Eyepieces & Aiming Handles (x=2..3, y=3..11)
    c.set(3, 3, kur[2])
    c.set(2, 4, kur[1])
    c.set(2, 6, kur[3])
    c.set(2, 7, kur[1])
    c.set(2, 8, kur[0])
    # Angled side aiming grip handle (x=2..4, y=9..11)
    c.set(3, 9, kur[2])
    c.set(3, 10, kur[3])
    c.set(2, 11, kur[1])

    # Right side: Twin Recessed Objective Lenses with Sky Glint (x=12..14, y=3..9)
    c.set(13, 3, gls[5])  # far barrel objective lens glint
    c.set(13, 4, gls[2])
    c.set(14, 3, stl[0])
    c.set(14, 4, stl[0])
    c.set(13, 5, stl[0])
    c.set(13, 6, wh[6])   # near barrel bright objective lens glint
    c.set(13, 7, gls[4])
    c.set(13, 8, gls[1])
    c.vline(14, 6, 8, stl[0])
    c.set(13, 9, stl[0])

    return c.img


# ---------------------------------------------------------------------------
# Registry, Self-Verification & 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
SPECS = [
    ("mo2k-c12-ferry-bollard-hd", 32, 32, "C", "Ferry Bollard & Rope", gen_ferry_bollard_hd),
    ("mo2k-c12-lifebuoy-stand-dk", 32, 32, "C", "Lifebuoy Safety Post", gen_lifebuoy_stand_dk),
    ("mo2k-c12-ferry-ticket-ksk", 48, 48, "A", "Ferry Ticket Kiosk", gen_ferry_ticket_ksk),
    ("mo2k-c12-marina-power-ped", 16, 32, "A", "Marina Power Pedestal", gen_marina_power_ped),
    ("mo2k-c12-dock-cleat-fend", 32, 32, "C", "Dock Cleat & Fenders", gen_dock_cleat_fend),
    ("mo2k-c12-lighthouse-mini", 32, 64, "A", "Mini Breakwater Beacon", gen_lighthouse_mini),
    ("mo2k-c12-cablecar-cabin", 48, 48, "A", "Sightseeing Cable Car", gen_cablecar_cabin),
    ("mo2k-c12-harbor-sign-tide", 32, 48, "B", "Tide & Ferry Board", gen_harbor_sign_tide),
    ("mo2k-c12-gangway-ramp-dk", 64, 32, "C", "Boarding Gangway Ramp", gen_gangway_ramp_dk),
    ("mo2k-c12-coin-bino-pier", 16, 32, "C", "Pier Coin Binoculars", gen_coin_bino_pier),
]


def verify_image(sprite_id: str, img: Image.Image, exp_w: int, exp_h: int) -> None:
    assert img.size == (exp_w, exp_h), f"{sprite_id}: size {img.size} != {(exp_w, exp_h)}"
    px = img.load()
    pv = 0
    av = 0
    blk = 0
    opaque = 0
    for y in range(exp_h):
        for x in range(exp_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    blk += 1
                if (r, g, b) not in ALLOWED_RGB:
                    pv += 1
    assert pv == 0 and av == 0 and blk == 0 and opaque > 0, (
        f"{sprite_id} FAILED: pv={pv}, av={av}, blk={blk}, opaque={opaque}"
    )


def build_preview_4x(rendered: list[tuple[str, int, int, str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    card_w = 292
    card_h = 330
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad * 2 + rows * card_h + (rows - 1) * 12

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 33, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 — c12_b07 (Harbor Ferry, Pier, Marina & Cable Car) | 4x QA Sheet | fable-city.json locked",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, w, h, fcls, title, img) in enumerate(rendered):
        col_i = idx % cols
        row_i = idx // cols
        cx0 = pad + col_i * (card_w + 12)
        cy0 = header_h + pad + row_i * (card_h + 12)

        # Card background
        draw.rectangle([cx0, cy0, cx0 + card_w, cy0 + card_h], fill=(42, 46, 62, 255), outline=(76, 82, 104, 255))

        # Checkerboard stage box for 4x sprite
        up_w, up_h = w * scale, h * scale
        stage_x = cx0 + (card_w - up_w) // 2
        stage_y = cy0 + 48 + (256 - up_h) // 2

        for sy in range(0, up_h, 16):
            for sx in range(0, up_w, 16):
                chk = (58, 63, 82, 255) if ((sx // 16 + sy // 16) % 2 == 0) else (50, 54, 72, 255)
                draw.rectangle(
                    [stage_x + sx, stage_y + sy, min(stage_x + sx + 15, stage_x + up_w - 1), min(stage_y + sy + 15, stage_y + up_h - 1)],
                    fill=chk,
                )
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + up_w, stage_y + up_h], outline=(110, 120, 148, 255))

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (stage_x, stage_y))

        # Also show 1x actual size preview in bottom-right of card so wide 64x32 sprites never overlap header text
        sheet.alpha_composite(img, (cx0 + card_w - w - 10, cy0 + card_h - h - 8))

        badge_col = {"A": (84, 144, 168, 255), "B": (212, 172, 56, 255), "C": (104, 188, 116, 255)}[fcls]
        draw.text((cx0 + 10, cy0 + 8), f"{idx + 1}. {sid}", fill=(242, 238, 234, 255), font=font)
        draw.text((cx0 + 10, cy0 + 24), f"{w}x{h}px ({w // 16}x{h // 16})  [Class {fcls}]  {title}", fill=badge_col, font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, str, Image.Image]] = []
    for sid, w, h, fcls, title, fn in SPECS:
        img = fn()
        verify_image(sid, img, w, h)
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, w, h, fcls, title, img))
        print(f"OK  {sid:26s}  {w:2d}x{h:2d}  Class {fcls}")
    build_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
