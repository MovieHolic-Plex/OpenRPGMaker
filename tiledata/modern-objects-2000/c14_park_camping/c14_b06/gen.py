#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c14_b06 (해변·해수욕장 파라솔·선베드·서핑·구조대 10종)
Blank-slate 1-Pass Carbon Medium (gemini-4-carbon, medium) pixel-art generator.

Rules enforced:
- 100% locked to fable-city.json (pv=0)
- Strict binary alpha 0 or 255 (av=0)
- Zero #000000 pixels (0px)
- Form-Class A/C 3/4 orthographic physical depth (no trapezoid, no isometric side face)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None = None) -> None:
        sc = col or R["pavement"][1]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.px[x, y] = sc

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None = None) -> None:
        sc = col or R["pavement"][1]
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    nx = (x - cx) / max(0.5, rx)
                    ny = (y - cy) / max(0.5, ry)
                    if nx * nx + ny * ny <= 1.0:
                        self.px[x, y] = sc

    def save(self, stem: str) -> Path:
        out = PIECES_DIR / f"{stem}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c14-beach-parasol-st (3x3 = 48x48, Class C)
# Cheerful cobalt-blue and white striped beach umbrella shading a bright
# striped towel, sunglasses, and cooler bag
# ---------------------------------------------------------------------------
def gen_beach_parasol_st() -> Path:
    c = Canvas(3, 3)

    # Cool cast umbrella shade pool on sand/ground
    c.shadow_ellipse(24, 36, 17, 7, R["pavement"][1])
    c.shadow_ellipse(39, 43, 7, 3, R["pavement"][1])

    # Beach towel (flat rectangular 3/4 mat x=4..30, y=29..44) with fringed tassels
    # Left & right white fringes
    for y in range(30, 44, 2):
        c.hline(3, 4, y, R["white"][5])
        c.hline(31, 32, y, R["white"][4])
        c.set(3, y + 1, R["coolwhite"][2])
        c.set(31, y + 1, R["coolwhite"][2])

    # Towel border + vibrant summer stripes (shaded upper half under parasol, sunny lower half)
    c.rect(4, 29, 30, 44, R["teal"][0])
    for y in range(30, 44):
        band = ((y - 30) // 2) % 3
        for x in range(5, 30):
            dx = (x - 22.5) / 14.0
            dy = (y - 33.5) / 5.5
            shaded = (dx * dx + dy * dy) <= 1.0
            if band == 0:  # turquoise stripe
                col = R["teal"][2 if shaded else 4]
                if not shaded and x < 17:
                    col = R["teal"][5]
            elif band == 1:  # sunny yellow-cream stripe (avoids merging with white pillow)
                col = R["straw"][3] if shaded else R["yellow"][5]
            else:  # coral-red stripe
                col = R["red"][2 if shaded else 4]
                if not shaded and y >= 41:
                    col = R["orange"][4]
            c.set(x, y, col)
    # Towel crisp outline
    c.hline(4, 30, 29, R["teal"][0])
    c.hline(4, 30, 44, R["teal"][0])
    c.vline(4, 29, 44, R["teal"][0])
    c.vline(30, 29, 44, R["teal"][0])

    # Folded white pillow + dark aviator sunglasses on left end of towel (x=6..14, y=31..37)
    c.rect(6, 31, 14, 37, R["coolwhite"][1])
    c.rect(7, 32, 13, 36, R["white"][6])
    c.hline(7, 13, 36, R["coolwhite"][3])
    # Aviator sunglasses
    c.rect(7, 33, 9, 35, R["kuro"][0])
    c.rect(11, 33, 13, 35, R["kuro"][0])
    c.set(10, 33, R["steel"][4])
    c.set(7, 33, R["glass"][6])
    c.set(11, 33, R["glass"][6])

    # Compact hard red-and-white cooler box (x=33..44, y=32..44) — 3/4 mini box!
    # Arched white swing handle above lid
    c.hline(36, 41, 30, R["coolwhite"][1])
    c.hline(36, 41, 31, R["white"][6])
    c.set(35, 31, R["coolwhite"][2])
    c.set(42, 31, R["coolwhite"][2])
    # 3/4 white hinged lid top (y=32..35) + 1px front rim (y=36) + red body (y=37..43)
    c.rect(33, 32, 44, 44, R["red"][0])
    c.rect(34, 33, 43, 35, R["white"][5])
    c.hline(34, 43, 32, R["coolwhite"][1])
    c.hline(34, 43, 33, R["white"][6])
    c.hline(34, 43, 36, R["white"][6])  # crisp lid front lip
    c.hline(34, 43, 37, R["red"][1])    # eave shadow under lid
    c.rect(34, 38, 43, 43, R["red"][3])
    c.rect(34, 38, 38, 42, R["red"][4])  # left sun highlight
    c.rect(38, 36, 39, 37, R["steel"][5])  # chrome front latch

    # Chilled turquoise soda can sitting in front of towel/cooler (x=27..29, y=39..43)
    c.rect(27, 39, 29, 43, R["teal"][1])
    c.hline(27, 29, 39, R["steel"][5])
    c.set(28, 40, R["teal"][5])
    c.set(28, 41, R["white"][6])
    c.set(28, 42, R["teal"][4])

    # Aluminum umbrella center pole (x=22..24, y=18..37) + sand anchor sleeve
    c.rect(22, 34, 24, 37, R["white"][3])
    c.set(22, 35, R["white"][5])
    for y in range(18, 35):
        c.set(22, y, R["steel"][2])
        c.set(23, y, R["steel"][5] if y > 22 else R["steel"][3])
        c.set(24, y, R["steel"][1])

    # Parasol dark inner underside glimpse behind front valance (y=18..22)
    c.ellipse(23, 18, 17, 4, R["navy"][0])

    # 8-Gore Cobalt-Blue & Crisp White Striped Parasol Canopy (cx=23, cy=11, rx=19, ry=9.5)
    cx, cy = 23.0, 11.0
    rx, ry = 19.2, 9.2
    apex_x, apex_y = 23.0, 8.5
    for y in range(2, 22):
        for x in range(3, 44):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                # Angle around off-center 3/4 apex gives 8 true perspective umbrella gores!
                ang = math.atan2((y - apex_y) * 1.45, (x - apex_x))
                gore = int(((ang + math.pi) / (2 * math.pi)) * 8.0 + 0.35) % 8
                is_blue = (gore % 2 == 0)
                # Lighting: upper-left bright sun, lower-right shaded dome
                light = -0.55 * nx - 0.55 * ny + 0.35 * (1.0 - d2)
                if d2 > 0.87:
                    col = R["navy"][1] if is_blue else R["coolwhite"][1]
                elif is_blue:
                    if light > 0.35:
                        col = R["blue"][5]
                    elif light > 0.08:
                        col = R["blue"][4]
                    elif light > -0.22:
                        col = R["blue"][3]
                    else:
                        col = R["blue"][2]
                else:
                    if light > 0.32:
                        col = R["white"][6]
                    elif light > 0.02:
                        col = R["white"][5]
                    elif light > -0.24:
                        col = R["white"][4]
                    else:
                        col = R["coolwhite"][2]
                c.set(x, y, col)

    # Scalloped hanging front valance flaps along front rim of umbrella
    for seg in range(6):
        sx0 = 6 + seg * 6
        sx1 = sx0 + 5
        arch_y = 18 if seg in (0, 5) else (20 if seg in (1, 4) else 21)
        is_blue = (seg % 2 == 0)
        fill_c = R["blue"][3] if is_blue else R["white"][5]
        hi_c = R["blue"][4] if is_blue else R["white"][6]
        out_c = R["navy"][1] if is_blue else R["coolwhite"][1]
        for x in range(sx0, sx1 + 1):
            drop = 2 if (sx0 < x < sx1) else 1
            for dy in range(drop):
                c.set(x, arch_y + dy, fill_c if dy > 0 else hi_c)
            c.set(x, arch_y + drop, out_c)

    # Rib seams radiating subtly from apex + wooden/white finial cap
    for k in range(8):
        theta = (k - 0.35) * (2 * math.pi / 8.0) - math.pi
        for step in range(2, 16):
            rx_p = int(round(apex_x + math.cos(theta) * step * 1.15))
            ry_p = int(round(apex_y + math.sin(theta) * step * 0.62))
            nx = (rx_p - cx) / rx
            ny = (ry_p - cy) / ry
            if nx * nx + ny * ny < 0.88:
                c.set(rx_p, ry_p, R["blue"][2] if k % 2 == 0 else R["coolwhite"][2])

    # Top umbrella finial knob
    c.rect(22, 6, 24, 8, R["cedar"][4])
    c.set(22, 6, R["cedar"][6])
    c.set(23, 6, R["cedar"][5])
    c.set(24, 8, R["wood"][1])

    return c.save("mo2k-c14-beach-parasol-st")


# ---------------------------------------------------------------------------
# 2. mo2k-c14-beach-lounger-2 (4x2 = 64x32, Class A)
# Pair of crisp white-and-turquoise resort beach sun loungers with rolled
# towels and tropical cocktail side table
# ---------------------------------------------------------------------------
def _draw_lounger(c: Canvas, x0: int, towel_mode: str) -> None:
    # Strict vertical left/right bounds: x0..x0+21 (width 22px)
    x1 = x0 + 21
    c.shadow_under(x0 + 1, 26, x1 + 2, 29, R["pavement"][1])

    # Recessed sturdy white resort legs (rear legs y=22..25, front legs y=24..28)
    c.rect(x0 + 2, 24, x0 + 4, 28, R["coolwhite"][1])
    c.rect(x0 + 2, 24, x0 + 3, 27, R["white"][5])
    c.rect(x1 - 4, 24, x1 - 2, 28, R["coolwhite"][1])
    c.rect(x1 - 4, 24, x1 - 3, 27, R["white"][4])

    # Inclined 3/4 backrest (y=2..11, strict rectangular x0..x1)
    c.rect(x0, 2, x1, 11, R["coolwhite"][0])
    c.rect(x0 + 1, 3, x1 - 1, 11, R["white"][5])
    c.hline(x0 + 1, x1 - 1, 3, R["white"][6])
    # Plush turquoise backrest cushion (x0+3..x1-3, y=4..11)
    c.rect(x0 + 3, 4, x1 - 3, 11, R["teal"][3])
    c.rect(x0 + 3, 4, x1 - 4, 9, R["teal"][4])
    c.hline(x0 + 3, x1 - 3, 4, R["teal"][5])
    c.hline(x0 + 3, x1 - 3, 8, R["teal"][2])  # cushion seam
    c.hline(x0 + 3, x1 - 3, 11, R["teal"][1])  # crease between backrest & bed

    # Rolled resort terry towel headrest at top of backrest (y=4..7)
    if towel_mode == "yellow":
        c.rect(x0 + 4, 4, x1 - 4, 7, R["yellow"][2])
        c.rect(x0 + 5, 4, x1 - 5, 6, R["yellow"][4])
        c.hline(x0 + 5, x1 - 5, 4, R["yellow"][5])
        c.set(x0 + 5, 6, R["orange"][3])
        c.set(x1 - 5, 6, R["orange"][3])
    else:
        c.rect(x0 + 4, 4, x1 - 4, 7, R["red"][2])
        c.rect(x0 + 5, 4, x1 - 5, 6, R["pink"][4])
        c.hline(x0 + 5, x1 - 5, 4, R["pink"][5])
        c.hline(x0 + 6, x1 - 6, 5, R["white"][5])

    # Class A Horizontal Flat Sunbed Deck (y=12..22 = 11px deep top plane!)
    c.rect(x0, 12, x1, 24, R["coolwhite"][0])
    # White side rails
    c.rect(x0 + 1, 12, x0 + 2, 21, R["white"][5])
    c.vline(x0 + 1, 12, 21, R["white"][6])
    c.rect(x1 - 2, 12, x1 - 1, 21, R["white"][4])
    # Turquoise horizontal mattress cushion (x0+3..x1-3, y=12..21)
    c.rect(x0 + 3, 12, x1 - 3, 21, R["teal"][4])
    c.rect(x0 + 3, 12, x0 + 13, 19, R["teal"][5])  # upper-left sun glow
    c.hline(x0 + 3, x1 - 3, 16, R["teal"][2])       # quilted cushion divider
    c.hline(x0 + 3, x1 - 3, 17, R["teal"][5])
    c.hline(x0 + 3, x1 - 3, 21, R["teal"][3])

    # 1px crisp bright front lip (y=22) + 2px front fascia apron & shadow (y=23..24)
    c.hline(x0 + 1, x1 - 1, 22, R["white"][6])
    c.hline(x0 + 1, x1 - 1, 23, R["coolwhite"][2])
    c.hline(x0 + 1, x1 - 1, 24, R["coolwhite"][0])

    # Extra beach props on each lounger
    if towel_mode == "yellow":
        # Striped beach runner folded near foot (y=18..22)
        c.rect(x0 + 5, 18, x0 + 15, 22, R["white"][5])
        c.hline(x0 + 5, x0 + 15, 19, R["orange"][4])
        c.hline(x0 + 5, x0 + 15, 21, R["orange"][3])
    else:
        # Woven straw sunhat with cobalt ribbon resting on cushion (x0+7..x0+16, y=14..20)
        c.ellipse(x0 + 11.5, 17.5, 4.8, 2.8, R["straw"][4])
        c.ellipse(x0 + 11.5, 17.2, 4.0, 2.2, R["straw"][5])
        c.ellipse(x0 + 11.5, 16.5, 2.5, 1.6, R["blue"][3])  # ribbon band
        c.ellipse(x0 + 11.5, 16.0, 2.0, 1.2, R["straw"][5])  # crown


def gen_beach_lounger_2() -> Path:
    c = Canvas(4, 2)

    _draw_lounger(c, 3, "yellow")
    _draw_lounger(c, 39, "pink")

    # Center Class A Teak Cocktail Side Table (x=27..36, y=13..27)
    c.shadow_under(28, 25, 38, 28, R["pavement"][1])
    # Table legs (rear subtle, front crisp)
    c.rect(28, 21, 29, 26, R["cedar"][3])
    c.vline(27, 21, 26, R["wood"][0])
    c.rect(34, 21, 35, 26, R["cedar"][2])
    c.vline(36, 21, 26, R["wood"][0])
    c.hline(29, 34, 24, R["wood"][2])  # lower shelf stretcher

    # 6px deep horizontal slatted teak tabletop (y=13..18) + 1px front lip (y=19) + eave shadow (y=20)
    c.rect(27, 13, 36, 20, R["wood"][0])
    c.rect(28, 14, 35, 18, R["cedar"][4])
    c.hline(28, 35, 14, R["cedar"][5])
    c.hline(28, 35, 16, R["cedar"][3])  # slat line
    c.hline(28, 35, 19, R["cedar"][6])  # bright front edge
    c.hline(28, 35, 20, R["wood"][1])   # eave shadow

    # Tropical Mai-Tai glass (left on table: x=28..31, y=9..15) + tiny pink umbrella
    c.rect(29, 11, 30, 15, R["orange"][4])
    c.set(29, 11, R["yellow"][5])
    c.set(30, 13, R["red"][4])
    c.hline(29, 30, 15, R["glass"][6])
    # Cocktail umbrella
    c.hline(27, 30, 9, R["pink"][4])
    c.set(28, 8, R["pink"][5])
    c.set(29, 8, R["white"][6])
    c.set(31, 10, R["foliage"][5])  # lime wedge

    # Fresh green coconut drink with red straw (right on table: x=32..35, y=11..16)
    c.rect(32, 13, 35, 16, R["foliage"][3])
    c.rect(32, 13, 34, 15, R["foliage"][4])
    c.hline(33, 34, 12, R["white"][6])
    c.set(34, 10, R["red"][4])
    c.set(35, 9, R["red"][4])
    c.set(34, 11, R["red"][3])

    return c.save("mo2k-c14-beach-lounger-2")


# ---------------------------------------------------------------------------
# 3. mo2k-c14-beach-lifeguard (2x3 = 32x48, Class C)
# Iconic elevated white wooden beach lifeguard tower chair draped with a
# bright red rescue buoy and megaphone
# ---------------------------------------------------------------------------
def gen_beach_lifeguard() -> Path:
    c = Canvas(2, 3)

    # Bottom-right cast ground shadow
    c.shadow_ellipse(17, 44, 11, 3, R["pavement"][1])

    # Rear safety patrol flag pole (x=23, y=1..14) + fluttering red/orange beach flag
    c.vline(23, 1, 15, R["steel"][3])
    c.vline(22, 1, 15, R["steel"][1])
    c.rect(24, 2, 29, 7, R["red"][2])
    c.rect(24, 2, 28, 5, R["red"][4])
    c.rect(25, 3, 27, 5, R["orange"][4])
    c.set(24, 2, R["red"][5])
    c.set(30, 4, R["red"][3])
    c.set(30, 5, R["red"][2])

    # Rear tower legs (higher termination y=40 & darker shaded tones for 3/4 Class C depth!)
    c.rect(9, 20, 10, 40, R["coolwhite"][1])
    c.vline(8, 21, 40, R["coolwhite"][0])
    c.rect(21, 20, 22, 40, R["coolwhite"][1])
    c.vline(23, 21, 40, R["coolwhite"][0])
    # Rear diagonal X cross-brace
    c.line(10, 23, 21, 36, R["coolwhite"][1])
    c.line(21, 23, 10, 36, R["coolwhite"][1])
    c.hline(10, 21, 37, R["coolwhite"][0])

    # Front tower posts (bright white, extending lower to y=45)
    for lx in (6, 23):
        c.rect(lx, 18, lx + 2, 45, R["coolwhite"][0])
        c.vline(lx + 1, 18, 44, R["white"][6] if lx == 6 else R["white"][5])
        c.vline(lx + 2, 18, 44, R["white"][4] if lx == 6 else R["coolwhite"][2])

    # Front climbing ladder rungs & wide footrest board (each with visible top + front edge!)
    # Wide footrest platform at y=25..27
    c.rect(5, 25, 26, 27, R["coolwhite"][0])
    c.hline(6, 25, 25, R["white"][6])
    c.hline(6, 25, 26, R["white"][4])
    # Lower climbing rungs at y=32..33 and y=38..39
    for ry in (32, 38):
        c.hline(8, 23, ry, R["white"][5])
        c.hline(8, 23, ry + 1, R["coolwhite"][1])

    # Elevated Chair Backrest (x=8..23, y=4..14) — strict 3/4 front-facing slats + Red Cross badge
    c.rect(7, 4, 24, 15, R["coolwhite"][0])
    c.rect(8, 5, 23, 14, R["white"][5])
    c.hline(8, 23, 4, R["white"][6])  # top rail highlight
    for sx in (10, 13, 18, 21):
        c.vline(sx, 6, 13, R["coolwhite"][2])
    # Lifeguard White Plaque + Bold Red Cross (x=12..19, y=6..12)
    c.rect(12, 6, 19, 12, R["white"][6])
    c.rect(15, 7, 16, 11, R["red"][3])
    c.rect(13, 8, 18, 10, R["red"][3])
    c.rect(15, 8, 16, 10, R["red"][4])

    # Deep 3/4 Horizontal Seat Platform (x=8..23, y=14..19: 5px top plane + 1px front lip + 2px apron)
    c.rect(8, 14, 23, 18, R["white"][5])
    c.hline(8, 23, 14, R["coolwhite"][2])
    c.hline(8, 23, 16, R["coolwhite"][3])  # seat board seam
    c.hline(8, 23, 18, R["white"][6])      # 1px crisp front edge
    c.hline(8, 23, 19, R["coolwhite"][2])  # seat apron
    c.hline(8, 23, 20, R["coolwhite"][0])  # under-seat shadow

    # Wide Flat White Armrests (left x=5..8, right x=23..26, y=11..16)
    for ax in (5, 23):
        c.rect(ax, 11, ax + 3, 16, R["coolwhite"][0])
        c.rect(ax + 1, 11, ax + 2, 14, R["white"][6])
        c.hline(ax + 1, ax + 2, 15, R["white"][4])

    # Iconic Bright Red Torpedo Rescue Buoy hanging on left post (x=2..6, y=17..33)
    c.line(5, 15, 4, 19, R["navy"][2])  # lanyard strap
    c.rect(2, 20, 6, 32, R["red"][0])
    c.rect(3, 19, 5, 33, R["red"][2])
    c.rect(3, 21, 5, 31, R["red"][4])
    c.vline(3, 22, 29, R["red"][5])
    c.set(3, 22, R["white"][6])         # glossy highlight
    c.hline(3, 5, 26, R["white"][5])    # white rescue band

    # Red & White Megaphone hanging on right armrest (x=25..30, y=17..24)
    c.set(25, 17, R["navy"][1])
    c.rect(26, 18, 27, 20, R["red"][3])
    c.rect(26, 20, 29, 22, R["white"][5])
    c.vline(27, 20, 22, R["white"][6])
    c.hline(26, 30, 23, R["red"][4])
    c.hline(26, 30, 24, R["red"][1])

    return c.save("mo2k-c14-beach-lifeguard")


# ---------------------------------------------------------------------------
# 4. mo2k-c14-beach-surf-rack (3x3 = 48x48, Class C)
# Sun-bleached driftwood beach surf rack holding 4 vibrant retro-striped
# longboards and shortboards in teal/coral/yellow
# ---------------------------------------------------------------------------
def _draw_surfboard(
    c: Canvas,
    x0: int,
    top_y: int,
    bot_y: int,
    style: str,
) -> None:
    # Width 7px (x0..x0+6), sleek 6px sculpted surfboard nose & tail (leaving 1px open gap between boards!)
    mid = x0 + 3
    for y in range(top_y, bot_y + 1):
        t = (y - top_y) / max(1, (bot_y - top_y))
        if t < 0.08:
            lo, hi = 0, 1
        elif t < 0.19:
            lo, hi = -1, 2
        elif t > 0.90:
            lo, hi = -1, 2
        else:
            lo, hi = -2, 3

        # Swallow tail notch for shortboard
        for dx in range(lo, hi + 1):
            if style == "short_mint" and y == bot_y and dx in (0, 1):
                continue
            x = mid + dx
            is_edge = (dx == lo) or (dx == hi) or (y == top_y) or (y == bot_y)

            if style == "long_teal":
                # Cream & turquoise Malibu longboard with cedar wood stringer
                band = (14 <= y <= 23)
                if is_edge:
                    col = R["teal"][0] if band else R["stone"][1]
                elif dx == 0:
                    col = R["cedar"][3]  # classic wood center stringer
                elif band:
                    if y in (14, 23):
                        col = R["navy"][2]
                    else:
                        col = R["teal"][5] if dx < 0 else (R["teal"][4] if dx == 1 else R["teal"][3])
                else:
                    col = R["white"][6] if dx == -2 else (R["white"][5] if dx <= 0 else R["cream"][5])

            elif style == "retro_coral":
                # Golden-yellow & coral-red retro chevron surfboard
                diag = (y + abs(dx))
                stripe = (16 <= diag <= 21) or (25 <= diag <= 28)
                if is_edge:
                    col = R["red"][0] if stripe else R["orange"][1]
                elif stripe:
                    col = R["red"][4] if dx <= 0 else R["red"][3]
                    if dx == -2:
                        col = R["red"][5]
                else:
                    col = R["yellow"][5] if dx < 0 else (R["yellow"][4] if dx <= 1 else R["orange"][4])

            elif style == "long_blue":
                # Cobalt Hawaiian longboard with white & sunny yellow racing stripes
                if is_edge:
                    col = R["navy"][0]
                elif dx == 0:
                    col = R["white"][6]
                elif 12 <= y <= 16:
                    col = R["yellow"][5] if dx < 0 else R["yellow"][4]
                elif 17 <= y <= 18:
                    col = R["white"][5]
                else:
                    col = R["blue"][5] if dx == -2 else (R["blue"][4] if dx < 0 else R["blue"][3])

            else:  # short_mint
                # Sporty mint-turquoise & flamingo-pink tropical shortboard
                upper = (y + dx) < 25
                if is_edge:
                    col = R["teal"][0] if upper else R["pink"][0]
                elif (y + dx) in (24, 25):
                    col = R["white"][6]
                elif upper:
                    col = R["teal"][5] if dx < 0 else R["teal"][4]
                else:
                    col = R["pink"][5] if dx < 0 else R["pink"][3]

            c.set(x, y, col)


def gen_beach_surf_rack() -> Path:
    c = Canvas(3, 3)

    # Bottom-right cast ground shadow
    c.shadow_under(5, 42, 46, 46, R["pavement"][1])

    # Rear driftwood base skid & upper padded support bar (drawn behind boards!)
    c.rect(5, 36, 42, 38, R["wood"][1])
    c.hline(6, 41, 36, R["stone"][4])
    # Upper crossbar at y=19..21 with dark foam cradle pads
    c.rect(5, 19, 42, 21, R["wood"][1])
    c.hline(6, 41, 19, R["cedar"][5])
    c.hline(6, 41, 20, R["cedar"][3])

    # 4 Vibrant Retro Surfboards standing with clean 1px separation gaps in the rack
    _draw_surfboard(c, 7, 3, 41, "long_teal")
    _draw_surfboard(c, 15, 5, 41, "retro_coral")
    _draw_surfboard(c, 23, 2, 41, "long_blue")
    _draw_surfboard(c, 31, 8, 41, "short_mint")

    # Driftwood vertical side A-frame posts (left x=3..6, right x=41..44, y=14..44)
    for px in (3, 41):
        # Rear angled brace leg
        brace_x = px + 2 if px == 3 else px
        c.rect(brace_x, 16, brace_x + 1, 38, R["stone"][2])
        # Main sun-bleached driftwood upright post
        c.rect(px, 14, px + 2, 44, R["wood"][0])
        c.vline(px + 1, 15, 43, R["stone"][6] if px == 3 else R["stone"][5])
        c.vline(px + 2, 15, 43, R["cedar"][4] if px == 3 else R["stone"][3])
        c.hline(px, px + 2, 14, R["stone"][6])

    # Front 3/4 Notched Driftwood Bottom Deck Rail (x=3..44, y=40..44: 2px top + 1px lip + 2px face)
    c.rect(3, 40, 44, 44, R["wood"][0])
    c.hline(4, 43, 40, R["stone"][6])
    c.hline(4, 43, 41, R["cedar"][5])
    c.hline(4, 43, 42, R["cedar"][3])
    c.hline(4, 43, 43, R["stone"][2])
    # Dark rubberized board-tail slots along the top rail
    for slot_x in (9, 17, 25, 33):
        c.rect(slot_x, 40, slot_x + 2, 41, R["kuro"][1])

    # Cute turquoise surfboard- wax / tropical sign plaque on right post (x=37..45, y=28..33)
    c.rect(37, 28, 45, 33, R["wood"][0])
    c.rect(38, 29, 44, 32, R["teal"][3])
    c.hline(38, 44, 29, R["teal"][5])
    c.hline(39, 43, 30, R["white"][6])
    c.set(40, 31, R["yellow"][5])
    c.set(42, 31, R["yellow"][5])

    return c.save("mo2k-c14-beach-surf-rack")


# ---------------------------------------------------------------------------
# 5. mo2k-c14-beach-cabana-bed (4x3 = 64x48, Class A)
# Breezy resort beach timber daybed cabana draped in airy white linen
# curtains with turquoise throw pillows
# ---------------------------------------------------------------------------
def gen_beach_cabana_bed() -> Path:
    c = Canvas(4, 3)

    # Strict vertical left/right outer posts x=5..58 (ZERO trapezoid!)
    c.shadow_under(7, 42, 61, 46, R["pavement"][1])

    # Rear teak posts & shaded rear airy linen curtains (y=13..36)
    c.rect(9, 13, 11, 35, R["wood"][1])
    c.rect(52, 13, 54, 35, R["wood"][1])
    # Rear translucent-look opaque linen backdrop slats/folds
    for x in range(12, 52):
        fold = (x % 4)
        if fold in (0, 1):
            c.vline(x, 14, 25, R["coolwhite"][2] if fold == 0 else R["white"][4])
        else:
            c.vline(x, 14, 25, R["tile"][4])  # breezy ocean-sky daylight peeking between sheer drapes!

    # Class A Plush Resort Daybed Base & Deep Horizontal Mattress (x=8..55, y=22..44)
    # Recessed teak corner block feet (y=41..44)
    c.rect(9, 41, 12, 44, R["wood"][0])
    c.rect(10, 41, 11, 43, R["cedar"][3])
    c.rect(51, 41, 54, 44, R["wood"][0])
    c.rect(52, 41, 53, 43, R["cedar"][2])

    # Teak headboard + row of 4 plump resort throw pillows (y=21..28)
    c.rect(9, 21, 54, 27, R["wood"][1])
    c.hline(10, 53, 21, R["cedar"][5])
    pillows = [
        (12, 20, R["teal"][2], R["teal"][4], R["teal"][5]),
        (22, 30, R["coolwhite"][2], R["white"][5], R["white"][6]),
        (33, 41, R["teal"][2], R["teal"][4], R["teal"][5]),
        (43, 51, R["orange"][2], R["orange"][4], R["orange"][5]),
    ]
    for px0, px1, sh, mid, hi in pillows:
        c.rect(px0, 23, px1, 28, sh)
        c.rect(px0 + 1, 23, px1 - 1, 27, mid)
        c.hline(px0 + 1, px1 - 2, 23, hi)
        c.set(px0 + 1, 24, hi)

    # Expansive Flat 3/4 White Mattress Top Plane (y=27..36 = 10px deep Class A top!)
    c.rect(8, 27, 55, 41, R["wood"][0])
    c.rect(9, 27, 54, 35, R["white"][5])
    c.rect(9, 27, 36, 33, R["white"][6])  # sun-drenched upper-left linen glow
    # Subtle quilted mattress tufts
    for tx in (17, 26, 35, 44):
        c.set(tx, 30, R["coolwhite"][3])
        c.set(tx + 1, 30, R["coolwhite"][4])
        c.set(tx, 33, R["coolwhite"][3])
    # 1px crisp front mattress highlight lip (y=36)
    c.hline(9, 54, 36, R["white"][6])

    # Warm Teak Platform Fascia (y=37..40)
    c.hline(9, 54, 37, R["wood"][1])   # eave shadow under mattress lip
    c.rect(9, 38, 54, 40, R["cedar"][4])
    c.hline(9, 54, 38, R["cedar"][5])
    c.hline(9, 54, 40, R["wood"][2])

    # Turquoise woven resort throw blanket draped over right side of mattress + front edge
    c.rect(36, 30, 50, 39, R["teal"][1])
    c.rect(37, 30, 49, 36, R["teal"][4])
    c.hline(37, 49, 30, R["teal"][5])
    c.hline(37, 49, 36, R["white"][6])  # striped accent
    c.rect(37, 37, 49, 38, R["teal"][3])

    # Teak drink tray on mattress (x=16..26, y=30..34) with cocktail & fruit
    c.rect(16, 30, 26, 34, R["wood"][1])
    c.rect(17, 30, 25, 33, R["cedar"][5])
    c.rect(18, 29, 20, 32, R["glass"][5])
    c.set(19, 29, R["orange"][4])
    c.rect(22, 31, 24, 32, R["yellow"][4])

    # Front Corner Teak Posts (x=5..8 and x=55..58, y=13..44) + Billowing Tied-Back White Curtains!
    for side, px in (("left", 5), ("right", 55)):
        c.rect(px, 13, px + 3, 44, R["wood"][0])
        c.vline(px + 1, 14, 43, R["cedar"][5] if side == "left" else R["cedar"][4])
        c.vline(px + 2, 14, 43, R["cedar"][3])

    # Breezy White Linen Front Curtains draped & cinched with turquoise tiebacks at y=27..28
    # Left curtain drape (x=4..13, y=14..42)
    for y in range(14, 43):
        t = abs(y - 27)
        w_in = 13 if y < 18 else (9 + min(4, t // 3))
        x_out = 4 if (23 <= y <= 31) else 5
        for x in range(x_out, w_in + 1):
            if x == x_out or x == w_in:
                col = R["coolwhite"][2]
            elif (x + y // 4) % 3 == 0:
                col = R["coolwhite"][4]
            else:
                col = R["white"][6] if x < x_out + 4 else R["white"][5]
            c.set(x, y, col)
    # Right curtain drape (x=50..59, y=14..42)
    for y in range(14, 43):
        t = abs(y - 27)
        x_in = 50 if y < 18 else (54 - min(4, t // 3))
        x_out = 59 if (23 <= y <= 31) else 58
        for x in range(x_in, x_out + 1):
            if x == x_in or x == x_out:
                col = R["coolwhite"][1]
            elif (x + y // 4) % 3 == 0:
                col = R["coolwhite"][3]
            else:
                col = R["white"][5] if x < x_out - 2 else R["white"][4]
            c.set(x, y, col)

    # Turquoise curtain tieback sashes + gold tassels at y=27..28
    c.rect(5, 27, 10, 28, R["teal"][3])
    c.hline(5, 9, 27, R["teal"][5])
    c.set(8, 29, R["yellow"][4])
    c.rect(53, 27, 58, 28, R["teal"][3])
    c.hline(54, 58, 27, R["teal"][4])
    c.set(55, 29, R["yellow"][4])

    # Class A 3/4 Slatted Pergola Canopy Roof (x=4..59, y=2..14 = 13px deep top plane!)
    c.rect(4, 2, 59, 14, R["wood"][0])
    # Outer teak roof frame
    c.rect(5, 3, 58, 11, R["cedar"][4])
    c.hline(5, 58, 2, R["wood"][0])
    c.hline(5, 58, 3, R["cedar"][6])
    # Interwoven white shade canvas & teak rafters inside roof top (x=8..55, y=4..10)
    for y in range(4, 11):
        for x in range(8, 56):
            if x % 6 in (0, 1):
                col = R["cedar"][5] if x % 6 == 0 else R["cedar"][3]
            else:
                wave = ((y - 4) // 2) % 2
                if wave == 0:
                    col = R["white"][6] if x < 38 else R["white"][5]
                else:
                    col = R["white"][4] if x < 38 else R["coolwhite"][3]
            c.set(x, y, col)
    # 1px crisp front roof beam lip (y=12) + 2px deep eave shadow (y=13..14)
    c.hline(5, 58, 12, R["cedar"][6])
    c.hline(5, 58, 13, R["wood"][1])
    c.hline(5, 58, 14, R["wood"][0])

    return c.save("mo2k-c14-beach-cabana-bed")


# ---------------------------------------------------------------------------
# 6. mo2k-c14-beach-shower-out (1x3 = 16x48, Class C)
# Slatted timber-and-chrome outdoor beach rinse shower pole spraying cool
# blue water over a duckboard deck
# ---------------------------------------------------------------------------
def gen_beach_shower_out() -> Path:
    c = Canvas(1, 3)

    # Bottom-right cast ground shadow
    c.shadow_under(2, 43, 15, 46, R["pavement"][1])

    # 3/4 Slatted Teak Duckboard Deck (x=1..14, y=35..44: 7px top + 1px lip + 2px front rim)
    c.rect(1, 35, 14, 44, R["wood"][0])
    for y in range(36, 42):
        if y % 2 == 0:
            c.hline(2, 13, y, R["cedar"][5])
        else:
            c.hline(2, 13, y, R["wood"][2])
    # Wet darkened splash zone in center-right of duckboard
    for y in range(37, 42):
        for x in range(6, 13):
            if y % 2 == 0:
                c.set(x, y, R["cedar"][3])
    # Crisp front edge & thickness
    c.hline(2, 13, 42, R["cedar"][6])
    c.hline(2, 13, 43, R["wood"][2])
    c.hline(2, 13, 44, R["wood"][0])

    # Vertical Teak & Chrome Shower Column (x=3..7, y=5..39)
    c.rect(3, 5, 7, 39, R["wood"][0])
    c.vline(4, 6, 38, R["cedar"][5])
    c.vline(5, 6, 38, R["cedar"][4])
    c.vline(6, 6, 38, R["cedar"][2])
    c.hline(4, 6, 5, R["cedar"][6])  # top cap
    # Stainless steel mounting bands
    for by in (10, 27, 35):
        c.hline(4, 6, by, R["steel"][4])

    # Gleaming chrome riser pipe (x=7, y=4..34) + rotary mixer handle + lower foot-rinse tap
    c.vline(7, 4, 34, R["steel"][5])
    # Mixer valve knob (y=21..23)
    c.rect(6, 21, 9, 23, R["steel"][2])
    c.set(8, 22, R["white"][6])
    c.set(7, 22, R["red"][4])  # hot/cold dot
    # Lower foot-wash faucet (y=31..32)
    c.hline(7, 10, 31, R["steel"][5])
    c.set(10, 32, R["steel"][3])

    # Curved chrome gooseneck arm (x=7..12, y=2..6) + angled rain showerhead disc (x=9..14, y=6..8)
    c.hline(8, 11, 2, R["steel"][5])
    c.hline(8, 11, 3, R["steel"][3])
    c.set(7, 3, R["steel"][6])
    c.set(12, 3, R["steel"][5])
    c.set(12, 4, R["steel"][4])
    c.set(12, 5, R["steel"][3])
    # Rain showerhead
    c.rect(9, 6, 14, 7, R["steel"][2])
    c.hline(10, 13, 6, R["white"][6])
    c.hline(9, 14, 8, R["glass"][5])

    # Sparkling Cool Blue & White Spraying Water Cone (x=8..14, y=9..39)
    droplets = [
        (10, 9, R["white"][6]), (12, 9, R["glass"][5]), (13, 10, R["blue"][4]),
        (9, 11, R["glass"][6]), (11, 11, R["blue"][5]), (14, 12, R["glass"][5]),
        (10, 13, R["blue"][4]), (12, 13, R["white"][6]), (9, 15, R["glass"][5]),
        (11, 15, R["glass"][6]), (13, 15, R["blue"][4]), (10, 17, R["white"][6]),
        (12, 17, R["blue"][5]), (14, 18, R["glass"][5]), (9, 19, R["blue"][4]),
        (11, 19, R["white"][6]), (13, 20, R["glass"][6]), (10, 22, R["glass"][5]),
        (12, 22, R["blue"][4]), (14, 23, R["white"][6]), (9, 25, R["glass"][6]),
        (11, 25, R["blue"][5]), (13, 26, R["glass"][5]), (10, 28, R["white"][6]),
        (12, 28, R["glass"][5]), (14, 29, R["blue"][4]), (11, 31, R["glass"][6]),
        (13, 32, R["white"][6]), (9, 34, R["glass"][6]), (10, 34, R["blue"][4]),
        (12, 35, R["glass"][5]), (14, 35, R["glass"][6]),
        # Splash droplets on duckboard!
        (8, 38, R["white"][6]), (10, 39, R["glass"][6]), (12, 38, R["white"][6]),
        (7, 40, R["glass"][5]), (11, 40, R["blue"][5]), (13, 40, R["white"][6]),
    ]
    for dx, dy, dc in droplets:
        c.set(dx, dy, dc)

    return c.save("mo2k-c14-beach-shower-out")


# ---------------------------------------------------------------------------
# 7. mo2k-c14-beach-tube-float (2x2 = 32x32, Class C)
# Sunny beach-day cluster: pink flamingo/striped swim ring tube,
# primary-color beach ball, flip-flops, and snorkel fins
# ---------------------------------------------------------------------------
def gen_beach_tube_float() -> Path:
    c = Canvas(2, 2)

    # Soft opaque ground shadows for each beach item
    c.shadow_ellipse(12, 18, 9.5, 5.5, R["pavement"][1])
    c.shadow_ellipse(24, 17, 5.5, 3.0, R["pavement"][1])
    c.shadow_ellipse(9, 28, 7.0, 2.5, R["pavement"][1])
    c.shadow_ellipse(24, 28, 5.5, 2.5, R["pavement"][1])

    # 1) Glossy Pink Flamingo Swim Ring Tube (cx=11.5, cy=15.0, outer rx=9.5, ry=6.2)
    cx, cy = 11.5, 15.0
    for y in range(8, 22):
        for x in range(2, 22):
            nx = (x - cx) / 9.4
            ny = (y - cy) / 6.2
            d2 = nx * nx + ny * ny
            inx = (x - cx) / 3.6
            iny = (y - (cy - 0.3)) / 2.0
            id2 = inx * inx + iny * iny
            if d2 <= 1.0 and id2 >= 1.0:
                if d2 > 0.84 or id2 < 1.38:
                    col = R["pink"][1] if y > cy else R["pink"][2]
                else:
                    # Glossy torus lighting + white resort stripes on right side
                    stripe = ((x + y) % 7 in (0, 1)) and (x > 13)
                    if stripe:
                        col = R["white"][6] if y < cy + 1 else R["white"][4]
                    elif y < cy - 1.5 and x < cx + 3:
                        col = R["pink"][5]
                    elif y < cy + 1.5:
                        col = R["pink"][4]
                    elif y < cy + 3.5:
                        col = R["pink"][3]
                    else:
                        col = R["pink"][2]
                c.set(x, y, col)
    # Specular shine streak on tube
    c.hline(7, 11, 10, R["white"][6])
    # Cute upright Flamingo neck, head & curved beak at front-left (x=4..10, y=2..12)
    c.rect(5, 5, 7, 12, R["pink"][2])
    c.vline(6, 4, 11, R["pink"][4])
    c.vline(5, 5, 10, R["pink"][5])
    c.rect(5, 2, 8, 5, R["pink"][4])
    c.hline(5, 7, 2, R["pink"][5])
    c.set(7, 3, R["ink"][0])     # eye
    c.set(6, 3, R["white"][6])
    c.set(9, 3, R["white"][6])   # curved white & dark-tipped flamingo beak
    c.set(10, 4, R["ink"][0])
    c.set(10, 5, R["ink"][0])
    c.set(9, 4, R["white"][5])
    # Little pink tail feather tip at back-right
    c.rect(19, 9, 20, 11, R["pink"][4])
    c.set(20, 9, R["pink"][5])

    # 2) Primary-Color Glossy Beach Ball (cx=23.5, cy=13.5, r=5.4)
    bcx, bcy, br = 23.5, 13.5, 5.4
    for y in range(8, 20):
        for x in range(18, 30):
            dx = (x - bcx) / br
            dy = (y - bcy) / br
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                ang = math.atan2(y - (bcy - 2.0), x - (bcx - 1.0))
                seg = int(((ang + math.pi) / (2 * math.pi)) * 6.0) % 6
                shade = (dx * 0.5 + dy * 0.6)
                if d2 > 0.82:
                    col = R["navy"][1] if seg in (0, 3) else (R["red"][1] if seg in (1, 4) else R["yellow"][1])
                elif seg in (0, 3):  # cobalt blue panel
                    col = R["blue"][5] if shade < -0.15 else (R["blue"][4] if shade < 0.25 else R["blue"][2])
                elif seg in (1, 4):  # crimson red panel
                    col = R["red"][5] if shade < -0.15 else (R["red"][4] if shade < 0.25 else R["red"][2])
                elif seg == 2:       # sunny yellow panel
                    col = R["yellow"][5] if shade < 0.1 else R["yellow"][3]
                else:                # crisp white panel
                    col = R["white"][6] if shade < 0.15 else R["coolwhite"][3]
                c.set(x, y, col)
    # White valve button cap & shine on beach ball
    c.rect(22, 10, 23, 11, R["white"][6])

    # 3) Turquoise Snorkel Swim Fins & Yellow Dive Mask (x=2..16, y=22..30)
    # Pair of swim fins angled left-to-right
    c.rect(2, 23, 10, 26, R["teal"][1])
    c.rect(3, 23, 9, 25, R["teal"][4])
    c.hline(3, 7, 23, R["teal"][5])
    c.rect(8, 23, 9, 25, R["navy"][2])  # foot pocket 1
    c.rect(4, 26, 12, 29, R["teal"][1])
    c.rect(5, 26, 11, 28, R["teal"][4])
    c.hline(5, 9, 26, R["teal"][5])
    c.rect(10, 26, 11, 28, R["navy"][2])  # foot pocket 2
    # Crisp Yellow Dive Mask & J-Snorkel Tube
    c.rect(11, 22, 16, 26, R["navy"][1])
    c.rect(12, 22, 15, 25, R["yellow"][4])
    c.rect(12, 23, 15, 24, R["glass"][5])
    c.set(12, 23, R["white"][6])
    c.vline(17, 20, 26, R["yellow"][5])
    c.set(17, 19, R["orange"][4])  # splash-guard tip
    c.set(16, 26, R["yellow"][4])

    # 4) Pair of Sunny Coral-Orange Flip-Flop Sandals (x=19..29, y=22..29)
    for fx, fy in ((19, 22), (24, 23)):
        c.rect(fx, fy, fx + 3, fy + 6, R["orange"][1])
        c.rect(fx + 1, fy, fx + 2, fy + 5, R["orange"][4])
        c.set(fx + 1, fy, R["yellow"][5])
        # Crisp white V-thong strap
        c.set(fx + 1, fy + 2, R["white"][6])
        c.set(fx + 2, fy + 2, R["white"][6])
        c.set(fx, fy + 3, R["teal"][4])
        c.set(fx + 3, fy + 3, R["teal"][4])

    return c.save("mo2k-c14-beach-tube-float")


# ---------------------------------------------------------------------------
# 8. mo2k-c14-beach-volleyball (4x3 = 64x48, Class C)
# Taut white-tape beach volleyball court net stretched between yellow timber
# posts with a colorful volleyball below
# ---------------------------------------------------------------------------
def gen_beach_volleyball() -> Path:
    c = Canvas(4, 3)

    # 3/4 Blue Court Boundary Webbing Ribbon on sand (1px open rectangle x=7..56, y=33..44)
    c.hline(9, 54, 33, R["blue"][3])
    c.hline(5, 58, 44, R["blue"][4])
    c.line(9, 33, 5, 44, R["blue"][3])
    c.line(54, 33, 58, 44, R["blue"][3])
    # Corner sand pegs
    for px, py in ((9, 33), (54, 33), (5, 44), (58, 44)):
        c.set(px, py, R["yellow"][4])

    # Opaque ground cast shadow of net & posts across y=38..41
    c.shadow_under(8, 39, 57, 40, R["pavement"][1])
    c.shadow_under(6, 40, 12, 42, R["pavement"][1])
    c.shadow_under(54, 40, 60, 42, R["pavement"][1])

    # Guy-line tension ropes & yellow stakes at outer left/right (3/4 depth anchor!)
    c.line(6, 10, 2, 37, R["steel"][3])
    c.rect(1, 36, 2, 38, R["yellow"][4])
    c.line(57, 10, 61, 37, R["steel"][3])
    c.rect(61, 36, 62, 38, R["yellow"][4])

    # Taut White-Tape Beach Volleyball Net (x=8..55, y=9..27)
    # Open criss-cross dark cord mesh (transparent alpha=0 holes between 1px cords!)
    for x in range(10, 54, 3):
        c.vline(x, 12, 25, R["kuro"][2] if x % 6 == 1 else R["steel"][2])
    for y in range(13, 25, 3):
        c.hline(10, 53, y, R["kuro"][2])

    # White side tension sleeves (x=9..10 and x=53..54)
    c.rect(9, 9, 10, 27, R["white"][5])
    c.rect(53, 9, 54, 27, R["white"][4])

    # Crisp 3px white canvas top tape (y=9..11) + 2px bottom canvas tape (y=26..27)
    c.hline(8, 55, 8, R["coolwhite"][1])
    c.hline(8, 55, 9, R["white"][6])
    c.hline(8, 55, 10, R["white"][5])
    c.hline(8, 55, 11, R["coolwhite"][2])

    c.hline(8, 55, 26, R["white"][5])
    c.hline(8, 55, 27, R["blue"][3])

    # Red-and-white striped fiberglass court antennas (x=10 and x=53, y=2..11)
    for ax in (10, 53):
        for ay in range(2, 11):
            c.set(ax, ay, R["red"][4] if (ay // 2) % 2 == 0 else R["white"][6])

    # Twin Bright-Yellow Timber/Steel Court Posts + Blue Safety Pads (x=5..8 and x=55..58, y=5..42)
    for px in (5, 55):
        # Upper yellow post (y=5..24)
        c.rect(px, 5, px + 3, 42, R["wood"][0])
        c.vline(px + 1, 6, 24, R["yellow"][5])
        c.vline(px + 2, 6, 24, R["yellow"][3])
        c.hline(px + 1, px + 2, 5, R["yellow"][5])  # rounded post cap
        # Lower royal-blue padded safety wrap (y=24..41)
        c.rect(px, 24, px + 3, 41, R["navy"][0])
        c.vline(px + 1, 25, 40, R["blue"][4])
        c.vline(px + 2, 25, 40, R["blue"][3])
        c.hline(px + 1, px + 2, 25, R["white"][6])
        c.hline(px + 1, px + 2, 39, R["white"][5])

    # Pro Tri-Color Beach Volleyball resting in foreground (cx=41, cy=39, r=4.2)
    c.shadow_ellipse(42, 42.5, 4.5, 2.0, R["pavement"][1])
    vcx, vcy, vr = 41.0, 38.5, 4.2
    for y in range(34, 44):
        for x in range(36, 46):
            dx = (x - vcx) / vr
            dy = (y - vcy) / vr
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.78:
                    col = R["navy"][1]
                elif dy < -0.2:
                    col = R["yellow"][5] if dx < 0.2 else R["yellow"][4]
                elif dx < -0.1:
                    col = R["blue"][4] if dy < 0.3 else R["blue"][3]
                else:
                    col = R["white"][6] if (dx + dy) < 0.35 else R["coolwhite"][3]
                c.set(x, y, col)
    c.set(40, 36, R["white"][6])

    return c.save("mo2k-c14-beach-volleyball")


# ---------------------------------------------------------------------------
# 9. mo2k-c14-beach-sandcastle (2x2 = 32x32, Class C)
# Elaborate golden-sand beach castle crowned with a tiny red pennant flag
# beside starfish and plastic shovel
# ---------------------------------------------------------------------------
def _draw_sand_turret(c: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    # Cylindrical sand tower body with warm golden sun-drenched gradient
    for y in range(y0 + 2, y1 + 1):
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == y1:
                col = R["earth"][0]
            elif x == x0 + 1:
                col = R["cream"][5]
            elif x <= x0 + w // 2:
                col = R["yellow"][4] if (x + y) % 5 != 0 else R["cream"][4]
            elif x < x1 - 1:
                col = R["cedar"][5]
            else:
                col = R["cedar"][3]
            c.set(x, y, col)
    # 3/4 Top Elliptical Rim + Castellated Battlements (merlons)
    c.hline(x0 + 1, x1 - 1, y0 + 2, R["cream"][6])
    c.hline(x0 + 1, x1 - 1, y0 + 3, R["earth"][1])
    for mx in range(x0, x1 + 1, 2):
        c.rect(mx, y0, min(x1, mx + 1), y0 + 1, R["cream"][5] if mx < x0 + w // 2 else R["cedar"][5])
        c.set(mx, y0, R["earth"][0] if mx in (x0, x1) else R["cream"][6])


def gen_beach_sandcastle() -> Path:
    c = Canvas(2, 2)

    # Golden sculpted sand mound apron base (cx=15, cy=25.5, rx=13, ry=4.5)
    c.shadow_ellipse(16.5, 27.0, 13.5, 4.0, R["pavement"][1])
    for y in range(21, 30):
        for x in range(2, 29):
            nx = (x - 15.0) / 13.0
            ny = (y - 25.5) / 4.2
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.82:
                    col = R["earth"][1]
                elif nx < -0.2 and ny < 0.2:
                    col = R["cream"][5]
                elif nx < 0.3:
                    col = R["cedar"][6]
                else:
                    col = R["cedar"][4]
                c.set(x, y, col)

    # Rear left & rear right sand turrets (higher y for 3/4 courtyard depth!)
    _draw_sand_turret(c, 5, 10, 6, 10)
    _draw_sand_turret(c, 19, 10, 6, 10)

    # Tall Central Keep Tower (x=10..19, y=6..21)
    _draw_sand_turret(c, 10, 6, 10, 15)
    # Recessed dark arrow-slit windows on central keep
    c.vline(13, 11, 13, R["wood"][0])
    c.vline(16, 11, 13, R["wood"][0])

    # Tiny toothpick pole + bright crimson-red fluttering pennant flag! (x=14..21, y=1..6)
    c.vline(14, 1, 6, R["wood"][2])
    c.rect(15, 1, 18, 4, R["red"][4])
    c.rect(19, 2, 21, 3, R["red"][3])
    c.hline(15, 18, 1, R["red"][5])
    c.set(15, 4, R["red"][2])

    # Front Curtain Wall with 3/4 Battlements & Carved Horseshoe Archway Gate (x=9..20, y=17..26)
    c.rect(9, 18, 20, 26, R["cedar"][5])
    c.hline(9, 20, 17, R["cream"][6])  # top wall walkway
    for mx in range(10, 20, 3):
        c.rect(mx, 16, mx + 1, 17, R["cream"][5])
    # Dark recessed castle gate arch (x=13..16, y=21..26) + little sand steps
    c.rect(13, 21, 16, 26, R["wood"][0])
    c.hline(14, 15, 20, R["wood"][0])
    c.hline(12, 17, 27, R["cream"][5])
    c.hline(12, 17, 28, R["cedar"][4])

    # Front left & front right cylindrical sand turrets (x=4..9 and x=20..25, y=15..26)
    _draw_sand_turret(c, 4, 15, 6, 12)
    _draw_sand_turret(c, 20, 15, 6, 12)
    c.vline(6, 20, 22, R["wood"][1])
    c.vline(22, 20, 22, R["wood"][1])

    # Bright Coral-Orange Starfish & Pearly Seashell on front-left sand (x=3..10, y=25..30)
    star_pts = [(5, 25), (3, 27), (7, 27), (4, 29), (6, 29), (5, 27), (5, 26), (4, 27), (6, 27)]
    for sx, sy in star_pts:
        c.set(sx, sy, R["orange"][4])
    c.set(5, 27, R["red"][4])
    c.set(5, 26, R["orange"][5])
    # White spiral shell at (9..10, 28..29)
    c.rect(9, 28, 10, 29, R["white"][6])
    c.set(10, 29, R["kinari"][2])

    # Cheerful Turquoise Plastic Shovel stuck into sand on right (x=25..30, y=15..28)
    # Scoop embedded at bottom (x=24..28, y=23..28)
    c.rect(24, 24, 28, 28, R["teal"][1])
    c.rect(25, 24, 27, 27, R["teal"][4])
    c.set(25, 24, R["teal"][5])
    # Angled shaft & D-grip handle at top (x=26..30, y=15..23)
    c.line(26, 23, 28, 18, R["teal"][4])
    c.line(27, 23, 29, 18, R["teal"][2])
    c.rect(27, 15, 30, 17, R["teal"][4])
    c.hline(27, 30, 15, R["teal"][5])
    c.set(28, 16, R["white"][6])

    return c.save("mo2k-c14-beach-sandcastle")


# ---------------------------------------------------------------------------
# 10. mo2k-c14-beach-tiki-bar (4x3 = 64x48, Class A)
# Festive thatched-roof bamboo beach tiki drink bar counter lined with
# pineapples, colorful cocktails, and barstools
# ---------------------------------------------------------------------------
def _draw_bamboo_stool(c: Canvas, cx: int, y0: int) -> None:
    c.shadow_ellipse(cx + 1, y0 + 10, 4.5, 2.0, R["pavement"][1])
    # Splayed bamboo legs + ring stretcher (y0+4..y0+10)
    c.vline(cx - 2, y0 + 4, y0 + 10, R["straw"][3])
    c.vline(cx - 3, y0 + 4, y0 + 10, R["wood"][0])
    c.vline(cx + 2, y0 + 4, y0 + 10, R["straw"][2])
    c.vline(cx + 3, y0 + 4, y0 + 10, R["wood"][0])
    c.vline(cx, y0 + 4, y0 + 9, R["wood"][1])  # rear leg
    c.hline(cx - 2, cx + 2, y0 + 7, R["cedar"][4])  # bamboo ring footrest
    # 4px elliptical woven straw top cushion (y0..y0+3) + 1px dark rim
    c.rect(cx - 3, y0, cx + 3, y0 + 4, R["wood"][0])
    c.rect(cx - 2, y0, cx + 2, y0 + 2, R["straw"][4])
    c.hline(cx - 2, cx + 1, y0, R["straw"][5])
    c.hline(cx - 2, cx + 2, y0 + 3, R["cedar"][3])


def gen_beach_tiki_bar() -> Path:
    c = Canvas(4, 3)

    # Strict vertical outer posts x=6..57, rich thatched roof overhang x=2..61
    c.shadow_under(7, 40, 60, 44, R["pavement"][1])

    # Tropical green palm fronds peeking playfully from left & right posts!
    for dx, dy in ((-3, 18), (-4, 19), (-2, 19), (-3, 21), (-4, 22)):
        c.set(7 + dx, dy, R["foliage"][4] if dy < 20 else R["foliage"][3])
        c.set(56 - dx, dy, R["foliage"][4] if dy < 20 else R["foliage"][2])

    # Shaded Back-Bar Interior & Illuminated Tropical Bottle Shelf (x=9..54, y=17..25)
    c.rect(9, 17, 54, 25, R["wood"][0])
    c.hline(10, 53, 22, R["cedar"][3])  # back-bar bottle shelf
    bottles = [
        (13, R["teal"][4]), (16, R["orange"][4]), (19, R["red"][4]),
        (23, R["foliage"][5]), (26, R["yellow"][4]), (37, R["glass"][5]),
        (40, R["pink"][4]), (43, R["orange"][5]), (47, R["teal"][5]), (50, R["red"][4]),
    ]
    for bx, bc in bottles:
        c.rect(bx, 19, bx + 1, 21, bc)
        c.set(bx, 18, R["white"][6])

    # Vertical Bamboo Corner Posts (x=6..9 and x=54..57, y=16..41) + Tiki Mask Carvings
    for px in (6, 54):
        c.rect(px, 16, px + 3, 41, R["wood"][0])
        c.vline(px + 1, 17, 40, R["straw"][5] if px == 6 else R["straw"][4])
        c.vline(px + 2, 17, 40, R["straw"][3])
        for ny in (19, 24):
            c.hline(px + 1, px + 2, ny, R["wood"][1])
        # Tiny carved wooden Tiki mask mounted on post (y=19..24)
        mx = px + 1
        c.rect(mx, 20, mx + 2, 24, R["cedar"][3])
        c.set(mx, 21, R["teal"][5])      # glowing turquoise tiki eye
        c.set(mx + 2, 21, R["teal"][5])
        c.hline(mx, mx + 2, 23, R["white"][5])  # tiki grin

    # Class A Bamboo Bar Counter (x=6..57, y=25..41)
    # 6px deep horizontal polished teak/bamboo counter top (y=25..30) + 1px front lip (y=31)
    c.rect(6, 25, 57, 41, R["wood"][0])
    c.rect(7, 25, 56, 30, R["cedar"][4])
    c.rect(7, 25, 42, 28, R["cedar"][5])  # sun-drenched counter top plane
    c.hline(7, 56, 27, R["cedar"][3])     # plank seam
    c.hline(7, 56, 31, R["cream"][6])     # 1px crisp front counter lip
    c.hline(7, 56, 32, R["wood"][0])      # 1px eave shadow under counter overhang

    # Vertical Bamboo-Culm Front Paneling (y=33..40) with dark rattan lashings
    for x in range(7, 57):
        stalk = (x - 7) % 3
        for y in range(33, 41):
            if y in (35, 39):
                col = R["wood"][1] if stalk != 0 else R["cedar"][4]
            elif stalk == 0:
                col = R["straw"][5] if x < 44 else R["straw"][4]
            elif stalk == 1:
                col = R["straw"][3]
            else:
                col = R["wood"][1]
            c.set(x, y, col)

    # Tropical Countertop Feast: Pineapple, Blue Lagoon, Mai-Tai, Coconut, Citrus Bowl!
    # 1) Whole Golden Pineapple with green spiky crown (x=10..14, y=20..28)
    c.rect(10, 24, 14, 28, R["orange"][2])
    c.rect(11, 24, 13, 27, R["yellow"][4])
    c.set(11, 25, R["yellow"][5])
    c.set(12, 26, R["orange"][4])
    c.hline(10, 14, 22, R["foliage"][4])
    c.hline(11, 13, 21, R["foliage"][5])
    c.set(12, 20, R["foliage"][6])

    # 2) Blue Hawaiian Goblet + Pink Umbrella (x=20..23, y=22..28)
    c.rect(21, 24, 22, 28, R["glass"][5])
    c.set(21, 24, R["glass"][6])
    c.hline(20, 22, 22, R["pink"][4])
    c.set(21, 21, R["pink"][5])

    # 3) Tall Sunset Mai-Tai + Yellow Umbrella (x=29..32, y=22..28)
    c.rect(30, 24, 31, 28, R["orange"][4])
    c.set(30, 26, R["red"][4])
    c.hline(30, 32, 22, R["yellow"][5])
    c.set(29, 23, R["foliage"][5])

    # 4) Fresh Green Coconut Drink + Red Straw (x=38..42, y=23..28)
    c.rect(38, 25, 42, 28, R["foliage"][3])
    c.rect(39, 25, 41, 27, R["foliage"][4])
    c.hline(39, 41, 24, R["white"][6])
    c.set(41, 22, R["red"][4])
    c.set(42, 21, R["red"][4])

    # 5) Tropical Fruit Bowl of Limes & Oranges (x=47..52, y=25..28)
    c.rect(47, 27, 52, 28, R["wood"][2])
    c.set(48, 26, R["orange"][5])
    c.set(49, 25, R["yellow"][5])
    c.set(50, 26, R["foliage"][5])
    c.set(51, 26, R["orange"][4])

    # Festive 3/4 Layered Palm-Thatch Hip Roof (x=2..61, y=1..17 = 17px deep golden thatch!)
    for y in range(3, 17):
        inset = max(0, (13 - y) // 2)
        lx = 2 + inset
        rx = 61 - inset
        tier = 0 if y < 8 else (1 if y < 12 else 2)
        is_tier_lip = y in (7, 11, 15)
        for x in range(lx, rx + 1):
            frond = (x * 3 + tier * 5) % 5
            right_shade = 1 if x > 44 else 0
            if x in (lx, rx) or y == 3:
                col = R["straw"][0]
            elif is_tier_lip:
                col = R["straw"][1] if frond in (0, 3) else R["straw"][4 - right_shade]
            else:
                if frond == 0:
                    col = R["straw"][5 - right_shade]
                elif frond in (1, 2):
                    col = R["cream"][5 - right_shade] if y < 13 else R["straw"][4 - right_shade]
                elif frond == 3:
                    col = R["straw"][3 - right_shade]
                else:
                    col = R["cedar"][5 - right_shade]
            c.set(x, y, col)

    # Shaggy overhanging golden thatch fringe along y=16..18
    for x in range(3, 61):
        if x % 2 == 0:
            c.set(x, 16, R["straw"][4] if x < 44 else R["straw"][3])
            c.set(x, 17, R["straw"][1])
        else:
            c.set(x, 16, R["straw"][2])
            if x % 3 == 0:
                c.set(x, 18, R["straw"][3])

    # Bamboo ridge beam crowning the roof (x=9..54, y=1..3)
    c.rect(9, 1, 54, 3, R["wood"][0])
    c.hline(10, 53, 2, R["cedar"][6])
    for lx in range(14, 52, 8):
        c.vline(lx, 1, 3, R["wood"][1])

    # Festive Turquoise Surfboard "TIKI" Sign mounted on front roof (x=20..43, y=10..15)
    c.ellipse(31.5, 12.5, 11.8, 3.0, R["wood"][0])
    c.ellipse(31.5, 12.5, 10.8, 2.2, R["teal"][3])
    c.hline(23, 40, 11, R["teal"][5])
    # Crisp mini pixel motif ("T I K I" + pink hibiscus flower at right end!)
    for tx in (25, 29, 32, 36):
        c.vline(tx, 12, 13, R["white"][6])
    c.hline(24, 26, 12, R["yellow"][5])
    c.set(33, 12, R["yellow"][5])
    c.set(33, 13, R["white"][6])
    # Pink hibiscus blossom on sign
    c.rect(38, 12, 39, 13, R["pink"][4])
    c.set(38, 12, R["pink"][5])
    c.set(39, 13, R["yellow"][5])

    # Glowing Tropical String Lanterns hanging under the thatch eaves (y=17..19)
    bulbs = [
        (11, R["yellow"][5]), (17, R["red"][4]), (24, R["teal"][5]),
        (31, R["yellow"][5]), (39, R["pink"][4]), (46, R["yellow"][5]), (52, R["teal"][5]),
    ]
    for bx, bc in bulbs:
        c.set(bx, 17, R["wood"][1])
        c.rect(bx, 18, bx + 1, 19, bc)
        c.set(bx, 18, R["white"][6])

    # 3 Round Woven-Top Bamboo Barstools in Front (y=35..46)
    for sx in (16, 31, 46):
        _draw_bamboo_stool(c, sx, 35)

    return c.save("mo2k-c14-beach-tiki-bar")


# ---------------------------------------------------------------------------
# Build 4x Labeled QA Preview Sheet (preview_4x.png)
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c14-beach-parasol-st", "Class C | 3x3", gen_beach_parasol_st),
    ("mo2k-c14-beach-lounger-2", "Class A | 4x2", gen_beach_lounger_2),
    ("mo2k-c14-beach-lifeguard", "Class C | 2x3", gen_beach_lifeguard),
    ("mo2k-c14-beach-surf-rack", "Class C | 3x3", gen_beach_surf_rack),
    ("mo2k-c14-beach-cabana-bed", "Class A | 4x3", gen_beach_cabana_bed),
    ("mo2k-c14-beach-shower-out", "Class C | 1x3", gen_beach_shower_out),
    ("mo2k-c14-beach-tube-float", "Class C | 2x2", gen_beach_tube_float),
    ("mo2k-c14-beach-volleyball", "Class C | 4x3", gen_beach_volleyball),
    ("mo2k-c14-beach-sandcastle", "Class C | 2x2", gen_beach_sandcastle),
    ("mo2k-c14-beach-tiki-bar", "Class A | 4x3", gen_beach_tiki_bar),
]


def build_preview_4x(written: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w, cell_h = 292, 256
    pad = 12
    header_h = 36
    sheet = Image.new(
        "RGBA",
        (cols * cell_w + pad * 2, rows * cell_h + header_h + pad * 2),
        (24, 30, 42, 255),
    )
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (pad + 4, 10),
        "Modern Objects 2000 - c14_b06 (Beach & Resort 10-Pack) | 4x Nearest QA Sheet | Palette: fable-city.json",
        fill=(238, 242, 248, 255),
    )

    for idx, (stem, meta, path) in enumerate(written):
        col_i = idx % cols
        row_i = idx // cols
        x0 = pad + col_i * cell_w
        y0 = header_h + pad + row_i * cell_h

        # Card box + warm sandy-neutral & dark dual-tone checkerboard backdrop so white & dark edges both pop
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(38, 46, 62, 255),
            outline=(74, 88, 112, 255),
        )
        short = stem.replace("mo2k-c14-", "")
        im = Image.open(path).convert("RGBA")
        draw.text((x0 + 10, y0 + 9), f"{idx + 1}. {short}", fill=(240, 245, 252, 255))
        draw.text((x0 + 10, y0 + 23), f"{meta} ({im.width}x{im.height}px)", fill=(154, 182, 214, 255))

        # Checkerboard stage area
        st_x0, st_y0 = x0 + 10, y0 + 40
        st_w, st_h = cell_w - 20, cell_h - 50
        for cy in range(st_y0, st_y0 + st_h, 16):
            for cx in range(st_x0, st_x0 + st_w, 16):
                even = ((cx - st_x0) // 16 + (cy - st_y0) // 16) % 2 == 0
                c_fill = (54, 64, 82, 255) if even else (46, 55, 72, 255)
                draw.rectangle(
                    [cx, cy, min(st_x0 + st_w - 1, cx + 15), min(st_y0 + st_h - 1, cy + 15)],
                    fill=c_fill,
                )

        up = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = st_x0 + (st_w - up.width) // 2
        py = st_y0 + (st_h - up.height) // 2
        sheet.alpha_composite(up, (px, py))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, str, Path]] = []
    for stem, meta, fn in ITEMS:
        out = fn()
        written.append((stem, meta, out))
        print(f"Generated {out.name}")
    prev = build_preview_4x(written)
    print(f"Generated 4x QA preview -> {prev}")


if __name__ == "__main__":
    main()
