#!/usr/bin/env python3
"""Blank-slate 1-Pass pixel-art generator for Modern Objects 2000 — Batch c16_b03.

10 luxury 5-star hotel breakfast buffet & executive lounge sprites locked 100%
to fable-city.json (pv=0, av=0, pure_black=0) with Form-Class A/C 3/4 depth.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def _hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    s = hx.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [_hex_to_rgba(c) for c in v] for k, v in data["ramps"].items()}


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Exact-pixel helper locked strictly to RGBA palette tuples."""

    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        fill: tuple[int, int, int, int],
        edge: tuple[int, int, int, int],
    ) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy - ry + 1)
        irx = max(0.5, rx - 1.0)
        iry = max(0.5, ry - 1.0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    idx = (x - cx) / irx
                    idy = (y - cy) / iry
                    self.set(x, y, fill if (idx * idx + idy * idy <= 1.0) else edge)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


# ---------------------------------------------------------------------------
# 1. mo2k-c16-buffet-chafing (4x2 = 64x32, Form-Class A)
# Long granite-topped hotel breakfast buffet island with 3 stainless roll-top chafers
# ---------------------------------------------------------------------------
def gen_buffet_chafing() -> Image.Image:
    cv = Canvas(4, 2)
    kuro, steel, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    dw, wd, yel, org, brk = R["darkwood"], R["wood"], R["yellow"], R["orange"], R["brick"]
    ibu, stn = R["ibushi"], R["stone"]

    # Grounding shadow (bottom-right)
    cv.rect(4, 30, 61, 30, kuro[0])
    cv.rect(61, 10, 61, 29, kuro[0])

    # Parallel rectangular Class A island body (x=2..60)
    # Polished speckled charcoal-granite countertop: y=6..15 (10px deep horizontal plane!)
    cv.box(2, 6, 60, 15, ibu[3], kuro[1])
    cv.hline(3, 59, 7, ibu[4])
    cv.rect(3, 8, 59, 14, kuro[3])
    # Subtle speckled granite mineral crystals so top plane reads clearly on any floor
    for y in range(8, 15):
        for x in range(3, 60):
            if (x * 5 + y * 9) % 11 == 0:
                cv.set(x, y, ibu[4])
            elif (x * 7 + y * 3) % 17 == 0:
                cv.set(x, y, kuro[2])
            elif (x * 11 + y * 5) % 23 == 0:
                cv.set(x, y, stn[4])

    # 1px crisp front granite bullnose highlight + 1px brass trim + 1px deep eave shadow
    cv.hline(3, 59, 15, ibu[6])
    cv.hline(2, 60, 16, yel[2])
    cv.hline(4, 58, 16, yel[3])
    cv.hline(2, 60, 17, dw[0])

    # Front walnut fluted cabinet face (y=18..29)
    cv.box(2, 18, 60, 29, dw[2], dw[0])
    # Three architectural fluted walnut bays framed in brushed brass
    for bx0, bx1 in [(5, 20), (23, 39), (42, 57)]:
        cv.box(bx0, 19, bx1, 26, wd[2], yel[2])
        cv.hline(bx0 + 1, bx1 - 1, 19, yel[3])
        for fx in range(bx0 + 1, bx1):
            tone = wd[3] if (fx - bx0) % 2 == 1 else dw[2]
            cv.vline(fx, 20, 25, tone)
        mx = (bx0 + bx1) // 2
        cv.hline(mx - 1, mx + 1, 21, yel[4])
    cv.hline(3, 59, 27, yel[1])
    cv.rect(3, 28, 59, 29, kuro[1])

    # Helper for closed gleaming roll-top stainless chafing dish (14px wide)
    def draw_closed_chafer(x0: int) -> None:
        x1 = x0 + 13
        cv.rect(x0 + 1, 11, x1 - 1, 13, steel[1])
        cv.vline(x0 + 1, 11, 13, yel[2])
        cv.vline(x1 - 1, 11, 13, yel[2])
        cv.set(x0 + 6, 13, org[4])
        cv.set(x0 + 7, 13, yel[5])
        cv.hline(x0, x1, 11, steel[5])
        cv.hline(x0, x1, 12, steel[3])
        # Roll-top cylindrical dome (y=2..10)
        for dy, inset in [(2, 3), (3, 2), (4, 1), (5, 1), (6, 0), (7, 0), (8, 0), (9, 0), (10, 0)]:
            lx, rx = x0 + inset, x1 - inset
            for x in range(lx, rx + 1):
                rel = (x - lx) / max(1, (rx - lx))
                if x == lx or x == rx or dy == 2:
                    c = steel[1]
                elif rel < 0.22:
                    c = steel[5]
                elif rel < 0.45:
                    c = cw[5] if dy in (4, 5, 6) else steel[6]
                elif rel < 0.72:
                    c = steel[4]
                else:
                    c = steel[2]
                cv.set(x, dy, c)
        cv.hline(x0 + 3, x0 + 6, 3, wh[6])
        cv.hline(x0 + 2, x0 + 5, 4, wh[6])
        cv.vline(x0 - 1, 7, 9, yel[3])
        cv.vline(x1 + 1, 7, 9, yel[2])
        cv.hline(x0 + 3, x1 - 3, 9, yel[4])
        cv.set(x0 + 3, 8, yel[3])
        cv.set(x1 - 3, 8, yel[3])
        cv.set(x0 + 6, 9, yel[5])

    draw_closed_chafer(5)
    draw_closed_chafer(24)

    # Third chafer (x=43..56): Half-open roll-top revealing hot breakfast entrees!
    x0, x1 = 43, 56
    cv.rect(x0 + 1, 12, x1 - 1, 13, steel[1])
    cv.set(x0 + 6, 13, org[4])
    cv.set(x0 + 7, 13, yel[5])
    for dy, inset in [(2, 3), (3, 2), (4, 1), (5, 0), (6, 0)]:
        lx, rx = x0 + inset, x1 - inset
        for x in range(lx, rx + 1):
            c = steel[1] if (x in (lx, rx) or dy == 2) else (cw[5] if x < lx + 5 else steel[4])
            cv.set(x, dy, c)
    cv.hline(x0 + 3, x1 - 3, 5, yel[4])
    cv.vline(x0 - 1, 7, 9, yel[3])
    cv.vline(x1 + 1, 7, 9, yel[2])
    cv.box(x0, 7, x1, 12, steel[2], steel[5])
    cv.rect(x0 + 1, 8, x0 + 6, 11, yel[4])
    cv.set(x0 + 2, 8, yel[5])
    cv.set(x0 + 4, 9, wh[6])
    cv.set(x0 + 5, 10, org[4])
    cv.vline(x0 + 6, 8, 11, steel[4])
    cv.rect(x0 + 7, 8, x1 - 1, 11, brk[3])
    cv.hline(x0 + 8, x1 - 2, 9, brk[5])
    cv.hline(x0 + 8, x1 - 2, 10, R["red"][3])

    # Porcelain spoon rests & silver serving tongs on the front granite lip
    for tx in [15, 34, 53]:
        cv.rect(tx, 13, tx + 2, 14, wh[5])
        cv.set(tx + 1, 13, steel[5])
        cv.set(tx + 2, 12, cw[5])

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c16-salad-ice-bar (4x2 = 64x32, Form-Class A)
# Chilled recessed-ice hotel buffet counter with greens, salmon, fruit & sneeze guard
# ---------------------------------------------------------------------------
def gen_salad_ice_bar() -> Image.Image:
    cv = Canvas(4, 2)
    kuro, wh, cw, gl = R["kuro"], R["white"], R["coolwhite"], R["glass"]
    stn, crm, yel, fol, grn = R["stone"], R["cream"], R["yellow"], R["foliage"], R["green"]
    org, red, pnk, steel = R["orange"], R["red"], R["pink"], R["steel"]

    cv.rect(4, 30, 61, 30, kuro[0])
    cv.rect(61, 10, 61, 29, kuro[0])

    # Parallel rectangular Class A Carrara marble counter top (x=2..60, y=6..16, 11px deep!)
    cv.box(2, 6, 60, 16, wh[4], stn[1])
    cv.hline(3, 59, 7, wh[5])
    for vx, vy in [(3, 9), (4, 12), (59, 10), (58, 14), (18, 15), (41, 15)]:
        cv.set(vx, vy, stn[4])

    # Recessed stainless & crushed-ice cold well (x=5..57, y=8..14)
    cv.box(5, 8, 57, 14, gl[5], steel[3])
    for y in range(9, 14):
        for x in range(6, 57):
            h = (x * 7 + y * 13) % 5
            cv.set(x, y, wh[6] if h == 0 else (cw[5] if h in (1, 2) else gl[6]))

    # Bowl 1: Crisp garden greens & cherry tomatoes
    cv.ellipse_ring(12, 10.8, 5.2, 2.8, fol[3], wh[5])
    for gx, gy, gc in [
        (9, 10, fol[5]), (10, 9, grn[4]), (12, 10, fol[6]), (14, 11, fol[5]),
        (11, 12, fol[4]), (15, 10, grn[3]), (10, 11, red[4]), (13, 9, red[3]),
        (14, 12, org[4]),
    ]:
        cv.set(gx, gy, gc)

    # Platter 2: Smoked Norwegian salmon fillets & lemon
    cv.box(20, 9, 31, 13, steel[5], steel[2])
    for sx in range(21, 29):
        c = org[4] if sx % 2 == 0 else pnk[4]
        cv.vline(sx, 10, 12, c)
    cv.set(22, 10, org[5])
    cv.set(25, 10, wh[6])
    cv.rect(29, 10, 30, 11, yel[5])
    cv.set(29, 12, fol[4])

    # Platter 3: Chilled jumbo prawn cocktail ring
    cv.ellipse_ring(39, 10.8, 5.0, 2.6, cw[5], steel[4])
    for px, py in [(36, 10), (37, 9), (41, 9), (42, 10), (36, 12), (41, 12)]:
        cv.set(px, py, org[4])
    cv.set(37, 10, red[4])
    cv.set(41, 10, red[4])
    cv.rect(38, 10, 40, 11, red[2])
    cv.set(39, 10, red[3])

    # Bowl 4: Fresh tropical cut-fruit medley
    cv.ellipse_ring(50.5, 10.8, 4.5, 2.6, yel[4], wh[5])
    for fx, fy, fc in [
        (48, 10, yel[5]), (50, 9, red[4]), (52, 10, grn[4]),
        (49, 11, org[4]), (51, 11, pnk[4]), (53, 11, yel[5]),
    ]:
        cv.set(fx, fy, fc)

    cv.hline(3, 59, 16, wh[6])
    cv.hline(2, 60, 17, stn[0])

    # Front ivory-stone & champagne-brass hotel buffet cabinet (y=18..29)
    cv.box(2, 18, 60, 29, crm[4], stn[1])
    for bx0, bx1 in [(5, 20), (23, 39), (42, 57)]:
        cv.box(bx0, 19, bx1, 26, crm[5], yel[2])
        for fx in range(bx0 + 2, bx1 - 1, 2):
            cv.vline(fx, 20, 25, crm[3])
        cv.hline(bx0 + 1, bx1 - 1, 20, wh[6])
    cv.hline(3, 59, 27, yel[2])
    cv.rect(3, 28, 59, 29, stn[1])

    # Delicate 3/4 Glass Sneeze-Guard Canopy on slender brass posts (y=1..7)
    for post_x in [5, 32, 57]:
        cv.vline(post_x, 2, 7, yel[3])
        cv.set(post_x, 7, yel[1])
    cv.hline(4, 58, 1, yel[2])
    cv.hline(5, 57, 2, yel[4])
    cv.hline(5, 57, 5, gl[5])
    cv.hline(6, 56, 3, gl[4])
    cv.vline(5, 2, 5, gl[4])
    cv.vline(57, 2, 5, gl[4])
    for gx in [11, 12, 24, 38, 39, 50]:
        cv.set(gx, 3, wh[6])
        cv.set(gx - 1, 4, cw[5])

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c16-omelet-station (3x2 = 48x32, Form-Class A)
# Open chef's live cooking counter with twin induction skillets, eggs, toppings & brass heat lamp
# ---------------------------------------------------------------------------
def gen_omelet_station() -> Image.Image:
    cv = Canvas(3, 2)
    kuro, steel, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    dw, wd, ced, yel, org = R["darkwood"], R["wood"], R["cedar"], R["yellow"], R["orange"]
    red, fol, pnk, crm, teal = R["red"], R["foliage"], R["pink"], R["cream"], R["teal"]

    cv.rect(4, 30, 45, 30, kuro[0])
    cv.rect(45, 11, 45, 29, kuro[0])

    # Class A brushed-stainless live cooking deck (x=2..44, y=7..16, 10px deep!)
    cv.box(2, 7, 44, 16, steel[5], steel[1])
    cv.hline(3, 43, 8, cw[4])
    cv.rect(3, 9, 43, 15, steel[4])

    cv.hline(3, 43, 16, cw[5])
    cv.hline(2, 44, 17, kuro[0])

    # Front walnut & stainless control cabinet (y=18..29)
    cv.box(2, 18, 44, 29, dw[2], dw[0])
    cv.rect(3, 18, 43, 20, steel[2])
    cv.hline(3, 43, 20, steel[1])
    for dial_x in [8, 12, 19, 23]:
        cv.set(dial_x, 19, org[4])
    cv.set(10, 19, teal[4])
    cv.set(21, 19, teal[4])
    cv.hline(35, 39, 19, red[4])

    # Lower walnut storage doors + chef towel bar on left
    cv.box(4, 21, 15, 27, wd[2], dw[1])
    cv.hline(5, 13, 22, yel[3])
    cv.rect(7, 22, 11, 26, wh[5])
    cv.vline(11, 22, 26, cw[3])
    cv.hline(7, 11, 25, red[3])

    cv.box(17, 21, 29, 27, wd[3], dw[1])
    cv.vline(27, 23, 25, yel[3])
    cv.box(31, 21, 42, 27, wd[2], dw[1])
    cv.vline(33, 23, 25, yel[3])
    cv.rect(3, 28, 43, 29, steel[1])

    # Left Induction Ring + Skillet 1 (x=5..14, y=9..14): Fluffy golden folded omelet
    cv.ellipse_ring(9.5, 11.5, 4.8, 2.7, kuro[2], kuro[0])
    cv.ellipse_fill(9.5, 11.3, 3.4, 1.7, yel[4])
    cv.hline(7, 11, 10, yel[5])
    cv.set(8, 11, fol[5])
    cv.set(11, 11, fol[4])
    cv.set(10, 12, org[4])
    cv.line(6, 13, 4, 15, kuro[1])
    cv.set(4, 15, steel[4])

    # Center Induction Ring + Skillet 2 (x=16..25, y=9..14): Twin sunny-side-up eggs
    cv.ellipse_ring(20.5, 11.5, 4.8, 2.7, kuro[2], kuro[0])
    cv.ellipse_fill(20.5, 11.4, 3.5, 1.7, wh[6])
    cv.set(19, 11, org[4])
    cv.set(19, 10, yel[4])
    cv.set(22, 11, org[4])
    cv.set(22, 12, yel[4])
    cv.line(18, 13, 16, 15, kuro[1])

    # Crisp Prep Zone (x=27..34): White ceramic egg bowl + 4 vivid chopped topping GN pans!
    cv.ellipse_ring(30.5, 8.2, 3.6, 2.3, wh[5], cw[2])
    for ex, ey, ec in [
        (29, 7, crm[6]), (30, 7, ced[5]), (32, 7, wh[6]),
        (29, 8, ced[4]), (31, 8, crm[5]), (32, 8, ced[5]),
    ]:
        cv.set(ex, ey, ec)
    # 2x2 vivid colorful garnish tray (y=11..15, x=27..34) with dark steel frame
    cv.box(27, 11, 34, 15, steel[1], steel[1])
    cv.rect(28, 11, 30, 12, red[4])   # diced red bell pepper
    cv.set(29, 11, red[5])
    cv.rect(31, 11, 33, 12, fol[5])   # chopped chives & spinach
    cv.set(32, 12, fol[3])
    cv.rect(28, 14, 30, 15, yel[4])   # shredded cheddar
    cv.set(28, 14, yel[5])
    cv.rect(31, 14, 33, 15, pnk[4])   # diced smoked ham
    cv.set(32, 14, pnk[5])

    # Right Plating Dish + Arching Polished Brass Heat Lamp (x=35..43)
    cv.ellipse_ring(38.8, 12.8, 3.5, 2.0, wh[6], cw[3])
    cv.hline(37, 40, 12, yel[4])
    cv.set(38, 12, yel[5])
    cv.vline(42, 3, 12, yel[2])
    cv.vline(43, 4, 12, yel[1])
    cv.set(42, 12, yel[4])
    cv.hline(38, 41, 1, yel[3])
    cv.hline(37, 42, 2, yel[4])
    cv.hline(37, 39, 3, yel[4])
    cv.hline(36, 40, 4, yel[3])
    cv.set(37, 4, yel[5])
    cv.hline(35, 41, 5, yel[2])
    cv.hline(36, 40, 5, yel[4])
    cv.hline(36, 40, 6, org[4])
    cv.hline(37, 39, 6, yel[5])

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c16-juice-dispenser (3x2 = 48x32, Form-Class C)
# Three tall glass beverage dispensers on sculpted brass stands (OJ, green detox, cold milk)
# ---------------------------------------------------------------------------
def gen_juice_dispenser() -> Image.Image:
    cv = Canvas(3, 2)
    kuro, steel, cw, wh, gl = R["kuro"], R["steel"], R["coolwhite"], R["white"], R["glass"]
    yel, strw, org, fol, grn, crm = (
        R["yellow"], R["straw"], R["orange"], R["foliage"], R["green"], R["cream"]
    )

    specs = [
        (8, [org[1], org[2], org[3], org[4], org[5]], yel[5], "orange"),
        (24, [grn[1], grn[2], fol[3], grn[3], fol[5]], fol[6], "green"),
        (40, [cw[1], cw[2], cw[3], wh[5], wh[6]], crm[6], "milk"),
    ]

    for cx, liq, men_hi, kind in specs:
        cv.ellipse_fill(cx + 0.5, 29.5, 5.8, 1.2, kuro[0])

        # Back brass stand legs (recessed higher & darker -> y=21..26)
        cv.vline(cx - 3, 21, 26, strw[1])
        cv.vline(cx + 3, 21, 26, strw[1])

        # Suspended circular perforated drip tray between stand legs (y=25..28)
        cv.ellipse_ring(cx, 26.5, 4.2, 1.7, steel[3], yel[2])
        cv.set(cx - 1, 26, steel[5])
        cv.set(cx + 1, 26, steel[5])
        cv.set(cx, 27, steel[1])

        # Front sculpted brass stand legs (lower & brighter -> y=20..29)
        cv.vline(cx - 5, 20, 28, yel[3])
        cv.set(cx - 5, 29, yel[4])
        cv.vline(cx - 4, 21, 28, yel[1])
        cv.vline(cx + 5, 20, 28, yel[2])
        cv.set(cx + 5, 29, yel[3])
        cv.vline(cx + 4, 21, 28, strw[1])

        # Brass base cradle ring (y=19..21)
        cv.hline(cx - 5, cx + 5, 20, yel[3])
        cv.hline(cx - 4, cx + 4, 21, yel[2])
        cv.hline(cx - 3, cx + 2, 20, yel[4])

        # Clear glass upper rim headspace (y=6..8)
        for y in range(6, 9):
            cv.set(cx - 5, y, gl[2])
            cv.set(cx + 5, y, gl[2])
            for x in range(cx - 4, cx + 5):
                cv.set(x, y, gl[6] if x < cx else gl[4])

        # Cylindrical liquid fill (y=9..19)
        for y in range(9, 20):
            for x in range(cx - 5, cx + 6):
                if x == cx - 5 or x == cx + 5:
                    cv.set(x, y, liq[0])
                elif x <= cx - 3:
                    cv.set(x, y, liq[3])
                elif x <= cx:
                    cv.set(x, y, liq[4])
                elif x <= cx + 2:
                    cv.set(x, y, liq[2])
                else:
                    cv.set(x, y, liq[1])

        # Clean 3/4 Elliptical Liquid Top Meniscus (4px tall ellipse y=7..10!)
        cv.ellipse_ring(cx, 8.8, 4.5, 1.8, liq[4], men_hi)
        cv.hline(cx - 2, cx + 1, 8, men_hi)

        # Floating citrus/cucumber garnish & continuous vertical glass reflection
        if kind == "orange":
            cv.rect(cx + 1, 13, cx + 3, 14, yel[5])
            cv.set(cx + 2, 14, org[3])
        elif kind == "green":
            cv.rect(cx + 1, 12, cx + 3, 14, fol[6])
            cv.set(cx + 2, 13, wh[5])
        cv.vline(cx - 3, 7, 18, wh[6])
        cv.vline(cx - 4, 8, 17, cw[5] if kind != "orange" else yel[5])

        # Domed Brushed-Brass Lid with 4px elliptical cap + finial knob (y=1..6)
        cv.ellipse_ring(cx, 5.0, 5.2, 2.0, yel[3], yel[1])
        cv.hline(cx - 3, cx + 1, 4, yel[4])
        cv.hline(cx - 2, cx, 4, yel[5])
        cv.rect(cx - 1, 1, cx + 1, 2, yel[4])
        cv.set(cx, 1, yel[5])
        cv.hline(cx - 1, cx + 1, 3, yel[2])

        # Front Brass Spigot Tap
        cv.rect(cx - 1, 17, cx + 1, 18, yel[4])
        cv.set(cx, 16, yel[5])
        cv.hline(cx - 1, cx + 1, 16, yel[4])
        cv.set(cx, 19, yel[2])

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c16-champagne-tower (2x3 = 32x48, Form-Class C)
# Glittering 4-tier pyramid of crystal coupe glasses on crisp white-linen round cocktail table
# ---------------------------------------------------------------------------
def gen_champagne_tower() -> Image.Image:
    cv = Canvas(2, 3)
    kuro, wh, cw, gl = R["kuro"], R["white"], R["coolwhite"], R["glass"]
    yel, org, steel = R["yellow"], R["orange"], R["steel"]

    # Opaque elliptical floor shadow (y=44..46)
    cv.ellipse_fill(15.5, 44.8, 13.0, 2.2, kuro[0])

    # Curved 3D cylindrical floor-length pleated white-linen table skirt
    for x in range(4, 28):
        # Curved elliptical hem bottom y depending on distance from center 15.5!
        dx = abs(x - 15.5) / 12.0
        bot_y = int(round(45.0 - 2.3 * (dx * dx)))
        for y in range(27, bot_y + 1):
            if x in (4, 27):
                c = cw[0]
            elif y == bot_y:
                c = wh[4] if (x % 3 != 0) else cw[2]
            elif y == bot_y - 1:
                c = yel[3] if (x % 2 == 0) else yel[2]  # curved champagne-gold hem trim!
            else:
                pleat = (x - 4) % 4
                if pleat == 0:
                    c = wh[5] if x < 18 else wh[4]
                elif pleat == 1:
                    c = wh[6] if x < 16 else wh[5]
                elif pleat == 2:
                    c = cw[3]
                else:
                    c = cw[2] if x > 18 else wh[3]
            cv.set(x, y, c)

    # Generous 3/4 Elliptical White-Linen Tabletop (x=2..29, y=21..31, 11px deep!)
    cv.ellipse_ring(15.5, 26.0, 13.5, 5.2, wh[5], cw[1])
    cv.ellipse_fill(15.5, 25.6, 12.2, 4.2, wh[6])
    # Circular silver-and-brass mirrored charger tray on tabletop
    cv.ellipse_ring(15.5, 25.8, 10.5, 3.6, steel[5], yel[2])
    cv.ellipse_fill(15.5, 25.8, 9.2, 2.7, cw[4])

    def draw_coupe(cx: int, rim_y: int) -> None:
        cv.hline(cx - 1, cx + 1, rim_y + 5, gl[5])
        cv.vline(cx, rim_y + 3, rim_y + 4, cw[5])
        cv.set(cx + 1, rim_y + 4, gl[3])
        cv.hline(cx - 2, cx + 2, rim_y, wh[6])
        cv.set(cx + 2, rim_y, gl[5])
        cv.hline(cx - 2, cx + 2, rim_y + 1, yel[4])
        cv.set(cx - 1, rim_y + 1, yel[5])
        cv.set(cx - 2, rim_y + 1, gl[5])
        cv.set(cx + 2, rim_y + 1, gl[3])
        cv.hline(cx - 1, cx + 1, rim_y + 2, org[4])
        cv.set(cx - 1, rim_y + 2, yel[3])

    draw_coupe(10, 19)
    draw_coupe(16, 19)
    draw_coupe(21, 19)
    for gx in [7, 13, 18, 24]:
        draw_coupe(gx, 21)
    for gx in [10, 16, 21]:
        draw_coupe(gx, 15)
    for gx in [13, 18]:
        draw_coupe(gx, 10)
    draw_coupe(15, 4)
    cv.hline(13, 18, 4, wh[6])
    cv.hline(14, 17, 5, yel[5])

    for sx, sy, sc in [
        (11, 3, wh[6]), (19, 2, yel[5]), (8, 13, wh[6]),
        (23, 12, yel[5]), (15, 9, yel[5]), (16, 14, yel[5]),
    ]:
        cv.set(sx, sy, sc)

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c16-afternoon-tea (2x2 = 32x32, Form-Class C)
# Intimate marble tea table with 3-tier silver macaron/scone cake stand & porcelain teapot
# ---------------------------------------------------------------------------
def gen_afternoon_tea() -> Image.Image:
    cv = Canvas(2, 2)
    kuro, wh, cw, steel = R["kuro"], R["white"], R["coolwhite"], R["steel"]
    yel, stn, pnk, teal, ced, red, fol, org, crm = (
        R["yellow"], R["stone"], R["pink"], R["teal"], R["cedar"],
        R["red"], R["foliage"], R["orange"], R["cream"],
    )

    cv.ellipse_fill(16.0, 29.8, 8.5, 1.5, kuro[0])
    cv.hline(10, 13, 27, yel[1])
    cv.hline(18, 21, 27, yel[1])
    cv.rect(14, 23, 17, 28, yel[2])
    cv.vline(15, 23, 28, yel[4])
    cv.hline(9, 14, 29, yel[3])
    cv.hline(17, 22, 29, yel[2])
    cv.hline(12, 19, 28, yel[4])

    # 3/4 Elliptical Veined Ivory-Marble Tabletop (x=2..29, y=13..23, 11px deep!)
    cv.ellipse_ring(15.5, 18.5, 13.5, 5.2, wh[5], yel[2])
    cv.ellipse_fill(15.5, 18.0, 12.4, 4.3, wh[6])
    for vx, vy in [(6, 18), (7, 19), (8, 19), (22, 16), (23, 17), (16, 21), (17, 21)]:
        cv.set(vx, vy, stn[5])
    cv.hline(8, 23, 23, yel[3])
    cv.hline(11, 19, 23, yel[4])

    # 3-Tier Silver Cake Stand (cx=11, y=1..20)
    cx = 11
    cv.ellipse_ring(cx, 17.2, 6.2, 2.3, steel[5], steel[2])
    cv.rect(7, 16, 9, 17, crm[6])
    cv.set(8, 17, fol[4])
    cv.rect(11, 16, 13, 17, crm[5])
    cv.set(12, 17, org[4])
    cv.rect(14, 16, 15, 17, red[4])

    cv.vline(cx, 12, 16, steel[3])
    cv.vline(cx - 1, 13, 15, cw[5])

    cv.ellipse_ring(cx, 11.2, 5.0, 1.9, steel[5], steel[2])
    for sx in [8, 11, 13]:
        cv.rect(sx, 10, sx + 1, 11, ced[5])
    cv.set(8, 10, wh[6])
    cv.set(9, 10, red[4])
    cv.set(12, 10, wh[6])
    cv.set(14, 10, red[3])

    cv.vline(cx, 6, 10, steel[4])

    cv.ellipse_ring(cx, 5.8, 3.8, 1.5, steel[6], steel[2])
    cv.rect(8, 5, 9, 5, pnk[4])
    cv.rect(11, 4, 12, 5, teal[4])
    cv.rect(13, 5, 14, 5, yel[4])

    cv.hline(cx - 1, cx + 1, 1, cw[5])
    cv.set(cx - 1, 2, steel[4])
    cv.set(cx + 1, 2, steel[3])
    cv.set(cx, 3, steel[5])

    # Bone China Teapot on right (x=20..28, y=12..19)
    cv.ellipse_ring(24.0, 16.0, 3.2, 2.6, wh[6], cw[2])
    cv.hline(22, 26, 16, yel[4])
    cv.hline(23, 25, 13, wh[5])
    cv.set(24, 12, yel[4])
    cv.line(20, 16, 19, 14, wh[5])
    cv.set(19, 14, yel[4])
    cv.vline(27, 14, 17, cw[3])
    cv.set(26, 14, cw[3])
    cv.set(26, 17, cw[3])

    # Petite Teacup & Saucer
    cv.ellipse_fill(18.5, 21.0, 2.6, 1.1, wh[5])
    cv.rect(17, 19, 20, 20, wh[6])
    cv.hline(18, 19, 19, org[3])
    cv.set(21, 20, wh[5])

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c16-grand-piano-lby (4x3 = 64x48, Form-Class A)
# Glossy ebony concert grand piano with propped lid, golden harp strings, keys, pedals & bench
# ---------------------------------------------------------------------------
def gen_grand_piano_lby() -> Image.Image:
    cv = Canvas(4, 3)
    kuro, cw, wh, crm = R["kuro"], R["coolwhite"], R["white"], R["cream"]
    yel, strw, org, red, ced = R["yellow"], R["straw"], R["orange"], R["red"], R["cedar"]
    steel, dw = R["steel"], R["darkwood"]

    def bentside_x(y: int) -> int:
        table = {
            10: 22, 11: 26, 12: 29, 13: 32, 14: 35, 15: 39, 16: 43,
            17: 47, 18: 50, 19: 52, 20: 54, 21: 54, 22: 54,
            23: 54, 24: 54, 25: 54, 26: 54, 27: 54, 28: 54,
        }
        return table.get(y, 54)

    # 1. Grounding shadows + rear tail leg + front legs + brass pedal lyre
    cv.ellipse_fill(16.0, 35.2, 3.0, 1.0, kuro[0])
    cv.ellipse_fill(11.0, 41.2, 3.5, 1.1, kuro[0])
    cv.ellipse_fill(50.5, 41.2, 3.5, 1.1, kuro[0])
    cv.ellipse_fill(31.0, 41.5, 4.8, 1.2, kuro[0])

    cv.rect(15, 27, 17, 34, kuro[1])
    cv.vline(15, 27, 34, kuro[0])
    cv.hline(15, 16, 35, yel[2])

    for lx in [9, 49]:
        cv.rect(lx, 31, lx + 3, 33, kuro[2])
        cv.rect(lx + 1, 34, lx + 2, 39, kuro[2])
        cv.vline(lx, 31, 39, kuro[0])
        cv.vline(lx + 1, 32, 39, kuro[3])
        cv.rect(lx + 1, 40, lx + 2, 41, yel[4])
        cv.set(lx + 2, 41, yel[2])

    cv.vline(29, 31, 39, kuro[1])
    cv.vline(33, 31, 39, kuro[1])
    cv.vline(30, 32, 39, yel[2])
    cv.vline(31, 32, 39, yel[3])
    cv.vline(32, 32, 39, yel[1])
    cv.rect(28, 39, 34, 40, kuro[2])
    for px in [28, 31, 34]:
        cv.set(px, 40, yel[4])
        cv.set(px, 41, yel[5])

    # 2. Horizontal 3/4 Open Grand Piano Body & Golden Harp Interior (y=10..24, 15px deep!)
    for y in range(10, 25):
        lx = 9 if y == 10 else (8 if y == 11 else 7)
        rx = bentside_x(y)
        for x in range(lx, rx + 1):
            is_edge = (
                y == 10
                or x in (lx, lx + 1, rx, rx - 1)
                or (y < 21 and x >= bentside_x(y - 1) - 1)
            )
            if is_edge:
                c = kuro[0] if x in (lx, rx) or y == 10 else kuro[3]
            else:
                if y >= 22:
                    c = steel[4] if x % 2 == 0 else kuro[3]
                elif y == 21:
                    c = red[2]
                else:
                    if (x - 10) % 7 == 0 or y in (13, 17):
                        c = yel[4] if (x + y) % 3 == 0 else yel[3]
                    elif (x + y) % 2 == 0:
                        c = strw[4] if x < 30 else ced[4]
                    else:
                        c = org[3] if x < 26 else yel[2]
            cv.set(x, y, c)
    for hx, hy in [(37, 18), (42, 19), (47, 20)]:
        cv.set(hx, hy, ced[2])
        cv.set(hx + 1, hy, yel[5])

    # 3. Sleek Sculptural Propped Glossy Ebony Lid (hinged along left spine x=7..8, opening right!)
    # Smooth wing contour with warm lacquered underside reflecting the golden harp (no hole gaps!)
    lid_spans = {
        2: (14, 24),
        3: (11, 29),
        4: (9, 33),
        5: (8, 36),
        6: (7, 39),
        7: (7, 42),
        8: (7, 45),
        9: (7, 48),
        10: (7, 49),
        11: (7, 46),
        12: (7, 41),
        13: (7, 35),
        14: (7, 28),
        15: (7, 21),
        16: (7, 15),
        17: (7, 11),
    }
    for y, (lx, rx) in lid_spans.items():
        for x in range(lx, rx + 1):
            is_top_or_left = (x == lx) or (y == 2) or (y > 2 and x < lid_spans[y - 1][0])
            is_right_rim = (x == rx) or (2 < y < 10 and x > lid_spans[y - 1][1])
            is_front_lip = y >= 10 and x >= rx - 2
            if is_top_or_left or is_right_rim:
                c = kuro[0]
            elif is_front_lip:
                c = yel[2] if x == rx - 1 else dw[3]  # golden harp reflection on lid inner bevel!
            else:
                # Smooth glossy ebony lacquer with one soft diagonal sheen band
                d = x + y * 2
                if 30 <= d <= 33:
                    c = kuro[4] if d in (30, 33) else cw[2]
                elif 34 <= d <= 38:
                    c = kuro[2]
                elif x <= lx + 2:
                    c = kuro[3]
                else:
                    c = kuro[1]
            cv.set(x, y, c)

    # Left spine bevel & gleaming diagonal brass prop stick supporting the open lid
    cv.vline(7, 6, 23, kuro[0])
    cv.vline(8, 6, 22, kuro[3])
    cv.line(48, 20, 44, 11, yel[4])
    cv.line(47, 20, 43, 11, yel[2])
    cv.set(44, 11, yel[5])

    # 4. Ebony Music Desk & Open 2-Page Classical Symphony Score (x=22..39, y=17..22)
    cv.box(22, 17, 39, 22, kuro[1], kuro[0])
    cv.rect(24, 18, 30, 21, wh[6])
    cv.rect(31, 18, 37, 21, crm[6])
    cv.vline(30, 18, 21, cw[2])
    for sy in [19, 20]:
        cv.hline(25, 29, sy, kuro[4])
        cv.hline(32, 36, sy, kuro[4])

    # 5. 88-Key Ivory & Ebony Keyboard + Cheekblocks + Vertical Case Apron (x=7..54, y=23..31)
    cv.hline(7, 54, 23, kuro[3])
    cv.box(7, 23, 10, 28, kuro[2], kuro[0])
    cv.hline(8, 9, 24, kuro[4])
    cv.box(51, 23, 54, 28, kuro[2], kuro[0])
    cv.hline(52, 53, 24, kuro[4])

    for x in range(11, 51):
        cv.vline(x, 24, 26, wh[6] if x % 2 == 1 else crm[6])
        cv.set(x, 27, cw[3])
    for oct_x in range(12, 48, 7):
        for off in (0, 2, 4, 5, 6):
            bx = oct_x + off
            if bx < 50 and off != 3:
                cv.vline(bx, 24, 25, kuro[0])

    cv.hline(7, 54, 28, kuro[4])
    cv.hline(29, 32, 23, yel[4])
    cv.box(7, 29, 54, 31, kuro[1], kuro[0])
    cv.hline(8, 53, 29, kuro[2])

    # 6. Class A Tufted Ebony Leather Pianist Bench in Foreground (x=21..41, y=36..46)
    cv.rect(22, 46, 42, 46, kuro[0])
    cv.vline(24, 42, 44, kuro[0])
    cv.vline(38, 42, 44, kuro[0])
    cv.box(21, 36, 41, 40, kuro[2], kuro[0])
    cv.hline(22, 40, 37, kuro[3])
    for tx in range(24, 39, 4):
        cv.set(tx, 38, kuro[0])
        cv.set(tx + 1, 38, kuro[4])
        cv.set(tx + 2, 39, kuro[0])
    cv.hline(22, 40, 40, kuro[4])
    cv.rect(21, 41, 41, 42, kuro[1])
    cv.set(42, 41, yel[3])
    cv.rect(22, 42, 23, 45, kuro[2])
    cv.vline(21, 42, 45, kuro[0])
    cv.rect(39, 42, 40, 45, kuro[2])
    cv.vline(41, 42, 45, kuro[0])

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c16-wine-cellar-wall (3x3 = 48x48, Form-Class A)
# Warm amber-backlit glass-front luxury hotel wine vault cabinet with horizontal bottles
# ---------------------------------------------------------------------------
def gen_wine_cellar_wall() -> Image.Image:
    cv = Canvas(3, 3)
    dw, wd = R["darkwood"], R["wood"]
    yel, org, rft, crm, wh, cw = (
        R["yellow"], R["orange"], R["rooftile"], R["cream"], R["white"], R["coolwhite"]
    )
    fol, mpl, red, teal, gl = R["foliage"], R["maple"], R["red"], R["teal"], R["glass"]
    kr = R["kuro"]

    cv.rect(5, 46, 45, 46, kr[0])
    cv.rect(45, 7, 45, 45, kr[0])

    # Class A 8px Deep Parallel Rectangular Walnut & Bronze Top Plane (x=3..44, y=3..10)
    cv.box(3, 3, 44, 10, dw[3], dw[0])
    cv.hline(4, 43, 4, wd[4])
    for gy in range(5, 10):
        cv.hline(4, 43, gy, wd[3] if gy % 2 == 0 else dw[4])
    for gx, gy in [(9, 6), (10, 6), (25, 8), (26, 8), (35, 5), (36, 5)]:
        cv.set(gx, gy, wd[5])
    cv.hline(3, 44, 10, yel[3])
    cv.hline(5, 42, 10, yel[4])
    cv.rect(3, 11, 44, 12, dw[0])

    # Main Cabinet Elevation Frame (x=3..44, y=13..45)
    cv.box(3, 13, 44, 45, dw[1], dw[0])
    cv.vline(4, 13, 42, dw[3])
    cv.vline(5, 13, 42, yel[1])
    cv.vline(43, 13, 42, dw[2])
    cv.vline(42, 13, 42, yel[1])

    # Left & Right Glass-Front Vault Bays (left x=7..22, right x=25..40, y=14..40)
    for bx0, bx1 in [(7, 22), (25, 40)]:
        # Smooth warm amber cove backlight gradient (high-contrast backdrop for dark vintage bottles)
        for y in range(15, 40):
            for x in range(bx0 + 1, bx1):
                dist_edge = min(x - bx0, bx1 - x)
                if y in (15, 28):
                    c = yel[4] if dist_edge > 1 else org[3]
                elif dist_edge == 1:
                    c = org[2]
                elif y in (16, 29):
                    c = rft[5]
                else:
                    c = org[3] if y > 28 else rft[4]
                cv.set(x, y, c)
        cv.hline(bx0, bx1, 14, yel[2])
        cv.hline(bx0, bx1, 40, dw[2])
        cv.vline(bx0, 14, 40, gl[1])
        cv.vline(bx1, 14, 40, gl[1])

        # Upper Reserve Zone (y=17..25): 2 tiers of crisp horizontal vintage showcase bottles
        for sy, dir_r in [(18, True), (23, False)]:
            cv.hline(bx0 + 1, bx1 - 1, sy + 1, dw[2])
            if dir_r:
                cv.rect(bx0 + 2, sy - 1, bx0 + 7, sy, fol[1])
                cv.hline(bx0 + 2, bx0 + 6, sy - 1, fol[2])
                cv.rect(bx0 + 4, sy - 1, bx0 + 5, sy, crm[6])
                cv.hline(bx0 + 8, bx0 + 9, sy, yel[5])
                cv.rect(bx0 + 11, sy - 1, bx0 + 13, sy, mpl[1])
                cv.set(bx0 + 12, sy - 1, crm[5])
                cv.set(bx0 + 14, sy, red[4])
            else:
                cv.set(bx0 + 2, sy, red[4])
                cv.rect(bx0 + 3, sy - 1, bx0 + 8, sy, mpl[1])
                cv.hline(bx0 + 4, bx0 + 8, sy - 1, mpl[2])
                cv.rect(bx0 + 5, sy - 1, bx0 + 6, sy, crm[6])
                cv.hline(bx0 + 10, bx0 + 11, sy, yel[5])
                cv.rect(bx0 + 12, sy - 1, bx0 + 14, sy, fol[1])
                cv.set(bx0 + 13, sy - 1, crm[5])

        # Center Digital Dual-Zone Climate Control Bar (y=26..27)
        cv.rect(bx0 + 1, 26, bx1 - 1, 27, kr[1])
        cv.set(bx0 + 4, 26, teal[4])
        cv.set(bx0 + 5, 26, teal[5])
        cv.set(bx0 + 7, 26, yel[4])

        # Lower Cellar Rack Zone (y=29..39): 3 darkwood lattice shelves packed with bottle necks
        for ry in [31, 35, 39]:
            cv.hline(bx0 + 1, bx1 - 1, ry, dw[2])
            for col_idx, cx in enumerate(range(bx0 + 2, bx1 - 1, 3)):
                is_green = (col_idx + ry) % 2 == 0
                body_c = fol[1] if is_green else mpl[1]
                foil_c = yel[5] if col_idx % 3 == 0 else (red[4] if col_idx % 3 == 1 else crm[6])
                cv.rect(cx, ry - 2, cx + 1, ry - 1, body_c)
                cv.set(cx, ry - 2, foil_c)
                cv.set(cx + 2, ry - 1, dw[1])

        # Subtle front-glass specular glints
        cv.line(bx0 + 2, 19, bx0 + 5, 16, wh[6])
        cv.line(bx0 + 10, 34, bx0 + 13, 31, cw[4])

    # Center double-door stile + twin vertical brushed-brass bar handles
    cv.rect(23, 13, 24, 41, dw[1])
    cv.vline(22, 23, 31, yel[4])
    cv.set(22, 23, yel[5])
    cv.vline(25, 23, 31, yel[3])
    cv.set(25, 23, yel[4])

    cv.hline(4, 43, 41, yel[2])
    cv.rect(4, 42, 43, 44, kr[1])
    for vx in range(8, 40, 4):
        cv.hline(vx, vx + 1, 43, kr[3])

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c16-plate-warmer-st (2x2 = 32x32, Form-Class A)
# Stainless-and-wood buffet plate warmer with twin spring-loaded plate stacks & napkin baskets
# ---------------------------------------------------------------------------
def gen_plate_warmer_st() -> Image.Image:
    cv = Canvas(2, 2)
    kr, steel, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    dw, wd, ced, yel, red, org = (
        R["darkwood"], R["wood"], R["cedar"], R["yellow"], R["red"], R["orange"]
    )

    cv.rect(4, 30, 30, 30, kr[0])
    cv.rect(30, 9, 30, 29, kr[0])

    # Class A 10px Deep Parallel Rectangular Stainless & Walnut Top Deck (x=2..29, y=6..15)
    cv.box(2, 6, 29, 15, steel[4], dw[1])
    cv.hline(3, 28, 6, wd[3])
    cv.vline(2, 6, 15, dw[1])
    cv.vline(29, 6, 15, dw[1])
    cv.hline(3, 28, 7, cw[3])
    cv.hline(3, 28, 15, cw[5])
    cv.hline(2, 29, 16, dw[0])

    # Twin Recessed Spring-Loaded Heated Round White Plate Stacks (left cx=7.5, center cx=16.5)
    for cx in [7.5, 16.5]:
        # Dark recessed stainless heating tube collar
        cv.ellipse_ring(cx, 11.8, 4.1, 2.3, steel[1], steel[0])
        # Cylindrical stack of ribbed white porcelain dinner plates rising from well
        for stack_y, tone in [(10.5, cw[1]), (9.5, wh[5]), (8.5, cw[2]), (7.5, wh[6])]:
            cv.ellipse_fill(cx, stack_y, 3.4, 2.0, tone)
        # Round 5px-tall 3/4 elliptical top porcelain dinner plate with recessed plate center
        cv.ellipse_ring(cx, 6.2, 3.5, 2.2, wh[6], cw[2])
        cv.ellipse_fill(cx, 6.4, 2.0, 1.1, cw[4])
        cv.hline(int(cx - 1), int(cx + 1), 6, wh[5])

    cv.set(12, 14, red[4])
    cv.set(13, 14, org[4])

    # Woven Cedar Cutlery & Rolled White Linen Napkin Caddy on Right (x=22..28, y=4..13)
    cv.box(22, 7, 28, 13, ced[3], dw[1])
    for wy in range(8, 13):
        for wx in range(23, 28):
            cv.set(wx, wy, ced[4] if (wx + wy) % 2 == 0 else wd[3])
    for nx in [23, 25, 27]:
        cv.vline(nx, 4, 7, wh[6])
        cv.set(nx, 6, yel[3])
    cv.vline(24, 4, 7, steel[6])
    cv.vline(26, 5, 7, cw[5])

    # Front Walnut & Brushed-Stainless Cabinet Elevation (y=17..29)
    cv.box(2, 17, 29, 29, wd[2], dw[0])
    cv.box(4, 18, 19, 27, steel[3], steel[1])
    cv.hline(5, 18, 19, steel[5])
    cv.vline(17, 21, 24, cw[5])
    for ly in [24, 26]:
        cv.hline(6, 13, ly, steel[1])
    cv.box(21, 18, 27, 27, dw[1], dw[0])
    cv.rect(22, 23, 26, 26, ced[4])
    cv.hline(22, 26, 24, wd[3])
    cv.rect(22, 20, 26, 22, wh[5])
    cv.hline(22, 26, 20, wh[6])
    cv.rect(3, 28, 28, 29, kr[1])

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c16-dessert-fountain (2x2 = 32x32, Form-Class C)
# Cascading 3-tier stainless chocolate fondue fountain with strawberries & marshmallows
# ---------------------------------------------------------------------------
def gen_dessert_fountain() -> Image.Image:
    cv = Canvas(2, 2)
    kr, steel, cw, wh = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    dw, wd, ced, crm, kin = R["darkwood"], R["wood"], R["cedar"], R["cream"], R["kinari"]
    red, fol, pnk, yel, mpl, org = (
        R["red"], R["foliage"], R["pink"], R["yellow"], R["maple"], R["orange"]
    )

    # Opaque elliptical floor shadow
    cv.ellipse_fill(15.5, 29.5, 13.0, 2.0, kr[0])

    # Curved 3D Cylindrical Draped Cream-Ivory Linen Table Skirt (x=3..28)
    for x in range(3, 29):
        dx = abs(x - 15.5) / 13.0
        bot_y = int(round(29.3 - 2.1 * (dx * dx)))
        for y in range(20, bot_y + 1):
            if x in (3, 28):
                c = kin[0]
            elif y == bot_y:
                c = kin[2] if (x % 2 == 0) else crm[4]
            elif y == bot_y - 1:
                c = yel[3] if (x % 2 == 0) else mpl[2]  # curved burgundy & gold trim!
            else:
                pleat = (x - 3) % 4
                if pleat == 0:
                    c = crm[5]
                elif pleat == 1:
                    c = crm[6] if x < 18 else crm[5]
                elif pleat == 2:
                    c = kin[3]
                else:
                    c = crm[3]
            cv.set(x, y, c)

    # Generous 3/4 Elliptical Linen Tabletop (x=2..29, y=13..24, 12px deep!)
    cv.ellipse_ring(15.5, 18.5, 13.5, 5.4, crm[5], kin[1])
    cv.ellipse_fill(15.5, 18.2, 12.2, 4.4, crm[6])

    # Left White Platter: Fresh Strawberries & Skewers
    cv.ellipse_ring(6.8, 19.2, 3.8, 2.3, wh[6], cw[2])
    for sx, sy, sc in [
        (5, 18, red[4]), (6, 18, red[3]), (5, 17, fol[5]),
        (7, 19, red[4]), (8, 19, red[5]), (8, 18, fol[4]),
        (6, 20, red[3]), (7, 20, red[2]),
    ]:
        cv.set(sx, sy, sc)
    cv.line(4, 17, 3, 16, ced[5])
    cv.line(5, 20, 3, 21, ced[5])

    # Right White Platter: Fluffy Marshmallows & Wafer Skewers
    cv.ellipse_ring(24.2, 19.2, 3.8, 2.3, wh[6], cw[2])
    cv.rect(22, 18, 23, 19, wh[6])
    cv.set(23, 19, cw[3])
    cv.rect(24, 17, 25, 18, pnk[5])
    cv.set(25, 18, pnk[3])
    cv.rect(25, 19, 26, 20, wh[6])
    cv.line(26, 17, 28, 16, ced[4])
    cv.line(27, 19, 28, 18, ced[5])

    # Foreground small saucer of chocolate-dipped berries
    cv.ellipse_fill(15.5, 22.0, 2.8, 1.1, wh[5])
    cv.set(14, 21, red[4])
    cv.set(15, 21, dw[2])
    cv.set(17, 21, pnk[4])
    cv.set(16, 22, dw[3])

    # Centered Cascading 3-Tier Stainless Chocolate Fondue Fountain (cx=15.5, y=1..20)
    # 1) Brushed-stainless cylindrical heated motor base (x=11..20, y=16..20)
    for y in range(16, 20):
        for x in range(11, 21):
            c = (
                steel[1] if x in (11, 20)
                else (cw[5] if x in (13, 14) else (steel[5] if x < 16 else steel[3]))
            )
            cv.set(x, y, c)
    cv.hline(12, 19, 20, steel[2])
    cv.set(15, 18, org[4])

    # 2) Wide Flared Stainless Catch Basin brimming with Glossy Molten Dark Chocolate (y=12..16)
    cv.ellipse_ring(15.5, 14.3, 6.4, 2.4, dw[2], steel[5])
    cv.hline(10, 21, 16, steel[4])
    cv.hline(12, 19, 16, cw[4])
    cv.ellipse_fill(15.5, 14.1, 5.2, 1.6, dw[3])
    cv.hline(12, 18, 14, wd[3])
    cv.set(13, 14, ced[5])

    # 3) Tier 1 Lower Curtain + Wide Umbrella Tier Cap (y=8..14)
    cv.rect(12, 10, 19, 13, dw[2])
    cv.vline(12, 10, 13, dw[1])
    cv.vline(19, 10, 13, dw[1])
    cv.vline(14, 10, 13, wd[3])
    cv.set(14, 12, ced[5])
    # Distinct wide Tier 1 umbrella rim (x=11..20, y=8..10)
    cv.hline(11, 20, 9, dw[3])
    cv.hline(12, 19, 8, wd[3])
    cv.hline(11, 20, 10, steel[5])  # gleaming stainless tier lip under flowing chocolate!
    cv.hline(13, 16, 9, ced[5])

    # 4) Tier 2 Middle Curtain + Medium Umbrella Tier Cap (y=5..8)
    cv.rect(13, 6, 18, 8, dw[2])
    cv.vline(14, 6, 8, wd[3])
    cv.hline(12, 19, 5, dw[3])
    cv.hline(12, 19, 6, steel[5])  # gleaming middle stainless tier lip!
    cv.hline(13, 16, 5, ced[5])

    # 5) Tier 3 Top Auger Crown & Bubbling Chocolate Finial (y=1..4)
    cv.rect(14, 2, 17, 4, dw[2])
    cv.vline(15, 2, 4, wd[3])
    cv.hline(13, 18, 3, steel[5])  # top stainless crown lip!
    cv.hline(14, 17, 1, dw[3])
    cv.set(15, 1, wh[6])
    cv.set(15, 2, ced[5])

    return cv.im


ITEMS: list[tuple[str, str, int, int, str, Callable[[], Image.Image]]] = [
    ("mo2k-c16-buffet-chafing", "Silver Chafing Buffet", 4, 2, "A", gen_buffet_chafing),
    ("mo2k-c16-salad-ice-bar", "Chilled Salad & Ice Bar", 4, 2, "A", gen_salad_ice_bar),
    ("mo2k-c16-omelet-station", "Live Omelet Station", 3, 2, "A", gen_omelet_station),
    ("mo2k-c16-juice-dispenser", "Triple Juice Dispensers", 3, 2, "C", gen_juice_dispenser),
    ("mo2k-c16-champagne-tower", "4-Tier Champagne Tower", 2, 3, "C", gen_champagne_tower),
    ("mo2k-c16-afternoon-tea", "Afternoon Tea 3-Tier Set", 2, 2, "C", gen_afternoon_tea),
    ("mo2k-c16-grand-piano-lby", "Concert Grand Piano", 4, 3, "A", gen_grand_piano_lby),
    ("mo2k-c16-wine-cellar-wall", "Backlit Wine Vault", 3, 3, "A", gen_wine_cellar_wall),
    ("mo2k-c16-plate-warmer-st", "Plate Warmer & Cutlery", 2, 2, "A", gen_plate_warmer_st),
    ("mo2k-c16-dessert-fountain", "3-Tier Chocolate Fountain", 2, 2, "C", gen_dessert_fountain),
]


def build_preview_4x(generated: list[tuple[str, str, int, int, str, Path]]) -> None:
    """Render an exact 4x nearest-neighbor labeled QA sheet (no downscaling)."""
    cols = 5
    rows = 2
    scale = 4
    cell_w = 288
    cell_h = 244
    header_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Modern Objects 2000 - c16_b03 (Hotel Breakfast Buffet & Executive Lounge 10pc) @ Exact 4x QA",
        fill=(238, 242, 250, 255),
    )

    for idx, (item_id, label, tw, th, fcls, path) in enumerate(generated):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = header_h + r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(34, 39, 52, 255),
            outline=(70, 80, 102, 255),
        )
        short_id = item_id.replace("mo2k-c16-", "")
        draw.text(
            (x0 + 12, y0 + 11),
            f"{idx + 1}. {short_id} [{tw}x{th} | Class {fcls}]",
            fill=(235, 239, 248, 255),
        )
        draw.text(
            (x0 + 12, y0 + 25),
            f"{label} ({tw * 16}x{th * 16}px)",
            fill=(162, 174, 198, 255),
        )

        sp = Image.open(path).convert("RGBA")
        up = sp.resize((sp.width * scale, sp.height * scale), Image.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 44 + ((cell_h - 54) - up.height) // 2
        for cy in range(0, up.height, 16):
            for cx in range(0, up.width, 16):
                chk = (44, 50, 66, 255) if ((cx // 16 + cy // 16) % 2 == 0) else (38, 43, 58, 255)
                draw.rectangle(
                    [sx + cx, sy + cy, min(sx + up.width - 1, sx + cx + 15), min(sy + up.height - 1, sy + cy + 15)],
                    fill=chk,
                )
        draw.rectangle(
            [sx - 1, sy - 1, sx + up.width, sy + up.height],
            outline=(86, 98, 124, 255),
        )
        sheet.alpha_composite(up, (sx, sy))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, str, int, int, str, Path]] = []
    for item_id, label, tw, th, fcls, fn in ITEMS:
        im = fn()
        assert im.size == (tw * 16, th * 16), f"{item_id}: expected {tw*16}x{th*16}, got {im.size}"
        out_path = PIECES_DIR / f"{item_id}.png"
        im.save(out_path)
        generated.append((item_id, label, tw, th, fcls, out_path))
        print(f"Generated {out_path.name} ({im.width}x{im.height})")

    build_preview_4x(generated)
    print(f"Generated 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
