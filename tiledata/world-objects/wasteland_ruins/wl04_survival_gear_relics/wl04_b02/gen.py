#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl04_b02.

World: wasteland_ruins / Wave: wl04_survival_gear_relics / Batch: wl04_b02
Title: 고철 가구·난민 숙소 생활 소품 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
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

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wl-w04-hom-sof — 64x32px (4x2, Class B)
# 팔레트 목재 소파 — Makeshift couch stacked from shipping pallets and patched cushions.
# ---------------------------------------------------------------------------
def make_hom_sof() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    mid = R["midori"]
    brk = R["brick"]
    kaw = R["kawara"]
    aka = R["aka"]
    strw = R["straw"]
    cha = R["cha"]
    yel = R["yellow"]
    stl = R["steel"]

    # Ground contact shadow
    c.rect(3, 29, 60, 30, ink[1])
    c.hline(4, 59, 30, ink[0])

    # Slatted wooden shipping-pallet backrest (x=6..57, y=2..12)
    c.rect(6, 2, 57, 12, dwd[0])
    # Vertical pallet stringers behind backrest slats
    for sx in (9, 24, 39, 54):
        c.rect(sx, 2, sx + 2, 12, wod[2])
    # Horizontal pallet backrest boards
    for by in (3, 7, 10):
        c.rect(7, by, 56, by + 2, wod[4])
        c.hline(7, 56, by, ced[5])
        for nx in (10, 25, 40, 55):
            c.px(nx, by + 1, stl[2])

    # Left & right stacked pallet armrests (x=3..9 and x=54..60, y=9..29)
    for ax in (3, 54):
        c.rect(ax, 9, ax + 6, 29, dwd[0])
        c.rect(ax + 1, 10, ax + 5, 14, ced[5])  # 3/4 armrest top plank
        c.hline(ax + 1, ax + 5, 14, wod[3])
        c.rect(ax + 1, 15, ax + 5, 28, wod[3])
        c.hline(ax + 1, ax + 5, 19, dwd[1])
        c.hline(ax + 1, ax + 5, 24, dwd[1])

    # Three mismatched patched seat & back cushions (x=9..54, y=7..21)
    # Cushion 1 (left, x=9..23): faded olive military canvas + burlap patch
    c.rect(9, 8, 23, 21, mid[0])
    c.rect(10, 8, 22, 13, mid[3])  # back pillow
    c.hline(10, 22, 8, mid[5])
    c.rect(10, 14, 22, 20, mid[4])  # 3/4 seat cushion top
    c.hline(10, 22, 14, mid[5])
    c.hline(10, 22, 20, mid[2])
    c.rect(14, 15, 18, 18, strw[3])  # stitched patch
    c.px(14, 15, cha[6])
    c.px(18, 18, cha[6])

    # Cushion 2 (center, x=24..39): weathered rust-maroon fabric
    c.rect(24, 8, 39, 21, brk[0])
    c.rect(25, 8, 38, 13, brk[3])
    c.hline(25, 38, 8, brk[4])
    c.rect(25, 14, 38, 20, brk[4])
    c.hline(25, 38, 14, brk[5])
    c.hline(25, 38, 20, brk[2])
    c.hline(29, 34, 17, strw[4])  # repair seam

    # Cushion 3 (right, x=40..54): patched denim/slate + draped striped throw blanket
    c.rect(40, 8, 54, 21, kaw[0])
    c.rect(41, 8, 53, 13, kaw[3])
    c.hline(41, 53, 8, kaw[5])
    c.rect(41, 14, 53, 20, kaw[4])
    c.hline(41, 53, 20, kaw[2])
    # Draped warm rust-amber blanket overhanging front pallet edge (x=44..52, y=13..25)
    c.rect(44, 13, 52, 25, aka[1])
    c.rect(45, 14, 51, 24, aka[4])
    c.hline(45, 51, 16, yel[4])
    c.hline(45, 51, 21, yel[3])

    # Double-stacked shipping pallet base (x=9..54, y=21..29) with signature hollow forklift slots!
    c.rect(9, 21, 54, 29, dwd[0])
    for py in (22, 26):
        c.hline(10, 53, py, ced[4])
        # Hollow dark forklift channels vs solid wood blocks
        for slot_x in (14, 27, 40):
            c.rect(slot_x, py + 1, slot_x + 7, py + 2, ink[0])
        for blk_x in (10, 22, 35, 48):
            c.rect(blk_x, py + 1, min(53, blk_x + 4), py + 2, wod[3])
    # Re-stamp draped blanket tip overlapping top pallet slat
    c.rect(45, 21, 51, 24, aka[3])
    c.hline(45, 51, 22, yel[3])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w04-hom-stv — 32x48px (2x3, Class A)
# 드럼통 난로·연통 — Compact iron drum heater with vertical stovepipe and warm grate.
# ---------------------------------------------------------------------------
def make_hom_stv() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    cnc = R["concrete"]

    # Fireproof concrete hearth pad & ground shadow (y=41..46)
    c.rect(4, 42, 27, 46, ink[1])
    c.rect(5, 41, 26, 45, cnc[1])
    c.hline(6, 25, 41, cnc[3])

    # Welded angle-iron legs (y=40..45)
    for lx in (7, 15, 22):
        c.rect(lx, 40, lx + 2, 45, kur[0])
        c.vline(lx + 1, 41, 44, stl[3])

    # Converted 55-gallon steel drum stove body (x=6..25, y=18..41)
    c.rect(6, 20, 25, 40, kur[0])
    c.ellipse(15.5, 39.5, 9.5, 2.8, kur[0])
    c.ellipse(15.5, 39.0, 8.5, 2.0, kur[2])

    # Cylindrical rusted iron shading + drum ribs
    for dy in range(21, 39):
        for dx in range(7, 25):
            col = ibu[3] if dx < 12 else (ibu[2] if dx < 19 else kur[1])
            if (dx + dy * 3) % 11 == 0:
                col = cha[3] if dx < 18 else cha[2]
            c.px(dx, dy, col)
    # Horizontal drum rolling hoops
    for ry in (25, 35):
        c.hline(6, 25, ry, kur[0])
        c.hline(7, 24, ry + 1, stl[3])
        c.hline(8, 14, ry + 1, stl[4])

    # Bolted front firebox door with glowing vertical iron grate (x=10..21, y=27..35)
    c.rect(10, 27, 21, 35, kur[0])
    c.rect(11, 28, 20, 34, red[3])
    c.rect(12, 29, 19, 33, red[5])
    c.hline(13, 18, 31, aka[7])
    c.px(15, 31, yel[5])
    for gx in (12, 14, 16, 18):
        c.vline(gx, 28, 34, kur[1])
    c.px(21, 31, cha[6])  # door latch handle

    # 3/4 Elliptical flat drum top plane (y=16..22)
    c.ellipse(15.5, 19.5, 9.8, 3.8, kur[0])
    c.ellipse(15.5, 19.5, 8.8, 3.0, ibu[4])
    c.ellipse(14.5, 19.0, 7.2, 2.2, stl[4])
    # Glowing hot center burner ring under kettle
    c.ellipse(19.0, 19.5, 3.5, 1.5, red[4])

    # Vertical stovepipe chimney rising from back-left of drum top (x=10..15, y=1..19)
    c.rect(10, 2, 15, 19, kur[0])
    for py in range(3, 19):
        c.px(11, py, ibu[4])
        c.px(12, py, ibu[3])
        c.px(13, py, ibu[2])
        c.px(14, py, kur[1])
    # Stovepipe crimped joints, damper key, and top rim
    for jy in (7, 13):
        c.hline(10, 15, jy, kur[1])
        c.hline(11, 14, jy + 1, stl[4])
    c.hline(9, 16, 2, ibu[5])
    c.hline(15, 17, 11, cha[5])  # damper key handle
    c.px(12, 16, cha[3])         # heat rust near collar

    # Small battered tin kettle warming on right side of drum top (x=17..23, y=14..20)
    c.rect(17, 15, 22, 20, stl[0])
    c.rect(18, 16, 21, 19, stl[4])
    c.vline(18, 16, 19, stl[6])
    c.px(19, 14, cha[6])  # brass lid knob
    c.hline(18, 21, 13, kur[1])  # wire bail handle
    c.px(23, 17, stl[5])  # kettle spout

    return c


# ---------------------------------------------------------------------------
# 3. wl-w04-hom-tbl — 48x32px (3x2, Class B)
# 탄약 상자 커피 테이블 — Low table made of stenciled wooden crate with tin mug and lantern.
# ---------------------------------------------------------------------------
def make_hom_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    mid = R["midori"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    blu = R["blue"]
    red = R["red"]
    wht = R["white"]
    strw = R["straw"]

    # Ground contact shadow
    c.rect(3, 29, 44, 30, ink[1])
    c.hline(5, 42, 30, ink[0])

    # Bottom wooden crate skids (y=27..29)
    for sx in (6, 22, 37):
        c.rect(sx, 27, sx + 4, 29, dwd[0])
        c.hline(sx + 1, sx + 3, 28, wod[3])

    # Heavy military ammo crate body (x=4..43, y=9..27)
    c.rect(4, 9, 43, 27, dwd[0])

    # Rope carry handles on left & right ends
    c.rect(2, 18, 4, 22, strw[2])
    c.vline(2, 19, 21, strw[4])
    c.rect(43, 18, 45, 22, strw[1])
    c.vline(45, 19, 21, strw[3])

    # 3/4 Slatted olive-washed crate tabletop (y=10..18)
    c.rect(5, 10, 42, 18, mid[2])
    c.hline(5, 42, 10, mid[4])
    c.hline(5, 42, 13, dwd[1])  # plank seam
    c.hline(5, 42, 14, mid[3])
    c.hline(5, 42, 16, dwd[1])  # plank seam
    c.hline(5, 42, 17, mid[3])
    # Warm golden lantern light pool cast onto wood & olive planks around x=8..20
    c.ellipse(14, 14, 6.0, 2.8, cha[4])
    c.ellipse(14, 14, 3.8, 1.8, cha[5])

    # Steel corner reinforcement brackets on top corners
    for cx, cy in ((5, 10), (40, 10), (5, 17), (40, 17)):
        c.rect(cx, cy, cx + 2, cy + 1, stl[3])
        c.px(cx, cy, stl[5])

    # Front crate wall with battens & yellow military stencil (y=19..26)
    c.rect(5, 19, 42, 26, mid[1])
    c.hline(5, 42, 19, mid[2])
    c.hline(5, 42, 23, dwd[0])
    # Vertical wood battens
    for bx in (5, 16, 31, 40):
        c.rect(bx, 19, bx + 2, 26, wod[2])
        c.vline(bx, 19, 26, wod[3])
    # Faded yellow military stencil glyphs in center panel (x=19..29, y=20..25)
    for sx in (20, 22, 24, 27, 28):
        c.px(sx, 21, yel[4])
        c.px(sx, 22, yel[3])
    c.hline(20, 28, 24, yel[2])

    # Props on tabletop:
    # 1) Glowing hurricane oil lantern on left (x=11..17, y=2..15)
    c.rect(12, 12, 16, 15, cha[2])
    c.hline(12, 16, 13, cha[4])
    c.rect(12, 6, 16, 12, cha[3])
    c.rect(13, 7, 15, 11, aka[7])
    c.px(14, 9, yel[5])
    c.px(14, 10, wht[6])
    c.hline(11, 17, 5, cha[4])  # lantern hood
    c.hline(13, 15, 4, cha[5])
    c.px(14, 2, stl[3])         # top ring

    # 2) Blue enamel tin coffee mug in center (x=25..29, y=10..15)
    c.rect(25, 10, 28, 15, blu[0])
    c.rect(26, 11, 27, 14, blu[4])
    c.hline(25, 28, 10, stl[5])
    c.px(26, 10, dwd[0])        # dark coffee inside
    c.px(29, 12, blu[3])        # mug handle
    c.px(29, 13, blu[3])

    # 3) Open ration tin + scattered playing cards on right (x=32..39, y=12..16)
    c.rect(33, 12, 36, 14, wht[5])
    c.px(34, 13, red[3])
    c.rect(35, 14, 38, 16, wht[4])
    c.px(37, 15, red[4])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w04-hom-wrd — 48x48px (3x3, Class A)
# 함석판 간이 옷장 — Corrugated metal locker-wardrobe hung with scrap leather straps.
# ---------------------------------------------------------------------------
def make_hom_wrd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    mid = R["midori"]
    cnc = R["concrete"]
    dwd = R["darkwood"]
    wod = R["wood"]

    # Ground contact shadow & cinderblock feet (y=42..46)
    c.rect(4, 44, 43, 46, ink[1])
    for fx in (5, 37):
        c.rect(fx, 42, fx + 5, 45, cnc[0])
        c.rect(fx + 1, 43, fx + 4, 44, cnc[3])

    # Main bolted angle-iron & corrugated tin wardrobe box (x=5..42, y=6..43)
    c.rect(5, 6, 42, 43, kur[0])

    # 3/4 Slanted corrugated zinc roof plane (y=6..13)
    for rx in range(6, 42):
        shade = ibu[5] if rx % 3 == 0 else (ibu[4] if rx % 3 == 1 else ibu[2])
        if 27 <= rx <= 35:
            # Patched rusty tin sheet on right half of roof
            shade = cha[4] if rx % 3 == 0 else cha[3]
        c.vline(rx, 7, 12, shade)
    c.hline(6, 41, 7, stl[5])
    c.hline(6, 41, 13, stl[1])

    # Rolled olive bedroll strapped on top of wardrobe roof (x=9..24, y=3..9)
    c.rect(9, 4, 24, 9, mid[0])
    c.rect(10, 5, 23, 8, mid[3])
    c.hline(10, 23, 5, mid[5])
    c.vline(13, 4, 9, cha[3])  # leather tie straps
    c.vline(20, 4, 9, cha[3])

    # Left bay (x=6..23, y=14..42): closed vertical corrugated sheet-metal locker door
    for dx in range(7, 23):
        col = stl[4] if dx % 3 == 0 else (stl[3] if dx % 3 == 1 else stl[1])
        c.vline(dx, 15, 41, col)
    # Louver vents & rust streaks on left door
    for ly in (17, 19, 21):
        c.hline(10, 19, ly, kur[0])
    c.vline(12, 33, 41, cha[3])
    c.vline(13, 36, 41, cha[4])
    c.rect(20, 27, 22, 29, cha[6])  # brass padlock hasp

    # Center vertical angle-iron divider
    c.vline(23, 14, 42, kur[0])
    c.vline(24, 14, 42, stl[2])

    # Right bay (x=25..41, y=14..42): open locker compartment with hanging wasteland coat & boots!
    c.rect(25, 15, 40, 41, ink[0])
    c.hline(25, 40, 17, stl[4])  # iron clothes-hanger pipe
    # Hanging patched leather duster coat & red scarf
    c.rect(27, 18, 34, 33, cha[2])
    c.rect(28, 19, 33, 32, cha[4])
    c.vline(28, 19, 31, cha[5])
    c.rect(34, 18, 37, 28, aka[3])
    c.vline(35, 19, 27, aka[5])
    # Muddy survivor boots on bottom shelf (y=36..41)
    c.hline(25, 40, 35, wod[3])
    c.rect(28, 37, 31, 41, dwd[2])
    c.rect(33, 37, 36, 41, dwd[3])

    # Scrap leather retention straps buckled across right frame exterior
    for sy in (24, 33):
        c.hline(24, 42, sy, cha[3])
        c.hline(24, 42, sy + 1, cha[2])
        c.px(39, sy, stl[5])  # steel buckle

    return c


# ---------------------------------------------------------------------------
# 5. wl-w04-hom-ham — 64x32px (4x2, Class B)
# 천막 해먹 침대 프레임 — Canvas hammock slung between two welded iron A-frame posts.
# ---------------------------------------------------------------------------
def make_hom_ham() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    stl = R["steel"]
    kur = R["kuro"]
    cha = R["cha"]
    mid = R["midori"]
    mos = R["moss"]
    aka = R["aka"]
    kin = R["kinari"]
    strw = R["straw"]
    wod = R["wood"]
    dwd = R["darkwood"]

    # Ground shadow & low iron stabilizer runner bar connecting A-frames (y=27..30)
    c.rect(4, 28, 59, 30, ink[1])
    c.rect(7, 26, 56, 28, kur[0])
    c.hline(8, 55, 27, stl[2])

    # Pair of kicked-off leather boots resting under hammock (x=27..35, y=24..29)
    c.rect(27, 25, 30, 29, dwd[0])
    c.rect(28, 26, 29, 28, cha[3])
    c.rect(31, 25, 34, 29, dwd[0])
    c.rect(32, 26, 33, 28, cha[4])

    # Left & right welded scrap-iron A-frame end posts (x=3..12 and x=51..60, y=5..29)
    # Left A-frame
    c.line(8, 5, 4, 29, kur[0])
    c.line(9, 5, 5, 29, stl[4])
    c.line(9, 5, 13, 29, kur[0])
    c.line(8, 6, 12, 29, stl[2])
    c.hline(6, 11, 18, stl[3])
    c.rect(7, 5, 10, 7, cha[4])  # rusted top weld plate

    # Right A-frame
    c.line(54, 5, 50, 29, kur[0])
    c.line(55, 5, 51, 29, stl[3])
    c.line(55, 5, 59, 29, kur[0])
    c.line(54, 6, 58, 29, stl[4])
    c.hline(52, 57, 18, stl[3])
    c.rect(53, 5, 56, 7, cha[4])

    # Braided suspension ropes + wooden spreader bars
    c.line(9, 7, 15, 10, strw[4])
    c.line(9, 8, 14, 14, strw[3])
    c.line(54, 7, 48, 10, strw[4])
    c.line(54, 8, 49, 14, strw[3])
    c.line(15, 9, 13, 15, wod[4])
    c.line(48, 9, 50, 15, wod[4])

    # Slung 3/4 olive canvas hammock bed (x=14..49, catenary curve y=9..23)
    for hx in range(14, 50):
        t = (hx - 31.5) / 18.0
        sag = int(round(4.5 * (1.0 - t * t)))  # 0 at ends, +4..5 in center
        y_top = 9 + sag
        y_mid = 14 + sag
        y_bot = 17 + sag
        c.px(hx, y_top, mid[0])
        for yy in range(y_top + 1, y_mid + 1):
            c.px(hx, yy, mos[4] if yy == y_top + 1 else mid[4])
        for yy in range(y_mid + 1, y_bot):
            c.px(hx, yy, mid[2])
        c.px(hx, y_bot, mid[0])

    # Lumpy patched canvas pillow on left end of hammock (x=16..23, y=9..15)
    c.rect(16, 10, 22, 14, kin[1])
    c.rect(17, 10, 21, 13, kin[4])
    c.hline(17, 21, 10, kin[5])

    # Stitched orange-rust patch on center of hammock canvas (x=29..36, y=15..19)
    c.rect(29, 15, 35, 18, aka[4])
    c.hline(29, 35, 15, aka[5])
    c.px(29, 15, kin[4])
    c.px(35, 18, kin[4])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w04-hom-frg — 32x48px (2x3, Class A)
# 구형 녹슨 냉장고 — Rounded vintage refrigerator rusted and strapped shut with chain.
# ---------------------------------------------------------------------------
def make_hom_frg() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    kur = R["kuro"]
    crm = R["cream"]
    mos = R["moss"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow & stubby refrigerator feet (y=43..46)
    c.rect(5, 44, 26, 46, ink[1])
    c.rect(7, 43, 10, 45, kur[0])
    c.rect(21, 43, 24, 45, kur[0])

    # Rounded 1950s vintage fridge silhouette (x=6..25, y=4..44)
    c.rect(6, 7, 25, 43, stl[0])
    c.rect(7, 5, 24, 7, stl[0])
    c.hline(9, 22, 4, stl[0])

    # Domed 3/4 vintage faded mint-cream enamel top plane (y=5..12)
    c.hline(9, 22, 5, crm[5])
    c.rect(8, 6, 23, 8, crm[4])
    c.rect(7, 8, 24, 11, mos[4])
    c.hline(7, 24, 12, stl[1])  # upper door seam
    # Scavenged tin lunchbox resting on domed top (x=15..21, y=3..7)
    c.rect(15, 4, 21, 7, red[0])
    c.rect(16, 5, 20, 6, red[3])
    c.hline(17, 19, 3, stl[4])

    # Main rounded front refrigerator door (x=7..24, y=13..39)
    for fy in range(13, 40):
        for fx in range(7, 25):
            col = crm[4] if fx < 11 else (mos[4] if fx < 20 else mos[2])
            c.px(fx, fy, col)

    # Vintage chrome crest emblem & rusted dents/streaks
    c.hline(13, 18, 16, stl[6])
    c.px(15, 17, red[3])
    c.px(16, 17, red[3])
    # Rust patches & drips
    c.rect(8, 13, 10, 16, cha[3])
    c.vline(9, 17, 20, cha[4])
    c.rect(20, 34, 23, 38, cha[3])
    c.rect(10, 37, 14, 39, cha[2])

    # Chrome vertical latch handle on right side of door
    c.rect(21, 24, 22, 28, stl[5])
    c.px(21, 24, crm[6])

    # Heavy iron link chains wrapped twice around fridge + brass padlock!
    for cy in (20, 30):
        c.hline(5, 26, cy, kur[0])
        c.hline(5, 26, cy + 2, kur[0])
        for lx in range(6, 26):
            c.px(lx, cy + 1, stl[5] if lx % 2 == 0 else kur[2])
    # Diagonal chain join & chunky brass padlock in center (x=14..17, y=22..28)
    c.line(13, 21, 15, 29, stl[3])
    c.rect(14, 24, 17, 28, cha[2])
    c.rect(15, 25, 16, 27, cha[6])
    c.px(15, 25, yel[5])

    # Faded warning sticker above upper chain
    c.rect(9, 17, 11, 19, yel[4])
    c.px(10, 18, red[3])

    # Bottom compressor louver grille (y=40..42)
    c.rect(7, 40, 24, 42, kur[2])
    c.hline(9, 22, 41, kur[0])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w04-hom-shf — 48x48px (3x3, Class A)
# 우유 상자 책장 — Stacked plastic crates and planks holding scavenged books and tins.
# ---------------------------------------------------------------------------
def make_hom_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    blu = R["blue"]
    red = R["red"]
    mid = R["midori"]
    cha = R["cha"]
    yel = R["yellow"]
    stl = R["steel"]
    gls = R["glass"]
    fol = R["foliage"]

    # Ground contact shadow
    c.rect(4, 44, 43, 46, ink[1])
    c.hline(5, 42, 45, ink[0])

    # Three shelf tiers built of plastic milk crates on left/center/right + wood planks!
    tiers = [
        (12, blu, red),   # Top tier y=12..21
        (23, mid, blu),   # Mid tier y=23..32
        (34, cha, mid),   # Low tier y=34..43
    ]

    for idx, (ty, ramp_l, ramp_r) in enumerate(tiers):
        # Wooden plank bridging across top of this tier (3px thick 3/4 plank at y=ty-2..ty)
        c.rect(4, ty - 3, 43, ty, dwd[0])
        c.hline(5, 42, ty - 2, ced[5])
        c.hline(5, 42, ty - 1, wod[4])

        # Left & right plastic milk-crate columns with lattice grid texture + open dark cubbies
        # Left crate bay (x=5..22, y=ty+1..ty+9)
        c.rect(5, ty + 1, 22, ty + 9, ramp_l[0])
        c.frame(6, ty + 1, 21, ty + 9, ramp_l[3])
        c.vline(6, ty + 1, ty + 9, ramp_l[4])
        # Lattice waffle side strip (x=5..7)
        for wy in range(ty + 2, ty + 9, 2):
            c.px(6, wy, ramp_l[1])
        c.rect(8, ty + 2, 20, ty + 8, ink[0])

        # Right crate bay (x=25..42, y=ty+1..ty+9)
        c.rect(25, ty + 1, 42, ty + 9, ramp_r[0])
        c.frame(26, ty + 1, 41, ty + 9, ramp_r[3])
        c.vline(41, ty + 1, ty + 9, ramp_r[2])
        for wy in range(ty + 2, ty + 9, 2):
            c.px(41, wy, ramp_r[1])
        c.rect(27, ty + 2, 39, ty + 8, ink[0])

        # Center gap between crates (x=23..24) also shelved
        c.rect(23, ty + 1, 24, ty + 9, ink[1])

    # Fill cubbies with scavenged books, canned goods & water jugs:
    # Tier 1 left: colorful leaning books
    books1 = [(9, red[4]), (11, yel[4]), (13, blu[4]), (15, mid[5]), (17, cha[5])]
    for bx, bcol in books1:
        c.rect(bx, 15, bx + 1, 20, bcol)
    # Tier 1 right: stacked silver & red ration tins
    for tx in (28, 32, 36):
        c.rect(tx, 16, tx + 2, 20, stl[4])
        c.hline(tx, tx + 2, 18, red[3])

    # Tier 2 left: horizontal book stack + lantern jar
    c.hline(9, 15, 30, red[3])
    c.hline(9, 15, 29, yel[4])
    c.hline(10, 15, 28, blu[4])
    c.rect(17, 27, 19, 31, gls[4])
    # Tier 2 right: more books
    for bx, bcol in ((28, cha[5]), (30, red[3]), (32, yel[3]), (34, gls[4]), (36, mid[4])):
        c.rect(bx, 26, bx + 1, 31, bcol)

    # Tier 3 left: blue plastic water jug + crate supplies
    c.rect(9, 37, 13, 42, gls[3])
    c.vline(10, 37, 42, gls[5])
    c.px(11, 36, red[4])
    c.rect(15, 38, 19, 42, cha[4])
    # Tier 3 right: tool box & cans
    c.rect(28, 38, 34, 42, red[2])
    c.hline(29, 33, 38, red[4])
    c.rect(36, 38, 38, 42, stl[5])

    # Wider 3/4 top plank plane (x=4..43, y=7..11) + potted tin-can succulent & books on top!
    c.rect(4, 7, 43, 11, dwd[0])
    c.rect(5, 8, 42, 10, ced[4])
    c.hline(5, 42, 8, ced[5])
    # Tin-can hardy green plant on top-left (x=9..14, y=2..9)
    c.rect(10, 6, 13, 9, cha[4])
    c.vline(11, 6, 9, cha[6])
    c.ellipse(11.5, 4.5, 2.6, 2.0, fol[3])
    c.px(10, 3, fol[5])
    c.px(12, 3, fol[6])
    # Stacked books & mug on top-right
    c.rect(27, 6, 34, 8, blu[3])
    c.hline(28, 33, 6, blu[5])
    c.rect(28, 4, 33, 5, red[3])
    c.rect(37, 5, 39, 8, yel[4])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w04-hom-lnd — 64x48px (4x3, Class A)
# 빨래줄·누더기 건조대 — Rope clothesline strung between scrap poles with patched garments.
# ---------------------------------------------------------------------------
def make_hom_lnd() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]
    cnc = R["concrete"]
    cha = R["cha"]
    strw = R["straw"]
    mid = R["midori"]
    brk = R["brick"]
    kaw = R["kawara"]
    kin = R["kinari"]
    tel = R["teal"]
    gls = R["glass"]

    # Ground shadows under weighted tire bases & washbasin (leave airy gaps between!)
    c.ellipse(9, 43, 6.5, 2.5, ink[1])
    c.ellipse(54, 43, 6.5, 2.5, ink[1])
    c.ellipse(29, 44, 8.0, 2.2, ink[1])

    # Weighted scrap-tire & concrete pole bases on left & right (y=38..44)
    for bx in (9, 54):
        c.ellipse(bx, 41.5, 5.5, 2.8, asp[0])
        c.ellipse(bx, 41.0, 4.5, 2.0, asp[2])
        c.ellipse(bx, 40.5, 2.8, 1.3, cnc[3])

    # Rusted scrap-pipe vertical poles + 3/4 angled top T-bars (y=4..41)
    for px_c in (9, 54):
        c.rect(px_c - 1, 7, px_c + 1, 41, kur[0])
        c.vline(px_c, 8, 40, stl[3])
        c.px(px_c, 18, cha[4])
        c.px(px_c, 29, cha[3])
        # 3/4 T-crossbar at top (back hook y=5, front hook y=10)
        c.line(px_c - 3, 5, px_c + 3, 11, kur[0])
        c.line(px_c - 2, 5, px_c + 2, 10, cha[4])

    # Back clothesline rope (y=6..8) with two smaller background cloths
    for rx in range(7, 53):
        t = (rx - 30.0) / 23.0
        ry = int(round(8.0 - 2.0 * t * t))
        c.px(rx, ry, strw[2])
    c.rect(19, 8, 25, 19, strw[1])
    c.rect(20, 9, 24, 18, strw[3])
    c.rect(39, 8, 45, 20, cha[2])
    c.rect(40, 9, 44, 19, cha[3])

    # Front main clothesline rope (x=11..56, catenary y=10..13)
    def rope_y(x: int) -> int:
        t = (x - 33.5) / 22.5
        return int(round(13.0 - 2.5 * t * t))

    for rx in range(11, 57):
        c.px(rx, rope_y(rx), strw[4])

    # Garment 1 (x=13..22): Faded olive survivor jacket with sleeves & leather patch
    gy1 = rope_y(17)
    c.rect(13, gy1 + 1, 22, gy1 + 17, mid[0])
    c.rect(14, gy1 + 1, 21, gy1 + 16, mid[3])
    c.vline(14, gy1 + 1, gy1 + 15, mid[5])
    c.vline(17, gy1 + 2, gy1 + 16, mid[1])  # jacket zipper seam
    c.rect(18, gy1 + 8, 20, gy1 + 11, cha[4])  # stitched patch
    # Tattered hem notch
    c.px(16, gy1 + 17, None)
    c.px(20, gy1 + 17, None)
    c.px(14, gy1, cha[6])  # clothespins
    c.px(21, gy1, cha[6])

    # Garment 2 (x=25..32): Patched rust-maroon rag tunic
    gy2 = rope_y(28)
    c.rect(25, gy2 + 1, 32, gy2 + 14, brk[0])
    c.rect(26, gy2 + 1, 31, gy2 + 13, brk[3])
    c.hline(26, 31, gy2 + 2, brk[4])
    c.rect(27, gy2 + 6, 29, gy2 + 9, strw[4])
    c.px(26, gy2, cha[6])
    c.px(31, gy2, cha[6])

    # Garment 3 (x=35..43): Patched slate-denim work trousers (two distinct legs!)
    gy3 = rope_y(39)
    c.rect(35, gy3 + 1, 43, gy3 + 7, kaw[0])
    c.rect(36, gy3 + 1, 42, gy3 + 6, kaw[4])
    # Left & right pant legs
    c.rect(35, gy3 + 7, 38, gy3 + 20, kaw[0])
    c.rect(36, gy3 + 7, 37, gy3 + 19, kaw[4])
    c.rect(40, gy3 + 7, 43, gy3 + 20, kaw[0])
    c.rect(41, gy3 + 7, 42, gy3 + 19, kaw[3])
    c.rect(36, gy3 + 12, 37, gy3 + 14, cha[5])  # knee patch
    c.px(36, gy3, cha[6])
    c.px(42, gy3, cha[6])

    # Garment 4 (x=46..52): Striped tattered towel
    gy4 = rope_y(49)
    c.rect(46, gy4 + 1, 52, gy4 + 13, kin[0])
    c.rect(47, gy4 + 1, 51, gy4 + 12, kin[4])
    c.hline(47, 51, gy4 + 4, tel[3])
    c.hline(47, 51, gy4 + 9, tel[3])
    c.px(47, gy4, cha[6])
    c.px(51, gy4, cha[6])

    # Galvanized steel washbasin tub with soapy water on the ground (x=22..36, y=37..44)
    c.rect(22, 38, 36, 44, stl[0])
    c.rect(23, 40, 35, 43, stl[3])
    c.hline(23, 35, 41, stl[2])
    c.ellipse(29.0, 38.5, 6.8, 2.0, stl[0])
    c.ellipse(29.0, 38.5, 5.8, 1.4, gls[4])
    c.hline(26, 31, 38, gls[6])  # suds glint

    return c


# ---------------------------------------------------------------------------
# 9. wl-w04-hom-lmp — 32x32px (2x2, Class C)
# 병 스탠드 탁상 램프 — Small end-crate holding a homemade bottle-and-wire warm lamp.
# ---------------------------------------------------------------------------
def make_hom_lmp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    wod = R["wood"]
    ced = R["cedar"]
    dwd = R["darkwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    tel = R["teal"]
    gls = R["glass"]
    red = R["red"]
    blu = R["blue"]
    kur = R["kuro"]

    # Ground contact shadow
    c.rect(5, 28, 26, 30, ink[1])
    c.hline(7, 24, 29, ink[0])

    # Upended wooden end-crate stand (x=6..25, y=14..29)
    c.rect(6, 14, 25, 29, dwd[0])
    # 3/4 Wooden crate top plane bathed in warm golden lamplight (y=15..19)
    c.rect(7, 15, 24, 19, ced[4])
    c.hline(7, 24, 15, ced[5])
    c.ellipse(15.5, 17.0, 5.5, 2.0, cha[6])
    c.ellipse(15.5, 17.0, 3.2, 1.2, cha[7])

    # Crate front frame + open dark cubby with two scavenged books inside (y=20..28)
    c.rect(7, 20, 24, 28, wod[3])
    c.rect(9, 21, 22, 27, ink[0])
    # Leaning small books & tin inside crate cubby
    c.rect(10, 22, 12, 27, red[3])
    c.rect(13, 23, 15, 27, blu[4])
    c.rect(18, 24, 21, 27, cha[4])

    # Trailing black lamp power cord down right side
    c.vline(25, 17, 28, kur[1])
    c.hline(25, 28, 28, kur[1])

    # Salvaged teal-glass bottle lamp base (x=13..18, y=9..17)
    c.rect(13, 11, 18, 17, tel[0])
    c.rect(14, 12, 17, 16, tel[3])
    c.vline(14, 12, 16, gls[5])  # glass reflection
    c.rect(15, 9, 16, 11, tel[4])
    # Copper wire coil around bottle neck
    c.hline(14, 17, 13, cha[6])
    c.hline(14, 17, 15, cha[5])

    # Homemade patched parchment-and-wire conical lampshade glowing warm amber (x=10..21, y=2..9)
    c.hline(13, 18, 2, cha[1])
    c.rect(12, 3, 19, 4, aka[5])
    c.rect(11, 5, 20, 6, aka[6])
    c.rect(10, 7, 21, 8, aka[7])
    c.hline(10, 21, 9, cha[2])
    # Left/right dark wire shade ribs + stitched patch seam + bright bulb core underneath
    c.line(13, 2, 10, 8, cha[2])
    c.line(18, 2, 21, 8, cha[2])
    c.vline(16, 3, 8, cha[4])
    c.hline(14, 17, 8, yel[5])
    c.hline(14, 17, 9, yel[5])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w04-hom-rug — 48x32px (3x2, Class D, decal=true)
# 기워 만든 숙소 러그 — Flat patchwork stitched fabric floor rug decal.
# ---------------------------------------------------------------------------
def make_hom_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ear = R["earth"]
    soi = R["soil"]
    strw = R["straw"]
    rft = R["rooftile"]
    mos = R["moss"]
    kaw = R["kawara"]
    ced = R["cedar"]

    # Short frayed yarn fringe tassels on left (x=2..4) and right (x=43..45) ends
    for fy in range(6, 26, 2):
        c.hline(2, 4, fy, strw[3] if (fy // 2) % 2 == 0 else ear[3])
        c.hline(43, 45, fy, strw[2] if (fy // 2) % 2 == 0 else ear[2])

    # Outer muted woven border (x=4..43, y=5..26) — calm low-contrast walkable floor decal
    c.rect(4, 5, 43, 26, soi[1])
    c.rect(5, 6, 42, 25, ear[2])

    # Quilted patchwork fabric rectangles inside (x=6..41, y=7..24)
    patches = [
        (6, 7, 17, 15, rft[2], rft[3]),     # Top-left muted terracotta
        (18, 7, 29, 14, ear[3], ced[3]),    # Top-center oatmeal burlap
        (30, 7, 41, 16, kaw[2], kaw[3]),    # Top-right faded slate denim
        (6, 16, 15, 24, mos[2], mos[3]),    # Bottom-left olive drab canvas
        (16, 15, 29, 24, kaw[2], kaw[3]),   # Bottom-center indigo cloth
        (30, 17, 41, 24, rft[2], rft[3]),   # Bottom-right muted rust wool
    ]

    for x0, y0, x1, y1, c_base, c_weave in patches:
        for py in range(y0, y1 + 1):
            for px_i in range(x0, x1 + 1):
                # Subtle 2px woven herringbone texture (no 1px harsh noise)
                col = c_weave if ((px_i // 2) + py) % 3 == 0 else c_base
                c.px(px_i, py, col)

    # Coarse hand-sewn whip-stitch seams joining patches
    c.vline(17, 7, 15, soi[1])
    c.vline(15, 16, 24, soi[1])
    c.vline(29, 7, 24, soi[1])
    c.hline(6, 17, 15, soi[1])
    c.hline(18, 29, 14, soi[1])
    c.hline(30, 41, 16, soi[1])
    for sx in range(8, 40, 3):
        sy = 15 if sx < 18 else (14 if sx < 30 else 16)
        c.px(sx, sy, strw[4])
    for sy in range(8, 24, 3):
        c.px(29, sy, strw[4])
        c.px(17 if sy <= 15 else 15, sy, strw[4])

    # Small ragged notch on bottom edge for lived-in wasteland character
    c.px(22, 26, None)
    c.px(23, 26, None)
    c.px(22, 25, soi[1])
    c.px(23, 25, soi[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w04-hom-sof", 4, 2, "Class B", make_hom_sof),
    ("wl-w04-hom-stv", 2, 3, "Class A", make_hom_stv),
    ("wl-w04-hom-tbl", 3, 2, "Class B", make_hom_tbl),
    ("wl-w04-hom-wrd", 3, 3, "Class A", make_hom_wrd),
    ("wl-w04-hom-ham", 4, 2, "Class B", make_hom_ham),
    ("wl-w04-hom-frg", 2, 3, "Class A", make_hom_frg),
    ("wl-w04-hom-shf", 3, 3, "Class A", make_hom_shf),
    ("wl-w04-hom-lnd", 4, 3, "Class A", make_hom_lnd),
    ("wl-w04-hom-lmp", 2, 2, "Class C", make_hom_lmp),
    ("wl-w04-hom-rug", 3, 2, "Class D (decal)", make_hom_rug),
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
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl04_survival_gear_relics - Batch wl04_b02 Scrap Furniture & Shelter Props (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(62, 72, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
