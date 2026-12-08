#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for Batch c02_b01:
냉장고·김치냉장고·냉동고 10종 (Modern Objects 2,000 - c02_kitchen_utility).

Strict Form-Class A 3/4 orthographic appliances:
- Strictly vertical left/right silhouettes (zero trapezoid, zero isometric side wall)
- Crisp 5-7px (4px on 1x1) horizontal top plane + 1px front edge highlight + 1px eave shadow
- Material-colored dark outlines (#000000 forbidden), 100% locked to fable-city.json, binary alpha
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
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
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


def draw_grounded_shadow(
    c: Canvas,
    x0: int,
    x1: int,
    y_foot: int,
    shadow_dark: tuple[int, int, int, int],
    shadow_soft: tuple[int, int, int, int],
) -> None:
    """Grounded floor shadow strictly at base level (no vertical side strip)."""
    c.hline(x0 + 1, min(c.w - 1, x1 + 1), y_foot, shadow_dark)
    if y_foot + 1 < c.h:
        c.hline(x0 + 2, min(c.w - 1, x1 + 1), y_foot + 1, shadow_soft)


# ---------------------------------------------------------------------------
# 1. mo2k-c02-fridge-bespoke-4d (2x3 -> 32x48)
# Modern Korean 4-door matte pastel-cream & sage Bespoke refrigerator
# ---------------------------------------------------------------------------
def gen_bespoke_4d() -> Path:
    c = Canvas(2, 3)
    x0, x1 = 2, 28
    xm = 15

    out_l = R["concrete"][1]   # #544c68
    out_r = R["concrete"][0]   # #3a3452
    seam = R["pavement"][1]    # #403a56

    # Grounded shadow & recessed plinth + feet
    draw_grounded_shadow(c, x0, x1, 46, R["asphalt"][1], R["asphalt"][2])
    c.rect(x0 + 1, 44, x1 - 1, 45, R["kuro"][2])
    c.hline(x0 + 1, x1 - 1, 44, R["kuro"][1])
    c.rect(x0 + 2, 45, x0 + 4, 46, R["kuro"][0])
    c.rect(x1 - 4, 45, x1 - 2, 46, R["kuro"][0])

    # Crisp 6px horizontal top plane (y=2..7) + 1px front edge (y=8) + 1px eave shadow (y=9)
    c.hline(x0, x1, 1, out_l)
    c.rect(x0 + 1, 2, x1 - 1, 7, R["white"][4])
    c.rect(x0 + 1, 2, x1 - 4, 4, R["white"][5])
    c.hline(x0 + 2, x0 + 12, 2, R["white"][6])
    # Top hinge caps (left & right rear)
    c.rect(x0 + 1, 2, x0 + 3, 3, R["steel"][4])
    c.rect(x1 - 3, 2, x1 - 1, 3, R["steel"][3])
    c.set(x0 + 1, 2, R["steel"][5])
    # Front top highlight & eave shadow
    c.hline(x0 + 1, x1 - 1, 8, R["white"][6])
    c.hline(x1 - 5, x1 - 1, 8, R["white"][5])
    c.hline(x0 + 1, x1 - 1, 9, R["concrete"][2])

    # Vertical outer walls (strictly vertical from y=1..45)
    c.vline(x0, 1, 45, out_l)
    c.vline(x1, 1, 45, out_r)

    # Upper two Bespoke panels (y=10..25): Matte Pastel Cream & Warm Blush-Ivory
    # Left upper door (x=3..14): Warm Pastel Cream
    c.rect(3, 10, 14, 25, R["cream"][5])
    c.hline(3, 14, 10, R["cream"][6])
    c.vline(3, 10, 24, R["cream"][6])
    c.rect(4, 11, 8, 15, R["cream"][6])
    c.vline(13, 11, 25, R["cream"][4])
    c.hline(4, 13, 25, R["cream"][4])

    # Right upper door (x=16..27): Soft Pastel Kinari-Cream
    c.rect(16, 10, 27, 25, R["kinari"][5])
    c.hline(16, 26, 10, R["cream"][6])
    c.vline(17, 10, 23, R["cream"][6])
    c.rect(23, 14, 27, 25, R["kinari"][4])
    c.vline(27, 11, 25, R["kinari"][3])
    c.hline(17, 27, 25, R["kinari"][3])

    # Sleek smoked-glass mini LED temp pill on upper-right panel
    c.rect(20, 13, 22, 16, R["kuro"][1])
    c.set(21, 14, R["white"][6])
    c.set(21, 15, R["glass"][6])

    # Recessed horizontal finger-pocket handle channel (y=26..28)
    c.rect(3, 26, 27, 28, R["kuro"][2])
    c.hline(3, 27, 26, R["kuro"][0])
    c.hline(3, 27, 27, R["steel"][1])
    c.hline(3, 27, 28, R["steel"][3])

    # Lower two Bespoke panels (y=29..43): Matte Pastel Sage Green
    # Left lower door (x=3..14)
    c.rect(3, 29, 14, 43, R["midori"][6])
    c.hline(3, 13, 29, R["midori"][7])
    c.vline(3, 29, 42, R["midori"][7])
    c.rect(4, 30, 8, 34, R["midori"][7])
    c.vline(13, 30, 43, R["midori"][5])
    c.hline(4, 13, 43, R["midori"][5])

    # Right lower door (x=16..27)
    c.rect(16, 29, 27, 43, R["midori"][6])
    c.hline(17, 26, 29, R["midori"][7])
    c.vline(17, 29, 40, R["midori"][7])
    c.rect(22, 33, 27, 43, R["midori"][5])
    c.vline(27, 30, 43, R["midori"][4])
    c.hline(17, 27, 43, R["midori"][4])

    # Center vertical split & recessed vertical handle channels (x=14..16)
    c.vline(xm, 10, 43, R["kuro"][0])
    c.vline(14, 10, 25, R["concrete"][2])
    c.vline(16, 10, 25, R["concrete"][3])
    c.vline(14, 18, 25, R["kuro"][2])
    c.vline(16, 18, 25, R["steel"][2])
    c.vline(14, 29, 43, R["midori"][4])
    c.vline(16, 29, 43, R["midori"][5])
    c.vline(14, 29, 36, R["kuro"][2])
    c.vline(16, 29, 36, R["midori"][3])

    return c.save("mo2k-c02-fridge-bespoke-4d")


# ---------------------------------------------------------------------------
# 2. mo2k-c02-fridge-stainless-2d (2x3 -> 32x48)
# Brushed silver side-by-side fridge with ice/water dispenser alcove,
# cyan LED temp display, and clean 5px top
# ---------------------------------------------------------------------------
def gen_stainless_2d() -> Path:
    c = Canvas(2, 3)
    x0, x1 = 2, 28
    xs = 14  # Asymmetric side-by-side split: left freezer 3..13 (11px), right fridge 15..27 (13px)

    out_l = R["steel"][1]
    out_r = R["steel"][0]

    # Grounded shadow & vented dark toe-kick
    draw_grounded_shadow(c, x0, x1, 46, R["asphalt"][1], R["asphalt"][2])
    c.rect(x0 + 1, 44, x1 - 1, 45, R["steel"][1])
    for vx in range(5, 26, 3):
        c.set(vx, 45, R["kuro"][0])
        c.set(vx + 1, 45, R["kuro"][0])
    c.rect(x0 + 2, 45, x0 + 3, 46, R["kuro"][0])
    c.rect(x1 - 3, 45, x1 - 2, 46, R["kuro"][0])

    # Clean 5px top plane (y=3..7), rear outline y=2, front edge highlight y=8, eave shadow y=9
    c.hline(x0, x1, 2, out_l)
    c.rect(x0 + 1, 3, x1 - 1, 7, R["steel"][5])
    for y in range(3, 8):
        for x in range(x0 + 1, x1):
            if 7 <= x + y <= 13 or 19 <= x + y <= 22:
                c.set(x, y, R["steel"][6])
            elif x + y >= 29:
                c.set(x, y, R["steel"][4])
    c.rect(x0 + 1, 3, x0 + 3, 4, R["steel"][3])
    c.rect(x1 - 3, 3, x1 - 1, 4, R["steel"][3])
    c.hline(x0 + 1, x1 - 1, 8, R["coolwhite"][5])
    c.hline(x1 - 6, x1 - 1, 8, R["steel"][6])
    c.hline(x0 + 1, x1 - 1, 9, R["steel"][2])

    # Strictly vertical left/right walls
    c.vline(x0, 2, 45, out_l)
    c.vline(x1, 2, 45, out_r)

    # Front brushed stainless doors (y=10..43)
    for y in range(10, 44):
        for x in range(x0 + 1, x1):
            d = (x - 3) + (y - 10) * 0.65
            if d < 11:
                col = R["steel"][6]
            elif d < 15:
                col = R["coolwhite"][4] if (y % 2 == 0) else R["steel"][6]
            elif d < 25:
                col = R["steel"][5]
            elif d < 34:
                col = R["steel"][4]
            else:
                col = R["steel"][3]
            c.set(x, y, col)

    c.vline(3, 10, 42, R["coolwhite"][5])
    c.hline(3, 13, 10, R["coolwhite"][5])
    c.hline(15, 26, 10, R["steel"][6])
    c.vline(27, 11, 43, R["steel"][2])
    c.hline(3, 27, 43, R["steel"][2])

    # Center split seam
    c.vline(xs, 10, 43, R["steel"][0])
    c.vline(xs + 1, 10, 42, R["steel"][6])

    # Ice/Water Dispenser & Cyan LED Display on Left Freezer Door (x=4..10, y=15..29)
    c.box(4, 15, 10, 29, R["steel"][2], R["kuro"][1])
    c.rect(5, 16, 9, 19, R["glass"][0])
    c.set(5, 17, R["glass"][6])
    c.set(6, 17, R["glass"][5])
    c.set(8, 17, R["glass"][6])
    c.set(9, 17, R["glass"][5])
    c.hline(5, 9, 19, R["steel"][2])
    c.rect(5, 20, 9, 27, R["kuro"][0])
    c.vline(5, 20, 27, R["kuro"][1])
    c.rect(6, 20, 8, 21, R["steel"][3])
    c.vline(7, 22, 25, R["steel"][4])
    c.set(7, 22, R["glass"][5])
    c.hline(5, 9, 28, R["steel"][5])
    c.set(6, 28, R["steel"][2])
    c.set(8, 28, R["steel"][2])

    # Long vertical tubular chrome handles (x=12 on left door, x=16 on right door)
    for hx in (12, 16):
        c.set(hx, 15, R["steel"][2])
        c.set(hx, 36, R["steel"][2])
        c.vline(hx + 1, 15, 37, R["steel"][2])
        c.vline(hx, 14, 37, R["coolwhite"][5])
        c.vline(hx, 28, 37, R["steel"][6])

    # Subtle brand badge on right door
    c.hline(20, 23, 14, R["steel"][2])
    c.hline(20, 22, 13, R["coolwhite"][5])

    return c.save("mo2k-c02-fridge-stainless-2d")


# ---------------------------------------------------------------------------
# 3. mo2k-c02-fridge-retro-mint (2x3 -> 32x48)
# Rounded-corner 1950s retro mint-teal refrigerator with chrome bar handles
# and small magnetic notes
# ---------------------------------------------------------------------------
def gen_retro_mint() -> Path:
    c = Canvas(2, 3)
    x0, x1 = 3, 28  # Strictly vertical side silhouettes x=3 and x=28

    out_l = R["teal"][1]  # #144a50
    out_r = R["teal"][0]  # #0c2a34

    # Grounded shadow & retro chrome feet
    draw_grounded_shadow(c, x0, x1, 46, R["asphalt"][1], R["asphalt"][2])
    c.rect(x0 + 2, 44, x0 + 4, 45, R["steel"][4])
    c.set(x0 + 2, 44, R["coolwhite"][5])
    c.rect(x1 - 4, 44, x1 - 2, 45, R["steel"][3])
    c.set(x1 - 4, 44, R["steel"][5])
    c.rect(x0 + 5, 44, x1 - 5, 44, R["teal"][0])

    # Crisp 5px dome-edged top plane (y=3..7), rear outline y=2, highlight y=8, eave y=9
    c.hline(x0 + 1, x1 - 1, 2, out_l)
    c.rect(x0 + 1, 3, x1 - 1, 7, R["teal"][4])
    c.rect(x0 + 2, 3, x1 - 4, 5, R["teal"][5])
    c.hline(x0 + 3, x0 + 12, 4, R["coolwhite"][5])
    c.hline(x0 + 1, x1 - 1, 8, R["teal"][5])
    c.hline(x0 + 3, x0 + 14, 8, R["coolwhite"][5])
    c.hline(x0 + 1, x1 - 1, 9, R["teal"][2])

    # Strictly vertical continuous outer side walls (y=3..43)
    c.vline(x0, 3, 43, out_l)
    c.vline(x1, 3, 43, out_r)
    c.hline(x0 + 1, x1 - 1, 43, out_r)

    # Glossy curved mint-teal enamel body (y=10..42)
    for y in range(10, 43):
        for x in range(x0 + 1, x1):
            if x == x0 + 1:
                col = R["teal"][5]
            elif x in (x0 + 2, x0 + 3):
                col = R["coolwhite"][5] if (11 <= y <= 19 or 24 <= y <= 37) and x == x0 + 2 else R["teal"][5]
            elif x <= x1 - 5:
                col = R["teal"][4]
            elif x <= x1 - 3:
                col = R["teal"][3]
            else:
                col = R["teal"][2]
            c.set(x, y, col)

    # Upper freezer door division seam (y=21..22)
    c.hline(x0 + 1, x1 - 1, 21, R["teal"][1])
    c.hline(x0 + 2, x1 - 3, 22, R["teal"][5])

    # Internalized vintage chrome hinge accents inside x1-1 (keeping x1 unbroken!)
    for hy in (12, 19, 25, 40):
        c.set(x1 - 1, hy, R["coolwhite"][5])
        c.set(x1 - 1, hy + 1, R["steel"][4])

    # Centered 1950s Chrome Emblem Script on upper door (x=12..19, y=13..14)
    for lx in (12, 14, 16, 17, 19):
        c.set(lx, 13, R["coolwhite"][5])
        c.set(lx, 14, R["teal"][2])
    c.set(13, 13, R["steel"][5])
    c.set(18, 13, R["steel"][5])

    # Sculpted 1950s Chrome Lever Handles
    # Upper freezer handle (x=7..12, y=17..18)
    c.hline(7, 12, 18, R["teal"][2])
    c.hline(7, 12, 17, R["coolwhite"][5])
    c.rect(7, 16, 8, 17, R["steel"][5])
    c.set(7, 16, R["coolwhite"][5])
    # Lower main door handle (x=7..13, y=26..27)
    c.hline(7, 13, 27, R["teal"][2])
    c.hline(7, 13, 26, R["coolwhite"][5])
    c.rect(7, 25, 8, 26, R["steel"][5])
    c.set(7, 25, R["coolwhite"][5])

    # Small magnetic notes & postcard on lower door
    # 1) Yellow memo note (x=18..21, y=26..29) with red button magnet
    c.rect(18, 26, 21, 29, R["yellow"][5])
    c.hline(18, 21, 29, R["yellow"][4])
    c.hline(19, 20, 28, R["cream"][2])
    c.set(19, 26, R["red"][3])
    c.set(20, 26, R["red"][4])
    c.vline(22, 27, 29, R["teal"][2])

    # 2) Mini white postcard (x=15..18, y=32..36) with orange magnet
    c.rect(15, 32, 18, 36, R["white"][6])
    c.rect(16, 33, 17, 34, R["blue"][4])
    c.hline(16, 17, 35, R["pink"][4])
    c.set(16, 32, R["orange"][4])
    c.vline(19, 33, 36, R["teal"][2])

    return c.save("mo2k-c02-fridge-retro-mint")


# ---------------------------------------------------------------------------
# 4. mo2k-c02-fridge-single-sm (1x2 -> 16x32)
# Compact matte-white 2-door studio apartment refrigerator with colorful
# magnets and top microwave space
# ---------------------------------------------------------------------------
def gen_single_sm() -> Path:
    c = Canvas(1, 2)
    x0, x1 = 1, 14  # Strictly vertical walls x=1 and x=14

    out_l = R["coolwhite"][0]  # #5c6480
    out_r = R["steel"][1]      # #30303f

    # Grounded shadow & feet
    draw_grounded_shadow(c, x0, x1, 30, R["asphalt"][1], R["asphalt"][2])
    c.rect(x0 + 1, 29, x0 + 2, 30, R["kuro"][1])
    c.rect(x1 - 2, 29, x1 - 1, 30, R["kuro"][1])

    # Crisp 5px horizontal top plane with recessed microwave space tray (y=2..6)
    c.hline(x0, x1, 1, out_l)
    c.rect(x0 + 1, 2, x1 - 1, 6, R["white"][5])
    c.rect(3, 3, 12, 5, R["coolwhite"][3])
    c.hline(3, 12, 3, R["coolwhite"][2])
    c.hline(4, 11, 5, R["coolwhite"][4])
    # 1px front edge highlight (y=7) + 1px eave shadow (y=8)
    c.hline(x0 + 1, x1 - 1, 7, R["white"][6])
    c.hline(x0 + 1, x1 - 1, 8, R["coolwhite"][1])

    # Strictly vertical side walls
    c.vline(x0, 1, 29, out_l)
    c.vline(x1, 1, 29, out_r)
    c.hline(x0 + 1, x1 - 1, 29, out_r)

    # Upper compact freezer door (y=9..15)
    c.rect(x0 + 1, 9, x1 - 1, 15, R["white"][5])
    c.vline(x0 + 1, 9, 15, R["white"][6])
    c.hline(x0 + 1, x1 - 2, 9, R["white"][6])
    c.vline(x1 - 1, 9, 15, R["coolwhite"][3])
    # Cute pink magnet + tiny cream memo on freezer
    c.rect(9, 11, 11, 13, R["cream"][6])
    c.set(10, 11, R["pink"][3])

    # Clean full-width horizontal recessed handle channel between doors (y=16..17)
    c.hline(x0 + 1, x1 - 1, 16, R["steel"][1])
    c.hline(x0 + 1, x1 - 1, 17, R["coolwhite"][2])
    c.hline(3, 9, 16, R["kuro"][1])
    c.hline(3, 9, 17, R["coolwhite"][1])

    # Lower studio fridge door (y=18..28)
    c.rect(x0 + 1, 18, x1 - 1, 28, R["white"][5])
    c.hline(x0 + 1, x1 - 2, 18, R["white"][6])
    c.vline(x0 + 1, 18, 28, R["white"][6])
    c.vline(x1 - 1, 18, 28, R["coolwhite"][3])
    c.hline(x0 + 2, x1 - 1, 28, R["coolwhite"][3])

    # Colorful magnets on lower door
    c.rect(4, 20, 6, 22, R["yellow"][5])
    c.set(5, 20, R["red"][3])
    c.rect(9, 22, 11, 25, R["coolwhite"][5])
    c.hline(9, 10, 24, R["coolwhite"][2])
    c.set(10, 22, R["blue"][3])
    c.set(5, 25, R["green"][3])

    return c.save("mo2k-c02-fridge-single-sm")


# ---------------------------------------------------------------------------
# 5. mo2k-c02-fridge-kimchi-stand (2x3 -> 32x48)
# Sleek metallic-champagne Korean 3-zone standing kimchi refrigerator with
# bottom drawers and crisp status bar
# ---------------------------------------------------------------------------
def gen_kimchi_stand() -> Path:
    c = Canvas(2, 3)
    x0, x1 = 2, 28
    xm = 15

    out_l = R["cream"][0]   # #5e4f5c
    out_r = R["stone"][0]   # #2b203f

    # Grounded shadow & plinth
    draw_grounded_shadow(c, x0, x1, 46, R["asphalt"][1], R["asphalt"][2])
    c.rect(x0 + 1, 44, x1 - 1, 45, R["stone"][1])
    c.rect(x0 + 2, 45, x0 + 4, 46, R["kuro"][0])
    c.rect(x1 - 4, 45, x1 - 2, 46, R["kuro"][0])

    # Crisp 6px metallic-champagne top plane (y=2..7), highlight y=8, eave y=9
    c.hline(x0, x1, 1, out_l)
    c.rect(x0 + 1, 2, x1 - 1, 7, R["cream"][4])
    for y in range(2, 8):
        for x in range(x0 + 1, x1):
            if 7 <= x + y <= 14:
                c.set(x, y, R["cream"][5])
            elif x + y >= 28:
                c.set(x, y, R["kinari"][3])
    c.rect(x0 + 1, 2, x0 + 3, 3, R["stone"][3])
    c.rect(x1 - 3, 2, x1 - 1, 3, R["stone"][2])
    c.hline(x0 + 1, x1 - 1, 8, R["cream"][6])
    c.hline(x1 - 5, x1 - 1, 8, R["cream"][5])
    c.hline(x0 + 1, x1 - 1, 9, R["cream"][1])

    # Strictly vertical walls
    c.vline(x0, 1, 45, out_l)
    c.vline(x1, 1, 45, out_r)

    def fill_champagne_zone(ya: int, yb: int) -> None:
        for y in range(ya, yb + 1):
            for x in range(x0 + 1, x1):
                v = (x - 3) * 0.8 + (y - ya) * 0.55
                if v < 5.5:
                    col = R["cream"][5]
                elif v < 9.5:
                    col = R["cream"][6]
                elif v < 15.5:
                    col = R["kinari"][4]
                elif v < 20.5:
                    col = R["cream"][4]
                else:
                    col = R["cream"][3]
                c.set(x, y, col)
        c.hline(x0 + 1, x1 - 2, ya, R["cream"][6])
        c.vline(x0 + 1, ya, yb - 1, R["cream"][6])
        c.vline(x1 - 1, ya + 1, yb, R["cream"][2])
        c.hline(x0 + 2, x1 - 1, yb, R["cream"][2])

    # Zone 1: Upper standing double doors (y=10..24) with uninterrupted center split
    fill_champagne_zone(10, 24)
    c.vline(xm, 10, 24, out_l)
    c.vline(xm - 1, 11, 24, R["cream"][3])
    c.vline(xm + 1, 10, 23, R["cream"][6])

    # Flush vertical dark-glass touch fermentation status bar on left upper door (x=10..12, y=12..21)
    c.rect(10, 12, 12, 21, R["kuro"][0])
    c.vline(13, 12, 21, R["cream"][5])
    c.set(11, 13, R["orange"][5])  # 익힘 (ferment) amber LED
    c.set(11, 15, R["green"][5])   # 맛지킴 (fresh kimchi) green LED
    c.set(11, 17, R["glass"][6])   # 냉동/쌀 (chill) cyan LED
    c.set(11, 19, R["white"][6])   # lock/mode white dot

    # Recessed handle channel 1 (y=25..26) above Middle Kimchi Drawer
    c.hline(x0 + 1, x1 - 1, 25, R["stone"][0])
    c.hline(x0 + 1, x1 - 1, 26, R["cream"][1])
    c.hline(7, 23, 25, R["kuro"][0])
    c.hline(7, 23, 26, R["stone"][2])

    # Zone 2: Middle Pull-out Kimchi Drawer (y=27..34)
    fill_champagne_zone(27, 34)
    c.hline(7, 23, 27, R["cream"][6])

    # Recessed handle channel 2 (y=35..36) above Bottom Drawer
    c.hline(x0 + 1, x1 - 1, 35, R["stone"][0])
    c.hline(x0 + 1, x1 - 1, 36, R["cream"][1])
    c.hline(7, 23, 35, R["kuro"][0])
    c.hline(7, 23, 36, R["stone"][2])

    # Zone 3: Bottom Pull-out Kimchi Drawer (y=37..43)
    fill_champagne_zone(37, 43)
    c.hline(7, 23, 37, R["cream"][6])

    return c.save("mo2k-c02-fridge-kimchi-stand")


# ---------------------------------------------------------------------------
# 6. mo2k-c02-fridge-kimchi-lid (2x2 -> 32x32)
# Classic Korean top-opening dual-lid kimchi freezer chest with bright 7px top
# lids and control strip
# ---------------------------------------------------------------------------
def gen_kimchi_lid() -> Path:
    c = Canvas(2, 2)
    x0, x1 = 2, 29

    out_l = R["kinari"][0]     # #6e5a6a
    out_r = R["concrete"][0]   # #3a3452

    # Grounded shadow & feet
    draw_grounded_shadow(c, x0, x1, 30, R["asphalt"][1], R["asphalt"][2])
    c.rect(x0 + 2, 29, x0 + 4, 30, R["kuro"][1])
    c.rect(x1 - 4, 29, x1 - 2, 30, R["kuro"][1])

    # Bright 7px top dual lids (y=3..9 = 7px flat lid plane!), unbroken rear outline y=2
    c.hline(x0, x1, 2, out_l)
    c.rect(3, 3, 14, 9, R["white"][5])
    c.rect(17, 3, 28, 9, R["white"][5])
    c.rect(15, 3, 16, 10, R["coolwhite"][3])
    c.vline(15, 3, 10, R["coolwhite"][1])

    for lx0, lx1 in ((3, 14), (17, 28)):
        c.rect(lx0, 3, lx1 - 2, 5, R["white"][6])
        c.box(lx0 + 1, 4, lx1 - 1, 8, R["white"][4])
        # Rear hinge caps cleanly at y=3 inside top plane (keeping y=2 outline unbroken!)
        c.rect(lx0 + 2, 3, lx0 + 4, 3, R["coolwhite"][2])
        c.rect(lx1 - 4, 3, lx1 - 2, 3, R["coolwhite"][2])
        # Front recessed lift handle pocket on lid top
        c.rect(lx0 + 3, 8, lx1 - 3, 9, R["coolwhite"][2])
        c.hline(lx0 + 3, lx1 - 3, 9, R["white"][4])

    # 1px crisp front lid edge highlight (y=10) + 1px lid overhang eave shadow (y=11)
    c.hline(3, 14, 10, R["white"][6])
    c.hline(17, 28, 10, R["white"][6])
    c.hline(x0 + 1, x1 - 1, 11, R["kinari"][1])

    # Strictly vertical left/right walls (y=2..29)
    c.vline(x0, 2, 29, out_l)
    c.vline(x1, 2, 29, out_r)
    c.hline(x0 + 1, x1 - 1, 29, out_r)

    # Front chest body (y=12..28): Pearl-white upper + warm champagne Korean accent band
    c.rect(x0 + 1, 12, x1 - 1, 28, R["white"][5])
    c.vline(x0 + 1, 12, 28, R["white"][6])
    c.vline(x1 - 1, 12, 28, R["kinari"][2])
    c.hline(x0 + 2, x1 - 1, 28, R["kinari"][2])

    # Warm champagne/blush decorative waist band (y=19..25)
    c.rect(x0 + 2, 20, x1 - 2, 25, R["kinari"][5])
    c.hline(x0 + 2, x1 - 2, 19, R["kinari"][3])
    c.hline(x0 + 2, x1 - 2, 26, R["white"][6])
    for mx in (7, 13, 18, 24):
        c.set(mx, 22, R["pink"][4])
        c.set(mx + 1, 23, R["kinari"][3])

    # Crisp horizontal control strip on upper front fascia (x=6..25, y=13..16)
    c.box(6, 13, 25, 16, R["concrete"][1], R["kuro"][1])
    c.set(8, 14, R["red"][4])
    c.set(10, 14, R["orange"][4])
    c.set(12, 14, R["green"][4])
    c.hline(8, 13, 15, R["steel"][4])
    c.vline(15, 14, 15, R["steel"][2])
    c.vline(16, 14, 15, R["steel"][2])
    c.set(18, 14, R["red"][4])
    c.set(20, 14, R["glass"][5])
    c.set(22, 14, R["green"][4])
    c.hline(18, 23, 15, R["steel"][4])

    return c.save("mo2k-c02-fridge-kimchi-lid")


# ---------------------------------------------------------------------------
# 7. mo2k-c02-fridge-mini-bar (1x1 -> 16x16)
# Glossy crimson mini cube fridge with clean 4px top, chrome handle,
# and small drink can resting on top
# ---------------------------------------------------------------------------
def gen_mini_bar() -> Path:
    c = Canvas(1, 1)
    x0, x1 = 2, 13  # 12px wide cube, strictly vertical left/right walls x=2 and x=13

    out_l = R["red"][0]    # #3a1030
    out_r = R["maple"][0]  # #2c1024

    # Grounded base shadow & tiny rubber feet
    c.hline(x0 + 1, x1 + 1, 15, R["asphalt"][1])
    c.set(x0 + 1, 14, R["kuro"][1])
    c.set(x1 - 1, 14, R["kuro"][1])

    # Clean 4px crimson horizontal top plane (y=3..6), rear outline y=2, highlight y=7, eave y=8
    c.hline(x0, x1, 2, out_l)
    c.rect(x0 + 1, 3, x1 - 1, 6, R["red"][3])
    c.rect(x0 + 1, 3, x0 + 6, 5, R["red"][4])
    c.hline(x0 + 1, x0 + 4, 3, R["red"][5])

    # 1px crisp front edge highlight (y=7) + 1px eave shadow (y=8)
    c.hline(x0 + 1, x1 - 1, 7, R["red"][5])
    c.set(x0 + 1, 7, R["white"][6])
    c.hline(x0 + 1, x1 - 1, 8, R["red"][1])

    # Strictly vertical left/right walls (y=2..14)
    c.vline(x0, 2, 14, out_l)
    c.vline(x1, 2, 14, out_r)
    c.hline(x0 + 1, x1 - 1, 14, out_r)

    # Glossy crimson front door (y=9..13)
    c.rect(x0 + 1, 9, x1 - 1, 13, R["red"][3])
    c.vline(x0 + 1, 9, 13, R["red"][4])
    c.hline(x0 + 1, x0 + 6, 9, R["red"][4])
    c.set(x0 + 2, 10, R["red"][5])
    c.vline(x1 - 1, 9, 13, R["red"][2])
    c.hline(x0 + 2, x1 - 1, 13, R["red"][2])

    # Crisp vertical chrome latch handle on right side of door (x=10..11, y=10..12)
    c.vline(11, 10, 12, R["red"][1])
    c.vline(10, 10, 12, R["coolwhite"][5])
    c.set(10, 12, R["steel"][5])

    # Small chilled cyan-blue soda can resting on top right (x=9..11, y=0..5), leaving x=3..8 4px top clear
    c.vline(12, 4, 5, R["red"][1])        # tiny cast shadow on fridge top
    c.hline(9, 11, 0, R["steel"][1])      # crisp dark top rim
    c.hline(9, 11, 1, R["coolwhite"][5])  # silver pull-tab top
    c.set(11, 1, R["steel"][4])           # right silver rim shade
    c.rect(9, 2, 11, 4, R["blue"][4])     # blue soda body
    c.vline(9, 2, 4, R["blue"][5])        # left highlight
    c.vline(11, 2, 4, R["blue"][1])       # right dark cylinder outline/shade
    c.set(10, 3, R["white"][6])           # label stripe
    c.hline(9, 11, 5, R["blue"][0])       # can base contact

    return c.save("mo2k-c02-fridge-mini-bar")


# ---------------------------------------------------------------------------
# 8. mo2k-c02-freezer-chest-home (2x2 -> 32x32)
# Clean white deep-freeze horizontal chest freezer with hinged 7px top lid
# and front lock dial
# ---------------------------------------------------------------------------
def gen_freezer_chest_home() -> Path:
    c = Canvas(2, 2)
    x0, x1 = 1, 30  # Wide heavy-duty 30px single-lid chest freezer, strictly vertical x=1 and x=30

    out_l = R["coolwhite"][0]  # #5c6480
    out_r = R["tile"][0]       # #1e2440

    # Grounded shadow & heavy corner feet
    draw_grounded_shadow(c, x0, x1, 30, R["asphalt"][1], R["asphalt"][2])
    c.rect(x0 + 2, 29, x0 + 4, 30, R["steel"][1])
    c.rect(x1 - 4, 29, x1 - 2, 30, R["steel"][1])

    # Hinged single 7px horizontal top lid (y=3..9 = 7px!), rear outline y=2, highlight y=10, eave y=11
    c.hline(x0, x1, 2, out_l)
    c.rect(x0 + 1, 3, x1 - 1, 9, R["coolwhite"][4])
    c.rect(x0 + 1, 3, x1 - 5, 6, R["coolwhite"][5])
    c.hline(x0 + 2, x0 + 16, 3, R["white"][6])
    for hx in (5, 23):
        c.rect(hx, 3, hx + 3, 4, R["coolwhite"][2])
        c.set(hx + 1, 3, R["white"][6])
    # Stamped structural stiffening ribs on wide single lid
    c.hline(4, 27, 5, R["coolwhite"][3])
    c.hline(4, 27, 6, R["white"][6])
    c.hline(4, 27, 7, R["coolwhite"][3])
    c.hline(4, 27, 8, R["coolwhite"][5])

    # 1px crisp front lid edge highlight (y=10) + 1px lid gasket/eave shadow (y=11)
    c.hline(x0 + 1, x1 - 1, 10, R["white"][6])
    c.hline(x1 - 5, x1 - 1, 10, R["coolwhite"][5])
    c.hline(x0 + 1, x1 - 1, 11, R["coolwhite"][1])
    c.hline(x0 + 1, x1 - 1, 12, R["coolwhite"][2])

    # Strictly vertical left/right walls (y=2..29)
    c.vline(x0, 2, 29, out_l)
    c.vline(x1, 2, 29, out_r)
    c.hline(x0 + 1, x1 - 1, 29, out_r)

    # Integrated front grab handle with safety key lock overlapping lid lip (x=12..19, y=9..12)
    c.box(12, 9, 19, 12, R["coolwhite"][0], R["coolwhite"][5])
    c.hline(13, 18, 10, R["white"][6])
    c.set(15, 11, R["steel"][1])
    c.set(16, 11, R["steel"][3])

    # Lower crisp arctic-white chest cabinet (y=13..28)
    for y in range(13, 29):
        for x in range(x0 + 1, x1):
            if x == x0 + 1:
                col = R["white"][6]
            elif x <= 18 and y <= 21:
                col = R["coolwhite"][5]
            elif x >= x1 - 2 or y == 28:
                col = R["coolwhite"][3]
            else:
                col = R["coolwhite"][4]
            c.set(x, y, col)

    # Left lower compressor ventilation louvers (x=4..9, y=23..26)
    for ly in (23, 25):
        c.hline(4, 9, ly, R["coolwhite"][1])
        c.hline(4, 9, ly + 1, R["coolwhite"][5])

    # Front bottom-right thermostat lock dial & power/freeze LEDs (x=21..27, y=22..26)
    c.box(21, 22, 27, 26, R["coolwhite"][1], R["steel"][2])
    c.rect(24, 23, 26, 25, R["coolwhite"][5])
    c.set(25, 24, R["steel"][1])
    c.set(25, 23, R["white"][6])
    c.set(22, 23, R["green"][4])
    c.set(22, 25, R["orange"][4])

    return c.save("mo2k-c02-freezer-chest-home")


# ---------------------------------------------------------------------------
# 9. mo2k-c02-fridge-french-wood (2x3 -> 32x48)
# Integrated warm-oak paneled built-in kitchen refrigerator with brass handles
# and upper cabinet transoms
# ---------------------------------------------------------------------------
def gen_french_wood() -> Path:
    c = Canvas(2, 3)
    x0, x1 = 2, 28
    xm = 15

    out_l = R["wood"][1]      # #33202a
    out_r = R["darkwood"][1]  # #22141c

    # Grounded shadow & recessed dark-wood plinth
    draw_grounded_shadow(c, x0, x1, 46, R["asphalt"][1], R["asphalt"][2])
    c.rect(x0 + 1, 44, x1 - 1, 45, R["darkwood"][2])
    c.hline(x0 + 1, x1 - 1, 44, R["darkwood"][0])

    # Crisp 5px warm-oak planked top plane (y=2..6), rear outline y=1, cornice highlight y=7, eave y=8
    c.hline(x0, x1, 1, out_l)
    for y in range(2, 7):
        for x in range(x0 + 1, x1):
            col = R["cedar"][5] if (y in (2, 5) and x < 23) else R["cedar"][4]
            if y == 4:
                col = R["cedar"][3]  # horizontal board seam on top
            elif (x // 4 + y) % 5 == 0:
                col = R["cedar"][3]
            c.set(x, y, col)
    c.hline(x0 + 1, x1 - 1, 7, R["cedar"][6])
    c.hline(x1 - 5, x1 - 1, 7, R["cedar"][5])
    c.hline(x0 + 1, x1 - 1, 8, R["wood"][1])

    # Strictly vertical cabinet gable walls (y=1..45)
    c.vline(x0, 1, 45, out_l)
    c.vline(x1, 1, 45, out_r)

    def draw_shaker_panel(px0: int, py0: int, px1: int, py1: int, *, horizontal_grain: bool = False) -> None:
        # Outer stile/rail oak frame
        for y in range(py0, py1 + 1):
            for x in range(px0, px1 + 1):
                c.set(x, y, R["cedar"][4])
        c.hline(px0, px1 - 1, py0, R["cedar"][5])
        c.vline(px0, py0, py1 - 1, R["cedar"][5])
        c.hline(px0 + 1, px1, py1, R["wood"][3])
        c.vline(px1, py0 + 1, py1, R["wood"][3])

        if px1 - px0 >= 5 and py1 - py0 >= 4:
            ix0, iy0, ix1, iy1 = px0 + 2, py0 + 2, px1 - 2, py1 - 2
            for y in range(iy0, iy1 + 1):
                for x in range(ix0, ix1 + 1):
                    if horizontal_grain:
                        streak = ((x // 3) + y * 2) % 5
                    else:
                        streak = (x * 3 + (y // 3)) % 7
                    if streak == 0:
                        col = R["wood"][4]
                    elif streak in (2, 5) and x < 20:
                        col = R["cedar"][4]
                    else:
                        col = R["cedar"][3]
                    c.set(x, y, col)
            # Crisp recessed Shaker bevel (top/left inner shadow, bottom/right highlight)
            c.hline(ix0, ix1, iy0, R["wood"][2])
            c.vline(ix0, iy0, iy1, R["wood"][2])
            c.hline(ix0 + 1, ix1, iy1, R["cedar"][5])
            c.vline(ix1, iy0 + 1, iy1, R["cedar"][5])

    # 1) Upper Cabinet Transoms (y=9..15): Twin Shaker transom doors
    draw_shaker_panel(3, 9, 14, 15, horizontal_grain=True)
    draw_shaker_panel(16, 9, 27, 15, horizontal_grain=True)
    c.vline(xm, 9, 15, out_l)
    # Small round brass knobs on transoms
    c.set(13, 13, R["yellow"][5])
    c.set(13, 14, R["yellow"][2])
    c.set(17, 13, R["yellow"][5])
    c.set(17, 14, R["yellow"][2])

    # Horizontal cabinet rail divider (y=16..17)
    c.hline(3, 27, 16, out_l)
    c.hline(3, 27, 17, R["cedar"][5])

    # 2) Main Built-in French Refrigerator Doors (y=18..34) with vertical oak grain
    draw_shaker_panel(3, 18, 14, 34, horizontal_grain=False)
    draw_shaker_panel(16, 18, 27, 34, horizontal_grain=False)
    c.vline(xm, 18, 34, out_l)

    # Vertical polished brass pulls on main French doors (x=13 and x=17, y=22..31)
    for bx in (13, 17):
        c.vline(bx + 1, 23, 31, R["wood"][1])
        c.vline(bx, 22, 31, R["yellow"][4])
        c.set(bx, 22, R["yellow"][5])
        c.set(bx, 23, R["yellow"][5])
        c.set(bx, 31, R["yellow"][2])

    # Horizontal freezer drawer seam (y=35)
    c.hline(3, 27, 35, out_l)

    # 3) Lower Integrated Freezer Drawer (y=36..43) with horizontal oak grain
    draw_shaker_panel(3, 36, 27, 43, horizontal_grain=True)
    # Horizontal polished brass bar pull (x=11..19, y=39)
    c.hline(11, 19, 40, R["wood"][1])
    c.hline(11, 19, 39, R["yellow"][4])
    c.hline(12, 16, 39, R["yellow"][5])
    c.set(11, 39, R["yellow"][3])
    c.set(19, 39, R["yellow"][2])

    return c.save("mo2k-c02-fridge-french-wood")


# ---------------------------------------------------------------------------
# 10. mo2k-c02-water-purifier-std (1x2 -> 16x32)
# Modern slim silver-and-white tankless hot/cold water purifier with
# stainless drip tray and red/blue tap LEDs
# ---------------------------------------------------------------------------
def gen_water_purifier_std() -> Path:
    c = Canvas(1, 2)
    x0, x1 = 2, 13  # Slim 12px standing column, strictly vertical x=2 and x=13

    out_l = R["coolwhite"][0]  # #5c6480
    out_r = R["steel"][0]      # #1c1c2c

    # Grounded shadow & dark steel plinth
    draw_grounded_shadow(c, x0, x1, 30, R["asphalt"][1], R["asphalt"][2])
    c.hline(x0 + 1, x1 - 1, 29, R["steel"][1])

    # Crisp 5px horizontal top plane (y=2..6), rear outline y=1, highlight y=7, eave y=8
    c.hline(x0, x1, 1, out_l)
    c.rect(x0 + 1, 2, x1 - 1, 6, R["coolwhite"][4])
    c.rect(x0 + 1, 2, x1 - 3, 4, R["coolwhite"][5])
    c.hline(x0 + 2, x1 - 2, 3, R["coolwhite"][3])
    c.hline(x0 + 1, x1 - 1, 7, R["white"][6])
    c.hline(x0 + 1, x1 - 1, 8, R["steel"][2])

    # Strictly vertical left/right walls (y=1..29)
    c.vline(x0, 1, 29, out_l)
    c.vline(x1, 1, 29, out_r)

    # Upper sleek dark touch control fascia (y=9..11) with Red/White/Blue tap LEDs
    c.rect(x0 + 1, 9, x1 - 1, 11, R["kuro"][1])
    c.hline(x0 + 1, x1 - 1, 11, R["steel"][2])
    c.set(4, 10, R["red"][4])
    c.set(5, 10, R["red"][5])
    c.set(7, 10, R["white"][6])
    c.set(10, 10, R["glass"][5])
    c.set(11, 10, R["blue"][4])

    # Dispensing niche (y=12..19) framed by crisp white side cheeks (x=3 and x=12)
    c.vline(3, 12, 19, R["white"][6])
    c.vline(12, 12, 19, R["coolwhite"][3])
    c.rect(4, 12, 11, 17, R["kuro"][0])
    c.rect(5, 13, 10, 17, R["steel"][1])

    # Dual hot/cold chrome spouts descending at y=12..13
    c.set(5, 12, R["red"][3])
    c.set(5, 13, R["coolwhite"][5])
    c.set(10, 12, R["blue"][4])
    c.set(10, 13, R["coolwhite"][5])
    c.set(10, 15, R["glass"][6])

    # Brushed stainless drip tray & slotted grate (x=3..12, y=18..19)
    c.hline(3, 12, 18, R["coolwhite"][5])
    for gx in (4, 6, 8, 10):
        c.set(gx, 18, R["steel"][2])
    c.hline(3, 12, 19, R["steel"][4])
    c.set(3, 19, R["steel"][6])

    # Lower silver-and-white cabinet panel (y=20..28)
    for y in range(20, 29):
        for x in range(x0 + 1, x1):
            if x == 3:
                col = R["white"][6]
            elif x <= 9:
                col = R["white"][5]
            elif x == 10:
                col = R["coolwhite"][4]
            else:
                col = R["coolwhite"][3]
            c.set(x, y, col)
    c.hline(3, 12, 20, R["coolwhite"][2])
    c.hline(6, 9, 22, R["steel"][4])
    c.rect(3, 27, 12, 28, R["steel"][5])
    c.set(3, 27, R["coolwhite"][5])
    c.set(12, 27, R["steel"][3])
    c.set(12, 28, R["steel"][3])

    return c.save("mo2k-c02-water-purifier-std")


def build_preview_4x(paths: list[Path]) -> Path:
    """Render crisp 4x nearest-neighbor preview sheet for visual inspection."""
    cols = 5
    rows = 2
    cell_w, cell_h = 168, 236
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (34, 38, 48, 255))
    draw = ImageDraw.Draw(sheet)
    for idx, p in enumerate(paths):
        col, row = idx % cols, idx // cols
        x0, y0 = col * cell_w, row * cell_h
        draw.rectangle(
            [x0 + 5, y0 + 22, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(48, 54, 68, 255),
            outline=(78, 86, 106, 255),
        )
        im = Image.open(p).convert("RGBA")
        short = p.stem.replace("mo2k-c02-", "")
        draw.text((x0 + 7, y0 + 5), f"{idx + 1}. {short}", fill=(235, 240, 250, 255))
        scaled = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = x0 + (cell_w - scaled.width) // 2
        py = y0 + 24 + ((cell_h - 32) - scaled.height) // 2
        sheet.alpha_composite(scaled, (px, py))
    out = BATCH_DIR / "preview_4x.png"
    sheet.save(out)
    return out


def main() -> None:
    paths = [
        gen_bespoke_4d(),
        gen_stainless_2d(),
        gen_retro_mint(),
        gen_single_sm(),
        gen_kimchi_stand(),
        gen_kimchi_lid(),
        gen_mini_bar(),
        gen_freezer_chest_home(),
        gen_french_wood(),
        gen_water_purifier_std(),
    ]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites and {preview}")


if __name__ == "__main__":
    main()
