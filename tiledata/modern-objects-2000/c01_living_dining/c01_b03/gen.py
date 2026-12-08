#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2,000 Batch c01_b03:
커피테이블·사이드테이블·콘솔 10종 (Coffee Tables, Side Tables & Consoles).

Locked 100% to harness/object-gen-v2/palettes/fable-city.json with strict
binary alpha (0 or 255), 0 pure-black pixels, and Form-Class A/B/C 3/4 depth.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
PREVIEW_PATH = Path(__file__).resolve().parent / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.grid: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = c

    def px_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.grid[y][x][3] == 0:
            self.grid[y][x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, border: RGBA, fill: RGBA | None = None) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA, core: RGBA | None = None) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                self.px_if_empty(x, y, c)
        if core is not None and x1 - x0 >= 4 and y1 - y0 >= 2:
            for y in range(y0 + 1, y1):
                for x in range(x0 + 2, x1 - 1):
                    self.px(x, y, core)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA, core: RGBA | None = None) -> None:
        for y in range(self.h):
            for x in range(self.w):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    col = core if (core is not None and d <= 0.45) else c
                    self.px_if_empty(x, y, col)

    def save(self, out_path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [c for row in self.grid for c in row]
        im.putdata(flat)
        im.save(out_path)


# ---------------------------------------------------------------------------
# 1. mo2k-c01-coffee-tbl-wood (2x2 = 32x32, Form-Class A)
# Warm walnut rectangular coffee table with deep 7px tabletop holding art book,
# ceramic mug, remote control, lower shelf.
# ---------------------------------------------------------------------------
def gen_coffee_tbl_wood() -> Canvas:
    cv = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    pv = R["pavement"]
    kr = R["kuro"]

    # Ground cast shadow (down-right bias)
    cv.shadow_rect(4, 27, 30, 30, pv[0], kr[1])

    # Rear legs (staggered higher & darker for 3/4 depth)
    cv.rect(6, 16, 7, 26, dw[1])
    cv.vline(7, 16, 26, dw[2])
    cv.rect(24, 16, 25, 26, dw[1])
    cv.vline(24, 16, 26, dw[2])

    # Lower slatted walnut shelf (x=5..26, y=21..25)
    cv.hline(5, 26, 21, dw[1])
    for x in range(5, 27):
        tone_top = wd[3] if x < 17 else wd[2]
        tone_mid = dw[4] if x < 19 else dw[3]
        cv.px(x, 22, tone_top)
        cv.px(x, 23, dw[2] if x % 5 == 0 else tone_mid)
        cv.px(x, 24, wd[3] if x < 15 else dw[3])
    cv.hline(5, 26, 25, dw[1])
    # Folded magazine tucked on lower shelf
    cv.rect(9, 21, 16, 23, R["cream"][4])
    cv.hline(9, 16, 21, R["aka"][4])
    cv.hline(10, 15, 22, R["cream"][5])
    cv.hline(9, 16, 24, dw[2])

    # Front vertical legs (x=3..5 and x=26..28, y=16..29)
    for lx, lit, mid, out_l, out_r in [
        (3, cd[3], wd[3], dw[0], dw[1]),
        (26, wd[4], wd[2], dw[1], dw[0]),
    ]:
        cv.vline(lx, 16, 29, out_l)
        cv.vline(lx + 1, 16, 28, lit)
        cv.vline(lx + 2, 16, 29, out_r if lx == 26 else mid)
        if lx == 3:
            cv.vline(lx + 2, 16, 28, mid)
            cv.px(lx + 2, 29, dw[0])
        else:
            cv.vline(lx + 1, 16, 28, lit)
            cv.vline(lx, 16, 28, mid)
            cv.px(lx, 29, dw[0])
        # Under-apron leg shadow & warm brass foot cap
        cv.hline(lx + 1, lx + 1, 17, dw[2])
        cv.px(lx + 1, 28, R["yellow"][3])
        cv.hline(lx, lx + 2, 29, dw[0])

    # Rectangular 3/4 tabletop (x=2..29, y=6..16) — strictly horizontal/vertical
    cv.hline(3, 28, 6, dw[1])
    cv.vline(2, 7, 15, dw[0])
    cv.vline(29, 7, 15, dw[0])

    # 7px deep tabletop surface (y=7..13) with warm top-left sunlight & walnut grain
    for y in range(7, 14):
        for x in range(3, 29):
            dist = (x - 3) * 0.6 + (y - 7) * 1.4
            if dist < 8:
                c = cd[4]
            elif dist < 16:
                c = wd[5]
            elif dist < 23:
                c = wd[4]
            else:
                c = wd[3]
            cv.px(x, y, c)

    # Organic walnut wood-grain lines
    for gx, gy, gl, gc in [
        (4, 8, 7, cd[5]),
        (14, 8, 6, wd[3]),
        (7, 10, 8, wd[3]),
        (20, 9, 6, wd[2]),
        (4, 12, 6, wd[3]),
        (15, 12, 9, wd[2]),
    ]:
        cv.hline(gx, gx + gl - 1, gy, gc)

    # Crisp 1px front chamfer highlight (y=14) + 2px front apron (y=15..16)
    for x in range(3, 29):
        cv.px(x, 14, cd[5] if x < 16 else cd[3])
        cv.px(x, 15, wd[2] if x < 18 else dw[3])
        cv.px(x, 16, dw[1])

    # Props on tabletop:
    # 1) Hardcover art book (x=5..13, y=7..12)
    cv.hline(6, 14, 12, wd[2])  # drop shadow
    cv.vline(14, 8, 12, wd[2])
    cv.rect(5, 7, 12, 10, R["navy"][2])
    cv.hline(5, 11, 7, R["navy"][4])
    cv.vline(5, 7, 10, R["navy"][3])
    # Cover art motif
    cv.rect(7, 8, 10, 9, R["cream"][5])
    cv.rect(8, 8, 9, 9, R["orange"][4])
    # Crisp white page block along front (y=11) & right (x=13)
    cv.hline(5, 12, 11, R["cream"][6])
    cv.px(5, 11, R["navy"][1])
    cv.vline(13, 8, 11, R["cream"][4])

    # 2) Ceramic coffee mug (x=16..20, y=5..10)
    cv.hline(16, 20, 10, wd[2])
    cv.rect(16, 6, 19, 9, R["cream"][5])
    cv.vline(16, 6, 9, R["white"][6])
    cv.vline(19, 6, 9, R["cream"][3])
    cv.hline(16, 19, 5, R["white"][6])
    cv.hline(17, 18, 6, dw[1])  # dark espresso inside rim
    # Mug handle
    cv.px(20, 7, R["cream"][4])
    cv.px(20, 8, R["cream"][3])

    # 3) Sleek TV remote (x=23..25, y=8..12)
    cv.vline(26, 9, 12, wd[2])
    cv.rect(23, 8, 25, 12, kr[1])
    cv.vline(23, 8, 12, kr[3])
    cv.px(24, 8, R["red"][3])
    cv.px(24, 10, R["steel"][5])
    cv.px(24, 11, kr[4])

    return cv


# ---------------------------------------------------------------------------
# 2. mo2k-c01-coffee-tbl-glass (2x2 = 32x32, Form-Class B)
# Sleek chrome-frame tempered glass coffee table showing translucent sky sheen,
# magazine visible on lower oak shelf.
# ---------------------------------------------------------------------------
def gen_coffee_tbl_glass() -> Canvas:
    cv = Canvas(32, 32)
    st = R["steel"]
    gl = R["glass"]
    cw = R["coolwhite"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]

    # Ground shadow
    cv.shadow_rect(4, 27, 30, 30, R["pavement"][0], R["kuro"][1])

    # Rear chrome legs (x=5..6, x=25..26, y=15..26)
    for rx in (5, 25):
        cv.vline(rx, 15, 26, st[1])
        cv.vline(rx + 1, 15, 26, st[2])

    # Lower warm oak shelf (x=4..27, y=21..25)
    cv.hline(4, 27, 21, dw[1])
    for y in range(22, 25):
        for x in range(4, 28):
            c = cd[4] if (x + y) < 38 else cd[3]
            cv.px(x, y, c)
    cv.hline(4, 27, 25, wd[2])
    cv.hline(4, 27, 26, dw[1])

    # Colorful magazines resting on lower oak shelf (visible clearly below glass!)
    # Magazine A: terracotta/coral
    cv.rect(8, 21, 15, 24, R["aka"][4])
    cv.hline(8, 15, 21, R["white"][6])
    cv.rect(9, 22, 11, 23, R["aka"][6])
    cv.rect(12, 22, 14, 23, R["navy"][2])
    cv.hline(8, 15, 24, R["cream"][5])
    # Magazine B: teal-cyan zine slightly angled/beside
    cv.rect(17, 22, 22, 24, R["teal"][3])
    cv.hline(17, 22, 22, R["teal"][5])
    cv.px(19, 23, R["yellow"][4])

    # Slim chrome upper perimeter frame & Class B tempered glass top (x=2..29, y=7..15)
    cv.hline(3, 28, 7, st[1])
    cv.hline(3, 28, 8, st[5])
    cv.vline(2, 8, 15, st[0])
    cv.vline(3, 8, 15, st[5])
    cv.vline(28, 8, 15, st[3])
    cv.vline(29, 8, 15, st[0])

    # Tempered glass pane (x=4..27, y=8..14 — 7px deep cool sky sheen)
    for y in range(8, 15):
        for x in range(4, 28):
            # Subtle base sky-aqua gradient
            if y == 8:
                c = gl[3]
            elif x + y < 24:
                c = gl[5]
            elif x + y < 34:
                c = gl[4]
            else:
                c = gl[3]
            cv.px(x, y, c)

    # Subtle refracted hint of rear chrome legs, crossbar & lower magazines through glass
    cv.hline(5, 26, 9, R["tile"][3])
    cv.rect(5, 9, 6, 13, R["tile"][3])
    cv.rect(25, 9, 26, 13, R["tile"][3])
    cv.rect(9, 12, 14, 13, R["tile"][5])
    cv.rect(17, 12, 21, 13, R["glass"][4])

    # Crisp diagonal tempered-glass specular reflections
    for offset in range(7):
        cv.px(6 + offset, 8 + min(6, offset), cw[5])
        cv.px(7 + offset, 8 + min(6, offset), gl[6])
    for offset in range(5):
        cv.px(16 + offset, 9 + offset, gl[6])
    for offset in range(4):
        cv.px(21 + offset, 8 + offset, cw[4])

    # Slim 1px tempered cyan glass front edge (y=14) + 1px chrome front rail (y=15)
    cv.hline(4, 27, 14, gl[6])
    for x in range(3, 29):
        cv.px(x, 15, st[6] if x < 16 else st[4])
        cv.px(x, 16, st[1])

    # Front sleek chrome legs (x=2..4 and x=27..29, y=15..29)
    for lx, is_left in [(2, True), (27, False)]:
        cv.vline(lx, 15, 29, st[0] if is_left else st[3])
        cv.vline(lx + 1, 15, 28, cw[4] if is_left else st[5])
        cv.vline(lx + 2, 15, 29, st[2] if is_left else st[0])
        cv.hline(lx, lx + 2, 29, st[0])
        cv.px(lx + 1, 29, st[2])

    return cv


# ---------------------------------------------------------------------------
# 3. mo2k-c01-coffee-tbl-marble (2x2 = 32x32, Form-Class A)
# Round cream-veined marble coffee table on matte gold geometric legs with
# small brass tray and candle.
# ---------------------------------------------------------------------------
def gen_coffee_tbl_marble() -> Canvas:
    cv = Canvas(32, 32)
    wh = R["white"]
    sn = R["stone"]
    cr = R["cream"]
    yl = R["yellow"]
    st = R["straw"]

    # Elliptical floor shadow
    cv.shadow_ellipse(16.0, 27.8, 11.8, 2.6, R["pavement"][0], R["kuro"][1])

    # Rear matte-gold struts (y=18..25)
    for rx in (10, 21):
        cv.vline(rx, 18, 25, yl[0])
        cv.vline(rx + 1, 18, 25, yl[1])

    # Lower elliptical matte-gold geometric ring stretcher (continuous crisp band)
    cx, cy_ring, rx_ring, ry_ring = 15.5, 25.2, 10.5, 2.7
    for y in range(21, 30):
        for x in range(3, 29):
            d = ((x - cx) / rx_ring) ** 2 + ((y - cy_ring) / ry_ring) ** 2
            if 0.56 <= d <= 1.12:
                if y <= 24:
                    cv.px(x, y, yl[1] if d < 0.90 else yl[0])
                else:
                    cv.px(x, y, yl[4] if x < 16 else yl[3])
                    cv.px_if_empty(x, y + 1, yl[0])

    # Front geometric brass legs (left, right, and center front vertical strut)
    for lx, y_top, y_bot, hi, sh in [
        (5, 16, 27, yl[4], yl[2]),
        (25, 16, 27, yl[3], yl[1]),
        (15, 19, 29, yl[5], yl[2]),
    ]:
        cv.vline(lx, y_top, y_bot - 1, hi)
        cv.vline(lx + 1, y_top, y_bot - 1, sh)
        cv.hline(lx, lx + 1, y_bot, yl[0])

    # Marble slab front thickness (shifted +2px down from top ellipse)
    mcx, mcy, mrx, mry = 15.5, 11.5, 13.2, 5.8
    for y in range(6, 21):
        for x in range(1, 31):
            d_rim = ((x - mcx) / mrx) ** 2 + ((y - (mcy + 2.1)) / mry) ** 2
            if d_rim <= 1.0:
                if d_rim > 0.86 or y >= 18:
                    cv.px(x, y, sn[1])
                else:
                    cv.px(x, y, sn[5] if x < 13 else (sn[4] if x < 21 else sn[3]))

    # Elliptical 3/4 Carrara cream-white marble top surface
    for y in range(5, 19):
        for x in range(1, 31):
            d = ((x - mcx) / mrx) ** 2 + ((y - mcy) / mry) ** 2
            if d <= 1.0:
                if d > 0.87:
                    # Crisp stone edge: dark stone at back/sides, bright chamfer along front-left
                    if y <= 11:
                        cv.px(x, y, sn[2] if x < 16 else sn[1])
                    else:
                        cv.px(x, y, wh[6] if x < 18 else sn[6])
                else:
                    light = (x - 4) * 0.5 + (y - 6) * 1.3
                    if light < 8:
                        cv.px(x, y, wh[6])
                    elif light < 16:
                        cv.px(x, y, cr[6])
                    elif light < 22:
                        cv.px(x, y, wh[5])
                    else:
                        cv.px(x, y, sn[6])

    # Delicate organic Carrara marble veins across tabletop
    veins = [
        (5, 10, wh[3]), (6, 10, sn[4]), (7, 11, sn[4]), (8, 11, wh[3]), (9, 12, wh[3]),
        (7, 12, wh[2]), (6, 13, wh[3]),
        (19, 8, wh[3]), (20, 8, sn[4]), (21, 9, sn[4]), (22, 9, wh[3]), (23, 10, sn[4]),
        (24, 11, wh[3]), (22, 10, wh[2]),
        (10, 14, wh[3]), (11, 14, sn[4]), (12, 15, wh[3]), (20, 14, wh[3]), (21, 13, sn[5]),
    ]
    for vx, vy, vc in veins:
        cv.px(vx, vy, vc)

    # Small elliptical brushed brass tray (x=11..20, y=9..13)
    cv.hline(12, 19, 13, sn[3])  # tray shadow
    cv.rect(12, 10, 19, 12, yl[3])
    cv.hline(12, 19, 9, yl[2])
    cv.hline(12, 19, 12, yl[4])
    cv.px(11, 10, yl[2])
    cv.px(11, 11, yl[4])
    cv.px(20, 10, yl[1])
    cv.px(20, 11, yl[2])

    # Scented cream pillar candle + warm glowing flame + tiny amber jar
    cv.rect(13, 6, 15, 11, cr[5])
    cv.vline(13, 6, 11, wh[6])
    cv.vline(15, 6, 11, cr[3])
    cv.px(14, 4, R["orange"][4])
    cv.px(14, 5, yl[5])
    # Tiny amber glass apothecary jar beside candle
    cv.rect(17, 9, 18, 11, R["orange"][3])
    cv.px(17, 9, st[4])
    cv.px(18, 9, yl[4])

    return cv


# ---------------------------------------------------------------------------
# 4. mo2k-c01-coffee-tbl-lift (2x2 = 32x32, Form-Class A)
# Modern white-and-oak coffee table with raised tray surface holding a laptop
# and snack bowl.
# ---------------------------------------------------------------------------
def gen_coffee_tbl_lift() -> Canvas:
    cv = Canvas(32, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]

    # Ground shadow
    cv.shadow_rect(4, 27, 30, 30, R["pavement"][0], kr[1])

    # Rear & front tapered oak legs
    for rx in (7, 23):
        cv.rect(rx, 25, rx + 1, 27, dw[2])
    for fx, is_l in [(4, True), (26, False)]:
        cv.vline(fx, 25, 29, dw[0] if is_l else cd[3])
        cv.vline(fx + 1, 25, 29, cd[4] if is_l else dw[0])
        cv.hline(fx, fx + 1, 29, dw[0])

    # Main lower matte-white & oak storage body (x=2..29, y=11..25)
    # Open dark storage compartment on left (x=3..19, y=12..17) under the lifted top
    cv.rect(3, 12, 19, 17, dw[1])
    cv.hline(3, 19, 12, dw[0])
    cv.rect(4, 14, 18, 17, kr[1])
    # Stored items peeking inside open compartment (magazine & controller)
    cv.hline(8, 13, 16, R["teal"][3])
    cv.hline(8, 12, 15, cw[4])
    # Black steel scissor-lift hinge arms rising from storage well to raised top
    for hx in (6, 16):
        cv.vline(hx, 12, 16, st[2])
        cv.px(hx + 1, 14, st[4])
        cv.px(hx, 13, st[5])

    # Stationary flush right oak tabletop section (x=20..29, y=11..17 — 7px deep!)
    cv.hline(20, 28, 11, dw[1])
    cv.vline(29, 12, 17, dw[0])
    cv.vline(20, 12, 17, dw[2])
    for y in range(12, 17):
        for x in range(21, 29):
            cv.px(x, y, cd[4] if (x + y) < 38 else cd[3])
    cv.hline(20, 28, 17, cd[5])

    # Front matte-white cabinet facade (x=2..29, y=18..25)
    cv.vline(2, 13, 25, st[1])
    cv.vline(29, 18, 25, st[1])
    for y in range(18, 25):
        for x in range(3, 29):
            if y <= 20:
                c = wh[6] if x < 20 else wh[5]
            elif y <= 22:
                c = wh[5] if x < 20 else cw[4]
            else:
                c = cw[4] if x < 20 else cw[3]
            cv.px(x, y, c)
    cv.vline(3, 19, 24, wh[6])
    cv.hline(3, 28, 18, wh[3])  # shadow crease under tabletop/lip
    cv.hline(21, 28, 18, cw[3])
    cv.vline(20, 18, 24, cw[2])  # vertical cabinet split seam
    # Right drawer recessed oak handle pull
    cv.hline(23, 26, 21, cd[4])
    cv.hline(23, 26, 22, dw[2])
    cv.hline(2, 29, 25, st[1])

    # Snack bowl on stationary right oak section (x=22..27, y=10..14)
    cv.hline(22, 27, 14, wd[2])
    cv.rect(22, 11, 27, 13, R["teal"][3])
    cv.hline(22, 27, 11, wh[6])
    cv.vline(22, 11, 13, R["teal"][5])
    # Golden crisps / tangerines inside bowl
    cv.px(23, 10, R["yellow"][4])
    cv.px(24, 10, R["orange"][4])
    cv.px(25, 10, R["yellow"][5])
    cv.px(26, 10, R["orange"][3])

    # Raised lift-up oak tray tabletop (x=2..20, y=5..12 — 7px deep + 1px front edge)
    cv.hline(3, 19, 5, dw[1])
    cv.vline(2, 6, 12, dw[0])
    cv.vline(20, 6, 12, dw[0])
    for y in range(6, 12):
        for x in range(3, 20):
            dist = (x - 3) * 0.5 + (y - 6) * 1.2
            cv.px(x, y, cd[5] if dist < 6 else (cd[4] if dist < 12 else wd[4]))
    cv.hline(5, 11, 8, cd[3])
    # Crisp 1px front bevel & underside eave shadow of raised tray
    cv.hline(3, 19, 12, cd[5])
    cv.hline(14, 19, 12, cd[3])
    cv.hline(3, 19, 13, dw[0])

    # Sleek open silver laptop on lifted tray (x=6..15, y=2..10, Class B 1px slim lid)
    cv.hline(6, 15, 10, wd[2])
    # Slim 1px-bezel screen lid (y=2..6)
    cv.box(6, 2, 14, 6, st[2], R["blue"][2])
    cv.hline(6, 14, 2, st[5])
    cv.vline(6, 2, 6, cw[4])
    # Crisp UI windows on laptop screen
    cv.rect(7, 3, 10, 5, cw[5])
    cv.hline(7, 10, 3, R["teal"][4])
    cv.rect(11, 3, 13, 5, R["blue"][4])
    # Aluminum keyboard deck (y=7..9)
    cv.rect(6, 7, 15, 9, st[5])
    cv.hline(7, 14, 7, kr[1])
    cv.hline(7, 14, 8, kr[2])
    cv.hline(6, 15, 9, cw[4])
    cv.hline(9, 11, 9, st[3])  # trackpad

    return cv


# ---------------------------------------------------------------------------
# 5. mo2k-c01-side-tbl-round (1x1 = 16x16, Form-Class A)
# Small round oak side table with raised lip, teacup, and tripod splayed legs.
# ---------------------------------------------------------------------------
def gen_side_tbl_round() -> Canvas:
    cv = Canvas(16, 16)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    wh = R["white"]

    # Ground shadow
    cv.shadow_ellipse(8.0, 13.8, 5.2, 1.5, R["pavement"][0], R["kuro"][1])

    # Tripod splayed oak legs (rear center leg + 2 front splayed legs)
    cv.vline(7, 9, 12, dw[1])
    cv.vline(8, 9, 12, dw[2])

    # Front-left splayed leg
    cv.px(4, 9, dw[0]); cv.px(5, 9, cd[3])
    cv.px(4, 10, cd[4]); cv.px(5, 10, wd[3])
    cv.px(3, 11, dw[0]); cv.px(4, 11, cd[4]); cv.px(5, 11, dw[1])
    cv.px(3, 12, cd[4]); cv.px(4, 12, wd[3])
    cv.px(2, 13, dw[0]); cv.px(3, 13, cd[3]); cv.px(4, 13, dw[0])
    cv.px(3, 14, dw[0])

    # Front-right splayed leg
    cv.px(10, 9, wd[3]); cv.px(11, 9, dw[0])
    cv.px(10, 10, cd[3]); cv.px(11, 10, dw[2])
    cv.px(10, 11, dw[1]); cv.px(11, 11, cd[3]); cv.px(12, 11, dw[0])
    cv.px(11, 12, cd[3]); cv.px(12, 12, dw[2])
    cv.px(11, 13, dw[0]); cv.px(12, 13, wd[3]); cv.px(13, 13, dw[0])
    cv.px(12, 14, dw[0])

    # Round tray front rim thickness (cx=7.5, cy=6.3, rx=5.8, ry=2.9)
    cx, cy, rx, ry = 7.5, 5.1, 5.8, 2.9
    for y in range(3, 11):
        for x in range(1, 15):
            dr = ((x - cx) / rx) ** 2 + ((y - (cy + 1.4)) / ry) ** 2
            if dr <= 1.0:
                if dr > 0.78 or y >= 9:
                    cv.px(x, y, dw[1])
                else:
                    cv.px(x, y, wd[3] if x < 8 else wd[2])

    # Elliptical 3/4 oak tray tabletop with raised lip (y=2..8)
    for y in range(2, 9):
        for x in range(1, 15):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                if d > 0.76:
                    if y <= 4:
                        cv.px(x, y, dw[1] if y == 2 else cd[5])
                    else:
                        cv.px(x, y, cd[6] if x < 9 else cd[4])
                else:
                    # Inner tray recessed oak surface with inner top rim shadow at y=3
                    if y == 3:
                        cv.px(x, y, wd[3])
                    else:
                        cv.px(x, y, cd[4] if x < 8 else cd[3])

    # Porcelain teacup & saucer on tray (x=6..10, y=3..6)
    cv.hline(6, 9, 6, wd[2])
    cv.hline(6, 9, 5, wh[5])
    cv.rect(7, 3, 9, 5, wh[6])
    cv.vline(9, 3, 5, R["coolwhite"][3])
    cv.px(8, 3, R["orange"][3])  # warm amber tea
    cv.px(10, 4, wh[4])  # tiny cup handle

    return cv


# ---------------------------------------------------------------------------
# 6. mo2k-c01-side-tbl-cshape (1x2 = 16x32, Form-Class C)
# Slim black-metal C-shaped slide-under side table with thin oak top holding
# smartphone and iced coffee.
# ---------------------------------------------------------------------------
def gen_side_tbl_cshape() -> Canvas:
    cv = Canvas(16, 32)
    kr = R["kuro"]
    st = R["steel"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]

    # Ground shadow under C-base
    cv.shadow_rect(3, 27, 14, 30, R["pavement"][0], kr[1])

    # Open U-shaped black steel slide-under floor base (x=2..13, y=24..28)
    # Rear bar (recessed & darker)
    cv.hline(4, 12, 24, kr[0])
    cv.hline(4, 12, 25, kr[2])
    # Right tip connector bar
    cv.rect(12, 25, 13, 28, kr[1])
    cv.vline(12, 25, 27, st[2])
    # Front base bar (lit top glint, dark bottom)
    cv.hline(2, 13, 27, st[3])
    cv.hline(2, 13, 28, kr[0])

    # C-shape cantilevered vertical steel columns (LEFT side only: open space on right!)
    # Rear-left column (x=4..5, y=13..24 — darkened for 3/4 depth)
    cv.vline(4, 13, 24, kr[1])
    cv.vline(5, 13, 24, kr[2])
    # Front-left column (x=2..3, y=12..28 — crisp metallic highlight)
    cv.vline(2, 12, 28, kr[0])
    cv.vline(3, 12, 27, st[3])

    # Slim rectangular 3/4 oak tabletop (x=2..14, y=6..12)
    cv.hline(3, 13, 6, dw[1])
    cv.vline(2, 7, 12, dw[0])
    cv.vline(14, 7, 12, dw[0])
    for y in range(7, 12):
        for x in range(3, 14):
            cv.px(x, y, cd[5] if (x + y) < 15 else (cd[4] if x < 10 else wd[4]))
    cv.hline(4, 9, 10, cd[3])
    # 1px crisp front oak lip (y=12)
    for x in range(3, 14):
        cv.px(x, 12, cd[5] if x < 10 else cd[3])
    cv.hline(3, 13, 13, kr[1])

    # Props on oak top:
    # 1) Clear iced coffee cup with dome lid & green straw (x=4..7, y=2..9)
    cv.px(6, 2, R["green"][4])
    cv.px(6, 3, R["green"][3])
    # Clear dome lid (y=4..5)
    cv.hline(5, 6, 4, R["coolwhite"][5])
    cv.hline(4, 7, 5, R["glass"][6])
    # Iced latte body (y=6..8) + soft wood contact shadow (y=9)
    cv.rect(4, 6, 7, 8, wd[3])
    cv.px(5, 6, R["cream"][5])  # ice cube
    cv.px(6, 7, R["cream"][4])  # milk swirl
    cv.vline(4, 6, 8, cd[6])    # left glass highlight
    cv.vline(7, 6, 8, dw[3])
    cv.hline(5, 7, 9, wd[2])

    # 2) Sleek smartphone (x=10..12, y=7..10)
    cv.rect(10, 7, 12, 10, kr[1])
    cv.px(11, 8, R["glass"][5])  # glowing screen widget
    cv.px(11, 9, kr[3])
    cv.vline(10, 7, 10, st[4])

    return cv


# ---------------------------------------------------------------------------
# 7. mo2k-c01-nesting-tables (2x1 = 32x16, Form-Class A)
# Two overlapping round Scandinavian wood-and-white nesting tables at
# staggered heights.
# ---------------------------------------------------------------------------
def gen_nesting_tables() -> Canvas:
    cv = Canvas(32, 16)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    wh = R["white"]
    cw = R["coolwhite"]
    sn = R["stone"]

    # Unified floor shadow
    cv.shadow_ellipse(11.0, 13.8, 7.5, 1.5, R["pavement"][0], R["kuro"][1])
    cv.shadow_ellipse(22.0, 13.8, 6.8, 1.5, R["pavement"][0], R["kuro"][1])

    # --- LOWER RIGHT TABLE (Matte White top, tucked partially under oak table) ---
    # Rear leg
    cv.rect(21, 10, 22, 13, dw[1])
    # Front tapered oak legs
    cv.vline(17, 10, 14, dw[0]); cv.vline(18, 10, 14, cd[3]); cv.px(18, 14, dw[0])
    cv.vline(26, 10, 14, cd[3]); cv.vline(27, 10, 14, dw[0]); cv.px(26, 14, dw[0])

    # White tabletop 1px front slab rim (cy=7.8) + elliptical surface (cx=21.5, cy=6.7, rx=7.4, ry=2.9)
    rcx, rcy, rrx, rry = 21.5, 6.7, 7.4, 2.9
    for y in range(4, 12):
        for x in range(13, 30):
            dr = ((x - rcx) / rrx) ** 2 + ((y - (rcy + 1.2)) / rry) ** 2
            if dr <= 1.0:
                cv.px(x, y, sn[2] if (dr > 0.80 or y >= 10) else cw[2])

    for y in range(3, 11):
        for x in range(13, 30):
            d = ((x - rcx) / rrx) ** 2 + ((y - rcy) / rry) ** 2
            if d <= 1.0:
                if x <= 18:
                    # Crescent cast shadow from overhanging taller oak table!
                    cv.px(x, y, cw[1] if d > 0.80 else cw[2])
                elif d > 0.80:
                    cv.px(x, y, sn[3] if y <= 6 else wh[6])
                else:
                    cv.px(x, y, wh[6] if x < 24 else cw[4])

    # Small terracotta cup on lower white table (x=22..24, y=5..7)
    cv.rect(22, 5, 24, 7, R["aka"][4])
    cv.px(22, 5, wh[6])
    cv.px(23, 5, R["aka"][6])
    cv.hline(22, 24, 8, cw[2])

    # --- TALLER LEFT TABLE (Warm Scandinavian Oak top, overhanging right table) ---
    # Rear leg
    cv.rect(9, 8, 10, 12, dw[1])
    # Front tapered oak legs (note right leg x=14..15 stands cleanly in front!)
    cv.vline(4, 8, 14, dw[0]); cv.vline(5, 8, 14, cd[4]); cv.px(5, 14, dw[0])
    cv.vline(14, 8, 14, cd[4]); cv.vline(15, 8, 14, dw[0]); cv.px(14, 14, dw[0])

    # Oak front slab rim (cy=5.8) + elliptical surface (cx=10.0, cy=4.5, rx=8.0, ry=3.1)
    lcx, lcy, lrx, lry = 10.0, 4.5, 8.0, 3.1
    for y in range(2, 10):
        for x in range(1, 19):
            dr = ((x - lcx) / lrx) ** 2 + ((y - (lcy + 1.3)) / lry) ** 2
            if dr <= 1.0:
                cv.px(x, y, dw[1] if (dr > 0.82 or y >= 8) else wd[2])

    for y in range(1, 9):
        for x in range(1, 19):
            d = ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2
            if d <= 1.0:
                if d > 0.82:
                    cv.px(x, y, dw[2] if y <= 4 else cd[6])
                else:
                    cv.px(x, y, cd[5] if (x + y) < 14 else (cd[4] if x < 13 else wd[4]))

    cv.hline(5, 9, 4, cd[3])
    # Tiny sage ceramic bud vase on taller oak table (x=8..10, y=1..5)
    cv.hline(8, 10, 5, wd[3])
    cv.rect(8, 2, 10, 4, R["midori"][4])
    cv.vline(8, 2, 4, R["midori"][6])
    cv.px(9, 1, R["cream"][6])

    return cv


# ---------------------------------------------------------------------------
# 8. mo2k-c01-entry-console (3x2 = 48x32, Form-Class A)
# Slim hallway console table with white marble top, black steel frame,
# ceramic vase, key tray, and woven basket below.
# ---------------------------------------------------------------------------
def gen_entry_console() -> Canvas:
    cv = Canvas(48, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    sn = R["stone"]
    kr = R["kuro"]
    st = R["steel"]
    sw = R["straw"]
    cd = R["cedar"]
    dw = R["darkwood"]
    yl = R["yellow"]

    # Ground cast shadow
    cv.shadow_rect(4, 27, 45, 30, R["pavement"][0], kr[1])

    # Rear black steel legs (x=6..7, x=24..25, x=40..41, y=15..26)
    for rx in (6, 24, 40):
        cv.vline(rx, 15, 26, kr[1])
        cv.vline(rx + 1, 15, 26, kr[2])

    # Lower black steel shelf (x=4..43, y=23..26)
    cv.hline(4, 43, 23, kr[1])
    for y in (24, 25):
        for x in range(4, 44):
            cv.px(x, y, kr[2] if (x + y) % 2 == 0 else st[1])
    cv.hline(4, 43, 26, kr[0])

    # Woven seagrass/rattan storage baskets on lower shelf!
    # Basket 1 (left bay: x=8..20, y=17..25) with folded cream throw peeking out
    cv.box(8, 18, 20, 25, dw[1], sw[3])
    for y in range(19, 25):
        for x in range(9, 20):
            weave = sw[4] if (x + y) % 2 == 0 else (cd[3] if y % 2 == 0 else sw[2])
            if x >= 17:
                weave = sw[2] if (x + y) % 2 == 0 else sw[1]
            cv.px(x, y, weave)
    cv.hline(8, 20, 18, sw[5])
    cv.hline(13, 15, 20, dw[0])  # cut-out basket handle slot
    # Soft cream folded blanket peeking out of left basket
    cv.rect(9, 17, 14, 18, R["cream"][5])
    cv.hline(10, 13, 17, wh[6])

    # Basket 2 (right bay: x=27..39, y=18..25) — lidded rattan storage box
    cv.box(27, 19, 39, 25, dw[1], sw[2])
    for y in range(20, 25):
        for x in range(28, 39):
            weave = sw[3] if (x + y) % 2 == 0 else cd[2]
            if x >= 36:
                weave = sw[1]
            cv.px(x, y, weave)
    # Walnut lid + brass knob on Basket 2
    cv.hline(27, 39, 18, cd[4])
    cv.hline(27, 39, 19, dw[2])
    cv.px(33, 17, yl[4])

    # Front architectural matte-black steel frame (legs at x=3..4, center x=23..24, right x=43..44)
    for lx, hi_col in [(3, 4), (23, 24), (43, 43)]:
        cv.vline(lx, 15, 29 if lx != 23 else 27, kr[0])
        cv.vline(lx + 1, 15, 29 if lx != 23 else 27, kr[0])
        cv.vline(hi_col, 15, 28 if lx != 23 else 26, st[2])
        if lx != 23:
            cv.hline(lx, lx + 1, 29, kr[0])
    # Front top steel rail under marble slab (y=15)
    cv.hline(3, 44, 15, st[2])
    cv.hline(3, 44, 16, kr[0])

    # White Carrara Marble Console Tabletop (x=2..45, y=7..14 — 6px top + 1px front slab)
    cv.hline(3, 44, 7, sn[2])
    cv.vline(2, 8, 14, sn[1])
    cv.vline(45, 8, 14, sn[1])
    for y in range(8, 14):
        for x in range(3, 45):
            if x + y * 2 < 34:
                c = wh[6]
            elif x + y * 2 < 52:
                c = wh[5]
            else:
                c = cw[4]
            cv.px(x, y, c)

    # Subtle diagonal marble veins
    for vx, vy in [
        (6, 9), (7, 9), (8, 10), (9, 10), (10, 11),
        (17, 8), (18, 9), (19, 9), (20, 10),
        (29, 10), (30, 11), (31, 11), (32, 12),
        (39, 8), (40, 9), (41, 10),
    ]:
        cv.px(vx, vy, sn[4] if (vx + vy) % 2 == 0 else wh[3])

    # Crisp 1px marble front slab thickness (y=14)
    for x in range(3, 45):
        cv.px(x, 14, wh[6] if x < 24 else sn[5])

    # Tabletop Props:
    # 1) Left (x=6..14, y=1..11): Sculpted kinari ceramic vase + arching eucalyptus foliage
    cv.hline(8, 12, 11, sn[3])
    cv.rect(8, 7, 12, 10, R["kinari"][4])
    cv.vline(8, 7, 10, R["kinari"][5])
    cv.vline(12, 7, 10, R["kinari"][2])
    cv.hline(9, 11, 6, R["kinari"][3])
    # Eucalyptus stems & leaf clusters arching left & right
    md = R["midori"]
    leaves = [
        (9, 5, md[2]), (10, 5, md[2]),
        (8, 4, md[3]), (7, 4, md[5]), (6, 3, md[6]), (7, 3, md[4]),
        (9, 4, md[3]), (9, 3, md[4]), (8, 2, md[5]), (9, 2, md[6]), (8, 1, md[6]),
        (11, 4, md[3]), (12, 3, md[5]), (13, 3, md[4]), (12, 2, md[6]), (11, 2, md[4]),
    ]
    for lx, ly, lc in leaves:
        cv.px(lx, ly, lc)

    # 2) Center (x=19..27, y=9..12): Brass & dark-leather valet key tray with keys
    cv.hline(19, 27, 12, sn[3])
    cv.box(19, 9, 27, 11, yl[3], dw[2])
    cv.hline(19, 27, 11, yl[4])
    cv.px(21, 10, yl[5])  # brass house key
    cv.px(22, 10, yl[4])
    cv.px(24, 10, kr[1])  # car keyfob
    cv.px(25, 10, st[5])

    # 3) Right (x=32..41, y=5..12): Stacked art books + amber glass reed diffuser
    cv.hline(32, 41, 12, sn[3])
    cv.rect(32, 10, 40, 11, R["navy"][2])
    cv.hline(32, 39, 10, R["navy"][4])
    cv.px(40, 11, wh[5])
    cv.rect(33, 8, 39, 9, R["aka"][4])
    cv.hline(33, 38, 8, R["aka"][6])
    # Reed diffuser atop books
    cv.px(35, 5, sw[4]); cv.px(37, 5, sw[5])
    cv.px(36, 6, yl[4])
    cv.rect(35, 7, 37, 8, R["orange"][4])
    cv.px(35, 7, R["orange"][5])

    return cv


# ---------------------------------------------------------------------------
# 9. mo2k-c01-bar-cart-gold (2x2 = 32x32, Form-Class C)
# 2-tier brass rolling bar cart with crystal whiskey decanter, wine glasses,
# cocktail shaker, and caster wheels.
# ---------------------------------------------------------------------------
def gen_bar_cart_gold() -> Canvas:
    cv = Canvas(32, 32)
    yl = R["yellow"]
    st = R["steel"]
    gl = R["glass"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    dw = R["darkwood"]

    # Ground shadow
    cv.shadow_rect(4, 28, 29, 30, R["pavement"][0], kr[1])

    # 4 Caster wheels (2 rear staggered higher, 2 front lower)
    for rx in (7, 23):
        cv.px(rx, 25, yl[1])
        cv.rect(rx, 26, rx + 1, 27, kr[1])
    for fx in (4, 25):
        cv.hline(fx, fx + 1, 27, yl[3])
        cv.rect(fx, 28, fx + 1, 30, kr[1])
        cv.px(fx, 29, st[3])  # wheel hub highlight

    # Rear brass vertical posts (x=7..8, x=23..24, y=7..25)
    for rx in (7, 23):
        cv.vline(rx, 7, 25, yl[0])
        cv.vline(rx + 1, 7, 25, yl[2])

    # --- LOWER TIER (x=5..26, y=19..25) ---
    cv.hline(6, 25, 19, yl[1])  # rear gallery bar
    # Dark walnut / smoked glass lower tray (y=21..24)
    for y in range(21, 25):
        for x in range(6, 26):
            cv.px(x, y, dw[3] if (x + y) < 38 else dw[2])
    cv.hline(5, 26, 25, yl[4])
    cv.hline(5, 26, 26, yl[0])

    # Lower tier bottles & ice bucket (y=15..24)
    # 1) Emerald green champagne/gin bottle (x=8..10, y=15..23)
    cv.rect(8, 18, 10, 23, R["green"][2])
    cv.vline(8, 18, 23, R["green"][4])
    cv.px(9, 17, R["green"][3])
    cv.vline(9, 15, 16, yl[4])  # gold foil neck
    cv.rect(9, 20, 10, 21, R["cream"][5])  # label

    # 2) Ruby liqueur bottle (x=12..14, y=17..23)
    cv.rect(12, 19, 14, 23, R["maple"][2])
    cv.vline(12, 19, 23, R["maple"][5])
    cv.px(13, 17, yl[3])
    cv.px(13, 18, R["maple"][4])
    cv.px(13, 21, R["cream"][5])

    # 3) Brushed silver ice bucket (x=18..23, y=18..23)
    cv.hline(19, 22, 18, cw[5])  # ice cubes sparkling on top
    cv.px(20, 18, gl[5])
    cv.rect(18, 19, 23, 23, st[4])
    cv.vline(18, 19, 23, cw[4])
    cv.vline(23, 19, 23, st[2])
    cv.px(17, 20, yl[4])  # brass ring handle
    cv.px(24, 20, yl[3])

    # Front lower brass gallery retaining wire (y=22)
    for x in range(6, 26):
        cv.px(x, 22, yl[4] if x < 17 else yl[3])

    # --- UPPER TIER (x=5..26, y=7..14) ---
    cv.hline(6, 25, 7, yl[2])  # rear gallery rail
    # Mirrored smoked-sky glass shelf (y=9..13)
    tl = R["tile"]
    for y in range(9, 14):
        for x in range(6, 26):
            cv.px(x, y, tl[4] if (x + y) < 28 else tl[3])
    # Diagonal mirror reflection
    for k in range(5):
        cv.px(12 + k, 9 + k, gl[6])
    cv.hline(5, 26, 14, yl[4])
    cv.hline(18, 26, 14, yl[3])
    cv.hline(5, 26, 15, yl[0])

    # Upper tier barware (y=3..12):
    # 1) Faceted crystal whiskey decanter (x=7..12, y=3..12)
    cv.rect(9, 3, 10, 4, cw[5])   # crystal diamond stopper
    cv.px(10, 4, gl[5])
    cv.rect(9, 5, 10, 5, gl[6])   # neck
    cv.rect(7, 6, 12, 12, gl[5])  # crystal shoulders
    cv.vline(7, 6, 12, cw[5])
    cv.vline(12, 6, 12, gl[3])
    # Rich amber bourbon filling lower body (y=8..11)
    cv.rect(8, 8, 11, 11, R["orange"][3])
    cv.hline(8, 11, 8, R["orange"][5])
    cv.vline(8, 8, 11, R["orange"][4])
    cv.hline(7, 12, 12, cw[5])

    # 2) Brushed silver cocktail shaker (x=14..17, y=5..12)
    cv.hline(15, 16, 5, cw[5])
    cv.hline(14, 17, 6, st[5])
    cv.rect(14, 7, 17, 12, st[4])
    cv.vline(15, 6, 12, cw[5])
    cv.vline(17, 7, 12, st[2])

    # 3) Two stemmed crystal wine glasses (x=19..21 and x=22..24, y=6..12)
    for gx, wine_c in [(19, R["red"][3]), (22, yl[4])]:
        cv.rect(gx, 6, gx + 2, 8, gl[6])
        cv.px(gx, 6, cw[5])
        cv.hline(gx, gx + 2, 8, wine_c)
        cv.px(gx + 1, 7, wine_c)
        cv.vline(gx + 1, 9, 11, gl[5])
        cv.hline(gx, gx + 2, 12, cw[4])

    # Slim front upper brass gallery rail (y=11)
    for x in range(6, 26):
        if x not in (15, 20, 23):  # subtle gleam continuity
            cv.px(x, 11, yl[4])
        else:
            cv.px(x, 11, yl[5])

    # Curved brass push-handle on left (x=2..4, y=6..10) + front brass posts
    cv.hline(3, 4, 6, yl[5])
    cv.vline(2, 7, 9, yl[4])
    cv.px(2, 10, yl[0])
    cv.px(3, 10, yl[3])

    # Front vertical brass posts (x=4..5 and x=25..26, y=7..27)
    cv.vline(4, 6, 27, yl[0])
    cv.vline(5, 6, 27, yl[5])
    cv.vline(25, 8, 27, yl[4])
    cv.vline(26, 8, 27, yl[0])

    return cv


# ---------------------------------------------------------------------------
# 10. mo2k-c01-magazine-rack (1x1 = 16x16, Form-Class C)
# A-frame walnut and canvas sling magazine holder filled with colorful
# design magazines.
# ---------------------------------------------------------------------------
def gen_magazine_rack() -> Canvas:
    cv = Canvas(16, 16)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    kn = R["kinari"]

    # Ground shadow
    cv.shadow_rect(3, 13, 14, 15, R["pavement"][0], R["kuro"][1])

    # Rear walnut splayed feet & rear top dowel (3/4 depth!)
    cv.rect(4, 11, 4, 13, dw[1])
    cv.rect(12, 11, 12, 13, dw[1])
    cv.hline(3, 13, 3, dw[2])

    # Colorful design magazines tucked inside the sling (y=1..7)
    # 1) Left coral/terracotta magazine (x=4..7, y=1..6)
    cv.rect(4, 1, 7, 6, R["aka"][4])
    cv.hline(4, 6, 1, R["aka"][6])
    cv.hline(4, 6, 2, R["white"][6])  # crisp white masthead

    # 2) Middle teal architecture magazine (x=7..10, y=2..6)
    cv.rect(7, 2, 10, 6, R["teal"][3])
    cv.hline(7, 9, 2, R["teal"][5])
    cv.px(8, 4, R["yellow"][4])
    cv.px(9, 4, R["yellow"][5])

    # 3) Right indigo issue (x=10..12, y=2..6)
    cv.rect(10, 2, 11, 6, R["navy"][3])
    cv.px(10, 2, cr[5])

    # Side inner canvas fold showing 3/4 sling depth on right (x=11..12, y=4..10)
    cv.vline(12, 4, 10, kn[1])
    cv.vline(11, 4, 6, kn[2])

    # Heavy oatmeal canvas sling hanging from front dowel (x=3..11, y=6..12)
    for y in range(7, 12):
        for x in range(4, 12):
            if y == 7:
                c = cr[3]
            elif y <= 9:
                c = cr[5] if x < 9 else cr[4]
            elif y == 10:
                c = cr[4] if x < 8 else kn[2]
            else:
                c = kn[2] if x < 8 else kn[1]
            cv.px(x, y, c)
    # Soft U-bottom curve of canvas sling at y=12
    cv.hline(5, 10, 12, kn[1])
    cv.hline(5, 8, 11, cr[4])

    # Front walnut top horizontal dowel (y=6)
    cv.hline(3, 12, 6, cd[4])
    cv.hline(9, 12, 6, wd[4])

    # Front walnut A-frame splayed side posts (left x=2..3, right x=12..13, y=4..14)
    # Left A-frame leg
    cv.px(3, 4, dw[0]); cv.px(4, 4, wd[3])
    cv.px(2, 5, dw[0]); cv.px(3, 5, cd[4])
    for y in range(6, 12):
        cv.px(2, y, dw[0])
        cv.px(3, y, cd[4] if y < 10 else wd[4])
    for y in range(12, 15):
        cv.px(1 if y == 14 else 2, y, dw[0])
        cv.px(2 if y == 14 else 3, y, wd[3] if y < 14 else dw[0])
    cv.px(3, 13, dw[1])

    # Right A-frame leg
    cv.px(12, 4, wd[3]); cv.px(13, 4, dw[0])
    cv.px(12, 5, cd[3]); cv.px(13, 5, dw[0])
    for y in range(6, 12):
        cv.px(12, y, wd[4] if y < 10 else wd[3])
        cv.px(13, y, dw[0])
    cv.px(12, 12, wd[3]); cv.px(13, 12, dw[0])
    cv.px(13, 13, wd[2]); cv.px(14, 13, dw[0])
    cv.px(13, 14, dw[0]); cv.px(14, 14, dw[0])

    # Horizontal walnut crossbar stretcher & brass dowel end-pins
    cv.px(3, 6, cd[6])
    cv.px(12, 6, cd[5])
    cv.px(3, 10, cd[3])
    cv.px(12, 10, wd[2])

    return cv


BUILDERS = [
    ("mo2k-c01-coffee-tbl-wood", gen_coffee_tbl_wood),
    ("mo2k-c01-coffee-tbl-glass", gen_coffee_tbl_glass),
    ("mo2k-c01-coffee-tbl-marble", gen_coffee_tbl_marble),
    ("mo2k-c01-coffee-tbl-lift", gen_coffee_tbl_lift),
    ("mo2k-c01-side-tbl-round", gen_side_tbl_round),
    ("mo2k-c01-side-tbl-cshape", gen_side_tbl_cshape),
    ("mo2k-c01-nesting-tables", gen_nesting_tables),
    ("mo2k-c01-entry-console", gen_entry_console),
    ("mo2k-c01-bar-cart-gold", gen_bar_cart_gold),
    ("mo2k-c01-magazine-rack", gen_magazine_rack),
]


def render_preview_4x(written: list[tuple[str, Path]]) -> None:
    """Render a clean 5x2 4x nearest-neighbor preview sheet on mid-tone checker."""
    from PIL import ImageDraw

    cols, rows = 5, 2
    cell_w, cell_h = 224, 184
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (30, 33, 44, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, path) in enumerate(written):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Checkerboard stage so transparent silhouettes & binary alpha edges pop
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 24, x0 + cell_w - 8, y0 + cell_h - 8
        for cy in range(sy0, sy1, 8):
            for cx in range(sx0, sx1, 8):
                bg = (48, 53, 68, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (42, 46, 60, 255)
                draw.rectangle([cx, cy, min(cx + 7, sx1), min(cy + 7, sy1)], fill=bg)
        draw.rectangle([sx0, sy0, sx1, sy1], outline=(76, 84, 104, 255))

        im = Image.open(path).convert("RGBA")
        short = item_id.replace("mo2k-c01-", "")
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {short} ({im.width}x{im.height})", fill=(232, 236, 245, 255))
        up = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - up.width) // 2
        py = sy0 + ((sy1 - sy0) - up.height) // 2
        sheet.alpha_composite(up, (px, py))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, Path]] = []
    for item_id, fn in BUILDERS:
        cv = fn()
        out_path = OUT_DIR / f"{item_id}.png"
        cv.save(out_path)
        written.append((item_id, out_path))
        print(f"Wrote {out_path.name} ({cv.w}x{cv.h})")
    render_preview_4x(written)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
