#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG03 batch hg03_b10.

World: hunter_gate / Category: hg03_dungeon_rift_dimensions / Batch: hg03_b10
Title: 보스방 입구·보상 상자·귀환석 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "hunter-gate.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            inset = max(0, cut - min(y - y0, y1 - y))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 120) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[j])), int(round(xs[j + 1])), y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w03-bos-ret — 48x64 (3x4, Class A)
# 푸른 던전 귀환 포털석 (Floating glowing cyan return-stone monolith over rune plinth)
# ---------------------------------------------------------------------------
def make_bos_ret() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kur = R["kuro"]
    stn = R["stone"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    wht = R["white"]
    org = R["orange"]

    # Ground contact shadow
    c.shadow_under(6, 43, 57, 61, kur[0])

    # Stepped octagonal dark-stone rune plinth (x=5..42, y=44..59)
    c.chamfer_rect(5, 49, 42, 59, 4, kur[0])
    c.chamfer_rect(6, 48, 41, 58, 4, kur[2])
    # Plinth front elevation panels & gold corner accents
    c.rect(10, 53, 37, 58, kur[1])
    c.rect(11, 54, 22, 57, stn[2])
    c.rect(25, 54, 36, 57, kur[2])
    c.hline(14, 20, 55, tel[4])
    c.hline(27, 33, 55, tel[3])
    for gx in (9, 38):
        c.vline(gx, 52, 57, org[4])

    # 3/4 Plinth Top Rune Deck (x=8..39, y=44..52)
    c.chamfer_rect(8, 44, 39, 52, 4, stn[3])
    c.chamfer_rect(10, 45, 37, 51, 3, kur[1])
    # Glowing cyan energy pool reflected on top of plinth directly beneath floating stone!
    c.ellipse(24, 48, 10, 3, blu[3])
    c.ellipse(24, 48, 7, 2, tel[4])
    c.ellipse(24, 48, 4, 1, gls[6])

    # Clear 5px levitation air gap (y=39..43) with vertical light motes rising from plinth!
    for mx, my, mc in [(19, 42, tel[4]), (24, 41, wht[6]), (28, 42, gls[5]), (22, 43, tel[5])]:
        c.px(mx, my, mc)

    # Hovering Faceted Cyan Return-Stone Monolith (x=14..33, y=5..39)
    # Left sunlit facet
    c.poly([(24, 4), (15, 13), (15, 30), (24, 39), (21, 30), (21, 13)], tel[4])
    # Center brilliant core facet
    c.poly([(24, 4), (21, 13), (21, 30), (24, 39), (27, 30), (27, 13)], gls[6])
    # Right sapphire-shaded facet
    c.poly([(24, 4), (27, 13), (27, 30), (24, 39), (33, 30), (33, 13)], blu[3])

    # Crisp dark-sapphire outer crystal contour & bright facet ridges
    outline_pts = [(24, 4), (15, 13), (15, 30), (24, 39), (33, 30), (33, 13)]
    for i in range(len(outline_pts)):
        x0, y0 = outline_pts[i]
        x1, y1 = outline_pts[(i + 1) % len(outline_pts)]
        c.line(x0, y0, x1, y1, blu[1] if x0 >= 24 and x1 >= 24 else blu[2])

    c.line(24, 5, 21, 13, wht[6])
    c.line(21, 13, 21, 30, wht[6])
    c.line(15, 13, 21, 13, wht[6])
    c.line(27, 13, 32, 13, gls[5])

    # Radiant white return-portal diamond sigil inside the monolith heart (y=17..27)
    c.frame(22, 18, 26, 26, blu[4])
    c.vline(24, 16, 28, wht[6])
    c.hline(21, 27, 22, wht[6])
    c.rect(23, 20, 25, 24, wht[6])

    # 4 Orbiting mini crystal rune shards flanking the hovering monolith
    shards = [(8, 19), (39, 17), (9, 32), (38, 30)]
    for sx, sy in shards:
        c.poly([(sx, sy - 3), (sx - 2, sy), (sx, sy + 3), (sx + 2, sy)], tel[4])
        c.px(sx, sy - 1, wht[6])
        c.px(sx + 1, sy + 1, blu[2])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w03-bos-chs — 48x32 (3x2, Class B)
# S급 보스 황금 보상 상자 (Ornate dark-steel and gold boss treasure chest radiating cyan light)
# ---------------------------------------------------------------------------
def make_bos_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(5, 44, 27, 30, kur[0])

    # Main chest lower iron-obsidian box (x=5..42, y=15..28)
    c.rect(5, 15, 42, 28, kur[0])
    c.rect(6, 16, 41, 27, kur[2])
    # Dark brushed-steel recessed front panels
    c.rect(9, 18, 19, 25, stl[1])
    c.rect(28, 18, 38, 25, kur[1])
    c.hline(10, 18, 19, stl[3])
    c.hline(29, 37, 19, stl[2])

    # Vaulted 3/4 Top Lid Plane (x=5..42, y=4..14 — generous 11px visible 3/4 top!)
    c.chamfer_rect(5, 4, 42, 14, 2, kur[0])
    c.rect(6, 5, 41, 8, stl[3])   # sunlit upper vault slope
    c.hline(7, 40, 5, stl[4])
    c.rect(6, 9, 41, 13, kur[3])  # mid-front lid slope
    c.hline(6, 41, 13, kur[2])

    # Ornate Gold Corner Straps, Twin Lid Ribs, and Base Trim!
    for gx0, gx1 in ((6, 8), (19, 21), (26, 28), (39, 41)):
        # Top lid curved gold strap
        c.rect(gx0, 5, gx1, 13, org[4] if gx0 < 25 else org[3])
        c.vline(gx0, 5, 12, org[5] if gx0 < 25 else org[4])
        # Lower chest vertical gold strap + clawed foot
        c.rect(gx0, 16, gx1, 28, org[3] if gx0 < 25 else org[2])
        c.vline(gx0, 16, 27, cha[6] if gx0 < 25 else org[4])

    # Horizontal gold crown & plinth bands
    c.hline(6, 41, 4, cha[5])
    c.hline(6, 41, 26, org[3])
    c.hline(5, 42, 27, org[1])

    # Radiant Cyan Treasure Glow Erupting Along the Lid Seam (y=14..15)!
    c.hline(7, 40, 14, tel[5])
    c.hline(8, 39, 15, gls[6])
    for wx in range(10, 38, 3):
        c.px(wx, 14, wht[6])

    # Central Winged S-Rank Golden Crest Lockplate + Sapphire Mana Core (x=19..28, y=11..22)
    c.poly([(23, 11), (17, 15), (20, 22), (27, 22), (30, 15)], org[1])
    c.poly([(23, 12), (18, 15), (21, 21), (26, 21), (29, 15)], org[4])
    c.hline(19, 28, 14, org[5])
    # Embedded glowing cyan-sapphire mana jewel in center clasp
    c.rect(22, 15, 25, 18, blu[3])
    c.rect(23, 15, 24, 17, gls[6])
    c.px(23, 15, wht[6])

    # Sparkle motes escaping chest seam
    for sx, sy in [(4, 13), (43, 14), (14, 12), (34, 12)]:
        c.px(sx, sy, tel[5])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w03-bos-gat — 64x64 (4x4, Class A)
# 거대 룬 봉인 보스방 대문 (Monumental carved dark-stone boss chamber gate with blue runes)
# ---------------------------------------------------------------------------
def make_bos_gat() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kur = R["kuro"]
    stn = R["stone"]
    stl = R["steel"]
    org = R["orange"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(3, 61, 58, 62, kur[0])

    # 3/4 Monumental Upper Stone Cornice Roof Plane (x=2..61, y=3..12 — 10px visible top!)
    c.chamfer_rect(2, 3, 61, 12, 2, kur[0])
    c.rect(4, 4, 59, 9, stn[3])
    c.hline(4, 58, 4, stn[5])
    c.hline(4, 59, 10, stn[4])  # front cornice lip highlight
    c.hline(3, 60, 11, kur[2])
    c.hline(3, 60, 12, kur[0])

    # Carved lintel frieze with gold boss crest & cyan rune strip (x=4..59, y=13..20)
    c.rect(4, 13, 59, 20, kur[1])
    c.frame(4, 13, 59, 20, kur[0])
    c.hline(6, 57, 14, stn[2])
    # Glowing cyan rune glyphs etched across lintel frieze
    for rx in (10, 15, 20, 42, 47, 52):
        c.rect(rx, 16, rx + 2, 18, blu[3])
        c.px(rx + 1, 16, gls[6])
        c.px(rx, 17, tel[4])
    # Central golden keystone boss emblem on lintel (x=28..35, y=11..21)
    c.poly([(31, 10), (27, 15), (29, 21), (34, 21), (36, 15)], org[2])
    c.poly([(31, 11), (28, 15), (30, 20), (33, 20), (35, 15)], org[4])
    c.rect(31, 14, 32, 17, gls[6])
    c.px(31, 14, wht[6])

    # Twin Heavy Flanking Carved Stone Pilaster Columns (left x=3..14, right x=49..60, y=21..59)
    for px0, px1, is_left in ((3, 14, True), (49, 60, False)):
        c.rect(px0, 21, px1, 59, kur[0])
        c.rect(px0 + 1, 21, px1 - 1, 58, stn[2] if is_left else stn[1])
        c.vline(px0 + 1, 21, 58, stn[4] if is_left else stn[3])
        c.vline(px1 - 1, 21, 58, kur[1])
        # Gold bands at capital and base
        for gy in (22, 48):
            c.hline(px0 + 1, px1 - 1, gy, org[4] if is_left else org[3])
            c.hline(px0 + 1, px1 - 1, gy + 1, org[2])
        # Vertical glowing cyan rune channel carved down center of each pilaster
        mid_x = (px0 + px1) // 2
        c.vline(mid_x, 26, 45, blu[3])
        for ry in range(28, 45, 4):
            c.px(mid_x, ry, gls[6])
            c.px(mid_x + 1, ry + 1, tel[4])
        # Stepped column plinth base (y=53..59)
        c.rect(px0 - 1, 54, px1 + 1, 59, kur[0])
        c.rect(px0, 54, px1, 55, stn[4] if is_left else stn[3])
        c.rect(px0, 56, px1, 58, stn[2] if is_left else kur[2])

    # Recessed Double Obsidian-Steel Boss Doors (x=15..48, y=21..58)
    c.rect(15, 21, 48, 58, kur[0])
    # Deep stone arch jamb shadow inset
    c.rect(16, 22, 47, 57, kur[1])
    c.rect(18, 24, 30, 57, stl[1])  # left door leaf
    c.rect(33, 24, 45, 57, kur[2])  # right door leaf

    # Blazing cyan energy seam down the central door crack (x=31..32, y=23..57)!
    c.vline(31, 23, 57, gls[6])
    c.vline(32, 23, 57, tel[4])
    for sy in range(26, 56, 5):
        c.px(31, sy, wht[6])

    # Giant Interlocking Glowing Blue-Cyan Rune Seal Circle spanning both door leaves!
    c.ellipse_ring(31.5, 40.0, 11.0, 11.0, blu[3], steps=80)
    c.ellipse_ring(31.5, 40.0, 8.0, 8.0, tel[4], steps=64)
    c.ellipse_ring(31.5, 40.0, 4.0, 4.0, gls[6], steps=36)
    # Crossed rune lock bars & bright core seal
    c.hline(20, 43, 40, tel[5])
    c.line(24, 33, 39, 47, blu[4])
    c.line(24, 47, 39, 33, blu[4])
    c.rect(30, 39, 33, 41, wht[6])

    # Stepped stone threshold step in front of doors (x=15..48, y=57..60)
    c.rect(15, 57, 48, 60, kur[0])
    c.hline(16, 47, 58, stn[3])
    c.hline(16, 47, 59, stn[1])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w03-bos-key — 32x48 (2x3, Class A)
# 보스 열쇠 부유 제단 (Carved marble pedestal holding a hovering glowing crystal boss key)
# ---------------------------------------------------------------------------
def make_bos_key() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    org = R["orange"]
    cha = R["cha"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(5, 27, 43, 46, kur[0])

    # Stepped carved marble pedestal base (x=5..26, y=38..44)
    c.rect(5, 39, 26, 44, stn[1])
    c.rect(6, 38, 25, 40, cwh[4])  # 3/4 top step
    c.hline(6, 24, 38, cwh[5])
    c.rect(6, 41, 25, 43, stn[4])
    c.vline(25, 40, 43, stn[2])

    # Fluted marble column shaft (x=9..22, y=26..38)
    c.rect(9, 26, 22, 38, stn[1])
    for fx in range(10, 22):
        if fx in (10, 11):
            col = cwh[5]
        elif fx in (13, 16, 19):
            col = stn[3]  # flute groove
        elif fx < 18:
            col = cwh[4]
        else:
            col = stn[4]
        c.vline(fx, 27, 37, col)
    # Gold collar ring under altar basin
    c.hline(8, 23, 26, org[4])
    c.hline(9, 22, 27, org[2])

    # 3/4 Carved Marble Altar Basin Top (x=6..25, y=20..25)
    c.chamfer_rect(6, 20, 25, 25, 2, stn[2])
    c.chamfer_rect(7, 20, 24, 24, 2, cwh[5])
    # Glowing cyan mana well in top basin
    c.ellipse(15.5, 22, 6, 1.8, blu[3])
    c.ellipse(15.5, 22, 4, 1.0, tel[5])

    # Hovering Ornate Glowing Crystal & Gold Boss Key (y=2..17, angled/upright)!
    # Ornate winged golden key bow at top (cx=16, cy=6)
    c.ellipse(16, 6, 5, 4, org[3])
    c.ellipse(16, 6, 4, 3, cha[6])
    c.px(10, 6, org[4])
    c.px(22, 6, org[3])
    # Glowing diamond cyan crystal set inside key bow
    c.rect(15, 5, 17, 7, gls[6])
    c.px(16, 5, wht[6])

    # Faceted cyan crystal key shaft pointing down toward altar (x=15..17, y=10..17)
    c.vline(15, 10, 17, wht[6])
    c.vline(16, 10, 17, gls[6])
    c.vline(17, 10, 17, tel[4])
    # Ornate key bit teeth jutting right at bottom of shaft (x=18..21, y=13..17)
    c.hline(18, 21, 13, gls[6])
    c.hline(18, 20, 14, tel[4])
    c.hline(18, 21, 16, wht[6])
    c.px(21, 15, org[4])

    # Floating cyan sparkle motes between key and basin
    for sx, sy in [(11, 14), (22, 11), (13, 18), (19, 18)]:
        c.px(sx, sy, tel[5])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w03-bos-pil — 32x64 (2x4, Class A)
# 보스방 수호 쌍화염 기둥 (Tall carved guardian pillar topped with blazing blue-gold mana flame)
# ---------------------------------------------------------------------------
def make_bos_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    stn = R["stone"]
    org = R["orange"]
    cha = R["cha"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(5, 28, 58, 62, kur[0])

    # Stepped guardian plinth (x=5..26, y=50..59)
    c.rect(5, 53, 26, 59, kur[0])
    c.rect(6, 51, 25, 53, stn[4])
    c.hline(6, 24, 51, stn[5])
    c.rect(6, 54, 25, 58, kur[2])
    c.rect(7, 55, 15, 57, stn[2])
    c.hline(8, 23, 50, org[3])

    # Tall carved dark-stone pillar shaft (x=8..23, y=24..50)
    c.rect(8, 24, 23, 50, kur[0])
    for x in range(9, 23):
        if x in (9, 10):
            col = stn[4]
        elif x in (11, 12, 13):
            col = stn[3]
        elif x in (18, 19, 20):
            col = stn[1]
        elif x >= 21:
            col = kur[2]
        else:
            col = stn[2]
        c.vline(x, 25, 49, col)

    # Twin gold bands & glowing cyan vertical rune channel along shaft
    for gy in (26, 38):
        c.hline(8, 23, gy, org[4])
        c.hline(8, 23, gy + 1, org[2])
        c.px(9, gy, cha[7])
    c.vline(15, 29, 47, blu[3])
    c.vline(16, 29, 47, tel[4])
    for ry in (31, 35, 42, 46):
        c.px(15, ry, gls[6])
        c.px(16, ry, wht[6])

    # Twin-horned 3/4 Bronze-Gold Brazier Capital Bowl (x=4..27, y=16..24)
    c.poly([(4, 17), (27, 17), (24, 24), (7, 24)], org[1])
    c.poly([(5, 18), (26, 18), (23, 23), (8, 23)], org[3])
    c.hline(6, 25, 18, org[5])
    # Twin golden horn prongs flanking the fire bowl
    c.poly([(4, 17), (2, 12), (6, 15)], org[4])
    c.poly([(27, 17), (29, 12), (25, 15)], org[3])
    # Glowing ember bed visible in 3/4 bowl mouth
    c.ellipse(15.5, 17, 9, 2.2, blu[3])
    c.ellipse(15.5, 17, 7, 1.4, gls[6])

    # Blazing Twin Blue-Gold Mana Flames (left cyan-blue spire + right golden-cyan spire, y=2..17)!
    # Left taller azure-cyan flame tongue (cx=12, peak y=2)
    c.poly([(7, 17), (9, 8), (13, 2), (16, 10), (16, 17)], blu[3])
    c.poly([(8, 17), (10, 9), (13, 4), (15, 11), (15, 17)], tel[4])
    c.poly([(10, 17), (11, 11), (13, 7), (14, 17)], gls[6])
    c.vline(12, 10, 16, wht[6])

    # Right intertwined golden-mana flame tongue (cx=19, peak y=4)
    c.poly([(15, 17), (17, 9), (20, 4), (24, 11), (24, 17)], org[3])
    c.poly([(16, 17), (18, 10), (20, 6), (22, 12), (22, 17)], org[5])
    c.poly([(18, 17), (19, 11), (20, 9), (21, 17)], cha[7])
    c.vline(19, 12, 16, wht[6])

    # Rising flame sparks
    for sx, sy, sc in [(9, 4, tel[5]), (16, 3, org[5]), (23, 6, cha[7]), (6, 10, blu[4])]:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 6. hg-w03-bos-wel — 48x48 (3x3, Class A)
# 마력 회복 신비 샘물 (Ornate stone dungeon fountain brimming with radiant cyan water)
# ---------------------------------------------------------------------------
def make_bos_wel() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    org = R["orange"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(5, 44, 41, 45, kur[0])

    # 3/4 Octagonal Carved Stone Fountain Outer Basin (x=4..43, y=20..43)
    # Front elevation wall (y=28..43)
    c.chamfer_rect(4, 21, 43, 43, 6, stn[0])
    c.chamfer_rect(5, 22, 42, 42, 5, stn[2])
    # Sculpted stone panels & gold corner pilasters around front wall
    c.rect(12, 34, 22, 40, stn[3])
    c.rect(25, 34, 35, 40, stn[1])
    c.frame(12, 34, 22, 40, stn[0])
    c.frame(25, 34, 35, 40, stn[0])
    for gx in (10, 23, 37):
        c.vline(gx, 32, 41, org[4] if gx < 30 else org[3])

    # Broad 3/4 Sunlit Marble Basin Coping Rim (center=(23.5, 27), rx=19, ry=8)
    c.ellipse(23.5, 27, 19, 8.5, stn[4])
    c.ellipse(23.5, 26.5, 18.5, 8.0, cwh[4])
    # Inner dark north wall drop
    c.ellipse(23.5, 27, 15.5, 6.0, blu[1])

    # Brimming Radiant Cyan Mana Pool Surface (rx=15, ry=5.5)
    for y in range(21, 34):
        for x in range(8, 40):
            dx = (x - 23.5) / 15.0
            dy = (y - 27.5) / 5.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                r = math.sqrt(d2)
                if r > 0.82:
                    col = blu[3]
                elif 0.52 <= r <= 0.62 or 0.25 <= r <= 0.34:
                    # Concentric luminous ripple rings!
                    col = gls[6] if (x + y) % 2 == 0 else tel[5]
                else:
                    col = tel[4] if y < 28 else blu[4]
                c.px(x, y, col)

    # Central Carved Chalice Spire rising out of the fountain pool (x=19..28, y=7..27)
    # Lower pedestal stem in water
    c.rect(21, 18, 26, 26, stn[3])
    c.vline(21, 18, 26, cwh[5])
    c.vline(26, 18, 26, stn[1])
    c.hline(20, 27, 26, wht[6])  # foam ring at stem base

    # Upper bowl tier (x=16..31, y=13..18)
    c.ellipse(23.5, 15, 8, 3, stn[2])
    c.ellipse(23.5, 14.5, 7.5, 2.5, cwh[5])
    c.ellipse(23.5, 14.5, 5.5, 1.5, gls[6])
    c.hline(19, 28, 17, org[4])

    # Apex glowing mana finial & twin cascading cyan water jets!
    c.poly([(23, 4), (20, 10), (23, 14), (27, 10)], gls[6])
    c.vline(23, 5, 12, wht[6])
    # Twin sparkling waterfalls pouring from upper bowl into lower basin
    for wx in (17, 18, 29, 30):
        for wy in range(16, 27):
            c.px(wx, wy, wht[6] if (wx + wy) % 2 == 0 else gls[6])
        c.px(wx, 27, wht[6])

    # Floating healing mana sparkles above fountain
    for sx, sy in [(12, 15), (35, 14), (14, 23), (33, 22), (19, 6), (28, 7)]:
        c.px(sx, sy, wht[6] if sy < 15 else tel[5])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w03-bos-swd — 32x48 (2x3, Class A)
# 바위에 꽂힌 전설 유물검 (Glowing ornate greatsword embedded deep in rune-carved boulder)
# ---------------------------------------------------------------------------
def make_bos_swd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    org = R["orange"]
    cha = R["cha"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(4, 28, 42, 46, kur[0])

    # Faceted 3/4 Rune-Carved Pedestal Boulder (x=4..27, y=27..44)
    rock_pts = [(9, 28), (22, 28), (27, 33), (26, 42), (19, 44), (7, 43), (4, 36)]
    c.poly(rock_pts, kur[1])
    # Top 3/4 boulder table (y=28..34)
    c.poly([(9, 29), (22, 29), (25, 33), (18, 35), (7, 34)], stn[3])
    # Left lit stone facet & right shaded facet
    c.poly([(5, 35), (17, 35), (17, 43), (7, 42)], stn[2])
    c.poly([(17, 35), (26, 33), (25, 41), (18, 43)], kur[2])

    # Glowing cyan rune cracks radiating out from sword impact slot!
    c.hline(12, 19, 32, gls[6])
    c.line(14, 33, 10, 40, tel[4])
    c.line(17, 33, 22, 39, blu[4])
    c.px(13, 35, wht[6])
    c.px(18, 35, gls[6])

    # Plunged Relic Greatsword Blade embedded upright into boulder (x=13..18, y=14..32)
    c.rect(13, 14, 18, 32, kur[0])
    c.vline(13, 14, 31, stl[6])   # razor sunlit left edge
    c.vline(14, 14, 31, stl[4])
    c.vline(15, 14, 31, wht[6])   # blazing cyan-white rune fuller!
    c.vline(16, 14, 31, gls[6])
    c.vline(17, 14, 31, stl[3])
    c.vline(18, 14, 31, kur[1])

    # Swept Winged Golden S-Rank Crossguard (x=8..23, y=11..15)
    c.poly([(8, 10), (15, 13), (23, 10), (22, 14), (16, 15), (9, 14)], org[2])
    c.line(8, 11, 14, 13, cha[7])
    c.line(23, 11, 17, 13, org[4])
    # Central sapphire hilt gem in crossguard
    c.rect(15, 12, 16, 14, gls[6])
    c.px(15, 12, wht[6])

    # Leather-wrapped grip & golden sapphire pommel (x=14..17, y=2..11)
    c.rect(15, 5, 16, 11, kur[2])
    for gy in (6, 8, 10):
        c.px(15, gy, cha[5])
    # Ornate pommel crown
    c.rect(14, 2, 17, 5, org[4])
    c.px(14, 2, cha[7])
    c.px(15, 3, gls[6])
    c.px(16, 3, wht[6])

    # Ethereal mana motes around blade
    for sx, sy in [(10, 20), (21, 18), (9, 26), (22, 25)]:
        c.px(sx, sy, tel[5])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w03-bos-brk — 48x48 (3x3, Class A)
# 부서진 보스 아레나 기둥 (Shattered colossal marble arena pillar surrounded by rubble)
# ---------------------------------------------------------------------------
def make_bos_brk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    org = R["orange"]
    tel = R["teal"]
    gls = R["glass"]

    # Ground contact shadow under plinth & fallen drum chunks
    c.shadow_under(5, 44, 39, 45, kur[0])

    # Heavy Square Marble Plinth Base (x=6..31, y=31..43)
    c.rect(6, 34, 31, 43, stn[0])
    c.rect(7, 32, 30, 35, cwh[4])  # 3/4 plinth top table
    c.hline(7, 29, 32, cwh[5])
    c.rect(7, 36, 30, 42, stn[3])
    c.rect(19, 36, 30, 42, stn[2])
    # Cracked gold base trim
    c.hline(7, 22, 36, org[4])
    c.hline(25, 30, 36, org[2])
    c.line(18, 36, 16, 42, stn[0])

    # Shattered Fluted Marble Column Stump (x=9..28, y=10..33)
    # Jagged diagonal shear line running from high top-left (y=10) down to broken right (y=21)
    shear_y = [13, 11, 10, 11, 13, 12, 14, 16, 15, 17, 19, 18, 20, 21, 22, 20, 21, 22, 23, 24]
    for idx, x in enumerate(range(9, 29)):
        yt = shear_y[idx]
        for y in range(yt, 34):
            if x in (9, 28) or y == 33:
                col = stn[1] if x == 9 else stn[0]
            elif y <= yt + 3:
                # Exposed rough 3/4 fractured interior cross-section plane!
                col = cwh[5] if (x + y) % 3 != 0 else stn[4]
            else:
                # Vertical fluted marble drum exterior
                if x <= 13:
                    col = cwh[4] if x != 11 else stn[3]
                elif x <= 21:
                    col = stn[5] if x not in (15, 19) else stn[2]
                else:
                    col = stn[2] if x != 24 else stn[1]
            c.px(x, y, col)

    # Exposed glowing blue-cyan mana core vein inside the shattered column center!
    c.line(17, 16, 18, 25, tel[4])
    c.px(17, 17, gls[6])
    c.px(18, 19, gls[5])

    # Fallen shattered drum fragment & marble rubble chunks on the right/front (x=29..44, y=27..44)
    # Large fallen drum chunk on right (x=31..43, y=29..41)
    c.poly([(33, 29), (41, 28), (44, 34), (42, 41), (32, 41), (30, 35)], stn[0])
    c.poly([(33, 30), (40, 29), (42, 33), (35, 35), (31, 34)], cwh[4])  # sunlit broken facet
    c.poly([(31, 35), (36, 35), (36, 40), (32, 40)], stn[3])
    c.poly([(36, 35), (43, 34), (41, 40), (36, 40)], stn[1])
    c.line(34, 37, 40, 36, org[3])  # broken gold band piece

    # Smaller rubble shards scattered in front-left & front-right
    for rx, ry, rw, rh in [(4, 40, 4, 3), (25, 42, 5, 3), (37, 42, 4, 2)]:
        c.rect(rx, ry, rx + rw, ry + rh, stn[1])
        c.rect(rx + 1, ry, rx + rw - 1, ry + 1, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w03-bos-drp — 32x32 (2x2, Class C)
# 전리품 발광 보급 큐브 (Compact metallic boss-drop loot cube pulsing with violet-blue seams)
# ---------------------------------------------------------------------------
def make_bos_drp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    pnk = R["pink"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(6, 27, 26, 29, kur[0])

    # Main 3/4 Metallic Loot Cube Body (x=5..26, y=5..27)
    # 3/4 Top Lid Plane (y=5..13 — 9px visible top!)
    c.chamfer_rect(5, 5, 26, 13, 2, kur[0])
    c.chamfer_rect(6, 6, 25, 12, 2, ibu[4])
    c.hline(7, 23, 6, stl[5])

    # Front Armor Elevation Face (y=13..27)
    c.chamfer_rect(5, 13, 26, 27, 2, kur[0])
    c.rect(6, 14, 25, 26, kur[2])
    c.rect(7, 15, 14, 24, ibu[2])  # left front armor plate
    c.rect(17, 15, 24, 24, kur[1]) # right front armor plate

    # Heavy reinforced titanium corner bumper pods (4 corners of top + bottom)
    for cx0, cy0, hi in [(5, 5, stl[5]), (23, 5, ibu[4]), (5, 11, stl[6]), (23, 11, ibu[4]), (5, 24, ibu[3]), (23, 24, kur[3])]:
        c.rect(cx0, cy0, cx0 + 2, cy0 + 2, kur[0])
        c.px(cx0 + 1, cy0 + 1, hi)

    # Pulsing Violet-Blue & Cyan Energy Seams across Top & Front!
    # Top X/Cross seam + central core node
    c.hline(8, 23, 9, nav[4])
    c.vline(15, 6, 12, blu[4])
    c.vline(16, 6, 12, pnk[3])
    c.rect(15, 8, 16, 10, gls[6])
    c.px(15, 9, wht[6])

    # Horizontal waist seam + front vertical energy channel
    c.hline(6, 25, 13, blu[4])
    c.hline(8, 23, 14, pnk[3])
    c.vline(15, 14, 25, gls[6])
    c.vline(16, 14, 25, nav[4])

    # Central front diamond boss-drop emblem
    c.poly([(15, 17), (12, 20), (15, 23), (19, 20)], pnk[3])
    c.rect(15, 19, 16, 21, wht[6])
    c.px(14, 20, gls[6])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w03-bos-cir — 64x48 (4x3, Class D, decal=True)
# 보스방 대형 결계 마법진 (Flat intricate glowing cyan-and-gold boss arena magic circle decal)
# ---------------------------------------------------------------------------
def make_bos_cir() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]
    nav = R["navy"]
    org = R["orange"]
    cha = R["cha"]
    wht = R["white"]

    cx, cy = 31.5, 23.5
    # Foreshortened 3/4 arena perspective (rx=29, ry=20) — strictly flat walkable decal!
    # Dark arcane engraved stone base ring channels so glowing lines read cleanly on any floor
    for rx_r, ry_r, col, st in [
        (29.0, 20.0, nav[1], 180),
        (28.0, 19.3, org[3], 180),
        (27.0, 18.6, cha[6], 180),
        (24.0, 16.5, blu[2], 160),
        (23.0, 15.8, tel[4], 160),
        (15.0, 10.4, org[4], 120),
        (8.0, 5.6, gls[6], 72),
    ]:
        c.ellipse_ring(cx, cy, rx_r, ry_r, col, steps=st)

    # 16 Radial Rune Tick Marks in the outer rune ring (between r=24..27)
    for i in range(16):
        ang = 2.0 * math.pi * i / 16.0
        x0 = int(round(cx + 24.5 * math.cos(ang)))
        y0 = int(round(cy + 16.8 * math.sin(ang)))
        x1 = int(round(cx + 26.8 * math.cos(ang)))
        y1 = int(round(cy + 18.4 * math.sin(ang)))
        c.line(x0, y0, x1, y1, gls[5] if i % 2 == 0 else cha[6])

    # Inscribed Interlocking Hexagram (2 triangles foreshortened in 3/4 ellipse)
    for offset_deg, col in ((0.0, tel[4]), (60.0, cha[6])):
        pts: list[tuple[int, int]] = []
        for k in range(3):
            ang = math.radians(offset_deg + k * 120.0 - 90.0)
            px = int(round(cx + 22.5 * math.cos(ang)))
            py = int(round(cy + 15.4 * math.sin(ang)))
            pts.append((px, py))
        for k in range(3):
            x0, y0 = pts[k]
            x1, y1 = pts[(k + 1) % 3]
            c.line(x0, y0, x1, y1, col)

    # 4 Cardinal Boss Seal Nodes (North, South, West, East)
    nodes = [
        (int(round(cx)), int(round(cy - 18.5))),
        (int(round(cx)), int(round(cy + 18.5))),
        (int(round(cx - 26.5)), int(round(cy))),
        (int(round(cx + 26.5)), int(round(cy))),
    ]
    for nx, ny in nodes:
        c.ellipse(nx, ny, 3, 2, blu[2])
        c.rect(nx - 1, ny - 1, nx + 1, ny + 1, org[4])
        c.px(nx, ny, wht[6])

    # Central Radiant S-Rank Boss Crest Star inside inner ring
    c.hline(int(cx - 6), int(cx + 6), int(round(cy)), gls[6])
    c.vline(int(round(cx)), int(cy - 4), int(cy + 4), gls[6])
    c.rect(30, 22, 33, 25, tel[5])
    c.rect(31, 23, 32, 24, wht[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w03-bos-ret", 3, 4, "Class A", make_bos_ret),
    ("hg-w03-bos-chs", 3, 2, "Class B", make_bos_chs),
    ("hg-w03-bos-gat", 4, 4, "Class A", make_bos_gat),
    ("hg-w03-bos-key", 2, 3, "Class A", make_bos_key),
    ("hg-w03-bos-pil", 2, 4, "Class A", make_bos_pil),
    ("hg-w03-bos-wel", 3, 3, "Class A", make_bos_wel),
    ("hg-w03-bos-swd", 2, 3, "Class A", make_bos_swd),
    ("hg-w03-bos-brk", 3, 3, "Class A", make_bos_brk),
    ("hg-w03-bos-drp", 2, 2, "Class C", make_bos_drp),
    ("hg-w03-bos-cir", 4, 3, "Class D (decal)", make_bos_cir),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 310
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG03 Dungeon Rift Dimensions - Batch hg03_b10 Boss Gate, Return Stone & S-Rank Loot (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 36), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 20),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(150, 166, 190, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verify: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}) colors={rep.unique_colors}")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
