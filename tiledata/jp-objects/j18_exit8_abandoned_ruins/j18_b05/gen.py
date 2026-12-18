#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J18 Exit 8 & Abandoned Ruins — Batch j18_b05
(폐교(Abandoned School) 교실·복도·신발장 10종:
 쓰러지고 부서진 폐교 나무 책걸상과 덩굴·금가고 색바랜 폐교 교실 칠판·
 이끼 낀 폐교 현관 목제 신발장(게타바코)·곰팡이 슨 교과서 쌓인 폐교 교탁·
 덩굴 뻗어 들어온 깨진 폐교 목조 창문·먼지와 거미줄 낀 멈춘 학교 벽시계·
 문 떨어진 폐교 교실 청소도구함·그물 찢어진 폐교 체육관 녹슨 농구대·
 낙엽·이끼 가득한 폐교 복도 타일 수돗가·폐교 마루에 흩어진 낙엽과 찢긴 공책)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [hex_to_rgba(c) for c in ramp] for name, ramp in data["ramps"].items()}


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class PixelCanvas:
    """Strict palette-locked, binary-alpha pixel canvas for 1-pass pixel authoring."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Alpha violation: {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 violation"
                assert c[:3] in ALLOWED_RGB, f"Palette violation: {c}"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / max(rx, 0.01)) ** 2 + ((y - cy) / max(ry, 0.01)) ** 2 <= 1.0:
                    self.px(x, y, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Abandoned School Vegetation & Decay Helpers
# ---------------------------------------------------------------------------
def _draw_ivy_cluster(c: PixelCanvas, cx: int, cy: int, size: int = 2) -> None:
    """Draws a crisp layered emerald ivy leaf cluster (no blurry blobs)."""
    fl = P["foliage"]
    gn = P["green"]
    c.px(cx, cy, fl[2])
    c.px(cx - 1, cy, fl[3])
    c.px(cx + 1, cy, fl[1])
    c.px(cx, cy - 1, fl[4])
    c.px(cx, cy + 1, fl[1])
    if size >= 2:
        c.px(cx - 1, cy - 1, fl[5])
        c.px(cx + 1, cy - 1, gn[3])
        c.px(cx - 1, cy + 1, fl[2])
    if size >= 3:
        c.px(cx - 2, cy, fl[3])
        c.px(cx, cy - 2, fl[5])
        c.px(cx + 2, cy, fl[2])


def _draw_moss_patch(c: PixelCanvas, x0: int, y0: int, w: int, h: int) -> None:
    """Draws low-profile velvety moss creeping over damp wood or tile."""
    ms = P["moss"]
    fl = P["foliage"]
    for dy in range(h):
        for dx in range(w):
            v = (dx * 3 + dy * 5) % 4
            if (dx in (0, w - 1) and dy in (0, h - 1)) and w > 2:
                continue
            tone = ms[4] if dy == 0 and v < 2 else (ms[3] if v != 3 else fl[2])
            if dy == h - 1:
                tone = ms[1]
            c.px(x0 + dx, y0 + dy, tone)


def _draw_autumn_leaf(c: PixelCanvas, x: int, y: int, variant: int = 0) -> None:
    """Draws a 2-3px dry autumn leaf (maple crimson, ochre, or dry russet)."""
    og = P["orange"]
    mp = P["maple"]
    rt = P["rooftile"]
    sw = P["straw"]
    if variant % 4 == 0:
        c.px(x, y, og[4])
        c.px(x + 1, y, og[3])
        c.px(x, y + 1, rt[3])
    elif variant % 4 == 1:
        c.px(x, y, mp[4])
        c.px(x + 1, y, mp[5])
        c.px(x + 1, y + 1, mp[2])
    elif variant % 4 == 2:
        c.px(x, y, sw[4])
        c.px(x + 1, y, rt[4])
        c.px(x, y + 1, sw[2])
    else:
        c.px(x, y, rt[5])
        c.px(x - 1, y + 1, rt[3])


# ---------------------------------------------------------------------------
# 1. jp-j18-school-desk-br (3x2 = 48x32, Class B)
# Tipped and splintered old wooden Japanese school desk and rusted steel chair
# covered in dust and green ivy.
# ---------------------------------------------------------------------------
def gen_school_desk_br() -> None:
    c = PixelCanvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["steel"]
    ch = P["cha"]
    br = P["brick"]
    kr = P["kuro"]
    sn = P["stone"]
    cr = P["cream"]
    fl = P["foliage"]

    # --- GROUND CONTACT SHADOWS (y=23..29) ---
    c.rect(4, 25, 29, 28, kr[1])
    c.hline(5, 28, 29, kr[2])
    c.rect(28, 22, 44, 28, kr[1])
    c.hline(30, 43, 29, kr[2])

    # --- REAR TUBULAR STEEL DESK LEGS (depth-offset higher & darker) ---
    # Rear-left leg (x=5..6, y=14..23)
    c.vline(5, 14, 23, st[2])
    c.vline(6, 14, 23, st[1])
    c.px(5, 18, ch[2])  # rust spot
    c.rect(5, 23, 6, 24, kr[0])  # rubber foot cap
    # Rear-right leg (x=25..26, y=15..24, slightly buckled)
    c.vline(25, 15, 23, st[2])
    c.vline(26, 15, 23, ch[2])
    c.px(26, 24, kr[0])

    # Side stretcher bars connecting front and rear legs
    c.line(5, 21, 7, 25, st[2])
    c.line(25, 22, 26, 26, ch[2])

    # --- SHEET-METAL UNDER-DESK BOOK BOX (x=6..26, y=13..18) ---
    c.rect(6, 14, 25, 18, st[2])
    c.hline(6, 25, 14, st[1])  # under-desktop eave shadow
    c.rect(8, 15, 23, 17, dw[0])  # recessed dark cubby opening
    c.hline(8, 23, 17, st[3])  # inner metal floor lip
    c.px(11, 18, ch[3])
    c.px(19, 18, br[2])  # rusted bottom lip
    # Crumpled yellowed worksheet sticking out of the desk cubby
    c.rect(10, 15, 15, 17, cr[4])
    c.hline(11, 14, 15, cr[5])
    c.px(15, 18, cr[3])

    # --- FRONT TUBULAR STEEL DESK LEGS (foreground, rusted steel) ---
    # Front-left straight leg (x=7..8, y=15..27)
    c.vline(7, 15, 26, st[4])
    c.vline(8, 15, 26, st[2])
    c.px(7, 20, ch[3])
    c.px(8, 21, br[2])
    c.rect(7, 26, 8, 27, kr[0])
    # Front-right bent/collapsed leg (x=24..27, y=16..27)
    c.line(24, 16, 26, 22, st[3])
    c.line(25, 16, 27, 22, ch[2])
    c.line(26, 22, 24, 26, ch[3])
    c.line(27, 22, 25, 26, br[2])
    c.rect(24, 26, 25, 27, kr[0])
    # Side bag hook on left frame
    c.px(5, 15, st[4])
    c.px(4, 16, ch[3])

    # --- SPLINTERED & SLIGHTLY CANTED 3/4 WOODEN DESKTOP (x=3..28, y=5..14) ---
    # 7px deep 3/4 top face: left side intact (y=5..11), right corner sagging + splintered (y=6..13)
    c.box(3, 5, 22, 12, wd[0])
    c.rect(4, 6, 21, 11, cd[3])
    # Woodgrain planks & dusty patches across desktop
    c.hline(4, 20, 6, cd[4])
    c.hline(5, 18, 8, wd[4])
    c.hline(4, 19, 10, cd[2])
    # Dust film patch on upper-left desktop
    c.rect(5, 7, 10, 8, sn[4])
    c.px(11, 7, sn[5])
    # Front 1px desktop bevel highlight + 1px thickness
    c.hline(4, 20, 11, cd[5])
    c.hline(3, 21, 12, wd[2])
    c.hline(4, 20, 13, dw[1])

    # Jagged splintered right third of desktop (x=20..28, y=6..14)
    # Deep V-shaped fracture gap revealing cubby darkness below
    c.rect(21, 7, 27, 12, cd[2])
    c.hline(22, 27, 6, wd[0])
    c.vline(28, 7, 13, wd[0])
    c.hline(22, 27, 13, wd[1])
    # Jagged crack fissure & pale raw wood splinters
    c.line(20, 6, 22, 11, dw[0])
    c.line(21, 7, 23, 12, dw[0])
    c.px(20, 8, cd[5])
    c.px(23, 9, cd[5])
    c.px(22, 10, cd[6])
    c.hline(23, 27, 12, cd[4])
    # Fallen wood splinters on the floor below the broken corner
    c.line(20, 26, 22, 27, cd[4])
    c.px(18, 28, cd[5])
    c.px(27, 28, wd[4])

    # --- TIPPED / FALLEN CLASSROOM CHAIR ON RIGHT (3/4 top-down fallen geometry, x=29..45, y=13..28) ---
    # Chair has fallen backward onto the floor toward the right:
    # Backrest plywood slab lying nearly flat on floor (x=38..45, y=16..24, 3/4 top plane visible)
    c.box(38, 16, 45, 23, wd[0])
    c.rect(39, 17, 44, 21, cd[3])
    c.hline(39, 44, 21, cd[4])
    c.hline(39, 44, 22, wd[2])  # 1px thickness of fallen backrest slab
    c.rect(40, 18, 42, 19, sn[4])  # dust on fallen backrest

    # Rusted steel chair frame tubes lying on their back & projecting legs upward-left in 3/4
    c.hline(33, 39, 18, st[3])
    c.hline(33, 39, 22, ch[2])
    # Tilted plywood seat slab (3/4 angled plane facing upper-left/top, x=31..37, y=14..23)
    c.box(31, 14, 37, 23, wd[0])
    c.rect(32, 15, 36, 21, cd[2])
    c.vline(32, 15, 21, cd[4])  # lit upper-left seat edge
    c.hline(32, 36, 15, cd[4])
    c.hline(32, 36, 22, wd[1])  # lower seat thickness
    c.px(34, 18, sn[3])

    # Four chair legs sticking out toward left/front in 3/4 perspective (rusted steel + rubber tips)
    # Upper two legs (tilted forward-left)
    c.line(31, 15, 27, 13, st[4])
    c.px(27, 13, kr[0])
    c.line(31, 20, 27, 19, ch[3])
    c.px(27, 19, kr[0])
    # Lower two legs resting toward floor
    c.line(35, 15, 33, 11, st[3])
    c.px(33, 11, kr[0])
    c.line(35, 23, 32, 26, st[2])
    c.px(33, 25, br[2])
    c.px(32, 26, kr[0])

    # --- CREEPING GREEN IVY OVERGROWING LEG, DESKTOP & FALLEN CHAIR ---
    # Vine climbing front-left leg onto desktop
    c.line(6, 26, 7, 18, fl[1])
    c.line(7, 18, 12, 11, fl[2])
    c.line(12, 11, 17, 9, fl[2])
    _draw_ivy_cluster(c, 7, 22, 1)
    _draw_ivy_cluster(c, 9, 13, 2)
    _draw_ivy_cluster(c, 14, 9, 2)
    _draw_ivy_cluster(c, 18, 8, 1)
    # Second vine creeping over splintered right corner onto fallen chair
    c.line(26, 26, 29, 20, fl[1])
    c.line(29, 20, 35, 19, fl[2])
    c.line(35, 19, 41, 20, fl[2])
    _draw_ivy_cluster(c, 28, 22, 2)
    _draw_ivy_cluster(c, 34, 19, 2)
    _draw_ivy_cluster(c, 41, 21, 1)

    c.save("jp-j18-school-desk-br")


# ---------------------------------------------------------------------------
# 2. jp-j18-school-chalk-ab (4x2 = 64x32, Class A)
# Cracked dark-green abandoned Japanese classroom blackboard with faded chalk
# date, peeling notices and broken chalk ledge.
# ---------------------------------------------------------------------------
def gen_school_chalk_ab() -> None:
    c = PixelCanvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    md = P["midori"]
    gn = P["green"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    cn = P["concrete"]
    sn = P["stone"]
    kr = P["kuro"]
    ch = P["cha"]
    og = P["orange"]
    bl = P["blue"]
    pk = P["pink"]
    yl = P["yellow"]
    ms = P["moss"]

    # --- LOWER WALL / FLOOR PROJECTION SHADOW (y=28..30) ---
    c.rect(3, 28, 61, 30, kr[1])
    c.hline(5, 59, 30, kr[2])

    # --- CLASS A 3/4 WOODEN HEADER CABINET / CHALKBOARD OVERHANG LINTEL (x=2..61, y=2..8) ---
    # 5px deep 3/4 top surface (y=2..6) + 1px front edge (y=7) + 1px eave shadow (y=8)
    c.box(2, 2, 61, 7, wd[0])
    c.rect(3, 3, 60, 6, wd[4])
    c.hline(3, 60, 3, cd[4])
    # Dust accumulation & moss patches on top of blackboard header shelf
    c.rect(6, 4, 18, 5, sn[4])
    c.rect(42, 4, 54, 5, sn[4])
    _draw_moss_patch(c, 4, 3, 5, 3)
    # Small classroom PA speaker box mounted centrally on top of the header (x=27..36, y=1..6)
    c.box(27, 1, 36, 6, dw[0])
    c.rect(28, 2, 35, 3, cr[3])  # speaker top plane
    c.hline(28, 35, 4, cr[4])    # speaker front bevel
    c.rect(28, 5, 35, 5, st[2])  # speaker mesh grille
    for sx in range(29, 35, 2):
        c.px(sx, 5, kr[0])

    # Header front edge highlight (y=7) and deep under-overhang eave shadow (y=8)
    c.hline(3, 60, 7, cd[5])
    c.hline(2, 61, 8, dw[0])

    # --- WOODEN OUTER FRAME & RECESSED DARK-GREEN SLATE BOARD (x=2..61, y=9..25) ---
    c.box(2, 9, 61, 25, wd[0])
    # Vertical side wood trim pillars (2px wide each)
    c.rect(3, 9, 4, 24, wd[3])
    c.vline(4, 9, 24, cd[4])
    c.rect(59, 9, 60, 24, wd[2])
    c.vline(59, 9, 24, wd[3])

    # Dark-green blackboard slate surface (x=5..58, y=9..23)
    c.rect(5, 9, 58, 23, md[2])
    c.hline(5, 58, 9, md[0])   # recessed frame shadow at top of slate
    c.vline(5, 9, 23, md[1])   # left inner recess shadow
    # Subtle faded chalk-dust eraser smears across center slate
    c.rect(18, 12, 43, 19, md[3])
    c.rect(22, 13, 38, 17, md[4])
    c.rect(25, 15, 34, 18, md[3])
    # Darker weathered bottom corners of slate
    c.rect(6, 19, 15, 23, md[1])
    c.rect(47, 20, 58, 23, gn[0])

    # --- STRUCTURAL CRACKS & CHIPPED SLATE EXPOSING PLASTER BACKING ---
    # Major jagged crack from top-center-right (x=41, y=9) down to (x=34, y=23)
    c.line(41, 9, 38, 15, md[0])
    c.line(38, 15, 39, 18, kr[0])
    c.line(39, 18, 35, 23, md[0])
    # Branch crack + missing slate chip exposing grey backing plaster
    c.line(38, 15, 43, 18, md[0])
    c.rect(37, 15, 38, 16, cn[3])
    c.px(36, 16, md[5])  # chipped chalky edge highlight
    # Secondary hairline crack near lower-left
    c.line(16, 18, 19, 23, md[0])

    # --- FADED JAPANESE VERTICAL CHALK DATE & DUTY ROSTER ON RIGHT (x=50..57, y=10..22) ---
    # Vertical white divider line
    c.vline(49, 10, 22, md[5])
    c.px(49, 15, md[2])  # faded break in line
    # Faded chalk kanji/numbers column ('10 / 月 / 24 / 日 / 日直')
    for cy_mark in (11, 13, 16, 18, 21):
        c.px(53, cy_mark, cw[4])
        c.px(54, cy_mark, md[6])
    c.px(52, 12, md[5])
    c.px(55, 17, cw[3])
    c.px(52, 20, md[6])
    c.px(55, 21, md[5])

    # Faded chalk math diagram / writing remnants in center
    c.hline(21, 26, 13, cw[3])
    c.hline(21, 24, 15, md[6])
    c.box(29, 12, 34, 16, md[6])
    c.line(29, 16, 34, 12, cw[3])
    c.px(23, 18, cw[4])
    c.hline(25, 29, 18, md[5])

    # --- PEELING YELLOWED CLASSROOM NOTICES TAPED ON LEFT SLATE (x=7..16, y=11..21) ---
    # Notice 1: slightly askew yellowed timetable sheet with curled top-right corner
    c.rect(7, 11, 12, 17, cr[4])
    c.hline(7, 10, 11, cr[5])
    c.px(12, 11, md[2])       # missing/curled corner
    c.px(11, 12, cr[6])       # bright underside of curled paper flap
    c.hline(8, 11, 13, sn[3]) # tiny printed text rows
    c.hline(8, 10, 15, sn[3])
    c.px(9, 11, rd_pin := P["red"][3])  # red magnet button holding paper

    # Notice 2: torn smaller memo sagging lower down (x=12..16, y=16..21)
    c.rect(13, 16, 16, 20, wh[3])
    c.px(13, 21, wh[2])  # torn bottom tail
    c.hline(14, 15, 18, cw[1])
    c.px(14, 16, yl[4])  # yellow magnet

    # --- PROTRUDING 3/4 BROKEN CHALK LEDGE & ERASER TRAY (x=2..61, y=24..28) ---
    # Left & center intact ledge (x=2..42): 3px 3/4 tray top (y=24..26) + 2px front lip (y=27..28)
    c.rect(2, 24, 42, 25, st[4])
    c.hline(3, 41, 24, st[3])  # dusty aluminum/steel chalk trough interior
    c.hline(2, 42, 26, st[5])  # bright front lip edge
    c.hline(2, 42, 27, st[2])  # front apron
    c.hline(2, 42, 28, st[0])  # bottom outline

    # Broken, detached & sagging right section of chalk ledge (x=43..60, tilting down y=25..29)
    c.px(43, 25, kr[0])  # snap gap
    c.line(44, 25, 60, 27, st[3])
    c.line(44, 26, 60, 28, st[4])
    c.line(44, 27, 60, 29, ch[2])  # rusted underside of sagging tray
    c.px(52, 27, ch[3])

    # Vintage Japanese corduroy/orange-sponge blackboard eraser (kokuban-keshi) on tray (x=10..14, y=23..25)
    c.rect(10, 23, 14, 24, og[4])  # orange sponge body
    c.hline(10, 14, 23, bl[2])     # navy plastic grip strap on top
    c.hline(10, 14, 25, wh[3])     # chalk-dusted felt bottom pad

    # Scattered broken chalk sticks (white, yellow, pink) in trough
    c.hline(20, 22, 25, wh[6])
    c.hline(26, 27, 25, yl[5])
    c.hline(32, 34, 25, pk[4])
    c.px(48, 27, wh[5])  # chalk piece rolling down broken right tray

    c.save("jp-j18-school-chalk-ab")


# ---------------------------------------------------------------------------
# 3. jp-j18-school-locker-a (4x3 = 64x48, Class A)
# Moss-crept abandoned Japanese school wooden entrance shoe-cubby rack
# (getabako) with broken slats and one lone dusty indoor slipper.
# ---------------------------------------------------------------------------
def gen_school_locker_a() -> None:
    c = PixelCanvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    sn = P["stone"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    kr = P["kuro"]
    ms = P["moss"]
    fl = P["foliage"]

    # --- GROUND CONTACT SHADOW (x=5..61, y=42..46) ---
    c.rect(5, 43, 61, 45, kr[1])
    c.hline(7, 60, 46, kr[2])

    # --- CLASS A 3/4 WOODEN CABINET TOP PLANE (7px deep: y=3..9, front edge y=10, eave y=11) ---
    c.box(4, 3, 59, 43, dw[0])
    # Top plane fill (x=5..58, y=4..9)
    c.rect(5, 4, 58, 9, wd[4])
    c.hline(5, 58, 4, cd[4])
    # Wood plank seam & weathered grain across cabinet top
    c.hline(5, 58, 7, wd[3])
    for gx in (13, 27, 41, 51):
        c.hline(gx, gx + 4, 5, cd[3])
        c.hline(gx - 3, gx + 1, 8, wd[5])
    # Thick dust patches on right & center top
    c.rect(24, 5, 36, 6, sn[4])
    c.rect(45, 6, 55, 8, sn[3])
    c.hline(47, 53, 6, sn[4])

    # 1px crisp front edge highlight (y=10) + 1px deep overhang shadow (y=11)
    c.hline(5, 58, 10, cd[5])
    c.hline(5, 58, 11, dw[1])

    # --- FRONT WOODEN CASEWORK & 6x4 OPEN SHOE CUBBIES (y=12..41) ---
    # Outer vertical stiles (x=5..6 and x=57..58) & bottom plinth (y=40..42)
    c.rect(5, 12, 58, 42, wd[3])
    c.vline(5, 12, 42, wd[4])
    c.vline(58, 12, 42, wd[2])
    # Recessed toe-kick plinth at bottom (y=41..42)
    c.rect(6, 41, 57, 42, dw[1])
    c.hline(6, 57, 40, wd[4])

    # 6 columns of cubbies across x=7..56:
    # Column widths: 7px interior + 1px divider -> cols at x0 = 7, 15, 23, 31, 39, 47 (last col 47..55, x=56 inner stile)
    col_starts = [7, 15, 23, 31, 39, 47]
    # 4 rows of cubbies across y=13..39:
    # Each cubby 5px tall interior + 2px shelf thickness -> y0 = 13, 20, 27, 34
    row_starts = [13, 20, 27, 34]

    for r_idx, ry in enumerate(row_starts):
        # Horizontal shelf plank below this row (ry+5 .. ry+6)
        sy = ry + 5
        c.hline(7, 56, sy, cd[4])      # lit top edge of shelf lip
        c.hline(7, 56, sy + 1, wd[2])  # front face of shelf plank

        for c_idx, cx in enumerate(col_starts):
            cw_end = cx + 6 if c_idx < 5 else 55
            # Dark recessed cubby back & upper shadow
            c.rect(cx, ry, cw_end, ry + 4, dw[0])
            c.hline(cx, cw_end, ry + 1, dw[1])
            # Visible 3/4 interior cubby floor (2px deep wood floor inside each compartment!)
            c.hline(cx, cw_end, ry + 3, wd[2])
            c.hline(cx, cw_end, ry + 4, wd[3])
            c.px(cx, ry + 4, cd[3])  # subtle left rim bounce light

            # Faded tiny student name-label sticker on front shelf lip (some missing/peeling)
            if (r_idx + c_idx * 2) % 3 != 0:
                lx = cx + 2
                c.hline(lx, lx + 2, sy, cr[4] if (r_idx + c_idx) % 2 == 0 else wh[3])

        # Vertical dividers between columns
        for c_idx in range(1, 6):
            vx = col_starts[c_idx] - 1
            c.vline(vx, ry, ry + 6, wd[3])
            c.px(vx, ry, dw[2])

    # --- BROKEN SLATS & COLLAPSED CUBBY DIVIDERS (authentic abandoned decay) ---
    # 1) Row 1-2, Col 4 (x=31..38, y=18..25): shelf plank snapped & collapsed diagonally!
    c.rect(31, 18, 37, 24, dw[0])  # merge broken cavity
    c.line(31, 18, 37, 23, cd[4])  # fallen diagonal shelf slat resting inside lower cubby
    c.line(31, 19, 37, 24, wd[2])
    c.px(34, 18, cd[5])            # bright raw splinter stub

    # 2) Row 3, Col 5-6 vertical divider (x=46, y=27..32) smashed out
    c.vline(46, 28, 31, dw[0])
    c.px(46, 27, cd[4])  # splintered top stub
    c.px(46, 31, wd[4])  # splintered bottom stub
    # Fallen broken wooden slat lying on the floor in front of right cubbies (x=43..52, y=44..45)
    c.hline(43, 51, 44, cd[4])
    c.hline(44, 52, 45, wd[2])

    # --- LONE DUSTY JAPANESE INDOOR SLIPPER (UWABAKI) IN ROW 3, COL 2 (x=15..21, y=27..31) ---
    # Classic white canvas uwabaki with red rubber toe cap tucked slightly askew
    c.rect(16, 29, 20, 31, wh[4])
    c.hline(17, 19, 29, wh[5])
    c.px(16, 30, rd[3])  # red rubber toe band facing front-left
    c.px(17, 30, rd[4])
    c.px(19, 30, dw[1])  # dark inner foot opening of the slipper
    c.px(20, 31, sn[3])  # dusty heel

    # Crumpled dusty shoe-bag / rag in Row 4, Col 1 (x=8..11, y=36..38)
    c.rect(8, 37, 10, 38, sn[3])
    c.px(9, 36, cr[3])

    # --- CREEPING EMERALD MOSS & DAMP MILDEW ---
    # Heavy mossblanket creeping over top-left roof edge down left stile & lower-left cubbies
    _draw_moss_patch(c, 5, 4, 11, 5)
    _draw_moss_patch(c, 4, 9, 6, 8)
    _draw_moss_patch(c, 4, 33, 8, 11)
    _draw_ivy_cluster(c, 6, 17, 2)
    _draw_ivy_cluster(c, 8, 39, 2)
    # Smaller damp moss patch at bottom-right base
    _draw_moss_patch(c, 53, 38, 6, 6)
    # Stray dry autumn leaf blown into bottom-center floor
    _draw_autumn_leaf(c, 26, 44, 0)

    c.save("jp-j18-school-locker-a")


# ---------------------------------------------------------------------------
# 4. jp-j18-school-podium-a (3x2 = 48x32, Class B)
# Weathered abandoned classroom teacher's podium piled with damp yellowed
# textbooks and a cracked dusty globe.
# ---------------------------------------------------------------------------
def gen_school_podium_a() -> None:
    c = PixelCanvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    sw = P["straw"]
    nv = P["navy"]
    br = P["brick"]
    tl = P["teal"]
    gl = P["glass"]
    yl = P["yellow"]
    ch = P["cha"]
    ms = P["moss"]
    sn = P["stone"]
    kr = P["kuro"]

    # --- GROUND CONTACT SHADOW (x=6..44, y=27..30) ---
    c.rect(6, 28, 44, 29, kr[1])
    c.hline(8, 43, 30, kr[2])

    # --- LOWER WOODEN PODIUM BODY (x=7..40, y=16..28) ---
    c.box(7, 16, 40, 28, dw[0])
    c.rect(8, 17, 39, 27, wd[3])
    c.hline(8, 39, 17, dw[1])  # deep eave shadow directly under desktop overhang
    c.vline(8, 18, 27, wd[4])  # left lit corner stile
    c.vline(39, 18, 27, wd[2])

    # Two classic recessed front wooden panels (left x=10..22, right x=25..37, y=19..25)
    for px1, px2 in ((10, 22), (25, 37)):
        c.box(px1, 19, px2, 25, dw[2])
        c.rect(px1 + 1, 20, px2 - 1, 24, wd[2])
        c.hline(px1 + 1, px2 - 1, 24, wd[4])  # bottom panel bevel catchlight
        c.vline(px2 - 1, 20, 24, wd[3])

    # Damp rot, mold & moss creeping along the podium base skirting (y=25..28)
    c.hline(8, 39, 27, dw[2])
    _draw_moss_patch(c, 8, 25, 7, 3)
    _draw_moss_patch(c, 33, 26, 6, 2)
    c.px(20, 26, ms[2])
    c.px(21, 27, ms[1])

    # --- CLASS B DEEP 3/4 OVERHANGING PODIUM TABLETOP (8px deep: y=8..15) ---
    c.box(5, 8, 42, 16, dw[0])
    c.rect(6, 9, 41, 14, wd[4])
    c.hline(6, 41, 9, cd[4])
    # Woodgrain & dusty surface patches on podium top
    c.hline(7, 25, 11, cd[3])
    c.hline(16, 39, 13, wd[3])
    c.rect(20, 10, 27, 12, sn[4])  # grey chalk-dust patch
    # 1px bright front tabletop bevel (y=15)
    c.hline(6, 41, 15, cd[5])
    c.hline(22, 28, 15, sn[4])  # dust break along front edge

    # --- PILE OF DAMP YELLOWED TEXTBOOKS & REGISTER ON LEFT TOP (x=8..21, y=5..14) ---
    # Shadow cast by book stack onto tabletop
    c.rect(9, 13, 22, 14, dw[2])

    # Bottom large attendance ledger / register (faded navy cover, x=8..20, y=10..13)
    c.box(8, 9, 20, 13, nv[0])
    c.rect(9, 10, 19, 11, nv[2])
    c.hline(9, 18, 10, nv[3])
    # Swollen damp yellowed page block visible along front & right fore-edge
    c.hline(9, 19, 12, cr[4])
    c.px(13, 12, sw[3])  # water-warped page ripple
    c.px(17, 12, ms[2])  # mildew spot on pages

    # Second textbook stacked askew on top (faded brick-red textbook, x=10..19, y=6..10)
    c.box(10, 6, 19, 10, br[0])
    c.rect(11, 7, 18, 8, br[3])
    c.rect(13, 7, 16, 8, cr[4])  # faded white title label on cover
    c.hline(11, 18, 9, sw[4])    # yellowed pages
    c.px(12, 8, ms[3])           # green mold fleck

    # Loose damp page slipped onto center tabletop (x=21..25, y=11..13)
    c.rect(21, 11, 25, 13, cr[4])
    c.hline(21, 24, 11, cr[5])
    c.px(23, 12, sw[2])

    # --- CRACKED DUSTY CLASSROOM GLOBE ON RIGHT TOP (x=28..39, y=1..14) ---
    # Circular wooden/cast-iron base resting on podium top (x=30..37, y=12..14)
    c.hline(31, 38, 14, dw[1])  # base shadow
    c.rect(30, 12, 36, 13, dw[2])
    c.hline(31, 35, 12, wd[4])
    c.vline(33, 10, 12, ch[3])  # short support post

    # Globe sphere (center cx=33, cy=6, radius 4.5 -> x=29..37, y=2..10)
    c.ellipse_fill(33.0, 6.0, 4.6, 4.5, tl[0])
    c.ellipse_fill(33.0, 6.0, 3.7, 3.6, tl[2])
    # Upper-left dusty ocean highlight
    c.ellipse_fill(31.8, 4.6, 2.0, 1.8, gl[4])
    c.px(31, 4, sn[5])  # dust sheen
    # Faded green/ochre continents
    c.rect(32, 4, 34, 6, ms[3])
    c.px(35, 5, sw[3])
    c.rect(30, 6, 31, 7, ms[2])
    c.px(34, 8, ms[2])

    # Rusted brass semi-circular meridian ring curving around right side of globe (x=33..39, y=1..11)
    c.hline(32, 35, 1, ch[4])
    c.px(36, 2, yl[2])
    c.px(37, 3, ch[4])
    c.vline(38, 4, 8, ch[3])
    c.px(37, 9, ch[3])
    c.hline(34, 36, 10, ch[2])

    # Dark jagged crack splitting the globe's upper hemisphere!
    c.line(31, 3, 34, 6, kr[0])
    c.px(33, 5, dw[0])
    c.px(34, 7, kr[0])

    c.save("jp-j18-school-podium-a")


# ---------------------------------------------------------------------------
# 5. jp-j18-school-window-b (4x3 = 64x48, Class A)
# Broken wooden-frame abandoned classroom window pane overgrown with creeping
# emerald ivy tendrils.
# ---------------------------------------------------------------------------
def gen_school_window_b() -> None:
    c = PixelCanvas(64, 48)
    cn = P["concrete"]
    pv = P["pavement"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    gl = P["glass"]
    kr = P["kuro"]
    fl = P["foliage"]
    gn = P["green"]
    ms = P["moss"]
    sn = P["stone"]

    # --- GROUND / WALL BASE SHADOW (x=4..61, y=44..46) ---
    c.rect(4, 44, 61, 46, kr[1])
    c.hline(6, 59, 46, kr[2])

    # --- CLASS A 3/4 ARCHITECTURAL WALL LINTEL & CASING TOP (6px deep: y=3..8, edge y=9, eave y=10) ---
    c.box(3, 3, 60, 44, pv[0])
    # 3/4 Top wall slab (y=4..8)
    c.rect(4, 4, 59, 8, cn[4])
    c.hline(4, 59, 4, cn[5])
    # Wooden window header beam inlaid along front of lintel (y=7..8)
    c.rect(7, 7, 56, 8, wd[4])
    # Cracks & dust on top slab
    c.line(22, 4, 25, 6, pv[2])
    c.rect(35, 5, 46, 6, cn[3])
    # 1px crisp front lintel edge (y=9) + 1px overhang shadow (y=10)
    c.hline(4, 59, 9, cn[5])
    c.hline(7, 56, 9, cd[5])
    c.hline(4, 59, 10, pv[1])

    # --- OUTER CONCRETE WALL JAMBS & LOWER WOODEN WAINSCOT ---
    # Left pillar (x=4..7, y=11..43) & Right pillar (x=56..59, y=11..43)
    c.rect(4, 11, 7, 43, cn[3])
    c.vline(4, 11, 43, cn[4])
    c.rect(56, 11, 59, 43, cn[2])
    c.vline(56, 11, 43, cn[3])
    # Plaster crack on right concrete pillar
    c.line(57, 16, 59, 20, pv[1])
    c.px(58, 21, pv[1])

    # Lower classroom wooden wainscot panel beneath windowsill (x=8..55, y=40..43)
    c.rect(8, 40, 55, 43, wd[2])
    c.hline(8, 55, 40, dw[1])  # under-sill shadow
    for wx in range(11, 55, 4):
        c.vline(wx, 41, 43, dw[2])  # vertical tongue-and-groove wainscot slats

    # --- WOODEN CLASSROOM WINDOW CASING & 4-BAY MULLION GRID (x=8..55, y=11..35) ---
    c.box(8, 11, 55, 35, dw[0])
    c.rect(9, 12, 54, 34, gl[0])  # pitch-dark abandoned classroom void behind panes

    # Outer wooden sash frame (1px thick inside casing)
    c.box(9, 12, 54, 34, wd[3])
    # Horizontal transom rail separating upper transom lights (y=13..18) and main sliding sashes (y=21..33)
    c.hline(9, 54, 19, cd[4])
    c.hline(9, 54, 20, wd[2])

    # 4 vertical sash bays separated by wooden mullions at x=20, x=31..32 (center meeting rail), x=43
    for mx in (20, 31, 32, 43):
        c.vline(mx, 12, 34, wd[3] if mx != 31 else cd[4])

    # Horizontal mid-muntin bar across main lower sashes (y=27)
    c.hline(10, 53, 27, wd[2])
    # Break out the muntin in Bay 3 where ivy bursts through!
    c.hline(34, 41, 27, gl[0])
    c.px(33, 27, cd[5])  # splintered wood muntin stub
    c.px(42, 27, cd[4])

    # --- JAGGED BROKEN GLASS SHARDS & DUSTY INTACT PANES ---
    # Upper transom panes: Bay 1 & Bay 4 mostly intact dusty glass; Bay 2 cracked; Bay 3 shattered
    # Bay 1 transom (x=10..19, y=13..18): dusty blue-grey glass with diagonal glint
    c.rect(10, 13, 19, 18, gl[2])
    c.line(11, 17, 15, 13, gl[4])
    c.line(14, 17, 17, 14, gl[3])
    # Bay 2 transom (x=21..30, y=13..18): half broken jagged shard on left
    for gy in range(13, 19):
        end_x = 27 - (gy - 13)
        if end_x >= 21:
            c.hline(21, end_x, gy, gl[2])
            c.px(end_x, gy, gl[5])
    # Bay 3 transom (x=33..42, y=13..18): tiny corner shards only
    c.hline(33, 35, 13, gl[4])
    c.px(33, 14, gl[5])
    c.hline(40, 42, 18, gl[3])
    # Bay 4 transom (x=44..53, y=13..18): intact dusty glass with spiderweb crack
    c.rect(44, 13, 53, 18, gl[2])
    c.line(48, 13, 50, 18, gl[5])
    c.line(46, 16, 52, 15, gl[4])

    # Main lower panes:
    # Bay 1 upper (x=10..19, y=21..26): jagged triangular shards clinging to frame
    c.rect(10, 21, 13, 24, gl[2])
    c.line(13, 21, 10, 25, gl[5])
    c.hline(16, 19, 26, gl[3])
    c.px(18, 25, gl[5])
    # Bay 1 lower (x=10..19, y=28..33): dusty intact pane
    c.rect(10, 28, 19, 33, gl[2])
    c.line(12, 32, 16, 28, gl[4])

    # Bay 2 upper & lower (x=21..30): shattered center hole with bright jagged glass teeth
    c.rect(21, 21, 24, 23, gl[3])
    c.px(24, 23, gl[6])
    c.rect(27, 29, 30, 33, gl[2])
    c.line(27, 29, 30, 32, gl[5])
    c.hline(21, 24, 33, gl[3])
    c.px(23, 32, gl[5])

    # Bay 3 (x=33..42, y=21..33): completely smashed open void where thick ivy climbs inside
    c.px(33, 21, gl[5])
    c.px(34, 21, gl[4])
    c.px(42, 33, gl[5])
    c.px(41, 33, gl[3])

    # Bay 4 upper (x=44..53, y=21..26): cracked dusty pane
    c.rect(44, 21, 53, 26, gl[2])
    c.line(45, 25, 49, 21, gl[4])
    c.line(50, 21, 52, 26, gl[5])
    # Bay 4 lower (x=44..53, y=28..33): broken lower half
    c.rect(44, 28, 53, 30, gl[2])
    c.hline(45, 52, 30, gl[5])
    c.px(48, 31, gl[6])

    # --- PROTRUDING 3/4 WOODEN WINDOWSILL (4px top plane y=35..38 + front lip y=39) ---
    c.box(6, 35, 57, 39, dw[0])
    c.rect(7, 36, 56, 37, wd[4])
    c.hline(7, 56, 36, cd[4])
    c.hline(7, 56, 38, cd[5])  # bright front edge of sill
    # Dust & sparkling broken glass shards resting on the windowsill!
    c.rect(14, 36, 26, 37, sn[4])
    for sx_g in (19, 23, 25, 36, 40, 49):
        c.px(sx_g, 37, gl[6])
        c.px(sx_g + 1, 37, gl[3])

    # --- LUSH CREEPING EMERALD IVY TENDRILS OVERGROWING LINTEL, BROKEN PANES & SILL ---
    # Upper-left vine cascading from roof lintel across Bay 1-2 transom
    _draw_moss_patch(c, 5, 4, 12, 5)
    c.line(9, 8, 16, 13, fl[1])
    c.line(16, 13, 24, 16, fl[2])
    c.line(24, 16, 26, 23, fl[2])
    _draw_ivy_cluster(c, 10, 9, 3)
    _draw_ivy_cluster(c, 15, 12, 2)
    _draw_ivy_cluster(c, 22, 15, 2)
    _draw_ivy_cluster(c, 25, 20, 2)
    # Thin hanging tendril tip inside Bay 2
    c.vline(26, 22, 25, gn[3])
    c.px(25, 24, fl[5])

    # Main vigorous ivy vine climbing from bottom-right base up over the sill & weaving INTO smashed Bay 3!
    _draw_moss_patch(c, 42, 41, 13, 4)
    c.line(47, 43, 42, 37, wd[2])  # woody main ivy stem
    c.line(42, 37, 38, 29, fl[1])
    c.line(38, 29, 36, 21, fl[2])
    c.line(36, 21, 39, 14, fl[2])
    c.line(38, 28, 32, 25, fl[2])
    _draw_ivy_cluster(c, 45, 40, 3)
    _draw_ivy_cluster(c, 41, 36, 3)
    _draw_ivy_cluster(c, 38, 31, 3)
    _draw_ivy_cluster(c, 37, 26, 3)
    _draw_ivy_cluster(c, 33, 24, 2)
    _draw_ivy_cluster(c, 36, 20, 2)
    _draw_ivy_cluster(c, 39, 15, 2)
    # Hanging emerald tendril curling down over lower wainscot (x=35..36, y=38..43)
    c.vline(35, 38, 42, fl[3])
    c.px(36, 40, fl[5])
    c.px(34, 41, gn[3])

    c.save("jp-j18-school-window-b")


# ---------------------------------------------------------------------------
# 6. jp-j18-school-clock-st (2x2 = 32x32, Class A)
# Dusty cracked circular school hallway wall clock frozen at 4:44 draped
# with thin cobwebs.
# ---------------------------------------------------------------------------
def gen_school_clock_st() -> None:
    c = PixelCanvas(32, 32)
    st = P["steel"]
    kr = P["kuro"]
    ch = P["cha"]
    br = P["brick"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    sn = P["stone"]
    gl = P["glass"]

    # --- WALL / DROP SHADOW BEHIND DEEP DRUM CLOCK (y=26..30) ---
    c.ellipse_fill(16.5, 20.0, 11.4, 9.8, kr[1])
    c.hline(11, 22, 29, kr[2])

    # --- CLASS A 3/4 DEEP SPUN-STEEL CYLINDRICAL CLOCK HOUSING (4-5px visible top drum band) ---
    # Subtle rear wall-mount flange tucked behind top curve (x=13..18, y=2..4)
    c.rect(13, 2, 18, 4, st[1])
    c.hline(14, 17, 2, st[4])

    # Back/top cylinder body offset 4px higher than front bezel -> unmistakable 3/4 cylindrical drum depth
    c.ellipse_fill(15.5, 13.5, 11.4, 9.6, st[0])
    c.ellipse_fill(15.5, 13.5, 10.4, 8.6, st[3])
    c.ellipse_fill(15.5, 12.6, 9.4, 7.4, st[4])
    # Specular highlight & settled grey dust along top curved steel housing (y=5..7)
    c.hline(11, 20, 5, st[5])
    c.hline(12, 18, 6, sn[4])
    c.hline(9, 12, 7, st[5])
    # Rust patches on upper-right steel drum side
    c.rect(22, 8, 24, 10, ch[3])
    c.px(23, 9, br[2])

    # --- FRONT CIRCULAR STEEL BEZEL & AGED OFF-WHITE DIAL (cx=15.5, cy=18.0, rx=11.2, ry=10.2) ---
    c.ellipse_fill(15.5, 18.0, 11.2, 10.2, st[0])
    c.ellipse_fill(15.5, 18.0, 10.2, 9.2, st[2])
    # Crisp front bezel rim highlight separating top 3/4 drum wall from front face (y=9..10)
    c.hline(11, 20, 9, st[5])
    c.hline(9, 10, 10, st[5])
    c.hline(21, 22, 10, st[4])
    c.px(7, 14, st[4])
    c.px(24, 20, ch[3])
    c.px(23, 22, br[2])
    c.px(8, 23, ch[2])

    # Inner recessed dial face (cx=15.5, cy=18.2, rx=8.5, ry=7.6)
    c.ellipse_fill(15.5, 18.2, 8.5, 7.6, cr[4])
    # Inner bezel recess shadow crescent along top of dial
    c.hline(11, 20, 11, sn[2])
    c.hline(9, 11, 12, sn[2])
    c.hline(20, 22, 12, sn[2])
    # Lighter center dial & aged yellow damp stain at bottom
    c.ellipse_fill(15.5, 18.4, 6.4, 5.6, cr[5])
    c.rect(13, 22, 18, 24, cr[3])

    # --- 12 HOUR TICK MARKS AROUND DIAL ---
    ticks = [
        (15, 12), (16, 12),  # 12
        (19, 13),            # 1
        (22, 15),            # 2
        (23, 18),            # 3
        (22, 21),            # 4
        (19, 23),            # 5
        (15, 24), (16, 24),  # 6
        (12, 23),            # 7
        (9, 21),             # 8
        (8, 18),             # 9
        (9, 15),             # 10
        (12, 13),            # 11
    ]
    for tx, ty in ticks:
        c.px(tx, ty, kr[2])

    # --- HANDS FROZEN EXACTLY AT 4:44 ---
    # Minute hand (44 min -> pointing toward ~8:45 / just below 9 o'clock: (15,18) -> (9,20))
    c.line(15, 18, 9, 20, kr[0])
    c.px(11, 19, kr[1])
    # Hour hand (4:44 -> short hand pointing between 4 and 5 o'clock: (16,18) -> (20,21))
    c.line(16, 18, 20, 21, kr[0])
    c.px(18, 20, kr[0])
    # Thin rusted red sweep second hand frozen pointing down-left ((15,19) -> (13,23))
    c.line(15, 19, 13, 23, br[3])
    # Center spindle nut
    c.rect(15, 18, 16, 19, kr[0])
    c.px(15, 18, st[4])

    # --- CRACKED GLASS COVER & GLINT ---
    c.line(11, 13, 16, 17, cw[5])
    c.line(16, 17, 22, 22, gl[6])
    c.line(16, 17, 20, 14, cw[4])
    c.line(9, 17, 11, 15, wh[6])

    # --- DRAPED THIN COBWEBS (upper-left corner & lower-right sagging thread) ---
    c.line(11, 5, 3, 9, wh[3])
    c.line(8, 7, 4, 15, cw[2])
    c.line(4, 9, 6, 13, wh[4])
    c.line(6, 7, 7, 11, cw[3])
    c.px(5, 10, wh[5])
    c.line(25, 20, 29, 24, cw[2])
    c.line(23, 24, 28, 25, wh[3])
    c.vline(28, 25, 28, cw[3])

    c.save("jp-j18-school-clock-st")


# ---------------------------------------------------------------------------
# 7. jp-j18-school-clean-ab (2x3 = 32x48, Class A)
# Tilted open wooden classroom cleaning locker spilling worn straw brooms,
# dustpan and rusted mop bucket.
# ---------------------------------------------------------------------------
def gen_school_clean_ab() -> None:
    c = PixelCanvas(32, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    sw = P["straw"]
    rd = P["red"]
    st = P["steel"]
    tl = P["tile"]
    ch = P["cha"]
    br = P["brick"]
    md = P["midori"]
    sn = P["stone"]
    kr = P["kuro"]

    # --- GROUND CONTACT SHADOW (x=3..30, y=41..46) ---
    c.rect(3, 42, 29, 45, kr[1])
    c.hline(5, 28, 46, kr[2])

    # --- CLASS A TALL WOODEN CLEANING LOCKER BODY (x=4..23, y=3..42) ---
    # 6px deep 3/4 cabinet top plane (y=3..8), slightly weathered/canted look via broken door
    c.box(4, 3, 23, 41, dw[0])
    c.rect(5, 4, 22, 8, wd[4])
    c.hline(5, 22, 4, cd[4])
    # Dust patch & forgotten rag/chalk duster on top of locker
    c.rect(7, 5, 15, 7, sn[4])
    c.rect(17, 5, 20, 6, tl[4])  # dusty folded blue cleaning cloth on locker roof
    c.px(18, 5, tl[5])
    # 1px crisp front roof edge (y=9) + 1px overhang shadow (y=10)
    c.hline(5, 22, 9, cd[5])
    c.hline(5, 22, 10, dw[1])

    # --- DARK OPEN LOCKER INTERIOR CAVITY (x=6..21, y=11..40) ---
    c.rect(5, 11, 22, 40, wd[3])
    c.rect(7, 12, 20, 39, dw[0])
    # Top interior shelf inside locker (y=16..17) holding a faded detergent bottle
    c.hline(7, 20, 16, wd[2])
    c.hline(7, 20, 17, dw[2])
    c.rect(15, 13, 17, 15, tl[5])  # small cyan cleanser bottle inside upper shelf
    c.px(16, 12, rd[3])
    # Visible 3/4 locker bottom floor sill (y=38..40)
    c.rect(7, 38, 20, 39, wd[2])
    c.hline(6, 21, 40, cd[3])

    # --- UNHINGED / TILTED LEFT WOODEN LOCKER DOOR HANGING ASKEW (x=2..9, y=11..43) ---
    # Top hinge still attached at (5,12), bottom swung outward & tilted left to x=2..8!
    for dy in range(31):
        y = 11 + dy
        x_shift = -(dy // 10)  # tilts 3px outward toward bottom-left!
        dx1 = 5 + x_shift
        dx2 = 9 + x_shift
        c.px(dx1 - 1, y, dw[0])
        c.hline(dx1, dx2, y, wd[3])
        c.px(dx1, y, cd[4])      # lit outer door edge
        c.px(dx2 + 1, y, dw[0])
        # Classic 3 horizontal ventilation louver slots near top & bottom of locker door
        if dy in (5, 7, 9, 23, 25):
            c.hline(dx1 + 1, dx2 - 1, y, dw[1])
        # Small metal handle knob
        if dy == 16:
            c.px(dx2 - 1, y, st[5])
    c.hline(2, 6, 42, dw[0])

    # Right door swung wide open toward right-front in 3/4 foreshortening (x=21..25, y=11..41)
    c.box(21, 11, 25, 41, dw[0])
    c.rect(22, 12, 24, 40, wd[2])
    c.vline(22, 12, 40, wd[4])
    for ly in (16, 18, 20, 34, 36):
        c.hline(23, 24, ly, dw[1])

    # --- SPILLING WORN STRAW BROOMS (HOUKI) & LONG HANDLE ---
    # Broom 1: leaning diagonally out from locker bottom-left across floor (handle top inside locker -> bristles at x=7..14, y=38..45)
    c.line(16, 19, 11, 38, cd[5])  # bamboo handle shaft
    c.line(17, 19, 12, 38, wd[3])
    # Red-stitched straw broom shoulder cap (x=9..13, y=38..40)
    c.rect(9, 38, 12, 39, rd[3])
    c.hline(9, 12, 38, rd[4])
    # Splayed worn golden straw bristles fanning onto floor (x=7..13, y=40..44)
    c.rect(8, 40, 13, 43, sw[3])
    c.hline(7, 12, 44, sw[4])
    c.px(8, 42, sw[5])
    c.px(10, 43, sw[1])  # frayed gap in bristles
    c.px(12, 44, sw[2])

    # Broom 2: upright mop/broom handle still leaning inside right of locker cavity
    c.line(13, 18, 18, 37, cd[4])
    c.rect(17, 35, 19, 38, sw[2])

    # --- METAL/BLUE SCHOOL DUSTPAN (CHIRITORI) SPILLED AT FRONT-CENTER (x=11..17, y=41..46) ---
    c.box(11, 41, 17, 45, tl[1])
    c.rect(12, 42, 16, 44, tl[3])
    c.hline(12, 16, 44, tl[5])  # thin metal front scoop lip
    c.px(14, 40, tl[2])         # short loop grip at back

    # --- RUSTED GALVANIZED STEEL MOP BUCKET AT RIGHT FOREGROUND (x=19..29, y=33..45) ---
    # 3/4 cylindrical steel bucket with clear 4px elliptical top opening (y=33..37)
    c.ellipse_fill(24.0, 43.0, 4.6, 2.2, st[0])
    c.rect(20, 36, 28, 43, st[0])
    # Tapered/cylindrical steel body shading (left lit, right shaded + rust streaks)
    for by in range(36, 44):
        c.px(21, by, st[4])
        c.px(22, by, st[5])
        c.hline(23, 25, by, st[3])
        c.hline(26, 27, by, st[2])
    c.hline(22, 26, 44, st[2])
    # Rust patches & horizontal bucket rib
    c.hline(21, 27, 40, st[1])
    c.rect(24, 39, 26, 42, ch[3])
    c.px(25, 41, br[2])
    c.px(22, 42, ch[4])

    # 4px deep 3/4 elliptical bucket rim & murky stagnant water inside (y=33..37)
    c.ellipse_fill(24.0, 35.2, 4.8, 2.3, st[0])
    c.ellipse_fill(24.0, 35.2, 3.8, 1.5, md[1])  # dark stagnant green-grey mop water
    c.hline(22, 25, 35, md[3])                   # water surface highlight
    c.hline(21, 27, 33, st[5])                   # upper rim highlight
    c.hline(21, 27, 37, st[5])                   # front rim highlight
    # Wire bail handle resting down over front-right of bucket
    c.line(20, 36, 23, 39, st[6])
    c.line(23, 39, 28, 37, st[4])

    c.save("jp-j18-school-clean-ab")


# ---------------------------------------------------------------------------
# 8. jp-j18-school-gym-hoop (3x3 = 48x48, Class A)
# Rusted tilted abandoned school gymnasium wooden basketball backboard with
# frayed shredded rope net.
# ---------------------------------------------------------------------------
def gen_school_gym_hoop() -> None:
    c = PixelCanvas(48, 48)
    st = P["steel"]
    ch = P["cha"]
    br = P["brick"]
    og = P["orange"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    wh = P["white"]
    cr = P["cream"]
    sn = P["stone"]
    kr = P["kuro"]

    # --- SUBTLE FLOOR / WALL DROP SHADOW BELOW HOOP (y=43..46) ---
    c.ellipse_fill(24.0, 44.5, 14.0, 1.8, kr[1])

    # --- CLASS A 3/4 UPPER GYMNASIUM STEEL SUPPORT TRUSS & MOUNTING RIG (x=10..37, y=2..12) ---
    # Heavy steel wall/ceiling mounting box beam behind backboard (5px 3/4 top face y=2..6)
    c.box(11, 2, 36, 8, st[0])
    c.rect(12, 3, 35, 6, st[3])
    c.hline(12, 35, 3, st[4])
    # Dust & rust patches on upper steel truss beam
    c.rect(16, 4, 24, 5, sn[4])
    c.rect(28, 4, 33, 6, ch[3])
    c.hline(12, 35, 7, st[2])

    # Forward-projecting 3/4 steel diagonal struts connecting wall truss to backboard top (y=6..12)
    # Left strut arm
    c.line(13, 6, 10, 11, st[4])
    c.line(14, 6, 11, 11, st[2])
    c.line(15, 7, 12, 11, st[0])
    # Right strut arm (rusted & slightly bent downward by 1px -> causes backboard tilt!)
    c.line(34, 6, 37, 12, ch[4])
    c.line(33, 6, 36, 12, ch[2])
    c.line(32, 7, 35, 12, st[0])
    # Center stabilizer bar
    c.rect(22, 6, 25, 11, st[2])
    c.vline(23, 6, 11, st[4])

    # --- TILTED WEATHERED WOODEN GYMNASIUM BACKBOARD (x=5..42, y=10..34) ---
    # Slight 1-2px clockwise sag on the right side (left top y=10, right top y=12)
    # Plus visible 3px 3/4 top plank thickness along the upper edge of the thick timber backboard!
    for x in range(5, 43):
        tilt = (x - 5) // 18  # 0 on left (5..22), 1 in center (23..40), 2 at far right (41..42)
        yt = 10 + tilt
        yb = 31 + tilt
        # Taper bottom corners slightly like classic Japanese school gym fan/chamfered backboard
        if x in (5, 42):
            yt += 2
            yb -= 3
        elif x in (6, 41):
            yt += 1
            yb -= 1

        # Outer darkwood outline
        c.px(x, yt, dw[0])
        c.px(x, yb, dw[0])
        if x in (5, 42):
            c.vline(x, yt, yb, dw[0])
            continue

        # 3px 3/4 top edge thickness of wooden backboard (yt+1 .. yt+2, front top bevel yt+3)
        c.px(x, yt + 1, wd[4])
        c.px(x, yt + 2, cd[4] if x % 7 != 0 else sn[4])  # dusty wood top thickness
        c.px(x, yt + 3, wh[4] if x < 34 else cd[5])      # front upper bevel

        # Main painted white front face (yt+4 .. yb-1) with peeling paint & weathered plank seams
        for y in range(yt + 4, yb):
            # Horizontal timber plank joint seams every 5px
            if (y - tilt) in (18, 23, 28):
                c.px(x, y, sn[2])
            else:
                # Peeling white paint patches exposing raw weathered cedar/wood underneath
                if (32 <= x <= 40 and 16 <= y <= 22) or (7 <= x <= 12 and 24 <= y <= 29):
                    c.px(x, y, cd[3] if (x + y) % 2 == 0 else wd[3])
                elif (x + y * 3) % 11 == 0:
                    c.px(x, y, cr[3])  # yellowed age stain
                else:
                    c.px(x, y, wh[4] if y < 24 else wh[3])

    # Chipped notch in upper-right backboard rim
    c.rect(38, 12, 39, 13, TRANSPARENT)
    c.px(38, 14, dw[0])
    c.px(37, 13, dw[0])

    # --- FADED RED SHOOTER'S TARGET SQUARE ON BACKBOARD (x=17..30, y=20..29) ---
    c.hline(17, 30, 20, br[4])
    c.hline(17, 30, 21, br[3])
    c.hline(17, 30, 28, br[3])
    c.vline(17, 20, 28, br[4])
    c.vline(18, 21, 28, br[3])
    c.vline(30, 21, 29, br[4])
    c.vline(29, 21, 29, br[3])
    # Peeling gap in red target paint
    c.px(23, 20, wh[4])
    c.px(30, 24, cd[3])

    # --- RUSTED ORANGE-IRON BASKETBALL RIM IN 3/4 ELLIPSE (x=15..32, y=27..34) ---
    # Heavy L-bracket flange bolted to backboard (x=21..26, y=27..30)
    c.rect(21, 27, 26, 30, br[1])
    c.hline(22, 25, 28, ch[4])

    # 3/4 Elliptical hoop ring projecting forward from backboard (5px vertical depth y=29..34!)
    # Back arc of hoop
    c.hline(17, 30, 29, br[2])
    c.px(16, 30, br[2])
    c.px(31, 30, br[1])
    # Side arcs of hoop
    c.vline(15, 31, 32, og[3])
    c.vline(32, 31, 32, br[2])
    c.px(16, 33, og[4])
    c.px(31, 33, ch[3])
    # Front arc of hoop (closest to viewer, lit top + dark rusted underside)
    c.hline(17, 30, 33, og[4])
    c.hline(18, 29, 34, br[1])
    c.px(21, 33, ch[3])  # flaking rust spot on front rim
    c.px(27, 33, br[3])

    # --- FRAYED, SHREDDED DIRTY ROPE NET HANGING ASYMMETRICALLY (x=16..31, y=34..44) ---
    # Left cluster of tangled diamond net cords
    c.line(16, 33, 18, 39, cr[4])
    c.line(19, 34, 17, 38, cr[3])
    c.line(19, 34, 21, 41, wh[3])
    c.line(22, 34, 19, 40, cr[2])
    c.vline(18, 39, 42, cr[3])   # snapped dangling left tail
    c.px(21, 42, wh[4])

    # Middle gap: net torn open! Only one short broken stub at x=24..25
    c.vline(25, 34, 36, cr[2])

    # Right cluster of shredded long frayed cord strands hanging down to y=44
    c.line(28, 34, 27, 40, cr[4])
    c.line(31, 33, 28, 39, cr[3])
    c.line(29, 34, 30, 41, wh[3])
    c.line(27, 37, 29, 40, cr[2])
    c.vline(27, 40, 43, cr[3])
    c.vline(29, 41, 44, wh[2])   # longest frayed thread dangling on right

    c.save("jp-j18-school-gym-hoop")


# ---------------------------------------------------------------------------
# 9. jp-j18-school-water-ab (4x2 = 64x32, Class B)
# Mossy tiled abandoned Japanese school hallway multi-faucet drinking trough
# clogged with dry autumn leaves.
# ---------------------------------------------------------------------------
def gen_school_water_ab() -> None:
    c = PixelCanvas(64, 32)
    cw = P["coolwhite"]
    tl = P["tile"]
    wh = P["white"]
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    ch = P["cha"]
    br = P["brick"]
    md = P["midori"]
    ms = P["moss"]
    fl = P["foliage"]
    kr = P["kuro"]

    # --- GROUND CONTACT SHADOW UNDER CONCRETE SUPPORTS & DRAINPIPE (y=27..30) ---
    c.rect(4, 27, 60, 29, kr[1])
    c.hline(6, 58, 30, kr[2])

    # --- LOWER CONCRETE PEDESTAL LEGS & RUSTED DRAINPIPE (y=24..29) ---
    # Left pedestal leg (x=7..12, y=24..28)
    c.box(7, 24, 12, 28, pv[0])
    c.rect(8, 25, 11, 27, cn[3])
    _draw_moss_patch(c, 7, 26, 5, 3)
    # Right pedestal leg (x=51..56, y=24..28)
    c.box(51, 24, 56, 28, pv[0])
    c.rect(52, 25, 55, 27, cn[2])
    _draw_moss_patch(c, 52, 26, 5, 3)
    # Center rusted iron S-trap drainpipe under trough (x=30..34, y=24..29)
    c.rect(30, 24, 33, 28, st[2])
    c.vline(31, 24, 28, st[4])
    c.px(32, 26, ch[3])
    c.px(31, 28, ch[2])

    # --- TILED BACKSPLASH WALL WITH 4PX 3/4 TOP LEDGE (x=3..60, y=2..14) ---
    c.box(3, 2, 60, 14, tl[0])
    # 3/4 Top mosaic tile cap ledge (y=3..5, front edge y=6)
    for x in range(4, 60):
        for y in range(3, 6):
            c_tile = cw[4] if (x // 3 + y) % 2 == 0 else tl[6]
            c.px(x, y, c_tile)
    c.hline(4, 59, 6, wh[5])  # bright front edge of backsplash top ledge
    _draw_moss_patch(c, 4, 3, 9, 3)
    _draw_moss_patch(c, 48, 3, 10, 3)

    # Vertical mosaic-tiled backsplash wall (y=7..13)
    for y in range(7, 14):
        for x in range(4, 60):
            if (x - 4) % 4 == 0 or y == 10:
                c.px(x, y, tl[3])  # retro blue-grey tile grout lines
            else:
                c.px(x, y, cw[4] if ((x - 4) // 4 + (y // 4)) % 2 == 0 else cw[3])

    # Missing/cracked backsplash tiles exposing raw dark concrete (x=39..43, y=8..11)
    c.rect(40, 8, 42, 10, cn[2])
    c.px(40, 8, pv[1])

    # --- 4 RETRO SCHOOL HALLWAY FAUCETS (x=13, 25, 37, 49) & RUST DRIP STAINS ---
    faucet_xs = [13, 25, 37, 49]
    for idx, fx in enumerate(faucet_xs):
        # Rust stain streak dripping down tile wall behind each pipe flange
        c.vline(fx, 10, 13, ch[4] if idx % 2 == 0 else ch[3])
        if idx == 1:
            c.vline(fx + 1, 11, 13, br[3])
        # Chrome/steel wall flange & horizontal pipe neck
        c.rect(fx - 1, 9, fx + 1, 11, st[2])
        c.px(fx, 9, st[5])
        if idx == 2:
            # Faucet 3: upward-angled Japanese school drinking-fountain bubbler jet
            c.px(fx, 8, st[6])
            c.px(fx + 1, 9, ch[3])  # rusted valve knob
        elif idx == 3:
            # Faucet 4: broken/missing handle stem with dark greenish drip
            c.px(fx, 8, ch[3])
            c.px(fx, 12, md[3])
        else:
            # Standard cross-handle downward school tap
            c.hline(fx - 1, fx + 1, 8, st[6])  # top T-handle
            c.px(fx, 11, st[4])                # downward spout tip

    # --- DEEP 3/4 TILED DRINKING TROUGH BASIN (x=3..60, y=13..25) ---
    c.box(3, 13, 60, 25, tl[0])
    # Thick 3/4 outer ceramic rim surrounding the sunken basin:
    # Back rim at y=13..14, side rims x=4..6 and x=57..59, front rim top y=20..21
    c.rect(4, 13, 59, 21, cw[4])
    c.hline(4, 59, 21, wh[5])  # crisp front rim catchlight

    # Sunken dark stained trough interior (x=7..56, y=15..19)
    c.rect(7, 15, 56, 19, tl[1])
    c.hline(7, 56, 15, tl[0])  # inner back wall shadow of deep trough
    c.rect(8, 17, 55, 19, md[2])  # murky damp mossy trough floor
    # Clogged dark metal drain grate in center-right (x=31..34, y=17..19)
    c.rect(31, 17, 34, 19, kr[0])
    c.px(32, 18, st[2])

    # --- DRY AUTUMN LEAVES & VELVETY MOSS CLOGGING THE TROUGH ---
    _draw_moss_patch(c, 8, 16, 8, 4)
    _draw_moss_patch(c, 27, 17, 5, 3)
    _draw_moss_patch(c, 49, 15, 7, 5)
    # Pile of dry orange, maple-red, and golden leaves inside basin & perched on rim
    leaf_spots = [
        (16, 17, 0), (19, 18, 1), (22, 16, 2), (25, 18, 3),
        (33, 17, 0), (35, 18, 1), (39, 17, 2), (43, 18, 0),
        (46, 16, 1), (29, 20, 2), (12, 20, 3),
    ]
    for lx, ly, lvar in leaf_spots:
        _draw_autumn_leaf(c, lx, ly, lvar)

    # --- FRONT TILED BASIN APRON (x=4..59, y=22..24) ---
    for y in range(22, 25):
        for x in range(4, 60):
            if (x - 4) % 4 == 0:
                c.px(x, y, tl[2])
            else:
                c.px(x, y, tl[5] if y == 22 else tl[4])
    # Chipped front tiles & creeping moss on apron
    c.rect(21, 22, 23, 24, cn[2])
    _draw_moss_patch(c, 4, 21, 7, 4)
    _draw_moss_patch(c, 44, 22, 6, 3)

    # Stray dry leaves fallen on floor in front of trough
    _draw_autumn_leaf(c, 18, 28, 1)
    _draw_autumn_leaf(c, 41, 28, 0)

    c.save("jp-j18-school-water-ab")


# ---------------------------------------------------------------------------
# 10. jp-j18-school-leaf-fl (4x2 = 64x32, Class C)
# Walkable ground decal of windblown dry autumn leaves, torn notebook pages
# and dust on wooden school floorboards.
# ---------------------------------------------------------------------------
def gen_school_leaf_fl() -> None:
    c = PixelCanvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sn = P["stone"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    br = P["brick"]

    # --- CALM LOW-CONTRAST WOODEN SCHOOL FLOORBOARD DECAL PATCH (organic feathered contour) ---
    # Uses low-contrast adjacent darkwood[3..5] + wood[3..4] school plank tones per SKILL.md
    row_spans = {
        3: (10, 52),
        4: (7, 56),
        5: (5, 58),
        6: (4, 59),
        25: (4, 59),
        26: (5, 58),
        27: (8, 55),
        28: (13, 50),
    }
    for y in range(3, 29):
        xs, xe = row_spans.get(y, (3, 60))
        plank_row = (y - 3) // 5  # 5px tall horizontal school floorboards
        py_in = (y - 3) % 5
        for x in range(xs, xe + 1):
            # Subtle feathered darkwood outer border
            if y in (3, 28) or x in (xs, xe):
                c.px(x, y, dw[3])
                continue
            # Horizontal plank seam & staggered vertical butt joints
            butt_x = (plank_row * 17 + 11) % 26 + 12
            butt_x2 = butt_x + 24
            if py_in == 0 or x in (butt_x, butt_x2):
                c.px(x, y, dw[3])
            else:
                # Subtle low-contrast alternating aged oak/cedar plank shades
                base_tone = wd[3] if (plank_row + (1 if x > butt_x else 0)) % 2 == 0 else dw[5]
                if py_in == 1 and (x + plank_row * 3) % 5 != 0:
                    base_tone = wd[4]
                elif (x * 7 + y * 3) % 19 == 0:
                    base_tone = dw[4]
                c.px(x, y, base_tone)

    # --- SOFT CLUSTERED DUST DRIFTS SETTLED ALONG FLOORBOARD SEAMS (no 1px checkerboard) ---
    c.ellipse_fill(15.5, 9.0, 4.5, 1.8, sn[2])
    c.hline(13, 18, 9, sn[3])
    c.ellipse_fill(43.0, 11.5, 5.2, 2.0, sn[2])
    c.hline(40, 46, 11, sn[3])
    c.px(42, 12, sn[4])
    c.ellipse_fill(24.5, 22.0, 5.5, 2.0, sn[2])
    c.hline(21, 27, 22, sn[3])

    # --- TORN JAPANESE RULED NOTEBOOK PAGES SCATTERED ON FLOORBOARDS ---
    # Page 1: Open / torn double-sheet of ruled campus notebook at left-center (x=13..23, y=11..18)
    c.rect(14, 12, 23, 18, dw[2])  # thin 1px contact shadow on wood
    c.rect(13, 11, 22, 17, cr[5])
    c.vline(18, 11, 17, cr[3])     # center notebook fold crease
    c.hline(14, 17, 11, wh[5])     # bright lit paper edge
    # Faint blue-grey horizontal notebook rulings & red top header line
    c.hline(14, 17, 12, br[5])
    for ry in (14, 16):
        c.hline(14, 17, ry, cw[2])
        c.hline(19, 21, ry, cw[2])
    # Jagged torn bottom-right corner of page
    c.px(22, 17, wd[3])
    c.px(21, 17, cr[4])

    # Page 2: Single windblown ripped scrap on right (x=40..47, y=15..20)
    c.rect(41, 16, 47, 20, dw[2])
    c.rect(40, 15, 46, 19, wh[4])
    c.hline(41, 45, 15, wh[5])
    c.hline(41, 45, 17, cw[2])
    c.hline(41, 44, 18, sn[3])  # pencil handwriting scribble
    c.px(40, 19, wd[3])          # torn corner notch

    # Page 3: Small crumpled paper ball near top-center (x=30..32, y=7..9)
    c.rect(30, 7, 32, 8, cr[4])
    c.px(31, 7, wh[5])
    c.hline(30, 32, 9, dw[2])

    # --- WINDBLOWN DRY AUTUMN LEAVES SWIRLING ACROSS THE CORRIDOR FLOOR ---
    leaves = [
        (8, 8, 0), (11, 10, 1), (9, 16, 2), (15, 21, 3),
        (24, 9, 1), (26, 14, 0), (28, 16, 2), (25, 22, 1),
        (33, 12, 3), (35, 14, 0), (32, 20, 2), (37, 23, 1),
        (44, 8, 0), (48, 11, 1), (51, 14, 3), (49, 21, 2),
        (54, 18, 0), (42, 23, 3), (20, 7, 2),
    ]
    for lx, ly, lvar in leaves:
        c.px(lx + 1, ly + 1, dw[2])  # crisp 1px leaf shadow on floorboard
        _draw_autumn_leaf(c, lx, ly, lvar)

    c.save("jp-j18-school-leaf-fl")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j18-school-desk-br", 3, 2, "B"),
    ("jp-j18-school-chalk-ab", 4, 2, "A"),
    ("jp-j18-school-locker-a", 4, 3, "A"),
    ("jp-j18-school-podium-a", 3, 2, "B"),
    ("jp-j18-school-window-b", 4, 3, "A"),
    ("jp-j18-school-clock-st", 2, 2, "A"),
    ("jp-j18-school-clean-ab", 2, 3, "A"),
    ("jp-j18-school-gym-hoop", 3, 3, "A"),
    ("jp-j18-school-water-ab", 4, 2, "B"),
    ("jp-j18-school-leaf-fl", 4, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 340
    cell_h = 320
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J18 Exit 8 & Abandoned Ruins - Batch j18_b05 Abandoned School Classroom, Hallway & Shoe Cubbies (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(38, 42, 54, 255),
            outline=(72, 80, 96, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (256 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (54, 60, 74, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 98, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 98, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(126, 138, 154, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(98, 110, 124, 255))

        short_label = name.replace("jp-j18-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_school_desk_br()
    gen_school_chalk_ab()
    gen_school_locker_a()
    gen_school_podium_a()
    gen_school_window_b()
    gen_school_clock_st()
    gen_school_clean_ab()
    gen_school_gym_hoop()
    gen_school_water_ab()
    gen_school_leaf_fl()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
