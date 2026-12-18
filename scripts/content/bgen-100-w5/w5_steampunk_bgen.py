#!/usr/bin/env python3
"""Wave-5 Steampunk City Modular Building Kit (`steampunk-city-bgen-v1`).

Authors 30 crisp 16px-grid 3/4 Victorian-steampunk architectural parts locked 100%
to `harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`) and assembles
6 diverse L/XL landmarks across 6 distinct topologies:
  1. `sp-bgen-clockwork-parliament-spire` (`asymmetric_tower_l`, XL 15x12)
  2. `sp-bgen-steam-station-arcade` (`arcade_hall`, XL 15x10)
  3. `sp-bgen-airship-gantry-skybridge` (`skybridge_twin`, L 14x10)
  4. `sp-bgen-boiler-foundry-courtyard` (`courtyard_u`, L 14x10)
  5. `sp-bgen-crystal-exhibition-portico` (`cruciform_portico`, L 14x10)
  6. `sp-bgen-victorian-pub-hotel` (`canopy_annex`, L 12x9)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
BGEN_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(BGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(BGEN_ROOT))

from building_gen.assemble import load_and_assemble_kit
from building_gen.pack import build_modular_store_pack
from building_gen.palette import TILE_SIZE, LoadedPalette, load_palette
from building_gen.sheet import render_qa_sheets

PALETTE_REL = "../../../harness/building-gen/palettes/fable-city.json"
PALETTE_PATH = BGEN_ROOT / "palettes" / "fable-city.json"
OUT_ROOT = REPO_ROOT / "tiledata" / "steampunk-city" / "bgen-v1"
PARTS_DIR = OUT_ROOT / "parts"
KIT_JSON = OUT_ROOT / "kit.json"

RGB = tuple[int, int, int]


def _h2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class Canvas:
    """Deterministic RGBA pixel buffer strictly locked to `fable-city.json`."""

    def __init__(self, tw: int, th: int, pal: LoadedPalette) -> None:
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

    def px(self, x: int, y: int, rgb: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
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

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")


# ---------------------------------------------------------------------------
# Surface Material Shaders (Zero interior dark0 grid wallpaper)
# ---------------------------------------------------------------------------


def slate_mansard_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 11) -> RGB:
    """Indigo-slate fishscale mansard shingles (`kawara[1..7]`, zero `kawara[0]` interior grid)."""
    kw = cv.r["kawara"]
    tl = cv.r["tile"]
    row = y // 4
    cy = y % 4
    stag = (row % 2) * 2
    sx = (x + stag) % 4
    h = _h2((x + stag) // 4, row, seed)

    if tone > 0:  # Sunlit West slope
        if cy == 3 or sx == 3:
            return kw[3] if cy < 3 else kw[2]
        if cy == 0 and sx in (0, 1) and h % 5 == 0:
            return kw[7]
        return kw[6] if sx in (0, 1) else kw[5]
    if tone < 0:  # Shaded East slope
        if cy == 3 or sx == 3:
            return kw[1]
        if cy == 0 and sx == 0 and h % 6 == 0:
            return kw[4]
        return kw[3] if sx in (0, 1) else kw[2]
    # Front slope
    if sx == 3 or (cy == 3 and sx == 2):
        return kw[1]
    if cy == 3:
        return kw[3]
    if cy == 0 and sx in (0, 1) and h % 13 == 0:
        return tl[6]
    if h % 5 == 0:
        return kw[4] if sx in (0, 1) else kw[3]
    return kw[5] if sx in (0, 1) else kw[4]


def crystal_glass_px(cv: Canvas, x: int, y: int, tone: int = 0) -> RGB:
    """Vaulted iron-and-glass Crystal Palace pane shader (`glass[1..6]` + `steel[2..5]` ribs)."""
    gl = cv.r["glass"]
    st = cv.r["steel"]
    gx = x % 8
    gy = y % 8
    if gx == 0:
        return st[5] if tone >= 0 else st[3]
    if gx == 7:
        return st[2]
    if gy == 0:
        return st[4] if tone >= 0 else st[2]
    diag = (gx + gy) % 9
    if tone > 0:
        return gl[6] if diag in (2, 3) else (gl[5] if gy < 4 else gl[4])
    if tone < 0:
        return gl[4] if diag == 2 else (gl[2] if gy < 4 else gl[1])
    if diag in (2, 3):
        return gl[6] if gy < 5 else gl[5]
    return gl[4] if gy < 4 else gl[3]


def flemish_brick_px(cv: Canvas, x: int, y: int, seed: int = 23) -> RGB:
    """Warm Victorian Flemish-bond red brick (`brick[1..6]`, `aka[2..6]`, mortar `stone[3..4]`)."""
    br = cv.r["brick"]
    ak = cv.r["aka"]
    st = cv.r["stone"]
    row = y // 4
    cy = y % 4
    # Alternate stretcher (8px) + header (4px) pattern
    period = 12
    off = (row % 2) * 6
    bx = (x + off) % period
    b_idx = (x + off) // period
    h = _h2(b_idx * 3 + (0 if bx < 8 else 1), row, seed)

    if cy == 3:
        return st[3] if (x + row) % 3 == 0 else br[2]
    if bx in (7, 11):
        return br[2] if cy > 0 else st[3]
    is_header = bx >= 8
    if is_header:
        base = br[3] if h % 2 == 0 else ak[3]
        hi = br[5] if h % 2 == 0 else ak[5]
    else:
        pick = h % 5
        base = (br[4], ak[4], br[5], ak[3], br[3])[pick]
        hi = (br[6], ak[6], br[6], ak[5], br[5])[pick]
    if cy == 0:
        return hi
    if cy == 2 and h % 3 == 0:
        return br[3]
    return base


def paint_brass_ridge_and_eave(cv: Canvas, x0: int, x1: int, y_ridge: int, y_eave: int) -> None:
    """Paint ornate brass filigree cresting at `y_ridge` and verdigris-copper eave cornice at `y_eave`."""
    yl = cv.r["yellow"]
    og = cv.r["orange"]
    tl = cv.r["teal"]
    st = cv.r["steel"]
    for x in range(x0, x1 + 1):
        if x % 4 == 1:
            cv.px(x, y_ridge - 1, yl[4])
        elif x % 4 == 2:
            cv.px(x, y_ridge - 1, og[3])
        cv.px(x, y_ridge, yl[5] if x % 2 == 0 else yl[4])
        cv.px(x, y_ridge + 1, og[3] if x % 3 else yl[2])
        cv.px(x, y_ridge + 2, st[2])
        # Verdigris copper eave + dark iron drip shadow
        cv.px(x, y_eave - 3, tl[4] if x % 2 == 0 else tl[3])
        cv.px(x, y_eave - 2, tl[2])
        cv.px(x, y_eave - 1, yl[3] if x % 4 in (1, 2) else og[2])
        cv.px(x, y_eave, st[1])


def paint_stone_quoins(cv: Canvas, side: str, y0: int, y1: int) -> None:
    """Dressed Bath-stone corner quoins on left (`x=2..5`) or right (`x=10..13`)."""
    st = cv.r["stone"]
    cr = cv.r["cream"]
    for y in range(y0, y1 + 1):
        blk = (y - y0) // 6
        by = (y - y0) % 6
        long_q = (blk % 2 == 0)
        if side == "l":
            qx1 = 6 if long_q else 4
            for x in range(2, qx1 + 1):
                if x == 2:
                    col = st[1]
                elif by == 0:
                    col = cr[5]
                elif by == 5:
                    col = st[2]
                else:
                    col = cr[4] if x <= 4 else st[5]
                cv.px(x, y, col)
        else:
            qx0 = 9 if long_q else 11
            for x in range(qx0, 14):
                if x == 13:
                    col = st[1]
                elif by == 0:
                    col = st[5]
                elif by == 5:
                    col = st[1]
                else:
                    col = st[4] if x < 12 else st[3]
                cv.px(x, y, col)


def paint_dark_iron_plinth(cv: Canvas, x0: int, x1: int, h: int) -> None:
    """Dark basalt & riveted cast-iron grounded plinth (`botLum ~ 45 <= 95` for P8)."""
    pv = cv.r["pavement"]
    st = cv.r["steel"]
    yl = cv.r["yellow"]
    cv.hline(x0, x1, h - 6, st[4])
    cv.hline(x0, x1, h - 5, pv[2])
    for y in range(h - 4, h - 1):
        for x in range(x0, x1 + 1):
            joint = ((x + (y % 2) * 4) % 8 == 0)
            col = pv[0] if joint else (pv[2] if y == h - 4 else pv[1])
            if y == h - 3 and x % 6 == 3:
                col = yl[2]  # subtle bronze rivet stud
            cv.px(x, y, col)
    cv.hline(x0, x1, h - 1, st[0])
    if x0 > 0:
        cv.vline(x0, h - 6, h - 1, st[0])
    if x1 < cv.w - 1:
        cv.vline(x1, h - 6, h - 1, st[0])


# ---------------------------------------------------------------------------
# Part Builders (30 Parts)
# ---------------------------------------------------------------------------


def make_mansard_roof_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    out: list[tuple[dict[str, Any], Image.Image]] = []
    yl, og, tl, st = pal.ramps["yellow"], pal.ramps["orange"], pal.ramps["teal"], pal.ramps["steel"]

    # 1. sp_roof_mansard_l (2x3 = 32x48, hip_34 with >=26px vertical side eave at x=0)
    cv_l = Canvas(2, 3, pal)
    for y in range(4, 48):
        # Upper diagonal bevel y=4..11 steps from x=8 down to x=0; y=12..47 spans x=0..31 (36px side eave!)
        x_left = max(0, 12 - y)
        hip_x = min(30, 8 + (y - 4) // 2)
        for x in range(x_left, 32):
            if x < hip_x:
                col = slate_mansard_px(cv_l, x, y, tone=1, seed=11)
            elif x == hip_x:
                col = yl[4] if y % 3 else og[3]
            elif x == hip_x + 1:
                col = tl[3]
            else:
                col = slate_mansard_px(cv_l, x, y, tone=0, seed=11)
            if x == x_left:
                col = st[1]
            cv_l.px(x, y, col)
    paint_brass_ridge_and_eave(cv_l, 10, 31, 5, 47)
    cv_l.hline(0, 31, 46, tl[2])
    cv_l.hline(0, 31, 47, st[1])
    # Brass corner finial at hip peak (x=9..11, y=1..5)
    cv_l.vline(10, 1, 4, yl[5])
    cv_l.rect(9, 3, 11, 4, og[3])
    out.append(({
        "id": "sp_roof_mansard_l",
        "name": "스팀펑크 슬레이트·황동 맨사드 우진각 좌측",
        "role": "roof_left",
        "w": 2,
        "h": 3,
        "projection": "hip_34",
        "minSideEavePx": 26,
    }, cv_l.to_image()))

    # 2 & 3. sp_roof_mansard_mA & mB (1x3 = 16x48, 0px left/right alpha mismatch)
    for var in ("A", "B"):
        cv_m = Canvas(1, 3, pal)
        for y in range(5, 48):
            for x in range(16):
                cv_m.px(x, y, slate_mansard_px(cv_m, x, y, tone=0, seed=17 if var == "A" else 29))
        paint_brass_ridge_and_eave(cv_m, 0, 15, 5, 47)
        if var == "B":
            # Projecting brass bullseye dormer window in lower mansard slope (x=3..12, y=20..38)
            cv_m.rect(3, 22, 12, 37, st[2])
            cv_m.rect(4, 21, 11, 23, tl[4])
            cv_m.hline(5, 10, 20, yl[5])
            cv_m.px(7, 18, yl[5])
            cv_m.px(7, 19, og[3])
            cv_m.rect(4, 24, 11, 36, yl[3])
            cv_m.rect(5, 25, 10, 35, yl[5])
            cv_m.hline(5, 10, 30, og[2])
            cv_m.vline(7, 25, 35, og[2])
            cv_m.hline(3, 12, 37, st[4])
        out.append(({
            "id": f"sp_roof_mansard_m{var}",
            "name": f"스팀펑크 슬레이트 맨사드 중앙 {var}",
            "role": "roof_mid",
            "w": 1,
            "h": 3,
        }, cv_m.to_image()))

    # 4. sp_roof_mansard_r (2x3 = 32x48, hip_34 with >=26px vertical side eave at x=31)
    cv_r = Canvas(2, 3, pal)
    for y in range(4, 48):
        x_right = min(31, 19 + y)
        hip_x = max(1, 23 - (y - 4) // 2)
        for x in range(0, x_right + 1):
            if x > hip_x:
                col = slate_mansard_px(cv_r, x, y, tone=-1, seed=13)
            elif x == hip_x:
                col = og[3]
            elif x == hip_x - 1:
                col = tl[2]
            else:
                col = slate_mansard_px(cv_r, x, y, tone=0, seed=13)
            if x == x_right:
                col = st[1]
            cv_r.px(x, y, col)
    paint_brass_ridge_and_eave(cv_r, 0, 21, 5, 47)
    cv_r.hline(0, 31, 46, tl[2])
    cv_r.hline(0, 31, 47, st[1])
    cv_r.vline(21, 1, 4, yl[4])
    cv_r.rect(20, 3, 22, 4, og[2])
    out.append(({
        "id": "sp_roof_mansard_r",
        "name": "스팀펑크 슬레이트·황동 맨사드 우진각 우측",
        "role": "roof_right",
        "w": 2,
        "h": 3,
        "projection": "hip_34",
        "minSideEavePx": 26,
    }, cv_r.to_image()))

    return out


def make_crystal_roof_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """3/4 Vaulted Iron-and-Glass Crystal Roof (`sp_roof_crystal_l`, `mA`, `r`)."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    yl, og, st, gl = pal.ramps["yellow"], pal.ramps["orange"], pal.ramps["steel"], pal.ramps["glass"]

    # 5. sp_roof_crystal_l (2x3)
    cv_l = Canvas(2, 3, pal)
    for y in range(5, 48):
        x_left = max(0, 13 - y)
        hip_x = min(30, 9 + (y - 5) // 2)
        for x in range(x_left, 32):
            if x < hip_x:
                col = crystal_glass_px(cv_l, x, y, tone=1)
            elif x in (hip_x, hip_x + 1):
                col = yl[4] if x == hip_x else st[3]
            else:
                col = crystal_glass_px(cv_l, x, y, tone=0)
            if x == x_left:
                col = st[1]
            cv_l.px(x, y, col)
    paint_brass_ridge_and_eave(cv_l, 10, 31, 5, 47)
    cv_l.hline(0, 31, 46, st[3])
    cv_l.hline(0, 31, 47, st[1])
    out.append(({
        "id": "sp_roof_crystal_l",
        "name": "수정궁 주철·유리 볼트지붕 좌측",
        "role": "roof_left",
        "w": 2,
        "h": 3,
        "projection": "hip_34",
        "minSideEavePx": 26,
    }, cv_l.to_image()))

    # 6. sp_roof_crystal_mA (1x3)
    cv_m = Canvas(1, 3, pal)
    for y in range(5, 48):
        for x in range(16):
            cv_m.px(x, y, crystal_glass_px(cv_m, x, y, tone=0))
    # Raised clerestory glass ridge lantern
    cv_m.rect(0, 8, 15, 13, gl[5])
    for x in range(0, 16, 4):
        cv_m.vline(x, 8, 13, yl[3])
    paint_brass_ridge_and_eave(cv_m, 0, 15, 5, 47)
    out.append(({
        "id": "sp_roof_crystal_mA",
        "name": "수정궁 주철·유리 볼트지붕 중앙",
        "role": "roof_mid",
        "w": 1,
        "h": 3,
    }, cv_m.to_image()))

    # 7. sp_roof_crystal_r (2x3)
    cv_r = Canvas(2, 3, pal)
    for y in range(5, 48):
        x_right = min(31, 18 + y)
        hip_x = max(1, 22 - (y - 5) // 2)
        for x in range(0, x_right + 1):
            if x > hip_x:
                col = crystal_glass_px(cv_r, x, y, tone=-1)
            elif x in (hip_x, hip_x - 1):
                col = og[3] if x == hip_x else st[2]
            else:
                col = crystal_glass_px(cv_r, x, y, tone=0)
            if x == x_right:
                col = st[1]
            cv_r.px(x, y, col)
    paint_brass_ridge_and_eave(cv_r, 0, 21, 5, 47)
    cv_r.hline(0, 31, 46, st[3])
    cv_r.hline(0, 31, 47, st[1])
    out.append(({
        "id": "sp_roof_crystal_r",
        "name": "수정궁 주철·유리 볼트지붕 우측",
        "role": "roof_right",
        "w": 2,
        "h": 3,
        "projection": "hip_34",
        "minSideEavePx": 26,
    }, cv_r.to_image()))

    return out


def make_gable_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Cross-gable valley (`^`), repeatable slope, and clockwork front pediment (`4w`)."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    yl, og, tl, st, cr = (
        pal.ramps["yellow"],
        pal.ramps["orange"],
        pal.ramps["teal"],
        pal.ramps["steel"],
        pal.ramps["cream"],
    )

    # 8. sp_gable_valley_4w (4x2 = 64x32): top corners transparent above '^' line, left sunlit > right shaded
    cv_v = Canvas(4, 2, pal)
    for y in range(32):
        # '^' fold starts at center (x=31..32, y=0) and opens to full width (x=2..61) by y=18
        half_span = min(30, 3 + int(y * 1.6))
        xl = max(2, 32 - half_span)
        xr = min(61, 31 + half_span)
        for x in range(xl, xr + 1):
            if x in (31, 32):
                col = yl[5] if x == 31 else og[3]
            elif x in (xl, xr):
                col = tl[4] if x == xl else st[2]
            elif x < 31:
                col = slate_mansard_px(cv_v, x + y // 2, y, tone=1, seed=31)
            else:
                col = slate_mansard_px(cv_v, x - y // 2, y, tone=-1, seed=31)
            cv_v.px(x, y, col)
    out.append(({
        "id": "sp_gable_valley_4w",
        "name": "스팀펑크 4칸 박공 골(^) 결합",
        "role": "gable_valley",
        "w": 4,
        "h": 2,
    }, cv_v.to_image()))

    # 9. sp_gable_slope_4w (4x1 = 64x16): x=2..61 opaque on ALL rows y=0..15 (P3b 0 mismatch!)
    cv_s = Canvas(4, 1, pal)
    for y in range(16):
        for x in range(2, 62):
            if x in (31, 32):
                col = yl[5] if x == 31 else og[3]
            elif x in (2, 3):
                col = st[1] if x == 2 else tl[4]
            elif x in (60, 61):
                col = tl[2] if x == 60 else st[1]
            elif x < 31:
                col = slate_mansard_px(cv_s, x + y // 2, y, tone=1, seed=37)
            else:
                col = slate_mansard_px(cv_s, x - y // 2, y, tone=-1, seed=37)
            cv_s.px(x, y, col)
    out.append(({
        "id": "sp_gable_slope_4w",
        "name": "스팀펑크 4칸 박공 사선 슬레이트 사면",
        "role": "gable_slope",
        "w": 4,
        "h": 1,
    }, cv_s.to_image()))

    # 10. sp_gable_clock_4w (4x2 = 64x32): Brass gear & Westminster clock gable pediment
    cv_f = Canvas(4, 2, pal)
    for y in range(32):
        # Upper outer roof slopes on sides, brick+stone triangular tympanum inside
        ridge_half = min(30, 4 + int(y * 1.15))
        for x in range(2, 62):
            dist = abs(x - 31.5)
            if dist <= ridge_half - 4:
                col = flemish_brick_px(cv_f, x, y, seed=41)
            elif dist <= ridge_half:
                col = yl[5] if x < 32 else og[3]
            else:
                col = slate_mansard_px(cv_f, x, y, tone=1 if x < 32 else -1, seed=43)
            if x in (2, 61):
                col = st[1]
            cv_f.px(x, y, col)
    # Stone cornice base at bottom of gable
    cv_f.rect(2, 28, 61, 31, st[3])
    cv_f.hline(3, 60, 28, cr[4])
    cv_f.hline(2, 61, 31, st[1])
    # Central Brass Clock Dial (cx=31.5, cy=18, r=8.5) + flanking brass cogs
    cv_f.disc(17, 20, 4.2, 4.2, og[2])
    cv_f.disc(46, 20, 4.2, 4.2, og[2])
    cv_f.disc(17, 20, 2.5, 2.5, yl[3])
    cv_f.disc(46, 20, 2.5, 2.5, yl[3])
    cv_f.disc(31.5, 18, 8.5, 8.5, og[2])
    cv_f.disc(31.5, 18, 7.2, 7.2, yl[4])
    cv_f.disc(31.5, 18, 5.6, 5.6, cr[6])
    # Clock hands (10:10 silhouette) + cardinal hour pips
    cv_f.vline(31, 13, 18, st[0])
    cv_f.hline(31, 35, 18, st[0])
    for hx, hy in ((31, 13), (36, 18), (31, 23), (26, 18)):
        cv_f.px(hx, hy, og[1])
    # Finial spike at apex
    cv_f.vline(31, 0, 4, yl[5])
    cv_f.vline(32, 1, 4, og[3])
    out.append(({
        "id": "sp_gable_clock_4w",
        "name": "스팀펑크 4칸 황동 시계·태엽 박공 정면",
        "role": "gable_front",
        "w": 4,
        "h": 2,
    }, cv_f.to_image()))

    # 10b. sp_gable_valley_3w (3x2 = 48x32): Compact 3-tile '^' valley join for town shop wings
    cv_v3 = Canvas(3, 2, pal)
    for y in range(32):
        half_span = min(22, 2 + int(y * 1.25))
        xl = max(2, 24 - half_span)
        xr = min(45, 23 + half_span)
        for x in range(xl, xr + 1):
            if x in (23, 24):
                col = yl[5] if x == 23 else og[3]
            elif x in (xl, xr):
                col = tl[4] if x == xl else st[2]
            elif x < 23:
                col = slate_mansard_px(cv_v3, x + y // 2, y, tone=1, seed=45)
            else:
                col = slate_mansard_px(cv_v3, x - y // 2, y, tone=-1, seed=45)
            cv_v3.px(x, y, col)
    out.append(({
        "id": "sp_gable_valley_3w",
        "name": "스팀펑크 3칸 상점 박공 골(^) 결합",
        "role": "gable_valley",
        "w": 3,
        "h": 2,
    }, cv_v3.to_image()))

    # 10c. sp_gable_shop_3w (3x2 = 48x32): Compact 3-tile brass gear & bullseye dormer shop gable
    cv_f3 = Canvas(3, 2, pal)
    for y in range(32):
        ridge_half = min(22, 3 + int(y * 0.9))
        for x in range(2, 46):
            dist = abs(x - 23.5)
            if dist <= ridge_half - 4:
                col = flemish_brick_px(cv_f3, x, y, seed=47)
            elif dist <= ridge_half:
                col = yl[5] if x < 24 else og[3]
            else:
                col = slate_mansard_px(cv_f3, x, y, tone=1 if x < 24 else -1, seed=49)
            if x in (2, 45):
                col = st[1]
            cv_f3.px(x, y, col)
    cv_f3.rect(2, 28, 45, 31, st[3])
    cv_f3.hline(3, 44, 28, cr[4])
    cv_f3.hline(2, 45, 31, st[1])
    cv_f3.disc(23.5, 18, 6.2, 6.2, og[2])
    cv_f3.disc(23.5, 18, 4.8, 4.8, yl[4])
    cv_f3.disc(23.5, 18, 3.2, 3.2, pal.ramps["glass"][5])
    cv_f3.vline(23, 14, 22, yl[3])
    cv_f3.hline(19, 28, 18, yl[3])
    cv_f3.vline(23, 0, 4, yl[5])
    out.append(({
        "id": "sp_gable_shop_3w",
        "name": "스팀펑크 3칸 황동 기어·원형창 상점 박공",
        "role": "gable_front",
        "w": 3,
        "h": 2,
    }, cv_f3.to_image()))

    return out


def make_wall_and_band_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Victorian Flemish-brick 2F walls, grounded rusticated 1F plinth walls, and riveted iron bands."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    st, yl, og, tl, cr = (
        pal.ramps["steel"],
        pal.ramps["yellow"],
        pal.ramps["orange"],
        pal.ramps["teal"],
        pal.ramps["cream"],
    )

    # 11-14. 2F Brick walls: l, mA, mB, r (1x2 = 16x32)
    for tag, role, x0, x1, seed in (
        ("l", "wall_left", 2, 15, 51),
        ("mA", "wall_mid", 0, 15, 53),
        ("mB", "wall_mid", 0, 15, 59),
        ("r", "wall_right", 0, 13, 61),
    ):
        cv = Canvas(1, 2, pal)
        for y in range(32):
            for x in range(x0, x1 + 1):
                cv.px(x, y, flemish_brick_px(cv, x, y, seed=seed))
        if tag == "l":
            paint_stone_quoins(cv, "l", 0, 31)
        elif tag == "r":
            paint_stone_quoins(cv, "r", 0, 31)
        elif tag == "mA":
            # Subtle dressed stone pilaster strip along x=0..1 for bay rhythm
            cv.vline(0, 0, 31, cr[3])
            cv.vline(1, 0, 31, pal.ramps["stone"][3])
        elif tag == "mB":
            # Vertical copper steam riser pipe + brass flange collars + iron louver
            cv.rect(6, 0, 9, 31, og[2])
            cv.vline(6, 0, 31, og[4])
            cv.vline(7, 0, 31, yl[4])
            cv.vline(9, 0, 31, pal.ramps["brick"][1])
            for fy in (6, 18, 28):
                cv.rect(5, fy, 10, fy + 1, yl[4])
                cv.hline(5, 10, fy + 2, og[1])
        out.append(({
            "id": f"sp_wall_brick_{tag}",
            "name": f"빅토리아 적벽돌 2층 외벽 ({tag})",
            "role": role,
            "w": 1,
            "h": 2,
        }, cv.to_image()))

    # 15-17. 1F Grounded Plinth walls: l, mA, r (1x2 = 16x32, grounded: True)
    stone = pal.ramps["stone"]
    for tag, role, x0, x1 in (
        ("l", "wall_left", 2, 15),
        ("mA", "wall_mid", 0, 15),
        ("r", "wall_right", 0, 13),
    ):
        cv = Canvas(1, 2, pal)
        for y in range(0, 26):
            blk_row = y // 5
            by = y % 5
            stag = (blk_row % 2) * 4
            for x in range(x0, x1 + 1):
                if y < 12:
                    col = flemish_brick_px(cv, x, y, seed=71)
                elif y == 12:
                    col = cr[4]
                else:
                    joint = ((x + stag) % 8 == 0) or (by == 4)
                    col = stone[2] if joint else (stone[5] if by == 0 else stone[4])
                cv.px(x, y, col)
        if tag == "l":
            paint_stone_quoins(cv, "l", 0, 25)
        elif tag == "r":
            paint_stone_quoins(cv, "r", 0, 25)
        elif tag == "mA":
            # Brass pressure gauge & iron vent grille on rusticated lower wall
            cv.rect(4, 15, 11, 22, st[1])
            for gy in (16, 18, 20):
                cv.hline(5, 10, gy, st[3])
            cv.disc(7.5, 6.5, 3.2, 3.2, yl[4])
            cv.disc(7.5, 6.5, 1.8, 1.8, cr[6])
            cv.px(7, 6, st[0])
        paint_dark_iron_plinth(cv, x0, x1, 32)
        out.append(({
            "id": f"sp_wall_plinth_{tag}",
            "name": f"빅토리아 주철·현무암 주초석 1층 외벽 ({tag})",
            "role": role,
            "w": 1,
            "h": 2,
            "grounded": True,
        }, cv.to_image()))

    # 18-20. Riveted Cast-Iron Girder & Brass Dentil Band: l, m, r (1x1 = 16x16)
    for tag, role, x0, x1 in (
        ("l", "band_left", 2, 15),
        ("m", "band_mid", 0, 15),
        ("r", "band_right", 0, 13),
    ):
        cv = Canvas(1, 1, pal)
        for x in range(x0, x1 + 1):
            cv.px(x, 0, cr[4])
            cv.px(x, 1, stone[4])
            cv.px(x, 2, st[5])
            cv.px(x, 3, st[3])
            for y in range(4, 11):
                cv.px(x, y, st[2] if y % 2 == 0 else st[3])
            if x % 4 == 2:
                cv.px(x, 6, yl[4])
                cv.px(x, 7, og[2])
            cv.px(x, 11, tl[3] if x % 2 == 0 else tl[2])
            cv.px(x, 12, yl[3] if x % 3 != 0 else og[2])
            cv.px(x, 13, st[1])
            cv.px(x, 14, flemish_brick_px(cv, x, 14, seed=79))
            cv.px(x, 15, flemish_brick_px(cv, x, 15, seed=79))
        if tag == "l":
            cv.vline(2, 0, 15, st[1])
        elif tag == "r":
            cv.vline(13, 0, 15, st[1])
        out.append(({
            "id": f"sp_band_rivet_{tag}",
            "name": f"리벳 주철·황동 층간 거더 코니스 ({tag})",
            "role": role,
            "w": 1,
            "h": 1,
        }, cv.to_image()))

    return out


def make_openings_and_portals(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Windows, monumental brass arch portal, mahogany pub canopy, concourse arcade, skybridge."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    st = pal.ramps["steel"]
    stone = pal.ramps["stone"]
    cr = pal.ramps["cream"]
    yl = pal.ramps["yellow"]
    og = pal.ramps["orange"]
    tl = pal.ramps["teal"]
    gl = pal.ramps["glass"]
    wd = pal.ramps["wood"]
    dw = pal.ramps["darkwood"]
    fw = pal.ramps["floorwood"]
    pv = pal.ramps["pavement"]

    # 21. sp_win_arch_brass (2x2 = 32x32): Twin arched brass-mullion windows
    cv_w2 = Canvas(2, 2, pal)
    for wx0 in (3, 17):
        # Dressed stone archivolt + jambs
        cv_w2.rect(wx0, 6, wx0 + 11, 27, stone[4])
        cv_w2.disc(wx0 + 5.5, 7.5, 6.0, 5.5, cr[4])
        cv_w2.disc(wx0 + 5.5, 8.0, 4.5, 4.2, st[1])
        cv_w2.rect(wx0 + 2, 8, wx0 + 9, 26, st[1])
        # Warm amber gaslit panes below + sky reflection above
        for py in range(6, 26):
            for px in range(wx0 + 2, wx0 + 10):
                if py < 10 and ((px - (wx0 + 5.5)) / 4.2) ** 2 + ((py - 8.5) / 3.8) ** 2 > 1.0:
                    continue
                pane_col = gl[4] if py < 12 else (yl[5] if (px + py) % 5 == 0 else (yl[4] if py < 20 else og[4]))
                cv_w2.px(px, py, pane_col)
        # Brass mullions & keystone
        cv_w2.vline(wx0 + 5, 5, 25, yl[3])
        cv_w2.hline(wx0 + 2, wx0 + 9, 14, yl[3])
        cv_w2.hline(wx0 + 2, wx0 + 9, 20, og[2])
        cv_w2.rect(wx0 + 5, 2, wx0 + 6, 4, cr[5])
    # Shared projecting stone sill + brass window guard rail
    cv_w2.rect(2, 26, 29, 28, cr[4])
    cv_w2.hline(2, 29, 29, stone[2])
    cv_w2.hline(3, 28, 24, yl[4])
    out.append(({
        "id": "sp_win_arch_brass",
        "name": "빅토리아 쌍아치 황동창살 가스등 창문",
        "role": "window",
        "w": 2,
        "h": 2,
    }, cv_w2.to_image()))

    # 22. sp_portal_brass_arch (4x3 = 64x48, grand_portal, grounded: True, 2px outer margin safe)
    cv_gp = Canvas(4, 3, pal)
    for y in range(48):
        for x in range(2, 62):
            cv_gp.px(x, y, flemish_brick_px(cv_gp, x, y, seed=83))
    # Dressed Bath-stone monumental surround + pediment cornice
    cv_gp.rect(4, 2, 59, 6, cr[4])
    cv_gp.hline(4, 59, 2, cr[6])
    cv_gp.hline(4, 59, 6, stone[2])
    cv_gp.rect(6, 7, 15, 42, stone[4])
    cv_gp.rect(48, 7, 57, 42, stone[4])
    # Grand semicircular iron & brass gear arch (cx=31.5, cy=22, rx=17, ry=14)
    cv_gp.disc(31.5, 22, 18.0, 14.5, cr[4])
    cv_gp.disc(31.5, 22, 15.5, 12.5, yl[3])
    cv_gp.disc(31.5, 22, 13.5, 10.8, dw[1])
    cv_gp.rect(18, 22, 45, 45, dw[1])
    # Brass radial gear-wheel transom inside upper arch (y=11..22)
    cv_gp.disc(31.5, 21, 9.0, 7.5, yl[4])
    cv_gp.disc(31.5, 21, 6.5, 5.2, gl[4])
    cv_gp.disc(31.5, 21, 3.0, 2.5, yl[5])
    for rx_off in (-8, -4, 0, 4, 8):
        cv_gp.vline(31 + rx_off, 13, 22, yl[3])
    cv_gp.hline(17, 46, 22, yl[4])
    cv_gp.hline(17, 46, 23, og[2])
    # Heavy panelled oak & brass double doors (x=19..44, y=24..44)
    cv_gp.rect(19, 24, 44, 44, wd[3])
    cv_gp.vline(31, 24, 44, dw[0])
    cv_gp.vline(32, 24, 44, wd[5])
    for dx0 in (21, 34):
        cv_gp.rect(dx0, 26, dx0 + 8, 33, yl[4])
        cv_gp.rect(dx0 + 1, 27, dx0 + 7, 32, yl[5])
        cv_gp.rect(dx0, 35, dx0 + 8, 42, wd[2])
        cv_gp.rect(dx0 + 1, 36, dx0 + 7, 41, wd[4])
    cv_gp.px(29, 35, yl[5])
    cv_gp.px(34, 35, yl[5])
    # Flanking glowing brass gas-lanterns + non-text brass cog signboard plaque at (x=48..60, y=10..18)
    for lx in (10, 52):
        cv_gp.rect(lx - 2, 19, lx + 2, 25, yl[5])
        cv_gp.rect(lx - 1, 20, lx + 1, 24, cr[6])
        cv_gp.hline(lx - 3, lx + 3, 18, st[1])
        cv_gp.hline(lx - 2, lx + 2, 26, og[2])
    # Non-text brass cogwheel signboard plaque at dx=3, dy=0..1 (`x=48..61, y=8..16`)
    cv_gp.rect(48, 8, 61, 16, dw[2])
    cv_gp.rect(49, 9, 60, 15, yl[3])
    cv_gp.disc(54.5, 12, 3.0, 2.5, yl[5])
    cv_gp.px(54, 12, dw[1])
    # Grounded dark stone/iron side plinths (`botLum <= 75`) + bright sunlit stone threshold at x=18..45 (C6 safe!)
    paint_dark_iron_plinth(cv_gp, 2, 17, 48)
    paint_dark_iron_plinth(cv_gp, 46, 61, 48)
    cv_gp.rect(18, 44, 45, 45, cr[4])
    cv_gp.rect(18, 46, 45, 47, stone[2])  # L~100 threshold sill -> zero <24 trench above stairs, overall botLum ~ 58 <= 95!
    out.append(({
        "id": "sp_portal_brass_arch",
        "name": "스팀펑크 태엽 장미창·황동 대아치 정문",
        "role": "grand_portal",
        "w": 4,
        "h": 3,
        "grounded": True,
    }, cv_gp.to_image()))

    # 24. sp_canopy_mahogany (4x3 = 64x48, canopy_portal, grounded: True)
    cv_cp = Canvas(4, 3, pal)
    # Top 3/4 sloped verdigris-copper & brass-ribbed canopy roof (y=0..17)
    for y in range(0, 15):
        inset = max(0, (12 - y) // 3)
        for x in range(inset, 64 - inset):
            rib = (x % 8 == 0) or (x in (inset, 63 - inset))
            col = yl[4] if rib else (tl[4] if y < 6 else (tl[3] if y < 11 else tl[2]))
            cv_cp.px(x, y, col)
    # Brass scalloped marquee valance (y=15..18)
    cv_cp.rect(0, 14, 63, 16, yl[4])
    cv_cp.hline(0, 63, 17, og[2])
    for x in range(0, 64):
        if (x % 6) in (1, 2, 3, 4):
            cv_cp.px(x, 18, yl[5] if x % 2 == 0 else og[3])
    # Polished mahogany Victorian pub/hotel storefront (y=19..41) + stone porch deck (y=42..47)
    cv_cp.rect(2, 19, 61, 41, wd[2])
    for px0 in (4, 46):
        # Warm glowing pub bay windows
        cv_cp.rect(px0, 22, px0 + 13, 35, wd[4])
        cv_cp.rect(px0 + 1, 23, px0 + 12, 34, yl[4])
        cv_cp.rect(px0 + 2, 24, px0 + 11, 33, yl[5])
        cv_cp.vline(px0 + 6, 23, 34, wd[2])
        cv_cp.hline(px0 + 1, px0 + 12, 28, wd[2])
    # Central double mahogany tavern doors (x=22..41, y=22..42)
    cv_cp.rect(21, 21, 42, 42, dw[2])
    cv_cp.rect(23, 23, 40, 42, wd[3])
    cv_cp.rect(25, 24, 30, 31, yl[5])
    cv_cp.rect(33, 24, 38, 31, yl[5])
    cv_cp.vline(31, 23, 42, dw[0])
    # Non-text brass gaslamp/chalice signboard plaque at dx=3 (`x=48..60, y=19..25`)
    cv_cp.rect(48, 19, 60, 25, dw[1])
    cv_cp.rect(49, 20, 59, 24, yl[4])
    cv_cp.rect(53, 21, 55, 23, cr[6])
    # Walkable 3/4 porch deck top (y=41..44) + dark grounded plinth (y=45..47, center bright threshold!)
    for y in range(41, 45):
        for x in range(2, 62):
            cv_cp.px(x, y, fw[4] if (x % 4 != 0) else fw[2])
    paint_dark_iron_plinth(cv_cp, 2, 19, 48)
    paint_dark_iron_plinth(cv_cp, 44, 61, 48)
    cv_cp.rect(20, 45, 43, 47, stone[3])
    out.append(({
        "id": "sp_canopy_mahogany",
        "name": "빅토리아 마호가니·청동 돌출 캐노피 현관",
        "role": "canopy_portal",
        "w": 4,
        "h": 3,
        "grounded": True,
    }, cv_cp.to_image()))

    # 25. sp_arcade_concourse (4x2 = 64x32, arcade_bay, grounded: True, 2px outer margin safe)
    cv_ac = Canvas(4, 2, pal)
    # Recessed dark concourse/foundry interior with 3/4 perspective floor (y=20..28)
    cv_ac.rect(2, 0, 61, 27, pv[0])
    for y in range(19, 28):
        for x in range(2, 62):
            chk = ((x + (y - 19) * 2) // 6 + (y - 19) // 3) % 2
            cv_ac.px(x, y, pv[3] if chk == 0 else pv[2])
    # 3/4 Copper Steam Boiler Drum on left arch (`x=9..25, y=11..24`) exposing elliptical top & firebox glow!
    cv_ac.rect(10, 13, 24, 23, og[2])
    cv_ac.hline(10, 24, 14, og[4])
    cv_ac.hline(10, 24, 15, yl[4])
    cv_ac.disc(10, 18, 2.5, 5.0, og[3])
    cv_ac.disc(24, 18, 2.5, 5.0, og[1])
    cv_ac.rect(15, 17, 19, 21, yl[5])  # glowing boiler sight-glass
    # 3/4 Stacked Brass Cargo Crates / Anvil on right arch (`x=38..53, y=14..24`) exposing top lids!
    cv_ac.rect(39, 14, 51, 17, fw[5])  # 3/4 top lid!
    cv_ac.rect(39, 18, 51, 24, wd[3])
    cv_ac.hline(39, 51, 18, yl[3])
    # Cast-iron lacy spandrel arch header + 3 pillars (x=2..7, x=28..35, x=56..61)
    cv_ac.rect(2, 0, 61, 5, st[3])
    cv_ac.hline(2, 61, 0, st[5])
    cv_ac.hline(2, 61, 5, yl[3])
    for px0, px1 in ((2, 7), (28, 35), (56, 61)):
        cv_ac.rect(px0, 5, px1, 26, st[2])
        cv_ac.vline(px0 + 1, 5, 26, st[4])
        cv_ac.vline(px1 - 1, 5, 26, st[1])
        # Diagonal iron knee-braces with brass gear spandrel
        for k in range(1, 6):
            if px1 + k <= 61:
                cv_ac.px(px1 + k, 5 + k, st[3])
                if k == 3:
                    cv_ac.px(px1 + k, 4 + k, yl[4])
            if px0 - k >= 2:
                cv_ac.px(px0 - k, 5 + k, st[3])
                if k == 3:
                    cv_ac.px(px0 - k, 4 + k, yl[4])
    paint_dark_iron_plinth(cv_ac, 2, 61, 32)
    out.append(({
        "id": "sp_arcade_concourse",
        "name": "스팀펑크 1층 개방 주철 아케이드·보일러 홀",
        "role": "arcade_bay",
        "w": 4,
        "h": 2,
        "grounded": True,
    }, cv_ac.to_image()))

    # 26. sp_skybridge_gantry (4x3 = 64x48, skybridge: bottom row >=24px transparent!)
    cv_sb = Canvas(4, 3, pal)
    # 3/4 top iron grating walkway deck (y=3..9) + brass safety railing (y=0..4)
    cv_sb.hline(0, 63, 1, yl[4])
    cv_sb.hline(0, 63, 2, og[2])
    for x in range(0, 64, 6):
        cv_sb.vline(x, 1, 6, yl[3])
    for y in range(4, 10):
        for x in range(0, 64):
            cv_sb.px(x, y, st[4] if (x + y) % 2 == 0 else st[3])
    # Riveted X-braced steel girder truss (y=10..25)
    cv_sb.rect(0, 10, 63, 12, st[5])
    cv_sb.rect(0, 23, 63, 25, st[2])
    for x in range(0, 64):
        bx = x % 16
        cv_sb.px(x, 12 + (bx * 11) // 16, st[4])
        cv_sb.px(x, 23 - (bx * 11) // 16, st[3])
        if bx in (0, 15):
            cv_sb.vline(x, 12, 23, st[4])
            cv_sb.px(x, 11, yl[4])
            cv_sb.px(x, 24, yl[3])
    # Underslung insulated copper steam main pipeline (y=26..31)
    cv_sb.hline(0, 63, 26, og[4])
    cv_sb.hline(0, 63, 27, yl[4])
    cv_sb.rect(0, 28, 63, 29, og[2])
    cv_sb.hline(0, 63, 30, wd[1])
    for fx in (14, 31, 48):
        cv_sb.rect(fx, 25, fx + 2, 31, yl[4])
    # Arched iron piers ONLY at outer edges x=0..7 and x=56..63 -> center 48px (x=8..55) 100% open breezeway!
    for y in range(31, 48):
        w_pier = max(5, 14 - (y - 31) // 2)
        cv_sb.hline(0, w_pier - 1, y, st[2])
        cv_sb.px(w_pier - 1, y, yl[3] if y < 38 else st[4])
        cv_sb.hline(64 - w_pier, 63, y, st[2])
        cv_sb.px(64 - w_pier, y, st[1])
    out.append(({
        "id": "sp_skybridge_gantry",
        "name": "스팀펑크 2층 리벳 철골·증기배관 구름다리",
        "role": "skybridge",
        "w": 4,
        "h": 3,
    }, cv_sb.to_image()))

    # 26b. sp_win_vitrine_shop (2x2 = 32x32): Victorian brass shopfront bay vitrine with aether flasks & cogs
    cv_vt = Canvas(2, 2, pal)
    cv_vt.rect(3, 3, 28, 6, tl[3])
    cv_vt.hline(2, 29, 6, yl[4])
    cv_vt.rect(3, 7, 28, 25, dw[1])
    cv_vt.rect(4, 8, 27, 24, gl[3])
    # Glowing cyan/emerald aether flasks (left pane) & gleaming brass automaton gears/goggles (right pane)
    cv_vt.disc(9.5, 19.5, 3.0, 3.2, tl[5])
    cv_vt.rect(9, 14, 10, 17, cr[6])
    cv_vt.disc(21.5, 18.5, 3.8, 3.8, yl[5])
    cv_vt.disc(21.5, 18.5, 1.8, 1.8, og[3])
    for mx in (3, 15, 28):
        cv_vt.vline(mx, 7, 25, yl[4])
    cv_vt.hline(4, 27, 13, yl[3])
    cv_vt.rect(2, 25, 29, 27, wd[3])
    cv_vt.hline(2, 29, 25, yl[4])
    out.append(({
        "id": "sp_win_vitrine_shop",
        "name": "빅토리아 황동 쇼윈도·에테르 진열창",
        "role": "window",
        "w": 2,
        "h": 2,
    }, cv_vt.to_image()))

    # 26c. sp_arcade_tram_bay (4x2 = 64x32, arcade_bay, grounded: True): Cast-iron depot arch with 3/4 steam-tram cab
    cv_tr = Canvas(4, 2, pal)
    cv_tr.rect(2, 0, 61, 27, pv[0])
    for y in range(19, 28):
        for x in range(2, 62):
            cv_tr.px(x, y, pv[2] if (x + y) % 3 else pv[1])
    # Embedded steel tram rails in 3/4 perspective on left arch (`x=10..25`)
    for rx_rail in (12, 22):
        cv_tr.vline(rx_rail, 20, 27, st[4])
    # 3/4 Crimson & Brass Steam-Tram Cab nose parked inside left arch (`x=10..25, y=8..24`)
    ak = pal.ramps["aka"]
    cv_tr.rect(10, 8, 24, 10, tl[3])
    cv_tr.hline(11, 23, 7, yl[4])
    cv_tr.rect(10, 11, 24, 23, ak[4])
    cv_tr.rect(12, 12, 16, 16, gl[5])
    cv_tr.rect(18, 12, 22, 16, gl[5])
    cv_tr.hline(10, 24, 17, yl[4])
    cv_tr.disc(17, 20, 2.2, 2.2, yl[5])  # glowing brass tram headlamp!
    # Right arch (`x=37..54`): Pressurized brass telegraph accumulator & steam valve bank
    cv_tr.rect(39, 11, 45, 23, yl[4])
    cv_tr.disc(42, 11, 3.0, 1.8, yl[5])
    cv_tr.rect(47, 13, 52, 23, tl[3])
    cv_tr.disc(49.5, 13, 2.5, 1.5, tl[5])
    # Cast-iron lacy spandrel arch header + 3 pillars
    cv_tr.rect(2, 0, 61, 5, st[3])
    cv_tr.hline(2, 61, 0, st[5])
    cv_tr.hline(2, 61, 5, yl[4])
    for px0, px1 in ((2, 7), (28, 35), (56, 61)):
        cv_tr.rect(px0, 5, px1, 26, st[2])
        cv_tr.vline(px0 + 1, 5, 26, st[4])
        for k in range(1, 5):
            if px1 + k <= 61:
                cv_tr.px(px1 + k, 5 + k, yl[3] if k == 2 else st[3])
            if px0 - k >= 2:
                cv_tr.px(px0 - k, 5 + k, yl[3] if k == 2 else st[3])
    paint_dark_iron_plinth(cv_tr, 2, 61, 32)
    out.append(({
        "id": "sp_arcade_tram_bay",
        "name": "스팀펑크 주철 아치 증기전차 차고 베이",
        "role": "arcade_bay",
        "w": 4,
        "h": 2,
        "grounded": True,
    }, cv_tr.to_image()))

    # 26d. sp_addon_telegraph_mast (2x2 = 32x32, prop_addon): Rooftop brass telegraph cross-arm & aether insulator mast
    cv_tm = Canvas(2, 2, pal)
    cv_tm.rect(14, 3, 17, 29, st[3])
    cv_tm.vline(15, 1, 29, yl[4])
    for cy_arm, hw in ((7, 10), (14, 12), (21, 8)):
        cv_tm.rect(15 - hw, cy_arm, 16 + hw, cy_arm + 1, wd[3])
        cv_tm.hline(15 - hw, 16 + hw, cy_arm, yl[4])
        for ix in (15 - hw + 1, 15 - hw // 2, 16 + hw // 2, 16 + hw - 1):
            cv_tm.rect(ix, cy_arm - 2, ix + 1, cy_arm - 1, gl[5])
    cv_tm.rect(10, 27, 21, 31, st[2])
    cv_tm.hline(10, 21, 27, yl[4])
    out.append(({
        "id": "sp_addon_telegraph_mast",
        "name": "증기 전신국 황동 애자 안테나 마스트",
        "role": "prop_addon",
        "w": 2,
        "h": 2,
    }, cv_tm.to_image()))

    return out


def make_towers_chimneys_columns(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Big-Ben clock spire (`pavilion_34`), airship dome (`radial_34`), steam stacks (`P9`), column (`P10`), stair (`C6`)."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    yl = pal.ramps["yellow"]
    og = pal.ramps["orange"]
    tl = pal.ramps["teal"]
    st = pal.ramps["steel"]
    stone = pal.ramps["stone"]
    cr = pal.ramps["cream"]
    pv = pal.ramps["pavement"]
    kw = pal.ramps["kawara"]
    gl = pal.ramps["glass"]

    # 27. sp_tower_bigben_top (4x4 = 64x64, tower_top, projection="pavilion_34", minSideEavePx=14)
    cv_bb = Canvas(4, 4, pal)
    # Golden lightning spire finial (y=0..6)
    cv_bb.vline(31, 0, 6, yl[5])
    cv_bb.vline(32, 1, 6, og[3])
    cv_bb.disc(31.5, 5, 2.5, 2.0, yl[4])
    # Upper 3/4 Pavilion Spire Roof (y=6..38): widens from x=26..37 at y=6 to x=3..60 at y=22,
    # then vertical side eaves x=3..60 from y=22..38 (17px vertical side eave >= 14px!)
    for y in range(6, 39):
        if y < 22:
            half_w = 6 + int((y - 6) * 23 / 16)
        else:
            half_w = 29  # x = 3..60 (w_roof = 58px!)
        xl, xr = 32 - half_w, 31 + half_w
        hip_l = max(xl + 2, 24 - (y - 6) // 2)
        hip_r = min(xr - 2, 39 + (y - 6) // 2)
        for x in range(xl, xr + 1):
            if y in (16, 17):
                col = yl[4] if y == 16 else og[2]  # brass belfry band
            elif x in (xl, xr):
                col = st[1]
            elif x < hip_l:
                col = tl[4] if (x + y) % 3 else tl[5]  # sunlit west copper-slate facet
            elif x == hip_l:
                col = yl[5]
            elif x > hip_r:
                col = kw[2] if (x + y) % 3 else tl[1]  # shaded east facet
            elif x == hip_r:
                col = og[3]
            else:
                col = slate_mansard_px(cv_bb, x, y, tone=0, seed=91)
            cv_bb.px(x, y, col)
    cv_bb.hline(3, 60, 37, yl[4])
    cv_bb.hline(3, 60, 38, st[1])
    # Narrower Illuminated Clockwork Belfry Shaft (y=39..57, x=9..54 -> w_shaft=46px, overhang=58-46=12px >= 8px at shaft_y=49!)
    cv_bb.rect(9, 39, 54, 57, stone[4])
    cv_bb.vline(9, 39, 57, st[1])
    cv_bb.vline(10, 39, 57, cr[5])
    cv_bb.vline(53, 39, 57, stone[2])
    cv_bb.vline(54, 39, 57, st[1])
    # Corner brass colonnettes + grand glowing Westminster clock dial (cx=31.5, cy=48, r=7.5)
    for cx_col in (12, 15, 48, 51):
        cv_bb.vline(cx_col, 40, 56, yl[4])
    cv_bb.disc(31.5, 48, 8.0, 7.5, og[2])
    cv_bb.disc(31.5, 48, 6.8, 6.4, yl[4])
    cv_bb.disc(31.5, 48, 5.2, 5.0, cr[6])
    cv_bb.vline(31, 44, 48, st[0])
    cv_bb.hline(31, 35, 48, st[0])
    # Side perspective clock dial on sunlit West face (`x=11..16, y=43..53`)
    cv_bb.disc(14, 48, 2.2, 5.0, cr[5])
    cv_bb.px(14, 48, st[0])
    # Stepped stone cornice collar at bottom (y=58..63) flaring smoothly from x=9..54 to x=2..61!
    cv_bb.rect(6, 58, 57, 59, cr[4])
    cv_bb.rect(3, 60, 60, 61, stone[4])
    cv_bb.rect(2, 62, 61, 63, yl[3])
    cv_bb.hline(2, 61, 63, st[2])
    out.append(({
        "id": "sp_tower_bigben_top",
        "name": "스팀펑크 빅벤 4면 황동 시계탑 첨탑",
        "role": "tower_top",
        "w": 4,
        "h": 4,
        "projection": "pavilion_34",
        "minSideEavePx": 14,
    }, cv_bb.to_image()))

    # 28. sp_crown_mooring_dome (4x3 = 64x48, crown, projection="radial_34")
    #     Elliptical copper/brass airship mooring dome: xl=6..xr=57 (rx=25.5), outer rim y_bot=31, center curves to y=46 (sag=15px >= 11px!)
    cv_dm = Canvas(4, 3, pal)
    # Brass mooring mast & docking ring at apex (y=0..11)
    cv_dm.disc(31.5, 3.5, 4.0, 2.5, yl[5])
    cv_dm.disc(31.5, 3.5, 2.0, 1.2, gl[5])
    cv_dm.rect(30, 5, 33, 12, yl[4])
    cv_dm.hline(28, 35, 9, og[3])
    # 3/4 Ribbed Verdigris-Copper & Brass Dome + Curved Elliptical Drum Base
    cx_d = 31.5
    for x in range(6, 58):
        nx = (x - cx_d) / 26.0  # -1..+1
        ell = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top = int(round(26 - 15.0 * ell))
        y_eave = int(round(24 + 8.0 * ell))
        y_bot = int(round(30 + 16.0 * ell))
        is_rib = abs((nx * 6.0) - round(nx * 6.0)) < 0.14
        for y in range(y_top, y_bot + 1):
            if y <= y_eave:
                if is_rib or y == y_eave:
                    col = yl[5] if nx < 0 else og[3]
                elif nx < -0.25:
                    col = tl[5] if y < y_top + 6 else tl[4]
                elif nx < 0.25:
                    col = tl[4] if y < y_top + 5 else tl[3]
                else:
                    col = tl[2] if y < y_eave - 3 else tl[1]
            else:
                # Cylindrical riveted brass-and-steel drum curving along 3/4 ellipse
                if y == y_eave + 1:
                    col = yl[4] if nx < 0.2 else og[2]
                elif y >= y_bot - 1:
                    col = st[1]
                elif int((x + 2) // 6) % 2 == 0 and y_eave + 4 <= y <= y_bot - 4:
                    col = yl[5] if nx < 0.1 else gl[4]  # curved porthole lights
                else:
                    col = st[4] if nx < -0.2 else (st[3] if nx < 0.3 else st[2])
            cv_dm.px(x, y, col)
    out.append(({
        "id": "sp_crown_mooring_dome",
        "name": "스팀펑크 비행정 계류 황동·청동 3/4 돔",
        "role": "crown",
        "w": 4,
        "h": 3,
        "projection": "radial_34",
    }, cv_dm.to_image()))

    # 29. sp_chimney_steam_dual (2x2 = 32x32, chimney_topdown — P9: upper 12px maxL>=95 & minL<=50!)
    cv_ch = Canvas(2, 2, pal)
    for sx0 in (3, 17):
        # 3/4 Top-down brass/stone rim `□` (y=2..9) enclosing dark soot flue `■` (y=4..7)
        cv_ch.rect(sx0, 2, sx0 + 11, 9, yl[5])       # bright rim L > 200 >= 95
        cv_ch.rect(sx0 + 1, 3, sx0 + 10, 8, og[3])
        cv_ch.rect(sx0 + 3, 4, sx0 + 8, 7, pv[0])    # dark soot flue L ~ 38 <= 50
        cv_ch.rect(sx0 + 4, 5, sx0 + 7, 6, st[0])    # deep core L ~ 28 <= 50
        # Brick & riveted iron smokestack shaft (y=10..31)
        for y in range(10, 32):
            for x in range(sx0 + 1, sx0 + 11):
                if y in (11, 20):
                    col = yl[4] if x < sx0 + 6 else og[2]
                elif x == sx0 + 1:
                    col = st[1]
                elif x == sx0 + 10:
                    col = st[1]
                elif x < sx0 + 6:
                    col = flemish_brick_px(cv_ch, x, y, seed=97)
                else:
                    col = pal.ramps["brick"][2] if y % 3 else pal.ramps["brick"][1]
                cv_ch.px(x, y, col)
    # Cross steam pipe linking twin stacks
    cv_ch.rect(13, 18, 18, 20, yl[4])
    out.append(({
        "id": "sp_chimney_steam_dual",
        "name": "스팀펑크 쌍둥이 황동테 증기 연통",
        "role": "chimney_topdown",
        "w": 2,
        "h": 2,
    }, cv_ch.to_image()))

    # 30. sp_col_castiron_3h (1x3 = 16x48, porch_column — P10 unbroken shaft >=42px, C5 top y=0 & foot y=43!)
    cv_col = Canvas(1, 3, pal)
    # Unbroken vertical column from y=0..43 (44px >= 38px!):
    #   gy_top - 1 touches overhead header at (sy - 1), gy_bot + 1 = row 12 of (sy + 2) touches solid porch plinth!
    cv_col.rect(4, 0, 11, 3, yl[4])    # Corinthian/brass capital
    cv_col.hline(3, 12, 0, yl[5])
    for y in range(4, 39):
        cv_col.px(5, y, st[1])
        cv_col.px(6, y, st[5])         # specular highlight flute
        cv_col.px(7, y, st[4])
        cv_col.px(8, y, st[3])
        cv_col.px(9, y, st[2])
        cv_col.px(10, y, st[1])
        if y in (14, 26):
            cv_col.hline(5, 10, y, yl[4])
    # Sculpted stone & brass pedestal base (`┴`, y=39..43)
    cv_col.rect(4, 39, 11, 40, yl[3])
    cv_col.rect(3, 41, 12, 43, stone[4])
    cv_col.hline(3, 12, 43, pv[2])
    out.append(({
        "id": "sp_col_castiron_3h",
        "name": "빅토리아 주철·황동 전경 통기둥 3h",
        "role": "porch_column",
        "w": 1,
        "h": 3,
        "minShaftPx": 42,
    }, cv_col.to_image()))

    return out


def make_stair_part(pal: LoadedPalette) -> tuple[dict[str, Any], Image.Image]:
    """Overbite stone & brass threshold stair (`2x2 = 32x32`, C6 zero shadow-trench, P8 grounded)."""
    stone = pal.ramps["stone"]
    cr = pal.ramps["cream"]
    yl = pal.ramps["yellow"]
    pv = pal.ramps["pavement"]
    st = pal.ramps["steel"]

    cv = Canvas(2, 2, pal)
    # Upper tile (y=10..15) overlaps bottom 6px of portal/porch (`stairDy=0` on 2-tile stair or stamped at `door.dy`),
    # painting a warm sunlit stone & brass threshold landing (`L > 110`) with medium stone risers (`L ~ 65`, NEVER <24!)
    for step_idx, (y0, y1, tread_c, riser_c) in enumerate((
        (10, 14, cr[5], stone[3]),
        (15, 19, cr[4], stone[3]),
        (20, 24, stone[6], stone[2]),
        (25, 29, stone[5], pv[2]),
    )):
        cv.rect(4, y0, 27, y0 + 2, tread_c)
        cv.hline(5, 26, y0, yl[4] if step_idx == 0 else tread_c)
        cv.rect(4, y0 + 3, 27, y1, riser_c)
    # Flanking brass-capped stone cheek-walls (x=1..4 and x=27..30)
    for y in range(8, 32):
        cv.rect(1, y, 4, y, cr[4] if y < 14 else stone[4])
        cv.rect(27, y, 30, y, stone[4] if y < 14 else stone[3])
        cv.px(1, y, st[1])
        cv.px(30, y, st[1])
    cv.disc(2.5, 9, 2.0, 2.0, yl[5])
    cv.disc(28.5, 9, 2.0, 2.0, yl[4])
    # Grounded bottom 2px (y=30..31, botLum ~ 52 <= 95)
    cv.hline(1, 30, 30, pv[2])
    cv.hline(1, 30, 31, pv[1])
    return ({
        "id": "sp_stair_overbite_2w",
        "name": "스팀펑크 황동난간 오버바이트 석계단 2w",
        "role": "terrace_stair",
        "w": 2,
        "h": 2,
        "grounded": True,
    }, cv.to_image())


# ---------------------------------------------------------------------------
# 6 Distinct Multi-Topology Compounds
# ---------------------------------------------------------------------------


def build_compounds() -> list[dict[str, Any]]:
    mansard_mids = ["sp_roof_mansard_mA", "sp_roof_mansard_mB"]
    brick_mids = ["sp_wall_brick_mA", "sp_wall_brick_mB"]

    # 1. sp-bgen-clockwork-parliament-spire (asymmetric_tower_l, xlarge, 15x12 = 180)
    c1_stamps: list[dict[str, Any]] = [
        # Steam stacks above Westminster Main Hall
        {"part": "sp_chimney_steam_dual", "x": 2, "y": 1},
        {"part": "sp_chimney_steam_dual", "x": 7, "y": 1},
        # Main Parliament Mansard Hall (x=0..11, y=2..10, flush into Clock Tower on right)
        {"macro": "ridge_span", "x": 0, "y": 2, "w": 12, "left": "sp_roof_mansard_l", "mids": mansard_mids, "right": "sp_roof_mansard_r"},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 11, "left": "sp_wall_brick_l", "mids": brick_mids, "right": "sp_wall_brick_mA"},
        {"part": "sp_win_arch_brass", "x": 4, "y": 5},
        {"part": "sp_win_arch_brass", "x": 8, "y": 5},
        {"macro": "band_span", "x": 0, "y": 7, "w": 11, "left": "sp_band_rivet_l", "mids": ["sp_band_rivet_m"], "right": "sp_band_rivet_m"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 12, "left": "sp_wall_brick_l", "mids": brick_mids, "right": "sp_wall_brick_mA"},
        {"macro": "wall_span", "x": 0, "y": 9, "w": 12, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_mA"},
        {"part": "sp_win_arch_brass", "x": 8, "y": 8},
        # Forward-stepping West Committee Gable Wing (x=0..3, y=3..10)
        {"macro": "gable_wing", "x": 0, "y": 3, "valley": "sp_gable_valley_4w", "slope": "sp_gable_slope_4w", "slopeRows": 0, "front": "sp_gable_clock_4w"},
        {"part": "sp_win_arch_brass", "x": 1, "y": 8},
        # Central Brass Arch Portal (x=4..7, y=8..10) + Overbite Grand Steps (x=5..6, y=10..11)
        {"part": "sp_portal_brass_arch", "x": 4, "y": 8},
        {"part": "sp_stair_overbite_2w", "x": 5, "y": 10},
        # Right 5-Storey Big-Ben Clockwork Spire stepping +1 tile south (x=11..14, y=0..11)
        {"part": "sp_tower_bigben_top", "x": 11, "y": 0},
        {"macro": "wall_span", "x": 11, "y": 4, "w": 4, "left": "sp_wall_brick_mA", "mids": brick_mids, "right": "sp_wall_brick_r"},
        {"part": "sp_win_arch_brass", "x": 12, "y": 4},
        {"macro": "band_span", "x": 11, "y": 6, "w": 4, "left": "sp_band_rivet_m", "mids": ["sp_band_rivet_m"], "right": "sp_band_rivet_r"},
        {"macro": "wall_span", "x": 11, "y": 7, "w": 4, "left": "sp_wall_brick_mA", "mids": brick_mids, "right": "sp_wall_brick_r"},
        {"part": "sp_win_arch_brass", "x": 12, "y": 7},
        {"macro": "band_span", "x": 11, "y": 9, "w": 4, "left": "sp_band_rivet_m", "mids": ["sp_band_rivet_m"], "right": "sp_band_rivet_r"},
        {"macro": "wall_span", "x": 11, "y": 10, "w": 4, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_win_arch_brass", "x": 12, "y": 10},
    ]

    # 2. sp-bgen-steam-station-arcade (arcade_hall, xlarge, 15x10 = 150)
    c2_stamps: list[dict[str, Any]] = [
        {"part": "sp_chimney_steam_dual", "x": 1, "y": 0},
        {"part": "sp_chimney_steam_dual", "x": 12, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 15, "left": "sp_roof_crystal_l", "mids": ["sp_roof_crystal_mA"], "right": "sp_roof_crystal_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 15, "left": "sp_wall_brick_l", "mids": brick_mids, "right": "sp_wall_brick_r"},
        {"part": "sp_win_arch_brass", "x": 1, "y": 4},
        {"part": "sp_win_arch_brass", "x": 3, "y": 4},
        {"part": "sp_win_arch_brass", "x": 10, "y": 4},
        {"part": "sp_win_arch_brass", "x": 12, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 15, "left": "sp_band_rivet_l", "mids": ["sp_band_rivet_m"], "right": "sp_band_rivet_r"},
        {"macro": "wall_span", "x": 0, "y": 7, "w": 15, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        # Flanking 1F Open Cast-Iron Concourse Arcades
        {"part": "sp_arcade_concourse", "x": 1, "y": 7},
        {"part": "sp_arcade_concourse", "x": 10, "y": 7},
        # Central Forward-Stepping Clock-Gable Terminal Pavilion (x=5..8, projecting +1 tile south to y=9)
        {"macro": "gable_wing", "x": 5, "y": 2, "valley": "sp_gable_valley_4w", "slope": "sp_gable_slope_4w", "slopeRows": 1, "front": "sp_gable_clock_4w"},
        {"part": "sp_portal_brass_arch", "x": 5, "y": 7},
    ]

    # 3. sp-bgen-airship-gantry-skybridge (skybridge_twin, large, 14x10 = 140)
    c3_stamps: list[dict[str, Any]] = [
        # Left 4w Airship Mooring Control Tower (x=0..3, y=0..9 — 100% centered dome + portal!)
        {"macro": "ridge_span", "x": 0, "y": 2, "w": 4, "left": "sp_roof_mansard_l", "mids": ["sp_roof_mansard_mA"], "right": "sp_roof_mansard_r"},
        {"part": "sp_crown_mooring_dome", "x": 0, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "sp_wall_brick_l", "mids": brick_mids, "right": "sp_wall_brick_r"},
        {"part": "sp_win_arch_brass", "x": 1, "y": 5},
        {"macro": "band_span", "x": 0, "y": 7, "w": 4, "left": "sp_band_rivet_l", "mids": ["sp_band_rivet_m"], "right": "sp_band_rivet_r"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_portal_brass_arch", "x": 0, "y": 7},
        # 2F Riveted Steel & Steam-Pipe Gantry Skybridge over 4-tile walkable breezeway (x=4..7)
        {"part": "sp_skybridge_gantry", "x": 4, "y": 4},
        # Right 6w Hydrogen-Boiler Gantry Hall (x=8..13, y=1..9)
        {"part": "sp_chimney_steam_dual", "x": 10, "y": 1},
        {"macro": "ridge_span", "x": 8, "y": 2, "w": 6, "left": "sp_roof_crystal_l", "mids": ["sp_roof_crystal_mA"], "right": "sp_roof_crystal_r"},
        {"macro": "wall_span", "x": 8, "y": 5, "w": 6, "left": "sp_wall_brick_l", "mids": brick_mids, "right": "sp_wall_brick_r"},
        {"part": "sp_win_arch_brass", "x": 9, "y": 5},
        {"part": "sp_win_arch_brass", "x": 11, "y": 5},
        {"macro": "band_span", "x": 8, "y": 7, "w": 6, "left": "sp_band_rivet_l", "mids": ["sp_band_rivet_m"], "right": "sp_band_rivet_r"},
        {"macro": "wall_span", "x": 8, "y": 8, "w": 6, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_arcade_concourse", "x": 9, "y": 8},
    ]

    # 4. sp-bgen-boiler-foundry-courtyard (courtyard_u, large, 14x10 = 140)
    c4_stamps: list[dict[str, Any]] = [
        # Industrial battery of steam smokestacks on North Main Boiler Hall
        {"part": "sp_chimney_steam_dual", "x": 2, "y": 0},
        {"part": "sp_chimney_steam_dual", "x": 6, "y": 0},
        {"part": "sp_chimney_steam_dual", "x": 10, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 14, "left": "sp_roof_mansard_l", "mids": mansard_mids, "right": "sp_roof_mansard_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 14, "left": "sp_wall_brick_l", "mids": brick_mids, "right": "sp_wall_brick_r"},
        {"part": "sp_win_arch_brass", "x": 4, "y": 4},
        {"part": "sp_win_arch_brass", "x": 8, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 14, "left": "sp_band_rivet_l", "mids": ["sp_band_rivet_m"], "right": "sp_band_rivet_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 14, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_portal_brass_arch", "x": 5, "y": 5},
        {"part": "sp_stair_overbite_2w", "x": 6, "y": 7},
        # Forward-stepping West Boiler Wing (x=0..3, y=2..9)
        {"macro": "gable_wing", "x": 0, "y": 2, "valley": "sp_gable_valley_4w", "slope": "sp_gable_slope_4w", "slopeRows": 2, "front": "sp_gable_clock_4w"},
        {"macro": "wall_span", "x": 0, "y": 8, "w": 4, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_arcade_concourse", "x": 0, "y": 8},
        # Forward-stepping East Forge Wing (x=10..13, y=2..9)
        {"macro": "gable_wing", "x": 10, "y": 2, "valley": "sp_gable_valley_4w", "slope": "sp_gable_slope_4w", "slopeRows": 2, "front": "sp_gable_clock_4w"},
        {"macro": "wall_span", "x": 10, "y": 8, "w": 4, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_win_arch_brass", "x": 11, "y": 8},
    ]

    # 5. sp-bgen-crystal-exhibition-portico (cruciform_portico, large, 14x10 = 140)
    c5_stamps: list[dict[str, Any]] = [
        # Vaulted Iron & Crystal Main Exhibition Hall (x=0..13, y=2..7) + Central Radial Dome (x=5, y=0)
        {"macro": "ridge_span", "x": 0, "y": 2, "w": 14, "left": "sp_roof_crystal_l", "mids": ["sp_roof_crystal_mA"], "right": "sp_roof_crystal_r"},
        {"part": "sp_crown_mooring_dome", "x": 5, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 14, "left": "sp_wall_brick_l", "mids": brick_mids, "right": "sp_wall_brick_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 14, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_win_arch_brass", "x": 1, "y": 5},
        {"part": "sp_win_arch_brass", "x": 3, "y": 5},
        {"part": "sp_win_arch_brass", "x": 9, "y": 5},
        {"part": "sp_win_arch_brass", "x": 11, "y": 5},
        # Central Projecting Brass Arch Portico + Stone Grand Steps (`凸` stepping +2 tiles south to y=9)
        {"macro": "gable_wing", "x": 5, "y": 3, "valley": "sp_gable_valley_4w", "slope": "sp_gable_slope_4w", "slopeRows": 0, "front": "sp_gable_clock_4w"},
        {"part": "sp_portal_brass_arch", "x": 5, "y": 6},
        {"part": "sp_stair_overbite_2w", "x": 6, "y": 8},
    ]

    # 6. sp-bgen-victorian-pub-hotel (canopy_annex, large, 12x9 = 108)
    c6_stamps: list[dict[str, Any]] = [
        # Main 3-Storey Victorian Hotel Block (x=0..7, y=0..7)
        {"part": "sp_chimney_steam_dual", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "sp_roof_mansard_l", "mids": mansard_mids, "right": "sp_roof_mansard_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "sp_wall_brick_l", "mids": brick_mids, "right": "sp_wall_brick_mA"},
        {"part": "sp_win_arch_brass", "x": 1, "y": 4},
        {"part": "sp_win_arch_brass", "x": 5, "y": 4},
        {"macro": "band_span", "x": 0, "y": 6, "w": 8, "left": "sp_band_rivet_l", "mids": ["sp_band_rivet_m"], "right": "sp_band_rivet_m"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 8, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_mA"},
        {"part": "sp_win_arch_brass", "x": 0, "y": 6},
        {"part": "sp_win_arch_brass", "x": 6, "y": 6},
        # Projecting Mahogany & Brass Gaslamp Canopy + Full-Height Cast-Iron Columns (`P10`+`C5`) + Overbite Stair (`C6`)
        {"part": "sp_canopy_mahogany", "x": 2, "y": 5},
        {"part": "sp_col_castiron_3h", "x": 2, "y": 5},
        {"part": "sp_col_castiron_3h", "x": 5, "y": 5},
        {"part": "sp_stair_overbite_2w", "x": 3, "y": 7},
        # Flush Right Brewery Taproom Annex (x=8..11, y=2..7)
        {"part": "sp_chimney_steam_dual", "x": 9, "y": 2},
        {"part": "sp_roof_mansard_mA", "x": 8, "y": 3},
        {"part": "sp_roof_mansard_mB", "x": 9, "y": 3},
        {"part": "sp_roof_mansard_r", "x": 10, "y": 3},
        {"macro": "wall_span", "x": 8, "y": 6, "w": 4, "left": "sp_wall_plinth_mA", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_arcade_concourse", "x": 8, "y": 6},
    ]

    # 7. sp-bgen-clockmaker-automaton-shop (asymmetric_tower_l, medium, 9x7 = 63)
    c7_stamps: list[dict[str, Any]] = [
        # Left Watchmaker & Automaton Workshop Wing (x=0..5, y=1..5) + Steam Flue
        {"part": "sp_chimney_steam_dual", "x": 1, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "sp_roof_mansard_l", "mids": mansard_mids, "right": "sp_roof_mansard_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_mA"},
        {"part": "sp_portal_brass_arch", "x": 1, "y": 3},
        {"part": "sp_stair_overbite_2w", "x": 2, "y": 5},
        # Right 4w Big-Ben Clockmaker Belfry Spire stepping +1 tile south (x=5..8, y=0..6)
        {"part": "sp_tower_bigben_top", "x": 5, "y": 0},
        {"macro": "wall_span", "x": 5, "y": 4, "w": 4, "left": "sp_wall_brick_mA", "mids": brick_mids, "right": "sp_wall_brick_r"},
        {"macro": "wall_span", "x": 5, "y": 5, "w": 4, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_win_vitrine_shop", "x": 6, "y": 5},
    ]

    # 8. sp-bgen-aether-alchemist-apothecary (canopy_annex, medium, 8x7 = 56)
    c8_stamps: list[dict[str, Any]] = [
        # Left 6w Vaulted Crystal-Glass Conservatory & Apothecary Main Block (x=0..5, y=0..5)
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 6, "left": "sp_roof_crystal_l", "mids": ["sp_roof_crystal_mA"], "right": "sp_roof_crystal_r"},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "sp_wall_brick_l", "mids": brick_mids, "right": "sp_wall_brick_mA"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_mA"},
        # Projecting Mahogany & Verdigris Canopy + Cast-Iron Columns (P10+C5) + Overbite Stair (C6)
        {"part": "sp_canopy_mahogany", "x": 1, "y": 3},
        {"part": "sp_col_castiron_3h", "x": 1, "y": 3},
        {"part": "sp_col_castiron_3h", "x": 4, "y": 3},
        {"part": "sp_stair_overbite_2w", "x": 2, "y": 5},
        # Stepped-down Right Alembic Showcase Annex (x=6..7, y=1..5)
        {"part": "sp_roof_mansard_r", "x": 6, "y": 1},
        {"macro": "wall_span", "x": 5, "y": 4, "w": 3, "left": "sp_wall_plinth_mA", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_win_vitrine_shop", "x": 6, "y": 4},
    ]

    # 9. sp-bgen-brass-boiler-pub (arcade_hall, medium, 9x7 = 63)
    c9_stamps: list[dict[str, Any]] = [
        {"part": "sp_chimney_steam_dual", "x": 6, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 9, "left": "sp_roof_mansard_l", "mids": mansard_mids, "right": "sp_roof_mansard_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        # Right 1F Open Cast-Iron Copper-Boiler Taproom Arcade (x=5..8, y=4..5)
        {"part": "sp_arcade_concourse", "x": 5, "y": 4},
        # Left Forward-Stepping Clock-Gable Tavern Entrance (x=1..4, stepping +1 tile south to y=6)
        {"part": "sp_gable_valley_4w", "x": 1, "y": 1},
        {"part": "sp_gable_clock_4w", "x": 1, "y": 2},
        {"part": "sp_portal_brass_arch", "x": 1, "y": 4},
    ]

    # 10. sp-bgen-telegraph-press-office (cruciform_portico, medium, 8x7 = 56)
    c10_stamps: list[dict[str, Any]] = [
        {"part": "sp_addon_telegraph_mast", "x": 3, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "sp_roof_mansard_l", "mids": mansard_mids, "right": "sp_roof_mansard_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_win_vitrine_shop", "x": 0, "y": 4},
        {"part": "sp_win_arch_brass", "x": 6, "y": 4},
        # Central South-Projecting Telegraph & Gazette Portico (`凸` stepping +1 tile south to y=6)
        {"part": "sp_gable_valley_4w", "x": 2, "y": 1},
        {"part": "sp_gable_clock_4w", "x": 2, "y": 2},
        {"part": "sp_portal_brass_arch", "x": 2, "y": 4},
    ]

    # 11. sp-bgen-steam-tram-depot (arcade_hall, large, 10x8 = 80)
    c11_stamps: list[dict[str, Any]] = [
        {"part": "sp_chimney_steam_dual", "x": 1, "y": 0},
        {"part": "sp_addon_telegraph_mast", "x": 6, "y": 0},
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "sp_roof_crystal_l", "mids": ["sp_roof_crystal_mA"], "right": "sp_roof_crystal_r"},
        {"macro": "band_span", "x": 0, "y": 4, "w": 10, "left": "sp_band_rivet_l", "mids": ["sp_band_rivet_m"], "right": "sp_band_rivet_r"},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 10, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        # Left 1F Open Cast-Iron Steam-Tram Carhouse Arcade (x=1..4, y=5..6)
        {"part": "sp_arcade_tram_bay", "x": 1, "y": 5},
        # Right Forward-Stepping Dispatch Terminal Pavilion (x=5..8, stepping +1 tile south to y=7)
        {"macro": "gable_wing", "x": 5, "y": 1, "valley": "sp_gable_valley_4w", "slope": "sp_gable_slope_4w", "slopeRows": 0, "front": "sp_gable_clock_4w"},
        {"part": "sp_portal_brass_arch", "x": 5, "y": 5},
    ]

    # 12. sp-bgen-goggle-tailor-arcade (courtyard_u, large, 10x8 = 80)
    c12_stamps: list[dict[str, Any]] = [
        # North Tailor & Aviator-Goggle Gallery Main Block (x=0..9, y=0..5) + Central Brass Dome
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 10, "left": "sp_roof_mansard_l", "mids": mansard_mids, "right": "sp_roof_mansard_r"},
        {"part": "sp_crown_mooring_dome", "x": 3, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 10, "left": "sp_wall_brick_l", "mids": brick_mids, "right": "sp_wall_brick_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_portal_brass_arch", "x": 3, "y": 3},
        {"part": "sp_stair_overbite_2w", "x": 4, "y": 5},
        # West 3w Boutique Wing projecting to y=7 (x=0..2, y=1..7)
        {"part": "sp_gable_valley_3w", "x": 0, "y": 1},
        {"part": "sp_gable_shop_3w", "x": 0, "y": 3},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 3, "left": "sp_wall_brick_l", "mids": ["sp_wall_brick_mA"], "right": "sp_wall_brick_r"},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 3, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_win_vitrine_shop", "x": 0, "y": 6},
        # East 3w Goggle & Brasswork Wing projecting to y=7 (x=7..9, y=1..7)
        {"part": "sp_gable_valley_3w", "x": 7, "y": 1},
        {"part": "sp_gable_shop_3w", "x": 7, "y": 3},
        {"macro": "wall_span", "x": 7, "y": 5, "w": 3, "left": "sp_wall_brick_l", "mids": ["sp_wall_brick_mA"], "right": "sp_wall_brick_r"},
        {"macro": "wall_span", "x": 7, "y": 6, "w": 3, "left": "sp_wall_plinth_l", "mids": ["sp_wall_plinth_mA"], "right": "sp_wall_plinth_r"},
        {"part": "sp_win_vitrine_shop", "x": 7, "y": 6},
    ]

    return [
        {
            "id": "sp-bgen-clockwork-parliament-spire",
            "name": "황동 태엽 빅벤 의사당",
            "topology": "asymmetric_tower_l",
            "tier": "xlarge",
            "w": 15,
            "h": 12,
            "door": {"dx": 5, "dy": 10, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 8, "w": 1, "h": 1},
            "labels": {
                "ko": "태엽 의사당",
                "en": "PARLIAMENT",
                "ja": "歯車議事堂",
                "zh": "发条议事堂",
            },
            "tags": ["steampunk", "civic", "parliament", "clock-tower", "mansard"],
            "description": "4면 발광 시계판과 청동 사모첨탑이 솟은 우측 5층 빅벤 시계탑과 슬레이트 맨사드 적벽돌 의사당 본관, 황동 대아치 현관과 증기 연통군이 결합된 스팀펑크 의사당.",
            "stamps": c1_stamps,
        },
        {
            "id": "sp-bgen-steam-station-arcade",
            "name": "중앙 증기기관차 종착역 아케이드",
            "topology": "arcade_hall",
            "tier": "xlarge",
            "w": 15,
            "h": 10,
            "door": {"dx": 6, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 7, "w": 1, "h": 1},
            "labels": {
                "ko": "중앙 증기역",
                "en": "STEAM STATION",
                "ja": "中央蒸気駅",
                "zh": "中央蒸汽站",
            },
            "tags": ["steampunk", "station", "train", "arcade", "glass-roof"],
            "description": "유리·주철 볼트 지붕 아래 양익 1층 개방 주철 기둥 승강장 아케이드가 열리고 중앙에 황동 시계 박공 대합실 현관이 남향 돌출된 증기기관차 종착역.",
            "stamps": c2_stamps,
        },
        {
            "id": "sp-bgen-airship-gantry-skybridge",
            "name": "비행정 정박 갠트리 쌍둥이 타워",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 1, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 7, "w": 1, "h": 1},
            "labels": {
                "ko": "비행정 정박탑",
                "en": "AIRSHIP DOCK",
                "ja": "飛行船係留塔",
                "zh": "飞艇停泊塔",
            },
            "passableCells": [
                [4, 6], [5, 6], [6, 6], [7, 6],
                [4, 7], [5, 7], [6, 7], [7, 7],
                [4, 8], [5, 8], [6, 8], [7, 8],
                [4, 9], [5, 9], [6, 9], [7, 9],
            ],
            "tags": ["steampunk", "airship", "gantry", "skybridge", "dome"],
            "description": "3/4 황동·청동 계류 돔이 얹힌 좌측 관제탑과 우측 수소 보일러 타워를 1층 관통 증기 가도 위 2층 리벳 철골 구름다리로 연결한 비행정 정박소.",
            "stamps": c3_stamps,
        },
        {
            "id": "sp-bgen-boiler-foundry-courtyard",
            "name": "왕립 증기 보일러 주물공장",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 5, "w": 1, "h": 1},
            "labels": {
                "ko": "증기 주물창",
                "en": "STEAM FOUNDRY",
                "ja": "蒸気鋳造廠",
                "zh": "蒸汽铸造厂",
            },
            "passableCells": [
                [4, 8], [5, 8], [8, 8], [9, 8],
                [4, 9], [5, 9], [6, 9], [7, 9], [8, 9], [9, 9],
            ],
            "tags": ["steampunk", "foundry", "factory", "boiler", "courtyard"],
            "description": "3기 쌍둥이 증기 연통군이 솟은 북측 주보일러실과 좌·우 4칸 박공 공작창 날개가 개방 작업 중정과 주철 대문을 ㄷ자로 감싸는 왕립 주물공장.",
            "stamps": c4_stamps,
        },
        {
            "id": "sp-bgen-crystal-exhibition-portico",
            "name": "만국박람회 수정궁 전시관",
            "topology": "cruciform_portico",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 6, "w": 1, "h": 1},
            "labels": {
                "ko": "수정궁 박람관",
                "en": "CRYSTAL HALL",
                "ja": "水晶博覧館",
                "zh": "水晶博览馆",
            },
            "tags": ["steampunk", "exhibition", "crystal-palace", "portico", "museum"],
            "description": "청록·황동 3/4 중앙 돔과 철골 유리 볼트 지붕 아래 남향 돌출 황동 시계 포티코와 오버바이트 석계단이 凸자로 펼쳐지는 만국박람회 수정궁 전시관.",
            "stamps": c5_stamps,
        },
        {
            "id": "sp-bgen-victorian-pub-hotel",
            "name": "빅토리아 가스등 호텔·탭룸",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 3, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 6, "w": 1, "h": 1},
            "labels": {
                "ko": "가스등 호텔",
                "en": "GASLAMP HOTEL",
                "ja": "ガス灯ホテル",
                "zh": "煤气灯旅馆",
            },
            "tags": ["steampunk", "hotel", "pub", "tavern", "canopy"],
            "description": "마호가니·청동 돌출 캐노피와 전고 주철 통기둥, 오버바이트 석계단을 갖춘 3층 호텔 본관에 우측 증기 양조 탭룸 별관을 결합한 빅토리아 가스등 호텔.",
            "stamps": c6_stamps,
        },
        {
            "id": "sp-bgen-clockmaker-automaton-shop",
            "name": "태엽 오토마톤 시계 공방",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "태엽 시계공방",
                "en": "CLOCKMAKER",
                "ja": "歯車時計工房",
                "zh": "发条钟表坊",
            },
            "tags": ["steampunk", "shop", "clockmaker", "automaton", "watchmaker"],
            "description": "4면 황동 발광 시계탑과 오토마톤 기어 쇼윈도가 남향 돌출된 우측 종탑에 슬레이트 맨사드 적벽돌 공방과 황동 아치 현관을 결합한 시계 공방.",
            "stamps": c7_stamps,
        },
        {
            "id": "sp-bgen-aether-alchemist-apothecary",
            "name": "증기 에테르 연금 약국",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "에테르 약국",
                "en": "APOTHECARY",
                "ja": "エーテル薬局",
                "zh": "以太炼金药房",
            },
            "tags": ["steampunk", "apothecary", "alchemy", "aether", "potion-shop"],
            "description": "주철 유리 볼트 온실 지붕과 마호가니·청동 캐노피 현관, 전고 주철 통기둥 본관 우측에 에테르 플라스크 진열 증류 별관을 덧붙인 연금 약국.",
            "stamps": c8_stamps,
        },
        {
            "id": "sp-bgen-brass-boiler-pub",
            "name": "황동 보일러 선술집 주점",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "보일러 주점",
                "en": "BOILER PUB",
                "ja": "蒸気酒場",
                "zh": "铜炉蒸汽酒馆",
            },
            "tags": ["steampunk", "pub", "tavern", "boiler", "brewery"],
            "description": "우측 1층 개방 주철 아케이드 안에 구리 증기 양조 보일러와 오크통이 드러나고 좌측으로 황동 시계 박공 현관이 돌출된 동네 보일러 주점.",
            "stamps": c9_stamps,
        },
        {
            "id": "sp-bgen-telegraph-press-office",
            "name": "증기 전신국·신문 인쇄소",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "증기 전신국",
                "en": "TELEGRAPH",
                "ja": "蒸気電信局",
                "zh": "蒸汽电报报馆",
            },
            "tags": ["steampunk", "telegraph", "press", "newspaper", "office"],
            "description": "옥상 황동 애자 안테나 마스트와 슬레이트 맨사드 지붕 아래 남향 시계 박공 포티코가 凸자로 돌출된 빅토리아 증기 전신국·신문 인쇄소.",
            "stamps": c10_stamps,
        },
        {
            "id": "sp-bgen-steam-tram-depot",
            "name": "주철 아치 증기 전차 차고지",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 8, "dy": 5, "w": 1, "h": 1},
            "labels": {
                "ko": "증기전차 차고",
                "en": "TRAM DEPOT",
                "ja": "蒸気電車庫",
                "zh": "蒸汽电车库",
            },
            "tags": ["steampunk", "tram", "depot", "station", "arcade"],
            "description": "철골 유리 볼트 지붕 아래 붉은 증기전차 전면부와 궤도가 보이는 개방 주철 차고 아케이드와 우측 배차 대합실 박공 현관을 결합한 전차 차고지.",
            "stamps": c11_stamps,
        },
        {
            "id": "sp-bgen-goggle-tailor-arcade",
            "name": "빅토리아 양장·고글 상점가",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "고글 양장점",
                "en": "TAILOR SHOP",
                "ja": "ゴーグル洋装店",
                "zh": "风镜裁缝商街",
            },
            "passableCells": [
                [3, 6], [6, 6],
                [3, 7], [4, 7], [5, 7], [6, 7],
            ],
            "tags": ["steampunk", "tailor", "goggles", "boutique", "courtyard"],
            "description": "청동 돔이 솟은 중앙 양장 본관과 좌·우 3칸 황동 쇼윈도 박공 부티크 날개가 도심 쇼핑 중정을 ㄷ자로 감싸는 빅토리아 양장·고글 상점가.",
            "stamps": c12_stamps,
        },
    ]


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_mansard_roof_parts(pal))
    authored.extend(make_crystal_roof_parts(pal))
    authored.extend(make_gable_parts(pal))
    authored.extend(make_wall_and_band_parts(pal))
    authored.extend(make_openings_and_portals(pal))
    authored.extend(make_towers_chimneys_columns(pal))
    authored.append(make_stair_part(pal))

    assert 24 <= len(authored) <= 36, f"Expected 24..36 parts, got {len(authored)}"

    parts_manifest: list[dict[str, Any]] = []
    for pdef, im in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        im.save(PARTS_DIR / fname, format="PNG", optimize=True)
        parts_manifest.append({**pdef, "file": fname})

    kit_doc = {
        "kitId": "steampunk-city-bgen-v1",
        "title": "스팀펑크 시티(steampunk_city) 조립형 중·대형(M·L·XL) 12종 시공 건축 키트 v1",
        "summary": "빅토리아 적벽돌·주철·황동 태엽·수정궁 유리 볼트 조립 부품 35종 및 다중 토폴로지 랜드마크·시가 상점 12종",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": PALETTE_REL,
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["steampunk", "victorian", "buildings", "modular", "3/4", "building-gen"],
        "parts": parts_manifest,
        "compounds": build_compounds(),
    }
    KIT_JSON.write_text(json.dumps(kit_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    spec, part_images, compounds, errors, warnings = load_and_assemble_kit(KIT_JSON, write_assembled=True)
    for w in warnings:
        print(f"[WARN] {w}")
    if errors:
        for e in errors:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1

    render_qa_sheets(spec, part_images, compounds, OUT_ROOT / "qa")
    stats = build_modular_store_pack(KIT_JSON, OUT_ROOT / "dist-pack")
    print(
        f"[OK] steampunk-city-bgen-v1: {len(part_images)} parts, {len(compounds)} compounds, "
        f"dedup saved {stats['dedupSavingsPct']}%"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
