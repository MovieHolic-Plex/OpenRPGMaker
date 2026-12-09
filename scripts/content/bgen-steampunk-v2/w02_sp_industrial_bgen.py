#!/usr/bin/env python3
"""Steampunk Industrial Boiler & Airship Dock Modular Building Kit (`steampunk-city-bgen-v2-industrial`).

Authors 31 bespoke 16px-grid 3/4 Steampunk Industrial & Airship Dock architectural parts
locked 100% to `harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`) and
assembles 8 distinct Small & Medium (`S` / `M`) non-boxy industrial landmarks across 5 topologies:
  1. `sp-bgen-boiler-pumphouse` (`small`, 5x7 = 35, `canopy_annex`) — 증기 보일러 펌프실
  2. `sp-bgen-foundry-smithy` (`small`, 6x6 = 36, `cruciform_portico`) — 주철 대장간·주조소
  3. `sp-bgen-coal-depot` (`medium`, 7x7 = 49, `canopy_annex`) — 석탄·증기 연료 창고
  4. `sp-bgen-pressure-gauge-tower` (`medium`, 6x7 = 42, `asymmetric_tower_l`) — 증기압 관측·신호탑
  5. `sp-bgen-turbine-generator` (`medium`, 7x7 = 49, `cruciform_portico`) — 대형 터빈 발전소
  6. `sp-bgen-airship-berth-office` (`medium`, 8x7 = 56, `asymmetric_tower_l`) — 비행선 계류 관제소
  7. `sp-bgen-zeppelin-hangar` (`medium`, 8x8 = 64, `arcade_hall`) — 비행선 정비 격납고
  8. `sp-bgen-guild-rail-foundry` (`medium`, 8x8 = 64, `courtyard_u`) — 철도·기관차 조립 공창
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
OUT_ROOT = REPO_ROOT / "tiledata" / "steampunk-city" / "bgen-v2-industrial"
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
# Industrial Surface Material Shaders (Zero interior dark0 ink wallpaper)
# ---------------------------------------------------------------------------


def gunmetal_iron_roof_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 13) -> RGB:
    """Riveted dark gunmetal & standing-seam ribbed barrel-vault factory iron roof."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    kr = cv.r["kuro"]
    ch = cv.r["cha"]
    asph = cv.r["asphalt"]

    rib_x = x % 4
    plate_row = y // 6
    py = y % 6
    h = _h2(x // 4, plate_row, seed)

    # Soot darkening toward lower barrel eave (y >= 24)
    soot = 1 if y >= 25 else 0

    if tone > 0:  # Sunlit West barrel/hip facet
        if py == 5:
            return st[2]
        if rib_x == 0:
            return st[5] if y < 22 else st[4]
        if rib_x == 3:
            return st[2]
        if py == 1 and rib_x == 1 and h % 3 == 0:
            return st[6]  # bright rivet stud
        return ib[4 - soot] if (h % 2 == 0) else st[4 - soot]

    if tone < 0:  # Shaded East barrel/hip facet
        if py == 5 or rib_x == 3:
            return asph[1]
        if rib_x == 0:
            return st[3] if y < 22 else st[2]
        if py == 1 and rib_x == 1 and h % 4 == 0:
            return ch[3]  # tarnished rivet
        return kr[2] if (h % 2 == 0 or soot) else st[1]

    # South front curved barrel-vault slope (standing ribs every 4px + horizontal lap rivets)
    if rib_x == 0:
        return st[4] if y < 20 else (st[3] if y < 26 else st[2])
    if rib_x == 3:
        return asph[1] if y >= 22 else kr[2]
    if py == 5:
        return kr[2] if rib_x == 2 else st[2]
    if py == 0:
        if rib_x == 1:
            return ch[4] if (h % 5 == 0) else st[5 - soot]
        return ib[3 - soot]
    if soot:
        return st[2] if (h % 3 != 0) else asph[2]
    if y < 17:
        return ib[4] if (rib_x == 1 and h % 3 != 0) else st[3]
    return st[3] if (rib_x == 1 and h % 2 == 0) else ib[2]


def hangar_brass_verdigris_px(cv: Canvas, x: int, y: int, tone: int = 0, seed: int = 29) -> RGB:
    """Oxidized brass & verdigris-copper airship hangar roof with arched external truss ribs."""
    tl = cv.r["teal"]
    md = cv.r["midori"]
    ch = cv.r["cha"]
    sw = cv.r["straw"]
    st = cv.r["steel"]

    row = y // 5
    cy = y % 5
    stag = (row % 2) * 4
    px_mod = (x + stag) % 8
    h = _h2((x + stag) // 8, row, seed)

    # Mix oxidized verdigris copper sheets (~60%) with tarnished brass/bronze armor plates (~40%)
    is_verdigris = (h % 5) in (0, 1, 2)

    if tone > 0:  # Sunlit West hangar hip slope
        if cy == 4 or px_mod == 7:
            return md[2] if is_verdigris else ch[3]
        if cy == 0 and px_mod in (1, 5):
            return ch[6] if not is_verdigris else tl[5]  # sunlit rivet
        if is_verdigris:
            return tl[4] if cy <= 1 else (md[5] if px_mod < 4 else tl[3])
        return sw[4] if cy == 0 else (ch[5] if px_mod < 4 else sw[3])

    if tone < 0:  # Shaded East hangar hip slope
        if cy == 4 or px_mod == 7:
            return st[1] if is_verdigris else ch[1]
        if cy == 0 and px_mod == 1 and h % 2 == 0:
            return tl[3] if is_verdigris else ch[4]
        if is_verdigris:
            return md[2] if px_mod < 4 else tl[1]
        return ch[2] if px_mod < 4 else sw[1]

    # Front South hangar slope: bold raised arched brass truss rib every 8px (x % 8 in (0, 1))
    rx = x % 8
    if rx == 0:
        return ch[6] if y < 14 else (ch[5] if y < 24 else ch[4])
    if rx == 1:
        return ch[3] if (y % 3 != 1) else ch[6]  # truss flange with bright rivet bosses
    if rx == 7:
        return md[1] if is_verdigris else ch[2]
    if cy == 4:
        return md[2] if is_verdigris else ch[2]
    if is_verdigris:
        if cy == 0:
            return tl[4] if rx in (2, 3) else md[4]
        return tl[3] if (h + rx) % 3 != 0 else md[3]
    if cy == 0:
        return sw[4] if rx in (2, 3) else ch[5]
    return ch[4] if (h + rx) % 2 == 0 else sw[2]


def foundry_kiln_brick_px(cv: Canvas, x: int, y: int, seed: int = 37) -> RGB:
    """Soot-kiln dark clinker & oxblood foundry brick (`brick[1..4]`, `cha[2..4]`, `soil[1..3]`)."""
    br = cv.r["brick"]
    ch = cv.r["cha"]
    sl = cv.r["soil"]
    pv = cv.r["pavement"]
    ak = cv.r["aka"]

    row = y // 4
    cy = y % 4
    period = 12
    off = (row % 2) * 6
    bx = (x + off) % period
    b_idx = (x + off) // period
    h = _h2(b_idx * 3 + (0 if bx < 8 else 1), row, seed)

    # Soot-darkened lime/ash mortar bed
    if cy == 3:
        return pv[2] if (x + row) % 3 == 0 else sl[1]
    if bx in (7, 11):
        return sl[1] if cy > 0 else pv[2]

    is_header = bx >= 8
    if is_header:
        base = sl[2] if h % 2 == 0 else br[2]
        hi = ch[3] if h % 2 == 0 else br[3]
    else:
        pick = h % 6
        base = (br[2], ch[2], sl[2], br[3], ch[3], ak[2])[pick]
        hi = (br[4], ch[4], sl[3], br[4], ch[4], ak[4])[pick]

    if y <= 2:
        return br[1] if cy > 0 else sl[1]  # deep under-eave soot shadow
    if cy == 0:
        return hi
    if cy == 2 and h % 3 == 0:
        return br[1]
    return base


def dock_iron_plate_px(cv: Canvas, x: int, y: int, seed: int = 53) -> RGB:
    """Heavy riveted gunmetal armor plates & weathered dockside ashlar/iron infill."""
    st = cv.r["steel"]
    ib = cv.r["ibushi"]
    fg = cv.r["flagstone"]
    ch = cv.r["cha"]

    if y < 14:
        # Upper 2-panel riveted gunmetal hull plating
        px_in = x % 8
        h = _h2(x // 8, y // 7, seed)
        if y <= 1:
            return st[1]
        if y == 2 or px_in == 1:
            return st[4]
        if y == 13 or px_in == 7:
            return st[1]
        if y in (3, 11) and px_in in (2, 5):
            return ch[5] if (px_in + y) % 2 == 0 else st[5]  # brass/steel rivets
        return st[3] if (x + y + h) % 4 != 0 else ib[3]

    # Lower weathered dockside basalt-stone & tarred timber backing
    row = (y - 14) // 4
    cy = (y - 14) % 4
    off = (row % 2) * 5
    bx = (x + off) % 10
    h = _h2((x + off) // 10, row, seed + 7)
    if cy == 3 or bx == 9:
        return fg[1]
    if cy == 0:
        return fg[4] if h % 2 == 0 else ib[4]
    return fg[3] if h % 3 != 0 else fg[2]


def paint_basalt_iron_quoins(cv: Canvas, side: str, y0: int, y1: int) -> None:
    """Heavy dressed basalt corner quoins with bolted iron corner straps on left (`x=2..6`) or right (`x=9..13`)."""
    pv = cv.r["pavement"]
    st = cv.r["steel"]
    ch = cv.r["cha"]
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
                    col = pv[4]
                elif by == 5:
                    col = pv[0]
                else:
                    col = pv[3] if x <= 4 else pv[2]
                cv.px(x, y, col)
            if by == 2 and long_q:
                cv.px(5, y, ch[4])  # bronze tie-bolt on quoin
        else:
            qx0 = 9 if long_q else 11
            for x in range(qx0, 14):
                if x == 13:
                    col = st[1]
                elif by == 0:
                    col = pv[3]
                elif by == 5:
                    col = pv[0]
                else:
                    col = pv[2] if x < 12 else pv[1]
                cv.px(x, y, col)
            if by == 2 and long_q:
                cv.px(10, y, ch[3])


def paint_foundry_plinth(cv: Canvas, x0: int, x1: int, h: int) -> None:
    """Heavy riveted cast-iron & dark basalt industrial plinth (`botLum ~ 43 <= 95` for P8)."""
    pv = cv.r["pavement"]
    st = cv.r["steel"]
    ch = cv.r["cha"]
    asph = cv.r["asphalt"]
    cv.hline(x0, x1, h - 5, st[4])
    cv.hline(x0, x1, h - 4, st[2])
    for y in range(h - 3, h - 1):
        for x in range(x0, x1 + 1):
            joint = ((x + (y % 2) * 4) % 8 == 0)
            col = pv[0] if joint else (asph[2] if y == h - 3 else pv[1])
            if y == h - 3 and x % 4 == 2:
                col = ch[4]  # heavy bronze base-flange bolt
            cv.px(x, y, col)
    cv.hline(x0, x1, h - 1, st[1])
    if x0 > 0:
        cv.vline(x0, h - 5, h - 1, st[1])
    if x1 < cv.w - 1:
        cv.vline(x1, h - 5, h - 1, st[1])


# ---------------------------------------------------------------------------
# Part Builders (31 Bespoke `spi2_*` Parts Total)
# ---------------------------------------------------------------------------


def make_iron_barrel_roof_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """3/4 Riveted Dark Gunmetal / Iron Barrel-Vault Factory Roofs (`1x2` l, mA, r) with ridge skylights."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    st = pal.ramps["steel"]
    ib = pal.ramps["ibushi"]
    kr = pal.ramps["kuro"]
    ch = pal.ramps["cha"]
    gl = pal.ramps["glass"]
    yl = pal.ramps["yellow"]
    og = pal.ramps["orange"]

    def paint_skylight_cell(cv: Canvas, x0: int, x1: int) -> None:
        """Inset daytime wired-glass ridge skylight with cool sky reflection & shaded interior."""
        cv.rect(x0, 4, x1, 10, ch[3])
        for sy in range(5, 10):
            for sx in range(x0 + 1, x1):
                if (sx - x0) % 3 == 0:
                    col = st[2]  # wire-glass iron muntin
                elif sy == 5:
                    col = gl[5] if (sx - x0) % 2 == 1 else gl[4]
                elif sy <= 7:
                    col = gl[3] if (sx + sy) % 2 == 0 else gl[2]
                else:
                    col = gl[1] if (sx + sy) % 2 == 0 else st[2]
                cv.px(sx, sy, col)

    # 1. spi2_roof_iron_l (1x2 = 16x32, role="mansard_left")
    cv_l = Canvas(1, 2, pal)
    for x in range(4, 16):
        if x % 4 == 1:
            cv_l.px(x, 2, st[5])
        cv_l.px(x, 3, ch[4] if x % 3 == 0 else st[4])
        for y in range(4, 11):
            col = st[5] if y == 4 else (st[2] if x % 8 == 4 else ib[3])
            cv_l.px(x, y, col)
        cv_l.px(x, 11, ch[4] if x % 2 == 0 else st[3])
    paint_skylight_cell(cv_l, 8, 14)
    cv_l.vline(4, 3, 11, st[1])

    # Curved ribbed gunmetal barrel skirt flaring from x=4 at y=12 out to x=0 at y=28..31
    for y in range(12, 32):
        xl = max(0, 4 - (y - 11) // 4)
        hip_x = min(14, 5 + (y - 12) // 3)
        for x in range(xl, 16):
            if x == xl:
                col = st[1]
            elif x < hip_x:
                col = gunmetal_iron_roof_px(cv_l, x, y, tone=1, seed=11)
            elif x == hip_x:
                col = st[5] if y % 3 != 0 else ch[5]  # riveted barrel arch rib
            else:
                col = gunmetal_iron_roof_px(cv_l, x, y, tone=0, seed=11)
            cv_l.px(x, y, col)
    # Overhanging riveted iron & brass gutter eave + deep cast-shadow soffit
    cv_l.hline(0, 15, 29, st[4])
    for x in range(0, 16):
        cv_l.px(x, 30, ch[4] if x % 3 == 1 else kr[2])
    cv_l.hline(0, 15, 31, st[1])
    cv_l.vline(4, 1, 2, ch[5])
    out.append(({
        "id": "spi2_roof_iron_l",
        "name": "리벳 건메탈 배럴볼트 공장 지붕 좌측",
        "role": "mansard_left",
        "w": 1,
        "h": 2,
    }, cv_l.to_image()))

    # 2. spi2_roof_iron_mA (1x2 = 16x32, role="mansard_mid", seamless P3: 0 alpha mismatch!)
    cv_m = Canvas(1, 2, pal)
    for x in range(16):
        cv_m.px(x, 2, st[5] if x % 4 == 0 else (ch[4] if x % 4 == 2 else st[3]))
        cv_m.px(x, 3, ch[4] if x % 2 == 0 else st[4])
        for y in range(4, 11):
            seam = (x % 8 == 0)
            col = st[5] if y == 4 else (kr[2] if seam else ib[3])
            cv_m.px(x, y, col)
        cv_m.px(x, 11, ch[4] if x % 2 == 0 else st[4])
    paint_skylight_cell(cv_m, 3, 12)
    for y in range(12, 29):
        for x in range(16):
            cv_m.px(x, y, gunmetal_iron_roof_px(cv_m, x, y, tone=0, seed=17))
    cv_m.hline(0, 15, 29, st[4])
    for x in range(16):
        cv_m.px(x, 30, ch[4] if x % 3 == 1 else kr[2])
    cv_m.hline(0, 15, 31, st[1])
    out.append(({
        "id": "spi2_roof_iron_mA",
        "name": "리벳 건메탈·채광창 배럴볼트 공장 지붕 중앙",
        "role": "mansard_mid",
        "w": 1,
        "h": 2,
    }, cv_m.to_image()))

    # 3. spi2_roof_iron_r (1x2 = 16x32, role="mansard_right")
    cv_r = Canvas(1, 2, pal)
    for x in range(0, 12):
        if x % 4 == 2:
            cv_r.px(x, 2, st[4])
        cv_r.px(x, 3, ch[4] if x % 3 == 0 else st[3])
        for y in range(4, 11):
            col = st[4] if y == 4 else (kr[2] if x >= 9 else ib[2])
            cv_r.px(x, y, col)
        cv_r.px(x, 11, ch[3] if x % 2 == 0 else st[2])
    paint_skylight_cell(cv_r, 1, 7)
    cv_r.vline(11, 3, 11, st[1])
    for y in range(12, 32):
        xr = min(15, 11 + (y - 11) // 4)
        hip_x = max(1, 10 - (y - 12) // 3)
        for x in range(0, xr + 1):
            if x == xr:
                col = st[1]
            elif x > hip_x:
                col = gunmetal_iron_roof_px(cv_r, x, y, tone=-1, seed=19)
            elif x == hip_x:
                col = st[3] if y % 3 != 0 else ch[3]
            else:
                col = gunmetal_iron_roof_px(cv_r, x, y, tone=0, seed=19)
            cv_r.px(x, y, col)
    cv_r.hline(0, 15, 29, st[3])
    for x in range(16):
        cv_r.px(x, 30, ch[3] if x % 3 == 1 else kr[2])
    cv_r.hline(0, 15, 31, st[1])
    cv_r.vline(11, 1, 2, ch[4])
    out.append(({
        "id": "spi2_roof_iron_r",
        "name": "리벳 건메탈 배럴볼트 공장 지붕 우측",
        "role": "mansard_right",
        "w": 1,
        "h": 2,
    }, cv_r.to_image()))

    return out


def make_hangar_roof_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Oxidized Brass / Verdigris-Copper Airship Hangar Roofs (`hip_34`, `2x2` l/r, `1x2` mA)."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    ch = pal.ramps["cha"]
    sw = pal.ramps["straw"]
    tl = pal.ramps["teal"]
    md = pal.ramps["midori"]
    st = pal.ramps["steel"]

    def paint_hangar_ridge_and_eave(cv: Canvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            if x % 8 in (0, 1):
                cv.px(x, 2, ch[6] if x % 8 == 0 else ch[4])  # arched truss mooring lug
            cv.px(x, 3, ch[6] if x % 2 == 0 else sw[4])
            cv.px(x, 4, ch[3] if x % 4 != 0 else tl[4])
            cv.px(x, 29, tl[4] if x % 8 not in (0, 1) else ch[5])
            cv.px(x, 30, ch[4] if x % 2 == 0 else md[2])
            cv.px(x, 31, st[1])

    # 4. spi2_roof_hangar_l (2x2 = 32x32, role="roof_left", hip_34, 23px side eave at x=0 >= 20px!)
    cv_l = Canvas(2, 2, pal)
    for y in range(3, 32):
        xl = max(0, 9 - y)
        hip_x = min(30, 6 + int((y - 3) * 0.75))
        for x in range(xl, 32):
            if x == xl:
                col = st[1]
            elif x < hip_x:
                col = hangar_brass_verdigris_px(cv_l, x, y, tone=1, seed=21)
            elif x == hip_x:
                col = ch[6] if y % 2 == 0 else sw[4]
            elif x == hip_x + 1:
                col = ch[3]
            else:
                col = hangar_brass_verdigris_px(cv_l, x, y, tone=0, seed=21)
            cv_l.px(x, y, col)
    paint_hangar_ridge_and_eave(cv_l, 7, 31)
    cv_l.hline(0, 31, 30, ch[3])
    cv_l.hline(0, 31, 31, st[1])
    # Brass airship mooring mast finial on west ridge peak
    cv_l.vline(7, 0, 2, ch[6])
    cv_l.px(6, 1, ch[4])
    cv_l.px(8, 1, ch[4])
    out.append(({
        "id": "spi2_roof_hangar_l",
        "name": "산화황동·청록동판 비행선 격납고 트러스지붕 좌측",
        "role": "roof_left",
        "w": 2,
        "h": 2,
        "projection": "hip_34",
        "minSideEavePx": 20,
    }, cv_l.to_image()))

    # 5. spi2_roof_hangar_mA (1x2 = 16x32, role="roof_mid", P3 0 mismatch!)
    cv_m = Canvas(1, 2, pal)
    for y in range(3, 32):
        for x in range(16):
            cv_m.px(x, y, hangar_brass_verdigris_px(cv_m, x, y, tone=0, seed=31))
    paint_hangar_ridge_and_eave(cv_m, 0, 15)
    # Keep row 2 symmetric at x=0 and x=15 for P3 horizontal seam gate
    cv_m.px(0, 2, None)
    cv_m.px(15, 2, None)
    cv_m.px(8, 2, ch[6])
    cv_m.px(9, 2, ch[4])
    out.append(({
        "id": "spi2_roof_hangar_mA",
        "name": "산화황동·청록동판 격납고 트러스지붕 중앙",
        "role": "roof_mid",
        "w": 1,
        "h": 2,
    }, cv_m.to_image()))

    # 6. spi2_roof_hangar_r (2x2 = 32x32, role="roof_right", hip_34, 23px side eave at x=31 >= 20px!)
    cv_r = Canvas(2, 2, pal)
    for y in range(3, 32):
        xr = min(31, 22 + y)
        hip_x = max(1, 25 - int((y - 3) * 0.75))
        for x in range(0, xr + 1):
            if x == xr:
                col = st[1]
            elif x > hip_x:
                col = hangar_brass_verdigris_px(cv_r, x, y, tone=-1, seed=25)
            elif x == hip_x:
                col = ch[4] if y % 2 == 0 else ch[2]
            elif x == hip_x - 1:
                col = md[2]
            else:
                col = hangar_brass_verdigris_px(cv_r, x, y, tone=0, seed=25)
            cv_r.px(x, y, col)
    paint_hangar_ridge_and_eave(cv_r, 0, 24)
    cv_r.hline(0, 31, 30, ch[2])
    cv_r.hline(0, 31, 31, st[1])
    cv_r.vline(24, 0, 2, ch[5])
    cv_r.px(23, 1, ch[3])
    cv_r.px(25, 1, ch[3])
    out.append(({
        "id": "spi2_roof_hangar_r",
        "name": "산화황동·청록동판 비행선 격납고 트러스지붕 우측",
        "role": "roof_right",
        "w": 2,
        "h": 2,
        "projection": "hip_34",
        "minSideEavePx": 20,
    }, cv_r.to_image()))

    return out


def make_industrial_gable_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """3-tile (`48px`) Industrial Iron-and-Glass Sawtooth/Arched Gable (`valley`, `slope`, `front`)."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    ch = pal.ramps["cha"]
    st = pal.ramps["steel"]
    tl = pal.ramps["teal"]
    yl = pal.ramps["yellow"]
    og = pal.ramps["orange"]
    cr = pal.ramps["cream"]
    kr = pal.ramps["kuro"]

    # 7. spi2_gable_valley_3w (3x1 = 48x16, role="gable_valley", P4 '^' join & left L > right L + 2.5)
    cv_v = Canvas(3, 1, pal)
    for y in range(16):
        half_span = min(24, 2 + int(y * 1.55))
        xl = max(0, 24 - half_span)
        xr = min(47, 23 + half_span)
        for x in range(xl, xr + 1):
            if x in (23, 24):
                col = ch[6] if x == 23 else ch[3]
            elif x == xl:
                col = tl[4]
            elif x == xr:
                col = st[1]
            elif x < 23:
                col = hangar_brass_verdigris_px(cv_v, x + y // 2, y, tone=1, seed=33)
            else:
                col = hangar_brass_verdigris_px(cv_v, x - y // 2, y, tone=-1, seed=33)
            cv_v.px(x, y, col)
    out.append(({
        "id": "spi2_gable_valley_3w",
        "name": "산업용 트러스 3칸 박공 골(^) 결합",
        "role": "gable_valley",
        "w": 3,
        "h": 1,
    }, cv_v.to_image()))

    # 8. spi2_gable_slope_3w (3x1 = 48x16, role="gable_slope", P3b 0 vertical mismatch & P4 top-left lighting)
    cv_s = Canvas(3, 1, pal)
    for y in range(16):
        for x in range(48):
            if x in (23, 24):
                col = ch[6] if x == 23 else ch[3]
            elif x in (0, 1):
                col = st[1] if x == 0 else tl[4]
            elif x in (46, 47):
                col = ch[2] if x == 46 else st[1]
            elif x < 23:
                col = hangar_brass_verdigris_px(cv_s, x + y // 2, y, tone=1, seed=37)
            else:
                col = hangar_brass_verdigris_px(cv_s, x - y // 2, y, tone=-1, seed=37)
            cv_s.px(x, y, col)
    out.append(({
        "id": "spi2_gable_slope_3w",
        "name": "산업용 산화황동·트러스 3칸 박공 사면",
        "role": "gable_slope",
        "w": 3,
        "h": 1,
    }, cv_s.to_image()))

    # 9. spi2_gable_front_3w (3x2 = 48x32, role="gable_front"):
    #    Seamless continuation from gable_valley/gable_slope at y=0..1 + overhanging riveted bargeboard +
    #    exposed steel X cross-bracing + warm glowing arched clerestory transom!
    cv_f = Canvas(3, 2, pal)
    for y in range(0, 27):
        ridge_half = 0 if y < 2 else min(24, 2 + int((y - 2) * 0.96))
        for x in range(48):
            dist = abs(x - 23.5)
            if y >= 2 and dist <= ridge_half - 4 and 2 <= x <= 45:
                # Dark riveted gunmetal structural tympanum field
                col = st[3] if (x + y) % 5 == 0 else kr[2]
            elif y >= 2 and dist <= ridge_half - 2 and 1 <= x <= 46:
                # Heavy steel I-beam gable raking girder with rivets
                col = st[5] if (x < 24 and (x + y) % 3 != 0) else st[2]
            elif y >= 2 and dist <= ridge_half:
                col = ch[6] if x < 24 else ch[3]
            else:
                if x in (23, 24):
                    col = ch[6] if x == 23 else ch[3]
                elif x == 1:
                    col = tl[4]
                elif x == 46:
                    col = ch[2]
                else:
                    col = hangar_brass_verdigris_px(cv_f, x + (y // 2 if x < 24 else -(y // 2)), y, tone=1 if x < 24 else -1, seed=45)
            if x in (0, 47):
                col = st[1]
            cv_f.px(x, y, col)

    # Daytime Reflective Arched Industrial Clerestory Window inside steel gable (x=11..36, y=13..26)
    gl_gb = pal.ramps["glass"]
    for y in range(12, 27):
        for x in range(11, 37):
            dx = (x - 23.5) / 12.5
            dy = (y - 25.0) / 13.0
            if y >= 21 or (dx * dx + dy * dy <= 1.0):
                # Mullions & steel arch cross-bracing
                is_border = (abs(dx * dx + dy * dy - 1.0) < 0.16 and y < 22) or x in (11, 36)
                is_mullion = x in (17, 23, 24, 30) or y == 21
                # Exposed diagonal steel X-bracing across clerestory!
                is_xbrace = abs(abs(x - 23.5) - (26 - y) * 0.95) < 0.85
                if is_border:
                    col = ch[4] if y < 18 else st[2]
                elif is_xbrace:
                    col = st[4] if x < 24 else st[2]
                elif is_mullion:
                    col = st[1]
                else:
                    # Daytime cool steel-blue skylight reflection with diagonal glint & dark shaded interior
                    if y <= 16 and (x + y) % 4 == 0:
                        col = gl_gb[5]
                    elif y <= 18:
                        col = gl_gb[4] if (x - y) % 3 == 0 else gl_gb[3]
                    elif y <= 22:
                        col = gl_gb[3] if (x + y) % 3 == 0 else gl_gb[2]
                    else:
                        col = gl_gb[2] if (x + y) % 4 == 0 else gl_gb[1]
                cv_f.px(x, y, col)

    # Heavy riveted steel box-girder tie beam across base (x=2..45, y=27..31)
    cv_f.rect(2, 27, 45, 30, st[2])
    cv_f.hline(2, 45, 27, ch[5])
    cv_f.hline(2, 45, 28, st[4])
    cv_f.hline(2, 45, 31, st[1])
    cv_f.vline(2, 27, 31, st[1])
    cv_f.vline(45, 27, 31, st[1])
    for rx in range(5, 44, 4):
        cv_f.px(rx, 29, ch[5] if rx % 8 == 5 else st[5])
    # Apex hoist gantry beam & brass pulley block (x=22..25, y=0..6)
    cv_f.rect(22, 0, 25, 4, st[2])
    cv_f.vline(23, 0, 5, ch[6])
    cv_f.vline(24, 1, 5, ch[3])
    cv_f.px(23, 6, yl[5])
    out.append(({
        "id": "spi2_gable_front_3w",
        "name": "강철 X브레이싱·발광 고측창 3칸 공장 박공 정면",
        "role": "gable_front",
        "w": 3,
        "h": 2,
    }, cv_f.to_image()))

    return out


def make_wall_and_band_parts(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Soot-kiln dark brick foundry walls, heavy riveted iron/dock walls (`grounded: True`), and girder+pipe bands."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    st = pal.ramps["steel"]
    ch = pal.ramps["cha"]
    yl = pal.ramps["yellow"]
    wd = pal.ramps["wood"]
    dw = pal.ramps["darkwood"]
    cd = pal.ramps["cedar"]

    # 10-12. Soot-Kiln Dark Brick Foundry Wall Bays: l, mA, r (1x2 = 16x32, grounded: True)
    for tag, role, x0, x1, seed in (
        ("l", "wall_left", 2, 15, 51),
        ("mA", "wall_mid", 0, 15, 57),
        ("r", "wall_right", 0, 13, 63),
    ):
        cv = Canvas(1, 2, pal)
        for y in range(0, 27):
            for x in range(x0, x1 + 1):
                cv.px(x, y, foundry_kiln_brick_px(cv, x, y, seed=seed))
        if tag == "l":
            paint_basalt_iron_quoins(cv, "l", 0, 26)
        elif tag == "r":
            paint_basalt_iron_quoins(cv, "r", 0, 26)
        else:
            # Heavy riveted steel vertical I-pilaster at x=0..1 + forged iron S-tie plate & bolt boss
            cv.vline(0, 0, 26, st[4])
            cv.vline(1, 0, 26, st[2])
            for ry in range(3, 25, 6):
                cv.px(0, ry, ch[5])
            # Iron X/star structural tie-plate anchor in center of foundry brick bay
            cv.rect(7, 11, 10, 15, st[2])
            cv.px(7, 11, st[4])
            cv.px(10, 11, st[4])
            cv.px(7, 15, st[1])
            cv.px(10, 15, st[1])
            cv.rect(8, 12, 9, 14, ch[4])
            cv.px(8, 12, ch[6])
        paint_foundry_plinth(cv, x0, x1, 32)
        out.append(({
            "id": f"spi2_wall_foundry_{tag}",
            "name": f"그을음 가마벽돌·강철 타이플레이트 주조소 외벽 ({tag})",
            "role": role,
            "w": 1,
            "h": 2,
            "grounded": True,
        }, cv.to_image()))

    # 13-15. Heavy Riveted Iron-Plated / Weathered Dockside Timber-and-Stone Wall: l, mA, r (1x2 = 16x32, grounded: True)
    for tag, role, x0, x1, seed in (
        ("l", "wall_left", 2, 15, 71),
        ("mA", "wall_mid", 0, 15, 77),
        ("r", "wall_right", 0, 13, 83),
    ):
        cv = Canvas(1, 2, pal)
        for y in range(0, 27):
            for x in range(x0, x1 + 1):
                cv.px(x, y, dock_iron_plate_px(cv, x, y, seed=seed))
        # Mid-height heavy weathered dockside timber girt & iron gusset strap (y=13..15)
        cv.rect(x0, 13, x1, 15, dw[3])
        cv.hline(x0, x1, 13, cd[4])
        cv.hline(x0, x1, 15, st[1])
        for bx in range(x0 + 2, x1, 4):
            cv.px(bx, 14, ch[5])
        if tag == "l":
            # Riveted gunmetal corner post + tarred dockside timber knee-brace
            cv.rect(2, 0, 4, 26, st[2])
            cv.vline(2, 0, 26, st[1])
            cv.vline(4, 0, 26, st[4])
            for ry in range(2, 26, 5):
                cv.px(3, ry, ch[5])
            for k in range(10):
                cv.px(5 + (k * 8) // 10, 16 + k, wd[3])
                cv.px(4 + (k * 8) // 10, 16 + k, cd[3])
        elif tag == "r":
            cv.rect(11, 0, 13, 26, st[2])
            cv.vline(11, 0, 26, st[3])
            cv.vline(13, 0, 26, st[1])
            for ry in range(2, 26, 5):
                cv.px(12, ry, ch[4])
            for k in range(10):
                cv.px(10 - (k * 8) // 10, 16 + k, wd[3])
                cv.px(9 - (k * 8) // 10, 16 + k, dw[2])
        else:
            # P3-seamless iron seam flanges at x=0 and x=15 + heavy X timber dock bracing in lower bay
            cv.vline(0, 0, 26, st[4])
            cv.vline(15, 0, 26, st[2])
            for k in range(10):
                dx = 2 + (k * 11) // 10
                cv.px(dx, 16 + k, wd[3])
                cv.px(15 - dx, 16 + k, cd[3])
            cv.rect(7, 20, 8, 21, ch[5])
        paint_foundry_plinth(cv, x0, x1, 32)
        out.append(({
            "id": f"spi2_wall_dock_{tag}",
            "name": f"리벳 철판·부두 목골석재 격납고 외벽 ({tag})",
            "role": role,
            "w": 1,
            "h": 2,
            "grounded": True,
        }, cv.to_image()))

    # 16-18. Riveted Iron Girder + Brass Steam-Conduit Floor Band: l, m, r (1x1 = 16x16)
    #        Top 8px (y=0..7) transparent so 2F walls/windows stay crisp; y=8..15 I-beam + brass steam pipe!
    for tag, role, x0, x1 in (
        ("l", "band_left", 2, 15),
        ("m", "band_mid", 0, 15),
        ("r", "band_right", 0, 13),
    ):
        cv = Canvas(1, 1, pal)
        for x in range(x0, x1 + 1):
            clamp = (x % 8 in (3, 4))
            cv.px(x, 8, st[5])                                     # top I-beam flange highlight
            cv.px(x, 9, st[3] if x % 3 != 1 else st[5])            # upper web + steel rivets
            cv.px(x, 10, st[1])                                    # recessed shadow above pipe
            cv.px(x, 11, st[4] if clamp else yl[4])                # gleaming brass steam conduit top
            cv.px(x, 12, st[2] if clamp else ch[5])                # brass steam conduit body
            cv.px(x, 13, st[1] if clamp else ch[2])                # pipe underside shadow
            cv.px(x, 14, st[3] if x % 4 != 2 else ch[4])           # lower girder flange + bronze bolts
            cv.px(x, 15, st[1])                                    # deep under-girder soffit line
        if tag == "l":
            cv.vline(2, 8, 15, st[1])
        elif tag == "r":
            cv.vline(13, 8, 15, st[1])
        out.append(({
            "id": f"spi2_band_girder_{tag}",
            "name": f"리벳 강철 거더·황동 증기배관 층간 띠 ({tag})",
            "role": role,
            "w": 1,
            "h": 1,
        }, cv.to_image()))

    return out


def make_portals_canopies_windows_stairs(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Hangar bay doors, foundry furnace portal, 4w corrugated dock canopy, foundry/workshop windows, dock steps."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    st = pal.ramps["steel"]
    ib = pal.ramps["ibushi"]
    kr = pal.ramps["kuro"]
    pv = pal.ramps["pavement"]
    stone = pal.ramps["stone"]
    ch = pal.ramps["cha"]
    yl = pal.ramps["yellow"]
    og = pal.ramps["orange"]
    rd = pal.ramps["red"]
    cr = pal.ramps["cream"]
    tl = pal.ramps["teal"]
    gl = pal.ramps["glass"]

    # 19. spi2_portal_hangar_3w (3x2 = 48x32, role="portal", >=3x2 P5, grounded: True P8)
    #     Wide 3w Arched Iron Hangar / Cargo Bay Doors with heavy sliding corrugated steel leaves & riveted arch
    cv_hg = Canvas(3, 2, pal)
    for y in range(0, 27):
        for x in range(2, 46):
            cv_hg.px(x, y, dock_iron_plate_px(cv_hg, x, y, seed=91))
    paint_basalt_iron_quoins(cv_hg, "l", 0, 26)
    paint_basalt_iron_quoins(cv_hg, "r", 0, 26)

    # Massive riveted gunmetal segmental arch surround (x=6..41, y=2..27)
    cv_hg.rect(6, 5, 41, 27, st[1])
    cv_hg.disc(23.5, 11.0, 17.5, 9.5, st[3])
    cv_hg.disc(23.5, 11.5, 15.5, 7.8, st[1])
    # Rivets along the iron arch ring
    for rx in range(8, 40, 3):
        ry = max(2, int(11.0 - 8.2 * math.sqrt(max(0.0, 1.0 - ((rx - 23.5) / 16.5) ** 2))))
        cv_hg.px(rx, ry, ch[5])
    # Overhead steel sliding-door box track beam (x=7..40, y=8..10)
    cv_hg.rect(7, 8, 40, 10, st[2])
    cv_hg.hline(7, 40, 8, ch[4])
    for rx in range(9, 39, 4):
        cv_hg.px(rx, 9, st[5])

    # Shaded central open hangar bay gap (x=19..28, y=11..27) showing dark recessed bay & steel dolly rails
    cv_hg.rect(19, 11, 28, 27, pv[1])
    cv_hg.rect(20, 11, 27, 13, st[1])   # recessed interior ceiling truss
    cv_hg.hline(21, 26, 12, st[2])
    for py in range(14, 28):
        for px in range(19, 29):
            if px in (21, 26) and py >= 20:
                col = st[4]  # steel locomotive/airship dolly rail tracks!
            elif py < 19:
                col = kr[1] if (px + py) % 2 == 0 else st[1]
            else:
                col = pv[1] if (px + py) % 3 != 0 else pv[2]
            cv_hg.px(px, py, col)

    # Heavy Sliding Corrugated Steel Hangar Door Leaves (Left leaf x=8..18, Right leaf x=29..39, y=11..27)
    for lx0, lx1 in ((8, 18), (29, 39)):
        for py in range(11, 28):
            for px in range(lx0, lx1 + 1):
                if px in (lx0, lx1):
                    col = st[4] if px == lx0 else st[1]
                elif py in (11, 18):
                    col = st[4]
                elif py >= 24:
                    # Industrial brass-amber & dark-iron hazard chevron band along bottom rail!
                    col = yl[4] if ((px + py) // 2) % 2 == 0 else kr[2]
                else:
                    col = st[3] if (px % 2 == 0) else ib[2]
                cv_hg.px(px, py, col)
        # Small armored wire-glass inspection slit in each sliding steel leaf (daytime shaded glass)
        cv_hg.rect(lx0 + 3, 13, lx0 + 7, 16, st[1])
        cv_hg.rect(lx0 + 4, 14, lx0 + 6, 15, gl[2])
        cv_hg.px(lx0 + 4, 14, gl[4])

    # Amber/crimson clearance beacon at arch keystone (x=22..25, y=1..4)
    cv_hg.rect(22, 1, 25, 4, st[2])
    cv_hg.rect(23, 2, 24, 3, rd[4])
    cv_hg.px(23, 2, yl[5])

    # Grounded dark side plinths + C6-safe steel rail threshold apron (x=14..33, y=28..31)
    paint_foundry_plinth(cv_hg, 2, 13, 32)
    paint_foundry_plinth(cv_hg, 34, 45, 32)
    cv_hg.rect(14, 28, 33, 29, st[4])
    cv_hg.rect(14, 30, 33, 31, pv[2])
    cv_hg.px(21, 28, st[6])
    cv_hg.px(26, 28, st[6])
    out.append(({
        "id": "spi2_portal_hangar_3w",
        "name": "리벳 아치 슬라이딩 강철 격납고·화물 대문 3x2",
        "role": "portal",
        "w": 3,
        "h": 2,
        "grounded": True,
    }, cv_hg.to_image()))

    # 20. spi2_portal_foundry_3w (3x2 = 48x32, role="portal", >=3x2 P5, grounded: True P8)
    #     Grand 3w Foundry Furnace Entrance with glowing radial furnace fanlight & brass cage-lantern sconces
    cv_pf = Canvas(3, 2, pal)
    for y in range(0, 27):
        for x in range(2, 46):
            cv_pf.px(x, y, foundry_kiln_brick_px(cv_pf, x, y, seed=97))
    paint_basalt_iron_quoins(cv_pf, "l", 0, 26)
    paint_basalt_iron_quoins(cv_pf, "r", 0, 26)

    # Riveted cast-iron & brass entablature pediment hood (x=9..38, y=1..5) + flanged iron pilasters
    cv_pf.rect(9, 1, 38, 4, st[3])
    cv_pf.hline(9, 38, 1, st[5])
    cv_pf.hline(9, 38, 4, ch[5])
    for rx in range(11, 37, 4):
        cv_pf.px(rx, 2, ch[5])
    cv_pf.rect(10, 5, 13, 27, st[2])
    cv_pf.vline(11, 5, 27, st[4])
    cv_pf.rect(34, 5, 37, 27, st[2])
    cv_pf.vline(35, 5, 27, st[3])

    # Arched daytime reflective industrial transom fanlight (x=14..33, y=5..12)
    cv_pf.rect(14, 5, 33, 28, st[1])
    cv_pf.disc(23.5, 12.0, 9.5, 6.5, ch[4])
    cv_pf.disc(23.5, 12.0, 7.8, 5.0, gl[2])
    cv_pf.disc(22.0, 10.5, 4.5, 2.8, gl[4])
    cv_pf.px(21, 9, gl[5])
    for rx_off in (-5, 0, 5):
        cv_pf.vline(23 + rx_off, 7, 12, st[1])
    cv_pf.hline(14, 33, 12, ch[5])

    # Heavy riveted iron-strapped foundry double doors with daytime shaded wire-glass viewports (x=15..32, y=13..27)
    cv_pf.rect(15, 13, 32, 27, kr[2])
    cv_pf.vline(23, 13, 27, st[1])
    cv_pf.vline(24, 13, 27, st[4])
    for lx0 in (16, 26):
        # Upper daytime iron-barred viewport
        cv_pf.rect(lx0, 14, lx0 + 5, 19, ch[4])
        for gy in range(15, 19):
            for gx in range(lx0 + 1, lx0 + 5):
                if gx == lx0 + 3:
                    col = st[1]
                elif gy == 15 and gx == lx0 + 1:
                    col = gl[4]
                elif gy <= 16:
                    col = gl[3]
                else:
                    col = gl[1]
                cv_pf.px(gx, gy, col)
        # Lower riveted iron kick-plate panel
        cv_pf.rect(lx0, 21, lx0 + 5, 26, st[3])
        cv_pf.rect(lx0 + 1, 22, lx0 + 4, 25, st[2])
    cv_pf.px(22, 21, ch[6])
    cv_pf.px(25, 21, ch[6])

    # Flanking daytime unlit brass cage-lantern sconces on left & right brick piers (x=7, x=40)
    for gx in (7, 40):
        cv_pf.hline(gx - 2, gx + 2, 10, st[1])
        cv_pf.px(gx, 9, ch[5])
        cv_pf.rect(gx - 1, 11, gx + 1, 16, ch[4])   # brass lantern cage frame
        cv_pf.rect(gx - 1, 12, gx + 1, 15, gl[3])   # clear daytime glass cylinder
        cv_pf.px(gx - 1, 12, gl[5])                 # daylight glass specular glint
        cv_pf.px(gx + 1, 15, gl[1])                 # shaded interior back
        cv_pf.hline(gx - 1, gx + 1, 17, st[2])

    paint_foundry_plinth(cv_pf, 2, 13, 32)
    paint_foundry_plinth(cv_pf, 34, 45, 32)
    cv_pf.rect(14, 28, 33, 29, stone[4])
    cv_pf.rect(14, 30, 33, 31, pv[2])
    out.append(({
        "id": "spi2_portal_foundry_3w",
        "name": "주철 용광로 발광 랜턴 정문 3x2",
        "role": "portal",
        "w": 3,
        "h": 2,
        "grounded": True,
    }, cv_pf.to_image()))

    # 21. spi2_canopy_loading_4w (4x3 = 64x48, role="canopy_portal", >=4x3 P5, grounded: True P8)
    #     Projecting 4w Corrugated Iron & Brass Loading Dock Canopy stepping 1 tile south!
    cv_cp = Canvas(4, 3, pal)
    # 3/4 Sloped Corrugated Galvanized-Iron & Riveted Brass-Girder Loading Canopy (y=1..15)
    for y in range(1, 15):
        inset = max(0, (13 - y) // 3)
        for x in range(1 + inset, 63 - inset):
            brass_strap = (x in (2 + inset, 20, 21, 42, 43, 61 - inset))
            corr = (x + (14 - y) // 3) % 4
            if x in (1 + inset, 62 - inset):
                col = st[1]
            elif brass_strap:
                col = ch[6] if y % 3 == 0 else ch[4]
            elif y == 8:
                col = st[2] if corr != 0 else st[4]  # horizontal overlap lap-joint seam
            elif corr == 0:
                col = st[5] if y < 8 else st[4]
            elif corr == 2:
                col = kr[2] if y >= 10 else st[2]
            else:
                col = ib[4] if y < 8 else st[3]
            cv_cp.px(x, y, col)
    # Diagonal wrought-iron suspension tie-rods anchoring canopy back to upper wall (x=9..13 & x=50..54)
    for k in range(6):
        cv_cp.px(8 + k, 2 + k, st[1])
        cv_cp.px(9 + k, 2 + k, ch[5])
        cv_cp.px(55 - k, 2 + k, st[1])
        cv_cp.px(54 - k, 2 + k, ch[4])

    # Riveted brass & verdigris front fascia girder + hanging amber dock lamps (y=14..18)
    cv_cp.rect(1, 14, 62, 17, st[2])
    cv_cp.hline(1, 62, 14, ch[5])
    cv_cp.hline(1, 62, 17, st[1])
    for rx in range(4, 60, 4):
        cv_cp.px(rx, 15, tl[4] if (rx // 4) % 2 == 0 else ch[6])
    for lx in (13, 31, 32, 50):
        cv_cp.px(lx, 18, ch[4])
        cv_cp.px(lx, 19, gl[3])

    # Heavy Iron-Framed Industrial Loading Dock & Boiler Dispatch Bay (x=2..61, y=18..42)
    cv_cp.rect(2, 18, 61, 42, kr[2])
    cv_cp.vline(2, 18, 42, st[1])
    cv_cp.vline(61, 18, 42, st[1])
    for cx_p in (4, 19, 20, 43, 44, 59):
        cv_cp.vline(cx_p, 18, 42, st[4] if cx_p % 2 == 0 else st[2])

    # Flanking Armored Multi-Pane Daytime Dock Windows (x=6..17 and x=46..57, y=21..36)
    for wx0 in (6, 46):
        cv_cp.rect(wx0, 21, wx0 + 11, 36, ch[3])
        for py in range(22, 36):
            for px in range(wx0 + 1, wx0 + 11):
                if py < 26:
                    col = gl[4] if (px + py) % 3 == 0 else gl[3]
                elif py >= 31 and px in (wx0 + 3, wx0 + 4, wx0 + 7, wx0 + 8):
                    # Subtle shaded copper boiler drum & steel gauge silhouette behind glass
                    col = ch[3] if px < wx0 + 6 else st[3]
                elif py < 30:
                    col = gl[3] if (px - py) % 4 == 0 else gl[2]
                else:
                    col = gl[1] if (px + py) % 2 == 0 else gl[2]
                cv_cp.px(px, py, col)
        cv_cp.vline(wx0 + 5, 22, 35, st[1])
        cv_cp.hline(wx0 + 1, wx0 + 10, 28, st[1])
        # Riveted steel kick-apron below dock window
        cv_cp.rect(wx0, 37, wx0 + 11, 41, st[3])
        cv_cp.hline(wx0, wx0 + 11, 37, ch[4])

    # Central Double Steel-and-Wire-Glass Cargo Loading Doors (x=22..41, y=20..42)
    cv_cp.rect(22, 20, 41, 42, st[2])
    cv_cp.vline(31, 20, 42, st[1])
    cv_cp.vline(32, 20, 42, st[4])
    for dx0 in (24, 34):
        cv_cp.rect(dx0, 22, dx0 + 5, 31, ch[4])
        for py in range(23, 31):
            for px in range(dx0 + 1, dx0 + 5):
                if py <= 24 and (px + py) % 2 == 0:
                    col = gl[4]
                elif py <= 26:
                    col = gl[3]
                else:
                    col = gl[1] if (px + py) % 2 == 0 else gl[2]
                cv_cp.px(px, py, col)
        cv_cp.hline(dx0 + 1, dx0 + 4, 26, st[1])
        # Hazard chevron kickplate on lower cargo doors
        for py in range(33, 41):
            for px in range(dx0, dx0 + 6):
                cv_cp.px(px, py, ch[5] if ((px + py) // 2) % 2 == 0 else st[1])
    cv_cp.px(30, 32, yl[5])
    cv_cp.px(33, 32, yl[5])

    # Non-text riveted brass & verdigris gear/gauge fascia emblem on right (x=47..59, y=13..18)
    cv_cp.rect(47, 13, 59, 18, st[1])
    cv_cp.rect(48, 14, 58, 17, ch[4])
    cv_cp.rect(49, 15, 57, 16, tl[2])
    cv_cp.px(51, 15, yl[5])
    cv_cp.px(53, 15, ch[6])
    cv_cp.px(55, 15, yl[5])

    # Grounded dark iron-bumper plinths + C6-safe stone loading threshold (botLum ~ 56 <= 95!)
    paint_foundry_plinth(cv_cp, 2, 19, 48)
    paint_foundry_plinth(cv_cp, 44, 61, 48)
    cv_cp.rect(20, 43, 43, 45, stone[5])
    cv_cp.hline(20, 43, 43, ch[5])
    cv_cp.rect(20, 46, 43, 47, pv[2])
    out.append(({
        "id": "spi2_canopy_loading_4w",
        "name": "골함석·황동 트러스 하역장 캐노피 출입구 4x3",
        "role": "canopy_portal",
        "w": 4,
        "h": 3,
        "grounded": True,
    }, cv_cp.to_image()))

    # 22. spi2_win_foundry_arch (1x2 = 16x32, role="window"):
    #     Arched industrial multi-pane foundry window — daytime reflective glass (x=3..12, y=2..25)
    cv_wf = Canvas(1, 2, pal)
    cv_wf.rect(3, 7, 12, 23, pv[3])
    cv_wf.disc(7.5, 7.5, 4.8, 4.5, st[4])
    cv_wf.disc(7.5, 8.0, 3.6, 3.4, st[1])
    cv_wf.rect(4, 8, 11, 22, st[1])
    for py in range(5, 22):
        for px in range(5, 11):
            if py < 9 and ((px - 7.5) / 3.2) ** 2 + ((py - 8.2) / 3.0) ** 2 > 1.0:
                continue
            # Daytime cool reflective sky glass upper -> deep shaded interior lower
            if py <= 9:
                col = gl[5] if (px + py) % 3 == 0 else gl[4]
            elif py <= 13:
                col = gl[4] if (px - py) % 4 == 0 else gl[3]
            elif py <= 17:
                col = gl[2] if (px + py) % 3 != 0 else gl[3]
            else:
                col = gl[1] if (px + py) % 2 == 0 else st[2]
            cv_wf.px(px, py, col)
    # Iron multi-pane factory mullions
    cv_wf.vline(7, 5, 21, st[1])
    cv_wf.vline(8, 5, 21, st[2])
    cv_wf.hline(5, 10, 11, st[1])
    cv_wf.hline(5, 10, 16, st[1])
    # Riveted iron keystone + heavy basalt sill
    cv_wf.rect(7, 2, 8, 4, ch[5])
    cv_wf.rect(3, 23, 12, 24, st[4])
    cv_wf.hline(3, 12, 25, st[1])
    out.append(({
        "id": "spi2_win_foundry_arch",
        "name": "용광로 난색 발광 주철 격자 아치창 1x2",
        "role": "window",
        "w": 1,
        "h": 2,
    }, cv_wf.to_image()))

    # 23. spi2_win_workshop_bay (2x2 = 32x32, role="window"):
    #     Double riveted brass-framed airship porthole / workshop bay window (x=3..28, y=2..26)
    cv_wb = Canvas(2, 2, pal)
    # 3/4 Projecting riveted gunmetal & verdigris-copper hood (y=2..7, x=3..28)
    for y in range(2, 8):
        inset = max(0, (6 - y) // 2)
        for x in range(3 + inset, 29 - inset):
            rib = (x - 3) % 6 == 0
            cv_wb.px(x, y, ch[5] if rib else (tl[4] if y < 5 else st[3]))
    cv_wb.hline(3, 28, 7, ch[5])
    # Heavy riveted gunmetal bay housing (x=3..28, y=8..25)
    cv_wb.rect(3, 8, 28, 25, st[2])
    cv_wb.vline(3, 8, 25, st[1])
    cv_wb.vline(28, 8, 25, st[1])
    cv_wb.vline(15, 8, 23, st[4])
    cv_wb.vline(16, 8, 23, st[1])
    # Twin Heavy Riveted Brass Portholes (centers cx=9.5, cy=15.5 and cx=22.0, cy=15.5)
    for cx_p in (9.5, 22.0):
        cv_wb.disc(cx_p, 15.5, 5.2, 5.2, st[1])
        cv_wb.disc(cx_p, 15.5, 4.3, 4.3, ch[5])
        # 4 compass-point brass bolt studs on bezel
        for bx_o, by_o in ((-4, 0), (4, 0), (0, -4), (0, 4)):
            cv_wb.px(int(round(cx_p)) + bx_o, 15 + by_o, cr[6])
        # Daytime deep reflective porthole glass (cool sky glare upper-left, dark interior lower-right)
        for py in range(12, 20):
            for px in range(int(cx_p - 4), int(cx_p + 5)):
                if ((px - cx_p) / 3.1) ** 2 + ((py - 15.5) / 3.1) ** 2 <= 1.0:
                    if py <= 14:
                        col = gl[5] if px < cx_p else gl[4]
                    elif py == 15:
                        col = st[1]  # horizontal iron crossbar
                    elif py == 16:
                        col = gl[3] if px < cx_p else gl[2]
                    else:
                        col = gl[2] if px < cx_p else gl[1]
                    cv_wb.px(px, py, col)
        cv_wb.vline(int(round(cx_p)), 13, 18, st[1])
    # Bolted steel sill apron (y=23..26)
    cv_wb.rect(3, 23, 28, 25, st[3])
    cv_wb.hline(3, 28, 23, ch[4])
    for rx in range(5, 27, 4):
        cv_wb.px(rx, 24, st[5])
    cv_wb.hline(3, 28, 26, st[1])
    out.append(({
        "id": "spi2_win_workshop_bay",
        "name": "이중 황동 리벳 현창(포트홀) 공방 베이창 2x2",
        "role": "window",
        "w": 2,
        "h": 2,
    }, cv_wb.to_image()))

    # 24. spi2_stair_dock_2w (2x2 = 32x32, role="terrace_stair", grounded: True, C6 Overbite!)
    #     Stone-and-iron loading ramp steps with brass hazard nosings & mooring bollards
    cv_st = Canvas(2, 2, pal)
    for step_idx, (y0, y1, tread_c, riser_c) in enumerate((
        (10, 14, st[5], st[2]),
        (15, 19, stone[5], st[2]),
        (20, 24, st[4], pv[1]),
        (25, 29, stone[4], pv[1]),
    )):
        cv_st.rect(4, y0, 27, y0 + 2, tread_c)
        # Gleaming brass anti-slip nosing bar on top overbite & alternate steps
        if step_idx in (0, 2):
            for nx in range(5, 27):
                cv_st.px(nx, y0, ch[5] if nx % 2 == 0 else yl[4])
        cv_st.rect(4, y0 + 3, 27, y1, riser_c)
    # Riveted iron & basalt dockside cheek-walls + heavy brass mooring capstans
    for y in range(9, 32):
        cv_st.rect(1, y, 4, y, st[4] if y < 16 else pv[3])
        cv_st.rect(27, y, 30, y, st[3] if y < 16 else pv[2])
        cv_st.px(1, y, st[1])
        cv_st.px(30, y, st[1])
    cv_st.disc(2.5, 9.0, 2.1, 2.0, ch[6])
    cv_st.disc(28.5, 9.0, 2.1, 2.0, ch[4])
    cv_st.hline(1, 30, 30, pv[2])
    cv_st.hline(1, 30, 31, st[1])
    out.append(({
        "id": "spi2_stair_dock_2w",
        "name": "강철 발판·황동 계류주 하역장 계단 2x2",
        "role": "terrace_stair",
        "w": 2,
        "h": 2,
        "grounded": True,
    }, cv_st.to_image()))

    return out


def make_towers_chimneys_and_props(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Brass-domed airship beacon tower (`pavilion_34` + shaft), smokestack (`P9`), turbine dormer, 3 industrial props."""
    out: list[tuple[dict[str, Any], Image.Image]] = []
    st = pal.ramps["steel"]
    kr = pal.ramps["kuro"]
    pv = pal.ramps["pavement"]
    stone = pal.ramps["stone"]
    ch = pal.ramps["cha"]
    sw = pal.ramps["straw"]
    yl = pal.ramps["yellow"]
    og = pal.ramps["orange"]
    rd = pal.ramps["red"]
    cr = pal.ramps["cream"]
    tl = pal.ramps["teal"]
    md = pal.ramps["midori"]
    gl = pal.ramps["glass"]

    # 25. spi2_tower_beacon_top (2x3 = 32x48, role="tower_top", projection="pavilion_34", minSideEavePx=10)
    #     gates.py P7: upper_h=31; x=0..31 has 16px vertical eave span (y=12..27 >= 10px);
    #     beacon lantern at y=28..43 (includes shaft_y=37) spans x=5..26 (w_shaft=22 -> overhang=10px >= 8px!).
    cv_tt = Canvas(2, 3, pal)
    # Brass airship mooring mast & anemometer cross-arms (y=0..4)
    cv_tt.vline(15, 0, 4, ch[6])
    cv_tt.vline(16, 1, 4, ch[4])
    cv_tt.hline(12, 19, 2, st[5])
    cv_tt.px(12, 1, yl[5])
    cv_tt.px(19, 1, yl[5])

    # 3/4 Ribbed Oxidized-Brass & Verdigris-Copper Octagonal Dome + Iron Observation Gallery (y=4..27)
    for y in range(4, 28):
        if y < 14:
            # Smooth rounded dome cupola flaring to full 32px at y=14 (y=14..27 -> 14px vertical side eaves >= 10px!)
            t = (y - 4) / 10.0
            half_w = min(16, 3 + int(math.sin(t * math.pi * 0.5) * 13.2))
        else:
            half_w = 16  # x=0..31 -> 14px vertical side eaves at x=0,1 & x=30,31!
        xl, xr = max(0, 16 - half_w), min(31, 15 + half_w)
        rib_l = max(xl + 1, 12 - (y - 4) // 3)
        rib_r = min(xr - 1, 19 + (y - 4) // 3)
        for x in range(xl, xr + 1):
            if y >= 24:
                # Riveted gunmetal & brass cantilevered observation gallery rim
                if y == 24:
                    col = ch[5] if x % 3 != 0 else st[5]
                elif y == 27 or x in (xl, xr):
                    col = st[1]
                else:
                    col = st[4] if (x % 4 == 1) else st[2]
            elif x in (xl, xr):
                col = st[1]
            elif y == 17:
                # Subtle horizontal riveted brass tension hoop around dome waist
                col = ch[6] if x < 16 else ch[3]
            elif x in (rib_l, 15, 16, rib_r):
                col = ch[6] if x <= 15 else ch[3]
            elif x < rib_l:
                # Sunlit West brass-verdigris dome facet
                col = sw[5] if y < 10 else (tl[4] if (x + y) % 2 == 0 else sw[4])
            elif x > rib_r:
                # Shaded East dome facet
                col = ch[2] if (x + y) % 2 == 0 else md[2]
            else:
                col = sw[4] if y < 10 else (ch[5] if y < 17 else (tl[3] if (x + y) % 2 == 0 else ch[4]))
            cv_tt.px(x, y, col)

    # Illuminated Fresnel Airship Beacon Lantern Housing (y=28..43, x=5..26 -> w_shaft=22px!)
    cv_tt.rect(5, 28, 26, 43, st[2])
    cv_tt.vline(5, 28, 43, st[1])
    cv_tt.vline(6, 28, 43, st[4])
    cv_tt.vline(25, 28, 43, st[2])
    cv_tt.vline(26, 28, 43, st[1])
    # Daytime Faceted Fresnel Glass Beacon Chamber (x=8..23, y=30..41)
    for py in range(30, 42):
        for px in range(8, 24):
            dist = math.hypot((px - 15.5) / 6.5, (py - 35.5) / 5.0)
            if px in (11, 19) or py == 36:
                col = st[1]  # iron beacon cage bars
            elif dist <= 0.36:
                col = ch[5] if py < 36 else ch[4]  # unlit brass optical lens mount inside housing
            elif py <= 33:
                col = gl[5] if (px + py) % 3 == 0 else gl[4]
            elif py <= 37:
                col = gl[4] if px < 15 else gl[3]
            else:
                col = gl[2] if (px + py) % 2 == 0 else gl[1]
            cv_tt.px(px, py, col)
    cv_tt.hline(7, 24, 29, ch[5])
    cv_tt.hline(7, 24, 42, ch[4])

    # Flared riveted steel & brass collar at bottom (y=44..47, below shaft_y=37) matching 2w shaft (x=2..29)
    cv_tt.rect(3, 44, 28, 45, st[4])
    cv_tt.rect(2, 46, 29, 47, ch[4])
    cv_tt.hline(2, 29, 47, st[1])
    out.append(({
        "id": "spi2_tower_beacon_top",
        "name": "황동돔·프레넬 항공등대 신호탑 상부 2x3",
        "role": "tower_top",
        "w": 2,
        "h": 3,
        "projection": "pavilion_34",
        "minSideEavePx": 10,
    }, cv_tt.to_image()))

    # 26. spi2_tower_beacon_shaft (2x2 = 32x32, role="tower_shaft"):
    #     Riveted dark-brick & steel I-beam shaft with Giant Glowing Brass Master Pressure Manometer Dial
    cv_ts = Canvas(2, 2, pal)
    for y in range(32):
        for x in range(2, 30):
            cv_ts.px(x, y, foundry_kiln_brick_px(cv_ts, x, y, seed=103))
    # Heavy riveted steel corner I-beam columns (x=2..5 and x=26..29)
    for cx0, hi_x, sh_x in ((2, 3, 2), (26, 27, 29)):
        cv_ts.rect(cx0, 0, cx0 + 3, 31, st[2])
        cv_ts.vline(hi_x, 0, 31, st[4])
        cv_ts.vline(sh_x, 0, 31, st[1])
        for ry in range(2, 30, 5):
            cv_ts.px(cx0 + 2, ry, ch[5])
    # Vertical copper steam-pressure conduit feeding the master dial (x=7..8, y=0..31)
    cv_ts.vline(7, 0, 31, ch[5])
    cv_ts.vline(8, 0, 31, ch[2])
    for fy in (6, 22):
        cv_ts.hline(6, 9, fy, yl[4])

    # Giant Illuminated Brass Pressure-Gauge Dial (cx=17.0, cy=13.5, r=7.2)
    cv_ts.disc(17.0, 13.5, 7.3, 7.3, st[1])
    cv_ts.disc(17.0, 13.5, 6.2, 6.2, ch[5])
    cv_ts.disc(17.0, 13.5, 4.8, 4.8, cr[6])
    # Red high-pressure danger arc on upper-right quadrant + dark steel gauge needle
    for gx, gy in ((19, 10), (20, 11), (20, 12), (20, 13)):
        cv_ts.px(gx, gy, rd[3])
    cv_ts.px(17, 13, st[1])
    cv_ts.px(18, 12, st[1])
    cv_ts.px(19, 11, rd[2])
    cv_ts.px(15, 11, st[3])
    cv_ts.px(14, 14, st[3])

    # Iron steam-relief louver grille below gauge (x=12..22, y=23..27)
    cv_ts.rect(12, 23, 22, 27, st[1])
    for ly in (24, 26):
        cv_ts.hline(13, 21, ly, st[4])
    # Riveted steel & brass collar band at base (y=29..31)
    cv_ts.hline(2, 29, 29, st[4])
    cv_ts.hline(2, 29, 30, ch[4])
    cv_ts.hline(2, 29, 31, st[1])
    out.append(({
        "id": "spi2_tower_beacon_shaft",
        "name": "리벳 벽돌·강철 대형 증기압력계 탑신 2x2",
        "role": "tower_shaft",
        "w": 2,
        "h": 2,
    }, cv_ts.to_image()))

    # 27. spi2_chimney_stack (1x2 = 16x32, role="chimney_topdown" — P9: upper 12px maxL>=95 & minL<=50!)
    #     Tall soot-brick industrial smokestack with iron tension bands & cast-iron steam crown cap
    cv_ch = Canvas(1, 2, pal)
    # 3/4 Top-down heavy cast-iron & stone steam-crown rim `□` (x=2..13, y=2..9) + deep soot flue `■`
    cv_ch.rect(2, 2, 13, 9, st[1])
    cv_ch.rect(3, 2, 12, 8, stone[6])     # bright rim highlight L > 205 >= 95!
    cv_ch.rect(4, 3, 11, 7, ch[5])        # brass inner flue ring
    cv_ch.rect(5, 4, 10, 6, pv[0])        # soot rim L ~ 39 <= 50
    cv_ch.rect(6, 4, 9, 6, st[0])         # deep flue core L ~ 28.7 <= 50!
    # Corbelled iron neck collar (y=9..10)
    cv_ch.hline(2, 13, 9, st[4])
    cv_ch.hline(3, 12, 10, ch[4])
    # Soot-kiln dark brick stack bound by 3 riveted iron tension bands (x=3..12, y=11..25)
    for y in range(11, 26):
        for x in range(3, 13):
            if x in (3, 12):
                col = st[1]
            elif y in (14, 19, 23):
                # Riveted iron tension strap with bolt lug
                col = ch[5] if x in (5, 10) else (st[4] if x < 8 else st[2])
            elif x < 8:
                col = foundry_kiln_brick_px(cv_ch, x, y, seed=109)
            else:
                col = pal.ramps["brick"][2] if y % 3 else pal.ramps["soil"][1]
            cv_ch.px(x, y, col)
    # Bolted tension lugs protruding 1px on tension band rows
    for by in (14, 19, 23):
        cv_ch.px(2, by, st[3])
        cv_ch.px(13, by, st[1])
    # Riveted gunmetal roof-flashing saddle at base (x=2..13, y=25..27; y=28..31 transparent)
    cv_ch.hline(2, 13, 25, st[4])
    cv_ch.hline(2, 13, 26, st[2])
    cv_ch.hline(2, 13, 27, st[1])
    out.append(({
        "id": "spi2_chimney_stack",
        "name": "그을음 벽돌·철제 인장밴드 산업용 굴뚝 1x2",
        "role": "chimney_topdown",
        "w": 1,
        "h": 2,
    }, cv_ch.to_image()))

    # 28. spi2_dormer_turbine (1x2 = 16x32, role="dormer_34"):
    #     Copper rooftop turbine / bulbous steam-dome ventilator dormer (y=5..28)
    cv_dm = Canvas(1, 2, pal)
    # Top brass pressure-relief spindle valve (y=5..7)
    cv_dm.vline(7, 5, 7, ch[6])
    cv_dm.vline(8, 6, 7, ch[3])
    cv_dm.hline(6, 9, 6, yl[4])
    # Bulbous 3/4 ribbed copper & verdigris turbine dome (y=8..16, x=2..13)
    for y in range(8, 17):
        hw = min(6, 2 + int(math.sin(((y - 7) / 9.0) * math.pi * 0.55) * 4.5))
        xl, xr = 8 - hw, 7 + hw
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                col = st[1]
            elif (x - xl) % 2 == 1 and 10 <= y <= 14:
                # Rotary turbine exhaust fins/slots
                col = kr[2] if x >= 8 else tl[2]
            elif x < 8:
                col = ch[6] if y < 11 else (tl[4] if x % 2 == 0 else ch[5])
            else:
                col = ch[3] if y < 11 else (md[2] if x % 2 == 0 else ch[2])
            cv_dm.px(x, y, col)
    cv_dm.hline(2, 13, 16, ch[5])
    # Riveted gunmetal dormer housing + daytime reflective circular bullseye glass (x=3..12, y=17..26)
    cv_dm.rect(3, 17, 12, 26, st[2])
    cv_dm.vline(3, 17, 26, st[1])
    cv_dm.vline(12, 17, 26, st[1])
    cv_dm.disc(7.5, 21.5, 3.3, 3.3, ch[5])
    cv_dm.disc(7.5, 21.5, 2.2, 2.2, gl[2])
    cv_dm.px(7, 20, gl[5])
    cv_dm.px(6, 21, gl[4])
    # Flared copper & iron flashing apron (x=2..13, y=26..28)
    cv_dm.hline(2, 13, 26, tl[4])
    cv_dm.hline(2, 13, 27, ch[4])
    cv_dm.hline(2, 13, 28, st[1])
    out.append(({
        "id": "spi2_dormer_turbine",
        "name": "동제 루프탑 증기터빈·벤트 도머 1x2",
        "role": "dormer_34",
        "w": 1,
        "h": 2,
    }, cv_dm.to_image()))

    # 29. spi2_prop_boiler_pipes (1x2 = 16x32, role="prop_addon"):
    #     Exterior coiled copper boiler heat-exchanger pipes, illuminated brass gauge & red shutoff valve
    cv_pp = Canvas(1, 2, pal)
    # Main vertical copper boiler manifold (x=4..7, y=2..26) + coiled copper return loops (x=8..11)
    cv_pp.rect(4, 2, 7, 26, ch[3])
    cv_pp.vline(4, 2, 26, st[1])
    cv_pp.vline(5, 2, 26, og[4])
    cv_pp.vline(6, 2, 26, ch[6])
    # 3 Coiled copper condenser loops on right (y=5..7, y=9..11, y=19..21)
    for cy0 in (5, 9, 19):
        cv_pp.rect(7, cy0, 11, cy0 + 2, ch[4])
        cv_pp.hline(7, 11, cy0, ch[6])
        cv_pp.hline(7, 11, cy0 + 2, st[1])
        cv_pp.px(12, cy0 + 1, ch[3])
    # Verdigris steam exhaust hood at top (x=3..9, y=1..3)
    cv_pp.rect(3, 1, 9, 2, tl[4])
    cv_pp.hline(4, 8, 1, tl[5])
    # Heavy iron wall-clamp straps
    for fy in (8, 17, 25):
        cv_pp.rect(3, fy, 12, fy + 1, st[4])
        cv_pp.hline(3, 12, fy + 1, st[1])
    # Illuminated Brass Pressure Gauge (cx=10.0, cy=14.0, r=2.9)
    cv_pp.disc(10.0, 14.0, 3.0, 3.0, ch[3])
    cv_pp.disc(10.0, 14.0, 2.1, 2.1, cr[6])
    cv_pp.px(10, 14, rd[3])
    cv_pp.px(11, 13, rd[3])
    # Crimson Cast-Iron Valve Handwheel (cx=5.5, cy=22.0, r=2.5)
    cv_pp.disc(5.5, 22.0, 2.5, 2.5, rd[3])
    cv_pp.px(5, 21, rd[4])
    cv_pp.px(6, 22, yl[5])
    out.append(({
        "id": "spi2_prop_boiler_pipes",
        "name": "외벽 코일 동배관·압력계·밸브 소품 1x2",
        "role": "prop_addon",
        "w": 1,
        "h": 2,
    }, cv_pp.to_image()))

    # 30. spi2_prop_sign_dock (1x1 = 16x16, role="prop_addon"):
    #     Hanging Brass Wrench / Airship Dock Guild Sign (x=2..13, y=1..14)
    cv_sg = Canvas(1, 1, pal)
    cv_sg.hline(2, 13, 2, st[1])
    cv_sg.hline(3, 12, 3, st[4])
    cv_sg.vline(2, 1, 7, st[1])
    cv_sg.px(3, 4, st[3])
    cv_sg.px(5, 4, ch[5])
    cv_sg.px(11, 4, ch[5])
    # Dark-rimmed Brass Shield Plaque (x=3..13, y=5..14) with Airship Dirigible Hull & Fin Silhouette
    cv_sg.rect(3, 5, 13, 13, st[1])
    cv_sg.rect(4, 14, 12, 14, st[1])
    cv_sg.rect(4, 6, 12, 12, ch[5])
    cv_sg.rect(5, 7, 11, 11, tl[2])
    # Golden Brass Zeppelin/Airship Envelope + Tail Fin & Gondola (non-text guild icon!)
    cv_sg.hline(6, 10, 8, yl[5])
    cv_sg.hline(5, 11, 9, ch[6])
    cv_sg.px(7, 8, cr[6])
    cv_sg.px(5, 7, yl[4])   # upper tail fin
    cv_sg.px(5, 10, yl[4])  # lower tail fin
    cv_sg.hline(7, 9, 10, ch[4])  # airship gondola
    out.append(({
        "id": "spi2_prop_sign_dock",
        "name": "비행선·공창 황동 길드 걸이간판 1x1",
        "role": "prop_addon",
        "w": 1,
        "h": 1,
    }, cv_sg.to_image()))

    # 31. spi2_prop_crane_davit (1x2 = 16x32, role="prop_addon"):
    #     Wall-mounted riveted iron coal-hoist / crane jib davit with brass pulley, chain & coal bucket (x=3..13, y=1..26)
    cv_cr = Canvas(1, 2, pal)
    # Vertical steel mast bolted to wall (x=3..5, y=2..25)
    cv_cr.rect(3, 2, 5, 25, st[2])
    cv_cr.vline(3, 2, 25, st[1])
    cv_cr.vline(4, 2, 25, st[4])
    for my in (4, 13, 23):
        cv_cr.rect(3, my, 6, my + 1, ch[4])
    # Horizontal & diagonal steel truss jib boom projecting right (x=5..13, y=2..12)
    cv_cr.hline(5, 12, 3, st[5])
    cv_cr.hline(5, 12, 4, st[2])
    for k in range(7):
        cv_cr.px(5 + k, 11 - k, st[4])
        cv_cr.px(5 + k, 12 - k, st[1])
    # Brass pulley sheave wheel at boom tip (cx=11.5, cy=4.5)
    cv_cr.disc(11.5, 4.5, 2.0, 2.0, ch[6])
    cv_cr.px(11, 4, st[1])
    # Taut vertical iron hoist chain (x=11, y=6..18) + forged brass hook
    for cy in range(6, 18):
        cv_cr.px(11, cy, st[5] if cy % 2 == 0 else st[2])
    cv_cr.px(11, 18, ch[6])
    cv_cr.px(10, 19, ch[5])
    # Suspended iron coal/slag bucket with glowing hot coal ember top (x=8..13, y=20..25)
    cv_cr.hline(9, 12, 20, og[4])
    cv_cr.px(10, 20, yl[5])
    cv_cr.rect(8, 21, 13, 24, st[3])
    cv_cr.vline(8, 21, 24, st[1])
    cv_cr.vline(13, 21, 24, st[1])
    cv_cr.hline(9, 12, 22, ch[4])
    cv_cr.hline(9, 12, 25, st[1])
    out.append(({
        "id": "spi2_prop_crane_davit",
        "name": "강철 석탄 호이스트·크레인 대빗 소품 1x2",
        "role": "prop_addon",
        "w": 1,
        "h": 2,
    }, cv_cr.to_image()))

    return out


# ---------------------------------------------------------------------------
# 8 Distinct Non-Boxy Industrial & Airship Dock Compounds (5 Topologies)
# ---------------------------------------------------------------------------


def build_compounds() -> list[dict[str, Any]]:
    iron_mids = ["spi2_roof_iron_mA"]
    hangar_mids = ["spi2_roof_hangar_mA"]
    foundry_mids = ["spi2_wall_foundry_mA"]
    dock_mids = ["spi2_wall_dock_mA"]
    girder_mids = ["spi2_band_girder_m"]

    # 1. sp-bgen-boiler-pumphouse (`small`, 5x7 = 35, `canopy_annex`) — 증기 보일러 펌프실
    c1_stamps: list[dict[str, Any]] = [
        {"macro": "wall_span", "x": 0, "y": 0, "w": 4, "left": "spi2_roof_iron_l", "mids": iron_mids, "right": "spi2_roof_iron_r"},
        {"part": "spi2_chimney_stack", "x": 1, "y": 0},
        {"part": "spi2_dormer_turbine", "x": 2, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 2, "w": 4, "left": "spi2_wall_foundry_l", "mids": foundry_mids, "right": "spi2_wall_foundry_r"},
        {"part": "spi2_win_foundry_arch", "x": 1, "y": 2},
        {"part": "spi2_win_foundry_arch", "x": 2, "y": 2},
        {"part": "spi2_prop_crane_davit", "x": 3, "y": 2},
        {"macro": "band_span", "x": 0, "y": 3, "w": 4, "left": "spi2_band_girder_l", "mids": girder_mids, "right": "spi2_band_girder_m"},
        # Right 1w Stepped High-Pressure Condenser Annex (x=4, y=2..5 -> skyline_step=2, ground_step=1!)
        {"part": "spi2_roof_iron_r", "x": 4, "y": 2},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "spi2_wall_foundry_l", "mids": foundry_mids, "right": "spi2_wall_foundry_r"},
        {"part": "spi2_prop_boiler_pipes", "x": 4, "y": 4},
        # Projecting 4w Corrugated Iron & Brass Loading Canopy stepping +1 tile south to y=6
        {"part": "spi2_canopy_loading_4w", "x": 0, "y": 4},
    ]

    # 2. sp-bgen-foundry-smithy (`small`, 6x6 = 36, `cruciform_portico`) — 주철 대장간·주조소
    c2_stamps: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "spi2_roof_hangar_l", "mids": hangar_mids, "right": "spi2_roof_hangar_r"},
        {"part": "spi2_chimney_stack", "x": 1, "y": 0},
        {"part": "spi2_chimney_stack", "x": 4, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "spi2_wall_foundry_l", "mids": foundry_mids, "right": "spi2_wall_foundry_r"},
        {"part": "spi2_win_foundry_arch", "x": 0, "y": 3},
        {"part": "spi2_win_foundry_arch", "x": 4, "y": 3},
        {"part": "spi2_prop_boiler_pipes", "x": 5, "y": 3},
        # Central Projecting 3w Iron-and-Glass Sawtooth Gable Portico stepping +1 tile south (x=1..3, y=1..5)
        {"macro": "gable_wing", "x": 1, "y": 1, "valley": "spi2_gable_valley_3w", "valleyH": 1, "slope": "spi2_gable_slope_3w", "slopeRows": 0, "front": "spi2_gable_front_3w"},
        {"part": "spi2_portal_foundry_3w", "x": 1, "y": 4},
    ]

    # 3. sp-bgen-coal-depot (`medium`, 7x7 = 49, `canopy_annex`) — 석탄·증기 연료 창고
    c3_stamps: list[dict[str, Any]] = [
        # Left 5w 2-Storey Main Coal Bunker & Fuel Hall (x=0..4, y=0..6)
        {"macro": "ridge_span", "x": 0, "y": 0, "w": 5, "left": "spi2_roof_hangar_l", "mids": hangar_mids, "right": "spi2_roof_hangar_r"},
        {"part": "spi2_dormer_turbine", "x": 2, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 2, "w": 5, "left": "spi2_wall_dock_l", "mids": dock_mids, "right": "spi2_wall_dock_r"},
        {"part": "spi2_win_workshop_bay", "x": 1, "y": 2},
        {"part": "spi2_prop_crane_davit", "x": 3, "y": 2},
        {"macro": "band_span", "x": 0, "y": 3, "w": 5, "left": "spi2_band_girder_l", "mids": girder_mids, "right": "spi2_band_girder_m"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "spi2_wall_foundry_l", "mids": foundry_mids, "right": "spi2_wall_foundry_mA"},
        # Right 2w Stepped Fuel-Transfer & Hoist Annex (x=5..6, y=1..5)
        {"part": "spi2_roof_iron_mA", "x": 5, "y": 2},
        {"part": "spi2_roof_iron_r", "x": 6, "y": 2},
        {"part": "spi2_chimney_stack", "x": 5, "y": 1},
        {"part": "spi2_wall_dock_mA", "x": 5, "y": 4},
        {"part": "spi2_wall_dock_r", "x": 6, "y": 4},
        {"part": "spi2_win_workshop_bay", "x": 5, "y": 4},
        {"part": "spi2_prop_sign_dock", "x": 4, "y": 4},
        # Projecting 4w Corrugated Iron Loading Canopy stepping +1 tile south (x=0..3, y=4..6)
        {"part": "spi2_canopy_loading_4w", "x": 0, "y": 4},
    ]

    # 4. sp-bgen-pressure-gauge-tower (`medium`, 6x7 = 42, `asymmetric_tower_l`) — 증기압 관측·신호탑
    c4_stamps: list[dict[str, Any]] = [
        # Right 4w Steam Regulator & Valve Hall (x=2..5, y=1..5, with mA overlap at x=1 for C7 0px seam!)
        {"part": "spi2_roof_iron_mA", "x": 2, "y": 1},
        {"part": "spi2_roof_iron_mA", "x": 3, "y": 1},
        {"part": "spi2_roof_iron_mA", "x": 4, "y": 1},
        {"part": "spi2_roof_iron_r", "x": 5, "y": 1},
        {"part": "spi2_chimney_stack", "x": 4, "y": 0},
        {"part": "spi2_dormer_turbine", "x": 2, "y": 1},
        {"macro": "wall_span", "x": 1, "y": 3, "w": 5, "left": "spi2_wall_foundry_mA", "mids": foundry_mids, "right": "spi2_wall_foundry_r"},
        {"macro": "band_span", "x": 1, "y": 3, "w": 5, "left": "spi2_band_girder_m", "mids": girder_mids, "right": "spi2_band_girder_r"},
        {"macro": "wall_span", "x": 1, "y": 4, "w": 5, "left": "spi2_wall_foundry_mA", "mids": foundry_mids, "right": "spi2_wall_foundry_r"},
        {"part": "spi2_portal_foundry_3w", "x": 2, "y": 4},
        {"part": "spi2_win_foundry_arch", "x": 5, "y": 4},
        # Left 2w Forward-Stepping Brass-Domed Pressure-Gauge & Beacon Tower (x=0..1, y=0..6)
        {"part": "spi2_tower_beacon_top", "x": 0, "y": 0},
        {"part": "spi2_tower_beacon_shaft", "x": 0, "y": 3},
        {"part": "spi2_wall_dock_l", "x": 0, "y": 5},
        {"part": "spi2_wall_dock_r", "x": 1, "y": 5},
        {"part": "spi2_win_foundry_arch", "x": 0, "y": 5},
        {"part": "spi2_prop_boiler_pipes", "x": 1, "y": 5},
    ]

    # 5. sp-bgen-turbine-generator (`medium`, 7x7 = 49, `cruciform_portico`) — 대형 터빈 발전소
    c5_stamps: list[dict[str, Any]] = [
        # 7w Gunmetal Barrel-Vault Main Generator Hall (x=0..6, y=1..5) + Twin Smokestacks on full mA bays
        {"macro": "wall_span", "x": 0, "y": 1, "w": 7, "left": "spi2_roof_iron_l", "mids": iron_mids, "right": "spi2_roof_iron_r"},
        {"part": "spi2_chimney_stack", "x": 1, "y": 0},
        {"part": "spi2_chimney_stack", "x": 5, "y": 0},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 7, "left": "spi2_wall_dock_l", "mids": dock_mids, "right": "spi2_wall_dock_r"},
        {"macro": "band_span", "x": 0, "y": 3, "w": 7, "left": "spi2_band_girder_l", "mids": girder_mids, "right": "spi2_band_girder_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 7, "left": "spi2_wall_foundry_l", "mids": foundry_mids, "right": "spi2_wall_foundry_r"},
        {"part": "spi2_win_workshop_bay", "x": 0, "y": 4},
        {"part": "spi2_win_workshop_bay", "x": 5, "y": 4},
        # Central Projecting 3w Cruciform Sawtooth Gable Portico stepping +1 tile south (x=2..4, y=1..6)
        {"macro": "gable_wing", "x": 2, "y": 1, "valley": "spi2_gable_valley_3w", "valleyH": 1, "slope": "spi2_gable_slope_3w", "slopeRows": 1, "front": "spi2_gable_front_3w"},
        {"part": "spi2_portal_foundry_3w", "x": 2, "y": 5},
    ]

    # 6. sp-bgen-airship-berth-office (`medium`, 8x7 = 56, `asymmetric_tower_l`) — 비행선 계류 관제소
    c6_stamps: list[dict[str, Any]] = [
        # Right 6w Hangar-Roofed Airship Berth Terminal (x=2..7, y=1..5, overlapped cleanly at x=1 by Beacon Tower!)
        {"macro": "ridge_span", "x": 1, "y": 1, "w": 7, "left": "spi2_roof_hangar_l", "mids": hangar_mids, "right": "spi2_roof_hangar_r"},
        {"part": "spi2_chimney_stack", "x": 5, "y": 0},
        {"part": "spi2_dormer_turbine", "x": 3, "y": 1},
        {"macro": "wall_span", "x": 1, "y": 3, "w": 7, "left": "spi2_wall_dock_mA", "mids": dock_mids, "right": "spi2_wall_dock_r"},
        {"macro": "band_span", "x": 1, "y": 3, "w": 7, "left": "spi2_band_girder_m", "mids": girder_mids, "right": "spi2_band_girder_r"},
        {"macro": "wall_span", "x": 1, "y": 4, "w": 7, "left": "spi2_wall_dock_mA", "mids": dock_mids, "right": "spi2_wall_dock_r"},
        {"part": "spi2_win_workshop_bay", "x": 6, "y": 4},
        # Elevated Loading Dock Canopy (x=2..5, y=3..5) + Overbite Stone-Iron Ramp Steps (x=3..4, y=5..6, C6!)
        {"part": "spi2_canopy_loading_4w", "x": 2, "y": 3},
        {"part": "spi2_stair_dock_2w", "x": 3, "y": 5},
        # Left 2w Forward-Stepping Airship Fresnel Beacon & Mooring Control Tower (x=0..1, y=0..6)
        {"part": "spi2_tower_beacon_top", "x": 0, "y": 0},
        {"part": "spi2_tower_beacon_shaft", "x": 0, "y": 3},
        {"part": "spi2_wall_foundry_l", "x": 0, "y": 5},
        {"part": "spi2_wall_foundry_r", "x": 1, "y": 5},
        {"part": "spi2_win_foundry_arch", "x": 0, "y": 5},
        {"part": "spi2_prop_boiler_pipes", "x": 1, "y": 5},
    ]

    # 7. sp-bgen-zeppelin-hangar (`medium`, 8x8 = 64, `arcade_hall`) — 비행선 정비 격납고
    c7_stamps: list[dict[str, Any]] = [
        {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "spi2_roof_hangar_l", "mids": hangar_mids, "right": "spi2_roof_hangar_r"},
        {"part": "spi2_chimney_stack", "x": 1, "y": 0},
        {"part": "spi2_dormer_turbine", "x": 6, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "spi2_wall_dock_l", "mids": dock_mids, "right": "spi2_wall_dock_r"},
        {"part": "spi2_win_workshop_bay", "x": 1, "y": 3},
        {"part": "spi2_win_foundry_arch", "x": 6, "y": 3},
        {"part": "spi2_prop_boiler_pipes", "x": 0, "y": 3},
        {"part": "spi2_prop_crane_davit", "x": 7, "y": 3},
        {"macro": "band_span", "x": 0, "y": 4, "w": 8, "left": "spi2_band_girder_l", "mids": girder_mids, "right": "spi2_band_girder_r"},
        {"macro": "wall_span", "x": 0, "y": 5, "w": 8, "left": "spi2_wall_foundry_l", "mids": foundry_mids, "right": "spi2_wall_foundry_r"},
        # 1F Auxiliary Airship Engine & Cargo Sliding Bay on left (x=0..2, y=5..6) + Porthole Workshop on right
        {"part": "spi2_portal_hangar_3w", "x": 0, "y": 5},
        {"part": "spi2_win_workshop_bay", "x": 6, "y": 5},
        # Central Projecting 3w Sawtooth Gable Zeppelin Hangar Bay stepping +1 tile south (x=3..5, y=1..7)
        {"macro": "gable_wing", "x": 3, "y": 1, "valley": "spi2_gable_valley_3w", "valleyH": 1, "slope": "spi2_gable_slope_3w", "slopeRows": 2, "front": "spi2_gable_front_3w"},
        {"part": "spi2_portal_hangar_3w", "x": 3, "y": 6},
    ]

    # 8. sp-bgen-guild-rail-foundry (`medium`, 8x8 = 64, `courtyard_u`) — 철도·기관차 조립 공창
    c8_stamps: list[dict[str, Any]] = [
        # North Main 2-Storey Boiler & Gantry Assembly Hall (x=0..7, y=1..5)
        {"macro": "wall_span", "x": 0, "y": 1, "w": 8, "left": "spi2_roof_iron_l", "mids": iron_mids, "right": "spi2_roof_iron_r"},
        {"part": "spi2_dormer_turbine", "x": 3, "y": 1},
        {"part": "spi2_dormer_turbine", "x": 4, "y": 1},
        {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "spi2_wall_foundry_l", "mids": foundry_mids, "right": "spi2_wall_foundry_r"},
        {"macro": "band_span", "x": 0, "y": 3, "w": 8, "left": "spi2_band_girder_l", "mids": girder_mids, "right": "spi2_band_girder_r"},
        {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "spi2_wall_foundry_l", "mids": foundry_mids, "right": "spi2_wall_foundry_r"},
        # Recessed Courtyard Dispatch Canopy (x=2..5, y=3..5) + Overbite Loading Ramp Steps (x=3..4, y=5..6)
        {"part": "spi2_canopy_loading_4w", "x": 2, "y": 3},
        {"part": "spi2_stair_dock_2w", "x": 3, "y": 5},
        # Forward-Stepping West Locomotive Erecting Gable Wing (x=0..2, y=0..7) + Smokestack ON TOP
        {"macro": "gable_wing", "x": 0, "y": 1, "valley": "spi2_gable_valley_3w", "valleyH": 1, "slope": "spi2_gable_slope_3w", "slopeRows": 2, "front": "spi2_gable_front_3w"},
        {"part": "spi2_chimney_stack", "x": 1, "y": 0},
        {"part": "spi2_portal_hangar_3w", "x": 0, "y": 6},
        # Forward-Stepping East Boiler-Tender & Hoist Gable Wing (x=5..7, y=0..7) + Smokestack ON TOP
        {"macro": "gable_wing", "x": 5, "y": 1, "valley": "spi2_gable_valley_3w", "valleyH": 1, "slope": "spi2_gable_slope_3w", "slopeRows": 2, "front": "spi2_gable_front_3w"},
        {"part": "spi2_chimney_stack", "x": 6, "y": 0},
        {"macro": "wall_span", "x": 5, "y": 6, "w": 3, "left": "spi2_wall_dock_l", "mids": dock_mids, "right": "spi2_wall_dock_r"},
        {"part": "spi2_win_workshop_bay", "x": 5, "y": 6},
        {"part": "spi2_prop_sign_dock", "x": 7, "y": 6},
    ]

    return [
        {
            "id": "sp-bgen-boiler-pumphouse",
            "name": "증기 보일러 펌프실",
            "topology": "canopy_annex",
            "tier": "small",
            "w": 5,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "증기 펌프실",
                "en": "BOILER PUMP",
                "ja": "蒸気ポンプ室",
                "zh": "蒸汽泵房",
            },
            "tags": ["steampunk", "industrial", "boiler", "pumphouse", "canopy"],
            "description": "리벳 건메탈 배럴볼트 지붕과 동제 증기터빈 도머, 골함석 하역 캐노피 출입구와 우측 코일 동배관 응축기 별관이 결합된 2층 증기 보일러 펌프실.",
            "stamps": c1_stamps,
        },
        {
            "id": "sp-bgen-foundry-smithy",
            "name": "주철 대장간·주조소",
            "topology": "cruciform_portico",
            "tier": "small",
            "w": 6,
            "h": 6,
            "door": {"dx": 2, "dy": 5, "w": 1, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "주철 주조소",
                "en": "IRON FOUNDRY",
                "ja": "鋳鉄鍛冶場",
                "zh": "铸铁锻造所",
            },
            "tags": ["steampunk", "industrial", "foundry", "smithy", "portico"],
            "description": "쌍둥이 인장밴드 굴뚝과 산화황동 트러스 지붕, 그을음 가마벽돌 외벽 앞으로 강철 X브레이싱 발광 고측창 박공과 용광로 정문이 돌출된 주철 대장간·주조소.",
            "stamps": c2_stamps,
        },
        {
            "id": "sp-bgen-coal-depot",
            "name": "석탄·증기 연료 창고",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 7,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "석탄 연료창",
                "en": "COAL DEPOT",
                "ja": "石炭燃料庫",
                "zh": "煤炭燃料库",
            },
            "tags": ["steampunk", "industrial", "coal", "depot", "canopy"],
            "description": "석탄 호이스트 크레인 대빗과 골함석 하역 캐노피가 남향 돌출된 2층 연료 본관에 이중 황동 현창을 갖춘 우측 연료 이송 별관이 결합된 석탄·증기 연료 창고.",
            "stamps": c3_stamps,
        },
        {
            "id": "sp-bgen-pressure-gauge-tower",
            "name": "증기압 관측·신호탑",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 6,
            "h": 7,
            "door": {"dx": 3, "dy": 5, "w": 1, "h": 1},
            "signSlot": {"dx": 2, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "증기압 신호탑",
                "en": "GAUGE TOWER",
                "ja": "蒸気圧信号塔",
                "zh": "气压信号塔",
            },
            "tags": ["steampunk", "industrial", "pressure-gauge", "beacon", "tower"],
            "description": "대형 황동 압력계 다이얼과 프레넬 항공 신호등 돔을 얹어 남향 전진 배치된 좌측 관측탑과 우측 배럴볼트 증기 감압실 본관이 결합된 증기압 관측·신호탑.",
            "stamps": c4_stamps,
        },
        {
            "id": "sp-bgen-turbine-generator",
            "name": "대형 터빈 발전소",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 7,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 1, "h": 1},
            "signSlot": {"dx": 4, "dy": 5, "w": 1, "h": 1},
            "labels": {
                "ko": "터빈 발전소",
                "en": "TURBINE HALL",
                "ja": "蒸気発電所",
                "zh": "涡轮发电厂",
            },
            "tags": ["steampunk", "industrial", "turbine", "generator", "powerplant"],
            "description": "쌍둥이 배기 굴뚝과 루프탑 동제 터빈 도머를 얹은 건메탈 배럴볼트 발전 홀 중앙으로 강철 X브레이싱 고측창 박공과 용광로 출입구가 凸자로 돌출된 대형 터빈 발전소.",
            "stamps": c5_stamps,
        },
        {
            "id": "sp-bgen-airship-berth-office",
            "name": "비행선 계류 관제소",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 3, "w": 1, "h": 1},
            "labels": {
                "ko": "비행선 관제소",
                "en": "AIRSHIP DOCK",
                "ja": "飛行船管制所",
                "zh": "飞艇系留署",
            },
            "tags": ["steampunk", "airship", "dock", "control-tower", "berth"],
            "description": "좌측 전진 배치된 3층 프레넬 항공등대·압력계 관제탑과 우측 산화황동 트러스 지붕 계류 터미널, 골함석 캐노피 출입구와 강철 하역 계단이 어우러진 비행선 계류 관제소.",
            "stamps": c6_stamps,
        },
        {
            "id": "sp-bgen-zeppelin-hangar",
            "name": "비행선 정비 격납고",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 8,
            "h": 8,
            "door": {"dx": 4, "dy": 7, "w": 1, "h": 1},
            "signSlot": {"dx": 6, "dy": 4, "w": 1, "h": 1},
            "labels": {
                "ko": "비행선 격납고",
                "en": "AIRSHIP HANGAR",
                "ja": "飛行船格納庫",
                "zh": "飞艇整备机库",
            },
            "tags": ["steampunk", "airship", "zeppelin", "hangar", "industrial"],
            "description": "좌측 보조 엔진 정비 슬라이딩 베이와 우측 황동 현창 공방, 중앙으로 남향 돌출된 강철 트러스 고측창 박공 및 대형 아치형 슬라이딩 격납고 대문을 갖춘 비행선 정비 격납고.",
            "stamps": c7_stamps,
        },
        {
            "id": "sp-bgen-guild-rail-foundry",
            "name": "철도·기관차 조립 공창",
            "topology": "courtyard_u",
            "tier": "medium",
            "w": 8,
            "h": 8,
            "door": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 6, "w": 1, "h": 1},
            "labels": {
                "ko": "기관차 공창",
                "en": "RAIL FOUNDRY",
                "ja": "機関車工廠",
                "zh": "机车装配工场",
            },
            "passableCells": [
                [3, 6], [4, 6],
                [3, 7], [4, 7],
            ],
            "tags": ["steampunk", "industrial", "railway", "locomotive", "foundry"],
            "description": "건메탈 배럴볼트 북측 본관과 좌측 기관차 출고 게이트 날개·우측 크레인 보일러 공방 날개가 골함석 캐노피 및 하역 계단 중정을 ㄷ자로 감싸는 철도·기관차 조립 공창.",
            "stamps": c8_stamps,
        },
    ]


def make_lit_window_overlays(pal: LoadedPalette) -> list[tuple[dict[str, Any], Image.Image]]:
    """Standalone `upper`-layer lit window overlay stamps matching daytime window footprints 1:1.

    Intended to be placed optionally over daytime Steampunk facades for night/furnace scenes
    while keeping default baked buildings strictly daytime reflective glass.
    """
    out: list[tuple[dict[str, Any], Image.Image]] = []
    st = pal.ramps["steel"]
    pv = pal.ramps["pavement"]
    ch = pal.ramps["cha"]
    yl = pal.ramps["yellow"]
    og = pal.ramps["orange"]
    rd = pal.ramps["red"]
    cr = pal.ramps["cream"]
    tl = pal.ramps["teal"]

    # 1. spi2_win_foundry_arch_lit (1x2 = 16x32, role="window", upper-layer lit overlay)
    cv_wf = Canvas(1, 2, pal)
    cv_wf.rect(3, 7, 12, 23, pv[3])
    cv_wf.disc(7.5, 7.5, 4.8, 4.5, st[4])
    cv_wf.disc(7.5, 8.0, 3.6, 3.4, st[1])
    cv_wf.rect(4, 8, 11, 22, st[1])
    for py in range(5, 22):
        for px in range(5, 11):
            if py < 9 and ((px - 7.5) / 3.2) ** 2 + ((py - 8.2) / 3.0) ** 2 > 1.0:
                continue
            # Warm indoor gaslamp / foundry glow gradient (amber core -> warm orange upper edge)
            if py >= 18:
                col = cr[6] if (px + py) % 3 == 0 else yl[5]
            elif py >= 13:
                col = yl[4] if (px + py) % 2 == 0 else og[4]
            elif py >= 9:
                col = og[3] if (px + py) % 2 == 0 else og[4]
            else:
                col = rd[3] if (px + py) % 2 == 0 else ch[4]
            cv_wf.px(px, py, col)
    cv_wf.vline(7, 5, 21, st[1])
    cv_wf.vline(8, 5, 21, st[2])
    cv_wf.hline(5, 10, 11, st[1])
    cv_wf.hline(5, 10, 16, st[1])
    cv_wf.rect(7, 2, 8, 4, ch[5])
    cv_wf.rect(3, 23, 12, 24, st[4])
    cv_wf.hline(3, 12, 25, st[1])
    out.append(({
        "id": "spi2_win_foundry_arch_lit",
        "name": "점등 주철 격자 아치창 오버레이 1x2",
        "label": "점등 주철 아치창 오버레이 (야간·용광로용)",
        "role": "window",
        "w": 1,
        "h": 2,
        "overlayOnly": True,
        "tags": ["window", "lit", "night", "furnace", "overlay", "창문", "점등", "야간"],
    }, cv_wf.to_image()))

    # 2. spi2_win_workshop_bay_lit (2x2 = 32x32, role="window", upper-layer lit overlay)
    cv_wb = Canvas(2, 2, pal)
    for y in range(2, 8):
        inset = max(0, (6 - y) // 2)
        for x in range(3 + inset, 29 - inset):
            rib = (x - 3) % 6 == 0
            cv_wb.px(x, y, ch[5] if rib else (tl[4] if y < 5 else st[3]))
    cv_wb.hline(3, 28, 7, ch[5])
    cv_wb.rect(3, 8, 28, 25, st[2])
    cv_wb.vline(3, 8, 25, st[1])
    cv_wb.vline(28, 8, 25, st[1])
    cv_wb.vline(15, 8, 23, st[4])
    cv_wb.vline(16, 8, 23, st[1])
    for cx_p in (9.5, 22.0):
        cv_wb.disc(cx_p, 15.5, 5.2, 5.2, st[1])
        cv_wb.disc(cx_p, 15.5, 4.3, 4.3, ch[5])
        for bx_o, by_o in ((-4, 0), (4, 0), (0, -4), (0, 4)):
            cv_wb.px(int(round(cx_p)) + bx_o, 15 + by_o, cr[6])
        for py in range(12, 20):
            for px in range(int(cx_p - 4), int(cx_p + 5)):
                if ((px - cx_p) / 3.1) ** 2 + ((py - 15.5) / 3.1) ** 2 <= 1.0:
                    if py <= 14:
                        col = og[4] if px < cx_p else og[3]
                    elif py == 15:
                        col = st[1]
                    elif py == 16:
                        col = cr[6] if abs(px - cx_p) <= 1.5 else yl[5]
                    else:
                        col = yl[5] if (px + py) % 2 == 0 else og[4]
                    cv_wb.px(px, py, col)
        cv_wb.vline(int(round(cx_p)), 13, 18, st[1])
    cv_wb.rect(3, 23, 28, 25, st[3])
    cv_wb.hline(3, 28, 23, ch[4])
    for rx in range(5, 27, 4):
        cv_wb.px(rx, 24, st[5])
    cv_wb.hline(3, 28, 26, st[1])
    out.append(({
        "id": "spi2_win_workshop_bay_lit",
        "name": "점등 이중 황동 현창 공방 베이창 오버레이 2x2",
        "label": "점등 이중 황동 현창 오버레이 (야간·공방용)",
        "role": "window",
        "w": 2,
        "h": 2,
        "overlayOnly": True,
        "tags": ["window", "lit", "night", "porthole", "overlay", "창문", "현창", "점등", "야간"],
    }, cv_wb.to_image()))

    return out


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    overlays_dir = OUT_ROOT / "overlays"
    overlays_dir.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    authored: list[tuple[dict[str, Any], Image.Image]] = []
    authored.extend(make_iron_barrel_roof_parts(pal))
    authored.extend(make_hangar_roof_parts(pal))
    authored.extend(make_industrial_gable_parts(pal))
    authored.extend(make_wall_and_band_parts(pal))
    authored.extend(make_portals_canopies_windows_stairs(pal))
    authored.extend(make_towers_chimneys_and_props(pal))

    print(f"[INFO] Authored {len(authored)} modular parts")

    parts_manifest: list[dict[str, Any]] = []
    for pdef, im in authored:
        pid = str(pdef["id"])
        fname = f"{pid}.png"
        im.save(PARTS_DIR / fname, format="PNG", optimize=True)
        parts_manifest.append({**pdef, "file": fname})

    overlays_manifest: list[dict[str, Any]] = []
    for odef, oim in make_lit_window_overlays(pal):
        oid = str(odef["id"])
        fname = f"{oid}.png"
        arr = np.asarray(oim.convert("RGBA"))
        # Strict palette, binary alpha, and non-pure-black verification
        alphas = arr[:, :, 3]
        assert bool(((alphas == 0) | (alphas == 255)).all()), f"{oid}: non-binary alpha"
        opaque = arr[alphas == 255][:, :3]
        for rgb in {tuple(int(v) for v in px) for px in opaque}:
            assert rgb != (0, 0, 0), f"{oid}: pure black pixel"
            assert rgb in pal.allowed_rgb, f"{oid}: off-palette color {rgb}"
        oim.save(overlays_dir / fname, format="PNG", optimize=True)
        overlays_manifest.append({**odef, "file": fname})
    (overlays_dir / "overlays.json").write_text(
        json.dumps({"kitId": "steampunk-city-bgen-v2-industrial", "overlays": overlays_manifest}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[INFO] Authored {len(overlays_manifest)} standalone lit-window upper overlays")

    kit_doc = {
        "kitId": "steampunk-city-bgen-v2-industrial",
        "title": "스팀펑크 시티(steampunk_city) 조립형 중소형(S·M) 보일러·비행선 공창 8종 시공 키트 v2",
        "summary": "리벳 건메탈 배럴지붕·산화황동 격납고 트러스·가마벽돌 주조소·항공등대 압력계탑 조립 부품 및 S·M 산업·비행선 지구 건물 8종",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": PALETTE_REL,
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["steampunk", "industrial", "boiler", "airship-dock", "foundry", "modular", "3/4", "building-gen"],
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
        f"[OK] steampunk-city-bgen-v2-industrial: {len(part_images)} parts, {len(compounds)} compounds, "
        f"dedup saved {stats['dedupSavingsPct']}%"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
