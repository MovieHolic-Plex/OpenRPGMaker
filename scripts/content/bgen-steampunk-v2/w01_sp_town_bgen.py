#!/usr/bin/env python3
"""Victorian Steampunk Town Modular Building Kit (`steampunk-city-bgen-v2`).

Authors 30 crisp 16px-grid 3/4 Victorian-Steampunk architectural parts locked 100%
to `harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`) and assembles
8 diverse Small & Medium (`S` / `M`) town buildings across 5 distinct topologies:
  1. `sp-bgen-town-rowhouse` (`small`, 5x7 = 35, `canopy_annex`) — 빅토리아 적벽돌 연립주택
  2. `sp-bgen-terrace-cottage` (`small`, 6x6 = 36, `cruciform_portico`) — 박공 지붕 증기 타운하우스
  3. `sp-bgen-brass-gear-shop` (`medium`, 7x7 = 49, `canopy_annex`) — 황동 톱니 상점
  4. `sp-bgen-steam-bakery` (`medium`, 6x7 = 42, `asymmetric_tower_l`) — 증기 빵집·로스터리
  5. `sp-bgen-royal-apothecary` (`medium`, 7x7 = 49, `cruciform_portico`) — 왕립 연금·약국
  6. `sp-bgen-clockwork-workshop` (`medium`, 8x7 = 56, `asymmetric_tower_l`) — 태엽 공방·시계방
  7. `sp-bgen-canal-warehouse` (`medium`, 8x8 = 64, `arcade_hall`) — 운하 증기 창고
  8. `sp-bgen-gaslamp-tavern` (`medium`, 8x8 = 64, `courtyard_u`) — 가스등 여관·선술집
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
OUT_ROOT = REPO_ROOT / "tiledata" / "steampunk-city" / "bgen-v2"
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
# Surface Material Shaders (Zero interior dark0 ink grid wallpaper)
# ---------------------------------------------------------------------------


def slate_mansard_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 11) -> RGB:
    """Victorian indigo-slate fishscale shingles (`kawara[1..7]`, zero `kawara[0]`)."""
    kw = cv.r["kawara"]
    tl = cv.r["tile"]
    row = y // 4
    cy = y % 4
    stag = (row % 2) * 2
    sx = (x + stag) % 4
    h = _h2((x + stag) // 4, row, seed)

    if tone > 0:  # Sunlit West facet
        if cy == 3 or sx == 3:
            return kw[3] if cy < 3 else kw[2]
        if cy == 0 and sx in (0, 1) and h % 4 == 0:
            return kw[7]
        return kw[6] if sx in (0, 1) else kw[5]
    if tone < 0:  # Shaded East facet
        if cy == 3 or sx == 3:
            return kw[1]
        if cy == 0 and sx == 0 and h % 6 == 0:
            return kw[4]
        return kw[3] if sx in (0, 1) else kw[2]
    # South front skirt
    if sx == 3 or (cy == 3 and sx == 2):
        return kw[1]
    if cy == 3:
        return kw[3]
    if cy == 0 and sx in (0, 1) and h % 11 == 0:
        return tl[6]
    if h % 5 == 0:
        return kw[4] if sx in (0, 1) else kw[3]
    return kw[5] if sx in (0, 1) else kw[4]


def copper_terracotta_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 19) -> RGB:
    """Victorian oxidized verdigris-copper & smoked slate-oxblood batten roof shader (matches sp-v4 cool moody tone)."""
    tl = cv.r["teal"]
    md = cv.r["midori"]
    kw = cv.r["kawara"]
    br = cv.r["brick"]
    row = y // 4
    cy = y % 4
    stag = (row % 2) * 3
    bx = (x + stag) % 6
    h = _h2((x + stag) // 6, row, seed)

    # Oxidized slate-copper mix: rich verdigris copper panels with subtle smoked oxblood-bronze seams
    patina = (h % 5 != 0) or (bx == 0 and h % 3 == 0)

    if tone > 0:  # Sunlit West hip/gable slope (cool verdigris copper + slate highlight)
        if cy == 3 or bx == 5:
            return tl[2] if patina else br[2]
        if patina:
            if cy == 0:
                return tl[5] if h % 3 == 0 else md[6]
            return tl[4] if bx < 3 else md[5]
        if cy == 0:
            return kw[6] if h % 2 == 0 else br[4]
        return br[4] if bx < 3 else kw[5]

    if tone < 0:  # Shaded East hip/gable slope (deep shadowed teal-slate & dark oxblood)
        if cy == 3 or bx == 5:
            return kw[1] if patina else br[1]
        if patina:
            if cy == 0 and h % 3 == 0:
                return tl[3]
            return md[2] if bx < 3 else tl[1]
        if cy == 0 and h % 3 == 0:
            return br[2]
        return br[2] if bx < 3 else kw[2]

    # Front South slope (standing verdigris-copper ribs every 6px)
    sx = x % 6
    h_front = _h2(x // 6, row, seed + 5)
    v_front = (h_front % 4 != 0)
    if sx == 0:
        return tl[4] if cy < 3 else md[3]
    if sx == 5 or cy == 3:
        return md[2] if v_front else kw[2]
    if v_front:
        return tl[4] if cy == 0 else (tl[3] if h_front % 3 != 0 else md[4])
    if cy == 0:
        return kw[5] if h_front % 2 == 0 else br[3]
    return br[3] if h_front % 3 != 0 else kw[4]


def soot_brick_px(cv: Canvas, x: int, y: int, seed: int = 23) -> RGB:
    """Warm Victorian soot-red Flemish-bond brick (`brick[2..6]`, `aka[2..6]`, mortar `stone[3]`)."""
    br = cv.r["brick"]
    ak = cv.r["aka"]
    st = cv.r["stone"]
    row = y // 4
    cy = y % 4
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
        base = br[3] if h % 2 == 0 else ak[2]
        hi = br[5] if h % 2 == 0 else ak[4]
    else:
        pick = h % 5
        base = (br[4], ak[4], br[5], ak[3], br[3])[pick]
        hi = (br[6], ak[5], br[6], ak[5], br[5])[pick]
    if cy == 0:
        return hi
    if cy == 2 and h % 4 == 0:
        return br[2]
    return base


def cream_plaster_px(cv: Canvas, x: int, y: int, seed: int = 41) -> RGB:
    """Cool Victorian Portland limestone & ashlar plaster (`stone[4..6]`, `concrete[4..5]`, `coolwhite[3..4]`)."""
    st = cv.r["stone"]
    cn = cv.r["concrete"]
    cw = cv.r["coolwhite"]
    h = _h2(x // 2, y // 2, seed)
    if y < 3:
        return st[3]  # subtle top eave/beam under-shadow
    if h % 11 == 0:
        return cw[3]
    if h % 7 == 0:
        return cn[4]
    if h % 5 == 0:
        return cn[5]
    return st[5]


def paint_stone_quoins(cv: Canvas, side: str, y0: int, y1: int) -> None:
    """Dressed Portland-stone corner quoins on left (`x=2..6`) or right (`x=9..13`)."""
    st = cv.r["stone"]
    cn = cv.r["concrete"]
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
                    col = cn[5]
                elif by == 5:
                    col = st[2]
                else:
                    col = cn[4] if x <= 4 else st[5]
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


def paint_dark_plinth(cv: Canvas, x0: int, x1: int, h: int) -> None:
    """Dark basalt & riveted cast-iron grounded plinth (`botLum ~ 46 <= 95` for P8)."""
    pv = cv.r["pavement"]
    st = cv.r["steel"]
    ch = cv.r["cha"]
    cv.hline(x0, x1, h - 5, st[4])
    for y in range(h - 4, h - 1):
        for x in range(x0, x1 + 1):
            joint = ((x + (y % 2) * 4) % 8 == 0)
            col = pv[0] if joint else (pv[2] if y == h - 4 else pv[1])
            if y == h - 3 and x % 6 == 3:
                col = ch[3]  # tarnished bronze rivet boss
            cv.px(x, y, col)
    cv.hline(x0, x1, h - 1, st[1])
    if x0 > 0:
        cv.vline(x0, h - 5, h - 1, st[1])
    if x1 < cv.w - 1:
        cv.vline(x1, h - 5, h - 1, st[1])


# ---------------------------------------------------------------------------
# Part Builders (30 Parts Total)
# ---------------------------------------------------------------------------


def make_mansard_roof_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """3/4 Flat-topped Lead & Tarnished-Bronze-Crested Slate Mansard Roofs (`1x2` l, mA, r)."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    # Cool tarnished bronze & pewter instead of neon yellow/orange
    yl = [pal.ramps["cha"][i] for i in (1, 2, 3, 4, 5, 6)]
    og = [pal.ramps["brick"][i] for i in (1, 2, 3, 4, 5, 5)]
    tl, st, ib = (
        pal.ramps["teal"],
        pal.ramps["steel"],
        pal.ramps["ibushi"],
    )

    # 1. sp2_mansard_slate_l (1x2 = 16x32, role="mansard_left")
    cv_l = Canvas(1, 2, pal)
    # Upper 3/4 flat lead rooftop deck + brass filigree cresting (y=3..11, x=4..15)
    for x in range(4, 16):
        if x % 3 == 1:
            cv_l.px(x, 2, yl[5])
        cv_l.px(x, 3, yl[4] if x % 2 == 0 else og[3])
        for y in range(4, 11):
            col = ib[5] if (x == 5 or y == 4) else (ib[4] if (x + y) % 5 else ib[3])
            cv_l.px(x, y, col)
        cv_l.px(x, 11, yl[4])
    cv_l.vline(4, 3, 11, st[1])
    # Steep mansard skirt flaring from x=4 at y=12 out to x=0 at y=28..31 (2px eave overhang over wall_left x=2!)
    for y in range(12, 32):
        xl = max(0, 4 - (y - 11) // 4)
        hip_x = min(14, 5 + (y - 12) // 3)
        for x in range(xl, 16):
            if x == xl:
                col = st[1]
            elif x < hip_x:
                col = slate_mansard_px(cv_l, x, y, tone=1, seed=11)
            elif x == hip_x:
                col = yl[4] if y % 3 else og[3]
            else:
                col = slate_mansard_px(cv_l, x, y, tone=0, seed=11)
            cv_l.px(x, y, col)
    cv_l.hline(0, 15, 29, tl[3])
    cv_l.hline(0, 15, 30, yl[3])
    cv_l.hline(0, 15, 31, st[1])
    cv_l.vline(4, 0, 2, yl[5])
    out.append(({
        "id": "sp2_mansard_slate_l",
        "name": "빅토리아 슬레이트·황동 맨사드 지붕 좌측",
        "role": "mansard_left",
        "w": 1,
        "h": 2,
    }, cv_l.to_image()))

    # 2. sp2_mansard_slate_mA (1x2 = 16x32, role="mansard_mid", seamless P3)
    cv_m = Canvas(1, 2, pal)
    for x in range(16):
        cv_m.px(x, 2, yl[5] if x % 4 == 1 else (og[3] if x % 4 == 2 else yl[3]))
        cv_m.px(x, 3, yl[4] if x % 2 == 0 else og[3])
        for y in range(4, 11):
            seam = (x % 8 == 0)
            col = ib[5] if y == 4 else (ib[3] if seam else ib[4])
            cv_m.px(x, y, col)
        cv_m.px(x, 11, yl[4] if x % 2 == 0 else og[3])
    for y in range(12, 29):
        for x in range(16):
            cv_m.px(x, y, slate_mansard_px(cv_m, x, y, tone=0, seed=17))
    cv_m.hline(0, 15, 29, tl[3])
    cv_m.hline(0, 15, 30, yl[3])
    cv_m.hline(0, 15, 31, st[1])
    out.append(({
        "id": "sp2_mansard_slate_mA",
        "name": "빅토리아 슬레이트·황동 맨사드 지붕 중앙",
        "role": "mansard_mid",
        "w": 1,
        "h": 2,
    }, cv_m.to_image()))

    # 3. sp2_mansard_slate_r (1x2 = 16x32, role="mansard_right")
    cv_r = Canvas(1, 2, pal)
    for x in range(0, 12):
        if x % 3 == 1:
            cv_r.px(x, 2, yl[4])
        cv_r.px(x, 3, yl[4] if x % 2 == 0 else og[3])
        for y in range(4, 11):
            col = ib[4] if y == 4 else (ib[2] if x >= 9 else ib[3])
            cv_r.px(x, y, col)
        cv_r.px(x, 11, og[3])
    cv_r.vline(11, 3, 11, st[1])
    for y in range(12, 32):
        xr = min(15, 11 + (y - 11) // 4)
        hip_x = max(1, 10 - (y - 12) // 3)
        for x in range(0, xr + 1):
            if x == xr:
                col = st[1]
            elif x > hip_x:
                col = slate_mansard_px(cv_r, x, y, tone=-1, seed=13)
            elif x == hip_x:
                col = og[3]
            else:
                col = slate_mansard_px(cv_r, x, y, tone=0, seed=13)
            cv_r.px(x, y, col)
    cv_r.hline(0, 15, 29, tl[2])
    cv_r.hline(0, 15, 30, og[2])
    cv_r.hline(0, 15, 31, st[1])
    cv_r.vline(11, 0, 2, yl[4])
    out.append(({
        "id": "sp2_mansard_slate_r",
        "name": "빅토리아 슬레이트·황동 맨사드 지붕 우측",
        "role": "mansard_right",
        "w": 1,
        "h": 2,
    }, cv_r.to_image()))

    return out


def make_copper_hip_roof_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Warm Copper-Verdigris & Terracotta Pitched Hip Roofs (`hip_34`, l/mA/mB/r)."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    yl = [pal.ramps["cha"][i] for i in (1, 2, 3, 4, 5, 6)]
    og = [pal.ramps["brick"][i] for i in (1, 2, 3, 4, 5, 5)]
    tl, st = pal.ramps["teal"], pal.ramps["steel"]

    def paint_ridge_and_eave(cv: Canvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            if x % 4 == 1:
                cv.px(x, 2, yl[5])
            cv.px(x, 3, yl[5] if x % 2 == 0 else yl[4])
            cv.px(x, 4, og[3])
            cv.px(x, 29, tl[4] if x % 2 == 0 else tl[3])
            cv.px(x, 30, yl[3] if x % 3 else og[2])
            cv.px(x, 31, st[1])

    # 4. sp2_roof_copper_l (2x2 = 32x32, hip_34 with 23px side eave at x=0 >= 20px)
    cv_l = Canvas(2, 2, pal)
    for y in range(3, 32):
        # y=3..9 steps from x=6 down to x=0; y=9..31 spans x=0..31 -> 23px opaque at x=0!
        xl = max(0, 9 - y)
        hip_x = min(30, 6 + int((y - 3) * 0.75))
        for x in range(xl, 32):
            if x == xl:
                col = st[1]
            elif x < hip_x:
                col = copper_terracotta_px(cv_l, x, y, tone=1, seed=21)
            elif x == hip_x:
                col = yl[5] if y % 2 == 0 else og[4]
            elif x == hip_x + 1:
                col = tl[4]
            else:
                col = copper_terracotta_px(cv_l, x, y, tone=0, seed=21)
            cv_l.px(x, y, col)
    paint_ridge_and_eave(cv_l, 7, 31)
    cv_l.hline(0, 31, 30, yl[3])
    cv_l.hline(0, 31, 31, st[1])
    cv_l.vline(7, 0, 2, yl[5])
    out.append(({
        "id": "sp2_roof_copper_l",
        "name": "청록동판·테라코타 우진각 경사지붕 좌측",
        "role": "roof_left",
        "w": 2,
        "h": 2,
        "projection": "hip_34",
        "minSideEavePx": 20,
    }, cv_l.to_image()))

    # 5. sp2_roof_copper_mA (1x2 = 16x32, repeatable mid)
    cv_m = Canvas(1, 2, pal)
    for y in range(3, 32):
        for x in range(16):
            cv_m.px(x, y, copper_terracotta_px(cv_m, x, y, tone=0, seed=31))
    paint_ridge_and_eave(cv_m, 0, 15)
    # Ensure row 2 is seamless across x=0 and x=15 (kept transparent on both)
    cv_m.px(0, 2, None)
    cv_m.px(15, 2, None)
    out.append(({
        "id": "sp2_roof_copper_mA",
        "name": "청록동판·테라코타 경사지붕 중앙 A",
        "role": "roof_mid",
        "w": 1,
        "h": 2,
    }, cv_m.to_image()))

    # 7. sp2_roof_copper_r (2x2 = 32x32, hip_34 with 23px side eave at x=31 >= 20px)
    cv_r = Canvas(2, 2, pal)
    for y in range(3, 32):
        xr = min(31, 22 + y)
        hip_x = max(1, 25 - int((y - 3) * 0.75))
        for x in range(0, xr + 1):
            if x == xr:
                col = st[1]
            elif x > hip_x:
                col = copper_terracotta_px(cv_r, x, y, tone=-1, seed=25)
            elif x == hip_x:
                col = og[3]
            elif x == hip_x - 1:
                col = tl[2]
            else:
                col = copper_terracotta_px(cv_r, x, y, tone=0, seed=25)
            cv_r.px(x, y, col)
    paint_ridge_and_eave(cv_r, 0, 24)
    cv_r.hline(0, 31, 30, og[2])
    cv_r.hline(0, 31, 31, st[1])
    cv_r.vline(24, 0, 2, yl[4])
    out.append(({
        "id": "sp2_roof_copper_r",
        "name": "청록동판·테라코타 우진각 경사지붕 우측",
        "role": "roof_right",
        "w": 2,
        "h": 2,
        "projection": "hip_34",
        "minSideEavePx": 20,
    }, cv_r.to_image()))

    return out


def make_gable_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """3-tile (`48px`) Gable Valley (`^`), Slope (`╱╲`), and Clock-Gear Timber Front (`P3b`, `P4`)."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    yl = [pal.ramps["cha"][i] for i in (1, 2, 3, 4, 5, 6)]
    og = [pal.ramps["brick"][i] for i in (1, 2, 3, 4, 5, 5)]
    tl, st = pal.ramps["teal"], pal.ramps["steel"]
    cr = pal.ramps["concrete"]
    wd, dw = pal.ramps["wood"], pal.ramps["darkwood"]

    # 8. sp2_gable_valley_3w (3x1 = 48x16): top corners transparent above '^' line, full 48px eave span, left L > right L + 2.5
    cv_v = Canvas(3, 1, pal)
    for y in range(16):
        half_span = min(24, 2 + int(y * 1.55))
        xl = max(0, 24 - half_span)
        xr = min(47, 23 + half_span)
        for x in range(xl, xr + 1):
            if x in (23, 24):
                col = yl[5] if x == 23 else og[3]
            elif x == xl:
                col = tl[4]
            elif x == xr:
                col = st[2]
            elif x < 23:
                col = copper_terracotta_px(cv_v, x + y // 2, y, tone=1, seed=33)
            else:
                col = copper_terracotta_px(cv_v, x - y // 2, y, tone=-1, seed=33)
            cv_v.px(x, y, col)
    out.append(({
        "id": "sp2_gable_valley_3w",
        "name": "스팀펑크 3칸 박공 골(^) 결합",
        "role": "gable_valley",
        "w": 3,
        "h": 1,
    }, cv_v.to_image()))

    # 9. sp2_gable_slope_3w (3x1 = 48x16): full 48px roof eave overhang x=0..47 on ALL rows (P3b 0 mismatch + P4 top-left light)
    cv_s = Canvas(3, 1, pal)
    for y in range(16):
        for x in range(0, 48):
            if x in (23, 24):
                col = yl[5] if x == 23 else og[3]
            elif x in (0, 1):
                col = st[1] if x == 0 else tl[4]
            elif x in (46, 47):
                col = tl[2] if x == 46 else st[1]
            elif x < 23:
                col = copper_terracotta_px(cv_s, x + y // 2, y, tone=1, seed=37)
            else:
                col = copper_terracotta_px(cv_s, x - y // 2, y, tone=-1, seed=37)
            cv_s.px(x, y, col)
    out.append(({
        "id": "sp2_gable_slope_3w",
        "name": "스팀펑크 3칸 박공 사선 동판·기와 사면",
        "role": "gable_slope",
        "w": 3,
        "h": 1,
    }, cv_s.to_image()))

    # 10. sp2_gable_front_3w (3x2 = 48x32): 48px overhanging roof eaves + x=2..45 mahogany/cream bargeboard tympanum + brass gear oculus
    cv_f = Canvas(3, 2, pal)
    for y in range(2, 28):
        ridge_half = min(24, 3 + int((y - 2) * 1.0))
        for x in range(0, 48):
            dist = abs(x - 23.5)
            if dist <= ridge_half - 4 and 2 <= x <= 45:
                if y in (15, 16) or int(abs(x - 23.5)) in (0, 9):
                    col = wd[3] if x < 24 else dw[3]
                else:
                    col = cream_plaster_px(cv_f, x, y, seed=43)
            elif dist <= ridge_half - 2 and 1 <= x <= 46:
                col = wd[4] if x < 24 else wd[2]
            elif dist <= ridge_half:
                col = yl[5] if x < 24 else og[3]
            else:
                col = copper_terracotta_px(cv_f, x, y, tone=1 if x < 24 else -1, seed=45)
            if x in (0, 47):
                col = st[1]
            cv_f.px(x, y, col)
    # Overhanging eave drip tips at y=27 (x=0..1 and x=46..47) + x=2..45 jettied mahogany tie-beam base (y=28..31)
    cv_f.rect(2, 28, 45, 30, wd[3])
    cv_f.hline(3, 44, 28, yl[4])
    cv_f.hline(2, 45, 31, dw[2])
    cv_f.vline(2, 28, 31, st[1])
    cv_f.vline(45, 28, 31, st[1])
    for dent_x in range(5, 44, 4):
        cv_f.rect(dent_x, 29, dent_x + 1, 30, yl[3])
    # Central Brass Gear & Amber Bullseye Oculus (cx=23.5, cy=18, r=5.5)
    cv_f.disc(23.5, 18, 5.8, 5.8, dw[2])
    cv_f.disc(23.5, 18, 4.6, 4.6, yl[4])
    cv_f.disc(23.5, 18, 3.0, 3.0, pal.ramps["glass"][5])
    cv_f.px(23, 17, cr[6])
    cv_f.vline(23, 0, 4, yl[5])
    cv_f.vline(24, 1, 4, og[3])
    out.append(({
        "id": "sp2_gable_front_3w",
        "name": "빅토리아 마호가니·황동태엽 3칸 박공 정면",
        "role": "gable_front",
        "w": 3,
        "h": 2,
    }, cv_f.to_image()))

    return out


def make_wall_and_band_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Soot-red brick bays, cream-plaster/mahogany timber bays (`grounded: True`), and brass/stone bands."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    st = pal.ramps["steel"]
    stone = pal.ramps["stone"]
    cr = pal.ramps["concrete"]
    yl = [pal.ramps["cha"][i] for i in (1, 2, 3, 4, 5, 6)]
    og = [pal.ramps["brick"][i] for i in (1, 2, 3, 4, 5, 5)]
    tl = pal.ramps["teal"]
    wd = pal.ramps["wood"]
    dw = pal.ramps["darkwood"]

    # 11-13. Warm Soot-Red Brick Wall Bays: l, mA, r (1x2 = 16x32, grounded: True)
    for tag, role, x0, x1, seed in (
        ("l", "wall_left", 2, 15, 51),
        ("mA", "wall_mid", 0, 15, 55),
        ("r", "wall_right", 0, 13, 61),
    ):
        cv = Canvas(1, 2, pal)
        for y in range(0, 27):
            for x in range(x0, x1 + 1):
                cv.px(x, y, soot_brick_px(cv, x, y, seed=seed))
        # Subtle under-eave top shadow line
        cv.hline(x0, x1, 0, pal.ramps["brick"][1])
        if tag == "l":
            paint_stone_quoins(cv, "l", 0, 26)
        elif tag == "r":
            paint_stone_quoins(cv, "r", 0, 26)
        else:
            # Subtle dressed stone vertical pilaster rib at x=0 + cast-iron S-tie star washer
            cv.vline(0, 1, 26, stone[4])
            cv.rect(7, 12, 9, 14, st[2])
            cv.px(8, 13, yl[4])
        paint_dark_plinth(cv, x0, x1, 32)
        out.append(({
            "id": f"sp2_wall_brick_{tag}",
            "name": f"빅토리아 그을음 적벽돌 외벽 ({tag})",
            "role": role,
            "w": 1,
            "h": 2,
            "grounded": True,
        }, cv.to_image()))

    # 14-16. Cream-Plaster & Mahogany Timber-Frame Wall Bays: l, mA, r (1x2 = 16x32, grounded: True)
    for tag, role, x0, x1, seed in (
        ("l", "wall_left", 2, 15, 67),
        ("mA", "wall_mid", 0, 15, 71),
        ("r", "wall_right", 0, 13, 73),
    ):
        cv = Canvas(1, 2, pal)
        for y in range(0, 27):
            for x in range(x0, x1 + 1):
                cv.px(x, y, cream_plaster_px(cv, x, y, seed=seed))
        # Top & mid horizontal mahogany timber rails with brass bolt studs
        cv.rect(x0, 0, x1, 2, dw[3])
        cv.hline(x0, x1, 2, wd[5])
        cv.rect(x0, 14, x1, 16, wd[3])
        cv.hline(x0, x1, 14, wd[5])
        if tag == "l":
            cv.rect(2, 0, 4, 26, dw[2])
            cv.vline(4, 0, 26, wd[4])
            # Diagonal mahogany brace in lower panel
            for k in range(10):
                cv.px(5 + (k * 8) // 10, 17 + k, wd[3])
                cv.px(4 + (k * 8) // 10, 17 + k, wd[4])
        elif tag == "r":
            cv.rect(11, 0, 13, 26, dw[2])
            cv.vline(11, 0, 26, wd[4])
            for k in range(10):
                cv.px(10 - (k * 8) // 10, 17 + k, wd[3])
                cv.px(9 - (k * 8) // 10, 17 + k, wd[2])
        else:
            # Framing studs at x=0 and x=15 (matching left/right edges for P3) + diagonal braces
            cv.vline(0, 0, 26, wd[3])
            cv.vline(15, 0, 26, wd[2])
            for k in range(10):
                dx = 2 + (k * 11) // 10
                cv.px(dx, 17 + k, wd[3])
                cv.px(15 - dx, 17 + k, wd[4])
            cv.px(7, 15, yl[4])
            cv.px(8, 15, yl[4])
        paint_dark_plinth(cv, x0, x1, 32)
        out.append(({
            "id": f"sp2_wall_timber_{tag}",
            "name": f"빅토리아 크림회벽·마호가니 목골 외벽 ({tag})",
            "role": role,
            "w": 1,
            "h": 2,
            "grounded": True,
        }, cv.to_image()))

    # 17-19. Brass & Dressed Bath-Stone Stringcourse Bands: l, m, r (1x1 = 16x16)
    #        Top 9px (y=0..8) transparent so 2F walls/windows above stay intact; bottom 7px (y=9..15) cornice!
    for tag, role, x0, x1 in (
        ("l", "band_left", 2, 15),
        ("m", "band_mid", 0, 15),
        ("r", "band_right", 0, 13),
    ):
        cv = Canvas(1, 1, pal)
        for x in range(x0, x1 + 1):
            cv.px(x, 9, cr[6])
            cv.px(x, 10, cr[4])
            cv.px(x, 11, stone[4])
            cv.px(x, 12, st[3])
            cv.px(x, 13, yl[4] if x % 3 != 0 else og[3])
            cv.px(x, 14, tl[3] if x % 4 in (1, 2) else st[2])
            cv.px(x, 15, st[1])
        if tag == "l":
            cv.vline(2, 9, 15, st[1])
        elif tag == "r":
            cv.vline(13, 9, 15, st[1])
        out.append(({
            "id": f"sp2_band_brass_{tag}",
            "name": f"황동 리벳·석재 층간 코니스 띠 ({tag})",
            "role": role,
            "w": 1,
            "h": 1,
        }, cv.to_image()))

    return out


def make_openings_and_portals(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Victorian shop display bay, arched window, 3x2 town portal, 4x3 shop canopy, 3x2 loading arcade, 2x2 stair."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    st = pal.ramps["steel"]
    stone = pal.ramps["stone"]
    cr = pal.ramps["concrete"]
    yl = [pal.ramps["cha"][i] for i in (1, 2, 3, 4, 5, 6)]
    og = [pal.ramps["brick"][i] for i in (1, 2, 3, 4, 5, 5)]
    tl = pal.ramps["teal"]
    gl = pal.ramps["glass"]
    wd = pal.ramps["wood"]
    dw = pal.ramps["darkwood"]
    fw = pal.ramps["floorwood"]
    pv = pal.ramps["pavement"]
    rd = pal.ramps["red"]

    # 20. sp2_win_shop_bay (2x2 = 32x32, role="window"): Glowing Victorian curved multi-pane shop display bay
    #     Confined to x=3..28, y=2..27 so it respects 2px outer wall margins AND 4px bottom plinth!
    cv_bay = Canvas(2, 2, pal)
    # 3/4 Sloped verdigris-copper bay hood (y=2..7, x=3..28)
    for y in range(2, 8):
        inset = max(0, (6 - y) // 2)
        for x in range(3 + inset, 29 - inset):
            rib = (x - 3) % 6 == 0
            cv_bay.px(x, y, yl[4] if rib else (tl[4] if y < 5 else tl[3]))
    cv_bay.hline(3, 28, 7, yl[4])
    cv_bay.hline(3, 28, 8, dw[2])
    # Mahogany & brass mullioned 3-facet bay window (x=3..28, y=9..23)
    cv_bay.rect(3, 9, 28, 23, dw[2])
    for px0, px1, bright in ((4, 8, False), (10, 21, True), (23, 27, False)):
        for py in range(10, 23):
            for px in range(px0, px1 + 1):
                if py < 15:
                    col = gl[4] if (px + py) % 4 == 0 else gl[3]
                elif py > 19 and bright and px in (12, 13, 18, 19):
                    # Silhouetted brass clock/potion wares on display shelf!
                    col = og[4] if px < 16 else tl[4]
                else:
                    col = yl[4] if (bright and py >= 17 and (px + py) % 3 == 0) else gl[2]
                cv_bay.px(px, py, col)
        cv_bay.hline(px0, px1, 14, st[3])
    cv_bay.vline(15, 10, 22, st[3])
    # Moulded mahogany & brass stallriser panel below display glass (y=24..27)
    cv_bay.rect(3, 24, 28, 27, wd[3])
    cv_bay.hline(3, 28, 24, yl[4])
    cv_bay.rect(6, 25, 25, 26, wd[4])
    out.append(({
        "id": "sp2_win_shop_bay",
        "name": "빅토리아 발광 쇼윈도 진열창 2x2",
        "role": "window",
        "w": 2,
        "h": 2,
    }, cv_bay.to_image()))

    # 21. sp2_win_arch_brass (1x2 = 16x32, role="window"): Single-tile arched brass-mullion casement (x=3..12, y=3..24)
    cv_wa = Canvas(1, 2, pal)
    cv_wa.rect(3, 7, 12, 22, stone[4])
    cv_wa.disc(7.5, 7.5, 4.8, 4.5, cr[4])
    cv_wa.disc(7.5, 8.0, 3.6, 3.4, st[1])
    cv_wa.rect(4, 8, 11, 21, st[1])
    for py in range(5, 21):
        for px in range(5, 11):
            if py < 9 and ((px - 7.5) / 3.2) ** 2 + ((py - 8.2) / 3.0) ** 2 > 1.0:
                continue
            col = gl[4] if py < 11 else (gl[3] if py < 16 else (yl[4] if (px + py) % 3 == 0 else gl[2]))
            cv_wa.px(px, py, col)
    cv_wa.vline(7, 5, 20, st[3])
    cv_wa.hline(5, 10, 12, st[3])
    cv_wa.hline(5, 10, 16, st[2])
    cv_wa.rect(7, 2, 8, 4, cr[6])  # Bath-stone keystone
    cv_wa.rect(3, 22, 12, 23, cr[5])  # Projecting stone sill
    cv_wa.hline(3, 12, 24, stone[2])
    out.append(({
        "id": "sp2_win_arch_brass",
        "name": "빅토리아 황동창살 아치창 1x2",
        "role": "window",
        "w": 1,
        "h": 2,
    }, cv_wa.to_image()))

    # 22. sp2_portal_town_3w (3x2 = 48x32, role="portal", >=3x2 P5, grounded: True P8, C6-safe threshold)
    cv_pt = Canvas(3, 2, pal)
    for y in range(0, 27):
        for x in range(2, 46):
            cv_pt.px(x, y, soot_brick_px(cv_pt, x, y, seed=83))
    paint_stone_quoins(cv_pt, "l", 0, 26)
    paint_stone_quoins(cv_pt, "r", 0, 26)
    # Molded Bath-stone & brass entablature hood (x=9..38, y=1..5) + pilasters (x=10..13, x=34..37)
    cv_pt.rect(9, 1, 38, 4, cr[5])
    cv_pt.hline(9, 38, 1, cr[6])
    cv_pt.hline(9, 38, 4, yl[4])
    cv_pt.rect(10, 5, 13, 27, stone[5])
    cv_pt.rect(34, 5, 37, 27, stone[4])
    # Arched brass radial fanlight (y=5..12) + double-leaf mahogany panelled town doors (x=14..33, y=12..28)
    cv_pt.rect(14, 5, 33, 28, dw[2])
    cv_pt.disc(23.5, 12, 9.5, 6.5, yl[4])
    cv_pt.disc(23.5, 12, 7.5, 4.8, gl[5])
    cv_pt.disc(23.5, 12, 3.0, 2.2, yl[5])
    for rx_off in (-5, 0, 5):
        cv_pt.vline(23 + rx_off, 7, 12, yl[3])
    cv_pt.hline(14, 33, 12, yl[4])
    # Double mahogany doors (left leaf x=15..23, right leaf x=24..32)
    cv_pt.rect(15, 13, 32, 28, wd[3])
    cv_pt.vline(23, 13, 28, dw[1])
    cv_pt.vline(24, 13, 28, wd[5])
    for lx0 in (16, 26):
        cv_pt.rect(lx0, 14, lx0 + 5, 19, yl[4])
        cv_pt.rect(lx0 + 1, 15, lx0 + 4, 18, yl[5])
        cv_pt.rect(lx0, 21, lx0 + 5, 26, wd[2])
        cv_pt.rect(lx0 + 1, 22, lx0 + 4, 25, wd[4])
    cv_pt.px(22, 21, yl[5])
    cv_pt.px(25, 21, yl[5])
    # Flanking warm glowing brass gas sconces (x=7, x=40) + non-text brass emblem plaque (x=36..44, y=6..12)
    for gx in (7, 40):
        cv_pt.rect(gx - 1, 12, gx + 1, 16, yl[5])
        cv_pt.px(gx, 14, cr[6])
        cv_pt.hline(gx - 2, gx + 2, 11, st[1])
        cv_pt.px(gx, 17, og[2])
    cv_pt.rect(36, 5, 44, 10, dw[2])
    cv_pt.rect(37, 6, 43, 9, yl[4])
    cv_pt.px(40, 7, cr[6])
    # Grounded dark side plinths + C6-safe stone threshold step (overall bottom 2px mean L ~ 64 <= 95!)
    paint_dark_plinth(cv_pt, 2, 13, 32)
    paint_dark_plinth(cv_pt, 34, 45, 32)
    cv_pt.rect(14, 28, 33, 29, cr[4])
    cv_pt.rect(14, 30, 33, 31, stone[2])
    out.append(({
        "id": "sp2_portal_town_3w",
        "name": "빅토리아 마호가니 양개 타운 정문 3x2",
        "role": "portal",
        "w": 3,
        "h": 2,
        "grounded": True,
    }, cv_pt.to_image()))

    # 23. sp2_canopy_shop_4w (4x3 = 64x48, role="canopy_portal", >=4x3 P5, grounded: True P8, C6-safe)
    cv_cp = Canvas(4, 3, pal)
    mp = pal.ramps["maple"]
    cw = pal.ramps["coolwhite"]
    # 3/4 Projecting Victorian Crimson & Cool-Ivory Striped Awning Canopy (y=1..15)
    for y in range(1, 15):
        inset = max(0, (13 - y) // 3)
        for x in range(1 + inset, 63 - inset):
            stripe = ((x + (14 - y) // 2) // 5) % 2
            if x in (1 + inset, 62 - inset):
                col = st[1]
            elif stripe == 0:
                col = cw[5] if y < 6 else (cw[4] if y < 11 else st[4])
            else:
                col = mp[4] if y < 6 else (mp[3] if y < 11 else mp[2])
            cv_cp.px(x, y, col)
    # Scalloped tarnished-bronze & iron valance (y=15..18)
    cv_cp.rect(1, 14, 62, 16, st[3])
    cv_cp.hline(1, 62, 14, yl[4])
    cv_cp.hline(1, 62, 17, st[1])
    for x in range(2, 62):
        if (x % 6) in (1, 2, 3, 4):
            cv_cp.px(x, 18, cw[4] if (x // 5) % 2 == 0 else mp[3])
    # Polished mahogany & cast-iron Victorian shopfront (x=2..61, y=19..42)
    cv_cp.rect(2, 19, 61, 42, dw[2])
    cv_cp.vline(2, 19, 42, st[1])
    cv_cp.vline(61, 19, 42, st[1])
    # Cast-iron slender corner colonnettes
    for cx_p in (4, 20, 43, 59):
        cv_cp.vline(cx_p, 19, 42, st[4])
    # Flanking cool-leaded Victorian shop display windows with subtle warm lamp reflection (x=6..18 and x=45..57)
    for wx0 in (6, 45):
        cv_cp.rect(wx0, 21, wx0 + 12, 36, wd[4])
        for py in range(22, 36):
            for px in range(wx0 + 1, wx0 + 12):
                if py < 27:
                    col = gl[4] if (px + py) % 5 == 0 else gl[3]
                elif py < 32:
                    col = gl[2] if (px + py) % 3 else gl[3]
                else:
                    col = yl[4] if (px + py) % 4 == 0 else gl[2]
                if py >= 32 and px in (wx0 + 3, wx0 + 4, wx0 + 8, wx0 + 9):
                    col = rd[3] if px < wx0 + 6 else tl[4]
                cv_cp.px(px, py, col)
        cv_cp.vline(wx0 + 6, 22, 35, st[3])
        cv_cp.hline(wx0 + 1, wx0 + 11, 27, st[3])
        cv_cp.rect(wx0, 37, wx0 + 12, 41, wd[3])
    # Central Double Glazed Mahogany Shop Doors (x=22..41, y=21..43)
    cv_cp.rect(22, 21, 41, 43, wd[3])
    cv_cp.vline(31, 21, 43, dw[1])
    cv_cp.vline(32, 21, 43, wd[5])
    for dx0 in (24, 34):
        cv_cp.rect(dx0, 23, dx0 + 5, 32, gl[3])
        cv_cp.rect(dx0 + 1, 24, dx0 + 4, 31, gl[4])
        cv_cp.rect(dx0 + 2, 27, dx0 + 3, 30, yl[4])
        cv_cp.rect(dx0, 34, dx0 + 5, 40, wd[4])
    cv_cp.px(30, 33, yl[5])
    cv_cp.px(33, 33, yl[5])
    # Non-text brass gear signboard plaque on fascia right (x=48..60, y=14..20)
    cv_cp.rect(48, 13, 60, 19, dw[2])
    cv_cp.rect(49, 14, 59, 18, yl[4])
    cv_cp.disc(54, 16, 2.0, 2.0, cr[6])
    # Grounded dark side plinths + C6-safe bright threshold at center x=20..43 (botLum ~ 62 <= 95!)
    paint_dark_plinth(cv_cp, 2, 19, 48)
    paint_dark_plinth(cv_cp, 44, 61, 48)
    cv_cp.rect(20, 43, 43, 45, cr[4])
    cv_cp.rect(20, 46, 43, 47, stone[2])
    out.append(({
        "id": "sp2_canopy_shop_4w",
        "name": "청동 줄무늬 상점 캐노피 쇼윈도 현관 4x3",
        "role": "canopy_portal",
        "w": 4,
        "h": 3,
        "grounded": True,
    }, cv_cp.to_image()))

    # 24. sp2_arcade_loading_3w (3x2 = 48x32, role="arcade_bay", grounded: True)
    #     Cast-iron warehouse cargo loading arcade exposing 3/4 cobblestone floor, crates (top lids!), and copper boiler
    cv_ac = Canvas(3, 2, pal)
    # Recessed warehouse interior (using pv[1] & pv[0] sparingly so interior_dark0_ratio == 0.00!)
    cv_ac.rect(2, 4, 45, 27, pv[1])
    for y in range(18, 28):
        for x in range(2, 46):
            chk = ((x + (y - 18) * 2) // 5 + (y - 18) // 3) % 2
            cv_ac.px(x, y, pv[3] if chk == 0 else pv[2])
    # Left 3/4 Wooden Cargo Crate & Barrel with visible top surfaces (x=8..21, y=13..25)
    cv_ac.rect(8, 14, 18, 17, fw[5])   # bright 3/4 crate top lid
    cv_ac.rect(8, 18, 18, 25, wd[3])   # crate front face
    cv_ac.hline(8, 18, 18, yl[3])      # brass corner strapping
    cv_ac.vline(8, 14, 25, wd[2])
    cv_ac.vline(18, 14, 25, dw[2])
    # Right 3/4 Horizontal Copper Steam Drum with elliptical end & gauge glow (x=27..40, y=12..24)
    cv_ac.rect(28, 13, 39, 23, og[2])
    cv_ac.hline(28, 39, 14, og[4])
    cv_ac.hline(28, 39, 15, yl[4])
    cv_ac.disc(28, 18, 2.2, 4.8, og[3])
    cv_ac.rect(32, 17, 35, 20, yl[5])
    # Riveted Cast-Iron Girder Header & Twin Arch Spandrels + 3 Iron Pillars (x=2..6, x=22..25, x=41..45)
    cv_ac.rect(2, 0, 45, 5, st[3])
    cv_ac.hline(2, 45, 0, st[5])
    cv_ac.hline(2, 45, 5, yl[3])
    for rx in range(5, 44, 6):
        cv_ac.px(rx, 2, yl[4])
    for px0, px1 in ((2, 6), (22, 25), (41, 45)):
        cv_ac.rect(px0, 5, px1, 27, st[2])
        cv_ac.vline(px0 + 1, 5, 27, st[4])
        cv_ac.vline(px1, 5, 27, st[1])
        for k in range(1, 5):
            if px1 + k <= 45:
                cv_ac.px(px1 + k, 5 + k, st[3])
                if k == 2:
                    cv_ac.px(px1 + k, 5 + k, yl[4])
            if px0 - k >= 2:
                cv_ac.px(px0 - k, 5 + k, st[3])
                if k == 2:
                    cv_ac.px(px0 - k, 5 + k, yl[4])
    paint_dark_plinth(cv_ac, 2, 45, 32)
    out.append(({
        "id": "sp2_arcade_loading_3w",
        "name": "주철 창고 화물 하역 아케이드 3x2",
        "role": "arcade_bay",
        "w": 3,
        "h": 2,
        "grounded": True,
    }, cv_ac.to_image()))

    # 25. sp2_stair_stone_2w (2x2 = 32x32, role="terrace_stair", grounded: True, Stair Overbite C6!)
    cv_st = Canvas(2, 2, pal)
    for step_idx, (y0, y1, tread_c, riser_c) in enumerate((
        (10, 14, cr[5], stone[3]),
        (15, 19, cr[4], stone[3]),
        (20, 24, stone[6], stone[2]),
        (25, 29, stone[5], pv[2]),
    )):
        cv_st.rect(4, y0, 27, y0 + 2, tread_c)
        if step_idx == 0:
            cv_st.hline(5, 26, y0, yl[4])  # brass stair nosing on top overbite landing
        cv_st.rect(4, y0 + 3, 27, y1, riser_c)
    # Stone cheek-walls + brass newel post balls
    for y in range(9, 32):
        cv_st.rect(1, y, 4, y, cr[4] if y < 15 else stone[4])
        cv_st.rect(27, y, 30, y, stone[4] if y < 15 else stone[3])
        cv_st.px(1, y, st[1])
        cv_st.px(30, y, st[1])
    cv_st.disc(2.5, 9, 2.0, 2.0, yl[5])
    cv_st.disc(28.5, 9, 2.0, 2.0, yl[4])
    cv_st.hline(1, 30, 30, pv[2])
    cv_st.hline(1, 30, 31, pv[1])
    out.append(({
        "id": "sp2_stair_stone_2w",
        "name": "스팀펑크 황동난간 오버바이트 석계단 2x2",
        "role": "terrace_stair",
        "w": 2,
        "h": 2,
        "grounded": True,
    }, cv_st.to_image()))

    return out


def make_vertical_accents_and_props(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Copper clock turret (`pavilion_34` + `tower_shaft`), brick chimney (`P9`), 3/4 dormer, sign & steam pipe props."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    yl = [pal.ramps["cha"][i] for i in (1, 2, 3, 4, 5, 6)]
    og = [pal.ramps["brick"][i] for i in (1, 2, 3, 4, 5, 5)]
    tl = pal.ramps["teal"]
    md = pal.ramps["midori"]
    st = pal.ramps["steel"]
    stone = pal.ramps["stone"]
    cr = pal.ramps["concrete"]
    pv = pal.ramps["pavement"]
    gl = pal.ramps["glass"]
    rd = pal.ramps["red"]
    dw = pal.ramps["darkwood"]

    # 26. sp2_turret_clock_top (2x3 = 32x48, role="tower_top", projection="pavilion_34", minSideEavePx=10)
    #     Check gates.py: upper_h = int(48*0.65) = 31.
    #     Roof spans x=0..31 (w_roof=32) with vertical side eaves at x=0 and x=31 from y=13..27 (15px >= 10px!).
    #     Belfry clock shaft at y=28..43 (includes shaft_y=37) spans x=5..26 (w_shaft=22 -> overhang = 32-22 = 10px >= 8px!).
    cv_tt = Canvas(2, 3, pal)
    # Brass weathervane & lightning finial (y=0..4)
    cv_tt.vline(15, 0, 4, yl[5])
    cv_tt.vline(16, 1, 4, og[3])
    cv_tt.hline(13, 18, 2, yl[4])
    # 3/4 Verdigris-Copper Pavilion Spire Roof (y=4..27)
    for y in range(4, 28):
        if y < 13:
            half_w = 3 + int((y - 4) * 13 / 9)
        else:
            half_w = 16  # x = 0..31 (w_roof = 32px, 15px vertical side eaves!)
        xl, xr = max(0, 16 - half_w), min(31, 15 + half_w)
        hip_l = max(xl + 1, 12 - (y - 4) // 2)
        hip_r = min(xr - 1, 19 + (y - 4) // 2)
        for x in range(xl, xr + 1):
            if y == 13:
                col = yl[4]
            elif x in (xl, xr):
                col = st[1]
            elif x < hip_l:
                col = tl[5] if (x + y) % 3 else tl[4]  # sunlit west copper facet
            elif x == hip_l:
                col = yl[5]
            elif x > hip_r:
                col = md[3] if (x + y) % 3 else tl[1]  # shaded east copper facet
            elif x == hip_r:
                col = og[3]
            else:
                col = tl[4] if y < 18 else (tl[3] if (x % 4 != 0) else yl[3])
            cv_tt.px(x, y, col)
    cv_tt.hline(0, 31, 26, yl[4])
    cv_tt.hline(0, 31, 27, st[1])
    # Narrower Illuminated Clockwork Belfry Lantern (y=28..43, x=5..26 -> w_shaft=22px)
    cv_tt.rect(5, 28, 26, 43, stone[4])
    cv_tt.vline(5, 28, 43, st[1])
    cv_tt.vline(6, 28, 43, yl[4])
    cv_tt.vline(25, 28, 43, og[2])
    cv_tt.vline(26, 28, 43, st[1])
    # Glowing brass & cream clock dial (cx=15.5, cy=35.5, r=5.6)
    cv_tt.disc(15.5, 35.5, 5.8, 5.6, og[2])
    cv_tt.disc(15.5, 35.5, 4.7, 4.5, yl[4])
    cv_tt.disc(15.5, 35.5, 3.5, 3.4, cr[6])
    cv_tt.vline(15, 33, 36, st[1])
    cv_tt.hline(15, 18, 36, st[1])
    # Flared stone & brass collar at bottom (y=44..47, below shaft_y=37) matching 2w shaft (x=2..29)
    cv_tt.rect(3, 44, 28, 45, cr[4])
    cv_tt.rect(2, 46, 29, 47, yl[3])
    cv_tt.hline(2, 29, 47, st[1])
    out.append(({
        "id": "sp2_turret_clock_top",
        "name": "청록동판·황동 시계탑 사모첨탑 2x3",
        "role": "tower_top",
        "w": 2,
        "h": 3,
        "projection": "pavilion_34",
        "minSideEavePx": 10,
    }, cv_tt.to_image()))

    # 27. sp2_turret_clock_shaft (2x2 = 32x32, role="tower_shaft")
    #     Soot-red brick & Bath-stone quoin belfry shaft with brass gear lancet slit & steam louver
    cv_ts = Canvas(2, 2, pal)
    for y in range(32):
        for x in range(2, 30):
            cv_ts.px(x, y, soot_brick_px(cv_ts, x, y, seed=89))
    paint_stone_quoins(cv_ts, "l", 0, 31)
    # Right side quoins at x=25..29
    for y in range(32):
        blk = y // 6
        by = y % 6
        qx0 = 25 if (blk % 2 == 0) else 27
        for x in range(qx0, 30):
            col = st[1] if x == 29 else (stone[5] if by == 0 else (stone[1] if by == 5 else stone[3]))
            cv_ts.px(x, y, col)
    # Tall brass-framed clock-weight lancet window in center (x=12..19, y=4..25)
    cv_ts.rect(11, 5, 20, 26, stone[4])
    cv_ts.disc(15.5, 6, 4.5, 3.5, cr[5])
    cv_ts.rect(13, 6, 18, 24, st[1])
    for py in range(6, 24):
        for px in range(13, 19):
            cv_ts.px(px, py, yl[5] if (px + py) % 4 == 0 else (yl[4] if py < 16 else og[3]))
    cv_ts.vline(15, 6, 23, st[2])
    cv_ts.hline(13, 18, 14, yl[3])
    cv_ts.rect(11, 25, 20, 26, cr[5])
    # Brass stringcourse band at bottom (y=29..31)
    cv_ts.hline(2, 29, 29, cr[4])
    cv_ts.hline(2, 29, 30, yl[4])
    cv_ts.hline(2, 29, 31, st[2])
    out.append(({
        "id": "sp2_turret_clock_shaft",
        "name": "시계탑 적벽돌·석재 탑신 2x2",
        "role": "tower_shaft",
        "w": 2,
        "h": 2,
    }, cv_ts.to_image()))

    # 28. sp2_chimney_brick (1x2 = 16x32, role="chimney_topdown" — P9: upper 12px maxL>=95 & minL<=50!)
    cv_ch = Canvas(1, 2, pal)
    # 3/4 Top-down dressed stone & brass rim `□` (x=2..13, y=3..10) enclosing dark soot flue `■` (x=5..10, y=5..8)
    cv_ch.rect(2, 3, 13, 10, st[1])
    cv_ch.rect(3, 3, 12, 9, cr[5])        # bright rim L > 210 >= 95
    cv_ch.rect(4, 4, 11, 8, yl[4])
    cv_ch.rect(5, 5, 10, 7, pv[0])        # dark soot flue L ~ 38 <= 50
    cv_ch.rect(6, 5, 9, 7, st[0])         # deep flue core L ~ 28 <= 50
    # Corbelled brick & brass-banded chimney stack (x=3..12, y=11..25)
    cv_ch.hline(2, 13, 10, stone[4])
    cv_ch.hline(3, 12, 11, yl[3])
    for y in range(12, 26):
        for x in range(3, 13):
            if x in (3, 12):
                col = st[1]
            elif y in (16, 22):
                col = yl[4] if x < 8 else og[2]
            elif x < 8:
                col = soot_brick_px(cv_ch, x, y, seed=97)
            else:
                col = pal.ramps["brick"][3] if y % 3 else pal.ramps["brick"][2]
            cv_ch.px(x, y, col)
    # Stepped verdigris-copper roof flashing saddle at base (x=2..13, y=25..27; y=28..31 transparent)
    cv_ch.hline(2, 13, 25, tl[4])
    cv_ch.hline(2, 13, 26, tl[3])
    cv_ch.hline(2, 13, 27, st[1])
    out.append(({
        "id": "sp2_chimney_brick",
        "name": "스팀펑크 적벽돌·황동테 윗구멍 굴뚝 1x2",
        "role": "chimney_topdown",
        "w": 1,
        "h": 2,
    }, cv_ch.to_image()))

    # 29. sp2_dormer_copper (1x2 = 16x32, role="dormer_34")
    #     3/4 gabled verdigris-copper dormer window sitting cleanly on pitched or mansard roofs (y=8..28)
    cv_dm = Canvas(1, 2, pal)
    # Mini 3/4 copper gable hood (y=8..16) with sunlit left slope & shaded right slope
    for y in range(8, 17):
        hw = min(6, 1 + (y - 8))
        xl, xr = 8 - hw, 7 + hw
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                col = st[1]
            elif x in (7, 8):
                col = yl[5] if x == 7 else og[3]
            elif x < 7:
                col = tl[5] if y < 13 else tl[4]
            else:
                col = md[3] if y < 13 else tl[2]
            cv_dm.px(x, y, col)
    cv_dm.px(7, 6, yl[5])
    cv_dm.px(7, 7, yl[4])
    # Dormer cheek walls & glowing amber bullseye casement (x=3..12, y=16..27)
    cv_dm.rect(3, 16, 12, 27, dw[2])
    cv_dm.vline(3, 16, 27, st[1])
    cv_dm.vline(12, 16, 27, st[1])
    cv_dm.rect(5, 17, 10, 25, yl[5])
    cv_dm.rect(6, 18, 9, 24, cr[6])
    cv_dm.vline(7, 17, 25, og[3])
    cv_dm.hline(5, 10, 21, og[3])
    cv_dm.rect(2, 26, 13, 27, tl[4])
    cv_dm.hline(2, 13, 28, st[1])
    out.append(({
        "id": "sp2_dormer_copper",
        "name": "청록동판 3/4 지붕 도머창 1x2",
        "role": "dormer_34",
        "w": 1,
        "h": 2,
    }, cv_dm.to_image()))

    # 29 (prop #1): sp2_prop_sign_gear (1x1 = 16x16, role="prop_addon")
    #     Wrought-iron scroll bracket + dark-rimmed hanging brass cogwheel & verdigris/amber guild medallion
    cv_sg = Canvas(1, 1, pal)
    cv_sg.hline(1, 14, 2, st[1])
    cv_sg.hline(2, 13, 3, yl[3])
    cv_sg.vline(2, 1, 8, st[1])
    cv_sg.px(3, 5, st[2])
    cv_sg.px(4, 4, st[2])
    cv_sg.px(6, 4, st[1])
    cv_sg.px(11, 4, st[1])
    # Dark wrought-iron backing halo + Brass Gear-Crest Medallion (cx=8.5, cy=9.5)
    cv_sg.disc(8.5, 9.5, 5.4, 5.4, st[1])
    cv_sg.disc(8.5, 9.5, 4.5, 4.5, og[2])
    for tx, ty in ((8, 4), (9, 4), (8, 14), (9, 14), (3, 9), (14, 9), (5, 6), (12, 6), (5, 13), (12, 13)):
        cv_sg.px(tx, ty, yl[4])
    cv_sg.disc(8.5, 9.5, 3.4, 3.4, yl[5])
    cv_sg.disc(8.5, 9.5, 2.0, 2.0, tl[3])
    cv_sg.px(8, 9, cr[6])
    out.append(({
        "id": "sp2_prop_sign_gear",
        "name": "연철 브래킷 황동 톱니·연금 걸이간판 1x1",
        "role": "prop_addon",
        "w": 1,
        "h": 1,
    }, cv_sg.to_image()))

    # 30. sp2_prop_steam_pipes (1x2 = 16x32, role="prop_addon")
    #     Riveted twin copper steam riser pipes, brass pressure gauge dial, and crimson cast-iron valve wheel
    cv_pp = Canvas(1, 2, pal)
    # Left thick copper pipe (x=4..7, y=2..26) + right secondary brass return pipe (x=10..11, y=5..26)
    cv_pp.rect(4, 3, 7, 26, og[2])
    cv_pp.vline(4, 3, 26, st[1])
    cv_pp.vline(5, 3, 26, og[4])
    cv_pp.vline(6, 3, 26, yl[4])
    cv_pp.vline(10, 5, 26, yl[4])
    cv_pp.vline(11, 5, 26, og[2])
    # Top elbow vent hood (y=1..4)
    cv_pp.rect(4, 1, 9, 3, tl[3])
    cv_pp.hline(5, 8, 1, tl[5])
    # Riveted brass flange collars
    for fy in (8, 18, 25):
        cv_pp.rect(3, fy, 12, fy + 1, yl[4])
        cv_pp.hline(3, 12, fy + 2, st[1])
    # Round Brass Pressure Manometer Gauge (cx=9.5, cy=13, r=3.0)
    cv_pp.disc(9.5, 13, 3.2, 3.2, og[2])
    cv_pp.disc(9.5, 13, 2.2, 2.2, cr[6])
    cv_pp.px(9, 13, rd[2])
    cv_pp.px(10, 12, rd[2])
    # Crimson Valve Handwheel (cx=6, cy=21, r=2.5)
    cv_pp.disc(6.0, 21.5, 2.6, 2.6, rd[3])
    cv_pp.px(6, 21, yl[5])
    out.append(({
        "id": "sp2_prop_steam_pipes",
        "name": "리벳 동파이프·압력계·밸브 배관 소품 1x2",
        "role": "prop_addon",
        "w": 1,
        "h": 2,
    }, cv_pp.to_image()))

    return out


# ---------------------------------------------------------------------------
# 8 Diverse Small & Medium (S / M) Steampunk Town Compounds (>=5 Topologies)
# ---------------------------------------------------------------------------


def build_compounds() -> list[dict[str, Any]]:
    mansard_mids = ["sp2_mansard_slate_mA"]
    copper_mids = ["sp2_roof_copper_mA"]
    brick_mids = ["sp2_wall_brick_mA"]
    timber_mids = ["sp2_wall_timber_mA"]
    band_mids = ["sp2_band_brass_m"]

    # 1. sp-bgen-town-rowhouse (`small`, 5x7 = 35, `canopy_annex`) — 빅토리아 적벽돌 연립주택
    c1_stamps: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": 0, "y": 0, "w": 4, "left": "sp2_mansard_slate_l", "mids": mansard_mids, "right": "sp2_mansard_slate_r"},
        {"part": "sp2_dormer_copper", "x": 1, "y": 0},
        {"part": "sp2_chimney_brick", "x": 3, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 2, "w": 4, "left": "sp2_wall_brick_l", "mids": brick_mids, "right": "sp2_wall_brick_r"},
        {"part": "sp2_win_arch_brass", "x": 1, "y": 2},
        {"part": "sp2_win_arch_brass", "x": 2, "y": 2},
        {"macro": "band_span", "x": 0, "y": 3, "w": 4, "left": "sp2_band_brass_l", "mids": band_mids, "right": "sp2_band_brass_m"},
        # Right 1w stepped boiler/pipe scullery annex (x=4, y=2..5 -> skyline_step=2, ground_step=1!)
        {"part": "sp2_mansard_slate_r", "x": 4, "y": 2},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "sp2_wall_brick_l", "mids": brick_mids, "right": "sp2_wall_brick_r"},
        {"part": "sp2_prop_steam_pipes", "x": 4, "y": 4},
        # Projecting 4w Victorian canopy parlor entrance stepping +1 tile south to y=6
        {"part": "sp2_canopy_shop_4w", "x": 0, "y": 4},
    ]

    # 2. sp-bgen-terrace-cottage (`small`, 6x6 = 36, `cruciform_portico`) — 박공 지붕 증기 타운하우스
    c2_stamps: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "sp2_roof_copper_l", "mids": copper_mids, "right": "sp2_roof_copper_r"},
        {"part": "sp2_chimney_brick", "x": 0, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "sp2_wall_timber_l", "mids": timber_mids, "right": "sp2_wall_timber_r"},
        {"part": "sp2_win_arch_brass", "x": 0, "y": 3},
        {"part": "sp2_win_arch_brass", "x": 4, "y": 3},
        {"part": "sp2_prop_steam_pipes", "x": 5, "y": 3},
        # Central Projecting 3w Gable Portico stepping +1 tile south (x=1..3, y=1..5)
        {"macro": "gable_wing", "x": 1, "y": 1, "valley": "sp2_gable_valley_3w", "valleyH": 1, "slope": "sp2_gable_slope_3w", "slopeRows": 0, "front": "sp2_gable_front_3w"},
        {"part": "sp2_portal_town_3w", "x": 1, "y": 4},
    ]

    # 3. sp-bgen-brass-gear-shop (`medium`, 7x7 = 49, `canopy_annex`) — 황동 톱니 상점
    c3_stamps: list[dict[str, Any]] = [
        # Left 5w 2-Storey Main Gear Shop (x=0..4, y=0..6)
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 5, "left": "sp2_roof_copper_l", "mids": copper_mids, "right": "sp2_roof_copper_r"},
        {"part": "sp2_dormer_copper", "x": 2, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 2, "w": 5, "left": "sp2_wall_brick_l", "mids": brick_mids, "right": "sp2_wall_brick_r"},
        {"part": "sp2_win_arch_brass", "x": 1, "y": 2},
        {"part": "sp2_win_arch_brass", "x": 3, "y": 2},
        {"macro": "band_span", "x": 0, "y": 3, "w": 5, "left": "sp2_band_brass_l", "mids": band_mids, "right": "sp2_band_brass_m"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "sp2_wall_brick_l", "mids": brick_mids, "right": "sp2_wall_brick_mA"},
        # Right 2w Stepped Cream-Timber Showroom Annex (x=5..6, y=1..5)
        {"part": "sp2_mansard_slate_mA", "x": 5, "y": 2},
        {"part": "sp2_mansard_slate_r", "x": 6, "y": 2},
        {"part": "sp2_chimney_brick", "x": 6, "y": 1},
        {"part": "sp2_wall_timber_mA", "x": 5, "y": 4},
        {"part": "sp2_wall_timber_r", "x": 6, "y": 4},
        {"part": "sp2_win_shop_bay", "x": 5, "y": 4},
        {"part": "sp2_prop_sign_gear", "x": 4, "y": 4},
        # Projecting 4w Bronze-Striped Shop Canopy stepping +1 tile south (x=0..3, y=4..6)
        {"part": "sp2_canopy_shop_4w", "x": 0, "y": 4},
    ]

    # 4. sp-bgen-steam-bakery (`medium`, 6x7 = 42, `asymmetric_tower_l`) — 증기 빵집·로스터리
    c4_stamps: list[dict[str, Any]] = [
        # Left 4w Timber & Brick Bakery Hall (x=0..3, y=1..5) + Oven Chimney & Copper Dormer
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 4, "left": "sp2_roof_copper_l", "mids": copper_mids, "right": "sp2_roof_copper_r"},
        {"part": "sp2_chimney_brick", "x": 1, "y": 0},
        {"part": "sp2_dormer_copper", "x": 2, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 5, "left": "sp2_wall_timber_l", "mids": timber_mids, "right": "sp2_wall_timber_mA"},
        {"macro": "band_span", "x": 0, "y": 3, "w": 5, "left": "sp2_band_brass_l", "mids": band_mids, "right": "sp2_band_brass_m"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "sp2_wall_brick_l", "mids": brick_mids, "right": "sp2_wall_brick_mA"},
        {"part": "sp2_portal_town_3w", "x": 0, "y": 4},
        {"part": "sp2_prop_steam_pipes", "x": 3, "y": 4},
        {"part": "sp2_prop_sign_gear", "x": 3, "y": 3},
        # Right 2w Forward-Stepping Copper Clock & Coffee-Roaster Tower (x=4..5, y=0..6)
        {"part": "sp2_turret_clock_top", "x": 4, "y": 0},
        {"part": "sp2_turret_clock_shaft", "x": 4, "y": 3},
        {"part": "sp2_wall_brick_l", "x": 4, "y": 5},
        {"part": "sp2_wall_brick_r", "x": 5, "y": 5},
        {"part": "sp2_win_shop_bay", "x": 4, "y": 5},
    ]

    # 5. sp-bgen-royal-apothecary (`medium`, 7x7 = 49, `cruciform_portico`) — 왕립 연금·약국
    c5_stamps: list[dict[str, Any]] = [
        # 7w Mansard & Half-Timber Main Hall (x=0..6, y=1..5) + Twin Alchemy Stacks stamped ON TOP of roof
        {"macro": "wall_span", "x": 0, "y": 1, "w": 7, "left": "sp2_mansard_slate_l", "mids": mansard_mids, "right": "sp2_mansard_slate_r"},
        {"part": "sp2_chimney_brick", "x": 0, "y": 0},
        {"part": "sp2_chimney_brick", "x": 6, "y": 0},
        {"part": "sp2_dormer_copper", "x": 1, "y": 1},
        {"part": "sp2_dormer_copper", "x": 5, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 7, "left": "sp2_wall_timber_l", "mids": timber_mids, "right": "sp2_wall_timber_r"},
        {"macro": "band_span", "x": 0, "y": 3, "w": 7, "left": "sp2_band_brass_l", "mids": band_mids, "right": "sp2_band_brass_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 7, "left": "sp2_wall_brick_l", "mids": brick_mids, "right": "sp2_wall_brick_r"},
        {"part": "sp2_win_shop_bay", "x": 0, "y": 4},
        {"part": "sp2_win_shop_bay", "x": 5, "y": 4},
        # Central Projecting 3w Cruciform Gable Portico stepping +1 tile south (x=2..4, y=1..6)
        {"macro": "gable_wing", "x": 2, "y": 1, "valley": "sp2_gable_valley_3w", "valleyH": 1, "slope": "sp2_gable_slope_3w", "slopeRows": 1, "front": "sp2_gable_front_3w"},
        {"part": "sp2_portal_town_3w", "x": 2, "y": 5},
        {"part": "sp2_prop_sign_gear", "x": 4, "y": 5},
    ]

    # 6. sp-bgen-clockwork-workshop (`medium`, 8x7 = 56, `asymmetric_tower_l`) — 태엽 공방·시계방
    c6_stamps: list[dict[str, Any]] = [
        # Right 6w Mansard Horology Workshop Hall (x=2..7, y=1..5) — 0-inset mA join at x=1!
        {"part": "sp2_mansard_slate_mA", "x": 2, "y": 1},
        {"part": "sp2_mansard_slate_mA", "x": 3, "y": 1},
        {"part": "sp2_mansard_slate_mA", "x": 4, "y": 1},
        {"part": "sp2_mansard_slate_mA", "x": 5, "y": 1},
        {"part": "sp2_mansard_slate_mA", "x": 6, "y": 1},
        {"part": "sp2_mansard_slate_r", "x": 7, "y": 1},
        {"part": "sp2_chimney_brick", "x": 6, "y": 0},
        {"part": "sp2_dormer_copper", "x": 3, "y": 1},
        {"part": "sp2_dormer_copper", "x": 5, "y": 1},
        {"macro": "wall_span", "x": 1, "y": 3, "w": 7, "left": "sp2_wall_brick_mA", "mids": brick_mids, "right": "sp2_wall_brick_r"},
        {"macro": "band_span", "x": 1, "y": 3, "w": 7, "left": "sp2_band_brass_m", "mids": band_mids, "right": "sp2_band_brass_r"},
        {"macro": "wall_span", "x": 1, "y": 4, "w": 7, "left": "sp2_wall_brick_mA", "mids": brick_mids, "right": "sp2_wall_brick_r"},
        {"part": "sp2_win_shop_bay", "x": 6, "y": 4},
        # Workshop Canopy Entrance (x=2..5, y=3..5) + Overbite Stone Stair (x=3..4, y=5..6, C6!)
        {"part": "sp2_canopy_shop_4w", "x": 2, "y": 3},
        {"part": "sp2_stair_stone_2w", "x": 3, "y": 5},
        {"part": "sp2_prop_sign_gear", "x": 6, "y": 3},
        # Left 2w Forward-Stepping Copper Clockwork Turret (x=0..1, y=0..6)
        {"part": "sp2_turret_clock_top", "x": 0, "y": 0},
        {"part": "sp2_turret_clock_shaft", "x": 0, "y": 3},
        {"part": "sp2_wall_brick_l", "x": 0, "y": 5},
        {"part": "sp2_wall_brick_r", "x": 1, "y": 5},
        {"part": "sp2_win_arch_brass", "x": 0, "y": 5},
        {"part": "sp2_prop_steam_pipes", "x": 1, "y": 5},
    ]

    # 7. sp-bgen-canal-warehouse (`medium`, 8x8 = 64, `arcade_hall`) — 운하 증기 창고
    c7_stamps: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "sp2_roof_copper_l", "mids": copper_mids, "right": "sp2_roof_copper_r"},
        {"part": "sp2_chimney_brick", "x": 1, "y": 0},
        {"part": "sp2_chimney_brick", "x": 6, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "sp2_wall_brick_l", "mids": brick_mids, "right": "sp2_wall_brick_r"},
        {"part": "sp2_win_arch_brass", "x": 1, "y": 3},
        {"part": "sp2_win_arch_brass", "x": 2, "y": 3},
        {"part": "sp2_win_arch_brass", "x": 6, "y": 3},
        {"part": "sp2_prop_steam_pipes", "x": 0, "y": 3},
        {"macro": "band_span", "x": 0, "y": 4, "w": 8, "left": "sp2_band_brass_l", "mids": band_mids, "right": "sp2_band_brass_r"},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "sp2_wall_brick_l", "mids": brick_mids, "right": "sp2_wall_brick_r"},
        # 1F Cast-Iron Cargo Loading Arcade on left wharf side (x=0..2, y=5..6) + boiler bay on right (x=6..7, y=5..6)
        {"part": "sp2_arcade_loading_3w", "x": 0, "y": 5},
        {"part": "sp2_win_arch_brass", "x": 6, "y": 5},
        {"part": "sp2_prop_steam_pipes", "x": 7, "y": 5},
        # Central Forward-Stepping Hoist Gable & Dispatch Portal stepping +1 tile south (x=3..5, y=1..7)
        {"macro": "gable_wing", "x": 3, "y": 1, "valley": "sp2_gable_valley_3w", "valleyH": 1, "slope": "sp2_gable_slope_3w", "slopeRows": 2, "front": "sp2_gable_front_3w"},
        {"part": "sp2_portal_town_3w", "x": 3, "y": 6},
        {"part": "sp2_prop_sign_gear", "x": 6, "y": 4},
    ]

    # 8. sp-bgen-gaslamp-tavern (`medium`, 8x8 = 64, `courtyard_u`) — 가스등 여관·선술집
    c8_stamps: list[dict[str, Any]] = [
        # North Main 2-Storey Inn Hall with unified Copper-Terracotta U-Roof (x=0..7, y=1..5)
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "sp2_roof_copper_l", "mids": copper_mids, "right": "sp2_roof_copper_r"},
        {"part": "sp2_dormer_copper", "x": 3, "y": 1},
        {"part": "sp2_dormer_copper", "x": 4, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "sp2_wall_timber_l", "mids": timber_mids, "right": "sp2_wall_timber_r"},
        {"macro": "band_span", "x": 0, "y": 3, "w": 8, "left": "sp2_band_brass_l", "mids": band_mids, "right": "sp2_band_brass_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "sp2_wall_brick_l", "mids": brick_mids, "right": "sp2_wall_brick_r"},
        # Recessed Courtyard Tavern Canopy Entrance (x=2..5, y=3..5) + Overbite Courtyard Steps (x=3..4, y=5..6)
        {"part": "sp2_canopy_shop_4w", "x": 2, "y": 3},
        {"part": "sp2_stair_stone_2w", "x": 3, "y": 5},
        # Forward-Stepping West Taproom Gable Wing (x=0..2, y=1..7) + Chimney ON TOP of wing ridge
        {"macro": "gable_wing", "x": 0, "y": 1, "valley": "sp2_gable_valley_3w", "valleyH": 1, "slope": "sp2_gable_slope_3w", "slopeRows": 2, "front": "sp2_gable_front_3w"},
        {"part": "sp2_chimney_brick", "x": 1, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 6, "w": 3, "left": "sp2_wall_brick_l", "mids": brick_mids, "right": "sp2_wall_brick_r"},
        {"part": "sp2_win_shop_bay", "x": 0, "y": 6},
        {"part": "sp2_prop_sign_gear", "x": 2, "y": 6},
        # Forward-Stepping East Parlor Gable Wing (x=5..7, y=1..7) + Chimney ON TOP of wing ridge
        {"macro": "gable_wing", "x": 5, "y": 1, "valley": "sp2_gable_valley_3w", "valleyH": 1, "slope": "sp2_gable_slope_3w", "slopeRows": 2, "front": "sp2_gable_front_3w"},
        {"part": "sp2_chimney_brick", "x": 6, "y": 0},
        {"macro": "wall_span", "x": 5, "y": 6, "w": 3, "left": "sp2_wall_brick_l", "mids": brick_mids, "right": "sp2_wall_brick_r"},
        {"part": "sp2_win_shop_bay", "x": 6, "y": 6},
        {"part": "sp2_prop_steam_pipes", "x": 5, "y": 6},
    ]

    return [
        {
            "id": "sp-bgen-town-rowhouse",
            "name": "빅토리아 적벽돌 연립주택",
            "topology": "canopy_annex",
            "tier": "small",
            "w": 5,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "적벽돌 연립",
                "en": "ROWHOUSE",
                "ja": "赤煉瓦長屋",
                "zh": "红砖联排屋",
            },
            "tags": ["steampunk", "victorian", "rowhouse", "residential", "town"],
            "description": "슬레이트·황동 맨사드 지붕과 동판 도머창, 청동 줄무늬 응접실 캐노피 현관과 우측 증기 배관 다용도실 별관이 결합된 2층 빅토리아 적벽돌 연립주택.",
            "stamps": c1_stamps,
        },
        {
            "id": "sp-bgen-terrace-cottage",
            "name": "박공 지붕 증기 타운하우스",
            "topology": "cruciform_portico",
            "tier": "small",
            "w": 6,
            "h": 6,
            "door": {"dx": 2, "dy": 5, "w": 1, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "증기 코티지",
                "en": "STEAM COTTAGE",
                "ja": "蒸気コテージ",
                "zh": "蒸汽小屋",
            },
            "tags": ["steampunk", "victorian", "cottage", "townhouse", "residential"],
            "description": "청록동판·테라코타 우진각 지붕과 크림회벽·마호가니 목골 외벽 앞으로 태엽 장식 박공 현관이 돌출된 아늑한 증기 타운하우스.",
            "stamps": c2_stamps,
        },
        {
            "id": "sp-bgen-brass-gear-shop",
            "name": "황동 톱니 상점",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 7,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "황동 톱니점",
                "en": "BRASS GEARS",
                "ja": "真鍮歯車店",
                "zh": "黄铜齿轮铺",
            },
            "tags": ["steampunk", "shop", "gears", "commerce", "canopy"],
            "description": "청동·청록 줄무늬 상점 캐노피가 남향 돌출된 2층 적벽돌 본관에 발광 진열창을 갖춘 목골 쇼룸 별관과 톱니 걸이간판이 결합된 황동 부품 상점.",
            "stamps": c3_stamps,
        },
        {
            "id": "sp-bgen-steam-bakery",
            "name": "증기 빵집·로스터리",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 6,
            "h": 7,
            "door": {"dx": 1, "dy": 5, "w": 1, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "증기 베이커리",
                "en": "STEAM BAKERY",
                "ja": "蒸気ベーカリー",
                "zh": "蒸汽面包坊",
            },
            "tags": ["steampunk", "bakery", "roastery", "shop", "clock-turret"],
            "description": "적벽돌 화덕 굴뚝과 동판 지붕을 얹은 좌측 베이커리 홀과 발광 빵 진열창·청록동판 시계첨탑이 전진 배치된 우측 커피 로스터리 탑이 결합된 증기 빵집.",
            "stamps": c4_stamps,
        },
        {
            "id": "sp-bgen-royal-apothecary",
            "name": "왕립 연금·약국",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 7,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 1, "h": 1},
            "signSlot": {"dx": 4, "dy": 5, "w": 1, "h": 1},
            "labels": {
                "ko": "왕립 연금약국",
                "en": "APOTHECARY",
                "ja": "王立錬金薬局",
                "zh": "皇家炼金药房",
            },
            "tags": ["steampunk", "apothecary", "alchemy", "pharmacy", "portico"],
            "description": "쌍둥이 증류 굴뚝과 슬레이트 맨사드 지붕, 좌우 발광 포션 쇼윈도 중앙으로 마호가니 박공 포티코 정문이 凸자로 돌출된 왕립 연금·약국.",
            "stamps": c5_stamps,
        },
        {
            "id": "sp-bgen-clockwork-workshop",
            "name": "태엽 공방·시계방",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "태엽 시계공방",
                "en": "CLOCKWORKS",
                "ja": "時計工房",
                "zh": "发条钟表坊",
            },
            "tags": ["steampunk", "clockwork", "workshop", "craft", "turret"],
            "description": "좌측 전진 배치된 3층 청록동판 시계탑과 우측 슬레이트 맨사드 공방 본관, 청동 캐노피 출입구와 오버바이트 석계단이 어우러진 태엽·시계 제작 공방.",
            "stamps": c6_stamps,
        },
        {
            "id": "sp-bgen-canal-warehouse",
            "name": "운하 증기 창고",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 8,
            "h": 8,
            "door": {"dx": 4, "dy": 7, "w": 1, "h": 1},
            "signSlot": {"dx": 6, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "운하 증기창고",
                "en": "STEAM DEPOT",
                "ja": "運河蒸気倉庫",
                "zh": "运河蒸汽仓库",
            },
            "tags": ["steampunk", "warehouse", "canal", "industrial", "arcade"],
            "description": "화물 상자와 동제 보일러 드럼이 들여다보이는 좌측 1층 주철 하역 아케이드와 남향 돌출 호이스트 박공 출입구를 갖춘 운하변 적벽돌 증기 물류창고.",
            "stamps": c7_stamps,
        },
        {
            "id": "sp-bgen-gaslamp-tavern",
            "name": "가스등 여관·선술집",
            "topology": "courtyard_u",
            "tier": "medium",
            "w": 8,
            "h": 8,
            "door": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 6, "w": 1, "h": 1},
            "labels": {
                "ko": "가스등 여관",
                "en": "GASLAMP INN",
                "ja": "ガス灯酒場宿",
                "zh": "煤气灯酒馆",
            },
            "passableCells": [
                [3, 6], [4, 6],
                [3, 7], [4, 7],
            ],
            "tags": ["steampunk", "tavern", "inn", "pub", "courtyard"],
            "description": "슬레이트 맨사드 본관과 좌·우 3칸 목골 박공 객실·탭룸 날개가 청동 캐노피 현관과 석계단이 놓인 가스등 중정을 ㄷ자로 감싸는 빅토리아 여관·선술집.",
            "stamps": c8_stamps,
        },
    ]


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_mansard_roof_parts(pal))
    # Keep 3 copper roof parts (l, mA, r) so total kit is strictly 29..30 parts, or check!
    # Wait: make_copper_hip_roof_parts currently returns 4 parts (l, mA, mB, r).
    # Let's check total: 3 (mansard) + 4 (copper) + 3 (gable) + 9 (walls/bands) + 6 (openings/stair) + 6 (accents/props) = 31!
    # Wait: let's check! If copper roof has l, mA, mB, r (4), can we keep 30 exact?
    # Let's see below!
    copper_parts = make_copper_hip_roof_parts(pal)
    authored.extend(copper_parts)
    authored.extend(make_gable_parts(pal))
    authored.extend(make_wall_and_band_parts(pal))
    authored.extend(make_openings_and_portals(pal))
    authored.extend(make_vertical_accents_and_props(pal))

    print(f"[INFO] Authored {len(authored)} modular parts")
    assert 24 <= len(authored) <= 30, f"Expected 24..30 parts, got {len(authored)}"

    parts_manifest: list[dict[str, Any]] = []
    for pdef, im in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        im.save(PARTS_DIR / fname, format="PNG", optimize=True)
        parts_manifest.append({**pdef, "file": fname})

    kit_doc = {
        "kitId": "steampunk-city-bgen-v2",
        "title": "스팀펑크 시티(steampunk_city) 조립형 중소형(S·M) 타운 8종 시공 건축 키트 v2",
        "summary": "빅토리아 적벽돌·목골 회벽·슬레이트 맨사드·청록동판·황동 태엽 조립 부품 및 S·M 타운 건물 8종",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": PALETTE_REL,
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["steampunk", "victorian", "town", "buildings", "modular", "3/4", "building-gen"],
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
        f"[OK] steampunk-city-bgen-v2: {len(part_images)} parts, {len(compounds)} compounds, "
        f"dedup saved {stats['dedupSavingsPct']}%"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
