#!/usr/bin/env python3
"""Worker W15 — `hunter-gate` Guild Towers & Korean Signage Buildings (10 pieces).

Produces crisp 16px-grid 3/4 top-down Korean modern hunter-raid district buildings,
armored guild SUV (`car-side` 4x2), boulevard ginkgo tree (`tree-boulevard` 3x4),
rank-board LED kiosk (3x3), and alloy raid supply pallet (3x2), locked strictly to
`fable-city.json` (`pv=0`, `av=0`, `pure_black=0`).
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, c, verify_and_publish  # noqa: E402

# ---------------------------------------------------------------------------
# Crisp 9x11 Korean Pixel Font (1px air gaps guaranteed; zero stroke merging)
# ---------------------------------------------------------------------------
GLYPHS_9X11: dict[str, tuple[str, ...]] = {
    "헌": (
        "..##...##",
        "#####..##",
        ".......##",
        ".###.####",
        ".#.#...##",
        ".###...##",
        ".......##",
        ".##......",
        ".##......",
        ".##......",
        ".#######.",
    ),
    "터": (
        "#####..##",
        "##.....##",
        "##.....##",
        "####...##",
        "##...####",
        "##.....##",
        "##.....##",
        "#####..##",
        ".......##",
        ".......##",
        ".......##",
    ),
    "협": (
        "..##...##",
        "#####..##",
        ".....####",
        ".###...##",
        ".#.#.####",
        ".###...##",
        ".........",
        ".#.....#.",
        ".#######.",
        ".#.....#.",
        ".#######.",
    ),
    "회": (
        "..##...##",
        "#####..##",
        ".......##",
        ".####..##",
        ".#..#..##",
        ".####..##",
        ".......##",
        "..##...##",
        "######.##",
        ".......##",
        ".......##",
    ),
    "성": (
        "..#....##",
        ".#.#...##",
        "#..#.####",
        "#...#..##",
        ".......##",
        ".......##",
        "..#####..",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        "..#####..",
    ),
    "진": (
        "#####..##",
        "..##...##",
        ".#..#..##",
        "#...#..##",
        "#...#..##",
        ".......##",
        ".........",
        ".##......",
        ".##......",
        ".##......",
        ".#######.",
    ),
    "길": (
        "#####..##",
        "...##..##",
        "...##..##",
        "..##...##",
        ".##....##",
        ".......##",
        ".#######.",
        "......##.",
        ".#######.",
        ".##......",
        ".#######.",
    ),
    "드": (
        ".#######.",
        ".##......",
        ".##......",
        ".##......",
        ".##......",
        ".#######.",
        ".........",
        ".........",
        ".........",
        "#########",
        ".........",
    ),
    "마": (
        "####.##..",
        "#..#.##..",
        "#..#.##..",
        "#..#.##..",
        "#..#.####",
        "#..#.##..",
        "#..#.##..",
        "#..#.##..",
        "####.##..",
        ".....##..",
        ".....##..",
    ),
    "석": (
        "..#....##",
        ".#.#...##",
        "#..#.####",
        "#...#..##",
        ".......##",
        ".......##",
        ".#######.",
        "......##.",
        "......##.",
        "......##.",
        "......##.",
    ),
    "거": (
        "####...##",
        "..##...##",
        "..##...##",
        "..##.####",
        "..##...##",
        ".##....##",
        ".##....##",
        "##.....##",
        ".......##",
        ".......##",
        ".......##",
    ),
    "래": (
        "####.#.##",
        "...#.#.##",
        "...#.#.##",
        "####.####",
        "#....#.##",
        "#....#.##",
        "#....#.##",
        "####.#.##",
        ".....#.##",
        ".....#.##",
        ".....#.##",
    ),
    "소": (
        "....#....",
        "...###...",
        "..##.##..",
        ".##...##.",
        "##.....##",
        ".........",
        "....##...",
        "....##...",
        "....##...",
        "#########",
        ".........",
    ),
    "각": (
        "####.##..",
        "..##.##..",
        "..#.#####",
        ".##..##..",
        "##...##..",
        ".....##..",
        ".........",
        ".#######.",
        "......##.",
        "......##.",
        "......##.",
    ),
    "장": (
        "#####.#..",
        "..#...#..",
        ".#.#..###",
        "#...#.#..",
        "#...#.#..",
        "......#..",
        ".........",
        "..#####..",
        ".##...##.",
        ".##...##.",
        "..#####..",
    ),
    "비": (
        ".......##",
        "#...#..##",
        "#...#..##",
        "#...#..##",
        "#####..##",
        "#...#..##",
        "#...#..##",
        "#...#..##",
        "#####..##",
        ".......##",
        ".......##",
    ),
    "치": (
        "..#....##",
        "..#....##",
        "#####..##",
        "..#....##",
        ".#.#...##",
        ".#.#...##",
        "#...#..##",
        "#...#..##",
        ".......##",
        ".......##",
        ".......##",
    ),
    "유": (
        "..#####..",
        ".##...##.",
        ".##...##.",
        ".##...##.",
        "..#####..",
        ".........",
        "#########",
        "..##.##..",
        "..##.##..",
        "..##.##..",
        "..##.##..",
    ),
    "센": (
        ".#....#.#",
        ".#....#.#",
        "#.#.###.#",
        "#.#...#.#",
        "#.#...#.#",
        "......#.#",
        ".........",
        ".##......",
        ".##......",
        ".##......",
        ".#######.",
    ),
}


def draw_hangul(
    cv: Canvas,
    x0: int,
    y0: int,
    text: str,
    fg: tuple[int, int, int, int],
    sh: tuple[int, int, int, int],
    spacing: int = 2,
) -> int:
    """Draw crisp 9x11 Hangul string with 1px drop shadow. Returns ending x."""
    cx = x0
    for ch in text:
        rows = GLYPHS_9X11[ch]
        for dy, row in enumerate(rows):
            for dx, cell in enumerate(row):
                if cell == "#":
                    cv.px(cx + dx + 1, y0 + dy + 1, sh)
        cx += 9 + spacing
    cx = x0
    for ch in text:
        rows = GLYPHS_9X11[ch]
        for dy, row in enumerate(rows):
            for dx, cell in enumerate(row):
                if cell == "#":
                    cv.px(cx + dx, y0 + dy, fg)
        cx += 9 + spacing
    return cx - spacing


def draw_ac_unit(cv: Canvas, x: int, y: int, body_ramp: str = "coolwhite", dark_ramp: str = "kuro") -> None:
    """14x10 3/4 rooftop AC condenser unit with circular fan grille & status LED."""
    # Cast shadow
    cv.rect(x + 2, y + 2, x + 15, y + 11, c("asphalt", 0))
    # Top 3/4 plane
    cv.rect(x, y, x + 14, y + 3, c(body_ramp, 5))
    cv.hline(x, x + 14, y, c(dark_ramp, 1))
    cv.vline(x, y, y + 10, c(dark_ramp, 1))
    cv.vline(x + 13, y, y + 10, c(dark_ramp, 1))
    # Front body
    cv.rect(x + 1, y + 3, x + 13, y + 9, c(body_ramp, 4))
    cv.hline(x + 1, x + 13, y + 3, c(body_ramp, 5))
    cv.hline(x, x + 14, y + 9, c(dark_ramp, 1))
    # Circular fan housing on left
    cv.rect(x + 2, y + 4, x + 8, y + 8, c(dark_ramp, 1))
    cv.px(x + 2, y + 4, c(body_ramp, 3))
    cv.px(x + 7, y + 4, c(body_ramp, 3))
    cv.px(x + 2, y + 7, c(body_ramp, 3))
    cv.px(x + 7, y + 7, c(body_ramp, 3))
    # Fan blades
    cv.hline(x + 3, x + 7, y + 6, c("steel", 4))
    cv.vline(x + 5, y + 4, y + 8, c("steel", 4))
    cv.px(x + 5, y + 6, c("steel", 6))
    # Louvers & LED on right
    cv.px(x + 10, y + 4, c("green", 4))
    cv.hline(x + 9, x + 12, y + 6, c(dark_ramp, 2))
    cv.hline(x + 9, x + 12, y + 8, c(dark_ramp, 2))


def draw_penthouse(
    cv: Canvas,
    x: int,
    y: int,
    w: int = 20,
    h: int = 18,
    wall_ramp: str = "kuro",
    roof_ramp: str = "steel",
    accent: tuple[int, int, int, int] | None = None,
) -> None:
    """3/4 rooftop stairwell penthouse protruding slightly above back parapet."""
    cv.rect(x + 3, y + 4, x + w + 3, y + h + 2, c("asphalt", 0))
    # Overhanging roof cap
    cv.outline_box(x - 1, y, x + w + 1, y + 5, c(roof_ramp, 4), c(wall_ramp, 0), hi=c(roof_ramp, 6), sh=c(roof_ramp, 2))
    # Front wall
    cv.outline_box(x, y + 4, x + w, y + h, c(wall_ramp, 3), c(wall_ramp, 0), hi=c(wall_ramp, 4), sh=c(wall_ramp, 1))
    if accent is not None:
        cv.hline(x + 1, x + w - 1, y + 5, accent)
    # Louver vents on left
    for ly in range(y + 7, y + 13, 2):
        cv.hline(x + 2, x + 8, ly, c(wall_ramp, 1))
    # Access door on right
    dx0, dx1 = x + w - 8, x + w - 3
    cv.outline_box(dx0, y + 7, dx1, y + h, c("steel", 2), c(wall_ramp, 0), hi=c("steel", 4))
    cv.px(dx1 - 2, y + 12, c("yellow", 4))


def draw_recessed_roof(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    parapet_ramp: str = "steel",
    deck_ramp: str = "tarmac",
    cornice_hi: tuple[int, int, int, int] | None = None,
) -> None:
    """Sculpted 3/4 recessed roof deck with back/side parapet walls and front cornice."""
    # Outer parapet shell
    cv.outline_box(x0, y0, x1, y1, c(parapet_ramp, 3), c(parapet_ramp, 0), hi=c(parapet_ramp, 5))
    # Back parapet inner face (3px tall) + side parapet coping (3px wide)
    cv.rect(x0 + 3, y0 + 2, x1 - 3, y0 + 6, c(parapet_ramp, 2))
    cv.hline(x0 + 3, x1 - 3, y0 + 6, c(parapet_ramp, 0))
    # Recessed roof slab
    rx0, ry0, rx1, ry1 = x0 + 3, y0 + 7, x1 - 3, y1 - 3
    cv.rect(rx0, ry0, rx1, ry1, c(deck_ramp, 2))
    # Subtle slab expansion joints & gravel/tile texture (2-3px clusters, no noise)
    for gy in range(ry0, ry1):
        for gx in range(rx0, rx1):
            if (gy - ry0) % 9 == 0 or (gx - rx0) % 18 == 0:
                cv.px(gx, gy, c(deck_ramp, 1))
            elif ((gx // 2 + gy // 2) * 7 + gx) % 11 == 0:
                cv.px(gx, gy, c(deck_ramp, 3))
            elif ((gx // 3 + gy) * 5) % 17 == 0:
                cv.px(gx, gy, c(deck_ramp, 0))
    # Inner shadow along top & left parapet
    cv.hline(rx0, rx1, ry0, c("asphalt", 0))
    cv.vline(rx0, ry0, ry1, c("asphalt", 0))
    # Front parapet coping + overhanging cornice ledge
    cv.rect(x0 - 1, y1 - 3, x1 + 1, y1, c(parapet_ramp, 5))
    cv.hline(x0 - 1, x1 + 1, y1 - 3, cornice_hi or c(parapet_ramp, 6))
    cv.hline(x0 - 1, x1 + 1, y1 - 1, c(parapet_ramp, 1))


def draw_signboard(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    bg: tuple[int, int, int, int],
    frame_outer: tuple[int, int, int, int],
    frame_hi: tuple[int, int, int, int],
    soffit: tuple[int, int, int, int],
    led_dot: tuple[int, int, int, int] | None = None,
) -> None:
    """Framed 15-16px Korean fascia signboard with soffit overhang & optional LED trim."""
    cv.rect(x0, y0, x1, y1, bg)
    cv.hline(x0, x1, y0, frame_hi)
    cv.hline(x0, x1, y1 - 2, frame_outer)
    cv.hline(x0 + 1, x1 + 1, y1 - 1, soffit)
    cv.vline(x0, y0, y1 - 1, frame_hi)
    cv.vline(x1 - 1, y0, y1 - 1, frame_outer)
    # Inner dark bezel
    cv.hline(x0 + 1, x1 - 1, y0 + 1, c("kuro", 1))
    if led_dot is not None:
        for lx in range(x0 + 3, x1 - 3, 3):
            cv.px(lx, y0 + 1, led_dot)
            cv.px(lx, y1 - 3, led_dot)


def draw_glass_pane(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "glass",
    dark_i: int = 1,
    mid_i: int = 2,
    refl_i: int = 5,
    hi_i: int = 6,
) -> None:
    """Architectural glass pane with soft top-down gradient & diagonal reflection band."""
    h = max(1, y1 - y0)
    for y in range(y0, y1):
        frac = (y - y0) / h
        base = c(ramp, dark_i if frac < 0.35 else (mid_i if frac < 0.78 else mid_i + 1))
        for x in range(x0, x1):
            d = (x - x0) + (y - y0)
            if 3 <= d <= 5:
                cv.px(x, y, c(ramp, hi_i if d == 4 else refl_i))
            elif d == 8:
                cv.px(x, y, c(ramp, refl_i))
            else:
                cv.px(x, y, base)


# ---------------------------------------------------------------------------
# 1. hg-bld-hunter-assoc-hq (9x9 = 144x144) — 대한헌터협회 본부 청사
# ---------------------------------------------------------------------------
def build_hunter_assoc_hq() -> dict:
    cv = Canvas(9, 9)  # 144 x 144
    bx0, bx1 = 3, 139

    # Side & ground contact shadow
    cv.rect(bx1, 8, 143, 142, c("asphalt", 0))
    cv.rect(bx0 + 3, 140, 143, 143, c("asphalt", 0))

    # 3/4 Recessed Civic Roof + Helipad (y=4..42)
    draw_recessed_roof(cv, bx0, 4, bx1, 42, parapet_ramp="concrete", deck_ramp="tarmac", cornice_hi=c("concrete", 6))
    # Stepped central civic crown crest on back parapet
    cv.outline_box(48, 1, 94, 7, c("concrete", 5), c("concrete", 0), hi=c("concrete", 6))
    cv.hline(52, 90, 3, c("yellow", 4))
    # Left security penthouse
    draw_penthouse(cv, 8, 1, w=22, h=19, wall_ramp="steel", roof_ramp="concrete", accent=c("blue", 4))
    # Center-right circular Helipad ("H") on roof slab
    hcx, hcy = 76, 23
    cv.ellipse_fill(hcx, hcy, 22, 11, c("asphalt", 1))
    cv.ellipse_fill(hcx, hcy, 19, 9, c("tarmac", 3))
    # Crisp yellow helipad ring
    for py in range(hcy - 10, hcy + 11):
        for px in range(hcx - 20, hcx + 21):
            d2 = ((px - hcx) / 18.5) ** 2 + ((py - hcy) / 9.0) ** 2
            if 0.76 <= d2 <= 1.04:
                cv.px(px, py, c("yellow", 4))
    # Bold "H" inside helipad
    cv.rect(hcx - 6, hcy - 5, hcx - 3, hcy + 6, c("white", 6))
    cv.rect(hcx + 4, hcy - 5, hcx + 7, hcy + 6, c("white", 6))
    cv.rect(hcx - 3, hcy - 1, hcx + 4, hcy + 2, c("white", 6))
    # Perimeter blue/amber landing lights
    for lx, ly in [(hcx - 21, hcy), (hcx + 21, hcy), (hcx, hcy - 10), (hcx, hcy + 10)]:
        cv.px(lx, ly, c("glass", 6))
    # Right twin HVAC chillers
    draw_ac_unit(cv, 106, 11)
    draw_ac_unit(cv, 106, 24)

    # Main Curtain-Wall & Granite Facade Body (y=42..136)
    cv.outline_box(bx0, 42, bx1, 137, c("concrete", 4), c("concrete", 0))
    # Granite corner pilasters with rusticated joints
    for px0, px1 in [(bx0 + 1, bx0 + 11), (bx1 - 11, bx1 - 1)]:
        cv.rect(px0, 42, px1, 136, c("concrete", 5))
        cv.vline(px0, 42, 136, c("concrete", 6))
        cv.vline(px1 - 1, 42, 136, c("concrete", 2))
        for ry in range(46, 135, 6):
            cv.hline(px0, px1, ry, c("concrete", 3))

    # Downward architectural soffit spotlights under cornice
    cv.hline(bx0 + 1, bx1 - 1, 42, c("concrete", 1))
    for lx in [24, 52, 88, 116]:
        cv.rect(lx, 42, lx + 4, 44, c("yellow", 5))

    # Upper 2-story sapphire glass curtain wall (4 bays, y=45..87)
    cv.outline_box(14, 45, 128, 88, c("kuro", 1), c("kuro", 0))
    bay_w = 26
    for bi in range(4):
        gx0 = 17 + bi * 28
        gx1 = gx0 + bay_w
        # Upper floor pane (y=47..65)
        draw_glass_pane(cv, gx0, 47, gx1, 65, ramp="blue", dark_i=1, mid_i=2, refl_i=4, hi_i=5)
        # Subtle interior raid command screen / ceiling light bar
        cv.hline(gx0 + 4, gx1 - 4, 50, c("glass", 5))
        if bi in (1, 2):
            cv.rect(gx0 + 6, 56, gx1 - 6, 62, c("glass", 4))
            cv.rect(gx0 + 7, 57, gx1 - 7, 61, c("teal", 4))
        # Spandrel metallic beam (y=65..69)
        cv.rect(gx0 - 1, 65, gx1 + 1, 69, c("steel", 3))
        cv.hline(gx0 - 1, gx1 + 1, 65, c("steel", 5))
        cv.hline(gx0 - 1, gx1 + 1, 67, c("yellow", 3))
        # Lower floor pane (y=69..86)
        draw_glass_pane(cv, gx0, 69, gx1, 86, ramp="glass", dark_i=1, mid_i=2, refl_i=5, hi_i=6)
        cv.hline(gx0 + 3, gx1 - 3, 82, c("concrete", 4))

    # Grand Korean Fascia Signboard: "헌터협회" (y=88..104, 16px tall)
    draw_signboard(
        cv,
        x0=7,
        y0=88,
        x1=135,
        y1=104,
        bg=c("navy", 0),
        frame_outer=c("yellow", 3),
        frame_hi=c("yellow", 5),
        soffit=c("kuro", 0),
        led_dot=c("yellow", 4),
    )
    # Golden Winged Hunter Association Emblem (x=18..36, y=90..101)
    cv.hline(18, 37, 93, c("yellow", 5))
    cv.hline(19, 36, 95, c("yellow", 4))
    cv.hline(21, 34, 97, c("orange", 4))
    cv.outline_box(24, 90, 31, 100, c("yellow", 4), c("orange", 2), hi=c("yellow", 5))
    cv.hline(25, 30, 94, c("white", 6))
    cv.vline(27, 92, 98, c("white", 6))
    cv.hline(25, 30, 100, c("yellow", 4))
    cv.px(27, 101, c("yellow", 3))

    # Crisp 9x11 Hangul: "헌터협회" centered cleanly with right "KHA" pixel crest
    end_x = draw_hangul(cv, 44, 90, "헌터협회", fg=c("white", 6), sh=c("blue", 2), spacing=5)

    # Crisp "KHA" golden pixel monogram on right (x=end_x+8 .. end_x+24)
    kx = end_x + 8
    cv.outline_box(kx, 91, kx + 21, 100, c("navy", 1), c("yellow", 4))
    # K
    cv.vline(kx + 3, 93, 98, c("yellow", 5))
    cv.px(kx + 5, 93, c("yellow", 5))
    cv.px(kx + 4, 95, c("yellow", 5))
    cv.px(kx + 5, 97, c("yellow", 5))
    # H
    cv.vline(kx + 8, 93, 98, c("yellow", 5))
    cv.vline(kx + 11, 93, 98, c("yellow", 5))
    cv.hline(kx + 8, kx + 12, 95, c("yellow", 5))
    # A
    cv.hline(kx + 15, kx + 17, 93, c("yellow", 5))
    cv.vline(kx + 14, 94, 98, c("yellow", 5))
    cv.vline(kx + 17, 94, 98, c("yellow", 5))
    cv.hline(kx + 14, kx + 18, 95, c("yellow", 5))

    # 1F Grand Colonnade, Security Scanners & Brass Revolving Door (y=104..136)
    cv.rect(14, 104, 128, 136, c("kuro", 1))
    # Left & Right Lobby Showcase Windows (mana rank gate scanners inside)
    for wx0, wx1 in [(16, 46), (96, 126)]:
        cv.outline_box(wx0, 106, wx1, 133, c("navy", 1), c("steel", 4), hi=c("steel", 5))
        draw_glass_pane(cv, wx0 + 2, 108, wx1 - 2, 131, ramp="glass", dark_i=1, mid_i=2, refl_i=5, hi_i=6)
        # Glowing blue mana gate scanner arches visible inside lobby
        for gx in [wx0 + 6, wx0 + 16]:
            cv.outline_box(gx, 114, gx + 8, 131, c("navy", 0), c("glass", 5))
            cv.vline(gx + 1, 116, 130, c("teal", 4))
            cv.px(gx + 4, 115, c("green", 4))

    # Flanking inner granite columns around grand entrance
    for cx0 in [47, 90]:
        cv.outline_box(cx0, 104, cx0 + 5, 136, c("concrete", 5), c("concrete", 1), hi=c("concrete", 6))

    # Grand Brass Canopy + Revolving Door Centerpiece (x=52..90, y=105..136)
    cv.outline_box(51, 104, 91, 110, c("yellow", 4), c("orange", 1), hi=c("yellow", 5), sh=c("orange", 3))
    cv.rect(53, 110, 89, 136, c("navy", 0))
    # Warm red VIP carpet visible at base
    cv.rect(55, 130, 87, 136, c("red", 2))
    cv.hline(57, 85, 131, c("red", 3))
    # Cylindrical brass-and-glass revolving door drum
    cv.outline_box(57, 111, 85, 135, c("glass", 2), c("yellow", 4), hi=c("yellow", 5))
    draw_glass_pane(cv, 59, 113, 70, 133, ramp="glass", dark_i=2, mid_i=3, refl_i=5, hi_i=6)
    draw_glass_pane(cv, 72, 113, 83, 133, ramp="glass", dark_i=2, mid_i=4, refl_i=6, hi_i=6)
    # Central brass spindle + push bars
    cv.rect(70, 112, 72, 135, c("yellow", 5))
    cv.hline(61, 81, 123, c("yellow", 4))

    # Stepped Granite Plaza Plinth & Golden Security Bollards (y=135..141)
    cv.outline_box(bx0 - 1, 135, bx1 + 1, 141, c("concrete", 5), c("concrete", 1), hi=c("concrete", 6), sh=c("concrete", 3))
    cv.hline(50, 92, 137, c("concrete", 3))
    cv.hline(50, 92, 139, c("concrete", 2))
    for bol_x in [12, 28, 44, 98, 114, 130]:
        cv.rect(bol_x, 132, bol_x + 3, 139, c("kuro", 2))
        cv.hline(bol_x, bol_x + 3, 132, c("yellow", 5))

    return {
        "id": "hg-bld-hunter-assoc-hq",
        "name": "대한헌터협회 본부 청사",
        "type": "building",
        "w": 9,
        "h": 9,
        "tags": ["hunter-gate", "building", "korean", "guild", "hq", "helipad"],
        "description": "옥상 헬리패드와 푸른 통유리 커튼월, 황금 엠블럼 및 선명한 헌터협회 한글 간판과 회전문 로비를 갖춘 대한헌터협회 본부 청사.",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 2. hg-bld-top-guild-tower (8x9 = 128x144) — 대형 S급 길드 사옥 (성진길드)
# ---------------------------------------------------------------------------
def build_top_guild_tower() -> dict:
    cv = Canvas(8, 9)  # 128 x 144
    bx0, bx1 = 4, 123

    # Contact shadow
    cv.rect(bx1, 8, 127, 142, c("asphalt", 0))
    cv.rect(bx0 + 3, 140, 127, 143, c("asphalt", 0))

    # 3/4 Obsidian-Steel Recessed Roof (y=4..40)
    draw_recessed_roof(cv, bx0, 4, bx1, 40, parapet_ramp="kuro", deck_ramp="tarmac", cornice_hi=c("glass", 5))
    # Glowing cyan mana-conductor neon trim along parapet crown
    cv.hline(bx0 + 1, bx1 - 1, 5, c("glass", 5))
    cv.hline(bx0 - 1, bx1 + 1, 38, c("blue", 4))
    # Left obsidian elevator penthouse
    draw_penthouse(cv, 9, 1, w=22, h=18, wall_ramp="kuro", roof_ramp="ibushi", accent=c("glass", 5))
    # Center glowing mana spire / radar array on roof
    cv.rect(56, 17, 72, 30, c("asphalt", 0))
    cv.outline_box(54, 15, 70, 28, c("kuro", 3), c("kuro", 0), hi=c("steel", 5))
    cv.ellipse_fill(62, 21, 5, 4, c("blue", 3))
    cv.ellipse_fill(62, 21, 3, 2, c("glass", 6))
    cv.vline(62, 6, 16, c("steel", 5))
    cv.px(62, 5, c("glass", 6))
    # Right dark-steel HVAC condensers
    draw_ac_unit(cv, 92, 10, body_ramp="steel", dark_ramp="kuro")
    draw_ac_unit(cv, 92, 23, body_ramp="steel", dark_ramp="kuro")

    # Main Obsidian & Cyan Neon Tower Body (y=40..137)
    cv.outline_box(bx0, 40, bx1, 138, c("kuro", 2), c("kuro", 0))
    # Outer vertical obsidian fins + glowing blue neon strips
    for vx, nx in [(bx0 + 2, bx0 + 5), (bx1 - 5, bx1 - 6)]:
        cv.rect(vx, 41, vx + 3, 136, c("kuro", 3))
        cv.vline(nx, 43, 135, c("glass", 5))
        cv.vline(nx + 1, 43, 135, c("blue", 3))

    # 3 wide armored tinted glass bays x 2 tall floors (y=44..87)
    for bi in range(3):
        gx0 = 14 + bi * 34
        gx1 = gx0 + 30
        # 3F window
        cv.outline_box(gx0 - 1, 43, gx1 + 1, 64, c("kuro", 0), c("steel", 3))
        draw_glass_pane(cv, gx0, 44, gx1, 63, ramp="navy", dark_i=0, mid_i=1, refl_i=3, hi_i=5)
        # Glowing cyan mana pillar / war-room holotable inside
        if bi == 1:
            cv.ellipse_fill((gx0 + gx1) // 2, 57, 8, 3, c("glass", 5))
            cv.hline(gx0 + 6, gx1 - 6, 57, c("white", 6))
        else:
            cv.vline(gx0 + 6, 46, 62, c("blue", 3))
            cv.hline(gx0 + 4, gx1 - 4, 48, c("glass", 4))
        # Brushed titanium spandrel band with neon dot
        cv.rect(gx0 - 1, 64, gx1 + 1, 68, c("ibushi", 3))
        cv.hline(gx0, gx1, 65, c("glass", 5))
        # 2F window
        cv.outline_box(gx0 - 1, 68, gx1 + 1, 87, c("kuro", 0), c("steel", 3))
        draw_glass_pane(cv, gx0, 69, gx1, 86, ramp="glass", dark_i=0, mid_i=1, refl_i=4, hi_i=5)
        cv.hline(gx0 + 4, gx1 - 4, 82, c("kuro", 4))

    # Sleek S-Rank Guild Fascia Signboard: "성진길드" (y=88..104)
    draw_signboard(
        cv,
        x0=7,
        y0=88,
        x1=120,
        y1=104,
        bg=c("ink", 0),
        frame_outer=c("blue", 4),
        frame_hi=c("glass", 6),
        soffit=c("kuro", 0),
    )
    cv.hline(9, 118, 89, c("blue", 3))
    cv.hline(9, 118, 101, c("blue", 3))

    # Glowing Azure Dagger/Sword Guild Crest (x=17..29, y=90..101)
    cv.outline_box(17, 90, 29, 101, c("navy", 1), c("glass", 5), hi=c("glass", 6))
    cv.vline(23, 91, 100, c("white", 6))
    cv.hline(20, 27, 94, c("yellow", 5))
    cv.px(21, 93, c("glass", 5))
    cv.px(25, 93, c("glass", 5))

    # Crisp 9x11 Hangul: "성진길드"
    end_x = draw_hangul(cv, 36, 90, "성진길드", fg=c("white", 6), sh=c("blue", 3), spacing=4)

    # Compact Golden "S" Rank Shield Badge on right
    sx = end_x + 7
    cv.outline_box(sx, 91, sx + 13, 100, c("kuro", 1), c("yellow", 4), hi=c("yellow", 5))
    cv.hline(sx + 4, sx + 9, 93, c("yellow", 5))
    cv.px(sx + 4, 94, c("yellow", 5))
    cv.hline(sx + 4, sx + 9, 95, c("yellow", 5))
    cv.px(sx + 8, 96, c("yellow", 5))
    cv.hline(sx + 4, sx + 9, 97, c("yellow", 5))

    # 1F Artifact Armor Showcases & Obsidian Entrance (y=104..137)
    # Left Showcase: Silver-Azure S-Rank Paladin Plate Armor on Pedestal
    cv.outline_box(12, 106, 46, 134, c("navy", 0), c("steel", 4), hi=c("glass", 5))
    cv.hline(15, 43, 108, c("glass", 6))  # Spotlight bar
    # Pedestal
    cv.outline_box(22, 128, 36, 133, c("kuro", 3), c("steel", 4), hi=c("glass", 5))
    # Paladin armor torso + pauldrons + helm + blue cape
    cv.rect(24, 115, 34, 127, c("blue", 2))  # cape behind
    cv.rect(23, 115, 35, 119, c("steel", 5))  # pauldrons
    cv.rect(26, 111, 32, 115, c("steel", 6))  # helm
    cv.hline(27, 31, 113, c("glass", 5))  # glowing visor
    cv.rect(25, 116, 33, 124, c("steel", 5))  # breastplate
    cv.vline(29, 116, 124, c("glass", 6))  # mana core
    cv.rect(26, 124, 28, 128, c("steel", 4))
    cv.rect(30, 124, 32, 128, c("steel", 4))

    # Center Armored Double Automatic Doors (x=49..78, y=105..137)
    cv.outline_box(49, 105, 78, 137, c("kuro", 1), c("glass", 5), hi=c("steel", 6))
    cv.rect(51, 107, 76, 111, c("blue", 2))
    cv.hline(54, 73, 109, c("glass", 6))
    draw_glass_pane(cv, 52, 112, 63, 135, ramp="glass", dark_i=1, mid_i=2, refl_i=5, hi_i=6)
    draw_glass_pane(cv, 64, 112, 75, 135, ramp="glass", dark_i=1, mid_i=2, refl_i=5, hi_i=6)
    cv.vline(63, 112, 136, c("kuro", 0))
    cv.vline(61, 121, 127, c("steel", 6))
    cv.vline(65, 121, 127, c("steel", 6))

    # Right Showcase: Crimson-Gold Dragon Armor + Glowing Mana Spear
    cv.outline_box(81, 106, 115, 134, c("navy", 0), c("steel", 4), hi=c("glass", 5))
    cv.hline(84, 112, 108, c("yellow", 5))
    cv.outline_box(91, 128, 105, 133, c("kuro", 3), c("yellow", 4))
    cv.rect(92, 115, 104, 119, c("red", 4))  # pauldrons
    cv.rect(95, 111, 101, 115, c("red", 3))  # dragon helm
    cv.hline(96, 100, 113, c("yellow", 5))
    cv.rect(94, 116, 102, 124, c("red", 3))
    cv.hline(95, 101, 119, c("yellow", 5))
    cv.rect(95, 124, 97, 128, c("kuro", 4))
    cv.rect(99, 124, 101, 128, c("kuro", 4))
    # Glowing spear beside armor
    cv.vline(107, 112, 131, c("steel", 4))
    cv.rect(106, 109, 109, 113, c("glass", 6))

    # Obsidian & Steel Base Plinth (y=136..141)
    cv.outline_box(bx0 - 1, 136, bx1 + 1, 141, c("kuro", 3), c("kuro", 0), hi=c("steel", 4))
    cv.hline(50, 77, 138, c("glass", 5))

    return {
        "id": "hg-bld-top-guild-tower",
        "name": "대형 S급 길드 사옥",
        "type": "building",
        "w": 8,
        "h": 9,
        "tags": ["hunter-gate", "building", "korean", "guild", "tower", "s-rank"],
        "description": "흑요 스틸 외벽과 청색 마력 네온 라인, 선명한 성진길드 한글 파시아 간판과 1층 아티팩트 갑옷 쇼윈도를 갖춘 S급 길드 사옥.",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 3. hg-bld-mana-crystal-exchange (7x7 = 112x112) — 마석거래소
# ---------------------------------------------------------------------------
def build_mana_crystal_exchange() -> dict:
    cv = Canvas(7, 7)  # 112 x 112
    bx0, bx1 = 4, 107

    cv.rect(bx1, 7, 111, 110, c("asphalt", 0))
    cv.rect(bx0 + 3, 108, 111, 111, c("asphalt", 0))

    # 3/4 Classical Granite Roof + Vaulted Glass Skylight Dome (y=4..32)
    draw_recessed_roof(cv, bx0, 4, bx1, 32, parapet_ramp="stone", deck_ramp="pavement", cornice_hi=c("stone", 6))
    # Carved stone balustrade slots along front parapet
    for sx in range(bx0 + 6, bx1 - 6, 6):
        cv.rect(sx, 28, sx + 3, 30, c("stone", 2))
    # Left vault vent housing
    draw_penthouse(cv, 9, 1, w=18, h=16, wall_ramp="stone", roof_ramp="concrete", accent=c("yellow", 3))
    # Central 3/4 brass-and-glass skylight dome over trading floor
    cv.rect(38, 11, 77, 26, c("asphalt", 0))
    cv.outline_box(36, 9, 75, 25, c("glass", 3), c("yellow", 2), hi=c("yellow", 5))
    draw_glass_pane(cv, 38, 11, 73, 23, ramp="glass", dark_i=2, mid_i=4, refl_i=5, hi_i=6)
    for rx in [46, 55, 64]:
        cv.vline(rx, 10, 24, c("yellow", 4))
    cv.hline(38, 73, 16, c("yellow", 5))
    # Right security condenser
    draw_ac_unit(cv, 84, 12, body_ramp="concrete", dark_ramp="stone")

    # Main Neoclassical Granite + Modern Glass Body (y=32..105)
    cv.outline_box(bx0, 32, bx1, 106, c("stone", 5), c("stone", 0), hi=c("stone", 6))

    # 4 Fluted Neoclassical Granite Pilasters (y=34..63)
    pil_xs = [7, 36, 70, 99]
    for px0 in pil_xs:
        cv.outline_box(px0, 34, px0 + 6, 63, c("stone", 5), c("stone", 2), hi=c("stone", 6))
        cv.vline(px0 + 2, 36, 61, c("stone", 3))
        cv.vline(px0 + 4, 36, 61, c("stone", 3))
        cv.hline(px0 - 1, px0 + 7, 34, c("stone", 6))  # capital
        cv.hline(px0 - 1, px0 + 7, 62, c("stone", 4))  # base

    # 3 Arched/Framed Modern Security Glass Windows (y=35..58)
    win_spans = [(15, 34), (44, 68), (78, 97)]
    for wx0, wx1 in win_spans:
        cv.outline_box(wx0, 35, wx1, 57, c("navy", 1), c("yellow", 3), hi=c("yellow", 5))
        draw_glass_pane(cv, wx0 + 1, 36, wx1 - 1, 56, ramp="glass", dark_i=1, mid_i=3, refl_i=5, hi_i=6)
        cv.hline(wx0 + 1, wx1 - 1, 42, c("yellow", 4))  # brass transom
        cv.vline((wx0 + wx1) // 2, 36, 56, c("yellow", 3))

    # Live Mana-Crystal Exchange Ticker Band (y=58..63)
    cv.outline_box(13, 58, 99, 63, c("ink", 0), c("stone", 2))
    for tx in range(16, 95, 7):
        cv.hline(tx, tx + 3, 60, c("glass", 5) if (tx // 7) % 2 == 0 else c("yellow", 4))
        cv.px(tx + 4, 60, c("green", 4) if (tx // 7) % 3 != 0 else c("red", 4))

    # Ornate Korean Fascia Signboard: "마석거래소" (y=64..80)
    draw_signboard(
        cv,
        x0=6,
        y0=64,
        x1=105,
        y1=80,
        bg=c("navy", 0),
        frame_outer=c("yellow", 3),
        frame_hi=c("yellow", 5),
        soffit=c("stone", 1),
    )
    # Glowing Mana Crystal Cluster Emblem (x=12..25, y=66..77)
    # Main central crystal prism
    cv.rect(17, 67, 21, 76, c("glass", 5))
    cv.rect(18, 66, 20, 75, c("glass", 6))
    cv.px(18, 68, c("white", 6))
    # Side crystal shards
    cv.rect(13, 70, 16, 76, c("blue", 4))
    cv.px(14, 69, c("glass", 5))
    cv.rect(22, 70, 25, 76, c("teal", 4))
    cv.px(23, 69, c("glass", 5))
    cv.hline(12, 26, 76, c("yellow", 4))  # brass pedestal

    # Crisp 9x11 Hangul: "마석거래소" (5 syllables)
    draw_hangul(cv, 31, 66, "마석거래소", fg=c("white", 6), sh=c("blue", 2), spacing=3)

    # 1F Mana Crystal Ore Showcases & Vault Entrance (y=80..105)
    for wx0, wx1 in [(11, 41), (71, 101)]:
        cv.outline_box(wx0, 82, wx1, 103, c("ink", 0), c("yellow", 3), hi=c("yellow", 5))
        cv.hline(wx0 + 3, wx1 - 3, 84, c("glass", 5))
        # Red velvet display cushion
        cv.rect(wx0 + 4, 98, wx1 - 4, 102, c("red", 2))
        cv.hline(wx0 + 5, wx1 - 5, 98, c("yellow", 4))
        # Glowing blue & cyan mana crystal geodes on brass stands
        cx1, cx2 = wx0 + 9, wx0 + 20
        # Left crystal geode
        cv.rect(cx1 - 2, 91, cx1 + 3, 98, c("blue", 4))
        cv.rect(cx1 - 1, 89, cx1 + 2, 96, c("glass", 5))
        cv.px(cx1, 90, c("white", 6))
        # Right brass appraisal scale / teal crystal
        cv.rect(cx2 - 2, 92, cx2 + 3, 98, c("teal", 4))
        cv.px(cx2, 90, c("glass", 6))
        cv.hline(cx2 - 3, cx2 + 4, 97, c("yellow", 5))

    # Central Brass & Armored Glass Bank Entrance (x=44..68, y=81..105)
    cv.outline_box(44, 81, 68, 105, c("stone", 4), c("stone", 1), hi=c("stone", 6))
    cv.outline_box(47, 84, 65, 105, c("kuro", 1), c("yellow", 4), hi=c("yellow", 5))
    draw_glass_pane(cv, 49, 86, 55, 103, ramp="glass", dark_i=1, mid_i=3, refl_i=5, hi_i=6)
    draw_glass_pane(cv, 57, 86, 63, 103, ramp="glass", dark_i=1, mid_i=3, refl_i=5, hi_i=6)
    cv.vline(56, 85, 104, c("yellow", 4))
    cv.hline(50, 62, 95, c("yellow", 5))

    # Stepped Granite Plinth (y=104..109)
    cv.outline_box(bx0 - 1, 104, bx1 + 1, 109, c("stone", 5), c("stone", 1), hi=c("stone", 6), sh=c("stone", 3))
    cv.hline(43, 69, 106, c("stone", 3))

    return {
        "id": "hg-bld-mana-crystal-exchange",
        "name": "마정석 감정·환전 거래소",
        "type": "building",
        "w": 7,
        "h": 7,
        "tags": ["hunter-gate", "building", "korean", "exchange", "mana-crystal", "shop"],
        "description": "고전 화강석 기둥과 현대 보안 유리, 천창 돔, 선명한 마석거래소 한글 간판과 푸른 마정석 쇼윈도를 갖춘 거래소.",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 4. hg-bld-artifact-armory-shop (6x6 = 96x96) — 각성자 무구·포션 상점 (각성장비)
# ---------------------------------------------------------------------------
def build_artifact_armory_shop() -> dict:
    cv = Canvas(6, 6)  # 96 x 96
    bx0, bx1 = 4, 91

    cv.rect(bx1, 6, 95, 94, c("asphalt", 0))
    cv.rect(bx0 + 3, 92, 95, 95, c("asphalt", 0))

    # 3/4 Forged-Iron & Brick Parapet Roof (y=3..26)
    draw_recessed_roof(cv, bx0, 3, bx1, 26, parapet_ramp="kuro", deck_ramp="tarmac", cornice_hi=c("steel", 5))
    # Left forge exhaust chimney stack + cap
    cv.rect(13, 3, 22, 18, c("asphalt", 0))
    cv.outline_box(11, 0, 19, 16, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    cv.hline(10, 20, 1, c("yellow", 4))
    # Center mana-infusion cylinder tank
    cv.rect(34, 11, 56, 20, c("asphalt", 0))
    cv.outline_box(32, 9, 54, 19, c("steel", 4), c("kuro", 0), hi=c("steel", 6))
    cv.rect(38, 12, 48, 16, c("teal", 4))
    cv.hline(39, 47, 13, c("glass", 6))
    # Right AC condenser
    draw_ac_unit(cv, 66, 10, body_ramp="steel", dark_ramp="kuro")

    # 2F Warm Brick & Riveted Steel Workshop Facade (y=26..51)
    cv.brick_course(bx0, 26, bx1, 52, ramp="brick", base_i=3, mortar_i=1, hi_i=4, row_h=4, brick_w=8)
    cv.vline(bx0, 26, 90, c("kuro", 0))
    cv.vline(bx1 - 1, 26, 90, c("kuro", 0))
    # Riveted dark-steel corner girders
    for gx in [bx0 + 1, bx1 - 5]:
        cv.rect(gx, 26, gx + 4, 90, c("kuro", 2))
        for ry in range(29, 88, 6):
            cv.px(gx + 1, ry, c("steel", 5))

    # 2F Forge/Enchanter Windows (warm amber forge & weapon rack silhouettes)
    for wx0, wx1 in [(13, 43), (52, 82)]:
        cv.outline_box(wx0, 29, wx1, 48, c("darkwood", 1), c("kuro", 0), hi=c("steel", 4))
        cv.rect(wx0 + 2, 31, wx1 - 2, 46, c("orange", 2))
        cv.rect(wx0 + 3, 32, wx1 - 3, 39, c("orange", 4))
        cv.hline(wx0 + 4, wx1 - 4, 33, c("yellow", 5))
        # Weapon silhouettes on upper rack + window mullions
        for sx in range(wx0 + 6, wx1 - 5, 6):
            cv.vline(sx, 35, 45, c("kuro", 1))
        cv.vline((wx0 + wx1) // 2, 30, 47, c("kuro", 1))
        cv.hline(wx0 + 1, wx1 - 1, 39, c("kuro", 1))
        cv.hline(wx0 - 1, wx1 + 1, 48, c("stone", 4))

    # Korean Fascia Signboard: "각성장비" (y=51..67, 16px tall)
    draw_signboard(
        cv,
        x0=5,
        y0=51,
        x1=90,
        y1=67,
        bg=c("ink", 0),
        frame_outer=c("orange", 3),
        frame_hi=c("yellow", 5),
        soffit=c("kuro", 0),
    )
    # Rune Sword + Shield Emblem (x=10..21, y=53..63)
    cv.outline_box(11, 54, 20, 63, c("blue", 3), c("yellow", 4), hi=c("yellow", 5))
    cv.vline(15, 52, 64, c("glass", 6))  # glowing rune blade
    cv.hline(13, 18, 56, c("yellow", 5))  # crossguard

    # Crisp 9x11 Hangul: "각성장비"
    draw_hangul(cv, 26, 53, "각성장비", fg=c("white", 6), sh=c("orange", 2), spacing=3)

    # 1F Striped Awning + Luminous Weapon/Potion Showcases (y=67..90)
    cv.rect(bx0 + 1, 67, bx1 - 1, 90, c("kuro", 2))
    # Tactical crimson & dark-slate awning (y=67..72)
    for ax in range(5, 90):
        stripe = ((ax - 5) // 5) % 2
        col_top = c("red", 3) if stripe == 0 else c("kuro", 3)
        col_bot = c("red", 2) if stripe == 0 else c("kuro", 1)
        cv.rect(ax, 67, ax + 1, 70, col_top)
        cv.px(ax, 70, col_bot)
        cv.px(ax, 71, c("yellow", 4) if ax % 2 == 0 else col_bot)

    # Left Showcase (x=9..37, y=73..89): Glowing Rune Greatsword & Knight Shield
    cv.outline_box(9, 73, 37, 89, c("navy", 0), c("steel", 4), hi=c("yellow", 4))
    cv.hline(12, 34, 75, c("glass", 6))
    # Glowing cyan rune greatsword (diagonal/upright)
    cv.rect(15, 76, 17, 86, c("glass", 5))
    cv.vline(16, 76, 85, c("white", 6))
    cv.hline(13, 20, 84, c("yellow", 5))
    cv.vline(16, 85, 88, c("orange", 3))
    # Golden-rimmed heater shield
    cv.outline_box(23, 77, 33, 87, c("blue", 3), c("yellow", 4), hi=c("yellow", 5))
    cv.hline(25, 31, 82, c("white", 6))
    cv.vline(28, 79, 85, c("white", 6))

    # Center Heavy Shop Door (x=40..55, y=73..90)
    cv.outline_box(40, 73, 55, 90, c("wood", 3), c("darkwood", 0), hi=c("wood", 5))
    draw_glass_pane(cv, 43, 75, 52, 83, ramp="glass", dark_i=2, mid_i=4, refl_i=5, hi_i=6)
    cv.hline(45, 50, 79, c("yellow", 5))  # OPEN plaque
    cv.px(52, 84, c("yellow", 5))

    # Right Showcase (x=58..86, y=73..89): Luminous Red/Blue/Green Potion Flasks
    cv.outline_box(58, 73, 86, 89, c("navy", 0), c("steel", 4), hi=c("yellow", 4))
    cv.hline(60, 84, 83, c("wood", 5))  # display shelf
    # 3 glowing potion flasks on shelf
    potions = [(62, "red", 4, 5), (70, "glass", 5, 6), (78, "green", 4, 5)]
    for px, pr, lo, hi in potions:
        cv.hline(px + 1, px + 3, 77, c("cream", 5))  # cork/neck
        cv.rect(px, 78, px + 4, 83, c(pr, lo))
        cv.px(px + 1, 79, c(pr, hi))
        cv.px(px + 1, 80, c("white", 6))
    # Lower shelf elixir crates
    cv.rect(62, 85, 70, 88, c("cedar", 4))
    cv.rect(73, 85, 82, 88, c("teal", 4))

    # Stone Threshold & Plinth (y=89..93)
    cv.outline_box(bx0 - 1, 89, bx1 + 1, 93, c("stone", 4), c("kuro", 0), hi=c("stone", 5))

    return {
        "id": "hg-bld-artifact-armory-shop",
        "name": "각성자 전용 무구·포션 상점",
        "type": "building",
        "w": 6,
        "h": 6,
        "tags": ["hunter-gate", "building", "korean", "shop", "armory", "potion"],
        "description": "선명한 각성장비 한글 간판과 1층 발광 쇼윈도에 마검·방패·회복 포션이 진열된 각성자 전용 무구 상점.",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 5. hg-bld-awakening-clinic (6x7 = 96x112) — 이능력 치유·마력 회복 센터 (치유센터)
# ---------------------------------------------------------------------------
def build_awakening_clinic() -> dict:
    cv = Canvas(6, 7)  # 96 x 112
    bx0, bx1 = 4, 91

    cv.rect(bx1, 6, 95, 110, c("asphalt", 0))
    cv.rect(bx0 + 3, 108, 95, 111, c("asphalt", 0))

    # 3/4 Clean Clinical White & Mint-Teal Parapet Roof (y=4..30)
    draw_recessed_roof(cv, bx0, 4, bx1, 30, parapet_ramp="coolwhite", deck_ramp="lane", cornice_hi=c("white", 6))
    cv.hline(bx0 - 1, bx1 + 1, 28, c("teal", 4))
    # Left medical elevator housing
    draw_penthouse(cv, 9, 1, w=18, h=16, wall_ramp="coolwhite", roof_ramp="white", accent=c("teal", 4))
    # Center cryo-mana oxygen tank + med-cross pad
    cv.outline_box(32, 10, 56, 20, c("white", 6), c("coolwhite", 1), hi=c("white", 6), sh=c("coolwhite", 3))
    cv.rect(41, 12, 47, 18, c("teal", 4))
    cv.hline(39, 49, 14, c("teal", 4))
    # Right clean hospital HEPA condenser
    draw_ac_unit(cv, 66, 11, body_ramp="white", dark_ramp="coolwhite")

    # Clinical Ceramic Composite Facade (y=30..105)
    cv.outline_box(bx0, 30, bx1, 106, c("coolwhite", 5), c("coolwhite", 0), hi=c("white", 6))
    # Vertical panel seams + soothing emerald-teal accent stripe on left pier
    cv.rect(bx0 + 2, 31, bx0 + 6, 105, c("teal", 4))
    cv.vline(bx0 + 2, 31, 105, c("teal", 5))
    for py in range(38, 65, 9):
        cv.hline(bx0 + 6, bx1 - 1, py, c("coolwhite", 3))

    # 3F & 2F Recovery Ward Ribbon Windows (y=33..63)
    for wy0, wy1 in [(33, 46), (49, 62)]:
        cv.outline_box(13, wy0, 86, wy1, c("coolwhite", 2), c("coolwhite", 1), hi=c("white", 6))
        for bi in range(3):
            gx0 = 15 + bi * 23
            gx1 = gx0 + 21
            draw_glass_pane(cv, gx0, wy0 + 1, gx1, wy1 - 1, ramp="glass", dark_i=2, mid_i=4, refl_i=5, hi_i=6)
            # Glowing cyan bio-recovery capsule silhouette inside ward
            cv.hline(gx0 + 3, gx1 - 3, wy1 - 3, c("teal", 5))
            cv.rect(gx0 + 5, wy1 - 5, gx1 - 5, wy1 - 3, c("white", 6))

    # Korean Medical Fascia Signboard: "치유센터" (y=64..80)
    draw_signboard(
        cv,
        x0=5,
        y0=64,
        x1=90,
        y1=80,
        bg=c("teal", 0),
        frame_outer=c("teal", 4),
        frame_hi=c("white", 6),
        soffit=c("coolwhite", 1),
    )
    # Green/Cyan Luminous Medical Cross Emblem (x=10..22, y=66..77)
    cv.outline_box(10, 66, 22, 78, c("white", 6), c("teal", 4))
    cv.rect(14, 68, 18, 76, c("green", 4))
    cv.rect(12, 70, 20, 74, c("green", 4))
    cv.rect(15, 69, 17, 75, c("teal", 5))
    cv.hline(13, 19, 71, c("teal", 5))

    # Crisp 9x11 Hangul: "치유센터"
    draw_hangul(cv, 27, 66, "치유센터", fg=c("white", 6), sh=c("teal", 2), spacing=3)

    # 1F Emergency Canopy, Sliding Glass Doors & Mana Stasis Pod Showcase (y=80..105)
    # Left/Center Emergency Entrance Canopy + Sliding Doors (x=10..56)
    cv.outline_box(9, 81, 57, 86, c("teal", 4), c("teal", 1), hi=c("teal", 5))
    cv.hline(12, 54, 83, c("white", 6))
    cv.outline_box(11, 86, 55, 105, c("coolwhite", 3), c("coolwhite", 1), hi=c("white", 6))
    draw_glass_pane(cv, 14, 88, 32, 104, ramp="glass", dark_i=2, mid_i=4, refl_i=5, hi_i=6)
    draw_glass_pane(cv, 34, 88, 52, 104, ramp="glass", dark_i=2, mid_i=4, refl_i=5, hi_i=6)
    cv.vline(33, 88, 104, c("coolwhite", 1))
    # Green cross decals on sliding doors
    for dx in [22, 42]:
        cv.hline(dx - 1, dx + 2, 95, c("green", 4))
        cv.vline(dx, 94, 97, c("green", 4))

    # Right Window (x=60..86): Luminous Cylindrical Mana-Regen Pod Bay
    cv.outline_box(60, 82, 86, 103, c("navy", 1), c("coolwhite", 2), hi=c("white", 6))
    # Glowing vertical recovery pod inside
    cv.outline_box(67, 85, 79, 101, c("teal", 4), c("white", 5), hi=c("white", 6))
    cv.rect(69, 88, 77, 98, c("teal", 5))
    cv.vline(71, 89, 97, c("white", 6))
    cv.rect(66, 84, 80, 87, c("coolwhite", 4))
    cv.rect(66, 99, 80, 102, c("coolwhite", 4))

    # Barrier-free Ambulance Access Ramp & Clean Plinth (y=104..109)
    cv.outline_box(bx0 - 1, 104, bx1 + 1, 109, c("coolwhite", 4), c("coolwhite", 1), hi=c("white", 6))
    cv.rect(16, 105, 50, 109, c("lane", 5))
    cv.hline(16, 50, 105, c("yellow", 4))  # tactile safety strip

    return {
        "id": "hg-bld-awakening-clinic",
        "name": "이능력 치료·마력 회복 센터",
        "type": "building",
        "w": 6,
        "h": 7,
        "tags": ["hunter-gate", "building", "korean", "clinic", "hospital", "healing"],
        "description": "녹색·청록 마력 십자 마크와 선명한 치유센터 한글 간판, 회복 캡슐 포드와 응급 슬라이딩 입구를 갖춘 치료 센터.",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 6. hg-bld-raid-outpost-bunker (6x5 = 96x80) — 게이트 앞 현장 지휘 컨테이너 전초기지
# ---------------------------------------------------------------------------
def build_raid_outpost_bunker() -> dict:
    cv = Canvas(6, 5)  # 96 x 80

    # Ground contact shadows for main armored container (x=3..62) & side tent (x=60..92)
    cv.rect(6, 73, 94, 77, c("asphalt", 0))
    cv.rect(61, 32, 94, 75, c("asphalt", 0))

    # --- Left/Main Armored Modular Command Container (x=3..62, y=16..74) ---
    # 3/4 Corrugated Container Roof (y=16..34)
    cv.outline_box(3, 16, 62, 35, c("kuro", 3), c("kuro", 0), hi=c("steel", 4), sh=c("kuro", 1))
    for rx in range(7, 59, 4):
        cv.vline(rx, 18, 33, c("kuro", 2))
        cv.vline(rx + 1, 18, 33, c("kuro", 4))
    # Yellow/dark corner twist-lock casting blocks & hazard trim
    for cx in [3, 57]:
        cv.outline_box(cx, 16, cx + 5, 20, c("yellow", 4), c("kuro", 0))
        cv.outline_box(cx, 31, cx + 5, 35, c("yellow", 4), c("kuro", 0))

    # Rooftop Parabolic Satellite Dish + Gate-Wave Sensor Mast (y=2..24)
    # Tripod mount
    cv.vline(21, 12, 23, c("steel", 3))
    cv.px(19, 22, c("kuro", 1))
    cv.px(23, 22, c("kuro", 1))
    # Parabolic dish bowl (3/4 angled up-right)
    cv.ellipse_fill(21, 10, 9, 7, c("coolwhite", 3))
    cv.ellipse_fill(20, 9, 7, 5, c("white", 5))
    cv.ellipse_fill(22, 10, 4, 3, c("coolwhite", 2))
    cv.hline(21, 27, 8, c("steel", 5))
    cv.px(27, 7, c("glass", 6))  # feed horn
    # Sensor mast + red/cyan gate alarm beacons
    cv.vline(44, 3, 22, c("steel", 4))
    cv.hline(40, 49, 7, c("steel", 5))
    cv.rect(43, 2, 46, 5, c("red", 5))
    cv.px(40, 6, c("glass", 6))
    cv.px(48, 6, c("yellow", 5))
    # Armored power pack on roof right
    cv.outline_box(48, 19, 59, 29, c("midori", 2), c("kuro", 0), hi=c("midori", 4))

    # Front Corrugated Armored Wall (x=3..62, y=35..74)
    cv.outline_box(3, 35, 62, 74, c("kuro", 2), c("kuro", 0), hi=c("steel", 3))
    for vx in range(6, 60, 4):
        cv.vline(vx, 37, 71, c("kuro", 1))
        cv.vline(vx + 1, 37, 71, c("kuro", 3))
    # Yellow/black hazard stripe band along upper fascia & lower skirt
    for hx in range(4, 61):
        hz = c("yellow", 4) if ((hx + 1) // 3) % 2 == 0 else c("kuro", 0)
        cv.px(hx, 36, hz)
        cv.px(hx, 37, hz)
        cv.px(hx, 71, hz)

    # Armored Radar Slit Window + KHA "01" Plaque on Left (x=8..31)
    cv.outline_box(8, 41, 31, 54, c("navy", 0), c("steel", 4), hi=c("steel", 5))
    draw_glass_pane(cv, 10, 43, 29, 52, ramp="teal", dark_i=1, mid_i=2, refl_i=4, hi_i=5)
    # Green/red gate radar sweep inside slit window
    cv.ellipse_fill(19, 48, 5, 3, c("teal", 3))
    cv.px(20, 47, c("red", 5))
    cv.hline(12, 27, 50, c("teal", 5))
    # Golden KHA "G-01" stencil plaque + sandbag barricade at left foot
    cv.outline_box(9, 56, 30, 65, c("navy", 0), c("yellow", 4))
    # "G"
    cv.hline(12, 16, 58, c("yellow", 5))
    cv.vline(12, 58, 63, c("yellow", 5))
    cv.hline(12, 16, 62, c("yellow", 5))
    cv.vline(15, 60, 63, c("yellow", 5))
    cv.px(14, 60, c("yellow", 5))
    # "-"
    cv.hline(17, 19, 60, c("glass", 5))
    # "01"
    cv.outline_box(20, 58, 24, 63, c("navy", 0), c("white", 6))
    cv.vline(26, 58, 63, c("white", 6))
    cv.px(25, 59, c("white", 6))
    for sy in [68, 71]:
        for sx in [6, 15, 24]:
            cv.outline_box(sx, sy, sx + 9, sy + 4, c("straw", 3), c("straw", 1), hi=c("straw", 4))

    # Heavy Blast-Proof Steel Bulkhead Door (x=35..56, y=41..73)
    cv.outline_box(35, 41, 56, 73, c("steel", 3), c("kuro", 0), hi=c("steel", 5), sh=c("steel", 1))
    cv.outline_box(38, 44, 53, 70, c("steel", 2), c("kuro", 1), hi=c("steel", 4))
    # Locking wheel + blue biometric keypad
    cv.ellipse_fill(43, 57, 3, 3, c("yellow", 4))
    cv.px(43, 57, c("kuro", 0))
    cv.rect(57, 53, 60, 58, c("kuro", 0))
    cv.px(58, 54, c("glass", 6))

    # --- Right Tactical Operations Canopy Tent (x=60..92, y=25..73) ---
    # Tent steel support poles
    cv.vline(62, 43, 73, c("steel", 4))
    cv.vline(89, 43, 73, c("steel", 3))
    cv.vline(76, 45, 73, c("steel", 4))
    # 3/4 Sloped olive-slate tactical tarp roof (y=25..45)
    for ty in range(25, 43):
        shift = (ty - 25) // 3
        tx0 = 60
        tx1 = min(93, 86 + shift)
        col = c("midori", 4 if ty < 32 else 3)
        if (ty - 25) % 5 == 0:
            col = c("midori", 2)
        cv.hline(tx0, tx1, ty, col)
    cv.hline(60, 86, 25, c("midori", 5))
    # Front scalloped/reinforced valence flap (y=42..46)
    cv.outline_box(60, 42, 92, 46, c("midori", 2), c("midori", 0), hi=c("yellow", 4))

    # Rubber tactical floor mat under tent + Glowing Blue Gate Holotable
    cv.rect(62, 62, 90, 73, c("tarmac", 1))
    # Holotable (x=66..86, y=54..69)
    cv.outline_box(66, 55, 86, 65, c("navy", 1), c("steel", 4), hi=c("glass", 5))
    cv.rect(68, 57, 84, 63, c("glass", 5))
    cv.ellipse_fill(76, 59, 4, 2, c("white", 6))
    cv.px(76, 59, c("red", 5))  # red gate vortex marker on holomap
    cv.rect(68, 65, 70, 71, c("steel", 2))
    cv.rect(82, 65, 84, 71, c("steel", 2))

    return {
        "id": "hg-bld-raid-outpost-bunker",
        "name": "게이트 앞 현장 지휘 컨테이너 전초기지",
        "type": "building",
        "w": 6,
        "h": 5,
        "tags": ["hunter-gate", "building", "outpost", "bunker", "container", "raid"],
        "description": "옥상 위성 안테나와 센서 마스트, 장갑 격벽 철문, 홀로그램 작전 테이블이 놓인 천막을 갖춘 게이트 현장 지휘 전초기지.",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 7. hg-veh-guild-suv-black (4x2 = 64x32, car-side) — 방탄 리무진 SUV
# ---------------------------------------------------------------------------
def build_guild_suv_black() -> dict:
    cv = Canvas(4, 2)  # 64 x 32 (strict car-side 4x2, body length 58px x=3..61)

    # Solid ground contact shadow under chassis
    cv.ellipse_fill(32, 28, 28, 3, c("asphalt", 0))
    cv.rect(6, 26, 59, 30, c("asphalt", 0))

    # 3/4 Roof Plane (visible ~32% height, y=5..12, x=9..44)
    cv.rect(9, 6, 43, 12, c("kuro", 2))
    cv.hline(10, 42, 5, c("kuro", 0))
    cv.hline(10, 42, 6, c("kuro", 4))  # silver roof rail highlight
    cv.hline(11, 41, 11, c("kuro", 5))  # glossy roof edge highlight
    # Panoramic tinted sunroof on 3/4 roof plane
    cv.outline_box(19, 7, 36, 11, c("glass", 1), c("kuro", 0), hi=c("glass", 3))
    # Shark-fin satcom antenna
    cv.rect(12, 4, 15, 6, c("kuro", 1))

    # Sloped Armored Windshield (x=42..51, y=7..15) + Hood 3/4 Top Plane (x=48..59, y=13..17)
    for wy in range(7, 15):
        wx1 = 43 + (wy - 7)
        cv.hline(41, wx1, wy, c("glass", 2))
        cv.px(wx1, wy, c("kuro", 0))
        if wy in (9, 10, 11):
            cv.px(wx1 - 2, wy, c("glass", 5))
    # Sculpted armored hood top plane
    cv.rect(48, 14, 59, 17, c("kuro", 3))
    cv.hline(49, 58, 14, c("kuro", 5))
    cv.hline(49, 60, 13, c("kuro", 0))

    # Cabin Side Pillars & Tinted VIP Windows (x=8..44, y=11..17)
    cv.rect(7, 11, 45, 18, c("kuro", 1))
    # Rear cargo window, VIP center window, front driver window
    for wx0, wx1 in [(9, 18), (20, 31), (33, 43)]:
        draw_glass_pane(cv, wx0, 12, wx1, 17, ramp="glass", dark_i=0, mid_i=1, refl_i=4, hi_i=5)
    # Chrome window beltline trim
    cv.hline(8, 46, 17, c("steel", 5))

    # Lower Armored SUV Body, Fender Flares & Bumper (x=3..61, y=17..25)
    cv.rect(4, 18, 60, 25, c("kuro", 1))
    cv.hline(5, 59, 18, c("kuro", 3))  # shoulder crease highlight
    cv.vline(3, 15, 24, c("kuro", 0))
    cv.vline(60, 15, 25, c("kuro", 0))
    # Chrome running board skirt between wheels
    cv.hline(21, 43, 24, c("steel", 4))
    cv.hline(21, 43, 25, c("kuro", 0))
    # Door seams & chrome handles
    cv.vline(19, 12, 24, c("kuro", 0))
    cv.vline(32, 12, 24, c("kuro", 0))
    cv.hline(22, 25, 19, c("steel", 5))
    cv.hline(34, 37, 19, c("steel", 5))

    # Golden Hunter/Guild Crest Emblem on VIP Door (x=25..30, y=19..23)
    cv.rect(26, 19, 30, 23, c("yellow", 4))
    cv.px(27, 20, c("yellow", 5))
    cv.px(28, 20, c("white", 6))

    # Rear Taillight (left) & Front Chrome Bull-Grille + Matrix LED Headlight (right)
    cv.rect(3, 18, 5, 22, c("red", 4))
    cv.px(4, 19, c("red", 5))
    # Front LED DRL + armoured chrome grille
    cv.rect(55, 17, 59, 20, c("glass", 6))
    cv.px(56, 20, c("yellow", 5))
    cv.rect(58, 17, 61, 24, c("steel", 4))
    cv.hline(58, 60, 19, c("kuro", 1))
    cv.hline(58, 60, 21, c("kuro", 1))

    # Wheel Arches + 5-Spoke Alloy Wheels (Rear cx=14, Front cx=49, cy=24)
    for wcx in [14, 49]:
        cv.ellipse_fill(wcx, 24, 6, 5, c("kuro", 0))
        cv.ellipse_fill(wcx, 24, 5, 5, c("kuro", 1))
        cv.ellipse_fill(wcx, 24, 3, 3, c("steel", 4))
        cv.px(wcx - 1, 23, c("steel", 6))
        cv.px(wcx + 1, 25, c("steel", 2))
        cv.px(wcx, 24, c("kuro", 1))

    return {
        "id": "hg-veh-guild-suv-black",
        "name": "길드 방탄 리무진 SUV",
        "type": "vehicle",
        "w": 4,
        "h": 2,
        "urbanClass": "car-side",
        "tags": ["hunter-gate", "vehicle", "suv", "guild", "car-side"],
        "description": "선루프가 있는 3/4 루프와 황금 길드 문장, 크롬 러닝보드와 방탄 그릴을 갖춘 검은색 길드 리무진 SUV.",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 8. hg-tree-plaza-ginkgo (3x4 = 48x64, tree-boulevard) — 황금 은행나무 가로수
# ---------------------------------------------------------------------------
def build_plaza_ginkgo() -> dict:
    cv = Canvas(3, 4)  # 48 x 64 (strict tree-boulevard 3x4)

    # 3/4 Carved Granite Plaza Curb Planter + Cast-Iron Tree Grate (y=50..62)
    cv.ellipse_fill(24, 58, 19, 4, c("asphalt", 0))
    cv.outline_box(9, 52, 39, 60, c("stone", 5), c("stone", 1), hi=c("stone", 6), sh=c("stone", 3))
    # Dark soil & cast-iron grate inside planter top plane
    cv.rect(12, 53, 36, 57, c("kuro", 1))
    for gx in range(14, 35, 3):
        cv.vline(gx, 53, 57, c("kuro", 3))
    # Fallen golden ginkgo leaves on planter & sidewalk edge
    for lx, ly in [(14, 55), (17, 56), (30, 54), (33, 56), (7, 58), (40, 59)]:
        cv.rect(lx, ly, lx + 2, ly + 1, c("yellow", 4))

    # Furrowed Bark Trunk + Root Flare + Upper Branch Forks (x=20..28, y=32..56)
    cv.rect(21, 35, 27, 55, c("darkwood", 2))
    # Root flare
    cv.rect(19, 52, 29, 56, c("darkwood", 2))
    cv.px(20, 53, c("wood", 4))
    cv.px(27, 54, c("darkwood", 1))
    # sunlit left bark ridge + furrowed shadow right
    cv.vline(21, 36, 55, c("darkwood", 0))
    cv.vline(22, 36, 54, c("wood", 4))
    cv.vline(23, 37, 53, c("wood", 3))
    cv.vline(26, 36, 55, c("darkwood", 0))
    # Branch forks reaching into foliage recesses
    for step in range(6):
        cv.rect(21 - step, 38 - step, 23 - step, 40 - step, c("darkwood", 2))
        cv.rect(25 + step, 39 - step, 27 + step, 41 - step, c("darkwood", 1))

    # Multi-lobed Clustered Golden Ginkgo Canopy (9 lush boulevard lobes filling x=3..45, y=2..42)
    def leaf_tuft(
        cx: int,
        cy: int,
        rx: int,
        ry: int,
        edge_col: tuple,
        tone_lo: tuple,
        tone_mid: tuple,
        tone_hi: tuple,
        seed: int,
    ) -> None:
        # Outer scalloped dark-amber leaf contour + overlapping sub-lobes
        cv.ellipse_fill(cx, cy, rx + 1, ry + 1, edge_col)
        cv.ellipse_fill(cx - rx // 2, cy, max(3, rx * 2 // 3) + 1, max(3, ry * 2 // 3) + 1, edge_col)
        cv.ellipse_fill(cx + rx // 2, cy + 1, max(3, rx * 2 // 3) + 1, max(3, ry * 2 // 3) + 1, edge_col)

        offsets = [
            (0, 0, rx, ry, tone_lo),
            (-rx // 2, 0, max(3, rx * 2 // 3), max(3, ry * 2 // 3), tone_mid),
            (rx // 2, 1, max(3, rx * 2 // 3), max(3, ry * 2 // 3), tone_lo),
            (-rx // 3, -ry // 3, max(3, rx * 2 // 3), max(3, ry * 2 // 3), tone_mid),
            (rx // 4, -ry // 3, max(3, rx // 2), max(3, ry // 2), tone_mid),
            (-rx // 4, -ry // 2, max(2, rx // 2), max(2, ry // 2), tone_hi),
        ]
        for dx, dy, crx, cry, col in offsets:
            cv.ellipse_fill(cx + dx, cy + dy, crx, cry, col)
        # Organic 2x2 fan-leaf clusters & deep pocket shadows
        for k in range(8):
            hx = cx - rx + 2 + ((k * 5 + seed) % max(4, rx + 3))
            hy = cy - ry + 1 + ((k * 3 + seed) % max(3, ry))
            cv.rect(hx, hy, hx + 2, hy + 2, tone_hi)
            sx = cx - rx // 2 + ((k * 7 + seed) % max(4, rx + 2))
            sy = cy + 2 + ((k * 3 + seed) % max(3, max(2, ry - 1)))
            cv.rect(sx, sy, sx + 2, sy + 2, edge_col)

    edge = c("cha", 1)
    # Lower/outer wide boulevard lobes
    leaf_tuft(10, 31, 7, 7, edge, c("orange", 2), c("orange", 4), c("yellow", 4), 3)
    leaf_tuft(38, 32, 7, 7, edge, c("orange", 1), c("orange", 3), c("yellow", 3), 9)
    leaf_tuft(24, 34, 9, 7, edge, c("orange", 2), c("orange", 3), c("yellow", 4), 5)

    # Mid-tier wide ginkgo lobes
    leaf_tuft(11, 20, 8, 8, edge, c("orange", 3), c("yellow", 4), c("yellow", 5), 11)
    leaf_tuft(37, 21, 8, 8, edge, c("orange", 2), c("yellow", 3), c("yellow", 4), 17)
    leaf_tuft(24, 23, 10, 8, edge, c("orange", 3), c("yellow", 4), c("yellow", 5), 23)

    # Upper shoulder & sunlit crown apex lobes (matching keyaki 3x4 silhouette!)
    leaf_tuft(16, 12, 7, 6, edge, c("yellow", 3), c("yellow", 4), c("yellow", 5), 29)
    leaf_tuft(32, 13, 7, 6, edge, c("orange", 3), c("yellow", 4), c("yellow", 5), 37)
    leaf_tuft(24, 9, 8, 6, edge, c("yellow", 3), c("yellow", 4), c("yellow", 5), 41)

    # Crisp sunlit ginkgo fan-leaf highlights on top-left crown
    for hx, hy in [(21, 3), (24, 4), (13, 8), (16, 9), (7, 16), (10, 15), (19, 16), (28, 10)]:
        cv.rect(hx, hy, hx + 2, hy + 2, c("yellow", 5))
        cv.px(hx, hy, c("cream", 6))

    return {
        "id": "hg-tree-plaza-ginkgo",
        "name": "협회 광장 황금 은행나무 가로수",
        "type": "organic",
        "w": 3,
        "h": 4,
        "urbanClass": "tree-boulevard",
        "tags": ["hunter-gate", "tree", "ginkgo", "plaza", "tree-boulevard"],
        "description": "화강석 광장 연석과 보호판 위에 다층 군집 수관으로 풍성하게 물든 황금 은행나무 가로수.",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 9. hg-prop-rank-board-kiosk (3x3 = 48x48) — 게이트 위험도·헌터 랭킹 키오스크
# ---------------------------------------------------------------------------
def build_rank_board_kiosk() -> dict:
    cv = Canvas(3, 3)  # 48 x 48

    # Ground contact shadow
    cv.rect(8, 43, 43, 46, c("asphalt", 0))
    cv.rect(39, 10, 43, 45, c("asphalt", 0))

    # 3/4 Heavy Granite & Titanium Plinth Base (x=6..40, y=36..44)
    cv.outline_box(6, 37, 40, 45, c("kuro", 2), c("kuro", 0), hi=c("steel", 4), sh=c("kuro", 1))
    cv.hline(9, 37, 42, c("glass", 5))  # cyan underglow LED strip

    # Main Kiosk Cabinet Body + 3/4 Angled Top Canopy Hood (x=7..39, y=4..38)
    cv.outline_box(7, 4, 39, 11, c("kuro", 4), c("kuro", 0), hi=c("steel", 6), sh=c("kuro", 2))
    # Dual emergency gate-alert beacons on roof corners
    cv.outline_box(9, 2, 13, 5, c("red", 5), c("red", 1))
    cv.outline_box(33, 2, 37, 5, c("glass", 6), c("blue", 2))
    # Golden KHA crest on top hood
    cv.outline_box(20, 5, 26, 10, c("yellow", 4), c("orange", 2), hi=c("yellow", 5))
    cv.px(23, 7, c("white", 6))

    # Kiosk Steel Frame + High-Contrast OLED Display (x=7..39, y=10..38)
    cv.outline_box(7, 10, 39, 38, c("kuro", 3), c("kuro", 0), hi=c("steel", 4))
    cv.outline_box(9, 12, 37, 33, c("ink", 0), c("glass", 5))

    # Left OLED Half (x=11..22): Real-time Gate Hazard Radar ("S-GATE RED")
    cv.rect(11, 14, 22, 17, c("red", 3))
    cv.hline(12, 21, 15, c("white", 6))
    cv.ellipse_fill(16, 23, 4, 4, c("red", 2))
    cv.ellipse_fill(16, 23, 2, 2, c("red", 5))
    cv.px(16, 23, c("yellow", 5))
    # Mana wave bar graph
    for bx, bh, col in [(12, 3, "green"), (14, 4, "yellow"), (16, 5, "orange"), (18, 6, "red"), (20, 7, "red")]:
        cv.rect(bx, 31 - bh, bx + 1, 31, c(col, 4))

    # Divider line
    cv.vline(23, 13, 32, c("blue", 2))

    # Right OLED Half (x=25..35): Hunter S-Rank Leaderboard Bars
    cv.rect(25, 14, 35, 17, c("blue", 3))
    cv.hline(26, 34, 15, c("glass", 6))
    ranks = [
        (19, 9, c("yellow", 5)),   # #1 S-Rank Gold
        (22, 8, c("glass", 5)),    # #2 S-Rank Cyan
        (25, 7, c("orange", 4)),   # #3 S-Rank Bronze
        (28, 6, c("blue", 4)),     # #4 A-Rank
    ]
    for ry, rw, rcol in ranks:
        cv.px(25, ry, rcol)
        cv.hline(27, 27 + rw, ry, rcol)
        cv.hline(27, 35, ry + 1, c("navy", 2))

    # Angled 3/4 Hunter ID Card Reader Shelf (y=33..37)
    cv.outline_box(9, 33, 37, 37, c("steel", 3), c("kuro", 0), hi=c("steel", 5))
    cv.rect(13, 34, 24, 36, c("glass", 4))
    cv.rect(28, 34, 33, 36, c("green", 4))

    return {
        "id": "hg-prop-rank-board-kiosk",
        "name": "게이트 위험도·헌터 랭킹 키오스크",
        "type": "prop",
        "w": 3,
        "h": 3,
        "tags": ["hunter-gate", "prop", "kiosk", "led", "ranking", "gate-alert"],
        "description": "실시간 적색 게이트 파동 레이더와 S급 헌터 랭킹 보드를 표시하는 대형 광장 LED 키오스크.",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 10. hg-prop-supply-crate-pallet (3x2 = 48x32) — 강화 합금 보급 상자 팔레트
# ---------------------------------------------------------------------------
def build_supply_crate_pallet() -> dict:
    cv = Canvas(3, 2)  # 48 x 32

    # Ground contact shadow
    cv.rect(5, 26, 46, 30, c("asphalt", 0))

    # 3/4 Heavy Alloy/Composite Forklift Pallet Base (x=3..44, y=20..28)
    # Top pallet deck plane
    cv.outline_box(3, 20, 44, 25, c("steel", 4), c("kuro", 0), hi=c("steel", 5))
    for sy in [21, 23]:
        cv.hline(5, 42, sy, c("kuro", 2))
    # Front pallet face with 2 dark forklift tine pockets
    cv.outline_box(3, 24, 44, 28, c("steel", 2), c("kuro", 0))
    cv.rect(8, 25, 19, 27, c("kuro", 0))
    cv.rect(28, 25, 39, 27, c("kuro", 0))
    cv.px(4, 25, c("yellow", 4))
    cv.px(42, 25, c("yellow", 4))

    # Left/Back: Large Armored Mana-Ammo Alloy Trunk (x=5..28, y=5..22)
    # 3/4 ribbed lid top plane (y=5..12)
    cv.outline_box(5, 5, 28, 12, c("navy", 3), c("kuro", 0), hi=c("navy", 4), sh=c("navy", 2))
    for rx in [9, 14, 19, 24]:
        cv.vline(rx, 6, 11, c("navy", 2))
    # Reinforced steel corner bumpers on lid
    for cx in [5, 25]:
        cv.rect(cx, 5, cx + 3, 7, c("steel", 5))
        cv.rect(cx, 10, cx + 3, 12, c("steel", 4))
    # Front armored trunk face (y=12..22)
    cv.outline_box(5, 12, 28, 22, c("navy", 2), c("kuro", 0), hi=c("steel", 4), sh=c("navy", 1))
    # Brass latches + Golden KHA Star Stencil + Cyan Mana Charge Bar
    cv.rect(9, 12, 11, 15, c("yellow", 4))
    cv.rect(22, 12, 24, 15, c("yellow", 4))
    cv.outline_box(13, 14, 20, 20, c("navy", 1), c("yellow", 4))
    cv.hline(15, 18, 17, c("yellow", 5))
    cv.vline(16, 15, 19, c("white", 6))
    cv.hline(7, 12, 18, c("glass", 5))

    # Right/Front: Compact Cryo-Potion Alloy Case (x=25..42, y=9..23)
    cv.rect(25, 11, 27, 23, c("asphalt", 0))  # overlap cast shadow onto left crate
    # 3/4 lid top plane
    cv.outline_box(26, 9, 42, 15, c("kuro", 4), c("kuro", 0), hi=c("steel", 5), sh=c("kuro", 2))
    cv.hline(29, 39, 11, c("teal", 4))
    # Front face with luminous armoured glass potion viewport
    cv.outline_box(26, 14, 42, 23, c("kuro", 2), c("kuro", 0), hi=c("steel", 4))
    cv.outline_box(28, 16, 40, 21, c("ink", 0), c("teal", 4))
    # 3 glowing potion ampoules inside viewport (red, cyan, green)
    cv.rect(30, 17, 32, 20, c("red", 5))
    cv.rect(33, 17, 35, 20, c("glass", 6))
    cv.rect(36, 17, 38, 20, c("green", 5))

    # Yellow heavy-duty ratchet strap securing cargo over top & front
    cv.vline(17, 5, 12, c("orange", 4))
    cv.vline(34, 9, 15, c("yellow", 4))
    cv.vline(34, 15, 24, c("orange", 3))

    return {
        "id": "hg-prop-supply-crate-pallet",
        "name": "협회 강화 합금 보급 상자 팔레트",
        "type": "container",
        "w": 3,
        "h": 2,
        "tags": ["hunter-gate", "container", "crate", "pallet", "supply", "potion"],
        "description": "강화 지게차 팔레트 위에 협회 황금 마크가 찍힌 마력 탄약 케이스와 발광 포션 보급함이 결속된 보급 팔레트.",
        "canvas": cv,
    }


def save_preview_sheet_3x(items: list[dict], out_path: Path) -> None:
    """Render all 10 sprites at 3x NEAREST on a clean dark-checkered preview sheet."""
    scale = 3
    pad = 16
    cols = 4
    scaled = []
    for it in items:
        im = it["canvas"].im
        s_im = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        scaled.append((it["id"], s_im))

    rows = (len(scaled) + cols - 1) // cols
    col_ws = [0] * cols
    row_hs = [0] * rows
    for idx, (_, sim) in enumerate(scaled):
        r, col_i = divmod(idx, cols)
        col_ws[col_i] = max(col_ws[col_i], sim.width + pad * 2)
        row_hs[r] = max(row_hs[r], sim.height + pad * 2)

    sheet = Image.new("RGBA", (sum(col_ws) + pad, sum(row_hs) + pad), (32, 30, 48, 255))
    y_off = pad // 2
    for r in range(rows):
        x_off = pad // 2
        for col_i in range(cols):
            idx = r * cols + col_i
            if idx < len(scaled):
                _, sim = scaled[idx]
                px = x_off + (col_ws[col_i] - sim.width) // 2
                py = y_off + (row_hs[r] - sim.height) // 2
                sheet.alpha_composite(sim, (px, py))
            x_off += col_ws[col_i]
        y_off += row_hs[r]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[w15] Saved 3x preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        build_hunter_assoc_hq(),
        build_top_guild_tower(),
        build_mana_crystal_exchange(),
        build_artifact_armory_shop(),
        build_awakening_clinic(),
        build_raid_outpost_bunker(),
        build_guild_suv_black(),
        build_plaza_ginkgo(),
        build_rank_board_kiosk(),
        build_supply_crate_pallet(),
    ]
    verify_and_publish(worker_id="w15", theme_slug="hunter-gate", built_items=items)
    save_preview_sheet_3x(items, Path("/tmp/preview_w15.png"))


if __name__ == "__main__":
    main()
