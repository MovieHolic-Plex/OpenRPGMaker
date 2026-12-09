#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J18 Exit 8 & Abandoned Ruins — Batch j18_b01
(8번출구(Exit 8) 리미널 지하보도·표지판·포스터 10종:
 천장형 노란 '← 8번출구' 안내판·천장형 노란 '← 0번출구' 루프 시작 안내판·
 지하보도 벽면 노란·흰 이용안내 규칙판·하얀 타일 지하보도 3연속 광고 포스터벽·
 지하보도 회색 철제 설비 점검문·지하보도 천장 CCTV 보안 카메라·
 지하보도 천장 직선형 백색 형광등 패널·지하보도 벽면 알루미늄 대형 환기구·
 무채색 지하보도 코인락커(한 칸 살짝 열림)·지하보도 하얀 타일과 노란 점자유도선)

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
# Shared Helpers for Sterile Exit-8 White Subway Tile Walls & Ceiling Signs
# ---------------------------------------------------------------------------
def draw_sterile_tile_wall(
    c: PixelCanvas,
    x1: int,
    x2: int,
    y_top: int = 2,
    cap_depth: int = 6,
    y_bot: int = 43,
    with_baseboard: bool = True,
) -> None:
    """Draws a Class A 3/4 white-tiled Japanese underground corridor wall segment."""
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]

    # Ground contact shadow (bottom-right offset from top-left fluorescent light)
    if y_bot + 2 < c.h:
        c.rect(x1 + 1, y_bot + 1, min(c.w - 1, x2 + 1), y_bot + 2, cw[0])
        c.hline(x1 + 2, x2, y_bot + 1, kr[2])

    # --- CLASS A 3/4 TOP CERAMIC BULKHEAD PLANE ---
    y_cap_end = y_top + cap_depth - 1
    c.rect(x1, y_top, x2, y_cap_end, cw[4])
    c.box(x1, y_top, x2, y_cap_end, cw[0])
    c.rect(x1 + 1, y_top + 1, x2 - 1, y_cap_end - 1, wh[5])
    c.hline(x1 + 1, x2 - 1, y_top + 1, wh[6])
    # Clean slab mortar joints across 3/4 top cap
    for gx in range(x1 + 8, x2 - 3, 8):
        c.vline(gx, y_top + 1, y_cap_end - 1, cw[3])
        c.px(gx + 1, y_top + 1, wh[6])

    # Crisp 1px bright glazed front lip + 1px overhang shadow
    y_lip = y_cap_end + 1
    y_shd = y_cap_end + 2
    c.hline(x1, x2, y_lip, cw[0])
    c.hline(x1 + 1, x2 - 1, y_lip, wh[6])
    c.hline(x1, x2, y_shd, cw[1])
    c.px(x1, y_shd, cw[0])
    c.px(x2, y_shd, cw[0])

    # --- FRONT STERILE WHITE SUBWAY CERAMIC TILE COURSING ---
    y_face_start = y_shd + 1
    y_tile_end = (y_bot - 3) if with_baseboard else y_bot
    c.rect(x1, y_face_start, x2, y_tile_end, wh[5])

    tile_w = 7
    tile_h = 4
    for ty in range(y_face_start, y_tile_end + 1):
        row_idx = (ty - y_face_start) // tile_h
        in_row = (ty - y_face_start) % tile_h
        offset = (tile_w // 2) if (row_idx % 2 == 1) else 0
        for tx in range(x1 + 1, x2):
            if in_row == 0:
                c.px(tx, ty, cw[3])
            elif (tx - x1 + offset) % tile_w == 0:
                c.px(tx, ty, cw[3])
            else:
                # Subtle sterile ceramic glaze sheen under corridor fluorescence
                col_idx = (tx - x1 + offset) // tile_w
                if in_row == 1 and ((tx - x1 + offset) % tile_w in (1, 2)):
                    c.px(tx, ty, wh[6])
                elif (row_idx + col_idx) % 5 == 0 and in_row == 3:
                    c.px(tx, ty, cw[4])
                else:
                    c.px(tx, ty, wh[5])

    # Clean vertical outer wall contour
    c.vline(x1, y_face_start, y_bot, cw[0])
    c.vline(x2, y_face_start, y_bot, cw[0])

    # Brushed stainless-steel subway corridor kickplate baseboard
    if with_baseboard:
        c.hline(x1 + 1, x2 - 1, y_bot - 2, st[6])
        c.hline(x1 + 1, x2 - 1, y_bot - 1, st[4])
        c.hline(x1, x2, y_bot, st[1])
    else:
        c.hline(x1, x2, y_bot, cw[0])


def _draw_exit8_sign_shell(c: PixelCanvas, digit: str) -> None:
    """Shared Class A 3/4 ceiling-hung Japanese subway yellow exit sign housing + bold glyph."""
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    yl = P["yellow"]
    cr = P["cream"]

    # --- CEILING SUSPENSION BRACKETS & RODS (y=1..5) ---
    for bx in (14, 46):
        # 3/4 ceiling mounting flange plate
        c.rect(bx - 2, 1, bx + 3, 2, st[4])
        c.hline(bx - 2, bx + 3, 1, st[6])
        c.px(bx - 2, 2, st[1])
        c.px(bx + 3, 2, st[1])
        # Vertical steel suspension hanger rod
        c.vline(bx, 2, 5, st[5])
        c.vline(bx + 1, 2, 5, st[2])

    # Power conduit feed along right hanger (subtle distinct detail on loop/exit signs)
    if digit == "8":
        c.vline(49, 1, 5, kr[2])
    else:
        c.vline(12, 1, 5, kr[2])
        c.rect(11, 1, 13, 2, st[3])

    # --- CLASS A 5PX DEEP 3/4 ALUMINUM LIGHTBOX TOP HOUSING PLANE (x=3..60, y=5..9) ---
    c.rect(3, 5, 60, 9, cw[4])
    c.box(3, 5, 60, 9, st[1])
    c.rect(4, 6, 59, 8, cw[5])
    c.hline(4, 59, 6, wh[6])
    # Top aluminum housing seam lines & inspection fasteners
    for sx in (15, 31, 47):
        c.vline(sx, 6, 8, cw[3])
    for fx in (7, 23, 39, 55):
        c.px(fx, 7, st[3])
    if digit == "0":
        # Small silver serial plaque on top right of '0' loop sign
        c.rect(51, 7, 56, 8, st[5])
        c.px(52, 7, st[2])
        c.px(54, 7, st[2])

    # Crisp 1px bright aluminum front lip (y=10) + 1px overhang bezel shadow (y=11)
    c.hline(3, 60, 10, st[1])
    c.hline(4, 59, 10, wh[6])
    c.hline(3, 60, 11, kr[0])

    # --- ILLUMINATED BRIGHT-YELLOW SUBWAY SIGN FRONT FACE (x=3..60, y=12..28) ---
    c.rect(3, 12, 60, 28, kr[0])
    # Inner metallic bezel side trims
    c.vline(4, 12, 27, st[2])
    c.vline(59, 12, 27, st[1])
    c.hline(4, 59, 28, st[1])
    # Ambient bottom air/drop shadow edge
    c.hline(5, 59, 29, kr[2])

    # Glowing Exit-8 bright yellow backlit acrylic field (x=5..58, y=12..27)
    c.rect(5, 12, 58, 27, yl[4])
    c.hline(5, 58, 12, yl[5])
    c.hline(5, 58, 13, yl[5])
    c.rect(7, 14, 56, 22, yl[5])
    # Subtle warm fluorescent gradient banding so yellow panel glows internally
    for gy in (15, 19, 23):
        c.hline(6, 57, gy, yl[4])
    c.hline(5, 58, 26, yl[3])
    c.hline(5, 58, 27, yl[3])
    c.vline(5, 12, 26, yl[5])
    c.vline(58, 13, 27, yl[3])
    # Crisp 1px white-hot top-left acrylic inner corner gleam
    c.hline(6, 18, 12, cr[6])

    # --- ICONIC BOLD BLACK JAPANESE SUBWAY LEFT ARROW '←' (x=8..21, y=14..25) ---
    # Horizontal arrow shaft (3px thick: y=19..21, x=10..21)
    c.rect(10, 19, 21, 21, kr[0])
    # Bold 45-degree arrowhead wings pointing left at (8, 20)
    arrow_rows = [
        (14, 14, 16),
        (15, 13, 15),
        (16, 12, 14),
        (17, 11, 13),
        (18, 10, 12),
        (19, 9, 11),
        (20, 8, 10),
        (21, 9, 11),
        (22, 10, 12),
        (23, 11, 13),
        (24, 12, 14),
        (25, 13, 15),
        (26, 14, 16),
    ]
    for ay, ax1, ax2 in arrow_rows:
        c.hline(ax1, ax2, ay, kr[0])

    # --- BOLD NUMERAL ('8' or '0') AT CENTER (x=25..35, y=14..26, 11x13px) ---
    if digit == "8":
        # Classic bold Tokyo subway numeral '8'
        c.hline(27, 33, 14, kr[0])
        c.hline(26, 34, 15, kr[0])
        # Upper loop sides (y=16..18)
        c.rect(26, 16, 28, 18, kr[0])
        c.rect(32, 16, 34, 18, kr[0])
        # Pinched waist (y=19..20)
        c.hline(27, 33, 19, kr[0])
        c.hline(26, 34, 20, kr[0])
        # Lower wider loop sides (y=21..24)
        c.rect(25, 21, 27, 24, kr[0])
        c.rect(33, 21, 35, 24, kr[0])
        # Bottom bowl (y=25..26)
        c.hline(26, 34, 25, kr[0])
        c.hline(27, 33, 26, kr[0])
        # Crisp glowing yellow counters inside '8'
        c.rect(29, 16, 31, 18, yl[5])
        c.rect(28, 21, 32, 24, yl[5])
    elif digit == "0":
        # Classic bold Tokyo subway numeral '0'
        c.hline(28, 32, 14, kr[0])
        c.hline(26, 34, 15, kr[0])
        c.rect(25, 16, 27, 24, kr[0])
        c.rect(33, 16, 35, 24, kr[0])
        c.px(28, 16, kr[0])
        c.px(32, 16, kr[0])
        c.px(28, 24, kr[0])
        c.px(32, 24, kr[0])
        c.hline(26, 34, 25, kr[0])
        c.hline(28, 32, 26, kr[0])
        # Crisp glowing yellow inner oval counter
        c.rect(28, 17, 32, 23, yl[5])
        c.hline(29, 31, 16, yl[5])
        c.hline(29, 31, 24, yl[5])

    # --- SUBWAY SUB-LABEL '出口 / EXIT' ON RIGHT (x=39..55, y=14..26) ---
    # Pixel Kanji '出' (x=40..46, y=14..19)
    c.vline(43, 14, 19, kr[0])
    c.vline(40, 15, 16, kr[0])
    c.vline(46, 15, 16, kr[0])
    c.hline(40, 46, 16, kr[0])
    c.vline(40, 18, 19, kr[0])
    c.vline(46, 18, 19, kr[0])
    c.hline(40, 46, 19, kr[0])

    # Pixel Kanji '口' (x=49..54, y=14..19)
    c.box(49, 15, 54, 19, kr[0])
    c.vline(50, 15, 19, kr[0])

    # Crisp micro-letters 'EXIT' below (x=40..54, y=22..25)
    # 'E' (x=40..42)
    c.vline(40, 22, 25, kr[0])
    c.hline(40, 42, 22, kr[0])
    c.hline(40, 41, 23, kr[0])
    c.hline(40, 42, 25, kr[0])
    # 'X' (x=44..46)
    c.px(44, 22, kr[0])
    c.px(46, 22, kr[0])
    c.px(45, 23, kr[0])
    c.px(45, 24, kr[0])
    c.px(44, 25, kr[0])
    c.px(46, 25, kr[0])
    # 'I' (x=48..49)
    c.vline(48, 22, 25, kr[0])
    c.vline(49, 22, 25, kr[1])
    # 'T' (x=51..54)
    c.hline(51, 54, 22, kr[0])
    c.vline(52, 22, 25, kr[0])
    c.vline(53, 22, 25, kr[1])


# ---------------------------------------------------------------------------
# 1. jp-j18-exit8-sign-yl (4x2 = 64x32, Class A)
# Iconic hanging bright-yellow and black Japanese underground passageway
# ceiling exit sign reading '← 8' with bold arrow.
# ---------------------------------------------------------------------------
def gen_exit8_sign_yl() -> None:
    c = PixelCanvas(64, 32)
    _draw_exit8_sign_shell(c, "8")
    c.save("jp-j18-exit8-sign-yl")


# ---------------------------------------------------------------------------
# 2. jp-j18-exit8-sign-0 (4x2 = 64x32, Class A)
# Iconic hanging bright-yellow and black Japanese underground subway passage
# sign reading '← 0' marking the loop start.
# ---------------------------------------------------------------------------
def gen_exit8_sign_0() -> None:
    c = PixelCanvas(64, 32)
    _draw_exit8_sign_shell(c, "0")
    c.save("jp-j18-exit8-sign-0")


# ---------------------------------------------------------------------------
# 3. jp-j18-exit8-rules-bd (3x3 = 48x48, Class A)
# Clean white-and-yellow Japanese underground passage wall-mounted rules
# notice board framed on sterile white tiles.
# ---------------------------------------------------------------------------
def gen_exit8_rules_bd() -> None:
    c = PixelCanvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    rd = P["red"]

    # Class A 6px deep 3/4 white-tiled wall segment (x=3..44, y=2..43)
    draw_sterile_tile_wall(c, x1=3, x2=44, y_top=2, cap_depth=6, y_bot=43, with_baseboard=True)

    # --- WALL-MOUNTED EXIT-8 RULES NOTICE BOARD (x=9..38, y=12..38) ---
    # Wall drop shadow (right & bottom)
    c.vline(39, 13, 39, cw[0])
    c.hline(10, 39, 39, cw[0])

    # Projecting 2px 3/4 silver aluminum frame top rim & outer bezel
    c.rect(9, 12, 38, 38, st[2])
    c.hline(9, 38, 12, wh[6])
    c.hline(10, 37, 13, st[5])
    c.vline(9, 13, 37, st[5])

    # Iconic bright-yellow top header banner ('ご案内 / GUIDE', x=10..37, y=14..19)
    c.rect(10, 14, 37, 19, yl[4])
    c.hline(10, 37, 14, yl[5])
    c.hline(10, 37, 19, yl[3])
    # Dark circular '!' info badge on header left (x=12..15, y=15..18)
    c.rect(12, 15, 15, 18, kr[0])
    c.px(13, 16, yl[5])
    c.px(14, 16, yl[5])
    c.px(13, 18, yl[4])
    # Header title glyph blocks ('ご 案 内', x=18..33, y=15..17)
    c.rect(18, 15, 21, 17, kr[0])
    c.px(19, 16, yl[4])
    c.rect(23, 15, 27, 17, kr[0])
    c.px(25, 16, yl[4])
    c.rect(29, 15, 33, 17, kr[0])
    c.px(31, 17, yl[4])

    # Sterile bright-white inner rules panel (x=10..37, y=20..37)
    c.rect(10, 20, 37, 37, wh[6])
    c.hline(10, 37, 20, cw[3])  # subtle shadow under yellow header seam
    c.vline(10, 21, 37, cw[4])

    # Rule 1 (y=22..23): Do not overlook any anomalies
    c.rect(12, 22, 13, 23, yl[4])
    c.px(12, 22, kr[0])
    c.hline(15, 26, 22, kr[1])
    c.hline(28, 34, 22, kr[2])
    c.hline(15, 31, 23, cw[1])

    # Rule 2 (y=26..27): If you find anomalies, turn back immediately (crimson warning highlight!)
    c.rect(12, 26, 13, 27, rd[4])
    c.hline(15, 23, 26, rd[3])
    c.hline(25, 35, 26, kr[0])
    c.hline(15, 29, 27, kr[2])

    # Rule 3 (y=30..31): If you do not find anomalies, do not turn back
    c.rect(12, 30, 13, 31, rd[4])
    c.hline(15, 25, 30, kr[1])
    c.hline(27, 35, 30, rd[3])
    c.hline(15, 30, 31, cw[1])

    # Rule 4 (y=34..35): Go out from Exit 8 + mini yellow '8' exit icon
    c.rect(12, 34, 13, 35, yl[4])
    c.px(12, 34, kr[0])
    c.hline(15, 29, 34, kr[0])
    c.hline(15, 24, 35, cw[1])
    # Mini Exit-8 yellow badge on bottom-right of board (x=32..35, y=33..35)
    c.rect(32, 33, 35, 35, yl[4])
    c.px(33, 34, kr[0])
    c.px(34, 34, kr[0])

    c.save("jp-j18-exit8-rules-bd")


# ---------------------------------------------------------------------------
# 4. jp-j18-exit8-poster-3 (4x3 = 64x48, Class A)
# Triad of sleek illuminated Japanese subway wall posters mounted cleanly
# along sterile white ceramic passageway tiles.
# ---------------------------------------------------------------------------
def gen_exit8_poster_3() -> None:
    c = PixelCanvas(64, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    gr = P["green"]
    cr = P["cream"]

    # Class A 6px deep 3/4 white-tiled corridor wall across 4 tiles (x=2..61, y=2..43)
    draw_sterile_tile_wall(c, x1=2, x2=61, y_top=2, cap_depth=6, y_bot=43, with_baseboard=True)

    def draw_poster_frame(px1: int, px2: int, py1: int = 13, py2: int = 37) -> None:
        # Crisp wall drop shadow on sterile white tiles
        c.vline(px2 + 1, py1 + 1, py2 + 1, cw[0])
        c.hline(px1 + 1, px2 + 1, py2 + 1, cw[0])
        # Sleek 2px 3/4 anodized silver lightbox frame
        c.rect(px1, py1, px2, py2, st[2])
        c.hline(px1, px2, py1, wh[6])
        c.hline(px1 + 1, px2 - 1, py1 + 1, st[5])
        c.vline(px1, py1 + 1, py2 - 1, st[5])

    # --- POSTER 1 (LEFT, x=6..19, y=13..37): Modernist Art / Mint Clinic Graphic (ZERO people) ---
    draw_poster_frame(6, 19)
    c.rect(7, 15, 18, 36, wh[6])
    c.rect(7, 15, 18, 25, gl[6])
    c.hline(7, 18, 15, wh[6])
    # Overlapping geometric bauhaus/museum circles & cross motif
    c.ellipse_fill(11.5, 20.5, 3.3, 3.3, tl[4])
    c.ellipse_fill(14.5, 22.0, 2.5, 2.5, bl[4])
    c.rect(11, 19, 13, 21, wh[6])
    c.rect(15, 16, 17, 17, yl[4])
    # Clean graphic typography bars below
    c.hline(8, 15, 28, nv[2])
    c.hline(8, 17, 29, nv[2])
    c.hline(8, 14, 31, tl[3])
    c.hline(8, 16, 33, cw[2])
    c.rect(15, 33, 17, 35, tl[4])

    # --- POSTER 2 (CENTER, x=25..38, y=13..37): Summer Fireworks Festival Graphic (ZERO people) ---
    draw_poster_frame(25, 38)
    c.rect(26, 15, 37, 36, nv[1])
    c.rect(26, 15, 37, 17, nv[2])
    # Radiant geometric firework burst in night sky (cx=31.5, cy=21.5)
    c.ellipse_fill(31.5, 21.5, 3.8, 3.8, rd[3])
    c.ellipse_fill(31.5, 21.5, 2.5, 2.5, og[4])
    c.rect(31, 21, 32, 22, yl[5])
    c.px(31, 21, wh[6])
    # Crisp radiating firework spark pixels
    for sx, sy, scol in (
        (31, 16, yl[5]), (32, 16, og[4]), (27, 21, yl[5]), (36, 21, yl[5]),
        (28, 18, og[5]), (35, 18, yl[5]), (28, 25, rd[4]), (35, 25, og[4]),
        (31, 26, yl[4]), (33, 19, wh[6]), (29, 22, wh[6]),
    ):
        c.px(sx, sy, scol)
    # Minimalist geometric bay bridge / skyline blocks + white event date footer
    c.rect(26, 29, 29, 31, nv[3])
    c.rect(30, 28, 33, 31, nv[3])
    c.rect(34, 29, 37, 31, nv[3])
    c.rect(26, 32, 37, 36, wh[6])
    c.hline(27, 34, 33, nv[1])
    c.hline(27, 36, 35, rd[4])

    # --- POSTER 3 (RIGHT, x=44..57, y=13..37): Matcha Green Tea Beverage Ad (ZERO people) ---
    draw_poster_frame(44, 57)
    c.rect(45, 15, 56, 36, cr[6])
    c.rect(45, 15, 56, 19, gr[5])
    c.hline(45, 56, 15, wh[6])
    # Crisp geometric emerald beverage bottle/can in center (x=49..53, y=19..30)
    c.rect(50, 18, 52, 19, yl[4])      # gold cap
    c.rect(49, 20, 53, 30, gr[3])      # emerald green bottle body
    c.vline(49, 20, 30, gr[4])         # left backlit sheen
    c.vline(53, 20, 30, gr[1])         # right contour
    c.rect(49, 23, 53, 27, wh[6])      # crisp white label band
    c.px(51, 24, gr[3])                # tiny green tea leaf emblem on label
    c.px(50, 25, gr[4])
    c.px(51, 25, gr[2])
    # Botanical leaf accent & clean footer bars
    c.rect(46, 27, 47, 29, gr[4])
    c.hline(46, 55, 32, gr[2])
    c.hline(47, 54, 34, cw[2])

    c.save("jp-j18-exit8-poster-3")


# ---------------------------------------------------------------------------
# 5. jp-j18-exit8-metal-dr (3x3 = 48x48, Class A)
# Sterile white-tiled Japanese subway corridor flush grey steel maintenance
# door with round silver knob and tiny peephole.
# ---------------------------------------------------------------------------
def gen_exit8_metal_dr() -> None:
    c = PixelCanvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    gl = P["glass"]

    # Class A 6px deep 3/4 white-tiled corridor wall (x=3..44, y=2..43)
    draw_sterile_tile_wall(c, x1=3, x2=44, y_top=2, cap_depth=6, y_bot=43, with_baseboard=True)

    # --- FLUSH GREY STEEL MAINTENANCE DOORWAY (x=13..34, y=13..43) ---
    # Heavy recessed steel doorframe
    c.rect(13, 13, 34, 43, st[1])
    c.hline(13, 34, 13, kr[1])
    c.vline(13, 13, 43, st[0])
    c.vline(34, 13, 43, st[0])
    # Inner 1px steel doorstop reveal
    c.rect(14, 14, 33, 42, st[2])
    c.hline(14, 33, 14, kr[2])

    # Sterile painted cool-grey steel door leaf (x=15..32, y=15..42)
    c.rect(15, 15, 32, 42, st[4])
    # Subtle sterile vertical fluorescent sheen on left/upper half
    c.rect(15, 15, 20, 34, st[5])
    c.vline(15, 15, 41, cw[4])
    # Subtle lower-right shading on flush steel plate
    c.rect(28, 33, 32, 42, st[3])
    c.vline(32, 15, 42, st[2])

    # Three flush stainless hinges on left seam (x=14, y=18, 27, 37)
    for hy in (18, 27, 37):
        c.vline(14, hy, hy + 1, st[6])
        c.px(14, hy + 2, st[1])

    # Small sterile white/blue technical maintenance number plaque ('B1-08')
    c.rect(21, 17, 26, 18, wh[6])
    c.hline(22, 25, 17, bl[3])
    c.hline(21, 26, 19, st[3])

    # --- TINY OPTICAL PEEPHOLE (x=23..24, y=22..23) ---
    c.rect(23, 22, 24, 23, st[2])
    c.px(23, 22, st[6])               # silver peephole rim glint
    c.px(24, 22, kr[0])               # dark optical lens center
    c.px(23, 23, gl[2])               # faint glass reflection

    # --- ROUND SILVER DOORKNOB & CYLINDER DEADBOLT (x=28..31, y=26..31) ---
    # Keyhole cylinder above knob
    c.px(29, 26, st[6])
    c.px(30, 26, kr[0])
    # Round brushed-silver knob + escutcheon rose + crisp drop shadow
    c.rect(28, 28, 30, 30, st[3])     # rose backplate
    c.rect(29, 28, 30, 29, st[6])     # bright round silver knob
    c.px(29, 28, wh[6])               # specular fluorescent highlight
    c.px(30, 30, kr[1])               # under-knob shadow
    c.px(31, 29, st[2])

    # Lower pressure-relief louver vents on maintenance door (x=19..28, y=36..40)
    for vy in (36, 38, 40):
        c.hline(19, 28, vy, st[2])
        c.hline(19, 28, vy + 1, st[5])

    # Brushed stainless flush threshold sill (x=13..34, y=43)
    c.hline(13, 34, 43, st[5])
    c.hline(14, 33, 44, kr[1])

    c.save("jp-j18-exit8-metal-dr")


# ---------------------------------------------------------------------------
# 6. jp-j18-exit8-cctv-cam (2x2 = 32x32, Class A)
# Clean white ceiling-mounted Japanese underground passage CCTV surveillance
# camera with glowing tiny crimson recording LED.
# ---------------------------------------------------------------------------
def gen_exit8_cctv_cam() -> None:
    c = PixelCanvas(32, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    rd = P["red"]

    # --- CEILING BASE MOUNT & ARTICULATED DROP BRACKET (x=11..21, y=2..9) ---
    # 4px deep 3/4 white ceiling mounting flange (x=11..20, y=2..5)
    c.rect(11, 2, 20, 5, cw[4])
    c.box(11, 2, 20, 5, cw[0])
    c.hline(12, 19, 3, wh[6])
    c.hline(12, 19, 4, wh[5])
    c.px(12, 3, st[2])
    c.px(19, 3, st[2])
    # Steel swivel stalk (x=14..17, y=6..9)
    c.rect(14, 6, 17, 9, st[3])
    c.vline(14, 6, 9, st[5])
    c.vline(17, 6, 9, st[1])
    # Black shielded video cable looping neatly from rear housing into ceiling mount
    c.vline(20, 5, 9, kr[1])
    c.px(21, 7, kr[1])
    c.px(21, 8, kr[2])
    c.px(20, 9, kr[0])

    # --- CLASS A 6PX DEEP 3/4 WHITE CAMERA SUNSHIELD TOP ROOF (x=6..25, y=10..15) ---
    # Strict orthographic vertical sides (x=6..25)
    c.rect(6, 10, 25, 15, cw[4])
    c.box(6, 10, 25, 15, cw[0])
    c.rect(7, 11, 24, 14, wh[5])
    c.hline(7, 24, 11, wh[6])
    c.hline(7, 18, 12, wh[6])
    # Molded sunshield top ridges
    c.vline(9, 11, 14, cw[3])
    c.vline(22, 11, 14, cw[3])

    # Crisp 1px bright white front sunshield visor lip (y=16) + 1px overhang shadow (y=17)
    c.hline(6, 25, 16, cw[0])
    c.hline(7, 24, 16, wh[6])
    c.hline(6, 25, 17, kr[0])

    # --- FRONT CAMERA HOUSING & OPTICAL LENS FACEPLATE (x=6..25, y=18..27) ---
    c.rect(6, 18, 25, 26, wh[5])
    c.vline(6, 18, 26, cw[0])
    c.vline(7, 18, 25, wh[6])
    c.vline(24, 18, 25, cw[3])
    c.vline(25, 18, 26, cw[0])
    c.hline(7, 24, 26, cw[3])
    c.hline(6, 25, 27, cw[0])
    # Soft under-chin ambient drop shadow
    c.hline(8, 24, 28, kr[2])

    # Recessed dark anti-glare sensor faceplate (x=8..23, y=18..25)
    c.rect(8, 18, 23, 25, kr[1])
    c.box(8, 18, 23, 25, st[1])

    # Central multi-coated CCTV glass lens (cx=14.5, cy=21.5)
    # Brushed silver outer lens ring
    c.rect(11, 19, 18, 24, st[4])
    c.hline(12, 17, 18, st[5])
    c.hline(12, 17, 25, st[2])
    # Deep dark optical lens barrel
    c.rect(12, 19, 17, 24, kr[0])
    c.rect(13, 20, 16, 23, gl[1])
    # Coated sapphire-cyan glass reflection & crisp white specular highlight
    c.px(14, 21, gl[3])
    c.px(15, 22, gl[4])
    c.px(16, 23, gl[5])
    c.px(13, 20, wh[6])               # sharp top-left optical glint

    # --- GLOWING TINY CRIMSON RECORDING LED (x=20..22, y=19..21) ---
    c.rect(20, 19, 22, 21, rd[1])     # subtle dark red glow halo on black bezel
    c.px(21, 19, rd[5])               # bright glowing crimson LED core
    c.px(21, 20, rd[4])
    c.px(22, 20, rd[3])

    # Tiny IR sensor dots below LED
    c.px(21, 23, st[3])
    c.px(21, 24, kr[0])

    c.save("jp-j18-exit8-cctv-cam")


# ---------------------------------------------------------------------------
# 7. jp-j18-exit8-fluor-lg (4x1 = 64x16, Class A)
# Crisp recessed linear bright-white LED ceiling fluorescent light panel
# strip from a liminal Japanese subway corridor.
# ---------------------------------------------------------------------------
def gen_exit8_fluor_lg() -> None:
    c = PixelCanvas(64, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    cr = P["cream"]

    # --- CLASS A 4PX DEEP 3/4 CEILING TROFFER METAL HOUSING TOP PLANE (x=2..61, y=1..4) ---
    c.rect(2, 1, 61, 4, cw[3])
    c.box(2, 1, 61, 4, cw[0])
    c.rect(3, 2, 60, 3, cw[4])
    c.hline(3, 60, 2, cw[5])
    # Central LED ballast driver ridge & 4 ceiling hanger clips
    c.rect(22, 2, 41, 3, st[5])
    c.hline(23, 40, 2, wh[5])
    for cx_clip in (8, 18, 45, 55):
        c.rect(cx_clip, 1, cx_clip + 1, 2, st[2])
        c.px(cx_clip, 2, st[5])

    # Crisp 1px bright white aluminum front bezel lip (y=5) + 1px recessed troffer shadow (y=6)
    c.hline(2, 61, 5, cw[0])
    c.hline(3, 60, 5, wh[6])
    c.hline(2, 61, 6, cw[1])

    # --- GLOWING LINEAR BRIGHT-WHITE FLUORESCENT DIFFUSER PANEL (x=2..61, y=7..14) ---
    c.rect(2, 7, 61, 14, cw[3])
    c.vline(2, 7, 14, cw[0])
    c.vline(61, 7, 14, cw[0])
    c.hline(2, 61, 14, cw[1])
    # White-painted steel end sockets (x=3..5 and x=58..60)
    c.rect(3, 7, 5, 13, cw[4])
    c.rect(58, 7, 60, 13, cw[3])
    c.vline(5, 7, 13, st[3])
    c.vline(58, 7, 13, st[3])

    # Twin high-luminance sterile white LED fluorescent tubes (x=6..57, y=7..13)
    c.rect(6, 7, 57, 13, cw[5])
    # Upper tube core (y=8..9)
    c.hline(6, 57, 8, wh[6])
    c.hline(7, 56, 9, cr[6])
    # Center parabolic aluminum louver divider vane (y=10)
    c.hline(6, 57, 10, cw[4])
    # Lower tube core (y=11..12)
    c.hline(6, 57, 11, wh[6])
    c.hline(7, 56, 12, wh[6])
    c.hline(6, 57, 13, cw[4])

    # Subtle parabolic cross-baffle louver ticks every 6px (authentic subway troffer detail)
    for lx in range(11, 57, 6):
        c.px(lx, 7, cw[3])
        c.px(lx, 10, cw[2])
        c.px(lx, 13, cw[3])

    c.save("jp-j18-exit8-fluor-lg")


# ---------------------------------------------------------------------------
# 8. jp-j18-exit8-vent-gr (3x2 = 48x32, Class A)
# Brushed-aluminum Japanese underground passageway wall air-return
# ventilation louver grille on white tile.
# ---------------------------------------------------------------------------
def gen_exit8_vent_gr() -> None:
    c = PixelCanvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]

    # Class A 5px deep 3/4 white-tiled wall segment (x=3..44, y=2..29)
    draw_sterile_tile_wall(c, x1=3, x2=44, y_top=2, cap_depth=5, y_bot=29, with_baseboard=False)

    # --- BRUSHED-ALUMINUM AIR-RETURN LOUVER GRILLE (x=8..39, y=11..26) ---
    # Wall drop shadow on right & bottom
    c.vline(40, 12, 27, cw[0])
    c.hline(9, 40, 27, cw[0])

    # Projecting 2px 3/4 brushed-aluminum outer flange frame
    c.rect(8, 11, 39, 26, st[4])
    c.box(8, 11, 39, 26, st[1])
    c.hline(9, 38, 11, wh[6])         # crisp top 3/4 aluminum lip
    c.hline(9, 38, 12, st[5])
    c.vline(9, 12, 25, st[5])
    c.vline(38, 12, 25, st[3])
    c.hline(9, 38, 25, st[4])

    # Four corner countersunk hex screws
    for sx, sy in ((9, 12), (38, 12), (9, 25), (38, 25)):
        c.px(sx, sy, st[1])

    # Recessed dark return-air duct plenum (x=10..37, y=13..24)
    c.rect(10, 13, 37, 24, kr[0])

    # Twin louver bays (x=10..22 and x=25..37) with horizontal angled aluminum blades
    for bay_x1, bay_x2 in ((10, 22), (25, 37)):
        for idx, ly in enumerate(range(14, 25, 2)):
            # Angled blade: dark air intake gap at (ly - 1), bright brushed blade lip at (ly)
            blade_col = st[6] if idx < 2 else (st[5] if idx < 4 else st[4])
            c.hline(bay_x1, bay_x2, ly, blade_col)
            # Subtle left highlight sheen on each aluminum blade
            c.px(bay_x1 + 1, ly, wh[5] if idx < 3 else st[6])
            c.px(bay_x2, ly, st[3])

    # Center vertical aluminum mullion stiffener bar (x=23..24, y=13..24)
    c.vline(23, 13, 24, st[5])
    c.vline(24, 13, 24, st[3])

    # Tiny manual airflow damper lever tab on right frame
    c.rect(36, 18, 37, 19, st[6])
    c.px(37, 19, st[1])

    c.save("jp-j18-exit8-vent-gr")


# ---------------------------------------------------------------------------
# 9. jp-j18-exit8-locker-w (3x3 = 48x48, Class A)
# Clean sterile white-and-grey underground passageway coin-locker bank
# with one dark compartment door slightly ajar.
# ---------------------------------------------------------------------------
def gen_exit8_locker_w() -> None:
    c = PixelCanvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    ik = P["ink"]
    yl = P["yellow"]
    rd = P["red"]
    og = P["orange"]
    gl = P["glass"]
    gr = P["green"]

    # Ground contact shadow (bottom-right offset)
    c.rect(5, 44, 44, 46, cw[0])
    c.hline(6, 43, 44, kr[0])

    # --- CLASS A 7PX DEEP 3/4 STERILE COOL-GREY/WHITE LOCKER ROOF PLANE (x=4..43, y=2..8) ---
    c.rect(4, 2, 43, 8, cw[3])
    c.box(4, 2, 43, 8, cw[0])
    c.rect(5, 3, 42, 7, cw[4])
    c.hline(5, 42, 3, cw[5])
    # 3-column modular cabinet seams on top plane
    c.vline(17, 3, 7, cw[2])
    c.vline(18, 3, 7, cw[5])
    c.vline(30, 3, 7, cw[2])
    c.vline(31, 3, 7, cw[5])
    # Small yellow-and-black coin-locker tariff instruction strip on top-left front edge
    c.rect(7, 6, 15, 7, yl[4])
    c.hline(8, 13, 6, kr[1])

    # Crisp 1px bright white front cabinet cornice lip (y=9) + 1px overhang shadow (y=10)
    c.hline(4, 43, 9, cw[0])
    c.hline(5, 42, 9, wh[6])
    c.hline(4, 43, 10, st[1])

    # --- MAIN 3-COLUMN STERILE COIN-LOCKER CABINET CHASSIS (x=4..43, y=11..43) ---
    c.rect(4, 11, 43, 40, cw[3])
    c.vline(4, 11, 43, cw[0])
    c.vline(43, 11, 43, cw[0])
    c.vline(5, 11, 40, cw[5])
    # Vertical & horizontal steel mullion dividers
    c.vline(17, 11, 40, cw[1])
    c.vline(30, 11, 40, cw[1])
    c.hline(5, 42, 21, cw[1])
    c.hline(5, 42, 31, cw[1])

    # Dark grey recessed steel kick-plinth base (x=4..43, y=41..43)
    c.rect(5, 41, 42, 42, st[2])
    c.hline(5, 42, 41, st[1])
    c.hline(4, 43, 43, st[0])

    def draw_closed_locker_door(dx1: int, dy1: int, dx2: int, dy2: int, occupied: bool = True) -> None:
        c.rect(dx1, dy1, dx2, dy2, wh[5])
        c.hline(dx1, dx2, dy1, wh[6])
        c.vline(dx1, dy1, dy2, wh[6])
        c.hline(dx1, dx2, dy2, cw[2])
        c.vline(dx2, dy1, dy2, cw[2])
        # Small yellow compartment number tag at top-left
        c.rect(dx1 + 1, dy1 + 1, dx1 + 2, dy1 + 2, yl[4])
        # Vertical brushed-silver lock & coin-slot bezel strip on right side of door
        c.rect(dx2 - 2, dy1 + 1, dx2 - 1, dy2 - 1, cw[4])
        c.vline(dx2 - 2, dy1 + 1, dy2 - 1, st[5])
        # Tiny status indicator dot + keyhole + recessed finger pull
        c.px(dx2 - 1, dy1 + 2, rd[4] if occupied else gr[4])
        c.px(dx2 - 1, dy1 + 4, kr[1])
        c.vline(dx2 - 2, dy1 + 5, dy1 + 6, st[2])

    # Column 1 (Left, x=6..16): 3 closed sterile white doors
    draw_closed_locker_door(6, 12, 16, 20, occupied=True)
    draw_closed_locker_door(6, 22, 16, 30, occupied=False)
    draw_closed_locker_door(6, 32, 16, 40, occupied=True)

    # Column 2 (Center, x=18..29): Top & Bottom closed; Middle SLIGHTLY AJAR!
    draw_closed_locker_door(18, 12, 29, 20, occupied=True)
    draw_closed_locker_door(18, 32, 29, 40, occupied=True)

    # --- CENTER-MIDDLE COMPARTMENT (x=18..29, y=22..30): DARK VOID & SLIGHTLY AJAR DOOR ---
    # Deep pitch-dark interior locker cavity exposed on right (x=25..29)
    c.rect(18, 22, 29, 30, kr[0])
    c.vline(29, 22, 30, ik[0])
    c.hline(19, 28, 22, ik[0])

    # Swung-ajar white locker door leaf (hinged at x=18, open front edge at x=25,
    # projecting 1px lower y=23..31 with visible 1px top door thickness at y=22!)
    c.hline(18, 25, 22, wh[6])        # 1px top edge thickness of swung door
    c.rect(18, 23, 25, 31, wh[5])
    c.vline(18, 23, 31, cw[3])
    c.vline(25, 23, 31, wh[6])        # bright fluorescent catchlight on open door rim
    c.hline(19, 25, 31, cw[1])
    c.hline(19, 25, 32, cw[2])        # 1px drop shadow cast onto lower door below!
    # Number tag & lock strip foreshortened on ajar door
    c.rect(19, 24, 20, 25, yl[4])
    c.rect(23, 24, 24, 30, cw[4])
    c.px(26, 26, st[5])               # silver deadbolt latch tongue protruding into dark gap!
    # Dangling coin-locker key with orange wrist-band fob
    c.px(24, 27, st[6])
    c.px(24, 28, og[4])
    c.px(24, 29, og[3])

    # Column 3 (Right, x=31..41): Top & Bottom closed; Middle IC-card/touchscreen payment console
    draw_closed_locker_door(31, 12, 41, 20, occupied=False)
    draw_closed_locker_door(31, 32, 41, 40, occupied=True)

    # Sleek modern Japanese station IC/touchscreen coin-locker console (x=31..41, y=22..30)
    c.rect(31, 22, 41, 30, cw[3])
    c.box(31, 22, 41, 30, cw[2])
    c.hline(32, 40, 22, yl[4])        # yellow console header stripe
    # Glowing pale-cyan LCD touch screen (x=32..37, y=24..27)
    c.rect(32, 24, 37, 27, gl[5])
    c.hline(32, 36, 24, gl[6])
    c.px(33, 25, wh[6])
    # Green IC card reader pad & coin/receipt slots
    c.rect(32, 28, 35, 29, gr[4])
    c.vline(39, 24, 26, st[1])
    c.rect(38, 28, 40, 29, st[1])

    c.save("jp-j18-exit8-locker-w")


# ---------------------------------------------------------------------------
# 10. jp-j18-exit8-tactile-t (4x2 = 64x32, Class C)
# Walkable ground decal of sterile light-grey Japanese underground passageway
# floor tiles bisected by a crisp yellow tactile guide line.
# ---------------------------------------------------------------------------
def gen_exit8_tactile_t() -> None:
    c = PixelCanvas(64, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    sw = P["straw"]

    # Walkable stepped ceramic-tile ground decal footprint (soft stepped outer corners,
    # ZERO tall vertical front wall, calm sterile floor contrast)
    for y in range(2, 30):
        # Stepped tile mosaic silhouette at corners so decal blends naturally on floor
        if y in (2, 29):
            x_start, x_end = 4, 59
        elif y in (3, 28):
            x_start, x_end = 2, 61
        else:
            x_start, x_end = 1, 62

        for x in range(x_start, x_end + 1):
            # Subtle 1px outer ceramic tile bevel edge
            if y == 29 or x == x_end:
                c.px(x, y, cw[2])
                continue
            if y == 2 or x == x_start:
                c.px(x, y, cw[4])
                continue

            # Sterile light-grey 10x9 foreshortened ceramic underground passageway floor tiles
            gx = (x - 2) % 10
            gy = (y - 2) % 9
            tx_idx = (x - 2) // 10
            ty_idx = (y - 2) // 9
            if gx == 0 or gy == 0:
                c.px(x, y, cw[2])      # calm low-contrast mortar seam
            else:
                if gy == 1 and gx in (1, 2, 3):
                    c.px(x, y, cw[5])  # soft fluorescent floor sheen
                elif (tx_idx + ty_idx) % 2 == 0:
                    c.px(x, y, cw[4])
                else:
                    c.px(x, y, wh[3])

    # --- CRISP YELLOW JAPANESE TACTILE GUIDE LINE (点字ブロック, x=2..61, y=11..20) ---
    # 6 contiguous 10x10px foreshortened yellow tactile paving blocks bisecting the floor strip
    c.hline(2, 61, 10, cw[2])          # recessed mortar seam above yellow line
    c.hline(2, 61, 21, cw[2])          # recessed mortar seam below yellow line

    for blk in range(6):
        bx1 = 2 + blk * 10
        bx2 = bx1 + 9
        # Tactile block base body
        c.rect(bx1, 11, bx2, 20, yl[4])
        # Inter-block seam & top-left block bevel highlight
        c.vline(bx1, 11, 20, yl[5])
        c.hline(bx1, bx2 - 1, 11, yl[5])
        c.vline(bx2, 11, 20, sw[3])
        c.hline(bx1, bx2, 20, yl[3])

        # Four crisp horizontal raised directional guidance ribs per block (senjo tenji block)
        for ry in (12, 14, 17, 19):
            c.hline(bx1 + 1, bx2 - 2, ry, yl[5])      # lit top ridge of tactile bar
            if ry + 1 < 20:
                c.hline(bx1 + 1, bx2 - 2, ry + 1, yl[3])  # subtle 1px underside bar relief

    c.save("jp-j18-exit8-tactile-t")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j18-exit8-sign-yl", 4, 2, "A"),
    ("jp-j18-exit8-sign-0", 4, 2, "A"),
    ("jp-j18-exit8-rules-bd", 3, 3, "A"),
    ("jp-j18-exit8-poster-3", 4, 3, "A"),
    ("jp-j18-exit8-metal-dr", 3, 3, "A"),
    ("jp-j18-exit8-cctv-cam", 2, 2, "A"),
    ("jp-j18-exit8-fluor-lg", 4, 1, "A"),
    ("jp-j18-exit8-vent-gr", 3, 2, "A"),
    ("jp-j18-exit8-locker-w", 3, 3, "A"),
    ("jp-j18-exit8-tactile-t", 4, 2, "C"),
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
        "J18 Exit 8 & Abandoned Ruins - Batch j18_b01 Liminal Underground Passage, Signs & Posters (4x QA + 1x | fable-city.json)",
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
    gen_exit8_sign_yl()
    gen_exit8_sign_0()
    gen_exit8_rules_bd()
    gen_exit8_poster_3()
    gen_exit8_metal_dr()
    gen_exit8_cctv_cam()
    gen_exit8_fluor_lg()
    gen_exit8_vent_gr()
    gen_exit8_locker_w()
    gen_exit8_tactile_t()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
