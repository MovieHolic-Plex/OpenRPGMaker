#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for micro-batch modern_campus-b01 (10 items).

Every sprite is individually hand-authored with custom 3/4 top-down orthographic geometry,
distinct non-boxy silhouettes, upper-left directional lighting, rich material texture,
and strict hunter-gate.json palette & binary alpha compliance (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_campus-b01_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Minimal pixel buffer (strictly binary alpha, zero generic box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            for x in range(xa, xb + 1):
                self.buf[y][x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.buf[y][x] = c

    def span(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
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
        img = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.buf for c in row]
        img.putdata(flat)
        img.save(path)


def draw_mc_azalea() -> Canvas:
    """mc-azalea (16x16): 철쭉 덤불(분홍 꽃). Multi-mound 3/4 campus shrub bursting with pink blooms."""
    c = Canvas(16, 16)
    fol = P["foliage"]
    grn = P["green"]
    pnk = P["pink"]
    red = P["red"]
    soil = P["soil"]
    kuro = P["kuro"]

    # Contiguous grounded contact shadow + woody root stems underneath
    c.hline(3, 13, 14, kuro[0])
    c.hline(5, 12, 15, kuro[0])
    c.px(13, 13, kuro[0])
    for sx, col in [(6, soil[2]), (7, soil[1]), (9, soil[1]), (10, soil[0])]:
        c.px(sx, 13, col)
    c.px(7, 14, soil[0])

    # Multi-mound organic azalea bush silhouette (asymmetric double-crown + side leaf tufts)
    row_spans = {
        2: (3, 12),
        3: (2, 13),
        4: (1, 13),
        5: (1, 14),
        6: (1, 14),
        7: (2, 14),
        8: (1, 13),
        9: (1, 14),
        10: (1, 14),
        11: (2, 13),
        12: (3, 12),
    }
    for y, (x0, x1) in row_spans.items():
        base = grn[3] if y <= 7 else fol[2]
        c.hline(x0, x1, y, base)
    # Asymmetric twin crown tufts at y=1 (left mound x=4..7, right tuft x=9..10, natural notch at x=8)
    c.hline(4, 7, 1, grn[2])
    c.hline(9, 10, 1, fol[2])

    # Scalloped lower foliage tufts at y=13
    for x in (3, 4, 5, 8, 9, 11, 12):
        c.px(x, 13, fol[1])

    # Natural foliage contour (self-colored dark green ramp, zero pure black)
    for y, (x0, x1) in row_spans.items():
        c.px(x0, y, grn[1] if y <= 7 else fol[0])
        c.px(x1, y, fol[1] if y <= 5 else fol[0])
    c.px(3, 2, grn[1])
    c.px(11, 2, fol[1])
    c.px(12, 2, fol[1])
    for x in (6, 7, 10):
        c.px(x, 12, fol[0])

    # 3/4 Top canopy sunlit leaf clusters (y=2..8)
    for x, y in [(4, 2), (5, 2), (6, 2), (3, 3), (5, 3), (6, 3), (2, 4), (3, 5), (6, 5), (7, 5), (5, 6), (9, 5)]:
        c.px(x, y, grn[4])
    for x, y in [(5, 2), (6, 3), (2, 5), (8, 4)]:
        c.px(x, y, grn[5])
    # Midtone & deep leaf-cluster separation pockets
    for x, y in [(8, 2), (8, 3), (11, 4), (12, 5), (9, 6), (10, 6), (4, 7), (9, 7), (12, 7)]:
        c.px(x, y, fol[4])
    for x, y in [(8, 2), (7, 4), (8, 5), (5, 7), (10, 7), (3, 8), (6, 8), (9, 8), (12, 8)]:
        c.px(x, y, fol[1])

    # Shaded south front skirt (y=9..12)
    for x, y in [(2, 9), (5, 9), (6, 10), (7, 9), (8, 10), (4, 11), (5, 11)]:
        c.px(x, y, grn[2])
    for x, y in [(9, 10), (10, 11), (11, 11), (12, 10), (13, 9), (13, 10), (8, 11), (9, 12)]:
        c.px(x, y, fol[1])
    for x, y in [(11, 12), (12, 11), (7, 11), (4, 12)]:
        c.px(x, y, fol[0])

    # Five vibrant 5-petal pink azalea blossom clusters + buds across top & front
    # Blossom 1: upper-left sunny crown (x=3..5, y=3..5)
    c.px(4, 3, pnk[5])
    c.px(3, 4, pnk[5])
    c.px(4, 4, red[2])
    c.px(5, 4, pnk[4])
    c.px(4, 5, pnk[4])

    # Blossom 2: upper-right crown (x=9..11, y=2..4)
    c.px(10, 2, pnk[5])
    c.px(9, 3, pnk[5])
    c.px(10, 3, red[2])
    c.px(11, 3, pnk[4])
    c.px(10, 4, pnk[3])

    # Blossom 3: central hero bloom on 3/4 ridge (x=6..8, y=6..8)
    c.px(6, 6, pnk[5])
    c.px(7, 6, pnk[5])
    c.px(6, 7, pnk[4])
    c.px(7, 7, red[2])
    c.px(8, 7, pnk[4])
    c.px(7, 8, pnk[3])

    # Blossom 4: lower-left front skirt bloom (x=2..4, y=8..10)
    c.px(3, 8, pnk[5])
    c.px(2, 9, pnk[4])
    c.px(3, 9, red[2])
    c.px(4, 9, pnk[3])
    c.px(3, 10, pnk[2])

    # Blossom 5: lower-right front skirt bloom (x=10..12, y=8..10)
    c.px(11, 8, pnk[4])
    c.px(10, 9, pnk[3])
    c.px(11, 9, red[1])
    c.px(12, 9, pnk[2])
    c.px(11, 10, pnk[2])

    # Pink flower buds
    c.px(7, 2, pnk[4])
    c.px(6, 11, pnk[3])
    c.px(8, 9, pnk[4])

    return c


def draw_mc_in_bed_side_table() -> Canvas:
    """mc-in-bed-side-table (16x16): 침대 곁 탁자 (스탠드·시계·서랍·책 수납칸)."""
    c = Canvas(16, 16)
    cha = P["cha"]
    dw = P["darkwood"]
    org = P["orange"]
    crm = P["cream"]
    nvy = P["navy"]
    stl = P["steel"]
    gls = P["glass"]
    blu = P["blue"]
    red = P["red"]
    wht = P["white"]
    kuro = P["kuro"]

    # Contact shadow & recessed under-table floor shadow
    c.hline(3, 14, 15, kuro[0])
    c.hline(4, 11, 14, kuro[0])
    c.px(14, 14, kuro[0])

    # 3/4 Tabletop plane (y=3..7, x=1..14 — 5px deep overhanging top)
    c.hline(2, 13, 3, dw[2])
    c.span(2, 4, 13, 6, cha[5])
    c.hline(2, 9, 4, cha[6])
    c.hline(2, 7, 5, cha[6])
    c.px(8, 5, cha[4])
    c.px(6, 6, cha[4])
    # Front 1px bright bevel edge of tabletop
    c.hline(2, 10, 7, cha[7])
    c.hline(11, 13, 7, cha[6])
    c.vline(1, 4, 7, dw[2])
    c.vline(14, 4, 7, dw[1])

    # Cabinet carcass below overhang (x=2..13, y=8..13)
    c.vline(2, 8, 14, dw[1])
    c.vline(13, 8, 14, dw[0])
    c.hline(3, 12, 8, cha[2])  # 1px eave shadow
    c.vline(3, 9, 13, cha[4])
    c.vline(12, 9, 13, cha[2])

    # Upper single drawer (x=4..11, y=9..10)
    c.hline(4, 11, 9, cha[5])
    c.hline(4, 11, 10, cha[3])
    c.px(7, 9, org[5])
    c.px(8, 9, org[4])
    c.px(8, 10, cha[1])

    # Divider rail & lower open bedside cubby with tucked books (y=11..13)
    c.hline(4, 11, 11, dw[2])
    c.span(4, 12, 11, 12, dw[0])
    c.hline(4, 7, 12, blu[4])
    c.px(8, 12, wht[5])
    c.px(9, 12, red[3])
    c.px(10, 12, red[2])
    c.hline(3, 12, 13, cha[3])
    c.px(3, 13, cha[4])

    # Tapered front legs at y=14
    c.px(3, 14, cha[4])
    c.px(12, 14, cha[2])

    # Prop 1 on top: Miniature bedside lamp on left (x=2..6, y=0..5)
    c.px(4, 0, org[4])
    c.px(3, 1, crm[6])
    c.px(4, 1, crm[5])
    c.px(5, 1, crm[3])
    c.px(2, 2, crm[6])
    c.px(3, 2, crm[6])
    c.px(4, 2, crm[5])
    c.px(5, 2, crm[4])
    c.px(6, 2, crm[2])
    c.px(3, 3, org[5])
    c.px(4, 3, org[5])
    c.px(5, 3, org[4])
    c.px(4, 4, org[4])
    c.px(3, 5, cha[4])
    c.px(4, 5, org[4])
    c.px(5, 5, org[3])
    c.px(6, 5, cha[7])

    # Prop 2 on top: Compact alarm clock on right (x=9..12, y=2..5, breaking top edge at y=2!)
    c.hline(10, 11, 2, stl[5])  # top snooze button breaking back edge
    c.hline(9, 12, 3, nvy[2])
    c.span(9, 4, 12, 5, nvy[0])
    c.px(10, 4, gls[6])
    c.px(11, 4, gls[5])
    c.px(12, 4, nvy[1])
    c.px(12, 6, cha[4])

    return c


def draw_mc_in_bed_single() -> Canvas:
    """mc-in-bed-single (16x48): 1인용 침대. 북쪽 머리판, 3/4 베개·접힌 시트·파란 누빔 이불·발판."""
    c = Canvas(16, 48)
    cha = P["cha"]
    dw = P["darkwood"]
    wht = P["white"]
    blu = P["blue"]
    nvy = P["navy"]
    kuro = P["kuro"]

    # Grounded floor shadow at base (y=44..46)
    c.hline(2, 15, 46, kuro[0])
    c.hline(4, 11, 44, kuro[0])
    c.hline(4, 11, 45, kuro[0])
    c.vline(15, 43, 45, kuro[0])

    # North Headboard (y=4..15, x=1..14)
    c.px(1, 4, dw[2])
    c.px(2, 4, cha[6])
    c.px(13, 4, cha[5])
    c.px(14, 4, dw[1])
    c.vline(1, 5, 15, dw[1])
    c.vline(2, 5, 15, cha[5])
    c.vline(13, 5, 15, cha[3])
    c.vline(14, 5, 15, dw[0])
    c.px(2, 5, cha[7])
    c.px(13, 5, cha[6])

    # Arched headboard crest & 3/4 top bevel (x=3..12, y=5..13)
    c.hline(4, 11, 5, dw[1])
    c.px(3, 6, dw[1])
    c.hline(4, 11, 6, cha[6])
    c.px(12, 6, dw[1])
    c.hline(3, 9, 7, cha[7])
    c.hline(10, 12, 7, cha[5])
    c.span(3, 8, 12, 12, cha[4])
    for y in range(8, 12):
        c.px(3, y, cha[5])
        c.px(5, y, cha[2])
        c.px(8, y, cha[2])
        c.px(10, y, cha[2])
        c.px(12, y, cha[3])

    # Wooden side bed rails visible beside pillow/sheet (y=14..21)
    c.vline(1, 14, 21, dw[1])
    c.vline(2, 14, 21, cha[5])
    c.vline(13, 14, 21, cha[3])
    c.vline(14, 14, 21, dw[0])

    # Crisp white fitted mattress sheet under pillow (y=13..20, x=3..12)
    c.span(3, 13, 12, 20, wht[4])
    c.hline(3, 12, 12, dw[1])

    # Plump 3/4 Pillow resting against headboard (y=12..18, x=3..12)
    c.hline(4, 11, 12, wht[2])
    c.span(4, 13, 11, 17, wht[5])
    c.vline(3, 13, 17, wht[3])
    c.vline(12, 13, 17, wht[2])
    c.hline(4, 9, 13, wht[6])
    c.hline(4, 8, 14, wht[6])
    c.px(4, 15, wht[6])
    c.px(7, 15, wht[4])
    c.px(8, 15, wht[4])
    c.hline(4, 11, 17, wht[3])
    c.hline(4, 11, 18, wht[1])
    c.hline(3, 12, 19, wht[5])

    # Tailored white top-sheet cuff folded cleanly across mattress (y=20..23, x=1..14)
    c.hline(2, 13, 20, wht[2])
    c.hline(2, 13, 21, wht[6])
    c.hline(2, 10, 22, wht[5])
    c.hline(11, 13, 22, wht[4])
    c.px(1, 21, wht[1])
    c.px(1, 22, wht[1])
    c.px(14, 21, wht[0])
    c.px(14, 22, wht[0])

    # Quilted Royal-Blue Duvet 3/4 Top Plane (y=23..37, x=1..14)
    for y in range(23, 37):
        c.px(1, y, nvy[1])
        c.px(2, y, blu[5] if y < 35 else blu[4])
        c.hline(3, 10, y, blu[4])
        c.hline(11, 12, y, blu[3])
        c.px(13, y, blu[2])
        c.px(14, y, nvy[0])
    # Natural slight diagonal turn-down overlap on right of sheet cuff
    c.hline(2, 8, 23, blu[2])
    c.hline(9, 12, 23, wht[4])
    c.hline(9, 12, 24, blu[2])

    # Upper-left duvet sheen & stitched quilting baffle seams across top
    c.span(3, 24, 7, 26, blu[5])
    c.hline(2, 13, 27, blu[2])
    c.hline(3, 9, 28, blu[5])
    c.hline(2, 13, 32, blu[2])
    c.hline(3, 8, 33, blu[5])
    # Rounded front roll of duvet tucking behind footboard at y=36
    c.hline(2, 13, 36, blu[2])

    # Low Wooden Footboard & Front Frame (y=36..45, x=1..14)
    c.px(1, 36, dw[2])
    c.px(2, 36, cha[7])
    c.px(13, 36, cha[5])
    c.px(14, 36, dw[1])

    # 3/4 Footboard top bar (3px deep: y=37..39)
    c.hline(3, 12, 37, dw[1])
    c.px(1, 37, dw[1])
    c.px(2, 37, cha[6])
    c.px(13, 37, cha[5])
    c.px(14, 37, dw[0])
    c.hline(2, 13, 38, cha[6])
    c.px(1, 38, dw[1])
    c.px(14, 38, dw[0])
    c.hline(2, 10, 39, cha[7])
    c.hline(11, 13, 39, cha[5])
    c.px(1, 39, dw[1])
    c.px(14, 39, dw[0])

    # Footboard front apron panel (y=40..43)
    c.hline(2, 13, 40, cha[2])
    c.span(2, 41, 13, 42, cha[4])
    c.span(4, 41, 6, 42, cha[3])
    c.span(9, 41, 11, 42, cha[3])
    c.vline(1, 40, 45, dw[1])
    c.vline(14, 40, 45, dw[0])
    c.hline(2, 13, 43, dw[1])

    # Sturdy front wooden legs (y=44..45)
    c.span(2, 44, 3, 45, cha[4])
    c.px(3, 45, cha[3])
    c.span(12, 44, 13, 45, cha[2])
    c.px(12, 44, cha[3])

    return c


def draw_mc_in_bunk_bed() -> Canvas:
    """mc-in-bunk-bed (16x64): 이층침대. 위층 매트리스·이불·안전난간, 아래층 베개·담요, 오른쪽 사다리."""
    c = Canvas(16, 64)
    cha = P["cha"]
    dw = P["darkwood"]
    wht = P["white"]
    blu = P["blue"]
    tel = P["teal"]
    stl = P["steel"]
    kuro = P["kuro"]

    # Grounded base shadow (y=60..62)
    c.hline(2, 15, 62, kuro[0])
    c.span(4, 60, 11, 61, kuro[0])
    c.vline(15, 59, 61, kuro[0])

    # Continuous sturdy 4-post timber bunk columns (x=1..2 left, x=13..14 right, y=2..61)
    c.vline(1, 3, 61, dw[1])
    c.vline(2, 3, 61, cha[5])
    c.vline(13, 3, 61, cha[3])
    c.vline(14, 3, 61, dw[0])
    c.px(1, 2, dw[2])
    c.px(2, 2, cha[7])
    c.px(13, 2, cha[6])
    c.px(14, 2, dw[1])
    c.px(2, 3, cha[6])
    c.px(13, 3, cha[5])

    # === UPPER BUNK (y=3..32) ===
    c.hline(3, 12, 3, dw[1])
    c.hline(3, 12, 4, cha[6])
    c.hline(3, 9, 5, cha[7])
    c.hline(10, 12, 5, cha[5])
    c.hline(3, 12, 6, cha[4])
    for sx in (5, 8, 10):
        c.px(sx, 6, cha[2])
    c.hline(3, 12, 7, dw[1])  # crisp headboard shadow separation above upper pillow

    # Upper mattress sheet & plump pillow (y=8..15, x=3..12)
    c.span(3, 8, 12, 15, wht[4])
    c.hline(4, 11, 8, wht[6])
    c.span(4, 9, 11, 11, wht[5])
    c.hline(4, 8, 9, wht[6])
    c.px(7, 10, wht[4])
    c.hline(4, 11, 11, wht[3])
    c.hline(4, 11, 12, wht[1])

    # Folded white sheet collar (y=14..15, x=3..12)
    c.hline(3, 12, 14, wht[6])
    c.hline(3, 10, 15, wht[5])
    c.hline(11, 12, 15, wht[4])

    # Upper bunk royal-blue quilted duvet 3/4 top plane (y=16..27, x=3..12)
    c.span(3, 16, 12, 27, blu[4])
    c.hline(3, 12, 16, blu[2])
    c.span(3, 17, 7, 19, blu[5])
    c.vline(11, 17, 27, blu[3])
    c.vline(12, 17, 27, blu[2])
    c.hline(3, 12, 20, blu[2])
    c.hline(3, 9, 21, blu[5])
    c.hline(3, 12, 24, blu[2])
    c.hline(3, 8, 25, blu[5])

    # Upper bunk front safety guardrail on left/center (x=2..8, y=25..26, leaving x=9..12 ladder access!)
    c.hline(2, 8, 25, cha[6])
    c.hline(2, 8, 26, cha[7])
    c.px(8, 25, cha[5])
    c.px(8, 26, cha[4])
    c.hline(3, 8, 27, blu[2])  # blanket visible through gap beneath guardrail

    # Upper bunk structural front timber deck beam (y=28..32, x=1..14)
    c.hline(2, 13, 28, cha[6])
    c.hline(2, 10, 29, cha[7])
    c.hline(11, 13, 29, cha[5])
    c.hline(2, 13, 30, cha[3])
    c.hline(2, 13, 31, cha[4])
    c.hline(2, 13, 32, dw[1])

    # === LOWER BUNK (y=33..61, sheltered in shadow beneath upper bunk) ===
    c.span(3, 33, 12, 34, dw[0])

    # Lower bunk white pillow (y=35..40, x=3..8 — clearly visible on left!)
    c.hline(4, 8, 35, wht[1])
    c.span(3, 36, 8, 39, wht[3])
    c.span(4, 36, 7, 37, wht[5])
    c.hline(4, 8, 38, wht[4])
    c.hline(4, 8, 40, wht[1])

    # Lower bunk sheet fold & collegiate teal-green blanket (y=41..53, x=3..12)
    c.hline(3, 11, 41, wht[4])
    c.hline(3, 11, 42, wht[3])
    c.span(3, 43, 12, 53, tel[2])
    c.hline(3, 11, 43, tel[1])
    c.span(3, 44, 7, 52, tel[3])
    c.span(3, 44, 5, 46, tel[4])
    c.hline(3, 11, 47, tel[1])
    c.hline(3, 7, 48, tel[4])
    c.hline(3, 11, 51, tel[1])
    c.vline(12, 43, 53, tel[0])

    # Lower bunk front footboard rail & apron (y=54..59, x=1..14)
    c.hline(2, 13, 54, cha[6])
    c.hline(2, 9, 55, cha[7])
    c.hline(10, 13, 55, cha[5])
    c.hline(2, 13, 56, cha[2])
    c.span(2, 57, 13, 58, cha[4])
    c.hline(2, 13, 59, dw[1])

    # Sturdy bottom corner legs (y=60..61)
    c.px(3, 60, cha[4])
    c.px(3, 61, cha[3])
    c.px(12, 60, cha[2])
    c.px(12, 61, cha[2])

    # === RIGHT-SIDE BUNK LADDER (x=9..12, y=27..61 — cleanly separated from x=13..14 right post!) ===
    # Brushed steel hook brackets gripping upper bunk beam at y=27..28
    c.px(9, 27, stl[6])
    c.px(9, 28, stl[5])
    c.px(12, 27, stl[5])
    c.px(12, 28, stl[4])

    # Left & right vertical ladder stiles at x=9 and x=12 (leaving x=13 dark post distinct!)
    for y in range(29, 61):
        c.px(9, y, cha[6])
        if 33 <= y <= 53:
            c.px(8, y, tel[0] if y >= 43 else dw[0])
        c.px(12, y, cha[5])
    c.px(9, 61, dw[1])
    c.px(12, 61, dw[1])

    # 5 horizontal wooden rungs across x=10..11
    for ry in (32, 38, 44, 50, 56):
        c.hline(10, 11, ry, cha[7])
        c.hline(10, 11, ry + 1, dw[1])

    return c


def draw_mc_in_dresser_low() -> Canvas:
    """mc-in-dresser-low (32x16): 낮은 서랍장(2x1칸, 서랍 셋 + 윗면 스탠드·시계·인형)."""
    c = Canvas(32, 16)
    cha = P["cha"]
    dw = P["darkwood"]
    org = P["orange"]
    tel = P["teal"]
    nvy = P["navy"]
    stl = P["steel"]
    wht = P["white"]
    pnk = P["pink"]
    red = P["red"]
    ink = P["ink"]
    kuro = P["kuro"]

    # Grounded floor contact shadow & under-dresser shadow gap
    c.hline(3, 30, 15, kuro[0])
    c.hline(5, 13, 14, kuro[0])
    c.hline(17, 25, 14, kuro[0])
    c.px(29, 14, kuro[0])
    c.px(30, 14, kuro[0])

    # 3/4 Overhanging Wood Tabletop (y=3..7, x=1..29 — 5px deep!)
    c.hline(2, 28, 3, dw[2])
    c.span(2, 4, 28, 6, cha[5])
    c.hline(2, 20, 4, cha[6])
    c.hline(2, 14, 5, cha[6])
    for gx, gy in [(9, 5), (10, 5), (18, 5), (19, 5), (12, 6)]:
        c.px(gx, gy, cha[4])
    c.hline(2, 22, 7, cha[7])
    c.hline(23, 28, 7, cha[6])
    c.vline(1, 4, 7, dw[2])
    c.vline(29, 4, 7, dw[1])

    # Front Carcass with 3 Drawers (x=2..28, y=8..13)
    c.vline(2, 8, 14, dw[1])
    c.vline(28, 8, 14, dw[0])
    c.hline(3, 27, 8, cha[2])

    for sx in (3, 10, 19):
        c.vline(sx, 9, 12, cha[4])
    c.vline(27, 9, 12, cha[2])

    drawer_ranges = [(4, 9, 6, 7), (11, 18, 14, 15), (20, 26, 23, 24)]
    for x0, x1, hx0, hx1 in drawer_ranges:
        c.hline(x0, x1, 9, cha[5])
        c.hline(x0, x1, 10, cha[4])
        c.hline(x0, x1, 11, cha[3])
        c.hline(x0, x1, 12, dw[2])
        c.hline(hx0, hx1, 10, org[5])
        c.hline(hx0, hx1, 11, cha[1])

    c.hline(3, 27, 13, cha[3])
    c.px(3, 13, cha[4])
    c.hline(3, 4, 14, cha[4])
    c.hline(14, 16, 14, cha[3])
    c.hline(26, 27, 14, cha[2])

    # === THREE PROPS ON TOP (breaking the top edge silhouette!) ===
    # 1. Left Pleated Teal Desk Lamp (x=3..8, y=0..5)
    c.hline(5, 6, 0, tel[3])
    c.px(4, 1, tel[5])
    c.px(5, 1, tel[4])
    c.px(6, 1, tel[3])
    c.px(7, 1, tel[2])
    c.px(3, 2, tel[5])
    c.px(4, 2, tel[5])
    c.px(5, 2, tel[4])
    c.px(6, 2, tel[3])
    c.px(7, 2, tel[2])
    c.px(8, 2, tel[1])
    c.px(4, 3, org[5])
    c.px(5, 3, org[5])
    c.px(6, 3, org[5])
    c.px(7, 3, org[4])
    c.px(5, 4, org[4])
    c.px(6, 4, org[3])
    c.hline(4, 7, 5, org[3])
    c.px(5, 5, org[5])
    c.px(8, 5, cha[4])
    c.hline(5, 7, 6, cha[7])

    # 2. Center Table Clock (x=13..17, y=2..5)
    c.hline(14, 16, 2, stl[5])
    c.span(13, 3, 17, 5, nvy[1])
    c.hline(13, 16, 3, nvy[2])
    c.span(14, 4, 16, 5, wht[6])
    c.px(15, 4, red[3])
    c.px(16, 5, nvy[3])
    c.px(18, 5, cha[4])

    # 3. Right Symmetrical Cute Seated Plush Bear Doll (x=21..27, y=0..6, centered at x=24!)
    # Symmetric round bear ears at (21..22, 0..1) and (26..27, 0..1)
    c.px(21, 0, pnk[4])
    c.px(22, 0, pnk[5])
    c.px(26, 0, pnk[4])
    c.px(27, 0, pnk[3])
    c.px(21, 1, pnk[5])
    c.px(22, 1, pnk[2])  # inner ear
    c.px(26, 1, pnk[2])  # inner ear
    c.px(27, 1, pnk[3])
    # Plump 5px-wide head (x=22..26, y=1..3)
    c.hline(23, 25, 1, pnk[5])
    c.span(22, 2, 26, 3, pnk[4])
    c.px(22, 2, pnk[5])
    c.px(23, 2, ink[0])  # symmetric left eye
    c.px(24, 2, pnk[5])
    c.px(25, 2, ink[0])  # symmetric right eye
    c.px(26, 2, pnk[3])
    c.px(24, 3, wht[6])  # centered cream snout
    c.px(26, 3, pnk[3])
    # Red bow & chubby seated body + outstretched paws (y=4..6)
    c.hline(23, 25, 4, red[3])
    c.px(24, 4, red[4])
    c.px(21, 5, pnk[5])  # left paw
    c.px(22, 5, pnk[4])
    c.hline(23, 25, 5, wht[5])  # cream belly
    c.px(26, 5, pnk[3])
    c.px(27, 5, pnk[2])  # right paw
    c.px(22, 6, pnk[4])
    c.hline(23, 25, 6, pnk[3])
    c.px(26, 6, pnk[2])
    c.px(27, 6, cha[4])

    return c


def draw_mc_in_gy_mat_stack() -> Canvas:
    """mc-in-gy-mat-stack (32x32): 파란 체육 매트 네 장 포개 쌓은 더미 (누빈 윗면 + 4층 옆면)."""
    c = Canvas(32, 32)
    blu = P["blue"]
    nvy = P["navy"]
    wht = P["white"]
    kuro = P["kuro"]

    # Grounded floor contact shadow (y=29..30)
    c.hline(3, 30, 30, kuro[0])
    c.vline(29, 28, 30, kuro[0])
    c.px(30, 29, kuro[0])

    # === TOPMOST MAT (#4) — 3/4 Quilted Top Plane (y=4..17, x=2..28, 14px deep!) ===
    c.hline(3, 27, 4, nvy[2])
    c.span(2, 5, 28, 16, blu[4])
    c.vline(2, 5, 16, nvy[2])
    c.vline(28, 5, 16, nvy[1])

    # Upper-left vinyl highlight & subtle lower-right top shading
    c.hline(3, 25, 5, blu[5])
    c.vline(3, 5, 14, blu[5])
    c.span(23, 12, 27, 16, blu[3])
    c.hline(4, 27, 16, blu[3])

    # Tri-fold gymnastics mat hinge creases across top plane (x=10..11 and x=19..20)
    for cx in (10, 19):
        c.vline(cx, 5, 16, blu[2])
        c.vline(cx + 1, 5, 15, blu[5])

    # Quilted tufted dimples centered in each of the 3 panels
    for tx, ty in [(6, 10), (15, 10), (24, 10)]:
        c.px(tx, ty, blu[2])
        c.px(tx + 1, ty, blu[2])
        c.px(tx + 1, ty + 1, blu[5])

    # Dark navy reinforced vinyl corner patches on top mat
    for px0, py0 in [(3, 5), (25, 5), (3, 15), (25, 15)]:
        c.span(px0, py0, px0 + 2, py0 + 1, nvy[2])
    c.px(3, 5, nvy[3])

    # Crisp sewn white fabric equipment label tag on lower-right corner of top mat
    c.hline(22, 24, 14, wht[6])
    c.px(24, 14, wht[4])

    # 1px bright vinyl piping front lip of Mat #4 (y=17)
    c.hline(3, 23, 17, blu[5])
    c.hline(24, 27, 17, blu[4])
    c.px(2, 17, nvy[2])
    c.px(28, 17, nvy[1])

    # === FOUR SOLIDLY STACKED MAT FRONT WALLS (y=18..29, cohesive contact seams!) ===
    # Mat #4 front wall (y=18..19, x=2..28) + solid contact crease at y=20
    c.hline(3, 27, 18, blu[3])
    c.hline(3, 11, 18, blu[4])
    c.hline(3, 27, 19, blu[2])
    c.span(2, 18, 4, 19, nvy[2])
    c.span(26, 18, 28, 19, nvy[1])
    c.hline(7, 9, 18, kuro[2])
    c.hline(7, 9, 19, kuro[1])
    c.hline(21, 23, 18, kuro[2])
    c.hline(21, 23, 19, kuro[1])
    # Contact seam between Mat #4 and Mat #3 (rich navy[1]/blu[1] so mats press solidly together!)
    c.hline(3, 28, 20, blu[1])
    c.px(2, 20, nvy[1])
    c.px(29, 20, blu[4])  # exposed 3/4 right lip of shifted Mat #3!

    # Mat #3 front wall (y=21..22, x=3..29 — shifted 1px right!) + contact crease at y=23
    c.hline(4, 28, 21, blu[4])
    c.hline(19, 28, 21, blu[3])
    c.hline(4, 28, 22, blu[2])
    c.span(3, 21, 5, 22, nvy[2])
    c.span(27, 21, 29, 22, nvy[1])
    c.hline(13, 16, 21, kuro[2])
    c.hline(13, 16, 22, kuro[1])
    c.hline(24, 25, 21, wht[5])
    c.hline(3, 28, 23, blu[1])
    c.px(29, 23, nvy[0])
    c.px(1, 23, blu[5])  # exposed 3/4 top-left lip of Mat #2 jutting 1px left!
    c.px(2, 23, blu[5])

    # Mat #2 front wall (y=24..25, x=1..27 — shifted 1px left!) + contact crease at y=26
    c.hline(2, 26, 24, blu[4])
    c.hline(17, 26, 24, blu[3])
    c.hline(2, 26, 25, blu[2])
    c.span(1, 24, 3, 25, nvy[2])
    c.span(25, 24, 27, 25, nvy[1])
    c.hline(6, 8, 24, kuro[2])
    c.hline(6, 8, 25, kuro[1])
    c.hline(19, 21, 24, kuro[2])
    c.hline(19, 21, 25, kuro[1])
    c.hline(2, 27, 26, blu[1])
    c.px(1, 26, nvy[1])
    c.px(28, 26, blu[4])  # exposed 3/4 right lip of bottom Mat #1!

    # Mat #1 (bottom) front wall (y=27..29, x=2..28)
    c.hline(3, 27, 27, blu[4])
    c.hline(15, 27, 27, blu[3])
    c.hline(3, 27, 28, blu[2])
    c.span(2, 27, 4, 28, nvy[2])
    c.span(26, 27, 28, 28, nvy[1])
    c.hline(8, 10, 27, kuro[2])
    c.hline(8, 10, 28, kuro[1])
    c.hline(21, 23, 27, kuro[2])
    c.hline(21, 23, 28, kuro[1])
    c.hline(2, 28, 29, nvy[1])

    return c


def draw_mc_in_laundry_basket() -> Canvas:
    """mc-in-laundry-basket (16x16): 엮은 빨래 바구니 — 윗면으로 수건이 삐져나와 있다."""
    c = Canvas(16, 16)
    cha = P["cha"]
    dw = P["darkwood"]
    soil = P["soil"]
    wht = P["white"]
    blu = P["blue"]
    nvy = P["navy"]
    pnk = P["pink"]
    kuro = P["kuro"]

    # Rounded contact shadow on locker-room floor
    c.hline(3, 13, 14, kuro[0])
    c.hline(5, 12, 15, kuro[0])
    c.px(13, 13, kuro[0])

    # Mound of colorful laundry/towels piled inside the open elliptical basket mouth (y=1..6)
    c.hline(5, 8, 1, nvy[2])
    c.hline(4, 9, 2, blu[5])
    c.px(4, 2, blu[4])
    c.hline(3, 9, 3, blu[4])
    c.px(5, 3, blu[5])
    c.px(6, 3, blu[5])
    c.hline(3, 8, 4, blu[3])
    c.hline(3, 8, 5, blu[2])

    # Rolled coral-pink cloth tucked on right side of basket mouth
    c.hline(9, 11, 2, pnk[3])
    c.hline(8, 12, 3, pnk[5])
    c.px(12, 3, pnk[3])
    c.hline(8, 12, 4, pnk[4])
    c.px(10, 4, pnk[2])
    c.hline(8, 12, 5, pnk[3])
    c.hline(8, 11, 6, pnk[2])

    # 3/4 Elliptical Braided Wicker Rim & Ear Handles (y=4..8)
    c.px(2, 4, cha[5])
    c.px(13, 4, cha[4])
    c.px(2, 5, cha[6])
    c.px(13, 5, cha[5])
    c.px(2, 6, cha[7])
    c.px(3, 6, cha[7])
    c.px(12, 6, cha[6])
    c.px(13, 6, cha[4])
    # Jutting braided wicker side ear-handles at x=1 and x=14
    c.px(1, 5, cha[6])
    c.px(1, 6, cha[4])
    c.px(14, 5, cha[4])
    c.px(14, 6, dw[2])

    # Tapered Woven Rattan Basket Body (y=7..13)
    body_spans = {
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (3, 12),
        11: (3, 12),
        12: (3, 12),
        13: (4, 11),
    }
    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                col = dw[2] if y <= 10 else dw[1]
            elif x == x1:
                col = dw[1] if y <= 9 else dw[0]
            else:
                even = (x + y) % 2 == 0
                if x <= 6:
                    col = cha[6] if even else cha[4]
                elif x <= 9:
                    col = cha[5] if even else soil[3]
                else:
                    col = cha[4] if even else cha[2]
            c.px(x, y, col)

    # Smooth elliptical braided front rim arc across y=7..8
    c.px(3, 7, cha[7])
    c.hline(8, 11, 7, cha[7])
    c.px(12, 7, cha[5])
    c.hline(8, 11, 8, cha[3])
    c.hline(4, 8, 13, cha[4])
    c.hline(9, 11, 13, cha[2])

    # Crisp White Locker-Room Towel spilling OVER the front-left rim (x=4..7, y=4..10)!
    c.hline(5, 7, 4, wht[5])
    c.hline(4, 7, 5, wht[6])
    c.hline(4, 7, 6, wht[6])
    c.px(7, 6, wht[4])
    c.span(4, 7, 7, 10, wht[5])
    c.vline(4, 7, 10, wht[6])
    c.vline(7, 7, 10, wht[3])
    c.hline(4, 7, 9, blu[4])
    c.px(4, 9, blu[5])
    c.vline(8, 7, 10, dw[1])
    c.hline(4, 7, 11, dw[1])

    return c


def draw_mc_in_laundry_rack() -> Canvas:
    """mc-in-laundry-rack (32x32): 접이식 빨래 건조대 — 가로 봉에 셔츠·수건·양말이 널려 있다."""
    c = Canvas(32, 32)
    stl = P["steel"]
    wht = P["white"]
    blu = P["blue"]
    nvy = P["navy"]
    tel = P["teal"]
    pnk = P["pink"]
    red = P["red"]
    org = P["orange"]
    kuro = P["kuro"]

    # 1. Discrete airy floor contact shadows under the 4 feet & soft cloth shadows (NO heavy floor plates!)
    c.hline(6, 9, 26, kuro[1])
    c.hline(23, 26, 26, kuro[1])
    c.hline(4, 7, 30, kuro[0])
    c.hline(25, 28, 30, kuro[0])
    # Subtle soft drop-shadow patches on floor directly under long hanging shirt & bath towel
    c.hline(10, 14, 29, kuro[1])
    c.hline(18, 23, 29, kuro[1])

    # 2. Recessed Back X-Frame Tubular Legs (y=8..25, darker steel[2..3] for 3/4 depth)
    c.line(7, 25, 22, 8, stl[2])
    c.line(24, 25, 9, 8, stl[3])
    c.hline(6, 7, 25, nvy[2])
    c.hline(24, 25, 25, nvy[2])

    # 3. Back/Middle Drying Rods (y=7..11, x=7..24) + Raised Side Gull-Wings
    c.hline(7, 24, 7, stl[4])
    c.hline(7, 24, 9, stl[3])
    c.hline(7, 24, 11, stl[4])
    # Left gull-wing angled bars
    c.line(7, 7, 2, 4, stl[4])
    c.line(7, 9, 2, 6, stl[3])
    c.line(7, 11, 1, 8, stl[4])
    # Right gull-wing angled bars
    c.line(24, 7, 29, 4, stl[4])
    c.line(24, 9, 29, 6, stl[3])
    c.line(24, 11, 30, 8, stl[4])

    # 4. Back-layer Laundry Item (Teal bath towel hung on back rod x=15..19, y=7..18)
    c.span(15, 7, 19, 17, tel[3])
    c.hline(15, 18, 7, tel[5])
    c.vline(15, 8, 17, tel[4])
    c.vline(19, 8, 17, tel[1])
    c.hline(15, 19, 16, wht[4])
    c.hline(15, 19, 18, tel[1])

    # 5. Foreground Folding X-Frame Legs (y=13..29, brighter steel[4..6], open airy X-frame!)
    c.line(5, 28, 22, 13, stl[4])
    c.line(26, 28, 9, 13, stl[5])
    c.px(15, 20, org[5])  # brass X-pivot rivet
    c.px(16, 21, stl[6])
    # Blue plastic non-slip foot caps on front legs
    c.hline(4, 5, 29, blu[4])
    c.hline(26, 27, 29, blu[3])

    # 6. Front 3/4 Rack Rail & Wing Outer Bars (y=4..13)
    c.hline(7, 24, 13, stl[6])
    c.vline(7, 7, 13, stl[5])
    c.vline(24, 7, 13, stl[4])
    c.line(7, 13, 1, 10, stl[6])
    c.line(2, 4, 1, 10, stl[6])
    c.line(24, 13, 30, 10, stl[5])
    c.line(29, 4, 30, 10, stl[5])
    for jx, jy in [(7, 7), (24, 7), (7, 13), (24, 13)]:
        c.px(jx, jy, blu[4])

    # 7. Foreground Draped Laundry Items
    # Item A: Striped White & Blue Hand Towel on Left Gull-Wing (x=3..6, y=6..17)
    c.span(3, 6, 6, 17, wht[5])
    c.vline(3, 6, 17, wht[6])
    c.vline(6, 7, 17, wht[3])
    c.hline(3, 6, 6, wht[6])
    c.hline(3, 6, 10, blu[4])
    c.hline(3, 6, 15, blu[4])
    c.hline(3, 6, 17, wht[4])

    # Item B: Campus Royal-Blue & White T-Shirt with angled short sleeves (x=7..17, y=11..24)
    # Angled left sleeve (flaring out to x=7..8 with underarm notch at x=9, y=16!)
    c.px(9, 12, blu[5])
    c.hline(8, 9, 13, blu[5])
    c.hline(7, 9, 14, blu[5])
    c.hline(7, 8, 15, blu[4])
    # Angled right sleeve (flaring out to x=15..17 with underarm notch at x=15, y=16!)
    c.px(15, 12, blu[4])
    c.hline(15, 16, 13, blu[3])
    c.hline(15, 17, 14, blu[3])
    c.hline(16, 17, 15, blu[2])
    # Main T-shirt torso (x=10..14, y=12..24)
    c.span(10, 12, 14, 24, blu[4])
    c.vline(10, 12, 24, blu[5])
    c.vline(14, 12, 24, blu[2])
    c.vline(12, 18, 24, blu[3])
    # Crew-neck white collar & collegiate chest stripe
    c.hline(10, 14, 12, blu[5])
    c.hline(11, 13, 12, wht[6])
    c.px(12, 13, nvy[2])
    c.hline(10, 14, 16, wht[6])
    c.hline(10, 14, 17, wht[4])
    c.hline(10, 14, 24, blu[2])
    # Two sunny yellow clothespins gripping shirt shoulders
    c.vline(10, 11, 12, org[5])
    c.vline(14, 11, 12, org[5])

    # Item C: Soft Pink Folded Bath Towel draped over front-right rail (x=18..23, y=12..23)
    c.span(18, 12, 23, 23, pnk[4])
    c.hline(18, 22, 12, pnk[5])
    c.vline(18, 12, 23, pnk[5])
    c.vline(21, 14, 23, pnk[3])
    c.vline(23, 13, 23, pnk[2])
    c.hline(18, 23, 21, pnk[5])
    c.hline(18, 23, 22, pnk[3])
    c.hline(18, 23, 23, wht[5])

    # Item D: Pair of White Athletic Socks clipped on Right Gull-Wing (x=24..29, y=5..15)
    c.px(26, 5, org[5])
    c.vline(25, 6, 13, wht[6])
    c.vline(26, 6, 14, wht[4])
    c.hline(25, 26, 7, red[3])
    c.px(26, 11, red[4])
    c.hline(24, 26, 14, wht[5])
    c.px(24, 14, wht[6])

    c.px(28, 6, org[5])
    c.vline(28, 7, 14, wht[5])
    c.vline(29, 7, 15, wht[3])
    c.hline(28, 29, 8, red[3])
    c.hline(27, 29, 15, wht[4])
    c.px(27, 15, wht[5])

    return c


def draw_mc_in_mc_bean_bag() -> Canvas:
    """mc-in-mc-bean-bag (16x16): 원통형 노란 푸프 (밝은 노랑 타원 윗면+가운데 단추 점+짙은 노랑 옆면 띠)."""
    c = Canvas(16, 16)
    org = P["orange"]
    cha = P["cha"]
    kuro = P["kuro"]

    # Smooth rounded contact shadow underneath cylindrical pouf
    c.hline(3, 13, 14, kuro[0])
    c.hline(5, 11, 15, kuro[0])
    c.px(13, 13, kuro[0])
    c.px(14, 13, kuro[0])

    # Plump cylindrical side band (y=6..13, x=2..13 — deeper golden-amber yellow)
    side_spans = {
        6: (2, 13),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (2, 13),
        11: (2, 13),
        12: (3, 12),
        13: (5, 10),
    }
    for y, (x0, x1) in side_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                col = org[2] if y <= 9 else org[1]
            elif x == x1:
                col = org[0]
            elif x <= 4:
                col = org[4]  # warm golden-yellow left catchlight
            elif x <= 8:
                col = org[3]  # rich deep mustard-amber side band
            elif x <= 10:
                col = org[2]  # shaded right curve
            else:
                col = org[1]  # deep core shadow
            c.px(x, y, col)

    # Soft upholstered vertical fabric folds & smooth rounded bottom contour
    c.vline(6, 10, 12, org[2])
    c.vline(7, 10, 12, org[4])
    c.vline(10, 9, 12, org[1])
    c.hline(5, 10, 13, org[1])
    c.px(3, 12, org[1])
    c.px(12, 12, org[0])

    # Large Smooth 3/4 Elliptical Top Cushion (y=2..9, x=2..13 — 8px tall bright sunny yellow ellipse!)
    top_spans = {
        2: (5, 10),
        3: (3, 12),
        4: (2, 13),
        5: (2, 13),
        6: (2, 13),
        7: (3, 12),
        8: (5, 10),
    }
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 2:
                col = org[2] if x <= 8 else org[1]
            elif (y == 3 and x in (3, 12)) or (y in (4, 5) and x in (2, 13)):
                col = org[2] if x < 8 else org[1]
            else:
                # Plump sunny upper-left cushion dome
                if x + y <= 12:
                    col = org[5]  # #f6cc7c bright sunny yellow
                elif x <= 10 and y <= 7:
                    col = cha[7]  # #e8c890 soft pastel yellow mid-tone
                else:
                    col = org[4]  # #e8a448 golden yellow
            c.px(x, y, col)

    # Smooth continuous elliptical piped welt rim along front of top cushion (y=7..8)
    for px_x, px_y in [(3, 7), (4, 7), (5, 8), (6, 8), (7, 8), (8, 8)]:
        c.px(px_x, px_y, org[5])
    for px_x, px_y in [(9, 8), (10, 8), (11, 7), (12, 7)]:
        c.px(px_x, px_y, org[4])

    # Neat Center Tufted Cushion Button Dot (clean soft button dimple, NO boxy X!)
    c.px(7, 5, org[2])  # crisp button dot
    c.px(8, 5, org[3])  # soft right button dimple shade
    c.px(7, 6, org[5])  # plump puff highlight directly below button
    c.px(8, 6, org[5])

    return c


def draw_mc_in_mc_umbrella_stand() -> Canvas:
    """mc-in-mc-umbrella-stand (16x16): 사각 철제 격자 우산꽂이 + 넓은 열린 아가리 속 검정·파랑·노랑 우산 손잡이 셋."""
    c = Canvas(16, 16)
    stl = P["steel"]
    kuro = P["kuro"]
    ink = P["ink"]
    blu = P["blue"]
    nvy = P["navy"]
    org = P["orange"]
    wht = P["white"]

    # Grounded contact shadow on floor
    c.hline(3, 14, 15, kuro[0])
    c.px(14, 14, kuro[0])

    # 1. Wide Open 3/4 Rectangular Top Mouth (x=2..13, y=4..8 — spacious 12x5 hollow rim!)
    c.hline(2, 13, 4, stl[3])
    c.hline(3, 9, 4, stl[4])
    # Deep dark hollow open mouth well (x=3..12, y=5..8)
    c.span(3, 5, 12, 8, ink[0])
    # Side top rim bars descending from back corners (y=5..7)
    c.vline(2, 5, 7, stl[5])
    c.vline(13, 5, 7, stl[2])

    # Interior dark cavity behind open front lattice windows (x=3..12, y=9..12)
    c.span(3, 9, 12, 12, ink[0])

    # 2. THREE DISTINCT UMBRELLAS WITH VISIBLE HOLLOW MOUTH SPACE AROUND THEM
    # Umbrella 1 (Left, x=4): Black/Charcoal classic crook umbrella (hooks left to x=2!)
    c.px(3, 1, kuro[5])
    c.px(4, 1, kuro[4])
    c.px(2, 2, kuro[4])  # crook tip curving left
    c.px(2, 3, kuro[2])
    c.vline(4, 2, 7, kuro[3])
    # Folded charcoal canopy inside left lattice slot (x=3..4, y=7..12)
    c.vline(3, 7, 12, kuro[3])
    c.vline(4, 7, 12, kuro[2])
    # Note: x=5..6 at y=5..7 remains dark ink[0] hollow mouth space!

    # Umbrella 2 (Center, x=7..8): Royal-Blue J-handle umbrella (rises tallest at y=0!)
    c.px(7, 0, blu[5])
    c.px(8, 0, blu[4])
    c.px(9, 1, blu[4])
    c.px(9, 2, nvy[2])
    c.vline(7, 1, 6, stl[6])  # chrome shaft entering hollow mouth
    # Folded royal-blue canopy inside center slot (x=7..8, y=7..12)
    c.vline(7, 7, 12, blu[4])
    c.vline(8, 7, 12, blu[3])
    c.px(7, 10, wht[5])  # snap strap detail
    # Note: x=9..10 at y=5..7 remains dark ink[0] hollow mouth space!

    # Umbrella 3 (Right, x=11): Sunny Yellow J-handle umbrella (hooks right to x=13!)
    c.px(11, 2, org[5])
    c.px(12, 2, org[5])
    c.px(13, 3, org[4])  # yellow J-hook tip curving right
    c.px(13, 4, org[3])
    c.vline(11, 3, 7, org[4])
    # Folded sunny yellow canopy inside right lattice slot (x=11..12, y=7..12)
    c.vline(11, 7, 12, org[5])
    c.vline(12, 7, 12, org[3])

    # 3. FOREGROUND STEEL RIM & OPEN LATTICE FRAME (drawn IN FRONT of the umbrellas!)
    # Crisp bright front 3/4 rim bar at y=8
    c.hline(2, 9, 8, stl[6])
    c.hline(10, 12, 8, stl[5])
    c.px(13, 8, stl[3])

    # Vertical corner posts (x=2, x=13) & two inner vertical lattice bars (x=6, x=9)
    c.vline(2, 8, 13, stl[5])
    c.vline(6, 9, 12, stl[4])
    c.vline(9, 9, 12, stl[3])
    c.vline(13, 8, 13, stl[2])

    # Horizontal middle lattice cross-bar at y=11
    c.hline(2, 9, 11, stl[5])
    c.hline(10, 12, 11, stl[4])
    c.px(13, 11, stl[2])

    # Solid steel water drip-tray pan at base (y=13..14, x=2..13)
    c.hline(2, 9, 13, stl[5])
    c.hline(10, 12, 13, stl[4])
    c.px(13, 13, stl[2])
    c.hline(2, 13, 14, stl[1])
    c.px(2, 14, stl[3])
    c.px(3, 14, stl[2])

    return c


GENERATORS = {
    "mc-azalea": (16, 16, draw_mc_azalea),
    "mc-in-bed-side-table": (16, 16, draw_mc_in_bed_side_table),
    "mc-in-bed-single": (16, 48, draw_mc_in_bed_single),
    "mc-in-bunk-bed": (16, 64, draw_mc_in_bunk_bed),
    "mc-in-dresser-low": (32, 16, draw_mc_in_dresser_low),
    "mc-in-gy-mat-stack": (32, 32, draw_mc_in_gy_mat_stack),
    "mc-in-laundry-basket": (16, 16, draw_mc_in_laundry_basket),
    "mc-in-laundry-rack": (32, 32, draw_mc_in_laundry_rack),
    "mc-in-mc-bean-bag": (16, 16, draw_mc_in_mc_bean_bag),
    "mc-in-mc-umbrella-stand": (16, 16, draw_mc_in_mc_umbrella_stand),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, (w, h, fn) in GENERATORS.items():
        canvas = fn()
        assert (canvas.w, canvas.h) == (w, h), f"Size mismatch for {item_id}: {(canvas.w, canvas.h)} != {(w, h)}"
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({w}x{h})")


if __name__ == "__main__":
    main()
