#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu01_b01.

World: murim_wuxia / Wave: mu01_sect_hall_dojo_courtyard / Batch: mu01_b01
Title: 정파 대웅전·장문인 보좌·편액·향로 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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
# 1. mu-w01-hal-throne (3x3 = 48x48, Class A)
# 장문인 용조각 자단목 태사 의자·단상
# Grand carved rosewood sect-master grand chair on a two-step timber dais with jade cushion.
# ---------------------------------------------------------------------------
def make_hal_throne() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    red = R["red"]
    mapl = R["maple"]
    brk = R["brick"]
    org = R["orange"]
    cha = R["cha"]
    tea = R["teal"]
    mos = R["moss"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath wide two-step timber dais
    c.rect(3, 44, 44, 46, asp[0])
    c.hline(5, 42, 47, asp[1])

    # --- 1) Lower Step of Two-Step Timber Dais (x=2..45, y=30..45) ---
    c.rect(2, 30, 45, 45, dwd[0])
    c.px(2, 30, None)
    c.px(45, 30, None)
    # 3/4 Top surface of lower step (y=31..40)
    c.rect(3, 31, 44, 40, flw[2])
    c.hline(3, 38, 31, flw[4])
    c.vline(3, 31, 40, flw[4])
    c.vline(44, 31, 40, flw[1])
    # Plank seams & sunlit front step lip
    for py in (34, 37):
        c.hline(3, 44, py, flw[1])
    c.hline(3, 44, 40, flw[4])
    c.hline(4, 32, 39, flw[3])
    # Brass corner bindings on lower dais corners
    for bx in (3, 4, 43, 44):
        c.px(bx, 40, cha[6])
        c.px(bx, 41, org[4])

    # Lower step front vertical riser (y=41..44)
    c.hline(3, 44, 41, dwd[0])
    c.rect(3, 42, 44, 44, dwd[2])
    # Carved gilded recessed riser panels left & right
    c.rect(5, 42, 15, 43, wod[2])
    c.hline(6, 14, 43, cha[5])
    c.rect(32, 42, 42, 43, wod[2])
    c.hline(33, 41, 43, cha[4])

    # --- 2) Upper Dais Platform (x=6..41, y=24..38) ---
    c.rect(6, 24, 41, 38, dwd[0])
    c.px(6, 24, None)
    c.px(41, 24, None)
    # 3/4 Top plane of upper dais (y=25..34)
    c.rect(7, 25, 40, 34, flw[3])
    c.hline(7, 36, 25, flw[5])
    c.vline(7, 25, 34, flw[4])
    c.vline(40, 25, 34, flw[2])
    for px0 in (11, 16, 31, 36):
        c.vline(px0, 25, 34, flw[2])
    c.hline(7, 40, 34, flw[5])
    # Upper dais front vertical riser (y=35..37)
    c.hline(7, 40, 35, dwd[0])
    c.rect(7, 36, 40, 37, dwd[2])
    for gx in (9, 13, 34, 38):
        c.px(gx, 36, org[4])

    # Central Crimson-and-Gold Brocade Stair Carpet Runner cascading down both steps (x=17..30, y=26..45)
    c.rect(17, 26, 30, 44, mapl[1])
    c.rect(18, 26, 29, 34, red[2])
    c.hline(18, 29, 34, red[4])     # upper step carpet lip
    c.rect(18, 36, 29, 37, mapl[2]) # upper riser fold
    c.rect(18, 38, 29, 40, red[3])  # lower step tread
    c.hline(18, 29, 40, red[4])     # lower step carpet lip
    c.rect(18, 42, 29, 44, mapl[2]) # lower riser fold
    # Gold brocade border threads along stair carpet
    for ry in range(26, 45):
        if ry not in (35, 41):
            c.px(18, ry, cha[6])
            c.px(29, ry, cha[5])
    c.hline(20, 27, 39, cha[6])

    # Carved rosewood & gilded footstool in front of throne (x=18..29, y=29..33)
    c.rect(18, 29, 29, 33, dwd[0])
    c.rect(19, 30, 28, 31, wod[4])
    c.hline(20, 27, 30, cha[6])
    c.hline(19, 28, 32, dwd[2])

    # --- 3) Grand Carved Rosewood Sect-Master Taishi Throne (x=10..37, y=1..31) ---
    # Tall Dragon-Crest Backrest Frame (x=12..35, y=3..20)
    c.rect(12, 3, 35, 20, dwd[0])
    # Projecting Winged Top Dragon-Head Crest Rail (x=9..38, y=3..7)
    c.rect(9, 4, 38, 7, dwd[0])
    c.px(9, 4, None)
    c.px(38, 4, None)
    c.hline(11, 36, 4, wod[5])      # top-left lit rosewood crest bevel
    c.hline(12, 35, 5, dwd[3])
    c.hline(12, 35, 6, dwd[2])
    # Left & Right Carved Golden Dragon-Head Finials (x=9..12, x=35..38)
    c.rect(10, 4, 12, 6, org[4])
    c.px(10, 4, org[5])
    c.px(9, 5, cha[7])              # dragon snout left
    c.px(11, 6, cha[5])
    c.rect(35, 4, 37, 6, org[3])
    c.px(36, 4, org[5])
    c.px(38, 5, cha[6])             # dragon snout right

    # Central Imperial Jade & Flaming-Gold Sect Crest Crown (x=20..27, y=1..6)
    c.rect(20, 2, 27, 6, dwd[0])
    c.hline(22, 25, 1, org[5])
    c.rect(21, 2, 26, 5, org[4])
    c.px(21, 2, cha[7])
    c.rect(23, 3, 24, 4, tea[4])    # glowing jade pearl center
    c.px(23, 3, tea[5])

    # Backrest Triptych Carved Panels (x=13..34, y=7..18)
    c.rect(13, 7, 34, 18, dwd[1])
    c.vline(13, 7, 18, wod[4])      # lit left upright stile
    c.vline(34, 7, 18, dwd[2])
    c.vline(18, 7, 18, wod[3])      # triptych divider left
    c.vline(29, 7, 18, wod[2])      # triptych divider right
    # Left & right openwork lattice side panels
    for ly in (9, 12, 15):
        c.hline(15, 17, ly, wod[3])
        c.px(16, ly - 1, cha[5])
        c.hline(30, 32, ly, wod[2])
        c.px(31, ly - 1, cha[4])
    # Central Coiled Golden Dragon Relief Panel (x=19..28, y=7..18)
    c.rect(19, 7, 28, 18, dwd[2])
    dragon_pts = [
        (23, 8, org[5]), (24, 8, cha[7]), (22, 9, org[4]), (25, 9, org[5]),
        (21, 10, cha[6]), (23, 10, tea[4]), (24, 11, org[5]), (25, 12, org[4]),
        (23, 12, cha[7]), (22, 13, org[4]), (21, 14, org[5]), (23, 15, cha[6]),
        (25, 15, org[4]), (26, 14, cha[5]), (24, 16, org[3]), (22, 16, cha[5]),
    ]
    for dx, dy, dc in dragon_pts:
        c.px(dx, dy, dc)

    # --- 4) Broad 3/4 Seat, Luminous Jade Cushion & Stepped Rosewood Armrests (y=15..31) ---
    # Throne Seat Deck (x=14..33, y=18..25)
    c.rect(14, 18, 33, 25, dwd[0])
    c.rect(15, 19, 32, 24, wod[3])

    # Plump Imperial Jade Brocade Cushion (x=16..31, y=18..24)
    c.rect(16, 18, 31, 23, tea[2])
    c.rect(17, 18, 30, 22, tea[3])
    c.hline(17, 28, 18, tea[4])     # 3/4 cushion top highlight
    c.hline(18, 25, 19, tea[5])
    c.px(19, 19, whi[6])            # silk sheen on jade cushion
    # Gold embroidered trim & central silk tassel on cushion front
    c.hline(16, 31, 23, tea[1])
    c.hline(17, 30, 22, cha[6])
    c.px(23, 23, org[5])
    c.px(24, 23, org[4])
    c.px(23, 24, org[5])

    # Left & Right Stepped 3/4 Rosewood Armrests (x=11..15 and x=32..36, y=14..30)
    for side, ax0 in (("L", 11), ("R", 32)):
        c.rect(ax0, 14, ax0 + 4, 30, dwd[0])
        # 3/4 top armrest rail (y=15..20)
        top_c = wod[5] if side == "L" else wod[4]
        mid_c = wod[3] if side == "L" else wod[2]
        c.rect(ax0 + 1, 15, ax0 + 3, 20, mid_c)
        c.vline(ax0 + 1, 15, 19, top_c)
        # Gilded dragon-scroll front armrest pommel (y=20..22)
        c.rect(ax0 + 1, 20, ax0 + 3, 21, org[4])
        c.px(ax0 + 1, 20, org[5] if side == "L" else cha[6])
        # Vertical front armrest post & carved side fretwork (y=22..29)
        c.rect(ax0 + 1, 23, ax0 + 3, 29, dwd[2])
        c.vline(ax0 + 1, 23, 29, wod[3] if side == "L" else dwd[3])
        c.px(ax0 + 2, 29, cha[6])   # brass foot ferrule

    # Carved front seat apron beneath cushion (x=16..31, y=25..28)
    c.rect(16, 25, 31, 27, dwd[2])
    c.hline(16, 31, 25, wod[4])
    c.hline(19, 28, 26, org[4])
    c.px(23, 26, org[5])
    c.px(24, 26, cha[7])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w01-hal-scrn (4x3 = 64x48, Class A)
# 산수화 대형 6폭 자단목 병풍
# Ornate six-panel folding ink-wash mountain landscape screen framed in dark lacquer.
# ---------------------------------------------------------------------------
def make_hal_scrn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    crm = R["cream"]
    kin = R["kinari"]
    whi = R["white"]
    cwh = R["coolwhite"]
    ink = R["ink"]
    kur = R["kuro"]
    kaw = R["kawara"]
    til = R["tile"]
    mid = R["midori"]
    red = R["red"]
    brk = R["brick"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Accordion zig-zag hinge X coordinates for 6 folding panels:
    # Hinges alternate depth: y_hinge = [7, 4, 7, 4, 7, 4, 7]
    hinge_x = [4, 13, 22, 31, 40, 49, 58]
    hinge_y = [7, 4, 7, 4, 7, 4, 7]
    panel_h = 35  # vertical height of each folding leaf

    # Ground contact shadow following the zig-zag folding base
    for p in range(6):
        xa, xb = hinge_x[p], hinge_x[p + 1]
        ya, yb = hinge_y[p], hinge_y[p + 1]
        for x in range(xa, xb + 1):
            t = (x - xa) / max(1, xb - xa)
            yb_col = int(round(ya * (1 - t) + yb * t)) + panel_h
            c.hline(x, x + 1, yb_col + 2, asp[0])
            c.px(x, yb_col + 3, asp[1])

    # Pre-compute column top Y and panel index for every X in 4..58
    col_top: dict[int, tuple[int, int]] = {}
    for p in range(6):
        xa, xb = hinge_x[p], hinge_x[p + 1]
        ya, yb = hinge_y[p], hinge_y[p + 1]
        for x in range(xa, xb + 1):
            t = (x - xa) / max(1, xb - xa)
            yt = int(round(ya * (1 - t) + yb * t))
            col_top[x] = (yt, p)

    # --- 1) Draw 6 Folding Rosewood Lacquer Frames & Xuan-Paper Panels ---
    for p in range(6):
        xa, xb = hinge_x[p], hinge_x[p + 1]
        lit = (p % 2 == 0)  # Even panels angle toward top-left light; odd panels angle slightly away
        top_bevel = wod[5] if lit else wod[3]
        frame_mid = dwd[3] if lit else dwd[2]
        brocade_c = red[2] if lit else red[1]
        paper_bg = crm[6] if lit else crm[4]
        paper_top = whi[6] if lit else crm[5]
        kick_bg = dwd[2] if lit else dwd[1]

        for x in range(xa, xb + 1):
            yt, _ = col_top[x]
            yb = yt + panel_h
            is_stile = (x == xa or x == xb)

            # 3/4 Top thickness bevel of folding screen leaf (yt..yt+2)
            c.px(x, yt, dwd[0])
            c.px(x, yt + 1, top_bevel)
            c.px(x, yt + 2, dwd[0])

            if is_stile:
                # Vertical hinge stile
                c.vline(x, yt + 2, yb, dwd[0] if x == xb else dwd[2])
                if x == xa and lit:
                    c.vline(x, yt + 3, yb - 2, wod[3])
            else:
                # Upper carved cloud-silk transom band (yt+3..yt+6)
                c.px(x, yt + 3, brocade_c)
                c.px(x, yt + 4, cha[6] if (x - xa) in (3, 5, 6) else frame_mid)
                c.px(x, yt + 5, brocade_c)
                c.px(x, yt + 6, dwd[1])

                # Silk brocade mat + Tall Xuan-paper painting window (yt+7..yt+29)
                if x in (xa + 1, xb - 1):
                    c.vline(x, yt + 7, yt + 29, brocade_c)
                    c.px(x, yt + 7, cha[5])
                    c.px(x, yt + 29, cha[5])
                else:
                    c.px(x, yt + 7, brocade_c)
                    c.vline(x, yt + 8, yt + 28, paper_bg)
                    c.px(x, yt + 8, paper_top)
                    c.px(x, yt + 29, brocade_c)

                # Lower carved rosewood kick-panel with gilded motif (yt+30..yb-2)
                c.px(x, yt + 30, dwd[0])
                c.vline(x, yt + 31, yb - 2, kick_bg)
                if (x - xa) in (4, 5):
                    c.px(x, yt + 32, org[4] if lit else cha[5])
                    c.px(x, yt + 33, cha[5] if lit else cha[4])
                c.px(x, yb - 1, dwd[0])

        # Brass hinge plates & carved stabilizer feet at each hinge post
        for hx in (xa, xb):
            hy, _ = col_top[hx]
            for brass_off in (9, 27):
                c.px(hx, hy + brass_off, org[4])
                c.px(hx, hy + brass_off + 1, cha[6])
            # Short lacquer leg & brass shoe foot
            c.rect(hx - 1, hy + panel_h, hx + 1, hy + panel_h + 2, dwd[0])
            c.px(hx, hy + panel_h + 1, cha[6])

    # Helper to paint onto the xuan-paper window only (preserves stiles & silk mat borders!)
    def paint_ink(x: int, rel_y: int, col: tuple[int, int, int, int]) -> None:
        if x not in col_top:
            return
        yt, p = col_top[x]
        xa, xb = hinge_x[p], hinge_x[p + 1]
        if xa + 2 <= x <= xb - 2 and 8 <= rel_y <= 28:
            c.px(x, yt + rel_y, col)

    # --- 2) Continuous 6-Panel Panoramic Sumi Ink-Wash Landscape (수묵 산수화) ---
    # A) Distant misty blue-grey mountain range across panels 1..5
    distant_peaks = [
        17, 16, 15, 14, 15, 16, 15, 13, 12, 11, 12, 14, 15, 14, 12, 10, 9, 10, 11,
        13, 14, 15, 13, 12, 11, 12, 13, 15, 16, 15, 14, 13, 12, 13, 14, 15, 16, 17,
    ]
    for i, pk in enumerate(distant_peaks):
        px_x = 15 + i
        for ry in range(pk, 22):
            shade = kaw[5] if ry == pk else (kaw[6] if ry < pk + 3 else til[6])
            paint_ink(px_x, ry, shade)

    # B) Dramatic foreground/midground sumi-ink craggy Wuxia peaks (Panels 1, 2, 3: x=15..39)
    crag_profile = {
        15: 20, 16: 18, 17: 16, 18: 15, 19: 16, 20: 18,
        24: 17, 25: 14, 26: 11, 27: 10, 28: 11, 29: 13, 30: 15,
        33: 16, 34: 13, 35: 12, 36: 13, 37: 15, 38: 18,
    }
    for px_x, top_ry in crag_profile.items():
        for ry in range(top_ry, 26):
            if ry == top_ry:
                col = ink[0]
            elif ry <= top_ry + 2:
                col = ink[1] if px_x % 2 == 0 else kur[2]
            elif ry <= 21:
                col = kur[3] if (px_x + ry) % 3 != 0 else kur[4]
            else:
                col = kaw[6]  # valley mist fade at mountain foot
            paint_ink(px_x, ry, col)

    # C) Cascading White Waterfall plunging down Panel 2-3 cliff (x=27..29, rel_y=13..25)
    for ry in range(13, 25):
        paint_ink(28, ry, whi[6])
        if ry > 16:
            paint_ink(27, ry, cwh[5])
    # Drifting white cloud mist band across mountain waist (rel_y=21..23)
    for mx in range(15, 48):
        if (mx + 1) % 4 != 0:
            paint_ink(mx, 22, whi[6])
        if mx % 3 == 0:
            paint_ink(mx, 23, crm[6])

    # D) Tiny cliffside Wuxia temple pavilion roof on Panel 3 peak (x=34..37, rel_y=10..12)
    paint_ink(35, 10, brk[3])
    paint_ink(36, 10, brk[3])
    for rx in range(34, 38):
        paint_ink(rx, 11, brk[4])

    # E) Gnarled Sumi-Ink Pine Tree on Panel 0 foreground cliff (x=6..11, rel_y=14..27)
    for ry in range(19, 28):
        paint_ink(7, ry, ink[0])
    paint_ink(8, 20, ink[1])
    paint_ink(9, 19, ink[1])
    for px_x, ry, pc in [
        (6, 17, mid[1]), (7, 17, mid[2]), (8, 17, mid[3]), (9, 18, mid[2]), (10, 18, mid[3]),
        (7, 15, mid[1]), (8, 15, mid[2]), (9, 15, mid[3]), (10, 16, mid[2]),
        (6, 24, kur[2]), (7, 26, ink[1]), (8, 27, kur[3]), (9, 27, kur[4]),
    ]:
        paint_ink(px_x, ry, pc)

    # F) Foreground rocky shore, skiff & gnarled plum/pine on Panels 4..5 (x=42..56)
    for px_x, ry, pc in [
        (43, 25, kur[3]), (44, 24, ink[1]), (45, 25, kur[2]), (46, 26, kur[4]),
        (52, 26, ink[1]), (53, 24, ink[0]), (54, 23, mid[2]), (55, 22, mid[3]), (56, 24, kur[2]),
        (53, 21, mid[1]), (54, 21, mid[3]),
    ]:
        paint_ink(px_x, ry, pc)
    # Calligraphic poem strokes + Cinnabar Red Artist Seal on upper-right of Panel 5 (x=54..56)
    for ry in (10, 12, 13, 15):
        paint_ink(55, ry, ink[1])
    paint_ink(55, 17, red[3])
    paint_ink(55, 18, brk[3])

    return c


# ---------------------------------------------------------------------------
# 3. mu-w01-hal-cens (2x3 = 32x48, Class A)
# 청동 삼족 대형 향로·향연
# Monumental patinated bronze tripod incense burner with carved dragon ears and soft smoke.
# ---------------------------------------------------------------------------
def make_hal_cens() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    mid = R["midori"]
    mos = R["moss"]
    tea = R["teal"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    kin = R["kinari"]
    whi = R["white"]
    cwh = R["coolwhite"]
    kaw = R["kawara"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath stone pedestal
    c.rect(5, 44, 26, 46, asp[0])
    c.hline(7, 24, 47, asp[1])

    # --- 1) Carved Octagonal Granite Pedestal Plinth (x=5..26, y=37..44) ---
    c.rect(6, 37, 25, 44, stn[0])
    c.rect(5, 38, 26, 43, stn[0])
    # 3/4 top stone slab (y=38..41)
    c.rect(6, 38, 25, 41, stn[3])
    c.hline(7, 23, 38, stn[5])
    c.hline(6, 20, 39, stn[4])
    c.hline(6, 25, 41, stn[5])      # crisp lit front granite edge
    # Front vertical carved stone plinth face (y=42..43)
    c.rect(6, 42, 25, 43, stn[1])
    c.hline(8, 23, 42, stn[2])

    # --- 2) Tripod Lion/Dragon-Mask Bronze Legs (y=31..40) ---
    # Rear-center third tripod leg visible in 3/4 depth (x=14..17, y=33..39)
    c.rect(14, 33, 17, 39, mid[0])
    c.rect(15, 34, 16, 38, mid[2])
    c.px(15, 38, cha[5])

    # Front-left tripod leg (x=7..11, y=31..40)
    c.rect(7, 31, 11, 40, mid[0])
    c.rect(8, 32, 10, 39, mid[3])
    c.vline(8, 32, 38, mos[4])      # patinated green highlight
    c.px(8, 32, cha[6])             # gilded beast-knee boss
    c.hline(7, 10, 39, cha[5])      # bronze claw foot

    # Front-right tripod leg (x=20..24, y=31..40)
    c.rect(20, 31, 24, 40, mid[0])
    c.rect(21, 32, 23, 39, mid[2])
    c.vline(21, 32, 38, mos[3])
    c.px(22, 32, cha[5])
    c.hline(21, 24, 39, cha[4])

    # --- 3) Monumental Patinated Bronze Cauldron Belly & Carved Dragon Ears (y=17..33) ---
    # Twin carved dragon-ear loop handles (left x=2..6, right x=25..29, y=17..27)
    # Left dragon ear
    c.rect(2, 17, 6, 27, mid[0])
    c.px(2, 17, None)
    c.px(2, 27, None)
    c.vline(3, 18, 26, mos[4])
    c.hline(3, 6, 18, cha[6])       # gilded upper dragon crest
    c.px(3, 17, org[5])
    c.rect(4, 20, 5, 24, None)      # pierced handle loop opening!
    c.hline(3, 6, 26, mid[3])

    # Right dragon ear
    c.rect(25, 17, 29, 27, mid[0])
    c.px(29, 17, None)
    c.px(29, 27, None)
    c.vline(28, 18, 26, mid[2])
    c.hline(25, 28, 18, cha[5])
    c.px(28, 17, org[4])
    c.rect(26, 20, 27, 24, None)    # pierced handle loop opening!
    c.hline(25, 28, 26, mid[2])

    # Cauldron rounded bronze belly (cx=15.5, cy=26.0, rx=9.8, ry=7.2)
    c.ellipse(15.5, 26.0, 10.0, 7.2, mid[0])
    c.ellipse(15.5, 25.8, 8.8, 6.2, mid[2])
    # Top-left patinated green verdigris & rubbed bronze 3D shading
    c.ellipse(13.2, 24.5, 5.5, 4.2, mos[3])
    c.ellipse(11.8, 23.8, 3.2, 2.5, mos[4])
    c.px(10, 23, mos[5])
    c.px(11, 23, tea[5])
    # Right-side deep bronze shadow crescent
    for ry in range(22, 31):
        c.px(23, ry, mid[1])
        if 24 <= ry <= 29:
            c.px(22, ry, mid[1])

    # Embossed antique gold-bronze Taotie / Dragon-Cloud relief band across belly (y=25..28)
    c.hline(8, 23, 25, cha[4])
    c.hline(8, 23, 28, mid[1])
    relief_pts = [
        (9, 26, cha[6]), (10, 27, org[4]), (12, 26, org[5]), (13, 27, cha[6]),
        (15, 26, org[5]), (16, 26, cha[7]), (15, 27, tea[4]), (16, 27, org[4]),
        (18, 26, cha[6]), (19, 27, org[4]), (21, 26, cha[5]), (22, 27, cha[4]),
    ]
    for rx, ry, rc in relief_pts:
        c.px(rx, ry, rc)

    # --- 4) 3/4 Open Bronze Rim, Incense Ash Bed & Pierced Dragon-Finial Dome Lid (y=11..22) ---
    # Wide 3/4 elliptical bronze collar rim (x=6..25, y=18..22)
    c.rect(6, 19, 25, 21, mid[0])
    c.hline(7, 24, 18, mid[0])
    c.hline(7, 24, 19, mos[4])
    c.hline(8, 19, 19, cha[6])      # top-left gleaming bronze rim
    c.hline(7, 24, 21, cha[5])      # front rim lip
    # Visible glowing grey-white incense ash bed & burning ember sticks at front of rim (y=20)
    c.hline(8, 23, 20, kin[3])
    c.hline(10, 21, 20, kin[4])
    c.px(12, 20, org[5])            # glowing incense ember
    c.px(16, 20, red[4])
    c.px(19, 20, org[5])

    # Domed Pierced Bronze Censer Lid (x=9..22, y=13..19)
    c.rect(9, 15, 22, 19, mid[0])
    c.rect(10, 14, 21, 18, mid[2])
    c.hline(11, 20, 13, mid[0])
    c.hline(11, 18, 14, mos[4])
    c.hline(11, 16, 15, mos[5])
    # Pierced smoke vents showing dark hollow & warm ember glow inside
    for vx, vy, vc in [(12, 16, ink[0]), (14, 15, org[4]), (16, 16, ink[0]), (18, 15, org[3]), (19, 17, ink[0])]:
        c.px(vx, vy, vc)
    # Coiled Golden-Bronze Dragon Crown Finial on top of dome (x=13..18, y=10..13)
    c.rect(13, 11, 18, 13, mid[0])
    c.rect(14, 11, 17, 12, org[4])
    c.px(14, 10, org[5])
    c.px(15, 10, cha[7])
    c.px(16, 11, org[5])

    # --- 5) Soft Curling Sandalwood Incense Smoke Plumes (향연, y=1..10) ---
    smoke_pixels = [
        # Lower dense twin ribbons rising from lid vents & dragon finial
        (13, 10, cwh[5]), (17, 10, cwh[4]),
        (12, 9, whi[6]), (13, 9, cwh[5]), (17, 9, cwh[5]),
        (12, 8, cwh[5]), (16, 8, whi[6]), (17, 8, cwh[4]),
        # Mid S-curve drift right
        (13, 7, whi[6]), (14, 7, cwh[5]), (18, 7, kaw[6]),
        (14, 6, cwh[5]), (15, 6, whi[6]), (18, 6, cwh[4]),
        (16, 5, whi[6]), (17, 5, cwh[5]),
        # Upper delicate curling wisp drifting left-upward
        (15, 4, cwh[5]), (16, 4, kaw[6]),
        (14, 3, whi[6]), (15, 3, cwh[4]),
        (13, 2, cwh[5]), (14, 2, kaw[6]),
        (14, 1, kaw[5]),
    ]
    for sx, sy, sc in smoke_pixels:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 4. mu-w01-hal-altar (4x3 = 64x48, Class A)
# 문파 역대 조사 위패 공양 제단
# Long lacquered red-and-gold ancestral offering table holding wooden tablets and bronze vessels.
# ---------------------------------------------------------------------------
def make_hal_altar() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    mid = R["midori"]
    mos = R["moss"]
    tea = R["teal"]
    pnk = R["pink"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow beneath long ancestral altar
    c.rect(3, 44, 60, 46, asp[0])
    c.hline(6, 57, 47, asp[1])

    # --- 1) Wide 3/4 Vermilion-and-Gold Offering Table Body (x=1..62, y=17..44) ---
    # Upturned Ming/Wuxia Qiaotou (翹頭) winged scroll ends at left (x=1..4) & right (x=59..62)
    c.rect(1, 16, 4, 20, dwd[0])
    c.px(1, 16, org[5])
    c.px(2, 17, brk[4])
    c.px(3, 18, aka[5])
    c.rect(59, 16, 62, 20, dwd[0])
    c.px(62, 16, org[4])
    c.px(61, 17, brk[3])
    c.px(60, 18, brk[4])

    # Main 3/4 Table Top Plane (x=3..60, y=18..29 -> 12px deep 3/4 top deck!)
    c.rect(3, 18, 60, 30, dwd[0])
    # Outer rosewood-and-vermilion mitered tabletop frame
    c.rect(4, 19, 59, 29, brk[3])
    c.hline(4, 52, 19, aka[5])      # sunlit rear-left lacquer edge
    c.vline(4, 19, 29, aka[5])
    c.vline(59, 19, 29, brk[2])
    # Inner polished vermilion lacquer field (x=6..57, y=20..27)
    c.rect(6, 20, 57, 27, brk[4])
    c.hline(6, 40, 20, aka[5])
    # Crisp sunlit front tabletop molding & gold trim line (y=28..29)
    c.hline(4, 59, 28, aka[5])
    c.hline(4, 59, 29, cha[6])

    # Gold-embroidered crimson silk altar runner across center of tabletop (x=22..41, y=20..29)
    c.rect(22, 20, 41, 29, red[2])
    c.vline(22, 20, 29, cha[6])
    c.vline(41, 20, 29, cha[5])

    # --- 2) Stepped Ancestral Spirit-Tablet Shrine Riser & 5 Patriarch Tablets (y=2..22) ---
    # Stepped rosewood shrine riser along rear of tabletop (x=8..55, y=16..22)
    c.rect(8, 16, 55, 22, dwd[0])
    c.rect(9, 17, 54, 19, wod[4])   # 3/4 top shelf of tablet riser
    c.hline(9, 48, 17, wod[5])
    c.rect(9, 20, 54, 21, dwd[2])   # front carved face of riser
    for gx in range(12, 53, 8):
        c.px(gx, 20, org[4])

    # Helper to draw an ornate upright spirit tablet (위패)
    def draw_tablet(tx0: int, tw: int, ty_top: int, is_founder: bool) -> None:
        tx1 = tx0 + tw - 1
        cx_t = (tx0 + tx1) // 2
        # Carved gilded dragon-cloud crown
        c.rect(tx0, ty_top + 1, tx1, 17, dwd[0])
        c.hline(tx0 + 1, tx1 - 1, ty_top, org[5] if is_founder else org[4])
        if is_founder:
            c.px(tx0, ty_top + 1, cha[7])
            c.px(tx1, ty_top + 1, org[4])
        # Tablet lacquer body
        body_c = red[1] if is_founder else dwd[2]
        c.rect(tx0 + 1, ty_top + 2, tx1 - 1, 15, body_c)
        c.hline(tx0 + 1, tx1 - 1, ty_top + 2, org[4] if is_founder else wod[4])
        # Vertical gold calligraphy inscription down center
        for iy in range(ty_top + 4, 15, 2):
            c.px(cx_t, iy, cha[7] if is_founder else cha[6])
            if is_founder and iy in (ty_top + 6, ty_top + 10):
                c.px(cx_t + 1, iy, org[4])
        # Carved gilded lotus base pedestal (y=15..17)
        c.hline(tx0, tx1, 16, org[4])
        c.hline(tx0 + 1, tx1 - 1, 15, cha[6])

    # 4 Flanking Patriarch Tablets + 1 Tall Central Founding Grandmaster Tablet!
    draw_tablet(10, 6, 5, False)
    draw_tablet(18, 6, 4, False)
    draw_tablet(27, 9, 2, True)     # Grand Founding Patriarch tablet in center!
    draw_tablet(39, 6, 4, False)
    draw_tablet(47, 6, 5, False)

    # --- 3) Ritual Bronze Vessels, Candles & Offerings on Front Half of 3/4 Table (y=16..28) ---
    # Central patinated bronze incense bowl & glowing joss sticks (x=29..34, y=21..27)
    c.rect(29, 23, 34, 27, mid[0])
    c.rect(30, 24, 33, 26, mos[3])
    c.hline(30, 33, 23, cha[6])
    # 3 planted burning joss sticks & tiny white smoke pixel
    for jx in (30, 31, 33):
        c.vline(jx, 21, 22, red[3])
        c.px(jx, 20, org[5])
    c.px(31, 18, whi[6])
    c.px(32, 17, cwh[4])

    # Twin Tall Bronze Candlesticks with Lit Crimson Candles (x=16..18 and x=45..47, y=16..27)
    for cx_c in (17, 46):
        c.px(cx_c, 16, whi[6])          # bright flame core
        c.px(cx_c, 17, org[5])          # amber flame outer
        c.vline(cx_c, 18, 21, red[4])   # red wax candle
        c.hline(cx_c - 1, cx_c + 1, 22, org[4])  # brass drip saucer
        c.vline(cx_c, 23, 25, cha[5])   # bronze stem
        c.hline(cx_c - 1, cx_c + 1, 26, mos[3])  # tripod bronze base

    # Left Celadon Offering Plate with Stacked Golden Peaches & Persimmons (x=7..13, y=22..27)
    c.rect(7, 25, 13, 27, mid[1])
    c.hline(7, 13, 25, mos[5])
    c.hline(8, 12, 26, mos[4])
    # Pyramid of ritual fruits
    for fx, fy, fc in [
        (8, 24, org[4]), (9, 24, org[5]), (10, 24, pnk[4]), (11, 24, aka[5]), (12, 24, org[4]),
        (9, 23, pnk[5]), (10, 23, pnk[4]), (11, 23, org[5]), (10, 22, whi[6]),
    ]:
        c.px(fx, fy, fc)

    # Right Ritual Jade Libation Cups & Patinated Bronze Wine Ewer (x=49..56, y=21..27)
    for cup_x in (49, 52):
        c.rect(cup_x, 24, cup_x + 1, 26, tea[3])
        c.px(cup_x, 24, tea[5])
    # Tall slender bronze wine ewer at x=54..56
    c.rect(54, 22, 56, 26, mid[0])
    c.vline(55, 21, 26, mos[4])
    c.px(55, 21, org[4])

    # --- 4) Front Elevation: Carved Gilded Apron, Hanging Brocade Frontal & Legs (y=30..44) ---
    c.hline(4, 59, 30, dwd[0])
    # Carved vermilion-and-gold waist & apron (y=31..35)
    c.rect(5, 31, 58, 35, brk[2])
    c.hline(6, 57, 32, brk[3])
    for gx in range(8, 56, 4):
        c.px(gx, 33, org[4])
        c.px(gx + 1, 33, cha[6])

    # Four Heavy Lacquered Legs & Lower Box Stretchers (y=34..44)
    for lx in (5, 16, 45, 56):
        c.rect(lx, 34, lx + 2, 44, dwd[0])
        c.vline(lx + 1, 34, 43, brk[3])
        c.px(lx + 1, 43, cha[6])    # brass foot ferrule
    # Side/front stretcher bars (y=40..41)
    c.rect(7, 40, 16, 41, dwd[1])
    c.hline(8, 15, 40, brk[2])
    c.rect(47, 40, 56, 41, dwd[1])
    c.hline(48, 55, 40, brk[2])

    # Central Hanging Crimson-and-Gold Embroidered Altar Frontal Cloth (x=22..41, y=30..42)
    c.rect(22, 30, 41, 41, dwd[0])
    c.rect(23, 30, 40, 40, red[1])
    c.frame(23, 30, 40, 40, cha[6])
    c.rect(25, 32, 38, 38, mapl[2])
    # Golden Embroidered Sect Cloud-Dragon Medallion in center of frontal
    c.rect(29, 33, 34, 37, org[4])
    c.rect(30, 34, 33, 36, org[5])
    c.px(31, 35, tea[4])
    c.px(32, 35, cha[7])
    c.px(27, 35, cha[6])
    c.px(36, 35, cha[6])
    # Dangling golden silk fringe tassels along bottom of frontal (y=41..42)
    for tx in range(23, 41, 2):
        c.px(tx, 41, org[4])
        c.px(tx, 42, cha[7])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w01-hal-banner (2x3 = 32x48, Class A)
# 문파 문장 비단 대형 의장기 한 쌍
# Twin upright ceremonial silk sect banners hung from brass-tipped lacquered spears.
# ---------------------------------------------------------------------------
def make_hal_banner() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    stn = R["stone"]
    brk = R["brick"]
    red = R["red"]
    mapl = R["maple"]
    nav = R["navy"]
    blu = R["blue"]
    org = R["orange"]
    cha = R["cha"]
    tea = R["teal"]
    whi = R["white"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow under twin banner pedestals
    c.rect(1, 44, 14, 46, asp[0])
    c.rect(17, 44, 30, 46, asp[0])
    c.hline(3, 12, 47, asp[1])
    c.hline(19, 28, 47, asp[1])

    def draw_single_banner(cx_pole: int, is_left: bool) -> None:
        # --- 1) Carved Stone & Crimson-Timber Pedestal Base (y=36..44) ---
        bx0, bx1 = cx_pole - 6, cx_pole + 6
        c.rect(bx0, 38, bx1, 44, stn[0])
        # 3/4 Top stone drum platform (y=38..40)
        c.rect(bx0 + 1, 38, bx1 - 1, 40, stn[3])
        c.hline(bx0 + 1, bx1 - 2, 38, stn[5])
        c.hline(bx0 + 1, bx1 - 1, 40, stn[4])
        # Front vertical carved stone base (y=41..43)
        c.rect(bx0 + 1, 41, bx1 - 1, 43, stn[1])
        c.hline(bx0 + 2, bx1 - 2, 42, stn[2])
        # Raised crimson lacquer pole socket & A-frame struts (y=35..41)
        c.rect(cx_pole - 2, 35, cx_pole + 2, 40, dwd[0])
        c.rect(cx_pole - 1, 36, cx_pole + 1, 39, brk[3])
        c.hline(cx_pole - 1, cx_pole + 1, 36, org[4])
        c.px(cx_pole - 3, 39, wod[3])
        c.px(cx_pole + 3, 39, wod[2])

        # --- 2) Tall Lacquered Spear Pole, Forged Spearhead & Horsehair Plume (y=1..36) ---
        # Lower exposed crimson-lacquered spear shaft (y=31..36)
        c.vline(cx_pole - 1, 7, 36, dwd[0])
        c.vline(cx_pole, 7, 36, brk[4])
        c.vline(cx_pole + 1, 7, 36, dwd[1])

        # Gleaming Steel-and-Brass Ceremonial Spearhead (y=1..6)
        c.px(cx_pole, 1, whi[6])
        c.hline(cx_pole - 1, cx_pole + 1, 2, cwh[5])
        c.px(cx_pole - 1, 2, whi[6])
        c.hline(cx_pole - 1, cx_pole + 1, 3, cwh[4])
        c.px(cx_pole, 3, whi[6])
        c.hline(cx_pole - 2, cx_pole + 2, 4, dwd[0])
        c.hline(cx_pole - 1, cx_pole + 1, 4, org[5])
        c.hline(cx_pole - 1, cx_pole + 1, 5, cha[6])
        # Flaring crimson horsehair tassel collar beneath spearhead (y=6..8)
        c.hline(cx_pole - 2, cx_pole + 2, 6, red[4])
        c.px(cx_pole - 3, 7, red[3])
        c.px(cx_pole + 3, 7, red[2])

        # Horizontal Gilded Dragon-Bar Crossarm (y=8..9)
        c.rect(cx_pole - 6, 8, cx_pole + 6, 9, dwd[0])
        c.hline(cx_pole - 5, cx_pole + 5, 8, org[5])
        c.hline(cx_pole - 5, cx_pole + 5, 9, cha[5])
        c.px(cx_pole - 6, 8, cha[7])    # left brass finial knob
        c.px(cx_pole + 6, 8, org[4])    # right brass finial knob

        # --- 3) Hanging Embroidered Crimson-and-Navy Silk Sect Banner (y=10..34) ---
        fx0, fx1 = cx_pole - 5, cx_pole + 5  # 11px wide banner
        c.rect(fx0, 10, fx1, 30, dwd[0])
        # Royal navy brocade side borders + rich crimson silk center field
        c.rect(fx0 + 1, 10, fx1 - 1, 29, nav[1])
        c.vline(fx0 + 1, 10, 29, blu[3])
        c.rect(fx0 + 2, 11, fx1 - 2, 28, red[2])
        # Vertical silk ripple lighting (bright left fold, deep maroon right fold)
        c.vline(fx0 + 2, 11, 28, red[3])
        c.vline(fx0 + 3, 11, 27, red[4])
        c.vline(fx1 - 2, 11, 28, mapl[1])
        # Gold brocade top & bottom bars
        c.hline(fx0 + 1, fx1 - 1, 10, cha[6])
        c.hline(fx0 + 2, fx1 - 2, 28, cha[6])

        # Embroidered Golden & Jade Sect Crest Emblem (y=13..25)
        if is_left:
            # Left Banner Emblem: Upright Righteous Sword & Cloud-Taiji Ring
            c.frame(cx_pole - 2, 15, cx_pole + 2, 21, cha[6])
            c.vline(cx_pole, 13, 24, whi[6])        # gleaming silver-gold sword blade
            c.hline(cx_pole - 2, cx_pole + 2, 16, org[5])  # golden sword guard
            c.px(cx_pole, 12, org[5])               # pommel
            c.px(cx_pole - 1, 18, tea[4])           # jade cloud accent
            c.px(cx_pole + 1, 19, tea[5])
            c.px(cx_pole, 26, cha[7])
        else:
            # Right Banner Emblem: Golden Mountain-Peak & Sect Seal Crest
            c.frame(cx_pole - 2, 14, cx_pole + 2, 20, org[4])
            c.px(cx_pole, 15, whi[6])
            c.hline(cx_pole - 1, cx_pole + 1, 16, org[5])
            c.px(cx_pole - 1, 18, cha[7])
            c.px(cx_pole + 1, 18, cha[7])
            c.px(cx_pole, 17, tea[4])
            # Lower golden calligraphy seal character (y=22..25)
            c.hline(cx_pole - 1, cx_pole + 1, 22, org[5])
            c.px(cx_pole, 23, cha[7])
            c.hline(cx_pole - 1, cx_pole + 1, 25, cha[6])

        # Swallowtail Twin Streamer Tails & Jade/Gold Tassels (y=30..34)
        for sx in (fx0 + 1, fx0 + 2, fx1 - 2, fx1 - 1):
            c.vline(sx, 30, 32, red[2] if sx < cx_pole else mapl[2])
            c.px(sx, 33, org[4])
        c.px(fx0 + 1, 34, cha[7])
        c.px(fx1 - 1, 34, cha[6])
        # Central dangling jade bead & gold tassel in V-notch
        c.px(cx_pole, 30, tea[5])
        c.px(cx_pole, 31, org[5])
        c.px(cx_pole, 32, cha[7])

    draw_single_banner(7, True)
    draw_single_banner(24, False)

    return c


# ---------------------------------------------------------------------------
# 6. mu-w01-hal-drum (3x3 = 48x48, Class A)
# 대전 웅장한 붉은 북·목재 거치대
# Large vermilion ceremonial war-and-assembly drum cradled in a carved timber stand.
# ---------------------------------------------------------------------------
def make_hal_drum() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    crm = R["cream"]
    kin = R["kinari"]
    org = R["orange"]
    cha = R["cha"]
    whi = R["white"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath wide carved timber drum frame
    c.rect(4, 43, 44, 45, asp[0])
    c.hline(6, 42, 46, asp[1])

    # --- 1) Carved Rosewood Timber Drum Stand Base & Uprights (x=4..43, y=5..44) ---
    # Twin 3/4 Sleigh-Runner Base Beams extending back-to-front (left x=5..11, right x=36..42, y=35..44)
    for side, bx0 in (("L", 5), ("R", 36)):
        c.rect(bx0, 35, bx0 + 6, 44, dwd[0])
        c.px(bx0, 35, None)
        c.px(bx0 + 6, 35, None)
        # 3/4 top surface of runner foot (y=36..40)
        c.rect(bx0 + 1, 36, bx0 + 5, 40, flw[3] if side == "L" else flw[2])
        c.hline(bx0 + 1, bx0 + 4, 36, flw[5] if side == "L" else flw[4])
        # Front carved scroll toe & brass boss (y=41..43)
        c.rect(bx0 + 1, 41, bx0 + 5, 43, dwd[2])
        c.hline(bx0 + 1, bx0 + 5, 41, wod[4])
        c.px(bx0 + 3, 42, org[4])

    # Lower horizontal carved tie-beam & curved cradle saddle (x=11..36, y=34..41)
    c.rect(11, 38, 36, 41, dwd[0])
    c.hline(12, 35, 38, wod[4])
    c.rect(12, 39, 35, 40, dwd[2])
    for gx in (15, 23, 24, 32):
        c.px(gx, 39, cha[6])

    # Twin Tall Upright Pillars (left x=6..10, right x=37..41, y=9..40)
    for side, px0 in (("L", 6), ("R", 37)):
        c.rect(px0, 9, px0 + 4, 40, dwd[0])
        c.rect(px0 + 1, 10, px0 + 3, 39, dwd[3] if side == "L" else dwd[2])
        c.vline(px0 + 1, 10, 39, wod[5] if side == "L" else wod[3])
        # Gilded flame/dragon pillar finial on top (y=4..9)
        c.rect(px0, 5, px0 + 4, 9, dwd[0])
        c.px(px0 + 2, 4, org[5])
        c.rect(px0 + 1, 5, px0 + 3, 8, org[4])
        c.px(px0 + 1, 6, cha[7])

    # Upper Carved 3/4 Crossbeam Canopy Header (x=4..43, y=7..12)
    c.rect(4, 7, 43, 11, dwd[0])
    c.px(4, 7, None)
    c.px(43, 7, None)
    c.hline(5, 42, 8, wod[5])       # 3/4 top bevel of crossbeam
    c.rect(5, 9, 42, 10, brk[2])    # crimson lacquer front beam inset
    for gx in range(12, 37, 6):
        c.px(gx, 9, org[4])
    # Central heavy brass suspension shackle & side chains holding drum (y=10..14)
    c.rect(22, 10, 25, 13, org[4])
    c.px(23, 10, org[5])
    c.line(13, 11, 16, 15, cha[5])
    c.line(34, 11, 31, 15, cha[5])

    # Hanging wooden drumstick mallet (북채) on right pillar hook (x=41..44, y=20..31)
    c.rect(41, 20, 44, 31, dwd[0])
    c.vline(42, 23, 30, flw[4])
    c.rect(42, 20, 43, 22, whi[6])  # wrapped padded mallet head
    c.px(42, 22, red[3])

    # --- 2) Monumental Vermilion Barrel Drum in 3/4 Top-Down View (x=11..36, y=12..37) ---
    # A) 3/4 Upper Curved Vermilion Barrel Body visible above/behind front drumhead (y=12..24)
    c.ellipse(23.5, 20.0, 12.2, 8.2, dwd[0])
    c.ellipse(23.5, 19.8, 11.2, 7.2, brk[3])
    # Sunlit top-left vermilion lacquer staves & golden cloud band on barrel top!
    c.ellipse(21.5, 17.5, 8.5, 4.5, brk[4])
    c.ellipse(19.5, 16.0, 5.5, 2.5, aka[5])
    c.hline(17, 23, 15, aka[6])     # glossy lacquer specular streak
    # Horizontal barrel stave lines & golden lacquer dragon-cloud scrollwork on upper barrel
    for sx in (16, 19, 22, 25, 28, 30):
        c.px(sx, 16, org[5] if sx < 24 else org[4])
        c.px(sx + 1, 17, cha[6])
    # Top central brass suspension boss ring on barrel crown (x=22..25, y=12..14)
    c.rect(22, 12, 25, 14, dwd[0])
    c.rect(22, 12, 25, 13, org[5])
    c.px(23, 12, whi[6])

    # B) Front Circular Taut Rawhide Drumhead & Brass Tack Rim (cx=23.5, cy=26.5, rx=11.5, ry=10.2)
    c.ellipse(23.5, 26.5, 11.8, 10.5, dwd[0])
    # Outer vermilion rim & brass tack ring
    c.ellipse(23.5, 26.5, 10.8, 9.5, brk[2])
    c.ellipse(23.5, 26.3, 9.6, 8.3, crm[5])
    # Subtle 3D rawhide vellum lighting (bright top-left, warm cream-grey bottom-right)
    c.ellipse(21.8, 24.8, 6.8, 5.8, crm[6])
    c.px(18, 22, whi[6])
    c.px(19, 21, whi[6])
    for vx in range(25, 31):
        c.px(vx, 32, kin[3])
        c.px(vx - 1, 33, kin[2])

    # Gleaming Brass Tack Rivets around the entire vermilion drumhead collar!
    tack_coords = [
        (23, 17), (27, 18), (31, 20), (33, 24), (33, 28), (31, 32),
        (27, 34), (24, 35), (20, 34), (16, 32), (14, 28), (14, 24), (16, 20), (19, 18),
    ]
    for tx, ty in tack_coords:
        c.px(tx, ty, org[5] if tx <= 25 and ty <= 28 else cha[5])

    # C) Bold Painted Crimson-and-Gold Three-Swirl Yin-Yang / Dragon-Flame Medallion on Drumhead!
    # Outer thin sumi-ink & gold ring around center (cx=23.5, cy=26.5)
    ring_pts = [
        (22, 21), (23, 21), (24, 21), (25, 21),
        (27, 23), (28, 25), (28, 27), (27, 29),
        (25, 31), (24, 31), (23, 31), (22, 31),
        (20, 29), (19, 27), (19, 25), (20, 23),
    ]
    for rx, ry in ring_pts:
        c.px(rx, ry, cha[5])

    # Three-swirl vermilion-crimson & gold Tomoe / Taegeuk flame core
    swirl_pixels = [
        # Upper crimson swirl lobe
        (23, 23, red[3]), (24, 23, red[4]), (22, 24, red[3]), (23, 24, red[4]), (24, 24, brk[3]),
        # Lower-left golden-amber swirl lobe
        (21, 26, org[5]), (22, 26, org[5]), (21, 27, org[4]), (22, 27, cha[7]), (22, 28, org[4]),
        # Lower-right deep vermilion swirl lobe
        (25, 26, brk[3]), (26, 26, red[2]), (25, 27, red[3]), (26, 27, mapl_c := R["maple"][2]),
        (24, 28, red[2]), (25, 28, brk[3]),
        # Bright golden center eye
        (23, 26, whi[6]), (24, 26, org[5]), (23, 25, cha[7]), (24, 27, cha[6]),
    ]
    for sx, sy, sc in swirl_pixels:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 7. mu-w01-hal-bell (3x3 = 48x48, Class A)
# 청동 종·목재 종각 거치 프레임
# Heavy engraved bronze temple bell suspended in a crimson wooden frame with striker log.
# ---------------------------------------------------------------------------
def make_hal_bell() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    stn = R["stone"]
    kaw = R["kawara"]
    brk = R["brick"]
    aka = R["aka"]
    mid = R["midori"]
    mos = R["moss"]
    tea = R["teal"]
    org = R["orange"]
    cha = R["cha"]
    kin = R["kinari"]
    whi = R["white"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow beneath four-post timber bell frame
    c.rect(2, 43, 45, 45, asp[0])
    c.hline(5, 42, 46, asp[1])

    # --- 1) Four-Post 3/4 Crimson Timber Bell Frame &Tiled Header Beam (x=2..45, y=2..44) ---
    # Rear pair of crimson posts (slightly higher base y=41 for true 3/4 depth: x=9..11 and x=34..36)
    for rpx in (9, 34):
        c.rect(rpx, 10, rpx + 2, 40, dwd[0])
        c.vline(rpx + 1, 10, 39, brk[2])
        # Rear granite plinth block (y=39..41)
        c.rect(rpx - 1, 39, rpx + 3, 41, stn[0])
        c.hline(rpx, rpx + 2, 40, stn[3])

    # 3/4 Top Tiled & Crimson-Lacquer Canopy Crossbeam Header (x=2..45, y=2..11)
    c.rect(2, 3, 45, 11, dwd[0])
    c.px(2, 3, None)
    c.px(45, 3, None)
    # 3/4 Pitched Blue-Grey Kawara Ridge Cap on top of crossbeam (y=2..6)
    c.hline(5, 42, 2, kaw[1])
    c.rect(4, 3, 43, 5, kaw[3])
    c.hline(5, 36, 3, kaw[5])       # top-left tile ridge highlight
    for tx in range(6, 42, 3):
        c.vline(tx, 3, 5, kaw[2])   # roof-tile flutes
    c.hline(3, 44, 6, kaw[6])       # eave lip
    # Double crimson-and-gold structural tie-beam front face & Dougong brackets (y=7..10)
    c.rect(3, 7, 44, 10, brk[3])
    c.hline(3, 38, 7, aka[4])
    c.hline(4, 43, 9, dwd[1])
    for gx in (7, 14, 22, 30, 38):
        c.px(gx, 8, org[4])
        c.px(gx + 1, 8, cha[6])
    # Carved bracket corbels under beam ends
    c.rect(9, 11, 13, 12, brk[2])
    c.rect(32, 11, 36, 12, brk[2])

    # --- 2) Heavy Engraved Patinated Bronze Temple Bell (범종, x=13..30, y=11..38) ---
    # Cast-bronze Pulao Dragon Loop (용뉴) & Iron Shackle at top (x=19..24, y=11..15)
    c.rect(20, 11, 23, 12, kaw[2])  # iron clevis ring
    c.rect(18, 12, 25, 15, mid[0])
    c.rect(19, 13, 24, 14, org[4])
    c.px(20, 12, org[5])
    c.px(22, 13, cha[7])

    # Domed bronze bell shoulder (x=15..28, y=15..19)
    c.rect(15, 16, 28, 19, mid[0])
    c.hline(17, 26, 15, mid[0])
    c.rect(16, 16, 27, 18, mid[3])
    c.hline(17, 23, 16, mos[5])     # sunlit green-patina shoulder crown
    c.hline(16, 21, 17, tea[4])

    # Heavy cylindrical bronze bell body (x=14..29, y=19..35)
    c.rect(14, 19, 29, 35, mid[0])
    c.rect(15, 19, 28, 34, mid[2])
    # Cylindrical 3D bronze patina shading (top-left bright verdigris -> mid patina -> dark bronze right)
    c.rect(15, 19, 17, 34, mos[3])
    c.vline(16, 19, 33, mos[5])
    c.vline(17, 20, 32, mos[4])
    c.rect(26, 19, 28, 34, mid[1])

    # Engraved upper lotus band (y=19) & raised gilded Ruyi Nipple Box (유곽, x=17..22, y=21..25)
    c.hline(15, 28, 19, cha[5])
    c.frame(17, 21, 22, 25, mid[1])
    for nx in (18, 20, 21):
        for ny in (22, 24):
            c.px(nx, ny, org[4] if nx == 18 else cha[6])

    # Gleaming Rubbed-Brass Lotus Strike Medallion (당좌) on right face (x=24..27, y=27..30)
    c.rect(24, 27, 27, 30, cha[4])
    c.rect(25, 28, 26, 29, org[5])
    c.px(25, 28, whi[6])            # polished impact gleam!

    # Lower engraved cloud-wave skirt band & flared bronze bell mouth (x=13..30, y=34..38)
    c.hline(15, 28, 33, cha[5])
    c.rect(13, 35, 30, 37, mid[0])
    c.hline(14, 29, 35, mos[4])
    c.hline(14, 22, 35, cha[6])
    c.hline(14, 29, 36, mid[2])
    # Glimpse of dark hollow acoustic cavity under flared rim (y=37..38)
    c.rect(16, 37, 27, 38, ink[0])
    c.hline(14, 16, 37, mid[1])
    c.hline(27, 29, 37, mid[1])

    # --- 3) Front Crimson Posts, 3/4 Side Tie-Rails & Suspended Timber Striker Log (당목) ---
    # 3/4 Side Tie-Beams connecting rear posts to front posts (y=37..40)
    c.rect(6, 37, 11, 39, dwd[0])
    c.hline(6, 10, 38, brk[3])
    c.rect(34, 37, 41, 39, dwd[0])
    c.hline(35, 41, 38, brk[2])

    # Front pair of tall crimson posts (left x=4..7, right x=39..42, y=10..43)
    for side, fpx in (("L", 4), ("R", 39)):
        c.rect(fpx, 10, fpx + 3, 42, dwd[0])
        c.rect(fpx + 1, 10, fpx + 2, 41, brk[4] if side == "L" else brk[3])
        if side == "L":
            c.vline(fpx + 1, 11, 40, aka[5])
        # Carved 3/4 granite base plinth blocks (y=41..44)
        c.rect(fpx - 1, 41, fpx + 4, 44, stn[0])
        c.hline(fpx, fpx + 3, 41, stn[5] if side == "L" else stn[4])
        c.rect(fpx, 42, fpx + 3, 43, stn[2])

    # Twin Suspension Ropes & Horizontal Hardwood Striker Log (당목, x=28..45, y=11..30)
    # Rear/inner rope (x=32) and outer rope (x=38) hanging down to striker log
    for rx in (32, 38):
        c.vline(rx, 11, 26, kin[3])
        c.vline(rx, 12, 24, cha[7])
    # Cylindrical Hardwood Striker Beam aimed straight at the bell's lotus medallion (x=28..45, y=26..30)
    c.rect(28, 26, 45, 30, dwd[0])
    c.hline(29, 44, 27, flw[5])     # sunlit top cylinder edge
    c.hline(29, 44, 28, flw[3])
    c.hline(29, 44, 29, wod[2])
    # Brass striking cap at left tip (x=28..30) + rope harness iron bands at x=32, 38
    c.rect(28, 27, 29, 29, org[5])
    c.vline(30, 27, 29, cha[6])
    for bx in (32, 38):
        c.vline(bx, 26, 30, cha[5])
        c.px(bx, 27, org[4])

    return c


# ---------------------------------------------------------------------------
# 8. mu-w01-hal-table (4x2 = 64x32, Class A)
# 장로 회의용 흑단 긴 탁자·다기
# Long polished dark hardwood council table set with celadon teacups and brush scrolls.
# ---------------------------------------------------------------------------
def make_hal_table() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    crm = R["cream"]
    mos = R["moss"]
    tea = R["teal"]
    mid = R["midori"]
    red = R["red"]
    org = R["orange"]
    cha = R["cha"]
    kur = R["kuro"]
    ink = R["ink"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath long ebony council table
    c.rect(3, 27, 60, 29, asp[0])
    c.hline(6, 57, 30, asp[1])

    # --- 1) Broad 3/4 Polished Ebony Council Tabletop (x=2..61, y=5..17 -> 13px 3/4 top!) ---
    c.rect(2, 5, 61, 18, dwd[0])
    c.px(2, 5, None)
    c.px(61, 5, None)

    # Outer mitered ebony frame (y=6..16)
    c.rect(3, 6, 60, 16, dwd[3])
    c.hline(4, 54, 6, wod[4])       # top-left polished ebony rim
    c.vline(3, 6, 16, wod[4])
    c.vline(60, 6, 16, dwd[1])
    # Brass flush corner brackets
    for bx, by in [(3, 6), (4, 6), (59, 6), (60, 6), (3, 16), (4, 16), (59, 16), (60, 16)]:
        c.px(bx, by, cha[5])

    # Three recessed polished dark-rosewood floating tabletop panels (x=5..58, y=8..14)
    c.frame(5, 7, 58, 15, dwd[1])
    for px0, px1 in [(6, 21), (23, 40), (42, 57)]:
        c.rect(px0, 8, px1, 14, dwd[2])
        # Subtle diagonal polished hardwood sheen lines
        c.hline(px0 + 1, px0 + 6, 8, dwd[3])
        c.hline(px0 + 2, px0 + 8, 9, wod[2])
    c.vline(22, 7, 15, dwd[3])
    c.vline(41, 7, 15, dwd[3])

    # Crisp sunlit front tabletop edge molding (y=16..17)
    c.hline(3, 60, 16, wod[4])
    c.hline(4, 42, 16, wod[5])
    c.hline(3, 60, 17, dwd[0])

    # --- 2) Celadon Tea Service, Unrolled Sect Scroll, Inkstone & Brushes (y=4..15) ---
    # A) Central Bamboo Tea Tray & Plump Jade-Celadon Teapot (x=25..34, y=6..13)
    c.rect(25, 9, 34, 13, dwd[0])
    c.rect(26, 10, 33, 12, flw[2])
    c.hline(26, 32, 10, flw[3])
    # Celadon teapot on tray (x=28..32, y=7..12)
    c.rect(28, 8, 32, 11, mid[1])
    c.rect(29, 8, 31, 11, mos[4])
    c.px(29, 8, tea[5])             # celadon glaze highlight
    c.px(30, 7, cha[6])             # gold lid knob
    c.px(27, 9, mos[4])             # spout left
    c.px(33, 9, mos[3])             # loop handle right
    c.px(27, 6, whi[6])             # fragrant tea steam wisp!

    # B) Four Celadon Teacups at Elder Seating Positions (x=8, 20, 37, 50)
    for cup_x, cup_y in [(8, 11), (20, 12), (37, 12), (50, 11)]:
        c.rect(cup_x, cup_y, cup_x + 2, cup_y + 2, mid[1])
        c.px(cup_x, cup_y, tea[5])
        c.px(cup_x + 1, cup_y, org[4])      # warm amber oolong tea inside!
        c.px(cup_x + 1, cup_y + 1, mos[4])

    # C) Left Elder's Unrolled Xuan-Paper Martial Directive Scroll (x=12..18, y=8..14)
    c.vline(12, 8, 14, cha[6])      # left wooden scroll roller
    c.px(12, 8, tea[4])             # jade roller tip
    c.vline(18, 8, 14, cha[5])      # right wooden scroll roller
    c.px(18, 8, tea[4])
    c.rect(13, 9, 17, 13, crm[5])
    c.hline(13, 16, 9, whi[6])
    # Tiny vertical sumi-ink columns + red sect seal stamp
    c.vline(16, 10, 12, ink[1])
    c.vline(14, 10, 11, ink[2])
    c.px(14, 12, red[3])

    # D) Right Elder's Dark Slate Inkstone (벼루), Brush & Tied Scroll Pair (x=43..57, y=7..14)
    # Carved slate inkstone (x=43..47, y=9..13)
    c.rect(43, 9, 47, 13, kur[0])
    c.frame(43, 9, 47, 13, kur[3])
    c.rect(44, 10, 46, 12, ink[0])  # wet black sumi ink well
    c.px(44, 10, whi[5])            # wet ink glint
    # Bamboo calligraphy brush resting horizontally below inkstone (x=42..48, y=14)
    c.hline(43, 47, 14, flw[4])
    c.px(42, 14, ink[0])            # inked brush tip
    c.px(45, 14, tea[5])            # tiny jade brush-rest
    # Pair of tied rolled scrolls at right end (x=53..58, y=7..10)
    c.hline(53, 57, 8, ced[5])
    c.hline(54, 58, 9, ced[6])
    c.px(55, 8, red[3])             # crimson silk tie ribbon
    c.px(56, 9, red[3])
    c.px(53, 8, cha[6])
    c.px(58, 9, cha[6])

    # --- 3) Front Elevation: Carved Ebony Apron, Gilded Fretwork & Horse-Hoof Legs (y=18..28) ---
    # Recessed waist & carved cloud apron (y=18..21)
    c.rect(4, 18, 59, 21, dwd[1])
    c.hline(5, 58, 19, dwd[2])
    # Gilded fretwork accents along front apron
    for gx in (10, 11, 21, 31, 32, 42, 52, 53):
        c.px(gx, 20, cha[5] if gx > 32 else cha[6])
    c.px(31, 19, org[4])
    c.px(32, 19, org[4])

    # Rear legs visible in 3/4 depth (x=8..9 and x=54..55, y=22..26) + side box stretchers!
    c.rect(8, 22, 9, 26, dwd[1])
    c.rect(54, 22, 55, 26, dwd[1])
    c.hline(6, 19, 25, dwd[2])      # left stretcher rail
    c.hline(44, 57, 25, dwd[1])     # right stretcher rail

    # Four sculpted front Horse-Hoof Legs (마제족: x=4..6, 19..21, 42..44, 57..59, y=18..28)
    for idx, lx in enumerate((4, 19, 42, 57)):
        c.rect(lx, 18, lx + 2, 28, dwd[0])
        c.vline(lx + 1, 19, 27, dwd[3] if idx < 2 else dwd[2])
        if idx == 0:
            c.vline(lx, 19, 27, wod[3])
        # Inward-curved horse-hoof toe & brass pad at y=27..28
        c.px(lx + 1, 27, wod[4])
        c.px(lx + 1, 28, cha[5])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w01-hal-vase (2x3 = 32x48, Class A)
# 청화백자 대형 매화 장식 도자기 화병
# Tall blue-and-white porcelain hall vase on a carved stand holding plum blossoms.
# ---------------------------------------------------------------------------
def make_hal_vase() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    whi = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    nav = R["navy"]
    pnk = R["pink"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    cha = R["cha"]
    mid = R["midori"]
    asp = R["asphalt"]

    # Ground contact shadow beneath rosewood vase stand
    c.rect(6, 44, 25, 46, asp[0])
    c.hline(8, 23, 47, asp[1])

    # --- 1) Carved Five-Legged Rosewood Pedestal Stand (자단목 좌대, x=7..24, y=37..44) ---
    c.rect(8, 37, 23, 41, dwd[0])
    # 3/4 Top circular rosewood collar ring (y=37..39)
    c.hline(9, 22, 37, wod[4])
    c.hline(9, 18, 38, wod[5])
    c.hline(8, 23, 39, dwd[3])
    # Openwork carved apron & curved cabriole legs with floor gaps (y=40..44)
    c.hline(8, 23, 40, dwd[2])
    c.px(15, 40, cha[5])            # tiny brass inlay
    for lx in (8, 12, 19, 22):
        c.rect(lx, 41, lx + 1, 44, dwd[0])
        c.vline(lx, 41, 43, wod[3] if lx < 16 else dwd[2])

    # --- 2) Tall Blue-and-White Porcelain Baluster Vase (청화백자 화병, x=7..24, y=16..38) ---
    # Row-by-row sculptural baluster silhouette (cx = 15.5)
    # y=16..18: flared trumpet mouth; y=19..22: slender neck; y=23..29: broad shoulder; y=30..37: tapering foot
    half_widths = {
        16: 6, 17: 6, 18: 5,
        19: 4, 20: 4, 21: 4, 22: 5,
        23: 7, 24: 8, 25: 9, 26: 9, 27: 9, 28: 8, 29: 8,
        30: 7, 31: 7, 32: 6, 33: 6, 34: 5, 35: 5, 36: 6, 37: 6,
    }
    for y, hw in half_widths.items():
        x0 = 16 - hw
        x1 = 15 + hw
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, nav[0])  # crisp deep indigo-porcelain outline (non-black!)
            else:
                # Smooth 3D cylindrical porcelain glaze shading (top-left light)
                rel = (x - x0) / max(1, x1 - x0)
                if rel < 0.25:
                    col = whi[5]
                elif rel < 0.58:
                    col = whi[6]
                elif rel < 0.80:
                    col = cwh[4]
                else:
                    col = cwh[2]
                c.px(x, y, col)

    # 3/4 Elliptical Flared Porcelain Mouth Rim & Dark Interior Opening (y=16..18)
    c.hline(11, 20, 16, whi[6])
    c.hline(12, 19, 17, nav[1])     # dark hollow mouth interior where branches enter
    c.hline(11, 20, 18, whi[6])     # front porcelain mouth lip
    c.px(10, 17, whi[6])
    c.px(21, 17, cwh[4])

    # High-gloss white specular glaze streak along upper-left shoulder (x=9..11, y=23..28)
    for sy in range(23, 28):
        c.px(10, sy, whi[6])
    c.px(11, 23, whi[6])
    c.px(9, 25, whi[6])

    # --- 3) Classic Underglaze Cobalt-Blue Painting (청화백자 산수·운룡·연판문) ---
    # A) Cobalt key-fret band on rim/neck (y=19, 21) & Ruyi shoulder lappets (y=22..23)
    for x in range(13, 19):
        if x % 2 == 1:
            c.px(x, 19, blu[3])
            c.px(x, 21, blu[4])
    for x in (11, 13, 15, 17, 19, 20):
        c.px(x, 22, blu[3] if x < 18 else blu[2])
    for x in (10, 14, 18, 21):
        c.px(x, 23, blu[4] if x < 17 else blu[2])

    # B) Sweeping Cobalt-Blue Belly Motif (soaring cloud-waves, scholar rock & cobalt plum spray, y=25..33)
    cobalt_art = [
        (11, 26, blu[4]), (12, 25, blu[3]), (13, 25, blu[2]), (14, 26, blu[3]),
        (15, 26, blu[2]), (16, 25, blu[3]), (17, 24, blu[4]), (18, 25, blu[2]),
        (12, 28, blu[4]), (13, 27, blu[3]), (14, 28, blu[1]), (15, 27, blu[2]),
        (16, 28, blu[3]), (17, 29, blu[2]), (19, 27, blu[2]), (20, 28, blu[1]),
        (11, 30, blu[4]), (13, 30, blu[3]), (15, 29, blu[2]), (16, 30, blu[1]),
        (18, 30, blu[2]), (20, 29, blu[1]),
        (13, 32, blu[3]), (14, 31, blu[4]), (17, 32, blu[2]), (19, 31, blu[1]),
    ]
    for bx, by, bc in cobalt_art:
        c.px(bx, by, bc)

    # C) Cobalt Lotus-Petal Band & Foot Ring around lower vase (y=34..37)
    for x in range(12, 20):
        c.px(x, 35, blu[3] if x % 2 == 0 else blu[4])
        if x % 2 == 0:
            c.px(x, 34, blu[4])
    c.hline(11, 20, 37, blu[2])

    # --- 4) Gnarled Dark-Wood Plum Branches & Blooming Crimson/Pink Plum Blossoms (홍매화, y=1..17) ---
    # Gnarled literary-style crooked dark branches rising out of vase mouth (x=14..17, y=17)
    c.line(14, 17, 12, 11, dwd[1])
    c.line(12, 11, 7, 7, dwd[1])    # left sweeping lower bough
    c.line(12, 11, 14, 4, dwd[0])   # tall central-left arching crown bough
    c.line(14, 4, 10, 2, dwd[1])
    c.line(17, 17, 20, 11, dwd[0])  # right ascending bough
    c.line(20, 11, 26, 8, dwd[1])
    c.line(20, 11, 19, 5, dwd[1])
    # Subtle wood bark highlight pixels on upper-left of branches
    for wx, wy in [(13, 14), (11, 10), (9, 8), (13, 6), (19, 12), (22, 9)]:
        c.px(wx, wy, wod[3])

    # Helper to draw a crisp 5-petal East Asian plum blossom (매화꽃) with golden stamen core
    def blossom(bx: int, by: int, rich_red: bool = False) -> None:
        p_hi = red[4] if rich_red else pnk[5]
        p_lo = red[3] if rich_red else pnk[3]
        p_sh = mapl[2] if rich_red else pnk[2]
        c.px(bx, by - 1, p_hi)
        c.px(bx - 1, by, p_hi)
        c.px(bx + 1, by, p_lo)
        c.px(bx, by + 1, p_sh)
        c.px(bx, by, org[5] if rich_red else whi[6])  # stamen heart

    # Rich asymmetric clusters of blooming pink & crimson plum blossoms + unopened buds + jade shoots!
    blossom(6, 7, False)
    blossom(9, 10, True)
    blossom(10, 5, False)
    blossom(13, 2, True)
    blossom(16, 4, False)
    blossom(15, 9, True)
    blossom(20, 6, False)
    blossom(24, 8, True)
    blossom(26, 10, False)
    blossom(21, 12, True)

    # Unopened plum buds & tender spring leaf tips
    for bud_x, bud_y, bud_c in [
        (4, 6, pnk[4]), (8, 2, red[4]), (17, 2, pnk[5]), (27, 7, red[3]), (23, 5, pnk[4]),
        (8, 8, mid[5]), (15, 6, mid[4]), (22, 10, mid[5]), (11, 13, mid[4]),
    ]:
        c.px(bud_x, bud_y, bud_c)

    return c


# ---------------------------------------------------------------------------
# 10. mu-w01-hal-rug (4x2 = 64x32, Class C, decal)
# 용봉 자수 붉은 비단 대전 주단(바닥)
# Walkable ornate crimson-and-gold woven silk ceremonial hall carpet runner.
# ---------------------------------------------------------------------------
def make_hal_rug() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    mapl = R["maple"]
    red = R["red"]
    brk = R["brick"]
    aka = R["aka"]
    nav = R["navy"]
    blu = R["blue"]
    org = R["orange"]
    cha = R["cha"]
    tea = R["teal"]
    crm = R["cream"]
    whi = R["white"]

    # Class C flat walkable floor decal: NO external ground shadow!
    # --- 1) Knotted Golden-Cream Silk Fringe Ends on Left (x=1..3) & Right (x=60..62) ---
    for fy in range(3, 29):
        if fy % 4 == 1:
            continue  # crisp 1px gap between knotted silk tassel bundles
        col_a = cha[7] if fy % 2 == 0 else crm[5]
        col_b = cha[6] if fy % 2 == 0 else cha[5]
        # Left fringe
        c.px(1, fy, col_a)
        c.px(2, fy, col_b)
        c.px(3, fy, cha[5])
        # Right fringe
        c.px(60, fy, cha[5])
        c.px(61, fy, col_b)
        c.px(62, fy, col_a)

    # --- 2) Outer Woven Selvedge & Royal Navy-and-Gold Leiwen Fretwork Border (x=4..59, y=2..29) ---
    c.rect(4, 2, 59, 29, mapl[0])   # non-black dark maroon woven selvedge (#2e0e24)
    c.rect(5, 3, 58, 28, nav[1])    # deep royal-indigo brocade border ground

    # Continuous Golden Meander / Key-Fret Pattern along top (y=4) & bottom (y=27) borders
    for x in range(9, 55):
        m = (x - 9) % 4
        c.px(x, 4, cha[6] if m in (0, 1, 2) else blu[2])
        c.px(x, 3, cha[5] if m == 0 else nav[1])
        c.px(x, 27, cha[6] if m in (0, 1, 2) else blu[2])
        c.px(x, 28, cha[5] if m == 2 else nav[1])
    # Vertical golden fretwork along left (x=6) & right (x=57) borders
    for y in range(7, 25):
        m = (y - 7) % 4
        c.px(6, y, cha[6] if m in (0, 1, 2) else blu[2])
        c.px(57, y, cha[6] if m in (0, 1, 2) else blu[2])

    # Four Jade-and-Gold Corner Lotus Rosettes (x=5..8 / 55..58, y=3..6 / 25..28)
    for cx0, cy0 in [(5, 3), (55, 3), (5, 25), (55, 25)]:
        c.rect(cx0, cy0, cx0 + 3, cy0 + 3, org[4])
        c.px(cx0 + 1, cy0 + 1, tea[4])
        c.px(cx0 + 2, cy0 + 1, cha[7])
        c.px(cx0 + 1, cy0 + 2, cha[7])
        c.px(cx0 + 2, cy0 + 2, tea[5])

    # Inner double gold-brocade guard cord (x=8..55, y=6..25)
    c.frame(8, 6, 55, 25, cha[6])
    c.hline(9, 54, 6, cha[7])
    c.frame(9, 7, 54, 24, mapl[1])

    # --- 3) Rich Crimson Woven Silk Field with Subtle Damask Weave (x=10..53, y=8..23) ---
    c.rect(10, 8, 53, 23, red[1])
    for y in range(8, 24):
        for x in range(10, 54):
            # Subtle 1-step woven brocade silk twill texture (flat & walkable!)
            if (x + y) % 4 == 0:
                c.px(x, y, red[2])
            elif (x - y) % 6 == 0:
                c.px(x, y, mapl[2])

    # Four crimson-field corner Ruyi gold cloud scrolls
    for rx, ry, sx, sy in [(11, 9, 1, 1), (52, 9, -1, 1), (11, 22, 1, -1), (52, 22, -1, -1)]:
        c.px(rx, ry, cha[6])
        c.px(rx + sx, ry, org[4])
        c.px(rx, ry + sy, org[4])
        c.px(rx + 2 * sx, ry, cha[5])
        c.px(rx, ry + 2 * sy, cha[5])

    # --- 4) Central Flaming-Pearl Lotus Medallion (cx=31.5, cy=15.5) ---
    c.ellipse(31.5, 15.5, 4.2, 4.2, org[3])
    c.ellipse(31.5, 15.5, 3.2, 3.2, cha[7])
    c.rect(31, 15, 32, 16, tea[4])
    c.px(31, 15, whi[6])            # luminous pearl heart
    c.px(32, 16, tea[5])
    # Radiating flame & lotus petals around central pearl
    for px_p, py_p, pc in [
        (31, 10, org[5]), (32, 10, org[5]), (31, 21, org[4]), (32, 21, org[4]),
        (26, 15, org[5]), (26, 16, cha[6]), (37, 15, org[5]), (37, 16, cha[6]),
    ]:
        c.px(px_p, py_p, pc)

    # --- 5) Left Golden Coiled Imperial Dragon (금룡 자수, x=13..25, y=9..22) ---
    dragon_embroidery = [
        # Horned dragon head facing right toward the flaming pearl (x=21..25, y=10..14)
        (21, 10, cha[7]), (22, 10, org[5]), (23, 11, org[5]), (24, 11, cha[7]), (25, 12, org[4]),
        (22, 12, whi[6]), (23, 12, org[5]), (24, 13, org[4]), (22, 13, cha[6]),
        # Sinuous S-coiled golden dragon body & dorsal spines (x=14..22, y=12..21)
        (20, 12, org[5]), (19, 13, cha[7]), (18, 14, org[5]), (17, 15, org[4]),
        (18, 13, org[4]), (17, 14, cha[6]), (16, 15, cha[7]), (16, 16, org[5]),
        (17, 17, org[5]), (18, 18, cha[7]), (19, 18, org[4]), (20, 19, org[5]),
        (21, 19, cha[6]), (22, 18, org[4]), (23, 18, cha[7]),
        # Tail sweep & claws
        (15, 17, org[4]), (14, 18, cha[6]), (13, 19, org[5]), (14, 20, cha[5]),
        (21, 15, cha[7]), (22, 15, org[4]),  # upper front claw
        (19, 21, cha[7]), (20, 21, org[4]),  # lower claw
        # Auspicious turquoise-jade & coral cloud wisps around dragon
        (15, 11, tea[4]), (16, 11, cha[6]), (23, 21, tea[4]), (24, 20, aka[5]),
    ]
    for dx, dy, dc in dragon_embroidery:
        c.px(dx, dy, dc)

    # --- 6) Right Golden Soaring Imperial Phoenix (봉황 자수, x=38..50, y=9..22) ---
    phoenix_embroidery = [
        # Crested phoenix head facing left toward the flaming pearl (x=38..42, y=11..14)
        (41, 10, org[5]), (42, 10, cha[7]), (39, 11, cha[7]), (40, 11, org[5]),
        (38, 12, org[4]), (39, 12, whi[6]), (40, 12, org[5]), (40, 13, cha[6]),
        # Sweeping golden & vermilion-feathered spread wings (x=41..47, y=9..18)
        (43, 11, org[5]), (44, 10, cha[7]), (45, 10, org[4]), (46, 9, cha[6]),
        (42, 13, org[5]), (43, 13, cha[7]), (44, 12, red[4]), (45, 12, org[5]), (46, 11, cha[6]),
        (41, 15, org[4]), (42, 15, org[5]), (43, 14, cha[7]), (44, 15, red[4]), (45, 14, org[4]),
        (42, 17, cha[6]), (43, 16, org[5]),
        # Flowing triple phoenix tail plumes with jade ocelli eyes (x=45..50, y=15..21)
        (45, 16, cha[7]), (46, 17, org[5]), (47, 18, tea[4]), (48, 19, cha[7]), (49, 20, org[4]),
        (46, 15, org[4]), (47, 15, cha[6]), (48, 16, tea[5]), (49, 16, org[5]), (50, 17, cha[6]),
        (44, 18, org[4]), (45, 19, cha[6]), (46, 20, org[5]), (47, 21, cha[5]),
        # Auspicious cloud wisps
        (39, 19, aka[5]), (40, 20, cha[6]), (49, 12, tea[4]),
    ]
    for px_f, py_f, pc in phoenix_embroidery:
        c.px(px_f, py_f, pc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w01-hal-throne", 3, 3, "Class A", make_hal_throne),
    ("mu-w01-hal-scrn", 4, 3, "Class A", make_hal_scrn),
    ("mu-w01-hal-cens", 2, 3, "Class A", make_hal_cens),
    ("mu-w01-hal-altar", 4, 3, "Class A", make_hal_altar),
    ("mu-w01-hal-banner", 2, 3, "Class A", make_hal_banner),
    ("mu-w01-hal-drum", 3, 3, "Class A", make_hal_drum),
    ("mu-w01-hal-bell", 3, 3, "Class A", make_hal_bell),
    ("mu-w01-hal-table", 4, 2, "Class A", make_hal_table),
    ("mu-w01-hal-vase", 2, 3, "Class A", make_hal_vase),
    ("mu-w01-hal-rug", 4, 2, "Class C (decal)", make_hal_rug),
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
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu01_sect_hall_dojo_courtyard - Batch mu01_b01 Grand Sect Hall & Throne (4x QA + 1x | murim-wuxia.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 28, 38, 255), outline=(76, 66, 86, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(58, 54, 70, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(108, 96, 118, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 40, 54, 255), outline=(104, 94, 118, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
