#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Art Generator — Japanese Rural Objects J02 (j02_inaka_road_bus)
Batch j02_b05: Showa Enamel Signs (ホーロー看板), Walls & Roadside Notice Boards (10 sprites)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
Perspective: Strict 3/4 Orthographic (Form-Class A & Form-Class B physical-depth rules)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is forbidden"
    return (r, g, b, 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for ramp in P.values() for c in ramp
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def outline_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        cmap: dict[str, tuple[int, int, int, int]],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in cmap:
                    self.set(x0 + dx, y0 + dy, cmap[ch])

    def validate(self, name: str) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette {(r,g,b)} at ({x},{y})"


def draw_weed_tuft(c: Canvas, cx: int, by: int, variant: int = 0) -> None:
    """Tiny roadside grass/moss tuft anchored at y=by."""
    g0, g1, g2, g3 = P["foliage"][1], P["lawn"][2], P["lawn"][4], P["moss"][4]
    c.set(cx, by, g0)
    c.set(cx - 1, by, g1)
    c.set(cx + 1, by, g1)
    c.set(cx, by - 1, g2)
    if variant % 2 == 0:
        c.set(cx - 1, by - 1, g1)
        c.set(cx + 1, by - 2, g3)
        c.set(cx + 1, by - 1, g2)
    else:
        c.set(cx - 1, by - 2, g2)
        c.set(cx + 1, by - 1, g3)
    if variant == 2:
        c.set(cx, by - 2, P["yellow"][4])


# ==============================================================================
# 1. jp-j02-enamel-wall-a (3x2 = 48x32 px, Form-Class B)
# Rusted corrugated-tin Japanese rural barn wall nailed with vintage colorful
# Showa enamel metal ads (crimson soda & golden curry retro plates).
# ==============================================================================
def build_enamel_wall_a() -> Canvas:
    c = Canvas(48, 32)
    # Grounded drop shadow (bottom + right)
    c.rect(3, 30, 46, 31, P["asphalt"][0])
    c.vline(46, 4, 30, P["asphalt"][0])
    c.vline(45, 3, 29, P["asphalt"][1])

    # 3/4 Top wooden & rusted-flashing barn wall coping (y=1..5: 5px top + front lip)
    c.hline(2, 44, 1, P["wood"][1])
    c.rect(3, 2, 43, 4, P["wood"][3])
    c.hline(3, 43, 2, P["wood"][4])
    # Rusted galvanized flashing plates patched over timber cap
    for sx in (7, 19, 32):
        c.rect(sx, 2, sx + 7, 4, P["steel"][3])
        c.hline(sx, sx + 7, 2, P["steel"][4])
        c.set(sx + 1, 3, P["rooftile"][3])
        c.set(sx + 5, 4, P["orange"][2])
    # Front lip highlight at y=5 + eave shadow at y=6
    c.hline(2, 44, 5, P["cedar"][4])
    for sx in (7, 19, 32):
        c.hline(sx, sx + 7, 5, P["steel"][5])
    c.vline(2, 1, 29, P["steel"][1])
    c.vline(44, 1, 29, P["steel"][0])

    # Vertical corrugated tin ribs (y=6..26, x=3..43)
    # 3px pitch: ridge light, mid slope, flute shadow
    for x in range(3, 44):
        phase = (x - 3) % 3
        if phase == 0:
            col = P["steel"][4]
            top_sh = P["steel"][2]
        elif phase == 1:
            col = P["steel"][3]
            top_sh = P["steel"][1]
        else:
            col = P["steel"][1]
            top_sh = P["steel"][0]
        c.vline(x, 7, 26, col)
        c.set(x, 6, top_sh)
        if phase == 0:
            c.set(x, 7, P["steel"][5])

    # Horizontal seam line & bolt rivets across corrugated tin at y=15
    for x in range(3, 44):
        if (x - 3) % 3 != 2:
            c.set(x, 15, P["steel"][2])
    for rx in range(5, 43, 6):
        c.set(rx, 8, P["steel"][1])
        c.set(rx, 24, P["rooftile"][2])

    # Authentic Showa rust patches & drips on tin ribs
    rust_patches = [
        (4, 7, 3, 4), (13, 6, 4, 3), (22, 19, 4, 7),
        (36, 6, 5, 3), (39, 20, 4, 6), (8, 23, 5, 4), (28, 22, 5, 5),
    ]
    for rx, ry, rw, rh in rust_patches:
        for dy in range(rh):
            for dx in range(rw):
                px_x, px_y = rx + dx, ry + dy
                if (dx + dy) % 3 == 0:
                    c.set(px_x, px_y, P["rooftile"][2])
                elif (dx * 2 + dy) % 3 == 1:
                    c.set(px_x, px_y, P["orange"][2])
                else:
                    c.set(px_x, px_y, P["brick"][3])
    # Rust streaks along bottom hem of tin (y=25..26)
    for x in range(3, 44):
        if (x * 5) % 4 in (0, 1):
            c.set(x, 26, P["rooftile"][2])
        if (x * 7) % 5 == 0:
            c.set(x, 25, P["orange"][2])

    # Concrete/stone barn foundation plinth (y=27..29)
    c.hline(2, 44, 27, P["concrete"][4])
    c.rect(3, 28, 43, 29, P["concrete"][2])
    c.hline(3, 43, 29, P["concrete"][1])
    for jx in (14, 27, 38):
        c.vline(jx, 27, 29, P["concrete"][0])
    c.set(9, 28, P["moss"][2])
    c.set(10, 29, P["moss"][3])
    c.set(31, 28, P["moss"][2])

    # --- Sign 1 (Left): Vintage Crimson Soda Enamel Ad (x=5..21, y=9..23) ---
    # 1px cast shadow onto tin
    c.hline(6, 22, 24, P["steel"][0])
    c.vline(22, 10, 24, P["steel"][0])
    # Crimson enamel plate body
    c.outline_box(5, 9, 21, 23, P["red"][0], P["red"][2])
    # Inner white enamel rim + glossy top-left sheen
    c.outline_box(6, 10, 20, 22, P["white"][5], P["red"][3])
    c.hline(7, 19, 11, P["red"][4])
    c.set(6, 10, P["white"][6])
    # Soda glass bottle icon on left of plate (x=8..11, y=12..21)
    bottle_rows = [
        ".Y..",
        ".G..",
        "GGG.",
        "GWG.",
        "GRG.",
        "GWG.",
        "GGG.",
        "GGG.",
    ]
    c.bitmap(8, 13, bottle_rows, {
        "Y": P["yellow"][4],
        "G": P["glass"][5],
        "W": P["white"][6],
        "R": P["red"][3],
    })
    # Retro vertical/horizontal white katakana strokes + golden fizz star on right (x=13..19)
    soda_txt = [
        "WW.WW",
        ".W..W",
        "WW.WW",
        ".....",
        "YYYYY",
        ".W.W.",
        "WW.WW",
    ]
    c.bitmap(13, 13, soda_txt, {
        "W": P["white"][6],
        "Y": P["yellow"][4],
    })
    # Rusty nail corners on crimson sign
    c.set(5, 9, P["rooftile"][1])
    c.set(21, 9, P["rooftile"][2])
    c.set(5, 23, P["rooftile"][1])
    c.set(20, 22, P["orange"][2])
    c.set(21, 23, P["rooftile"][1])

    # --- Sign 2 (Right): Vintage Golden Curry Enamel Ad (x=24..42, y=8..21) ---
    c.hline(25, 43, 22, P["steel"][0])
    c.vline(43, 9, 22, P["steel"][0])
    c.outline_box(24, 8, 42, 21, P["wood"][0], P["yellow"][3])
    # Top crimson header band inside golden plate
    c.rect(25, 9, 41, 12, P["red"][2])
    c.hline(25, 41, 9, P["red"][3])
    # White miniature lettering in crimson header
    for tx in (27, 28, 30, 32, 33, 35, 37, 39):
        c.set(tx, 10, P["white"][6])
    for tx in (27, 31, 33, 36, 39):
        c.set(tx, 11, P["cream"][5])
    # Golden yellow lower field with warm orange shading
    c.rect(25, 13, 41, 20, P["yellow"][4])
    c.hline(25, 41, 13, P["yellow"][5])
    c.hline(25, 41, 20, P["orange"][3])
    # Curry rice dish icon on left (x=26..31, y=14..19): steam + white plate with rice & curry roux!
    curry_icon = [
        "..C.C.",
        "......",
        ".WWOO.",
        "WWROOO",
        "WWOOOO",
        ".WWWW.",
    ]
    c.bitmap(26, 14, curry_icon, {
        "C": P["cream"][6],
        "W": P["white"][6],
        "R": P["red"][3],
        "O": P["wood"][2],
    })
    # Bold crimson kanji/katakana strokes for カレー on right (x=33..40, y=14..19)
    curry_txt = [
        "RRR.R...",
        ".R.R.R..",
        "R..R..RR",
        "........",
        "RRRRRRR.",
    ]
    c.bitmap(33, 14, curry_txt, {"R": P["red"][1]})
    # Chipped rust corners + drips below sign
    c.set(24, 8, P["rooftile"][1])
    c.set(42, 21, P["rooftile"][1])
    c.set(41, 20, P["rooftile"][2])
    c.set(25, 22, P["orange"][2])
    c.set(25, 23, P["rooftile"][3])

    # Small roadside weeds at base
    draw_weed_tuft(c, 6, 29, 0)
    draw_weed_tuft(c, 41, 29, 1)
    return c


# ==============================================================================
# 2. jp-j02-enamel-wall-b (3x2 = 48x32 px, Form-Class B)
# Weathered dark cedar rural plank fence adorned with peeling cobalt-blue and
# vermilion vintage Showa enamel metal signboards.
# ==============================================================================
def build_enamel_wall_b() -> Canvas:
    c = Canvas(48, 32)
    # Grounded drop shadow
    c.rect(3, 30, 46, 31, P["asphalt"][0])
    c.vline(46, 4, 30, P["asphalt"][0])
    c.vline(45, 3, 29, P["asphalt"][1])

    # 3/4 Top weathered cedar coping board (kasagi, y=1..5: 5px top + front bevel)
    c.hline(2, 44, 1, P["darkwood"][0])
    c.rect(3, 2, 43, 4, P["cedar"][2])
    c.hline(3, 43, 2, P["cedar"][3])
    # Woodgrain streaks & moss flecks on 3/4 top rail
    for gx in (6, 7, 15, 16, 17, 28, 29, 37, 38):
        c.set(gx, 3, P["cedar"][4])
    for gx in (11, 12, 23, 34):
        c.set(gx, 4, P["wood"][2])
    c.set(39, 2, P["moss"][2])
    c.set(40, 3, P["moss"][3])
    # Front highlight bevel of cedar cap (y=5) + eave overhang shadow (y=6..7)
    c.hline(2, 44, 5, P["cedar"][5])
    c.vline(2, 1, 29, P["darkwood"][0])
    c.vline(44, 1, 29, P["darkwood"][0])

    # Three proud timber fence posts (x=3..5, x=22..24, x=41..43)
    # Dark charred cedar (yakisugi) vertical planks across fence (y=6..27)
    for x in range(3, 44):
        plank_idx = (x - 3) // 4
        is_seam = (x - 3) % 4 == 3
        if is_seam:
            c.vline(x, 6, 27, P["darkwood"][1])
        else:
            base_tone = P["darkwood"][3] if plank_idx % 2 == 0 else P["wood"][2]
            hi_tone = P["darkwood"][4] if plank_idx % 2 == 0 else P["wood"][3]
            c.vline(x, 6, 27, base_tone)
            if (x - 3) % 4 == 0:
                c.vline(x, 8, 26, hi_tone)
        # Eave shadow directly beneath 3/4 top cap
        c.set(x, 6, P["darkwood"][0])
        c.set(x, 7, P["darkwood"][1] if not is_seam else P["darkwood"][0])

    # Horizontal nail batten rail visible across planks at y=16 and y=25
    for x in range(3, 44):
        if (x - 3) % 4 != 3:
            c.set(x, 16, P["darkwood"][2])
            c.set(x, 25, P["darkwood"][2])
    # Wood knots
    for kx, ky in ((4, 12), (16, 21), (30, 24), (42, 14)):
        c.set(kx, ky, P["darkwood"][1])
        c.set(kx, ky + 1, P["wood"][4])

    # Stone base curb (y=28..29)
    c.hline(2, 44, 28, P["stone"][3])
    c.hline(2, 44, 29, P["stone"][1])
    for sx in (12, 24, 36):
        c.vline(sx, 28, 29, P["stone"][0])

    # --- Sign 1 (Left): Peeling Vertical Cobalt-Blue Showa Pillar Sign (x=6..14, y=8..26) ---
    c.vline(15, 9, 27, P["darkwood"][0])
    c.hline(7, 15, 27, P["darkwood"][0])
    c.outline_box(6, 8, 14, 26, P["navy"][0], P["blue"][2])
    c.vline(7, 9, 25, P["blue"][3])
    c.hline(7, 13, 9, P["blue"][4])
    # Top red circular crest stamp
    c.rect(9, 10, 11, 12, P["red"][3])
    c.set(10, 11, P["white"][6])
    # Crisp white vertical kanji column (x=9..11, y=14..23)
    pillar_kanji = [
        "WWW",
        ".W.",
        "WWW",
        "...",
        "W.W",
        "WWW",
        "W.W",
        "...",
        ".W.",
        "WWW",
    ]
    c.bitmap(9, 14, pillar_kanji, {"W": P["white"][6]})
    # Peeling bottom-right corner! Bent metal flap + dark rusty exposed wood underneath
    c.rect(12, 23, 14, 26, P["brick"][1])
    c.set(14, 25, P["darkwood"][2])
    c.set(14, 26, P["darkwood"][1])
    c.set(11, 24, P["coolwhite"][4])
    c.set(12, 23, P["coolwhite"][5])
    c.set(11, 25, P["blue"][4])
    # Top-left rust chip
    c.set(6, 8, P["rooftile"][2])
    c.set(7, 8, P["orange"][2])

    # --- Sign 2 (Right): Peeling Vermilion & Cream Showa Enamel Signboard (x=18..41, y=8..20) ---
    c.hline(19, 42, 21, P["darkwood"][0])
    c.vline(42, 9, 21, P["darkwood"][0])
    c.outline_box(18, 8, 41, 20, P["red"][0], P["red"][3])
    # Glossy vermilion highlight + inner cream border
    c.hline(19, 40, 9, P["orange"][3])
    c.rect(19, 10, 40, 19, P["red"][2])
    # Left cream circular/diamond emblem (x=20..25, y=11..17)
    emblem = [
        "..CC..",
        ".CWWC.",
        "CWRRWC",
        "CWRRWC",
        ".CWWC.",
        "..CC..",
    ]
    c.bitmap(20, 11, emblem, {
        "C": P["cream"][4],
        "W": P["white"][6],
        "R": P["red"][3],
    })
    # Bold white & golden retro lettering + bottom cream ribbon (x=27..39)
    verm_txt = [
        "WW.WWW.WW.WW",
        ".W..W..W..W.",
        "WW..W..WW.WW",
        "............",
        "YYYYYYYYYYYY",
        "RRRR.RR.RRRR",
    ]
    c.bitmap(27, 11, verm_txt, {
        "W": P["white"][6],
        "Y": P["cream"][5],
        "R": P["navy"][2],
    })
    # Peeling / rusted patches along top-right & bottom-left of vermilion sign + rust drips
    c.rect(39, 8, 41, 10, P["brick"][2])
    c.set(41, 8, P["darkwood"][1])
    c.set(38, 9, P["coolwhite"][4])
    c.rect(18, 19, 20, 20, P["rooftile"][2])
    c.set(19, 21, P["rooftile"][2])
    c.set(19, 22, P["wood"][2])
    c.set(39, 21, P["rooftile"][2])

    # Small secondary teal/white enamel address/insurance mini-plate (x=20..28, y=22..26)
    c.outline_box(20, 22, 28, 26, P["teal"][0], P["teal"][3])
    c.hline(21, 27, 23, P["teal"][4])
    for wx in (22, 24, 26):
        c.set(wx, 24, P["white"][6])

    draw_weed_tuft(c, 5, 29, 1)
    draw_weed_tuft(c, 35, 29, 2)
    return c


# ==============================================================================
# 3. jp-j02-enamel-wall-c (3x2 = 48x32 px, Form-Class B)
# Classic Japanese rural wooden wall mounted with iconic retro white-and-blue
# '塩' (salt) and crimson 'たばこ' (tobacco) vintage enamel signs.
# ==============================================================================
def build_enamel_wall_c() -> Canvas:
    c = Canvas(48, 32)
    # Grounded drop shadow
    c.rect(3, 30, 46, 31, P["asphalt"][0])
    c.vline(46, 4, 30, P["asphalt"][0])
    c.vline(45, 3, 29, P["asphalt"][1])

    # 3/4 Top small kawara/copper shop-wall coping ledge (y=1..5: 5px 3/4 top + front drip)
    c.hline(2, 44, 1, P["kawara"][0])
    for x in range(3, 44):
        flute = (x - 3) % 4
        if flute == 0:
            c.vline(x, 2, 4, P["kawara"][5])
            c.set(x, 5, P["kawara"][6])
        elif flute in (1, 2):
            c.vline(x, 2, 4, P["kawara"][3])
            c.set(x, 5, P["kawara"][4])
        else:
            c.vline(x, 2, 4, P["kawara"][1])
            c.set(x, 5, P["kawara"][2])
        c.set(x, 2, P["kawara"][4] if flute != 3 else P["kawara"][2])
    c.vline(2, 1, 29, P["wood"][0])
    c.vline(44, 1, 29, P["wood"][0])

    # Horizontal cedar clapboard siding (shitami-ita, y=6..25)
    # 4px courses with crisp lap shadow beneath each board
    for y in range(6, 26):
        course_row = (y - 6) % 4
        if y == 6:
            col = P["wood"][1]  # eave shadow under kawara ledge
        elif course_row == 0:
            col = P["cedar"][4]
        elif course_row in (1, 2):
            col = P["cedar"][3]
        else:
            col = P["wood"][2]  # lap shadow line
        c.hline(3, 43, y, col)

    # Vertical corner timber trim posts (x=3..4 and x=42..43)
    c.rect(3, 6, 4, 25, P["wood"][2])
    c.vline(4, 7, 25, P["wood"][3])
    c.rect(42, 6, 43, 25, P["wood"][1])
    c.vline(42, 7, 25, P["wood"][2])

    # Subtle woodgrain variations on clapboards
    for gx, gy in ((8, 8), (15, 12), (35, 8), (12, 20), (29, 24), (38, 16)):
        c.hline(gx, gx + 2, gy, P["cedar"][2])

    # Plastered mortar & cut-stone shop foundation (y=26..29)
    c.hline(2, 44, 26, P["stone"][5])
    c.rect(3, 27, 43, 29, P["stone"][3])
    c.hline(3, 43, 29, P["stone"][1])
    for jx in (13, 26, 37):
        c.vline(jx, 26, 29, P["stone"][1])
    c.hline(15, 18, 28, P["moss"][2])
    c.set(16, 29, P["moss"][3])

    # --- Sign 1 (Left): Iconic White-and-Blue '塩' (Salt) Enamel Sign (x=6..15, y=8..24) ---
    c.vline(16, 9, 25, P["wood"][0])
    c.hline(7, 16, 25, P["wood"][0])
    c.outline_box(6, 8, 15, 24, P["blue"][1], P["white"][6])
    # Cobalt-blue curved/arched top header ('専売')
    c.rect(7, 9, 14, 11, P["blue"][2])
    c.hline(8, 13, 9, P["blue"][3])
    c.set(9, 10, P["white"][5])
    c.set(12, 10, P["white"][5])
    # Subtle coolwhite shading on right/bottom of white enamel field
    c.vline(14, 12, 22, P["coolwhite"][4])
    # Clear pixel kanji '塩' (6x7 at x=8..13, y=13..19): left '土' + right top + '口' + '皿'
    shio_kanji = [
        ".B.B..",
        "BB.BBB",
        ".B.B.B",
        ".B.BBB",
        "BB....",
        "...BBB",
        "..BBBB",
    ]
    c.bitmap(8, 13, shio_kanji, {"B": P["blue"][1]})
    # Bottom cobalt wave/band at y=22..23
    c.hline(7, 14, 22, P["blue"][3])
    c.hline(7, 14, 23, P["blue"][2])
    # Tiny rust fleck at top screw
    c.set(10, 8, P["rooftile"][2])
    c.set(15, 24, P["rooftile"][2])

    # --- Sign 2 (Right): Iconic Crimson 'たばこ' (Tobacco) Enamel Sign (x=18..41, y=9..22) ---
    c.hline(19, 42, 23, P["wood"][0])
    c.vline(42, 10, 23, P["wood"][0])
    c.outline_box(18, 9, 41, 22, P["red"][0], P["red"][2])
    # Glossy bevel frame (soft vermilion/white sheen)
    c.hline(19, 40, 10, P["red"][4])
    c.vline(19, 10, 21, P["red"][3])
    c.hline(19, 40, 21, P["red"][1])
    c.set(19, 10, P["white"][5])
    c.set(20, 10, P["pink"][4])
    # Mounting rivet dots left & right
    c.set(19, 15, P["steel"][2])
    c.set(40, 15, P["steel"][2])

    # Super-crisp, iconic white pixel hiragana 'た ば こ' (x=20..39, y=13..18)
    # 'た' (x=20..24), 'ば' (x=27..33 with distinct dakuten), 'こ' (x=35..39)
    tabako_rows = [
        ".W.....W..W.DW.......",
        "WWWW...W.WWWW..WWWW..",
        ".W.....W..W.......W..",
        ".W..WW.W..W..........",
        "W......W.WW....W.....",
        "W..WWW.W..WWW...WWWW.",
    ]
    # 1px dark crimson drop shadow under white letters for authentic glossy enamel depth
    c.bitmap(21, 14, tabako_rows, {"W": P["red"][0], "D": P["red"][0]})
    c.bitmap(20, 13, tabako_rows, {"W": P["white"][6], "D": P["white"][5]})

    # Slight weathered rust corner on bottom-left of tobacco sign
    c.set(18, 22, P["rooftile"][2])
    c.set(19, 22, P["orange"][2])

    draw_weed_tuft(c, 5, 29, 0)
    draw_weed_tuft(c, 40, 29, 1)
    return c


# ==============================================================================
# 4. jp-j02-board-chonaikai (3x2 = 48x32 px, Form-Class B)
# Japanese neighborhood association (chonaikai) cedar bulletin board under a
# petite tiled eave pinned with community flyers and local map.
# ==============================================================================
def build_board_chonaikai() -> Canvas:
    c = Canvas(48, 32)
    # Freestanding two-post grounded shadow
    c.rect(6, 29, 12, 31, P["asphalt"][0])
    c.rect(38, 29, 44, 31, P["asphalt"][0])
    c.rect(10, 30, 42, 31, P["asphalt"][1])

    # Petite 3/4 Kawara tiled eave roof (x=2..45, y=1..7: 6px 3/4 roof + front tile lip)
    # Ridge cap beam (y=1..2)
    c.hline(4, 43, 1, P["kawara"][1])
    c.hline(3, 44, 2, P["kawara"][5])
    for rx in range(5, 43, 3):
        c.set(rx, 2, P["kawara"][6])
    # Sloped 3/4 kawara tile courses (y=3..6)
    for x in range(2, 46):
        flute = (x - 2) % 3
        if x in (2, 45):
            c.vline(x, 3, 6, P["kawara"][0])
        elif flute == 0:
            c.vline(x, 3, 5, P["kawara"][4])
            c.set(x, 3, P["kawara"][5])
            c.set(x, 6, P["kawara"][6])  # scalloped eave nose tile highlight
        elif flute == 1:
            c.vline(x, 3, 5, P["kawara"][3])
            c.set(x, 6, P["kawara"][4])
        else:
            c.vline(x, 3, 5, P["kawara"][1])
            c.set(x, 6, P["kawara"][2])

    # Cedar legs extending down (x=6..9 and x=38..41, y=24..30)
    for lx in (6, 38):
        c.rect(lx, 24, lx + 3, 29, P["cedar"][2])
        c.vline(lx, 24, 29, P["wood"][0])
        c.vline(lx + 1, 25, 28, P["cedar"][4])
        c.vline(lx + 3, 24, 29, P["wood"][1])
        # Concrete post footing block
        c.rect(lx - 1, 28, lx + 4, 30, P["concrete"][3])
        c.hline(lx - 1, lx + 4, 28, P["concrete"][4])
        c.hline(lx - 1, lx + 4, 30, P["concrete"][1])

    # Cedar bulletin cabinet body (x=4..43, y=7..24)
    c.outline_box(4, 7, 43, 24, P["wood"][0], P["cedar"][3])
    # Eave cast shadow across top of cedar frame (y=7..8)
    c.hline(5, 42, 7, P["wood"][1])
    c.hline(5, 42, 8, P["cedar"][2])
    # Bottom sill ledge of cabinet with 1px bright top bevel
    c.hline(4, 43, 23, P["cedar"][5])
    c.hline(4, 43, 24, P["wood"][1])

    # White '町内会' wooden nameplate centered on top frame bar (x=17..30, y=8..10)
    c.outline_box(17, 8, 30, 10, P["wood"][1], P["cream"][6])
    for tx in (19, 20, 22, 23, 25, 26, 28):
        c.set(tx, 9, P["kuro"][1])

    # Inner green-baize / cork notice board recess (x=6..41, y=11..22)
    c.outline_box(6, 10, 41, 22, P["wood"][1], P["midori"][2])
    c.hline(7, 40, 11, P["midori"][1])  # inner frame recess shadow

    # Left section (x=8..21, y=12..21): Local Neighborhood Hazard/Town Map!
    c.rect(8, 12, 21, 21, P["cream"][6])
    c.hline(8, 21, 12, P["blue"][3])  # map title bar
    # Tiny roads grid on map
    c.hline(9, 20, 16, P["concrete"][4])
    c.vline(14, 13, 20, P["concrete"][4])
    # Blue river curving across map
    for rx, ry in ((9, 19), (10, 19), (11, 18), (12, 18), (13, 17), (14, 17), (15, 16), (16, 15), (17, 14)):
        c.set(rx, ry, P["blue"][4])
    # Green park block + red "You Are Here / Shelter" pins
    c.rect(16, 18, 19, 20, P["lawn"][4])
    c.set(11, 14, P["red"][3])
    c.set(18, 15, P["red"][3])
    # Corner red pushpins
    c.set(8, 12, P["red"][4])
    c.set(21, 12, P["red"][4])

    # Center cedar sliding-glass muntin divider (x=23)
    c.vline(23, 11, 21, P["cedar"][3])
    c.vline(24, 11, 21, P["wood"][1])

    # Right section (x=25..40, y=12..21): 3 Colorful Community Flyers!
    # Flyer A: White circular notice with blue header (x=26..32, y=12..17)
    c.rect(26, 12, 32, 17, P["white"][6])
    c.hline(26, 32, 12, P["blue"][3])
    c.set(29, 12, P["red"][3])  # pin
    for fy in (14, 16):
        c.hline(27, 31, fy, P["coolwhite"][2])
    # Flyer B: Yellow festival / garbage calendar (x=34..39, y=12..16)
    c.rect(34, 12, 39, 16, P["yellow"][4])
    c.hline(34, 39, 12, P["orange"][3])
    c.set(36, 12, P["blue"][3])  # pin
    c.hline(35, 38, 14, P["wood"][2])
    c.hline(35, 38, 15, P["red"][3])
    # Flyer C: Pink community health / event sheet (x=27..38, y=18..21)
    c.rect(27, 18, 38, 21, P["pink"][5])
    c.set(32, 18, P["red"][3])
    c.hline(28, 36, 19, P["pink"][2])
    c.hline(28, 34, 20, P["coolwhite"][2])

    # Subtle diagonal glass door reflection glint (x=36..39)
    c.set(37, 19, P["white"][6])
    c.set(38, 18, P["white"][6])
    c.set(39, 17, P["coolwhite"][5])

    draw_weed_tuft(c, 5, 29, 0)
    draw_weed_tuft(c, 43, 29, 1)
    return c


# ==============================================================================
# 5. jp-j02-board-election (4x2 = 64x32 px, Form-Class B)
# Unmistakable Japanese wooden roadside election-poster display board gridded
# with numbered boxes and colorful smiling candidate posters!
# ==============================================================================
def build_board_election() -> Canvas:
    c = Canvas(64, 32)
    # Rear diagonal/vertical brace stakes (3/4 depth offset: higher & darker behind front legs!)
    for bx in (11, 32, 53):
        c.rect(bx, 23, bx + 2, 28, P["wood"][1])
        c.vline(bx, 23, 28, P["wood"][0])
    # Grounded drop shadows
    c.rect(6, 29, 59, 30, P["asphalt"][0])
    c.rect(8, 30, 58, 31, P["asphalt"][1])

    # Front wooden support legs (x=7..9, x=29..31, x=51..53, y=24..30)
    for lx in (7, 29, 51):
        c.rect(lx, 24, lx + 2, 29, P["cedar"][3])
        c.vline(lx, 24, 29, P["wood"][1])
        c.vline(lx + 1, 24, 29, P["cedar"][5])
        c.vline(lx + 2, 24, 29, P["wood"][2])

    # Slim 3/4 wooden top rail cap appropriate for Form-Class B flat signboard (y=2..4: 3px top + bevel)
    c.hline(3, 60, 2, P["wood"][1])
    c.hline(4, 59, 3, P["cedar"][4])
    c.hline(3, 60, 4, P["cedar"][6])  # crisp front edge highlight

    # Main white plywood election board (x=3..60, y=5..24)
    c.outline_box(3, 5, 60, 24, P["kuro"][2], P["white"][6])
    c.hline(4, 59, 5, P["coolwhite"][2])  # 1px shadow below top wooden rail

    # Right-hand vertical official title strip ('選挙掲示板', x=54..59, y=6..23)
    c.vline(54, 6, 23, P["kuro"][2])
    c.rect(55, 6, 59, 23, P["coolwhite"][5])
    c.rect(55, 6, 59, 9, P["navy"][2])
    c.set(57, 7, P["white"][6])
    c.set(57, 8, P["yellow"][4])
    # Vertical dark kanji strokes on title strip
    for ty in (11, 12, 14, 15, 17, 18, 20, 21, 22):
        c.set(57, ty, P["navy"][1])
        if ty % 2 == 1:
            c.set(56, ty, P["navy"][2])
            c.set(58, ty, P["navy"][2])

    # 5 columns x 2 rows gridded boxes across x=4..53 (each column 10px wide, row 9px tall)
    # Columns start at x = 4, 14, 24, 34, 44 (inner width 9px: x+1..x+9)
    # Row 0: y = 6..14 (inner y = 6..13, 8px tall); grid divider at y = 14
    # Row 1: y = 15..23 (inner y = 15..22, 8px tall)
    c.hline(4, 53, 14, P["kuro"][3])
    for col_i in range(1, 5):
        gx = 4 + col_i * 10
        c.vline(gx, 6, 23, P["kuro"][3])

    def draw_candidate_poster(
        px0: int,
        py0: int,
        bg: tuple[int, int, int, int],
        accent: tuple[int, int, int, int],
        suit: tuple[int, int, int, int],
        text_col: tuple[int, int, int, int],
        face_left: bool = True,
    ) -> None:
        # Fill 9x8 poster cell (px0..px0+8, py0..py0+7)
        c.rect(px0, py0, px0 + 8, py0 + 7, bg)
        # Top or side vibrant campaign ribbon
        c.hline(px0, px0 + 8, py0, accent)
        fx = px0 + 1 if face_left else px0 + 4
        tx = px0 + 5 if face_left else px0 + 1
        # Smiling candidate bust (4x6): dark hair, warm face, suit + white campaign sash!
        c.hline(fx + 1, fx + 2, py0 + 1, P["kuro"][1])  # hair top
        c.set(fx, py0 + 2, P["kuro"][1])
        c.set(fx + 3, py0 + 2, P["kuro"][1])
        c.rect(fx + 1, py0 + 2, fx + 2, py0 + 4, P["kinari"][4])  # smiling face
        c.set(fx + 1, py0 + 3, P["kinari"][5])  # bright cheek/smile highlight
        c.set(fx + 2, py0 + 4, P["pink"][3])    # warm smile
        # Suit shoulders + diagonal white election sash
        c.rect(fx, py0 + 5, fx + 3, py0 + 7, suit)
        c.set(fx + 1, py0 + 5, P["white"][6])
        c.set(fx + 2, py0 + 6, P["white"][6])
        c.set(fx + 2, py0 + 7, P["red"][3])
        # Bold vertical campaign name slogan strokes
        for sy in (py0 + 2, py0 + 3, py0 + 5, py0 + 6):
            c.set(tx, sy, text_col)
            c.set(tx + 1, sy, text_col)
        c.set(tx + 2, py0 + 2, accent)
        c.set(tx + 2, py0 + 6, accent)

    def draw_empty_slot(px0: int, py0: int, slot_num: int) -> None:
        c.rect(px0, py0, px0 + 8, py0 + 7, P["white"][6])
        c.hline(px0, px0 + 8, py0, P["coolwhite"][4])
        # Printed faint grid number in center of empty slot
        c.set(px0 + 4, py0 + 3, P["coolwhite"][2])
        c.set(px0 + 4, py0 + 4, P["coolwhite"][1])
        if slot_num >= 10:
            c.set(px0 + 3, py0 + 3, P["coolwhite"][2])
            c.set(px0 + 3, py0 + 4, P["coolwhite"][2])

    # Populate 10 numbered grid slots (7 colorful candidate posters + 3 authentic empty numbered slots!)
    # Row 0 (slots 1..5):
    draw_candidate_poster(5, 6, P["red"][3], P["yellow"][4], P["navy"][1], P["white"][6], True)
    draw_candidate_poster(15, 6, P["blue"][3], P["white"][6], P["kuro"][2], P["yellow"][5], False)
    draw_candidate_poster(25, 6, P["yellow"][4], P["red"][3], P["navy"][2], P["red"][1], True)
    draw_candidate_poster(35, 6, P["green"][3], P["white"][6], P["navy"][1], P["white"][6], True)
    draw_empty_slot(45, 6, 5)

    # Row 1 (slots 6..10):
    draw_candidate_poster(5, 15, P["orange"][3], P["white"][6], P["navy"][1], P["white"][6], False)
    draw_candidate_poster(15, 15, P["white"][6], P["red"][3], P["blue"][2], P["navy"][1], True)
    draw_empty_slot(25, 15, 8)
    draw_candidate_poster(35, 15, P["pink"][3], P["yellow"][5], P["kuro"][1], P["white"][6], True)
    draw_empty_slot(45, 15, 10)

    # Bottom wooden trim ledge
    c.hline(3, 60, 24, P["wood"][2])

    draw_weed_tuft(c, 6, 29, 0)
    draw_weed_tuft(c, 28, 29, 1)
    draw_weed_tuft(c, 55, 29, 2)
    return c


# ==============================================================================
# 6. jp-j02-board-peeling (3x2 = 48x32 px, Form-Class B)
# Eerie weathered rural notice board with yellowed curling torn flyers, faded
# red warning notice, and moss growing along its tilted roof.
# ==============================================================================
def build_board_peeling() -> Canvas:
    c = Canvas(48, 32)
    # Grounded shadows under rotting posts
    c.rect(6, 29, 13, 31, P["asphalt"][0])
    c.rect(36, 29, 44, 31, P["asphalt"][0])
    c.rect(11, 30, 41, 31, P["asphalt"][1])

    # Tilted weathered 3/4 plank-and-rusted-tin roof (drops +1px from left to right: y=1..6 -> y=2..7)
    for x in range(2, 46):
        tilt = 0 if x < 20 else (1 if x < 35 else 2)
        ry0 = 1 + (0 if x < 26 else 1)
        ry1 = 5 + (0 if x < 18 else (1 if x < 34 else 2))
        c.set(x, ry0, P["darkwood"][0])
        for ry in range(ry0 + 1, ry1):
            plank = (x // 4 + ry) % 3
            col = P["darkwood"][3] if plank == 0 else (P["wood"][2] if plank == 1 else P["rooftile"][2])
            c.set(x, ry, col)
        # Jagged weathered front drip edge
        c.set(x, ry1, P["cedar"][2] if x % 5 != 0 else P["darkwood"][1])
        # Deep eave shadow below tilted roof
        c.set(x, ry1 + 1, P["darkwood"][0])

    # Thick clumps of green moss & creeping lichen along tilted roof ridge & right eave!
    moss_blobs = [
        (5, 2, 6, 2), (14, 1, 7, 3), (25, 2, 8, 3), (35, 3, 8, 4),
    ]
    for mx, my, mw, mh in moss_blobs:
        for dy in range(mh):
            for dx in range(mw):
                if (dx + dy) % 4 != 3:
                    tone = P["moss"][4] if dy == 0 else (P["moss"][3] if (dx + dy) % 2 == 0 else P["foliage"][2])
                    c.set(mx + dx, my + dy, tone)

    # Weathered mossy legs (x=7..10, x=37..40, y=24..30)
    for lx in (7, 37):
        c.rect(lx, 24, lx + 3, 29, P["darkwood"][2])
        c.vline(lx, 24, 29, P["darkwood"][0])
        c.vline(lx + 1, 24, 28, P["wood"][2])
        # Creeping moss up the damp post bases
        c.rect(lx, 27, lx + 2, 29, P["moss"][2])
        c.set(lx + 1, 26, P["moss"][3])

    # Dark cracked wooden notice board cabinet (x=5..42, y=7..24)
    c.vline(5, 7, 24, P["darkwood"][0])
    c.vline(42, 8, 24, P["darkwood"][0])
    c.hline(5, 42, 24, P["darkwood"][0])
    c.hline(6, 41, 23, P["wood"][2])
    # Interior rotted dark-plank backing (x=6..41, y=8..22)
    for y in range(8, 23):
        for x in range(6, 42):
            if y == 8 or (x > 26 and y == 9):
                c.set(x, y, P["darkwood"][0])
            elif y in (13, 18):
                c.set(x, y, P["darkwood"][1])  # horizontal plank crack gap
            else:
                c.set(x, y, P["darkwood"][2] if (x + y) % 5 != 0 else P["wood"][1])

    # Damp moss dripping into top-left & bottom-right frame corners
    c.set(6, 9, P["moss"][2])
    c.set(7, 9, P["moss"][3])
    c.set(40, 22, P["moss"][2])
    c.set(41, 21, P["moss"][1])

    # --- Flyer 1 (Left): Yellowed Curling Aged Notice (x=8..17, y=10..20) ---
    c.rect(8, 10, 17, 20, P["cream"][3])
    c.rect(8, 10, 16, 18, P["cream"][4])
    c.hline(9, 15, 11, P["straw"][2])
    for fy in (13, 15, 17):
        c.hline(9, 15, fy, P["stone"][2])
    # Curled bottom-right corner! Dark void behind curl + bright curled underside flap
    c.rect(15, 18, 17, 20, P["darkwood"][0])
    c.set(14, 19, P["cream"][5])
    c.set(15, 18, P["cream"][6])
    c.set(13, 20, P["cream"][2])
    # Rusted pin at top
    c.set(12, 10, P["rooftile"][2])

    # --- Flyer 2 (Center): Faded Red Warning Notice with Jagged Tear (x=20..31, y=10..21) ---
    c.rect(20, 10, 31, 21, P["cream"][4])
    # Faded crimson warning border & header
    c.outline_box(20, 10, 31, 20, P["aka"][3], P["cream"][4])
    c.rect(21, 11, 30, 13, P["red"][2])
    c.set(23, 12, P["cream"][5])
    c.set(25, 12, P["cream"][5])
    c.set(28, 12, P["cream"][5])
    # Faded red warning triangle / exclamation & vertical ink lines
    c.set(23, 15, P["red"][2])
    c.hline(22, 24, 16, P["red"][2])
    c.hline(22, 24, 17, P["aka"][4])
    c.vline(27, 15, 18, P["kuro"][3])
    c.vline(29, 15, 17, P["kuro"][3])
    # Jagged diagonal tear removing bottom-left chunk of red notice!
    for tx, ty in ((20, 19), (20, 20), (21, 20), (22, 20), (20, 21), (21, 21), (22, 21), (23, 21), (30, 21), (31, 21)):
        c.set(tx, ty, P["darkwood"][1])
    c.set(24, 20, P["cream"][5])

    # --- Flyer 3 (Right): Tattered Hanging Paper Scrap (x=34..39, y=12..18) ---
    scrap = [
        "..SS..",
        ".SCC..",
        ".CSCS.",
        "..CCS.",
        "..SC..",
        "...S..",
    ]
    c.bitmap(34, 12, scrap, {"S": P["stone"][4], "C": P["cream"][3]})
    c.set(36, 12, P["rooftile"][2])

    # Wild weeds creeping up posts
    draw_weed_tuft(c, 6, 29, 0)
    draw_weed_tuft(c, 11, 29, 1)
    draw_weed_tuft(c, 36, 29, 0)
    draw_weed_tuft(c, 41, 29, 1)
    return c


# ==============================================================================
# 7. jp-j02-wall-block-moss (4x2 = 64x32 px, Form-Class A)
# Quintessential Japanese residential grey concrete block wall (burokku-bei)
# streaked with green moss and tiny wild weeds along bottom curb.
# STRICT Form-Class A: 6px horizontal 3/4 top coping + 1px front lip + eave shadow
# + straight vertical sides + front staggered masonry + grounded drop shadow.
# ==============================================================================
def build_wall_block_moss() -> Canvas:
    c = Canvas(64, 32)
    # Grounded drop shadow (right + bottom)
    c.rect(3, 30, 62, 31, P["asphalt"][0])
    c.vline(61, 4, 30, P["asphalt"][0])
    c.vline(62, 5, 30, P["asphalt"][1])

    # STRICT Form-Class A 3/4 Top Coping Slab (y=2..7: 5px flat top + 1px front bevel at y=7)
    c.hline(2, 60, 2, P["concrete"][1])
    c.rect(3, 3, 59, 6, P["concrete"][4])
    c.hline(3, 59, 3, P["concrete"][5])
    # Coping block mortar joints on 3/4 top plane
    for jx in (14, 26, 38, 50):
        c.vline(jx, 3, 6, P["concrete"][2])
        c.vline(jx + 1, 3, 6, P["concrete"][5])
    # Front bevel edge of 3/4 coping (y=7) + under-coping lip shadow (y=8)
    c.hline(2, 60, 7, P["concrete"][6])
    for jx in (14, 26, 38, 50):
        c.set(jx, 7, P["concrete"][3])
    c.hline(3, 59, 8, P["concrete"][1])

    # Straight vertical left/right wall outlines (x=2, x=60)
    c.vline(2, 2, 29, P["concrete"][0])
    c.vline(60, 2, 29, P["concrete"][0])

    # Front concrete block masonry courses (y=9..26, 3 courses of 6px height in running bond!)
    course_bounds = [(9, 14, 0), (15, 20, 6), (21, 26, 0)]
    for cy0, cy1, offset in course_bounds:
        # Fill block face
        for y in range(cy0, cy1):
            for x in range(3, 60):
                # Subtle mottled concrete grain
                tone = P["concrete"][3] if (x * 3 + y * 5) % 7 != 0 else P["pavement"][3]
                if y == cy0:
                    tone = P["concrete"][4]
                c.set(x, y, tone)
        # Horizontal mortar joint at cy1
        c.hline(3, 59, cy1, P["concrete"][1])
        # Vertical mortar joints every 12px
        for jx in range(3 + (offset if offset else 12), 59, 12):
            c.vline(jx, cy0, cy1, P["concrete"][1])
            if jx + 1 < 60:
                c.vline(jx + 1, cy0, cy1 - 1, P["concrete"][4])

    # Iconic Japanese 'sukashi-burokku' (perforated diamond/slotted breeze blocks!) in top course
    # Blocks at x=16..25 and x=40..49 (y=10..13)
    for bx in (17, 41):
        # Recessed dark diamond/slot aperture with 1px inner 3/4 bottom concrete sill!
        c.rect(bx + 1, 10, bx + 6, 12, P["asphalt"][0])
        c.hline(bx + 2, bx + 5, 13, P["concrete"][5])  # inner 3/4 sill thickness catching light!
        c.set(bx, 11, P["asphalt"][1])
        c.set(bx + 7, 11, P["asphalt"][1])
        # Center concrete diamond strut inside breeze block
        c.vline(bx + 3, 10, 12, P["concrete"][2])
        c.vline(bx + 4, 10, 12, P["concrete"][3])

    # Bottom concrete road curb (y=27..29)
    c.hline(3, 59, 27, P["concrete"][4])
    c.hline(3, 59, 28, P["concrete"][2])
    c.hline(2, 60, 29, P["concrete"][0])

    # Damp green moss patches on 3/4 top coping & vertical rainwater moss streaks down joints!
    top_moss = [(6, 4, 5), (25, 3, 4), (49, 4, 6)]
    for mx, my, mw in top_moss:
        c.hline(mx, mx + mw - 1, my, P["moss"][3])
        c.hline(mx + 1, mx + mw - 2, my + 1, P["moss"][2])
        c.set(mx + 1, 7, P["moss"][4])

    # Vertical moss & damp streaks down block face
    streaks = [
        (8, 8, 17), (14, 8, 24), (26, 7, 20), (35, 15, 27), (50, 8, 26), (55, 19, 28),
    ]
    for sx, sy0, sy1 in streaks:
        for y in range(sy0, sy1 + 1):
            if (y + sx) % 3 == 0:
                c.set(sx, y, P["moss"][1])
            else:
                c.set(sx, y, P["moss"][2] if y < 22 else P["moss"][3])
            if y > 22 and sx + 1 < 59:
                c.set(sx + 1, y, P["moss"][2])

    # Mossy dampness & wild weeds along bottom curb (y=26..29)
    for x in range(4, 59):
        if (x * 5) % 4 == 0:
            c.set(x, 27, P["moss"][2])
            c.set(x, 28, P["moss"][1])
    for wx, wv in ((7, 0), (19, 2), (31, 1), (44, 0), (54, 2)):
        draw_weed_tuft(c, wx, 29, wv)

    return c


# ==============================================================================
# 8. jp-j02-wall-bamboo-fence (4x2 = 64x32 px, Form-Class A)
# Authentic Japanese split-bamboo garden privacy fence (kenninji-gaki) bound
# with dark hemp-rope knots and weathered cedar top rail.
# STRICT Form-Class A: 6px 3/4 weathered cedar/bamboo top rail + front rim +
# eave shadow + straight vertical cedar end posts + bamboo slats + stone curb.
# ==============================================================================
def build_wall_bamboo_fence() -> Canvas:
    c = Canvas(64, 32)
    # Grounded drop shadow
    c.rect(3, 30, 62, 31, P["asphalt"][0])
    c.vline(61, 4, 30, P["asphalt"][0])
    c.vline(62, 5, 30, P["asphalt"][1])

    # STRICT Form-Class A 3/4 Weathered Cedar Top Rail (kasagi, y=2..7: 5px top + 1px front lip)
    c.hline(2, 60, 2, P["darkwood"][0])
    c.rect(3, 3, 59, 6, P["cedar"][3])
    c.hline(3, 59, 3, P["cedar"][4])
    c.hline(3, 59, 5, P["cedar"][4])
    # Woodgrain lines along 3/4 cedar top surface
    for gx in range(6, 56, 7):
        c.hline(gx, gx + 3, 4, P["cedar"][5])
        c.hline(gx + 2, gx + 4, 6, P["cedar"][2])
    # Front highlight bevel of cedar top rail at y=7
    c.hline(2, 60, 7, P["cedar"][6])

    # Left & right vertical dark-cedar structural end posts (x=2..5 and x=57..60, y=2..29)
    for px0 in (2, 57):
        # 3/4 post cap on y=2..7 slightly darker rich timber contrast
        c.rect(px0, 2, px0 + 3, 6, P["wood"][3])
        c.hline(px0, px0 + 3, 2, P["darkwood"][0])
        c.hline(px0 + 1, px0 + 2, 3, P["wood"][5])
        c.hline(px0, px0 + 3, 7, P["cedar"][5])
        # Vertical post shaft (y=8..28)
        c.rect(px0, 8, px0 + 3, 28, P["darkwood"][3])
        c.vline(px0, 2, 29, P["darkwood"][0])
        c.vline(px0 + 1, 9, 27, P["wood"][3])
        c.vline(px0 + 3, 2, 29, P["darkwood"][1])
    c.vline(60, 2, 29, P["darkwood"][0])

    # Split-bamboo vertical slats (kenninji-gaki, x=6..56, y=8..26)
    for x in range(6, 57):
        slat_idx = (x - 6) // 2
        is_right_half = (x - 6) % 2 == 1
        # Natural aged golden-straw + occasional fresh olive-green bamboo culm!
        is_greenish = slat_idx % 5 == 2
        if is_greenish:
            hi = P["moss"][5]
            mid = P["moss"][4]
            lo = P["moss"][2]
        else:
            hi = P["straw"][5]
            mid = P["straw"][3]
            lo = P["straw"][2]
        col = lo if is_right_half else hi
        for y in range(8, 27):
            if y == 8:
                c.set(x, y, P["straw"][0])  # under-rail overhang shadow
            elif y == 9:
                c.set(x, y, P["straw"][1] if is_right_half else mid)
            else:
                # Subtle horizontal bamboo culm node rings staggered per slat
                node_y = 11 + (slat_idx * 5) % 14
                if y == node_y and y not in (12, 13, 14, 15, 20, 21, 22, 23):
                    c.set(x, y, mid if not is_right_half else lo)
                else:
                    c.set(x, y, col)

    # Two horizontal half-round bamboo cross-rails (oshibuchi) at y=13..14 and y=21..22
    for ry in (13, 21):
        c.hline(6, 56, ry, P["straw"][5])       # upper rounded bamboo highlight
        c.hline(6, 56, ry + 1, P["straw"][3])   # lower rounded belly
        c.hline(6, 56, ry + 2, P["straw"][1])   # 1px cast shadow onto vertical slats
        # Bamboo node segments along horizontal rail
        for nx in (16, 31, 46):
            c.vline(nx, ry, ry + 1, P["straw"][2])

    # Iconic dark hemp/palm-rope cross-knots (shuro-nawa, 棕櫚縄) at 5 intervals!
    for kx in (11, 21, 31, 41, 51):
        for ry in (13, 21):
            # Crisp dark X / double-tie knot with vertical tail
            c.set(kx - 1, ry, P["kuro"][0])
            c.set(kx + 1, ry, P["kuro"][0])
            c.set(kx, ry, P["kuro"][1])
            c.set(kx, ry + 1, P["kuro"][0])
            c.set(kx - 1, ry + 1, P["kuro"][1])
            c.set(kx + 1, ry + 1, P["kuro"][1])
            c.set(kx, ry + 2, P["kuro"][0])  # hanging knot cord tip

    # Natural cut-stone garden curb base (y=27..29)
    c.hline(5, 57, 27, P["flagstone"][4])
    c.hline(5, 57, 28, P["flagstone"][2])
    c.hline(2, 60, 29, P["flagstone"][0])
    for sx in (13, 23, 34, 45):
        c.vline(sx, 27, 29, P["flagstone"][1])
        c.set(sx + 1, 27, P["flagstone"][5])
    # Moss nestled in stone curb crevices
    for mx in (9, 24, 38, 52):
        c.set(mx, 28, P["moss"][2])
        c.set(mx + 1, 28, P["moss"][3])
    draw_weed_tuft(c, 8, 29, 0)
    draw_weed_tuft(c, 49, 29, 1)
    return c


# ==============================================================================
# 9. jp-j02-wall-brick-old (4x2 = 64x32 px, Form-Class A)
# Warm weathered Showa red-brick low countryside wall draped with trailing
# dark-green ivy and grey concrete cap stones.
# STRICT Form-Class A: 6px 3/4 grey concrete cap stones + front lip + overhang
# shadow + straight vertical piers + running-bond Showa brick + trailing ivy.
# ==============================================================================
def build_wall_brick_old() -> Canvas:
    c = Canvas(64, 32)
    # Grounded drop shadow
    c.rect(3, 30, 62, 31, P["asphalt"][0])
    c.vline(61, 4, 30, P["asphalt"][0])
    c.vline(62, 5, 30, P["asphalt"][1])

    # STRICT Form-Class A 3/4 Grey Concrete Cap Stones (y=2..7: 5px top + 1px front bevel)
    c.hline(2, 60, 2, P["stone"][1])
    c.rect(3, 3, 59, 6, P["stone"][5])
    c.hline(3, 59, 3, P["stone"][6])
    # Weathering speckles & cap-stone mortar seams on 3/4 top face
    for jx in (10, 23, 39, 52):
        c.vline(jx, 3, 6, P["stone"][2])
        c.vline(jx + 1, 3, 6, P["stone"][6])
    for wx, wy in ((6, 5), (14, 4), (33, 5), (46, 4), (56, 5)):
        c.set(wx, wy, P["stone"][4])
    # Front bevel lip of concrete cap (y=7)
    c.hline(2, 60, 7, P["concrete"][6])
    for jx in (10, 23, 39, 52):
        c.set(jx, 7, P["stone"][3])

    # Straight vertical outer wall lines (x=2, x=60)
    c.vline(2, 2, 29, P["brick"][0])
    c.vline(60, 2, 29, P["brick"][0])

    # Warm weathered Showa red-brick masonry (y=8..26: 4px brick courses + 1px buff mortar!)
    # Courses at y=8..10 (under cap shadow), 12..14, 16..18, 20..22, 24..26; mortar at 11, 15, 19, 23
    mortar_ys = {11, 15, 19, 23}
    for y in range(8, 27):
        if y == 8:
            c.hline(3, 59, y, P["brick"][0])  # crisp overhang shadow under concrete cap
            continue
        if y in mortar_ys:
            for x in range(3, 60):
                c.set(x, y, P["stone"][4] if (x + y) % 4 != 0 else P["stone"][3])
            continue
        course_idx = (y - 8) // 4
        stagger = 3 if course_idx % 2 == 1 else 0
        for x in range(3, 60):
            # End piers (x=3..9 and x=53..59) have slightly brighter proud brick edge
            if x in (10, 52):
                c.set(x, y, P["brick"][1])
                continue
            if (x - 3 + stagger) % 6 == 5:
                c.set(x, y, P["stone"][3])  # vertical mortar joint
            else:
                brick_id = ((x - 3 + stagger) // 6) + course_idx * 11
                # Authentic Showa kiln-fired brick variation (terracotta, deep clinker, warm red)
                if brick_id % 7 == 0:
                    col = P["brick"][2]  # dark clinker brick
                elif brick_id % 5 == 0:
                    col = P["rooftile"][3]  # warm burnt sienna brick
                elif brick_id % 3 == 0:
                    col = P["aka"][4]  # sun-faded rose brick
                else:
                    col = P["brick"][4]  # classic Showa red brick
                if (y - 8) % 4 == 1 and col == P["brick"][4]:
                    col = P["brick"][5]  # subtle top brick-edge highlight
                c.set(x, y, col)

    # Stone/concrete base plinth (y=27..29)
    c.hline(3, 59, 27, P["stone"][4])
    c.hline(3, 59, 28, P["stone"][2])
    c.hline(2, 60, 29, P["stone"][0])

    # Trailing dark-green ivy draping over the 3/4 concrete cap stone & cascading down bricks!
    # Main lush ivy cascade (x=17..31, y=3..22) + secondary cascade (x=42..50, y=4..18)
    ivy_main = [
        "....llGGll.....",  # y=3 (on 3/4 top cap!)
        "..llGGGGGGll...",  # y=4
        ".lGGhhGGGGhGl..",  # y=5
        ".GGhGGGGGGGGG..",  # y=6
        "dGGGGGGGGGGGGd.",  # y=7 (spilling over front concrete bevel!)
        "dGhGGGGdGGGGGd.",  # y=8
        ".GGGGdd.dGGhGd.",  # y=9
        ".dGGGd...GGGGd.",  # y=10
        "..GGd....dGGd..",  # y=11
        "..hGd....dGhGd.",  # y=12
        ".dGGd.....GGGd.",  # y=13
        "..GGd.....dGGd.",  # y=14
        "..dGd......GGd.",  # y=15
        "...Gd.....dGd..",  # y=16
        "...dd......Gd..",  # y=17
        "...........dd..",  # y=18
    ]
    ivy_cmap = {
        "h": P["foliage"][5],
        "l": P["foliage"][4],
        "G": P["foliage"][3],
        "d": P["foliage"][1],
    }
    # Cast 1px brick shadow under trailing ivy tendrils first
    for dy, row in enumerate(ivy_main):
        for dx, ch in enumerate(row):
            if ch != "." and 3 + dy >= 8:
                c.set(17 + dx + 1, 3 + dy + 1, P["brick"][0])
    c.bitmap(17, 3, ivy_main, ivy_cmap)
    # Add rich dark-green leaf cluster centers so ivy isn't flat
    for ix, iy in ((20, 6), (24, 7), (27, 9), (19, 10), (28, 13), (22, 5)):
        c.set(ix, iy, P["foliage"][2])
    for ix, iy in ((19, 5), (25, 6), (27, 8), (20, 12)):
        c.set(ix, iy, P["foliage"][5])

    ivy_right = [
        "..lGGl...",  # y=4 (on 3/4 top cap)
        ".lGhGGl..",  # y=5
        ".GGGGGGd.",  # y=6
        "dGGhGGGGd",  # y=7 (over front bevel)
        "dGGGGdGGd",  # y=8
        ".dGGd.GGd",  # y=9
        "..GGd.dGd",  # y=10
        "..dGd..Gd",  # y=11
        "...d...dd",  # y=12
    ]
    for dy, row in enumerate(ivy_right):
        for dx, ch in enumerate(row):
            if ch != "." and 4 + dy >= 8:
                c.set(42 + dx + 1, 4 + dy + 1, P["brick"][0])
    c.bitmap(42, 4, ivy_right, ivy_cmap)

    draw_weed_tuft(c, 12, 29, 0)
    draw_weed_tuft(c, 36, 29, 2)
    draw_weed_tuft(c, 55, 29, 1)
    return c


# ==============================================================================
# 10. jp-j02-sign-no-dumping (2x2 = 32x32 px, Form-Class B)
# Stark white-and-crimson Japanese rural roadside warning board with staring
# eyes graphic (不法投棄禁止) nailed to cedar stakes.
# ==============================================================================
def build_sign_no_dumping() -> Canvas:
    c = Canvas(32, 32)
    # Rear support stake depth shadow + grounded drop shadow
    c.rect(5, 29, 28, 30, P["asphalt"][0])
    c.rect(7, 30, 27, 31, P["asphalt"][1])

    # Two weathered cedar stakes protruding at top (y=2..3) and driven into earth at bottom (y=23..29)
    for sx in (7, 22):
        # 3/4 stake top cut surface (y=2..3)
        c.hline(sx, sx + 2, 2, P["wood"][1])
        c.hline(sx, sx + 2, 3, P["cedar"][5])
        # Lower stake legs (y=23..29) + darker rear support offset
        c.vline(sx + 3, 23, 28, P["darkwood"][1])
        c.rect(sx, 23, sx + 2, 29, P["cedar"][3])
        c.vline(sx, 23, 29, P["wood"][0])
        c.vline(sx + 1, 24, 28, P["cedar"][4])
        c.vline(sx + 2, 23, 29, P["wood"][2])

    # Form-Class B flat roadside signboard: 2px 3/4 top rim thickness (y=4..5) + front face (y=6..22)
    c.hline(3, 28, 4, P["wood"][1])
    c.hline(4, 27, 5, P["coolwhite"][5])  # top bevel edge of painted wooden/metal board
    # Board right-side 1px thickness shadow
    c.vline(29, 6, 23, P["asphalt"][0])

    # Outer crimson warning frame (x=3..28, y=5..22)
    c.outline_box(3, 5, 28, 22, P["red"][1], P["white"][6])
    c.outline_box(4, 6, 27, 21, P["red"][3], P["white"][6])

    # Upper Staring Eyes Graphic Band (x=5..26, y=7..13) — iconic Japanese anti-dumping glared eyes!
    c.rect(5, 7, 26, 13, P["kuro"][0])
    # Fierce angled brows (\ /) over wide almond white sclera & solid dark staring irises!
    eyes_rows = [
        "YY.RRR..........RRR.YY",  # y=7: outer brow & yellow alert corners
        "..WWWWWRR....RRWWWWW..",  # y=8: inner downward angry brow cut
        ".WWWNKKKWW..WWKKKNWWW.",  # y=9: upper iris under brow
        ".WWWNKKKWW..WWKKKNWWW.",  # y=10: solid round staring pupil
        "..WWWKKWWW..WWWKKWWW..",  # y=11: lower iris curve
        "...WWWWWW....WWWWWW...",  # y=12: lower almond eyelid
    ]
    c.bitmap(5, 7, eyes_rows, {
        "Y": P["yellow"][4],
        "R": P["red"][3],
        "W": P["white"][6],
        "S": P["coolwhite"][4],
        "N": P["navy"][1],
        "K": P["kuro"][0],
    })
    # Subtle off-center eye catchlight at top-left edge of each pupil
    c.set(9, 9, P["coolwhite"][5])
    c.set(19, 9, P["coolwhite"][5])

    # Middle Crimson Banner ('不法投棄禁止', x=5..26, y=14..17)
    c.rect(5, 14, 26, 17, P["red"][2])
    # Bold high-contrast white pixel kanji blocks across crimson strip
    kanji_strip = [
        "WWW.WW.WW.WWW.WW.WWW",
        ".W..WW.WW..W..WW..W.",
    ]
    c.bitmap(6, 15, kanji_strip, {"W": P["white"][6]})

    # Lower Stark White Sub-Warning Strip (x=5..26, y=18..20)
    c.rect(5, 18, 26, 20, P["white"][6])
    for tx in (7, 8, 10, 11, 13, 15, 16, 18, 20, 21, 23, 24):
        c.set(tx, 19, P["kuro"][1] if tx < 17 else P["red"][2])

    # Visible nail heads over stakes + slight roadside weathering rust dot
    c.set(8, 6, P["steel"][2])
    c.set(23, 6, P["steel"][2])
    c.set(8, 21, P["steel"][2])
    c.set(23, 21, P["steel"][2])
    c.set(4, 21, P["rooftile"][3])

    # Roadside grass tufts flanking stakes
    draw_weed_tuft(c, 5, 29, 0)
    draw_weed_tuft(c, 15, 29, 2)
    draw_weed_tuft(c, 26, 29, 1)
    return c


SPRITES = [
    ("jp-j02-enamel-wall-a", "3x2 (48x32) Class B", build_enamel_wall_a),
    ("jp-j02-enamel-wall-b", "3x2 (48x32) Class B", build_enamel_wall_b),
    ("jp-j02-enamel-wall-c", "3x2 (48x32) Class B", build_enamel_wall_c),
    ("jp-j02-board-chonaikai", "3x2 (48x32) Class B", build_board_chonaikai),
    ("jp-j02-board-election", "4x2 (64x32) Class B", build_board_election),
    ("jp-j02-board-peeling", "3x2 (48x32) Class B", build_board_peeling),
    ("jp-j02-wall-block-moss", "4x2 (64x32) Class A", build_wall_block_moss),
    ("jp-j02-wall-bamboo-fence", "4x2 (64x32) Class A", build_wall_bamboo_fence),
    ("jp-j02-wall-brick-old", "4x2 (64x32) Class A", build_wall_brick_old),
    ("jp-j02-sign-no-dumping", "2x2 (32x32) Class B", build_sign_no_dumping),
]


def build_contact_sheet(rendered: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    card_w, card_h = 320, 196
    pad = 16
    header_h = 44
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J02_B05 - Showa Enamel Signs, Walls & Notice Boards (4x Nearest-Neighbor QA) | fable-city.json",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, meta, img) in enumerate(rendered):
        r = idx // cols
        col = idx % cols
        cx = pad + col * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)

        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(44, 47, 60, 255), outline=(88, 94, 114, 255))
        draw.text((cx + 10, cy + 8), f"{idx + 1}. {name}", fill=(252, 250, 244, 255), font=font)
        draw.text((cx + 10, cy + 23), meta, fill=(164, 220, 192, 255), font=font)

        up_w, up_h = img.width * scale, img.height * scale
        ox = cx + (card_w - up_w) // 2
        oy = cy + 46 + (card_h - 54 - up_h) // 2

        # Checkerboard subtle backdrop inside sprite bounding box to verify binary alpha & silhouette
        for by in range(0, up_h, 8):
            for bx in range(0, up_w, 8):
                chk = (58, 62, 78, 255) if ((bx // 8 + by // 8) % 2 == 0) else (50, 54, 68, 255)
                draw.rectangle([ox + bx, oy + by, ox + bx + 7, oy + by + 7], fill=chk)

        up = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (ox, oy))
        draw.rectangle([ox - 1, oy - 1, ox + up_w, oy + up_h], outline=(112, 120, 142, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for name, meta, fn in SPRITES:
        canvas = fn()
        canvas.validate(name)
        out_path = PIECES_DIR / f"{name}.png"
        canvas.img.save(out_path)
        rendered.append((name, meta, canvas.img))
        print(f"OK {name}.png ({canvas.w}x{canvas.h})")

    build_contact_sheet(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
