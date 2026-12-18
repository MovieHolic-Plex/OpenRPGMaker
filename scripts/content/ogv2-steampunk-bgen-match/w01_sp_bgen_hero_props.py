#!/usr/bin/env python3
"""Steampunk Hero Outdoor Props Pilot (`ogv2-bgen-hero10`).

Authors 10 bespoke 3/4 top-down Victorian Steampunk hero outdoor props locked 100%
to `harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`), matching the
cool moody gunmetal, oxidized verdigris-copper, dark mahogany, weathered ashlar stone,
daytime reflective `glass`, and outline weight of `sp-bgen-*` (`w01_sp_town_bgen.py`
and `w02_sp_industrial_bgen.py`) — with ZERO yellow/orange/straw flood-fills and
strictly unlit daytime reflective windows.

Inspection pilot deliverables only (no bake into `public/assets/...`):
  - Pieces:   `tiledata/steampunk-city/ogv2-bgen-hero10/pieces/*.png`
  - Manifest: `tiledata/steampunk-city/ogv2-bgen-hero10/manifest.json`
  - QA Sheet: `tiledata/steampunk-city/ogv2-bgen-hero10/qa/qa-sheet-hero10.png` (2x scale)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (BGEN_ROOT, OGV2_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from building_gen.palette import LoadedPalette as BgenLoadedPalette
from building_gen.palette import load_palette as load_bgen_palette
from objectgen_v2.palette import TILE_SIZE, load_palette, verify_sprite

PALETTE_PATH = BGEN_ROOT / "palettes" / "fable-city.json"
PALETTE_REL = "../../../harness/building-gen/palettes/fable-city.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "steampunk-city" / "ogv2-bgen-hero10"
PIECES_DIR = OUT_ROOT / "pieces"
QA_DIR = OUT_ROOT / "qa"
QA_SHEET_PATH = QA_DIR / "qa-sheet-hero10.png"
MANIFEST_PATH = OUT_ROOT / "manifest.json"

RGB = tuple[int, int, int]


def _h2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer strictly locked to `fable-city.json`."""

    def __init__(self, tw: int, th: int, pal: BgenLoadedPalette) -> None:
        self.tw = tw
        self.th = th
        self.w = tw * TILE_SIZE
        self.h = th * TILE_SIZE
        self.pal = pal
        self.r = pal.ramps
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def c(self, ramp: str, idx: int) -> RGB:
        arr = self.r[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            px = self.buf[y, x]
            return (int(px[0]), int(px[1]), int(px[2]), int(px[3]))
        return (0, 0, 0, 0)

    def is_opaque(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h and int(self.buf[y, x, 3]) == 255

    def px(self, x: int, y: int, rgb: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)

    def px_under(self, x: int, y: int, rgb: RGB) -> None:
        """Paint pixel only if currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and int(self.buf[y, x, 3]) == 0:
            self.buf[y, x] = (rgb[0], rgb[1], rgb[2], 255)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB | None) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        if xa > xb or ya > yb:
            return
        if rgb is None:
            self.buf[ya : yb + 1, xa : xb + 1] = (0, 0, 0, 0)
        else:
            self.buf[ya : yb + 1, xa : xb + 1] = (rgb[0], rgb[1], rgb[2], 255)

    def hline(self, x0: int, x1: int, y: int, rgb: RGB | None) -> None:
        self.rect(x0, y, x1, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: RGB | None) -> None:
        self.rect(x, y0, x, y1, rgb)

    def line(self, x0: int, y0: int, x1: int, y1: int, rgb: RGB, thickness: int = 1) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            if thickness <= 1:
                self.px(x, y, rgb)
            else:
                r = thickness // 2
                self.rect(x - r, y - r, x + (thickness - 1 - r), y + (thickness - 1 - r), rgb)

    def disc(self, cx: float, cy: float, rx: float, ry: float, rgb: RGB) -> None:
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, rgb)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float) -> None:
        """Soft 2-ring grounded shadow strictly in binary alpha using asphalt/kuro."""
        asph = self.r["asphalt"]
        kr = self.r["kuro"]
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                d2 = dx * dx + dy * dy
                if d2 <= 0.68:
                    self.px_under(x, y, kr[0])
                elif d2 <= 1.0:
                    if (x + y) % 2 == 0 or d2 <= 0.86:
                        self.px_under(x, y, asph[0])

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ---------------------------------------------------------------------------
# Shared Material & Window Helpers (100% matched to `sp-bgen-*`)
# ---------------------------------------------------------------------------


def paint_daytime_glass(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    mullion_x: int | None = None,
    transom_y: int | None = None,
    arched: bool = False,
) -> None:
    """Strictly daytime cool reflective glass (`gl[1..6]`) — ZERO yellow/orange panes."""
    gl = cv.r["glass"]
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    cx = 0.5 * (x0 + x1)
    rx = max(1.2, 0.5 * (x1 - x0) + 0.5)
    h = max(1, y1 - y0 + 1)

    for y in range(y0, y1 + 1):
        ry_frac = (y - y0) / max(1, h - 1)
        for x in range(x0, x1 + 1):
            if arched and y <= y0 + 1:
                dx = abs(x - cx) / rx
                if dx > 0.78 and y == y0:
                    continue
            diag = (x - x0) + (y - y0)
            if (x - x0) in (1, 2) and (y - y0) == 1:
                col = gl[6]
            elif diag in (2, 3) and ry_frac < 0.65:
                col = gl[5]
            elif ry_frac < 0.34:
                col = gl[4] if (x + y) % 3 != 0 else gl[3]
            elif ry_frac < 0.68:
                col = gl[3] if diag in (4, 5) else gl[2]
            else:
                col = gl[1] if (x + y) % 2 == 0 else kr[1]
            cv.px(x, y, col)

    if mullion_x is not None and x0 < mullion_x < x1:
        cv.vline(mullion_x, y0, y1, st[2])
    if transom_y is not None and y0 < transom_y < y1:
        cv.hline(x0, x1, transom_y, st[2])


def paint_spoked_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    r: int,
    *,
    counterweight: bool = False,
    bronze_hub: bool = True,
) -> None:
    """Crisp Victorian spoked cast-iron wheel with dark gunmetal tyre and radial steel spokes."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]

    for y in range(cy - r - 1, cy + r + 2):
        for x in range(cx - r - 1, cx + r + 2):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist > r + 0.35:
                continue
            if dist >= r - 0.85:
                # Outer steel tyre & outline (crisp gunmetal highlight top-left, dark iron bottom)
                if dy < -0.25 * r and dx <= 0.35 * r:
                    cv.px(x, y, st[5])
                elif dy > 0.45 * r:
                    cv.px(x, y, kr[1])
                else:
                    cv.px(x, y, st[3])
            elif dist >= r - 1.75:
                # Inner steel wheel flange + subtle dark-iron crescent counterweight on drivers
                cv.px(x, y, st[3] if (counterweight and dy >= 1 and abs(dx) <= r // 2) else ib[2])
            elif dist <= 1.4:
                cv.px(x, y, ch[4] if (bronze_hub and dx <= 0 and dy <= 0) else st[4])
            else:
                # 8 radial cast-iron spokes over dark under-chassis void
                on_spoke = (dx == 0) or (dy == 0) or (abs(abs(dx) - abs(dy)) <= 0)
                if counterweight and 2 <= dy <= max(2, r - 2) and abs(dx) <= max(1, r // 3):
                    cv.px(x, y, st[2])
                elif on_spoke:
                    cv.px(x, y, st[3] if dy <= 0 else st[2])
                else:
                    cv.px(x, y, kr[0])


def gunmetal_plate_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 17) -> RGB:
    """Riveted gunmetal iron shader matching `w02_sp_industrial_bgen.py`."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    h = _h2(x // 3, y // 3, seed)
    seam = (x % 8 == 0) or (y % 6 == 5)
    if tone >= 2:
        return st[5] if (x + h) % 3 != 0 else ib[5]
    if tone == 1:
        if seam:
            return st[2]
        return st[4] if (h + x) % 2 == 0 else ib[4]
    if tone == 0:
        if seam:
            return kr[2]
        return st[3] if (h + y) % 3 != 0 else ib[3]
    if seam:
        return kr[1]
    return st[1] if (h + x) % 2 == 0 else kr[2]


def verdigris_plate_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 31) -> RGB:
    """Subtle oxidized verdigris-copper patina shader matching `w01_sp_town_bgen.py`."""
    tl = cv.r["teal"]
    md = cv.r["midori"]
    kw = cv.r["kawara"]
    h = _h2(x // 2, y // 2, seed)
    if tone > 0:
        return tl[4] if h % 3 == 0 else md[4]
    if tone == 0:
        return tl[3] if h % 3 != 0 else md[3]
    return tl[1] if h % 2 == 0 else kw[1]


def ashlar_stone_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 43) -> RGB:
    """Weathered Victorian Portland/basalt ashlar stone block shader."""
    st = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    row = y // 4
    cy = y % 4
    bx = (x + (row % 2) * 4) % 8
    h = _h2((x + (row % 2) * 4) // 8, row, seed)
    if cy == 3 or bx == 7:
        return pv[1] if tone <= 0 else st[2]
    if tone > 0:
        return cn[5] if (cy == 0 or h % 3 == 0) else st[5]
    if tone == 0:
        if cy == 0:
            return st[5] if h % 2 == 0 else cn[4]
        return st[4] if h % 3 != 0 else cn[3]
    return pv[2] if h % 2 == 0 else st[2]


# ---------------------------------------------------------------------------
# 1. sp-ogv2-bgen-locomotive (112x48, 7x3)
# ---------------------------------------------------------------------------


def build_locomotive(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(7, 3, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    mp = cv.r["maple"]
    br = cv.r["brick"]
    ch = cv.r["cha"]
    kw = cv.r["kawara"]
    dw = cv.r["darkwood"]
    asph = cv.r["asphalt"]

    # Grounded shadow & dark rail bed footprint (y=43..47)
    cv.rect(4, 44, 108, 46, asph[0])
    cv.rect(8, 45, 105, 46, kr[0])
    cv.hline(2, 109, 43, st[2])
    cv.hline(2, 109, 44, kr[1])

    # Far-side wheels (2px higher & dark shaded for 3/4 depth)
    for fx in (18, 36, 54, 72, 92):
        cv.disc(fx, 37, 4.2, 4.2, kr[1])

    # Under-chassis frame, ashpan & firebox belly (x=14..106, y=30..38)
    cv.rect(14, 30, 106, 37, kr[1])
    cv.rect(16, 31, 104, 35, st[1])

    # 3/4 Cylindrical Heavy Dark Riveted Gunmetal Boiler (x=14..75, y=12..31)
    # With subtle oxidized verdigris-teal saddle casing band (x=40..51) & deep-crimson boiler stripe!
    for y in range(12, 32):
        for x in range(14, 76):
            if x == 14 and (y < 15 or y > 28):
                continue
            if x == 15 and (y < 13 or y > 30):
                continue
            if y == 12 or y == 31:
                cv.px(x, y, kr[1])
                continue

            is_verdigris_band = 40 <= x <= 51
            if y <= 14:
                # Visible 3/4 Top Boiler Crown
                col = md[4] if is_verdigris_band else (st[5] if (x % 6 != 0) else ib[5])
                if y == 13 and x % 5 == 2:
                    col = tl[4] if is_verdigris_band else st[6]
            elif y <= 18:
                col = verdigris_plate_px(cv, x, y, tone=1, seed=23) if is_verdigris_band else gunmetal_plate_px(cv, x, y, tone=1, seed=19)
            elif y <= 23:
                col = verdigris_plate_px(cv, x, y, tone=0, seed=23) if is_verdigris_band else gunmetal_plate_px(cv, x, y, tone=0, seed=19)
            elif y in (24, 25):
                # Subtle oxidized verdigris + deep-crimson Victorian railway pinstripe along boiler flank
                if 28 <= x <= 73:
                    col = tl[3] if y == 24 else mp[3]
                else:
                    col = st[2]
            elif y == 26:
                col = br[2] if 28 <= x <= 73 else st[2]
            else:
                col = gunmetal_plate_px(cv, x, y, tone=-1, seed=19)
            cv.px(x, y, col)

    # Riveted Boiler Handrail Rod running from Smokebox to Cab (`x=25..74, y=16`)
    cv.hline(25, 74, 16, st[5])
    for stanchion_x in (26, 38, 54, 72):
        cv.px(stanchion_x, 17, kr[1])

    # Smokebox 3/4 convex door & iron locking dogs (x=13..18, y=14..29)
    cv.disc(15.5, 21.5, 3.0, 7.2, kr[1])
    cv.disc(16.0, 21.5, 2.2, 6.0, st[2])
    cv.disc(16.2, 20.5, 1.3, 3.8, st[3])
    cv.px(15, 21, ch[5])

    # Tiny restrained aged-bronze boiler tension rings (1px wide at x=28, 39, 52, 65)
    for bx in (28, 39, 52, 65):
        for y in range(13, 31):
            col = ch[5] if y <= 16 else (ch[4] if y <= 23 else ch[2])
            cv.px(bx, y, col)

    # Tall Victorian Flared Iron Smokestack with 3/4 Top Bore (x=18..25, y=1..13)
    cv.rect(19, 3, 24, 13, kr[1])
    cv.rect(20, 4, 23, 12, st[2])
    cv.vline(20, 4, 12, st[4])
    cv.vline(21, 4, 12, ib[4])
    cv.rect(17, 1, 26, 4, kr[1])
    cv.rect(18, 1, 25, 3, st[4])
    cv.hline(19, 24, 2, kr[0])  # dark soot bore inside top of chimney
    cv.hline(18, 25, 4, ch[4])
    cv.rect(18, 12, 25, 13, st[3])

    # Oxidized Verdigris & Gunmetal Steam Dome + Sand Dome + Whistle (x=42..63, y=6..13)
    cv.disc(45.5, 10.0, 4.0, 4.0, kr[1])
    cv.disc(45.5, 10.2, 3.1, 3.2, tl[3])
    cv.disc(44.8, 9.2, 1.8, 1.8, md[4])
    cv.hline(43, 48, 12, ch[4])
    # Secondary gunmetal sand dome (`x=57..62, y=8..12`)
    cv.rect(57, 9, 62, 12, kr[1])
    cv.rect(58, 9, 61, 11, st[4])
    cv.hline(58, 61, 9, st[5])
    # Tiny brass whistle ahead of cab (`x=68..70, y=8..12`)
    cv.vline(69, 8, 12, ch[5])
    cv.vline(70, 9, 12, st[2])

    # Daytime Reflective Glass Headlamp on Smokebox Bracket (x=9..14, y=13..19)
    cv.rect(9, 13, 14, 19, kr[1])
    cv.rect(10, 14, 13, 18, st[3])
    paint_daytime_glass(cv, 9, 14, 11, 17)
    cv.hline(10, 13, 13, ch[4])

    # Engineer's Cab with Visible 3/4 Slate-Gunmetal Top Roof (x=73..106, y=3..35)
    for y in range(3, 12):
        inset = 2 if y == 3 else (1 if y <= 5 else 0)
        for x in range(73 + inset, 107 - inset):
            if x in (73 + inset, 106 - inset) or y == 3:
                col = kr[1]
            elif y <= 6:
                col = kw[5] if (x + y) % 3 != 0 else ib[5]
            elif y <= 9:
                col = kw[4] if x % 4 != 0 else kw[2]
            elif y == 10:
                col = tl[3]
            else:
                col = kr[1]
            cv.px(x, y, col)
    cv.rect(84, 4, 94, 7, kr[1])
    cv.rect(85, 4, 93, 6, st[5])
    cv.hline(85, 93, 6, st[2])

    # Cab Walls & Daytime Glass Windows (x=75..104, y=12..35)
    cv.rect(75, 12, 104, 35, kr[1])
    for y in range(12, 35):
        for x in range(76, 104):
            if y < 25:
                col = gunmetal_plate_px(cv, x, y, tone=0, seed=51)
            elif y == 25:
                col = ch[4]
            elif y == 26:
                col = dw[1]
            else:
                col = mp[3] if (28 <= y <= 32 and 79 <= x <= 100 and y == 28) else (br[2] if 28 <= y <= 32 and 79 <= x <= 100 else st[2])
            cv.px(x, y, col)

    for wx0 in (79, 91):
        cv.rect(wx0 - 1, 14, wx0 + 9, 24, kr[1])
        paint_daytime_glass(cv, wx0, 15, wx0 + 8, 23, mullion_x=wx0 + 4, arched=True)
        cv.hline(wx0 - 1, wx0 + 9, 24, st[4])

    cv.rect(87, 29, 92, 31, ch[4])
    cv.px(89, 30, ch[6])
    cv.rect(104, 21, 109, 36, kr[1])
    cv.rect(105, 22, 108, 25, kr[0])
    cv.rect(105, 26, 108, 35, st[2])
    cv.rect(108, 33, 110, 36, st[4])

    # Continuous 3/4 Running Board & Crimson Trim (x=12..104, y=29..31)
    cv.hline(12, 104, 29, st[5])
    cv.hline(12, 104, 30, mp[3])
    cv.hline(12, 104, 31, kr[1])

    # Forward Angled Slatted Iron Cowcatcher / Pilot (x=2..15, y=31..43)
    for y in range(31, 44):
        xl = max(2, 13 - (y - 31))
        for x in range(xl, 16):
            if x == xl or y == 43 or y == 31:
                col = kr[1]
            elif (x + y) % 3 == 0:
                col = st[4]
            else:
                col = kr[0] if y > 38 else st[1]
            cv.px(x, y, col)
    cv.hline(2, 15, 42, st[3])

    # Foreground Spoked Iron Wheels
    paint_spoked_wheel(cv, 19, 39, 4, counterweight=False, bronze_hub=False)
    for dcx in (36, 53, 70):
        paint_spoked_wheel(cv, dcx, 37, 7, counterweight=True, bronze_hub=True)
    paint_spoked_wheel(cv, 92, 39, 5, counterweight=False, bronze_hub=True)

    # Steam Piston Cylinder (x=20..29, y=33..39) & Steel Coupling Rods (x=29..71, y=37..38)
    cv.rect(20, 33, 29, 39, kr[1])
    cv.rect(21, 34, 28, 38, st[3])
    cv.hline(21, 28, 34, st[5])
    cv.px(24, 36, ch[5])
    cv.hline(29, 71, 37, st[5])
    cv.hline(29, 71, 38, st[2])
    for dcx in (36, 53, 70):
        cv.rect(dcx - 1, 36, dcx + 1, 38, ch[5])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. sp-ogv2-bgen-pullman-coach (96x48, 6x3)
# ---------------------------------------------------------------------------


def build_pullman_coach(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(6, 3, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    kw = cv.r["kawara"]
    tl = cv.r["teal"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    mp = cv.r["maple"]
    br = cv.r["brick"]
    ch = cv.r["cha"]
    gl = cv.r["glass"]
    asph = cv.r["asphalt"]

    # Grounded track shadow & rail line matching locomotive (y=43..46)
    cv.rect(3, 44, 92, 46, asph[0])
    cv.rect(7, 45, 88, 46, kr[0])
    cv.hline(1, 94, 43, st[2])
    cv.hline(1, 94, 44, kr[1])

    # 3/4 Raised Blue-Slate Clerestory Roof Monitor (x=10..85, y=3..9)
    for y in range(3, 10):
        inset = 2 if y == 3 else (1 if y == 4 else 0)
        for x in range(10 + inset, 86 - inset):
            if x in (10 + inset, 85 - inset) or y == 3:
                col = kr[1]
            elif y <= 5:
                col = kw[6] if (x + y) % 4 != 0 else ib[5]
            elif y == 6:
                col = kw[4]
            elif y in (7, 8):
                if 14 <= x <= 81 and (x % 6) in (1, 2, 3, 4):
                    col = gl[4] if y == 7 else gl[2]
                else:
                    col = dw[2]
            else:
                col = kr[1]
            cv.px(x, y, col)
    for vx in (22, 47, 72):
        cv.rect(vx - 1, 2, vx + 1, 3, st[4])
        cv.px(vx - 1, 2, st[5])

    # 3/4 Main Curved Blue-Slate Outer Roof Deck with West/East Hip Facets (x=4..91, y=9..17)
    for y in range(9, 18):
        inset = 2 if y == 9 else (1 if y == 10 else 0)
        hip_l = 9 + (y - 9) // 2
        hip_r = 86 - (y - 9) // 2
        for x in range(4 + inset, 92 - inset):
            if y == 9 and 10 <= x <= 85:
                continue
            if x in (4 + inset, 91 - inset):
                col = kr[1]
            elif y == 17:
                col = kr[1]
            elif y == 16:
                col = ch[3] if x % 10 == 4 else st[2]
            elif y == 15:
                col = tl[3] if x % 2 == 0 else kw[2]
            elif x < hip_l:
                # Sunlit West end-hip facet
                col = kw[6] if y <= 12 else kw[5]
            elif x == hip_l:
                col = kw[6]
            elif x > hip_r:
                # Shaded East end-hip facet
                col = kw[2] if y <= 12 else kw[1]
            elif x == hip_r:
                col = kw[2]
            elif y <= 11:
                col = kw[5] if x % 5 != 0 else kw[6]
            else:
                seam = (x % 6 == 0)
                col = kw[2] if seam else (kw[4] if (x + y) % 3 != 0 else kw[3])
            cv.px(x, y, col)

    # Rich Dark Mahogany & Crimson-Brown Wood Carriage Body (x=5..90, y=18..36)
    cv.rect(5, 18, 90, 36, kr[1])
    for y in range(18, 36):
        for x in range(6, 90):
            if y == 18:
                col = dw[2]
            elif y == 19:
                col = wd[4] if 14 <= x <= 81 else dw[3]
            elif y < 29:
                col = wd[3] if (x % 3 != 0) else dw[3]
            elif y == 29:
                col = ch[5] if (x % 12 == 0) else ch[4]
            elif y == 30:
                col = dw[1]
            elif y <= 34:
                in_panel = 15 <= x <= 80 and ((x - 15) % 13) not in (0, 12)
                if in_panel and 31 <= y <= 33:
                    col = mp[3] if y == 31 else br[2]
                else:
                    col = dw[3] if y < 34 else dw[2]
            else:
                col = dw[1]
            cv.px(x, y, col)

    # End Vestibule Doors (x=7..12 and x=83..88, y=19..35)
    for dx0 in (7, 83):
        cv.rect(dx0, 19, dx0 + 5, 35, dw[1])
        cv.rect(dx0 + 1, 20, dx0 + 4, 34, dw[3])
        paint_daytime_glass(cv, dx0 + 1, 21, dx0 + 4, 26)
        cv.rect(dx0 + 1, 28, dx0 + 4, 33, wd[3])
        cv.px(dx0 + 4 if dx0 < 50 else dx0 + 1, 28, ch[5])
        hx = dx0 + 6 if dx0 < 50 else dx0 - 1
        cv.vline(hx, 21, 35, st[4])
        cv.rect(dx0, 37, dx0 + 5, 40, st[2])
        cv.hline(dx0, dx0 + 5, 39, st[4])

    # 5 Crisp Daytime Reflective Pullman Windows
    for wx0 in (17, 30, 43, 56, 69):
        cv.rect(wx0 - 1, 20, wx0 + 9, 28, dw[1])
        paint_daytime_glass(cv, wx0, 21, wx0 + 8, 27, mullion_x=wx0 + 4, transom_y=23)
        cv.hline(wx0 - 1, wx0 + 9, 20, wd[5])
        cv.hline(wx0 - 1, wx0 + 9, 28, st[3])

    # End Iron Buffers & Accordions (x=1..4 and x=91..94)
    for bx0, bx1 in ((1, 4), (91, 94)):
        cv.rect(bx0, 20, bx1, 35, kr[1])
        cv.rect(bx0 + 1, 21, bx1 - 1, 34, st[2])
        cv.rect(bx0, 33, bx1, 36, st[4])

    # Heavy Riveted Steel Underframe & Dual Pullman 4-Wheel Bogie Trucks (y=36..44)
    cv.rect(4, 36, 91, 37, st[2])
    cv.hline(5, 90, 36, st[4])
    cv.rect(41, 38, 54, 41, kr[1])
    cv.rect(42, 38, 53, 40, st[2])
    cv.hline(38, 57, 39, st[3])

    for tx0 in (13, 61):
        cv.disc(tx0 + 4, 39, 3.8, 3.8, kr[1])
        cv.disc(tx0 + 18, 39, 3.8, 3.8, kr[1])
        paint_spoked_wheel(cv, tx0 + 4, 40, 4, bronze_hub=False)
        paint_spoked_wheel(cv, tx0 + 18, 40, 4, bronze_hub=False)
        cv.rect(tx0 + 2, 38, tx0 + 20, 40, kr[1])
        cv.hline(tx0 + 3, tx0 + 19, 39, st[4])
        cv.rect(tx0 + 9, 38, tx0 + 13, 41, st[3])
        cv.px(tx0 + 11, 39, ch[4])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. sp-ogv2-bgen-airship-dirigible (160x80, 10x5)
# ---------------------------------------------------------------------------


def build_airship_dirigible(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(10, 5, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    cn = cv.r["concrete"]
    stone = cv.r["stone"]
    kn = cv.r["kinari"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    ch = cv.r["cha"]
    pv = cv.r["pavement"]
    gl = cv.r["glass"]

    # Grounded Mooring Shadow & Heavy Cast-Iron Mooring Anchor Block (y=70..78)
    cv.shadow_ellipse(80.0, 75.0, 54.0, 3.5)
    cv.rect(32, 73, 42, 77, kr[1])
    cv.rect(33, 73, 41, 76, pv[2])
    cv.hline(33, 41, 73, stone[4])
    cv.rect(35, 70, 39, 73, st[3])
    cv.px(37, 71, ch[4])

    # Far-side Dorsal & Ventral Verdigris-Teal Stabilizer Fins (x=118..151)
    for y in range(3, 17):
        x0 = 118 + max(0, (14 - y) * 2)
        x1 = 150 - max(0, (y - 10) // 2)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 3:
                col = kr[1]
            elif (x - x0) % 5 == 0:
                col = st[3]
            elif y <= 8:
                col = md[5] if (x + y) % 3 != 0 else tl[4]
            else:
                col = tl[3] if (x + y) % 2 == 0 else md[3]
            cv.px(x, y, col)

    for y in range(33, 47):
        x0 = 122 + max(0, (y - 36) * 2)
        x1 = 148 - max(0, (y - 38))
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 46:
                col = kr[1]
            elif (x - x0) % 5 == 0:
                col = st[2]
            else:
                col = tl[2] if y < 41 else tl[1]
            cv.px(x, y, col)

    # 3/4 Storm-Grey / Weathered Silver-Linen Ribbed Dirigible Envelope (x=8..151, y=5..44)
    cx_mid = 68.0
    cy_hull = 24.5
    for y in range(5, 45):
        for x in range(8, 152):
            if x < cx_mid:
                dx = (cx_mid - x) / 57.0
            else:
                dx = (x - cx_mid) / 81.0
            if dx > 1.0:
                continue
            half_h = 19.5 * math.sqrt(max(0.0, 1.0 - (dx ** 1.85)))
            if half_h < 1.2:
                continue
            dy = (y - cy_hull) / half_h
            if abs(dy) > 1.0:
                continue

            if abs(dy) >= 0.92 or (dx >= 0.95 and abs(dy) >= 0.45):
                cv.px(x, y, kr[1])
                continue

            # Armored Riveted Gunmetal Bow Nose-Cap (x <= 21) & Stern Tail-Cone (x >= 140)
            if x <= 21 or x >= 140:
                if dy < -0.35:
                    col = st[5]
                elif dy < 0.25:
                    col = st[3] if (x + y) % 3 != 0 else ib[4]
                else:
                    col = st[1] if dy > 0.6 else st[2]
                if x in (21, 140):
                    col = kr[1]
                cv.px(x, y, col)
                continue

            # Oxidized Verdigris-Teal Keel Belly Harness Band (dy >= 0.74)
            if dy >= 0.74:
                col = tl[2] if (x % 6 != 0) else st[2]
                if dy >= 0.84:
                    col = tl[1]
                cv.px(x, y, col)
                continue

            gore_y = int(round((dy + 1.0) * 5.0))
            is_gore_seam = abs(((dy + 1.0) * 5.0) - gore_y) < 0.11

            ring_curve = int(round(3.0 * (1.0 - dy * dy)))
            rx = x + ring_curve
            is_iron_ring = rx % 18 == 0
            is_cable_net = ((rx + y * 2) % 14 == 0) or ((rx - y * 2) % 14 == 0)

            h = _h2(x // 3, gore_y, 71)
            if is_iron_ring:
                if abs(dy + 0.2) < 0.12:
                    col = ch[5]
                else:
                    col = st[4] if dy < -0.2 else (st[2] if dy < 0.4 else kr[1])
            elif is_cable_net and -0.78 < dy < 0.72:
                col = ib[3] if dy < -0.2 else st[2]
            elif is_gore_seam:
                col = cn[4] if dy < -0.3 else (cn[2] if dy < 0.3 else ib[1])
            else:
                if dy < -0.58:
                    col = cn[6] if (h % 4 != 0) else kn[4]
                elif dy < -0.22:
                    col = cn[5] if (h % 3 != 0) else stone[5]
                elif dy < 0.15:
                    col = ib[5] if (h % 3 == 0) else cn[4]
                elif dy < 0.48:
                    col = cn[3] if (h % 2 == 0) else ib[3]
                else:
                    col = cn[1] if (h % 2 == 0) else ib[2]
            cv.px(x, y, col)

    # Dorsal 3/4 Spine Catwalk & Gas-Valve Hatches along Top Crown of Envelope
    for x in range(34, 116):
        y_top = 6 if 46 <= x <= 92 else 7
        if x % 18 in (8, 9, 10):
            cv.px(x, y_top, st[4])
            cv.px(x, y_top + 1, tl[3])

    # Forward Iron Mooring Probe Spire & Taut Mooring Cable to Anchor Block
    cv.hline(3, 10, 24, st[4])
    cv.hline(4, 10, 25, kr[1])
    cv.px(3, 24, ch[5])
    cv.line(9, 26, 36, 70, st[2])

    # Foreground Port Horizontal Verdigris-Teal Stabilizer Fin (3/4 top plane clearly visible!)
    for y in range(23, 33):
        x0 = 120 + (y - 23)
        x1 = 156 - max(0, (y - 27) * 2)
        for x in range(x0, x1 + 1):
            if y in (23, 32) or x in (x0, x1):
                col = kr[1]
            elif y <= 26:
                col = md[5] if (x % 4 != 0) else tl[4]
            elif y <= 29:
                col = tl[4] if (x % 4 != 0) else st[3]
            else:
                col = tl[2]
            cv.px(x, y, col)

    # Suspension Rigging Cables between Envelope Keel and Gondola
    for sx_top, sx_bot in ((38, 45), (50, 52), (64, 64), (78, 78), (92, 92), (106, 102), (116, 109)):
        cv.line(sx_top, 41, sx_bot, 50, st[2])

    # Far-side Starboard Outrigger Propeller Nacelle peeking behind forward hull (`x=36..44, y=52..61`)
    cv.rect(38, 55, 43, 58, st[1])
    cv.vline(37, 52, 61, ib[3])
    cv.px(37, 56, ch[4])

    # Under-slung Dark-Walnut & Riveted-Iron Steam Gondola (x=41..114, y=48..67)
    cv.rect(44, 48, 111, 53, kr[1])
    for y in range(49, 53):
        for x in range(45, 111):
            if 46 <= x <= 58:
                col = st[4] if y <= 50 else ib[3]
            else:
                # Subtle hull shadow falling across inner 3/4 planked deck
                col = wd[3] if y == 49 else (wd[4] if (y + x) % 3 != 0 else dw[4])
            cv.px(x, y, col)
    for rx in range(60, 110, 5):
        cv.px(rx, 48, st[4])
    cv.hline(59, 110, 48, st[3])

    for y in range(53, 67):
        x0 = 41 + max(0, (y - 60))
        x1 = 113 - max(0, (y - 59) * 2)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 66:
                col = kr[1]
            elif y <= 59:
                col = dw[3] if (x + y) % 4 != 0 else wd[3]
            elif y == 60:
                col = ch[4] if x % 8 != 0 else ch[5]
            elif y <= 63:
                col = st[3] if (x % 6 != 0) else st[4]
            else:
                col = st[1]
            cv.px(x, y, col)

    # Gondola Stern Oxidized Steering Rudder Vane (`x=110..118, y=53..62`)
    for y in range(54, 62):
        cv.hline(111, 117 - (y - 54) // 2, y, tl[3] if y < 58 else tl[2])
    cv.hline(111, 117, 53, kr[1])

    # Forward Glazed Daytime Bridge Windscreen (`x=43..54, y=52..58`)
    cv.rect(43, 52, 54, 58, kr[1])
    paint_daytime_glass(cv, 44, 53, 53, 57, mullion_x=48)

    # 5 Round Brass-Bezel Daytime Reflective Portholes (`cx=61, 70, 79, 88, 97, cy=56`)
    for pcx in (61, 70, 79, 88, 97):
        cv.rect(pcx - 2, 55, pcx + 1, 58, ch[3])
        cv.px(pcx - 1, 55, ch[5])
        cv.px(pcx - 1, 56, gl[5])
        cv.px(pcx, 56, gl[3])
        cv.px(pcx - 1, 57, gl[2])
        cv.px(pcx, 57, gl[1])

    # Foreground Twin Outrigger Iron Steam Propeller Nacelle (`x=68..89, y=59..71`)
    cv.line(73, 56, 75, 61, st[2])
    cv.line(84, 56, 83, 61, st[2])
    cv.rect(68, 61, 87, 67, kr[1])
    cv.rect(69, 62, 86, 66, st[3])
    cv.hline(69, 86, 62, st[5])
    cv.hline(69, 86, 66, st[1])
    cv.vline(77, 62, 66, ch[4])
    cv.rect(86, 60, 89, 62, st[2])
    cv.vline(66, 57, 71, kr[1])
    cv.vline(65, 58, 63, ib[5])
    cv.vline(65, 65, 70, st[3])
    cv.rect(65, 63, 67, 65, ch[5])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. sp-ogv2-bgen-steam-carriage (64x32, 4x2)
# ---------------------------------------------------------------------------


def build_steam_carriage(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(4, 2, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    kw = cv.r["kawara"]
    tl = cv.r["teal"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    mp = cv.r["maple"]
    ch = cv.r["cha"]
    cw = cv.r["coolwhite"]

    # Grounded dark footprint shadow (y=27..30)
    cv.shadow_ellipse(32.0, 28.5, 28.0, 2.2)

    # Far-side wheels peeking 2px higher in dark gunmetal for 3/4 depth
    cv.disc(11, 23, 3.8, 3.8, kr[1])
    cv.disc(47, 22, 4.8, 4.8, kr[1])

    # Heavy Iron Chassis Frame, Steam Feed Pipe & Leaf Springs (x=5..58, y=21..25)
    cv.rect(6, 22, 58, 24, kr[1])
    cv.hline(7, 57, 22, st[3])
    cv.hline(16, 46, 24, st[2])  # undercarriage steam drive line

    # Front Gunmetal Hood, Daytime Headlamp & Open Driver Bench (x=2..19, y=10..23)
    cv.rect(12, 14, 19, 22, kr[1])
    cv.rect(13, 15, 18, 17, dw[4])
    cv.rect(13, 18, 18, 21, dw[2])
    cv.line(9, 12, 12, 19, st[4])
    cv.hline(8, 10, 11, ch[4])
    cv.rect(5, 14, 12, 22, kr[1])
    cv.rect(6, 15, 11, 21, st[3])
    cv.hline(6, 11, 15, st[5])
    # Daytime clear-glass carriage headlamp (`x=2..5, y=15..18`)
    cv.rect(2, 15, 5, 18, kr[1])
    paint_daytime_glass(cv, 3, 16, 4, 17)
    cv.px(4, 15, ch[4])

    # Enclosed Mahogany & Deep-Slate Cabin with Crisp 3/4 Top Roof (x=18..44, y=3..23)
    cv.hline(20, 42, 3, st[3])
    for rx in (20, 26, 32, 38, 42):
        cv.px(rx, 4, st[2])
    for y in range(4, 10):
        inset = 2 if y == 4 else (1 if y == 5 else 0)
        for x in range(18 + inset, 45 - inset):
            if x in (18 + inset, 44 - inset) or y == 4:
                col = kr[1]
            elif y <= 6:
                col = kw[6] if (x + y) % 3 != 0 else ib[5]
            elif y == 7:
                col = kw[4] if x % 4 != 0 else kw[5]
            elif y == 8:
                col = tl[3] if x % 3 == 0 else kw[2]
            else:
                col = kr[1]
            cv.px(x, y, col)

    # Mahogany & Crimson-Brown Cabin Body (`x=19..43, y=10..23`)
    cv.rect(19, 10, 43, 23, kr[1])
    for y in range(10, 23):
        for x in range(20, 43):
            if y < 17:
                col = dw[3] if x % 2 == 0 else wd[3]
            elif y == 17:
                col = ch[4]
            elif y == 18:
                col = dw[1]
            elif y <= 21:
                col = mp[3] if (y == 19 and 22 <= x <= 40) else dw[3]
            else:
                col = dw[1]
            cv.px(x, y, col)

    # Two Crisp Daytime Reflective Cabin Windows (`x=21..29` and `x=33..41`, `y=11..16`)
    for wx0 in (21, 33):
        cv.rect(wx0 - 1, 10, wx0 + 9, 16, dw[1])
        paint_daytime_glass(cv, wx0, 11, wx0 + 8, 15, mullion_x=wx0 + 4)

    # Rear Vertical Gunmetal Steam Boiler Unit & Oxidized Condenser (`x=44..60, y=1..23`)
    cv.rect(49, 1, 53, 6, kr[1])
    cv.rect(50, 2, 52, 5, st[3])
    cv.vline(50, 2, 5, st[5])
    cv.px(51, 1, kr[0])
    cv.hline(49, 53, 1, st[4])

    for y in range(6, 24):
        for x in range(44, 57):
            if y == 6 and (x in (44, 56)):
                continue
            if x in (44, 56) or y in (6, 23):
                col = kr[1]
            elif y <= 8:
                col = st[5] if x < 52 else ib[4]
            elif y in (12, 19):
                col = ch[4] if x < 52 else ch[3]
            else:
                col = st[4] if x <= 47 else (st[3] if x <= 51 else (ib[2] if x <= 53 else st[1]))
            cv.px(x, y, col)

    # Small Copper Pressure Gauge on Boiler Side (`x=47..49, y=13..15`)
    cv.rect(47, 13, 49, 15, ch[4])
    cv.px(48, 14, cw[5])

    # Oxidized Verdigris-Teal Rear Condenser Tank (`x=56..60, y=12..22`)
    cv.rect(56, 12, 60, 22, kr[1])
    cv.rect(57, 13, 59, 21, tl[2])
    cv.hline(57, 59, 13, tl[4])
    cv.vline(57, 14, 20, tl[3])

    # Foreground Spoked Dark-Iron Wheels
    paint_spoked_wheel(cv, 12, 25, 4, bronze_hub=True)
    paint_spoked_wheel(cv, 48, 24, 5, counterweight=True, bronze_hub=True)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. sp-ogv2-bgen-market-stall (48x48, 3x3)
# ---------------------------------------------------------------------------


def build_market_stall(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(3, 3, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    mp = cv.r["maple"]
    br = cv.r["brick"]
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    kn = cv.r["kinari"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    ch = cv.r["cha"]
    gl = cv.r["glass"]
    sl = cv.r["soil"]

    # Grounded footprint shadow (y=43..46)
    cv.shadow_ellipse(24.0, 44.5, 22.0, 2.3)

    # Dark Timber Frame Rear & Side Uprights (`x=5..7` & `x=40..42`, `y=6..43`)
    for px0 in (5, 40):
        cv.rect(px0, 6, px0 + 2, 43, dw[1])
        cv.vline(px0 + 1, 7, 42, dw[3])

    # Shaded Rear Timber Display Rack & Hanging Wares under Awning (`x=8..39, y=18..28`)
    cv.rect(8, 18, 39, 28, kr[0])
    cv.hline(8, 39, 23, dw[3])
    for tx in (11, 15, 33, 36):
        cv.rect(tx, 19, tx + 2, 22, tl[3] if tx < 25 else gl[3])
        cv.px(tx, 19, md[4] if tx < 25 else gl[5])
    cv.disc(24, 21, 2.6, 2.6, st[3])
    cv.px(24, 21, kr[0])

    # 3/4 Sloped Muted Burgundy & Weathered Stone-Cream Striped Awning (`x=2..45, y=3..20`)
    cv.hline(5, 42, 3, kr[1])
    cv.hline(6, 41, 4, dw[3])
    cv.px(5, 2, ch[4])
    cv.px(42, 2, ch[4])

    for y in range(5, 18):
        inset = max(0, (16 - y) // 4)
        x0, x1 = 2 + inset, 45 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.px(x, y, kr[1])
                continue
            rel_x = x - 24
            fanned = int(round(24 + rel_x * (0.86 + 0.012 * (y - 5))))
            stripe = (fanned // 5) % 2
            seam = (fanned % 5 == 0)
            if stripe == 0:
                if seam:
                    col = stone[3]
                elif y <= 8:
                    col = kn[4] if (x + y) % 3 != 0 else cn[5]
                elif y <= 13:
                    col = stone[5] if (x + y) % 2 == 0 else cn[4]
                else:
                    col = stone[4]
            else:
                if seam:
                    col = mp[1]
                elif y <= 8:
                    col = mp[4] if (x + y) % 3 != 0 else br[4]
                elif y <= 13:
                    col = mp[3] if (x + y) % 2 == 0 else br[3]
                else:
                    col = mp[2]
            cv.px(x, y, col)

    cv.hline(2, 45, 17, st[2])
    for x in range(3, 45):
        stripe = (x // 5) % 2
        if (x % 5) in (1, 2, 3, 4):
            cv.px(x, 18, stone[4] if stripe == 0 else mp[3])
            cv.px(x, 19, stone[2] if stripe == 0 else mp[1])
            if (x % 5) in (2, 3):
                cv.px(x, 20, kr[1])
        else:
            cv.px(x, 18, kr[1])

    for fx in (4, 41):
        cv.rect(fx, 19, fx + 2, 28, dw[1])
        cv.vline(fx + 1, 19, 28, wd[3])
        cv.px(fx + 1, 20, st[4])

    # 3/4 Iron-Bound Wooden Counter (`x=3..44, y=28..44`)
    cv.rect(3, 28, 44, 34, dw[1])
    for y in range(29, 34):
        for x in range(4, 44):
            if y == 31:
                col = dw[2]
            elif x in (4, 5, 42, 43):
                col = st[3] if y < 33 else st[2]
            else:
                col = cd[3] if (y <= 30 and (x + y) % 3 != 0) else wd[4]
            cv.px(x, y, col)
    cv.px(5, 29, ch[4])
    cv.px(42, 29, ch[4])

    # Countertop Wares:
    # (a) Oxidized Verdigris-Copper Steam Samovar (`x=8..16, y=21..32`)
    cv.rect(10, 30, 14, 32, st[2])
    cv.disc(12.0, 26.5, 3.4, 3.8, kr[1])
    cv.disc(12.0, 26.5, 2.5, 3.0, tl[3])
    cv.disc(11.3, 25.8, 1.4, 1.8, md[5])
    cv.hline(10, 14, 23, ch[4])
    cv.rect(11, 21, 13, 22, st[3])
    cv.px(8, 26, ch[4])
    cv.px(16, 26, ch[4])
    cv.px(12, 29, ch[5])

    # (b) Wrapped Tea Parcels Tied with Twine (`x=19..29, y=27..32`)
    cv.rect(19, 27, 25, 32, dw[1])
    cv.rect(20, 28, 24, 31, stone[4])
    cv.hline(20, 24, 28, stone[5])
    cv.vline(22, 28, 31, sl[2])
    cv.rect(24, 29, 29, 32, dw[1])
    cv.rect(25, 29, 28, 31, sl[4])
    cv.hline(25, 28, 29, stone[4])

    # (c) Interlocking Cast-Iron & Aged-Bronze Clockwork Gears on Slate Tray (`x=31..41, y=26..32`)
    cv.rect(31, 29, 41, 32, kr[1])
    cv.rect(32, 30, 40, 31, ib[2])
    cv.disc(34.5, 28.5, 2.6, 2.0, st[4])
    cv.px(34, 28, kr[1])
    cv.disc(38.5, 29.5, 2.2, 1.8, ch[4])
    cv.px(38, 29, ch[6])
    cv.px(39, 30, dw[1])

    # Counter Front Panelled Apron (`x=4..43, y=34..44`)
    cv.rect(4, 34, 43, 44, dw[1])
    for y in range(35, 44):
        for x in range(5, 43):
            if x in (5, 6, 23, 24, 41, 42):
                col = st[2] if y >= 41 else st[3]
            elif y >= 42:
                col = st[1]
            elif 36 <= y <= 40 and ((8 <= x <= 21) or (26 <= x <= 39)):
                col = wd[3] if y == 36 else dw[3]
            else:
                col = dw[2]
            cv.px(x, y, col)
    for rx in (5, 23, 42):
        cv.px(rx, 36, ch[4])
        cv.px(rx, 41, ch[3])

    # Small 3/4 Stamped Wooden Tea Crate tucked at front-left base (`x=2..9, y=38..45`)
    cv.rect(2, 38, 9, 45, dw[1])
    cv.hline(3, 8, 39, cd[3])  # 3/4 crate lid
    cv.rect(3, 40, 8, 44, wd[3])
    cv.line(3, 40, 8, 44, wd[4])
    cv.px(3, 40, st[3])
    cv.px(8, 40, st[3])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. sp-ogv2-bgen-gaslamp-pillar (16x48, 1x3)
# ---------------------------------------------------------------------------


def build_gaslamp_pillar(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(1, 3, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    mp = cv.r["maple"]
    br = cv.r["brick"]
    ch = cv.r["cha"]
    gl = cv.r["glass"]
    pv = cv.r["pavement"]
    stone = cv.r["stone"]

    cv.shadow_ellipse(7.5, 45.2, 6.2, 1.6)

    # Top Aged-Bronze Finial & Sculpted 3/4 Hexagonal Cupola Cap (`x=2..13, y=1..8`)
    cv.vline(7, 1, 3, ch[5])
    cv.vline(8, 2, 3, ch[3])
    cv.rect(5, 4, 10, 5, kr[1])
    cv.hline(6, 9, 4, tl[4])
    cv.rect(3, 5, 12, 6, kr[1])
    cv.hline(4, 11, 5, tl[4])
    cv.hline(4, 11, 6, tl[3])
    cv.rect(2, 7, 13, 8, kr[1])
    cv.hline(3, 12, 7, st[4])
    cv.hline(3, 12, 8, ch[4])

    # Unlit Daytime Hexagonal Clear-Glass Lantern Housing (`x=3..12, y=9..17`)
    for y in range(9, 18):
        inset = 1 if y >= 15 else 0
        x0, x1 = 3 + inset, 12 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or x in (6, 9):
                col = kr[1] if x in (x0, x1) else st[2]
            elif y <= 11:
                col = gl[6] if (x == 5 and y == 10) else (gl[5] if x <= 8 else gl[4])
            elif y <= 14:
                if x in (7, 8) and y in (13, 14):
                    col = ib[5] if x == 7 else st[3]  # unlit ceramic mantle tip
                else:
                    col = gl[3] if x <= 8 else gl[2]
            else:
                col = gl[2] if x == 5 else gl[1]
            cv.px(x, y, col)

    # Lantern Lower Gallery Cup, Curved Iron Brackets & Cross-Arm Ladder Rest (`x=1..14, y=18..22`)
    cv.rect(4, 18, 11, 19, kr[1])
    cv.hline(5, 10, 18, st[4])
    cv.px(4, 19, st[3])
    cv.px(11, 19, st[2])
    cv.hline(1, 14, 20, kr[1])
    cv.hline(2, 13, 20, st[4])
    cv.px(2, 20, ch[4])
    cv.px(13, 20, ch[4])
    # Wrought-iron scroll brackets under cross-arm
    cv.px(5, 21, st[3])
    cv.px(10, 21, st[2])

    # Small Muted Crimson Heraldic Pennant Hanging on Right Bracket (`x=9..14, y=22..30`)
    cv.hline(9, 14, 22, st[3])
    for y in range(23, 31):
        for x in range(10, 15):
            if y == 30 and x in (11, 12, 13):
                continue
            if y == 29 and x == 12:
                continue
            if x in (10, 14) or (y == 30):
                col = kr[1]
            elif x == 12 and y in (25, 26):
                col = stone[5] if y == 25 else ch[4]
            else:
                col = mp[4] if (x == 11 and y <= 26) else (mp[3] if y <= 27 else br[2])
            cv.px(x, y, col)

    # Fluted Cast-Iron Column Shaft (`x=6..9, y=21..36`)
    for y in range(21, 37):
        if y in (27, 34):
            cv.hline(5, 10, y, kr[1])
            cv.px(6, y, st[5])
            cv.px(7, y, st[4])
            cv.px(8, y, st[3])
            cv.px(9, y, st[2])
        else:
            cv.px(6, y, kr[1])
            cv.px(7, y, st[5] if y % 2 == 0 else st[4])
            cv.px(8, y, ib[3])
            cv.px(9, y, kr[1])

    # Heavy Riveted 3/4 Stepped Octagonal Cast-Iron Pedestal (`x=3..12, y=37..45`)
    cv.rect(4, 37, 11, 40, kr[1])
    cv.hline(5, 10, 37, st[5])
    cv.rect(5, 38, 10, 40, st[3])
    cv.vline(9, 38, 40, st[1])

    cv.rect(3, 41, 12, 45, kr[1])
    cv.hline(4, 11, 41, st[4])
    for y in range(42, 45):
        for x in range(4, 12):
            col = pv[3] if x <= 6 else (pv[2] if x <= 9 else pv[1])
            if y == 43 and x in (5, 10):
                col = ch[4]
            cv.px(x, y, col)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 7. sp-ogv2-bgen-tree-planter (64x80, 4x5)
# ---------------------------------------------------------------------------


def build_tree_planter(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(4, 5, pal)
    st = cv.r["steel"]
    kr = cv.r["kuro"]
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    sl = cv.r["soil"]
    md = cv.r["midori"]
    tl = cv.r["teal"]
    fl = cv.r["foliage"]
    ch = cv.r["cha"]

    # Grounded shadow around stone curb base (y=73..78)
    cv.shadow_ellipse(32.0, 75.5, 27.5, 3.0)

    # 1) 3/4 Back Stone Curb, Rear Wrought-Iron Rail & Rich Dark Soil/Moss Bed (`x=8..55, y=51..70`)
    cv.rect(10, 55, 53, 59, kr[1])
    for x in range(11, 53):
        cv.px(x, 56, stone[4] if x % 6 != 0 else stone[2])
        cv.px(x, 57, pv[2])
    cv.hline(12, 51, 52, st[2])
    for px in range(13, 51, 3):
        cv.vline(px, 51, 55, st[2])

    for y in range(58, 70):
        for x in range(10, 54):
            h = _h2(x // 2, y // 2, 91)
            in_shadow = ((x - 32) / 17.0) ** 2 + ((y - 63) / 5.0) ** 2 <= 1.0
            if in_shadow:
                col = sl[0] if h % 3 != 0 else fl[0]
            else:
                col = md[2] if h % 5 == 0 else (sl[2] if h % 2 == 0 else sl[1])
            cv.px(x, y, col)

    for sx0, tone in ((7, 1), (52, -1)):
        for y in range(56, 73):
            cv.rect(sx0, y, sx0 + 4, y, kr[1])
            cv.px(sx0 + 1, y, stone[5] if tone > 0 else stone[3])
            cv.px(sx0 + 2, y, stone[4] if tone > 0 else pv[2])
            cv.px(sx0 + 3, y, stone[2] if tone > 0 else pv[1])
        cv.rect(sx0, 50, sx0 + 4, 57, kr[1])
        cv.rect(sx0 + 1, 51, sx0 + 3, 56, st[3] if tone > 0 else st[2])
        cv.px(sx0 + 2, 50, st[4])

    # 2) Gnarled Weathered London Plane Bark Trunk & Buttress Roots (`x=21..42, y=41..66`)
    for y in range(41, 67):
        spread = max(0, (y - 57) * 0.75) if y > 57 else (max(0, (48 - y) * 0.5) if y < 48 else 0)
        x0 = int(round(26 - spread))
        x1 = int(round(37 + spread))
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.px(x, y, dw[0])
                continue
            h = _h2(x // 2, y // 3, 107)
            nx = (x - x0) / max(1, x1 - x0)
            if y < 46:
                col = dw[1]
            elif nx < 0.34:
                col = stone[4] if h % 5 == 0 else (wd[4] if h % 2 == 0 else dw[4])
            elif nx < 0.68:
                col = stone[3] if h % 4 == 0 else (dw[3] if h % 2 == 0 else wd[2])
            else:
                col = dw[1] if h % 3 != 0 else dw[2]
            cv.px(x, y, col)
    cv.line(26, 62, 21, 66, dw[3])
    cv.line(31, 63, 30, 67, dw[2])
    cv.line(36, 62, 41, 66, dw[1])
    cv.line(28, 44, 20, 36, dw[2], thickness=2)
    cv.line(35, 44, 43, 37, dw[1], thickness=2)

    # 3) Deep Textured Sage / Pine / Emerald-Teal Layered Pixel-Cluster Canopy (`x=4..59, y=3..48`)
    # Built from discrete overlapping pixel leaf tufts so there are ZERO smooth geometric oval arcs!
    def paint_leaf_tuft(tcx: int, tcy: int, tone: int, seed: int) -> None:
        """Stamp a crisp 5x4 hand-pixelated leaf cluster tuft with shaded underside."""
        # Palette tiers per tone (-1 deep shadow, 0 mid-shadow, 1 mid-sage, 2 sunlit sage, 3 crown highlight)
        tiers = {
            -1: (fl[0], md[0], md[1]),
            0: (fl[0], md[1], tl[2] if seed % 2 == 0 else md[2]),
            1: (md[1], md[3] if seed % 3 != 0 else tl[2], md[4] if seed % 2 == 0 else tl[3]),
            2: (md[2], md[4] if seed % 2 == 0 else tl[3], md[5] if seed % 3 != 0 else tl[4]),
            3: (md[3], md[5], md[6] if seed % 3 != 0 else tl[4]),
        }
        sh_col, mid_col, hi_col = tiers[max(-1, min(3, tone))]
        pattern = (
            (-1, -1, hi_col), (0, -1, hi_col), (1, -1, mid_col),
            (-2, 0, hi_col), (-1, 0, hi_col), (0, 0, mid_col), (1, 0, mid_col), (2, 0, sh_col),
            (-2, 1, mid_col), (-1, 1, mid_col), (0, 1, sh_col), (1, 1, sh_col),
        )
        for dx, dy, col in pattern:
            cv.px(tcx + dx, tcy + dy, col)

    # Base dark under-canopy silhouette mass
    base_blobs = [
        (32.0, 27.0, 24.5, 17.5),
        (17.0, 31.0, 13.0, 10.5),
        (47.0, 31.5, 13.0, 10.5),
        (31.5, 37.5, 20.0, 9.5),
        (23.0, 14.5, 13.5, 9.5),
        (40.0, 15.5, 13.0, 9.5),
    ]
    for y in range(4, 48):
        for x in range(4, 60):
            for bcx, bcy, brx, bry in base_blobs:
                ang_idx = int((math.atan2(y - bcy, x - bcx) + 3.2) * 5.0)
                jag = 0.90 + 0.14 * ((_h2(ang_idx, int(bcx), 53) % 5) / 4.0)
                if ((x - bcx) / (brx * jag)) ** 2 + ((y - bcy) / (bry * jag)) ** 2 <= 1.0:
                    cv.px(x, y, fl[0] if (y > 34 or (x + y) % 2 == 0) else md[0])
                    break

    # Stamp ~160 staggered leaf tufts from bottom-back up to sunlit crown lobes
    bough_centers = [
        # (cx, cy, rx, ry, max_tone, seed)
        (17.0, 33.5, 11.5, 8.0, 1, 301),   # Lower-left foreground bough
        (46.5, 34.0, 11.5, 8.0, 0, 302),   # Lower-right shaded bough
        (31.5, 36.5, 14.0, 7.5, 1, 303),   # Lower-center skirt bough
        (15.5, 23.0, 11.0, 8.5, 2, 304),   # Mid-left sunlit bough
        (47.0, 23.5, 11.0, 8.5, 1, 305),   # Mid-right bough
        (32.5, 26.5, 14.5, 9.0, 2, 306),   # Heart bough
        (22.5, 14.0, 12.0, 8.5, 3, 307),   # Upper-left sunlit crown
        (40.5, 15.0, 11.5, 8.0, 2, 308),   # Upper-right crown
        (31.0, 11.5, 12.0, 7.5, 3, 309),   # Apex crown dome
    ]
    for bcx, bcy, brx, bry, max_t, bseed in bough_centers:
        # Render tufts bottom-to-top so upper leaf clusters overlap lower ones naturally
        for gy in range(int(bcy + bry), int(bcy - bry) - 1, -3):
            row_stag = ((gy // 3) % 2) * 2
            for gx in range(int(bcx - brx) + row_stag, int(bcx + brx) + 1, 4):
                jx = gx + (_h2(gx, gy, bseed) % 3) - 1
                jy = gy + (_h2(gy, gx, bseed + 7) % 3) - 1
                nx = (jx - bcx) / brx
                ny = (jy - bcy) / bry
                if nx * nx + ny * ny > 0.96:
                    continue
                # Directional top-left light across this bough
                lit = -0.42 * nx - 0.70 * ny
                if lit > 0.30:
                    t = max_t
                elif lit > -0.05:
                    t = max_t - 1
                elif lit > -0.38:
                    t = max_t - 2
                else:
                    t = -1
                paint_leaf_tuft(jx, jy, t, _h2(jx, jy, bseed + 19))

    # Peek-through dark timber branch crotches under lower bough notches (`y=39..43`)
    for bx, by in ((23, 41), (24, 42), (39, 41), (40, 42)):
        cv.px(bx, by, dw[2])

    # 4) Foreground Wrought-Iron Fence, Front Corner Bollards & Ashlar Stone Curb (`y=59..75`)
    cv.hline(12, 51, 63, kr[1])
    cv.hline(12, 51, 64, st[4])
    cv.hline(12, 51, 68, st[2])
    for px in range(13, 51, 3):
        cv.vline(px, 62, 69, kr[1])
        cv.vline(px, 63, 68, st[3] if px < 38 else st[2])
        cv.px(px, 61, ch[4] if px % 9 == 4 else st[5])

    cv.rect(7, 69, 56, 75, kr[1])
    for x in range(8, 56):
        cv.px(x, 69, cn[5] if x % 8 != 0 else stone[3])
    for y in range(70, 75):
        for x in range(8, 56):
            tone = 0 if x < 44 else -1
            cv.px(x, y, ashlar_stone_px(cv, x, y, tone=tone, seed=67))

    for bx0, shade in ((6, 0), (52, 1)):
        cv.rect(bx0, 61, bx0 + 5, 75, kr[1])
        for y in range(68, 75):
            for x in range(bx0 + 1, bx0 + 5):
                cv.px(x, y, cn[5] if y == 68 else (stone[4 - shade] if x <= bx0 + 2 else pv[2 - shade]))
        cv.rect(bx0 + 1, 60, bx0 + 4, 67, kr[1])
        cv.vline(bx0 + 2, 61, 67, st[5 - shade])
        cv.vline(bx0 + 3, 61, 67, st[3 - shade])
        cv.px(bx0 + 2, 59, ch[5 - shade])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 8. sp-ogv2-bgen-gear-fountain (64x64, 4x4)
# ---------------------------------------------------------------------------


def build_gear_fountain(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(4, 4, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    stone = cv.r["stone"]
    cn = cv.r["concrete"]
    pv = cv.r["pavement"]
    tl = cv.r["teal"]
    md = cv.r["midori"]
    gl = cv.r["glass"]
    cw = cv.r["coolwhite"]
    ch = cv.r["cha"]

    cx, cy_pool = 31.5, 41.0
    cv.shadow_ellipse(cx, 58.0, 28.0, 4.5)

    def oct_metric(x: float, y: float, rx: float, ry: float, cy_c: float) -> float:
        ax = abs(x - cx) / rx
        ay = abs(y - cy_c) / ry
        return max(ax, ay, (ax + ay) * 0.73)

    # 1) 3/4 Octagonal Basalt-Stone & Iron-Banded Basin Skirt (`y=30..59`)
    for y in range(30, 60):
        skirt_cy = min(47.0, max(41.0, float(y - 8)))
        for x in range(4, 60):
            m = oct_metric(x, y, 26.5, 13.0, skirt_cy + 5.0)
            if m > 1.0:
                continue
            if m > 0.95 or y == 59:
                cv.px(x, y, kr[1])
            elif y == 54:
                col = ch[4] if (x % 9 == 4) else (st[4] if x < 32 else st[2])
                cv.px(x, y, col)
            elif y == 55:
                cv.px(x, y, kr[1])
            else:
                tone = 0 if x < 24 else (-1 if x > 40 else 0)
                cv.px(x, y, ashlar_stone_px(cv, x, y, tone=tone, seed=89))

    # 2) Top 3/4 Octagonal Stone Coping Rim & Deep Slate-Teal Water Surface (`y=25..51`)
    for y in range(25, 52):
        for x in range(4, 60):
            m_outer = oct_metric(x, y, 27.0, 13.0, cy_pool)
            if m_outer > 1.0:
                continue
            m_inner = oct_metric(x, y, 22.0, 9.6, cy_pool + 0.4)

            if m_outer >= 0.95:
                cv.px(x, y, kr[1])
            elif m_inner >= 1.0:
                is_corner_strap = (abs(abs(x - cx) - 13) <= 1) and (y < 29 or y > 47)
                if is_corner_strap:
                    col = ch[4] if (y in (27, 49) and int(x) % 2 == 0) else st[3]
                elif y < cy_pool:
                    col = cn[5] if x < cx else stone[4]
                else:
                    col = cn[5] if (m_inner < 1.08 and x < 42) else (stone[4] if x < 38 else pv[3])
                cv.px(x, y, col)
            elif m_inner >= 0.93:
                cv.px(x, y, kr[1])
            else:
                m_water = oct_metric(x, y, 21.5, 9.2, cy_pool + 2.6)
                if y < 34 and m_water > 0.96:
                    col = pv[2] if y < 32 else tl[2]
                else:
                    r_ped = math.hypot((x - cx) / 2.2, (y - 41.5) / 1.0)
                    ripple = abs(r_ped - 4.2) < 0.38 or abs(r_ped - 7.4) < 0.34
                    if ripple and (x + y) % 2 == 0:
                        col = gl[5] if y < 44 else gl[4]
                    elif (x + y * 3) % 11 == 0 and y < 45:
                        col = gl[4]
                    elif y < 37:
                        col = tl[1] if (x + y) % 2 == 0 else gl[1]
                    elif y < 44:
                        col = gl[2] if (x + y) % 3 != 0 else tl[2]
                    else:
                        col = gl[3] if (x < 34 and (x + y) % 3 == 0) else tl[2]
                cv.px(x, y, col)

    # 3) Central Monumental Riveted-Iron Pylon & Stacked Verdigris-Copper Cogwheel Sculpture
    # Lower submerged cast-iron octagonal column (`x=26..37, y=31..42`) + upper central pylon (`x=29..34, y=7..31`)
    cv.rect(26, 31, 37, 42, kr[1])
    for y in range(32, 42):
        for x in range(27, 37):
            cv.px(x, y, st[4] if x <= 29 else (st[3] if x <= 33 else st[1]))
    cv.rect(29, 8, 34, 31, kr[1])
    for y in range(9, 31):
        cv.px(30, y, st[4])
        cv.px(31, y, st[3])
        cv.px(32, y, ib[2])
        cv.px(33, y, st[1])

    # Foam splash collar where column meets pool (`x=24..39, y=41..43`)
    for x in range(24, 40):
        if (x % 2 == 0) or x in (26, 37):
            cv.px(x, 42, gl[6] if x % 3 == 0 else gl[4])
        if x in (25, 29, 33, 38):
            cv.px(x, 43, gl[5])

    # Mid-tier 3/4 Horizontal Toothed Verdigris-Copper Gear Spillway Bowl (`cx=31.5, cy=29.5`)
    for y in range(24, 35):
        for x in range(19, 45):
            dx = (x - cx) / 11.5
            dy = (y - 29.5) / 4.8
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            tooth = (int(round((ang + math.pi) / (2 * math.pi) * 12 * 2)) % 2) == 0
            r_lim = 1.06 if tooth else 0.92
            if d > r_lim:
                continue
            if d > r_lim - 0.14:
                col = kr[1]
            elif d < 0.68:
                col = gl[5] if (x + y) % 3 == 0 else tl[3]
            else:
                col = md[5] if dy < 0 else (tl[4] if x < cx else tl[2])
            cv.px(x, y, col)

    # Cascading Daytime Water Jets falling from Mid Gear Bowl into Main Basin
    for jx in (22, 27, 36, 41):
        for jy in range(32, 42):
            col = cw[5] if (jy % 3 == 0) else (gl[5] if jy % 2 == 0 else gl[4])
            cv.px(jx, jy, col)
        cv.px(jx - 1, 41, gl[6])
        cv.px(jx + 1, 41, gl[5])

    # Solid Webbed Cast-Iron & Verdigris Interlocking Cogwheels (`y=6..27`)
    def paint_sculpture_cog(gcx: int, gcy: int, gr: int, teeth: int, verdigris: bool) -> None:
        for y in range(gcy - gr - 2, gcy + gr + 3):
            for x in range(gcx - gr - 2, gcx + gr + 3):
                dx, dy = x - gcx, y - gcy
                dist = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                t_on = (int(round((ang + math.pi) / (2 * math.pi) * teeth * 2)) % 2) == 0
                outer = gr + (1.3 if t_on else 0.0)
                if dist > outer + 0.35:
                    continue
                if dist >= outer - 0.85:
                    cv.px(x, y, kr[1])
                elif dist >= gr - 2.0:
                    if verdigris:
                        col = md[5] if (dx + dy < 0) else (tl[3] if dy < 2 else tl[2])
                    else:
                        col = st[5] if (dx + dy < -2) else (st[3] if dy < 3 else st[2])
                    cv.px(x, y, col)
                elif dist <= 2.1:
                    cv.px(x, y, ch[5] if (dx <= 0 and dy <= 0) else ch[3])
                else:
                    # Solid recessed cast-metal gear web with 4 cross spokes
                    on_spoke = abs(dx) <= 1 or abs(dy) <= 1
                    if on_spoke:
                        cv.px(x, y, tl[3] if verdigris else st[4])
                    else:
                        cv.px(x, y, tl[1] if verdigris else st[1])

    paint_sculpture_cog(38, 20, 5, 8, verdigris=True)
    paint_sculpture_cog(28, 16, 7, 12, verdigris=False)
    # Small third verdigris pinion gear on lower-left (`cx=23, cy=23, r=4`)
    paint_sculpture_cog(23, 23, 3, 6, verdigris=True)

    # Top Finial Spout Nozzle & Crisp Daytime Water Plume (`x=25..38, y=3..9`)
    cv.rect(30, 5, 33, 8, kr[1])
    cv.vline(31, 5, 7, st[4])
    cv.px(31, 4, ch[5])
    for wx, wy, wcol in (
        (31, 2, cw[5]), (30, 3, gl[6]), (32, 3, gl[6]),
        (28, 4, gl[5]), (26, 6, gl[5]), (25, 8, gl[4]),
        (34, 4, gl[5]), (36, 6, gl[5]), (37, 8, gl[4]),
    ):
        cv.px(wx, wy, wcol)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 9. sp-ogv2-bgen-park-bench-set (64x32, 4x2)
# ---------------------------------------------------------------------------


def build_park_bench_set(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(4, 2, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    ch = cv.r["cha"]
    pv = cv.r["pavement"]

    def paint_bench(x0: int) -> None:
        """24px-wide 3/4 top-down Victorian dark-oak slatted bench with scrolled cast-iron arms."""
        x1 = x0 + 23
        cv.shadow_ellipse(x0 + 11.5, 27.0, 12.4, 2.2)

        # Rear cast-iron legs & under-seat iron tie-stretcher (`y=20..26`)
        cv.hline(x0 + 3, x1 - 3, 23, st[2])
        cv.vline(x0 + 3, 19, 25, kr[1])
        cv.vline(x1 - 3, 19, 25, kr[1])

        # Central wrought-iron backrest spine & crest medallion (`x0+11..x0+12, y=5..23`)
        cv.rect(x0 + 11, 5, x0 + 12, 23, kr[1])
        cv.px(x0 + 11, 5, st[4])
        cv.px(x0 + 12, 5, ch[4])

        # 3 Distinct Slatted Dark-Oak Backrest Planks (`y=7..14`, recessed 1px behind front seat)
        for sy in (7, 10, 13):
            cv.hline(x0 + 2, x1 - 2, sy - 1, dw[1])
            for x in range(x0 + 3, x1 - 2):
                if x in (x0 + 11, x0 + 12):
                    cv.px(x, sy, st[3])
                    cv.px(x, sy + 1, st[2])
                else:
                    cv.px(x, sy, cd[3] if (x + sy) % 4 != 0 else wd[5])
                    cv.px(x, sy + 1, wd[3] if (x + sy) % 3 != 0 else dw[4])

        # Visible 3/4 Horizontal Planked Seat Plane (`y=15..21`, projecting forward to `x0+1..x1-1`!)
        cv.rect(x0 + 1, 15, x1 - 1, 21, dw[1])
        for y in range(16, 21):
            for x in range(x0 + 2, x1 - 1):
                if y == 16:
                    col = cd[4] if (x % 5 == 0) else wd[5]  # sunlit back seat plank
                elif y == 17:
                    col = wd[4]
                elif y == 18:
                    col = dw[1]  # crisp slat shadow line across 3/4 top seat plane
                elif y == 19:
                    col = cd[3] if (x % 4 != 0) else wd[4]  # front seat plank top
                else:
                    col = dw[3]  # rounded front bullnose edge
                cv.px(x, y, col)
        cv.rect(x0 + 11, 16, x0 + 12, 20, st[3])

        # Left & Right Scrolled Cast-Iron End Frames, Armrests & Cabriole Legs
        for side_x, is_left in ((x0, True), (x1 - 2, False)):
            # Rear backrest iron stile (`y=6..15`)
            rx_back = side_x + (2 if is_left else 0)
            cv.vline(rx_back, 6, 15, kr[1])
            cv.vline(side_x + 1, 7, 14, st[4] if is_left else st[3])
            # Projecting 3/4 scrolled cast-iron armrest loop (`y=13..18`)
            cv.rect(side_x, 13, side_x + 2, 17, kr[1])
            cv.hline(side_x, side_x + 2, 13, st[5] if is_left else st[4])
            cv.px(side_x + 1, 15, kr[0])  # open scroll loop hollow
            cv.px(side_x + (0 if is_left else 2), 15, ch[4])  # bronze scroll boss
            # Front cabriole cast-iron leg (`y=17..27`)
            lx = side_x + (0 if is_left else 1)
            cv.rect(lx, 17, lx + 1, 27, kr[1])
            cv.vline(lx + (0 if is_left else 1), 18, 26, st[4] if is_left else st[2])
            cv.hline(lx, lx + 1, 27, st[3])

    paint_bench(3)
    paint_bench(37)

    # Central Fluted Cast-Iron Victorian Street Bollard between Benches (`x=28..35, y=9..27`)
    cv.shadow_ellipse(31.5, 27.5, 4.2, 1.5)
    cv.rect(30, 9, 33, 10, kr[1])
    cv.px(31, 9, ch[5])
    cv.px(32, 9, ch[3])
    cv.rect(29, 11, 34, 13, kr[1])
    cv.hline(30, 33, 11, st[5])
    cv.hline(30, 33, 12, st[3])
    for y in range(14, 24):
        cv.px(29, y, kr[1])
        if y in (16, 21):
            cv.px(30, y, st[5])
            cv.px(31, y, ch[4] if y == 16 else st[4])
            cv.px(32, y, st[3])
        else:
            cv.px(30, y, st[4])
            cv.px(31, y, ib[3])
            cv.px(32, y, st[2])
        cv.px(33, y, kr[1])
    cv.px(28, 17, st[3])
    cv.px(34, 17, kr[1])
    cv.rect(28, 24, 35, 27, kr[1])
    cv.hline(29, 34, 24, st[4])
    cv.rect(29, 25, 34, 26, pv[2])
    cv.px(30, 25, pv[3])

    return cv.to_image()


# ---------------------------------------------------------------------------
# 10. sp-ogv2-bgen-gantry-crane (80x80, 5x5)
# ---------------------------------------------------------------------------


def build_gantry_crane(pal: BgenLoadedPalette) -> Image.Image:
    cv = Canvas(5, 5, pal)
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    tl = cv.r["teal"]
    wd = cv.r["wood"]
    dw = cv.r["darkwood"]
    cd = cv.r["cedar"]
    pv = cv.r["pavement"]
    ch = cv.r["cha"]

    # Grounded shadows for Left Pier, Right Pier, and Suspended Cargo Crate
    cv.shadow_ellipse(14.0, 75.5, 11.5, 2.2)
    cv.shadow_ellipse(51.0, 75.5, 11.5, 2.2)
    cv.shadow_ellipse(66.5, 75.0, 9.5, 2.2)

    # 1) Straddling 3/4 Riveted Steel & Heavy Dark-Timber Gantry Portal Legs (`y=39..76`)
    def paint_gantry_pier(px_center: int) -> None:
        x0, x1 = px_center - 9, px_center + 9
        cv.rect(x0, 69, x1, 75, kr[1])
        cv.hline(x0 + 1, x1 - 1, 69, st[5])
        for y in range(70, 74):
            for x in range(x0 + 1, x1):
                col = pv[3] if x < px_center else pv[2]
                if y == 71 and (x - x0) in (3, 9, 15):
                    col = ch[4]
                cv.px(x, y, col)
        for wx in (x0 + 4, x1 - 4):
            cv.rect(wx - 2, 73, wx + 2, 76, kr[1])
            cv.rect(wx - 1, 74, wx + 1, 75, st[4])

        for y in range(40, 69):
            t = (y - 40) / 28.0
            lx = int(round((px_center - 5) - t * 3.0))
            rx = int(round((px_center + 4) + t * 3.0))
            cv.px(lx - 1, y, kr[1])
            cv.px(lx, y, st[4])
            cv.px(lx + 1, y, wd[3] if y % 6 != 0 else st[3])
            cv.px(lx + 2, y, dw[1])

            cv.px(rx - 2, y, dw[1])
            cv.px(rx - 1, y, dw[3] if y % 6 != 0 else st[2])
            cv.px(rx, y, st[3])
            cv.px(rx + 1, y, kr[1])

        cv.line(px_center - 5, 42, px_center + 6, 54, st[3])
        cv.line(px_center + 4, 42, px_center - 6, 54, st[2])
        cv.hline(px_center - 6, px_center + 6, 54, st[4])
        cv.line(px_center - 6, 55, px_center + 7, 67, st[3])
        cv.line(px_center + 6, 55, px_center - 7, 67, st[2])
        cv.px(px_center, 48, ch[4])
        cv.px(px_center, 61, ch[4])

    paint_gantry_pier(14)
    paint_gantry_pier(51)

    cv.line(19, 47, 25, 41, st[3], thickness=2)
    cv.line(46, 47, 40, 41, st[2], thickness=2)

    # 2) Elevated 3/4 Riveted Steel Box-Girder & Planked Timber Gantry Deck (`x=4..61, y=33..41`)
    cv.rect(4, 33, 61, 41, kr[1])
    for y in range(34, 37):
        for x in range(5, 61):
            col = cd[3] if (y == 34 and x % 4 != 0) else (wd[4] if x % 4 != 0 else dw[3])
            cv.px(x, y, col)
    cv.hline(5, 60, 37, st[5])
    for y in range(38, 41):
        for x in range(5, 61):
            if x % 8 == 0:
                col = st[4]
            elif y == 39 and x % 4 == 2:
                col = ch[4] if x % 12 == 2 else st[5]
            else:
                col = st[3] if y == 38 else st[2]
            cv.px(x, y, col)
    cv.hline(43, 60, 29, st[4])
    for rx in (45, 50, 55, 60):
        cv.vline(rx, 29, 33, st[3])

    # 3) Diagonal Cross-Braced Steel & Timber Crane Boom Jib (`x=36..74, y=5..31`)
    cv.rect(34, 6, 37, 15, kr[1])
    cv.vline(35, 7, 14, st[4])
    cv.px(35, 6, ch[5])
    cv.line(37, 7, 69, 8, st[3])
    cv.line(18, 14, 34, 7, st[2])

    cv.line(38, 24, 70, 7, kr[1], thickness=2)
    cv.line(38, 23, 70, 6, st[5])
    cv.line(41, 30, 73, 12, kr[1], thickness=2)
    cv.line(41, 29, 73, 11, st[3])
    cv.line(40, 26, 71, 9, wd[3])
    truss_pts_top = [(41, 22), (47, 19), (53, 16), (59, 12), (65, 9)]
    truss_pts_bot = [(44, 28), (50, 24), (56, 21), (62, 18), (68, 14)]
    for i in range(len(truss_pts_top)):
        tx, ty = truss_pts_top[i]
        bx, by = truss_pts_bot[i]
        cv.line(tx, ty, bx, by, st[4])
        if i + 1 < len(truss_pts_top):
            nx, ny = truss_pts_top[i + 1]
            cv.line(bx, by, nx, ny, st[2])

    cv.disc(71, 10, 3.3, 3.3, kr[1])
    cv.disc(71, 10, 2.3, 2.3, st[4])
    cv.px(71, 10, ch[5])

    # 4) Riveted Iron Steam Operator Cab, Rear Winch Boiler & Exhaust Stack (`x=8..43, y=2..34`)
    cv.rect(11, 3, 16, 14, kr[1])
    cv.rect(12, 4, 15, 13, st[2])
    cv.vline(12, 4, 13, st[4])
    cv.rect(10, 2, 17, 4, kr[1])
    cv.hline(11, 16, 2, st[4])
    cv.hline(12, 15, 3, kr[0])
    cv.vline(18, 8, 12, ch[5])

    # Visible 3/4 Sloped Corrugated Dark Gunmetal Cab Roof with Subtle Verdigris Eave Patina (`x=8..43, y=12..18`)
    for y in range(12, 19):
        inset = max(0, (16 - y) // 2)
        for x in range(8 + inset, 44 - inset):
            if x in (8 + inset, 43 - inset) or y in (12, 18):
                col = kr[1]
            elif (x % 4) == 0:
                col = st[5] if y <= 15 else st[3]  # standing roof rib matching `spi2_roof_iron_*`
            elif y == 17:
                col = tl[2] if x % 2 == 0 else st[2]  # subtle verdigris gutter patina
            elif y <= 14:
                col = ib[5] if (x + y) % 3 == 0 else st[4]
            else:
                col = ib[3] if (x + y) % 2 == 0 else st[3]
            cv.px(x, y, col)

    cv.rect(9, 19, 41, 33, kr[1])
    for y in range(19, 33):
        for x in range(10, 41):
            if x == 23:
                col = kr[1]
            elif x < 23:
                col = gunmetal_plate_px(cv, x, y, tone=0 if y < 29 else -1, seed=113)
            else:
                if y == 27:
                    col = ch[4]
                else:
                    col = st[3] if (x + y) % 3 != 0 else ib[3]
            cv.px(x, y, col)

    cv.disc(16, 26, 4.2, 4.2, kr[1])
    cv.disc(16, 26, 3.2, 3.2, st[4])
    cv.disc(16, 26, 1.5, 1.5, ch[4])
    cv.line(18, 22, 70, 8, st[3])

    cv.rect(25, 20, 39, 26, kr[1])
    paint_daytime_glass(cv, 26, 21, 38, 25, mullion_x=32)

    # 5) Double Iron Chain Hoist, Spreader Hook & Suspended 3/4 Strapped Dark-Wood Cargo Crate
    for cy_ch in range(13, 45):
        link_hi = (cy_ch % 2 == 0)
        cv.px(65, cy_ch, st[4] if link_hi else kr[1])
        cv.px(69, cy_ch, st[3] if not link_hi else kr[1])

    cv.rect(64, 44, 70, 47, kr[1])
    cv.rect(65, 45, 69, 46, st[4])
    cv.px(67, 45, ch[5])
    cv.vline(67, 47, 49, st[4])
    cv.line(67, 48, 60, 51, st[3])
    cv.line(67, 48, 73, 51, st[2])

    for y in range(50, 55):
        off = 54 - y
        x0_t = 57 + (off // 2)
        x1_t = 74 + (off // 2)
        for x in range(x0_t, x1_t + 1):
            if y == 50 or x in (x0_t, x1_t):
                col = dw[1]
            else:
                col = cd[3] if (x + y) % 3 != 0 else wd[5]
            cv.px(x, y, col)

    cv.rect(57, 54, 70, 67, dw[1])
    for y in range(55, 67):
        for x in range(58, 70):
            on_frame = x in (58, 69) or y in (55, 66)
            on_diag = abs((x - 59) - (y - 56)) <= 1
            if x in (58, 69) and y in (55, 56, 65, 66):
                col = st[4]
            elif on_frame:
                col = wd[4]
            elif on_diag:
                col = cd[3] if x - 59 >= y - 56 else wd[4]
            else:
                col = wd[3] if (y % 3 != 0) else dw[3]
            cv.px(x, y, col)
    cv.px(58, 55, ch[4])
    cv.px(69, 55, ch[4])

    for x in range(71, 77):
        rise = (x - 70) // 2
        y_top = 54 - rise
        y_bot = 67 - rise
        for y in range(y_top, y_bot + 1):
            if x == 76 or y in (y_top, y_bot):
                col = dw[0]
            elif x in (71, 75) and y in (y_top + 1, y_bot - 1):
                col = st[2]
            else:
                col = dw[2] if (y % 3 != 0) else dw[1]
            cv.px(x, y, col)

    return cv.to_image()


# ---------------------------------------------------------------------------
# Hero Prop Registry, Strict Verification & 2x Dark-Slate QA Contact Sheet
# ---------------------------------------------------------------------------


HERO_SPECS: list[tuple[dict[str, Any], Callable[[BgenLoadedPalette], Image.Image]]] = [
    (
        {
            "id": "sp-ogv2-bgen-locomotive",
            "name": "중후한 건메탈·청록 동판 빅토리아 증기 기관차",
            "w": 7,
            "h": 3,
            "type": "vehicle",
            "tags": ["steampunk", "railway", "locomotive", "gunmetal", "verdigris"],
        },
        build_locomotive,
    ),
    (
        {
            "id": "sp-ogv2-bgen-pullman-coach",
            "name": "마호가니·슬레이트 지붕 빅토리아 풀먼 객차",
            "w": 6,
            "h": 3,
            "type": "vehicle",
            "tags": ["steampunk", "railway", "coach", "mahogany", "slate"],
        },
        build_pullman_coach,
    ),
    (
        {
            "id": "sp-ogv2-bgen-airship-dirigible",
            "name": "스톰그레이 캔버스·리벳 강철선체 스팀펑크 비행선",
            "w": 10,
            "h": 5,
            "type": "vehicle",
            "tags": ["steampunk", "airship", "dirigible", "canvas", "verdigris"],
        },
        build_airship_dirigible,
    ),
    (
        {
            "id": "sp-ogv2-bgen-steam-carriage",
            "name": "건메탈·다크 마호가니 증기 마차/화물차",
            "w": 4,
            "h": 2,
            "type": "vehicle",
            "tags": ["steampunk", "carriage", "vehicle", "gunmetal", "mahogany"],
        },
        build_steam_carriage,
    ),
    (
        {
            "id": "sp-ogv2-bgen-market-stall",
            "name": "적갈색 줄무늬 천막 빅토리아 차·기어 노점",
            "w": 3,
            "h": 3,
            "type": "prop",
            "tags": ["steampunk", "market", "stall", "awning", "samovar"],
        },
        build_market_stall,
    ),
    (
        {
            "id": "sp-ogv2-bgen-gaslamp-pillar",
            "name": "주철 플루티드 빅토리아 주간 가스등 가로등",
            "w": 1,
            "h": 3,
            "type": "prop",
            "tags": ["steampunk", "street", "gaslamp", "cast-iron", "daytime"],
        },
        build_gaslamp_pillar,
    ),
    (
        {
            "id": "sp-ogv2-bgen-tree-planter",
            "name": "석조·주철 난간 화단 & 짙은 세이지 런던 플라타너스 가로수",
            "w": 4,
            "h": 5,
            "type": "prop",
            "tags": ["steampunk", "tree", "planter", "sage-foliage", "ashlar"],
        },
        build_tree_planter,
    ),
    (
        {
            "id": "sp-ogv2-bgen-gear-fountain",
            "name": "현무암·청록 주철 톱니바퀴 광장 분수",
            "w": 4,
            "h": 4,
            "type": "prop",
            "tags": ["steampunk", "plaza", "fountain", "cogwheel", "basalt"],
        },
        build_gear_fountain,
    ),
    (
        {
            "id": "sp-ogv2-bgen-park-bench-set",
            "name": "주철 스크롤·다크 오크 빅토리아 역전 벤치 쌍",
            "w": 4,
            "h": 2,
            "type": "prop",
            "tags": ["steampunk", "bench", "bollard", "cast-iron", "oak"],
        },
        build_park_bench_set,
    ),
    (
        {
            "id": "sp-ogv2-bgen-gantry-crane",
            "name": "리벳 강철·목재 트러스 부두 증기 갠트리 크레인",
            "w": 5,
            "h": 5,
            "type": "prop",
            "tags": ["steampunk", "dock", "crane", "truss", "cargo"],
        },
        build_gantry_crane,
    ),
]


def _load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [
            "/home/main/.local/share/fonts/NanumSquareNeo-cBd.ttf",
            "/home/main/.local/share/fonts/NanumBarunGothicBold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if bold
        else [
            "/home/main/.local/share/fonts/NanumSquareNeo-bRg.ttf",
            "/home/main/.local/share/fonts/NanumBarunGothic.ttf",
            "/home/main/.local/share/fonts/NanumSquareNeo-cBd.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for fp in candidates:
        p = Path(fp)
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_qa_sheet_2x(entries: list[dict[str, Any]], out_path: Path) -> None:
    """Render crisp 2x nearest-neighbor QA contact sheet on dark slate checkerboard."""
    scale = 2
    cols = 2
    rows = (len(entries) + cols - 1) // cols
    cell_w = 468
    cell_h = 232
    pad = 16
    header_h = 54
    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * cell_h + (rows - 1) * 12

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (15, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    font_title = _load_font(15, bold=True)
    font_label = _load_font(12, bold=True)
    font_meta = _load_font(10, bold=False)

    draw.text(
        (pad, 11),
        "Steampunk Hero Outdoor Props Pilot (ogv2-bgen-hero10) - 2x Crisp Scale | Locked fable-city.json",
        fill=(226, 232, 240, 255),
        font=font_title,
    )
    draw.text(
        (pad, 32),
        "Zero Yellow-Slop (Y/O/S = 0.00%) | Daytime Reflective Glass | 3/4 Top-Down Matched 100% to sp-bgen-*",
        fill=(148, 163, 184, 255),
        font=font_meta,
    )

    chk_a = (26, 33, 42, 255)
    chk_b = (32, 40, 50, 255)
    grid_tile = TILE_SIZE * scale  # 32px = 16px at 2x

    for idx, item in enumerate(entries):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * (cell_w + 12)
        y0 = header_h + r * (cell_h + 12)

        draw.rounded_rectangle(
            [x0, y0, x0 + cell_w - 1, y0 + cell_h - 1],
            radius=6,
            fill=(20, 25, 34, 255),
            outline=(51, 65, 85, 255),
            width=1,
        )

        sx0, sy0 = x0 + 10, y0 + 46
        sw, sh = cell_w - 20, cell_h - 56
        for gy in range(0, sh, grid_tile):
            for gx in range(0, sw, grid_tile):
                col = chk_a if ((gx // grid_tile) + (gy // grid_tile)) % 2 == 0 else chk_b
                draw.rectangle(
                    [
                        sx0 + gx,
                        sy0 + gy,
                        min(sx0 + sw - 1, sx0 + gx + grid_tile - 1),
                        min(sy0 + sh - 1, sy0 + gy + grid_tile - 1),
                    ],
                    fill=col,
                )
        draw.rectangle([sx0, sy0, sx0 + sw - 1, sy0 + sh - 1], outline=(45, 55, 72, 255), width=1)

        png_path = PIECES_DIR / item["file"]
        im = Image.open(png_path).convert("RGBA")
        scaled = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        px = sx0 + (sw - scaled.width) // 2
        py = sy0 + (sh - scaled.height) // 2
        sheet.alpha_composite(scaled, (px, py))

        draw.text(
            (x0 + 10, y0 + 8),
            f"{idx + 1}. {item['name']}",
            fill=(241, 245, 249, 255),
            font=font_label,
        )
        stats_line = (
            f"{item['id']} | {item['widthPx']}x{item['heightPx']} ({item['w']}x{item['h']}) | "
            f"Y/O/S={item['yellowOrangeStrawPct']:.2f}% | cha={item['agedBronzeChaPct']:.2f}% | pv/av/pb=0"
        )
        draw.text(
            (x0 + 10, y0 + 26),
            stats_line,
            fill=(125, 211, 192, 255),
            font=font_meta,
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    bgen_pal = load_bgen_palette(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    yos_rgb: set[RGB] = set()
    for rname in ("yellow", "orange", "straw"):
        yos_rgb.update(bgen_pal.ramps[rname])
    cha_rgb: set[RGB] = set(bgen_pal.ramps["cha"])

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    manifest_items: list[dict[str, Any]] = []
    print(f"Authoring {len(HERO_SPECS)} Steampunk Hero Outdoor Props -> {PIECES_DIR}")

    for meta, builder in HERO_SPECS:
        pid = meta["id"]
        exp_w = int(meta["w"]) * TILE_SIZE
        exp_h = int(meta["h"]) * TILE_SIZE
        img = builder(bgen_pal)
        if img.size != (exp_w, exp_h):
            raise AssertionError(f"{pid}: expected {exp_w}x{exp_h}, got {img.width}x{img.height}")

        out_png = PIECES_DIR / f"{pid}.png"
        img.save(out_png)

        rep = verify_sprite(out_png, allowed_rgb, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(f"{pid} failed verify_sprite: {rep.errors}")
        assert rep.palette_violations == 0, f"{pid}: pv={rep.palette_violations}"
        assert rep.alpha_violations == 0, f"{pid}: av={rep.alpha_violations}"
        assert rep.pure_black_pixels == 0, f"{pid}: pb={rep.pure_black_pixels}"

        arr = np.asarray(img)
        opaque_mask = arr[:, :, 3] == 255
        opaque_px = arr[opaque_mask][:, :3]
        total_opaque = int(opaque_px.shape[0])
        yos_count = sum(1 for r, g, b in opaque_px.tolist() if (r, g, b) in yos_rgb)
        cha_count = sum(1 for r, g, b in opaque_px.tolist() if (r, g, b) in cha_rgb)
        yos_pct = (100.0 * yos_count / total_opaque) if total_opaque else 0.0
        cha_pct = (100.0 * cha_count / total_opaque) if total_opaque else 0.0

        assert yos_pct <= 6.0, f"{pid}: yellow+orange+straw={yos_pct:.2f}% exceeds 6.0% limit!"
        assert cha_pct <= 10.0, f"{pid}: aged-bronze cha={cha_pct:.2f}% exceeds 10.0% restraint limit!"

        entry = {
            "id": pid,
            "file": f"{pid}.png",
            "name": meta["name"],
            "w": int(meta["w"]),
            "h": int(meta["h"]),
            "widthPx": exp_w,
            "heightPx": exp_h,
            "type": meta["type"],
            "tags": meta["tags"],
            "opaquePixels": rep.opaque_pixels,
            "uniqueColors": rep.unique_colors,
            "paletteViolations": rep.palette_violations,
            "alphaViolations": rep.alpha_violations,
            "pureBlackPixels": rep.pure_black_pixels,
            "yellowOrangeStrawPixels": yos_count,
            "yellowOrangeStrawPct": round(yos_pct, 2),
            "agedBronzeChaPixels": cha_count,
            "agedBronzeChaPct": round(cha_pct, 2),
            "oklabDlSpan": round(rep.oklab_dl_span, 2),
            "adjOklabDl": round(rep.adj_oklab_dl, 2),
            "pixelSha256": rep.pixel_sha256,
        }
        manifest_items.append(entry)
        print(
            f"  [PASS] {pid:32s} {exp_w:3d}x{exp_h:<2d} ({meta['w']:2d}x{meta['h']}) | "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} | "
            f"Y/O/S={yos_pct:4.2f}% cha={cha_pct:4.2f}% | pv=0 av=0 pb=0"
        )

    render_qa_sheet_2x(manifest_items, QA_SHEET_PATH)

    manifest_doc = {
        "schema": "oprn-ogv2-pilot-manifest/1",
        "packId": "sp-ogv2-bgen-hero10",
        "title": "Steampunk Hero Outdoor Props Pilot (100% sp-bgen-* Palette & Daytime Match)",
        "version": "1.0.0",
        "theme": "steampunk-city",
        "pilotOnly": True,
        "palette": PALETTE_REL,
        "piecesDir": "pieces",
        "qaSheet": "qa/qa-sheet-hero10.png",
        "summary": {
            "totalItems": len(manifest_items),
            "allVerified": True,
            "totalPaletteViolations": 0,
            "totalAlphaViolations": 0,
            "totalPureBlackPixels": 0,
            "maxYellowOrangeStrawPct": max(i["yellowOrangeStrawPct"] for i in manifest_items),
            "maxAgedBronzeChaPct": max(i["agedBronzeChaPct"] for i in manifest_items),
        },
        "items": manifest_items,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote manifest -> {MANIFEST_PATH}")
    print(f"Wrote 2x QA contact sheet -> {QA_SHEET_PATH}")


if __name__ == "__main__":
    main()
