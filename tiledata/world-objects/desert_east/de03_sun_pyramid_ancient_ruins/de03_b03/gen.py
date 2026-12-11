#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE03 batch de03_b03.

Slug: de03_sun_pyramid_ancient_ruins / Batch: de03_b03
Title: 파라오 황금 석관·카노푸스 단지·미라 붕대·부장품 보물 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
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


def draw_sandstone_plinth(c: Canvas, x0: int, y0: int, x1: int, y1: int, top_h: int = 5) -> None:
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    c.rect(x0, y0, x1, y0 + top_h - 1, cr[4])
    c.hline(x0, x1 - 1, y0, cr[5])
    c.vline(x0, y0, y0 + top_h - 1, cr[5])
    c.hline(x0, x1, y0 + top_h - 1, cr[6])
    fy0 = y0 + top_h
    if fy0 <= y1:
        c.hline(x0, x1, fy0, cd[2])
    if fy0 + 1 <= y1:
        for y in range(fy0 + 1, y1 + 1):
            for x in range(x0, x1 + 1):
                if x <= x0 + 1:
                    col = cr[4]
                elif x >= x1 - 1:
                    col = cd[2]
                else:
                    col = cr[3] if y < y1 - 1 else cd[3]
                c.px(x, y, col)
        c.hline(x0, x1, y1, ch[2])


# ---------------------------------------------------------------------------
# 1. de-w03-tmb-sar (3x2 = 48x32, Class B)
# Gleaming gilded-and-cobalt striped pharaoh sarcophagus resting atop a stepped stone bier.
# ---------------------------------------------------------------------------
def make_tmb_sar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    rd = R["red"]
    ink = R["ink"]

    # Stepped sandstone tomb bier base (x=3..44, y=19..28, 4px 3/4 top deck)
    draw_sandstone_plinth(c, 3, 19, 44, 28, top_h=4)
    c.rect(7, 24, 40, 26, cd[4])

    # Anthropoid Gilded & Cobalt-Lapis Pharaoh Sarcophagus lying horizontally (x=6..42, y=5..22)
    # Head Nemes hood on left (x=6..16), broad shoulders (x=16..24), tapering legs (x=25..38), upturned foot-box (x=39..42)
    # 1) Lower golden coffin trough front elevation (y=14..21)
    for x in range(6, 43):
        bot_y = 21
        top_f = 14 if x < 39 else 12
        for y in range(top_f, bot_y + 1):
            if y == top_f:
                col = og[3]
            elif (x % 3 == 0) and 8 <= x <= 37:
                col = bl[2]  # vertical cobalt inlay bands along coffin side
            else:
                col = yl[3] if y < 20 else og[2]
            c.px(x, y, col)

    # 2) Sculpted 3/4 Domed Lid Top Plane (y=6..14)
    for x in range(6, 43):
        if x <= 15:
            # Wide Nemes headdress crown & wings (y=6..14)
            y0, y1 = (6, 14) if x >= 8 else (7, 13)
            for y in range(y0, y1 + 1):
                col = yl[5] if (x % 2 == 0) else bl[3]
                if y >= 13:
                    col = yl[4] if (x % 2 == 0) else bl[2]
                c.px(x, y, col)
        elif x <= 23:
            # Broad pectoral collar & crossed royal arms (y=6..14)
            for y in range(6, 15):
                if x <= 19:
                    col = tl[4] if ((x + y) % 2 == 0) else yl[4]
                else:
                    col = yl[4] if y < 12 else og[4]
                c.px(x, y, col)
        elif x <= 38:
            # Tapered mummiform body lid (y=7..13) with central gold glyph column & cobalt stripes
            y0 = 7 if x < 33 else 8
            for y in range(y0, 14):
                if y in (10, 11):
                    col = yl[5]
                elif x % 3 == 0:
                    col = bl[3] if y < 10 else nv[2]
                else:
                    col = yl[4] if y < 11 else yl[3]
                c.px(x, y, col)
        else:
            # Upturned gilded foot-case at right end (x=39..42, y=5..13)
            for y in range(5, 14):
                col = yl[5] if (x <= 40 and y <= 9) else (yl[4] if x < 42 else og[3])
                c.px(x, y, col)

    # Sculpted upward-gazing Golden Pharaoh Face on head end (x=10..15, y=8..12)
    c.rect(10, 8, 14, 12, yl[5])
    c.px(11, 9, nv[1])   # kohl eye
    c.px(11, 11, nv[1])  # kohl eye
    c.hline(12, 13, 10, og[4])  # nose ridge
    # Jutting braided lapis ceremonial beard pointing upward at chin (x=15, y=5..7)
    c.vline(15, 5, 7, bl[3])
    c.px(15, 5, yl[4])
    # Crossed crook & flail across chest (x=19..24, y=8..13)
    c.line(19, 8, 24, 13, rd[4])
    c.line(19, 13, 24, 8, tl[5])

    c.outline_silhouette(ch[1], 1, 3, 46, 29)
    c.shadow_under(4, 45, 29, 30, ink[0])

    # Specular gold, winged Nut turquoise inlays & bier glyphs AFTER outlining
    c.px(9, 10, rd[4])  # brow uraeus
    c.px(10, 8, cr[6])
    c.px(39, 5, cr[6])
    # Winged turquoise Nut across mid-lid (x=27..30)
    c.vline(28, 8, 13, tl[5])
    c.vline(29, 8, 13, rd[4])
    for gx in range(10, 39, 5):
        c.px(gx, 25, yl[4])
        c.px(gx + 1, 25, tl[4])
    return c


# ---------------------------------------------------------------------------
# 2. de-w03-tmb-opn (3x2 = 48x32, Class B)
# Heavy carved limestone sarcophagus pushed half-open revealing dusty linen wrappings.
# ---------------------------------------------------------------------------
def make_tmb_opn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    tl = R["teal"]
    ink = R["ink"]

    # Main carved limestone sarcophagus trough box (x=3..38, y=5..24)
    # 3/4 rim top plane (y=5..15) with thick 2px carved stone walls
    c.rect(3, 5, 38, 15, cr[5])
    c.frame(3, 5, 38, 15, cr[4])
    c.hline(3, 38, 15, cr[6])
    # Deep shadowed interior burial trough cavity (x=6..35, y=7..13)
    c.rect(6, 7, 35, 13, ink[0])
    c.hline(6, 35, 7, ch[1])
    c.vline(6, 7, 13, ch[1])

    # Dusty wrapped Mummy silhouette & loose linen bandage strips inside cavity (x=8..31, y=8..13)
    # Mummy head & shoulders wrapped in crisscross aged linen
    c.ellipse(11.0, 10.5, 3.0, 2.3, cr[4])
    c.rect(14, 9, 27, 12, sw[4])
    for bx in range(10, 27, 2):
        c.vline(bx, 9, 12, cr[5] if (bx % 4 == 2) else sw[3])
    # Front elevation of limestone sarcophagus trough (x=3..38, y=16..24)
    c.hline(3, 38, 16, cd[2])
    c.rect(3, 17, 38, 24, cr[3])
    c.vline(3, 16, 24, cr[4])
    c.hline(3, 38, 24, cd[3])
    # Recessed carved limestone panel & cracks on visible left front face
    c.frame(6, 18, 19, 22, cd[3])
    c.line(13, 16, 15, 21, cd[2])

    # Trailing dusty linen bandage ribbon spilling out over front-left sarcophagus rim! (x=9..12, y=14..23)
    c.poly([(9, 13), (12, 13), (11, 22), (8, 21)], cr[5])
    c.line(10, 14, 9, 21, sw[4])

    # Heavy Carved Limestone Lid pushed half-open forward-right (x=18..45, y=11..27)
    # Cast shadow of shifted lid onto lower front of trough
    c.rect(17, 16, 38, 24, ch[2])
    # 6px 3/4 top lid surface (x=18..45, y=11..17) with carved central ridge & cartouche
    c.chamfer_rect(18, 11, 45, 18, 1, cr[4])
    c.rect(19, 11, 44, 16, cr[5])
    c.hline(19, 44, 17, cr[6])
    # Carved raised pharaoh relief ridge along shifted lid top
    c.rect(22, 13, 41, 15, sw[4])
    c.hline(23, 40, 13, cr[6])
    # Front vertical thickness of stone lid + lower resting edge (y=18..26)
    c.hline(18, 45, 18, cd[2])
    c.rect(18, 19, 45, 25, cd[5])
    c.hline(18, 45, 25, ch[2])
    # Desert sand dust drifted at right base of shifted lid
    c.poly([(36, 26), (42, 23), (46, 26)], cd[5])

    c.outline_silhouette(ch[1], 1, 3, 46, 28)
    c.shadow_under(4, 38, 25, 26, ink[0])
    c.shadow_under(19, 46, 27, 28, ink[0])

    # Glinting turquoise scarab amulet tucked in mummy wrappings + faded lid glyphs AFTER outlining
    c.px(16, 10, tl[5])
    c.px(17, 10, yl[5])
    for gx in (25, 29, 33, 37):
        c.px(gx, 14, cd[3])
        c.px(gx + 1, 14, yl[3])
    c.hline(8, 11, 20, tl[3])
    return c


# ---------------------------------------------------------------------------
# 3. de-w03-tmb-can (3x2 = 48x32, Class B)
# Low gilded shrine chest displaying four animal-headed alabaster canopic funerary jars.
# ---------------------------------------------------------------------------
def make_tmb_can() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    kn = R["kinari"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    kr = R["kuro"]
    st = R["stone"]
    ink = R["ink"]

    # Low gilded shrine sled-stand (x=4..43, y=18..28, 5px 3/4 top deck y=18..22)
    c.hline(2, 45, 28, cd[3])  # cedar sled runners
    c.px(2, 27, yl[4])
    c.px(45, 27, yl[4])
    c.rect(5, 18, 42, 22, yl[4])
    c.hline(5, 41, 18, yl[5])
    c.rect(7, 19, 40, 21, cd[4])  # recessed tray bed
    c.hline(5, 42, 22, yl[5])
    # Polychrome gilded & turquoise front frieze (y=23..27)
    c.rect(5, 23, 42, 27, og[3])
    c.rect(7, 24, 40, 26, tl[3])
    for divider_x in (15, 23, 32):
        c.vline(divider_x, 23, 27, yl[4])

    # Four Alabaster Canopic Jars of the Four Sons of Horus (cx = 10, 19, 28, 37)
    jar_centers = [10, 19, 28, 37]
    for cx_j in jar_centers:
        # Plump cream-alabaster jar body (y=11..20, tapering slightly to foot)
        for y in range(11, 21):
            hw = 3 if (12 <= y <= 18) else 2
            for x in range(cx_j - hw, cx_j + hw + 1):
                if x == cx_j - hw:
                    col = cr[6]
                elif x <= cx_j:
                    col = cr[5]
                elif x < cx_j + hw:
                    col = kn[3]
                else:
                    col = cr[2]
                c.px(x, y, col)
        # Gold neck collar ring (y=10..11)
        c.hline(cx_j - 2, cx_j + 2, 11, yl[4])

    # Stopper 1 (cx=10): Imsety — Human head wearing striped blue & gold Nemes wig (y=5..10)
    c.rect(8, 6, 12, 10, bl[3])
    c.hline(9, 11, 5, yl[5])
    c.hline(8, 12, 8, yl[4])
    c.rect(9, 7, 11, 9, cr[5])

    # Stopper 2 (cx=19): Hapi — Sacred Baboon head with heavy muzzle & stone mane (y=5..10)
    c.ellipse(19.0, 7.8, 3.0, 2.6, st[3])
    c.rect(18, 6, 20, 9, st[5])
    c.rect(18, 8, 21, 10, kn[3])

    # Stopper 3 (cx=28): Duamutef — Sleek Black-Basalt Jackal head with tall pointed ears (y=3..10)
    c.vline(26, 3, 7, kr[4])
    c.vline(30, 3, 7, kr[2])
    c.rect(26, 6, 30, 10, kr[3])
    c.hline(27, 29, 6, kr[5])
    c.rect(27, 8, 29, 10, kr[4])

    # Stopper 4 (cx=37): Qebehsenuef — Golden & Sandstone Falcon head with hooked beak (y=5..10)
    c.ellipse(37.0, 7.8, 2.8, 2.5, tl[3])
    c.rect(36, 6, 38, 9, cr[5])
    c.hline(36, 38, 5, yl[5])
    c.px(37, 8, yl[4])
    c.px(37, 9, kr[1])

    c.outline_silhouette(ch[1], 1, 2, 46, 29)
    c.shadow_under(4, 44, 29, 30, ink[0])

    # Crisp incised glyph ticks on each alabaster jar & glowing stopper eyes AFTER outlining
    for cx_j in jar_centers:
        c.px(cx_j, 14, yl[4])
        c.px(cx_j, 16, tl[4])
        c.px(cx_j, 18, yl[3])
    c.px(27, 7, yl[5])  # jackal gold eye
    c.px(10, 25, yl[5])
    c.px(19, 25, yl[5])
    c.px(28, 25, yl[5])
    c.px(37, 25, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. de-w03-tmb-msk (2x3 = 32x48, Class A)
# Padded dark-wood pedestal showcasing an iconic gleaming gold-and-blue pharaoh burial mask.
# ---------------------------------------------------------------------------
def make_tmb_msk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    rd = R["red"]
    ink = R["ink"]

    # Dark ebony & gilded museum/tomb pedestal (x=6..25, y=24..44)
    # Stepped ebony base (x=5..26, y=39..44)
    c.rect(5, 39, 26, 41, dw[4])
    c.hline(5, 26, 39, yl[4])
    c.rect(5, 42, 26, 44, dw[2])
    # Pedestal shaft (x=8..23, y=28..39) inlaid with golden cartouche frame
    c.rect(8, 28, 23, 39, dw[2])
    c.vline(8, 28, 39, dw[4])
    c.vline(23, 28, 39, dw[1])
    c.frame(11, 30, 20, 37, yl[3])
    # 5px 3/4 Crimson Velvet Padded Display Cushion Top (x=6..25, y=23..27)
    c.chamfer_rect(6, 23, 25, 27, 1, rd[3])
    c.rect(7, 23, 24, 25, rd[4])
    c.hline(6, 25, 27, yl[4])  # gold trim braid around cushion base

    # Iconic Tutankhamun Solid-Gold & Lapis Lazuli Pharaoh Burial Mask (x=5..26, y=4..25)
    # Wide flared Nemes headdress silhouette with 3/4 rounded crown top (y=4..22)
    c.poly([(10, 4), (21, 4), (26, 11), (24, 22), (7, 22), (5, 11)], yl[4])
    # Alternating gleaming gold and deep lapis-blue horizontal Nemes stripes
    for ny in range(5, 23):
        is_blue = (ny % 3 == 0)
        for nx in range(5, 27):
            if c.get_alpha(nx, ny) == 255:
                if is_blue:
                    col = bl[3] if nx < 17 else nv[2]
                else:
                    col = yl[5] if (nx < 16 and ny < 15) else (yl[4] if nx < 20 else og[4])
                c.px(nx, ny, col)

    # Turquoise & gold beaded pectoral collar apron at lower mask base (x=9..22, y=19..23)
    c.ellipse(15.5, 20.5, 6.5, 2.5, yl[4])
    c.ellipse(15.5, 20.5, 5.0, 1.8, tl[4])

    # Radiant Solid-Gold Pharaoh Face (x=11..20, y=9..19)
    c.chamfer_rect(11, 9, 20, 19, 2, yl[4])
    c.rect(12, 10, 17, 18, yl[5])
    c.vline(19, 10, 18, og[4])
    # Lapis-blue eyebrows, kohl-lined eyes, sculpted gold nose & serene lips
    c.hline(12, 14, 11, bl[2])
    c.hline(17, 19, 11, bl[2])
    c.hline(12, 14, 13, nv[1])
    c.hline(17, 19, 13, nv[1])
    c.px(13, 13, cr[6])
    c.px(18, 13, cr[5])
    c.vline(15, 13, 15, yl[5])
    c.vline(16, 13, 15, og[4])
    c.hline(14, 17, 17, og[3])

    # Braided lapis-and-gold ceremonial beard resting forward on crimson cushion (x=15..16, y=19..25)
    for by in range(19, 26):
        c.px(15, by, bl[3] if (by % 2 == 0) else yl[5])
        c.px(16, by, nv[2] if (by % 2 == 0) else yl[4])

    c.outline_silhouette(dw[0], 3, 2, 28, 45)
    c.shadow_under(6, 27, 45, 46, ink[0])

    # Twin Wadjet Cobra & Nekhbet Vulture brow emblems + pedestal gold glyphs AFTER outlining
    c.vline(15, 5, 8, yl[5])
    c.px(14, 6, rd[4])
    c.vline(17, 5, 8, tl[5])
    c.px(12, 5, cr[6])
    # Pedestal Ankh emblem
    c.px(15, 32, yl[5])
    c.hline(14, 17, 33, yl[4])
    c.vline(15, 33, 35, tl[4])
    return c


# ---------------------------------------------------------------------------
# 5. de-w03-tmb-chr (4x2 = 64x32, Class B)
# Antique gilded two-wheeled pharaoh burial chariot dusted with desert sand.
# ---------------------------------------------------------------------------
def make_tmb_chr() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    cd = R["cedar"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    rd = R["red"]
    ink = R["ink"]

    # Low weathered sandstone display plinth dusted with sand (x=5..58, y=22..28, 4px 3/4 top)
    draw_sandstone_plinth(c, 5, 22, 58, 28, top_h=4)

    # Rear 6-spoked gilded wheel in 3/4 depth offset (higher & darker: cx=26, cy=15, r=6)
    c.ellipse_ring(26.0, 15.0, 6.0, 5.5, og[2])
    c.line(26, 10, 26, 20, og[2])
    c.line(21, 13, 31, 17, og[2])
    c.line(21, 17, 31, 13, og[2])

    # Swept gilded cedar draft pole & double horse yoke extending right on stone prop (x=31..56)
    c.vline(49, 17, 23, cd[3])  # stone/wood yoke support post on plinth
    c.thick_line(30, 19, 54, 13, 1, yl[4])
    c.line(30, 18, 54, 12, yl[5])
    # Double curved golden horse yoke & solar falcon finial at front-right (x=50..57, y=9..17)
    c.line(51, 10, 55, 17, yl[4])
    c.line(52, 10, 56, 17, og[3])
    c.rect(53, 9, 55, 11, yl[5])
    c.px(54, 8, rd[4])

    # Curved D-shaped Gilded Pharaoh Chariot Cab facing right (x=12..33, y=5..20)
    # 3/4 open interior cab wall & wooden floor (visible inside the D-curve!)
    c.ellipse(22.5, 9.0, 9.5, 3.5, dw[2])
    c.ellipse_ring(22.5, 8.5, 9.8, 3.6, yl[5])  # 3/4 top curved golden handrail!
    # Embossed gold, turquoise & crimson cab side panel (x=13..32, y=9..19)
    for y in range(9, 20):
        lx = 13 if y < 17 else 15
        rx = 32 if y < 17 else 30
        for x in range(lx, rx + 1):
            if y in (9, 10):
                col = yl[5]
            elif 12 <= y <= 15 and 17 <= x <= 29:
                col = tl[4] if ((x + y) % 3 == 0) else (rd[3] if x == 24 else yl[4])
            else:
                col = yl[4] if x < 26 else og[3]
            c.px(x, y, col)

    # Diagonal golden arrow quiver strapped to cab flank (x=10..16, y=6..16)
    c.thick_line(15, 16, 11, 8, 1, rd[3])
    c.line(10, 6, 11, 8, cr[6])  # white arrow fletchings
    c.line(12, 5, 12, 8, yl[5])

    # Front 6-spoked Gleaming Golden Chariot Wheel (cx=21.0, cy=18.5, r=6.8)
    c.ellipse_ring(21.0, 18.5, 6.8, 6.5, dw[2])
    c.ellipse_ring(21.0, 18.5, 6.0, 5.8, yl[4])
    # 6 crisp golden spokes + hubcap
    c.vline(21, 13, 24, yl[5])
    c.line(16, 16, 26, 21, yl[4])
    c.line(16, 21, 26, 16, yl[5])
    c.ellipse(21.0, 18.5, 2.0, 1.8, yl[5])
    c.px(21, 18, tl[4])

    # Windblown desert sand dusted across plinth base & wheel rim
    c.poly([(6, 28), (13, 24), (20, 28)], cd[5])
    c.poly([(41, 28), (48, 25), (56, 28)], cd[5])

    c.outline_silhouette(ch[1], 3, 3, 60, 29)
    c.shadow_under(6, 59, 29, 30, ink[0])

    # Specular solar gold glints AFTER outlining
    c.px(20, 6, cr[6])
    c.px(28, 13, yl[5])
    c.px(54, 9, cr[6])
    return c


# ---------------------------------------------------------------------------
# 6. de-w03-tmb-bot (4x2 = 64x32, Class B)
# Ceremonial carved cedar-and-gold solar funerary barque model resting on stone chocks.
# ---------------------------------------------------------------------------
def make_tmb_bot() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    ink = R["ink"]

    # Twin carved sandstone cradle chocks supporting hull (x=15..23 & x=40..48, y=20..28)
    draw_sandstone_plinth(c, 15, 21, 23, 28, top_h=3)
    draw_sandstone_plinth(c, 40, 21, 48, 28, top_h=3)

    # Central Gilded & Turquoise Solar Canopy Cabin Shrine on deck (x=24..39, y=6..15)
    # 3px 3/4 flat gilded canopy roof (y=6..8)
    c.rect(23, 6, 40, 8, yl[5])
    c.hline(23, 40, 8, og[4])
    # Slender golden lotus pillars & cobalt/crimson shrine curtains (y=9..15)
    c.rect(25, 9, 38, 15, bl[2])
    c.rect(29, 10, 34, 15, rd[3])
    for px_col in (25, 29, 34, 38):
        c.vline(px_col, 9, 15, yl[4])
    c.hline(26, 37, 9, tl[4])

    # Graceful Crescent-curved Lebanon Cedar & Gold Barque Hull (x=6..57, y=5..22)
    for x in range(8, 56):
        nx = (x - 31.5) / 24.0  # -1..1
        curve = int(round((nx * nx) * 6.5))
        deck_y = 16 - curve
        keel_y = 21 - int(round((nx * nx) * 4.5))
        # 3px 3/4 open wooden deck top plane visible along gunwale!
        for dy in range(deck_y - 2, deck_y + 1):
            c.px(x, dy, cd[5] if dy < deck_y else yl[4])
        # Planked cedar hull elevation
        for y in range(deck_y + 1, keel_y + 1):
            if y == keel_y:
                col = wd[2]
            elif (x + y) % 5 == 0:
                col = wd[4]
            else:
                col = cd[3] if nx > 0.3 else cd[4]
            c.px(x, y, col)

    # High Sweeping Papyrus-Lotus Golden Stern (left x=3..10, y=3..12) & Solar Falcon Prow (right x=53..60, y=3..12)
    # Left incurving golden lotus stern finial
    c.thick_line(9, 11, 5, 5, 1, yl[4])
    c.ellipse(5.5, 4.5, 2.4, 2.0, yl[5])
    c.px(6, 4, tl[4])
    # Right high splayed golden papyrus-sun prow
    c.thick_line(54, 11, 58, 5, 1, yl[4])
    c.poly([(56, 6), (60, 3), (60, 7)], yl[5])
    c.px(58, 4, rd[4])

    # Twin long ceremonial steering oars trailing from aft quarter (x=9..20, y=13..26)
    c.line(17, 14, 8, 25, yl[4])
    c.line(18, 14, 9, 25, og[3])
    c.poly([(7, 25), (10, 23), (9, 27), (6, 26)], yl[5])  # golden lotus oar blade

    c.outline_silhouette(ch[1], 1, 1, 62, 29)
    c.shadow_under(15, 24, 29, 30, ink[0])
    c.shadow_under(40, 49, 29, 30, ink[0])

    # Eye of Horus painted on bow + gleaming gold shrine emblem AFTER outlining
    c.hline(48, 50, 14, tl[5])
    c.px(49, 15, yl[5])
    c.rect(31, 11, 32, 12, yl[5])
    c.px(25, 6, cr[6])
    return c


# ---------------------------------------------------------------------------
# 7. de-w03-tmb-chs (3x2 = 48x32, Class B)
# Polychrome gold-and-turquoise tomb shrine chest topped with a crouching jackal lid.
# ---------------------------------------------------------------------------
def make_tmb_chs() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    dw = R["darkwood"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    ink = R["ink"]

    # Gilded cedar carrying poles extending horizontally past chest base (x=3..44, y=25..26)
    c.rect(3, 25, 44, 26, dw[3])
    c.hline(3, 44, 25, yl[3])
    c.rect(3, 25, 5, 26, yl[5])
    c.rect(42, 25, 44, 26, yl[4])

    # Polychrome Gold & Turquoise Pylon-Shaped Shrine Chest (x=9..38, y=12..27)
    # 5px 3/4 flat gilded & turquoise-framed lid top plane (y=12..16)
    c.rect(9, 12, 38, 16, yl[4])
    c.hline(9, 37, 12, yl[5])
    c.rect(11, 13, 36, 15, tl[3])
    c.hline(9, 38, 16, yl[5])
    # Cavetto cornice shadow & front polychrome recessed panels (y=17..27)
    c.hline(9, 38, 17, og[3])
    c.rect(10, 18, 37, 27, yl[4])
    # Four turquoise & lapis niche panels alternating with Djed & Ankh seals
    for idx, px0 in enumerate((12, 18, 25, 31)):
        c.rect(px0, 19, px0 + 4, 25, tl[3] if (idx % 2 == 0) else bl[2])
    # Central bronze seal knobs bound with red-ochre Ankh cord (x=22..25, y=20..23)
    c.rect(22, 20, 25, 22, rd[4])

    # Sleek Crouching Black-Basalt Anubis Jackal Guardian atop the 3/4 Lid! (x=14..34, y=2..14)
    # Outstretched front jackal paws extending rightward on lid (x=28..35, y=11..14)
    c.rect(27, 12, 35, 14, kr[4])
    c.hline(28, 34, 12, kr[5])
    # Recumbent sleek dark-basalt jackal body & haunches (x=15..28, y=8..14)
    c.chamfer_rect(15, 8, 28, 14, 2, kr[2])
    c.rect(16, 8, 26, 10, kr[4])  # 3/4 sunlit jackal back plane
    # Trailing jackal tail hanging slightly down left edge of lid (x=12..15, y=11..16)
    c.line(15, 11, 12, 15, kr[2])
    c.line(15, 12, 13, 16, kr[3])
    # Golden & crimson ceremonial collar around jackal neck (x=26..29, y=8..11)
    c.line(26, 8, 28, 11, yl[5])
    c.line(27, 8, 29, 11, rd[4])
    # Alert jackal head & tall pointed ears facing right (x=26..34, y=2..9)
    c.poly([(26, 6), (27, 2), (28, 6)], kr[4])
    c.poly([(28, 6), (29, 2), (30, 6)], kr[3])
    c.rect(27, 5, 31, 9, kr[3])
    c.hline(27, 30, 5, kr[5])
    c.rect(31, 6, 34, 8, kr[4])  # projecting jackal snout

    c.outline_silhouette(dw[0], 1, 1, 46, 28)
    c.shadow_under(9, 39, 28, 29, ink[0])

    # Glowing Anubis golden eye & Ankh seals on chest panels AFTER outlining
    c.px(30, 6, yl[5])
    for ax in (14, 20, 27, 33):
        c.px(ax, 20, yl[5])
        c.hline(ax - 1, ax + 1, 21, yl[4])
        c.vline(ax, 21, 24, yl[5])
    c.px(23, 21, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w03-tmb-urn (2x2 = 32x32, Class B)
# Cluster of translucent cream alabaster funerary urns banded in gold leaf.
# ---------------------------------------------------------------------------
def make_tmb_urn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    kn = R["kinari"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    ink = R["ink"]

    # 1) Tall slender rear-left Alabaster Amphora (cx=11, y=4..25)
    for y in range(7, 25):
        t = (y - 7) / 17.0
        hw = int(round(2.5 + math.sin(t * math.pi) * 2.8))
        for x in range(11 - hw, 11 + hw + 1):
            if x <= 10:
                col = cr[6] if x == 11 - hw + 1 else cr[5]
            elif x <= 12:
                col = kn[4] if (y % 4 == 0) else cr[4]  # natural alabaster banding!
            else:
                col = kn[2]
            c.px(x, y, col)
    # 3/4 gold-rimmed mouth & royal lapis wax seal stopper (cx=11, y=4..7)
    c.ellipse(11.0, 6.5, 3.4, 1.5, yl[4])
    c.ellipse(11.0, 5.2, 2.2, 1.3, bl[3])
    c.hline(9, 13, 12, yl[4])
    c.hline(9, 13, 13, tl[4])

    # 2) Plump wide-bellied front-right Alabaster Lotus Urn (cx=20, y=9..27)
    for y in range(11, 28):
        t = (y - 11) / 16.0
        hw = int(round(3.5 + math.sin(t * math.pi * 0.9) * 3.8))
        for x in range(20 - hw, 20 + hw + 1):
            nx = (x - 20.0) / max(hw, 1)
            if 16 <= y <= 18:
                # Gleaming gold-leaf & turquoise lotus band around belly
                if y in (16, 18):
                    col = yl[5] if nx < 0.1 else yl[3]
                else:
                    col = tl[5] if (x % 2 == 0 and nx < 0.3) else tl[3]
            else:
                if nx < -0.35:
                    col = cr[6]
                elif nx < 0.25:
                    col = kn[4] if ((y // 3) % 2 == 0) else cr[5]
                else:
                    col = cr[3] if nx < 0.65 else kn[2]
            c.px(x, y, col)
    # 3/4 elliptical golden disc lid & finial atop plump urn (cx=20, cy=10.5)
    c.ellipse(20.0, 10.8, 4.8, 2.0, og[3])
    c.ellipse(20.0, 10.2, 4.4, 1.8, yl[5])
    c.rect(19, 8, 21, 9, yl[5])

    # 3) Small front-left sealed unguent jar with crimson cord seal (cx=8, y=17..28)
    for y in range(19, 29):
        hw = 3 if 21 <= y <= 26 else 2
        for x in range(8 - hw, 8 + hw + 1):
            col = cr[6] if x < 8 else (cr[4] if x <= 9 else kn[2])
            c.px(x, y, col)
    c.hline(6, 10, 18, yl[5])
    c.rect(7, 17, 9, 18, rd[4])
    c.hline(6, 10, 23, yl[4])

    c.outline_silhouette(ch[1], 3, 2, 29, 29)
    c.shadow_under(6, 27, 29, 30, ink[0])

    # Specular alabaster & gold leaf highlights AFTER outlining
    c.px(10, 5, bl[5])
    c.px(19, 8, cr[6])
    c.px(8, 17, rd[5])
    return c


# ---------------------------------------------------------------------------
# 9. de-w03-tmb-shb (3x2 = 48x32, Class B)
# Stepped sandstone tomb shelf lined with rows of turquoise glazed shabti servant figurines.
# ---------------------------------------------------------------------------
def make_tmb_shb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    ink = R["ink"]

    # Two-tier stepped sandstone tomb display shelf (x=4..43, y=10..28)
    # Upper shelf tier (x=5..42, y=10..18, 4px 3/4 top ledge y=10..13)
    draw_sandstone_plinth(c, 5, 10, 42, 18, top_h=4)
    # Lower forward shelf tier (x=4..43, y=17..28, 4px 3/4 top ledge y=17..20)
    draw_sandstone_plinth(c, 4, 17, 43, 28, top_h=4)

    def draw_shabti(cx_s: int, base_y: int) -> None:
        """Sculpt a cute crisp turquoise-faience mummiform Ushabti figurine standing 9px tall."""
        # Contact shadow on shelf top
        c.hline(cx_s - 2, cx_s + 2, base_y, cd[3])
        # Tapered mummiform body (base_y - 5 .. base_y)
        c.rect(cx_s - 1, base_y - 5, cx_s + 1, base_y - 1, tl[3])
        c.vline(cx_s - 1, base_y - 5, base_y - 1, tl[5])
        c.vline(cx_s + 1, base_y - 5, base_y - 1, tl[2])
        # Broad shoulders & tripartite wig head (base_y - 8 .. base_y - 6)
        c.rect(cx_s - 2, base_y - 6, cx_s + 2, base_y - 5, tl[4])
        c.rect(cx_s - 1, base_y - 8, cx_s + 1, base_y - 6, tl[5])
        c.px(cx_s - 2, base_y - 7, tl[1])  # dark faience wig lappet
        c.px(cx_s + 2, base_y - 7, tl[1])

    # Back row: 5 turquoise Ushabti figurines standing on upper shelf (base_y = 11)
    upper_xs = (10, 17, 24, 31, 38)
    for ux in upper_xs:
        draw_shabti(ux, 11)

    # Front row: 6 staggered turquoise Ushabti figurines standing on lower shelf (base_y = 18)
    lower_xs = (8, 14, 20, 27, 33, 39)
    for lx in lower_xs:
        draw_shabti(lx, 18)

    c.outline_silhouette(ch[1], 2, 1, 45, 29)
    c.shadow_under(5, 44, 29, 30, ink[0])

    # Glinting faience glaze speculars, tiny golden crossed hoes & shelf glyphs AFTER outlining
    for ux in upper_xs:
        c.px(ux, 4, gl[6])
        c.px(ux, 6, yl[4])
    for lx in lower_xs:
        c.px(lx, 11, gl[6])
        c.px(lx, 13, yl[5])
    for gx in range(9, 40, 6):
        c.px(gx, 24, yl[4])
        c.px(gx + 1, 24, tl[4])
    return c


# ---------------------------------------------------------------------------
# 10. de-w03-tmb-ank (2x3 = 32x48, Class A)
# Carved temple pedestal cradling a radiant glowing golden ankh relic.
# ---------------------------------------------------------------------------
def make_tmb_ank() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    gl = R["glass"]
    rd = R["red"]
    ink = R["ink"]

    # Stepped sandstone & lapis relic altar pedestal (x=5..26, y=26..44)
    draw_sandstone_plinth(c, 5, 38, 26, 44, top_h=3)
    # Fluted altar shaft with recessed lapis & scarab panel (x=8..23, y=29..39)
    c.rect(8, 29, 23, 39, cr[3])
    c.vline(8, 29, 39, cr[5])
    c.vline(23, 29, 39, cd[3])
    c.rect(11, 31, 20, 37, bl[2])
    c.frame(11, 31, 20, 37, yl[3])
    # 5px 3/4 Lotus Cradle Capital Top Plane (x=6..25, y=25..29)
    draw_sandstone_plinth(c, 6, 25, 25, 29, top_h=4)
    # Twin golden lotus cradle horns embracing the base of the Ankh relic
    c.poly([(10, 26), (9, 22), (12, 25)], yl[4])
    c.poly([(21, 26), (22, 22), (19, 25)], og[4])

    # Magnificent Sculpted 3D Solid-Gold Ankh Key Relic (x=8..23, y=3..26)
    # Vertical shaft (x=14..17, y=14..26)
    c.rect(14, 14, 17, 26, yl[4])
    c.vline(14, 14, 25, yl[5])
    c.vline(17, 14, 25, og[3])
    # Flared horizontal crossbar arms (x=8..23, y=13..16)
    c.rect(8, 13, 23, 16, yl[4])
    c.hline(8, 22, 13, yl[5])
    c.hline(8, 23, 16, og[3])
    c.rect(8, 12, 9, 16, yl[5])
    c.rect(22, 12, 23, 16, og[4])
    # Teardrop oval Ankh top loop (cx=15.5, cy=8.0, outer rx=5.0, ry=5.2; hollow inner hole!)
    for y in range(3, 14):
        for x in range(10, 22):
            dx_o = (x - 15.5) / 4.8
            dy_o = (y - 8.0) / 5.0
            dx_i = (x - 15.5) / 2.2
            dy_i = (y - 8.0) / 2.5
            if dx_o * dx_o + dy_o * dy_o <= 1.0 and dx_i * dx_i + dy_i * dy_i > 1.0:
                if x <= 15 and y <= 9:
                    col = yl[5]
                elif x <= 17:
                    col = yl[4]
                else:
                    col = og[4] if y < 10 else og[3]
                c.px(x, y, col)

    c.outline_silhouette(ch[1], 3, 1, 28, 45)
    c.shadow_under(6, 27, 45, 46, ink[0])

    # White-hot specular core, central turquoise nexus gem & floating solar radiance sparks AFTER outlining
    c.rect(15, 14, 16, 15, tl[5])
    c.px(15, 14, gl[6])
    c.hline(14, 16, 4, cr[6])
    c.vline(15, 17, 22, cr[6])
    # Floating pixel-art radiance sparks around Ankh (no outline around detached light motes!)
    for sx, sy, scol in (
        (6, 7, yl[5]),
        (25, 6, yl[5]),
        (5, 15, gl[6]),
        (26, 15, yl[4]),
        (8, 20, yl[5]),
        (23, 20, gl[5]),
        (15, 1, cr[6]),
    ):
        c.px(sx, sy, scol)
    # Glowing turquoise scarab on pedestal front
    c.rect(15, 33, 16, 35, tl[5])
    c.px(14, 34, yl[5])
    c.px(17, 34, yl[5])
    return c


# ---------------------------------------------------------------------------
# Batch registry, strict validation, and 4x QA preview sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w03-tmb-sar", 3, 2, "Class B", make_tmb_sar),
    ("de-w03-tmb-opn", 3, 2, "Class B", make_tmb_opn),
    ("de-w03-tmb-can", 3, 2, "Class B", make_tmb_can),
    ("de-w03-tmb-msk", 2, 3, "Class A", make_tmb_msk),
    ("de-w03-tmb-chr", 4, 2, "Class B", make_tmb_chr),
    ("de-w03-tmb-bot", 4, 2, "Class B", make_tmb_bot),
    ("de-w03-tmb-chs", 3, 2, "Class B", make_tmb_chs),
    ("de-w03-tmb-urn", 2, 2, "Class B", make_tmb_urn),
    ("de-w03-tmb-shb", 3, 2, "Class B", make_tmb_shb),
    ("de-w03-tmb-ank", 2, 3, "Class A", make_tmb_ank),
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
    cols, rows = 5, 2
    cell_w, cell_h = 360, 436
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE03 Sun Pyramid & Ancient Ruins - Batch de03_b03 Pharaoh Sarcophagi & Tomb Treasures (4x QA | fable-city.json)",
        fill=(246, 236, 212, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 30, 38, 255),
            outline=(86, 72, 76, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (54, 46, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(64, 55, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(84, 74, 86, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(84, 74, 86, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(120, 104, 108, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 41, 50, 255), outline=(128, 110, 114, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(246, 238, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(188, 172, 164, 255))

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

    verify_against_catalog("de03_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
