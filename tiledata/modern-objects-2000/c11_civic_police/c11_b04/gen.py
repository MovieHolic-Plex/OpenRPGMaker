#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel Art Generator for Modern Objects 2000
Category: c11_civic_police / Batch: c11_b04 (법원 법정·판사석·변호인·배심원 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Perspective: Strict Form-Class A/B/C 3/4 top-down orthographic projection.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            h_clean = h.lstrip("#")
            rgb = (int(h_clean[0:2], 16), int(h_clean[2:4], 16), int(h_clean[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] == 0:
                self.px[x, y] = TRANSPARENT
            else:
                rgb = (col[0], col[1], col[2])
                assert rgb in ALLOWED_RGB and rgb != (0, 0, 0), f"Illegal RGB {rgb}"
                self.px[x, y] = (col[0], col[1], col[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def beveled_panel(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        recess_dark: tuple[int, int, int, int],
        fill_col: tuple[int, int, int, int],
        hi_col: tuple[int, int, int, int],
        inner_col: tuple[int, int, int, int] | None = None,
    ) -> None:
        """Recessed architectural wood panel with top/left shadow and bottom/right catch-light."""
        self.rect(x0, y0, x1, y1, fill_col)
        self.hline(x0, x1, y0, recess_dark)
        self.vline(x0, y0, y1, recess_dark)
        self.hline(x0 + 1, x1, y1, hi_col)
        self.vline(x1, y0 + 1, y1, hi_col)
        if inner_col is not None and (x1 - x0 >= 4) and (y1 - y0 >= 4):
            self.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, inner_col)
            self.set(x0 + 2, y0 + 2, hi_col)

    def wood_grain_top(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: list[tuple[int, int, int, int]],
        idx_base: int = 4,
        idx_hi: int = 5,
        idx_lo: int = 3,
    ) -> None:
        """Polished 3/4 top wood deck with subtle horizontal wood grain & top-left sheen."""
        self.rect(x0, y0, x1, y1, ramp[idx_base])
        self.hline(x0, x1 - 1, y0, ramp[idx_hi])
        self.vline(x0, y0, y1, ramp[idx_hi])
        self.vline(x1, y0 + 1, y1, ramp[idx_lo])
        for y in range(y0 + 1, y1):
            for x in range(x0 + 2, x1 - 1):
                if ((x // 4) + y * 3) % 7 == 0:
                    self.set(x, y, ramp[idx_hi])
                elif ((x // 5) + y * 2) % 9 == 0:
                    self.set(x, y, ramp[idx_lo])


def draw_leather_chair_back_34(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    leather_ramp: list[tuple[int, int, int, int]],
    wood_ramp: list[tuple[int, int, int, int]],
    with_wood_arms: bool = False,
    channel_quilt: bool = True,
) -> None:
    """3/4 view upper executive armchair/swivel backrest facing south (viewer)."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    # Optional carved wooden side armrests flanking the chair back
    if with_wood_arms and h >= 6:
        ay0 = y0 + 3
        for ax in (x0 - 1, x1 + 1):
            c.vline(ax, ay0, y1, wood_ramp[0])
        c.vline(x0, ay0 + 1, y1, wood_ramp[5])
        c.vline(x1, ay0 + 1, y1, wood_ramp[3])

    # Outer dark outline
    c.rect(x0 + 1, y0, x1 - 1, y1, wood_ramp[0])
    c.rect(x0, y0 + 1, x1, y1, wood_ramp[0])
    # Wooden top crown rail (2px 3/4 top thickness)
    c.hline(x0 + 1, x1 - 1, y0 + 1, wood_ramp[5])
    c.hline(x0 + 1, x1 - 1, y0 + 2, wood_ramp[3])
    # Left & right wooden stiles
    c.vline(x0 + 1, y0 + 2, y1, wood_ramp[4])
    c.vline(x1 - 1, y0 + 2, y1, wood_ramp[2])
    # Padded leather cushion face
    if y1 >= y0 + 3:
        c.rect(x0 + 2, y0 + 3, x1 - 2, y1, leather_ramp[3])
        c.hline(x0 + 2, x1 - 3, y0 + 3, leather_ramp[4])
        c.vline(x0 + 2, y0 + 3, y1, leather_ramp[4])
        c.vline(x1 - 2, y0 + 4, y1, leather_ramp[2])
        if channel_quilt and (y1 - (y0 + 3)) >= 3:
            # Executive horizontal channel-stitch seam (clean & zero eye-pareidolia!)
            qy = y0 + 3 + (y1 - (y0 + 3)) // 2
            c.hline(x0 + 3, x1 - 3, qy, leather_ramp[2])
            if qy + 1 <= y1:
                c.hline(x0 + 3, x1 - 4, qy + 1, leather_ramp[4])


# ==============================================================================
# 1. mo2k-c11-judge-bench-lg (4x3 = 64x48, Class A)
# ==============================================================================
def build_judge_bench_lg() -> Image.Image:
    c = Canvas(64, 48)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    st = R["straw"]
    mp = R["maple"]
    gr = R["green"]
    cr = R["cream"]
    kr = R["kuro"]
    sl = R["steel"]
    ap = R["asphalt"]

    # Ground contact shadow (right & bottom)
    c.rect(4, 45, 62, 46, ap[0])
    c.vline(62, 12, 45, ap[0])
    c.hline(5, 61, 46, ap[1])
    c.set(62, 46, ap[0])

    # High-backed Judge's burgundy throne chair peeking behind center top (y=1..6)
    draw_leather_chair_back_34(c, 23, 1, 18, 6, mp, wd, with_wood_arms=True)

    # Strictly vertical Class A bench outer box: x=2..61, y=6..45
    c.rect(2, 6, 61, 45, dw[0])

    # --- 8px Deep 3/4 Rectangular Walnut Top Deck (y=7..14) ---
    c.wood_grain_top(3, 7, 60, 14, wd, idx_base=3, idx_hi=4, idx_lo=2)
    # Raised outer perimeter gallery rail on top deck
    c.hline(3, 60, 7, wd[5])
    c.hline(4, 59, 8, dw[2])
    # Center proud desk section slightly lighter polished walnut
    c.wood_grain_top(19, 8, 44, 14, wd, idx_base=4, idx_hi=5, idx_lo=3)

    # Props on top deck:
    # 1) Banker's green leather blotter + open legal judgement folder (center: x=22..36, y=9..13)
    c.rect(22, 9, 36, 13, gr[1])
    c.rect(23, 9, 35, 12, gr[2])
    c.hline(23, 34, 9, gr[3])
    # Open cream pages on blotter
    c.rect(25, 10, 29, 12, cr[5])
    c.rect(30, 10, 34, 12, cr[4])
    c.vline(29, 10, 12, cr[2])
    c.set(26, 11, cr[2])
    c.set(27, 11, cr[2])
    c.set(31, 11, cr[2])
    c.set(32, 11, cr[2])

    # 2) Stack of thick legal code books on far left of bench (x=6..13, y=8..13)
    c.hline(6, 14, 13, dw[1])  # contact shadow
    c.rect(6, 10, 13, 12, mp[1])
    c.rect(6, 9, 13, 11, mp[3])
    c.hline(7, 12, 9, mp[4])
    c.hline(7, 12, 12, cr[5])
    c.set(9, 10, yl[4])

    # 3) Gooseneck Microphone on left-center (x=16..21, y=5..13)
    c.rect(16, 12, 19, 13, kr[1])
    c.set(17, 12, kr[3])
    c.vline(17, 7, 11, kr[2])
    c.set(18, 6, kr[3])
    c.set(19, 5, kr[3])
    c.rect(20, 5, 21, 6, sl[4])
    c.set(20, 5, sl[6])

    # 4) High-contrast Wooden Gavel & Sound Block on right-center (x=38..48, y=9..13)
    c.rect(38, 12, 48, 13, dw[1])  # crisp desk shadow pad
    # Round dark-walnut sounding block (x=38..42, y=11..13)
    c.rect(38, 12, 42, 13, dw[2])
    c.hline(38, 42, 11, wd[5])
    c.set(39, 11, cd[5])
    # Gavel mallet head + gleaming brass collar + angled oak handle
    c.rect(40, 8, 44, 10, dw[0])
    c.rect(41, 9, 43, 10, cd[5])
    c.set(41, 9, cd[6])
    c.vline(42, 9, 10, yl[4])
    c.line(44, 10, 47, 12, cd[5])
    c.set(47, 12, cd[4])

    # 5) Brass Banker's Desk Lamp on far right (x=51..57, y=5..13)
    c.rect(52, 12, 56, 13, yl[2])
    c.hline(53, 55, 12, yl[4])
    c.vline(54, 8, 11, yl[3])
    c.rect(51, 6, 57, 8, gr[2])
    c.hline(52, 56, 6, gr[4])
    c.hline(51, 57, 8, yl[3])

    # --- 1px Bright Front Cornice Lip (y=15) & 2px Deep Eave Shadow (y=16..17) ---
    c.hline(3, 60, 15, wd[5])
    c.hline(19, 44, 15, cd[5])
    c.hline(3, 60, 16, dw[1])
    c.hline(3, 60, 17, dw[2])
    for dx in range(21, 44, 3):
        c.set(dx, 17, yl[2])

    # --- Vertical Architectural Walnut Front Elevation (y=18..41) ---
    c.rect(3, 18, 60, 41, dw[3])

    for px in (3, 58):
        c.rect(px, 18, px + 2, 41, dw[4])
        c.vline(px, 18, 41, wd[4])
        c.vline(px + 2, 18, 41, dw[1])
        c.hline(px, px + 2, 18, wd[5])
        c.hline(px, px + 2, 41, dw[2])

    for cx in (19, 42):
        c.rect(cx, 18, cx + 2, 41, wd[3])
        c.vline(cx, 18, 41, wd[5])
        c.vline(cx + 1, 18, 41, wd[3])
        c.vline(cx + 2, 18, 41, dw[1])
        c.hline(cx, cx + 2, 18, yl[3])
        c.set(cx, 18, yl[4])
        c.hline(cx, cx + 2, 41, yl[2])

    c.beveled_panel(7, 20, 17, 28, dw[1], dw[2], wd[3], dw[3])
    c.beveled_panel(7, 30, 17, 39, dw[1], dw[2], wd[3], dw[3])
    c.beveled_panel(46, 20, 56, 28, dw[1], dw[2], wd[3], dw[3])
    c.beveled_panel(46, 30, 56, 39, dw[1], dw[2], wd[3], dw[3])

    # Center Proud Crest Panel (x=23..40, y=19..40)
    c.beveled_panel(23, 19, 40, 40, dw[1], dw[2], wd[4], dw[2])
    c.frame(24, 20, 39, 39, yl[1])
    c.set(24, 20, yl[3])
    c.set(39, 20, yl[2])

    # Gleaming Brass Balance-Scales of Justice Crest
    c.vline(31, 22, 36, yl[4])
    c.vline(32, 23, 36, yl[3])
    c.set(31, 22, yl[5])
    c.hline(29, 34, 36, yl[4])
    c.hline(28, 35, 37, yl[2])
    c.hline(26, 37, 25, yl[4])
    c.hline(27, 36, 24, yl[3])
    c.set(31, 24, yl[5])
    c.set(26, 25, yl[5])
    c.set(37, 25, yl[4])
    for sx in (27, 36):
        c.set(sx - 1, 27, st[3])
        c.set(sx + 1, 27, st[3])
        c.set(sx - 2, 29, st[3])
        c.set(sx + 1, 29, st[3])
        c.hline(sx - 2, sx + 1, 30, yl[5])
        c.hline(sx - 1, sx, 31, yl[3])

    # --- Stepped Elevated Dais Plinth Base (y=42..44) ---
    c.hline(3, 60, 42, wd[4])
    c.hline(19, 44, 42, yl[3])
    c.hline(3, 60, 43, dw[2])
    c.hline(3, 60, 44, dw[1])

    return c.img


# ==============================================================================
# 2. mo2k-c11-witness-stand (2x2 = 32x32, Class A)
# ==============================================================================
def build_witness_stand() -> Image.Image:
    c = Canvas(32, 32)
    ch = R["cha"]
    dw = R["darkwood"]
    mp = R["maple"]
    yl = R["yellow"]
    kr = R["kuro"]
    sl = R["steel"]
    nv = R["navy"]
    gl = R["glass"]
    ap = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 29, 30, ap[0])
    c.vline(29, 10, 29, ap[0])

    # Padded burgundy leather witness armchair rising behind booth top (x=9..22, y=1..7)
    draw_leather_chair_back_34(c, 9, 1, 14, 7, mp, ch, with_wood_arms=True)

    # Strictly vertical Class A mahogany witness box: x=3..28, y=7..29
    c.rect(3, 7, 28, 29, dw[0])

    # --- 7px Deep 3/4 Rectangular Mahogany Ledge Top (y=8..14) ---
    c.wood_grain_top(4, 8, 27, 14, ch, idx_base=4, idx_hi=5, idx_lo=3)
    c.hline(4, 27, 8, ch[6])
    c.vline(4, 8, 14, ch[6])
    c.vline(27, 8, 14, ch[3])

    # Oath Book (navy + gold seal) on right side of witness ledge (x=19..24, y=9..13)
    c.rect(19, 10, 24, 13, nv[1])
    c.rect(19, 9, 24, 12, nv[3])
    c.hline(19, 23, 9, nv[4])
    c.hline(19, 24, 13, R["cream"][5])
    c.rect(21, 10, 22, 11, yl[4])

    # Small water cup (x=15..16, y=10..12)
    c.rect(15, 10, 16, 12, gl[4])
    c.set(15, 10, gl[6])

    # Gooseneck Microphone on left of ledge (x=7..12, y=5..13)
    c.rect(7, 12, 10, 13, kr[1])
    c.set(8, 12, kr[3])
    c.vline(8, 7, 11, kr[2])
    c.set(9, 6, kr[3])
    c.set(10, 5, kr[3])
    c.rect(11, 5, 12, 6, sl[5])
    c.set(11, 5, sl[6])

    # --- 1px Bright Front Edge Lip (y=15) & 2px Eave Shadow (y=16..17) ---
    c.hline(4, 27, 15, ch[6])
    c.hline(4, 27, 16, dw[1])
    c.hline(4, 27, 17, ch[1])

    # --- Vertical Paneled Mahogany Front (y=18..27) ---
    c.rect(4, 18, 27, 27, ch[3])
    c.vline(4, 18, 27, ch[5])
    c.vline(5, 18, 27, ch[3])
    c.vline(26, 18, 27, ch[2])
    c.vline(27, 18, 27, ch[1])

    c.beveled_panel(7, 19, 24, 26, ch[1], ch[2], ch[4], ch[3])

    # Framed Gleaming Brass Nameplate ("WITNESS") centered at x=9..22, y=20..24
    c.rect(9, 20, 22, 24, dw[0])
    c.rect(10, 21, 21, 23, yl[4])
    c.hline(10, 20, 21, yl[5])
    c.hline(10, 21, 23, yl[2])
    for lx in (12, 14, 16, 18, 19):
        c.set(lx, 22, yl[1])

    # Base plinth (y=28)
    c.hline(4, 27, 28, ch[4])
    c.hline(5, 26, 28, ch[2])

    return c.img


# ==============================================================================
# 3. mo2k-c11-counsel-table-law (3x2 = 48x32, Class A)
# ==============================================================================
def build_counsel_table_law() -> Image.Image:
    c = Canvas(48, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    mp = R["maple"]
    nv = R["navy"]
    yl = R["yellow"]
    cr = R["cream"]
    sl = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    ap = R["asphalt"]

    # Ground shadow under table & chairs
    c.rect(5, 28, 44, 30, ap[0])
    c.rect(7, 26, 41, 28, ap[1])

    # Two Wooden Armchairs with sculpted wood side-arms tucked on the north side (x=8..19 and x=28..39)
    draw_leather_chair_back_34(c, 8, 1, 12, 8, mp, wd, with_wood_arms=True)
    draw_leather_chair_back_34(c, 28, 1, 12, 8, mp, wd, with_wood_arms=True)

    # Strictly vertical Class A walnut counsel table silhouette: x=3..44, y=7..29
    c.rect(3, 7, 44, 21, dw[0])
    c.wood_grain_top(4, 8, 43, 16, wd, idx_base=4, idx_hi=5, idx_lo=3)
    c.frame(5, 9, 42, 15, wd[3])
    c.hline(5, 41, 9, wd[5])

    # --- Props on 9px Deep Counsel Tabletop ---
    # 1) Thick Law Binders (left: x=6..14, y=6..14) + tabletop contact shadow
    c.hline(6, 15, 14, wd[2])
    binders = [(6, mp), (9, nv), (12, mp)]
    for bx, bramp in binders:
        c.rect(bx, 6, bx + 2, 13, bramp[0])
        c.hline(bx, bx + 2, 6, cr[5])
        c.rect(bx, 7, bx + 2, 12, bramp[3])
        c.vline(bx, 7, 12, bramp[4])
        c.hline(bx, bx + 1, 8, yl[4])
        c.set(bx + 1, 11, cr[5])

    # 2) Open Laptop + Yellow Legal Pad (center: x=18..32, y=6..15)
    c.hline(18, 27, 15, wd[2])
    c.rect(18, 6, 26, 11, kr[1])
    c.rect(19, 7, 25, 10, gl[5])
    c.hline(19, 25, 7, nv[3])
    c.hline(20, 24, 8, R["white"][6])
    c.hline(20, 23, 9, R["white"][5])
    c.rect(18, 12, 26, 14, sl[4])
    c.hline(19, 25, 12, kr[2])
    c.hline(19, 25, 13, kr[3])
    c.hline(18, 26, 14, sl[5])
    # Yellow legal pad + pen
    c.rect(28, 10, 32, 14, yl[4])
    c.hline(28, 32, 10, mp[3])
    c.hline(29, 31, 11, yl[5])
    c.hline(29, 31, 13, yl[3])

    # 3) Structured Leather Lawyer's Briefcase (right: x=34..42, y=7..15)
    c.hline(34, 42, 15, wd[2])
    c.rect(34, 7, 42, 14, dw[0])
    c.rect(35, 8, 41, 10, ch[5])
    c.hline(35, 40, 8, ch[6])
    c.hline(37, 39, 7, ch[3])
    c.rect(35, 11, 41, 13, ch[3])
    c.set(36, 11, yl[4])
    c.set(40, 11, yl[4])

    # --- 1px Bright Front Tabletop Lip (y=17) & 2px Apron/Eave (y=18..20) ---
    c.hline(4, 43, 17, cd[5])
    c.hline(4, 43, 18, dw[1])
    c.rect(4, 19, 43, 20, dw[3])
    c.hline(5, 7, 19, yl[3])
    c.hline(40, 42, 19, yl[3])

    # --- Sturdy Vertical Walnut Table Legs + Modesty Panel + Chair Legs Under ---
    c.rect(3, 21, 7, 29, dw[0])
    c.rect(4, 21, 6, 28, wd[3])
    c.vline(4, 21, 28, wd[5])
    c.hline(4, 6, 28, yl[3])

    c.rect(40, 21, 44, 29, dw[0])
    c.rect(41, 21, 43, 28, wd[3])
    c.vline(41, 21, 28, wd[4])
    c.hline(41, 43, 28, yl[3])

    c.rect(8, 21, 39, 26, dw[0])
    c.beveled_panel(8, 21, 39, 25, dw[1], dw[2], wd[3], dw[2])

    for lx in (10, 17, 30, 37):
        c.rect(lx, 27, lx + 1, 28, dw[2])
        c.set(lx, 27, wd[3])

    return c.img


# ==============================================================================
# 4. mo2k-c11-court-pew-gallery (4x2 = 64x32, Class A)
# ==============================================================================
def build_court_pew_gallery() -> Image.Image:
    c = Canvas(64, 32)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    mp = R["maple"]
    yl = R["yellow"]
    ap = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 61, 30, ap[0])
    c.hline(8, 55, 27, ap[1])

    # Backrest Oak Frame spanning cleanly into end-stiles: x=2..61, y=4..16
    c.rect(2, 4, 61, 16, dw[0])
    # 3px 3/4 Top Oak Crest Rail (y=5..7)
    c.hline(3, 60, 5, cd[6])
    c.hline(3, 60, 6, cd[5])
    c.hline(3, 60, 7, cd[3])
    # Small brass seat-row number plate at center of top rail
    c.rect(30, 5, 33, 6, yl[4])
    c.set(30, 5, yl[5])

    # Paneled Oak Backrest divided into 4 spectator bays (y=8..15)
    c.rect(3, 8, 60, 15, cd[3])
    c.hline(3, 60, 8, wd[2])
    bays = [(8, 18), (20, 30), (33, 43), (45, 55)]
    for bx0, bx1 in bays:
        c.beveled_panel(bx0, 9, bx1, 14, wd[2], cd[2], cd[4], cd[3])

    # --- Deep 7px 3/4 Seat Deck with Burgundy Cushion (y=16..22) ---
    c.rect(7, 15, 56, 24, dw[0])
    c.rect(8, 16, 55, 20, mp[3])
    c.hline(8, 55, 16, mp[2])
    c.hline(8, 55, 17, mp[4])
    c.hline(8, 55, 20, mp[4])
    for sx in (13, 25, 38, 50):
        c.set(sx, 18, mp[1])
        c.set(sx + 1, 18, mp[5])
    for div_x in (19, 31, 44):
        c.vline(div_x, 16, 20, mp[2])

    # Polished Oak Front Seat Lip (y=21, 1px) + Oak Apron (y=22..23) + Eave Shadow (y=24)
    c.hline(8, 55, 21, cd[6])
    c.hline(8, 55, 22, cd[4])
    c.hline(8, 55, 23, wd[3])
    c.hline(8, 55, 24, dw[1])

    # Center Oak Support Leg under seat (x=30..33, y=25..29)
    c.rect(30, 25, 33, 29, dw[0])
    c.rect(31, 25, 32, 28, cd[3])
    c.vline(31, 25, 28, cd[4])

    # --- Strictly Vertical Carved Oak End Panels / Armrests (Left x=2..7, Right x=56..61) ---
    for ex0 in (2, 56):
        ex1 = ex0 + 5
        # Rear upright stile rising cleanly from y=4..10
        c.rect(ex0, 4, ex1, 29, dw[0])
        c.rect(ex0 + 1, 5, ex1 - 1, 9, cd[4])
        c.hline(ex0 + 1, ex1 - 1, 5, cd[6])
        c.vline(ex0 + 1, 5, 9, cd[5])

        # 5px 3/4 Top Oak Armrest Cap (y=11..15)
        c.hline(ex0, ex1, 10, dw[0])
        c.rect(ex0 + 1, 11, ex1 - 1, 15, cd[5])
        c.hline(ex0 + 1, ex1 - 1, 11, cd[6])
        c.vline(ex0 + 1, 11, 15, cd[6])
        # 1px front armrest lip (y=16) + 1px eave shadow (y=17)
        c.hline(ex0 + 1, ex1 - 1, 16, cd[6])
        c.hline(ex0 + 1, ex1 - 1, 17, wd[2])
        # Carved vertical end panel front face with Gothic/Civic arch relief (y=18..27)
        c.rect(ex0 + 1, 18, ex1 - 1, 27, cd[4])
        c.vline(ex0 + 1, 18, 27, cd[5])
        c.vline(ex1 - 1, 18, 27, cd[2])
        c.beveled_panel(ex0 + 2, 19, ex1 - 2, 26, wd[2], wd[3], cd[5])
        # Brass rosette accent near top of carved cheek
        c.set(ex0 + 2, 20, yl[4])
        # Stepped oak foot pad (y=28)
        c.hline(ex0 + 1, ex1 - 1, 28, cd[5])

    return c.img


# ==============================================================================
# 5. mo2k-c11-jury-box-2tier (4x3 = 64x48, Class A)
# ==============================================================================
def build_jury_box_2tier() -> Image.Image:
    c = Canvas(64, 48)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    mp = R["maple"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]
    kr = R["kuro"]
    sl = R["steel"]
    ap = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 45, 62, 46, ap[0])
    c.vline(62, 8, 45, ap[0])

    # Strictly vertical outer walnut Jury Box enclosure: x=2..61, y=3..45
    c.rect(2, 3, 61, 45, dw[0])

    # --- Back Rail & Side Walls of Elevated Tier 2 (y=4..15) ---
    c.rect(3, 4, 60, 6, wd[4])
    c.hline(3, 60, 4, wd[5])
    c.hline(3, 60, 7, dw[1])
    c.rect(5, 8, 58, 15, dw[1])

    # 3 Back-Row (Tier 2) Executive Leather Swivel Chairs (y=5..14) - channel quilted!
    chair_xs = [8, 25, 42]
    for cx in chair_xs:
        draw_leather_chair_back_34(c, cx, 5, 14, 9, ch, wd, channel_quilt=True)
        # Sleek curved swivel armrests + center swivel cylinder hint
        c.rect(cx - 1, 10, cx, 13, kr[1])
        c.rect(cx + 14, 10, cx + 15, 13, kr[1])
        c.set(cx - 1, 10, kr[4])
        c.set(cx + 14, 10, kr[4])
        c.rect(cx + 6, 14, cx + 7, 14, sl[3])

    # --- Tier-2 Internal Step / Divider Rail (y=15..16) ---
    c.hline(5, 58, 15, wd[4])
    c.hline(5, 58, 16, dw[2])
    c.rect(5, 17, 58, 26, dw[1])

    # 3 Front-Row (Tier 1) Burgundy Executive Leather Swivel Chairs (y=16..25)
    for cx in chair_xs:
        draw_leather_chair_back_34(c, cx, 16, 14, 9, mp, wd, channel_quilt=True)
        c.rect(cx - 1, 21, cx, 24, kr[1])
        c.rect(cx + 14, 21, cx + 15, 24, kr[1])
        c.set(cx - 1, 21, kr[4])
        c.set(cx + 14, 21, kr[4])
        c.rect(cx + 6, 25, cx + 7, 25, sl[3])

    # Continuous vertical Left & Right Walnut Side Walls (x=3..4 and x=59..60, y=4..26)
    for sx in (3, 59):
        c.rect(sx, 4, sx + 1, 26, wd[4])
        c.vline(sx, 4, 26, wd[5])
        c.vline(sx + 1, 4, 26, wd[3])

    # --- Front Class A Walnut Enclosure + 7px Deep Notepad Ledge (y=26..44) ---
    c.hline(3, 60, 26, dw[0])
    c.wood_grain_top(3, 27, 60, 33, wd, idx_base=4, idx_hi=5, idx_lo=3)

    # Juror Notepads, Legal Pad, Water Cup & Pens on the 7px Ledge!
    # Left juror pad + brass pen
    c.rect(10, 28, 15, 32, cr[5])
    c.hline(10, 15, 28, cr[6])
    c.hline(11, 14, 30, cr[2])
    c.vline(17, 29, 32, yl[4])
    # Water cup beside center
    c.rect(23, 29, 24, 31, R["glass"][5])
    c.set(23, 29, R["white"][6])
    # Center juror yellow legal pad
    c.rect(29, 28, 34, 32, yl[4])
    c.hline(29, 34, 28, mp[3])
    c.hline(30, 33, 29, yl[5])
    c.hline(30, 33, 31, yl[3])
    # Right juror navy binder + cream pad
    c.rect(45, 28, 50, 32, R["navy"][3])
    c.rect(46, 29, 51, 32, cr[5])
    c.hline(47, 50, 30, cr[2])

    # 1px Bright Front Edge Lip (y=34) & 2px Eave Shadow (y=35..36)
    c.hline(3, 60, 34, cd[5])
    c.hline(3, 60, 35, dw[1])
    c.hline(3, 60, 36, dw[2])

    # Front Vertical Walnut Paneling (y=37..43)
    c.rect(3, 37, 60, 43, dw[3])
    c.vline(3, 37, 43, wd[4])
    c.vline(60, 37, 43, dw[1])
    panel_ranges = [(6, 20), (24, 39), (43, 57)]
    for px0, px1 in panel_ranges:
        c.beveled_panel(px0, 38, px1, 42, dw[1], dw[2], wd[3], dw[3])
    # Framed brass JURY plaque on center panel
    c.rect(28, 39, 35, 41, dw[0])
    c.hline(29, 34, 40, yl[4])
    c.set(29, 40, yl[5])

    # Plinth base (y=44)
    c.hline(3, 60, 44, wd[4])
    c.hline(4, 59, 44, dw[2])

    return c.img


# ==============================================================================
# 6. mo2k-c11-court-bar-rail (4x2 = 64x32, Class C)
# ==============================================================================
def build_court_bar_rail() -> Image.Image:
    c = Canvas(64, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    ap = R["asphalt"]

    # Ground projection shadows (open Class C frame shadow on floor!)
    c.rect(3, 28, 25, 29, ap[0])
    c.rect(39, 28, 61, 29, ap[0])
    c.hline(26, 31, 29, ap[1])
    c.hline(33, 38, 29, ap[1])

    def draw_newel_post(x0: int) -> None:
        x1 = x0 + 4
        c.rect(x0, 7, x1, 28, dw[0])
        c.rect(x0 + 1, 8, x1 - 1, 11, wd[5])
        c.hline(x0 + 1, x1 - 1, 8, cd[5])
        c.set(x0 + 2, 9, cd[6])
        c.hline(x0 + 1, x1 - 1, 11, cd[5])
        c.hline(x0 + 1, x1 - 1, 12, dw[1])
        c.hline(x0 + 1, x1 - 1, 13, yl[4])
        c.set(x0 + 1, 13, yl[5])
        c.rect(x0 + 1, 14, x1 - 1, 26, wd[3])
        c.vline(x0 + 1, 14, 26, wd[4])
        c.vline(x1 - 1, 14, 26, dw[2])
        c.vline(x0 + 2, 16, 24, dw[2])
        c.hline(x0 + 1, x1 - 1, 27, wd[4])

    def draw_balustrade_span(x0: int, x1: int) -> None:
        c.rect(x0, 10, x1, 14, dw[0])
        c.hline(x0, x1, 11, wd[5])
        c.hline(x0, x1, 12, wd[4])
        c.hline(x0, x1, 13, cd[5])

        c.rect(x0, 24, x1, 27, dw[0])
        c.hline(x0, x1, 25, wd[4])
        c.hline(x0, x1, 26, dw[3])

        spindle_xs = [x0 + 2, (x0 + x1) // 2 - 1, x1 - 3]
        for sx in spindle_xs:
            c.rect(sx - 1, 15, sx + 2, 23, dw[0])
            for sy in range(15, 24):
                if sy in (16, 22):
                    c.set(sx, sy, cd[5])
                    c.set(sx + 1, sy, wd[3])
                elif sy in (18, 19, 20):
                    c.set(sx, sy, wd[5])
                    c.set(sx + 1, sy, wd[3])
                else:
                    c.set(sx, sy, wd[4])
                    c.set(sx + 1, sy, dw[2])

    draw_balustrade_span(7, 20)
    draw_balustrade_span(43, 56)

    # --- Twin Brass-Hinged Swinging Center Gates (Left leaf x=26..31, Right leaf x=32..37) ---
    for gx0, gx1, is_left in [(26, 31, True), (32, 37, False)]:
        c.rect(gx0, 12, gx1, 25, dw[0])
        # Smooth 3/4 top rail of swinging gate leaf (2px top + 1px lip)
        c.hline(gx0 + 1, gx1 - 1, 12, wd[5])
        c.hline(gx0 + 1, gx1 - 1, 13, cd[5])
        if is_left:
            c.set(gx1, 12, TRANSPARENT)
        else:
            c.set(gx0, 12, TRANSPARENT)

        # Gate wood stiles + recessed spindle infill
        c.rect(gx0 + 1, 14, gx1 - 1, 24, wd[3])
        c.vline(gx0 + 1, 14, 24, wd[4])
        c.vline(gx1 - 1, 14, 24, dw[2])
        c.rect(gx0 + 2, 15, gx1 - 2, 22, dw[1])
        c.vline(gx0 + 2, 15, 22, wd[4])  # inner vertical spindle
        c.hline(gx0 + 1, gx1 - 1, 23, wd[4])
        c.hline(gx0 + 1, gx1 - 1, 24, dw[3])

    # Gleaming Twin Brass Double-Action Spring Hinges attaching gates to inner posts
    for hy in (14, 22):
        c.rect(25, hy, 26, hy + 1, yl[4])
        c.set(25, hy, yl[5])
        c.rect(37, hy, 38, hy + 1, yl[4])
        c.set(37, hy, yl[5])

    # Center Brass Latch Plates where the two swinging gates meet
    c.rect(30, 17, 31, 19, yl[4])
    c.set(30, 17, yl[5])
    c.rect(32, 17, 33, 19, yl[3])
    c.set(32, 17, yl[4])

    for px in (2, 21, 38, 57):
        draw_newel_post(px)

    return c.img


# ==============================================================================
# 7. mo2k-c11-court-seal-emblem (2x2 = 32x32, Class B)
# ==============================================================================
def build_court_seal_emblem() -> Image.Image:
    c = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    st = R["straw"]
    nv = R["navy"]
    ink = R["ink"]

    cx, cy = 15.5, 15.5

    # 1) Bottom-right wall relief drop shadow
    for y in range(2, 31):
        for x in range(2, 31):
            dist_sh = math.hypot(x - (cx + 1.0), y - (cy + 1.5))
            if dist_sh <= 13.2:
                c.set(x, y, ink[0])

    # 2) Circular Walnut & Gold Medallion Rings + Royal Navy Inner Field
    for y in range(1, 30):
        for x in range(1, 30):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            light = (-dx - dy) / (max(r, 1.0) * 1.414)

            if r <= 13.2:
                if r > 12.1:
                    if dy < -8.0 and abs(dx) < 8.0:
                        c.set(x, y, wd[3])
                    else:
                        c.set(x, y, dw[0])
                elif r > 9.9:
                    if light > 0.45:
                        c.set(x, y, cd[5])
                    elif light > 0.05:
                        c.set(x, y, wd[4])
                    elif light > -0.4:
                        c.set(x, y, wd[3])
                    else:
                        c.set(x, y, dw[2])
                elif r > 8.6:
                    if light > 0.4:
                        c.set(x, y, yl[5])
                    elif light > -0.1:
                        c.set(x, y, yl[4])
                    elif light > -0.5:
                        c.set(x, y, yl[3])
                    else:
                        c.set(x, y, yl[1])
                elif r > 7.8:
                    c.set(x, y, nv[0])
                else:
                    if light > 0.35:
                        c.set(x, y, nv[2])
                    else:
                        c.set(x, y, nv[1])

    # Cardinal Gold Studs on the Walnut Ring
    for sx, sy in [(15, 4), (16, 4), (15, 27), (16, 27), (4, 15), (4, 16), (27, 15), (27, 16)]:
        c.set(sx, sy, yl[4])

    # 3) Curved Golden Laurel Wreath Arcs cradling the lower seal field
    laurel_pts = [
        (9, 20, st[3]), (10, 21, yl[3]), (11, 22, st[4]),
        (22, 20, st[3]), (21, 21, yl[3]), (20, 22, st[4]),
    ]
    for lx, ly, lcol in laurel_pts:
        c.set(lx, ly, lcol)

    # 4) Balanced Golden Scales of Justice High-Relief inside the Seal
    c.vline(15, 8, 22, yl[5])
    c.vline(16, 9, 22, yl[3])
    c.set(15, 8, yl[5])
    c.hline(13, 18, 22, yl[4])
    c.hline(12, 19, 23, yl[2])
    c.set(13, 22, yl[5])

    # Ornate Horizontal Balance Beam (x=9..22, y=11)
    c.hline(9, 22, 11, yl[5])
    c.hline(10, 21, 12, yl[3])
    c.hline(14, 17, 10, yl[4])

    # Left Weighing Pan & Chains
    c.line(9, 12, 8, 17, st[4])
    c.line(10, 12, 12, 17, st[3])
    c.hline(8, 12, 18, yl[5])
    c.hline(9, 11, 19, yl[3])

    # Right Weighing Pan & Chains
    c.line(21, 12, 19, 17, st[4])
    c.line(22, 12, 23, 17, st[3])
    c.hline(19, 23, 18, yl[5])
    c.hline(20, 22, 19, yl[3])

    return c.img


# ==============================================================================
# 8. mo2k-c11-stenographer-desk (2x2 = 32x32, Class B)
# ==============================================================================
def build_stenographer_desk() -> Image.Image:
    c = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kr = R["kuro"]
    sl = R["steel"]
    gl = R["glass"]
    rd = R["red"]
    wh = R["white"]
    yl = R["yellow"]
    gr = R["green"]
    ap = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 29, 30, ap[0])
    c.rect(14, 27, 27, 29, ap[1])

    # --- Lower Body: Compact Courtroom Clerk Desk (x=2..29, y=9..29, strictly vertical!) ---
    c.rect(2, 9, 29, 18, dw[0])
    # 7px Deep 3/4 Rectangular Walnut Desktop (y=10..16)
    c.wood_grain_top(3, 10, 28, 16, wd, idx_base=4, idx_hi=5, idx_lo=3)
    c.hline(3, 28, 17, cd[5])
    c.hline(3, 28, 18, dw[1])

    # Left Drawer Pedestal (x=2..13, y=19..29)
    c.rect(2, 19, 13, 29, dw[0])
    c.rect(3, 19, 12, 28, dw[3])
    c.vline(3, 19, 28, wd[4])
    c.beveled_panel(4, 20, 11, 23, dw[1], wd[3], wd[4])
    c.beveled_panel(4, 24, 11, 27, dw[1], wd[3], wd[4])
    c.hline(7, 8, 21, yl[4])
    c.hline(7, 8, 25, yl[4])

    # Right Table Panel Leg (x=26..29, y=19..29)
    c.rect(26, 19, 29, 29, dw[0])
    c.rect(27, 19, 28, 28, wd[3])
    c.vline(27, 19, 28, wd[4])

    # Dark recessed knee-well back panel (x=14..25, y=19..24)
    c.rect(14, 19, 25, 24, dw[1])
    c.hline(14, 25, 24, dw[0])

    # --- Tripod Steno Machine Stand pulled up close in front of right knee-well! ---
    # Vertical steel tripod column connecting under steno mount + 3 splayed tripod legs
    c.rect(19, 15, 22, 18, kr[1])           # clamp / tripod post collar at front edge
    c.vline(20, 15, 26, sl[5])
    c.vline(21, 15, 26, kr[2])
    c.line(20, 25, 16, 29, sl[4])
    c.line(21, 25, 24, 29, sl[3])
    c.vline(20, 25, 29, sl[5])
    c.set(16, 29, kr[1])
    c.set(20, 29, kr[1])
    c.set(24, 29, kr[1])

    # --- Upper Class B Thin & Specialized Components ---
    # 1) Slim Flat LCD Transcript Monitor on left-back (x=4..13, y=3..11) — 1px slim bezel!
    c.rect(4, 3, 13, 9, kr[0])
    c.hline(5, 12, 3, kr[3])
    c.rect(5, 4, 12, 8, gl[5])
    c.hline(5, 12, 4, R["navy"][3])
    c.hline(6, 11, 5, wh[6])
    c.hline(6, 10, 6, wh[5])
    c.hline(6, 11, 7, wh[6])
    c.set(12, 8, gr[4])                     # tiny green power LED
    c.rect(8, 9, 9, 10, kr[2])
    c.hline(6, 11, 11, kr[2])
    c.hline(7, 10, 11, sl[4])

    # 2) Courtroom Stenotype Machine + Paper Tape Fold (right: x=16..25, y=5..15)
    c.rect(18, 5, 23, 8, kr[1])
    c.rect(19, 5, 22, 8, wh[5])
    c.hline(19, 22, 5, wh[6])
    c.hline(20, 21, 6, sl[3])
    c.hline(20, 21, 7, sl[3])
    c.rect(16, 8, 25, 15, kr[0])
    c.rect(17, 9, 24, 11, kr[3])
    c.hline(17, 23, 9, kr[4])
    c.rect(17, 12, 24, 14, kr[1])
    for kx in (17, 18, 19, 22, 23, 24):
        c.set(kx, 12, wh[5])
        c.set(kx, 13, wh[4])
    c.set(20, 14, wh[6])
    c.set(21, 14, wh[5])

    # 3) Official Red Court Stamp Pad + Wooden Seal Stamp (front-left: x=5..12, y=13..15)
    c.rect(5, 13, 10, 15, kr[1])
    c.rect(6, 13, 9, 14, rd[3])
    c.set(6, 13, rd[4])
    c.vline(12, 12, 14, cd[5])
    c.set(12, 14, rd[3])

    return c.img


# ==============================================================================
# 9. mo2k-c11-law-bookshelf-set (3x3 = 48x48, Class A)
# ==============================================================================
def build_law_bookshelf_set() -> Image.Image:
    c = Canvas(48, 48)
    ch = R["cha"]
    dw = R["darkwood"]
    cd = R["cedar"]
    mp = R["maple"]
    nv = R["navy"]
    yl = R["yellow"]
    cr = R["cream"]
    gr = R["green"]
    ap = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 45, 45, 46, ap[0])
    c.vline(45, 6, 45, ap[0])

    # Strictly vertical Class A tall mahogany bookcase: x=3..44, y=2..45
    c.rect(3, 2, 44, 45, dw[0])

    # --- 6px Deep 3/4 Rectangular Mahogany Top Deck (y=3..8) ---
    c.wood_grain_top(4, 3, 43, 8, ch, idx_base=4, idx_hi=5, idx_lo=3)
    c.frame(5, 4, 42, 7, ch[3])
    c.hline(5, 41, 4, ch[6])

    # --- 1px Bright Front Crown Lip (y=9) & 2px Deep Eave Shadow (y=10..11) ---
    c.hline(4, 43, 9, ch[6])
    c.hline(4, 43, 10, dw[1])
    c.hline(4, 43, 11, ch[1])

    # Outer Vertical Mahogany Side Stiles (x=4..5 and x=42..43, y=10..42)
    c.rect(4, 10, 5, 42, ch[4])
    c.vline(4, 10, 42, ch[5])
    c.rect(42, 10, 43, 42, ch[2])
    c.vline(43, 10, 42, ch[1])

    # Center Vertical Mahogany Mullion (x=23..24, y=10..42)
    c.vline(23, 10, 42, ch[4])
    c.vline(24, 10, 42, ch[2])

    def fill_law_bay(x0: int, x1: int, y_top: int, y_bot: int, pattern: list[tuple[str, int]]) -> None:
        c.rect(x0, y_top, x1, y_bot, dw[0])
        c.hline(x0, x1, y_top, dw[1])
        cur_x = x0
        for style, bw in pattern:
            if cur_x + bw - 1 > x1:
                break
            if style == "burgundy":
                br = mp
            elif style == "navy":
                br = nv
            elif style == "leather":
                br = cd
            else:
                br = gr

            top_y = y_top + 1 if bw >= 3 else y_top + 2
            c.hline(cur_x, cur_x + bw - 1, top_y, cr[5])
            if bw >= 3:
                c.set(cur_x + bw - 1, top_y, cr[3])
            c.rect(cur_x, top_y + 1, cur_x + bw - 1, y_bot, br[3])
            c.vline(cur_x, top_y + 1, y_bot, br[4])
            c.vline(cur_x + bw - 1, top_y + 1, y_bot, br[1])

            band_w = max(1, bw - 1)
            c.hline(cur_x, cur_x + band_w - 1, top_y + 2, yl[4])
            if (y_bot - top_y) >= 6:
                c.hline(cur_x, cur_x + band_w - 1, y_bot - 2, yl[3])
            if style in ("burgundy", "navy") and (y_bot - top_y) >= 7:
                patch_col = mp[2] if style == "navy" else nv[1]
                c.hline(cur_x, cur_x + band_w - 1, top_y + 4, patch_col)
                c.set(cur_x, top_y + 4, yl[5])

            cur_x += bw

    # Tier 1: y=12..20, Shelf Plank: y=21..22
    fill_law_bay(6, 22, 12, 20, [("burgundy", 3), ("burgundy", 3), ("burgundy", 3), ("burgundy", 3), ("navy", 3), ("leather", 2)])
    fill_law_bay(25, 41, 12, 20, [("navy", 3), ("navy", 3), ("navy", 3), ("navy", 3), ("navy", 3), ("leather", 2)])
    c.hline(6, 22, 21, ch[5])
    c.hline(6, 22, 22, ch[2])
    c.hline(25, 41, 21, ch[5])
    c.hline(25, 41, 22, ch[2])

    # Tier 2: y=23..31, Shelf Plank: y=32..33 (densely filled across both bays!)
    fill_law_bay(6, 22, 23, 31, [("navy", 3), ("navy", 3), ("navy", 3), ("leather", 3), ("burgundy", 3), ("burgundy", 2)])
    fill_law_bay(25, 41, 23, 31, [("burgundy", 3), ("burgundy", 3), ("burgundy", 3), ("burgundy", 3), ("navy", 3), ("navy", 2)])
    c.hline(6, 22, 32, ch[5])
    c.hline(6, 22, 33, ch[2])
    c.hline(25, 41, 32, ch[5])
    c.hline(25, 41, 33, ch[2])

    # Tier 3 (Heavy oversized folio casebooks): y=34..42
    fill_law_bay(6, 22, 34, 42, [("burgundy", 4), ("burgundy", 4), ("burgundy", 3), ("navy", 3), ("navy", 3)])
    fill_law_bay(25, 41, 34, 42, [("leather", 3), ("leather", 3), ("navy", 4), ("navy", 4), ("burgundy", 3)])

    # --- Base Molding & Bracket Plinth (y=43..44) ---
    c.hline(4, 43, 43, ch[5])
    c.hline(4, 43, 44, ch[2])
    c.hline(9, 21, 44, dw[1])
    c.hline(26, 38, 44, dw[1])

    return c.img


# ==============================================================================
# 10. mo2k-c11-gavel-scales-ped (2x2 = 32x32, Class A)
# ==============================================================================
def build_gavel_scales_ped() -> Image.Image:
    c = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    st = R["straw"]
    mp = R["maple"]
    ap = R["asphalt"]

    # Ground contact shadow
    c.rect(5, 29, 28, 30, ap[0])
    c.vline(28, 13, 29, ap[0])

    # --- Class A Walnut Judicial Side Pedestal (x=4..27, y=10..29, strictly vertical!) ---
    c.rect(4, 10, 27, 29, dw[0])

    # 6px Deep 3/4 Rectangular Walnut Pedestal Top (y=11..16)
    c.wood_grain_top(5, 11, 26, 16, wd, idx_base=4, idx_hi=5, idx_lo=3)
    # Burgundy velvet display runner mat inlaid on pedestal top (x=6..25, y=12..15)
    c.rect(6, 12, 25, 15, mp[2])
    c.hline(6, 24, 12, mp[3])
    c.set(6, 12, yl[3])
    c.set(25, 12, yl[2])

    # 1px Bright Front Cornice Lip (y=17) & 2px Deep Eave Shadow (y=18..19)
    c.hline(5, 26, 17, cd[5])
    c.hline(5, 26, 18, dw[1])
    c.hline(5, 26, 19, dw[2])

    # Vertical Walnut Pedestal Front Face (y=20..27)
    c.rect(5, 20, 26, 27, dw[3])
    c.vline(5, 20, 27, wd[4])
    c.vline(6, 20, 27, wd[3])
    c.vline(25, 20, 27, dw[2])
    c.vline(26, 20, 27, dw[1])
    c.beveled_panel(8, 21, 23, 26, dw[1], dw[2], wd[3], dw[3])
    c.rect(15, 23, 16, 24, yl[4])
    c.set(15, 23, yl[5])

    # Stepped Walnut Plinth Base (y=28)
    c.hline(5, 26, 28, wd[4])
    c.hline(6, 25, 28, dw[2])

    # --- Props Displayed on Top: Gleaming Brass Scales of Justice + Wooden Gavel Block ---
    # 1) Gleaming Brass Scales of Justice Statue (left-center: x=6..17, y=2..14)
    c.hline(9, 14, 14, mp[0])
    c.hline(9, 13, 14, yl[3])
    c.hline(9, 12, 13, yl[5])
    c.set(13, 13, yl[2])
    c.vline(11, 3, 12, yl[5])
    c.vline(12, 4, 12, yl[2])
    c.set(11, 2, yl[5])
    c.hline(6, 16, 5, yl[4])
    c.hline(7, 15, 4, yl[5])
    c.set(11, 4, yl[5])
    # Left scale pan & chains
    c.line(6, 6, 5, 9, st[4])
    c.line(7, 6, 8, 9, st[3])
    c.hline(5, 8, 10, yl[5])
    c.hline(6, 7, 11, yl[3])
    # Right scale pan & chains
    c.line(15, 6, 14, 9, st[4])
    c.line(16, 6, 17, 9, st[3])
    c.hline(14, 17, 10, yl[5])
    c.hline(15, 16, 11, yl[3])

    # 2) Prominent Wooden Gavel & Sounding Block (right: x=18..26, y=9..15)
    c.rect(18, 14, 24, 15, mp[0])           # crisp shadow on velvet
    # Round walnut sounding block (x=18..23, y=13..14)
    c.hline(18, 23, 14, dw[2])
    c.hline(18, 23, 13, wd[5])
    c.hline(19, 21, 13, cd[5])
    # Sculpted oak gavel mallet head + brass collar band + handle
    c.rect(19, 9, 23, 12, dw[0])
    c.rect(20, 10, 22, 11, cd[5])
    c.set(20, 10, cd[6])
    c.vline(21, 10, 11, yl[5])              # gleaming brass gavel collar
    c.line(23, 11, 26, 14, cd[5])
    c.set(26, 14, cd[4])

    return c.img


SPRITES = [
    ("mo2k-c11-judge-bench-lg", "4x3 Class A", "Judge Bench", build_judge_bench_lg),
    ("mo2k-c11-witness-stand", "2x2 Class A", "Witness Stand", build_witness_stand),
    ("mo2k-c11-counsel-table-law", "3x2 Class A", "Counsel Table", build_counsel_table_law),
    ("mo2k-c11-court-pew-gallery", "4x2 Class A", "Court Pew", build_court_pew_gallery),
    ("mo2k-c11-jury-box-2tier", "4x3 Class A", "Jury Box 2-Tier", build_jury_box_2tier),
    ("mo2k-c11-court-bar-rail", "4x2 Class C", "Court Bar Rail", build_court_bar_rail),
    ("mo2k-c11-court-seal-emblem", "2x2 Class B", "Court Seal Emblem", build_court_seal_emblem),
    ("mo2k-c11-stenographer-desk", "2x2 Class B", "Stenographer Desk", build_stenographer_desk),
    ("mo2k-c11-law-bookshelf-set", "3x3 Class A", "Law Bookshelf", build_law_bookshelf_set),
    ("mo2k-c11-gavel-scales-ped", "2x2 Class A", "Gavel & Scales Ped", build_gavel_scales_ped),
]


def build_preview_4x(rendered: list[tuple[str, str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 290
    cell_h = 250
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = 56 + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (36, 34, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 18),
        "Modern Objects 2000 - c11_b04 (Courtroom & Judicial 10pcs) | 4x Nearest QA | fable-city.json",
        fill=(242, 232, 196, 255),
        font=font,
    )

    for idx, (sid, meta, label, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = 52 + row * cell_h

        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(52, 48, 66, 255),
            outline=(92, 86, 112, 255),
            width=1,
        )

        up_w, up_h = img.width * scale, img.height * scale
        sx0 = cx0 + (cell_w - up_w) // 2
        sy0 = cy0 + 20 + (175 - up_h) // 2

        for ty in range(0, up_h, 8):
            for tx in range(0, up_w, 8):
                chk = (66, 62, 82, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (58, 54, 72, 255)
                draw.rectangle([sx0 + tx, sy0 + ty, sx0 + min(tx + 7, up_w - 1), sy0 + min(ty + 7, up_h - 1)], fill=chk)

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (sx0, sy0))

        draw.text((cx0 + 12, cy0 + cell_h - 42), f"{idx + 1}. {sid}", fill=(252, 250, 244, 255), font=font)
        draw.text(
            (cx0 + 12, cy0 + cell_h - 26),
            f"{label}  [{meta} | {img.width}x{img.height}px]",
            fill=(212, 172, 56, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for sid, meta, label, fn in SPRITES:
        img = fn()
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, meta, label, img))
        print(f"Wrote {out_path.name} ({img.width}x{img.height})")

    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
