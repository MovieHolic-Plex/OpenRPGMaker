#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Generator for J15 Japanese Train Station Interior — Batch j15_b06
(선로·신호기·철교·건널목·전차선 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned Japanese railway trackside & crossing props)
  - True 3/4 top-down orthographic RPG perspective matching Form-Class A/B/C rules
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j15-rail-signal-3l", 2, 4, "A"),
    ("jp-j15-rail-bumper-end", 4, 2, "B"),
    ("jp-j15-catenary-mast", 2, 4, "A"),
    ("jp-j15-rail-switch-box", 3, 2, "B"),
    ("jp-j15-fumikiri-light", 2, 4, "A"),
    ("jp-j15-fumikiri-gate", 4, 2, "B"),
    ("jp-j15-relay-hut-rail", 3, 3, "A"),
    ("jp-j15-rail-speed-post", 2, 3, "A"),
    ("jp-j15-rail-track-str", 4, 2, "C"),
    ("jp-j15-rail-track-crs", 4, 2, "C"),
]


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to fable-city.json."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# Shared Trackbed Helpers (for consistent ballast & rail styling across b06)
# ---------------------------------------------------------------------------
def _draw_ballast_bed(cv: Canvas, x0: int, x1: int, y_top: int = 2, y_bot: int = 29) -> None:
    """Draw clustered low/mid-contrast Japanese railway crushed grey gravel ballast."""
    pv = P["pavement"]
    ln = P["lane"]
    st = P["stone"]
    asph = P["asphalt"]

    # Irregular organic shoulder profile that wraps cleanly mod 64
    for x in range(x0, x1 + 1):
        xm = x % 16
        top_off = 1 if xm in (3, 4, 11, 12) else (2 if xm == 7 else 0)
        bot_off = 1 if xm in (1, 2, 9, 10) else (2 if xm == 14 else 0)
        yt = y_top + top_off
        yb = y_bot - bot_off

        # North bevel edge (lit gravel rim)
        cv.set(x, yt, pv[3])
        cv.set(x, yt + 1, ln[3] if (x % 3 != 0) else pv[4])

        # Core ballast fill using 2-3px stone clusters (no 1px salt-and-pepper noise)
        for y in range(yt + 2, yb - 2):
            bx = (x // 2) * 7 + (y // 2) * 13
            h = (bx ^ ((x + y) // 3 * 5)) % 11
            if h in (0, 1):
                c = pv[2]
            elif h in (2, 3, 4):
                c = ln[1]
            elif h in (5, 6, 7):
                c = ln[2]
            elif h in (8, 9):
                c = st[3]
            else:
                c = ln[4]
            cv.set(x, y, c)

        # South 3/4 ballast slope shadow (gives thickness to trackbed mound)
        cv.set(x, yb - 2, pv[2] if (x % 2 == 0) else ln[0])
        cv.set(x, yb - 1, pv[1])
        cv.set(x, yb, asph[2])


def _draw_wooden_sleeper(cv: Canvas, sx: int, y0: int = 4, y1: int = 27) -> None:
    """Draw a 5px-wide weathered creosote wooden sleeper tie tucked into ballast."""
    dw = P["darkwood"]
    wd = P["wood"]
    ea = P["earth"]

    # Outer left/top outline & right/bottom recess shadow
    cv.vline(sx, y0, y1, dw[2])
    cv.vline(sx + 4, y0, y1, dw[1])
    cv.hline(sx, sx + 4, y0, dw[2])
    cv.hline(sx, sx + 4, y1, dw[1])

    # 3/4 lit wood top & weathered grain streaks
    for y in range(y0 + 1, y1):
        grain = (y + sx) % 5
        cv.set(sx + 1, y, wd[3] if grain != 0 else ea[1])
        cv.set(sx + 2, y, wd[2] if grain != 2 else wd[3])
        cv.set(sx + 3, y, dw[4] if grain != 4 else dw[3])
    # Top end bevel highlight
    cv.hline(sx + 1, sx + 3, y0 + 1, ea[1])


def _draw_horizontal_rail(cv: Canvas, x0: int, x1: int, ry: int, sleeper_xs: list[int] | None = None) -> None:
    """Draw a gleaming 4px-tall 3/4 steel rail (ry..ry+3) with Pandrol tie clips."""
    sl = P["steel"]
    kr = P["kuro"]
    ch = P["cha"]

    # Tie plates under rail on each sleeper
    if sleeper_xs:
        for sx in sleeper_xs:
            for px in (sx, sx + 4):
                if x0 <= px <= x1:
                    cv.set(px, ry - 1, kr[2])
                    cv.set(px, ry + 4, kr[1])
            for px in range(sx + 1, sx + 4):
                if x0 <= px <= x1:
                    cv.set(px, ry - 1, ch[2])
                    cv.set(px, ry + 4, kr[0])

    for x in range(x0, x1 + 1):
        # Top back edge of rail head
        cv.set(x, ry, sl[2])
        # Gleaming top running surface of rail head
        cv.set(x, ry + 1, sl[6] if (x % 11 in (2, 3, 4)) else sl[5])
        # Shaded 3/4 front vertical web of steel rail
        cv.set(x, ry + 2, sl[2] if (x % 8 != 0) else sl[1])
        # Dark rail foot & cast shadow onto sleepers/ballast
        cv.set(x, ry + 3, kr[0])


# ---------------------------------------------------------------------------
# 1. jp-j15-rail-signal-3l (2x4 = 32x64, Class A)
# ---------------------------------------------------------------------------
def gen_rail_signal_3l() -> None:
    cv = Canvas(32, 64)
    cn = P["concrete"]
    sl = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    gr = P["green"]
    orng = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    asph = P["asphalt"]

    # Bottom-right opaque ground cast shadow
    cv.fill_rect(18, 57, 28, 61, asph[1])
    cv.fill_rect(22, 55, 27, 57, asph[2])
    cv.hline(10, 26, 62, asph[1])

    # Concrete foundation pedestal (x=7..23, y=49..61) — Class A 5px 3/4 top plane!
    cv.stroke_rect(7, 49, 23, 61, cn[0])
    # 5px 3/4 top face (y=50..54)
    cv.fill_rect(8, 50, 22, 54, cn[4])
    cv.hline(8, 22, 50, cn[5])
    cv.vline(8, 50, 54, cn[5])
    cv.vline(22, 50, 54, cn[3])
    # 1px bright front lip (y=55) + 1px dark bevel shadow (y=56)
    cv.hline(8, 22, 55, cn[6])
    cv.hline(8, 22, 56, cn[1])
    # Vertical front concrete face (y=57..60)
    cv.fill_rect(8, 57, 22, 60, cn[2])
    cv.vline(8, 57, 60, cn[3])
    cv.vline(22, 57, 60, cn[1])

    # Steel base flange & 4 anchor bolts on pedestal top (x=10..20, y=50..53)
    cv.fill_rect(11, 50, 19, 53, sl[2])
    cv.hline(11, 19, 50, sl[4])
    for bx, by in ((11, 50), (19, 50), (11, 53), (19, 53)):
        cv.set(bx, by, sl[5])

    # Rear/side steel maintenance ladder climbing behind mast (x=7..12, y=10..50)
    cv.vline(8, 12, 49, sl[1])
    cv.vline(9, 12, 49, sl[3])
    for ry in range(14, 49, 4):
        cv.hline(9, 12, ry, sl[2])
        cv.set(10, ry - 1, sl[4])
    # Upper safety hoop cage behind signal head
    cv.hline(5, 8, 12, sl[2])
    cv.hline(5, 8, 22, sl[2])
    cv.vline(5, 12, 22, sl[1])

    # Main cylindrical steel signal mast (x=13..18, y=35..52)
    for y in range(34, 52):
        cv.set(13, y, sl[0])
        cv.set(14, y, sl[4])
        cv.set(15, y, sl[6])
        cv.set(16, y, sl[4])
        cv.set(17, y, sl[2])
        cv.set(18, y, sl[0])

    # Yellow-black caution band near lower mast (y=46..49)
    for dy in range(4):
        for dx in range(14, 18):
            is_yl = ((dx + dy) % 4) < 2
            cv.set(dx, 46 + dy, yl[4] if is_yl else kr[1])

    # Mid-mast terminal relay junction box (x=17..24, y=39..46) with 3px 3/4 top lid
    cv.stroke_rect(17, 39, 24, 46, sl[0])
    cv.fill_rect(18, 40, 23, 41, sl[5])
    cv.hline(18, 23, 42, sl[6])
    cv.fill_rect(18, 43, 23, 45, sl[3])
    cv.set(19, 44, yl[4])  # tiny caution sticker

    # White signal ID number plaque ("3A") below signal head (x=11..20, y=34..39)
    cv.stroke_rect(11, 34, 20, 39, kr[1])
    cv.fill_rect(12, 35, 19, 38, wh[6])
    # Pixel glyph '3' and dot
    cv.hline(13, 15, 35, kr[0])
    cv.set(15, 36, kr[0])
    cv.hline(14, 15, 36, kr[0])
    cv.set(15, 37, kr[0])
    cv.hline(13, 15, 38, kr[0])
    cv.vline(17, 35, 38, kr[0])
    cv.set(18, 36, rd[3])

    # Main 3-Aspect Signal Head Housing (x=8..23, y=3..33)
    # Stadium-shaped dark background target plate with 5px 3/4 top cap thickness!
    # Top 3/4 rounded housing cap (y=3..7)
    cv.hline(11, 20, 3, kr[0])
    cv.hline(10, 21, 4, kr[3])
    cv.hline(9, 22, 5, kr[4])
    cv.hline(9, 22, 6, kr[3])
    cv.hline(9, 22, 7, kr[5])  # bright 3/4 front rim of signal head top
    cv.set(8, 5, kr[0])
    cv.set(23, 5, kr[0])
    cv.set(8, 6, kr[0])
    cv.set(23, 6, kr[0])
    cv.set(8, 7, kr[0])
    cv.set(23, 7, kr[0])

    # Front body of target shield (y=8..32) with crisp light border trim
    for y in range(8, 32):
        cv.set(8, y, kr[0])
        cv.set(9, y, wh[3] if 9 <= y <= 30 else kr[2])
        for x in range(10, 22):
            cv.set(x, y, kr[1])
        cv.set(22, y, wh[1] if 9 <= y <= 30 else kr[1])
        cv.set(23, y, kr[0])
    # Rounded bottom rim (y=32..33)
    cv.hline(9, 22, 32, kr[0])
    cv.hline(11, 20, 33, kr[0])

    # Helper for each hooded glowing signal aspect lens (top=Green, mid=Amber, bot=Red)
    def draw_aspect(cy: int, dark_c: RGBA, mid_c: RGBA, bright_c: RGBA, core_c: RGBA) -> None:
        # Protruding 3/4 deep sun visor hood arching over the top of the lens
        cv.hline(12, 19, cy - 4, kr[4])  # lit top surface of hood
        cv.hline(11, 20, cy - 3, kr[3])  # front lip of hood
        cv.hline(11, 20, cy - 2, kr[0])  # deep interior hood shadow
        cv.set(11, cy - 1, kr[0])
        cv.set(20, cy - 1, kr[0])
        cv.set(11, cy, kr[0])
        cv.set(20, cy, kr[0])

        # Glowing circular 6x5 signal lens
        cv.fill_rect(13, cy - 1, 18, cy + 2, mid_c)
        cv.hline(14, 17, cy - 2, dark_c)
        cv.hline(14, 17, cy + 3, dark_c)
        cv.vline(12, cy - 1, cy + 2, dark_c)
        cv.vline(19, cy - 1, cy + 2, dark_c)
        # Bright inner glow + top-left specular core
        cv.fill_rect(14, cy - 1, 17, cy + 1, bright_c)
        cv.set(14, cy - 1, core_c)
        cv.set(15, cy - 1, core_c)
        cv.set(14, cy, core_c)

    # 1) Top lens: Crisp Green (cy=12)
    draw_aspect(12, gr[1], gr[3], gr[4], gr[5])
    # 2) Middle lens: Glowing Amber (cy=20)
    draw_aspect(20, orng[2], orng[4], yl[4], yl[5])
    # 3) Bottom lens: Glowing Red (cy=28)
    draw_aspect(28, rd[1], rd[3], rd[4], rd[5])

    cv.save("jp-j15-rail-signal-3l")


# ---------------------------------------------------------------------------
# 2. jp-j15-rail-bumper-end (4x2 = 64x32, Class B)
# ---------------------------------------------------------------------------
def gen_rail_bumper_end() -> None:
    cv = Canvas(64, 32)
    pv = P["pavement"]
    st = P["stone"]
    cn = P["concrete"]
    sl = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]
    asph = P["asphalt"]

    # Trackbed ballast from left edge x=0 terminating in a raised gravel friction mound at x=42..61
    _draw_ballast_bed(cv, 0, 56, y_top=3, y_bot=29)

    # Tapered terminus ballast end & cast shadow at right (x=54..61)
    for x in range(54, 61):
        shrink = (x - 53) // 2
        for y in range(4 + shrink, 28 - shrink):
            cv.set(x, y, pv[2] if (x + y) % 2 == 0 else st[2])
        cv.set(x, 28 - shrink, asph[1])
    cv.fill_rect(35, 28, 59, 30, asph[1])

    # 5 wooden sleepers on incoming track from left (x=2, 10, 18, 26, 34)
    sleeper_xs = [2, 10, 18, 26, 34]
    for sx in sleeper_xs:
        _draw_wooden_sleeper(cv, sx, y0=5, y1=27)

    # Twin incoming steel rails from x=0 stopping inside the steel buffer frame at x=46
    _draw_horizontal_rail(cv, 0, 46, ry=8, sleeper_xs=sleeper_xs)
    _draw_horizontal_rail(cv, 0, 46, ry=20, sleeper_xs=sleeper_xs)

    # Raised friction gravel heap banked behind buffer frame (x=41..56, y=7..25)
    for y in range(7, 26):
        for x in range(41, 56):
            dx = (x - 48) / 7.5
            dy = (y - 16) / 9.5
            if dx * dx + dy * dy <= 1.0:
                if y < 13:
                    c = cn[4] if (x + y) % 3 == 0 else st[4]
                elif y < 20:
                    c = st[3] if (x * 3 + y) % 2 == 0 else pv[3]
                else:
                    c = pv[1] if (x + y) % 2 == 0 else cn[1]
                cv.set(x, y, c)

    # Concrete anchor blocks bolting the rear A-frame legs (top leg y=6..11, bottom leg y=19..25 at x=45..52)
    for ay in (6, 19):
        cv.stroke_rect(45, ay, 52, ay + 5, cn[0])
        cv.fill_rect(46, ay + 1, 51, ay + 2, cn[5])  # 3/4 top
        cv.hline(46, 51, ay + 3, cn[6])              # lip
        cv.fill_rect(46, ay + 4, 51, ay + 4, cn[2])  # front
        cv.set(47, ay + 2, sl[2])
        cv.set(50, ay + 2, sl[2])

    # Heavy riveted steel A-frame bracing struts angling from anchor blocks up to the cross-beam (x=33..49)
    # Upper rail strut (y=7..10) & lower rail strut (y=19..23)
    for sy in (7, 19):
        cv.fill_rect(35, sy, 48, sy + 2, sl[3])
        cv.hline(35, 48, sy, sl[5])      # lit 3/4 top flange of I-beam strut
        cv.hline(35, 48, sy + 2, sl[1])  # front web shadow
        cv.hline(35, 48, sy + 3, kr[0])
    # Diagonal steel braces converging to crossbeam center
    for i in range(12):
        # Upper diagonal brace
        cv.set(36 + i, 8 + i // 3, sl[5])
        cv.set(36 + i, 9 + i // 3, sl[3])
        cv.set(36 + i, 10 + i // 3, kr[0])
        # Lower diagonal brace
        cv.set(36 + i, 21 - i // 3, sl[5])
        cv.set(36 + i, 22 - i // 3, sl[2])
        cv.set(36 + i, 23 - i // 3, kr[0])

    # Twin heavy black rubber/steel hydraulic impact buffer pads protruding left at rail heights (x=25..30)
    for py in (7, 19):
        cv.stroke_rect(25, py, 30, py + 4, kr[0])
        cv.hline(26, 29, py + 1, sl[4])  # cylindrical top highlight
        cv.hline(26, 29, py + 2, kr[2])
        cv.hline(26, 29, py + 3, kr[1])
        # Impact plate face on left (x=24..25)
        cv.vline(24, py, py + 4, kr[0])
        cv.vline(25, py + 1, py + 3, sl[3])

    # Iconic Yellow-and-Black Striped Cross-Track Buffer Beam (x=29..37, y=3..27)
    # Viewed in 3/4 top-down: has a 5px wide 3/4 top plane + vertical front end + striped beam body!
    cv.stroke_rect(29, 3, 37, 27, kr[0])
    for y in range(4, 27):
        for x in range(30, 37):
            stripe = ((y + (x - 30)) // 3) % 2 == 0
            if y <= 7:
                # Upper 3/4 top cap edge of beam
                c = yl[5] if stripe else kr[3]
            elif x <= 32:
                # Left-facing impact face (lit from top-left)
                c = yl[4] if stripe else kr[2]
            elif x <= 35:
                # Top-right sloped/flat girder top
                c = yl[5] if stripe else kr[2]
            else:
                # Right shadow edge
                c = yl[2] if stripe else kr[1]
            cv.set(x, y, c)
    # Crisp bottom-front horizontal step on buffer beam base (y=25..27)
    cv.hline(30, 36, 24, yl[5])
    cv.hline(30, 36, 26, kr[0])

    # Glowing Red End-of-Track Target Sign & Lamp Box mounted atop center of buffer beam (x=30..38, y=1..10)
    cv.stroke_rect(30, 1, 38, 10, kr[0])
    # 3px 3/4 hooded top of lantern housing (y=2..4)
    cv.fill_rect(31, 2, 37, 3, sl[5])
    cv.hline(31, 37, 4, sl[6])
    # White-bordered square Japanese terminus target sign with glowing red center lamp (y=5..9)
    cv.fill_rect(31, 5, 37, 9, wh[6])
    cv.fill_rect(32, 6, 36, 8, rd[3])
    cv.fill_rect(33, 6, 35, 7, rd[5])
    cv.set(33, 6, wh[6])  # crisp specular glint

    cv.save("jp-j15-rail-bumper-end")


# ---------------------------------------------------------------------------
# 3. jp-j15-catenary-mast (2x4 = 32x64, Class A)
# ---------------------------------------------------------------------------
def gen_catenary_mast() -> None:
    cv = Canvas(32, 64)
    cn = P["concrete"]
    sl = P["steel"]
    kr = P["kuro"]
    wh = P["coolwhite"]
    pwh = P["white"]
    yl = P["yellow"]
    gr = P["green"]
    ch = P["cha"]
    asph = P["asphalt"]

    # Ground cast shadow extending right under mast & cantilever arm
    cv.fill_rect(15, 57, 25, 61, asph[1])
    cv.hline(17, 29, 59, asph[2])
    cv.hline(6, 24, 62, asph[1])

    # Concrete foundation pedestal on left-center (x=4..17, y=50..61) — Class A 5px 3/4 top!
    cv.stroke_rect(4, 50, 17, 61, cn[0])
    cv.fill_rect(5, 51, 16, 55, cn[4])  # 5px 3/4 top face
    cv.hline(5, 16, 51, cn[5])
    cv.vline(5, 51, 55, cn[5])
    cv.hline(5, 16, 56, cn[6])          # 1px bright front lip
    cv.hline(5, 16, 57, cn[1])          # 1px overhang shadow
    cv.fill_rect(5, 58, 16, 60, cn[2])  # vertical front concrete face
    cv.vline(5, 58, 60, cn[3])

    # Bolted steel base shoe & anchor bolts (x=6..15, y=51..54)
    cv.fill_rect(7, 51, 14, 54, sl[2])
    cv.set(7, 51, sl[5])
    cv.set(14, 51, sl[5])
    cv.set(7, 54, sl[5])
    cv.set(14, 54, sl[5])

    # Galvanized lattice steel mast column (x=7..14, y=4..52)
    # 4px 3/4 flat top cap plate (x=6..15, y=3..6)
    cv.stroke_rect(6, 3, 15, 6, sl[0])
    cv.fill_rect(7, 4, 14, 5, sl[5])
    cv.hline(7, 14, 5, sl[6])

    # Outer vertical steel angle uprights (left lit x=7..8, right shaded x=13..14)
    for y in range(7, 52):
        cv.set(7, y, sl[0])
        cv.set(8, y, sl[5] if y % 9 != 0 else ch[4])  # subtle weathered rust fleck
        cv.set(13, y, sl[2])
        cv.set(14, y, sl[0])
        # Recessed dark inner lattice void so diagonal truss bars pop crisply
        for ix in range(9, 13):
            cv.set(ix, y, sl[1] if (ix == 9) else kr[1])

    # Crisp diagonal galvanized X-lattice truss bars inside mast (x=9..12, y=8..45)
    for seg_y in range(8, 44, 6):
        # Horizontal gusset tie plate
        cv.hline(8, 13, seg_y, sl[4])
        cv.set(8, seg_y, sl[6])
        # Diagonal down-right bar (lit)
        cv.set(9, seg_y + 1, sl[5])
        cv.set(10, seg_y + 2, sl[5])
        cv.set(11, seg_y + 3, sl[4])
        cv.set(12, seg_y + 4, sl[4])
        # Crossing diagonal down-left bar (mid)
        cv.set(12, seg_y + 1, sl[3])
        cv.set(11, seg_y + 2, sl[3])
        cv.set(10, seg_y + 4, sl[3])
        cv.set(9, seg_y + 5, sl[3])

    # Yellow-and-black hazard collar near base (y=46..50, x=8..13)
    for y in range(46, 51):
        for x in range(8, 14):
            is_yl = ((x + y) % 4) < 2
            cv.set(x, y, yl[4] if is_yl else kr[0])

    # Green-and-white JR mast number plaque ("14", x=8..13, y=36..41)
    cv.stroke_rect(8, 36, 13, 41, kr[0])
    cv.fill_rect(9, 37, 12, 40, pwh[6])
    cv.hline(9, 12, 37, gr[3])
    cv.vline(10, 38, 40, kr[0])
    cv.set(12, 38, kr[0])
    cv.set(12, 39, kr[0])

    # Upper feeder crossarm at mast top (x=2..18, y=7..10) with two vertical porcelain pin insulators
    cv.hline(2, 18, 9, sl[5])
    cv.hline(2, 18, 10, sl[1])
    for ix in (3, 17):
        # Ribbed white porcelain pin insulator
        cv.vline(ix, 5, 8, wh[3])
        cv.hline(ix - 1, ix + 1, 5, pwh[6])
        cv.hline(ix - 1, ix + 1, 7, wh[4])
        cv.set(ix, 4, sl[2])  # feeder wire clip

    # Cantilevered Overhead Catenary Support Arm extending right (x=14..30, y=11..30)
    # Mast mounting brackets at y=12..14 and y=21..23
    cv.fill_rect(14, 12, 16, 14, sl[3])
    cv.fill_rect(14, 21, 16, 23, sl[3])

    # Helper to draw beaded white porcelain suspension/strain insulator
    def draw_insulator(x0: int, y0: int) -> None:
        for d in range(4):
            px = x0 + d
            cv.set(px, y0 - 1, pwh[6] if d % 2 == 0 else wh[2])
            cv.set(px, y0, wh[4] if d % 2 == 0 else wh[1])
            cv.set(px, y0 + 1, wh[2] if d % 2 == 0 else sl[1])

    # Upper diagonal tension rod (from mast y=13,x=15 down-right to tip x=29,y=21)
    draw_insulator(16, 14)
    cv.line(20, 15, 29, 20, sl[5])
    cv.line(20, 16, 29, 21, sl[1])

    # Lower horizontal/cantilever strut tube (from mast y=22,x=15 out to x=29,y=21)
    draw_insulator(16, 22)
    cv.hline(20, 29, 21, sl[5])
    cv.hline(20, 29, 22, sl[2])

    # Catenary messenger wire support clamp at upper suspension point (x=25, y=18..20)
    cv.vline(25, 16, 20, sl[4])
    cv.hline(24, 26, 16, sl[6])

    # Steady arm / registration pull-off arm reaching down to contact wire clamp (x=21..28, y=22..29)
    cv.line(21, 23, 26, 28, sl[4])
    cv.line(21, 24, 26, 29, sl[1])
    # Dropper wire & contact-wire clamp at bottom tip (x=25..28, y=28..30)
    cv.vline(26, 17, 29, sl[3])
    cv.fill_rect(25, 28, 28, 30, sl[2])
    cv.hline(25, 28, 28, ch[4])  # bronze contact-wire clip

    cv.save("jp-j15-catenary-mast")


# ---------------------------------------------------------------------------
# 4. jp-j15-rail-switch-box (3x2 = 48x32, Class B)
# ---------------------------------------------------------------------------
def gen_rail_switch_box() -> None:
    cv = Canvas(48, 32)
    pv = P["pavement"]
    dw = P["darkwood"]
    wd = P["wood"]
    sl = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    yl = P["yellow"]
    wh = P["white"]
    bl = P["blue"]
    cn = P["concrete"]
    asph = P["asphalt"]

    # Trackside crushed gravel pad & cast shadow (x=2..45, y=20..30)
    for y in range(21, 30):
        for x in range(3, 46):
            if (x in (3, 45)) and (y in (21, 29)):
                continue
            c = pv[2] if ((x // 2 + y // 2) % 2 == 0) else pv[3]
            if y >= 28:
                c = asph[1]
            cv.set(x, y, c)
    cv.fill_rect(10, 28, 44, 30, asph[1])

    # Two extended long switch timber sleepers supporting the switch machine (y=22..24 and y=26..28)
    for sy in (22, 26):
        cv.fill_rect(2, sy, 45, sy + 2, dw[3])
        cv.hline(2, 45, sy, wd[3])
        cv.hline(2, 45, sy + 2, dw[1])

    # Twin steel throw & lock rods extending right toward point rails (x=28..46, y=19..25)
    for ry in (19, 24):
        cv.hline(28, 46, ry, sl[5])
        cv.hline(28, 46, ry + 1, sl[1])
        # Clevis pin joints near right end
        cv.fill_rect(41, ry - 1, 43, ry + 1, sl[3])
        cv.set(42, ry - 1, sl[6])

    # Curved flexible steel cable conduit & pothead junction box on left (x=2..9, y=15..27)
    cv.stroke_rect(2, 15, 6, 22, sl[0])
    cv.fill_rect(3, 16, 5, 17, sl[5])  # 3/4 top of pothead
    cv.fill_rect(3, 18, 5, 21, sl[2])
    # Ribbed conduit hose curving into left side of switch machine
    for cx, cy in ((4, 23), (5, 24), (6, 25), (7, 25), (8, 24)):
        cv.set(cx, cy, kr[2] if cx % 2 == 0 else sl[4])
        cv.set(cx, cy + 1, kr[0])

    # Main Electric Point-Switch Machine Housing (NS-type, x=8..30, y=10..27) — Class B thick lower body!
    cv.stroke_rect(8, 10, 30, 27, sl[0])
    # 7px deep 3/4 top cover lid (y=11..17)
    cv.fill_rect(9, 11, 29, 17, ib[5])
    cv.hline(9, 29, 11, ib[6])
    cv.vline(9, 11, 17, ib[6])
    # Twin recessed inspection cover plates on top face
    cv.stroke_rect(11, 12, 18, 16, ib[3])
    cv.fill_rect(12, 13, 17, 15, ib[4])
    cv.stroke_rect(20, 12, 27, 16, ib[3])
    cv.fill_rect(21, 13, 26, 15, ib[4])
    # Corner top lid bolts
    for bx in (10, 19, 28):
        cv.set(bx, 12, sl[6])
        cv.set(bx, 16, sl[6])

    # 1px bright front bevel lip (y=18) + 1px dark overhang shadow (y=19)
    cv.hline(9, 29, 18, sl[6])
    cv.hline(9, 29, 19, sl[1])

    # Vertical front motor & gearbox housing face (y=20..26)
    cv.fill_rect(9, 20, 29, 26, ib[3])
    # Left cylindrical motor end-housing bulge (x=9..15, y=20..26)
    cv.fill_rect(10, 21, 15, 25, sl[3])
    cv.hline(10, 15, 21, sl[4])
    cv.set(12, 23, yl[4])  # manual crank keyhole safety cap
    # Center nameplate & latch clasps (x=17..28)
    cv.fill_rect(18, 21, 23, 23, wh[5])
    cv.hline(19, 22, 22, kr[1])
    cv.vline(17, 18, 21, sl[5])
    cv.vline(25, 18, 21, sl[5])
    # Yellow caution stripe on front right corner
    cv.set(27, 24, yl[4])
    cv.set(28, 24, kr[0])
    cv.set(27, 25, kr[0])
    cv.set(28, 25, yl[4])

    # Right Side Point Indicator Target Stand (転てつ標識, x=32..44, y=2..26)
    # Concrete/steel pedestal flange (x=34..42, y=20..26)
    cv.stroke_rect(34, 20, 42, 26, cn[0])
    cv.fill_rect(35, 21, 41, 22, cn[5])
    cv.hline(35, 41, 23, cn[6])
    cv.fill_rect(35, 24, 41, 25, cn[2])

    # Vertical indicator post (x=37..39, y=13..22)
    cv.vline(37, 13, 22, kr[0])
    cv.vline(38, 13, 22, sl[5])
    cv.vline(39, 13, 22, kr[0])

    # Circular Yellow-and-Black Striped Switch Indicator Disc (cx=38, cy=8, r=5.5)
    # Back 3/4 rim thickness (shifted y-1)
    cv.fill_ellipse(38, 7, 5.5, 5.0, sl[2])
    cv.fill_ellipse(38, 8, 5.5, 5.0, kr[0])
    for y in range(4, 13):
        for x in range(33, 44):
            dx = (x - 38) / 4.6
            dy = (y - 8) / 4.2
            if dx * dx + dy * dy <= 1.0:
                diag = ((x + y) // 2) % 2 == 0
                cv.set(x, y, yl[4] if diag else kr[0])
    # Crisp white-rimmed blue/violet switch position arrow lens in disc center
    cv.fill_rect(36, 7, 40, 9, wh[6])
    cv.fill_rect(37, 7, 39, 9, bl[4])
    cv.set(37, 7, bl[5])
    # Small top lamp hood cap (y=2..3)
    cv.hline(36, 40, 2, kr[3])
    cv.hline(37, 39, 1, sl[5])

    cv.save("jp-j15-rail-switch-box")


# ---------------------------------------------------------------------------
# 5. jp-j15-fumikiri-light (2x4 = 32x64, Class A)
# ---------------------------------------------------------------------------
def gen_fumikiri_light() -> None:
    cv = Canvas(32, 64)
    cn = P["concrete"]
    sl = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    wh = P["white"]
    cwh = P["coolwhite"]
    rd = P["red"]
    orng = P["orange"]
    asph = P["asphalt"]

    # Bottom-right opaque ground cast shadow
    cv.fill_rect(18, 57, 29, 61, asph[1])
    cv.fill_rect(22, 55, 28, 57, asph[2])
    cv.hline(9, 27, 62, asph[1])

    # Concrete foundation pedestal (x=8..23, y=50..61) — Class A 5px 3/4 top face!
    cv.stroke_rect(8, 50, 23, 61, cn[0])
    cv.fill_rect(9, 51, 22, 55, cn[4])
    cv.hline(9, 22, 51, cn[5])
    cv.vline(9, 51, 55, cn[5])
    cv.hline(9, 22, 56, cn[6])  # bright front lip
    cv.hline(9, 22, 57, cn[1])  # overhang shadow
    cv.fill_rect(9, 58, 22, 60, cn[2])

    # Yellow-black base flange collar on pedestal top
    cv.fill_rect(12, 51, 19, 54, kr[1])
    cv.set(12, 51, sl[5])
    cv.set(19, 51, sl[5])
    cv.set(12, 54, sl[5])
    cv.set(19, 54, sl[5])

    # Iconic Yellow-and-Black Striped Cylindrical Post (x=13..18, y=6..52)
    for y in range(6, 53):
        band_yl = ((y // 4) % 2) == 0
        if band_yl:
            cv.set(13, y, yl[0])
            cv.set(14, y, yl[4])
            cv.set(15, y, yl[5])
            cv.set(16, y, yl[4])
            cv.set(17, y, yl[2])
            cv.set(18, y, yl[0])
        else:
            cv.set(13, y, kr[0])
            cv.set(14, y, kr[2])
            cv.set(15, y, kr[3])
            cv.set(16, y, kr[2])
            cv.set(17, y, kr[1])
            cv.set(18, y, kr[0])

    # Top Acoustic Warning Bell Dome Speaker (y=2..6, x=12..19)
    cv.hline(14, 17, 2, sl[4])
    cv.hline(13, 18, 3, sl[6])
    cv.hline(12, 19, 4, sl[4])
    cv.hline(12, 19, 5, sl[2])
    cv.hline(13, 18, 6, kr[0])

    # Lower Yellow Emergency Button / Crossing Name Box on post (x=10..21, y=42..48)
    cv.stroke_rect(10, 42, 21, 48, kr[0])
    cv.hline(11, 20, 43, yl[5])  # 3/4 top rim
    cv.fill_rect(11, 44, 20, 47, yl[4])
    # Red emergency push-button & black label lines
    cv.fill_rect(12, 45, 14, 46, rd[3])
    cv.set(12, 45, rd[5])
    cv.hline(16, 19, 45, kr[0])
    cv.hline(16, 18, 46, kr[0])

    # Twin Glowing Red Flasher Crossbar & Hooded Lamps (x=2..29, y=32..40)
    # Horizontal support arm
    cv.fill_rect(6, 35, 25, 37, yl[4])
    cv.hline(6, 25, 35, yl[5])
    cv.hline(6, 25, 38, kr[0])

    for lx in (7, 24):
        # Outer round dark target disc (r=5)
        cv.fill_ellipse(lx, 36, 5.2, 4.8, kr[0])
        cv.fill_ellipse(lx, 36, 4.2, 3.8, kr[1])
        # 3/4 top sun-visor hood
        cv.hline(lx - 3, lx + 3, 32, kr[4])
        cv.hline(lx - 4, lx + 4, 33, kr[3])
        cv.hline(lx - 3, lx + 3, 34, kr[0])
        # Intensely glowing red flasher lens
        cv.fill_rect(lx - 2, 35, lx + 2, 38, rd[3])
        cv.fill_rect(lx - 1, 35, lx + 1, 37, rd[4])
        cv.set(lx - 1, 35, rd[5])
        cv.set(lx, 35, wh[6])

    # Train Direction Indicator Box (x=9..22, y=25..31) with Glowing Amber Arrow
    cv.stroke_rect(9, 25, 22, 31, kr[0])
    cv.hline(10, 21, 26, kr[4])  # 3/4 top hood visor
    cv.fill_rect(10, 27, 21, 30, kr[1])
    # Crisp glowing amber/orange left-pointing train direction arrow (←) + dim right outline
    cv.hline(12, 17, 28, yl[5])
    cv.hline(12, 17, 29, orng[4])
    cv.set(13, 27, yl[5])
    cv.set(14, 27, orng[4])
    cv.set(13, 30, orng[4])
    cv.set(14, 30, orng[3])
    # Unlit right arrow silhouette for authentic dual-direction indicator look
    cv.set(19, 28, kr[3])
    cv.set(20, 28, kr[3])
    cv.set(19, 29, kr[2])

    # Iconic Crossed White Warning Boards ('X' crossbuck, x=4..27, y=7..24)
    # First draw dark outline & subtle 1px upper thickness bevel, then crisp white planks with dark border accents
    for step in range(-9, 10):
        # Arm 1: top-left to bottom-right
        cx1 = 15 + step
        cy1 = 15 + (step * 7) // 9
        # Arm 2: top-right to bottom-left
        cx2 = 16 - step
        cy2 = 15 + (step * 7) // 9
        for cx, cy in ((cx1, cy1), (cx2, cy2)):
            cv.fill_rect(cx - 2, cy - 2, cx + 2, cy + 2, kr[0])

    for step in range(-8, 9):
        cx1 = 15 + step
        cy1 = 15 + (step * 7) // 9
        cx2 = 16 - step
        cy2 = 15 + (step * 7) // 9
        for cx, cy in ((cx1, cy1), (cx2, cy2)):
            # Crisp white board interior with dark warning chevron ticks near ends
            is_tick = abs(step) in (5, 6)
            fill_c = kr[1] if is_tick else wh[6]
            shade_c = kr[2] if is_tick else cwh[4]
            cv.fill_rect(cx - 1, cy - 1, cx + 1, cy + 1, fill_c)
            cv.set(cx + 1, cy + 1, shade_c)

    # Center mounting bolt cap on X intersection
    cv.fill_rect(15, 14, 16, 16, sl[4])
    cv.set(15, 14, sl[6])

    cv.save("jp-j15-fumikiri-light")


# ---------------------------------------------------------------------------
# 6. jp-j15-fumikiri-gate (4x2 = 64x32, Class B)
# ---------------------------------------------------------------------------
def gen_fumikiri_gate() -> None:
    cv = Canvas(64, 32)
    cn = P["concrete"]
    sl = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]
    asph = P["asphalt"]

    # Ground cast shadow under motor cabinet AND projected horizontally beneath lowered barrier arm!
    cv.fill_rect(5, 27, 22, 30, asph[1])
    cv.fill_rect(22, 27, 61, 28, asph[2])
    cv.hline(23, 60, 29, asph[1])

    # Concrete mounting plinth under grey motor box (x=3..20, y=24..29)
    cv.stroke_rect(3, 24, 20, 29, cn[0])
    cv.fill_rect(4, 25, 19, 26, cn[5])  # 3/4 concrete ledge
    cv.hline(4, 19, 27, cn[6])
    cv.fill_rect(4, 28, 19, 28, cn[2])

    # Heavy Grey Crossing Gate Drive Motor Cabinet (x=5..18, y=7..25) — Class B 6px 3/4 top!
    cv.stroke_rect(5, 7, 18, 25, sl[0])
    # 6px deep 3/4 top face (y=8..13)
    cv.fill_rect(6, 8, 17, 13, ib[5])
    cv.hline(6, 17, 8, ib[6])
    cv.vline(6, 8, 13, ib[6])
    cv.stroke_rect(8, 9, 15, 12, ib[4])  # top access lid seam
    # 1px bright front bevel lip (y=14) + 1px overhang shadow (y=15)
    cv.hline(6, 17, 14, sl[6])
    cv.hline(6, 17, 15, sl[1])
    # Vertical front door panel (y=16..24)
    cv.fill_rect(6, 16, 17, 24, ib[3])
    cv.vline(6, 16, 24, ib[4])
    # Front cabinet door details: red danger badge, louver slots & silver latch
    cv.fill_rect(8, 17, 11, 18, rd[3])
    cv.set(8, 17, wh[6])
    cv.hline(8, 14, 20, sl[1])
    cv.hline(8, 14, 21, sl[1])
    cv.vline(15, 18, 20, sl[6])
    # Yellow-black caution band at base of motor cabinet (y=23..24)
    for x in range(6, 18):
        cv.set(x, 23, yl[4] if (x % 4 < 2) else kr[0])
        cv.set(x, 24, yl[3] if ((x + 1) % 4 < 2) else kr[0])

    # Heavy Counterweight & Pivot Clamp Assembly on left/front of cabinet (x=1..9, y=12..19)
    cv.stroke_rect(1, 13, 6, 18, kr[0])
    cv.fill_rect(2, 14, 5, 15, yl[5])  # yellow-painted counterweight block 3/4 top
    cv.fill_rect(2, 16, 5, 17, yl[3])
    # Circular pivot hub clamp at x=11..16, y=13..18
    cv.fill_rect(11, 13, 16, 18, sl[2])
    cv.stroke_rect(11, 13, 16, 18, kr[0])
    cv.fill_rect(12, 14, 15, 15, sl[5])
    cv.set(13, 15, sl[6])

    # Lowered Yellow-and-Black Diagonal-Striped Barrier Arm (x=16..61, y=13..17)
    for x in range(16, 62):
        # Arm tapers slightly from 5px (x=16..43) to 4px (x=44..61)
        y_bot = 17 if x < 46 else 16
        cv.set(x, 12, kr[0])
        cv.set(x, y_bot + 1, kr[0])
        for y in range(13, y_bot + 1):
            diag_yl = ((x + y) // 4) % 2 == 0
            if y == 13:
                # Lit 3/4 top surface of cylindrical pole
                c = yl[5] if diag_yl else kr[3]
            elif y == 14:
                c = yl[4] if diag_yl else kr[2]
            else:
                c = yl[3] if diag_yl else kr[1]
            cv.set(x, y, c)
    # End cap & glowing red tip LED marker at x=59..61
    cv.vline(62, 13, 16, kr[0])
    cv.fill_rect(59, 13, 61, 16, rd[4])
    cv.set(60, 13, rd[5])
    cv.set(59, 14, wh[6])

    # Hanging Japanese Warning Fringe / Reflector Skirts & Caution Plaques under the bar (y=18..24)
    # 1) Twin red-and-white / yellow-black hanging rectangular warning plates (x=28..36 and x=45..53)
    for px in (28, 45):
        # Hanging strap rings
        cv.vline(px + 1, 18, 19, sl[3])
        cv.vline(px + 7, 18, 19, sl[3])
        cv.stroke_rect(px, 19, px + 8, 24, kr[0])
        for hy in range(20, 24):
            for hx in range(px + 1, px + 8):
                stripe = ((hx + hy) // 2) % 2 == 0
                cv.set(hx, hy, yl[4] if stripe else kr[1])
        # Red center reflector dot
        cv.fill_rect(px + 3, 21, px + 5, 22, rd[4])
        cv.set(px + 3, 21, wh[6])

    # 2) Thin hanging yellow-black striped flexible curtain rods between plaques (x=22, 25, 39, 42, 56)
    for fx in (22, 25, 39, 42, 56):
        cv.vline(fx, 18, 22, yl[4])
        cv.set(fx, 20, kr[1])
        cv.set(fx, 23, rd[3])

    cv.save("jp-j15-fumikiri-gate")


# ---------------------------------------------------------------------------
# 7. jp-j15-relay-hut-rail (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------
def gen_relay_hut_rail() -> None:
    cv = Canvas(48, 48)
    cn = P["concrete"]
    cwh = P["coolwhite"]
    wh = P["white"]
    sl = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    rd = P["red"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # Ground gravel pad & bottom-right opaque cast shadow
    cv.fill_rect(4, 39, 44, 45, pv[2])
    cv.fill_rect(37, 35, 45, 44, asph[1])
    cv.fill_rect(8, 44, 44, 46, asph[1])

    # Precast Concrete Foundation Plinth & Front Cable Trough Duct (トラフ, x=5..39, y=38..44)
    cv.stroke_rect(5, 38, 39, 44, cn[0])
    cv.fill_rect(6, 39, 38, 40, cn[4])  # 3/4 top ledge of cable duct
    cv.hline(6, 38, 41, cn[5])          # duct lid lip
    cv.fill_rect(6, 42, 38, 43, cn[2])  # duct front vertical face
    # Concrete slab joints along cable trough
    for jx in (14, 22, 30):
        cv.vline(jx, 39, 43, cn[1])

    # External Heavy Galvanized Steel Cable Ducts & Armored Conduits on Right (x=37..43, y=20..42)
    # Side junction box protruding at x=37..42, y=19..26 (with 3px 3/4 top)
    cv.stroke_rect(37, 19, 42, 26, sl[0])
    cv.fill_rect(38, 20, 41, 21, sl[5])
    cv.hline(38, 41, 22, sl[6])
    cv.fill_rect(38, 23, 41, 25, sl[3])
    # Twin thick armored cable pipes dropping straight into ground cable trough
    for px in (38, 41):
        cv.vline(px, 26, 41, sl[5])
        cv.vline(px + 1, 26, 41, sl[2])
        cv.set(px, 31, kr[1])  # pipe clamp bracket
        cv.set(px, 36, kr[1])

    # Main Weathered White-Concrete Signal Relay Equipment Cabinet (x=6..37, y=6..38) — Class A!
    # 9px deep 3/4 flat top roof/lid slab (x=5..38, y=6..15)
    cv.stroke_rect(5, 6, 38, 16, cn[0])
    cv.fill_rect(6, 7, 37, 14, cwh[4])
    cv.hline(6, 37, 7, wh[6])
    cv.vline(6, 7, 14, wh[6])
    # Subtle weathered concrete rain stains & inner recessed roof pan on 3/4 top
    cv.stroke_rect(8, 9, 35, 13, cwh[3])
    for wx in (11, 19, 28, 33):
        cv.set(wx, 10, cn[4])
        cv.set(wx + 1, 12, cn[4])
    # Twin round steel mushroom roof breather vents on 3/4 top slab (x=12..16 and x=27..31)
    for vx in (12, 27):
        cv.stroke_rect(vx, 8, vx + 4, 12, sl[1])
        cv.fill_rect(vx + 1, 9, vx + 3, 10, sl[5])
        cv.set(vx + 1, 9, sl[6])
        cv.hline(vx + 1, vx + 3, 11, sl[2])

    # 1px bright front roof lip (y=15) + 2px crisp eave overhang shadow (y=17..18)
    cv.hline(6, 37, 15, wh[6])
    cv.stroke_rect(6, 17, 37, 38, cn[0])
    cv.hline(7, 36, 17, cn[1])
    cv.hline(7, 36, 18, cwh[1])

    # Vertical Front Weathered White-Concrete Cabinet Wall (x=7..36, y=19..35)
    cv.fill_rect(7, 19, 36, 35, cwh[4])
    cv.vline(7, 19, 35, wh[5])
    cv.vline(36, 19, 35, cwh[2])
    # Subtle concrete weathering streaks near lower wall & corners
    for wx, wy in ((8, 33), (9, 34), (34, 21), (35, 32), (35, 34), (21, 34)):
        cv.set(wx, wy, cn[4])

    # Double Steel Relay Access Doors (Left door x=10..21, Right door x=22..33, y=20..34)
    for dx0, dx1 in ((10, 21), (22, 33)):
        cv.stroke_rect(dx0, 20, dx1, 34, cwh[1])
        cv.fill_rect(dx0 + 1, 21, dx1 - 1, 33, cwh[5])
        cv.hline(dx0 + 1, dx1 - 1, 21, wh[6])
        # Upper & lower louvered ventilation grilles
        for ly in (23, 25, 30, 32):
            cv.hline(dx0 + 2, dx1 - 2, ly, cn[1])
            cv.hline(dx0 + 2, dx1 - 2, ly + 1, cwh[3])

    # Central door seam, T-handle latches & Japanese signal relay ID plaque + High-Voltage diamond
    cv.vline(20, 26, 29, sl[5])
    cv.set(19, 27, sl[1])
    cv.vline(23, 26, 29, sl[5])
    cv.set(24, 27, sl[1])

    # Yellow High-Voltage Warning Triangle/Badge on left door (x=13..16, y=27..29)
    cv.fill_rect(13, 27, 16, 29, yl[4])
    cv.stroke_rect(13, 27, 16, 29, kr[0])
    cv.set(14, 28, rd[3])
    cv.set(15, 28, yl[5])

    # Crisp Railway Relay ID Stencil Plaque on right door (x=26..31, y=27..29)
    cv.fill_rect(26, 27, 31, 29, wh[6])
    cv.hline(27, 30, 28, kr[0])
    cv.set(26, 27, rd[3])

    # Yellow-and-Black Diagonal Warning Stripe Skirt along bottom of cabinet (x=7..36, y=36..37)
    for y in (36, 37):
        for x in range(7, 37):
            is_yl = ((x + y) // 2) % 2 == 0
            cv.set(x, y, yl[4] if is_yl else kr[0])

    cv.save("jp-j15-relay-hut-rail")


# ---------------------------------------------------------------------------
# 8. jp-j15-rail-speed-post (2x3 = 32x48, Class A)
# ---------------------------------------------------------------------------
def gen_rail_speed_post() -> None:
    cv = Canvas(32, 48)
    cn = P["concrete"]
    wh = P["white"]
    cwh = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    orng = P["orange"]
    pv = P["pavement"]
    asph = P["asphalt"]

    # Trackside gravel patches & bottom-right cast shadows for both posts
    cv.fill_rect(4, 38, 29, 45, pv[2])
    cv.fill_rect(13, 39, 20, 43, asph[1])
    cv.fill_rect(25, 41, 30, 45, asph[1])
    cv.hline(5, 29, 46, asph[1])

    # --- POST 1 (Left / Rear-Left): Speed-Limit '60' Disc Post (x=3..20, y=3..42) ---
    # Concrete base collar (x=7..16, y=36..42) with 4px 3/4 top face
    cv.stroke_rect(7, 36, 16, 42, cn[0])
    cv.fill_rect(8, 37, 15, 39, cn[5])
    cv.hline(8, 15, 40, cn[6])
    cv.fill_rect(8, 41, 15, 41, cn[2])

    # Crisp white square railway post shaft (x=10..13, y=21..38)
    for y in range(21, 39):
        cv.set(9, y, cwh[0])
        cv.set(10, y, wh[6])
        cv.set(11, y, wh[5])
        cv.set(12, y, cwh[3])
        cv.set(13, y, cwh[0])

    # Auxiliary yellow-and-black restriction directional bar below disc (x=6..16, y=22..25)
    cv.stroke_rect(6, 22, 16, 25, kr[0])
    cv.hline(7, 15, 23, yl[5])
    cv.hline(7, 15, 24, orng[4])
    # Black directional chevron tip on right of bar
    cv.set(14, 23, kr[0])
    cv.set(15, 23, kr[0])
    cv.set(14, 24, kr[0])

    # Circular Speed-Limit '60' Sign Disc (cx=11, cy=12, r=8)
    # 2px 3/4 upper-back metallic rim thickness so the disc has real 3/4 volume
    cv.fill_ellipse(11, 10.5, 8.2, 7.6, sl[2])
    cv.fill_ellipse(11, 11.0, 8.2, 7.6, sl[4])
    # Front disc dark rim + crisp white circular sign face
    cv.fill_ellipse(11, 12.2, 8.2, 7.6, kr[0])
    cv.fill_ellipse(11, 12.2, 7.0, 6.4, wh[6])
    cv.fill_ellipse(11, 12.2, 6.2, 5.6, wh[5])
    # Top-left bright specular arc on white enamel face
    for sx in range(8, 14):
        cv.set(sx, 7, wh[6])

    # Bold crisp pixel digits "60" centered on white disc (x=7..15, y=9..15)
    # Digit '6' (x=7..10, y=9..15)
    cv.hline(8, 10, 9, kr[0])
    cv.vline(7, 10, 14, kr[0])
    cv.hline(8, 10, 12, kr[0])
    cv.vline(10, 13, 14, kr[0])
    cv.hline(8, 9, 15, kr[0])
    # Digit '0' (x=12..15, y=9..15)
    cv.hline(13, 14, 9, kr[0])
    cv.hline(13, 14, 15, kr[0])
    cv.vline(12, 10, 14, kr[0])
    cv.vline(15, 10, 14, kr[0])

    # --- POST 2 (Right / Front-Right): JR Kilometer Marker Post (距離標, x=18..28, y=15..45) ---
    # Concrete base collar (x=18..28, y=39..45) — 3px 3/4 top + front face
    cv.stroke_rect(18, 39, 28, 45, cn[0])
    cv.fill_rect(19, 40, 27, 41, cn[5])
    cv.hline(19, 27, 42, cn[6])
    cv.fill_rect(19, 43, 27, 44, cn[2])

    # Square white kilometer marker post with distinctive dark 4px 3/4 top cap (x=20..26, y=15..41)
    cv.stroke_rect(20, 15, 26, 41, kr[0])
    # 4px 3/4 dark top cap (y=16..18) + 1px front cap rim (y=19)
    cv.fill_rect(21, 16, 25, 18, kr[2])
    cv.hline(21, 25, 16, kr[4])
    cv.hline(21, 25, 19, kr[3])
    # Crisp white vertical post face (y=20..40) with right-column 3/4 shading
    cv.fill_rect(21, 20, 24, 40, wh[6])
    cv.vline(25, 20, 40, cwh[3])

    # Authentic vertical black kilometer numerals: '1' (y=21..25), '2' (y=27..32), bottom box '5' (y=35..39)
    # '1'
    cv.set(22, 22, kr[0])
    cv.vline(23, 21, 25, kr[0])
    cv.hline(22, 24, 25, kr[0])
    # '2'
    cv.hline(22, 24, 27, kr[0])
    cv.set(24, 28, kr[0])
    cv.hline(22, 24, 29, kr[0])
    cv.set(22, 30, kr[0])
    cv.hline(22, 24, 31, kr[0])
    # Sub-kilometer hectometer black divider & '5'
    cv.hline(21, 25, 33, kr[0])
    cv.hline(22, 24, 35, kr[0])
    cv.set(22, 36, kr[0])
    cv.hline(22, 24, 37, kr[0])
    cv.set(24, 38, kr[0])
    cv.hline(22, 24, 39, kr[0])

    cv.save("jp-j15-rail-speed-post")


# ---------------------------------------------------------------------------
# 9. jp-j15-rail-track-str (4x2 = 64x32, Class C)
# ---------------------------------------------------------------------------
def gen_rail_track_str() -> None:
    cv = Canvas(64, 32)

    # Horizontally tileable crushed grey-gravel ballast railway trackbed (x=0..63, y=2..29)
    _draw_ballast_bed(cv, 0, 63, y_top=2, y_bot=29)

    # 8 weathered creosote wooden sleepers evenly spaced every 8px across 64px (x = 2, 10, 18, 26, 34, 42, 50, 58)
    sleeper_xs = [2, 10, 18, 26, 34, 42, 50, 58]
    for sx in sleeper_xs:
        _draw_wooden_sleeper(cv, sx, y0=4, y1=27)

    # Subtle track-center drainage ballast stones scattered lightly between rails
    ln = P["lane"]
    pv = P["pavement"]
    for x in range(0, 64, 8):
        cv.set(x + 7, 14, ln[3])
        cv.set(x + 8 if x + 8 < 64 else 0, 15, pv[2])
        cv.set(x + 7, 17, pv[3])

    # Twin gleaming 3/4 steel railway rails running seamlessly across x=0..63
    _draw_horizontal_rail(cv, 0, 63, ry=8, sleeper_xs=sleeper_xs)
    _draw_horizontal_rail(cv, 0, 63, ry=20, sleeper_xs=sleeper_xs)

    cv.save("jp-j15-rail-track-str")


# ---------------------------------------------------------------------------
# 10. jp-j15-rail-track-crs (4x2 = 64x32, Class C)
# ---------------------------------------------------------------------------
def gen_rail_track_crs() -> None:
    cv = Canvas(64, 32)
    ib = P["ibushi"]
    kr = P["kuro"]
    pv = P["pavement"]
    sl = P["steel"]
    yl = P["yellow"]
    dw = P["darkwood"]
    asph = P["asphalt"]

    # Base gravel ballast bed & outer sleepers at x=1 and x=58 so left/right edges tile with rail-track-str!
    _draw_ballast_bed(cv, 0, 63, y_top=2, y_bot=29)
    _draw_wooden_sleeper(cv, 1, y0=4, y1=27)
    _draw_wooden_sleeper(cv, 58, y0=4, y1=27)

    # Crossing Walkway Frame & Approach Aprons (x=7..56, y=1..30)
    # North concrete/asphalt approach ramp edge (y=1..2) & South 3/4 vertical curb thickness (y=29..30)
    cv.fill_rect(7, 1, 56, 2, pv[4])
    cv.hline(7, 56, 1, pv[5])
    cv.fill_rect(7, 29, 56, 30, asph[2])
    cv.hline(7, 56, 30, kr[0])

    # Helper to draw horizontal courses of sturdy dark-grey timber level-crossing planks
    def draw_plank_zone(y0: int, y1: int) -> None:
        cv.vline(7, y0, y1, kr[0])
        cv.vline(56, y0, y1, kr[0])
        # Yellow safety edge strips bordering left (x=8..9) and right (x=54..55) sides of crossing deck
        for y in range(y0, y1 + 1):
            cv.set(8, y, yl[4])
            cv.set(9, y, yl[3])
            cv.set(54, y, yl[4])
            cv.set(55, y, yl[2])

        # Sturdy dark-grey timber planks across x=10..53 split into 3 bolted panels (joints at x=24, x=39)
        for y in range(y0, y1 + 1):
            rel = y - y0
            for x in range(10, 54):
                if x in (24, 39):
                    cv.set(x, y, kr[1])  # vertical panel joint seam
                    continue
                if rel == 0:
                    c = ib[4]  # top lit bevel of timber plank section
                elif rel == (y1 - y0):
                    c = kr[1]  # bottom 3/4 plank edge shadow
                elif rel % 3 == 0:
                    c = pv[1]  # horizontal seam between timber planks
                else:
                    # Subtle weathered dark-grey wood grain texture
                    g = (x * 3 + y * 5) % 9
                    if g == 0:
                        c = dw[3]
                    elif g in (1, 2):
                        c = ib[2]
                    elif g in (3, 4, 5):
                        c = ib[3]
                    else:
                        c = pv[2]
                cv.set(x, y, c)

        # Recessed bolt heads fastening the timber planks down onto sleepers
        bolt_y = (y0 + y1) // 2
        for bx in (12, 22, 26, 37, 41, 51):
            cv.set(bx, bolt_y, kr[0])
            cv.set(bx + 1, bolt_y, sl[3])

    # 3 Timber Plank Deck Zones inlaid around the twin steel rails:
    # 1) Upper outer apron planks (y=3..7)
    draw_plank_zone(3, 7)
    # 2) Center gauge planks between the two rails (y=12..19)
    draw_plank_zone(12, 19)
    # 3) Lower outer apron planks (y=24..28)
    draw_plank_zone(24, 28)

    # Dark 1px wheel-flangeway grooves right inside the rails across the crossing deck
    cv.hline(8, 55, 12, kr[0])
    cv.hline(8, 55, 19, kr[1])

    # Twin gleaming 3/4 steel railway rails running continuously across x=0..63 (ry=8 and ry=20)
    _draw_horizontal_rail(cv, 0, 63, ry=8, sleeper_xs=[1, 58])
    _draw_horizontal_rail(cv, 0, 63, ry=20, sleeper_xs=[1, 58])

    cv.save("jp-j15-rail-track-crs")


# ---------------------------------------------------------------------------
# QA Preview Sheet Builder (4x scale + 1x corner thumbnail + grid & labels)
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 340
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J15 Train Station Interior - Batch j15_b06 Signals, Buffer, Catenary, Level Crossing & Tracks (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j15-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_rail_signal_3l()
    gen_rail_bumper_end()
    gen_catenary_mast()
    gen_rail_switch_box()
    gen_fumikiri_light()
    gen_fumikiri_gate()
    gen_relay_hut_rail()
    gen_rail_speed_post()
    gen_rail_track_str()
    gen_rail_track_crs()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
