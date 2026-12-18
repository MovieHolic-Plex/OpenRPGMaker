#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W02 batch w02_b07.

Slug: w02_diagon_hogsmeade_shops / Batch: w02_b07
Title: 마법 은행·금고·황금저울·대리석카운터 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked RGBA, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent


def _find_repo_root(start: Path) -> Path:
    for p in (start, *start.parents):
        if (p / "harness" / "object-gen-v2" / "palettes" / "fable-city.json").is_file():
            return p
    raise FileNotFoundError("Could not locate repo root containing harness/object-gen-v2")


REPO_ROOT = _find_repo_root(BATCH_DIR)
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w02-bnk-counter (4x2 = 64x32, Class A)
# Polished white marble bank teller desk topped with ornate brass security
# bars and green banker's lamp.
# ---------------------------------------------------------------------------
def make_bnk_counter() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    whi = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    grn = R["green"]
    fol = R["foliage"]
    mapl = R["maple"]
    red = R["red"]
    kur = R["kuro"]
    asp = R["asphalt"]
    blu = R["blue"]

    # Soft bottom-right ground contact shadow
    c.rect(4, 29, 62, 30, asp[0])
    c.hline(6, 61, 31, asp[1])

    # Stepped dark polished granite plinth base (x=2..60, y=27..29)
    c.rect(2, 27, 60, 29, kur[1])
    c.hline(3, 59, 27, kur[4])
    c.hline(3, 59, 28, kur[2])
    for bx in (3, 4, 21, 22, 40, 41, 58, 59):
        c.px(bx, 28, yel[3])

    # White marble front facade body (x=3..59, y=16..26)
    c.rect(3, 16, 59, 26, cwh[0])
    c.rect(4, 17, 58, 26, whi[4])
    c.hline(4, 58, 16, cwh[0])  # bullnose overhang shadow

    # 4 Fluted white marble pilasters dividing 3 recessed gilded panels
    pilasters = [(3, 7), (20, 24), (38, 42), (55, 59)]
    for px0, px1 in pilasters:
        c.rect(px0, 17, px1, 26, cwh[1])
        c.vline(px0 + 1, 17, 26, whi[6])
        c.vline(px0 + 2, 17, 26, cwh[2])
        c.vline(px0 + 3, 17, 26, whi[5])
        # Gilded brass capital & base collars on each pilaster
        c.hline(px0 + 1, px1 - 1, 17, yel[4])
        c.px(px1 - 1, 17, ora[2])
        c.hline(px0 + 1, px1 - 1, 26, yel[3])

    # 3 Recessed veined Carrara marble panels with gilt frames & medallions
    panels = [(8, 19), (25, 37), (43, 54)]
    for rx0, rx1 in panels:
        c.frame(rx0, 18, rx1, 25, yel[3])
        c.hline(rx0, rx1 - 1, 18, yel[4])
        c.vline(rx1, 18, 25, ora[2])
        c.rect(rx0 + 1, 19, rx1 - 1, 24, whi[5])
        c.hline(rx0 + 1, rx1 - 1, 19, cwh[3])
        # Diagonal subtle grey-blue marble veining
        for step in range(4):
            c.px(rx0 + 2 + step * 2, 20 + (step % 3), cwh[2])
            c.px(rx0 + 3 + step * 2, 21 + (step % 3), cwh[3])
        # Central brass rosette medallion
        mcx = (rx0 + rx1) // 2
        c.rect(mcx - 1, 21, mcx + 1, 22, yel[3])
        c.px(mcx - 1, 21, yel[5])
        c.px(mcx + 1, 22, ora[2])

    # 3/4 Polished White Marble Countertop Slab (x=1..61, y=9..15 -> 7px deep!)
    c.rect(2, 9, 60, 15, cwh[0])
    c.px(2, 9, None)
    c.px(60, 9, None)
    c.hline(3, 59, 9, cwh[1])       # rear marble edge
    c.rect(2, 10, 60, 13, whi[5])   # broad sunlit 3/4 marble top plane
    c.hline(3, 59, 10, whi[6])      # rear-left gleam
    # Delicate Carrara marble veins across top slab
    for vx, vy in [
        (6, 11), (7, 12), (8, 12), (14, 10), (15, 11), (16, 12),
        (23, 11), (24, 12), (39, 11), (40, 12), (41, 13), (53, 11), (54, 12),
    ]:
        c.px(vx, vy, cwh[3])
        c.px(vx + 1, vy, whi[6])

    # Projecting bullnose marble front lip + inlaid brass trim (y=14..15)
    c.hline(1, 61, 14, whi[6])
    c.px(1, 14, cwh[2])
    c.px(61, 14, cwh[1])
    c.hline(1, 61, 15, cwh[2])
    c.hline(3, 59, 15, yel[3])      # fine brass inlay molding along bullnose
    for hx in range(5, 58, 6):
        c.px(hx, 15, yel[5])

    # Desktop props on customer/clerk counter plane (y=10..13)
    # 1) Crimson velvet/leather teller blotter at center pass-through (x=27..35, y=10..13)
    c.rect(27, 10, 35, 13, mapl[1])
    c.rect(28, 11, 34, 12, red[3])
    c.px(28, 11, red[4])
    for cxp, cyp in ((27, 10), (35, 10), (27, 13), (35, 13)):
        c.px(cxp, cyp, yel[4])
    # 2) Parchment bank slip & quill inkpot on left (x=10..16)
    c.rect(11, 11, 15, 13, cre[5])
    c.hline(11, 14, 11, cre[6])
    c.px(12, 12, cwh[2])
    c.px(14, 12, cwh[2])
    c.rect(8, 11, 9, 12, blu[3])
    c.px(8, 10, yel[4])
    # 3) Neat gold galleon stack near center-left (x=19..22, y=11..13)
    c.rect(19, 11, 21, 13, ora[2])
    c.hline(19, 20, 11, yel[5])
    c.px(22, 12, yel[4])

    # Ornate Brass Teller Security Grille mounted along mid-rear counter (y=1..10)
    # Base brass sill rail (y=10)
    c.hline(5, 25, 10, yel[2])
    c.hline(37, 57, 10, yel[2])
    c.hline(5, 25, 9, yel[4])
    c.hline(37, 57, 9, yel[4])

    # Vertical brass security bars (left wing x=9..21, right wing x=41..53)
    for bx in (9, 12, 15, 18, 21, 41, 44, 47, 50, 53):
        c.vline(bx, 4, 9, yel[4])
        c.vline(bx + 1, 4, 9, ora[1])
        c.px(bx, 5, yel[5])

    # Upper brass cornice rails (y=3..4) + scrollwork dots (y=2)
    for wx0, wx1 in ((6, 24), (38, 56)):
        c.hline(wx0, wx1, 3, yel[5])
        c.hline(wx0, wx1, 4, ora[2])
        for sx in range(wx0 + 2, wx1, 3):
            c.px(sx, 2, yel[3])

    # Central Arched Teller Pass-Through Window (x=25..37, y=1..10)
    # Open lower pass-through (y=6..10 at x=27..35), arched brass crown above (y=1..5)
    c.hline(28, 34, 1, yel[5])
    c.hline(26, 36, 2, yel[4])
    c.hline(28, 34, 2, ora[2])
    c.px(26, 3, yel[4])
    c.px(27, 3, ora[2])
    c.px(35, 3, yel[4])
    c.px(36, 3, ora[2])
    # Short decorative arch fan bars at y=2..4
    for abx in (29, 31, 33):
        c.vline(abx, 2, 4, yel[3])
    c.hline(27, 35, 5, yel[4])  # arched window lintel bar

    # 4 Sturdy Brass Grille Pillars with gleaming ball finials
    for gpx in (5, 24, 37, 56):
        c.rect(gpx, 2, gpx + 1, 10, yel[3])
        c.vline(gpx, 2, 10, yel[5])
        c.vline(gpx + 1, 3, 10, ora[2])
        c.px(gpx, 1, cre[6])
        c.px(gpx + 1, 1, yel[4])

    # Classic Emerald-Green Banker's Desk Lamp on foreground right (x=45..52, y=5..13)
    # Warm light pool cast onto white marble
    c.rect(46, 11, 51, 13, cre[5])
    c.hline(47, 50, 11, cre[6])
    # Stepped brass lamp foot & stem
    c.rect(47, 12, 50, 13, yel[3])
    c.px(47, 12, yel[5])
    c.px(50, 13, ora[2])
    c.vline(48, 9, 11, yel[4])
    c.vline(49, 9, 11, ora[2])
    # Glowing bulb peek under shade
    c.hline(47, 50, 9, cre[6])
    c.px(46, 9, yel[5])
    c.px(51, 9, yel[4])
    # Domed emerald-green cased glass shade (x=45..52, y=5..8)
    c.hline(47, 50, 5, grn[1])
    c.rect(45, 6, 52, 8, grn[0])
    c.rect(46, 6, 51, 8, grn[3])
    c.hline(47, 49, 6, fol[6])  # bright glass specular highlight
    c.px(46, 7, grn[4])
    c.hline(46, 51, 8, grn[2])
    c.px(45, 8, yel[3])         # brass end caps on shade
    c.px(52, 8, yel[3])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w02-bnk-scale (2x2 = 32x32, Class A)
# Carved desk topped with an intricate brass coin balance scale, loupe,
# and gold stacks.
# ---------------------------------------------------------------------------
def make_bnk_scale() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    grn = R["green"]
    mid = R["midori"]
    gls = R["glass"]
    red = R["red"]
    strw = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadows under carved desk legs
    c.rect(3, 29, 29, 30, asp[0])
    c.hline(10, 21, 30, asp[1])

    # Rear recessed kneehole shadow & wooden stretcher bar (y=23..28)
    c.rect(6, 23, 25, 26, dkw[1])
    c.hline(7, 24, 26, wod[2])  # lower wooden stretcher rail
    # Rear legs peeking in 3/4
    c.rect(7, 25, 8, 28, dkw[1])
    c.rect(23, 25, 24, 28, dkw[1])

    # Front carved mahogany legs (x=3..6 and x=25..28, y=24..29)
    for lx in (3, 25):
        c.rect(lx, 24, lx + 3, 29, dkw[0])
        c.vline(lx + 1, 24, 27, wod[4])
        c.vline(lx + 2, 24, 27, wod[2])
        # Brass ferrule feet
        c.hline(lx + 1, lx + 2, 28, yel[4])
        c.px(lx + 2, 28, ora[2])

    # Carved wooden apron & twin side drawers (x=3..28, y=19..24)
    c.rect(3, 19, 28, 24, dkw[0])
    c.hline(4, 27, 19, dkw[1])  # under-top overhang shadow
    # Center arched kneehole bridge (x=14..17, y=20..22)
    c.rect(14, 20, 17, 22, wod[2])
    c.hline(14, 17, 23, dkw[0])
    c.rect(14, 23, 17, 24, dkw[1])
    # Left & Right carved drawers
    for dx0, dx1 in ((4, 13), (18, 27)):
        c.rect(dx0, 20, dx1, 23, wod[3])
        c.hline(dx0, dx1, 20, wod[4])
        c.vline(dx0, 20, 23, ced[3])
        mx = (dx0 + dx1) // 2
        c.px(mx, 21, yel[5])
        c.px(mx + 1, 21, ora[2])

    # 3/4 Mahogany Desktop with Inlaid Emerald Velvet Pad (x=2..29, y=12..18 -> 7px deep!)
    c.rect(2, 12, 29, 18, dkw[1])
    c.px(2, 12, None)
    c.px(29, 12, None)
    c.hline(3, 28, 12, wod[3])
    c.rect(3, 13, 28, 16, wod[4])
    # Inlaid emerald-green velvet appraiser mat (x=5..26, y=13..16)
    c.rect(5, 13, 26, 16, mid[1])
    c.rect(6, 13, 25, 15, grn[1])
    c.hline(6, 24, 13, mid[2])
    # Bullnose carved front edge (y=17..18)
    c.hline(2, 29, 17, ced[4])
    c.px(2, 17, wod[2])
    c.px(29, 17, dkw[2])
    c.hline(3, 28, 18, wod[2])

    # Foreground Gold Galleon Stacks on left of mat (x=4..8, y=13..16)
    c.rect(5, 13, 6, 16, ora[2])
    c.hline(5, 6, 13, yel[5])
    c.px(5, 15, yel[4])
    c.px(7, 15, yel[5])
    c.px(7, 16, ora[3])
    c.px(9, 16, yel[4])

    # Jeweler's Brass Loupe & Faceted Ruby on right of mat (x=21..27, y=14..16)
    c.px(21, 15, red[4])        # ruby gem under inspection
    c.px(21, 16, red[2])
    c.rect(23, 14, 26, 16, yel[3])
    c.px(23, 14, yel[5])
    c.rect(24, 14, 25, 15, gls[5])
    c.px(24, 14, gls[6])
    c.px(27, 16, ora[2])        # loupe handle

    # Intricate Brass Coin Balance Scale (centered at x=15, y=1..15)
    # Stepped brass pedestal base (x=12..18, y=14..15)
    c.rect(12, 15, 18, 15, ora[1])
    c.hline(12, 17, 15, yel[3])
    c.hline(13, 17, 14, yel[4])
    c.px(13, 14, yel[5])
    # Central turned brass column & pointer dial (x=15, y=2..13)
    c.vline(15, 2, 13, yel[4])
    c.vline(16, 8, 13, ora[1])
    c.px(15, 1, cre[6])         # top finial glint
    c.rect(14, 4, 16, 6, yel[2])
    c.px(15, 5, cre[6])         # white balance dial face

    # Sculpted S-curved horizontal balance beam (tilted 1px left from coin weight!)
    c.hline(8, 14, 5, yel[4])
    c.hline(9, 13, 6, ora[2])
    c.px(7, 5, yel[5])          # left beam hook tip
    c.hline(16, 22, 4, yel[5])
    c.hline(17, 21, 5, ora[2])
    c.px(23, 4, yel[4])         # right beam hook tip

    # Suspension chains & Left Weighing Pan (x=5..10, y=6..12) with Gold Galleons
    for cy in range(6, 11):
        c.px(6 if cy >= 8 else 7, cy, strw[2])
        c.px(9 if cy >= 8 else 8, cy, yel[2])
    # Gold coins heaped in left pan
    c.hline(7, 9, 10, yel[5])
    c.px(8, 9, cre[6])
    c.px(6, 10, yel[4])
    # Left brass pan dish
    c.hline(5, 10, 11, yel[4])
    c.px(5, 11, yel[5])
    c.hline(6, 9, 12, ora[2])

    # Suspension chains & Right Weighing Pan (x=20..25, y=5..11) with Assay Weights
    for cy in range(5, 10):
        c.px(21 if cy >= 7 else 22, cy, strw[2])
        c.px(24 if cy >= 7 else 23, cy, yel[2])
    # Calibrated brass cylinder weights
    c.rect(21, 8, 22, 9, ora[3])
    c.px(21, 8, yel[5])
    c.px(23, 9, yel[4])
    # Right brass pan dish
    c.hline(20, 25, 10, yel[4])
    c.px(20, 10, yel[5])
    c.hline(21, 24, 11, ora[2])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w02-bnk-vault-dr (3x3 = 48x48, Class A)
# Heavy riveted steel and brass circular subterranean bank vault door with
# spoke wheel.
# ---------------------------------------------------------------------------
def make_bnk_vault_dr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    pav = R["pavement"]
    sto = R["stone"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground drop shadow & heavy beveled steel vault threshold (y=41..46)
    c.rect(4, 44, 45, 46, asp[0])
    c.rect(2, 41, 45, 44, kur[1])
    c.rect(3, 41, 10, 43, pav[2])
    c.rect(37, 41, 44, 43, pav[2])
    # Machined steel vault sill ramp at center (x=10..37, y=41..44)
    c.rect(10, 41, 37, 43, stl[3])
    c.hline(10, 37, 41, stl[5])
    for gx in range(13, 36, 4):
        c.vline(gx, 42, 43, stl[1])

    # Massive Outer Subterranean Stone & Armored Steel Portal (x=2..45, y=3..41)
    c.rect(2, 4, 45, 41, kur[1])
    c.rect(4, 3, 43, 4, kur[1])  # stepped masonry crown silhouette
    c.px(2, 4, None)
    c.px(45, 4, None)

    # 3/4 Top Plane (y=4..12 -> 9px deep visible stone & steel lintel slab!)
    c.rect(4, 4, 43, 8, pav[4])
    c.hline(5, 42, 4, pav[5])
    # Ashlar masonry joints across 3/4 stone top
    for jx in (14, 24, 34):
        c.vline(jx, 4, 8, pav[2])
        c.vline(jx + 1, 4, 8, sto[5])
    c.hline(3, 44, 6, pav[3])
    # Armored riveted steel lintel deck overhanging front (y=8..12)
    c.rect(3, 8, 44, 11, stl[4])
    c.hline(3, 44, 8, stl[2])
    c.hline(3, 44, 11, stl[5])
    c.hline(2, 45, 12, stl[6])   # crisp sunlit 3/4 front steel bevel
    c.px(2, 12, stl[3])
    c.px(45, 12, stl[2])
    for rx in range(6, 43, 5):
        c.px(rx, 10, stl[6])
        c.px(rx + 1, 10, stl[2])
    c.hline(3, 44, 13, kur[0])   # deep eave shadow under armored lintel

    # Left & Right Rusticated Stone Vault Piers (x=3..10 and x=37..44, y=14..40)
    for px0, px1 in ((3, 10), (37, 44)):
        c.rect(px0, 14, px1, 40, pav[3])
        c.vline(px0, 14, 40, pav[4])
        c.vline(px1, 14, 40, pav[1])
        for my in (19, 25, 31, 37):
            c.hline(px0, px1, my, pav[1])
            c.hline(px0, px1 - 1, my + 1, sto[4])
        # Bolted iron reinforcement brackets on inner pier jambs
        jx = px1 - 1 if px0 == 3 else px0 + 1
        c.vline(jx, 14, 40, kur[2])

    # Dark recessed square vault chamber opening behind circular door (x=10..37, y=14..40)
    c.rect(10, 14, 37, 40, kur[0])

    # Giant Circular Steel & Brass Vault Door (cx=23.5, cy=27.5, outer radius 15.2)
    cx, cy = 23.5, 27.5
    for y in range(12, 43):
        for x in range(8, 40):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r > 15.2:
                continue
            # Directional top-left light factor (-1 bottom-right .. +1 top-left)
            light = (-dx - dy) / (max(r, 1.0) * 1.414)
            if r >= 14.1:
                c.px(x, y, kur[1])
            elif r >= 11.8:
                # Heavy machined outer steel bezel ring
                if light > 0.35:
                    c.px(x, y, stl[6])
                elif light > -0.15:
                    c.px(x, y, stl[4])
                else:
                    c.px(x, y, stl[2])
            elif r >= 10.8:
                # Recessed circular door seam groove
                c.px(x, y, kur[0] if light > 0 else stl[3])
            else:
                # Thick brushed-steel inner vault door slab
                sheen = dx * 0.6 + dy * 0.8
                if -2.5 <= sheen <= 1.2 and light > -0.2:
                    c.px(x, y, ibu[5])
                elif light > 0.25:
                    c.px(x, y, stl[4])
                elif light > -0.3:
                    c.px(x, y, ibu[3])
                else:
                    c.px(x, y, stl[2])

    # 12 Perimeter Brass & Steel Rivets around bezel ring (r=12.9)
    for k in range(12):
        ang = math.radians(k * 30 + 15)
        rx = int(round(cx + 12.9 * math.cos(ang)))
        ry = int(round(cy + 12.9 * math.sin(ang)))
        c.px(rx, ry, yel[5] if k % 2 == 0 else stl[6])
        if rx + 1 < 46:
            c.px(rx + 1, ry, ora[1] if k % 2 == 0 else kur[1])

    # 4 Polished Steel Locking Bolts on left rim (y=20, 25, 30, 35)
    for by in (20, 25, 30, 35):
        c.rect(7, by, 13, by + 2, kur[1])
        c.hline(8, 12, by, stl[6])
        c.hline(8, 12, by + 1, stl[3])
        c.vline(12, by, by + 1, yel[4])  # brass bolt bushing

    # Twin Massive External Steel Hinge Assemblies on right (y=18..22 and y=32..36)
    for hy in (18, 32):
        # Tapered horizontal steel hinge yoke bar across door face
        c.rect(28, hy + 1, 38, hy + 3, kur[1])
        c.hline(29, hy + 1, 37, stl[5])
        c.hline(29, hy + 2, 37, stl[3])
        c.px(30, hy + 1, yel[4])
        # Vertical cylindrical hinge barrel at x=38..41
        c.rect(38, hy - 1, 41, hy + 5, kur[1])
        c.vline(39, hy, hy + 4, stl[6])
        c.vline(40, hy, hy + 4, stl[3])
        c.hline(39, 40, hy - 1, yel[4])  # brass top cap
        c.hline(39, 40, hy + 5, ora[2])  # brass bottom cap

    # Central Brass Clockwork Escutcheon & 6-Spoke Locking Wheel (cx=23.5, cy=27.5)
    for y in range(20, 36):
        for x in range(16, 32):
            dx = x - 23.5
            dy = y - 27.5
            r = math.hypot(dx, dy)
            if 5.2 <= r <= 6.8:
                # Outer brass locking wheel rim
                if dx + dy < -1.5:
                    c.px(x, y, cre[6])
                elif dx + dy < 2.5:
                    c.px(x, y, yel[4])
                else:
                    c.px(x, y, ora[2])
            elif 2.4 < r < 5.2:
                # Recessed dark clockwork mechanism cavity
                c.px(x, y, kur[1])

    # 6 Polished Brass Wheel Spokes + Drop Shadows
    spoke_pts = [
        (23, 22), (23, 23), (24, 24),
        (23, 31), (24, 32), (24, 33),
        (19, 25), (20, 26), (21, 26),
        (26, 29), (27, 29), (28, 30),
        (19, 30), (20, 29), (21, 29),
        (26, 26), (27, 26), (28, 25),
    ]
    for sx, sy in spoke_pts:
        c.px(sx, sy, yel[5])
        if c.buf[sy + 1, sx, 0] == kur[1][0]:
            c.px(sx, sy + 1, ora[1])

    # Central gleaming brass hubcap (x=22..25, y=26..29)
    c.rect(22, 26, 25, 29, ora[2])
    c.rect(22, 26, 24, 28, yel[4])
    c.px(22, 26, cre[6])
    c.px(23, 27, yel[5])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w02-bnk-minecart (3x2 = 48x32, Class A)
# Iron-plated underground vault rail cart with cushioned bench and front
# brass headlamp.
# ---------------------------------------------------------------------------
def make_bnk_minecart() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    red = R["red"]
    mapl = R["maple"]
    pnk = R["pink"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Ground rail strip & contact shadow under flanged wheels (y=28..30)
    c.rect(5, 29, 44, 30, asp[0])
    for sx in (8, 18, 28, 38):
        c.rect(sx, 28, sx + 3, 29, pav[2])
    c.hline(3, 45, 28, stl[4])
    c.hline(3, 45, 29, kur[1])

    # Far-side 3/4 rail wheels peeking slightly higher (y=22..26)
    for fwx in (16, 33):
        c.ellipse(fwx, 24.5, 3.2, 2.8, kur[1])
        c.ellipse(fwx, 24.5, 2.0, 1.8, stl[2])

    # Heavy cast-iron chassis beam, rear coupling & front cowcatcher bumper (y=21..27)
    c.rect(8, 22, 40, 25, kur[1])
    c.hline(9, 39, 23, stl[2])
    # Rear iron coupling link (left: x=4..7, y=23..24)
    c.rect(4, 23, 7, 24, stl[3])
    c.px(5, 23, stl[5])
    # Front angled iron cowcatcher bumper (right: x=40..45, y=22..27)
    for i in range(5):
        c.hline(40, 41 + i, 22 + i, kur[1])
        if i < 4:
            c.hline(40, 40 + i, 22 + i, stl[3])
    c.hline(40, 44, 26, stl[4])

    # Rear Handbrake Lever on left (x=3..6, y=9..22)
    c.vline(6, 15, 22, kur[2])
    c.vline(5, 11, 17, stl[3])
    c.rect(3, 9, 5, 11, yel[4])  # brass brake grip
    c.px(3, 9, cre[6])

    # Flared Iron-Plated Passenger Cart Body (x=6..41, y=7..22)
    # Tapered silhouette: x=6..41 at y=8..14 -> x=8..39 at y=22
    for y in range(14, 23):
        inset = (y - 14) // 4
        c.hline(6 + inset, 41 - inset, y, kur[1])
        if y < 22:
            c.hline(7 + inset, 40 - inset, y, ibu[3] if y < 19 else stl[2])

    # 3/4 Open Top Rim & Passenger Tub Interior (x=6..41, y=7..14 -> 8px deep!)
    c.rect(7, 7, 40, 13, kur[1])
    c.hline(8, 39, 7, stl[4])    # rear rolled steel rim
    c.hline(8, 39, 8, kur[2])    # inner back wall top
    c.rect(8, 9, 39, 12, kur[0]) # deep passenger tub interior

    # Plush Crimson Tufted Leather Bench inside tub (x=9..26, y=8..12)
    # High padded backrest on left-rear (x=9..13, y=7..12)
    c.rect(9, 7, 13, 12, mapl[1])
    c.rect(10, 8, 12, 11, red[3])
    c.hline(10, 12, 8, pnk[4])
    # Tufted seat cushion (x=13..26, y=9..12)
    c.rect(13, 9, 26, 12, red[2])
    c.hline(13, 25, 9, red[4])
    for tx in (15, 19, 23):
        c.px(tx, 10, mapl[0])    # diamond button tufts
        c.px(tx + 1, 10, pnk[4])

    # Brass passenger grab-rail inside front compartment (x=29..36, y=8..12)
    c.hline(29, 36, 9, yel[4])
    c.vline(29, 9, 12, yel[3])
    c.vline(36, 9, 12, ora[2])
    c.px(29, 9, cre[6])

    # Front rolled steel & brass bolster rim (y=13..14)
    c.hline(6, 41, 13, stl[6])
    c.hline(6, 41, 14, stl[3])
    # Brass corner armor bolsters at 4 corners of tub rim
    for bx0, bx1, by in ((6, 9, 7), (38, 41, 7), (6, 9, 13), (38, 41, 13)):
        c.rect(bx0, by, bx1, by + 1, yel[4])
        c.px(bx0, by, cre[6])
        c.px(bx1, by + 1, ora[2])

    # Riveted Iron Side Panel Ribs & Embossed Brass Bank Crest (y=15..21)
    for rx in (18, 29):
        c.vline(rx, 15, 21, stl[4])
        c.vline(rx + 1, 15, 21, kur[1])
    for rvx in (9, 13, 16, 21, 26, 32, 35, 38):
        c.px(rvx, 16, stl[5])
        if 9 < rvx < 38:
            c.px(rvx, 20, stl[4])
    # Embossed brass Gringotts crest plaque in center bay (x=21..26, y=16..19)
    c.rect(21, 16, 26, 19, ora[2])
    c.rect(21, 16, 25, 18, yel[4])
    c.px(21, 16, cre[6])
    c.px(23, 17, ora[1])
    c.px(24, 17, yel[5])

    # Front Brass Headlamp mounted on right nose (x=40..45, y=10..16)
    c.px(42, 10, yel[4])         # top brass vent cap
    c.rect(40, 11, 44, 16, ora[2])
    c.rect(41, 11, 43, 15, yel[4])
    c.hline(41, 43, 11, yel[5])
    # Glowing domed glass headlamp lens on right face (x=44..45, y=12..15)
    c.vline(44, 12, 15, yel[5])
    c.vline(45, 12, 15, cre[6])
    c.px(45, 12, yel[4])
    c.px(45, 15, yel[4])

    # Foreground Flanged Cast-Iron Rail Wheels (cx=14, cy=25.5 and cx=32, cy=25.5)
    for wcx in (14, 32):
        c.ellipse(wcx, 25.5, 4.2, 3.8, kur[1])
        c.ellipse(wcx, 25.5, 3.3, 2.9, stl[4])
        c.ellipse(wcx, 25.5, 2.2, 1.9, kur[2])
        # Sunlit top-left steel flange arc
        c.hline(wcx - 2, wcx, 23, stl[6])
        # Polished brass axle hubcap
        c.rect(wcx - 1, 25, wcx, 26, yel[4])
        c.px(wcx - 1, 25, cre[6])

    return c


# ---------------------------------------------------------------------------
# 5. wz-w02-bnk-gold-pile (3x2 = 48x32, Class A)
# Glittering mound of stacked gold galleons, jeweled chalices, and silver
# bullion bars.
# ---------------------------------------------------------------------------
def make_bnk_gold_pile() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Organic bottom-right contact shadow
    c.ellipse(25.0, 27.0, 20.5, 3.8, asp[0])
    c.ellipse(15.0, 26.5, 11.5, 3.2, asp[0])

    # Sculpted multi-peak 3/4 gold coin mound (3 overlapping mounds)
    lobes = [
        (14.5, 22.5, 11.5, 6.8),
        (33.0, 22.5, 11.5, 6.5),
        (23.5, 20.5, 14.5, 9.5),
    ]
    for y in range(10, 30):
        for x in range(2, 46):
            best = 99.0
            best_lobe = lobes[2]
            for lcx, lcy, lrx, lry in lobes:
                d = math.hypot((x - lcx) / lrx, (y - lcy) / lry)
                if d < best:
                    best = d
                    best_lobe = (lcx, lcy, lrx, lry)
            if best <= 1.0:
                lcx, lcy, lrx, lry = best_lobe
                nx = (x - lcx) / lrx
                ny = (y - lcy) / lry
                if best > 0.90:
                    c.px(x, y, cha[1] if ny > 0 else yel[0])
                else:
                    light = -nx * 0.55 - ny * 0.75
                    if light > 0.35:
                        c.px(x, y, yel[5])
                    elif light > 0.05:
                        c.px(x, y, yel[4])
                    elif light > -0.25:
                        c.px(x, y, yel[3])
                    elif light > -0.55:
                        c.px(x, y, ora[3])
                    else:
                        c.px(x, y, yel[1])

    # Crisp clustered 2px-3px coin disc highlights & warm shadow crevices
    coin_spots = [
        (10, 19), (13, 17), (16, 15), (18, 13), (21, 14), (25, 13),
        (28, 15), (31, 17), (35, 18), (15, 19), (19, 17), (23, 17),
        (27, 18), (22, 21), (12, 22), (38, 21),
    ]
    for cxp, cyp in coin_spots:
        c.hline(cxp, cxp + 1, cyp, yel[5])
        c.px(cxp, cyp, cre[6])
        c.hline(cxp, cxp + 1, cyp + 1, ora[2])

    # Ornate Jeweled Golden Chalice protruding from the mound peak (x=19..26, y=4..15)
    # 3/4 Elliptical goblet rim (y=4..6)
    c.rect(20, 4, 25, 6, yel[0])
    c.hline(20, 25, 4, cre[6])
    c.hline(21, 24, 5, ora[0])   # dark hollow goblet interior
    c.hline(20, 25, 6, yel[5])
    # Sculpted jeweled chalice bowl (y=7..10)
    c.rect(20, 7, 25, 9, yel[4])
    c.vline(20, 7, 9, yel[5])
    c.vline(25, 7, 9, ora[2])
    c.px(22, 8, red[4])          # inlaid ruby cabochon
    c.px(24, 8, grn[4])          # inlaid emerald cabochon
    c.hline(21, 24, 10, ora[3])
    # Slender stem & base nestled in gold coins (y=11..14)
    c.vline(22, 11, 13, yel[5])
    c.vline(23, 11, 13, ora[2])
    c.hline(21, 24, 14, yel[4])

    # Neat Cylindrical Stacks of Gold Galleons (left x=6..13 and right-mid x=36..39)
    stacks = [(6, 20, 27), (10, 22, 28), (37, 19, 25)]
    for sx, sy0, sy1 in stacks:
        c.rect(sx, sy0, sx + 3, sy1, cha[1])
        c.hline(sx + 1, sx + 2, sy0, cre[6])  # 3/4 top coin face
        c.px(sx, sy0 + 1, yel[5])
        c.px(sx + 3, sy0 + 1, yel[3])
        for ry in range(sy0 + 2, sy1):
            col_l = yel[5] if ry % 2 == 0 else ora[3]
            col_r = yel[3] if ry % 2 == 0 else yel[1]
            c.px(sx + 1, ry, col_l)
            c.px(sx + 2, ry, col_r)

    # Pyramid of 3 Gleaming 3/4 Silver Bullion Bars (x=26..40, y=19..28)
    silver_bars = [
        (26, 24, 32, 28),  # bottom-left silver ingot
        (33, 24, 39, 28),  # bottom-right silver ingot
        (29, 20, 36, 24),  # top silver ingot
    ]
    for bx0, by0, bx1, by1 in silver_bars:
        c.rect(bx0, by0, bx1, by1, stl[1])
        c.hline(bx0 + 1, bx1 - 1, by0 + 1, whi[6])   # 3/4 sunlit top plane
        c.hline(bx0 + 1, bx1 - 1, by0 + 2, cwh[4])   # top bevel lip
        c.hline(bx0 + 1, bx1 - 1, by0 + 3, stl[3])   # shaded front ingot face
        c.px(bx0 + 1, by0 + 3, cwh[3])

    # Pair of 3/4 Gold Bullion Ingots at front-center (x=15..23, y=23..28)
    for gx0, gy0 in ((15, 24), (18, 22)):
        c.rect(gx0, gy0, gx0 + 6, gy0 + 4, cha[1])
        c.hline(gx0 + 1, gx0 + 5, gy0 + 1, cre[6])
        c.hline(gx0 + 1, gx0 + 5, gy0 + 2, yel[5])
        c.hline(gx0 + 1, gx0 + 5, gy0 + 3, ora[3])

    # Loose Sparkling Faceted Rubies, Emeralds, and Sapphires
    gems = [
        (15, 18, red),
        (27, 17, grn),
        (22, 19, blu),
        (11, 17, red),
    ]
    for gx, gy, gramp in gems:
        c.rect(gx, gy, gx + 2, gy + 2, gramp[1])
        c.px(gx + 1, gy + 1, gramp[4])
        c.px(gx, gy, whi[6])  # crisp 1px facet glint

    # Scattered foreground gold galleons on floor
    for fcx, fcy in ((3, 27), (14, 29), (25, 29), (42, 27), (44, 25)):
        c.hline(fcx, fcx + 1, fcy, yel[5])
        c.hline(fcx, fcx + 1, fcy + 1, ora[2])

    # Crisp 4-point pixel sparkle stars
    for spx, spy in ((17, 9), (30, 12)):
        c.px(spx, spy, cre[6])
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.px(spx + dx, spy + dy, yel[5])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w02-bnk-treasure (2x2 = 32x32, Class A)
# Iron-banded oak vault chest propped open revealing sparkling coins and
# ruby gems.
# ---------------------------------------------------------------------------
def make_bnk_treasure() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    stl = R["steel"]
    kur = R["kuro"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    red = R["red"]
    pnk = R["pink"]
    grn = R["green"]
    blu = R["blue"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 28, 29, 30, asp[0])
    c.hline(7, 28, 30, asp[1])

    # Propped-Open Arched Oak & Iron Chest Lid (x=4..27, y=2..12)
    c.rect(6, 2, 25, 3, kur[1])
    c.rect(4, 3, 27, 11, kur[1])
    # Exterior top arch rim of open lid (y=3..4)
    c.hline(6, 25, 3, wod[4])
    c.hline(5, 26, 4, ced[4])
    for ix in (5, 6, 15, 16, 25, 26):
        c.vline(ix, 3, 4, stl[4])
    # Recessed inner cavity of propped-open lid (x=6..25, y=5..10)
    c.rect(6, 5, 25, 10, dkw[1])
    c.hline(6, 25, 7, dkw[0])
    for ix in (10, 21):
        c.vline(ix, 5, 10, kur[2])
    # Lid side walls & brass stay hinges
    c.vline(5, 5, 11, wod[3])
    c.vline(26, 5, 11, dkw[2])
    c.vline(6, 9, 12, yel[4])
    c.vline(25, 9, 12, yel[3])

    # 3/4 Open Chest Box Rim Brimming with Gold & Gems (x=4..27, y=10..17 -> 8px deep!)
    c.rect(4, 11, 27, 17, kur[1])
    # Brimming gold coin mound inside chest (x=6..25, y=10..16)
    c.rect(6, 11, 25, 16, ora[3])
    c.rect(7, 10, 24, 15, yel[4])
    c.hline(9, 22, 10, yel[5])
    for gx, gy in ((8, 12), (12, 11), (15, 14), (18, 11), (22, 13), (13, 15)):
        c.px(gx, gy, cre[6])
        c.px(gx + 1, gy, yel[5])
        c.px(gx, gy + 1, ora[2])

    # Sparkling Faceted Ruby Gems & Emerald inside chest
    # Large Ruby 1 (left-center: x=9..11, y=12..14)
    c.rect(9, 12, 11, 14, red[2])
    c.rect(9, 12, 10, 13, red[4])
    c.px(9, 12, pnk[5])
    # Large Ruby 2 (right-center: x=19..21, y=12..14)
    c.rect(19, 12, 21, 14, red[1])
    c.rect(19, 12, 20, 13, red[4])
    c.px(19, 12, whi[6])
    # Emerald & Sapphire accents
    c.rect(15, 11, 16, 12, grn[4])
    c.px(15, 11, whi[6])
    c.px(13, 13, blu[4])

    # Front oak & brass chest lip (y=16..17) with a spilling coin
    c.hline(5, 26, 16, yel[4])
    c.hline(5, 26, 17, wod[5])
    c.px(10, 16, cre[6])
    c.px(10, 17, yel[5])

    # Iron-Banded Oak Chest Front Elevation (x=4..27, y=18..28)
    c.rect(4, 18, 27, 28, kur[1])
    c.rect(6, 18, 25, 27, wod[3])
    c.hline(6, 25, 18, dkw[1])  # under-lip shadow
    c.hline(6, 25, 19, ced[3])
    c.hline(6, 25, 23, dkw[2])  # horizontal oak plank seam
    c.hline(6, 25, 24, wod[4])

    # Forged dark-steel corner bands & inner vertical straps
    for sx0, sx1 in ((4, 6), (25, 27)):
        c.rect(sx0, 16, sx1, 28, kur[1])
        c.vline(sx0 + 1, 16, 27, stl[3])
        for ry in (18, 22, 26):
            c.px(sx0 + 1, ry, stl[5])
    c.hline(5, 26, 27, stl[2])

    # Brass side carrying ring handles (x=2..3 and x=28..29, y=20..23)
    c.vline(3, 20, 23, yel[4])
    c.vline(2, 21, 22, yel[3])
    c.vline(28, 20, 23, yel[3])
    c.vline(29, 21, 22, ora[2])

    # Ornate Polished Brass Lock Escutcheon in center front (x=13..18, y=16..23)
    c.rect(13, 16, 18, 22, ora[2])
    c.rect(13, 16, 17, 21, yel[4])
    c.hline(14, 17, 23, ora[2])
    c.hline(14, 16, 22, yel[4])
    c.px(13, 16, cre[6])
    # Keyhole slot
    c.px(15, 18, dkw[0])
    c.px(16, 18, dkw[0])
    c.vline(15, 19, 20, dkw[0])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w02-bnk-pillar (2x3 = 32x48, Class A)
# Tall gleaming white marble bank hall column with gilded capital and
# dark base.
# ---------------------------------------------------------------------------
def make_bnk_pillar() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    whi = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(6, 44, 29, 46, asp[0])
    c.hline(8, 28, 46, asp[1])

    # 3/4 Square White Marble Abacus Top Slab (x=4..27, y=2..8 -> 7px deep!)
    c.rect(4, 2, 27, 8, cwh[0])
    c.px(4, 2, None)
    c.px(27, 2, None)
    c.hline(5, 26, 2, cwh[2])
    c.rect(5, 3, 26, 6, whi[5])
    c.hline(5, 22, 3, whi[6])
    # Subtle marble vein across 3/4 top slab
    for vx, vy in ((9, 4), (10, 5), (11, 5), (18, 4), (19, 5)):
        c.px(vx, vy, cwh[3])
    c.hline(5, 26, 7, whi[6])    # crisp front marble abacus edge
    # Gilded brass egg-and-dart cornice molding (y=8..9)
    c.hline(5, 26, 8, yel[4])
    for ex in range(6, 26, 3):
        c.px(ex, 8, cre[6])
        c.px(ex + 1, 8, ora[2])

    # Ornate Gilded Corinthian Capital (flared bell x=5..26 at y=9 -> x=8..23 at y=16)
    for y in range(9, 16):
        inset = (y - 9) // 2
        x0, x1 = 5 + inset, 26 - inset
        c.hline(x0, x1, y, cwh[1])
        c.hline(x0 + 1, x1 - 1, y, whi[4])
    # Golden corner volutes (y=9..12)
    c.rect(5, 9, 8, 11, yel[4])
    c.px(6, 9, cre[6])
    c.px(7, 10, ora[2])
    c.rect(23, 9, 26, 11, yel[3])
    c.px(25, 10, ora[2])
    # Two tiers of carved golden acanthus leaves (y=10..15)
    leaf_pts = [
        (9, 10, cre[6]), (10, 11, yel[5]), (11, 12, yel[4]),
        (15, 10, cre[6]), (15, 11, yel[5]), (16, 11, yel[4]), (16, 12, ora[2]),
        (21, 10, yel[4]), (20, 11, yel[3]), (20, 12, ora[2]),
        (10, 13, yel[5]), (11, 14, yel[4]), (12, 14, ora[2]),
        (15, 13, cre[6]), (15, 14, yel[5]), (16, 14, yel[3]),
        (20, 13, yel[4]), (19, 14, ora[2]),
    ]
    for lx, ly, lcol in leaf_pts:
        c.px(lx, ly, lcol)
    # Gilded astragal necking ring (y=16)
    c.hline(7, 24, 16, ora[2])
    c.hline(8, 22, 16, yel[4])
    c.hline(9, 16, 16, yel[5])
    c.px(10, 16, cre[6])

    # Fluted Gleaming White Marble Cylindrical Shaft (x=8..23, y=17..36)
    col_profile = [
        cwh[1],  # x=8  left contour
        whi[5],  # x=9  left cylinder rim
        cwh[3],  # x=10 flute 1 shadow
        whi[6],  # x=11 sunlit ridge 1
        whi[6],  # x=12 peak specular highlight
        cwh[3],  # x=13 flute 2 shadow
        whi[6],  # x=14 sunlit ridge 2
        whi[5],  # x=15 mid-light ridge
        cwh[2],  # x=16 flute 3 shadow
        whi[4],  # x=17 mid ridge 3
        whi[4],  # x=18
        cwh[1],  # x=19 flute 4 shadow
        cwh[3],  # x=20 right ridge 4
        cwh[2],  # x=21 shaded right cylinder
        cwh[1],  # x=22 deep right shade
        cwh[0],  # x=23 soft marble right contour
    ]
    for y in range(17, 37):
        for dx, col in enumerate(col_profile):
            c.px(8 + dx, y, col)
    c.hline(9, 22, 17, cwh[2])   # subtle capital overhang shadow

    # Diagonal natural grey-lavender Carrara marble veins across shaft
    vein_coords = [
        (10, 20), (11, 21), (12, 21), (13, 22), (14, 23), (15, 23),
        (14, 29), (15, 30), (16, 30), (17, 31), (18, 32), (19, 32),
    ]
    for vx, vy in vein_coords:
        c.px(vx, vy, cwh[3] if vx < 16 else cwh[2])

    # Molded Attic Torus Rings (y=37..39)
    c.hline(7, 24, 37, ora[2])
    c.hline(8, 22, 37, yel[4])
    c.hline(9, 15, 37, cre[6])
    c.rect(6, 38, 25, 39, cwh[0])
    c.hline(7, 23, 38, whi[6])
    c.hline(7, 24, 39, cwh[3])

    # Heavy Square Dark Polished Marble/Granite Plinth Base (x=4..27, y=40..45)
    c.rect(4, 40, 27, 45, kur[0])
    # 3/4 Visible upper ledge of dark marble plinth (y=40..41)
    c.hline(5, 26, 40, kur[4])
    c.hline(5, 20, 40, kur[5])
    c.hline(5, 26, 41, kur[6])   # crisp front plinth top edge
    c.hline(21, 26, 41, kur[4])
    # Polished dark marble front face with gilt corner brackets (y=42..44)
    c.rect(5, 42, 26, 44, kur[2])
    c.vline(6, 42, 44, kur[3])
    c.px(10, 42, kur[4])
    c.px(9, 43, kur[4])
    for bx in (5, 6, 25, 26):
        c.px(bx, 42, yel[4] if bx < 10 else yel[3])
        c.px(bx, 44, yel[3] if bx < 10 else ora[2])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w02-bnk-rope-post (3x1 = 48x16, Class A)
# Pair of polished brass stanchion posts linked by a draped crimson velvet
# queue rope.
# ---------------------------------------------------------------------------
def make_bnk_rope_post() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    red = R["red"]
    mapl = R["maple"]
    pnk = R["pink"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadows under the two domed brass stanchion bases
    for scx in (8, 40):
        c.ellipse(scx + 0.5, 13.5, 4.8, 1.8, asp[0])

    # Draw 3/4 Domed Circular Brass Bases & Polished Vertical Posts (cx=7 and cx=39)
    for pcx in (7, 39):
        # 3/4 Elliptical domed disc base (y=11..14)
        c.ellipse(pcx, 12.6, 4.3, 1.9, cha[1])
        c.ellipse(pcx, 12.3, 3.5, 1.3, yel[3])
        c.hline(pcx - 3, pcx, 12, yel[5])
        c.px(pcx - 2, 11, cre[6])
        c.hline(pcx + 1, pcx + 3, 13, ora[2])

        # Vertical polished brass post shaft (x=pcx-1..pcx+1, y=4..11)
        c.vline(pcx - 1, 4, 11, yel[5])
        c.vline(pcx, 4, 11, yel[3])
        c.vline(pcx + 1, 4, 11, ora[2])

        # Rope-ring collar (y=4..5)
        c.hline(pcx - 2, pcx + 2, 4, yel[4])
        c.px(pcx - 2, 4, cre[6])
        c.px(pcx + 2, 4, ora[2])

        # Spherical brass ball finial (y=1..3)
        c.rect(pcx - 1, 1, pcx + 1, 3, yel[4])
        c.px(pcx - 1, 1, cre[6])
        c.px(pcx, 1, yel[5])
        c.px(pcx + 1, 3, ora[2])
        c.px(pcx + 1, 2, ora[3])

    # Brass snap-hook clasps at both ends of velvet rope
    c.rect(9, 5, 10, 6, yel[5])
    c.px(10, 6, ora[2])
    c.rect(36, 5, 37, 6, yel[4])
    c.px(37, 6, ora[2])

    # Draped Crimson Velvet Queue Rope in smooth catenary curve (x=11..35)
    for x in range(11, 36):
        t = (x - 23.0) / 12.5
        yc = int(round(10.3 - 4.6 * (t * t)))
        # Plush sunlit velvet top edge, rich crimson core, dark wine underside
        top_col = pnk[4] if (14 <= x <= 24 and x % 2 == 0) else red[4]
        mid_col = red[3] if (x % 3 != 0) else mapl[3]
        c.px(x, yc - 1, top_col)
        c.px(x, yc, mid_col)
        c.px(x, yc + 1, mapl[0])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w02-bnk-ledger (2x2 = 32x32, Class A)
# High clerk podium supporting a thick leather vault ledger and numbered
# brass keys.
# ---------------------------------------------------------------------------
def make_bnk_ledger() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    red = R["red"]
    mapl = R["maple"]
    sto = R["stone"]
    nav = R["navy"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 29, 29, 30, asp[0])
    c.hline(7, 28, 31, asp[1])

    # Stepped mahogany podium plinth base (x=3..28, y=27..29)
    c.rect(3, 27, 28, 29, dkw[0])
    c.hline(4, 27, 27, wod[4])
    c.hline(4, 27, 28, dkw[2])
    c.px(4, 28, yel[4])
    c.px(27, 28, yel[3])

    # Podium Cabinet Body & Recessed Brass Vault Key Rack (x=4..27, y=15..26)
    c.rect(4, 15, 27, 26, dkw[0])
    c.hline(5, 26, 15, dkw[0])  # under-lectern overhang shadow
    # Carved wooden side pilasters (x=4..6 and x=25..27)
    c.rect(4, 16, 6, 26, wod[3])
    c.vline(5, 16, 26, ced[3])
    c.rect(25, 16, 27, 26, dkw[2])
    c.vline(25, 16, 26, wod[2])

    # Brass-framed Numbered Vault Key Rack (x=7..24, y=16..26)
    c.frame(7, 16, 24, 26, yel[3])
    c.hline(7, 23, 16, yel[4])
    c.vline(24, 16, 26, ora[2])
    c.rect(8, 17, 23, 25, nav[0])  # deep midnight-velvet key cabinet interior

    # 2 Rows x 5 Dangling Numbered Brass Vault Keys
    for ky_top in (17, 21):
        for kx in (9, 12, 15, 18, 21):
            c.px(kx, ky_top, cre[5])          # tiny white/cream numbered key tag
            c.px(kx, ky_top + 1, yel[5])      # gleaming brass key bow
            c.px(kx, ky_top + 2, yel[4])      # key shaft
            c.px(kx + 1, ky_top + 2, ora[3])  # key teeth bit

    # 3/4 Slanted High Clerk Podium Top (x=3..28, y=4..14 -> 11px deep!)
    c.rect(3, 4, 28, 14, dkw[1])
    c.px(3, 4, None)
    c.px(28, 4, None)
    c.hline(4, 27, 4, wod[4])
    c.rect(4, 5, 27, 12, wod[3])
    c.vline(4, 5, 12, ced[3])
    # Brass corner reinforcements & raised front book-stop lip (y=13..14)
    c.hline(3, 28, 13, ced[4])
    c.hline(3, 28, 14, wod[2])
    for bx, by in ((4, 5), (27, 5), (3, 13), (28, 13)):
        c.px(bx, by, yel[4])
    c.hline(14, 17, 13, yel[5])

    # Thick Open Leather-Bound Vault Ledger on Podium (x=5..22, y=4..12)
    c.rect(5, 4, 22, 12, mapl[1])
    c.hline(6, 21, 12, cre[3])   # thick stacked parchment fore-edges
    # Left & Right open cream parchment pages (y=5..11)
    c.rect(6, 5, 13, 11, cre[6])
    c.rect(14, 5, 21, 11, cre[5])
    c.vline(13, 5, 11, kin[2])   # central spine gutter crease
    # Ruled pixel accounting lines & crimson wax seal
    for ly in (6, 8, 10):
        c.hline(7, 11, ly, sto[2])
        c.hline(15, 19, ly, sto[2])
    c.rect(18, 9, 19, 10, red[3])  # red wax audit stamp
    c.px(18, 9, red[4])
    # Trailing crimson silk bookmark ribbon hanging over lectern lip
    c.vline(13, 11, 16, red[4])
    c.px(14, 15, red[2])

    # Faceted Brass Inkwell & White Feather Quill on top-right (x=23..27, y=1..10)
    c.rect(23, 8, 26, 10, ora[2])
    c.rect(23, 8, 25, 9, yel[4])
    c.px(23, 8, cre[6])
    c.px(24, 8, nav[1])          # dark ink opening
    # Curving feather quill rising to (27, 2)
    quill_pts = [
        (25, 7, yel[5]),
        (25, 6, whi[5]), (26, 6, whi[6]),
        (25, 5, whi[6]), (26, 5, whi[5]), (27, 5, cre[5]),
        (26, 4, whi[6]), (27, 4, whi[5]),
        (26, 3, whi[6]), (27, 3, whi[6]),
        (27, 2, cre[5]),
    ]
    for qx, qy, qcol in quill_pts:
        c.px(qx, qy, qcol)

    return c


# ---------------------------------------------------------------------------
# 10. wz-w02-bnk-rail-dc (4x1 = 64x16, Class C, decal=True)
# Walkable horizontal subterranean iron rail tracks laid on stone sleepers.
# Seamless x=0..63 horizontal tiling, flat ground decal (formClass=C).
# ---------------------------------------------------------------------------
def make_bnk_rail_dc() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    pav = R["pavement"]
    sto = R["stone"]
    asp = R["asphalt"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]

    # Crushed subterranean stone ballast bed between sleepers (x=0..63, y=2..13)
    for x in range(64):
        top_y = 2 if ((x * 7) % 5 != 0) else 3
        bot_y = 13 if ((x * 11) % 5 != 0) else 12
        for y in range(top_y, bot_y + 1):
            hval = (x * 13 + y * 29) % 11
            if hval < 4:
                c.px(x, y, asp[2])
            elif hval < 8:
                c.px(x, y, pav[1])
            elif hval < 10:
                c.px(x, y, sto[1])
            else:
                c.px(x, y, pav[2])

    # 8 Hewn Stone Sleepers (crossties) spaced evenly every 8px across 64px
    for i in range(8):
        x0 = 1 + i * 8  # x0..x0+4 (5px wide sleeper, 3px ballast gap -> tiles seamlessly!)
        x1 = x0 + 4
        c.rect(x0, 1, x1, 14, pav[0])
        c.rect(x0, 1, x1 - 1, 13, pav[2])
        # Sunlit top-left chiseled granite bevel
        c.hline(x0, x1 - 1, 1, pav[3])
        c.vline(x0, 1, 13, pav[3])
        # Subtle stone texture & hand-hewn corner chip
        c.px(x0 + 2, 7 + (i % 2), sto[2])
        c.px(x0 + 1, 8 - (i % 2), pav[3])
        if i % 2 == 0:
            c.px(x0, 1, None)
        else:
            c.px(x1, 14, None)

    # Twin Seamless Horizontal Iron Rails spanning full x=0..63 (y=3..5 and y=10..12)
    for ry in (3, 10):
        for x in range(64):
            crown = ibu[5] if ((x + ry) % 9 == 0) else stl[5]
            c.px(x, ry, kur[2])       # rear iron rail web
            c.px(x, ry + 1, crown)    # gleaming worn steel rail head
            c.px(x, ry + 2, kur[1])   # front rail flange shadow

    # Forged Iron Tie-Plates & Rail Spikes anchoring rails to each stone sleeper
    for i in range(8):
        x0 = 1 + i * 8
        for ry in (3, 10):
            # Tie-plate wings flanking rail at ry-1 and ry+3
            c.hline(x0 + 1, x0 + 3, ry - 1, kur[2])
            c.px(x0 + 1, ry - 1, stl[3])
            c.px(x0 + 3, ry - 1, cha[3] if (i + ry) % 3 == 0 else stl[2])
            c.hline(x0 + 1, x0 + 3, ry + 3, kur[1])
            c.px(x0 + 1, ry + 3, stl[3])
            c.px(x0 + 3, ry + 3, kur[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w02-bnk-counter", 4, 2, "Class A", make_bnk_counter),
    ("wz-w02-bnk-scale", 2, 2, "Class A", make_bnk_scale),
    ("wz-w02-bnk-vault-dr", 3, 3, "Class A", make_bnk_vault_dr),
    ("wz-w02-bnk-minecart", 3, 2, "Class A", make_bnk_minecart),
    ("wz-w02-bnk-gold-pile", 3, 2, "Class A", make_bnk_gold_pile),
    ("wz-w02-bnk-treasure", 2, 2, "Class A", make_bnk_treasure),
    ("wz-w02-bnk-pillar", 2, 3, "Class A", make_bnk_pillar),
    ("wz-w02-bnk-rope-post", 3, 1, "Class A", make_bnk_rope_post),
    ("wz-w02-bnk-ledger", 2, 2, "Class A", make_bnk_ledger),
    ("wz-w02-bnk-rail-dc", 4, 1, "Class C", make_bnk_rail_dc),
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
        "W02 Diagon & Hogsmeade Shops - Batch w02_b07 Wizarding Bank, Vault, Scale & Marble Counter (4x QA + 1x | fable-city.json)",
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

        short_id = item_id.replace("wz-w02-", "")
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
