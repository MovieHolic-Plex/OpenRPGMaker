#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J20 Batch j20_b02.

Batch: j20_b02 — Spring Koinobori, Green Tea Bushes, Azalea Steps & Bonsai (10 sprites)
Palette: harness/object-gen-v2/palettes/fable-city.json (strict 100% lock, binary alpha, 0 pure black)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps(PALETTE_PATH)
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Pixel-exact RGBA canvas restricted strictly to palette colors & binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = c

    def px_if_empty(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = c

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if xa <= xb and ya <= yb:
            self.buf[ya : yb + 1, xa : xb + 1] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def ellipse_shadow(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px_if_empty(x, y, c)

    def outline_opaque(self, c: tuple[int, int, int, int], x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        alpha = self.buf[:, :, 3] > 0
        to_set: list[tuple[int, int]] = []
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if not alpha[y, x]:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and alpha[ny, nx]:
                            to_set.append((x, y))
                            break
        for x, y in to_set:
            self.px(x, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_leaf_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    ramp: Sequence[tuple[int, int, int, int]],
    seed: int = 0,
) -> None:
    """Draw a sculpted 3/4 multi-tone foliage cluster lit from top-left."""
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, float(rx))
            ny = (y - cy) / max(1.0, float(ry))
            jitter = ((x * 13 + y * 29 + seed * 17) % 7 - 3) * 0.06
            d2 = nx * nx + ny * ny + jitter
            if d2 <= 1.0:
                if d2 > 0.80 and (ny > 0.15 or nx > 0.25):
                    col = ramp[0]
                else:
                    light = -0.55 * nx - 0.72 * ny
                    if light > 0.40:
                        col = ramp[5]
                    elif light > 0.14:
                        col = ramp[4]
                    elif light > -0.18:
                        col = ramp[3]
                    elif light > -0.46:
                        col = ramp[2]
                    else:
                        col = ramp[1]
                cv.px(x, y, col)


# ==============================================================================
# 1. jp-j20-koinobori-pole (3x4 -> 48x64, Class A)
# ==============================================================================
def gen_koinobori_pole() -> Canvas:
    cv = Canvas(48, 64)
    kuro = R["kuro"]
    stone = R["stone"]
    cedar = R["cedar"]
    wood = R["wood"]
    straw = R["straw"]
    fol = R["foliage"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    blu = R["blue"]
    nav = R["navy"]
    grn = R["green"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # Ground shadow extending right from base & fluttering streamers
    cv.ellipse_shadow(13, 60, 10, 3, kuro[0])
    cv.ellipse_shadow(26, 61, 13, 2, kuro[0])

    # 3/4 Class A heavy timber & stone anchor pedestal (x=3..18, y=50..61)
    # Stone lower plinth (top plane 3px + front 3px)
    cv.rect(3, 55, 18, 61, stone[0])
    cv.rect(4, 55, 17, 57, stone[5])
    cv.hline(4, 17, 57, stone[6])
    cv.rect(4, 58, 17, 60, stone[2])
    cv.rect(5, 58, 11, 60, stone[3])

    # Timber socket box (5px 3/4 top y=49..53 + front face y=54..57)
    cv.rect(5, 48, 16, 57, wood[0])
    cv.rect(6, 49, 15, 52, cedar[5])
    cv.hline(6, 15, 52, cedar[6])
    cv.hline(6, 15, 53, wood[2])
    cv.rect(6, 54, 15, 56, cedar[3])
    cv.rect(6, 54, 10, 56, cedar[4])
    # Straw rope cross-lashing around socket
    cv.hline(6, 15, 51, straw[3])
    cv.px(10, 50, straw[4])
    cv.px(11, 51, straw[2])
    cv.hline(6, 15, 55, straw[2])

    # Tall bamboo pole (x=9..12, y=7..51)
    for y in range(7, 52):
        cv.px(8, y, fol[0])
        cv.px(9, y, fol[5] if y % 8 != 0 else straw[4])
        cv.px(10, y, fol[4] if y % 8 != 0 else straw[3])
        cv.px(11, y, fol[2] if y % 8 != 0 else fol[1])
        cv.px(12, y, fol[0])
        if y % 8 == 0:
            cv.px(8, y, fol[1])
            cv.px(12, y, fol[1])

    # Halyard rope running alongside pole
    for y in range(9, 50, 2):
        cv.px(13, y, wht[3])
        cv.px(13, y + 1, wht[1])

    # Brass spinning Yaguruma pinwheel & golden ball finial at top (x=6..14, y=1..8)
    cv.ellipse(10, 5, 4.2, 4.2, org[1])
    cv.ellipse(10, 5, 3.2, 3.2, yel[3])
    # Spokes & outer wheel rim
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, 2), (-2, 2), (2, -2)):
        cv.px(10 + dx, 5 + dy, yel[5])
    cv.px(10, 5, org[3])
    cv.px(9, 4, yel[5])
    # Top golden finial sphere above wheel
    cv.rect(9, 1, 11, 2, yel[4])
    cv.px(9, 1, yel[5])
    cv.px(11, 2, org[2])
    # Weathervane arrow tip
    cv.hline(5, 7, 5, yel[4])
    cv.px(5, 4, yel[5])
    cv.px(14, 5, org[3])
    cv.px(15, 4, yel[4])
    cv.px(15, 6, org[2])

    # 1) Top Fukinagashi (5-color windsock streamer, y=9..16, x=14..44)
    cv.line(12, 9, 15, 11, wht[3])
    cv.line(12, 13, 15, 14, wht[2])
    # Cylindrical mouth ring (x=15..18, y=10..15)
    cv.rect(15, 10, 18, 15, org[1])
    cv.rect(15, 11, 17, 14, yel[4])
    cv.vline(16, 11, 14, kuro[1])
    # 5 colorful flowing streamer ribbons waving in wind
    ribbon_ramps = [red, blu, yel, grn, wht]
    for idx, rmp in enumerate(ribbon_ramps):
        base_y = 10 + idx
        max_x = 44 - (idx % 2) * 2
        for x in range(18, max_x + 1):
            wave = int(round(math.sin((x - 18) * 0.35 + idx * 0.4) * 1.1))
            yy = base_y + wave
            shade = 4 if (x - 18) % 6 < 3 else 3
            if rmp is wht:
                shade = 5 if (x - 18) % 6 < 3 else 3
            cv.px(x, yy, rmp[shade])
            if idx == 0:
                cv.px_if_empty(x, yy - 1, rmp[1])
            if idx == 4:
                cv.px_if_empty(x, yy + 1, kuro[1])

    def draw_carp(
        y_mid: int,
        x_start: int,
        x_end: int,
        half_h: int,
        body_ramp: Sequence[tuple[int, int, int, int]],
        accent_ramp: Sequence[tuple[int, int, int, int]],
        belly_col: tuple[int, int, int, int],
    ) -> None:
        # Bridle cords from pole
        cv.line(12, y_mid - 2, x_start, y_mid - half_h + 1, wht[3])
        cv.line(12, y_mid + 2, x_start, y_mid + half_h - 1, wht[1])

        length = x_end - x_start
        tail_x = x_end - 5
        for x in range(x_start + 2, tail_x + 1):
            t = (x - (x_start + 2)) / max(1.0, float(tail_x - (x_start + 2)))
            wave = math.sin(t * math.pi * 1.6) * 1.2
            # Taper softly toward tail peduncle
            if t < 0.25:
                hh = half_h
            elif t < 0.72:
                hh = half_h - (1 if t > 0.52 else 0)
            else:
                hh = max(2, int(round(half_h * (1.0 - 0.48 * ((t - 0.72) / 0.28)))))
            yc = int(round(y_mid + wave))
            # Outline top & bottom
            cv.px(x, yc - hh, body_ramp[0])
            cv.px(x, yc + hh, body_ramp[0])
            for y in range(yc - hh + 1, yc + hh):
                rel = (y - yc) / max(1.0, float(hh))
                if rel < -0.35:
                    col = body_ramp[5]
                elif rel < 0.20:
                    col = body_ramp[4]
                elif rel < 0.60:
                    col = body_ramp[2]
                else:
                    col = belly_col
                # Scalloped carp scale pattern behind head (t > 0.22)
                if 0.24 < t < 0.86:
                    sx = (x - x_start) % 4
                    sy = (y - yc + 8) % 3
                    if sx == ((y - yc) % 2) * 2 and sy == 0:
                        col = accent_ramp[5] if rel < 0.25 else accent_ramp[3]
                    elif sx == 1 and sy == 1 and rel > -0.3:
                        col = body_ramp[1]
                cv.px(x, y, col)

        # Dorsal fin on top ridge & small pectoral fin below
        fin_x0 = x_start + int(length * 0.34)
        fin_x1 = x_start + int(length * 0.60)
        for fx in range(fin_x0, fin_x1 + 1):
            t = (fx - (x_start + 2)) / max(1.0, float(tail_x - (x_start + 2)))
            yc = int(round(y_mid + math.sin(t * math.pi * 1.6) * 1.2))
            cv.px(fx, yc - half_h - 1, accent_ramp[4])
            cv.px_if_empty(fx, yc - half_h - 2, body_ramp[1])
        pec_x = x_start + 8
        cv.px(pec_x, y_mid + half_h, accent_ramp[3])
        cv.px(pec_x + 1, y_mid + half_h + 1, body_ramp[1])

        # Forked fluttering tail fin (tail_x+1 .. x_end)
        t_end = 1.0
        yc_tail = int(round(y_mid + math.sin(t_end * math.pi * 1.6) * 1.2))
        for dx in range(1, x_end - tail_x + 1):
            tx = tail_x + dx
            spread = min(half_h + 1, 2 + dx)
            for dy in range(-spread, spread + 1):
                notch = abs(dy) < max(1, dx - 2)
                if not notch:
                    if abs(dy) == spread or tx == x_end:
                        cv.px(tx, yc_tail + dy, body_ramp[2] if body_ramp is kuro else body_ramp[1])
                    else:
                        hi_idx = 5 if body_ramp is kuro else 4
                        lo_idx = 4 if body_ramp is kuro else 3
                        cv.px(tx, yc_tail + dy, body_ramp[hi_idx] if dy < 0 else body_ramp[lo_idx])

        # Open 3/4 cylindrical mouth hoop at front (x_start .. x_start+2)
        cv.vline(x_start, y_mid - half_h + 1, y_mid + half_h - 1, yel[4])
        cv.vline(x_start + 1, y_mid - half_h + 1, y_mid + half_h - 1, kuro[0])
        cv.px(x_start, y_mid - half_h, org[2])
        cv.px(x_start, y_mid + half_h, org[2])
        cv.vline(x_start + 2, y_mid - half_h + 1, y_mid + half_h - 1, yel[3])

        # Bold round koinobori carp eye + gill crescent (non-human decorative fish motif)
        ex, ey = x_start + 5, y_mid - 1
        cv.rect(ex - 1, ey - 1, ex + 1, ey + 1, wht[6])
        cv.px(ex, ey, kuro[0])
        cv.px(ex - 1, ey - 1, yel[4])
        # Gill arc
        cv.vline(x_start + 7, y_mid - half_h + 2, y_mid + half_h - 2, yel[4])

    # 2) Large Black Magoi (father carp, y=23, x=15..46)
    draw_carp(23, 15, 46, 5, kuro, cwh, kuro[3])
    # 3) Medium Red Higoi (mother carp, y=35, x=15..42)
    draw_carp(35, 15, 42, 4, red, yel, org[4])
    # 4) Smaller Blue Kogoi (child carp, y=46, x=15..36)
    draw_carp(46, 15, 36, 3, blu, cwh, cwh[3])

    return cv


# ==============================================================================
# 2. jp-j20-nyugaku-board (2x3 -> 32x48, Class A)
# ==============================================================================
def gen_nyugaku_board() -> Canvas:
    cv = Canvas(32, 48)
    kuro = R["kuro"]
    wood = R["wood"]
    cedar = R["cedar"]
    stone = R["stone"]
    wht = R["white"]
    red = R["red"]
    yel = R["yellow"]
    pnk = R["pink"]
    fol = R["foliage"]

    # Ground shadow (bottom-right offset)
    cv.ellipse_shadow(17, 44, 11, 3, kuro[0])

    # Heavy Class A 3/4 wooden pedestal base (x=5..26, y=35..44)
    # 5px visible 3/4 flat top deck (y=35..39) + 1px front edge + 4px front skirt (y=40..43)
    cv.rect(5, 34, 26, 44, wood[0])
    cv.rect(6, 35, 25, 38, cedar[4])
    cv.rect(6, 35, 25, 36, cedar[5])
    cv.hline(6, 25, 39, cedar[6])  # bright 1px front edge
    cv.hline(6, 25, 40, wood[1])   # 1px under-lip shadow
    cv.rect(6, 41, 25, 43, cedar[2])
    cv.rect(7, 41, 18, 42, cedar[3])
    # Foot cutouts at center bottom for realistic trestle look
    cv.rect(12, 43, 19, 44, kuro[0])

    # Left & right short support posts connecting board to pedestal top
    cv.rect(8, 32, 10, 37, wood[2])
    cv.vline(9, 32, 36, cedar[4])
    cv.rect(21, 32, 23, 37, wood[1])
    cv.vline(22, 32, 36, cedar[3])

    # Vertical signboard body (x=7..24, y=4..34)
    # Class A 5px thick 3/4 top timber cap/rooflet (y=4..8)
    cv.rect(6, 3, 25, 9, wood[0])
    cv.rect(7, 4, 24, 7, cedar[5])
    cv.hline(7, 24, 4, cedar[6])
    cv.hline(7, 24, 7, cedar[6])  # crisp front edge of top cap
    cv.hline(7, 24, 8, wood[1])   # 1px eave shadow under cap

    # Wooden frame around white signboard (x=7..24, y=9..34)
    cv.rect(7, 9, 24, 34, wood[0])
    cv.rect(8, 9, 23, 33, cedar[3])
    cv.vline(8, 9, 33, cedar[5])
    cv.vline(23, 9, 33, wood[2])
    cv.hline(8, 23, 33, wood[2])

    # Crisp white painted vertical board face (x=10..21, y=10..32)
    cv.rect(10, 10, 21, 32, wht[5])
    cv.vline(10, 10, 32, wht[3])
    cv.hline(10, 21, 10, wht[3])
    cv.rect(11, 11, 20, 31, wht[6])

    # Ceremonial red-and-white kohaku border accent & red rosette emblem at top
    cv.px(11, 11, red[3])
    cv.px(20, 11, red[3])
    cv.px(11, 31, red[3])
    cv.px(20, 31, red[3])
    # Red & gold rosette flower (y=12..14, x=14..17)
    cv.rect(14, 12, 17, 14, red[3])
    cv.px(15, 13, yel[5])
    cv.px(16, 13, yel[4])
    cv.px(14, 15, red[4])
    cv.px(17, 15, red[4])

    # Bold readable vertical pixel calligraphy strokes for 「入 学 式」
    ink = kuro[0]
    ink_s = kuro[2]
    # 「入」 (y=17..20)
    cv.px(15, 17, ink)
    cv.px(16, 18, ink)
    cv.px(15, 19, ink)
    cv.px(17, 19, ink)
    cv.px(14, 20, ink)
    cv.px(18, 20, ink)
    # 「学」 (y=22..26)
    cv.px(14, 22, ink_s)
    cv.px(16, 22, ink)
    cv.px(18, 22, ink_s)
    cv.hline(14, 18, 23, ink)
    cv.px(16, 24, ink)
    cv.hline(14, 18, 25, ink)
    cv.px(16, 26, ink)
    # 「式」 (y=28..31)
    cv.hline(14, 18, 28, ink)
    cv.px(17, 27, ink)
    cv.px(15, 29, ink)
    cv.px(17, 29, ink)
    cv.px(14, 30, ink)
    cv.px(18, 30, ink)
    cv.px(18, 31, ink_s)

    # Framing tiny spring cherry blossom clusters at top-left & right edge + petals on base
    # Top-left sakura cluster (x=4..11, y=2..9)
    for px, py, c in (
        (6, 4, fol[3]), (5, 6, fol[2]), (9, 3, fol[4]),
        (5, 3, pnk[3]), (6, 2, pnk[5]), (7, 3, pnk[4]), (8, 2, pnk[5]),
        (4, 5, pnk[4]), (5, 4, pnk[5]), (6, 5, pnk[3]), (7, 4, pnk[5]),
        (8, 5, pnk[2]), (4, 7, pnk[3]), (6, 7, pnk[4]), (5, 8, pnk[5]),
        (9, 4, pnk[4]), (10, 3, pnk[5]),
    ):
        cv.px(px, py, c)
    cv.outline_opaque(pnk[0], 3, 1, 10, 9)

    # Top-right sakura sprig (x=22..27, y=5..11)
    for px, py, c in (
        (24, 6, fol[3]), (26, 8, fol[2]),
        (23, 7, pnk[4]), (24, 7, pnk[5]), (25, 6, pnk[5]), (26, 7, pnk[3]),
        (25, 8, pnk[4]), (24, 9, pnk[3]), (26, 9, pnk[5]),
    ):
        cv.px(px, py, c)
    cv.outline_opaque(pnk[0], 23, 5, 28, 11)

    # Fallen sakura petals resting on the 3/4 wooden pedestal top & ground
    cv.px(8, 37, pnk[5])
    cv.px(9, 37, pnk[4])
    cv.px(21, 36, pnk[5])
    cv.px(23, 38, pnk[4])
    cv.px(26, 44, pnk[5])
    cv.px(6, 44, pnk[4])

    return cv


# ==============================================================================
# 3. jp-j20-tea-field-row (4x2 -> 64x32, Class B)
# ==============================================================================
def gen_tea_field_row() -> Canvas:
    cv = Canvas(64, 32)
    kuro = R["kuro"]
    soil = R["soil"]
    wood = R["wood"]
    fol = R["foliage"]
    grn = R["green"]
    moss = R["moss"]

    # Ground soil & dark furrow foundation
    cv.rect(2, 13, 61, 30, soil[1])
    cv.hline(3, 60, 30, kuro[0])
    cv.hline(4, 59, 29, soil[2])

    def draw_tea_hedge(y_top: int, y_bot: int, x0: int, x1: int, row_seed: int) -> None:
        h = y_bot - y_top
        for x in range(x0, x1 + 1):
            # Subtle domed end-rounding at left & right ends (3/4 rounded loaf profile)
            edge_d = min(x - x0, x1 - x)
            end_drop = 0
            if edge_d == 0:
                end_drop = 4
            elif edge_d == 1:
                end_drop = 2
            elif edge_d == 2:
                end_drop = 1
            # Gentle organic undulation along top crest
            crest_wave = 1 if ((x + row_seed * 5) % 11 in (0, 5)) else 0
            yt = y_top + end_drop + crest_wave
            yb = y_bot - (1 if edge_d == 0 else 0)
            if yt >= yb:
                continue

            # Dark stem/soil base tuck
            cv.px(x, yb, fol[0])
            if yb - 1 > yt:
                cv.px(x, yb - 1, wood[1] if (x + row_seed) % 5 == 0 else fol[1])

            for y in range(yt, yb - 1):
                rel = (y - yt) / max(1.0, float(h - 2))
                # 2~3px clustered leaf pockets instead of smooth horizontal stripes
                cx_id = (x + (y % 2)) // 3
                cy_id = (y - y_top) // 2
                hsh = (cx_id * 31 + cy_id * 17 + row_seed * 13) % 9

                if y == yt:
                    col = fol[1] if edge_d == 0 else fol[2]
                elif rel < 0.24:
                    # Bright sunlit shincha sprout top plane
                    col = fol[6] if hsh in (0, 1, 4, 7) else fol[5]
                elif rel < 0.52:
                    # Broad rounded 3/4 upper canopy
                    if hsh in (0, 5):
                        col = fol[6]
                    elif hsh in (1, 2, 6, 8):
                        col = fol[5]
                    else:
                        col = grn[3]
                elif rel < 0.78:
                    # Mid front rounded flank
                    if hsh in (0, 3):
                        col = fol[4]
                    elif hsh in (1, 4, 7):
                        col = grn[2]
                    else:
                        col = fol[3]
                else:
                    # Lower shaded skirt
                    col = fol[2] if hsh % 2 == 0 else fol[1]

                # Left end receives slightly more top-left sun, right end deeper shade
                if x - x0 <= 3 and rel < 0.65 and col == fol[3]:
                    col = fol[4]
                if x1 - x <= 3 and col in (fol[5], fol[6]):
                    col = fol[4]
                cv.px(x, y, col)

        # Crisp leaf-tuft highlights & deep pocket crevices so texture pops at 1x
        for lx in range(x0 + 4, x1 - 3, 4):
            off = (lx * 7 + row_seed * 3) % 3
            hy = y_top + 2 + (off % 2)
            cv.px(lx, hy, fol[6])
            cv.px(lx + 1, hy, fol[6])
            cv.px(lx + 1, hy + 1, fol[5])
            # Pocket shadow underneath leaf cluster
            cv.px(lx + 2, hy + 3, fol[2])
            cv.px(lx, hy + 5, fol[1])

    # Upper/rear terraced tea bush hedgerow (y=1..14, x=3..60)
    draw_tea_hedge(1, 14, 3, 60, row_seed=1)

    # Visible 3/4 dark soil & mulch walking furrow separating back & front rows (y=14..16)
    for x in range(3, 61):
        cv.px(x, 14, kuro[0] if x % 3 != 0 else soil[0])
        cv.px(x, 15, soil[2] if x % 4 != 0 else soil[3])
        cv.px(x, 16, soil[1] if (x + 2) % 5 != 0 else moss[1])

    # Foreground manicured tea bush hedgerow (y=16..29, x=1..62)
    draw_tea_hedge(16, 29, 1, 62, row_seed=4)

    # Subtle soil pebbles & fallen tea leaves along bottom trench
    for px in (7, 16, 27, 39, 50, 56):
        cv.px(px, 29, soil[3])
        cv.px(px + 2, 29, moss[3])

    return cv


# ==============================================================================
# 4. jp-j20-azalea-steps (4x3 -> 64x48, Class B)
# ==============================================================================
def gen_azalea_steps() -> Canvas:
    cv = Canvas(64, 48)
    kuro = R["kuro"]
    stone = R["stone"]
    pav = R["pavement"]
    flg = R["flagstone"]
    moss = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    red = R["red"]
    org = R["orange"]

    # Ground contact shadow across full base
    cv.rect(4, 44, 60, 46, kuro[0])
    cv.hline(6, 58, 46, kuro[0])

    # Strictly orthogonal 3/4 stone staircase in center (x=18..45, y=5..45)
    # 4 steps descending toward viewer: each has 6px flat tread top + 1px nosing + 4px vertical riser
    steps = [
        (5, 10, 11, 14),   # Step 4 (top landing)
        (15, 20, 21, 24),  # Step 3
        (25, 30, 31, 34),  # Step 2
        (35, 40, 41, 44),  # Step 1 (bottom step)
    ]
    cv.rect(17, 4, 46, 45, pav[0])
    for s_idx, (ty0, ty1, ny, ry1) in enumerate(steps):
        # Horizontal tread top plane (6px deep!)
        for y in range(ty0, ty1 + 1):
            for x in range(18, 46):
                col = stone[5] if y < ty0 + 3 else stone[4]
                # Stone block joint seams (strictly vertical & horizontal)
                joint_x = 27 if s_idx % 2 == 0 else 32
                joint_x2 = 38 if s_idx % 2 == 0 else 23
                if x in (joint_x, joint_x2):
                    col = stone[2]
                cv.px(x, y, col)
        # Bright 1px front stone nosing
        cv.hline(18, 45, ny, stone[6])
        for jx in ((27, 38) if s_idx % 2 == 0 else (23, 32)):
            cv.px(jx, ny, stone[3])
        # Vertical shaded riser (ry0..ry1)
        ry0 = ny + 1
        for y in range(ry0, ry1 + 1):
            for x in range(18, 46):
                col = pav[1] if y == ry0 else pav[2]
                if x in ((27, 38) if s_idx % 2 == 0 else (23, 32)):
                    col = pav[0]
                cv.px(x, y, col)
        # Moss patches nestled in tread corners & riser bases
        cv.rect(18, ty1 - 1, 21, ty1, moss[3])
        cv.px(19, ty1, moss[4])
        cv.rect(42, ty0, 45, ty0 + 1, moss[2])
        cv.px(44, ny + 1, moss[1])
        if s_idx in (1, 3):
            cv.hline(25, 28, ry1, moss[2])

    # Stepped stone cheek curbs flanking stairs (x=14..18 and x=45..49)
    for side_x0, side_x1 in ((14, 18), (45, 49)):
        for c_idx, (cy0, cy1) in enumerate(((3, 16), (13, 28), (24, 45))):
            top_h = 5
            cv.rect(side_x0, cy0, side_x1, cy1, pav[0])
            cv.rect(side_x0 + 1, cy0 + 1, side_x1 - 1, cy0 + top_h, flg[4])
            cv.hline(side_x0 + 1, side_x1 - 1, cy0 + top_h, flg[5])
            cv.rect(side_x0 + 1, cy0 + top_h + 1, side_x1 - 1, cy1 - 1, flg[2])

    # Lush blooming Japanese azalea (tsutsuji) shrubs flanking both sides!
    # Left bank (x=2..19, y=5..43) & Right bank (x=44..61, y=5..43)
    left_mounds = [
        (9, 12, 7, 6, 1),
        (14, 15, 6, 5, 2),
        (7, 22, 6, 6, 3),
        (13, 25, 6, 6, 4),
        (8, 33, 7, 7, 5),
        (14, 36, 6, 6, 6),
    ]
    right_mounds = [
        (54, 12, 7, 6, 7),
        (49, 15, 6, 5, 8),
        (56, 22, 6, 6, 9),
        (50, 25, 6, 6, 10),
        (55, 33, 7, 7, 11),
        (49, 36, 6, 6, 12),
    ]
    for cx, cy, rx, ry, sd in left_mounds + right_mounds:
        draw_leaf_cluster(cv, cx, cy, rx, ry, fol, seed=sd)

    # Low stone garden retaining border beneath the shrubs on outer bottom
    for bx0, bx1 in ((3, 17), (46, 60)):
        cv.rect(bx0, 41, bx1, 44, pav[1])
        cv.hline(bx0 + 1, bx1 - 1, 41, flg[4])
        for sx in range(bx0 + 4, bx1, 5):
            cv.vline(sx, 41, 44, pav[0])

    def stamp_azalea_blossom(bx: int, by: int, palette_kind: str) -> None:
        if palette_kind == "magenta":
            c_hi, c_mid, c_sh, c_ctr = pnk[5], pnk[4], pnk[2], pnk[1]
        else:
            c_hi, c_mid, c_sh, c_ctr = org[5], red[4], red[3], red[1]
        # Rich 4x3 / 5-petal azalea blossom cluster pillow
        cv.px(bx, by - 1, c_hi)
        cv.px(bx - 1, by - 1, c_hi)
        cv.px(bx - 1, by, c_mid)
        cv.px(bx, by, c_ctr)
        cv.px(bx + 1, by, c_hi)
        cv.px(bx + 1, by - 1, c_mid)
        cv.px(bx, by + 1, c_sh)
        cv.px(bx - 1, by + 1, c_mid)

    # Dense magenta & coral azalea blossoms covering upper & front shrub mounds
    left_flowers = [
        (7, 8, "magenta"), (11, 9, "magenta"), (14, 12, "coral"), (5, 12, "magenta"),
        (9, 13, "magenta"), (12, 15, "coral"), (16, 16, "magenta"), (5, 18, "magenta"),
        (9, 19, "coral"), (13, 21, "magenta"), (6, 23, "magenta"), (10, 24, "magenta"),
        (15, 25, "coral"), (7, 28, "coral"), (12, 28, "magenta"), (5, 32, "magenta"),
        (9, 32, "coral"), (14, 33, "magenta"), (7, 36, "coral"), (11, 37, "magenta"),
        (16, 37, "coral"),
    ]
    right_flowers = [
        (52, 8, "coral"), (56, 9, "magenta"), (49, 12, "magenta"), (58, 13, "coral"),
        (53, 14, "magenta"), (47, 17, "coral"), (56, 18, "magenta"), (51, 20, "coral"),
        (58, 22, "magenta"), (48, 24, "magenta"), (53, 25, "coral"), (57, 28, "coral"),
        (50, 29, "magenta"), (54, 32, "magenta"), (58, 33, "coral"), (49, 34, "coral"),
        (48, 37, "coral"), (53, 38, "magenta"), (57, 37, "magenta"),
    ]
    for fx, fy, kind in left_flowers + right_flowers:
        stamp_azalea_blossom(fx, fy, kind)

    # A few fallen magenta/coral petals resting on the stone steps!
    cv.px(22, 18, pnk[4])
    cv.px(39, 28, red[4])
    cv.px(25, 38, pnk[5])
    cv.px(41, 39, pnk[3])

    return cv


# ==============================================================================
# 5. jp-j20-spring-cart (4x3 -> 64x48, Class A)
# ==============================================================================
def gen_spring_cart() -> Canvas:
    cv = Canvas(64, 48)
    kuro = R["kuro"]
    wood = R["wood"]
    cedar = R["cedar"]
    stl = R["steel"]
    fol = R["foliage"]
    grn = R["green"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    nav = R["navy"]
    pnk = R["pink"]
    wht = R["white"]
    crm = R["cream"]
    brk = R["brick"]

    # Ground contact shadow underneath cart & wheels
    cv.rect(11, 43, 56, 45, kuro[0])
    cv.ellipse_shadow(23, 44, 8, 2, kuro[0])
    cv.ellipse_shadow(46, 44, 8, 2, kuro[0])

    # Rear wheel lower rims peeking 2px higher & darker for 3/4 depth
    for rcx in (25, 48):
        cv.ellipse(rcx, 35, 5.2, 5.2, wood[0])
        cv.ellipse(rcx, 35, 4.0, 4.0, wood[2])
        cv.ellipse(rcx, 35, 2.2, 2.2, kuro[0])

    # Wooden push-handle on left (x=4..13, y=19..27)
    cv.line(5, 20, 12, 24, wood[0])
    cv.line(5, 21, 12, 25, cedar[5])
    cv.line(5, 22, 12, 26, wood[2])
    cv.rect(4, 19, 6, 22, cedar[6])
    cv.px(4, 22, wood[1])

    # Main Class A rectangular wooden flower-cart bed (x=11..57, y=16..36)
    # Outer dark wood frame
    cv.rect(11, 16, 57, 36, wood[0])
    # 6px visible 3/4 planter box top rim & interior bed (y=17..22)
    cv.rect(12, 17, 56, 22, cedar[5])
    cv.rect(14, 18, 54, 21, wood[1])  # recessed dark soil/tray interior
    # 1px bright front rim lip (y=23) + 1px under-rim shadow (y=24)
    cv.hline(12, 56, 23, cedar[6])
    cv.hline(12, 56, 24, wood[1])

    # Front vertical slatted cedar side panels (y=25..35)
    cv.rect(12, 25, 56, 35, cedar[4])
    cv.hline(12, 56, 29, wood[2])
    cv.hline(12, 56, 30, cedar[5])
    cv.hline(12, 56, 35, wood[2])
    # Vertical corner & center battens + wrought-iron corner brackets
    for bx in (12, 13, 33, 34, 55, 56):
        cv.vline(bx, 23, 35, cedar[3] if bx in (13, 34, 55) else wood[2])
    for ix in (12, 56):
        cv.rect(ix, 24, ix + (1 if ix == 12 else -1), 26, stl[2])
        cv.rect(ix, 33, ix + (1 if ix == 12 else -1), 35, stl[2])

    # Overflowing Spring Tulips & Pansies arranged in rich tiered 3/4 beds!
    # Rear slightly taller row (tulips, y=7..19) + front row (pansies & tulips, y=12..22)
    # Dense crisp tulip leaf bed first (x=13..55, y=11..22)
    for x in range(13, 55):
        top_leaf = 11 + ((x * 5) % 4)
        for y in range(top_leaf, 22):
            if (x + y) % 3 == 0:
                cv.px(x, y, fol[4])
            elif x % 2 == 0:
                cv.px(x, y, fol[3])
            else:
                cv.px(x, y, grn[2])
        # Pointed upright tulip leaf tips
        if x % 3 == 0:
            cv.px(x, top_leaf - 1, fol[5])
            cv.px(x, top_leaf - 2, fol[1])

    # Terracotta flower pots peeking inside left & right of tray
    cv.rect(15, 18, 21, 21, brk[4])
    cv.hline(15, 21, 18, brk[5])
    cv.rect(46, 18, 52, 21, brk[4])
    cv.hline(46, 52, 18, brk[5])

    def draw_tulip(tx: int, ty: int, rmp: Sequence[tuple[int, int, int, int]]) -> None:
        # Stem
        cv.vline(tx, ty + 3, min(21, ty + 7), fol[4])
        # Cup-shaped 3-pronged tulip blossom (3x4)
        cv.rect(tx - 1, ty, tx + 1, ty + 2, rmp[4])
        cv.px(tx - 1, ty - 1, rmp[5])
        cv.px(tx, ty, rmp[5])
        cv.px(tx + 1, ty - 1, rmp[4])
        cv.px(tx + 1, ty + 2, rmp[2])
        cv.px(tx, ty + 2, rmp[3])
        cv.px(tx - 1, ty + 2, rmp[3])

    def draw_pansy(px: int, py: int, kind: str) -> None:
        if kind == "purple":
            outer, hi = nav[3], nav[5]
        elif kind == "violet_pink":
            outer, hi = pnk[2], pnk[4]
        else:
            outer, hi = yel[3], yel[5]
        cv.px(px - 1, py - 1, hi)
        cv.px(px + 1, py - 1, hi)
        cv.px(px - 1, py, outer)
        cv.px(px + 1, py, outer)
        cv.px(px, py + 1, outer)
        cv.px(px, py, yel[5] if kind != "yellow" else nav[2])

    # Left section: Bright Red Tulips (x=15..27)
    for tx, ty in ((16, 9), (20, 7), (24, 9), (18, 13), (22, 12), (26, 14)):
        draw_tulip(tx, ty, red)

    # Center section: Golden-Yellow Tulips (x=28..41)
    for tx, ty in ((29, 8), (33, 6), (37, 8), (40, 10), (31, 13), (35, 12), (39, 14)):
        draw_tulip(tx, ty, yel)

    # Right section: Rich Purple/Violet Tulips + Pansies cascade (x=42..54)
    purple_tulip = [nav[0], nav[1], nav[2], nav[3], nav[4], nav[5]]
    magenta_tulip = [pnk[0], pnk[1], pnk[2], pnk[3], pnk[4], pnk[5]]
    for tx, ty, trmp in (
        (44, 8, purple_tulip), (48, 7, magenta_tulip), (52, 9, purple_tulip),
        (46, 12, purple_tulip), (50, 13, magenta_tulip),
    ):
        draw_tulip(tx, ty, trmp)

    for px, py, k in (
        (43, 17, "purple"), (47, 17, "yellow"), (52, 17, "violet_pink"),
        (16, 17, "violet_pink"), (21, 18, "yellow"), (25, 17, "purple"),
        (33, 17, "purple"), (37, 18, "violet_pink"),
    ):
        draw_pansy(px, py, k)

    # Crisp dark foliage outline around top flower silhouette only where transparent
    cv.outline_opaque(fol[0], 12, 5, 56, 16)

    # Two spoked wooden wagon wheels in foreground (cx=22 and cx=45, cy=38, r=6)
    for wcx in (22, 45):
        # Outer iron tire rim
        cv.ellipse(wcx, 38, 6.2, 6.2, stl[0])
        cv.ellipse(wcx, 38, 5.3, 5.3, stl[3])
        # Wooden felloe ring
        cv.ellipse(wcx, 38, 4.4, 4.4, cedar[4])
        # Cut out interior space between spokes (showing shadow/underbody behind)
        cv.ellipse(wcx, 38, 3.2, 3.2, kuro[0])
        # 8 crisp wooden spokes (horizontal, vertical, diagonals)
        cv.hline(wcx - 3, wcx + 3, 38, cedar[5])
        cv.vline(wcx, 35, 41, cedar[5])
        for d in (-2, -1, 1, 2):
            cv.px(wcx + d, 38 + d, cedar[3])
            cv.px(wcx + d, 38 - d, cedar[3])
        # Center iron/wood hub
        cv.rect(wcx - 1, 37, wcx + 1, 39, stl[4])
        cv.px(wcx, 38, stl[1])

    return cv


# ==============================================================================
# 6. jp-j20-viewpoint-bin (3x3 -> 48x48, Class A)
# ==============================================================================
def gen_viewpoint_bin() -> Canvas:
    cv = Canvas(48, 48)
    kuro = R["kuro"]
    wood = R["wood"]
    cedar = R["cedar"]
    stone = R["stone"]
    pav = R["pavement"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    red = R["red"]
    yel = R["yellow"]
    fol = R["foliage"]
    moss = R["moss"]

    # Ground shadows
    cv.rect(2, 26, 46, 28, kuro[0])
    cv.ellipse_shadow(26, 44, 10, 3, kuro[0])
    cv.ellipse_shadow(39, 43, 7, 2, kuro[0])

    # Stone overlook curb running across background (x=2..45, y=21..27)
    cv.rect(2, 21, 45, 27, pav[0])
    cv.rect(3, 22, 44, 24, stone[5])  # 3px visible stone curb top
    cv.hline(3, 44, 24, stone[6])
    cv.rect(3, 25, 44, 26, stone[2])
    for jx in (14, 26, 37):
        cv.vline(jx, 22, 26, stone[1])
    # Subtle grass/moss tuft at far left & right of overlook curb
    draw_leaf_cluster(cv, 5, 25, 3, 2, fol, seed=2)
    cv.px(42, 26, moss[3])
    cv.px(43, 25, moss[4])

    # Timber hillside overlook guardrail fence (x=2..45, y=5..24)
    # Upper rail: 3px 3/4 top plane + 2px front face
    cv.rect(3, 8, 44, 14, wood[0])
    cv.rect(4, 9, 43, 11, cedar[5])
    cv.hline(4, 43, 11, cedar[6])
    cv.rect(4, 12, 43, 13, cedar[3])

    # Lower rail: 2px top + 2px front
    cv.rect(3, 16, 44, 20, wood[0])
    cv.hline(4, 43, 17, cedar[5])
    cv.rect(4, 18, 43, 19, cedar[2])

    # Three sturdy square timber fence posts (x=4..8, x=22..26, x=39..43)
    for px0 in (4, 22, 39):
        cv.rect(px0, 4, px0 + 4, 24, wood[0])
        # 4px 3/4 square post top cap (y=5..8)
        cv.rect(px0 + 1, 5, px0 + 3, 7, cedar[5])
        cv.hline(px0 + 1, px0 + 3, 8, cedar[6])
        # Front vertical post shaft (y=9..23)
        cv.rect(px0 + 1, 9, px0 + 3, 23, cedar[3])
        cv.vline(px0 + 1, 9, 23, cedar[4])
        cv.vline(px0 + 3, 9, 23, wood[2])

    # Classic Silver Japanese Coin-Operated Scenic Binocular Stand (x=15..35, y=13..45)
    # Heavy circular cast-steel base flange (x=17..33, y=38..44) with 5px 3/4 ellipse top
    cv.ellipse(25, 41, 8.0, 3.6, stl[0])
    cv.ellipse(25, 40, 7.0, 2.7, stl[4])
    cv.ellipse(24, 39.5, 4.5, 1.6, stl[5])
    for bx, by in ((19, 40), (31, 40), (22, 42), (28, 42)):
        cv.px(bx, by, stl[1])

    # Cylindrical pedestal column (x=23..27, y=29..40)
    for y in range(29, 41):
        cv.px(22, y, stl[0])
        cv.px(23, y, stl[5])
        cv.px(24, y, stl[6])
        cv.px(25, y, stl[4])
        cv.px(26, y, stl[2])
        cv.px(27, y, stl[0])

    # Coin-box housing mid-column (x=20..29, y=23..31) — Class A 4px 3/4 top + front
    cv.rect(20, 23, 29, 31, stl[0])
    cv.rect(21, 24, 28, 26, stl[5])
    cv.hline(21, 28, 26, stl[6])
    cv.rect(21, 27, 28, 30, stl[3])
    cv.vline(21, 27, 30, stl[4])
    # Coin slot, red return button & yellow 100-yen plate
    cv.vline(26, 27, 28, kuro[0])
    cv.px(26, 29, red[4])
    cv.rect(22, 28, 24, 29, yel[4])

    # Swivel U-yoke cradle (x=22..27, y=20..24)
    cv.rect(22, 20, 27, 23, stl[2])
    cv.px(23, 21, stl[5])
    cv.px(26, 21, stl[1])

    # Chunky Twin-Barrel Silver Scenic Binoculars Head (x=15..34, y=13..21)
    cv.rect(16, 13, 32, 21, stl[0])
    # Rear/left telescope barrel (y=14..16) + Front/right telescope barrel (y=17..19)
    cv.rect(17, 14, 31, 18, stl[5])
    cv.hline(18, 30, 14, cwh[5])      # bright specular ridge on rear barrel
    cv.hline(17, 31, 16, stl[2])      # crisp 3/4 seam between twin barrels
    cv.hline(18, 31, 17, cwh[5])      # bright specular ridge on front barrel
    cv.hline(17, 31, 18, stl[6])      # front barrel lip
    cv.rect(17, 19, 31, 20, stl[3])   # lower barrel shading
    cv.hline(17, 31, 20, stl[2])

    # Flared objective lens bells on overlook side (x=14..17, y=13..20)
    cv.rect(14, 13, 17, 20, stl[0])
    cv.rect(15, 14, 16, 16, stl[4])
    cv.rect(15, 17, 16, 19, stl[3])
    cv.px(14, 15, gls[4])
    cv.px(14, 18, gls[3])

    # Twin dark rubber eyepiece cups on viewer-right side (x=32..34, y=14..20)
    cv.rect(32, 14, 34, 16, kuro[1])
    cv.rect(32, 18, 34, 20, kuro[1])
    cv.px(34, 15, gls[4])
    cv.px(34, 19, gls[4])
    # Center brass/steel focus wheel
    cv.rect(24, 19, 26, 21, stl[4])
    cv.px(25, 20, cwh[5])

    # Small Class A wooden step-stool block placed right below eyepieces (x=34..43, y=34..43)
    cv.rect(34, 34, 43, 43, wood[0])
    cv.rect(35, 35, 42, 38, cedar[5])  # 4px 3/4 top plane
    cv.hline(35, 42, 38, cedar[6])     # 1px bright edge
    cv.hline(35, 42, 39, wood[1])      # 1px shadow
    cv.rect(35, 40, 42, 42, cedar[3])
    cv.rect(38, 42, 39, 43, kuro[0])   # leg arch gap

    return cv


# ==============================================================================
# 7. jp-j20-bamboo-fern-f (4x2 -> 64x32, Class A)
# ==============================================================================
def gen_bamboo_fern_f() -> Canvas:
    cv = Canvas(64, 32)
    kuro = R["kuro"]
    flg = R["flagstone"]
    stone = R["stone"]
    pav = R["pavement"]
    fol = R["foliage"]
    grn = R["green"]
    moss = R["moss"]
    straw = R["straw"]

    # Ground contact shadow
    cv.rect(3, 28, 61, 30, kuro[0])

    # Dressed garden stone curb foundation (x=3..60, y=22..28) — 4px 3/4 top + 2px front
    cv.rect(3, 21, 60, 28, pav[0])
    cv.rect(4, 22, 59, 25, flg[4])
    cv.hline(4, 59, 22, flg[5])
    cv.hline(4, 59, 25, stone[5])  # front edge
    cv.rect(4, 26, 59, 27, flg[2])
    for jx in (13, 24, 35, 46, 53):
        cv.vline(jx, 22, 27, flg[1])
    # Moss patches on curb stones
    for mx in (8, 26, 43, 55):
        cv.rect(mx, 24, mx + 2, 25, moss[3])

    # Yotsume-gaki (traditional 4-eye tied-bamboo lattice garden fence, x=3..60, y=3..24)
    # Slender vertical lattice bamboo pickets first (every 6px between main posts)
    picket_xs = [11, 16, 28, 33, 45, 50]
    for px in picket_xs:
        for y in range(6, 24):
            cv.px(px - 1, y, moss[1])
            cv.px(px, y, moss[4] if y % 6 != 0 else straw[4])
            cv.px(px + 1, y, moss[2])
        # Top node cap
        cv.hline(px - 1, px + 1, 5, straw[5])

    # Two middle horizontal bamboo rails (y=11..13 and y=17..19)
    for ry in (11, 17):
        for x in range(5, 59):
            node = (x % 9 == 0)
            cv.px(x, ry, moss[1])
            cv.px(x, ry + 1, straw[4] if node else moss[5])
            cv.px(x, ry + 2, moss[2] if not node else straw[2])
            cv.px(x, ry + 3, moss[0])

    # Thick top horizontal bamboo coping pole (y=4..8, 3px sunlit rounded top + 2px underside)
    for x in range(3, 61):
        node = (x % 10 == 4)
        cv.px(x, 4, moss[0])
        cv.px(x, 5, straw[5] if node else moss[5])
        cv.px(x, 6, straw[4] if node else fol[5])
        cv.px(x, 7, moss[3])
        cv.px(x, 8, moss[1])
    # End cross-section ellipses on top bamboo rail
    cv.vline(3, 5, 7, straw[4])
    cv.vline(60, 5, 7, straw[3])

    # Four sturdy main vertical bamboo posts (x=5..7, 21..23, 39..41, 56..58)
    main_posts = [5, 21, 39, 56]
    for mpx in main_posts:
        cv.rect(mpx - 1, 3, mpx + 3, 24, moss[0])
        # 3/4 elliptical cut bamboo node top cap (y=3..5)
        cv.rect(mpx, 3, mpx + 2, 4, straw[5])
        cv.px(mpx + 1, 4, moss[3])
        for y in range(5, 24):
            node = (y in (10, 16, 22))
            cv.px(mpx, y, straw[4] if node else fol[5])
            cv.px(mpx + 1, y, straw[3] if node else moss[4])
            cv.px(mpx + 2, y, moss[2])

    # Crisp black shuro-nawa (palm-fiber twine) cross-knots at every bamboo intersection!
    for kx in picket_xs + [p + 1 for p in main_posts]:
        for ky in (6, 12, 18):
            cv.px(kx, ky, kuro[0])
            cv.px(kx - 1, ky + 1, kuro[1])
            cv.px(kx + 1, ky + 1, kuro[0])

    # Fresh unfurling green spring ferns & spiral fiddleheads along the base (y=16..29)
    fern_bases = [7, 14, 23, 31, 41, 49, 57]
    for idx, fx in enumerate(fern_bases):
        # Dark fern base shadow cluster
        draw_leaf_cluster(cv, fx, 24, 3, 2, fol, seed=idx + 1)
        # Arching feathery fronds left & right
        for side in (-1, 1):
            for step in range(1, 5):
                lx = fx + side * step
                ly = 24 - step + (1 if step == 4 else 0)
                cv.px(lx, ly, fol[5] if side == -1 else fol[4])
                cv.px(lx, ly + 1, grn[2])
                if step in (2, 3):
                    cv.px(lx, ly - 1, fol[6] if side == -1 else grn[4])
        # Unfurling spiral zenmai fiddlehead shoot rising in center!
        sh_y = 18 if idx % 2 == 0 else 19
        cv.vline(fx, sh_y + 2, 23, fol[4])
        cv.px(fx, sh_y + 1, fol[5])
        cv.px(fx + (1 if idx % 2 == 0 else -1), sh_y, fol[6])
        cv.px(fx + (1 if idx % 2 == 0 else -1), sh_y + 1, moss[5])

    return cv


# ==============================================================================
# 8. jp-j20-park-map-kiosk (3x3 -> 48x48, Class A)
# ==============================================================================
def gen_park_map_kiosk() -> Canvas:
    cv = Canvas(48, 48)
    kuro = R["kuro"]
    wood = R["wood"]
    cedar = R["cedar"]
    stone = R["stone"]
    pav = R["pavement"]
    crm = R["cream"]
    fol = R["foliage"]
    grn = R["green"]
    blu = R["blue"]
    pnk = R["pink"]
    red = R["red"]
    yel = R["yellow"]
    cwh = R["coolwhite"]

    # Ground contact shadow
    cv.rect(5, 43, 43, 45, kuro[0])
    cv.ellipse_shadow(24, 44, 18, 2, kuro[0])

    # Small garden shrubs & stones tucked behind/beside post bases
    draw_leaf_cluster(cv, 6, 39, 3, 3, fol, seed=3)
    draw_leaf_cluster(cv, 41, 39, 3, 3, fol, seed=8)
    cv.px(5, 38, pnk[4])
    cv.px(42, 38, yel[4])

    # Left & Right square granite post-stone plinths (x=6..12, x=35..41, y=38..44)
    for sx0 in (6, 35):
        cv.rect(sx0, 38, sx0 + 6, 44, pav[0])
        cv.rect(sx0 + 1, 39, sx0 + 5, 41, stone[5])  # 3px 3/4 top
        cv.hline(sx0 + 1, sx0 + 5, 41, stone[6])
        cv.rect(sx0 + 1, 42, sx0 + 5, 43, stone[2])

    # Thick left (x=7..11) and right (x=36..40) timber support columns (y=15..40)
    for px0 in (7, 36):
        cv.rect(px0, 15, px0 + 4, 40, wood[0])
        cv.rect(px0 + 1, 15, px0 + 3, 39, cedar[3])
        cv.vline(px0 + 1, 15, 39, cedar[5])
        cv.vline(px0 + 3, 15, 39, wood[2])

    # Framed Trail-Map Display Cabinet (x=10..37, y=16..36)
    cv.rect(10, 16, 37, 36, wood[0])
    cv.rect(11, 17, 36, 34, cedar[3])
    # Colorful Park Walking-Route Map Board (x=13..34, y=18..32)
    cv.rect(13, 18, 34, 32, crm[5])
    cv.rect(14, 19, 28, 31, crm[6])

    # Top title banner inside map ("案内図" color bar)
    cv.rect(14, 19, 33, 20, grn[2])
    cv.px(16, 19, cwh[5])
    cv.px(18, 19, cwh[5])
    cv.px(20, 19, cwh[5])

    # Green park woods & hills patches on map
    cv.rect(14, 21, 19, 25, fol[5])
    cv.rect(15, 22, 18, 24, fol[6])
    cv.rect(22, 26, 27, 30, fol[5])
    cv.rect(14, 28, 18, 31, grn[4])

    # Winding blue park river/pond on map
    for rx, ry in ((14, 27), (15, 27), (16, 26), (17, 26), (18, 26), (19, 27), (20, 27), (21, 26), (21, 25), (22, 24), (23, 24)):
        cv.px(rx, ry, blu[4])
    cv.rect(23, 22, 26, 24, blu[5])  # pond

    # Pink sakura/azalea scenic icons & dotted red walking trail
    cv.rect(16, 22, 17, 23, pnk[4])
    cv.rect(24, 28, 25, 29, pnk[4])
    for tx, ty in ((15, 30), (17, 29), (19, 28), (20, 25), (22, 22), (25, 25), (26, 27)):
        cv.px(tx, ty, red[3])
    # Bold red/yellow "You Are Here" marker
    cv.px(20, 29, red[4])
    cv.px(20, 28, yel[5])

    # Right-side map legend column (x=29..33, y=22..31)
    cv.vline(29, 21, 31, crm[3])
    for ly, lc in ((22, red[3]), (24, blu[4]), (26, fol[4]), (28, pnk[3])):
        cv.px(30, ly, lc)
        cv.hline(31, 33, ly, kuro[2])
    # Subtle glass cover diagonal reflection glint
    cv.line(14, 23, 17, 20, cwh[5])

    # Lower 3/4 wooden brochure ledge shelf (x=10..37, y=33..37, 2px top + 2px front)
    cv.rect(10, 33, 37, 37, wood[0])
    cv.hline(11, 36, 34, cedar[5])
    cv.hline(11, 36, 35, cedar[6])
    cv.hline(11, 36, 36, wood[2])

    # Class A Kirizuma Gable Wood-Shingle Canopy Roof (x=3..44, y=3..16)
    # Strictly vertical left/right gable sides (zero trapezoid taper!) + 10px 3/4 shingled roof plane
    cv.rect(3, 3, 44, 14, wood[0])
    # Top timber ridge beam (y=4..5) with brass end caps
    cv.hline(4, 43, 4, cedar[6])
    cv.hline(4, 43, 5, cedar[4])
    cv.rect(4, 4, 5, 5, yel[4])
    cv.rect(42, 4, 43, 5, yel[3])

    # Overlapped wood shingle courses (strictly vertical left/right edges x=3..44, y=6..13)
    for y in range(6, 14):
        course_row = (y - 6) % 3
        shingle_off = ((y - 6) // 3) * 3
        for x in range(4, 44):
            if course_row == 2:
                col = wood[2]  # shingle overlap step shadow
            elif (x + shingle_off) % 5 == 0:
                col = wood[3]  # vertical shingle seam
            else:
                if y < 9:
                    col = cedar[5] if x < 30 else cedar[4]
                else:
                    col = cedar[4] if x < 28 else cedar[3]
            cv.px(x, y, col)

    # Crisp 1px front roof fascia edge (y=14) + 2px deep eave shadow onto posts/cabinet (y=15..16)
    cv.hline(3, 44, 14, cedar[6])
    cv.px(3, 14, wood[0])
    cv.px(44, 14, wood[0])
    cv.hline(4, 43, 15, wood[1])
    cv.hline(6, 41, 16, wood[0])

    return cv


# ==============================================================================
# 9. jp-j20-bonsai-rack (4x3 -> 64x48, Class A)
# ==============================================================================
def gen_bonsai_rack() -> Canvas:
    cv = Canvas(64, 48)
    kuro = R["kuro"]
    wood = R["wood"]
    cedar = R["cedar"]
    fol = R["foliage"]
    grn = R["green"]
    moss = R["moss"]
    red = R["red"]
    mpl = R["maple"]
    org = R["orange"]
    blu = R["blue"]
    tel = R["teal"]
    brk = R["brick"]
    yel = R["yellow"]

    # Ground contact shadow underneath 4 legs & bench span
    cv.rect(4, 44, 59, 46, kuro[0])

    # Back-tier support legs & cross-rails (x=6..57, y=27..43, darkened in depth)
    for lx in (7, 30, 54):
        cv.rect(lx, 27, lx + 2, 43, wood[0])
        cv.vline(lx + 1, 27, 42, wood[2])
    cv.hline(8, 55, 39, wood[1])

    # Upper Rear Display Shelf (x=5..58, y=20..28) — strict orthogonal Class A 5px top + front
    cv.rect(5, 20, 58, 28, wood[0])
    for y in range(21, 26):
        col = cedar[5] if y in (21, 23, 25) else cedar[4]
        cv.hline(6, 57, y, col)
    cv.hline(6, 57, 25, cedar[6])  # bright 1px front lip
    cv.hline(6, 57, 26, wood[1])   # eave shadow
    cv.hline(6, 57, 27, cedar[3])  # front apron

    # Lower Front Display Shelf (x=3..60, y=30..38) — strict orthogonal Class A 5px top + front
    cv.rect(3, 30, 60, 38, wood[0])
    for y in range(31, 36):
        col = cedar[5] if y in (31, 33, 35) else cedar[4]
        cv.hline(4, 59, y, col)
    cv.hline(4, 59, 35, cedar[6])  # bright 1px front lip
    cv.hline(4, 59, 36, wood[1])   # under-lip shadow
    cv.hline(4, 59, 37, cedar[3])  # front fascia

    # Four sturdy front legs (y=38..45)
    for flx in (5, 23, 39, 56):
        cv.rect(flx, 38, flx + 3, 45, wood[0])
        cv.vline(flx + 1, 38, 44, cedar[4])
        cv.vline(flx + 2, 38, 44, cedar[2])
    # Front cross-stretcher tie bar
    cv.hline(8, 23, 41, wood[2])
    cv.hline(26, 39, 41, wood[2])
    cv.hline(42, 56, 41, wood[2])

    def draw_bonsai_pot(
        x0: int,
        x1: int,
        y_top: int,
        y_bot: int,
        pot_ramp: Sequence[tuple[int, int, int, int]],
    ) -> None:
        # Shadow cast on cedar shelf
        cv.hline(x0 + 1, x1 + 1, y_bot + 1, wood[1])
        # Pot outline & 3/4 rim + mossy soil top (3px visible soil/rim top)
        cv.rect(x0, y_top, x1, y_bot, pot_ramp[0])
        cv.rect(x0 + 1, y_top + 1, x1 - 1, y_top + 2, moss[3])
        cv.hline(x0 + 2, x1 - 2, y_top + 1, moss[4])
        # Flared pot lip
        cv.hline(x0, x1, y_top + 2, pot_ramp[4])
        cv.px(x0, y_top + 2, pot_ramp[1])
        cv.px(x1, y_top + 2, pot_ramp[1])
        # Front glazed ceramic wall
        cv.rect(x0 + 1, y_top + 3, x1 - 1, y_bot - 1, pot_ramp[3])
        cv.rect(x0 + 2, y_top + 3, (x0 + x1) // 2, y_bot - 1, pot_ramp[4])
        # Little ceramic pot feet gaps at bottom center
        if x1 - x0 >= 10:
            cv.rect(x0 + 4, y_bot, x1 - 4, y_bot, wood[1])

    # BONSAI 1 (Upper-Left, x=8..25, y=4..23): Sculpted Black Pine (Kuromatsu) in brown Tokoname pot
    draw_bonsai_pot(10, 23, 18, 23, brk)
    # Gnarled S-curved pine trunk & branches
    for tx, ty, tc in (
        (16, 18, wood[4]), (17, 18, wood[2]), (15, 17, wood[4]), (16, 17, wood[3]),
        (15, 16, cedar[4]), (16, 15, wood[3]), (17, 14, cedar[4]), (16, 13, wood[4]),
        (13, 14, wood[3]), (12, 13, wood[4]), (19, 13, wood[2]), (20, 12, wood[3]),
        (16, 11, cedar[4]), (15, 10, wood[3]),
    ):
        cv.px(tx, ty, tc)
    # Three sculpted flat pine cloud-pads
    draw_leaf_cluster(cv, 11, 12, 4, 2, fol, seed=11)
    draw_leaf_cluster(cv, 21, 11, 4, 2, fol, seed=12)
    draw_leaf_cluster(cv, 16, 7, 5, 3, fol, seed=13)

    # BONSAI 2 (Upper-Right, x=38..56, y=4..23): Crimson Spring Deshojo Maple in cobalt-blue pot
    draw_bonsai_pot(40, 53, 18, 23, blu)
    # Slender branching maple trunk
    for tx, ty, tc in (
        (46, 18, wood[4]), (47, 18, wood[2]), (46, 17, cedar[4]), (46, 16, wood[3]),
        (45, 15, cedar[4]), (47, 14, wood[3]), (44, 13, wood[3]), (49, 13, wood[2]),
        (46, 12, cedar[4]),
    ):
        cv.px(tx, ty, tc)
    # Lush layered crimson-scarlet maple foliage clouds
    maple_ramp = [mpl[0], mpl[2], red[2], red[3], red[4], org[4]]
    draw_leaf_cluster(cv, 42, 11, 4, 3, maple_ramp, seed=21)
    draw_leaf_cluster(cv, 51, 12, 4, 2, maple_ramp, seed=22)
    draw_leaf_cluster(cv, 46, 7, 5, 3, maple_ramp, seed=23)

    # BONSAI 3 (Lower-Center Front Shelf, x=22..41, y=15..34): Twin-pad Masterpiece Pine in celadon pot
    draw_bonsai_pot(25, 38, 29, 34, tel)
    # Exposed nebari roots & dramatic sweeping trunk
    for tx, ty, tc in (
        (30, 29, cedar[4]), (31, 29, wood[4]), (32, 29, wood[2]),
        (31, 28, cedar[5]), (32, 28, wood[3]), (32, 27, cedar[4]),
        (31, 26, cedar[5]), (30, 25, wood[3]), (31, 24, cedar[4]),
        (28, 25, wood[3]), (34, 25, wood[2]), (35, 24, wood[3]),
    ):
        cv.px(tx, ty, tc)
    emerald_ramp = [grn[0], fol[1], grn[2], fol[4], grn[4], fol[6]]
    draw_leaf_cluster(cv, 26, 23, 4, 2, emerald_ramp, seed=31)
    draw_leaf_cluster(cv, 36, 23, 4, 2, emerald_ramp, seed=32)
    draw_leaf_cluster(cv, 31, 19, 5, 3, emerald_ramp, seed=33)

    # Tiny long-spout brass bonsai watering can (jouro) resting on lower-left shelf (x=7..15, y=28..34)
    cv.rect(8, 30, 12, 34, org[1])
    cv.rect(9, 30, 11, 31, yel[5])  # 3/4 cylindrical top cap
    cv.rect(9, 32, 11, 33, yel[3])
    cv.px(7, 31, yel[4])            # handle loop
    cv.px(7, 32, org[2])
    cv.line(12, 32, 15, 29, yel[4]) # slender long brass bonsai spout
    cv.px(15, 29, yel[5])

    return cv


# ==============================================================================
# 10. jp-j20-clover-turf-dc (3x2 -> 48x32, Class C walkable ground decal)
# ==============================================================================
def gen_clover_turf_dc() -> Canvas:
    cv = Canvas(48, 32)
    lawn = R["lawn"]
    fol = R["foliage"]
    moss = R["moss"]
    yel = R["yellow"]
    org = R["orange"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]

    # Organic natural clover-patch silhouette (flat walkable ground decal, binary alpha)
    lobes = [
        (24.0, 16.5, 19.5, 11.2),
        (13.0, 17.5, 10.5, 8.5),
        (35.0, 15.5, 10.5, 8.8),
        (20.0, 12.0, 11.0, 7.5),
        (29.0, 20.0, 11.5, 7.8),
    ]
    inside = np.zeros((32, 48), dtype=bool)
    for y in range(2, 30):
        for x in range(2, 46):
            val = 0.0
            for cx, cy, rx, ry in lobes:
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 < 1.35:
                    val = max(val, 1.0 - d2)
            # Crisp 2px scalloped leaf-edge modulation
            ang_hash = ((x // 2) * 19 + (y // 2) * 31) % 7
            thresh = 0.08 + (0.06 if ang_hash in (0, 3) else 0.0)
            if val > thresh:
                inside[y, x] = True

    # Base lush turf weave using calm walkable lawn/moss cluster tones
    for y in range(32):
        for x in range(48):
            if not inside[y, x]:
                continue
            # Check edge proximity for grounded dark-green turf rim (no black!)
            is_bot_edge = (y + 1 >= 32) or (not inside[y + 1, x])
            is_top_edge = (y - 1 < 0) or (not inside[y - 1, x])
            is_side_edge = (x - 1 < 0) or (not inside[y, x - 1]) or (x + 1 >= 48) or (not inside[y, x + 1])

            if is_bot_edge:
                col = lawn[0]
            elif is_side_edge and not is_top_edge:
                col = lawn[1]
            else:
                # 2~3px shamrock/turf cluster weave (calm contrast, zero 1px sand noise)
                gx = (x + (y % 2)) // 3
                gy = y // 2
                h = (gx * 23 + gy * 13) % 7
                if h in (0, 4):
                    col = lawn[3]
                elif h in (1, 5):
                    col = lawn[2]
                elif h == 2:
                    col = moss[3]
                else:
                    col = lawn[4]
            cv.px(x, y, col)

    # Distinct 3-leaf shamrock clover clusters across the patch
    clover_spots = [
        (9, 16), (14, 13), (18, 20), (22, 11), (25, 16),
        (29, 13), (33, 19), (38, 15), (15, 23), (27, 23),
    ]
    for cx, cy in clover_spots:
        cv.px(cx, cy, lawn[1])          # stem center
        cv.px(cx - 1, cy - 1, lawn[5])  # top-left leaflet
        cv.px(cx + 1, cy - 1, lawn[4])  # top-right leaflet
        cv.px(cx, cy + 1, lawn[4])      # bottom leaflet

    # Bright golden-yellow spring dandelions (2x2 / 3x2 blossoms)
    dandelions = [(12, 17), (20, 14), (28, 18), (35, 13), (23, 22), (16, 10)]
    for dx, dy in dandelions:
        cv.px(dx - 1, dy, fol[2])
        cv.px(dx, dy + 1, fol[2])
        cv.px(dx, dy, yel[5])
        cv.px(dx + 1, dy, yel[4])
        cv.px(dx, dy - 1, yel[5])
        cv.px(dx + 1, dy - 1, org[4])

    # Tiny white clover blossoms & a fluffy dandelion seed puffball
    white_blossoms = [(10, 20), (17, 17), (24, 13), (31, 15), (37, 18), (20, 24), (32, 22)]
    for wx, wy in white_blossoms:
        cv.px(wx, wy, wht[6])
        cv.px(wx + 1, wy, crm[5])
        cv.px(wx, wy + 1, moss[4])

    # Fluffy white puffball at (26, 10)
    cv.px(26, 10, cwh[5])
    cv.px(27, 10, wht[4])
    cv.px(26, 11, cwh[3])

    return cv


# ==============================================================================
# Preview 4x + 1x Inset QA Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j20-koinobori-pole", "1. koinobori-pole", "3x4 (48x64px) | Class A", gen_koinobori_pole),
    ("jp-j20-nyugaku-board", "2. nyugaku-board", "2x3 (32x48px) | Class A", gen_nyugaku_board),
    ("jp-j20-tea-field-row", "3. tea-field-row", "4x2 (64x32px) | Class B", gen_tea_field_row),
    ("jp-j20-azalea-steps", "4. azalea-steps", "4x3 (64x48px) | Class B", gen_azalea_steps),
    ("jp-j20-spring-cart", "5. spring-cart", "4x3 (64x48px) | Class A", gen_spring_cart),
    ("jp-j20-viewpoint-bin", "6. viewpoint-bin", "3x3 (48x48px) | Class A", gen_viewpoint_bin),
    ("jp-j20-bamboo-fern-f", "7. bamboo-fern-f", "4x2 (64x32px) | Class A", gen_bamboo_fern_f),
    ("jp-j20-park-map-kiosk", "8. park-map-kiosk", "3x3 (48x48px) | Class A", gen_park_map_kiosk),
    ("jp-j20-bonsai-rack", "9. bonsai-rack", "4x3 (64x48px) | Class A", gen_bonsai_rack),
    ("jp-j20-clover-turf-dc", "10. clover-turf-dc", "3x2 (48x32px) | Class C", gen_clover_turf_dc),
]


def build_preview_sheet(saved_paths: list[tuple[Path, str, str]]) -> None:
    cols = 5
    rows = 2
    card_w, card_h = 310, 336
    pad = 12
    header_h = 34
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 10
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * 10

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    title = "J20 Japanese Seasons & Nature Vignette - Batch j20_b02 Spring Koinobori, Tea, Azalea & Bonsai (4x QA + 1x | fable-city.json)"
    draw.text((pad, 10), title, fill=(230, 236, 245, 255))

    for idx, (p, short_name, meta) in enumerate(saved_paths):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * (card_w + 10)
        y0 = header_h + r * (card_h + 10)
        draw.rectangle([x0, y0, x0 + card_w - 1, y0 + card_h - 1], fill=(24, 29, 40, 255), outline=(55, 65, 82, 255))

        im = Image.open(p).convert("RGBA")
        w, h = im.size
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)

        # Checkerboard stage sized cleanly around 4x sprite (no clipping!)
        st_w = max(im4.width + 24, 160)
        st_h = min(card_h - 68, max(im4.height + 20, 148))
        sx0 = x0 + (card_w - st_w) // 2
        sy0 = y0 + 10 + ((card_h - 68) - st_h) // 2
        tile = 8
        for cy in range(sy0, sy0 + st_h, tile):
            for cx in range(sx0, sx0 + st_w, tile):
                even = ((cx - sx0) // tile + (cy - sy0) // tile) % 2 == 0
                bg = (36, 42, 56, 255) if even else (30, 35, 47, 255)
                draw.rectangle([cx, cy, min(sx0 + st_w - 1, cx + tile - 1), min(sy0 + st_h - 1, cy + tile - 1)], fill=bg)
        draw.rectangle([sx0, sy0, sx0 + st_w - 1, sy0 + st_h - 1], outline=(64, 74, 94, 255))

        px = sx0 + (st_w - im4.width) // 2
        py = sy0 + (st_h - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box at bottom-right of card
        in_w = max(w + 14, 48)
        in_h = max(h + 10, 44)
        ix0 = x0 + card_w - in_w - 10
        iy0 = y0 + card_h - in_h - 8
        draw.rectangle([ix0, iy0, ix0 + in_w - 1, iy0 + in_h - 1], fill=(32, 38, 50, 255), outline=(75, 86, 108, 255))
        sheet.alpha_composite(im, (ix0 + (in_w - w) // 2, iy0 + (in_h - h) // 2))

        # Labels at bottom-left
        draw.text((x0 + 10, y0 + card_h - 42), short_name, fill=(238, 242, 250, 255))
        draw.text((x0 + 10, y0 + card_h - 24), meta, fill=(154, 165, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[Path, str, str]] = []
    for item_id, short_name, meta, fn in ITEMS:
        cv = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        cv.save(out_path)
        saved.append((out_path, short_name, meta))
        print(f"Generated {out_path.name} ({cv.w}x{cv.h})")
    build_preview_sheet(saved)
    print(f"Generated {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
