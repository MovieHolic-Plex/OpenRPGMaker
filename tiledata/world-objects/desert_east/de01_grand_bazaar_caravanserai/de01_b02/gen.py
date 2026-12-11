#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE01 batch de01_b02.

Slug: de01_grand_bazaar_caravanserai / Batch: de01_b02
Title: 페르시아 양탄자·비단 원단·천연 염색 공방 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respects decal=true on de-w01-rug-mat)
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

    def diamond(self, cx: int, cy: int, rx: int, ry: int, col: RGBA) -> None:
        for dy in range(-ry, ry + 1):
            w_row = int(round(rx * (1.0 - abs(dy) / max(1, ry))))
            self.hline(cx - w_row, cx + w_row, cy + dy, col)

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


def draw_hanging_carpet(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    field_r: list[RGBA],
    border_r: list[RGBA],
    med_r: list[RGBA],
) -> None:
    """Draw a hanging Persian medallion rug with border, corner spandrels, and cream fringe."""
    cr = R["cream"]
    yl = R["yellow"]
    c.rect(x0, y0, x1, y1, border_r[2])
    c.frame(x0 + 1, y0 + 1, x1 - 1, y1 - 1, yl[4])
    c.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, field_r[3])
    # Sunlit top gradient
    c.hline(x0 + 2, x1 - 2, y0 + 2, field_r[4])
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    c.diamond(cx, cy, max(2, (x1 - x0) // 3 - 1), max(3, (y1 - y0) // 3 - 1), med_r[3])
    c.diamond(cx, cy, max(1, (x1 - x0) // 5), max(2, (y1 - y0) // 5), yl[4])
    c.px(cx, cy, cr[6])
    # Bottom knotted fringe
    for fx in range(x0 + 1, x1, 2):
        c.px(fx, y1 + 1, cr[5])


# ---------------------------------------------------------------------------
# 1. de-w01-rug-stl (4x3 = 64x48, Class A)
# Richly draped bazaar carpet stall hanging patterned crimson, navy, and gold woven rugs.
# ---------------------------------------------------------------------------
def make_rug_stl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    nv = R["navy"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    mp = R["maple"]

    # Shaded stall interior backdrop
    c.rect(7, 13, 56, 35, dw[1])

    # Low 3/4 cedar carpet display platform at bottom (top plane y=33..38, front y=39..43)
    c.poly([(6, 33), (57, 33), (59, 38), (4, 38)], cd[4])
    c.rect(5, 39, 58, 43, wd[3])
    c.hline(5, 58, 39, dw[2])

    # Three hanging patterned Persian carpets across rear display beam
    draw_hanging_carpet(c, 9, 15, 21, 34, rd, tl, yl)
    draw_hanging_carpet(c, 25, 15, 38, 36, nv, rd, og)
    draw_hanging_carpet(c, 42, 15, 54, 34, tl, mp, rd)

    # Center rug extends forward draped over the front platform edge (x=25..38, y=36..42)
    c.rect(25, 36, 38, 41, nv[2])
    c.frame(26, 36, 37, 40, rd[3])
    c.hline(27, 36, 38, yl[4])
    for fx in range(26, 38, 2):
        c.px(fx, 42, cr[5])

    # Stacked folded rugs on left deck (x=8..21, y=34..38)
    c.rect(8, 36, 20, 38, tl[3])
    c.hline(8, 20, 36, tl[5])
    c.rect(9, 34, 19, 35, og[3])
    c.hline(9, 19, 34, yl[4])

    # Rolled carpet ends sticking forward on right deck (x=43..56, y=34..38)
    for rx_roll, r_col in ((45, rd), (50, yl), (55, nv)):
        c.rect(rx_roll - 2, 34, rx_roll + 1, 37, r_col[3])
        c.ellipse(rx_roll - 0.5, 37, 1.8, 1.5, cr[5])
        c.px(rx_roll, 37, r_col[2])

    # Front timber canopy posts
    c.rect(5, 13, 7, 43, wd[4])
    c.vline(5, 13, 43, cd[5])
    c.rect(56, 13, 58, 43, wd[3])
    c.vline(56, 13, 43, cd[4])

    # Burgundy, gold, and navy striped canopy roof (y=3..13) + scalloped valance
    ramps_cycle = [mp, yl, nv, cr]
    for y in range(3, 14):
        t = (y - 3) / 10.0
        xl = int(round(7 + (3 - 7) * t))
        xr = int(round(56 + (60 - 56) * t))
        for x in range(xl, xr + 1):
            s_idx = ((x - xl) // 5) % len(ramps_cycle)
            ramp = ramps_cycle[s_idx]
            shade = min(len(ramp) - 1, 5 if y <= 4 else (4 if t < 0.6 else 3))
            c.px(x, y, ramp[shade])
    c.hline(7, 56, 3, cd[5])
    for x in range(3, 61):
        ramp = ramps_cycle[((x - 3) // 5) % len(ramps_cycle)]
        c.px(x, 14, ramp[2])
        if (x - 3) % 5 in (1, 2, 3):
            c.px(x, 15, ramp[1])
        if (x - 3) % 5 == 2:
            c.px(x, 16, yl[4])

    c.shadow_under(5, 58, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(6, 14, yl[5])
    c.px_if_opaque(57, 14, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w01-rug-rol (2x3 = 32x48, Class A)
# Cluster of tall rolled crimson, turquoise, and ochre Persian carpets propped inside a wooden bin.
# ---------------------------------------------------------------------------
def make_rug_rol() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    tl = R["teal"]
    og = R["orange"]
    nv = R["navy"]
    yl = R["yellow"]

    def draw_carpet_roll(x0: int, y_top: int, y_bot: int, w: int, main_r: list[RGBA], band_r: list[RGBA]) -> None:
        # Vertical cylinder with sunlit left edge & patterned bands
        for y in range(y_top + 2, y_bot + 1):
            is_band = ((y - y_top) % 6) in (2, 3)
            r_use = band_r if is_band else main_r
            for dx in range(w):
                shade = 4 if dx == 0 else (3 if dx < w - 1 else 1)
                c.px(x0 + dx, y, r_use[min(len(r_use) - 1, shade)])
            if (y - y_top) % 6 == 2:
                c.px(x0 + w // 2, y, yl[4])
        # 3/4 Elliptical spiral rolled top end
        cx = x0 + (w - 1) * 0.5
        c.ellipse(cx, y_top + 1.5, w * 0.52, 2.0, cr[5])
        c.ellipse(cx, y_top + 1.5, max(1.0, w * 0.28), 1.0, main_r[2])
        # Knotted cream fringe collar just below top roll
        c.hline(x0, x0 + w - 1, y_top + 3, cr[4])

    # Back row of tall carpet rolls
    draw_carpet_roll(7, 6, 30, 5, nv, yl)
    draw_carpet_roll(13, 3, 30, 6, rd, tl)
    draw_carpet_roll(20, 7, 30, 5, og, rd)

    # wooden bin rear rim
    c.hline(5, 26, 25, dw[2])

    # Front row of carpet rolls nestled inside bin
    draw_carpet_roll(8, 11, 31, 5, tl, yl)
    draw_carpet_roll(14, 9, 31, 6, yl, rd)
    draw_carpet_roll(20, 12, 31, 5, rd, cr)

    # 3/4 Slatted cedar wooden bin holding the rolls (x=5..26, y=27..43)
    c.rect(5, 28, 26, 43, wd[3])
    c.hline(4, 27, 27, cd[5])
    c.hline(4, 27, 28, cd[3])
    c.hline(5, 26, 42, cd[4])
    c.hline(5, 26, 43, dw[2])
    # Slatted vertical planks + brass corner rivets
    for vx in (9, 13, 18, 22):
        c.vline(vx, 29, 41, dw[2])
        c.vline(vx + 1, 29, 41, cd[4])
    # Brass band straps across bin
    c.hline(5, 26, 32, dw[1])
    c.hline(5, 26, 39, dw[1])
    for bx in (6, 25):
        c.px(bx, 28, yl[4])
        c.px(bx, 32, yl[4])
        c.px(bx, 39, yl[4])

    c.shadow_under(5, 26, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(6, 28, yl[5])
    c.px_if_opaque(25, 28, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. de-w01-rug-slk (3x3 = 48x48, Class A)
# Timber silk merchant cabinet stocked with shimmering bolts of teal, crimson, pink, and gold cloth.
# ---------------------------------------------------------------------------
def make_rug_slk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    rd = R["red"]
    pk = R["pink"]
    yl = R["yellow"]
    bl = R["blue"]

    # 3/4 Carved cedar cabinet body: arched crown (y=3..10), top ledge, 3 shelf bays (y=11..43)
    c.poly([(8, 5), (39, 5), (42, 9), (5, 9)], cd[4])
    c.ellipse(23.5, 6, 10, 3.5, wd[4])
    c.diamond(23, 6, 3, 2, tl[4])
    c.px(23, 6, yl[5])

    # Main cabinet frame & dark interior
    c.rect(5, 9, 42, 43, wd[3])
    c.vline(5, 9, 43, cd[5])
    c.vline(6, 9, 43, cd[4])
    c.vline(41, 9, 43, wd[2])
    c.hline(5, 42, 9, cd[5])

    # Three recessed shelf cubbies
    shelf_rows = [
        (11, 19, [(8, tl), (15, rd), (22, yl), (29, pk), (35, bl)]),
        (22, 30, [(8, pk), (15, bl), (22, tl), (29, cr), (35, rd)]),
        (33, 40, [(8, yl), (15, tl), (22, rd), (29, bl)]),
    ]
    for y0, y1, bolts in shelf_rows:
        c.rect(8, y0, 39, y1, dw[1])
        c.hline(7, 40, y1 + 1, cd[5])
        # Draw stacked 3/4 horizontal fabric bolts inside cubby
        for bx, bramp in bolts:
            # Lower bolt
            c.rect(bx, y0 + 4, bx + 5, y1 - 1, bramp[3])
            c.hline(bx, bx + 5, y0 + 4, bramp[4])
            c.rect(bx + 1, y0 + 5, bx + 2, y1 - 2, cr[5])  # Spiral end core
            # Upper nestled bolt
            c.rect(bx + 1, y0 + 1, bx + 5, y0 + 3, bramp[4])
            c.px(bx + 2, y0 + 2, bramp[5])

    # Cascading unrolled crimson-and-gold silk drape flowing down right side (x=33..41, y=26..43)
    c.poly([(34, 26), (40, 26), (42, 42), (32, 42)], rd[3])
    c.vline(35, 27, 42, rd[4])
    c.vline(36, 27, 42, rd[5])
    c.vline(39, 27, 42, rd[2])
    c.hline(32, 42, 41, yl[4])
    c.hline(32, 42, 42, rd[2])

    c.shadow_under(5, 42, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(23, 6, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. de-w01-rug-lom (3x3 = 48x48, Class A)
# Tall wooden weaver's loom with half-knotted crimson-and-gold medallion carpet and yarn bobbins.
# ---------------------------------------------------------------------------
def make_rug_lom() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    nv = R["navy"]
    pk = R["pink"]

    # 3/4 Base timber sled feet extending forward (y=36..43)
    c.poly([(8, 35), (12, 35), (9, 42), (5, 42)], wd[4])
    c.poly([(35, 35), (39, 35), (42, 42), (38, 42)], wd[3])

    # Vertical heavy cedar upright posts (x=8..11 and x=36..39, y=3..38)
    c.rect(8, 3, 11, 38, wd[4])
    c.vline(8, 3, 38, cd[5])
    c.rect(36, 3, 39, 38, wd[3])
    c.vline(36, 3, 38, cd[4])

    # Top warp beam wound with ivory yarn + side ratchet wheel
    c.rect(6, 5, 41, 8, cd[4])
    c.hline(6, 41, 5, cd[6])
    c.rect(12, 5, 35, 8, cr[5])
    c.ellipse(42, 6.5, 2, 2.5, yl[3])

    # Vertical white warp threads stretched across upper half (x=13..34, y=9..21)
    for wx in range(13, 35, 2):
        c.vline(wx, 9, 21, cr[4] if wx % 4 == 1 else cr[6])

    # Middle heddle bar & hanging colorful silk yarn bobbins (y=13..18)
    c.hline(11, 36, 13, wd[4])
    c.hline(11, 36, 14, dw[2])
    bobbins = [(14, rd), (18, tl), (22, yl), (26, nv), (30, pk), (33, rd)]
    for bx, bramp in bobbins:
        c.vline(bx, 14, 15, cr[3])
        c.rect(bx - 1, 16, bx + 1, 18, bramp[4])

    # Half-knotted crimson, navy & gold medallion carpet on lower half of loom (x=13..34, y=21..34)
    c.rect(13, 21, 34, 34, tl[2])
    c.frame(14, 21, 33, 33, yl[4])
    c.rect(15, 22, 32, 32, rd[3])
    # Top jagged active weaving line
    for wx in range(15, 33, 3):
        c.px(wx, 21, rd[4])
    # Half-formed Persian diamond medallion
    c.diamond(23, 28, 6, 4, nv[2])
    c.diamond(23, 28, 3, 2, yl[4])
    c.px(23, 28, cr[6])

    # Bottom cloth roller beam
    c.rect(11, 34, 36, 36, cd[4])
    c.hline(11, 36, 34, cd[5])

    # Foreground weaver's low cedar bench (x=13..34, y=38..44) with yarn balls on seat
    c.poly([(14, 38), (33, 38), (35, 41), (12, 41)], cd[5])
    c.rect(13, 42, 34, 43, wd[3])
    c.rect(14, 43, 16, 44, wd[2])
    c.rect(31, 43, 33, 44, wd[2])
    c.ellipse(18, 39, 2, 1.5, rd[4])
    c.ellipse(22, 39, 2, 1.5, yl[4])

    c.shadow_under(6, 41, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(42, 6, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. de-w01-rug-vat (3x2 = 48x32, Class B)
# Three sunken sandstone tannery dye vats filled with vivid indigo, crimson, and saffron dye.
# ---------------------------------------------------------------------------
def make_rug_vat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    cr = R["cream"]
    st = R["stone"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    pk = R["pink"]
    og = R["orange"]
    yl = R["yellow"]
    cd = R["cedar"]

    # Carved sandstone masonry block housing 3 sunken vats (top plane y=6..18, front wall y=19..28)
    c.poly([(5, 6), (42, 6), (45, 18), (2, 18)], cr[4])
    c.hline(5, 42, 6, cr[6])
    c.rect(3, 19, 44, 28, cr[3])
    c.hline(3, 44, 19, cr[5])
    c.hline(3, 44, 28, st[2])
    # Sandstone block mortar seams
    c.hline(3, 44, 24, cr[2])
    for mx in (16, 31):
        c.vline(mx, 19, 28, cr[2])
    c.vline(9, 24, 28, cr[2])
    c.vline(24, 24, 28, cr[2])
    c.vline(38, 24, 28, cr[2])

    # Three sunken elliptical dye basins on top plane
    vats = [
        (10, 12, nv[2], bl[3], bl[5]),   # Indigo dye vat
        (24, 12, rd[1], rd[3], pk[4]),   # Crimson madder dye vat
        (37, 12, og[2], og[4], yl[5]),   # Golden saffron dye vat
    ]
    for cx, cy, deep_c, mid_c, hi_c in vats:
        c.ellipse(cx, cy, 5.5, 4.2, st[2])       # Inner stone wall rim
        c.ellipse(cx, cy + 0.5, 4.6, 3.3, deep_c)
        c.ellipse(cx - 0.5, cy + 0.5, 3.3, 2.2, mid_c)
        # Liquid surface ripple sheen
        c.hline(cx - 2, cx, cy, hi_c)
        c.px(cx + 1, cy + 1, hi_c)

    # Wet dyed silk strips draped over front rim of left (indigo) and right (saffron) vats
    c.poly([(7, 16), (11, 16), (10, 25), (6, 24)], bl[3])
    c.vline(8, 17, 24, bl[4])
    c.poly([(36, 16), (40, 16), (41, 24), (37, 25)], yl[4])
    c.vline(38, 17, 24, og[4])

    # Wooden dye stirring paddle leaning out of center crimson vat
    c.line(25, 12, 29, 3, cd[5])
    c.line(26, 12, 30, 3, cd[3])
    c.px(25, 12, rd[4])

    c.shadow_under(3, 44, 29, 30, st[1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. de-w01-rug-dry (4x3 = 64x48, Class A)
# High sun-bleached cedar pole rack fluttering with long freshly dyed teal and red silk drapes.
# ---------------------------------------------------------------------------
def make_rug_dry() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    rd = R["red"]
    yl = R["yellow"]
    bl = R["blue"]
    pk = R["pink"]
    st = R["straw"]

    # Rear drying frame posts & sandstone foot blocks (y=6..36)
    for rx_p in (11, 51):
        c.rect(rx_p - 1, 33, rx_p + 2, 36, cr[2])
        c.rect(rx_p, 6, rx_p + 1, 32, wd[3])
    c.hline(9, 54, 7, cd[4])

    # Rear row silk drapes hanging from back pole (indigo blue & saffron gold)
    for x0, x1, dr_r in ((16, 25, bl), (38, 47, yl)):
        c.poly([(x0, 7), (x1, 7), (x1 + 2, 32), (x0 + 1, 33)], dr_r[2])
        c.vline(x0 + 3, 8, 32, dr_r[3])
        c.hline(x0 + 1, x1 + 1, 32, yl[4])

    # Woven wicker laundry basket of folded dyed silk under center of rack (x=27..37, y=36..42)
    c.ellipse(32, 40, 5, 3, st[2])
    c.ellipse(32, 38, 4.5, 2, st[4])
    c.ellipse(31, 37, 2.5, 1.5, rd[4])
    c.ellipse(33, 37, 2, 1.5, tl[4])

    # Front tall cedar poles & crossbar (y=10..43)
    for fx_p in (6, 56):
        c.rect(fx_p - 1, 40, fx_p + 3, 43, cr[4])
        c.hline(fx_p - 1, fx_p + 3, 40, cr[5])
        c.rect(fx_p, 9, fx_p + 2, 39, cd[4])
        c.vline(fx_p, 9, 39, cd[6])
    # Side crossbeams connecting rear & front posts in 3/4 view
    c.line(6, 11, 11, 7, cd[5])
    c.line(57, 11, 52, 7, cd[4])
    c.hline(4, 59, 11, cd[5])
    c.hline(4, 59, 12, wd[3])

    # Three long foreground billowy silk drapes fluttering gently right
    fg_drapes = [
        (11, 22, 39, tl, yl[4]),   # Shimmering turquoise silk
        (26, 37, 40, rd, yl[4]),   # Rich crimson silk
        (41, 51, 38, pk, cr[6]),   # Rose-blush silk
    ]
    for x0, x1, y_bot, dr_r, hem_c in fg_drapes:
        for y in range(11, y_bot + 1):
            sway = int(round(1.6 * math.sin((y - 11) * 0.18)))
            for dx in range(x1 - x0 + 1):
                # Fold pleat shading
                fold = dx % 4
                if y <= 12:
                    shade = 5
                elif fold == 0:
                    shade = 4
                elif fold in (1, 2):
                    shade = 3
                else:
                    shade = 2
                c.px(x0 + dx + sway, y, dr_r[min(len(dr_r) - 1, shade)])
            if y == y_bot - 1:
                c.hline(x0 + sway, x1 + sway, y, hem_c)

    c.shadow_under(5, 10, 44, 45, R["stone"][1])
    c.shadow_under(55, 60, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. de-w01-rug-pil (2x2 = 32x32, Class B)
# Plump pile of gold-tasseled crimson, turquoise, and amber silk floor cushions.
# ---------------------------------------------------------------------------
def make_rug_pil() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    rd = R["red"]
    tl = R["teal"]
    og = R["orange"]
    yl = R["yellow"]
    nv = R["navy"]
    pk = R["pink"]
    cr = R["cream"]

    def draw_cushion(cx: int, cy: int, rx: int, ry: int, ramp: list[RGBA], trim_c: RGBA) -> None:
        c.ellipse(cx, cy + 1, rx, ry, ramp[2])
        c.ellipse(cx, cy, rx, ry - 0.5, ramp[3])
        c.ellipse(cx - 1, cy - 1, max(2, rx - 2), max(1.5, ry - 1.5), ramp[4])
        # Embroidered center tuft & piping seam
        c.hline(cx - rx + 1, cx + rx - 1, cy + 1, trim_c)
        c.px(cx, cy - 1, trim_c)
        # Gold corner tassels
        c.px(cx - rx, cy + 1, yl[4])
        c.px(cx + rx, cy + 1, yl[4])
        c.px(cx - rx, cy + 2, yl[3])
        c.px(cx + rx, cy + 2, yl[3])

    # Back royal navy bolster cushion
    draw_cushion(16, 12, 9, 4, nv, yl[4])
    # Bottom-left plump turquoise silk cushion
    draw_cushion(10, 22, 7, 5, tl, yl[4])
    # Bottom-right plump crimson silk cushion
    draw_cushion(21, 23, 7, 5, rd, yl[4])
    # Mid-left rose-pink embroidered pillow
    draw_cushion(12, 16, 6, 4, pk, cr[6])
    # Top-center golden-amber silk pillow with turquoise jewel tuft
    draw_cushion(19, 16, 6, 4, og, yl[5])
    c.px(19, 15, tl[4])

    c.shadow_under(4, 28, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(3, 23, yl[5])
    c.px_if_opaque(28, 24, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w01-rug-spn (3x2 = 48x32, Class B)
# Weaver's wooden workbench covered in colorful yarn skeins, wooden shuttles, and dye bowls.
# ---------------------------------------------------------------------------
def make_rug_spn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    pk = R["pink"]
    bl = R["blue"]

    # 3/4 Cedar workbench: lower stretcher shelf (y=24..27), legs (y=20..29), top plane (y=9..18)
    c.rect(7, 25, 40, 27, wd[2])
    # Extra yarn bundles on lower shelf
    for sx, sr in ((11, rd), (18, tl), (25, yl), (33, bl)):
        c.ellipse(sx, 25, 2.5, 1.5, sr[3])

    c.poly([(5, 9), (42, 9), (45, 18), (2, 18)], cd[4])
    c.hline(5, 42, 9, cd[6])
    c.rect(3, 19, 44, 22, wd[3])
    c.hline(3, 44, 19, dw[2])
    # Two front drawers with brass knobs
    c.rect(8, 20, 21, 21, wd[4])
    c.px(14, 20, yl[4])
    c.rect(26, 20, 39, 21, wd[4])
    c.px(32, 20, yl[4])
    # Four sturdy bench legs
    c.rect(4, 22, 7, 29, wd[3])
    c.vline(4, 22, 29, cd[4])
    c.rect(40, 22, 43, 29, wd[2])

    # Twisted colorful silk yarn skeins on left half of tabletop (x=6..21, y=10..16)
    skeins = [(8, 12, rd), (13, 11, yl), (18, 12, tl), (10, 15, pk), (16, 15, bl)]
    for sx, sy, sr in skeins:
        c.ellipse(sx, sy, 2.8, 1.6, sr[3])
        c.hline(sx - 1, sx + 1, sy - 1, sr[4])
        c.vline(sx, sy - 1, sy + 1, cr[5])  # Paper/twine skein band

    # Glazed ceramic dye bowls in upper-center (x=24..33, y=9..14)
    for bx, dye_c in ((26, rd[3]), (32, bl[3])):
        c.ellipse(bx, 11.5, 2.5, 2.0, cr[5])
        c.ellipse(bx, 11.0, 1.8, 1.2, dye_c)

    # Carved wooden boat shuttles wound with gold & crimson thread (x=23..33, y=15..17)
    c.poly([(23, 16), (26, 15), (30, 15), (32, 16), (29, 17), (25, 17)], wd[4])
    c.hline(26, 29, 16, yl[4])

    # Tabletop vertical wooden yarn swift / spool winder on right (x=36..41, y=4..16)
    c.ellipse(38.5, 16, 2.5, 1.2, wd[3])
    c.vline(38, 4, 16, cd[5])
    c.rect(36, 6, 40, 12, tl[3])
    c.vline(37, 6, 12, tl[5])
    c.hline(36, 40, 5, cd[5])
    c.hline(36, 40, 13, cd[4])

    c.shadow_under(4, 43, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(14, 20, yl[5])
    c.px_if_opaque(32, 20, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. de-w01-rug-man (2x3 = 32x48, Class A)
# Carved wooden tailor stand dressed in flowing azure-and-gold embroidered desert caftan.
# ---------------------------------------------------------------------------
def make_rug_man() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    bl = R["blue"]
    tl = R["teal"]
    nv = R["navy"]
    rd = R["red"]
    yl = R["yellow"]

    # Carved dark-cedar tripod tailor stand legs & central pole at base (y=36..44)
    c.rect(15, 34, 16, 43, wd[3])
    c.line(15, 39, 9, 44, wd[4])
    c.line(15, 40, 10, 44, wd[2])
    c.line(16, 39, 22, 44, wd[3])
    c.line(16, 40, 21, 44, wd[2])
    c.vline(15, 40, 44, cd[4])

    # Flowing Azure-and-Gold Embroidered Silk Road Caftan (y=12..37)
    # Flared lower robe skirt (y=24..37)
    c.poly([(10, 24), (21, 24), (24, 37), (7, 37)], bl[3])
    # Sunlit left folds & shaded right folds
    c.poly([(10, 24), (14, 24), (13, 37), (7, 37)], bl[4])
    c.poly([(18, 24), (21, 24), (24, 37), (19, 37)], nv[2])
    # Teal silk under-tunic & gold embroidered bottom hem border
    c.hline(7, 24, 36, yl[4])
    c.hline(7, 24, 37, tl[4])

    # Upper torso & wide flowing desert sleeves (x=5..26, y=12..24)
    c.poly([(9, 12), (22, 12), (26, 22), (22, 24), (9, 24), (5, 22)], bl[3])
    c.poly([(9, 12), (14, 12), (11, 23), (5, 22)], bl[4])
    # Sleeve cuffs trimmed in gold & turquoise
    c.line(5, 21, 8, 23, yl[4])
    c.line(26, 21, 23, 23, yl[4])

    # Gold brocade V-collar & center embroidered placket running head-to-hem
    c.rect(14, 13, 17, 36, nv[1])
    c.vline(14, 13, 36, yl[4])
    c.vline(17, 13, 36, yl[3])
    for gy in range(15, 36, 3):
        c.px(15, gy, tl[4])
        c.px(16, gy, yl[5])

    # Crimson silk waist sash & hanging golden tassel (y=23..29)
    c.rect(10, 23, 21, 25, rd[3])
    c.hline(10, 21, 23, rd[4])
    c.vline(18, 25, 29, rd[3])
    c.px(18, 30, yl[4])

    # Wooden neck knob & wrapped cream-and-gold silk turban head (x=11..20, y=3..11)
    c.rect(14, 10, 17, 12, cd[4])
    c.ellipse(15.5, 6.5, 4.5, 3.5, cr[5])
    c.ellipse(14.5, 5.5, 3.0, 2.2, cr[6])
    # Gold turban band, ruby brooch & white feather plume
    c.line(12, 8, 19, 5, yl[4])
    c.px(15, 6, rd[3])
    c.vline(15, 3, 5, cr[6])

    c.shadow_under(8, 23, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(15, 5, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. de-w01-rug-mat (3x2 = 48x32, Class B, decal=true)
# Flat vivid crimson-and-teal geometric bazaar sample carpet on sand.
# ---------------------------------------------------------------------------
def make_rug_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    mp = R["maple"]
    rd = R["red"]
    tl = R["teal"]
    nv = R["navy"]
    yl = R["yellow"]
    cr = R["cream"]
    og = R["orange"]

    # Flat top-down ground decal (NO cast drop shadow, NO vertical extrusion)
    # Soft woven dark-burgundy selvedge edge around main carpet rectangle (x=5..42, y=3..28)
    c.rect(5, 3, 42, 28, mp[0])

    # Left & right knotted cream/gold carpet fringe tassels (x=2..4 and x=43..45)
    for fy in range(4, 28, 2):
        col_f = cr[5] if (fy % 4 == 0) else yl[4]
        c.hline(2, 4, fy, col_f)
        c.px(4, fy + 1 if fy + 1 < 28 else fy, cr[3])
        c.hline(43, 45, fy, col_f)
        c.px(43, fy + 1 if fy + 1 < 28 else fy, cr[3])

    # Outer royal navy guard border (x=6..41, y=4..27)
    c.rect(6, 4, 41, 27, nv[2])
    # Wide turquoise & gold vine border (x=7..40, y=5..26)
    c.rect(7, 5, 40, 26, tl[2])
    for bx in range(8, 40, 3):
        c.px(bx, 5, yl[4])
        c.px(bx + 1, 6, tl[4])
        c.px(bx, 26, yl[4])
        c.px(bx + 1, 25, tl[4])
    for by in range(7, 25, 3):
        c.px(7, by, yl[4])
        c.px(8, by + 1, tl[4])
        c.px(40, by, yl[4])
        c.px(39, by + 1, tl[4])

    # Inner gold guard frame (x=9..38, y=7..24)
    c.frame(9, 7, 38, 24, yl[4])

    # Rich crimson Persian field (x=10..37, y=8..23)
    c.rect(10, 8, 37, 23, rd[3])
    # Subtle woven warp texture & sunlit top-left warmth
    for wy in range(8, 24):
        for wx in range(10, 38):
            if (wx + wy) % 4 == 0 and wx + wy < 34:
                c.px(wx, wy, rd[4])

    # Four ivory-and-teal corner spandrel triangles inside crimson field
    for sx, sy, dx, dy in ((10, 8, 1, 1), (37, 8, -1, 1), (10, 23, 1, -1), (37, 23, -1, -1)):
        for step in range(4):
            for k in range(4 - step):
                c.px(sx + dx * step, sy + dy * k, cr[5] if (step + k) < 2 else tl[3])

    # Central stepped Persian diamond medallion (cx=23..24, cy=15..16)
    c.diamond(23, 15, 8, 5, nv[1])
    c.diamond(24, 16, 8, 5, nv[1])
    c.diamond(23, 15, 7, 4, yl[4])
    c.diamond(24, 15, 5, 3, tl[3])
    c.diamond(23, 15, 3, 2, og[4])
    c.rect(23, 15, 24, 16, cr[6])
    # Horizontal medallion pendants left & right
    c.diamond(13, 15, 2, 1, yl[4])
    c.diamond(34, 15, 2, 1, yl[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w01-rug-stl", 4, 3, "Class A", make_rug_stl),
    ("de-w01-rug-rol", 2, 3, "Class A", make_rug_rol),
    ("de-w01-rug-slk", 3, 3, "Class A", make_rug_slk),
    ("de-w01-rug-lom", 3, 3, "Class A", make_rug_lom),
    ("de-w01-rug-vat", 3, 2, "Class B", make_rug_vat),
    ("de-w01-rug-dry", 4, 3, "Class A", make_rug_dry),
    ("de-w01-rug-pil", 2, 2, "Class B", make_rug_pil),
    ("de-w01-rug-spn", 3, 2, "Class B", make_rug_spn),
    ("de-w01-rug-man", 2, 3, "Class A", make_rug_man),
    ("de-w01-rug-mat", 3, 2, "Class B (decal)", make_rug_mat),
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
        "DE01 Grand Bazaar & Caravanserai - Batch de01_b02 Persian Carpets, Silk & Dyeing (4x QA | fable-city.json)",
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

    verify_against_catalog("de01_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
