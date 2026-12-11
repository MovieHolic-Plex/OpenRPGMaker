#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE01 batch de01_b03.

Slug: de01_grand_bazaar_caravanserai / Batch: de01_b03
Title: 황동 램프·구리 공예·보석·도자기 장인 가판대 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left sunlight)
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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def diamond(self, cx: int, cy: int, rx: int, ry: int, col: RGBA) -> None:
        for dy in range(-ry, ry + 1):
            w_row = int(round(rx * (1.0 - abs(dy) / max(1, ry))))
            self.hline(cx - w_row, cx + w_row, cy + dy, col)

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


# ---------------------------------------------------------------------------
# 1. de-w01-crf-lmp (4x3 = 64x48, Class A)
# Glowing bazaar stall hung with dozens of pierced brass and stained-glass Moroccan lanterns.
# ---------------------------------------------------------------------------
def make_crf_lmp() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    nv = R["navy"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    pk = R["pink"]
    bl = R["blue"]
    cr = R["cream"]

    # Deep dusk-indigo booth interior so stained-glass lanterns pop brightly
    c.rect(7, 13, 56, 30, nv[0])

    # Hanging Moroccan stained-glass lanterns at staggered heights inside booth
    lanterns: list[tuple[int, int, list[RGBA], bool]] = [
        (12, 18, og, False),
        (18, 22, tl, False),
        (24, 17, pk, False),
        (31, 20, yl, True),   # Central large Moroccan star lantern
        (39, 17, tl, False),
        (45, 22, rd, False),
        (51, 18, og, False),
    ]
    glint_pts: list[tuple[int, int, RGBA]] = []
    for lx, ly, lr, is_star in lanterns:
        c.vline(lx, 13, ly - 3, yl[2])
        if is_star:
            c.diamond(lx, ly, 4, 4, yl[3])
            c.rect(lx - 2, ly - 2, lx + 2, ly + 2, og[4])
            glint_pts.append((lx, ly, R["white"][6]))
            glint_pts.append((lx - 1, ly, yl[5]))
            glint_pts.append((lx, ly - 1, yl[5]))
        else:
            c.hline(lx - 1, lx + 1, ly - 2, yl[3])
            c.rect(lx - 2, ly - 1, lx + 2, ly + 1, lr[3])
            c.hline(lx - 1, lx + 1, ly + 2, yl[2])
            c.px(lx, ly + 3, yl[3])
            glint_pts.append((lx, ly, lr[5]))
            glint_pts.append((lx - 1, ly, yl[5]))

    # 3/4 Cedar counter draped with navy & crimson velvet cloth (top y=27..33, front y=34..43)
    c.poly([(6, 27), (57, 27), (59, 33), (4, 33)], nv[2])
    c.hline(6, 57, 27, yl[3])
    c.rect(5, 34, 58, 43, wd[3])
    c.rect(10, 34, 53, 41, rd[2])
    c.frame(11, 35, 52, 40, yl[3])
    for sx in range(16, 49, 8):
        c.diamond(sx, 37, 2, 1, tl[4])
        glint_pts.append((sx, 37, tl[5]))

    # Standing brass table lamps & golden oil genie lamps on counter top
    for tx, tr in ((13, yl), (22, tl), (31, og), (41, pk), (50, yl)):
        c.hline(tx - 1, tx + 1, 31, yl[3])
        c.rect(tx - 1, 28, tx + 1, 30, tr[4])
        c.px(tx, 27, yl[4])
        glint_pts.append((tx, 29, R["white"][6]))

    # Front timber canopy posts
    c.rect(5, 13, 7, 43, wd[4])
    c.vline(5, 13, 43, cd[5])
    c.rect(56, 13, 58, 43, wd[3])
    c.vline(56, 13, 43, cd[4])

    # Navy, crimson & gold striped awning (y=3..13)
    ramps_cycle = [nv, yl, rd, cr]
    for y in range(3, 14):
        t = (y - 3) / 10.0
        xl = int(round(7 + (3 - 7) * t))
        xr = int(round(56 + (60 - 56) * t))
        for x in range(xl, xr + 1):
            ramp = ramps_cycle[((x - xl) // 5) % len(ramps_cycle)]
            shade = min(len(ramp) - 1, 5 if y <= 4 else (4 if t < 0.6 else 3))
            c.px(x, y, ramp[shade])
    c.hline(7, 56, 3, cd[5])
    for x in range(3, 61):
        ramp = ramps_cycle[((x - 3) // 5) % len(ramps_cycle)]
        c.px(x, 14, ramp[2])
        if (x - 3) % 5 == 2:
            c.px(x, 15, yl[4])

    c.shadow_under(5, 58, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline warm lantern & brass glints
    for gx, gy, gcol in glint_pts:
        c.px_if_opaque(gx, gy, gcol)
    return c


# ---------------------------------------------------------------------------
# 2. de-w01-crf-cop (3x2 = 48x32, Class B)
# Coppersmith workbench glittering with embossed brass trays, ewers, hammers, and tinning hearth.
# ---------------------------------------------------------------------------
def make_crf_cop() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    og = R["orange"]
    yl = R["yellow"]
    rt = R["rooftile"]
    st = R["steel"]
    cr = R["cream"]

    # Left Coppersmith timber workbench (x=3..31, top y=10..18, legs & shelf y=19..28)
    c.rect(6, 24, 29, 26, wd[2])
    # Stacked copper bowls on lower shelf
    c.ellipse(12, 24, 3, 1.5, og[3])
    c.ellipse(21, 24, 3, 1.5, yl[3])

    c.poly([(5, 10), (30, 10), (32, 18), (3, 18)], cd[4])
    c.hline(5, 30, 10, cd[5])
    c.rect(4, 19, 31, 21, wd[3])
    c.rect(4, 22, 7, 28, wd[3])
    c.rect(28, 22, 31, 28, wd[2])

    # Large round embossed brass platter propped upright at back-left (cx=11, cy=10, r=5.5)
    c.ellipse(11, 10, 5.5, 5.5, yl[2])
    c.ellipse(11, 10, 4.3, 4.3, yl[4])
    c.diamond(11, 10, 2, 2, og[3])

    # Two hammered copper ewers on center of bench (x=18..27, y=7..16)
    for ex, ey, er in ((20, 13, og), (25, 14, rt)):
        c.ellipse(ex, ey, 2.2, 2.5, er[4])
        c.vline(ex, ey - 4, ey - 2, er[5])
        c.px(ex - 2, ey - 2, er[3])  # Spout
        c.vline(ex + 2, ey - 3, ey, yl[3])  # Handle

    # Chasing hammer on front-left of bench
    c.line(8, 16, 13, 16, cd[5])
    c.rect(13, 15, 14, 17, st[4])

    # Right Brick/Adobe Tinning Hearth with glowing embers & copper pan (x=33..44, y=9..28)
    c.poly([(34, 10), (43, 10), (45, 16), (32, 16)], cr[4])
    c.rect(33, 17, 44, 28, cr[3])
    c.hline(33, 44, 22, cr[2])
    c.vline(38, 17, 28, cr[2])
    # Arched lower ash pit
    c.rect(37, 24, 40, 28, dw[1])
    c.px(38, 26, og[4])
    # Glowing charcoal fire basin & copper pan on top
    c.ellipse(38.5, 13, 4.2, 2.2, dw[1])
    c.ellipse(38.5, 13, 3.2, 1.5, og[4])
    c.ellipse(38.5, 11.5, 2.5, 1.2, rt[4])
    c.line(35, 11, 32, 10, st[3])  # Pan handle

    c.shadow_under(4, 44, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline brass, copper & ember glints
    c.px_if_opaque(9, 8, R["white"][6])
    c.px_if_opaque(11, 10, yl[5])
    c.px_if_opaque(19, 12, og[5])
    c.px_if_opaque(24, 13, yl[5])
    c.px_if_opaque(38, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. de-w01-crf-pot (3x3 = 48x48, Class A)
# Stepped sandstone-and-wood potter stand showcasing glazed turquoise vases and ochre bowls.
# ---------------------------------------------------------------------------
def make_crf_pot() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    bl = R["blue"]
    rt = R["rooftile"]
    og = R["orange"]
    yl = R["yellow"]

    # 3-Tier stepped sandstone & cedar shelf structure (bottom y=32..43, mid y=22..32, top y=13..22)
    # Tier 1 (top back, y=13..22)
    c.rect(8, 14, 39, 23, wd[3])
    c.hline(7, 40, 13, cd[5])
    # Tier 2 (middle, y=23..33)
    c.poly([(6, 23), (41, 23), (43, 26), (4, 26)], cd[4])
    c.rect(5, 27, 42, 33, cr[3])
    c.hline(5, 42, 27, cr[5])
    # Tier 3 (foreground wide sandstone step, y=33..43)
    c.poly([(4, 33), (43, 33), (45, 37), (2, 37)], cd[5])
    c.rect(3, 38, 44, 43, cr[3])
    c.hline(3, 44, 38, cr[5])
    for sx in (13, 24, 35):
        c.vline(sx, 38, 43, cr[2])

    # Top tier ceramics (y=4..13): Tall turquoise vases & painted cobalt plate
    # Left tall turquoise amphora
    c.ellipse(13, 9, 3, 3.5, tl[3])
    c.ellipse(12, 8, 1.8, 2.2, tl[4])
    c.rect(12, 4, 14, 6, tl[4])
    c.hline(11, 15, 4, yl[4])
    # Center decorative cobalt-and-cream charger plate propped upright
    c.ellipse(24, 8.5, 4.5, 4.5, bl[3])
    c.ellipse(24, 8.5, 3.0, 3.0, cr[6])
    c.diamond(24, 8, 1, 1, tl[3])
    # Right warm ochre-glazed pitcher
    c.ellipse(35, 9.5, 3, 3, rt[4])
    c.rect(34, 5, 36, 7, rt[5])
    c.vline(38, 6, 10, rt[3])

    # Middle tier ceramics (y=16..25): Nested ochre bowls & emerald-teal jars
    for bx, br in ((10, og), (18, tl), (27, rt), (36, tl)):
        c.ellipse(bx, 22, 3.2, 2.5, br[3])
        c.ellipse(bx - 0.5, 21, 2.2, 1.6, br[4])
        c.hline(bx - 2, bx + 2, 19, yl[4] if br is tl else cr[5])

    # Bottom foreground tier (y=28..36): Wide painted terracotta bowls & glazed vases
    # Left wide bowl with turquoise glaze interior
    c.ellipse(10, 34, 4.2, 2.5, rt[3])
    c.ellipse(10, 33, 3.5, 1.6, tl[4])
    # Center twin turquoise-and-gold ewers
    for ex in (21, 27):
        c.ellipse(ex, 33, 2.5, 3, tl[3])
        c.vline(ex, 28, 30, tl[5])
        c.hline(ex - 1, ex + 1, 33, yl[4])
    # Right stacked golden-ochre bowls
    c.ellipse(37, 35, 4, 2, og[3])
    c.ellipse(37, 33, 3.2, 1.8, og[4])
    c.ellipse(37, 31.5, 2.4, 1.3, yl[4])

    c.shadow_under(3, 44, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Glaze specular highlights
    c.px_if_opaque(12, 7, tl[5])
    c.px_if_opaque(20, 32, tl[5])
    c.px_if_opaque(34, 8, rt[6])
    return c


# ---------------------------------------------------------------------------
# 4. de-w01-crf-whl (2x2 = 32x32, Class B)
# Traditional wooden kick-wheel pottery station with wet clay amphora taking shape.
# ---------------------------------------------------------------------------
def make_crf_whl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    br = R["brick"]
    gl = R["glass"]
    cr = R["cream"]

    # Heavy wooden frame legs & crossbeams (x=4..28, y=13..28)
    c.rect(5, 14, 7, 28, wd[3])
    c.vline(5, 14, 28, cd[4])
    c.rect(19, 15, 21, 28, wd[2])
    c.rect(26, 16, 28, 27, wd[2])
    c.hline(5, 27, 25, wd[2])

    # Lower heavy timber kick-flywheel (cx=13, cy=25, rx=6.5, ry=2.5)
    c.ellipse(13, 25, 6.5, 2.5, wd[3])
    c.ellipse(13, 24.5, 5.5, 1.8, cd[4])

    # Central vertical spindle shaft
    c.rect(12, 15, 14, 24, dw[3])
    c.vline(12, 15, 24, cd[3])

    # Upper splash table & potter's side plank bench (x=4..28, y=12..16)
    c.poly([(6, 12), (27, 12), (29, 16), (4, 16)], cd[4])
    c.hline(6, 27, 12, cd[5])
    c.hline(4, 29, 16, wd[3])

    # Spinning wheel head disc (cx=13, cy=13.5, rx=5, ry=2)
    c.ellipse(13, 13.5, 5, 2.2, R["stone"][3])
    c.ellipse(13, 13.2, 4, 1.6, R["stone"][5])

    # Wet terracotta clay amphora taking shape on wheel center (x=10..16, y=5..13)
    c.ellipse(13, 10, 3.2, 3.2, br[3])
    c.ellipse(12.2, 9.5, 2.0, 2.2, br[4])
    c.rect(11, 5, 15, 7, br[4])
    c.ellipse(13, 5, 2.2, 1.0, br[2])  # Open wet clay rim

    # Potter's water bowl & raw clay lump on right side bench (x=21..27, y=10..15)
    c.ellipse(24, 12.5, 2.6, 1.8, cr[4])
    c.ellipse(24, 12.0, 1.8, 1.1, gl[4])
    c.ellipse(20, 14, 1.5, 1.2, br[3])

    c.shadow_under(5, 28, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(12, 8, br[6])
    c.px_if_opaque(24, 12, gl[6])
    return c


# ---------------------------------------------------------------------------
# 5. de-w01-crf-kil (3x3 = 48x48, Class A)
# Rounded sun-baked adobe pottery kiln glowing warm orange at its lower firebox arch.
# ---------------------------------------------------------------------------
def make_crf_kil() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    cr = R["cream"]
    cd = R["cedar"]
    st = R["stone"]
    br = R["brick"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    tl = R["teal"]
    dw = R["darkwood"]

    # Stepped sandstone & brick hearth plinth (x=5..42, y=34..43)
    c.poly([(7, 33), (40, 33), (43, 38), (4, 38)], cr[3])
    c.rect(5, 39, 42, 43, st[3])
    c.hline(5, 42, 39, cr[4])

    # Rounded sun-baked adobe beehive dome (cx=22.5, y=7..37)
    for y in range(8, 38):
        t = (y - 8) / 29.0
        # Dome profile widest near base
        rx = int(round(6 + 10.5 * math.sin(min(1.0, t * 1.15) * math.pi * 0.5)))
        cx = 22
        for dx in range(-rx, rx + 1):
            norm = dx / max(1, rx)
            if norm < -0.35 and t < 0.7:
                col = cr[5]
            elif norm < 0.25:
                col = cr[4]
            elif norm < 0.65:
                col = cd[5]
            else:
                col = cr[2]
            c.px(cx + dx, y, col)

    # Subtle adobe brick course texture arcs on dome
    for ay in (14, 20, 26):
        c.hline(14, 29, ay, cr[3])
        c.px(18, ay + 1, cd[4])
        c.px(26, ay - 1, cr[2])

    # Top circular flue chimney opening glowing softly
    c.ellipse(22, 8, 5.5, 2.2, cr[4])
    c.ellipse(22, 8, 3.8, 1.3, dw[2])
    c.hline(21, 23, 8, og[3])

    # Protruding brick firebox arch on front-center (x=15..29, y=25..38)
    c.ellipse(22, 31, 7, 7, br[3])
    c.rect(15, 31, 29, 38, br[3])
    c.hline(16, 28, 25, br[5])
    # Glowing interior fire chamber
    c.ellipse(22, 32, 4.5, 4.5, rd[2])
    c.rect(18, 32, 26, 38, rd[3])
    c.ellipse(22, 34, 3.5, 3.0, og[4])
    c.ellipse(22, 35, 2.2, 2.0, yl[4])
    # Charcoal embers log bar at threshold
    c.hline(18, 26, 37, dw[2])
    c.px(20, 37, og[5])
    c.px(23, 37, yl[5])

    # Freshly fired turquoise & terracotta jars cooling on right side of plinth (x=35..42, y=31..41)
    c.ellipse(38, 37, 3, 3.5, tl[3])
    c.rect(37, 32, 39, 34, tl[4])
    c.ellipse(34, 40, 2.5, 2, br[4])

    c.shadow_under(5, 42, 44, 45, st[1])
    c.outline_silhouette(ink)

    # Post-outline molten kiln fire & glaze glints
    c.px_if_opaque(22, 35, yl[5])
    c.px_if_opaque(21, 34, yl[5])
    c.px_if_opaque(37, 36, tl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w01-crf-gem (3x2 = 48x32, Class B)
# Velvet-lined gilded showcase counter glittering with turquoise, lapis, and gold filigree jewelry.
# ---------------------------------------------------------------------------
def make_crf_gem() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    rd = R["red"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    gn = R["green"]

    # 3/4 Carved dark-cedar & gilded brass showcase counter (top y=7..17, front y=18..28)
    c.poly([(5, 7), (42, 7), (45, 17), (2, 17)], yl[3])
    c.poly([(6, 8), (41, 8), (43, 16), (4, 16)], dw[2])
    c.rect(3, 18, 44, 28, wd[3])
    c.hline(3, 44, 18, yl[4])
    c.hline(3, 44, 27, yl[3])

    # Gilded arabesque front panels with lapis & turquoise medallions
    for px0, gem_c in ((7, tl[4]), (20, bl[4]), (33, tl[4])):
        c.rect(px0, 20, px0 + 7, 25, wd[2])
        c.frame(px0, 20, px0 + 7, 25, yl[3])
        c.px(px0 + 3, 22, gem_c)
        c.px(px0 + 4, 23, yl[4])

    # Three velvet jewelry display pads on counter top
    # 1) Left Crimson Velvet Pad (x=6..16, y=9..15): Gold filigree necklace & turquoise drop
    c.rect(6, 9, 16, 15, rd[2])
    c.ellipse(11, 12, 3.5, 2.2, yl[4])
    c.rect(9, 10, 13, 12, rd[2])
    c.px(11, 14, tl[4])

    # 2) Center Royal-Navy Velvet Pad (x=18..29, y=9..15): Lapis & turquoise rings + gold tiara
    c.rect(18, 9, 29, 15, nv[1])
    for rx_g, ry_g, gc in ((20, 11, tl[4]), (23, 10, yl[4]), (26, 11, bl[4]), (21, 14, yl[4]), (25, 14, tl[5])):
        c.px(rx_g, ry_g, gc)
        c.px(rx_g + 1, ry_g, yl[3])

    # 3) Right Crimson Velvet Pad (x=31..41, y=9..15): Gold bangles, ruby & emerald brooches
    c.rect(31, 9, 41, 15, rd[2])
    c.ellipse(34, 12, 2, 1.5, yl[4])
    c.px(34, 12, gn[4])
    c.ellipse(38, 12, 2, 1.5, yl[4])
    c.px(38, 12, rd[4])

    c.shadow_under(3, 44, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline sparkling gem & gold filigree glints
    for gx, gy, gc in (
        (11, 14, tl[5]),
        (9, 12, R["white"][6]),
        (23, 10, R["white"][6]),
        (26, 11, bl[5]),
        (34, 11, yl[5]),
        (38, 11, yl[5]),
    ):
        c.px_if_opaque(gx, gy, gc)
    return c


# ---------------------------------------------------------------------------
# 7. de-w01-crf-swd (3x2 = 48x32, Class B)
# Weapon artisan stand displaying curved scimitars, jeweled jambiya daggers, and bucklers.
# ---------------------------------------------------------------------------
def make_crf_swd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    yl = R["yellow"]
    st = R["steel"]
    tl = R["teal"]

    # 3/4 Cedar display table draped with crimson cloth runner (top y=12..19, front y=20..28)
    c.poly([(5, 12), (42, 12), (45, 19), (2, 19)], cd[4])
    c.rect(7, 12, 33, 24, rd[2])
    c.hline(7, 33, 24, yl[4])
    c.rect(3, 20, 44, 23, wd[3])
    c.rect(7, 20, 33, 24, rd[2])
    c.hline(7, 33, 24, yl[4])
    c.rect(4, 24, 7, 28, wd[3])
    c.rect(40, 24, 43, 28, wd[2])

    # Upright notched cedar sword rack on rear-left (x=8..30, y=4..13)
    c.rect(9, 4, 11, 13, wd[4])
    c.rect(27, 4, 29, 13, wd[3])

    # Two curved Damascus steel scimitars mounted horizontally on rack (y=5..11)
    for sy_off in (0, 4):
        y_b = 6 + sy_off
        # Hilt & gilded crossguard on left
        c.hline(6, 9, y_b, dw[3])
        c.px(6, y_b, yl[4])
        c.vline(10, y_b - 1, y_b + 1, yl[4])
        # Sweeping curved Damascus blade curving up toward tip on right
        c.hline(11, 25, y_b, st[5])
        c.hline(14, 27, y_b + 1, st[3])
        c.hline(25, 30, y_b - 1, st[6])
        c.px(31, y_b - 2, st[6])

    # Three curved jeweled brass jambiya daggers arranged on crimson cloth (x=9..28, y=14..18)
    for dx0 in (10, 17, 24):
        c.line(dx0, 14, dx0 + 2, 17, yl[4])
        c.px(dx0 + 3, 17, yl[3])
        c.px(dx0, 14, tl[4] if dx0 == 17 else rd[4])

    # Round embossed bronze-and-steel Saracen buckler shield leaning at front-right (cx=37, cy=18, r=5.5)
    c.ellipse(37, 18, 5.5, 5.5, yl[3])
    c.ellipse(37, 18, 4.2, 4.2, st[3])
    c.ellipse(37, 18, 1.8, 1.8, yl[4])

    c.shadow_under(4, 43, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline Damascus blade & gold boss glints
    c.px_if_opaque(20, 6, R["white"][6])
    c.px_if_opaque(27, 9, R["white"][6])
    c.px_if_opaque(37, 17, R["white"][6])
    c.px_if_opaque(10, 6, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w01-crf-gls (3x2 = 48x32, Class B)
# Sunlit bazaar table gleaming with delicate blown cobalt, amber, and rose glass bottles.
# ---------------------------------------------------------------------------
def make_crf_gls() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    bl = R["blue"]
    pk = R["pink"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]

    # 3/4 Table draped in sunlit ivory-and-gold silk tablecloth (top y=11..18, skirt y=19..25, legs y=25..28)
    c.poly([(5, 11), (42, 11), (45, 18), (2, 18)], cr[5])
    c.hline(5, 42, 11, cr[6])
    c.rect(3, 19, 44, 24, cr[4])
    c.hline(3, 44, 23, yl[4])
    c.rect(5, 25, 8, 28, wd[3])
    c.rect(39, 25, 42, 28, wd[2])

    # Delicate blown glass perfume flacons, rosewater sprinklers & decanters on tabletop
    bottles: list[tuple[int, int, float, int, list[RGBA]]] = [
        (8, 13, 2.2, 5, bl),    # Cobalt blue bottle
        (14, 12, 2.5, 6, pk),   # Tall swan-neck rosewater sprinkler
        (20, 14, 2.0, 4, yl),   # Golden amber flask
        (25, 12, 2.8, 6, tl),   # Turquoise glass ewer
        (31, 14, 2.2, 4, bl),   # Small lapis vial
        (36, 12, 2.5, 6, og),   # Tall amber decanter
        (41, 14, 1.8, 4, gl),   # Crystal phial
    ]
    glints: list[tuple[int, int]] = []
    for bx, by, brx, neck_h, bramp in bottles:
        c.ellipse(bx, by, brx, 2.2, bramp[3])
        c.ellipse(bx - 0.5, by - 0.5, max(1.0, brx - 0.8), 1.4, bramp[4])
        c.vline(bx, by - neck_h, by - 2, bramp[4])
        c.px(bx, by - neck_h - 1, yl[4])  # Gilded stopper
        glints.append((bx - 1, by - 1))

    c.shadow_under(4, 43, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    for gx, gy in glints:
        c.px_if_opaque(gx, gy, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 9. de-w01-crf-til (3x2 = 48x32, Class B)
# Artisan table arranged with hand-cut teal, white, and gold glazed mosaic tile stars.
# ---------------------------------------------------------------------------
def make_crf_til() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    bl = R["blue"]
    yl = R["yellow"]
    wh = R["white"]

    # 3/4 Cedar artisan workbench (top y=7..19, front & lower rack y=20..28)
    c.rect(7, 24, 40, 26, wd[2])
    # Finished turquoise mosaic boards leaning under bench
    c.rect(11, 22, 20, 26, tl[3])
    c.frame(11, 22, 20, 26, cr[5])
    c.rect(24, 22, 33, 26, bl[3])

    c.poly([(5, 7), (42, 7), (45, 19), (2, 19)], cd[4])
    c.hline(5, 42, 7, cd[6])
    c.rect(3, 20, 44, 22, wd[3])
    c.rect(4, 23, 7, 28, wd[3])
    c.rect(40, 23, 43, 28, wd[2])

    # Framed Zellij Moroccan Star Mosaic Board in progress on left-center (x=7..28, y=9..17)
    c.rect(7, 9, 28, 17, dw[2])
    c.rect(8, 10, 27, 16, wh[5])
    # Geometric 8-point turquoise, cobalt & gold mosaic stars
    for sx in (13, 22):
        c.diamond(sx, 13, 3, 3, tl[3])
        c.rect(sx - 2, 11, sx + 2, 15, bl[3])
        c.diamond(sx, 13, 2, 2, tl[4])
        c.px(sx, 13, yl[4])
    c.vline(17, 10, 16, yl[4])
    c.vline(18, 10, 16, tl[4])

    # Sorted stacks of hand-cut glazed tiles & tile hammer on right (x=31..42, y=9..17)
    for tx, ty, tc in ((31, 10, tl[4]), (36, 10, wh[6]), (31, 14, yl[4]), (36, 14, bl[4])):
        c.rect(tx, ty, tx + 3, ty + 2, tc)
        c.hline(tx, tx + 3, ty + 2, dw[2])
    # Tile cutter's hammer
    c.line(40, 11, 41, 16, cd[5])
    c.hline(39, 42, 11, R["steel"][4])

    c.shadow_under(4, 43, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(13, 13, yl[5])
    c.px_if_opaque(22, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. de-w01-crf-anv (2x2 = 32x32, Class B)
# Compact charcoal jeweler hearth beside brass chasing hammers and tiny anvil.
# ---------------------------------------------------------------------------
def make_crf_anv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    st = R["steel"]

    # Left: Compact copper-banded adobe charcoal jeweler hearth (x=3..14, y=12..28)
    c.ellipse(9, 25, 5.5, 3, cr[2])
    c.rect(4, 15, 14, 26, cr[3])
    c.vline(4, 15, 26, cr[4])
    # Riveted copper band & little draft vent door
    c.hline(4, 14, 20, og[3])
    c.rect(8, 22, 10, 25, dw[1])
    c.px(9, 24, og[4])
    # Glowing charcoal fire bowl on top
    c.ellipse(9, 15, 5.2, 2.5, cr[5])
    c.ellipse(9, 15, 4.0, 1.8, rd[3])
    c.ellipse(9, 14.8, 2.6, 1.2, og[4])

    # Right: Iron-bound cedar stump + polished miniature jeweler's horn anvil (x=16..28, y=9..28)
    c.rect(18, 15, 27, 27, wd[3])
    c.vline(18, 15, 27, cd[4])
    c.vline(19, 15, 27, cd[3])
    c.ellipse(22.5, 15, 4.8, 2.0, cd[5])
    c.hline(18, 27, 21, st[2])  # Iron hoop around stump

    # Miniature polished steel & brass horn anvil mounted on stump center (x=16..28, y=9..14)
    c.rect(20, 13, 25, 14, st[2])
    c.rect(19, 10, 25, 12, st[4])
    c.hline(19, 25, 10, st[6])
    # Tapered horn pointing left + heel pointing right
    c.poly([(19, 10), (19, 12), (15, 11)], st[5])
    c.rect(26, 10, 28, 11, st[4])
    # Golden ring workpiece on anvil face + tiny brass chasing hammer resting below
    c.px(22, 9, yl[4])
    c.line(23, 15, 27, 16, cd[5])
    c.rect(22, 14, 23, 15, yl[4])

    c.shadow_under(4, 28, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline glowing ember & anvil specular glints
    c.px_if_opaque(9, 14, yl[5])
    c.px_if_opaque(8, 15, yl[5])
    c.px_if_opaque(22, 9, yl[5])
    c.px_if_opaque(20, 10, R["white"][6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w01-crf-lmp", 4, 3, "Class A", make_crf_lmp),
    ("de-w01-crf-cop", 3, 2, "Class B", make_crf_cop),
    ("de-w01-crf-pot", 3, 3, "Class A", make_crf_pot),
    ("de-w01-crf-whl", 2, 2, "Class B", make_crf_whl),
    ("de-w01-crf-kil", 3, 3, "Class A", make_crf_kil),
    ("de-w01-crf-gem", 3, 2, "Class B", make_crf_gem),
    ("de-w01-crf-swd", 3, 2, "Class B", make_crf_swd),
    ("de-w01-crf-gls", 3, 2, "Class B", make_crf_gls),
    ("de-w01-crf-til", 3, 2, "Class B", make_crf_til),
    ("de-w01-crf-anv", 2, 2, "Class B", make_crf_anv),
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
    cell_w, cell_h = 320, 368
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE01 Grand Bazaar & Caravanserai - Batch de01_b03 Brass Lamps, Copper, Gems & Pottery (4x QA | fable-city.json)",
        fill=(244, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 29, 38, 255),
            outline=(86, 70, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 260
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 44, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 53, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 70, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 70, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 98, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 50, 255), outline=(122, 102, 110, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 168, 160, 255))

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

    verify_against_catalog("de01_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
