#!/usr/bin/env python3
"""
Worker V27 — hunter_gate 3/4 Indoor Walls & Awakening Center Interior Props (12 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/hunter-gate.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - tiledata/hunter-gate/ogv2-w12/pieces/hg-in-wall-guild.png
  - tiledata/hunter-gate/ogv2-w12/pieces/hg-in-mana-orb-chamber.png
  - tiledata/hunter-gate/ogv2-w12/pieces/hg-in-reception-counter.png
  - tiledata/hunter-gate/ogv2-w12/pieces/hg-in-healing-pod.png

Sprites authored (16px grid, ZERO text/letters/numbers, ZERO red crosses):
  1.  hg-f18-in-wall-lab                  (3x2 = 48x32 px, structure)      — 각성센터 무균 스틸 내벽
  2.  hg-f18-in-wall-armory               (3x2 = 48x32 px, structure)      — 룬 병기고 티타늄 장갑 내벽
  3.  hg-f18-in-wall-auction              (3x2 = 48x32 px, structure)      — 성유물 경매장 흑단·금장 내벽
  4.  hg-f18-in-wall-clinic               (3x2 = 48x32 px, structure)      — 헌터 병동 항마 바이오 내벽
  5.  hg-f18-in-security-scanner-gate     (2x3 = 32x48 px, tall_furniture) — 마력 파장 보안 검색대
  6.  hg-f18-in-glass-partition           (3x2 = 48x32 px, low_furniture)  — 강화 마력유리 관측 격벽
  7.  hg-f18-in-rank-reader-monolith      (2x3 = 32x48 px, tall_furniture) — S급 마력 측정 크리스탈 단말기
  8.  hg-f18-in-awakening-capsule-row     (4x2 = 64x32 px, tall_furniture) — 마력 정밀 스캔 캡슐 세트
  9.  hg-f18-in-license-issue-desk        (3x2 = 48x32 px, low_furniture)  — 헌터 라이선스 발급 데스크
  10. hg-f18-in-waiting-bench-row         (3x1 = 48x16 px, low_furniture)  — 각성 대기실 가죽 벤치
  11. hg-f18-in-mana-output-screen        (3x2 = 48x32 px, wall_mounted)   — 마력 파형 분석 월 스크린 (hang=True)
  12. hg-f18-in-observer-control-console  (4x2 = 64x32 px, low_furniture)  — 측정관 통합 관제 콘솔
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

DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata/hunter-gate/ogv2-f180/pieces"
DEFAULT_META_PATH = REPO_ROOT / "tiledata/hunter-gate/ogv2-f180/meta_v27.json"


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
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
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

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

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


def draw_ground_shadow(
    c: PixelCanvas, x0: int, x1: int, y0: int, y1: int, pal: Palette
) -> None:
    """Crisp binary-alpha 2-tone rounded ground contact shadow matching hunter-gate w12 anchors."""
    pav = pal["pavement"]
    ink = pal["ink"]
    for y in range(y0, y1 + 1):
        inset = 2 if y in (y0, y1) else (1 if y == y1 - 1 else 0)
        for x in range(x0 + inset, x1 - inset + 1):
            is_rim = y == y1 or x in (x0 + inset, x1 - inset)
            c.put(x, y, pav[1] if is_rim else ink[0])


# =============================================================================
# 1. hg-f18-in-wall-lab (48x32, structure, 100% opaque, 48px seamless)
#    각성센터 무균 스틸 내벽 — sterile cleanroom steel & white polymer wall with
#    top ceiling soffit/conduit (y=0..5), recessed cyan LED light strip,
#    brushed steel dado rail, and dark slate踢脚 baseboard.
# =============================================================================


def build_wall_lab(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    steel = pal["steel"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    glass = pal["glass"]
    teal = pal["teal"]
    fol = pal["foliage"]
    pav = pal["pavement"]
    asp = pal["asphalt"]

    # 1) Top Ceiling Soffit & Brushed Cleanroom Conduit Duct (y=0..5, 16px periodic -> 48px seamless)
    for x in range(48):
        bx = x % 16
        pn = pnoise(x, 2, 48, 101)
        is_clamp = bx in (0, 15)
        c.put(x, 0, ink[0])
        if is_clamp:
            # Stainless conduit ring clamp straddling seam [47|0] seamlessly
            c.put(x, 1, white[6] if bx == 0 else steel[4])
            c.put(x, 2, steel[5] if bx == 0 else steel[3])
            c.put(x, 3, steel[2])
        else:
            # Cylindrical brushed platinum conduit pipe along ceiling soffit
            c.put(x, 1, white[5] if pn < 170 else cwhite[5])
            c.put(x, 2, cwhite[3] if bx not in (7, 8) else steel[5])
            c.put(x, 3, steel[3] if pn < 180 else steel[2])
        # Recessed dark-steel ceiling soffit lip & micro-vent groove
        c.put(x, 4, steel[2] if (bx % 4) != 2 else ink[1])
        c.put(x, 5, ink[0])

    # 2) Recessed Cyan LED Light Strip (y=6..8, continuous glowing strip across 48px)
    for x in range(48):
        bx = x % 16
        if bx == 0:
            # Crisp stainless LED diffuser divider rib
            c.put(x, 6, glass[4])
            c.put(x, 7, glass[5])
            c.put(x, 8, cwhite[4])
        else:
            c.put(x, 6, glass[5] if bx in (1, 14) else teal[5])
            c.put(x, 7, white[6] if 3 <= bx <= 12 else glass[6])
            c.put(x, 8, glass[6] if (x % 2 == 0) else cwhite[5])

    # 3) Sterile Cleanroom White Polymer Upper Wall Panels (y=9..18, 3 modular 16px bays)
    for y in range(9, 19):
        for x in range(48):
            bx = x % 16
            pn = pnoise(x, y, 48, 102)
            if bx == 0:
                col = white[6]  # sunlit left chamfer of polymer panel
            elif bx == 15:
                col = cwhite[1] if y >= 10 else cwhite[2]  # clean gasket seam -> wraps to bx=0
            elif y == 9:
                col = cwhite[5]  # cool cyan-white light wash under LED strip
            elif y == 18:
                col = cwhite[3]  # subtle crease above dado rail
            else:
                # Subtle diagonal cleanroom polymer sheen
                diag = (bx + y) % 11
                if diag in (0, 1) and 2 <= bx <= 13:
                    col = white[6]
                else:
                    col = white[5] if pn < 165 else (cwhite[5] if pn < 225 else cwhite[4])
            c.put(x, y, col)

    # Cleanroom Bay Technical Fixtures (strictly pictorial, centered inside each 16px bay, ZERO text/crosses)
    # Bay 0 (x=4..11, y=11..16): Flush Laminar-Flow Micro-Louver Vent + Emerald Bio-Ready LED
    c.stroke_rect(4, 11, 11, 16, cwhite[1])
    c.fill_rect(5, 12, 10, 15, cwhite[3])
    for ly in (12, 14):
        c.hline(5, 9, ly, steel[2])
    c.put(10, 12, fol[5])  # emerald ready indicator dot
    c.put(10, 13, teal[4])

    # Bay 1 (x=20..27, y=11..16): Sterile Pressure-Differential Circular Dial & Mana Sensor Node
    c.stroke_rect(21, 11, 26, 16, steel[3])
    c.fill_rect(22, 12, 25, 15, glass[6])
    c.put(22, 12, white[6])
    c.put(23, 13, teal[3])   # pictorial needle center
    c.put(24, 12, teal[4])   # pictorial needle tip
    c.put(24, 15, fol[5])    # green pressure-ok dot

    # Bay 2 (x=36..43, y=11..16): Dual Sterile Mana-Sampling Quick-Coupler Ports
    c.stroke_rect(36, 11, 43, 16, cwhite[1])
    c.fill_rect(37, 12, 42, 15, cwhite[4])
    for px_x, pcol in ((38, glass[5]), (41, teal[4])):
        c.put(px_x, 13, steel[1])
        c.put(px_x, 14, pcol)
        c.put(px_x, 12, white[6])

    # 4) Projecting 3/4 Brushed Steel Dado Rail (y=19..21, 48px seamless)
    for x in range(48):
        bx = x % 16
        gn = pnoise(x, 20, 48, 103)
        c.put(x, 19, white[6] if bx not in (15,) else steel[5])  # sunlit 3/4 top plane
        is_rivet = bx in (2, 13)
        c.put(x, 20, steel[6] if is_rivet else (steel[5] if gn < 160 else steel[4]))
        c.put(x, 21, steel[1] if bx != 15 else ink[0])

    # 5) Brushed Stainless Steel Lower Cleanroom Wainscot (y=22..27, 16px modular panels)
    for y in range(22, 28):
        for x in range(48):
            bx = x % 16
            gn = pnoise(x, y, 48, 104)
            if bx == 0:
                col = steel[6] if y < 27 else steel[5]
            elif bx == 15:
                col = steel[2]
            elif y == 22:
                col = steel[3]
            elif y == 27:
                col = steel[5]
            elif bx in (2, 13) and y in (23, 26):
                col = cwhite[2]
            else:
                # Subtle horizontal brushed steel grain
                col = cwhite[3] if (y % 2 == 0 and gn < 140) else (steel[5] if gn < 195 else steel[4])
            c.put(x, y, col)

    # 6) Dark Slate Coved Cleanroom踢脚 Baseboard (y=28..31, 48px seamless)
    for x in range(48):
        bx = x % 16
        c.put(x, 28, pav[3] if bx != 15 else pav[2])   # coved slate top lip
        c.put(x, 29, asp[2] if (x % 8) != 0 else asp[3])
        c.put(x, 30, asp[1] if bx != 15 else asp[0])
        c.put(x, 31, ink[0])

    return c


# =============================================================================
# 2. hg-f18-in-wall-armory (48x32, structure, 100% opaque, 48px seamless)
#    룬 병기고 티타늄 장갑 내벽 — gunmetal titanium bunker wall with riveted
#    blast-plate panels, glowing blue mana conduit channel, perforated
#    pegboard band, and heavy floor trim.
# =============================================================================


def build_wall_armory(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    ibushi = pal["ibushi"]
    asp = pal["asphalt"]
    blue = pal["blue"]
    navy = pal["navy"]
    glass = pal["glass"]
    teal = pal["teal"]
    white = pal["white"]
    ora = pal["orange"]

    # 1) Armored Titanium Bunker Structural I-Beam Header (y=0..5, 16px periodic)
    for x in range(48):
        bx = x % 16
        is_gusset = bx in (0, 1, 15)
        c.put(x, 0, kuro[0])
        if is_gusset:
            c.put(x, 1, steel[5] if bx == 0 else steel[3])
            c.put(x, 2, steel[4] if bx == 0 else steel[2])
            c.put(x, 3, steel[3] if bx == 0 else kuro[2])
            c.put(x, 4, kuro[1])
        else:
            c.put(x, 1, ibushi[4] if (bx % 4) != 0 else steel[5])
            c.put(x, 2, steel[2])
            c.put(x, 3, kuro[2] if bx not in (4, 11) else steel[5])  # structural hex bolts
            c.put(x, 4, kuro[1])
        c.put(x, 5, kuro[0])

    # 2) Riveted Gunmetal Titanium Blast-Plate Upper Panels (y=6..11, 3 seamless 16px armor plates)
    for y in range(6, 12):
        for x in range(48):
            bx = x % 16
            gn = pnoise(x, y, 48, 201)
            if bx == 15:
                col = kuro[0]  # deep vertical armor joint
            elif bx == 0:
                col = steel[5] if y < 11 else steel[3]  # left sunlit titanium bevel
            elif y == 6:
                col = ibushi[5] if bx < 14 else steel[4]  # top sunlit chamfer
            elif y == 11:
                col = kuro[1]  # bottom plate shadow
            elif bx in (2, 13) and y in (7, 10):
                col = steel[6]  # gleaming titanium corner rivets
            else:
                col = steel[3] if gn < 130 else (ibushi[3] if gn < 205 else kuro[3])
            c.put(x, y, col)

    # 3) Glowing Sapphire-Blue Mana Conduit Channel (y=12..15, clamped every 12px -> 48 % 12 == 0)
    for x in range(48):
        cx = x % 12
        is_collar = cx in (0, 11)
        c.put(x, 12, ink[0] if not is_collar else steel[2])
        if is_collar:
            # Heavy titanium pipe clamp collar straddling 12px intervals seamlessly
            c.put(x, 13, steel[6] if cx == 0 else steel[4])
            c.put(x, 14, steel[3] if cx == 0 else steel[1])
            c.put(x, 15, kuro[0])
        else:
            pulse = cx in (5, 6)
            c.put(x, 13, white[6] if pulse else glass[6])
            c.put(x, 14, blue[5] if pulse else blue[4])
            c.put(x, 15, navy[1] if cx not in (5, 6) else blue[2])

    # 4) Tactical Perforated Titanium Pegboard Band (y=16..25, 3 seamless 16px bays)
    for y in range(16, 26):
        for x in range(48):
            bx = x % 16
            if y == 16:
                col = steel[4] if bx != 15 else kuro[1]
            elif y == 25:
                col = kuro[1]
            elif bx == 0:
                col = steel[4]
            elif bx == 15:
                col = kuro[0]
            elif (bx % 2 == 0) and (y % 2 == 1):
                col = ink[0]  # crisp 2px-grid tactical pegboard perforation hole
            else:
                col = kuro[2] if ((bx + y) % 3 != 0) else asp[2]
            c.put(x, y, col)

    # Mounted Rune-Armory Gear Silhouettes Inside Pegboard Bays (away from x=0,47 seams, ZERO text)
    # Bay 0 (x=3..12, y=18..23): Horizontal Mana-Edged Tactical Combat Blade on Twin Pegs
    c.put(5, 18, steel[5])
    c.put(10, 18, steel[5])
    c.hline(3, 5, 20, navy[2])      # wrapped tactical hilt
    c.put(3, 20, ora[4])            # brass/gold pommel cap
    c.vline(6, 19, 21, steel[5])    # crossguard
    c.hline(7, 12, 20, white[6])    # razor titanium spine
    c.hline(7, 11, 21, glass[5])    # glowing cyan rune fuller
    c.put(13, 20, steel[6])         # blade point
    c.hline(4, 12, 22, ink[0])      # crisp cast shadow on pegboard

    # Bay 1 (x=19..28, y=18..23): Trio of Cylindrical Blue-Mana Cartridge Cells in Rack
    c.hline(19, 28, 21, steel[3])
    for mx in (20, 23, 26):
        c.hline(mx, mx + 1, 18, steel[5])
        c.hline(mx, mx + 1, 19, glass[6])
        c.hline(mx, mx + 1, 20, blue[4])
        c.hline(mx, mx + 1, 22, steel[2])
        c.hline(mx, mx + 1, 23, ink[0])

    # Bay 2 (x=35..44, y=18..23): Compact Armored Rune Gauntlet / Buckler Clasp
    c.stroke_rect(36, 18, 42, 23, kuro[0])
    c.fill_rect(37, 19, 41, 22, steel[4])
    c.hline(37, 41, 19, steel[6])
    c.put(39, 20, glass[6])         # central rune-core jewel
    c.put(39, 21, teal[4])

    # 5) Heavy Bunker Floor Trim & Bolted Kickplate (y=26..31, 48px seamless)
    for x in range(48):
        bx = x % 16
        c.put(x, 26, ibushi[6] if bx != 15 else steel[3])  # 3/4 projecting armor ledge
        c.put(x, 27, steel[3] if bx != 15 else kuro[1])
        # Subtle diagonal bunker kickplate ribs (period 4px -> 48 % 4 == 0 seamless)
        rib = ((x + 0) % 4) in (0, 1)
        c.put(x, 28, asp[3] if rib else kuro[2])
        c.put(x, 29, steel[5] if bx in (3, 12) else (asp[2] if rib else kuro[1]))
        c.put(x, 30, asp[1] if bx != 15 else kuro[0])
        c.put(x, 31, kuro[0])

    return c


# =============================================================================
# 3. hg-f18-in-wall-auction (48x32, structure, 100% opaque, 48px seamless)
#    성유물 경매장 흑단·금장 내벽 — luxury VIP hall wall with dark navy/royal
#    wainscoting, fluted stone pilasters, warm gold molding trim, and brass
#    wall sconce lighting.
# =============================================================================


def build_wall_auction(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    dwood = pal["darkwood"]
    wood = pal["wood"]
    navy = pal["navy"]
    kawara = pal["kawara"]
    stone = pal["stone"]
    white = pal["white"]
    cha = pal["cha"]
    ora = pal["orange"]

    # 1) Luxury Ebony & Gilded Dentil Crown Cornice (y=0..5, 24px / 3px periodic -> 48px seamless)
    for x in range(48):
        c.put(x, 0, dwood[0])
        c.put(x, 1, ora[5] if (x % 6) in (1, 2) else cha[7])  # gleaming gold cornice crown
        is_dentil = (x % 3) != 0
        c.put(x, 2, cha[6] if is_dentil else dwood[2])        # carved gilt dentils
        c.put(x, 3, dwood[2] if (x % 12) != 6 else ora[4])    # ebony frieze with gold rosette studs
        c.put(x, 4, cha[5] if (x % 2 == 0) else ora[3])       # lower gilt astragal bead
        c.put(x, 5, dwood[0])

    # 2) Fluted Stone Pilasters & Royal Navy Damask Upper Wall (y=6..17, 24px period -> 48px seamless)
    # Pilasters span bx in {22, 23, 0, 1, 2} -> wraps [46,47 | 0,1,2] and repeats at [22,23,24,25,26]!
    for y in range(6, 18):
        for x in range(48):
            bx = x % 24
            pn = pnoise(x, y, 48, 301)
            if bx in (22, 23, 0, 1, 2):
                # 5px Fluted Pale Alabaster-Stone Pilaster with Gilded Capital & Base
                if y == 6:
                    col = ora[5] if bx in (22, 0, 2) else cha[6]
                elif y == 7:
                    col = cha[5] if bx != 1 else ora[3]
                elif y == 16:
                    col = cha[6] if bx != 2 else cha[4]
                elif y == 17:
                    col = ora[3] if bx != 2 else dwood[1]
                else:
                    # Fluted stone shaft: 3 sunlit ridges (22, 0, 2) & 2 carved flute grooves (23, 1)
                    if bx == 22:
                        col = stone[6]
                    elif bx == 23:
                        col = stone[2]
                    elif bx == 0:
                        col = white[5] if pn < 180 else stone[6]
                    elif bx == 1:
                        col = stone[2]
                    else:
                        col = stone[4]
            elif bx == 3:
                col = navy[0]  # crisp cast shadow to the right of pilaster
            elif bx in (4, 20) and 7 <= y <= 16:
                col = cha[6] if bx == 4 else cha[4]  # vertical gold molding frame
            elif y in (7, 16) and 4 <= bx <= 20:
                col = cha[7] if y == 7 else cha[4]   # horizontal gold molding frame
            else:
                # Rich royal-navy VIP damask silk panel (bx=5..19, y=8..15)
                damask = ((bx - 5 + y) % 4 == 0) and ((bx - 5 - y) % 4 == 0)
                col = navy[3] if damask else (navy[2] if pn < 155 else kawara[1])
            c.put(x, y, col)

    # Twin Warm Brass & Crystal VIP Wall Sconces Centered at x=12 and x=36 (bx=12, y=8..15)
    for scx in (12, 36):
        # Soft warm champagne-gold illumination halo on royal-navy damask
        for dy in range(-2, 3):
            for dx in range(-3, 4):
                d2 = dx * dx + dy * dy
                if 2 <= d2 <= 9:
                    px_x, px_y = scx + dx, 10 + dy
                    if 8 <= px_y <= 14 and (dx + dy) % 2 == 0:
                        c.put(px_x, px_y, kawara[3] if d2 > 4 else cha[5])
        # Gilded brass shield backplate (x=scx-1..scx+1, y=10..14)
        c.fill_rect(scx - 1, 11, scx + 1, 14, cha[5])
        c.put(scx, 11, ora[5])
        c.put(scx, 14, dwood[1])
        # Twin curved brass sconce arms & glowing warm crystal globes (scx-2, scx+2)
        c.hline(scx - 2, scx + 2, 12, cha[6])
        c.hline(scx - 1, scx + 1, 13, ora[3])
        for lx in (scx - 2, scx + 2):
            c.put(lx, 11, ora[4])     # brass cup
            c.put(lx, 10, white[6])   # bright crystal lamp core
            c.put(lx, 9, ora[5])      # warm golden lamp crown

    # 3) Projecting Ebony & Burnished Gold Dado Rail (y=18..20, 48px seamless)
    for x in range(48):
        c.put(x, 18, ora[5] if (x % 12) not in (11,) else cha[6])  # 3/4 sunlit gold cap
        c.put(x, 19, cha[5] if (x % 6) == 3 else dwood[3])         # ebony rail with brass studs
        c.put(x, 20, dwood[0])

    # 4) Ebony & Royal-Navy Gold-Trimmed Wainscoting (y=21..28, 4 coffers x 12px = 48px seamless)
    for y in range(21, 29):
        for x in range(48):
            cx = x % 12
            gn = pnoise(x, y, 48, 302)
            if cx == 0:
                col = wood[3]  # left ebony stile chamfer
            elif cx == 11:
                col = dwood[0]  # right ebony stile crease -> wraps to cx=0
            elif cx in (1, 10) or y in (21, 28):
                col = dwood[2] if y < 28 else dwood[1]
            elif cx == 2 or y == 22:
                col = cha[6] if y == 22 else ora[4]  # sunlit inner gold coffer fillet
            elif cx == 9 or y == 27:
                col = cha[3]  # shaded inner gold coffer fillet
            else:
                # Deep royal-navy & ebony lacquered coffer center (cx=3..8, y=23..26)
                col = navy[2] if (cx == 3 and y == 23) else (navy[1] if gn < 165 else navy[0])
            c.put(x, y, col)

    # 5) Polished Ebony & Brass Plinth Baseboard (y=29..31, 48px seamless)
    for x in range(48):
        c.put(x, 29, cha[6] if (x % 12) != 11 else cha[4])
        c.put(x, 30, dwood[2] if (x % 12) != 0 else dwood[3])
        c.put(x, 31, dwood[0])

    return c


# =============================================================================
# 4. hg-f18-in-wall-clinic (48x32, structure, 100% opaque, 48px seamless)
#    헌터 병동 항마 바이오 내벽 — hospital ward wall with clean ivory-mint
#    upper panels, emerald-teal bio-mana bumper rail (ZERO red, ZERO crosses),
#    and sterile baseboard.
# =============================================================================


def build_wall_clinic(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    steel = pal["steel"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    teal = pal["teal"]
    fol = pal["foliage"]
    moss = pal["moss"]
    midori = pal["midori"]
    glass = pal["glass"]

    # 1) Sterile Anti-Mana HEPA Filtration Ceiling Soffit (y=0..5, 8px/16px periodic -> 48px seamless)
    for x in range(48):
        bx = x % 16
        c.put(x, 0, teal[0])
        c.put(x, 1, white[6] if bx != 15 else cwhite[4])
        c.put(x, 2, cwhite[4] if bx != 15 else cwhite[2])
        # Recessed bio-mana purification louver band (y=3..4)
        is_vent = (x % 8) in (2, 3, 4, 5)
        c.put(x, 3, fol[6] if is_vent else teal[1])
        c.put(x, 4, teal[4] if is_vent else teal[0])
        c.put(x, 5, cwhite[3])

    # 2) Clean Ivory-Mint Antibacterial Upper Panels (y=6..16, 3 modular 16px bays)
    for y in range(6, 17):
        for x in range(48):
            bx = x % 16
            pn = pnoise(x, y, 48, 401)
            if bx == 0:
                col = white[6]
            elif bx == 15:
                col = cwhite[3] if y >= 8 else teal[5]  # subtle hygienic silicone seam
            elif y == 6:
                col = midori[7]
            elif y == 7:
                col = teal[5]  # crisp aqua-mint hygienic accent band
            elif y == 16:
                col = cwhite[4]
            else:
                # Luminous clean ivory-mint ward panels (cream + midori[7] + white[6])
                if (bx + y) % 10 == 0 and 2 <= bx <= 13:
                    col = white[6]
                else:
                    col = cream[6] if pn < 155 else (midori[7] if pn < 215 else white[5])
            c.put(x, y, col)

    # Ward Bio-Mana Fixtures Inside Upper Bays (ZERO red anywhere, ZERO cross shapes!)
    # Bay 0 (x=5..10, y=10..14): Dual Sterile Oxygen / Bio-Mana Quick-Connect Capsule Ports
    c.stroke_rect(5, 10, 10, 14, cwhite[2])
    c.fill_rect(6, 11, 9, 13, white[6])
    c.vline(6, 11, 13, teal[4])
    c.put(6, 11, teal[5])
    c.vline(9, 11, 13, fol[4])
    c.put(9, 11, fol[6])

    # Bay 1 (x=20..27, y=9..15): Bio-Mana Botanical Droplet/Leaf Ward Medallion (circular + diagonal leaf)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            r2 = dx * dx + dy * dy
            px_x, px_y = 24 + dx, 12 + dy
            if 4 <= r2 <= 6:
                c.put(px_x, px_y, teal[4] if dy >= 0 else teal[5])
            elif r2 < 4:
                c.put(px_x, px_y, white[6])
    # Diagonal sprout/droplet curve inside medallion (explicitly asymmetric diagonal, NOT a cross)
    c.put(23, 13, fol[4])
    c.put(24, 12, fol[5])
    c.put(25, 11, fol[6])
    c.put(24, 13, teal[5])

    # Bay 2 (x=37..42, y=10..14): Bedside Bio-Telemetry Dock & Emerald Ready Lamp
    c.stroke_rect(37, 10, 42, 14, cwhite[2])
    c.fill_rect(38, 11, 41, 13, teal[1])
    c.hline(38, 40, 12, fol[6])  # horizontal bio-wave trace
    c.put(41, 11, glass[6])

    # 3) Projecting 3/4 Emerald-Teal Bio-Mana Bumper & Handrail (y=17..21, ZERO red, 48px seamless)
    for x in range(48):
        bx = x % 16
        is_bracket = bx in (0, 15)
        c.put(x, 17, white[6] if not is_bracket else steel[6])  # sunlit 3/4 top handrail surface
        if is_bracket:
            # Brushed stainless bumper mounting collar straddling 16px seams
            c.put(x, 18, steel[5] if bx == 0 else steel[3])
            c.put(x, 19, teal[5] if bx == 0 else teal[3])
            c.put(x, 20, steel[3] if bx == 0 else steel[2])
        else:
            c.put(x, 18, teal[4] if (x % 4) != 2 else fol[5])
            c.put(x, 19, fol[6] if (bx % 2 == 0) else teal[5])  # glowing emerald-teal bio-mana core strip
            c.put(x, 20, fol[3] if bx < 14 else teal[2])
        c.put(x, 21, teal[0])

    # 4) Hygienic Pale-Mint Lower Ward Dado Panels (y=22..28, 16px seamless)
    for y in range(22, 29):
        for x in range(48):
            bx = x % 16
            if bx == 0:
                col = white[6]
            elif bx == 15:
                col = moss[5]
            elif y == 22:
                col = moss[4]
            elif y == 28:
                col = white[5]
            elif bx in (4, 8, 12):
                # Clean hygienic vertical sanitary panel flutes
                col = cwhite[4] if y < 27 else midori[6]
            else:
                col = midori[7] if y < 26 else midori[6]
            c.put(x, y, col)

    # 5) Sterile Coved Hospital Baseboard (y=29..31, 48px seamless)
    for x in range(48):
        bx = x % 16
        c.put(x, 29, steel[5] if bx != 15 else steel[3])
        c.put(x, 30, teal[1] if (x % 8) != 0 else steel[2])
        c.put(x, 31, ink[0])

    return c


# =============================================================================
# 5. hg-f18-in-security-scanner-gate (32x48, tall_furniture)
#    마력 파장 보안 검색대 — sleek dual-pillar airport-style hunter security
#    scanner arch in 3/4 view with glowing cyan mana-sensor bars and green
#    clearance indicator lights (ZERO text).
# =============================================================================


def build_security_scanner_gate(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 48)
    ink = pal["ink"]
    steel = pal["steel"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    navy = pal["navy"]
    glass = pal["glass"]
    teal = pal["teal"]
    blue = pal["blue"]
    fol = pal["foliage"]
    green = pal["green"]
    asp = pal["asphalt"]

    # 1) Ground Contact Shadow & Walk-Through Anti-Static Threshold Mat (y=36..46)
    draw_ground_shadow(c, 2, 29, 41, 46, pal)

    # Beveled dark-rubber & brushed-steel walk-through floor ramp between pillars (x=7..24, y=36..43)
    c.stroke_rect(7, 36, 24, 43, ink[0])
    for y in range(37, 43):
        for x in range(8, 24):
            if y == 37:
                col = steel[4]
            elif y == 42:
                col = steel[3]  # front ramp bevel
            elif x in (9, 22):
                col = teal[4] if y % 2 == 0 else glass[5]  # glowing cyan lane guide strips
            else:
                col = asp[2] if (y % 2 == 0) else asp[1]
            c.put(x, y, col)

    # 2) Top 3/4 Overhead Scanner Arch Bridge (x=2..29, y=2..13)
    # Chamfered 3/4 top deck plane (y=2..7 -> generous visible top roof of scanner gantry!)
    c.hline(4, 27, 2, ink[0])
    c.put(3, 3, ink[0])
    c.put(28, 3, ink[0])
    for y in range(3, 8):
        x0 = 4 if y == 3 else 3
        x1 = 27 if y == 3 else 28
        for x in range(x0, x1 + 1):
            if y == 3:
                col = white[6]
            elif y == 7:
                col = white[6] if x < 26 else cwhite[4]  # bright front top edge bevel
            elif 11 <= x <= 20 and y in (4, 5):
                # Recessed top mana-coil heat-sink louver module
                col = teal[4] if (x % 2 == 0) else navy[2]
            else:
                col = cwhite[5] if x < 18 else cwhite[4]
            c.put(x, y, col)
    c.vline(2, 4, 12, ink[0])
    c.vline(29, 4, 12, ink[0])

    # Overhead Front Fascia with Green Clearance Indicator Lights & Mana-Shield Pictogram (y=8..12)
    c.fill_rect(3, 8, 28, 12, navy[1])
    c.hline(3, 28, 8, steel[5])
    c.hline(3, 28, 12, ink[0])
    # Left & Right Green Clearance Indicator Light Bars (x=5..9 and x=22..26, y=9..10)
    for lx0, lx1 in ((5, 9), (22, 26)):
        c.fill_rect(lx0, 9, lx1, 10, fol[5])
        c.hline(lx0 + 1, lx1 - 1, 9, fol[6])
        c.put(lx0 + 1, 9, white[6])  # bright clearance LED specular
        c.hline(lx0, lx1, 11, green[2])

    # Central Pictorial Diamond-Wave Emblem (x=14..17, y=9..11 — ZERO letters!)
    c.fill_rect(14, 9, 17, 11, glass[5])
    c.put(15, 9, white[6])
    c.put(16, 10, teal[5])
    c.put(14, 11, blue[3])
    c.put(17, 11, blue[3])

    # Underside soffit of arch ceiling visible in 3/4 view (x=10..21, y=13..14)
    c.hline(10, 21, 13, steel[2])
    c.hline(11, 20, 14, glass[5])  # overhead down-firing cyan scan bar

    # 3) Dual Sleek 3/4 Vertical Scanner Pillars (y=12..43)
    # Left Pillar (x=3..10, y=12..43): front polymer armor (x=4..8) + glowing inner cyan sensor bar (x=9..10)
    c.vline(3, 12, 42, ink[0])
    c.vline(10, 13, 41, ink[1])
    for y in range(13, 42):
        c.put(4, y, white[6] if y < 38 else steel[5])          # sunlit left outer chamfer
        c.put(5, y, cwhite[5] if (y % 7) != 0 else steel[3])   # clean polymer shell with panel seams
        c.put(6, y, cwhite[4] if (y % 7) != 0 else steel[3])
        c.put(7, y, navy[2] if 16 <= y <= 37 else steel[4])    # dark-navy recessed sensor trim
        c.put(8, y, steel[2])
        # Glowing vertical cyan mana-sensor bar along inner jamb (x=9)
        if 15 <= y <= 38:
            is_node = (y % 4) == 0
            c.put(9, y, white[6] if is_node else glass[6])
            c.put(10, y, teal[5] if is_node else glass[4])
        else:
            c.put(9, y, steel[3])
    # Left pillar flared steel foot boot (x=2..10, y=40..44)
    c.stroke_rect(2, 40, 10, 44, ink[0])
    c.hline(3, 9, 41, steel[5])
    c.hline(3, 9, 42, steel[3])
    c.hline(3, 9, 43, steel[1])
    c.put(5, 16, fol[6])  # side pillar green clearance pip

    # Right Pillar (x=21..28, y=12..43): visible 3/4 inner sensor cheek (x=21..23) + front armor (x=24..27)
    c.vline(21, 13, 41, ink[1])
    c.vline(28, 12, 42, ink[0])
    for y in range(13, 42):
        # Inner 3/4 side wall of right pillar facing left/viewer with glowing cyan sensor bar!
        if 15 <= y <= 38:
            is_node = (y % 4) == 0
            c.put(21, y, teal[5] if is_node else glass[4])
            c.put(22, y, white[6] if is_node else glass[6])
        else:
            c.put(22, y, steel[3])
        c.put(23, y, steel[2])
        c.put(24, y, navy[2] if 16 <= y <= 37 else steel[4])
        c.put(25, y, cwhite[4] if (y % 7) != 0 else steel[3])
        c.put(26, y, cwhite[3] if (y % 7) != 0 else steel[2])
        c.put(27, y, steel[3])                                  # shaded right outer bevel
    # Right pillar flared steel foot boot (x=21..29, y=40..44)
    c.stroke_rect(21, 40, 29, 44, ink[0])
    c.hline(22, 28, 41, steel[4])
    c.hline(22, 28, 42, steel[2])
    c.hline(22, 28, 43, steel[1])
    c.put(25, 16, fol[5])  # right pillar green clearance pip

    # Subtle active mana-scan resonance nodes across walkthrough air-gap (binary alpha crisp pixels!)
    for sy in (20, 28, 34):
        c.put(11, sy, glass[5])
        c.put(20, sy, glass[5])

    return c


# =============================================================================
# 6. hg-f18-in-glass-partition (48x32, low_furniture)
#    강화 마력유리 관측 격벽 — framed reinforced blue-tinted safety glass room
#    divider on brushed steel stanchions with visible top rail plane.
# =============================================================================


def build_glass_partition(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    steel = pal["steel"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    glass = pal["glass"]
    teal = pal["teal"]
    blue = pal["blue"]
    navy = pal["navy"]

    # 1) Ground Contact Shadow Under Stanchion Feet & Partition Span (y=26..30)
    draw_ground_shadow(c, 2, 45, 27, 30, pal)

    # 2) Prominent 3/4 Horizontal Brushed-Steel Top Rail Plane (x=2..45, y=4..9)
    c.hline(3, 44, 4, ink[0])
    for y in range(5, 8):
        for x in range(3, 45):
            if y == 5:
                col = white[6] if (x % 14) != 0 else cwhite[4]
            elif y == 6:
                col = cwhite[5] if x not in (23, 24) else steel[4]
            else:
                col = white[6]  # bright front bullnose bevel of 3/4 top rail
            c.put(x, y, col)
    # Recessed cyan mana-seal indicator pips on top rail plane
    for mx in (13, 34):
        c.hline(mx, mx + 1, 6, teal[5])
    c.vline(2, 5, 27, ink[0])
    c.vline(45, 5, 27, ink[0])
    c.hline(3, 44, 8, steel[3])   # front vertical fascia of top rail
    c.hline(3, 44, 9, ink[0])     # crisp overhang shadow under top rail

    # 3) Twin Reinforced Blue-Tinted Mana Safety Glass Bays (x=6..22 and x=25..41, y=10..23)
    for gx0, gx1 in ((6, 22), (25, 41)):
        for y in range(10, 24):
            for x in range(gx0, gx1 + 1):
                # Dark rubber/mana glazing gasket around glass perimeter
                if x in (gx0, gx1) or y == 10:
                    col = glass[1]
                elif y == 23:
                    col = glass[6]  # sunlit bottom bevel of inner glass pocket
                else:
                    # Diagonal multi-band safety glass specular reflection streaks
                    d = (x - gx0) + (y - 10)
                    if d in (5, 6, 15):
                        col = white[6] if d == 5 else glass[6]
                    elif d in (7, 16):
                        col = glass[5]
                    elif y == 16:
                        # Subtle horizontal embedded mana-reinforcement filament
                        col = teal[5] if (x % 2 == 0) else glass[5]
                    elif y < 15:
                        col = glass[4] if ((x + y) % 3 != 0) else blue[4]
                    else:
                        col = glass[3] if ((x + y) % 4 != 0) else glass[4]
                c.put(x, y, col)
        # Corner titanium spider-clamp brackets inside each reinforced glass pane
        for cx, cy in ((gx0 + 1, 11), (gx1 - 1, 11), (gx0 + 1, 22), (gx1 - 1, 22)):
            c.put(cx, cy, steel[6])

    # 4) Vertical Brushed-Steel Stanchion Posts (Left x=3..5, Center x=23..24, Right x=42..44)
    for y in range(9, 26):
        # Left stanchion
        c.put(3, y, white[6] if y < 24 else steel[5])
        c.put(4, y, steel[5])
        c.put(5, y, steel[2])
        # Center mullion post
        c.put(23, y, steel[6] if y != 16 else teal[5])
        c.put(24, y, steel[3] if y != 16 else glass[4])
        # Right stanchion
        c.put(42, y, steel[5])
        c.put(43, y, steel[4])
        c.put(44, y, steel[2])

    # 5) Lower Brushed-Steel Bottom Frame Rail (x=5..42, y=24..26) & Heavy Flared Stanchion Feet
    c.hline(5, 42, 24, steel[6])  # 3/4 sunlit top edge of bottom sill rail
    c.hline(5, 42, 25, steel[4])
    c.hline(5, 42, 26, ink[0])

    # Three flared steel floor foot-plates at Left (x=1..7), Center (x=21..26), Right (x=40..46)
    for fx0, fx1 in ((1, 7), (21, 26), (40, 46)):
        c.stroke_rect(fx0, 26, fx1, 29, ink[0])
        c.hline(fx0 + 1, fx1 - 1, 27, steel[5])
        c.hline(fx0 + 1, fx1 - 1, 28, navy[1])

    return c


# =============================================================================
# 7. hg-f18-in-rank-reader-monolith (32x48, tall_furniture)
#    S급 마력 측정 크리스탈 단말기 — sleek dark-steel column cradling a glowing
#    multi-faceted violet-cyan mana sphere where hunters place their hand,
#    plus holographic waveform bar display (ZERO text/letters).
# =============================================================================


def build_rank_reader_monolith(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 48)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    navy = pal["navy"]
    blue = pal["blue"]
    glass = pal["glass"]
    teal = pal["teal"]
    pink = pal["pink"]
    red = pal["red"]
    ora = pal["orange"]
    cha = pal["cha"]

    # 1) Ground Contact Shadow & Stepped 3/4 Octagonal Monolith Dais (y=35..46)
    draw_ground_shadow(c, 2, 29, 41, 46, pal)

    # Octagonal 3/4 stepped platform base (x=3..28, y=35..44)
    for y in range(35, 45):
        inset = 3 if y == 35 else (2 if y in (36, 44) else (1 if y in (37, 43) else 0))
        x0, x1 = 3 + inset, 28 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (35, 44):
                col = ink[0]
            elif y in (36, 37):
                # 3/4 sunlit platinum-steel dais deck with glowing cyan conduit ring
                col = teal[5] if (y == 37 and 7 <= x <= 24) else (white[5] if x < 16 else cwhite[4])
            elif y == 38:
                col = white[6] if 7 <= x <= 24 else steel[5]
            elif y == 40 and 6 <= x <= 25:
                col = glass[5] if (x % 2 == 0) else teal[4]  # base step mana accent strip
            else:
                col = navy[1] if x > 18 else (steel[3] if x < 12 else navy[2])
            c.put(x, y, col)

    # 2) Sleek Dark-Steel & Navy Monolith Pedestal Column (x=7..24, y=21..37)
    c.stroke_rect(7, 22, 24, 37, ink[0])
    for y in range(23, 37):
        for x in range(8, 24):
            if x == 8:
                col = steel[5]  # sunlit left titanium bevel
            elif x == 9:
                col = steel[4]
            elif x == 23:
                col = kuro[1]   # shaded right titanium bevel
            elif x == 22:
                col = steel[2]
            else:
                col = navy[1] if ((x + y) % 5 != 0) else kuro[2]
            c.put(x, y, col)

    # 3) Ergonomic 3/4 Slanted Hand-Placement Sensor Pad at Front of Cradle (x=8..23, y=20..25)
    c.stroke_rect(8, 20, 23, 25, ink[0])
    c.fill_rect(9, 21, 22, 24, navy[0])
    c.hline(9, 22, 20, cwhite[5])  # sunlit top bezel of slanted sensor deck
    c.hline(9, 22, 24, steel[5])   # front bullnose lip
    # Glowing geometric palm-resonance ring on sensor deck (pictorial concentric diamond/oval, ZERO text)
    c.hline(13, 18, 21, teal[5])
    c.hline(12, 19, 22, glass[6])
    c.put(15, 22, white[6])
    c.put(16, 22, pink[4])
    c.hline(13, 18, 23, teal[4])

    # 4) Holographic Waveform & S-Rank Spectrum Bar Display Panel on Column Front (x=10..21, y=27..35)
    # Plus projecting floating holo-wing visor extending slightly to right (x=21..28, y=25..33)
    c.stroke_rect(10, 27, 21, 35, ink[0])
    c.fill_rect(11, 28, 20, 34, kuro[0])
    # Ascending multi-rank mana bar graph inside front column display (ZERO letters/digits!)
    bar_specs = [
        (12, 33, 34, teal[4]),
        (14, 32, 34, glass[6]),
        (16, 30, 34, blue[5]),
        (18, 29, 34, pink[4]),
        (19, 28, 34, ora[5]),  # S-rank golden peak bar!
    ]
    for bx, by0, by1, bcol in bar_specs:
        c.vline(bx, by0, by1, bcol)
        c.put(bx, by0, white[6] if bcol == ora[5] else bcol)

    # Floating Side Holographic Waveform Visor Wing (x=22..29, y=24..32)
    c.stroke_rect(22, 24, 29, 32, blue[3])
    c.fill_rect(23, 25, 28, 31, navy[0])
    c.hline(23, 28, 24, glass[6])  # glowing holo top bar
    c.hline(23, 28, 31, teal[3])   # glowing holo bottom bar
    # Connected cyan-gold resonance waveform trace inside holo visor (ZERO text)
    holo_pts = [(23, 29), (24, 28), (25, 26), (26, 29), (27, 27), (28, 28)]
    for i in range(len(holo_pts) - 1):
        c.line(holo_pts[i][0], holo_pts[i][1], holo_pts[i + 1][0], holo_pts[i + 1][1], glass[6])
    c.put(25, 26, ora[5])
    c.put(27, 27, white[6])

    # 5) Four-Prong Titanium Claw Calyx Cradling the Mana Sphere (x=5..26, y=14..21)
    # Left claw prong (x=5..8, y=14..20) & Right claw prong (x=23..26, y=14..20)
    for lx, rx, cy in ((5, 26, 15), (5, 26, 16), (6, 25, 17), (6, 25, 18), (7, 24, 19), (8, 23, 20)):
        c.put(lx, cy, ink[0])
        c.put(lx + 1, cy, white[6] if cy <= 16 else steel[5])
        c.put(rx, cy, ink[0])
        c.put(rx - 1, cy, steel[4] if cy <= 16 else steel[3])
    c.put(6, 14, glass[6])   # left prong tip emitter
    c.put(25, 14, pink[4])   # right prong tip emitter

    # 6) Iconic Glowing Multi-Faceted Violet-Cyan S-Rank Mana Crystal Sphere (cx=15.5, cy=11.5, r=8.8)
    cx, cy = 15.5, 11.5
    for y in range(2, 21):
        for x in range(6, 26):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r > 8.9:
                continue
            if r >= 7.8:
                # Crisp dark indigo-plum crystal contour (non-black!)
                col = navy[0] if dx <= 0 else red[0]
            else:
                # Faceted polygonal crystal planes combining cyan-sapphire & violet-amethyst swirl!
                facet = int((dx + 9) // 3) + int((dy + 9) // 3)
                swirl = dx * 0.65 + dy * 0.75
                if r < 2.3:
                    col = white[6]  # dazzling awakening mana core
                elif r < 4.2:
                    col = glass[6] if (facet % 2 == 0) else pink[4]
                elif dx < -2.2 and dy < -2.0 and r < 6.8:
                    # Sharp upper-left faceted crystal specular reflection
                    col = white[6] if r < 5.6 else glass[6]
                elif swirl < -1.2:
                    col = glass[5] if (facet % 2 == 0) else teal[5]
                elif swirl < 1.8:
                    col = pink[3] if (facet % 2 == 0) else blue[4]
                else:
                    col = pink[2] if (facet % 2 == 0) else navy[3]
            c.put(x, y, col)

    # Subtle ambient floating mana-spark motes around crystal sphere (1x1 crisp binary-alpha pixels)
    for mx, my, mcol in ((4, 9, glass[6]), (6, 4, pink[4]), (25, 5, glass[5]), (27, 10, ora[5])):
        c.put(mx, my, mcol)

    return c


# =============================================================================
# 8. hg-f18-in-awakening-capsule-row (64x32, tall_furniture)
#    마력 정밀 스캔 캡슐 세트 — twin cylindrical vertical/angled bio-mana
#    diagnostic pods with glowing cyan glass canopies, steel housing tops,
#    and floor cable manifold.
# =============================================================================


def _draw_diagnostic_pod(c: PixelCanvas, ox: int, pod_idx: int, pal: Palette) -> None:
    """Draw one 25px-wide (ox..ox+24, y=2..28) 3/4 cylindrical bio-mana diagnostic capsule."""
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    navy = pal["navy"]
    glass = pal["glass"]
    teal = pal["teal"]
    blue = pal["blue"]
    fol = pal["foliage"]

    # 1) 3/4 Elliptical Brushed-Steel & White Polymer Top Housing Cap (y=2..9 -> 8px visible top dome!)
    for y in range(2, 10):
        inset = 5 if y == 2 else (3 if y == 3 else (1 if y in (4, 9) else 0))
        x0, x1 = ox + inset, ox + 24 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 2:
                col = ink[0]
            elif y == 9:
                col = steel[1]  # crisp lip above glass canopy
            elif y == 8:
                col = white[6] if x < ox + 19 else cwhite[4]  # sunlit front crown rim
            elif ox + 8 <= x <= ox + 16 and 4 <= y <= 6:
                # Recessed circular top mana-scanner turbine emitter ring
                if x in (ox + 8, ox + 16) or y in (4, 6):
                    col = steel[2]
                else:
                    col = white[6] if x == ox + 11 else glass[6]
            else:
                col = white[6] if (x - ox + y < 14) else (cwhite[5] if x < ox + 17 else steel[5])
            c.put(x, y, col)
    # Status indicator LEDs on front top collar (y=8)
    c.put(ox + 5, 8, fol[6])
    c.put(ox + 19, 8, teal[5] if pod_idx == 0 else fol[5])

    # 2) Cylindrical Glowing Cyan Glass Canopy & Bio-Scan Chamber (y=10..21)
    for y in range(10, 22):
        c.put(ox, y, ink[0])
        c.put(ox + 24, y, ink[0])
        # Brushed steel side structural struts (ox+1..ox+3 and ox+21..ox+23)
        c.put(ox + 1, y, white[5] if y < 18 else cwhite[4])
        c.put(ox + 2, y, steel[4])
        c.put(ox + 3, y, steel[1])
        c.put(ox + 21, y, steel[1])
        c.put(ox + 22, y, steel[3])
        c.put(ox + 23, y, steel[2])

        # Curved glowing cyan safety-glass chamber interior (ox+4..ox+20)
        scan_ring_y = 14 if pod_idx == 0 else 17  # staggered active horizontal bio-scan halo ring!
        for x in range(ox + 4, ox + 21):
            rx = x - (ox + 12)
            if y == scan_ring_y:
                # Bright horizontal cyan-white bio-mana laser scan ring sweeping pod
                col = white[6] if abs(rx) <= 5 else glass[6]
            elif x in (ox + 5, ox + 6):
                # Crisp vertical curved glass specular highlight on left-front of cylinder
                col = white[6] if (x == ox + 5 and y < 19) else glass[6]
            elif abs(rx) <= 3 and 12 <= y <= 20:
                # Subtle silhouette of internal ergonomic headrest/spine pad behind cyan mist
                col = glass[3] if y != 13 else teal[4]
            elif abs(rx) >= 7:
                # Cylindrical glass edge fresnel shading
                col = blue[2] if rx > 0 else glass[3]
            else:
                col = glass[5] if ((x + y) % 3 == 0) else (teal[4] if y > 16 else glass[4])
            c.put(x, y, col)

    # Curved canopy top/bottom gasket rims & side magnetic latch clasps (no center cross line!)
    c.hline(ox + 4, ox + 20, 10, glass[2])
    c.hline(ox + 4, ox + 20, 21, glass[2])
    c.put(ox + 3, 15, white[6])
    c.put(ox + 21, 15, steel[5])

    # 3) Heavy Beveled Titanium Pod Base & Cooling Louvers (y=22..28)
    for y in range(22, 29):
        inset = 1 if y == 28 else 0
        x0, x1 = ox + inset, ox + 24 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 28:
                col = ink[0]
            elif y == 22:
                col = white[6] if 3 <= (x - ox) <= 21 else steel[5]  # 3/4 base collar ledge
            elif y == 23:
                col = steel[4]
            elif y in (25, 26) and ox + 5 <= x <= ox + 19:
                # Recessed base diagnostic strip + cooling vents
                if ox + 9 <= x <= ox + 15 and y == 25:
                    col = teal[5] if (x % 2 == 0) else glass[6]
                else:
                    col = kuro[0] if (x % 2 == 0) else steel[2]
            else:
                col = steel[3] if (x - ox) < 12 else kuro[2]
            c.put(x, y, col)


def build_awakening_capsule_row(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    glass = pal["glass"]
    teal = pal["teal"]
    fol = pal["foliage"]
    white = pal["white"]

    # 1) Unified Ground Contact Shadow Under Both Capsules & Cable Manifold (x=2..61, y=26..30)
    draw_ground_shadow(c, 2, 61, 26, 30, pal)

    # 2) Central Inter-Pod Mana Regulator Spine & Telemetry Junction (x=28..35, y=8..27)
    c.stroke_rect(28, 8, 35, 27, ink[0])
    c.fill_rect(29, 9, 34, 26, kuro[2])
    c.hline(29, 34, 9, steel[5])   # 3/4 top cap of central regulator spine
    c.hline(29, 34, 10, white[5])
    # Glowing vertical mana equalizer tube & emerald status pips in center spine
    c.fill_rect(30, 12, 33, 21, ink[0])
    for y in range(13, 21):
        c.put(31, y, white[6] if y in (15, 16) else glass[6])
        c.put(32, y, teal[4] if y % 2 == 0 else glass[4])
    c.put(30, 11, fol[6])
    c.put(33, 11, teal[5])

    # 3) Twin Cylindrical Bio-Mana Diagnostic Pods: Pod A (x=3..27) & Pod B (x=36..60)
    _draw_diagnostic_pod(c, 3, 0, pal)
    _draw_diagnostic_pod(c, 36, 1, pal)

    # 4) Heavy Braided Floor Cable Manifold & Glowing Mana Conduits Across Front Base (y=25..30)
    # Central floor manifold block (x=26..37, y=24..29) + flanking armored floor cable trunks
    c.stroke_rect(26, 24, 37, 29, ink[0])
    c.hline(27, 36, 25, steel[5])
    c.hline(27, 36, 26, teal[5])
    c.hline(27, 36, 27, kuro[2])
    c.hline(27, 36, 28, steel[2])
    # Armored floor cable trunks sweeping outward to both pods (x=14..26 and x=37..49, y=28..29)
    for x in range(14, 27):
        c.put(x, 28, glass[5] if (x % 3 == 0) else steel[4])
        c.put(x, 29, ink[0])
    for x in range(37, 50):
        c.put(x, 28, glass[5] if (x % 3 == 0) else steel[4])
        c.put(x, 29, ink[0])

    return c


# =============================================================================
# 9. hg-f18-in-license-issue-desk (48x32, low_furniture)
#    헌터 라이선스 발급 데스크 — curved modern dark-navy & white reception
#    counter in 3/4 view with dual flat-panel monitors, smart-card encoder pad,
#    and stack of golden/silver hunter ID cards (ZERO text).
# =============================================================================


def build_license_issue_desk(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    navy = pal["navy"]
    blue = pal["blue"]
    glass = pal["glass"]
    teal = pal["teal"]
    fol = pal["foliage"]
    ora = pal["orange"]
    cha = pal["cha"]

    # 1) Curved Ground Contact Shadow (x=2..45, y=26..30)
    draw_ground_shadow(c, 2, 45, 26, 30, pal)

    # 2) Curved Modern 3/4 White-Polymer & Brushed-Platinum Countertop (x=2..45, y=10..17)
    for y in range(10, 18):
        inset = 3 if y == 10 else (2 if y in (11, 17) else (1 if y in (12, 16) else 0))
        x0, x1 = 2 + inset, 45 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 10:
                col = ink[0]
            elif y == 17:
                col = steel[3]  # front overhang underside lip
            elif y == 16:
                col = white[6]  # gleaming curved front bullnose edge
            else:
                # Subtle luxury diagonal marble/polymer veining on 3/4 countertop
                vein = ((x * 2 + y * 3) % 17) == 0
                col = cwhite[3] if vein else (white[6] if x < 28 else cwhite[5])
            c.put(x, y, col)

    # 3) Curved Dark-Navy & Fluted White Corner Reception Apron (x=3..44, y=18..28)
    for y in range(18, 29):
        inset = 2 if y == 28 else (1 if y == 27 else 0)
        x0, x1 = 3 + inset, 44 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 28:
                col = ink[0]
            elif x <= 9:
                # Curved fluted white-polymer left corner column
                col = white[6] if x in (4, 6) else (cwhite[4] if x in (5, 7, 8) else steel[3])
            elif x >= 38:
                # Curved fluted white-polymer right corner column
                col = cwhite[5] if x in (39, 41) else (cwhite[3] if x in (40, 42) else steel[2])
            elif y == 18:
                col = ink[0]  # counter overhang shadow
            elif y == 19:
                col = teal[5] if (x % 2 == 0) else glass[6]  # glowing cyan under-counter LED strip
            elif y == 27:
                col = steel[5]  # brushed platinum plinth trim
            elif 19 <= x <= 28 and 20 <= y <= 26:
                # Central framed dark-navy emblem recess
                if x in (19, 28) or y in (20, 26):
                    col = steel[4]
                else:
                    col = navy[0]
            else:
                # Deep royal-navy ribbed front panel with cyan accent line at y=23
                col = teal[4] if y == 23 else (navy[2] if y < 23 else navy[1])
            c.put(x, y, col)

    # Pictorial Golden-Winged Hunter License Emblem Centered on Front Apron (x=21..26, y=21..25, ZERO letters!)
    c.vline(23, 21, 25, white[6])
    c.vline(24, 21, 25, ora[5])
    # Left & right golden wings
    c.put(21, 22, ora[5])
    c.put(22, 22, cha[7])
    c.put(22, 23, ora[4])
    c.put(26, 22, ora[5])
    c.put(25, 22, cha[7])
    c.put(25, 23, ora[4])
    c.put(23, 23, teal[5])  # central mana jewel

    # =========================================================================
    # 4) Countertop Equipment (Dual Monitors, Smart-Card Encoder, Gold/Silver ID Cards)
    # =========================================================================

    # --- Prop A: Dual Angled Flat-Panel Monitors on Left (x=6..23, y=3..14) ---
    # Monitor 1 (Left-front, x=6..14, y=4..13)
    c.hline(8, 13, 13, cwhite[2])  # stand shadow on white counter
    c.fill_rect(9, 11, 11, 12, steel[4])  # brushed aluminum neck & base
    c.stroke_rect(6, 4, 14, 11, ink[0])
    c.hline(7, 13, 4, steel[5])           # 3/4 monitor top edge
    c.fill_rect(7, 5, 13, 10, navy[0])
    # Pictorial hunter avatar silhouette + cyan bar telemetry (ZERO text)
    c.fill_rect(8, 6, 9, 8, glass[5])
    c.put(8, 6, white[6])
    c.hline(11, 12, 6, teal[5])
    c.hline(11, 12, 8, fol[5])
    c.hline(8, 12, 9, blue[4])

    # Monitor 2 (Right-angled beside Monitor 1, x=15..23, y=3..12)
    c.hline(17, 22, 12, cwhite[2])
    c.fill_rect(18, 10, 20, 11, steel[4])
    c.stroke_rect(15, 3, 23, 10, ink[0])
    c.hline(16, 22, 3, steel[5])
    c.fill_rect(16, 4, 22, 9, kuro[0])
    # Pictorial golden card verification graphic & green check bar
    c.fill_rect(17, 5, 19, 7, ora[5])
    c.put(17, 5, white[6])
    c.hline(17, 21, 8, fol[6])
    c.vline(21, 5, 7, glass[6])

    # --- Prop B: Smart-Card Mana Encoder Pad in Center (x=25..33, y=8..14) ---
    c.hline(26, 34, 14, cwhite[2])        # contact shadow on counter
    c.stroke_rect(25, 9, 33, 13, ink[0])
    c.fill_rect(26, 10, 32, 12, kuro[2])
    c.hline(26, 32, 9, steel[5])          # 3/4 top rim of encoder
    # Glowing cyan/emerald encoding slot with a golden S-rank ID card half-inserted!
    c.hline(27, 31, 11, teal[5])
    c.put(32, 10, fol[6])                 # green ready LED
    c.fill_rect(28, 7, 30, 10, ora[5])    # golden hunter license card sticking out of slot!
    c.put(28, 7, white[6])
    c.put(29, 9, glass[6])                # blue/cyan mana micro-chip on card

    # --- Prop C: Dispenser Tray with Stacks of Golden & Silver Hunter ID Cards (x=35..43, y=8..14) ---
    c.hline(36, 43, 14, cwhite[2])
    c.stroke_rect(35, 10, 43, 13, steel[1])
    c.fill_rect(36, 11, 42, 12, steel[3])
    # Left stack: Gleaming Golden S/A-Rank Hunter ID Cards (x=36..38, y=8..12)
    c.stroke_rect(35, 8, 39, 12, cha[2])
    c.fill_rect(36, 9, 38, 11, ora[5])
    c.put(36, 9, white[6])
    c.put(37, 10, teal[5])                # tiny cyan mana chip dot
    c.hline(36, 38, 11, ora[3])           # card stack edge thickness
    # Right stack: Brushed Silver/Platinum B/C-Rank Hunter ID Cards (x=39..42, y=9..12)
    c.stroke_rect(39, 9, 43, 12, steel[1])
    c.fill_rect(40, 10, 42, 11, white[6])
    c.put(41, 10, blue[4])                # tiny sapphire mana chip dot
    c.hline(40, 42, 11, cwhite[3])

    return c


# =============================================================================
# 10. hg-f18-in-waiting-bench-row (48x16, low_furniture)
#     각성 대기실 가죽 벤치 — sleek 3-seat navy leather waiting bench on chrome
#     beam frame in 3/4 top-down view.
# =============================================================================


def build_waiting_bench_row(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 16)
    ink = pal["ink"]
    steel = pal["steel"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    navy = pal["navy"]
    kawara = pal["kawara"]

    # 1) Ground Contact Shadow Under Chrome T-Legs & Beam Span (x=3..44, y=13..15)
    draw_ground_shadow(c, 3, 44, 13, 15, pal)

    # 2) Heavy-Duty Chrome Support Beam & Flared Die-Cast T-Legs (y=10..14)
    # Horizontal chrome under-seat beam (x=4..43, y=11..12)
    c.hline(4, 43, 11, white[6])
    c.hline(4, 43, 12, steel[3])
    # Left T-leg (x=6..11, y=11..14) & Right T-leg (x=36..41, y=11..14) + center support (x=23..24)
    for lx0, lx1 in ((6, 11), (36, 41)):
        c.vline((lx0 + lx1) // 2, 11, 13, steel[5])
        c.vline((lx0 + lx1) // 2 + 1, 11, 13, steel[2])
        c.hline(lx0, lx1, 13, cwhite[5])
        c.hline(lx0, lx1, 14, ink[0])     # black-free dark rubber floor glides
    c.fill_rect(23, 11, 24, 13, steel[4])

    # 3) Ergonomic 3/4 Low Navy-Leather Backrest Bolster & Seat Cushions (x=4..43, y=1..10)
    # Three distinct contoured navy leather seats:
    #   Seat 0: x=5..16, Seat 1: x=18..29, Seat 2: x=31..42
    seats = [(5, 16), (18, 29), (31, 42)]

    # Continuous dark leather & chrome rear spine frame (x=4..43, y=1..10)
    c.hline(5, 42, 1, navy[0])
    c.hline(4, 43, 10, navy[0])

    for sx0, sx1 in seats:
        # 3/4 Backrest top bolster (y=2..4)
        for x in range(sx0, sx1 + 1):
            is_edge = x in (sx0, sx1)
            c.put(x, 2, navy[3] if is_edge else navy[5])   # sunlit top leather bolster plane
            c.put(x, 3, navy[2] if is_edge else navy[4])
            c.put(x, 4, navy[1])                           # lumbar crease between backrest & seat

        # Plush 3/4 horizontal navy-leather seat cushion plane (y=5..8) + front waterfall lip (y=9)
        for y in range(5, 10):
            for x in range(sx0, sx1 + 1):
                is_edge = x in (sx0, sx1)
                if y == 9:
                    # Curved front waterfall edge of leather cushion
                    col = navy[1] if is_edge else navy[2]
                elif y == 8:
                    # Catch-light along front cushion crown
                    col = navy[3] if is_edge else kawara[4]
                elif is_edge:
                    col = navy[2]
                elif x in (sx0 + 3, sx1 - 3) and y in (6, 7):
                    # Subtle tailored leather tufting dimple
                    col = navy[2]
                else:
                    col = navy[4] if (x - sx0 + y < 11) else navy[3]
                c.put(x, y, col)

    # Chrome inter-seat divider brackets at x=17 and x=30 (y=2..10)
    for dx in (17, 30):
        c.put(dx, 1, steel[1])
        c.vline(dx, 2, 4, cwhite[5])
        c.vline(dx, 5, 9, steel[4])
        c.put(dx, 10, ink[0])

    # 4) Sleek Curved Brushed-Chrome Loop Armrests at Left (x=2..4) & Right (x=43..45) (y=3..11)
    for ax0, ax1, is_left in ((2, 4, True), (43, 45, False)):
        c.hline(ax0, ax1, 3, ink[0])
        c.hline(ax0, ax1, 4, white[6])                     # gleaming 3/4 top of chrome armrest
        c.hline(ax0, ax1, 5, cwhite[5] if is_left else steel[5])
        c.vline(ax0 if is_left else ax1, 4, 10, ink[0])
        c.vline(ax0 + 1, 6, 10, steel[5] if is_left else steel[4])
        c.vline(ax1 if is_left else ax0, 6, 10, steel[2])
        c.hline(ax0, ax1, 11, ink[0])

    return c


# =============================================================================
# 11. hg-f18-in-mana-output-screen (48x32, wall_mounted, hang=True)
#     마력 파형 분석 월 스크린 — wide wall-mounted dark-bezel display screen
#     showing a glowing cyan/gold sine-wave mana resonance graph and radar
#     gauge (ZERO letters/numbers).
# =============================================================================


def build_mana_output_screen(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    navy = pal["navy"]
    tile = pal["tile"]
    blue = pal["blue"]
    glass = pal["glass"]
    teal = pal["teal"]
    fol = pal["foliage"]
    ora = pal["orange"]
    cha = pal["cha"]

    # 1) Heavy Brushed-Steel Top Wall-Mount Brackets (x=10..13 & x=34..37, y=1..3)
    for bx0 in (10, 34):
        c.stroke_rect(bx0, 1, bx0 + 3, 3, ink[0])
        c.hline(bx0 + 1, bx0 + 2, 2, steel[5])

    # Crisp binary-alpha wall drop-shadow behind right & bottom edge of mounted chassis
    c.hline(4, 45, 29, ink[0])
    c.vline(45, 5, 29, ink[0])

    # 2) Sleek Chamfered Dark-Titanium Widescreen Bezel Frame (x=2..44, y=3..28)
    c.stroke_rect(2, 3, 44, 28, ink[0])
    # 3/4 sunlit brushed-titanium top & left frame bevel
    c.hline(3, 43, 4, cwhite[5])
    c.vline(3, 4, 27, steel[5])
    c.vline(43, 5, 27, kuro[2])
    c.hline(3, 43, 27, kuro[2])
    # Inner dark recessed screen bezel (x=4..42, y=5..26)
    c.stroke_rect(4, 5, 42, 26, kuro[1])
    # Status LED pips on bottom bezel (y=27) — emerald, cyan, gold (ZERO text!)
    c.put(7, 27, fol[6])
    c.put(9, 27, teal[5])
    c.put(40, 27, ora[5])

    # 3) Deep Dark-Sapphire Display Field (x=5..41, y=6..25)
    c.fill_rect(5, 6, 41, 25, ink[0])
    # Subtle coordinate grid lines across left waveform pane (x=6..27, y=7..24)
    for gx in range(6, 28, 4):
        c.vline(gx, 7, 24, navy[1])
    for gy in (10, 15, 20):
        c.hline(6, 27, gy, navy[1])
    # Horizontal zero-baseline axis at y=15
    c.hline(6, 27, 15, tile[2])

    # Vertical pane divider between Sine-Wave Resonance Graph & Circular Radar Gauge (x=28)
    c.vline(28, 6, 25, tile[2])

    # 4) Left Pane (x=6..27, y=7..24): Glowing Cyan & Gold Sine-Wave Mana Resonance Graph (ZERO text/digits!)
    prev_cy: Optional[int] = None
    prev_gy: Optional[int] = None
    for x in range(6, 28):
        t = (x - 6) / 21.0
        # Modulated mana envelope (strong resonance peak in middle!)
        env = 0.45 + 0.55 * math.sin(t * math.pi)
        cy = int(round(15.0 - 6.6 * env * math.sin(t * 3.1 * math.pi)))
        gy = int(round(15.0 + 4.6 * env * math.cos(t * 2.4 * math.pi + 0.5)))
        cy = max(7, min(21, cy))
        gy = max(8, min(21, gy))

        # Secondary warm-gold harmonic wave
        if prev_gy is not None:
            c.line(x - 1, prev_gy, x, gy, ora[4])
        c.put(x, gy, ora[5] if env > 0.75 else cha[6])
        prev_gy = gy

        # Primary glowing cyan mana sine-wave + soft 1px teal aura
        if cy + 1 <= 21:
            c.put(x, cy + 1, teal[2])
        if prev_cy is not None:
            c.line(x - 1, prev_cy, x, cy, glass[6])
        c.put(x, cy, white[6] if abs(cy - 15) >= 5 else glass[6])
        prev_cy = cy

    # Compact pictorial spectrum equalizer ticks along bottom of waveform pane (y=23..24)
    for sx in range(7, 27, 2):
        h_bar = 2 if (sx % 6 == 1) else 1
        b_col = ora[5] if sx in (15, 17) else (teal[5] if sx % 4 == 1 else blue[4])
        c.vline(sx, 24 - h_bar + 1, 24, b_col)

    # 5) Right Pane (x=29..40, y=7..24): Mana Radar Gauge & Status Bars (ZERO letters/numbers!)
    rcx, rcy = 34.5, 13.5
    # Concentric radar rings & crosshairs
    for y in range(7, 21):
        for x in range(29, 41):
            dx = x - rcx
            dy = y - rcy
            r = math.hypot(dx, dy)
            if 5.1 <= r <= 5.9:
                c.put(x, y, teal[2])
            elif 2.6 <= r <= 3.3:
                c.put(x, y, navy[2])
    c.hline(30, 39, 13, navy[2])
    c.vline(34, 8, 19, navy[2])

    # Asymmetric glowing cyan-gold mana resonance polygon inside radar gauge
    poly_pts = [(34, 9), (38, 12), (37, 16), (33, 17), (31, 13)]
    for i in range(len(poly_pts)):
        x0, y0 = poly_pts[i]
        x1, y1 = poly_pts[(i + 1) % len(poly_pts)]
        c.line(x0, y0, x1, y1, teal[5])
    # Fill inner radar core & bright gold target peak node
    c.fill_rect(33, 12, 36, 15, teal[3])
    c.put(34, 13, white[6])
    c.put(34, 9, ora[5])   # peak resonance apex blip
    c.put(38, 12, glass[6])

    # Three horizontal pictorial level-meter bars below radar (y=21..24, ZERO text)
    c.hline(30, 39, 21, glass[6])
    c.hline(30, 37, 22, fol[5])
    c.hline(30, 35, 24, ora[5])
    c.hline(36, 39, 24, navy[2])

    return c


# =============================================================================
# 12. hg-f18-in-observer-control-console (64x32, low_furniture)
#     측정관 통합 관제 콘솔 — wide multi-station technician control desk with
#     angled illuminated slider banks, triple telemetry screens, and emergency
#     seal button (ZERO text/letters, ZERO cross).
# =============================================================================


def build_observer_control_console(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(64, 32)
    ink = pal["ink"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    navy = pal["navy"]
    blue = pal["blue"]
    glass = pal["glass"]
    teal = pal["teal"]
    fol = pal["foliage"]
    ora = pal["orange"]
    red = pal["red"]

    # 1) Ground Contact Shadow (x=2..61, y=27..30)
    draw_ground_shadow(c, 2, 61, 27, 30, pal)

    # 2) Triple Angled Telemetry Screens Along Rear Bridge (y=2..12)
    # Left Wing Screen (x=5..20, y=3..12)
    c.stroke_rect(5, 3, 20, 12, ink[0])
    c.hline(6, 19, 3, steel[5])   # 3/4 top hood of left screen
    c.hline(6, 19, 4, cwhite[4])
    c.fill_rect(6, 5, 19, 11, navy[0])
    # Pictorial 6-bar cyan/emerald/gold mana output spectrum (ZERO text)
    left_bars = [
        (8, 8, teal[4]),
        (10, 7, glass[6]),
        (12, 6, blue[5]),
        (14, 7, glass[5]),
        (16, 6, ora[5]),
        (18, 8, fol[5]),
    ]
    for bx, by0, bcol in left_bars:
        c.vline(bx, by0, 10, bcol)

    # Center Main Panoramic Telemetry Screen (x=22..41, y=2..12)
    c.stroke_rect(22, 2, 41, 12, ink[0])
    c.hline(23, 40, 2, white[6])  # sunlit 3/4 top hood of main screen
    c.hline(23, 40, 3, steel[5])
    c.fill_rect(23, 4, 40, 11, ink[0])
    # Central containment ring + live cyan/gold dual trace (ZERO text)
    c.stroke_rect(25, 5, 30, 10, teal[4])
    c.fill_rect(26, 6, 29, 9, glass[5])
    c.put(27, 7, white[6])
    c.put(28, 8, ora[5])
    for wx, wy in ((32, 9), (33, 7), (34, 6), (35, 9), (36, 8), (37, 5), (38, 7), (39, 7)):
        c.put(wx, wy, glass[6] if wy <= 7 else teal[4])
    c.hline(32, 39, 10, ora[4])

    # Right Wing Screen (x=43..58, y=3..12)
    c.stroke_rect(43, 3, 58, 12, ink[0])
    c.hline(44, 57, 3, steel[5])
    c.hline(44, 57, 4, steel[4])
    c.fill_rect(44, 5, 57, 11, navy[0])
    # Pictorial emerald bio-vital waveform + indicator bars (ZERO text, ZERO cross)
    for vx, vy in ((45, 8), (46, 8), (47, 6), (48, 10), (49, 7), (50, 8), (51, 8)):
        c.put(vx, vy, fol[6] if vy <= 7 else fol[5])
    c.hline(53, 56, 6, glass[6])
    c.hline(53, 55, 8, fol[5])
    c.hline(53, 56, 10, teal[4])

    # 3) Wide 3/4 Slanted Illuminated Operator Control Deck (x=2..61, y=12..20)
    c.hline(3, 60, 12, ink[0])
    c.vline(2, 13, 27, ink[0])
    c.vline(61, 13, 27, ink[0])
    for y in range(13, 20):
        for x in range(3, 61):
            if y == 19:
                # Padded dark-navy front wrist-rest bolster with platinum trim
                col = navy[3] if 5 <= x <= 58 else steel[5]
            elif y == 18:
                col = white[6]  # crisp sunlit deck edge above wrist-rest
            elif x in (22, 42):
                col = steel[2]  # recessed station bay divider seam
            else:
                col = cwhite[4] if (x < 22 and y < 16) else (steel[5] if y < 16 else steel[4])
            c.put(x, y, col)
    c.hline(3, 60, 20, ink[0])  # overhang shadow below control deck

    # --- Station 1 (Left Deck, x=5..20, y=13..17): Illuminated Motorized Slider Bank ---
    c.fill_rect(5, 13, 16, 17, kuro[1])
    fader_positions = [(6, 15, glass[6]), (8, 14, glass[6]), (10, 16, fol[6]), (12, 14, glass[6]), (14, 15, ora[5])]
    for fx, fcap_y, fcol in fader_positions:
        c.vline(fx, 13, 17, ink[0])       # fader track slot
        c.vline(fx, fcap_y, 17, teal[3])  # illuminated lower bar
        c.put(fx, fcap_y, fcol)           # glowing motorized fader cap
    # Twin rotary gain knobs at x=18..19
    c.put(18, 14, white[6])
    c.put(18, 16, white[6])
    c.put(19, 14, steel[2])
    c.put(19, 16, steel[2])

    # --- Station 2 (Center Deck, x=24..40, y=13..17): Tactile Holo-Matrix Pad & Dual Dampener Levers ---
    c.stroke_rect(24, 13, 33, 17, kuro[1])
    for my in range(14, 17):
        for mx in range(25, 33):
            c.put(mx, my, glass[6] if (mx + my) % 2 == 0 else blue[4])
    # Dual metallic mana-containment throttle levers (x=35..39, y=13..17)
    c.fill_rect(35, 13, 39, 17, kuro[0])
    for tx, ty in ((36, 14), (38, 15)):
        c.vline(tx, 13, 17, steel[3])
        c.hline(tx - 1, tx, ty, white[6])

    # --- Station 3 (Right Deck, x=44..58, y=13..17): Slider Sub-Bank + Emergency Seal Button ---
    c.fill_rect(44, 13, 49, 17, kuro[1])
    for fx, fcap_y in ((45, 15), (47, 14), (48, 16)):
        c.vline(fx, 13, 17, ink[0])
        c.put(fx, fcap_y, teal[5])

    # Protected Emergency Seal Button (x=51..58, y=13..17) — hazard-striped collar + round ruby dome (NO cross!)
    for hy in range(13, 18):
        for hx in range(51, 59):
            is_stripe = ((hx + hy) % 2) == 0
            c.put(hx, hy, ora[5] if is_stripe else ink[0])
    # Round domed crimson emergency mushroom button in center (x=53..56, y=14..16)
    c.fill_rect(53, 14, 56, 16, red[3])
    c.put(53, 14, red[5])       # top-left ruby dome highlight
    c.put(54, 14, white[6])     # crisp specular glint on round dome
    c.put(56, 16, red[1])       # shaded bottom-right dome curve

    # 4) Armored Dark-Navy & Titanium Front Console Apron (x=3..60, y=21..28)
    for y in range(21, 28):
        for x in range(3, 61):
            if x in (3, 4):
                col = steel[5] if x == 3 else steel[4]  # sunlit left armored leg cheek
            elif x in (59, 60):
                col = steel[3] if x == 59 else kuro[2]  # shaded right armored leg cheek
            elif x in (21, 22, 41, 42):
                col = steel[4] if x in (21, 41) else kuro[1]  # vertical titanium bay struts
            elif y == 22:
                # Continuous glowing cyan mana bus-bar across front apron
                col = glass[6] if (x % 3 == 0) else teal[4]
            elif y == 27:
                col = steel[4]
            elif 24 <= y <= 26 and ((8 <= x <= 18) or (45 <= x <= 55)):
                # Recessed server cooling louver grilles
                col = ink[0] if (y % 2 == 0) else steel[2]
            else:
                col = navy[2] if y < 24 else navy[1]
            c.put(x, y, col)

    # Heavy bolted steel console feet along y=28 (x=2..10, 20..24, 39..43, 53..61)
    c.hline(3, 60, 28, ink[0])
    for fx0, fx1 in ((3, 9), (20, 24), (39, 43), (54, 60)):
        c.hline(fx0, fx1, 27, steel[5])

    return c


# =============================================================================
# Registry, Seamlessness & Palette/Binary-Alpha Verification, Atomic Staging
# =============================================================================

SpriteSpec = Tuple[str, Tuple[int, int], bool, Callable[[Palette], PixelCanvas], Dict[str, object]]

SPRITE_SPECS: List[SpriteSpec] = [
    (
        "hg-f18-in-wall-lab",
        (48, 32),
        True,
        build_wall_lab,
        {
            "id": "hg-f18-in-wall-lab",
            "name": "각성센터 무균 스틸 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "wall",
                "lab",
                "awakening-center",
                "cleanroom",
                "steel",
                "cyan-led",
            ],
            "description": "상단 천장 배관 소핏(y=0..5)과 매립형 시안 LED 라인 조명, 무균 화이트 폴리머 상부 모듈 벽면, 브러시드 스틸 다도 레일과 다크 슬레이트 걸레받이로 마감된 48px 수평 연속 각성센터 내벽.",
        },
    ),
    (
        "hg-f18-in-wall-armory",
        (48, 32),
        True,
        build_wall_armory,
        {
            "id": "hg-f18-in-wall-armory",
            "name": "룬 병기고 티타늄 장갑 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "wall",
                "armory",
                "titanium",
                "bunker",
                "mana-conduit",
                "pegboard",
            ],
            "description": "중장갑 I-빔 천장 헤더와 리벳 건메탈 티타늄 방폭 패널, 사파이어 블루 발광 마력 도관 채널, 전술 장비가 거치된 타공 페그보드 띠와 중량 바닥 트림을 갖춘 48px 수평 연속 룬 병기고 내벽.",
        },
    ),
    (
        "hg-f18-in-wall-auction",
        (48, 32),
        True,
        build_wall_auction,
        {
            "id": "hg-f18-in-wall-auction",
            "name": "성유물 경매장 흑단·금장 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "wall",
                "auction",
                "vip",
                "ebony",
                "gold",
                "sconce",
            ],
            "description": "금장 치형 크라운 몰딩과 세로 홈 석조 필라스터, 황동 크리스탈 벽등이 빛나는 로열 네이비 다마스크 상부 벽면, 흑단·금장 웨인스코팅으로 구성된 48px 수평 연속 성유물 경매장 내벽.",
        },
    ),
    (
        "hg-f18-in-wall-clinic",
        (48, 32),
        True,
        build_wall_clinic,
        {
            "id": "hg-f18-in-wall-clinic",
            "name": "헌터 병동 항마 바이오 내벽",
            "type": "structure",
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "wall",
                "clinic",
                "hospital",
                "bio-mana",
                "emerald-teal",
                "sterile",
            ],
            "description": "항마 바이오 정화 루버 소핏과 청결한 아이보리·민트 항균 상부 패널, 적색과 십자 기호를 배제한 에메랄드·틸 바이오 마나 범퍼 핸드레일 및 위생 코브 걸레받이를 갖춘 48px 수평 연속 헌터 병동 내벽.",
        },
    ),
    (
        "hg-f18-in-security-scanner-gate",
        (32, 48),
        False,
        build_security_scanner_gate,
        {
            "id": "hg-f18-in-security-scanner-gate",
            "name": "마력 파장 보안 검색대",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": [
                "hunter-gate",
                "indoor",
                "awakening-center",
                "security",
                "scanner",
                "gate",
                "arch",
                "tall-furniture",
            ],
            "description": "3/4 시점 상부 브리지 데크의 녹색 통과 표시등과 양쪽 기둥 내측의 발광 시안 마력 파장 센서 바, 정전기 방지 바닥 램프를 갖춘 공항형 헌터 보안 검색대.",
        },
    ),
    (
        "hg-f18-in-glass-partition",
        (48, 32),
        False,
        build_glass_partition,
        {
            "id": "hg-f18-in-glass-partition",
            "name": "강화 마력유리 관측 격벽",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "awakening-center",
                "glass",
                "partition",
                "divider",
                "observation",
                "low-furniture",
            ],
            "description": "뚜렷한 3/4 브러시드 스틸 상단 레일 평면과 스탠션 기둥 사이에 청색 강화 마력 안전유리 2연 패널을 끼운 각성 측정실 관측 격벽.",
        },
    ),
    (
        "hg-f18-in-rank-reader-monolith",
        (32, 48),
        False,
        build_rank_reader_monolith,
        {
            "id": "hg-f18-in-rank-reader-monolith",
            "name": "S급 마력 측정 크리스탈 단말기",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": [
                "hunter-gate",
                "indoor",
                "awakening-center",
                "rank-reader",
                "crystal-orb",
                "monolith",
                "s-rank",
                "tall-furniture",
            ],
            "description": "팔각 다크스틸 단상 기둥과 4조 티타늄 크래들 위에 빛나는 다면체 보라·시안 마력 구체와 헌터 손바닥 접촉 패드, 무문자 홀로그램 파형·등급 막대 표시기를 갖춘 S급 마력 측정 단말기.",
        },
    ),
    (
        "hg-f18-in-awakening-capsule-row",
        (64, 32),
        False,
        build_awakening_capsule_row,
        {
            "id": "hg-f18-in-awakening-capsule-row",
            "name": "마력 정밀 스캔 캡슐 세트",
            "type": "tall_furniture",
            "w": 4,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "awakening-center",
                "capsule",
                "scanner-pod",
                "bio-mana",
                "diagnostic",
                "tall-furniture",
            ],
            "description": "브러시드 스틸 상부 돔 하우징과 발광 시안 바이오 마나 유리 캐노피, 중앙 레귤레이터 스파인 및 바닥 케이블 매니폴드로 연결된 2연 마력 정밀 스캔 캡슐 세트.",
        },
    ),
    (
        "hg-f18-in-license-issue-desk",
        (48, 32),
        False,
        build_license_issue_desk,
        {
            "id": "hg-f18-in-license-issue-desk",
            "name": "헌터 라이선스 발급 데스크",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "awakening-center",
                "reception",
                "desk",
                "license",
                "smart-card",
                "low-furniture",
            ],
            "description": "곡선형 다크 네이비·화이트 폴리머 3/4 리셉션 카운터 위에 듀얼 평면 모니터와 스마트카드 인코더 패드, 금장·은장 헌터 라이선스 카드 묶음이 정갈히 놓인 발급 데스크.",
        },
    ),
    (
        "hg-f18-in-waiting-bench-row",
        (48, 16),
        False,
        build_waiting_bench_row,
        {
            "id": "hg-f18-in-waiting-bench-row",
            "name": "각성 대기실 가죽 벤치",
            "type": "low_furniture",
            "w": 3,
            "h": 1,
            "tags": [
                "hunter-gate",
                "indoor",
                "awakening-center",
                "bench",
                "seating",
                "leather",
                "waiting-room",
                "low-furniture",
            ],
            "description": "크롬 빔 프레임과 T자 알루미늄 다리, 양끝 곡선 크롬 팔걸이 위에 3연 다크 네이비 가죽 시트 쿠션을 얹은 3/4 시점 각성 대기실 벤치.",
        },
    ),
    (
        "hg-f18-in-mana-output-screen",
        (48, 32),
        False,
        build_mana_output_screen,
        {
            "id": "hg-f18-in-mana-output-screen",
            "name": "마력 파형 분석 월 스크린",
            "type": "wall_mounted",
            "w": 3,
            "h": 2,
            "hang": True,
            "tags": [
                "hunter-gate",
                "indoor",
                "awakening-center",
                "wall-mounted",
                "hanging",
                "screen",
                "waveform",
                "radar",
            ],
            "description": "무문자(ZERO letters/numbers) 발광 시안·골드 이중 사인파 마력 공명 그래프와 우측 원형 레이더 게이지를 표시하는 와이드 다크 베젤 벽걸이 분석 스크린.",
        },
    ),
    (
        "hg-f18-in-observer-control-console",
        (64, 32),
        False,
        build_observer_control_console,
        {
            "id": "hg-f18-in-observer-control-console",
            "name": "측정관 통합 관제 콘솔",
            "type": "low_furniture",
            "w": 4,
            "h": 2,
            "tags": [
                "hunter-gate",
                "indoor",
                "awakening-center",
                "console",
                "control-desk",
                "telemetry",
                "sliders",
                "low-furniture",
            ],
            "description": "상단 3연 텔레메트리 모니터 브리지와 발광 전동 슬라이더 뱅크, 중앙 홀로 매트릭스·댐퍼 레버, 우측 원형 긴급 봉인 버튼을 갖춘 3/4 측정관 통합 관제 콘솔.",
        },
    ),
]


def _verify_wall_horizontal_seam(canvas: PixelCanvas, sprite_id: str) -> None:
    """Ensure 48x32 indoor north walls have clean periodic continuity across x=47 -> x=0."""
    if (canvas.w, canvas.h) != (48, 32):
        raise RuntimeError(f"{sprite_id}: wall must be 48x32")
    max_jump = 0.0
    sum_jump = 0.0
    for y in range(canvas.h):
        c_left = canvas.get(47, y)
        c_right = canvas.get(0, y)
        if c_left[3] != 255 or c_right[3] != 255:
            raise RuntimeError(f"{sprite_id}: transparent pixel on wall seam at y={y}")
        dr = c_left[0] - c_right[0]
        dg = c_left[1] - c_right[1]
        db = c_left[2] - c_right[2]
        dist = math.sqrt(dr * dr + dg * dg + db * db)
        max_jump = max(max_jump, dist)
        sum_jump += dist
    avg_jump = sum_jump / canvas.h
    if avg_jump > 135.0:
        raise RuntimeError(f"{sprite_id}: excessive horizontal seam jump avg={avg_jump:.1f}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V27 hunter_gate indoor walls & awakening center fixtures (12 Gold Standard sprites)."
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
        prefix=".tmp_ogv2_v27_", dir=str(args.out_dir.parent)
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

            # Enforce clinic ZERO-red rule explicitly at pixel level
            if sprite_id == "hg-f18-in-wall-clinic":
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

        stage_meta = stage_dir / "meta_v27.json"
        stage_meta.write_text(
            json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Atomically os.replace all 12 staged PNGs and meta_v27.json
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
