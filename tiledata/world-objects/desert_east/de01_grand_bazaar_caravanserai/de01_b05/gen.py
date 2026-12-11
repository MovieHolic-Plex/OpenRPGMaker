#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE01 batch de01_b05.

Slug: de01_grand_bazaar_caravanserai / Batch: de01_b05
Title: 사막 찻집·물담배(시샤) 라운지·쿠션 좌석·구리 주전자 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respects decal=true on de-w01-tea-rug)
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
# 1. de-w01-tea-lng (4x2 = 64x32, Class B)
# Low carved cedar lounge divan piled with crimson, gold, and teal silk bolster pillows.
# ---------------------------------------------------------------------------
def make_tea_lng() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    nv = R["navy"]
    cr = R["cream"]

    # Carved dark-cedar scalloped backrest crest (x=7..56, y=5..13) with mother-of-pearl inlays
    c.rect(7, 7, 56, 13, wd[3])
    c.hline(7, 56, 7, cd[5])
    for cx_arch in (16, 31, 46):
        c.ellipse(cx_arch, 7, 6, 2.5, wd[4])
        c.px(cx_arch, 7, cr[6])
        c.px(cx_arch - 4, 8, yl[4])
        c.px(cx_arch + 4, 8, yl[4])

    # Plush 3/4 Tufted Crimson Silk Divan Seat Mattress (x=6..57, y=13..21)
    c.poly([(7, 13), (56, 13), (58, 21), (5, 21)], rd[3])
    c.hline(7, 56, 13, rd[4])
    # Gold brocade seat tufts & woven trim along front mattress lip
    for tx in range(12, 54, 7):
        c.px(tx, 17, yl[4])
        c.px(tx + 3, 19, rd[2])
    c.hline(5, 58, 21, yl[4])

    # Array of Silk Pillows & Cylindrical Bolsters along backrest & sides
    # Cylindrical bolsters at left & right armrests (x=7..12, x=51..56)
    c.ellipse(9.5, 16.5, 2.8, 3.8, yl[3])
    c.ellipse(9.0, 16.0, 1.8, 2.6, yl[4])
    c.ellipse(53.5, 16.5, 2.8, 3.8, yl[3])
    c.ellipse(53.0, 16.0, 1.8, 2.6, yl[4])

    # Back row of embroidered silk throw cushions
    pillows = [
        (16, 12, tl, yl[4]),
        (24, 12, rd, yl[5]),
        (32, 12, nv, yl[4]),
        (40, 12, yl, rd[3]),
        (47, 12, tl, cr[6]),
    ]
    for px0, py0, pr, trim_c in pillows:
        c.ellipse(px0, py0, 4.0, 3.0, pr[3])
        c.ellipse(px0 - 0.6, py0 - 0.5, 2.6, 1.8, pr[4])
        c.px(px0, py0, trim_c)

    # Carved cedar armrests (left x=3..6, right x=57..60, y=12..25)
    c.rect(3, 13, 6, 25, wd[4])
    c.vline(3, 13, 25, cd[5])
    c.px(4, 12, yl[4])
    c.rect(57, 13, 60, 25, wd[3])
    c.vline(57, 13, 25, cd[4])
    c.px(58, 12, yl[4])

    # Front carved cedar base rail, fringed tapestry valance & turned feet (y=22..28)
    c.rect(6, 22, 57, 25, wd[2])
    c.rect(12, 22, 51, 24, nv[2])
    for fx in range(13, 51, 3):
        c.px(fx, 25, yl[4])
    for lx in (4, 20, 42, 56):
        c.rect(lx, 26, lx + 3, 28, wd[3])

    c.shadow_under(4, 59, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 2. de-w01-tea-tbl (2x2 = 32x32, Class B)
# Ornate octagonal mother-of-pearl inlaid low table holding brass teapot and tiny tea glasses.
# ---------------------------------------------------------------------------
def make_tea_tbl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]

    # Octagonal carved dark-walnut mashrabiya base with Moorish arch cutouts (x=6..25, y=17..28)
    c.rect(6, 17, 25, 27, dw[3])
    c.vline(6, 17, 27, wd[4])
    c.vline(11, 18, 27, cd[4])
    c.vline(20, 18, 27, wd[3])
    # Mother-of-pearl lattice dots & arched leg openings
    for ax in (8, 15, 22):
        c.rect(ax, 24, ax + 1, 27, dw[1])
        c.px(ax, 20, cr[6])
        c.px(ax + 1, 21, tl[4])

    # 3/4 Octagonal Tabletop inlaid with mother-of-pearl & turquoise geometric border (x=4..27, y=9..18)
    c.chamfer_rect(4, 9, 27, 18, 4, wd[3])
    c.chamfer_rect(5, 10, 26, 17, 3, dw[2])
    # Mother-of-pearl ivory star & diamond rim inlays
    for ix, iy in ((9, 10), (15, 10), (22, 10), (6, 13), (25, 13), (9, 17), (16, 17), (22, 17)):
        c.px(ix, iy, cr[6])
    c.px(12, 10, tl[4])
    c.px(19, 17, tl[4])

    # Round hammered brass serving tray in center of tabletop
    c.ellipse(15.5, 13.5, 6.5, 3.0, yl[2])
    c.ellipse(15.5, 13.2, 5.5, 2.3, yl[3])

    # Gleaming Brass Moroccan Teapot on left-center of tray (x=11..16, y=6..14)
    c.ellipse(13.5, 11.5, 2.3, 2.3, yl[4])
    c.vline(13, 7, 9, yl[4])
    c.px(13, 6, og[4])
    c.line(11, 9, 12, 11, yl[4])  # Spout
    c.vline(16, 9, 12, og[3])     # Handle

    # Two tiny glass mint-tea cups glowing amber on right of tray (x=18..21, y=11..14)
    for gx in (18, 20):
        c.px(gx, 12, R["white"][6])
        c.px(gx, 13, og[4])

    c.shadow_under(6, 25, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline brass teapot & mother-of-pearl glints
    c.px_if_opaque(13, 10, R["white"][6])
    c.px_if_opaque(13, 7, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. de-w01-tea-shs (1x2 = 16x32, Class A)
# Tall gleaming brass-and-turquoise glass shisha pipe coiled with red velvet hose.
# ---------------------------------------------------------------------------
def make_tea_shs() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"][0]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    br = R["brick"]

    # Bell-shaped translucent turquoise glass water base (x=4..11, y=20..29)
    c.poly([(6, 20), (9, 20), (11, 27), (10, 29), (5, 29), (4, 27)], tl[3])
    c.poly([(6, 20), (8, 20), (7, 28), (5, 28)], tl[4])
    c.hline(4, 11, 26, yl[4])  # Gold painted band around glass bell
    c.hline(5, 10, 29, yl[3])

    # Turned gleaming brass central stem & wide ash saucer (x=5..10, y=8..20)
    c.rect(7, 9, 8, 20, yl[3])
    c.vline(7, 9, 20, yl[4])
    c.hline(6, 9, 15, og[3])
    c.hline(5, 10, 10, yl[4])  # Brass ash plate

    # Clay tobacco chillum bowl & glowing orange charcoal ember at top (x=6..9, y=4..9)
    c.rect(6, 6, 9, 9, br[3])
    c.hline(6, 9, 5, og[4])
    c.hline(7, 8, 4, yl[5])

    # Coiled crimson velvet hose looping from hose port (x=9, y=18) down right & across front
    c.line(9, 18, 12, 21, rd[3])
    c.vline(12, 21, 26, rd[3])
    c.hline(9, 12, 27, rd[2])
    # Slender brass mouthpiece tip resting upward on left (x=3..4, y=16..23)
    c.line(6, 18, 3, 21, rd[4])
    c.vline(3, 15, 19, yl[4])

    c.shadow_under(4, 12, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline charcoal ember, brass stem & glass water glints
    c.px_if_opaque(7, 4, R["white"][6])
    c.px_if_opaque(7, 13, yl[5])
    c.px_if_opaque(6, 24, tl[5])
    return c


# ---------------------------------------------------------------------------
# 4. de-w01-tea-brw (3x2 = 48x32, Class B)
# Embossed copper sand-bed coffee brazier brewing long-handled brass cezve pots in hot sand.
# ---------------------------------------------------------------------------
def make_tea_brw() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    cr = R["cream"]
    tl = R["teal"]

    # Lower carved cedar & brick hearth stand (x=4..43, y=19..28)
    c.rect(4, 19, 43, 28, wd[3])
    c.hline(4, 43, 19, dw[2])
    # Glowing charcoal firebox slot in front center
    c.rect(18, 22, 28, 26, dw[1])
    c.hline(20, 26, 25, og[4])
    c.px(23, 24, yl[5])

    # Upper 3/4 Embossed Hammered Copper Sand Brazier Pan (x=3..44, y=9..19)
    c.poly([(6, 9), (41, 9), (44, 18), (3, 18)], rt[4])
    c.hline(3, 44, 18, og[3])
    c.rect(4, 18, 43, 20, rt[3])
    # Embossed brass studs along copper rim
    for sx in range(7, 42, 5):
        c.px(sx, 19, yl[4])

    # Heated Golden-Ochre Desert Sand Bed inside pan (x=7..33, y=10..17)
    c.poly([(8, 10), (32, 10), (34, 17), (6, 17)], cr[4])
    c.ellipse(20, 14, 9, 2.8, og[4])
    c.ellipse(20, 14, 5, 1.6, cr[5])

    # Three brass/copper Turkish cezve coffee pots nestled in hot sand with long angled handles!
    cezves = [
        (12, 13, yl, 7, 9),
        (21, 14, og, 16, 10),
        (29, 13, yl, 34, 9),
    ]
    for cx_p, cy_p, pr, hx, hy in cezves:
        c.poly([(cx_p - 2, cy_p + 2), (cx_p + 2, cy_p + 2), (cx_p + 1, cy_p - 2), (cx_p - 1, cy_p - 2)], pr[4])
        c.hline(cx_p - 1, cx_p + 1, cy_p - 2, dw[2])  # Rich dark coffee crema foam
        c.line(cx_p, cy_p - 1, hx, hy, cd[5])         # Long wooden/brass cezve handle

    # Side shelf area on right of copper counter holding turquoise coffee tin & tiny cups (x=35..41, y=9..16)
    c.rect(36, 9, 39, 13, tl[3])
    c.hline(36, 39, 9, yl[4])
    c.rect(37, 15, 38, 16, cr[6])
    c.rect(40, 15, 41, 16, cr[6])

    c.shadow_under(4, 43, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline brass pot & ember glints
    c.px_if_opaque(12, 13, yl[5])
    c.px_if_opaque(21, 14, og[5])
    c.px_if_opaque(29, 13, R["white"][6])
    c.px_if_opaque(23, 24, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. de-w01-tea-can (4x4 = 64x64, Class A)
# Breezy four-post wooden tea pavilion draped with sheer cream and crimson silk curtains.
# ---------------------------------------------------------------------------
def make_tea_can() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    yl = R["yellow"]
    tl = R["teal"]
    og = R["orange"]

    # Rear two cedar pavilion posts & sandstone plinths (shorter/higher y for 3/4 interior depth, y=18..47)
    for rx_p, tie_dir in ((12, 1), (50, -1)):
        c.rect(rx_p - 1, 43, rx_p + 3, 47, cr[3])
        c.hline(rx_p - 1, rx_p + 3, 43, cr[5])
        c.rect(rx_p, 18, rx_p + 2, 42, wd[2])
        c.vline(rx_p, 18, 42, cd[3])
        # Sheer cream rear silk curtain tied back to post
        c.poly(
            [
                (rx_p, 20),
                (rx_p + tie_dir * 7, 20),
                (rx_p + tie_dir * 3, 33),
                (rx_p + tie_dir * 4, 42),
                (rx_p, 42),
            ],
            cr[4],
        )
        c.hline(rx_p, rx_p + tie_dir * 3, 33, yl[4])

    # Rear eave crossbeam
    c.hline(12, 52, 19, wd[2])

    # Central Hanging Pierced-Brass Moroccan Star Chandelier under pergola roof (cx=31, y=21..31)
    c.vline(31, 21, 24, yl[3])
    c.diamond(31, 27, 4, 4, yl[3])
    c.rect(29, 25, 33, 29, og[4])
    c.px(31, 32, yl[4])

    # Foreground Two Tall Carved Cedar Posts + Turquoise-Inlaid Sandstone Plinths (y=19..59)
    for fx_p, tie_dir in ((6, 1), (55, -1)):
        c.rect(fx_p - 1, 54, fx_p + 3, 59, cr[3])
        c.hline(fx_p - 1, fx_p + 3, 54, cr[5])
        c.rect(fx_p, 56, fx_p + 2, 57, tl[3])
        c.rect(fx_p, 19, fx_p + 2, 53, wd[4])
        c.vline(fx_p, 19, 53, cd[5])

        # Lush layered Crimson & Sheer Cream Silk Curtains gathered with golden tie-back cords!
        x_in = fx_p + 2 if tie_dir == 1 else fx_p
        # Inner sheer cream curtain swag
        c.poly(
            [
                (x_in, 22),
                (x_in + tie_dir * 10, 22),
                (x_in + tie_dir * 4, 38),
                (x_in + tie_dir * 6, 52),
                (x_in + tie_dir * 1, 52),
            ],
            cr[5],
        )
        # Outer rich crimson silk curtain gathered to post at y=38
        c.poly(
            [
                (fx_p, 22),
                (x_in + tie_dir * 6, 22),
                (fx_p + 1 + tie_dir * 2, 38),
                (x_in + tie_dir * 3, 53),
                (fx_p, 53),
            ],
            rd[3],
        )
        c.vline(fx_p + 1, 23, 52, rd[4])
        # Golden silk sash tie-back & hanging tassel at waist of curtain
        c.hline(fx_p, fx_p + 2 + max(0, tie_dir * 2), 38, yl[4])
        c.px(fx_p + 1 + tie_dir * 2, 39, yl[5])
        c.hline(fx_p, x_in + tie_dir * 3, 52, yl[4])

    # 3/4 Open Cedar Pergola Slatted Roof interwoven with billowing Cream & Crimson Silk Canopy Strips (y=4..21)
    c.poly([(10, 5), (53, 5), (60, 20), (3, 20)], wd[3])
    # Woven alternating sheer cream & crimson silk fabric runners across roof plane
    for y in range(6, 20):
        t = (y - 6) / 14.0
        xl = int(round(11 + (5 - 11) * t))
        xr = int(round(52 + (58 - 52) * t))
        for x in range(xl, xr + 1):
            band = ((x - xl) // 6) % 3
            if band == 0:
                col = cr[6 if y < 10 else 5]
            elif band == 1:
                col = rd[4 if y < 11 else 3]
            else:
                col = cd[5 if (y % 3 == 0) else 3]  # Exposed sunlit pergola rafters
            c.px(x, y, col)
    # Timber roof perimeter beams & 4 brass corner spire finials
    c.hline(10, 53, 5, cd[6])
    c.hline(3, 60, 20, cd[5])
    c.hline(3, 60, 21, wd[2])
    for fx_fin, fy_fin in ((10, 3), (53, 3), (4, 18), (59, 18)):
        c.rect(fx_fin, fy_fin, fx_fin + 1, fy_fin + 1, yl[4])

    # Scalloped crimson-and-gold pelmet valance hanging along front eave (y=22..24)
    for x in range(4, 60):
        mod = (x - 4) % 6
        c.px(x, 22, rd[3])
        if 1 <= mod <= 4:
            c.px(x, 23, rd[2])
        if mod == 2:
            c.px(x, 24, yl[4])

    c.shadow_under(5, 11, 59, 60, R["stone"][1])
    c.shadow_under(54, 60, 59, 60, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline star chandelier & finial glints
    c.px_if_opaque(31, 27, R["white"][6])
    c.px_if_opaque(30, 27, yl[5])
    c.px_if_opaque(31, 26, yl[5])
    c.px_if_opaque(10, 3, yl[5])
    c.px_if_opaque(53, 3, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w01-tea-shf (3x3 = 48x48, Class A)
# Arched carved cedar tea-house wall cabinet displaying gleaming brass ewers and spice jars.
# ---------------------------------------------------------------------------
def make_tea_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    bl = R["blue"]
    rd = R["red"]

    # Arched Moorish Crown Pediment inlaid with turquoise & gold geometric star (y=3..11)
    c.ellipse(23.5, 10, 15, 7, wd[4])
    c.ellipse(23.5, 10, 12, 5, tl[2])
    c.diamond(23, 7, 3, 2, yl[4])
    c.px(23, 7, cr[6])

    # Main 3/4 Cedar Cabinet Body (x=6..41, y=10..43)
    c.rect(6, 10, 41, 43, wd[3])
    c.vline(6, 10, 43, cd[5])
    c.vline(7, 10, 43, cd[4])
    c.vline(40, 10, 43, wd[2])
    c.hline(5, 42, 10, cd[5])

    # Upper Open Display Shelf (y=12..21) with scalloped Moorish top arch trim
    c.rect(9, 12, 38, 21, dw[1])
    c.hline(8, 39, 22, cd[5])
    # Gleaming tall brass ewers & copper teapots on upper shelf
    for ex, er in ((13, yl), (23, og), (33, yl)):
        c.ellipse(ex, 19, 2.3, 2.2, er[4])
        c.vline(ex, 14, 16, er[4])
        c.px(ex - 2, 17, er[3])
        c.vline(ex + 2, 16, 19, yl[3])

    # Middle Open Display Shelf (y=24..32): Porcelain tea bowls & sealed colorful spice jars
    c.rect(9, 24, 38, 32, dw[1])
    c.hline(8, 39, 33, cd[5])
    jars = [(11, tl), (17, rd), (23, cr), (29, bl), (34, yl)]
    for jx, jr in jars:
        c.rect(jx, 27, jx + 3, 31, jr[4])
        c.hline(jx, jx + 3, 26, yl[4])

    # Lower Double Mashrabiya Cupboard Doors (y=34..42)
    c.rect(9, 35, 22, 41, wd[4])
    c.frame(9, 35, 22, 41, dw[2])
    c.diamond(15, 38, 2, 2, cd[5])
    c.px(20, 38, yl[4])

    c.rect(25, 35, 38, 41, wd[4])
    c.frame(25, 35, 38, 41, dw[2])
    c.diamond(31, 38, 2, 2, cd[5])
    c.px(27, 38, yl[4])

    c.shadow_under(6, 41, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline brass ewer glints
    c.px_if_opaque(12, 18, R["white"][6])
    c.px_if_opaque(22, 18, yl[5])
    c.px_if_opaque(32, 18, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 7. de-w01-tea-tr1 (2x2 = 32x32, Class B)
# Hammered brass tray resting on folding wood legs set with baklava pastries and mint tea.
# ---------------------------------------------------------------------------
def make_tea_tr1() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    gn = R["green"]
    cr = R["cream"]
    st = R["steel"]

    # Folding X-frame carved cedar stand legs beneath tray (x=7..24, y=16..28)
    c.line(8, 16, 22, 28, wd[3])
    c.line(9, 16, 23, 28, cd[4])
    c.line(23, 16, 9, 28, wd[3])
    c.line(22, 16, 8, 28, cd[4])
    c.hline(8, 23, 26, wd[2])

    # Wide Circular Hammered Brass Tray (cx=15.5, cy=14, rx=11.5, ry=5.2)
    c.ellipse(15.5, 14.5, 11.5, 5.2, og[3])
    c.ellipse(15.5, 13.8, 11.2, 4.8, yl[3])
    c.ellipse(15.5, 14.0, 9.5, 3.8, yl[4])

    # Left: Porcelain saucer stacked with golden honey baklava diamonds dusted in green pistachio!
    c.ellipse(11, 14, 3.8, 2.0, cr[6])
    for bx, by in ((9, 13), (11, 12), (13, 13), (11, 14)):
        c.rect(bx, by, bx + 1, by + 1, og[4])
        c.px(bx, by, gn[4])  # Crushed green pistachio topping

    # Right-back: Gleaming silver/brass Moroccan mint teapot (x=18..23, y=7..14)
    c.ellipse(20, 11.5, 2.4, 2.5, st[5])
    c.vline(20, 7, 9, st[6])
    c.px(20, 6, yl[4])
    c.line(17, 9, 18, 11, st[5])
    c.vline(23, 9, 12, st[4])

    # Fresh green mint sprig & two tiny amber tea glasses at front-right
    c.hline(15, 16, 11, gn[4])
    for gx in (16, 19):
        c.px(gx, 14, R["white"][6])
        c.px(gx, 15, og[4])

    c.shadow_under(7, 24, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline tray rim & teapot glints
    c.px_if_opaque(6, 13, yl[5])
    c.px_if_opaque(19, 10, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 8. de-w01-tea-cnd (1x3 = 16x48, Class A)
# Pierced brass standing star-lantern casting warm amber and turquoise light.
# ---------------------------------------------------------------------------
def make_tea_cnd() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ink = R["ink"][0]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    dw = R["darkwood"]

    # Octagonal brass-and-turquoise pedestal foot (x=3..12, y=39..44)
    c.rect(3, 42, 12, 44, yl[2])
    c.hline(3, 12, 42, yl[4])
    c.rect(5, 39, 10, 41, tl[3])
    c.hline(5, 10, 39, yl[3])

    # Slender turned brass floor-stand shaft with ornamental rings (x=7..8, y=18..38)
    c.rect(7, 18, 8, 38, yl[3])
    c.vline(7, 18, 38, yl[4])
    for ry in (22, 28, 34):
        c.hline(6, 9, ry, og[3])

    # 8-Pointed Pierced-Brass & Stained-Glass Moroccan Star Lantern Head (cx=7.5, cy=11, y=4..18)
    # Outer brass 8-point star geometry (overlapping diamond + square)
    c.diamond(7, 11, 5, 6, yl[3])
    c.diamond(8, 11, 5, 6, yl[3])
    c.rect(4, 8, 11, 14, yl[3])
    # Stained-glass turquoise outer star tips
    for tx, ty in ((7, 6), (7, 16), (3, 11), (12, 11)):
        c.px(tx, ty, tl[4])
    # Warm glowing amber-gold pierced center core
    c.rect(5, 9, 10, 13, og[4])
    c.rect(6, 10, 9, 12, yl[4])

    # Top brass crescent/spire finial (y=2..4)
    c.vline(7, 2, 4, yl[4])

    c.shadow_under(3, 12, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline star lantern core & turquoise point glints
    c.px_if_opaque(7, 11, R["white"][6])
    c.px_if_opaque(8, 11, yl[5])
    c.px_if_opaque(7, 6, tl[5])
    c.px_if_opaque(3, 11, tl[5])
    c.px_if_opaque(12, 11, tl[5])
    return c


# ---------------------------------------------------------------------------
# 9. de-w01-tea-chs (2x2 = 32x32, Class B)
# Inlaid geometric cedar tabletop open to a carved backgammon board with ivory dice.
# ---------------------------------------------------------------------------
def make_tea_chs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]

    # 3/4 Carved Cedar Game Table (top y=7..19, arched apron & legs y=20..28)
    c.poly([(5, 7), (26, 7), (29, 19), (2, 19)], cd[4])
    c.hline(5, 26, 7, cd[6])
    c.rect(3, 20, 28, 23, wd[3])
    c.hline(3, 28, 20, dw[2])
    c.rect(4, 24, 7, 28, wd[3])
    c.rect(24, 24, 27, 28, wd[2])
    # Mother-of-pearl inlay dots on front apron
    for ix in (10, 15, 21):
        c.px(ix, 21, cr[6])

    # Open Hinged Backgammon (Tavla) Board inset on tabletop (x=6..25, y=9..17)
    c.rect(6, 9, 25, 17, dw[2])
    c.rect(7, 10, 14, 16, cr[4])   # Left court
    c.rect(17, 10, 24, 16, cr[4])  # Right court
    c.vline(15, 9, 17, wd[4])      # Central hinge bar
    c.vline(16, 9, 17, dw[3])

    # Alternating crimson & darkwood triangular backgammon points top & bottom
    for idx, px0 in enumerate([7, 9, 11, 13, 17, 19, 21, 23]):
        col_pt = rd[3] if idx % 2 == 0 else dw[3]
        c.vline(px0, 10, 11, col_pt)
        c.vline(px0, 15, 16, dw[3] if idx % 2 == 0 else rd[3])

    # Ivory & dark game checkers + two tiny white ivory dice in center!
    c.px(8, 10, wh[6])
    c.px(8, 11, wh[6])
    c.px(23, 16, wh[6])
    c.px(11, 16, rd[4])
    # Pair of ivory dice
    c.px(12, 13, wh[6])
    c.px(19, 13, wh[6])

    # Tiny brass rimmed mint-tea glass resting at front-right corner of table
    c.px(26, 17, yl[4])
    c.px(26, 16, R["orange"][4])

    c.shadow_under(4, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    c.px_if_opaque(26, 17, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. de-w01-tea-rug (3x3 = 48x48, Class B, decal=true)
# Flat round woven Arabian geometric lounge carpet accented with gold fringe.
# ---------------------------------------------------------------------------
def make_tea_rug() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    mp = R["maple"]
    nv = R["navy"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    # Flat top-down round carpet ground decal (NO drop shadow, NO vertical extrusion)
    cx, cy = 23.5, 23.5
    for y in range(48):
        for x in range(48):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            sector = int(round((ang + math.pi) / (2.0 * math.pi) * 32)) % 32

            if 19.8 < r <= 21.6:
                # Radial gold-and-cream knotted outer fringe around circular carpet
                if sector % 2 == 0:
                    c.px(x, y, yl[4] if (sector % 4 == 0) else cr[5])
            elif 18.8 < r <= 19.8:
                # Dark burgundy woven selvedge edge
                c.px(x, y, mp[0])
            elif 15.6 < r <= 18.8:
                # Deep royal-navy outer border with 16 repeating gold & turquoise rosettes
                is_rosette = (sector % 2 == 0) and (16.6 <= r <= 17.9)
                if is_rosette:
                    c.px(x, y, yl[4] if (sector % 4 == 0) else tl[4])
                else:
                    c.px(x, y, nv[2])
            elif 14.5 < r <= 15.6:
                # Golden circular guard ring
                c.px(x, y, yl[4])
            elif 8.5 < r <= 14.5:
                # Vivid crimson main circular field with 8 radial geometric petal motifs
                ang8 = abs(((ang + math.pi) / (math.pi * 0.25)) % 1.0 - 0.5)
                if 10.2 <= r <= 13.0 and ang8 < 0.14:
                    c.px(x, y, tl[3] if r < 11.6 else cr[5])
                else:
                    c.px(x, y, rd[4] if (dx + dy < -2 and (x + y) % 3 == 0) else rd[3])
            elif r <= 8.5:
                c.px(x, y, nv[1])

    # Crisp pixel-perfect 8-pointed Arabian Star Medallion in center (cx=23..24, cy=23..24)
    c.rect(18, 18, 29, 29, yl[4])
    c.diamond(23, 23, 7, 7, yl[4])
    c.diamond(24, 24, 7, 7, yl[4])
    c.rect(19, 19, 28, 28, tl[3])
    c.diamond(23, 23, 5, 5, og[4])
    c.diamond(24, 24, 5, 5, og[4])
    c.diamond(23, 23, 3, 3, nv[2])
    c.rect(23, 23, 24, 24, cr[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w01-tea-lng", 4, 2, "Class B", make_tea_lng),
    ("de-w01-tea-tbl", 2, 2, "Class B", make_tea_tbl),
    ("de-w01-tea-shs", 1, 2, "Class A", make_tea_shs),
    ("de-w01-tea-brw", 3, 2, "Class B", make_tea_brw),
    ("de-w01-tea-can", 4, 4, "Class A", make_tea_can),
    ("de-w01-tea-shf", 3, 3, "Class A", make_tea_shf),
    ("de-w01-tea-tr1", 2, 2, "Class B", make_tea_tr1),
    ("de-w01-tea-cnd", 1, 3, "Class A", make_tea_cnd),
    ("de-w01-tea-chs", 2, 2, "Class B", make_tea_chs),
    ("de-w01-tea-rug", 3, 3, "Class B (decal)", make_tea_rug),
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
    cell_w, cell_h = 320, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE01 Grand Bazaar & Caravanserai - Batch de01_b05 Desert Tea House & Shisha Lounge (4x QA | fable-city.json)",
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

        stage_top = y0 + 10
        stage_zone_h = 264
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

    verify_against_catalog("de01_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
