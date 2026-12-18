#!/usr/bin/env python3
"""
Worker V40 — occult_zombie 3/4 Indoor Walls + Abandoned Hospital & Shaman Sanctum Interiors (15 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/occult-zombie.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - tiledata/occult-zombie/ogv2-w12/pieces/oz-in-wall-hospital.png
  - tiledata/occult-zombie/ogv2-w12/pieces/oz-in-wall-shrine.png
  - tiledata/occult-zombie/ogv2-w12/pieces/oz-in-gurney-iv-stand.png
  - tiledata/occult-zombie/ogv2-w12/pieces/oz-in-shaman-main-altar.png

Sprites authored (16px grid, ZERO text/letters/Hanja/Hangul/numbers, emerald-green medical cross):
  1.  oz-f18-in-wall-school              (3x2 = 48x32 px, structure)      — 봉쇄 고교 녹색 하단·회벽 내벽
  2.  oz-f18-in-wall-subway              (3x2 = 48x32 px, structure)      — 지하철 대합실 회백 타일·노선띠 내벽
  3.  oz-f18-in-wall-mart                (3x2 = 48x32 px, structure)      — 할인마트·약국 청결 패널 내벽
  4.  oz-f18-in-wall-police              (3x2 = 48x32 px, structure)      — 파출소·상황실 청회색 방음 내벽
  5.  oz-f18-in-icu-curtain-bed          (3x3 = 48x48 px, tall_furniture) — 중환자실 커튼 격리 병상
  6.  oz-f18-in-xray-lightboard          (3x2 = 48x32 px, wall_mounted)   — 폐병동 흉부 엑스레이 판독기 (hang=True)
  7.  oz-f18-in-vaccine-centrifuge-bench (3x2 = 48x32 px, low_furniture)  — 백신·혈청 원심분리 실험대
  8.  oz-f18-in-biohazard-autoclave      (2x2 = 32x32 px, low_furniture)  — 감염 폐기물 고압 멸균기
  9.  oz-f18-in-surgical-tray-cart       (2x2 = 32x32 px, low_furniture)  — 방치된 수술 도구 트롤리
  10. oz-f18-in-spirit-bell-sword-rack   (2x3 = 32x48 px, tall_furniture) — 무구 삼지창·신칼·방울 거치대
  11. oz-f18-in-gut-ritual-straw-mat     (4x3 = 64x48 px, ground_deco)    — 신당 화문석 굿판 돗자리 (place="ground")
  12. oz-f18-in-brass-candle-stand-pair  (2x2 = 32x32 px, low_furniture)  — 신당 쌍학 유기 촛대 쌍
  13. oz-f18-in-memorial-incense-table   (3x2 = 48x32 px, low_furniture)  — 위패·향로 제사상
  14. oz-f18-in-folding-curse-screen     (4x2 = 64x32 px, tall_furniture) — 십장생·부적 6폭 병풍
  15. oz-f18-in-divination-coin-cushion  (2x2 = 32x32 px, low_furniture)  — 점사 동전 소반과 비단 방석
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette as load_allowed_rgb, verify_sprite  # noqa: E402

RGBA = Tuple[int, int, int, int]
Palette = Dict[str, List[RGBA]]

DEFAULT_PALETTE = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = REPO_ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v40.json"


# =============================================================================
# Locked Palette Loader & Crisp 1x Binary-Alpha Pixel Canvas
# =============================================================================


def load_ramps(path: Path) -> Palette:
    raw = json.loads(path.read_text(encoding="utf-8"))
    pal: Palette = {}
    for ramp_name, hex_list in raw["ramps"].items():
        cols: List[RGBA] = []
        for hx in hex_list:
            h = hx.strip().lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black #000000 forbidden in {ramp_name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        pal[ramp_name] = cols
    return pal


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic spatial hash in 0..255."""
    n = ((x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)) & 0xFFFFFFFF
    n = (((n >> 13) ^ n) * 1274126177) & 0xFFFFFFFF
    return ((n >> 16) ^ n) & 0xFF


def pnoise(x: int, y: int, period_x: int, seed: int = 0) -> int:
    """Horizontally periodic deterministic hash in 0..255 for seamless wall tiling."""
    return hnoise(x % period_x, y, seed)


class PixelCanvas:
    """Integer-grid RGBA canvas guaranteeing strict binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Dimensions {width}x{height} must be multiples of 16")
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def put_wrap_x(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            self.px[x % self.w, y] = col

    def put_under(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        lo_x, hi_x = (x0, x1) if x0 <= x1 else (x1, x0)
        lo_y, hi_y = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, lo_y), min(self.h, hi_y + 1)):
            for x in range(max(0, lo_x), min(self.w, hi_x + 1)):
                self.px[x, y] = col

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
            for x in range(max(0, lo), min(self.w, hi + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if 0 <= x < self.w:
            lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
            for y in range(max(0, lo), min(self.h, hi + 1)):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        y0 = max(0, int(math.floor(cy - ry)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry)))
        x0 = max(0, int(math.floor(cx - rx)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.001, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.001, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.px[x, y] = col


def draw_ground_shadow(
    c: PixelCanvas, x0: int, y0: int, x1: int, y1: int, pal: Palette
) -> None:
    """Crisp binary-alpha 2-tone rounded ground contact shadow matching occult-zombie w12 anchors."""
    outer = pal["pavement"][1]
    inner = pal["ink"][0]
    for y in range(y0, y1 + 1):
        inset = 2 if y in (y0, y1) else (1 if y in (y0 + 1, y1 - 1) and (y1 - y0 >= 4) else 0)
        for x in range(x0 + inset, x1 - inset + 1):
            is_rim = y in (y0, y1) or x in (x0 + inset, x1 - inset)
            c.put_under(x, y, outer if is_rim else inner)


def draw_talisman_strip(
    c: PixelCanvas, x0: int, y0: int, w: int, h: int, pal: Palette
) -> None:
    """Pictorial Korean yellow talisman strip (부적) with geometric cinnabar diamonds (ZERO text/Hanja)."""
    cha = pal["cha"]
    yel = pal["yellow"]
    red = pal["red"]
    maple = pal["maple"]
    for dy in range(h):
        for dx in range(w):
            px, py = x0 + dx, y0 + dy
            if dx == w - 1 or dy == h - 1:
                col = yel[3]
            elif dx == 0 and dy == 0:
                col = yel[5]
            else:
                col = cha[7] if (dx + dy) % 2 == 0 else yel[4]
            c.put(px, py, col)
    # Corner cinnabar paste dots
    c.put(x0, y0, red[3])
    if w >= 3:
        c.put(x0 + w - 1, y0, red[2])
    # Purely symmetrical vertical spine + 1px side pips (geometric diamond chain, NO characters)
    mid_x = x0 + w // 2
    for dy in range(1, h - 1):
        c.put(mid_x, y0 + dy, red[2] if dy % 2 == 1 else maple[3])
        if w >= 4 and dy % 2 == 1 and 1 <= dy <= h - 2:
            c.put(mid_x - 1, y0 + dy, red[3])
            c.put(mid_x + 1, y0 + dy, red[3])


# =============================================================================
# 1. oz-f18-in-wall-school (48x32, structure, 100% opaque, 48px seamless)
#    봉쇄 고교 녹색 하단·회벽 내벽 — Korean high school hallway/classroom wall:
#    cream upper plaster with PA speaker & analog clock silhouette (ZERO text),
#    darkwood chair rail, muted sage-green oil-painted dado, scuffed baseboard.
# =============================================================================


def build_wall_school(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    dwood = pal["darkwood"]
    wood = pal["wood"]
    fwood = pal["floorwood"]
    cream = pal["cream"]
    kinari = pal["kinari"]
    white = pal["white"]
    steel = pal["steel"]
    midori = pal["midori"]
    moss = pal["moss"]
    straw = pal["straw"]
    pav = pal["pavement"]
    asp = pal["asphalt"]
    red = pal["red"]

    # 1) Classroom Ceiling Cornice & Exposed Steel Wiring Conduit (y=0..4, 16px periodic -> 48px seamless)
    for x in range(48):
        bx = x % 16
        pn = pnoise(x, 2, 48, 401)
        c.put(x, 0, dwood[0])
        c.put(x, 1, kinari[4] if pn < 175 else cream[5])  # painted concrete ceiling beam
        c.put(x, 2, cream[3] if bx not in (0, 15) else steel[4])
        # Thin classroom PA/bell wiring conduit with saddle clips at bx in (0, 15)
        if bx in (0, 15):
            c.put(x, 3, steel[5] if bx == 0 else steel[2])
        else:
            c.put(x, 3, steel[4] if pn < 160 else steel[3])
        c.put(x, 4, cream[2])

    # 2) Cream / Off-White Upper Plaster Wall (y=5..16, seamless across x=47->0)
    for y in range(5, 17):
        for x in range(48):
            pn = pnoise(x, y, 48, 402)
            pn2 = pnoise(x + 5, y * 2, 48, 403)
            if y == 5:
                col = cream[4] if pn < 180 else kinari[3]  # subtle ceiling shadow wash
            elif y == 16:
                col = kinari[3] if pn < 170 else cream[3]  # crease above chair rail
            elif x % 24 == 0 and y in (7, 8, 12, 13):
                # Very faint plaster expansion joint hairline (wraps cleanly since 48 % 24 == 0)
                col = kinari[3]
            else:
                if pn < 105:
                    col = cream[5]
                elif pn < 195:
                    col = kinari[5] if pn2 < 140 else cream[6]
                elif pn < 238:
                    col = kinari[4]
                else:
                    col = cream[4]  # aged plaster fleck
            c.put(x, y, col)

    # Subtle weathered plaster water stain & hairline crack in center gap (x=21..24, y=5..11, away from seam)
    c.put(22, 5, cream[2])
    c.put(22, 6, kinari[2])
    c.put(23, 6, cream[3])
    c.put(23, 7, kinari[2])
    c.put(23, 8, cream[3])
    c.put(24, 9, cream[4])

    # Fixture A: Classroom Wall-Mounted Wooden PA Speaker Box (x=7..13, y=7..12)
    c.hline(8, 14, 13, cream[2])  # wall drop shadow
    c.vline(14, 8, 13, cream[2])
    c.stroke_rect(7, 7, 13, 12, dwood[1])
    c.hline(7, 13, 7, wood[4])    # 3/4 top wooden rim highlight
    c.vline(7, 7, 12, wood[3])
    for sy in range(8, 12):
        for sx in range(8, 13):
            # Woven acoustic cloth speaker mesh
            c.put(sx, sy, straw[2] if (sx + sy) % 2 == 0 else straw[1])
    c.put(10, 10, dwood[1])       # speaker cone center shadow
    # Conduit drop wire from y=4 into top of speaker
    c.vline(10, 4, 6, steel[2])

    # Fixture B: Round Korean Classroom Analog Clock Silhouette (x=32..40, y=6..14, ZERO numbers!)
    cx, cy = 36, 10
    for dy in range(-4, 6):
        for dx in range(-4, 6):
            r2 = dx * dx + dy * dy
            px_x, px_y = cx + dx, cy + dy
            if 17 <= r2 <= 22 and dx >= 0 and dy >= 0:
                c.put(px_x, px_y, cream[2])  # bottom-right cast shadow on plaster
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            r2 = dx * dx + dy * dy
            px_x, px_y = cx + dx, cy + dy
            if 10 <= r2 <= 18:
                # Darkwood / gunmetal circular clock bezel with top-left glint
                c.put(px_x, px_y, steel[4] if (dx < 0 and dy < 0) else dwood[1])
            elif r2 < 10:
                # Clean pale dial face (no numerals!)
                c.put(px_x, px_y, white[6] if (dx <= 0 and dy <= 0) else cream[5])
    # Pictorial clock hands frozen at ~10:20 (purely geometric 1px lines + center pin)
    c.put(cx, cy, ink[0])
    c.put(cx - 1, cy - 1, ink[1])
    c.put(cx - 2, cy - 1, steel[2])
    c.put(cx + 1, cy + 1, ink[1])
    c.put(cx + 2, cy + 1, red[2])  # frozen second hand tip

    # 3) Projecting 3/4 Darkwood Chair Rail (y=17..19, 48px seamless)
    for x in range(48):
        gn = pnoise(x, 18, 48, 404)
        c.put(x, 17, fwood[3] if gn < 150 else wood[5])  # sunlit 3/4 top wood ledge
        is_nail = (x % 16) == 8
        c.put(x, 18, dwood[1] if is_nail else (dwood[3] if gn < 165 else wood[2]))
        c.put(x, 19, dwood[0])

    # 4) Muted Sage-Green Oil-Painted Dado Lower Half (y=20..27, 48px seamless)
    for y in range(20, 28):
        for x in range(48):
            pn = pnoise(x, y, 48, 405)
            bx = x % 16
            if y == 20:
                # Subtle shadow directly beneath projecting darkwood chair rail
                col = midori[2] if pn < 170 else moss[2]
            elif y == 21:
                col = midori[5] if pn < 180 else moss[4]  # soft gloss band on oil paint
            elif bx == 0 and 21 <= y <= 26:
                col = midori[5]  # faint vertical panel joint highlight
            elif bx == 15 and 21 <= y <= 26:
                col = midori[3]  # faint vertical panel joint shadow (wraps cleanly 15->0)
            else:
                # Classic Korean school hallway muted sage-green oil enamel dado
                if y >= 26 and pn > 215:
                    col = midori[2]  # subtle shoe/mop scuff near bottom of dado
                elif pn < 115:
                    col = midori[4]
                elif pn < 205:
                    col = moss[3]
                else:
                    col = midori[5] if y < 25 else midori[3]
            c.put(x, y, col)

    # 5) Scuffed Darkwood & Slate Classroom Baseboard (y=28..31, 48px seamless)
    for x in range(48):
        scuff = pnoise(x, 29, 48, 406)
        c.put(x, 28, wood[3] if scuff < 180 else pav[3])  # top bevel with chalk/shoe dust
        if scuff > 205:
            # Scuffed rubber/shoe marks along hallway baseboard
            c.put(x, 29, pav[2])
            c.put(x, 30, asp[1])
        else:
            c.put(x, 29, dwood[2] if (x % 12) != 0 else dwood[1])
            c.put(x, 30, dwood[1] if scuff < 150 else asp[1])
        c.put(x, 31, ink[0])

    return c


# =============================================================================
# 2. oz-f18-in-wall-subway (48x32, structure, 100% opaque, 48px seamless)
#    지하철 대합실 회백 타일·노선띠 내벽 — Korean metro concourse wall:
#    light-grey ceramic subway tiles, blue/orange transit line stripe band
#    (ZERO text), steel cable conduit, and dark granite plinth.
# =============================================================================


def build_wall_subway(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    conc = pal["concrete"]
    cwhite = pal["coolwhite"]
    white = pal["white"]
    stone = pal["stone"]
    pav = pal["pavement"]
    asp = pal["asphalt"]
    blue = pal["blue"]
    navy = pal["navy"]
    aka = pal["aka"]

    # 1) Metro Ceiling Plenum & Heavy Galvanized Cable Conduit (y=0..5, 16px periodic -> 48px seamless)
    for x in range(48):
        bx = x % 16
        pn = pnoise(x, 2, 48, 411)
        c.put(x, 0, ink[0])
        c.put(x, 1, kuro[2] if (x % 4) != 0 else kuro[3])  # dark ceiling louver plenum
        # Exposed steel EMT cable conduit pipe (y=2..4) with U-bolt saddle clamps at bx in (0, 15)
        if bx in (0, 15):
            c.put(x, 2, white[5] if bx == 0 else steel[4])
            c.put(x, 3, steel[5] if bx == 0 else steel[3])
            c.put(x, 4, steel[2])
        else:
            c.put(x, 2, steel[6] if pn < 150 else ibushi[6])  # sunlit pipe top
            c.put(x, 3, steel[4] if pn < 180 else steel[3])   # cylindrical mid-tone
            c.put(x, 4, steel[1])                             # pipe underside
        c.put(x, 5, conc[1])

    # Helper for seamless 8x4 running-bond light-grey ceramic subway tiles (48 % 8 == 0!)
    def put_subway_tile(px_x: int, px_y: int, row_origin: int, seed_val: int) -> RGBA:
        ry = px_y - row_origin
        course = ry // 4
        ty = ry % 4
        offset = 4 if (course % 2 == 1) else 0
        tx = (px_x + offset) % 8
        tn = pnoise(px_x // 2, px_y, 24, seed_val)
        if ty == 3 or tx == 7:
            # Recessed cement grout joint
            return conc[2] if tn < 210 else conc[1]
        if ty == 0 or tx == 0:
            # Crisp glazed top-left ceramic tile bevel
            return white[5] if tn < 175 else cwhite[5]
        if ty == 2 and tx == 6:
            return cwhite[2]
        return cwhite[4] if tn < 145 else (conc[5] if tn < 220 else cwhite[3])

    # 2) Upper Ceramic Subway Tile Field (y=6..13, 2 full 4px tile courses)
    for y in range(6, 14):
        for x in range(48):
            c.put(x, y, put_subway_tile(x, y, 6, 412))

    # Subtle damp water-seepage stain down a mortar joint at x=31, y=6..12 (away from seams)
    for sy in range(6, 12):
        c.put(31, sy, conc[1] if sy < 9 else conc[2])

    # 3) Korean Metro Blue & Orange Transit Line Stripe Band (y=14..18, ZERO text!)
    for x in range(48):
        bx = x % 24
        c.put(x, 14, steel[6] if bx != 23 else steel[4])  # brushed aluminum top trim
        c.put(x, 15, blue[5] if (x % 8) != 7 else blue[4])  # Line-1/4 cobalt-blue upper stripe
        c.put(x, 16, blue[3] if (x % 8) != 7 else blue[2])  # cobalt-blue lower half
        c.put(x, 17, aka[6] if (x % 8) != 7 else aka[5])    # Line-3 metro-orange accent stripe
        c.put(x, 18, steel[2])                              # recessed shadow lip under band

    # Circular Transfer Station Node Dots on the Line Band at x=12 and x=36 (pure concentric circle, ZERO text!)
    for nx in (12, 36):
        c.fill_rect(nx - 2, 15, nx + 2, 17, navy[1])
        c.fill_rect(nx - 1, 15, nx + 1, 17, white[6])
        c.put(nx, 16, aka[5] if nx == 12 else blue[4])  # pure 1px center dot

    # 4) Lower Ceramic Subway Tile Field + Secondary Signal Conduit (y=19..26)
    for y in range(19, 27):
        for x in range(48):
            c.put(x, y, put_subway_tile(x, y, 19, 413))

    # Horizontal slim stainless emergency signal conduit at y=25..26 with clamps every 12px (48 % 12 == 0)
    for x in range(48):
        cx = x % 12
        if cx == 6:
            # Small cast-metal conduit clamp bracket
            c.put(x, 24, steel[5])
            c.put(x, 25, white[5])
            c.put(x, 26, steel[2])
        else:
            c.put(x, 25, ibushi[6] if cx != 0 else steel[4])
            c.put(x, 26, steel[2])

    # 5) Dark Polished Granite Concourse Plinth (y=27..31, 16px granite slabs -> 48px seamless)
    for x in range(48):
        bx = x % 16
        gn = pnoise(x, 29, 48, 414)
        c.put(x, 27, stone[4] if bx != 15 else stone[2])  # 3/4 granite ledge chamfer
        for y in range(28, 31):
            gn_y = pnoise(x, y, 48, 415)
            if bx == 15:
                col = ink[0]  # vertical granite slab joint
            elif bx == 0 and y == 28:
                col = stone[3]
            else:
                # Speckled dark Korean granite grain
                col = pav[2] if gn_y > 210 else (asp[2] if gn_y > 110 else asp[1])
            c.put(x, y, col)
        c.put(x, 31, ink[0])

    return c


# =============================================================================
# 3. oz-f18-in-wall-mart (48x32, structure, 100% opaque, 48px seamless)
#    할인마트·약국 청결 패널 내벽 — Korean mart/pharmacy interior wall:
#    off-white commercial slatwall/panel upper, emerald-green & yellow accent
#    trim stripe (ZERO text, ZERO red), and brushed steel kickplate.
# =============================================================================


def build_wall_mart(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    kinari = pal["kinari"]
    green = pal["green"]
    teal = pal["teal"]
    fol = pal["foliage"]
    cha = pal["cha"]
    yel = pal["yellow"]
    asp = pal["asphalt"]

    # 1) Commercial Suspended Ceiling Soffit & Recessed Fluorescent Valance (y=0..4, 16px periodic)
    for x in range(48):
        bx = x % 16
        c.put(x, 0, steel[1])
        c.put(x, 1, cwhite[4] if bx != 15 else steel[3])
        # Recessed ceiling valance light strip (flickering slightly dimmer in middle bay x=17..30)
        is_dim = 17 <= x <= 30 and (x % 3 == 0)
        if bx in (0, 15):
            c.put(x, 2, steel[4])
            c.put(x, 3, steel[3])
        else:
            c.put(x, 2, cwhite[4] if is_dim else white[6])
            c.put(x, 3, cwhite[3] if is_dim else cwhite[5])
        c.put(x, 4, steel[4])

    # 2) Emerald-Green & Warm-Yellow Mart/Pharmacy Fascia Trim Stripe (y=5..9, ZERO text!)
    for x in range(48):
        bx = x % 16
        is_seam = bx == 15
        c.put(x, 5, fol[6] if not is_seam else green[3])      # sunlit emerald top edge
        c.put(x, 6, green[4] if (x % 4) != 3 else teal[4])    # vibrant emerald-green band
        c.put(x, 7, green[2] if not is_seam else green[1])    # emerald lower bevel
        c.put(x, 8, cha[7] if not is_seam else cha[5])        # crisp warm-yellow retail accent stripe
        c.put(x, 9, yel[2] if not is_seam else steel[2])      # trim shadow line

    # 3) Off-White Commercial Slatwall / Modular Hygienic Panels (y=10..26, 3 seamless 16px bays)
    slat_rows = (13, 16, 19, 22, 25)
    for y in range(10, 27):
        for x in range(48):
            bx = x % 16
            pn = pnoise(x, y, 48, 421)
            if bx == 15:
                # Modular vertical aluminum T-channel divider (wraps cleanly 47->0)
                col = cwhite[1] if y in slat_rows else cwhite[2]
            elif bx == 0:
                col = white[6]  # sunlit left edge of modular panel
            elif y in slat_rows:
                # Aluminum commercial slatwall horizontal groove
                col = cwhite[2] if pn < 190 else steel[3]
            elif (y - 1) in slat_rows:
                # Crisp sunlit highlight lip beneath each slat groove
                col = white[6]
            else:
                col = white[5] if pn < 150 else (cream[6] if pn < 220 else kinari[5])
            c.put(x, y, col)

    # Small Chrome Retail Display Peg Hooks Mounted in Slatwall Grooves (pictorial, away from seams)
    for hx, hy in ((5, 13), (11, 16), (21, 13), (27, 19), (37, 16), (42, 22)):
        c.put(hx, hy, steel[2])        # slot anchor
        c.put(hx, hy + 1, white[6])    # gleaming chrome peg arm
        c.put(hx + 1, hy + 1, steel[4])
        c.put(hx + 1, hy + 2, cwhite[3])  # tiny downward shadow

    # Small Emerald-Green Apothecary Leaf/Cross Emblem Tile in Center Bay (x=22..26, y=14..18, ZERO red!)
    c.fill_rect(22, 14, 26, 18, cwhite[4])
    c.fill_rect(22, 14, 25, 17, white[6])
    c.hline(23, 25, 16, green[4])
    c.vline(24, 15, 17, green[4])
    c.put(24, 15, fol[6])

    # 4) Brushed Stainless Cart Bumper & Heavy Steel Kickplate (y=27..31, 48px seamless)
    for x in range(48):
        bx = x % 16
        gn = pnoise(x, 29, 48, 422)
        c.put(x, 27, white[6] if bx != 15 else steel[4])      # 3/4 top edge of steel bumper
        c.put(x, 28, asp[2] if bx != 15 else asp[0])          # dark rubber shopping-cart bumper strip
        # Brushed stainless steel kickplate (y=29..30) with screw studs at bx in (2, 13)
        if bx in (2, 13) and True:
            c.put(x, 29, white[5])
            c.put(x, 30, steel[3])
        else:
            c.put(x, 29, ibushi[6] if gn < 165 else steel[5])
            c.put(x, 30, steel[3] if gn < 175 else steel[2])
        c.put(x, 31, ink[0])

    return c


# =============================================================================
# 4. oz-f18-in-wall-police (48x32, structure, 100% opaque, 48px seamless)
#    파출소·상황실 청회색 방음 내벽 — Police substation / situation room wall:
#    cool steel-grey acoustic upper panels, navy-blue dado band with brass
#    trim, and dark slate baseboard (ZERO text).
# =============================================================================


def build_wall_police(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    conc = pal["concrete"]
    tile = pal["tile"]
    navy = pal["navy"]
    blue = pal["blue"]
    cha = pal["cha"]
    ora = pal["orange"]
    pav = pal["pavement"]
    asp = pal["asphalt"]
    glass = pal["glass"]

    # 1) Situation-Room Armored Header & Comms Trunking (y=0..4, 16px periodic -> 48px seamless)
    for x in range(48):
        bx = x % 16
        c.put(x, 0, ink[0])
        c.put(x, 1, steel[4] if bx != 15 else steel[2])
        # Dark gunmetal VHF/comms cable raceway with status LED node in center of each 16px bay
        if bx == 8:
            c.put(x, 2, glass[6])  # tiny cold-cyan comms link indicator dot
            c.put(x, 3, tile[3])
        elif bx in (0, 15):
            c.put(x, 2, steel[4] if bx == 0 else steel[2])
            c.put(x, 3, steel[3] if bx == 0 else kuro[2])
        else:
            c.put(x, 2, kuro[3])
            c.put(x, 3, kuro[1])
        c.put(x, 4, ink[1])

    # 2) Cool Steel-Grey Perforated Acoustic Upper Panels (y=5..17, 3 modular 16px bays)
    for y in range(5, 18):
        for x in range(48):
            bx = x % 16
            pn = pnoise(x, y, 48, 431)
            if bx == 15:
                col = steel[2]  # recessed vertical acoustic panel joint (wraps cleanly 47->0)
            elif bx == 0:
                col = tile[5] if y < 17 else steel[4]  # soft sunlit left bevel of acoustic tile
            elif y == 5:
                col = tile[6] if bx < 14 else ibushi[5]  # sunlit top chamfer
            elif y == 17:
                col = steel[2]  # bottom shadow chamfer
            elif bx in (1, 14) or y in (6, 16):
                # Smooth cool blue-grey fabric/metal acoustic border frame
                col = tile[5] if (bx == 1 or y == 6) else tile[3]
            else:
                # Perforated sound-absorbing inner core (bx=2..13, y=7..15)
                if (bx % 2 == 1) and (y % 2 == 0):
                    col = tile[2] if pn < 190 else steel[2]  # neat acoustic micro-pinhole
                else:
                    col = tile[5] if pn < 135 else (conc[4] if pn < 215 else ibushi[5])
            c.put(x, y, col)

    # Subtle Pictorial Brass Police Shield Emblem Centered in Middle Bay (x=22..25, y=9..13, ZERO text!)
    c.fill_rect(22, 9, 25, 12, cha[6])
    c.put(22, 9, cha[7])
    c.put(25, 12, cha[4])
    c.hline(23, 24, 13, cha[5])  # tapered shield point
    c.put(23, 10, navy[2])
    c.put(24, 11, cha[7])

    # 3) Projecting Burnished Brass Chair-Rail Trim (y=18..19, 48px seamless)
    for x in range(48):
        bx = x % 16
        c.put(x, 18, cha[7] if bx not in (15,) else cha[5])  # gleaming 3/4 brass top lip
        c.put(x, 19, cha[4] if (x % 8) != 4 else ora[4])     # burnished lower brass face

    # 4) Deep Navy-Blue Wainscot Dado Band with Brass Inner Fillet (y=20..27, 16px coffers)
    for y in range(20, 28):
        for x in range(48):
            bx = x % 16
            gn = pnoise(x, y, 48, 432)
            if bx == 15:
                col = navy[0]
            elif bx == 0:
                col = navy[3] if y < 27 else navy[2]
            elif y == 20:
                col = navy[0]  # crisp cast shadow under brass rail
            elif y == 27:
                col = navy[1]
            elif (bx in (2, 13) and 22 <= y <= 25) or (y in (22, 25) and 2 <= bx <= 13):
                # Thin inset brass coffer bead
                col = cha[6] if (bx == 2 or y == 22) else cha[3]
            else:
                col = navy[2] if gn < 160 else (blue[1] if gn < 220 else navy[1])
            c.put(x, y, col)

    # 5) Dark Slate Armory/Substation Baseboard (y=28..31, 48px seamless)
    for x in range(48):
        bx = x % 16
        c.put(x, 28, pav[3] if bx != 15 else pav[1])  # slate top bevel
        c.put(x, 29, asp[2] if (x % 8) != 0 else asp[3])
        c.put(x, 30, asp[1] if bx != 15 else asp[0])
        c.put(x, 31, ink[0])

    return c


# =============================================================================
# 5. oz-f18-in-icu-curtain-bed (48x48, tall_furniture)
#    중환자실 커튼 격리 병상 — Abandoned hospital ICU bed half-enclosed by a
#    hanging mint-grey privacy curtain rail, rumpled sheets, dark monitor, IV pole.
# =============================================================================


def build_icu_curtain_bed(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    moss = pal["moss"]
    midori = pal["midori"]
    teal = pal["teal"]
    glass = pal["glass"]
    tile = pal["tile"]
    brick = pal["brick"]
    maple = pal["maple"]
    fol = pal["foliage"]
    aka = pal["aka"]

    # 1) Ground Contact Shadows (bed + IV pole + curtain post)
    draw_ground_shadow(c, 5, 39, 36, 46, pal)
    draw_ground_shadow(c, 37, 40, 46, 45, pal)

    # 2) Rear & Left Half-Enclosing Mint-Grey Hospital Privacy Curtain (x=3..27, y=5..34)
    # Suspended from overhead U-shaped ceiling/stanchion rail!
    # Vertical chrome rear-left stanchion post (x=3..4, y=5..39)
    c.vline(3, 5, 39, steel[1])
    c.vline(4, 5, 39, steel[5])
    c.fill_rect(2, 39, 5, 40, steel[3])

    # Back curtain panel (x=5..26, y=6..31) — pleated mint-grey hospital curtain with top mesh strip
    c.hline(5, 26, 5, ink[1])
    for y in range(6, 31):
        for x in range(5, 27):
            fold = (x - 5) % 4
            if y <= 9:
                # Breathable hospital curtain upper mesh lattice
                if (x + y) % 2 == 0:
                    col = cwhite[4] if fold in (0, 1) else moss[3]
                else:
                    col = kuro[2]
            elif y == 10:
                col = moss[5]  # stitched seam below mesh
            elif y == 30:
                col = moss[1]  # weighted hem shadow
            else:
                # Soft vertical fabric pleats in cool mint-grey
                if fold == 0:
                    col = midori[7] if y < 24 else moss[5]
                elif fold == 1:
                    col = moss[4]
                elif fold == 2:
                    col = moss[3]
                else:
                    col = moss[2]
            c.put(x, y, col)
    c.vline(27, 6, 30, moss[1])

    # Left-side returning curtain wing in 3/4 depth (x=4..9, y=8..35, gathered partway back with tie)
    for y in range(8, 36):
        w_right = 9 if y < 21 else (7 if y < 25 else 8)
        for x in range(4, w_right + 1):
            if x == 4:
                col = moss[1]
            elif y == 22:
                col = white[5]  # cloth tieback strap
            elif x in (5, 6):
                col = midori[7] if y < 28 else moss[5]
            else:
                col = moss[3] if x < w_right else moss[1]
            c.put(x, y, col)

    # Overhead 3/4 U-Shaped Brushed Aluminum Curtain Track Rail (x=3..38, y=2..11)
    # Back rail bar (x=4..35, y=3..4) + chrome curtain gliders
    c.hline(4, 35, 2, steel[2])
    c.hline(4, 35, 3, white[6])
    c.hline(4, 35, 4, steel[3])
    for rx in range(6, 26, 4):
        c.put(rx, 5, steel[6])  # chrome curtain ring hooks
    # Ceiling suspension rods at x=12 and x=32
    c.vline(12, 0, 2, steel[4])
    c.vline(13, 0, 2, steel[2])
    c.vline(32, 0, 2, steel[4])
    c.vline(33, 0, 2, steel[2])
    # Curved 3/4 right-side track extension coming forward (x=34..38, y=4..11) — half-open!
    c.line(35, 4, 38, 9, white[6])
    c.line(34, 4, 37, 9, steel[3])
    c.hline(24, 37, 10, white[6])   # front-right track return rail overhead!
    c.hline(24, 37, 11, steel[2])
    # Partial gathered curtain bunched on the right side of the rail (x=34..38, y=11..28)
    for y in range(11, 28):
        for x in range(34, 39):
            if x in (34, 38):
                col = moss[1]
            elif x == 35:
                col = midori[7]
            elif x == 36:
                col = moss[4] if y != 19 else white[5]
            else:
                col = moss[2]
            c.put(x, y, col)

    # 3) Dark Bedside ICU Patient Monitor on Articulated Stand (x=27..35, y=12..23)
    c.vline(31, 19, 25, steel[3])  # monitor post behind bed head
    c.stroke_rect(27, 12, 35, 19, ink[0])
    c.hline(27, 35, 12, steel[5])  # 3/4 top bezel edge
    c.fill_rect(28, 13, 34, 18, kuro[0])
    # Eerie flatline / weak cyan pulse spike on dark ICU screen (ZERO text/numbers!)
    c.hline(28, 34, 16, glass[2])
    c.put(29, 16, teal[4])
    c.put(30, 15, glass[6])
    c.put(31, 14, white[6])
    c.put(31, 17, teal[3])
    c.hline(32, 34, 16, teal[4])
    c.put(34, 18, fol[5])          # tiny standby LED

    # 4) Abandoned ICU Bed in Crisp 3/4 Perspective (x=6..35, y=18..44)
    # Rear molded ICU headboard (x=8..23, y=17..24)
    c.stroke_rect(8, 17, 23, 24, steel[1])
    c.hline(9, 22, 17, white[6])
    c.fill_rect(9, 18, 22, 23, cwhite[4])
    c.stroke_rect(11, 19, 20, 22, tile[4])  # recessed blue-grey ICU bumper panel
    c.fill_rect(12, 20, 19, 21, tile[5])

    # 3/4 Mattress & Rumpled Stained Hospital Sheets (x=8..33, y=21..37)
    c.stroke_rect(8, 21, 33, 37, steel[1])
    for y in range(22, 37):
        for x in range(9, 33):
            n = hnoise(x, y, 451)
            # Crooked pillow near head (x=10..19, y=22..26)
            if 10 <= x <= 19 and 22 <= y <= 26 and not (x == 19 and y == 22):
                if x == 10 or y == 22:
                    col = white[6]
                elif x == 19 or y == 26:
                    col = cwhite[2]
                else:
                    col = white[5] if n < 170 else cream[5]
            # Thrown surgical sage-teal blanket diagonally rumpled across lower half
            elif (x + y >= 43) and (x + y <= 58) and y >= 25:
                fold_diag = (x - y) % 4
                if fold_diag == 0:
                    col = moss[5]
                elif fold_diag in (1, 2):
                    col = moss[3] if y < 34 else moss[2]
                else:
                    col = midori[3]
            else:
                # Rumpled white hospital sheet with diagonal crease lines
                crease = (x * 2 + y) % 7 == 0
                col = cwhite[2] if crease else (white[5] if n < 155 else cwhite[4])
            c.put(x, y, col)

    # Overhanging tangled sheet corner draping over front-left rail (x=13..19, y=35..40)
    for dy in range(5):
        w_drape = 6 - dy
        for dx in range(w_drape):
            c.put(13 + dx, 36 + dy, white[5] if dx < 2 else cwhite[3])
        c.put(13 + w_drape, 36 + dy, steel[2])

    # Subtle dried crimson-rust bio-stain on exposed middle sheet (x=21..24, y=26..28)
    c.put(22, 26, brick[3])
    c.put(23, 26, brick[2])
    c.put(21, 27, brick[4])
    c.put(22, 27, maple[2])
    c.put(23, 27, brick[3])
    c.put(22, 28, brick[4])

    # Molded ICU Footboard at front-right/bottom (x=10..34, y=35..40)
    c.hline(9, 34, 34, white[6])    # front safety rail top bar
    c.hline(9, 34, 35, steel[4])
    # Vertical rail bars along front-left
    for rx in (10, 14, 22, 26, 30):
        if not (13 <= rx <= 18):    # sheet drapes over gap!
            c.vline(rx, 35, 38, steel[4])
    # Steel bed chassis skirt & tubular legs with locking hospital casters (y=38..44)
    c.fill_rect(8, 38, 34, 39, steel[2])
    c.hline(8, 34, 38, steel[5])
    for lx in (9, 32):
        c.vline(lx, 39, 43, steel[2])
        c.vline(lx + 1, 39, 43, steel[5])
        # Caster wheel + brake tab
        c.fill_rect(lx, 43, lx + 2, 44, kuro[1])
        c.put(lx + 1, 43, steel[5])
        c.put(lx, 42, aka[5])       # tiny orange caster brake pedal
    # Under-bed steel stretcher bar
    c.hline(11, 31, 41, steel[3])

    # 5) Tall Wheeled Stainless IV Pole at Right (x=38..45, y=4..44)
    # Spider 5-caster base (x=38..45, y=41..44)
    c.hline(38, 45, 42, steel[4])
    c.hline(39, 44, 43, steel[2])
    for wx in (38, 41, 45):
        c.put(wx, 43, kuro[1])
        c.put(wx, 44, ink[0])
    # Vertical chrome mast (x=41..42, y=5..42)
    c.vline(41, 5, 42, white[6])
    c.vline(42, 5, 42, steel[3])
    # Twin curved ram's-horn top hooks (x=38..45, y=4..6)
    c.hline(38, 45, 4, white[6])
    c.put(38, 5, steel[4])
    c.put(45, 5, steel[4])
    # Left hook: Clear/Teal Saline IV Bag (x=38..40, y=7..13)
    c.stroke_rect(38, 7, 40, 13, glass[2])
    c.put(39, 8, white[6])
    c.fill_rect(39, 9, 39, 12, teal[5])
    # Right hook: Dark Clotted Plasma Bag (x=43..45, y=7..12)
    c.stroke_rect(43, 7, 45, 12, maple[1])
    c.put(44, 8, maple[4])
    c.fill_rect(44, 9, 44, 11, maple[2])
    # Dangling IV tubing curving toward bed (x=36..40, y=14..24)
    c.line(39, 14, 37, 21, glass[5])
    c.line(37, 21, 33, 25, glass[4])

    return c


# =============================================================================
# 6. oz-f18-in-xray-lightboard (48x32, wall_mounted, hang=True)
#    폐병동 흉부 엑스레이 판독기 — Wall-mounted illuminated medical X-ray
#    lightbox displaying eerie ribcage & skull radiographs with flickering
#    cold-cyan tubes (ZERO text).
# =============================================================================


def build_xray_lightboard(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    glass = pal["glass"]
    teal = pal["teal"]
    navy = pal["navy"]
    fol = pal["foliage"]
    aka = pal["aka"]

    # Wall-mounted drop shadow along right & bottom of housing (NO floor shadow since hang=True!)
    c.hline(4, 46, 28, ink[1])
    c.hline(5, 46, 29, steel[1])
    c.vline(45, 5, 28, ink[1])
    c.vline(46, 6, 28, steel[1])

    # 1) 3/4 Brushed Stainless Medical Lightbox Housing (x=2..44, y=3..27)
    # 3/4 top housing depth plane (y=3..5)
    c.hline(3, 43, 3, ink[0])
    c.hline(3, 43, 4, white[5])
    c.hline(3, 43, 5, steel[5])
    c.put(2, 4, ink[0])
    c.put(44, 4, ink[0])
    # Outer front frame (x=2..44, y=5..27)
    c.stroke_rect(2, 5, 44, 27, ink[0])
    c.vline(3, 6, 26, steel[5])
    c.vline(43, 6, 26, steel[2])
    # Projecting lower stainless film-tray ledge & rocker switch (y=25..27)
    c.hline(3, 43, 25, white[5])
    c.hline(3, 43, 26, steel[4])
    # Power rocker switch & indicator at bottom-right (x=40..42, y=25..26)
    c.put(40, 26, aka[5])
    c.put(41, 26, fol[5])
    c.put(42, 26, kuro[0])
    # Snapped/dangling black power cord on bottom-right (x=42..44, y=28..30)
    c.put(42, 28, ink[0])
    c.put(42, 29, ink[0])
    c.put(43, 30, ink[0])
    c.put(44, 30, steel[3])

    # 2) Illuminated Cold-Cyan Diffuser Backplane (x=4..42, y=6..24)
    # Left & center tubes glow brightly; right tube (x>=32) is flickering/dimmed!
    for y in range(6, 25):
        for x in range(4, 43):
            flicker_dim = x >= 32
            if y in (6, 24):
                # Exposed cold-cyan fluorescent tube glow along top & bottom diffuser edges
                col = glass[4] if flicker_dim else (white[6] if (x % 3 != 0) else glass[6])
            elif y in (7, 23):
                col = glass[3] if flicker_dim else glass[6]
            else:
                col = glass[2] if flicker_dim else (glass[5] if (x + y) % 2 == 0 else cwhite[5])
            c.put(x, y, col)

    # 3) Radiograph Film 1 (Left, x=5..18, y=7..23): Eerie Human Chest Ribcage & Spine X-Ray (ZERO text!)
    c.fill_rect(5, 7, 18, 23, glass[0])
    c.stroke_rect(5, 7, 18, 23, navy[0])
    # Soft thoracic cavity silhouette inside film
    c.fill_ellipse(9.5, 15.0, 3.2, 5.5, glass[1])
    c.fill_ellipse(13.5, 15.0, 3.2, 5.5, glass[1])
    # Eerie mutated bio-contagion shadow mass in right lung lobe
    c.fill_rect(8, 14, 10, 17, teal[2])
    c.put(9, 15, fol[5])  # eerie glowing pathogen node inside lung!
    # Central thoracic spine & sternum (x=11..12, y=8..22)
    for sy in range(8, 23):
        c.put(11, sy, white[6] if sy % 2 == 0 else glass[5])
        c.put(12, sy, glass[6] if sy % 2 == 0 else glass[4])
    # Clavicles (collarbones, y=9)
    c.hline(7, 10, 9, white[5])
    c.hline(13, 16, 9, white[5])
    # 5 pairs of curved anatomical ribs (y=11, 13, 15, 17, 19)
    for idx, ry in enumerate((11, 13, 15, 17, 19)):
        span = 4 if idx in (1, 2, 3) else 3
        for dx in range(1, span + 1):
            drop = 1 if dx == span else 0
            col_rib = glass[6] if dx < span else glass[4]
            c.put(11 - dx, ry + drop, col_rib)
            c.put(12 + dx, ry + drop, col_rib)

    # 4) Radiograph Film 2 (Center, x=20..31, y=7..23): Cranial Skull & Cervical Spine X-Ray (ZERO text!)
    c.fill_rect(20, 7, 31, 23, glass[0])
    c.stroke_rect(20, 7, 31, 23, navy[0])
    # Glowing cranium dome (x=22..29, y=9..15)
    c.fill_ellipse(25.5, 12.2, 3.6, 3.3, glass[5])
    c.fill_ellipse(25.5, 12.0, 2.6, 2.3, white[5])
    c.put(24, 10, white[6])
    # Dark hollow eye orbits (x=23..24 and x=27..28, y=13..14)
    c.fill_rect(23, 13, 24, 14, glass[0])
    c.fill_rect(27, 13, 28, 14, glass[0])
    # Nasal aperture
    c.put(25, 15, glass[0])
    c.put(26, 15, glass[0])
    # Maxilla, mandible jaw & teeth row (y=16..19)
    c.hline(23, 28, 16, glass[6])
    for tx in range(23, 29):
        c.put(tx, 17, white[6] if tx % 2 == 1 else glass[2])  # crisp pixel teeth
    c.hline(24, 27, 18, glass[5])
    # Cervical spine vertebrae (y=19..22)
    for vy in range(19, 23):
        c.hline(25, 26, vy, glass[5] if vy % 2 == 1 else glass[3])

    # 5) Radiograph Film 3 (Right, x=33..41, y=8..23): Askew Forearm & Hand Skeletal X-Ray under Flicker
    c.fill_rect(33, 8, 41, 23, glass[0])
    c.stroke_rect(33, 8, 41, 23, navy[0])
    # Radius & ulna forearm bones (y=16..22, with visible fracture jag at y=19!)
    c.vline(36, 16, 18, glass[5])
    c.vline(35, 19, 22, glass[4])  # fractured offset!
    c.vline(38, 16, 22, glass[5])
    # Carpal wrist cluster (y=14..15)
    c.fill_rect(35, 14, 39, 15, glass[4])
    # Five splayed phalanges / skeletal fingers (y=9..13)
    for fx, ftop in ((34, 12), (35, 10), (37, 9), (38, 10), (40, 11)):
        c.vline(fx, ftop, 13, glass[6] if fx in (35, 37) else glass[4])

    # Top stainless spring film clips gripping each radiograph (y=6..7)
    for clip_x in (8, 15, 23, 28, 37):
        c.hline(clip_x, clip_x + 1, 6, white[6])
        c.hline(clip_x, clip_x + 1, 7, steel[4])

    return c


# =============================================================================
# 7. oz-f18-in-vaccine-centrifuge-bench (48x32, low_furniture)
#    백신·혈청 원심분리 실험대 — Stainless pathology lab bench with centrifuge,
#    microscope, racks of teal/amber blood-sample tubes, and EMERALD GREEN CROSS
#    (green[4], ZERO red anywhere!) bio-kit.
# =============================================================================


def build_vaccine_centrifuge_bench(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    glass = pal["glass"]
    teal = pal["teal"]
    green = pal["green"]
    fol = pal["foliage"]
    cha = pal["cha"]
    aka = pal["aka"]

    # 1) Ground Contact Shadow (y=26..30)
    draw_ground_shadow(c, 2, 26, 45, 30, pal)

    # 2) 3/4 Stainless Steel Pathology Lab Bench Base & Cabinets (x=3..44, y=8..28)
    # Rear stainless backsplash lip (y=8..9)
    c.hline(3, 44, 8, steel[1])
    c.hline(4, 43, 9, white[6])

    # Generous 3/4 Brushed Stainless Tabletop (x=3..44, y=10..18 -> 9px deep visible top plane!)
    c.stroke_rect(3, 10, 44, 18, ink[0])
    for y in range(11, 18):
        for x in range(4, 44):
            n = hnoise(x, y, 471)
            if y == 11:
                col = cwhite[5]
            elif y == 17:
                col = white[6]  # bright front stainless table bullnose highlight
            else:
                col = ibushi[6] if n < 150 else (cwhite[4] if n < 215 else steel[5])
            c.put(x, y, col)

    # Bench front stainless apron, twin specimen drawers & lower cabinet doors (x=3..44, y=18..28)
    c.fill_rect(4, 19, 43, 26, steel[3])
    c.vline(3, 18, 28, ink[0])
    c.vline(44, 18, 28, ink[0])
    c.vline(4, 19, 28, steel[5])    # left tubular leg highlight
    c.vline(43, 19, 28, steel[2])   # right tubular leg shadow
    c.vline(23, 19, 26, steel[1])   # center cabinet divider
    c.vline(24, 19, 26, steel[5])
    # Top drawer band (y=19..21) with chrome bar pulls
    c.hline(5, 42, 21, steel[1])
    c.hline(11, 16, 20, white[6])
    c.hline(31, 36, 20, white[6])
    # Lower cabinet doors (y=22..26)
    c.stroke_rect(6, 22, 21, 26, steel[2])
    c.stroke_rect(26, 22, 41, 26, steel[2])
    c.put(20, 24, white[6])
    c.put(27, 24, white[6])
    c.hline(5, 42, 27, ink[0])
    # Four stainless leveling feet (y=28)
    for lx in (4, 22, 25, 43):
        c.hline(lx, lx + 1 if lx in (4, 22) else lx, 28, steel[4])

    # 3) Benchtop Prop A (Left, x=5..14, y=5..15): Domed Clinical Centrifuge
    c.hline(6, 14, 15, steel[2])    # contact shadow on stainless tabletop
    c.stroke_rect(5, 8, 14, 14, steel[1])
    c.fill_rect(6, 9, 13, 13, cwhite[5])
    c.hline(6, 13, 12, cwhite[3])
    # Control strip on centrifuge front (x=6..13, y=13)
    c.fill_rect(6, 13, 13, 13, kuro[2])
    c.put(7, 13, green[4])          # emerald power LED
    c.put(9, 13, glass[6])          # cyan spin-rate bar
    c.put(10, 13, glass[5])
    # Domed circular dark-tinted rotor lid on top (x=6..13, y=5..9)
    c.hline(7, 12, 5, kuro[1])
    c.fill_rect(6, 6, 13, 8, glass[2])
    c.hline(7, 12, 6, glass[5])     # curved acrylic rotor window specular
    c.put(9, 7, white[6])           # central stainless rotor hub visible inside
    c.put(10, 7, teal[4])

    # 4) Benchtop Prop B (Center-Left, x=16..22, y=2..15): Binocular Pathology Microscope
    c.fill_rect(16, 13, 21, 15, kuro[2])   # heavy cast base
    c.hline(16, 20, 13, steel[5])
    # Curved C-arm spine (x=16..17, y=5..12)
    c.vline(16, 6, 12, kuro[1])
    c.vline(17, 5, 12, cwhite[5])
    # Illuminated specimen stage + glass slide (x=17..22, y=10..11)
    c.hline(17, 22, 10, kuro[0])
    c.hline(18, 21, 10, glass[6])          # glowing cyan specimen slide
    c.put(19, 12, white[6])                # condenser lamp below stage
    # Revolving objective nosepiece & twin angled ocular eyepieces (y=2..8)
    c.put(19, 8, steel[5])
    c.put(20, 8, steel[3])
    c.fill_rect(17, 4, 20, 7, cwhite[4])
    c.line(19, 4, 21, 2, kuro[1])          # twin angled binocular tubes
    c.line(18, 4, 20, 2, steel[5])
    c.put(21, 2, white[6])

    # 5) Benchtop Prop C (Center-Right, x=24..33, y=8..16): Racks of Teal & Amber Sample Tubes
    # Rear Rack (x=24..32, y=8..12): Glowing Teal Vaccine / Reagent Tubes
    c.stroke_rect(24, 10, 32, 12, steel[2])
    c.hline(24, 32, 10, cwhite[5])
    for tx in (25, 27, 29, 31):
        c.put(tx, 8, teal[3])              # stopper cap
        c.put(tx, 9, white[6])             # glass tube rim glint
        c.put(tx, 10, teal[5])             # luminous teal serum
        c.put(tx, 11, teal[4])
    # Front Rack (x=25..33, y=12..16): Amber Serum Sample Tubes (aka/cha amber — ZERO red!)
    c.stroke_rect(25, 14, 33, 16, steel[2])
    c.hline(25, 33, 14, steel[5])
    for tx in (26, 28, 30, 32):
        c.put(tx, 12, glass[5])            # blue-cyan cap
        c.put(tx, 13, cha[7])              # glass glint
        c.put(tx, 14, aka[6] if tx != 30 else cha[6])  # amber blood-serum column
        c.put(tx, 15, aka[5])

    # 6) Benchtop Prop D (Right, x=35..43, y=6..16): Vaccine Bio-Kit with EMERALD GREEN CROSS (green[4], ZERO red!)
    c.hline(36, 43, 16, steel[2])          # tabletop contact shadow
    # 3/4 White hard-shell bio-kit box: top lid (y=6..8) + front face (y=9..15)
    c.stroke_rect(35, 6, 43, 15, steel[1])
    c.fill_rect(36, 7, 42, 8, white[6])    # sunlit 3/4 top lid
    c.hline(38, 40, 6, kuro[2])            # top carry handle
    c.hline(36, 42, 9, cwhite[3])          # lid clasp seam
    c.put(37, 9, steel[2])                 # left metal latch
    c.put(41, 9, steel[2])                 # right metal latch
    c.fill_rect(36, 10, 42, 14, white[5])
    # Crisp 3x3 / 5px EMERALD GREEN CROSS centered at (39, 12) using green[4] + green[2] (ZERO red!)
    c.hline(38, 40, 12, green[4])
    c.vline(39, 11, 13, green[4])
    c.put(39, 11, fol[6])                  # top arm emerald highlight
    c.put(39, 13, green[2])                # bottom arm emerald shade

    return c


# =============================================================================
# 8. oz-f18-in-biohazard-autoclave (32x32, low_furniture)
#    감염 폐기물 고압 멸균기 — Cylindrical steel medical autoclave sterilizer &
#    yellow bio-waste bin with pressure dial (ZERO text).
# =============================================================================


def build_biohazard_autoclave(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cha = pal["cha"]
    yel = pal["yellow"]
    aka = pal["aka"]
    green = pal["green"]
    teal = pal["teal"]

    # 1) Ground Contact Shadow (y=26..30)
    draw_ground_shadow(c, 2, 26, 29, 30, pal)

    # 2) Left (x=3..18, y=3..28): Heavy Cylindrical Stainless Medical Autoclave Sterilizer
    # Cylindrical drum body (x=3..18, y=10..27) with strong 3D left-lit specular shading
    for y in range(10, 28):
        inset = 1 if y in (10, 27) else 0
        for x in range(3 + inset, 19 - inset):
            if x in (3 + inset, 18 - inset) or y == 27:
                col = ink[0]
            elif x == 4:
                col = steel[4]
            elif x in (5, 6):
                col = white[6] if x == 6 else cwhite[5]  # gleaming vertical cylinder highlight
            elif x in (7, 8, 9):
                col = ibushi[6]
            elif x in (10, 11, 12):
                col = steel[5]
            elif x in (13, 14, 15):
                col = steel[4] if x < 15 else steel[3]
            else:
                col = steel[2]
            c.put(x, y, col)

    # Heavy bolted pressure collar ring (y=11..12) with radial wing-nut clamps
    c.hline(3, 18, 11, steel[6])
    c.hline(3, 18, 12, steel[2])
    for cx in (4, 8, 13, 17):
        c.vline(cx, 10, 12, white[6] if cx < 12 else steel[4])
        c.put(cx, 13, ink[0])

    # Domed 3/4 Top Pressure Lid (x=4..17, y=5..10) + Spoked Star Locking Handwheel (y=2..6)
    c.fill_ellipse(10.5, 8.0, 6.5, 2.8, steel[5])
    c.fill_ellipse(9.5, 7.5, 4.5, 1.8, white[5])
    # Brass steam relief safety valve on top-left (x=5..6, y=4..6)
    c.vline(5, 4, 6, cha[6])
    c.put(6, 5, cha[4])
    # Central spoked pressure locking handwheel (x=8..13, y=2..5)
    c.hline(8, 13, 3, kuro[1])
    c.hline(9, 12, 2, steel[4])
    c.hline(9, 12, 4, ink[0])
    c.vline(10, 3, 6, steel[5])
    c.vline(11, 3, 6, steel[2])

    # Circular Analog Pressure Dial Gauge on Front (x=8..13, y=14..19, ZERO numbers!)
    c.fill_rect(8, 14, 13, 19, ink[0])
    c.fill_rect(9, 15, 12, 18, white[6])
    c.put(9, 14, cha[6])   # brass gauge bezel highlight
    c.put(10, 14, cha[6])
    c.put(10, 17, ink[1])  # needle pivot
    c.put(11, 16, aka[5])  # pressure needle pointing high
    c.put(12, 15, aka[4])

    # Autoclave lower digital/status control box & steam drain cock (x=7..14, y=21..25)
    c.stroke_rect(7, 21, 14, 24, steel[1])
    c.fill_rect(8, 22, 13, 23, kuro[1])
    c.put(9, 22, green[4])   # cycle indicator LED
    c.put(11, 22, teal[5])
    c.put(12, 23, aka[5])
    # Armored rubber feet at y=28
    c.hline(5, 7, 28, kuro[1])
    c.hline(14, 16, 28, kuro[1])

    # 3) Right (x=19..29, y=11..28): Yellow Bio-Waste Pedal Bin (ZERO text!)
    # Hinged 3/4 yellow polymer lid (x=19..29, y=11..15)
    c.stroke_rect(19, 11, 29, 15, ink[0])
    c.fill_rect(20, 12, 28, 14, cha[7])
    c.hline(20, 27, 12, yel[5])      # sunlit 3/4 lid top highlight
    c.hline(22, 26, 11, cha[6])      # molded lid handle ridge
    # Dark bio-liner bag overhanging rim at y=15..16
    c.hline(19, 29, 15, kuro[0])
    c.hline(20, 28, 16, kuro[2])
    c.put(21, 17, kuro[1])           # crumpled liner corner

    # Yellow cylindrical/tapered bio-bin body (x=20..28, y=17..27)
    for y in range(17, 28):
        for x in range(20, 29):
            if x in (20, 28) or y == 27:
                col = ink[0]
            elif x == 21:
                col = yel[5]         # sunlit left edge
            elif x in (22, 23):
                col = cha[7]
            elif x in (24, 25, 26):
                col = cha[6]
            else:
                col = cha[5]         # shaded right side
            c.put(x, y, col)

    # Purely Pictorial 3-Dot Trefoil Biohazard Emblem at (24, 21) — ZERO letters!
    c.put(24, 19, ink[0])
    c.put(23, 20, aka[4])
    c.put(25, 20, aka[4])
    c.put(24, 21, cha[7])            # center pinhole
    c.put(22, 21, ink[0])
    c.put(26, 21, ink[0])
    c.put(24, 22, ink[0])

    # Step-on foot pedal at bottom front (x=23..26, y=27..28)
    c.fill_rect(23, 27, 26, 28, steel[4])
    c.hline(23, 26, 28, kuro[1])

    return c


# =============================================================================
# 9. oz-f18-in-surgical-tray-cart (32x32, low_furniture)
#    방치된 수술 도구 트롤리 — Wheeled stainless Mayo instrument cart holding
#    scalpels, kidney dish, gauze, and antiseptic bottle.
# =============================================================================


def build_surgical_tray_cart(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    teal = pal["teal"]
    moss = pal["moss"]
    cha = pal["cha"]
    aka = pal["aka"]
    maple = pal["maple"]
    red = pal["red"]

    # 1) Ground Contact Shadow (y=26..30)
    draw_ground_shadow(c, 4, 26, 28, 30, pal)

    # 2) Tubular Chrome Push-Handle & 4 Vertical Uprights
    # Left push handle loop (x=2..4, y=9..13)
    c.hline(2, 4, 9, white[6])
    c.vline(2, 9, 12, steel[5])
    c.hline(2, 4, 12, steel[3])

    # Rear & front vertical chrome legs (x=5, 26 front; x=8, 24 rear)
    for lx in (5, 26):
        c.vline(lx, 15, 27, steel[5] if lx == 5 else steel[3])
        c.vline(lx + (1 if lx == 5 else -1), 15, 27, steel[2])

    # 3) Lower Stainless Instrument Shelf (x=5..26, y=20..25)
    c.stroke_rect(5, 20, 26, 25, ink[0])
    c.fill_rect(6, 21, 25, 23, steel[4])
    c.hline(6, 25, 24, steel[5])  # lower tray front lip
    # Folded sterile surgical green pack + stainless bowl on lower shelf
    c.fill_rect(8, 19, 15, 22, moss[3])
    c.hline(8, 15, 19, moss[5])
    c.hline(8, 15, 21, teal[2])
    # Small stainless basin on right of lower shelf (x=18..23, y=20..22)
    c.fill_rect(18, 20, 23, 22, steel[5])
    c.hline(19, 22, 20, white[6])
    c.hline(18, 23, 22, steel[2])

    # Four swivel hospital caster wheels (y=26..29)
    for wx, wy in ((5, 27), (9, 26), (22, 26), (25, 27)):
        c.fill_rect(wx, wy, wx + 1, wy + 1, kuro[1])
        c.put(wx, wy, steel[5])
        c.put(wx + 1, wy + 1, ink[0])

    # 4) Upper 3/4 Recessed Stainless Mayo Tray (x=4..27, y=7..16)
    c.stroke_rect(4, 7, 27, 16, ink[0])
    c.hline(5, 26, 7, white[6])     # rear tray rim highlight
    c.fill_rect(5, 8, 26, 14, ibushi[6])
    c.hline(5, 26, 15, white[6])    # gleaming front tray bullnose rim
    c.vline(5, 8, 14, cwhite[5])

    # Sterile green/teal surgical cloth lining left half of tray (x=6..15, y=8..14)
    c.fill_rect(6, 8, 15, 14, teal[2])
    c.fill_rect(6, 8, 14, 13, teal[3])
    c.hline(6, 14, 8, teal[4])
    # 3 glinting stainless scalpels & forceps laid neatly across surgical drape
    for sx in (7, 10, 13):
        c.vline(sx, 9, 11, white[6])       # razor scalpel blade glint
        c.vline(sx, 12, 13, steel[4])      # knurled handle
        c.put(sx + 1, 11, teal[1])         # crisp 1px shadow on green drape

    # Curved stainless kidney emesis dish (x=16..21, y=9..12) with clotted blood spot
    c.fill_rect(16, 9, 21, 12, steel[2])
    c.fill_rect(17, 9, 20, 11, steel[5])
    c.hline(17, 20, 9, white[6])
    c.put(18, 10, maple[2])                # dark dried blood/iodine in kidney dish
    c.put(19, 10, red[2])

    # Blood-spotted white gauze squares at front-right (x=16..20, y=13..14)
    c.fill_rect(16, 13, 20, 14, white[6])
    c.put(20, 14, cream[3])
    c.put(18, 13, red[3])                  # crimson stain on gauze
    c.put(17, 14, maple[3])

    # Brown-amber povidone-iodine antiseptic bottle standing at right-rear (x=22..25, y=4..13)
    c.hline(23, 24, 4, white[6])           # white screw cap
    c.hline(23, 24, 5, cwhite[3])
    c.stroke_rect(22, 6, 25, 12, aka[1])
    c.fill_rect(23, 7, 24, 11, aka[3])
    c.vline(23, 7, 11, cha[6])             # amber glass specular highlight
    c.hline(23, 24, 9, cream[5])           # tiny pictorial white label band (ZERO text!)

    return c


# =============================================================================
# 10. oz-f18-in-spirit-bell-sword-rack (32x48, tall_furniture)
#     무구 삼지창·신칼·방울 거치대 — Darkwood shamanic ritual weapon stand
#     holding seven-star sword (칠성검), iron trident (삼지창), brass rattle
#     bells (신령방울), and painted folding fan (무당 부채).
# =============================================================================


def build_spirit_bell_sword_rack(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 48)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    white = pal["white"]
    dwood = pal["darkwood"]
    wood = pal["wood"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    ora = pal["orange"]
    yel = pal["yellow"]
    cream = pal["cream"]
    red = pal["red"]
    maple = pal["maple"]
    blue = pal["blue"]
    teal = pal["teal"]
    green = pal["green"]

    # 1) Ground Contact Shadow (y=41..46)
    draw_ground_shadow(c, 3, 41, 28, 46, pal)

    # 2) Carved Darkwood Shamanic Stand Frame (x=4..27, y=15..44)
    # 3/4 Lacquered base plinth & lower deck (x=4..27, y=38..44)
    c.stroke_rect(4, 38, 27, 43, dwood[0])
    c.fill_rect(5, 39, 26, 40, wood[3])    # visible 3/4 top deck of base
    c.hline(5, 26, 39, fwood[2])
    c.fill_rect(5, 41, 26, 42, dwood[2])   # front plinth apron
    # Brass corner cloud brackets on base
    for bx in (5, 25):
        c.fill_rect(bx, 41, bx + 1, 42, cha[6])
    # Short carved bracket feet at y=44
    c.hline(5, 8, 44, dwood[1])
    c.hline(23, 26, 44, dwood[1])

    # Twin vertical carved rosewood side posts (x=5..7 and x=24..26, y=15..39)
    for px0 in (5, 24):
        c.vline(px0, 16, 39, dwood[0])
        c.vline(px0 + 1, 16, 39, wood[4] if px0 == 5 else wood[3])
        c.vline(px0 + 2, 16, 39, dwood[2] if px0 == 5 else dwood[0])
        # Carved lotus post finial at top (y=14..16)
        c.fill_rect(px0, 14, px0 + 2, 15, cha[6])
        c.put(px0 + 1, 14, cha[7])

    # Upper & middle notched horizontal crossbars (y=19..21 and y=31..33)
    for ry in (19, 31):
        c.hline(6, 25, ry, fwood[3])
        c.hline(6, 25, ry + 1, dwood[3])
        c.hline(6, 25, ry + 2, dwood[0])

    # 3) Left Slot (x=9..11, y=7..39): 칠성검 (Seven-Star Shamanic Sword)
    # Gleaming steel blade standing point-up or hilt-up: hilt-up at top (y=7..14), blade down (y=15..38)
    c.hline(9, 11, 7, cha[7])              # brass lotus pommel
    c.vline(10, 8, 11, red[2])             # crimson cord-wrapped grip
    c.hline(8, 12, 12, cha[6])             # engraved brass cloud crossguard
    c.hline(8, 12, 13, cha[4])
    # Red silk tassel hanging from left of crossguard (x=8, y=14..17)
    c.vline(8, 14, 16, red[3])
    c.put(8, 17, maple[4])
    # Steel blade (x=9..11, y=14..38) etched with 7 tiny golden Big-Dipper star dots!
    for by in range(14, 38):
        c.put(9, by, white[5] if by < 30 else steel[5])
        c.put(10, by, steel[4])
        c.put(11, by, steel[2])
    c.put(10, 38, steel[5])                # blade tip resting in socket
    # Seven golden stars (칠성) zigzagging down blade spine
    for sy_idx, sy in enumerate((16, 18, 20, 22, 24, 26, 28)):
        c.put(9 + (sy_idx % 2), sy, cha[7])

    # 4) Center Slot (x=13..19, y=2..40): 삼지창 (Shamanic Iron Trident)
    # Dark lacquered hardwood shaft (x=15..16, y=14..40)
    c.vline(15, 14, 40, wood[4])
    c.vline(16, 14, 40, dwood[1])
    # Brass ferrule & crimson horsehair tuft below trident head (y=13..16)
    c.hline(14, 17, 13, cha[7])
    c.hline(14, 17, 14, cha[5])
    c.fill_rect(14, 15, 17, 16, red[3])
    c.put(13, 16, maple[3])
    c.put(18, 16, maple[3])
    # Forged 3-pronged trident head (y=2..13): tall central spear + crescent side prongs!
    # Center spear tip (x=15..16, y=2..12)
    c.put(15, 2, white[6])
    c.vline(15, 3, 12, white[6])
    c.vline(16, 3, 12, steel[4])
    c.fill_rect(14, 6, 17, 8, steel[5])
    c.put(15, 6, white[6])
    # Left & right curved crescent outer prongs (x=12..13 and x=18..19, y=5..12)
    c.hline(13, 18, 11, steel[5])
    c.hline(13, 18, 12, kuro[1])
    for side_x, tip_x, shade in ((12, 12, white[6]), (19, 19, steel[4])):
        c.vline(side_x, 6, 11, shade)
        c.put(tip_x, 5, white[6])
        c.vline(13 if side_x == 12 else 18, 8, 11, steel[3])

    # 5) Right Slot (x=20..25, y=9..38): 신칼 (Spirit Knife) & 신령방울 (Brass Rattle Cluster)
    # Shamanic spirit knife with jingling brass rings at top (x=21..22, y=9..37)
    c.put(21, 9, cha[7])
    c.put(22, 10, cha[5])
    c.vline(21, 11, 14, wood[4])
    c.vline(21, 15, 37, cwhite_col := pal["coolwhite"][5])
    c.vline(22, 15, 37, steel[3])
    # Hanging 7-bell 유기 rattle cluster (신령방울, x=19..24, y=21..27) + 오방색 5-color ribbons!
    for bx, by, hi in ((20, 22, True), (22, 21, True), (23, 23, False), (20, 24, False), (22, 24, True)):
        c.fill_rect(bx, by, bx + 1, by + 1, cha[7] if hi else cha[5])
        c.put(bx + 1, by + 1, cha[3])
    # Five-color silk ribbons (오방색) streaming down from rattle handle (y=26..32)
    c.vline(20, 26, 31, red[3])
    c.vline(21, 26, 32, blue[4])
    c.vline(22, 26, 30, yel[5])
    c.vline(23, 26, 31, green[4])

    # 6) Lower Center Front (x=9..22, y=27..38): Painted Shamanic Folding Fan (무당 부채, ZERO text!)
    # Splayed semi-circular pleated paper fan resting on lower rack rail
    fan_cx, fan_cy = 15.5, 36.5
    for y in range(27, 38):
        for x in range(9, 23):
            dx = x - fan_cx
            dy = y - fan_cy
            r = math.sqrt(dx * dx + dy * dy * 1.25)
            if dy <= 0.5 and 2.5 <= r <= 7.6:
                if r >= 6.8:
                    col = cha[6] if (x + y) % 2 == 0 else red[3]  # outer gilded red fan rim
                else:
                    # Pictorial crimson sun + cobalt cloud/mountain motif on cream hanji paper
                    if -2.2 <= dx <= 2.2 and 4.0 <= r <= 6.2:
                        col = red[3] if dx < 0 else blue[4]        # pictorial taegeuk/sun-moon orb
                    elif (int(dx + 10) % 2 == 0) and r < 4.2:
                        col = cha[5]                              # bamboo fan ribs
                    else:
                        col = yel[5] if dx < 0 else cream[5]
                c.put(x, y, col)
    # Bamboo fan pivot & crimson tassel at (15..16, 36..39)
    c.fill_rect(15, 36, 16, 37, cha[6])
    c.put(15, 38, red[3])
    c.put(16, 39, red[2])

    return c


# =============================================================================
# 11. oz-f18-in-gut-ritual-straw-mat (64x48, ground_deco, place="ground")
#     신당 화문석 굿판 돗자리 — Flat walkable woven Korean sedge mat (화문석)
#     patterned with traditional geometric crimson/navy diamond motifs &
#     scattered brass divination coins (ZERO text).
# =============================================================================


def build_gut_ritual_straw_mat(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 48)
    dwood = pal["darkwood"]
    soil = pal["soil"]
    yel = pal["yellow"]
    straw = pal["straw"]
    cream = pal["cream"]
    cha = pal["cha"]
    red = pal["red"]
    maple = pal["maple"]
    navy = pal["navy"]
    teal = pal["teal"]
    white = pal["white"]

    # 1) Subtle 1px Woven Mat Edge Thickness at Bottom & Right + Side Warp Fringes
    c.hline(4, 60, 45, soil[1])
    c.vline(60, 4, 45, soil[1])

    # Left & right short knotted hemp warp fringes (x=1..2 and x=61..62, y=4..43)
    for y in range(4, 44):
        if y % 2 == 0:
            c.put(2, y, yel[4])
            c.put(1, y, straw[3] if y % 4 == 0 else yel[3])
            c.put(61, y, yel[3])
            c.put(62, y, straw[2] if y % 4 == 0 else soil[3])
        else:
            c.put(2, y, soil[3])
            c.put(61, y, soil[2])

    # 2) Bound Indigo-Navy & Crimson Silk Hem Border (x=3..59, y=3..44)
    c.fill_rect(3, 3, 59, 44, navy[1])
    c.stroke_rect(3, 3, 59, 44, dwood[1])
    # Inner crimson-red & straw-gold woven border frame (x=5..57, y=5..42)
    c.stroke_rect(5, 5, 57, 42, red[2])
    c.stroke_rect(6, 6, 56, 41, yel[4])

    # 3) Walkable Low-Contrast Woven Korean Sedge Field (강화 화문석, x=7..55, y=7..40)
    # Calm horizontal sedge-reed rib weave so characters remain 100% legible on top!
    for y in range(7, 41):
        for x in range(7, 56):
            n = hnoise(x, y, 511)
            # Subtle 4px vertical warp stitch + 2px reed weft
            is_warp = (x % 6) == 0
            if is_warp:
                col = yel[3] if (y % 2 == 0) else straw[3]
            elif y % 2 == 0:
                col = yel[5] if n < 155 else cream[5]
            else:
                col = yel[4] if n < 175 else straw[4]
            c.put(x, y, col)

    # Helper to weave stepped traditional 화문석 geometric diamond motifs into the sedge ribs
    def weave_diamond(cx: int, cy: int, rx: int, ry: int, major: bool) -> None:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if not (8 <= x <= 54 and 8 <= y <= 39):
                    continue
                md = abs(x - cx) / max(1.0, rx) + abs(y - cy) / max(1.0, ry)
                rib_shade = y % 2 == 0
                if 0.86 <= md <= 1.02:
                    c.put(x, y, navy[2] if rib_shade else navy[1])
                elif 0.68 <= md < 0.86:
                    c.put(x, y, red[3] if rib_shade else maple[2])
                elif major and 0.48 <= md < 0.68:
                    c.put(x, y, yel[5] if rib_shade else cream[4])
                elif 0.26 <= md < (0.48 if major else 0.68):
                    c.put(x, y, teal[3] if rib_shade else teal[2])
                elif md < 0.26:
                    c.put(x, y, red[3] if (x == cx or y == cy) else cha[6])

    # Central Grand 화문석 Geometric Diamond + Flanking Pair (ZERO text/Hanja!)
    weave_diamond(31, 23, 12, 10, major=True)
    weave_diamond(14, 23, 6, 6, major=False)
    weave_diamond(48, 23, 6, 6, major=False)

    # Corner stepped geometric fret accents inside sedge field
    for corner_x, sx in ((8, 1), (54, -1)):
        for corner_y, sy in ((8, 1), (39, -1)):
            for i in range(4):
                c.put(corner_x + sx * i, corner_y, red[2])
                c.put(corner_x, corner_y + sy * i, red[2])
            c.put(corner_x + sx, corner_y + sy, navy[2])

    # 4) Scattered Brass Divination Coins (엽전) & Ritual Rice Clusters Tossed on Mat
    # 5 round 3x3 / 2x2 brass coins with square dark center holes
    for cx, cy in ((22, 31), (26, 34), (36, 30), (39, 33), (21, 15)):
        c.fill_rect(cx - 1, cy - 1, cx + 1, cy + 1, cha[6])
        c.put(cx - 1, cy - 1, cha[7])
        c.put(cx + 1, cy + 1, cha[4])
        c.put(cx, cy, dwood[1])            # square center hole of 엽전!
    # Tiny scattered white divination rice grains (점쌀)
    for rx, ry in ((24, 32), (25, 31), (37, 34), (34, 32), (41, 31)):
        c.put(rx, ry, white[6])
        c.put(rx + 1, ry, cream[4])

    return c


# =============================================================================
# 12. oz-f18-in-brass-candle-stand-pair (32x32, low_furniture)
#     신당 쌍학 유기 촛대 쌍 — Pair of tall traditional Korean brass
#     candlesticks burning thick white/red ritual candles with melted wax drips.
# =============================================================================


def build_brass_candle_stand_pair(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    ink = pal["ink"]
    dwood = pal["darkwood"]
    cha = pal["cha"]
    ora = pal["orange"]
    yel = pal["yellow"]
    aka = pal["aka"]
    white = pal["white"]
    cream = pal["cream"]
    red = pal["red"]
    maple = pal["maple"]

    # 1) Twin Rounded Ground Contact Shadows (y=26..30)
    draw_ground_shadow(c, 3, 26, 14, 30, pal)
    draw_ground_shadow(c, 17, 26, 28, 30, pal)

    def draw_candlestick(cx: int, base_y: int, is_red_candle: bool) -> None:
        # Domed 3/4 circular Korean 유기 (polished brass) bell base (cx-4..cx+4, base_y-4..base_y)
        c.hline(cx - 4, cx + 4, base_y, dwood[0])
        c.hline(cx - 4, cx + 4, base_y - 1, cha[4])
        c.hline(cx - 4, cx + 2, base_y - 1, cha[6])
        c.hline(cx - 3, cx + 3, base_y - 2, cha[5])
        c.hline(cx - 3, cx + 1, base_y - 2, cha[7])
        c.hline(cx - 2, cx + 2, base_y - 3, cha[6])
        c.put(cx - 1, base_y - 3, yel[5])

        # Sculpted twin-crane wing / bamboo-node brass stem (base_y-12..base_y-4)
        for sy in range(base_y - 12, base_y - 3):
            c.put(cx - 1, sy, dwood[1])
            c.put(cx, sy, cha[7] if sy % 3 != 0 else yel[5])
            c.put(cx + 1, sy, cha[4])
        # Outstretched sculpted brass crane wings flanking mid-stem!
        wing_y = base_y - 8
        c.put(cx - 3, wing_y - 1, cha[7])
        c.put(cx - 2, wing_y, cha[6])
        c.put(cx + 2, wing_y, cha[5])
        c.put(cx + 3, wing_y - 1, cha[6])
        # Small suspended brass butterfly/leaf charm (고들개) hanging under drip pan!
        c.put(cx - 3, base_y - 11, cha[7])
        c.put(cx + 3, base_y - 11, cha[5])

        # Wide scalloped 3/4 brass lotus wax-drip saucer (cx-4..cx+4, base_y-14..base_y-12)
        pan_y = base_y - 13
        c.hline(cx - 4, cx + 4, pan_y - 1, cha[7])
        c.hline(cx - 4, cx + 4, pan_y, cha[5])
        c.hline(cx - 3, cx + 3, pan_y + 1, dwood[1])
        c.put(cx - 3, pan_y - 1, yel[5])

        # Thick Cylindrical Ritual Candle + Cascading Melted Wax Drips
        top_y = base_y - 21 if not is_red_candle else base_y - 20
        for cy_px in range(top_y, pan_y - 1):
            if not is_red_candle:
                c.put(cx - 2, cy_px, cream[2])
                c.put(cx - 1, cy_px, white[6])
                c.put(cx, cy_px, white[5])
                c.put(cx + 1, cy_px, cream[4])
                c.put(cx + 2, cy_px, cream[1])
            else:
                c.put(cx - 2, cy_px, maple[1])
                c.put(cx - 1, cy_px, red[4])
                c.put(cx, cy_px, red[3])
                c.put(cx + 1, cy_px, maple[3])
                c.put(cx + 2, cy_px, red[0])

        # 3/4 concave burning wax pool at top of candle
        c.hline(cx - 1, cx + 1, top_y, white[6] if not is_red_candle else red[5])
        # Cascading melted wax icicle drips overhanging candle & brass saucer!
        drip_hi = white[6] if not is_red_candle else red[4]
        drip_lo = cream[4] if not is_red_candle else maple[3]
        c.vline(cx - 1, top_y + 2, pan_y, drip_hi)
        c.vline(cx + 2, top_y + 3, pan_y + 1, drip_lo)
        c.put(cx - 3, pan_y, drip_hi)

        # Charred wick + luminous multi-tone teardrop ritual flame (top_y-5..top_y-1)
        c.put(cx, top_y - 1, dwood[0])
        c.fill_rect(cx - 1, top_y - 3, cx + 1, top_y - 2, aka[6])
        c.put(cx, top_y - 2, white[6])     # incandescent flame core
        c.put(cx, top_y - 3, yel[5])
        c.put(cx, top_y - 4, cha[7])
        c.put(cx, top_y - 5, aka[5])       # flickering flame tip
        c.put(cx - 1, top_y - 4, ora[4])

    # Left candlestick (cx=8, taller white candle) + Right candlestick (cx=22, slightly shorter crimson candle)
    draw_candlestick(8, 28, is_red_candle=False)
    draw_candlestick(22, 28, is_red_candle=True)

    return c


# =============================================================================
# 13. oz-f18-in-memorial-incense-table (48x32, low_furniture)
#     위패·향로 제사상 — Dark lacquered ancestral/memorial table with smoking
#     brass incense burner, blank wooden spirit tablet frame (ZERO text/Hanja),
#     brass bowls, and white flowers.
# =============================================================================


def build_memorial_incense_table(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    fwood = pal["floorwood"]
    cedar = pal["cedar"]
    cha = pal["cha"]
    ora = pal["orange"]
    yel = pal["yellow"]
    aka = pal["aka"]
    red = pal["red"]
    maple = pal["maple"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    moss = pal["moss"]
    fol = pal["foliage"]
    glass = pal["glass"]

    # 1) Ground Contact Shadow (y=26..30)
    draw_ground_shadow(c, 3, 26, 44, 30, pal)

    # 2) Dark Rosewood Lacquered Ancestral Table (제사상, x=3..44, y=10..29)
    # Upturned Korean scroll wing-ears (귀솟음) at left & right tabletop ends (x=3..5 and x=42..44, y=9..12)
    for wx0, wx1 in ((3, 5), (42, 44)):
        c.fill_rect(wx0, 9, wx1, 11, dwood[2])
        c.hline(wx0, wx1, 9, fwood[3])
        c.put(wx0, 10, cha[6])

    # Generous 3/4 Dark Lacquered Tabletop (x=4..43, y=10..18)
    c.stroke_rect(4, 10, 43, 18, dwood[0])
    for y in range(11, 18):
        for x in range(5, 43):
            n = hnoise(x, y, 531)
            if y == 11:
                col = fwood[2]
            elif y == 17:
                col = wood[5]  # sunlit front edge molding
            else:
                col = dwood[3] if n < 160 else wood[2]
            c.put(x, y, col)

    # Central Crimson & Gold Silk Altar Runner Draping Over Front Apron (x=17..30, y=11..24)
    c.fill_rect(17, 11, 30, 23, red[1])
    c.fill_rect(18, 11, 29, 22, red[2])
    c.vline(17, 11, 23, cha[6])            # left gold brocade border
    c.vline(30, 11, 23, cha[5])            # right gold brocade border
    c.hline(17, 30, 18, red[4])            # runner bend highlight at table edge
    c.hline(17, 30, 23, cha[6])            # bottom gold fringe bar
    for fx in range(18, 30, 2):
        c.put(fx, 24, cha[7])              # golden silk tassels

    # Carved openwork cloud apron & 4 cabriole legs (호족/개다리, y=19..28)
    for y in range(19, 23):
        for x in range(6, 42):
            if 17 <= x <= 30:
                continue
            c.put(x, y, dwood[2] if y < 22 else dwood[0])
    # Brass apron corner fittings
    for bx in (7, 40):
        c.fill_rect(bx, 19, bx + 1, 20, cha[6])
    # Curved legs + lower stretcher rail (y=20..28)
    for lx in (6, 40):
        c.vline(lx, 19, 28, dwood[0])
        c.vline(lx + 1, 19, 28, wood[4] if lx == 6 else wood[3])
        c.vline(lx + 2, 19, 27, dwood[2])
        c.hline(lx, lx + 2, 28, dwood[1])
    # Inner rear legs visible in 3/4 depth
    c.vline(11, 22, 26, dwood[1])
    c.vline(36, 22, 26, dwood[1])
    c.hline(8, 40, 25, dwood[2])

    # 3) Rear Center (x=20..27, y=3..13): Blank Wooden Spirit Tablet in Lacquered Shrine Frame (위패틀, ZERO text/Hanja!)
    # Roofed darkwood frame + lotus pedestal
    c.hline(19, 28, 3, dwood[0])
    c.hline(20, 27, 4, cha[6])             # brass roof ridge cap
    c.stroke_rect(20, 5, 27, 12, dwood[0])
    c.vline(21, 5, 11, wood[3])
    c.vline(26, 5, 11, dwood[2])
    # Smooth, 100% BLANK pale chestnut wood spirit tablet inside (x=22..25, y=6..11 — ZERO strokes/marks!)
    for ty in range(6, 12):
        for tx in range(22, 26):
            c.put(tx, ty, yel[5] if tx in (22, 23) and ty < 10 else cedar[5])
    # Stepped lotus base of spirit tablet (x=19..28, y=12..13)
    c.hline(19, 28, 12, cha[6])
    c.hline(19, 28, 13, dwood[1])

    # 4) Front Center (x=21..26, y=13..18): Smoking Three-Legged Brass Incense Burner (향로)
    # 3 glowing incense stick tips rising out of ash bed (y=12..13)
    for ix in (22, 24, 25):
        c.put(ix, 12, aka[6])              # glowing ember tip
        c.put(ix, 13, yel[4])              # incense stick
    # Rounded brass censer bowl + twin side loop handles + 3 tripod legs
    c.hline(21, 26, 14, cream[4])          # white incense ash rim
    c.fill_rect(21, 15, 26, 16, cha[6])
    c.hline(22, 24, 15, cha[7])            # specular highlight on brass belly
    c.put(20, 15, cha[7])                  # left dragon-ear handle
    c.put(27, 15, cha[5])                  # right dragon-ear handle
    c.put(21, 17, cha[5])                  # left tripod leg
    c.put(24, 17, cha[6])                  # center front tripod leg
    c.put(26, 17, cha[4])                  # right tripod leg

    # Delicate curling pale cyan-white incense smoke wisps rising upward (y=1..11)
    for sx, sy, scol in (
        (23, 11, cwhite[5]),
        (24, 10, white[6]),
        (25, 9, glass[6]),
        (24, 7, cwhite[5]),
        (23, 6, white[6]),
        (22, 4, glass[6]),
        (23, 3, cwhite[4]),
        (24, 1, cwhite[3]),
    ):
        c.put(sx, sy, scol)

    # 5) Left Side (x=7..16, y=5..16): White Memorial Chrysanthemums in Celadon Vase + Brass Bowl
    # Celadon porcelain bottle vase (x=8..12, y=9..15)
    c.fill_ellipse(10.0, 13.0, 2.3, 2.2, moss[4])
    c.put(9, 12, moss[5])
    c.put(9, 11, white[5])
    c.vline(10, 9, 11, moss[4])
    # Cluster of 3 white chrysanthemum blossoms & dark jade leaves (x=7..13, y=5..10)
    c.put(8, 9, fol[2])
    c.put(12, 9, fol[3])
    c.put(10, 8, fol[4])
    for bx, by in ((8, 7), (11, 6), (10, 8)):
        c.fill_rect(bx - 1, by - 1, bx + 1, by + 1, cream[5])
        c.put(bx, by, white[6])
        c.put(bx - 1, by - 1, white[6])
    # Small lidded brass ritual bowl beside vase (x=13..16, y=12..15)
    c.hline(14, 15, 12, cha[7])
    c.fill_rect(13, 13, 16, 15, cha[6])
    c.hline(13, 16, 15, cha[4])

    # 6) Right Side (x=31..41, y=10..16): Pair of Brass Offering Bowls (메/떡) & Libation Cup (제주잔)
    # Bowl 1: Brass bowl heaped with white steamed rice (x=31..35, y=10..15)
    c.fill_rect(32, 10, 34, 12, white[6])
    c.hline(31, 35, 12, cream[5])
    c.fill_rect(31, 13, 35, 14, cha[6])
    c.put(32, 13, cha[7])
    c.hline(32, 34, 15, cha[4])
    # Bowl 2: Brass footed libation cup & stacked ritual rice cakes (x=37..41, y=11..16)
    c.fill_rect(37, 11, 41, 12, white[5])
    c.hline(37, 41, 12, red[3])            # red bean/jujube layer on 시루편/떡
    c.fill_rect(37, 13, 41, 14, cha[6])
    c.hline(38, 40, 15, cha[4])
    # Tiny brass wine cup in front (x=34..36, y=15..16)
    c.hline(34, 36, 15, white[6])
    c.hline(34, 36, 16, cha[7])

    return c


# =============================================================================
# 14. oz-f18-in-folding-curse-screen (64x32, tall_furniture)
#     십장생·부적 6폭 병풍 — Traditional 6-panel Korean silk folding screen
#     (병풍) painted with dark pine/crane/cloud silhouettes and pasted over
#     with yellow talisman strips (ZERO text).
# =============================================================================


def build_folding_curse_screen(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    ink = pal["ink"]
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cha = pal["cha"]
    cream = pal["cream"]
    kinari = pal["kinari"]
    cwhite = pal["coolwhite"]
    white = pal["white"]
    navy = pal["navy"]
    teal = pal["teal"]
    tile = pal["tile"]
    fol = pal["foliage"]
    midori = pal["midori"]
    moss = pal["moss"]
    red = pal["red"]
    yel = pal["yellow"]

    # 1) Zig-Zag Accordion Ground Contact Shadow (y=26..30)
    for p_idx in range(6):
        px0 = 2 + p_idx * 10
        for dx in range(10):
            x = px0 + dx
            # Even panels angle back-to-front (y_bot: 26 -> 28); odd panels angle front-to-back (28 -> 26)
            y_bot = (26 + (dx * 2) // 9) if (p_idx % 2 == 0) else (28 - (dx * 2) // 9)
            c.put_under(x + 1, y_bot + 1, ink[0])
            c.put_under(x + 1, y_bot + 2, pal["pavement"][1])

    # 2) 6-Panel Accordion 3/4 Korean Silk Folding Screen (x=2..61, 6 panels x 10px = 60px)
    panel_bounds: List[Tuple[int, int]] = []
    for x in range(2, 62):
        p_idx = (x - 2) // 10
        dx = (x - 2) % 10
        lit = (p_idx % 2 == 0)  # Even panels face top-left light; odd panels angle into cool shade!
        y_top = (2 + (dx * 2) // 9) if lit else (4 - (dx * 2) // 9)
        y_bot = (26 + (dx * 2) // 9) if lit else (28 - (dx * 2) // 9)
        panel_bounds.append((y_top, y_bot))

        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = wood[4] if lit else dwood[2]    # 3/4 top wooden cap molding
            elif y == y_bot:
                col = dwood[0]                        # bottom frame rail + brass foot
            elif dx in (0, 9):
                # Hinged vertical darkwood stiles between panels + brass hinge plates
                if y in (y_top + 4, y_bot - 4):
                    col = cha[6] if lit else cha[4]   # gleaming brass hinge leaf
                else:
                    col = dwood[1] if dx == 9 else (wood[3] if lit else dwood[2])
            elif y in (y_top + 1, y_top + 2, y_bot - 1, y_bot - 2) or dx in (1, 8):
                # Traditional Korean navy/teal silk brocade mounting border (회장)
                col = (navy[3] if (x + y) % 2 == 0 else teal[2]) if lit else (navy[1] if (x + y) % 2 == 0 else teal[1])
            else:
                # Inner painted silk canvas (x local 2..7, y local y_top+3..y_bot-3)
                col = (cream[6] if (x + y) % 3 != 0 else kinari[5]) if lit else (cream[4] if (x + y) % 3 != 0 else cwhite[3])
            c.put(x, y, col)

        # Brass shoe caps at panel bottom corners
        if dx in (0, 9):
            c.put(x, y_bot, cha[5])

    def put_silk(x: int, y: int, col_lit: RGBA, col_dim: RGBA) -> None:
        """Paint onto inner silk area only, respecting accordion panel lighting & borders."""
        if not (2 <= x <= 61):
            return
        p_idx = (x - 2) // 10
        dx = (x - 2) % 10
        if dx in (0, 1, 8, 9):
            return
        y_top, y_bot = panel_bounds[x - 2]
        if y_top + 3 <= y <= y_bot - 3:
            c.put(x, y, col_lit if (p_idx % 2 == 0) else col_dim)

    # 3) Continuous 십장생 (Ten Longevity Symbols) Silk Landscape Across All 6 Panels
    # Distant misty blue-jade mountain peaks across lower half of silk
    for x in range(4, 60):
        m_top = 17 + int(2.5 * math.sin(x * 0.28))
        for y in range(m_top, 25):
            put_silk(x, y, tile[4] if y == m_top else moss[3], tile[3] if y == m_top else moss[2])

    # Crimson longevity sun disc on Panel 4 (x=44..47, y=8..11)
    for dy in range(-1, 3):
        for dx in range(-1, 3):
            if dx * dx + dy * dy <= 3:
                put_silk(45 + dx, 9 + dy, red[3], red[2])

    # Stylized golden-amber cloud scrolls on Panels 1, 2, 5
    for clx, cly in ((15, 9), (25, 8), (54, 10)):
        for dx in range(-2, 3):
            put_silk(clx + dx, cly, cha[6], cha[5])
        put_silk(clx - 1, cly - 1, yel[4], yel[3])
        put_silk(clx + 1, cly - 1, cha[7], cha[5])

    # Gnarled dark pine tree trunk & layered pine needle canopies on Panels 0 & 1 (x=5..18)
    for ty, tx in ((22, 6), (21, 6), (20, 7), (19, 7), (18, 8), (17, 8), (16, 7), (15, 8), (14, 9), (14, 14), (15, 15)):
        put_silk(tx, ty, dwood[2], dwood[1])
    for cx_p, cy_p in ((7, 12), (9, 10), (15, 12), (17, 13), (55, 15), (57, 13)):
        for dy in range(-1, 2):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 2:
                    put_silk(cx_p + dx, cy_p + dy, fol[2] if dy <= 0 else fol[1], midori[2])

    # Two white cranes with red crowns & black wingtips (Panels 2 & 3: x=25..28 and x=35..38)
    # Flying crane on Panel 2
    put_silk(25, 13, white[6], cwhite[5])
    put_silk(26, 13, white[6], cwhite[5])
    put_silk(27, 12, white[6], cwhite[5])
    put_silk(24, 12, ink[1], ink[0])       # black wingtip
    put_silk(28, 12, red[3], red[2])       # red crane crown
    # Standing crane on Panel 3
    put_silk(35, 18, white[6], cwhite[5])
    put_silk(36, 18, white[6], cwhite[5])
    put_silk(36, 17, white[6], cwhite[5])
    put_silk(36, 16, red[3], red[2])       # red crown
    put_silk(35, 19, ink[1], ink[0])       # black tail feathers
    put_silk(36, 20, dwood[2], dwood[1])   # thin crane leg

    # 4) Pasted Yellow Talisman Strips (부적, ZERO text/Hanja!) Sealing the Hinges & Silk
    # Talisman 1: Bridging hinge between Panel 0 & 1 (x=10..13, y=9..16)
    draw_talisman_strip(c, 10, 9, 4, 8, pal)
    # Talisman 2 & 3: Overlapping cursed pair across center hinge (x=29..32, y=7..14 and x=33..36, y=11..18)
    draw_talisman_strip(c, 29, 7, 4, 8, pal)
    draw_talisman_strip(c, 33, 11, 4, 8, pal)
    # Talisman 4: Lower seal strip on Panel 1 (x=16..18, y=16..22)
    draw_talisman_strip(c, 16, 16, 3, 7, pal)
    # Talisman 5: Bridging hinge between Panel 4 & 5 (x=49..52, y=10..17) with peeled corner!
    draw_talisman_strip(c, 49, 10, 4, 8, pal)
    c.put(52, 17, dwood[1])                # lifted bottom-right paper shadow
    c.put(51, 16, yel[5])                  # curled paper corner highlight

    return c


# =============================================================================
# 15. oz-f18-in-divination-coin-cushion (32x32, low_furniture)
#     점사 동전 소반과 비단 방석 — Low octagonal Korean soban tray with
#     scattered brass divination coins & rice grains beside an embroidered
#     crimson/gold silk floor cushion.
# =============================================================================


def build_divination_coin_cushion(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    fwood = pal["floorwood"]
    cha = pal["cha"]
    yel = pal["yellow"]
    red = pal["red"]
    maple = pal["maple"]
    teal = pal["teal"]
    blue = pal["blue"]
    white = pal["white"]
    cream = pal["cream"]

    # 1) Ground Contact Shadows for Soban (upper-left) & Silk Cushion (lower-right)
    draw_ground_shadow(c, 3, 16, 19, 21, pal)
    draw_ground_shadow(c, 13, 25, 30, 30, pal)

    # 2) Upper-Left (x=2..19, y=4..20): Low Octagonal Korean Soban Divination Tray (호족반/소반)
    # Curved cabriole tiger-legs (*hojok*) & stretcher base underneath (x=5..16, y=14..20)
    c.hline(6, 15, 18, dwood[2])           # lower foot stretcher bar
    for lx, dir_x in ((5, -1), (16, 1)):
        c.vline(lx, 14, 18, wood[3] if lx == 5 else dwood[2])
        c.put(lx + dir_x, 19, dwood[1])    # outward-flared tiger paw foot
        c.put(lx, 19, wood[4] if lx == 5 else dwood[2])
    c.fill_rect(7, 15, 14, 16, dwood[1])   # carved openwork apron under tray

    # Octagonal 3/4 Raised-Rim Lacquered Tabletop (cx=10.5, cy=9.5, x=2..19, y=4..15)
    for y in range(4, 16):
        # Octagonal horizontal bevel cutouts at top & bottom rows
        cut = 4 if y in (4, 15) else (2 if y in (5, 14) else (1 if y in (6, 13) else 0))
        x0, x1 = 2 + cut, 19 - cut
        for x in range(x0, x1 + 1):
            if y == 4 or (x == x0 and y <= 9):
                col = fwood[3]             # sunlit top-left octagonal rim bevel
            elif y == 15 or x in (x0, x1):
                col = dwood[0]             # crisp darkwood outer edge
            elif y == 14:
                col = wood[4]              # front octagonal lip thickness
            elif y == 5 or x in (x0 + 1, x1 - 1):
                col = dwood[3] if y == 5 else wood[3]  # inner raised tray rim wall
            else:
                # Recessed warm rosewood lacquer tray surface
                col = wood[2] if (x + y) % 3 != 0 else dwood[3]
            c.put(x, y, col)

    # Scattered Brass Divination Coins (엽전) & White Rice Grains (점쌀) on Soban Tray!
    for cx, cy in ((8, 9), (11, 8), (13, 11), (9, 12)):
        c.fill_rect(cx, cy, cx + 1, cy + 1, cha[7])
        c.put(cx + 1, cy + 1, cha[5])
    # Tiny dark center hole hint on largest coin cluster
    c.put(11, 9, dwood[0])
    # Small heap & scattered pinch of white divination rice grains (x=6..8, y=7..8 and x=14..15, y=8..9)
    c.fill_rect(6, 7, 7, 8, white[6])
    c.put(8, 8, cream[5])
    c.put(14, 8, white[6])
    c.put(15, 9, cream[4])
    # Small handheld brass rattle bell resting on right edge of tray (x=15..16, y=11..12)
    c.put(15, 11, cha[7])
    c.put(16, 11, cha[5])
    c.put(16, 12, red[3])                  # red silk grip cord

    # 3) Lower-Right (x=13..29, y=16..28): Embroidered Crimson & Gold Silk Floor Cushion (비단 방석)
    # Plump rounded-square 3/4 silk cushion with puffed front wall & corner 오방색 tassels
    for y in range(16, 29):
        cut = 2 if y in (16, 28) else (1 if y in (17, 27) else 0)
        x0, x1 = 14 + cut, 29 - cut
        for x in range(x0, x1 + 1):
            if y == 28 or x in (x0, x1) and y >= 24:
                col = maple[0]             # deep crimson-ebony underside outline
            elif y == 16 or (x == x0 and y < 22):
                col = cha[6]               # golden silk cord piping along sunlit top-left seam
            elif y == 24:
                col = cha[7] if x < 26 else cha[5]  # front gold cord piping separating top & front puff
            elif y > 24:
                # Plump front cushion thickness wall (y=25..27)
                col = maple[2] if y == 25 else maple[1]
            else:
                # Sunlit crimson silk top face (y=17..23) with soft central tufted dip
                dx = x - 21.5
                dy = y - 20.0
                r2 = dx * dx + dy * dy * 1.4
                if r2 <= 2.2:
                    # Central embroidered golden peony/lotus rosette (ZERO text!)
                    col = cha[7] if (x == 21 and y == 20) else cha[6]
                elif r2 <= 6.0:
                    col = teal[4] if (int(dx + dy) % 2 == 0) else red[3]
                else:
                    col = red[4] if (x + y < 40) else (red[3] if x < 26 else red[2])
            c.put(x, y, col)

    # Four traditional Korean corner silk knot tassels (귀술) at cushion corners!
    for tx, ty, tcol in ((13, 18, teal[4]), (29, 18, blue[4]), (13, 26, cha[7]), (29, 26, cha[6])):
        c.put(tx, ty, cha[7])
        c.put(tx, ty + 1, tcol)

    return c


# =============================================================================
# Sprite Registry & Verification Pipeline
# =============================================================================

SpriteSpec = Tuple[str, Tuple[int, int], bool, Callable[[Palette], PixelCanvas], Dict[str, object]]

SPRITE_SPECS: List[SpriteSpec] = [
    (
        "oz-f18-in-wall-school",
        (48, 32),
        True,
        build_wall_school,
        {
            "id": "oz-f18-in-wall-school",
            "name": "봉쇄 고교 녹색 하단·회벽 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "wall",
                "seamless-h",
                "school",
                "classroom",
                "hallway",
                "structure",
            ],
            "description": "상단 크림색 회벽(교실 방송 스피커·무문자 원형 시계 실루엣)과 다크우드 허리몰딩, 한국 학교 특유의 차분한 세이지 그린 유성페인트 하단부 및 신발 자국 난 걸레받이를 갖춘 48x32 수평 심리스 내벽.",
        },
    ),
    (
        "oz-f18-in-wall-subway",
        (48, 32),
        True,
        build_wall_subway,
        {
            "id": "oz-f18-in-wall-subway",
            "name": "지하철 대합실 회백 타일·노선띠 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "wall",
                "seamless-h",
                "subway",
                "metro",
                "concourse",
                "structure",
            ],
            "description": "회백색 세라믹 지하철 타일 벽면 중앙에 무문자 청색·주황색 환승 노선 색띠와 원형 정차 노드, 상·하단 노출 강철 전선관 및 어두운 화강석 걸레받이를 두른 48x32 수평 심리스 대합실 내벽.",
        },
    ),
    (
        "oz-f18-in-wall-mart",
        (48, 32),
        True,
        build_wall_mart,
        {
            "id": "oz-f18-in-wall-mart",
            "name": "할인마트·약국 청결 패널 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "wall",
                "seamless-h",
                "mart",
                "pharmacy",
                "slatwall",
                "structure",
            ],
            "description": "오프화이트 상업용 슬랫월·모듈 청결 패널 상단과 에메랄드 그린·옐로 포인트 파시아 띠, 크롬 진열 후크 및 스테인리스 카트 범퍼 킥플레이트를 갖춘 48x32 수평 심리스 마트·약국 내벽.",
        },
    ),
    (
        "oz-f18-in-wall-police",
        (48, 32),
        True,
        build_wall_police,
        {
            "id": "oz-f18-in-wall-police",
            "name": "파출소·상황실 청회색 방음 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "wall",
                "seamless-h",
                "police",
                "substation",
                "acoustic",
                "structure",
            ],
            "description": "타공 청회색 흡음 상단 패널과 황동 방패 픽토그램 메달리온, 돌출 유기 황동 몰딩 아래 네이비 블루 웨인스코팅 하단부와 다크 슬레이트 걸레받이를 갖춘 48x32 수평 심리스 파출소·상황실 내벽.",
        },
    ),
    (
        "oz-f18-in-icu-curtain-bed",
        (48, 48),
        False,
        build_icu_curtain_bed,
        {
            "id": "oz-f18-in-icu-curtain-bed",
            "name": "중환자실 커튼 격리 병상",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "occult-zombie",
                "indoor",
                "hospital",
                "icu",
                "bed",
                "curtain",
                "quarantine",
                "tall-furniture",
            ],
            "description": "상단 U자 알루미늄 레일에 걸린 민트그레이 격리 커튼이 반쯤 둘러싼 중환자실 병상으로, 구겨지고 혈흔이 배어든 시트와 미약한 파형이 남은 어두운 환자 모니터, 식염수·혈장팩 폴대가 함께 배치된 기물.",
        },
    ),
    (
        "oz-f18-in-xray-lightboard",
        (48, 32),
        False,
        build_xray_lightboard,
        {
            "id": "oz-f18-in-xray-lightboard",
            "name": "폐병동 흉부 엑스레이 판독기",
            "type": "wall_mounted",
            "w": 3,
            "h": 2,
            "hang": True,
            "tags": [
                "occult-zombie",
                "indoor",
                "hospital",
                "xray",
                "lightboard",
                "radiograph",
                "wall-mounted",
                "hanging",
            ],
            "description": "깜빡이는 냉청색 형광 튜브 불빛 위에 감염 병변이 비치는 흉부 늑골·두개골·골절 전완부 엑스레이 필름 3장이 클립으로 고정된 무문자 벽걸이 판독기.",
        },
    ),
    (
        "oz-f18-in-vaccine-centrifuge-bench",
        (48, 32),
        False,
        build_vaccine_centrifuge_bench,
        {
            "id": "oz-f18-in-vaccine-centrifuge-bench",
            "name": "백신·혈청 원심분리 실험대",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "hospital",
                "pathology",
                "centrifuge",
                "microscope",
                "emerald-cross",
                "low-furniture",
            ],
            "description": "브러시드 스테인리스 병리 실험대 위에 소형 원심분리기, 쌍안 현미경, 청록·호박색 혈청 시험관 랙, 에메랄드 녹색 십자(적색 0픽셀) 백신 바이오 키트가 놓인 3/4 실험대.",
        },
    ),
    (
        "oz-f18-in-biohazard-autoclave",
        (32, 32),
        False,
        build_biohazard_autoclave,
        {
            "id": "oz-f18-in-biohazard-autoclave",
            "name": "감염 폐기물 고압 멸균기",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "hospital",
                "autopsy",
                "autoclave",
                "biohazard",
                "sterilizer",
                "low-furniture",
            ],
            "description": "상단 성형 핸드휠과 원형 압력 게이지를 갖춘 원통형 스테인리스 고압 증기 멸균기와 발페달식 황색 감염성 폐기물 수거통 세트.",
        },
    ),
    (
        "oz-f18-in-surgical-tray-cart",
        (32, 32),
        False,
        build_surgical_tray_cart,
        {
            "id": "oz-f18-in-surgical-tray-cart",
            "name": "방치된 수술 도구 트롤리",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "hospital",
                "autopsy",
                "surgical-cart",
                "scalpel",
                "trolley",
                "low-furniture",
            ],
            "description": "청록 수술포 위에 메스·겸자·곡반(농반)·혈흔 묻은 거즈·갈색 소독약 병이 놓인 2단 바퀴형 스테인리스 수술 도구 트롤리.",
        },
    ),
    (
        "oz-f18-in-spirit-bell-sword-rack",
        (32, 48),
        False,
        build_spirit_bell_sword_rack,
        {
            "id": "oz-f18-in-spirit-bell-sword-rack",
            "name": "무구 삼지창·신칼·방울 거치대",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": [
                "occult-zombie",
                "indoor",
                "shaman",
                "sanctum",
                "trident",
                "spirit-sword",
                "ritual-bells",
                "tall-furniture",
            ],
            "description": "조각된 흑단 무구 거치대에 북두칠성 별점이 새겨진 칠성검, 붉은 술 달린 철제 삼지창, 오방색 끈이 드리워진 유기 신령방울·신칼과 펼쳐진 무당 부채가 함께 거치된 신당 기물.",
        },
    ),
    (
        "oz-f18-in-gut-ritual-straw-mat",
        (64, 48),
        False,
        build_gut_ritual_straw_mat,
        {
            "id": "oz-f18-in-gut-ritual-straw-mat",
            "name": "신당 화문석 굿판 돗자리",
            "type": "ground_deco",
            "w": 4,
            "h": 3,
            "place": "ground",
            "tags": [
                "occult-zombie",
                "indoor",
                "shaman",
                "sanctum",
                "hwamunseok",
                "straw-mat",
                "ground-deco",
            ],
            "description": "왕골 직조 결 위에 전통 다홍·쪽빛 계단형 마름모 화문석 기하 문양을 수놓고 굿판 점사 엽전과 흰 점쌀이 흩뿌려진 보행 가능 바닥 돗자리.",
        },
    ),
    (
        "oz-f18-in-brass-candle-stand-pair",
        (32, 32),
        False,
        build_brass_candle_stand_pair,
        {
            "id": "oz-f18-in-brass-candle-stand-pair",
            "name": "신당 쌍학 유기 촛대 쌍",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "shaman",
                "sanctum",
                "candlestick",
                "brass",
                "ritual-candle",
                "low-furniture",
            ],
            "description": "날개 편 쌍학 줄기와 넓은 촛농 받침을 갖춘 전통 유기 촛대 한 쌍 위에 촛농이 흘러내리는 굵은 백초와 홍초가 타오르는 신당 촛대 세트.",
        },
    ),
    (
        "oz-f18-in-memorial-incense-table",
        (48, 32),
        False,
        build_memorial_incense_table,
        {
            "id": "oz-f18-in-memorial-incense-table",
            "name": "위패·향로 제사상",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "shaman",
                "sanctum",
                "altar",
                "incense-burner",
                "memorial",
                "low-furniture",
            ],
            "description": "귀솟음 옻칠 제사상과 붉은 비단 상보 위에 글자 없는 백목 위패틀, 연기가 피어오르는 삼족 유기 향로, 청자 화병의 백국화와 유기 제기가 정갈히 놓인 제사상.",
        },
    ),
    (
        "oz-f18-in-folding-curse-screen",
        (64, 32),
        False,
        build_folding_curse_screen,
        {
            "id": "oz-f18-in-folding-curse-screen",
            "name": "십장생·부적 6폭 병풍",
            "type": "tall_furniture",
            "w": 4,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "shaman",
                "sanctum",
                "folding-screen",
                "byeongpung",
                "talisman",
                "tall-furniture",
            ],
            "description": "소나무·단정학·청산·붉은 해·운문 십장생도가 그려진 지그재그 3/4 6폭 비단 병풍 위로 경첩과 화폭을 봉인한 무문자 주사 기하 부적들이 덕지덕지 붙은 신당 병풍.",
        },
    ),
    (
        "oz-f18-in-divination-coin-cushion",
        (32, 32),
        False,
        build_divination_coin_cushion,
        {
            "id": "oz-f18-in-divination-coin-cushion",
            "name": "점사 동전 소반과 비단 방석",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": [
                "occult-zombie",
                "indoor",
                "shaman",
                "sanctum",
                "soban",
                "divination",
                "silk-cushion",
                "low-furniture",
            ],
            "description": "점사 엽전과 점쌀·작은 방울이 흩어진 팔각 옻칠 호족반 옆에 금사 자수와 네 귀퉁이 귀술이 달린 다홍 비단 방석을 함께 배치한 점사 자리 세트.",
        },
    ),
]


def _verify_wall_horizontal_seam(canvas: PixelCanvas, sprite_id: str) -> None:
    """Ensure 48x32 indoor north walls have clean periodic continuity across x=47 -> x=0."""
    if (canvas.w, canvas.h) != (48, 32):
        raise RuntimeError(f"{sprite_id}: wall must be 48x32")
    sum_jump = 0.0
    for y in range(canvas.h):
        c_left = canvas.get(47, y)
        c_right = canvas.get(0, y)
        if c_left[3] != 255 or c_right[3] != 255:
            raise RuntimeError(f"{sprite_id}: transparent pixel on wall seam at y={y}")
        dr = c_left[0] - c_right[0]
        dg = c_left[1] - c_right[1]
        db = c_left[2] - c_right[2]
        sum_jump += math.sqrt(dr * dr + dg * dg + db * db)
    avg_jump = sum_jump / canvas.h
    if avg_jump > 135.0:
        raise RuntimeError(f"{sprite_id}: excessive horizontal seam jump avg={avg_jump:.1f}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V40 occult_zombie indoor walls, abandoned hospital & shaman sanctum props (15 Gold Standard sprites)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    args = parser.parse_args(argv)

    pal = load_ramps(args.palette)
    allowed_rgb = load_allowed_rgb(args.palette)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.meta_out.parent.mkdir(parents=True, exist_ok=True)

    meta_entries: List[Dict[str, object]] = []

    # Stage inside same filesystem parent directory so os.replace is strictly atomic (zero EXDEV)
    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v40_", dir=str(args.out_dir.parent)
    ) as tmp_dir:
        stage_dir = Path(tmp_dir)
        staged: List[Tuple[str, Path]] = []

        for sprite_id, expected_dim, full_opaque_wall, builder_fn, meta_dict in SPRITE_SPECS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )
            if full_opaque_wall:
                _verify_wall_horizontal_seam(canvas, sprite_id)

            # Enforce ZERO red/maple/brick pixels on medical cross / mart wall items
            if sprite_id in ("oz-f18-in-vaccine-centrifuge-bench", "oz-f18-in-wall-mart"):
                forbidden_red = set(pal["red"]) | set(pal["brick"]) | set(pal["maple"])
                for y in range(canvas.h):
                    for x in range(canvas.w):
                        if canvas.get(x, y) in forbidden_red:
                            raise RuntimeError(f"{sprite_id}: forbidden red pixel at ({x},{y})")

            stage_png = stage_dir / f"{sprite_id}.png"
            canvas.img.save(stage_png, format="PNG")

            report = verify_sprite(
                stage_png,
                allowed_rgb,
                forbid_pure_black=True,
            )
            if not report.ok:
                raise RuntimeError(f"{sprite_id} failed verify_sprite: {report.errors}")
            if (
                report.palette_violations != 0
                or report.alpha_violations != 0
                or report.pure_black_pixels != 0
            ):
                raise RuntimeError(
                    f"{sprite_id}: pv={report.palette_violations} "
                    f"av={report.alpha_violations} pb={report.pure_black_pixels}"
                )
            if full_opaque_wall and report.opaque_pixels != expected_dim[0] * expected_dim[1]:
                raise RuntimeError(
                    f"{sprite_id}: indoor wall must be 100% opaque "
                    f"({expected_dim[0] * expected_dim[1]} px), got {report.opaque_pixels}"
                )
            staged.append((sprite_id, stage_png))
            meta_entries.append(dict(meta_dict))

        stage_meta = stage_dir / "meta_v40.json"
        stage_meta.write_text(
            json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Atomically os.replace all 15 staged PNGs and meta_v40.json
        for sprite_id, stage_png in staged:
            dest_png = args.out_dir / f"{sprite_id}.png"
            os.replace(stage_png, dest_png)
            final_rep = verify_sprite(dest_png, allowed_rgb, forbid_pure_black=True)
            if not final_rep.ok:
                raise RuntimeError(f"{sprite_id} post-replace verify failed: {final_rep.errors}")
            fill_pct = 100.0 * final_rep.opaque_pixels / (final_rep.width * final_rep.height)
            print(
                f"[OK] {sprite_id}.png ({final_rep.width}x{final_rep.height}) "
                f"opaque={final_rep.opaque_pixels} ({fill_pct:.1f}%) "
                f"colors={final_rep.unique_colors} "
                f"pv={final_rep.palette_violations} av={final_rep.alpha_violations} "
                f"pb={final_rep.pure_black_pixels} sha256={final_rep.pixel_sha256[:16]}"
            )

        os.replace(stage_meta, args.meta_out)
        print(f"[OK] Atomically wrote metadata ({len(meta_entries)} entries) -> {args.meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
