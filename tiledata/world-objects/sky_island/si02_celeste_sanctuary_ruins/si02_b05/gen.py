#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI02 batch si02_b05.

Slug: si02_celeste_sanctuary_ruins / Batch: si02_b05
Title: 천공 도서관·성전 서가·부유 고서·황금 독서대 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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

INK_DARK = R["ink"][0]
INK_MID = R["ink"][1]
SHADOW_COL = R["stone"][1]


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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA | None) -> None:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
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

    def sparkle(self, cx: int, cy: int, core: RGBA, ray: RGBA) -> None:
        self.px(cx, cy, core)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            self.px(cx + dx, cy + dy, ray)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_marble_base_34(c: Canvas, x0: int, y0: int, x1: int, y1: int, top_h: int = 3) -> None:
    W, CW, G, Y = R["white"], R["coolwhite"], R["orange"], R["yellow"]
    c.chamfer_rect(x0 - 1, y1 - 2, x1 + 1, y1, 1, CW[2])
    ys = min(y1 - 2, y0 + top_h)
    c.chamfer_rect(x0, y0, x1, ys, 1, W[6])
    width = max(1, x1 - x0)
    for y in range(ys + 1, y1 - 1):
        for x in range(x0, x1 + 1):
            t = (x - x0) / width
            c.px(x, y, W[5] if t < 0.25 else (W[4] if t < 0.65 else CW[3]))
    c.hline(x0 + 1, x1 - 1, ys + 1, G[4])
    c.px(x0 + 2, ys + 1, Y[5])


# ---------------------------------------------------------------------------
# 10 Sky-Library & Sanctuary Scriptorium Pieces for Batch si02_b05
# ---------------------------------------------------------------------------

def make_lib_shf() -> Canvas:
    """si-w02-lib-shf (3x4 = 48x64): Tall arched white-and-cedar sanctuary bookcase packed with azure, cream & gold tomes."""
    c = Canvas(3, 4)
    W, CW, CD, DW, G, Y, B, CR, RD, TL, GL = (
        R["white"], R["coolwhite"], R["cedar"], R["darkwood"], R["orange"], R["yellow"],
        R["blue"], R["cream"], R["red"], R["teal"], R["glass"]
    )

    # Stepped 3/4 white-marble bookcase plinth (y=54..61)
    draw_marble_base_34(c, 5, 54, 42, 61, top_h=3)

    # Arched white-marble & gold outer architectural frame with 3/4 upper roof thickness (y=3..55)
    # 3/4 arch top thickness plane (y=3..14)
    c.ellipse(23.5, 16.0, 18.5, 13.0, W[6])
    c.rect(5, 14, 42, 55, W[5])
    # Fluted marble side pilasters (x=5..9 and x=38..42)
    for px0, is_l in ((5, True), (38, False)):
        c.rect(px0, 15, px0 + 4, 54, W[5] if is_l else W[4])
        c.vline(px0 + 1, 16, 53, W[6] if is_l else W[5])
        c.vline(px0 + 3, 16, 53, CW[3] if is_l else CW[2])
        c.hline(px0, px0 + 4, 15, G[4])

    # Gilded arch molding & sunburst keystone at top (cx=23.5, y=5..15)
    c.ellipse(23.5, 18.0, 14.8, 11.5, G[4])
    c.rect(9, 18, 38, 54, G[3])
    # Warm dark-cedar recessed interior alcove
    c.ellipse(23.5, 18.5, 13.5, 10.2, DW[2])
    c.rect(10, 18, 37, 53, DW[2])
    # Keystone crest
    c.poly([(21, 5), (26, 5), (25, 10), (22, 10)], Y[5])
    c.px(23, 7, GL[6])

    # Top arched display niche (y=9..21): glowing azure globe + stacked scroll & codex
    c.hline(10, 37, 21, CD[4])
    c.hline(10, 37, 22, CD[2])
    c.ellipse(23.5, 16.5, 3.2, 3.2, TL[4])
    c.ellipse(23.0, 16.0, 2.0, 2.0, GL[6])
    c.px(22, 15, W[6])
    c.rect(22, 19, 25, 20, G[4])
    # Leaning tomes flanking the orb in top arch
    c.rect(13, 14, 15, 20, B[4])
    c.hline(13, 15, 16, Y[5])
    c.rect(16, 15, 18, 20, CR[5])
    c.rect(30, 15, 32, 20, G[4])
    c.rect(33, 14, 34, 20, B[3])

    # Three dense horizontal cedar bookshelves packed with azure, cream, gold & rubricated tomes!
    shelves = [
        (31, [
            (11, 2, 8, B[4], Y[5]), (13, 3, 9, CR[5], G[4]), (16, 2, 7, B[3], Y[4]),
            (18, 3, 8, G[4], Y[5]), (21, 2, 9, B[5], W[6]), (23, 3, 8, CR[6], B[4]),
            (26, 2, 7, RD[3], Y[5]), (28, 3, 9, B[4], Y[5]), (31, 2, 8, TL[3], GL[6]),
            (33, 3, 8, CR[4], G[4]),
        ]),
        (42, [
            (11, 3, 9, CR[5], B[4]), (14, 2, 8, B[3], Y[5]), (16, 3, 9, B[4], Y[5]),
            (19, 2, 7, G[4], W[6]), (21, 3, 8, CR[6], G[4]), (24, 2, 9, B[5], Y[5]),
            (26, 2, 8, B[3], Y[4]), (28, 3, 7, RD[4], Y[5]), (31, 3, 9, CR[5], G[4]),
            (34, 2, 8, B[4], Y[5]),
        ]),
        (52, [
            (11, 3, 8, B[4], Y[5]), (14, 3, 9, G[4], Y[5]), (17, 2, 8, CR[5], B[4]),
            (19, 3, 9, B[3], Y[5]), (22, 3, 8, TL[3], Y[5]), (25, 3, 9, CR[6], G[4]),
            (28, 2, 7, B[5], W[6]), (30, 3, 9, B[4], Y[5]), (33, 3, 8, CR[4], G[3]),
        ]),
    ]
    for sy, books in shelves:
        # Cedar shelf plank with 3/4 sunlit front lip
        c.hline(10, 37, sy, CD[5])
        c.hline(10, 37, sy + 1, CD[3])
        for bx, bw, bh, col_spine, col_band in books:
            y_top = sy - bh
            c.rect(bx, y_top, bx + bw - 1, sy - 1, col_spine)
            c.hline(bx, bx + bw - 1, y_top, CR[6])       # sunlit top page edge!
            c.hline(bx, bx + bw - 1, y_top + 2, col_band)
            c.hline(bx, bx + bw - 1, sy - 2, col_band)

    c.outline_silhouette(INK_DARK, 1, 1, 46, 62)
    c.shadow_ellipse(23.5, 62.2, 20.0, 1.4, SHADOW_COL)
    return c


def make_lib_lct() -> Canvas:
    """si-w02-lib-lct (2x3 = 32x48): Gilded wing-shaped lectern supporting an open illuminated celestial codex."""
    c = Canvas(2, 3)
    W, CW, G, Y, B, CR, TL, GL = (
        R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["cream"], R["teal"], R["glass"]
    )

    # Stepped 3/4 marble & gold lectern base (y=37..45)
    draw_marble_base_34(c, 7, 37, 24, 45, top_h=3)

    # Fluted marble & gilded-collar pedestal stem (x=13..18, y=23..37)
    for y in range(24, 38):
        c.px(13, y, W[6])
        c.px(14, y, W[5])
        c.px(15, y, CW[3])
        c.px(16, y, W[5])
        c.px(17, y, CW[3])
        c.px(18, y, CW[2])
    c.hline(12, 19, 30, G[4])
    c.px(13, 30, Y[5])
    c.rect(12, 22, 19, 24, G[4])

    # Outspread gilded angel-wing book cradle (x=4..27, y=13..24)
    c.poly([(14, 23), (4, 16), (5, 12), (14, 17)], Y[5])
    c.poly([(17, 23), (27, 16), (26, 12), (17, 17)], G[4])
    for fy in (15, 18, 20):
        c.hline(6, 13, fy, G[4])
        c.hline(18, 25, fy, G[3])
    # Golden lower book-lip ledge across front (y=18..19)
    c.hline(7, 24, 19, Y[5])
    c.hline(7, 24, 20, G[3])

    # Open illuminated celestial codex resting on slanted wing lectern (x=6..25, y=6..18)
    # Azure & gold outer cover edge
    c.chamfer_rect(6, 6, 25, 18, 1, B[3])
    # Left & right open cream-parchment pages (x=7..15 and x=16..24, y=7..17)
    c.rect(7, 7, 15, 17, CR[6])
    c.rect(16, 7, 24, 17, CR[5])
    c.vline(15, 7, 17, CR[3])  # center gutter crease
    # Left page illumination: golden sun wheel & cyan border
    c.rect(9, 9, 12, 12, Y[5])
    c.px(10, 10, G[5])
    c.px(11, 10, GL[6])
    c.hline(9, 13, 14, TL[4])
    c.hline(9, 13, 15, CR[3])
    # Right page illumination: rubric header & script lines
    c.hline(18, 22, 9, R["red"][4])
    for ly in (11, 13, 15):
        c.hline(18, 22, ly, CW[2])
    # Dangling azure & golden silk ribbon bookmarks over front lip (y=18..23)
    c.vline(14, 18, 23, B[4])
    c.px(14, 23, Y[5])
    c.vline(17, 18, 22, Y[5])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 46)
    c.shadow_ellipse(15.5, 46.0, 10.5, 1.3, SHADOW_COL)
    c.sparkle(11, 5, W[6], Y[5])
    return c


def make_lib_flt() -> Canvas:
    """si-w02-lib-flt (2x3 = 32x48): Small marble pedestal with open golden-paged tome floating above glowing teal sparkles."""
    c = Canvas(2, 3)
    W, CW, G, Y, B, TL, GL = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["teal"], R["glass"]

    # Small 3/4 fluted white-marble pedestal (y=28..45)
    draw_marble_base_34(c, 7, 28, 24, 45, top_h=3)
    for fx in (10, 14, 17, 21):
        c.vline(fx, 33, 41, CW[3] if fx < 16 else CW[2])
    # Glowing teal rune projection disc on pedestal top plane
    c.hline(11, 20, 29, TL[4])
    c.hline(13, 18, 29, GL[6])

    # Crisp transparent levitation gap at y=20..27!
    # Floating open azure-bound tome with radiant golden pages (x=5..26, y=8..19)
    # Azure cover wings angled in 3/4
    c.poly([(5, 12), (15, 15), (15, 19), (5, 16)], B[4])
    c.poly([(26, 12), (16, 15), (16, 19), (26, 16)], B[3])
    c.rect(14, 16, 17, 19, G[4])  # gilded spine clasp
    # Open glowing golden-parchment pages fanning open above cover!
    c.poly([(6, 10), (15, 14), (15, 17), (6, 14)], Y[5])
    c.poly([(25, 10), (16, 14), (16, 17), (25, 14)], Y[4])
    c.hline(8, 14, 11, W[6])
    c.hline(17, 23, 11, Y[5])
    # Glowing teal rune glyphs rising above the open pages (cx=15.5, y=4..12)
    c.poly([(15.5, 5.0), (18.0, 9.5), (15.5, 13.0), (13.0, 9.5)], GL[6])
    c.rect(15, 8, 16, 10, W[6])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 46)
    c.shadow_ellipse(15.5, 46.0, 10.5, 1.3, SHADOW_COL)
    # Glowing teal sparkles suspended in the air gap & above book AFTER outline!
    c.sparkle(12, 23, W[6], TL[5])
    c.sparkle(19, 24, GL[6], TL[4])
    c.sparkle(15, 4, W[6], Y[5])
    c.px(15, 26, GL[6])
    return c


def make_lib_scr() -> Canvas:
    """si-w02-lib-scr (3x3 = 48x48): Honeycomb cedar-and-brass scroll rack stuffed with ribbon-tied azure parchment tubes."""
    c = Canvas(3, 3)
    W, CD, DW, CH, G, Y, B, CR, RD, TL = (
        R["white"], R["cedar"], R["darkwood"], R["cha"], R["orange"], R["yellow"],
        R["blue"], R["cream"], R["red"], R["teal"]
    )

    # Stepped 3/4 marble & brass base (y=40..45)
    draw_marble_base_34(c, 5, 40, 42, 45, top_h=2)

    # Polished cedar-and-brass cabinet body with clear 3/4 sunlit cedar top deck (x=5..42, y=6..40)
    c.chamfer_rect(5, 6, 42, 11, 1, CD[5])
    c.rect(7, 7, 40, 10, CD[6])
    # Two loose rolled azure & cream scroll tubes resting on top deck!
    c.rect(12, 5, 22, 8, B[4])
    c.hline(12, 22, 5, B[5])
    c.rect(22, 5, 23, 8, CR[6])
    c.px(17, 6, Y[5])
    c.rect(26, 6, 35, 9, CR[5])
    c.hline(26, 35, 6, CR[6])
    c.px(30, 7, RD[4])

    # Front cabinet frame & brass outer trim (y=11..40)
    c.rect(5, 11, 42, 40, CD[3])
    c.vline(6, 11, 39, CD[5])
    c.frame(7, 12, 40, 39, G[4])
    c.hline(7, 40, 12, Y[5])

    # Dark interior honeycomb/grid cubby field (x=8..39, y=13..38): 4 cols x 3 rows of brass-divided cubbies
    c.rect(8, 13, 39, 38, DW[1])
    col_xs = [8, 16, 24, 32, 39]
    row_ys = [13, 21, 29, 38]
    for vx in col_xs[1:-1]:
        c.vline(vx, 13, 38, G[3])
    for hy in row_ys[1:-1]:
        c.hline(8, 39, hy, G[4])

    # Stuff cubbies with protruding rolled azure & cream scroll tubes + silk ribbon tails!
    scroll_styles = [
        (B[4], B[5], Y[5]),
        (CR[5], CR[6], B[4]),
        (TL[3], TL[4], Y[5]),
        (B[3], B[4], RD[4]),
    ]
    for r_idx in range(3):
        cy_s = (row_ys[r_idx] + row_ys[r_idx + 1]) // 2
        for c_idx in range(4):
            cx_l = col_xs[c_idx] + 2
            style = scroll_styles[(r_idx * 3 + c_idx) % len(scroll_styles)]
            # Two rolled scroll ends side-by-side in each cubby!
            for off, s_idx in ((0, 0), (3, 1)):
                sx = cx_l + off
                tube_c, hi_c, rib_c = scroll_styles[(r_idx + c_idx + s_idx) % len(scroll_styles)]
                c.rect(sx, cy_s - 2, sx + 2, cy_s + 1, tube_c)
                c.px(sx, cy_s - 2, hi_c)
                c.px(sx + 1, cy_s - 1, DW[2])  # spiral scroll hole center!
                # Dangling ribbon tail on front scroll
                if s_idx == 0:
                    c.vline(sx + 1, cy_s + 1, cy_s + 3, rib_c)

    c.outline_silhouette(INK_DARK, 1, 1, 46, 46)
    c.shadow_ellipse(23.5, 46.0, 20.5, 1.3, SHADOW_COL)
    return c


def make_lib_tbl() -> Canvas:
    """si-w02-lib-tbl (4x2 = 64x32): Elegant marble-topped library table with stacked codices, quill stand & brass lamp."""
    c = Canvas(4, 2)
    W, CW, CD, G, Y, B, CR, RD, GL, TL = (
        R["white"], R["coolwhite"], R["cedar"], R["orange"], R["yellow"],
        R["blue"], R["cream"], R["red"], R["glass"], R["teal"]
    )

    # Cedar-and-gold library table apron & four fluted legs (x=5..58, y=17..29)
    # Rear legs (slightly recessed & darker)
    c.rect(10, 19, 13, 27, CD[2])
    c.rect(50, 19, 53, 27, CD[2])
    # Carved cedar front apron with gilded rosettes (y=18..21)
    c.rect(6, 18, 57, 21, CD[3])
    c.hline(6, 57, 18, G[4])
    for rx in (16, 31, 47):
        c.rect(rx, 19, rx + 1, 20, Y[4])
    # Foreground fluted white-marble & brass legs (left x=6..9, right x=54..57, y=18..29)
    for lx0, is_l in ((6, True), (54, False)):
        c.rect(lx0, 18, lx0 + 3, 29, W[5] if is_l else W[4])
        c.vline(lx0 + 1, 19, 28, W[6] if is_l else W[5])
        c.hline(lx0, lx0 + 3, 28, G[4])

    # Broad sunlit 3/4 white-marble tabletop slab (x=3..60, y=8..18)
    c.chamfer_rect(3, 8, 60, 18, 2, CW[3])
    c.chamfer_rect(3, 8, 60, 16, 2, W[6])
    # Inlaid golden fillet border around marble tabletop
    c.frame(6, 9, 57, 15, Y[4])
    c.rect(7, 10, 56, 14, W[5])

    # 1. Left: Two stacked azure & crimson gold-bound codices (x=9..19, y=6..14)
    c.rect(9, 10, 19, 14, B[3])
    c.rect(9, 10, 19, 12, B[4])
    c.hline(10, 18, 13, CR[6])   # book page block
    c.rect(10, 7, 18, 10, RD[3])
    c.hline(10, 18, 7, RD[4])
    c.hline(11, 17, 9, CR[6])
    c.px(14, 7, Y[5])

    # 2. Center: Open illuminated star manuscript (x=23..36, y=9..15) + white feather quill in gold inkwell (x=38..43)
    c.rect(23, 9, 36, 15, B[3])
    c.rect(24, 9, 29, 14, CR[6])
    c.rect(30, 9, 35, 14, CR[5])
    c.rect(25, 10, 27, 12, TL[4])
    c.px(26, 11, GL[6])
    c.hline(31, 34, 11, G[4])
    c.hline(31, 34, 13, CW[2])
    # Golden inkpot + crisp white feather quill plume
    c.rect(39, 11, 41, 14, G[4])
    c.px(40, 11, Y[5])
    c.line(40, 11, 43, 4, W[6])
    c.line(41, 9, 44, 5, W[5])

    # 3. Right: Gilded-brass library lamp with glowing cyan-gold dome shade (x=47..55, y=4..14)
    c.rect(49, 12, 53, 14, G[4])
    c.vline(51, 8, 12, Y[5])
    # Domed cyan-glass & brass reading shade
    c.poly([(47, 8), (55, 8), (53, 5), (49, 5)], TL[4])
    c.hline(48, 52, 6, GL[6])
    c.hline(47, 55, 8, Y[5])
    c.hline(49, 53, 9, W[6])  # warm bulb glow under shade

    c.outline_silhouette(INK_DARK, 1, 1, 62, 30)
    c.shadow_ellipse(31.5, 29.8, 27.5, 1.2, SHADOW_COL)
    return c


def make_lib_lad() -> Canvas:
    """si-w02-lib-lad (2x3 = 32x48): Slim polished cedar library rolling ladder fitted with gleaming brass rails."""
    c = Canvas(2, 3)
    CD, CH, G, Y, W = R["cedar"], R["cha"], R["orange"], R["yellow"], R["white"]

    # Upper horizontal gleaming brass library guide rail bar (x=4..27, y=5..6)
    c.hline(4, 27, 5, Y[5])
    c.hline(4, 27, 6, G[4])
    c.rect(4, 4, 5, 7, G[3])
    c.rect(26, 4, 27, 7, G[3])

    # Rear vertical brass/cedar caster frame struts for clear 3/4 depth (x=11 and x=22, y=10..42)
    c.vline(11, 9, 42, CD[2])
    c.vline(22, 9, 42, CD[1])
    c.hline(11, 22, 37, CD[2])

    # Twin brass hook-rollers clasping the top guide rail (x=10..11 and x=21..22, y=3..8)
    for hx in (10, 21):
        c.rect(hx, 3, hx + 1, 8, Y[5] if hx < 16 else G[4])
        c.px(hx, 4, W[6])

    # Six 3/4 horizontal cedar-and-brass ladder steps sloping forward from top to bottom!
    for idx, sy in enumerate((12, 17, 22, 27, 32, 37)):
        shift = idx // 2  # shifts slightly left/forward in 3/4
        sx0 = 9 - shift
        sx1 = 21 - shift
        c.hline(sx0, sx1, sy, CD[6])      # sunlit 3/4 step tread top!
        c.hline(sx0, sx1, sy + 1, CH[4])  # step front edge
        c.px(sx0 + 1, sy, Y[5])           # brass anti-slip rod inlay

    # Slim polished cedar front side-stiles sloping forward (top x=10,21 -> bottom x=7,18; y=7..43)
    for is_left, x_top, x_bot in ((True, 10, 7), (False, 21, 18)):
        for y in range(7, 43):
            u = (y - 7) / 35.0
            sx = int(round(x_top + (x_bot - x_top) * u))
            c.px(sx, y, CH[6] if is_left else CH[5])
            c.px(sx + 1, y, CH[4] if is_left else CH[3])

    # Gleaming brass side handrails mounted parallel along upper half of stiles
    c.line(9, 13, 7, 27, Y[5])
    c.line(20, 13, 18, 27, G[4])

    # Four brass rolling caster wheels at base (front pair + rear pair, y=42..45)
    for wx, wy, col_w in ((7, 43, Y[5]), (18, 43, G[4]), (11, 41, G[3]), (22, 41, G[2])):
        c.rect(wx, wy, wx + 2, wy + 2, col_w)
        c.px(wx + 1, wy + 1, CH[2])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 46)
    c.shadow_ellipse(15.0, 45.8, 10.5, 1.3, SHADOW_COL)
    return c


def make_lib_tab() -> Canvas:
    """si-w02-lib-tab (2x2 = 32x32): Slanted velvet-lined display easel holding fractured gold-inlaid limestone tablet."""
    c = Canvas(2, 2)
    W, CW, CR, KN, G, Y, B, NV, GL = (
        R["white"], R["coolwhite"], R["cream"], R["kinari"], R["orange"], R["yellow"],
        R["blue"], R["navy"], R["glass"]
    )

    # 3/4 white-marble & brass display easel stand base (x=5..26, y=22..29)
    draw_marble_base_34(c, 6, 23, 25, 29, top_h=2)
    # Front gilded retaining ledge lip with claw stops (y=21..23)
    c.hline(6, 25, 22, G[4])
    c.rect(8, 20, 9, 23, Y[5])
    c.rect(22, 20, 23, 23, G[4])

    # Slanted azure-velvet-lined display backing board (x=6..25, y=5..22)
    c.poly([(8, 5), (23, 5), (25, 22), (6, 22)], G[3])
    c.poly([(9, 6), (22, 6), (24, 21), (7, 21)], B[3])
    c.hline(9, 22, 5, Y[5])

    # Fractured ancient limestone sky-script tablet resting on the azure velvet (x=9..22, y=7..21)
    c.poly([(10, 7), (21, 7), (22, 21), (9, 21)], CR[5])
    c.line(10, 7, 9, 21, CR[6])   # sunlit left bevel of limestone slab
    c.line(21, 7, 22, 21, KN[2])  # shaded right bevel

    # Gold-inlaid ancient sky-island rune rows & celestial sun-star glyph!
    c.ellipse(15.5, 10.5, 2.0, 1.8, G[4])
    c.px(15, 10, GL[6])
    c.px(16, 10, Y[5])
    for ry, x_end in ((13, 19), (16, 20), (19, 19)):
        for rx in range(11, x_end, 2):
            c.px(rx, ry, Y[5] if rx < 16 else G[4])

    # Diagonal fracture fissure splitting the tablet in two (revealing deep azure velvet behind!)
    c.line(10, 15, 21, 12, NV[1])
    c.line(10, 16, 21, 13, CR[6])  # sunlit lower lip of fracture crack!
    # Missing chipped top-right corner of limestone revealing velvet
    c.poly([(19, 7), (21, 7), (21, 9)], B[3])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 30)
    c.shadow_ellipse(15.5, 29.8, 11.5, 1.2, SHADOW_COL)
    return c


def make_lib_dsk() -> Canvas:
    """si-w02-lib-dsk (2x2 = 32x32): Sloped cedar scriptorium desk with ink pots, gold leaf jar & half-painted scroll."""
    c = Canvas(2, 2)
    CD, CH, DW, G, Y, B, CR, RD, W, GL = (
        R["cedar"], R["cha"], R["darkwood"], R["orange"], R["yellow"],
        R["blue"], R["cream"], R["red"], R["white"], R["glass"]
    )

    # Cedar scriptorium desk lower cabinet & recessed book cubby (x=5..26, y=17..29)
    c.rect(5, 17, 26, 29, CD[3])
    c.vline(5, 17, 28, CD[5])
    c.vline(26, 17, 28, CD[2])
    # Open front cubby shelf holding 4 mini reference tomes (x=8..23, y=20..27)
    c.rect(8, 20, 23, 27, DW[1])
    c.hline(8, 23, 27, CD[5])
    for bx, col_b in ((9, B[4]), (12, CR[5]), (15, G[4]), (18, RD[3]), (21, B[3])):
        c.rect(bx, 21, bx + 1, 26, col_b)
        c.px(bx, 21, CR[6])

    # Flat upper inkwell & gold-leaf ledge at top of desk (x=5..26, y=5..9)
    c.rect(5, 6, 26, 9, CD[6])
    c.hline(5, 26, 9, CH[3])
    # Azure ink pot (x=8..10), crimson rubric ink pot (x=12..14), and gleaming gold-leaf jar (x=20..23)
    c.rect(8, 4, 10, 7, W[5])
    c.px(9, 4, B[4])
    c.rect(12, 4, 14, 7, W[5])
    c.px(13, 4, RD[4])
    c.rect(20, 4, 23, 7, G[4])
    c.rect(20, 4, 22, 5, Y[5])
    c.px(21, 4, W[6])

    # Broad 3/4 sloped cedar writing surface (x=4..27, y=9..18)
    c.poly([(5, 9), (26, 9), (27, 17), (4, 17)], CH[5])
    c.hline(4, 27, 17, G[4])  # brass pencil/scroll stop rail

    # Half-painted illuminated parchment scroll unrolled over sloped desk (x=9..21, y=9..20)
    c.rect(9, 9, 21, 18, CR[6])
    c.hline(9, 21, 19, CR[5])  # curled bottom scroll roll overhanging front rail!
    c.hline(9, 21, 20, CR[4])
    # Half-finished golden-and-azure celestial mandala painting on top half of scroll, blank ruled bottom!
    c.rect(12, 10, 17, 13, B[4])
    c.rect(13, 11, 16, 12, Y[5])
    c.px(14, 11, GL[6])
    c.hline(11, 19, 15, CR[3])  # faint unpainted ruling line
    # Fine illuminator's brush resting diagonally on right
    c.line(22, 15, 25, 11, Y[5])
    c.px(22, 15, B[4])

    c.outline_silhouette(INK_DARK, 1, 1, 30, 30)
    c.shadow_ellipse(15.5, 29.8, 12.0, 1.2, SHADOW_COL)
    return c


def make_lib_chs() -> Canvas:
    """si-w02-lib-chs (2x2 = 32x32): White-and-gold reliquary chest filled with rare azure-bound manuscripts."""
    c = Canvas(2, 2)
    W, CW, G, Y, B, CR, RD, TL = (
        R["white"], R["coolwhite"], R["orange"], R["yellow"], R["blue"], R["cream"], R["red"], R["teal"]
    )

    # Open-hinged white-and-gold vaulted lid tilted back at top (x=5..26, y=4..12)
    c.chamfer_rect(5, 4, 26, 11, 2, W[6])
    c.frame(5, 5, 26, 11, G[4])
    c.hline(6, 25, 4, Y[5])
    # Velvet-lined underside of open lid visible at y=7..11
    c.rect(7, 7, 24, 11, RD[2])
    c.hline(7, 24, 7, Y[4])

    # Open 3/4 chest interior packed with rare azure-bound manuscripts & rolled scrolls (x=6..25, y=10..17)
    c.rect(6, 11, 25, 17, R["darkwood"][1])
    # Left stack: angled azure & gold-clasped codices
    c.rect(7, 10, 12, 16, B[4])
    c.hline(7, 12, 10, B[5])
    c.hline(8, 11, 12, Y[5])
    c.hline(7, 12, 15, CR[6])
    # Center: upright gilded & teal star-grimoires
    c.rect(13, 9, 16, 16, TL[3])
    c.hline(13, 16, 9, CR[6])
    c.px(14, 12, Y[5])
    c.rect(17, 10, 20, 16, B[3])
    c.hline(17, 20, 10, B[5])
    c.px(18, 13, Y[5])
    # Right: protruding ivory parchment scroll tubes tied with gold ribbon
    c.rect(21, 10, 24, 15, CR[6])
    c.px(22, 12, G[4])
    c.px(23, 10, CR[4])

    # White-marble & gilded-gold reliquary chest coffer front elevation (x=4..27, y=16..28)
    c.chamfer_rect(4, 16, 27, 28, 1, W[5])
    c.hline(4, 27, 16, Y[5])      # gleaming gilded chest rim!
    c.hline(4, 27, 17, G[4])
    # Gilded corner straps & base trim
    for sx in (5, 6, 25, 26):
        c.vline(sx, 17, 28, Y[4] if sx < 16 else G[3])
    c.hline(5, 26, 28, G[4])
    # recessed marble front panels & central winged golden lock plate
    c.frame(8, 19, 23, 26, CW[3])
    c.rect(14, 17, 17, 22, G[4])
    c.rect(14, 17, 16, 20, Y[5])
    c.px(15, 20, R["ink"][1])  # keyhole

    c.outline_silhouette(INK_DARK, 1, 1, 30, 30)
    c.shadow_ellipse(15.5, 29.8, 12.5, 1.2, SHADOW_COL)
    return c


def make_lib_cnd() -> Canvas:
    """si-w02-lib-cnd (1x3 = 16x48): Tall slender brass candelabrum bearing seven warm ivory taper candles."""
    c = Canvas(1, 3)
    W, CW, G, Y, CR = R["white"], R["coolwhite"], R["orange"], R["yellow"], R["cream"]

    # Compact 3/4 white-marble & gilded-brass tripod base inside 16px width (x=3..12, y=39..45)
    c.rect(3, 43, 12, 45, CW[3])
    c.hline(3, 12, 42, W[6])
    c.rect(5, 39, 10, 42, G[4])
    c.hline(5, 10, 39, Y[5])

    # Slender turned brass central stem with decorative knops (x=7..8, y=12..39)
    c.vline(7, 12, 39, Y[5])
    c.vline(8, 12, 39, G[4])
    for ky in (23, 30, 35):
        c.hline(6, 9, ky, Y[5])
        c.px(9, ky, G[3])

    # Curved golden 7-branch candelabrum arms spanning x=2..14 (leaving x=0..1 and x=15 for crisp outline?
    # Wait: x=2..14 leaves x=1 on left and x=15 on right so 0..15 has full 1px outline with zero clipping!)
    #Wait: let's check symmetry on 16px width (0..15):
    # If center is x=7..8, symmetric candle columns at x = 2, 4, 6, 8, 10, 12, 14 ->
    # Leftmost candle at x=2 -> outline at x=1 (inside 0..15!).
    # Rightmost candle at x=14 -> outline at x=15 (inside 0..15!).
    # Outer U-branch connecting x=2 and x=14 at y=21:
    c.vline(2, 18, 20, Y[5])
    c.vline(14, 18, 20, G[4])
    c.hline(2, 14, 21, G[4])
    c.hline(3, 8, 21, Y[5])

    # Mid U-branch connecting x=4 and x=12 at y=19:
    c.vline(4, 16, 18, Y[5])
    c.vline(12, 16, 18, G[4])
    c.hline(4, 12, 19, G[4])
    c.hline(4, 8, 19, Y[5])

    # Inner U-branch connecting x=6 and x=10 at y=17:
    c.vline(6, 14, 16, Y[5])
    c.vline(10, 14, 16, G[4])
    c.hline(6, 10, 17, Y[4])

    # Seven warm ivory taper candles & seven golden-white flames in a stately sanctuary arch!
    candles = [
        (2, 14, 17),
        (4, 12, 15),
        (6, 10, 13),
        (8, 8, 12),   # center tallest candle
        (10, 10, 13),
        (12, 12, 15),
        (14, 14, 17),
    ]
    for cx_c, y_top, y_bot in candles:
        # Brass drip cup at candle base
        c.px(cx_c, y_bot + 1, Y[4] if cx_c <= 8 else G[4])
        # Warm ivory taper candle
        c.vline(cx_c, y_top, y_bot, CR[6] if cx_c <= 8 else CR[5])
        # Glowing golden-white taper flame (2px tall)
        c.px(cx_c, y_top - 1, W[6])
        c.px(cx_c, y_top - 2, Y[5] if cx_c != 8 else G[5])
    c.px(8, 5, Y[5])  # extra tall center flame tip

    c.outline_silhouette(INK_DARK, 0, 1, 15, 46)
    c.shadow_ellipse(7.5, 46.2, 5.5, 1.1, SHADOW_COL)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w02-lib-shf", 3, 4, "A", make_lib_shf),
    ("si-w02-lib-lct", 2, 3, "A", make_lib_lct),
    ("si-w02-lib-flt", 2, 3, "A", make_lib_flt),
    ("si-w02-lib-scr", 3, 3, "A", make_lib_scr),
    ("si-w02-lib-tbl", 4, 2, "B", make_lib_tbl),
    ("si-w02-lib-lad", 2, 3, "A", make_lib_lad),
    ("si-w02-lib-tab", 2, 2, "B", make_lib_tab),
    ("si-w02-lib-dsk", 2, 2, "B", make_lib_dsk),
    ("si-w02-lib-chs", 2, 2, "B", make_lib_chs),
    ("si-w02-lib-cnd", 1, 3, "A", make_lib_cnd),
]


# ---------------------------------------------------------------------------
# Strict Validation & 4x QA Preview Sheet
# ---------------------------------------------------------------------------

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


def build_preview_4x(batch_title: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 340, 448
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 22, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text((14, 10), batch_title, fill=(235, 244, 255, 255))

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 50, 255),
            outline=(62, 82, 110, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 90, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 90, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 122, 154, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 62, 255), outline=(104, 132, 166, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(236, 244, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 188, 216, 255))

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

    verify_against_catalog("si02_b05", generated)
    build_preview_4x(
        "SI02 Celeste Sanctuary Ruins - Batch si02_b05 Sky-Library Bookcases, Floating Tomes & Scriptorium (4x QA)",
        generated,
    )
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
