#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM02 batch gm02_b03.

Slug: gm02_crypt_cathedral_cemetery / Batch: gm02_b03
Title: 지하묘지 대리석 석관·뱀파이어 관·납골 벽감·철창문 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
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
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_pointed_arch(c: Canvas, cx: int, y_top: int, y_bot: int, half_w: int, fill_col: RGBA, rim_col: RGBA | None = None) -> None:
    arch_h = max(3, (y_bot - y_top) // 2)
    for y in range(y_top, y_bot + 1):
        if y < y_top + arch_h:
            t = (y - y_top) / max(1, arch_h)
            hw = int(round(half_w * math.sin(t * math.pi * 0.5)))
        else:
            hw = half_w
        c.hline(cx - hw, cx + hw, y, fill_col)
        if rim_col is not None:
            c.px(cx - hw, y, rim_col)
            c.px(cx + hw, y, rim_col)
    if rim_col is not None:
        c.px(cx, y_top, rim_col)


def draw_warm_flame(c: Canvas, x: int, y_tip: int, big: bool = False) -> None:
    org = R["orange"]
    wh = R["white"]
    if big:
        c.px(x, y_tip, org[3])
        c.hline(x - 1, x + 1, y_tip + 1, org[4])
        c.hline(x - 1, x + 1, y_tip + 2, org[5])
        c.px(x, y_tip + 2, wh[6])
        c.hline(x - 2, x + 2, y_tip + 3, org[3])
        c.hline(x - 1, x + 1, y_tip + 3, org[5])
        c.px(x, y_tip + 3, wh[6])
    else:
        c.px(x, y_tip, org[4])
        c.px(x, y_tip + 1, org[5])
        c.px(x, y_tip + 2, wh[6])


# ---------------------------------------------------------------------------
# 1. gm-w02-crp-cof (3x2 = 48x32, Class B)
# Hexagonal carved ebony gothic coffin with half-ajar lid revealing plush crimson silk lining.
# ---------------------------------------------------------------------------
def make_crp_cof() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    rd = R["red"]
    mp = R["maple"]
    sl = R["steel"]
    wh = R["white"]
    ch = R["cha"]
    ink = R["kuro"][0]

    # Lower hexagonal carved ebony coffin box:
    # 3/4 Top plane of open coffin box: head at left (x=4), widest shoulders at x=14, foot at right (x=41)
    box_top = [(4, 10), (14, 6), (40, 8), (41, 15), (14, 18), (4, 15)]
    # Front elevation of coffin sides dropping 8px down from front edges (y=15..26)
    c.poly([(4, 15), (14, 18), (14, 26), (4, 23)], dw[2])
    c.poly([(14, 18), (41, 15), (41, 23), (14, 26)], dw[1])
    c.line(4, 23, 14, 26, dw[0])
    c.line(14, 26, 41, 23, dw[0])
    # Carved ebony panel trim & gilded brass swing handles along front elevation
    c.line(6, 18, 13, 20, wd[3])
    c.line(16, 20, 39, 18, dw[3])
    for hx, hy in ((9, 20), (22, 21), (34, 20)):
        c.hline(hx - 1, hx + 1, hy, ch[6])
        c.px(hx, hy + 1, ch[4])

    # Ebony coffin top rim
    c.poly(box_top, wd[3])
    c.line(4, 10, 14, 6, wd[4])
    c.line(14, 6, 40, 8, wd[4])

    # Plush Tufted Crimson Silk Interior Lining & Vampire Head Pillow inside open head half!
    inner_lining = [(6, 11), (14, 8), (38, 9), (39, 14), (14, 16), (6, 14)]
    c.poly(inner_lining, mp[2])
    # Puffed crimson silk pillow at head (left x=7..14, y=9..14)
    c.rect(7, 10, 13, 14, rd[3])
    c.hline(8, 12, 10, rd[4])
    c.px(10, 12, mp[1])  # Tuft dimple
    c.px(9, 11, rd[5])
    # Pleated silk folds in torso area before ajar lid
    for px_pos in (16, 19, 22):
        c.vline(px_pos, 9, 15, rd[3] if px_pos % 2 == 0 else mp[1])

    # Half-Ajar Hexagonal Carved Ebony Lid shifted forward-right (x=15..44, y=10..22)
    lid_top = [(15, 13), (23, 10), (43, 12), (44, 18), (23, 21), (15, 18)]
    # Lid 2px thickness lip
    c.poly([(15, 18), (23, 21), (44, 18), (44, 20), (23, 23), (15, 20)], dw[0])
    c.poly(lid_top, dw[2])
    c.line(15, 13, 23, 10, wd[4])
    c.line(23, 10, 43, 12, wd[3])
    c.line(15, 18, 23, 21, wd[2])
    # Raised bevel panel & Gleaming Silver Crucifix inlaid on coffin lid!
    c.hline(20, 38, 15, wh[5])
    c.hline(20, 38, 16, sl[4])
    c.vline(25, 12, 19, wh[6])
    c.vline(26, 12, 19, sl[4])
    c.px(25, 15, wh[6])

    c.outline_silhouette(ink)
    c.shadow_under(5, 43, 27, 28, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w02-crp-sar (4x2 = 64x32, Class B)
# Weathered limestone tomb sarcophagus topped with a sleeping armored knight effigy.
# ---------------------------------------------------------------------------
def make_crp_sar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    cw = R["coolwhite"]
    sl = R["steel"]
    ms = R["moss"]
    ink = R["kuro"][0]

    # Stepped mossy limestone plinth base (y=24..28)
    c.rect(4, 25, 59, 28, st[1])
    c.hline(5, 58, 24, st[4])
    # Moss creeping along base plinth
    for mx in (7, 8, 9, 22, 23, 45, 46, 47, 54):
        c.px(mx, 26, ms[2])
        c.px(mx + 1, 27, ms[1])

    # Carved Gothic Tomb Chest front elevation (x=6..57, y=14..24)
    c.rect(6, 14, 57, 24, st[2])
    c.vline(6, 14, 24, st[4])
    c.vline(57, 14, 24, st[0])
    # Five recessed Gothic shield-arch niches across front of sarcophagus
    for nx in (11, 21, 31, 41, 51):
        draw_pointed_arch(c, nx, 16, 23, 3, st[0], st[3])
        # Tiny carved stone shield inside each niche
        c.rect(nx - 1, 18, nx + 1, 21, st[3])
        c.px(nx, 22, st[2])
        c.px(nx, 19, st[5])

    # Heavy overhanging 3/4 Sarcophagus Lid Slab (x=5..58, y=7..14)
    c.rect(5, 7, 58, 13, st[4])
    c.hline(5, 58, 7, st[5])
    c.hline(5, 58, 13, st[3])
    c.hline(5, 58, 14, st[0])

    # Sculpted Recumbent Armored Knight Effigy sleeping atop lid (x=8..55, y=4..12)
    # Stone funerary pillow under head (left x=8..14, y=6..12)
    c.rect(8, 6, 14, 12, st[3])
    c.hline(8, 14, 6, st[5])
    # Knight's visored Great-Helm (x=10..16, y=4..11)
    c.chamfer_rect(10, 4, 16, 11, 2, st[5])
    c.hline(11, 15, 4, cw[5])
    c.vline(13, 5, 10, st[1])  # Visor slit cross
    c.hline(11, 15, 7, st[1])
    # Armored pauldrons, breastplate & folded gauntlets clasping longsword down torso (x=17..48)
    c.rect(17, 5, 34, 11, st[5])
    c.hline(17, 34, 5, cw[5])
    c.hline(17, 34, 11, st[2])
    # Folded gauntleted hands at chest (x=21..25, y=7..9)
    c.rect(21, 6, 25, 10, cw[4])
    # Longsword pommel, crossguard & blade resting down center of effigy (x=20..49, y=8)
    c.vline(26, 5, 11, sl[6])  # Crossguard
    c.hline(20, 48, 8, cw[5])  # Blade ridge
    c.hline(27, 47, 9, st[2])
    # Armored tassets, greaves & vertical sabaton boots at right foot (x=35..54)
    c.rect(35, 6, 50, 10, st[4])
    c.hline(35, 50, 6, st[5])
    for jx in (39, 45):
        c.vline(jx, 6, 10, st[2])
    # Pointed sabaton feet pointing upward at right end (x=51..54, y=4..11)
    c.rect(51, 4, 53, 10, st[5])
    c.px(52, 3, cw[5])
    # Weathered moss patches on stone slab
    c.px(16, 12, ms[3])
    c.px(43, 12, ms[2])

    c.outline_silhouette(ink)
    c.shadow_under(5, 58, 29, 30, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w02-crp-opn (4x2 = 64x32, Class B)
# Cracked heavy stone sarcophagus with lid shoved aside venting faint cool blue mist.
# ---------------------------------------------------------------------------
def make_crp_opn() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    fl = R["flagstone"]
    gl = R["glass"]
    bl = R["blue"]
    ms = R["moss"]
    ink = R["kuro"][0]

    # Ancient cracked stone sarcophagus base chest (x=4..52, y=7..26)
    c.rect(4, 24, 53, 27, fl[1])
    c.rect(5, 12, 52, 24, fl[2])
    c.vline(5, 12, 24, st[4])
    # Jagged structural crack splitting front stone wall
    c.line(18, 13, 21, 19, fl[0])
    c.line(21, 19, 19, 25, fl[0])
    c.px(22, 19, st[4])
    # Recessed gothic panels on exposed left half of chest
    for nx in (10, 16, 25):
        c.rect(nx - 2, 15, nx + 1, 22, fl[0])
        c.px(nx - 1, 15, st[3])

    # 3/4 Open Top Rim of Sarcophagus & Pitch-Dark Crypt Interior Cavity (x=5..52, y=6..13)
    c.rect(5, 6, 52, 13, st[4])
    c.hline(5, 52, 6, st[5])
    c.rect(7, 8, 50, 11, ink)  # Deep dark tomb interior
    # Eerie glowing blue mist pooling inside the open cavity
    c.hline(9, 28, 9, bl[2])
    c.hline(11, 24, 10, gl[3])

    # Heavy Carved Stone Lid Shoved Diagonally Askew forward-right (x=19..59, y=10..25)
    lid_pts = [(19, 12), (57, 9), (59, 17), (21, 20)]
    # Lid thick front edge (3px thick heavy slab)
    c.poly([(21, 20), (59, 17), (59, 20), (21, 23)], fl[1])
    c.poly([(19, 12), (21, 20), (21, 23), (19, 15)], fl[2])
    c.poly(lid_pts, st[3])
    c.line(19, 12, 57, 9, st[5])
    # Carved cross relief & crack on displaced lid
    c.line(26, 15, 52, 13, st[5])
    c.line(33, 12, 34, 18, st[5])
    c.line(45, 10, 47, 17, fl[0])  # Crack across lid
    c.px(50, 16, ms[2])

    c.outline_silhouette(ink)
    c.shadow_under(5, 59, 28, 29, R["ink"][1])

    # Faint cool pale-blue/cyan spectral mist venting upward from open left gap AFTER outlining!
    mist_pixels = [
        (11, 9, gl[5]), (12, 8, gl[6]), (13, 7, gl[5]), (12, 5, gl[4]), (10, 4, bl[4]), (11, 2, gl[3]),
        (16, 9, gl[4]), (17, 7, gl[5]), (16, 6, gl[6]), (18, 4, gl[4]), (17, 3, bl[4]),
        (22, 8, gl[5]), (23, 6, gl[4]), (25, 5, gl[5]), (24, 3, gl[3]),
        (9, 7, bl[3]), (14, 10, gl[6]), (20, 10, gl[5]),
    ]
    for mx, my, mcol in mist_pixels:
        c.px(mx, my, mcol)

    return c


# ---------------------------------------------------------------------------
# 4. gm-w02-crp-nch (3x3 = 48x48, Class A)
# Arched stone catacomb wall alcove holding dusty funerary urns, skulls, and melted candles.
# ---------------------------------------------------------------------------
def make_crp_nch() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    fl = R["flagstone"]
    cm = R["cream"]
    cw = R["coolwhite"]
    ink = R["kuro"][0]

    # Heavy ashlar stone catacomb wall block with 3/4 top coping & projecting sill
    c.rect(4, 6, 43, 43, fl[2])
    # 3/4 Top stone wall ledge (y=3..7)
    c.rect(3, 3, 44, 6, st[4])
    c.hline(3, 44, 3, st[5])
    c.hline(3, 44, 6, fl[1])
    # Masonry mortar joints on outer stone piers
    for my in (14, 22, 30, 37):
        c.hline(4, 9, my, fl[0])
        c.hline(38, 43, my, fl[0])

    # Deep pointed-arch recessed alcove cavity (cx=23.5, y=9..39, half_w=14)
    draw_pointed_arch(c, 23, 9, 39, 14, ink, st[4])
    draw_pointed_arch(c, 24, 9, 39, 14, ink, fl[1])
    # Inner stone thickness bevel on left side of arch (3/4 depth!)
    c.vline(10, 19, 39, fl[1])
    c.vline(11, 20, 39, fl[0])

    # Mid-height stone shelf dividing upper skull ossuary & lower urn niche (y=24..26)
    c.rect(10, 24, 37, 26, st[3])
    c.hline(10, 37, 24, st[4])

    # Upper Shelf: Three bleached human skulls resting in shadow
    for sx in (15, 22, 30):
        c.rect(sx - 1, 19, sx + 2, 22, cm[4])
        c.hline(sx, sx + 1, 18, cm[5])
        c.hline(sx, sx + 1, 23, cm[3])  # Jaw/teeth
        c.px(sx - 1, 21, ink)  # Left eye socket
        c.px(sx + 1, 21, ink)  # Right eye socket
    # Cobweb threads in upper arch apex
    c.line(23, 10, 16, 17, cw[2])
    c.line(24, 11, 31, 17, cw[2])
    c.hline(19, 28, 14, cw[3])

    # Projecting 3/4 Stone Sill Ledge at base (y=39..44)
    c.rect(3, 39, 44, 41, st[4])
    c.hline(3, 44, 39, st[5])
    c.rect(4, 42, 43, 44, fl[1])

    # Lower Niche: Dusty Marble Funerary Urn (left x=13..19), Skull (center x=23..26), & Melted Candles (right)
    # Funerary urn
    c.rect(14, 33, 18, 38, st[3])
    c.vline(14, 33, 38, st[5])
    c.hline(13, 19, 34, st[4])
    c.hline(15, 17, 31, st[5])
    c.px(16, 30, st[6])
    # Lower skull
    c.rect(22, 34, 25, 37, cm[4])
    c.hline(23, 24, 33, cm[5])
    c.px(23, 36, ink)
    c.px(25, 36, ink)
    c.hline(23, 24, 38, cm[3])

    # Melted ivory wax candles with wax drips cascading over front stone sill!
    c.rect(31, 33, 32, 38, cm[5])
    c.vline(34, 35, 38, cm[4])
    # Melted wax drips hanging down front sill face
    c.vline(31, 39, 42, cm[5])
    c.vline(32, 39, 41, cm[4])
    c.vline(34, 39, 43, cm[5])

    c.outline_silhouette(ink)
    c.shadow_under(4, 43, 45, 46, R["ink"][1])

    # Warm flickering candle flames drawn AFTER outlining!
    draw_warm_flame(c, 31, 30, big=False)
    draw_warm_flame(c, 34, 32, big=False)
    return c


# ---------------------------------------------------------------------------
# 5. gm-w02-crp-gat (3x4 = 48x64, Class A)
# Tall pointed-arch rusted wrought-iron crypt portcullis gate padlocked with heavy chain.
# ---------------------------------------------------------------------------
def make_crp_gat() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    sl = R["steel"]
    ch = R["cha"]
    ink = kr[0]

    # Stone threshold slab at base (3/4 depth)
    c.rect(4, 56, 43, 60, fl[2])
    c.hline(4, 43, 56, st[4])

    # Massive pointed-arch stone portal frame & jamb piers (x=4..43, y=3..56)
    draw_pointed_arch(c, 23, 3, 56, 19, fl[2], st[4])
    draw_pointed_arch(c, 24, 3, 56, 19, fl[2], fl[1])
    # Carve out open archway interior (transparent background through iron bars!)
    arch_h = 22
    for y in range(9, 56):
        if y < 9 + arch_h:
            t = (y - 9) / arch_h
            hw = int(round(13 * math.sin(t * math.pi * 0.5)))
        else:
            hw = 13
        for x in range(24 - hw, 24 + hw):
            c.px(x, y, None)

    # Stone voussoir block lines & 3/4 pier caps on left/right stone columns
    for py in (22, 30, 38, 46):
        c.hline(4, 10, py, fl[0])
        c.hline(37, 43, py, fl[0])
    for px0 in (3, 37):
        c.rect(px0, 20, px0 + 7, 22, st[4])
        c.hline(px0, px0 + 7, 20, st[5])

    # Rusted Wrought-Iron Portcullis Bars inside open archway (x=12..35, y=10..55)
    for bx in (13, 17, 21, 23, 24, 26, 30, 34):
        # Compute top y within pointed arch
        dist = abs(bx - 23.5) / 13.5
        y_start = 10 + int(round(dist * dist * 16))
        c.vline(bx, y_start, 54, kr[2])
        # Metallic highlight + patches of brown-orange rust
        c.vline(bx, y_start + 2, 48, sl[3] if bx % 2 == 0 else kr[3])
        for ry in range(y_start + 5, 52, 9):
            c.px(bx, ry, ch[3])
            c.px(bx, ry + 1, ch[4])
        # Spiked portcullis teeth hovering 1px above stone threshold
        c.px(bx, 55, sl[4])

    # Horizontal riveted portcullis crossbars
    for hy in (24, 36, 48):
        c.hline(12, 35, hy, kr[2])
        c.hline(12, 35, hy - 1, ch[3] if hy == 36 else sl[3])
        for rx in (13, 17, 21, 26, 30, 34):
            c.px(rx, hy, sl[5])

    # Heavy Steel Chain & Padlock binding the double central gate bars (x=19..28, y=34..42)
    c.line(18, 35, 29, 39, sl[5])
    c.line(18, 39, 29, 35, sl[4])
    c.rect(22, 38, 25, 42, ch[5])
    c.hline(22, 25, 38, ch[7])
    c.px(23, 40, ink)  # Keyhole

    c.outline_silhouette(ink)
    c.shadow_under(4, 43, 61, 62, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w02-crp-brz (2x3 = 32x48, Class A)
# Spiked black-iron crypt brazier burning eerie pale-cyan ghostly spectral flames.
# ---------------------------------------------------------------------------
def make_crp_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    sl = R["steel"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]
    wh = R["white"]
    ink = kr[0]

    # Clawed wrought-iron tripod legs & lower stretcher ring (y=28..44)
    c.line(12, 28, 6, 43, kr[2])
    c.line(12, 29, 7, 43, sl[4])
    c.line(19, 28, 25, 43, kr[2])
    c.vline(15, 29, 44, sl[3])
    c.vline(16, 29, 44, kr[1])
    c.hline(9, 22, 36, kr[3])
    # Clawed feet pads
    for fx in (5, 15, 25):
        c.hline(fx, fx + 1, 44, sl[4])

    # Wide 3/4 Spiked Black-Iron Fire Bowl (x=5..26, y=18..29)
    c.chamfer_rect(6, 20, 25, 28, 3, kr[2])
    c.hline(9, 22, 28, kr[1])
    c.vline(7, 21, 25, sl[4])
    # 3/4 Oval Bowl Rim & glowing spectral coal bed (y=17..22)
    c.ellipse(15.5, 19.5, 10.5, 3.5, sl[4])
    c.ellipse(15.5, 19.5, 8.8, 2.3, tl[1])
    # Jagged gothic iron spikes ringing the brazier rim
    for sx in (5, 9, 13, 18, 22, 26):
        c.vline(sx, 15, 18, sl[5] if sx < 16 else kr[3])
        c.px(sx, 14, wh[5] if sx < 16 else sl[4])

    c.outline_silhouette(ink)
    c.shadow_under(6, 25, 45, 46, R["ink"][1])

    # Eerie Pale-Cyan & Sapphire Ghostly Spectral Flames drawn AFTER outlining!
    # Glowing cyan coal bed
    c.hline(10, 21, 19, tl[4])
    c.hline(12, 19, 20, gl[6])
    # Dancing spectral flame tongues rising to y=4
    spectral_rows = [
        (18, 10, 21, bl[3], tl[4], gl[6]),
        (17, 10, 21, tl[3], gl[5], wh[6]),
        (16, 11, 20, bl[4], gl[5], wh[6]),
        (15, 11, 20, tl[3], tl[5], wh[6]),
        (14, 12, 19, bl[4], gl[5], gl[6]),
        (13, 12, 19, tl[3], tl[5], wh[6]),
        (12, 13, 18, bl[4], gl[5], gl[6]),
        (11, 13, 18, tl[4], gl[6], wh[6]),
        (10, 14, 17, bl[4], tl[5], gl[6]),
        (9, 14, 17, tl[3], gl[5], gl[6]),
        (8, 14, 16, bl[4], tl[5], None),
        (7, 15, 16, tl[4], gl[6], None),
        (6, 15, 15, gl[5], None, None),
        (5, 16, 16, tl[4], None, None),
    ]
    for fy, x0, x1, outer_c, mid_c, core_c in spectral_rows:
        c.hline(x0, x1, fy, outer_c)
        if mid_c is not None and x1 - x0 >= 2:
            c.hline(x0 + 1, x1 - 1, fy, mid_c)
        if core_c is not None and x1 - x0 >= 4:
            c.hline(x0 + 2, x1 - 2, fy, core_c)
    # Detached floating ghost-wisp sparks on left & right
    c.px(9, 13, tl[4])
    c.px(10, 11, gl[6])
    c.px(22, 12, bl[4])
    c.px(21, 9, tl[5])
    c.px(13, 4, gl[5])

    return c


# ---------------------------------------------------------------------------
# 7. gm-w02-crp-urn (2x2 = 32x32, Class B)
# Carved grey-marble funerary urn draped in delicate cobwebs and wilted black roses.
# ---------------------------------------------------------------------------
def make_crp_urn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    cw = R["coolwhite"]
    wh = R["white"]
    mp = R["maple"]
    ms = R["moss"]
    ink = R["kuro"][0]

    # Square grey-marble plinth base (3/4 top + front y=23..28)
    c.rect(8, 25, 23, 28, st[2])
    c.rect(9, 23, 22, 25, st[4])
    c.hline(9, 22, 23, st[5])

    # Fluted marble amphora body & slender stem (y=9..23)
    c.rect(13, 20, 18, 23, st[3])
    c.chamfer_rect(10, 10, 21, 20, 3, st[3])
    c.vline(11, 12, 18, st[5])
    c.vline(13, 11, 19, cw[4])
    c.vline(16, 11, 19, st[4])
    c.vline(19, 12, 18, st[1])
    # Scrolled marble handles flanking shoulders (x=7..9 and x=22..24, y=10..16)
    c.frame(7, 10, 10, 15, st[4])
    c.px(8, 12, None)
    c.px(8, 13, None)
    c.frame(21, 10, 24, 15, st[2])
    c.px(23, 12, None)
    c.px(23, 13, None)

    # 3/4 Conical Marble Lid & Acorn Finial (y=3..10)
    c.ellipse(15.5, 9.5, 5.5, 2.0, st[5])
    c.poly([(11, 9), (15.5, 5), (20, 9)], st[4])
    c.line(11, 9, 15, 5, cw[5])
    c.vline(15, 3, 5, wh[5])
    c.px(16, 4, st[3])

    # Wilted black-crimson roses & dried stems resting across plinth & shoulder
    for rx, ry in ((10, 23), (13, 24), (18, 11)):
        c.rect(rx, ry, rx + 1, ry + 1, mp[0])
        c.px(rx, ry, mp[2])
        c.px(rx + 2, ry + 1, ms[1])

    c.outline_silhouette(ink)
    c.shadow_under(8, 23, 29, 30, R["ink"][1])

    # Delicate pale-silver cobweb strands stretched from handle to plinth AFTER outlining
    c.line(7, 15, 9, 23, cw[3])
    c.line(8, 15, 11, 22, cw[2])
    c.px(8, 19, cw[4])
    c.line(24, 15, 22, 23, cw[2])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w02-crp-plt (4x3 = 64x48, Class B)
# Tiered dark-slate crypt dais edged with four tall iron corner candlesticks.
# ---------------------------------------------------------------------------
def make_crp_plt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    pv = R["pavement"]
    kr = R["kuro"]
    sl = R["steel"]
    cm = R["cream"]
    ink = kr[0]

    # Tier 1 (Lowest widest dark-slate step: top plane y=24..39, riser y=40..43)
    c.rect(4, 24, 59, 39, pv[2])
    c.hline(4, 59, 24, pv[4])
    c.vline(4, 24, 39, pv[3])
    c.rect(4, 40, 59, 43, pv[0])
    c.hline(4, 59, 40, pv[3])

    # Tier 2 (Middle slate step: top plane y=19..34, riser y=35..38)
    c.rect(9, 19, 54, 34, pv[2])
    c.hline(9, 54, 19, pv[4])
    c.rect(9, 35, 54, 38, pv[1])
    c.hline(9, 54, 35, pv[3])

    # Tier 3 (Upper polished dark-slate catafalque slab: top plane y=15..29, riser y=30..33)
    c.rect(14, 15, 49, 29, pv[3])
    c.hline(14, 49, 15, pv[5])
    c.vline(14, 15, 29, pv[4])
    c.rect(14, 30, 49, 33, pv[1])
    c.hline(14, 49, 30, pv[4])
    # Subtle ashlar slab grid & silver border inlay on top dais surface
    c.frame(16, 17, 47, 27, pv[4])
    for jx in (26, 37):
        c.vline(jx, 16, 28, pv[2])

    # Four Tall Wrought-Iron Corner Candlesticks (2 rear at y_base=24, 2 front at y_base=39)
    posts = [
        (7, 25),   # Rear-left
        (56, 25),  # Rear-right
        (7, 39),   # Front-left
        (56, 39),  # Front-right
    ]
    for px_pos, py_base in posts:
        # Iron tripod foot
        c.hline(px_pos - 2, px_pos + 2, py_base, kr[2])
        c.px(px_pos - 1, py_base - 1, sl[4])
        c.px(px_pos + 1, py_base - 1, kr[3])
        # Tall iron shaft (14px tall)
        c.vline(px_pos, py_base - 13, py_base - 1, sl[4])
        c.vline(px_pos + 1, py_base - 13, py_base - 1, kr[2])
        c.hline(px_pos - 1, px_pos + 2, py_base - 13, sl[5])  # Drip pan
        # White wax pillar candle (4px)
        c.rect(px_pos, py_base - 17, px_pos + 1, py_base - 14, cm[5])

    c.outline_silhouette(ink)
    c.shadow_under(4, 59, 44, 45, R["ink"][1])

    # Four warm flickering flames drawn AFTER outlining!
    for px_pos, py_base in posts:
        draw_warm_flame(c, px_pos, py_base - 20, big=False)
    return c


# ---------------------------------------------------------------------------
# 9. gm-w02-crp-dor (3x4 = 48x64, Class A)
# Heavy carved granite crypt vault door embossed with winged hourglass and iron rings.
# ---------------------------------------------------------------------------
def make_crp_dor() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    sl = R["steel"]
    ink = kr[0]

    # Heavy granite threshold step (3/4 top ledge + front riser y=56..60)
    c.rect(4, 56, 43, 60, fl[1])
    c.hline(4, 43, 56, st[4])

    # Massive Carved Granite Portal Jambs & 3/4 Projecting Cornice Lintel (x=4..43, y=3..56)
    c.rect(5, 11, 42, 56, fl[2])
    # 3/4 Triangular & Stepped Cornice Pediment Top (y=3..11)
    c.poly([(4, 9), (23.5, 2), (43, 9)], st[3])
    c.line(4, 9, 23, 2, st[5])
    c.rect(3, 9, 44, 12, st[4])
    c.hline(3, 44, 9, st[6])
    c.hline(3, 44, 12, fl[0])

    # Rusticated granite block joints on left & right jamb piers
    for jy in range(18, 55, 7):
        c.hline(5, 10, jy, fl[0])
        c.hline(5, 10, jy + 1, st[4])
        c.hline(37, 42, jy, fl[0])
        c.hline(37, 42, jy + 1, st[3])

    # Deeply recessed Double Monolithic Granite Vault Door Slabs (x=11..36, y=13..55)
    c.rect(11, 13, 36, 55, fl[1])
    c.frame(11, 13, 36, 55, fl[0])
    # Central vertical seam splitting the heavy twin stone slabs (below relief panel)
    c.vline(23, 32, 55, ink)
    c.vline(24, 32, 55, st[3])
    # Upper arched relief tympanum panel (x=13..34, y=15..31)
    c.rect(13, 15, 34, 31, fl[0])
    c.frame(13, 15, 34, 31, st[3])

    # Embossed Memento Mori Winged Hourglass Relief (cx=23..24, y=18..28)
    # Stone Hourglass frame & sand bulbs
    c.hline(21, 26, 19, st[5])
    c.hline(21, 26, 27, st[4])
    c.poly([(22, 20), (25, 20), (23.5, 23)], st[5])
    c.poly([(23.5, 23), (25, 26), (22, 26)], st[4])
    c.px(23, 23, st[6])
    # Outstretched sculpted stone wings flanking the hourglass (x=15..20 and x=27..32)
    c.poly([(21, 23), (15, 19), (15, 23), (19, 26)], st[5])
    c.line(16, 22, 20, 24, fl[2])
    c.poly([(26, 23), (32, 19), (32, 23), (28, 26)], st[4])
    c.line(31, 22, 27, 24, fl[1])

    # Lower recessed panels & Two Heavy Forged-Iron Pull Rings (x=17, 30, y=38..44)
    c.frame(14, 34, 21, 52, st[2])
    c.frame(26, 34, 33, 52, st[2])
    for rx in (17, 29):
        c.rect(rx, 38, rx + 1, 39, sl[5])  # Iron boss mount
        c.frame(rx - 1, 40, rx + 2, 43, kr[2])
        c.hline(rx - 1, rx + 1, 40, sl[5])

    c.outline_silhouette(ink)
    c.shadow_under(4, 43, 61, 62, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w02-crp-lnt (2x3 = 32x48, Class A)
# Gnarled black-iron catacomb torch stand burning flickering amber oil flame.
# ---------------------------------------------------------------------------
def make_crp_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    ch = R["cha"]
    ink = kr[0]

    # Heavy flanged stone-and-iron anchor foot (y=39..44)
    c.chamfer_rect(9, 41, 22, 44, 2, st[2])
    c.hline(11, 20, 41, st[4])
    c.rect(12, 38, 19, 41, kr[2])
    c.hline(12, 19, 38, sl[4])

    # Gnarled twisted wrought-iron pillar shaft (x=14..17, y=18..38)
    for y in range(18, 38):
        twist = (y // 2) % 2
        c.px(14 + twist, y, sl[4])
        c.px(15 + twist, y, kr[3])
        c.px(16 - twist, y, kr[1])
    # Hanging iron catacomb chain loops draped from mid-collar (y=21..28)
    c.hline(12, 19, 21, sl[5])
    c.line(12, 22, 10, 26, sl[3])
    c.line(10, 26, 13, 28, kr[3])
    c.line(19, 22, 21, 26, kr[3])
    c.line(21, 26, 18, 28, kr[2])

    # 3/4 Flared Wrought-Iron Cresset Basket Cage (x=10..21, y=12..18)
    c.poly([(10, 13), (21, 13), (18, 18), (13, 18)], kr[2])
    c.hline(10, 21, 13, sl[5])
    # Vertical cage ribs & glowing pitch coals visible between ribs
    for rx in (11, 14, 17, 20):
        c.vline(rx, 12, 17, sl[4] if rx < 16 else kr[2])
    for cx_pos in (12, 13, 15, 16, 18, 19):
        c.px(cx_pos, 14, ch[6])
        c.px(cx_pos, 15, R["orange"][3])

    c.outline_silhouette(ink)
    c.shadow_under(9, 22, 45, 46, R["ink"][1])

    # Tall flickering amber-gold oil flame & rising ember sparks drawn AFTER outlining!
    draw_warm_flame(c, 15, 7, big=True)
    c.px(16, 6, R["orange"][4])
    c.px(14, 5, R["orange"][3])
    c.px(17, 4, R["orange"][4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w02-crp-cof", 3, 2, "B", make_crp_cof),
    ("gm-w02-crp-sar", 4, 2, "B", make_crp_sar),
    ("gm-w02-crp-opn", 4, 2, "B", make_crp_opn),
    ("gm-w02-crp-nch", 3, 3, "A", make_crp_nch),
    ("gm-w02-crp-gat", 3, 4, "A", make_crp_gat),
    ("gm-w02-crp-brz", 2, 3, "A", make_crp_brz),
    ("gm-w02-crp-urn", 2, 2, "B", make_crp_urn),
    ("gm-w02-crp-plt", 4, 3, "B", make_crp_plt),
    ("gm-w02-crp-dor", 3, 4, "A", make_crp_dor),
    ("gm-w02-crp-lnt", 2, 3, "A", make_crp_lnt),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 368, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM02 Gothic Manor - Batch gm02_b03 Crypt Coffins, Knight Sarcophagus & Spectral Brazier (4x QA | gothic-manor.json)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 32, 45, 255),
            outline=(68, 78, 98, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 116, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 44, 58, 255), outline=(110, 122, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(234, 240, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(168, 180, 200, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("gm02_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
