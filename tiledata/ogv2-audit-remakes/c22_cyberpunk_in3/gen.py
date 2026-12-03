#!/usr/bin/env python3
"""1-pass Carbon Medium generator for c22_cyberpunk_in3 (6 cyberpunk 3/4 props, 32x32)."""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int = 32, h: int = 32) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / name)


def draw_autodoc_sterilizer(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """1. cp-ogv2-in-autodoc-sterilizer.png (32x32)
    Cyberpunk clinic autoclave sterilizer cabinet in 3/4 view — sunlit stainless steel top
    with pressure gauge & steam valve, glass chamber door glowing pale UV-cyan over surgical
    tools, lower supply drawer + shadow.
    """
    c = Canvas(32, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]
    kr = R["kuro"]
    asph = R["asphalt"]
    mp = R["maple"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    gr = R["green"]

    # Ground shadow (bottom-right weighted, rounded)
    c.rect(6, 28, 28, 30, asph[0])
    c.rect(26, 24, 29, 29, asph[1])
    c.rect(26, 26, 28, 29, asph[0])
    c.p(5, 29, asph[1])
    c.p(29, 30, (0, 0, 0, 0))
    c.p(29, 24, (0, 0, 0, 0))

    # Cabinet main silhouette with 3/4 side depth (x=4..26, y=4..28)
    # Top plane (y=4..12 -> 9px of 25px = 36% top plane)
    c.hline(6, 24, 4, st[2])
    c.p(5, 5, st[2])
    c.p(25, 5, st[1])
    for y in range(5, 12):
        for x in range(5, 26):
            # Diagonal brushed stainless sheen (sunlit top-left)
            band = (x + y * 2) % 9
            if band in (0, 1):
                col = cw[4]
            elif band in (2, 3, 4):
                col = st[6]
            elif band in (5, 6):
                col = st[5]
            else:
                col = st[4]
            if x >= 23:
                col = st[4] if band < 4 else st[3]
            c.p(x, y, col)
    # Left & right outlines of top deck
    c.vline(4, 6, 12, st[2])
    c.vline(26, 6, 12, st[0])
    # Sunlit front-top bevel ridge (y=12)
    c.hline(5, 23, 12, cw[5])
    c.hline(24, 25, 12, st[4])

    # Recessed exhaust louver on top-left (x=6..11, y=6..8)
    c.rect(6, 6, 11, 8, st[3])
    c.hline(7, 10, 6, st[1])
    c.hline(7, 10, 8, st[1])
    c.p(6, 9, cw[4])

    # Steam release valve wheel + brass stem (x=13..17, y=2..8) + crisp steam wisp
    c.vline(15, 5, 8, yl[3])
    c.p(16, 7, st[2])
    c.p(14, 8, st[2])
    c.p(15, 9, st[3])
    # Red/crimson valve wheel seen in 3/4
    c.hline(13, 17, 4, mp[3])
    c.hline(14, 16, 3, mp[4])
    c.hline(14, 16, 5, mp[1])
    c.p(14, 3, mp[5])
    c.p(15, 4, st[6])  # center nut
    # Tiny binary-alpha steam wisps rising from safety nozzle
    c.p(12, 3, cw[3])
    c.p(11, 2, cw[5])
    c.p(12, 1, wh[6])
    c.p(10, 1, cw[4])

    # Analog pressure gauge on top-right (x=19..24, y=2..8)
    c.rect(20, 3, 23, 6, wh[6])
    c.hline(20, 23, 2, st[2])
    c.hline(20, 23, 7, st[1])
    c.vline(19, 3, 6, st[2])
    c.vline(24, 3, 6, st[0])
    c.p(20, 3, cw[3])
    c.p(23, 4, gr[3])  # green safe zone
    c.p(21, 5, st[3])
    c.p(22, 4, rd[3])  # red pressure needle
    c.rect(21, 7, 22, 8, yl[2])  # brass fitting

    # Front vertical body (x=4..23) + shaded right return wall (x=24..26), y=13..27
    for y in range(13, 28):
        c.p(4, y, st[1])
        c.p(5, y, st[5] if y < 22 else st[4])
        for x in range(6, 23):
            c.p(x, y, st[4] if (x + y) % 7 != 0 else st[5])
        c.p(23, y, st[3])
        # Shaded 3/4 right side panel
        c.p(24, y, st[2])
        c.p(25, y, st[1] if y > 20 else st[2])
        c.p(26, y, kr[0])
    # Side panel recessed vent slots
    for vy in (16, 18, 20):
        c.p(24, vy, st[1])
        c.p(25, vy, kr[1])

    # Control header strip (y=13)
    c.hline(6, 22, 13, kr[2])
    c.p(7, 13, tl[5])   # UV active LED
    c.p(9, 13, gr[4])   # Cycle OK LED
    c.p(11, 13, og[4])  # Heater LED
    c.hline(17, 21, 13, gl[4])  # micro readout bar

    # UV-Cyan Autoclave Glass Chamber Door (x=6..19, y=15..22)
    c.rect(6, 14, 19, 22, st[2])
    c.hline(6, 19, 14, st[1])
    c.vline(6, 14, 22, st[1])
    c.hline(7, 18, 22, st[5])  # sunlit bottom inner sill
    # Glowing UV-cyan chamber interior (x=7..18, y=15..21)
    for y in range(15, 22):
        for x in range(7, 19):
            if y == 15:
                col = wh[6] if 9 <= x <= 16 else gl[6]  # top UV sterilizer lamp tube
            elif y == 16:
                col = gl[6] if 8 <= x <= 17 else gl[5]
            elif y in (17, 18):
                col = gl[5] if 8 <= x <= 16 else gl[4]
            elif y == 19:
                col = tl[4] if (x % 2 == 0) else gl[4]
            else:
                col = gl[3] if x in (7, 18) else gl[4]
            c.p(x, y, col)

    # Perforated stainless instrument shelf inside chamber (y=19)
    for x in range(8, 18):
        c.p(x, 19, gl[6] if x % 2 == 0 else st[3])

    # Surgical tools silhouettes + UV glints on rack inside chamber
    # Forceps / scissors on left (x=9..12, y=17..18)
    c.p(9, 18, st[1])
    c.p(10, 18, st[2])
    c.p(11, 17, wh[6])
    c.p(12, 18, st[1])
    # Scalpel & tray dish on right (x=14..17, y=17..18)
    c.hline(14, 16, 18, st[1])
    c.p(15, 17, wh[6])
    c.p(17, 17, tl[5])
    # Lower chamber tray items (y=20..21)
    c.hline(9, 12, 21, gl[2])
    c.hline(14, 17, 21, gl[2])
    c.p(10, 20, tl[5])
    c.p(15, 20, gl[6])
    # Diagonal specular glass reflection
    c.p(8, 17, wh[6])
    c.p(9, 16, wh[6])

    # Heavy autoclave locking latch bar + keypad on right of door (x=20..22, y=15..22)
    c.vline(20, 15, 21, kr[1])
    c.vline(20, 17, 20, cw[5])  # chrome latch handle
    c.p(19, 17, st[5])
    c.p(19, 20, st[5])
    c.rect(21, 15, 22, 18, kr[2])
    c.p(21, 16, tl[4])
    c.p(22, 16, tl[5])
    c.p(21, 18, og[4])
    c.p(22, 20, st[2])

    # Lower Supply Drawer (x=6..22, y=23..27)
    c.hline(5, 23, 23, st[1])  # drawer seam
    c.hline(6, 22, 24, st[5])  # top bevel of drawer
    for y in range(25, 27):
        for x in range(6, 23):
            c.p(x, y, st[4] if x < 18 else st[3])
    # Recessed drawer pull handle
    c.hline(12, 17, 25, kr[1])
    c.hline(12, 17, 26, cw[4])
    # Clinic teal cross emblem on drawer left
    c.p(8, 25, tl[3])
    c.hline(7, 9, 25, tl[4])
    c.p(8, 24, tl[4])
    c.p(8, 26, tl[3])

    # Bottom frame & leveling feet
    c.hline(5, 24, 27, st[1])
    c.rect(5, 28, 7, 29, kr[1])
    c.p(6, 28, st[3])
    c.rect(22, 28, 24, 29, kr[1])
    c.p(23, 28, st[2])

    c.save("cp-ogv2-in-autodoc-sterilizer.png")


def draw_noodle_broth_boiler(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """2. cp-ogv2-in-noodle-broth-boiler.png (32x32)
    Commercial ramen-shop stainless noodle broth boiler in 3/4 view — visible top steel
    counter with deep recessed simmering stockpot, wire noodle strainer baskets, ladle &
    rising steam wisps, dial knobs on front + shadow.
    """
    c = Canvas(32, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kr = R["kuro"]
    asph = R["asphalt"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    gr = R["green"]
    rd = R["red"]
    gl = R["glass"]

    # Ground shadow
    c.rect(5, 27, 29, 30, asph[0])
    c.rect(26, 23, 30, 29, asph[1])
    c.rect(26, 25, 29, 29, asph[0])
    c.p(4, 28, asph[1])
    c.p(30, 23, (0, 0, 0, 0))
    c.p(30, 30, (0, 0, 0, 0))

    # Back stainless splashguard lip (x=4..25, y=5..6)
    c.hline(4, 25, 5, cw[5])
    c.hline(4, 25, 6, st[4])
    c.p(3, 6, st[2])
    c.p(26, 6, st[1])

    # Top Stainless Counter Deck (x=3..26, y=7..16 -> 10px = 42% of unit height!)
    for y in range(7, 16):
        c.p(3, y, st[2])
        for x in range(4, 26):
            band = (x + y) % 8
            col = cw[4] if band == 0 else (st[6] if band in (1, 2, 3) else st[5])
            if x >= 23:
                col = st[4]
            c.p(x, y, col)
        c.p(26, y, st[1])
        c.p(27, y, kr[0] if y >= 9 else (0, 0, 0, 0))

    # Front bullnose highlight of stainless top counter (y=16)
    c.p(3, 16, st[2])
    c.hline(4, 24, 16, cw[5])
    c.p(25, 16, st[4])
    c.p(26, 16, st[2])
    c.p(27, 16, kr[0])

    # LEFT: Deep Recessed Simmering Stockpot (x=5..14, y=8..15)
    # Outer raised pot collar + recessed inner wall
    for y in range(8, 16):
        for x in range(5, 15):
            dx = x - 9.5
            dy = (y - 11.5) * 1.25
            d2 = dx * dx + dy * dy
            if d2 <= 22.0:
                if d2 >= 14.5:
                    # Pot rim
                    col = cw[5] if y >= 13 else (st[2] if y <= 9 else st[4])
                elif y <= 9:
                    # Inner pot vertical wall above broth (3/4 depth!)
                    col = st[1] if x < 11 else st[2]
                else:
                    # Golden-amber simmering ramen stock
                    col = og[3]
                c.p(x, y, col)

    # Rich broth surface texture: golden shimmer, creamy foam bubbles, green scallions
    c.hline(7, 12, 11, yl[3])
    c.hline(7, 11, 12, og[4])
    c.p(8, 11, yl[4])
    c.p(9, 12, wh[6])   # simmering bubble
    c.p(10, 11, cr[5])  # foam
    c.p(11, 13, yl[4])
    c.p(8, 13, gr[4])   # floating scallion ring
    c.p(12, 12, gr[3])
    c.hline(7, 12, 15, cw[5])  # bright front pot rim

    # Stainless soup ladle resting diagonally in pot (handle sticking out up-left/up-right)
    c.p(11, 10, st[5])
    c.p(12, 9, st[6])
    c.p(13, 8, cw[5])
    c.p(14, 7, cw[5])
    c.p(15, 6, st[6])
    c.p(15, 5, cw[5])
    c.p(14, 5, st[2])  # hooked ladle tip
    c.p(13, 9, st[1])

    # RIGHT: Noodle Boiling Well + 2x2 Wire Strainer Baskets (x=16..24, y=8..15)
    c.rect(16, 8, 24, 14, st[1])
    c.rect(17, 9, 23, 14, gl[2])  # hot boiling water bath
    # 4 circular wire mesh noodle baskets ('tebo')
    basket_centers = [(18, 10), (22, 10), (18, 13), (22, 13)]
    for bx, by in basket_centers:
        c.hline(bx - 1, bx + 1, by - 1, st[5])
        c.hline(bx - 1, bx + 1, by + 1, cw[4])
        c.p(bx - 1, by, st[4])
        c.p(bx + 1, by, st[3])
        # Pale ramen noodles / boiling foam inside basket
        c.p(bx, by, cr[5] if bx == 18 else gl[5])

    # Bamboo wooden handles projecting forward from the front 2 baskets over counter lip!
    # Handle 1 (x=18, y=14..18) & Handle 2 (x=22, y=14..18)
    for hx in (18, 22):
        c.p(hx, 14, st[5])  # wire neck
        c.p(hx, 15, cd[5])
        c.p(hx, 16, cd[6])
        c.p(hx, 17, cd[4])
        c.p(hx + 1, 16, wd[2])  # handle shadow
        c.p(hx + 1, 17, wd[1])

    # Rising Steam Wisps above stockpot & noodle baskets (crisp binary alpha)
    steam_pts = [
        (7, 4, cw[4]), (8, 3, wh[6]), (7, 2, cw[5]), (8, 1, cw[3]),
        (11, 3, cw[4]), (10, 2, wh[6]), (11, 1, cw[4]),
        (19, 4, cw[3]), (20, 3, cw[5]), (19, 2, wh[6]),
        (23, 4, cw[4]), (22, 2, cw[3]),
    ]
    for sx, sy, scol in steam_pts:
        c.p(sx, sy, scol)

    # Front Cabinet Body (x=3..25) + Shaded Right Side Wall (x=25..27), y=17..26
    for y in range(17, 27):
        c.p(3, y, st[1])
        c.p(4, y, st[5] if y < 23 else st[4])
        for x in range(5, 25):
            c.p(x, y, st[4] if x < 17 else st[3])
        # Right side 3/4 wall
        c.p(25, y, st[2])
        c.p(26, y, st[1])
        c.p(27, y, kr[0])

    # Recessed Gas Burner Control Fascia (y=17..20, x=5..24)
    c.rect(5, 17, 24, 20, kr[2])
    c.hline(5, 24, 17, st[1])
    # Re-draw bamboo basket handle tips overlapping the fascia at x=18, 22!
    for hx in (18, 22):
        c.p(hx, 17, cd[5])
        c.p(hx, 18, cd[3])
        c.p(hx + 1, 17, wd[1])

    # 3 Rotary Gas Dial Knobs + glowing pilot flame windows
    for kx in (7, 11, 15):
        c.rect(kx, 18, kx + 1, 19, kr[0])
        c.p(kx, 18, st[5])  # dial indicator mark
        c.p(kx + 2, 19, og[4] if kx != 15 else rd[3])  # pilot flame peep

    # Lower stainless double-door service panel (y=21..25)
    c.hline(5, 24, 21, st[5])
    c.vline(14, 21, 25, st[1])  # door split
    c.vline(12, 22, 24, cw[4])  # left handle
    c.vline(16, 22, 24, cw[4])  # right handle
    # Brass broth drain spigot on lower-left front (x=7..8, y=23..25)
    c.p(7, 23, yl[3])
    c.p(7, 24, yl[4])
    c.p(8, 24, yl[1])
    c.p(7, 25, og[2])

    # Bottom skirt & heavy commercial legs
    c.hline(4, 25, 26, st[1])
    c.rect(4, 27, 6, 29, st[3])
    c.p(4, 27, st[5])
    c.p(6, 28, kr[1])
    c.rect(23, 27, 25, 29, st[2])
    c.p(25, 28, kr[1])

    c.save("cp-ogv2-in-noodle-broth-boiler.png")


def draw_chrome_operating_cart(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """3. cp-ogv2-in-chrome-operating-cart.png (32x32)
    Rolling brushed-chrome surgical instrument cart in 3/4 view — sunlit upper steel tray
    holding glowing cyan stim vials, scalpel & cyber-optical lens, lower shelf with sterile
    cloth pack, 4 caster wheels + shadow.
    """
    c = Canvas(32, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]
    ti = R["tile"]
    kr = R["kuro"]
    asph = R["asphalt"]
    mp = R["maple"]
    og = R["orange"]

    # Ground shadow under cart & connecting casters
    c.rect(6, 26, 28, 29, asph[1])
    c.rect(7, 27, 27, 29, asph[0])
    c.rect(24, 28, 29, 30, asph[0])
    c.p(5, 28, asph[1])
    c.p(29, 27, asph[1])

    # Back tubular chrome posts (drawn first for true 3/4 layering)
    # Back-left post (x=7, y=14..24) & Back-right post (x=27, y=11..24)
    c.vline(7, 14, 24, st[3])
    c.vline(8, 14, 24, st[1])
    c.vline(26, 12, 24, st[4])
    c.vline(27, 11, 24, st[1])

    # LOWER SHELF (3/4 parallelogram/rect: x=5..27, y=18..24)
    c.hline(7, 26, 18, st[2])
    for y in range(19, 24):
        x_start = 6 if y < 21 else 5
        for x in range(x_start, 27):
            c.p(x, y, st[4] if (x + y) % 5 != 0 else st[3])
    # Lower shelf front & right chrome rim
    c.hline(5, 25, 24, st[5])
    c.hline(5, 25, 25, st[1])
    c.p(26, 23, st[2])
    c.p(26, 24, st[1])

    # Folded Sterile Surgical Cloth Pack on lower shelf (x=8..18, y=17..23)
    c.rect(9, 17, 18, 22, ti[4])
    c.hline(9, 17, 17, ti[6])  # sunlit top fold
    c.hline(8, 17, 18, ti[5])
    c.rect(8, 19, 17, 22, ti[4])
    c.hline(8, 17, 20, ti[2])  # fold seam between stacked drapes
    c.hline(8, 17, 21, ti[5])
    c.hline(8, 17, 22, ti[2])
    c.vline(18, 18, 22, ti[1])  # shaded right side of cloth stack
    # Sterile indicator tape strip across cloth pack
    c.vline(13, 17, 22, cw[5])
    c.p(13, 20, tl[3])

    # Small stainless kidney basin on lower-right shelf (x=20..24, y=20..22)
    c.hline(21, 23, 20, cw[4])
    c.hline(20, 24, 21, st[2])
    c.hline(21, 23, 22, st[5])

    # Left tubular chrome push-handle (x=2..5, y=6..12)
    c.hline(2, 4, 6, cw[5])
    c.vline(2, 7, 11, cw[5])
    c.vline(3, 7, 11, st[2])
    c.hline(3, 4, 11, st[4])
    c.p(2, 6, st[4])

    # SUNLIT UPPER SURGICAL TRAY (x=4..27, y=5..15 -> 11px = 42% of body height!)
    # Outer raised guard rim
    c.hline(6, 26, 5, st[2])
    c.hline(6, 25, 6, cw[5])
    for y in range(7, 14):
        c.p(4, y, st[2])
        c.p(5, y, cw[5])  # sunlit left tray lip
        for x in range(6, 26):
            # Brushed surgical chrome surface
            band = (x + y * 2) % 8
            if band in (0, 1):
                col = cw[5]
            elif band in (2, 3):
                col = cw[4]
            elif band in (4, 5):
                col = st[6]
            else:
                col = st[5]
            if y == 7:
                col = st[3]  # inner back rim shadow
            c.p(x, y, col)
        c.p(26, y, st[4])
        c.p(27, y, st[1])

    # Front chrome tray lip (y=14..15)
    c.hline(4, 26, 14, wh[6])
    c.p(4, 14, st[3])
    c.p(26, 14, st[4])
    c.p(27, 14, st[1])
    c.hline(4, 26, 15, st[3])
    c.hline(5, 24, 15, st[4])
    c.p(27, 15, kr[1])

    # UPPER TRAY ITEM 1: Glowing Cyan Stim Vials in micro-rack (x=7..12, y=5..11)
    c.rect(7, 9, 12, 11, kr[2])  # dark anodized vial holder base
    for vx in (7, 9, 11):
        c.p(vx, 5, wh[6])      # silver crimp cap
        c.p(vx, 6, gl[6])      # bright cyan meniscus
        c.p(vx, 7, tl[5])      # glowing cyan stim fluid
        c.p(vx, 8, gl[4])
        c.p(vx, 9, gl[3])
        c.p(vx + 1, 6, gl[2])  # vial shadow edge
        c.p(vx + 1, 7, tl[3])
        c.p(vx + 1, 8, gl[1])

    # UPPER TRAY ITEM 2: Surgical Scalpel & Forceps (x=14..18, y=8..13)
    # Laser-scalpel (diagonal/vertical)
    c.p(14, 8, wh[6])
    c.p(14, 9, wh[6])
    c.p(15, 10, mp[4])  # crimson ergonomic handle
    c.p(15, 11, mp[3])
    c.p(15, 12, mp[1])
    # Hemostat scissors
    c.p(17, 8, wh[6])
    c.p(17, 9, st[6])
    c.p(17, 10, st[2])
    c.p(16, 11, st[1])
    c.p(18, 11, st[1])
    c.p(17, 12, cw[5])

    # UPPER TRAY ITEM 3: Cyber-Optical Lens Module (x=20..25, y=7..12)
    c.rect(20, 8, 24, 12, kr[1])
    c.hline(21, 23, 7, st[5])
    c.hline(21, 23, 12, st[2])
    c.vline(20, 8, 11, st[4])
    c.vline(24, 8, 11, kr[0])
    # Glowing cyan multi-element cyber iris + amber telemetry dot
    c.rect(21, 9, 23, 11, gl[3])
    c.p(22, 9, tl[5])
    c.p(21, 9, wh[6])   # crisp lens specular highlight
    c.p(22, 10, gl[6])
    c.p(23, 11, tl[3])
    c.p(24, 8, og[4])   # amber status micro-LED

    # Front Chrome Vertical Posts (drawn in front of lower shelf!)
    # Front-left post (x=4..5, y=15..26)
    c.vline(4, 15, 26, cw[5])
    c.vline(5, 15, 26, st[2])
    # Front-right post (x=24..25, y=15..26)
    c.vline(24, 15, 26, cw[5])
    c.vline(25, 15, 26, st[2])

    # 4 Swivel Caster Wheels (2 rear, 2 foreground)
    # Back-left wheel (x=7..8, y=24..26) & Back-right wheel (x=26..28, y=24..26)
    c.rect(7, 25, 8, 26, kr[1])
    c.p(7, 25, asph[3])
    c.rect(26, 24, 28, 26, kr[1])
    c.p(27, 25, st[4])
    # Front-left wheel (x=4..6, y=26..29)
    c.hline(4, 5, 26, st[5])  # chrome fork
    c.rect(4, 27, 6, 29, kr[1])
    c.p(5, 28, st[4])         # wheel hub
    c.p(4, 29, kr[0])
    # Front-right wheel (x=24..26, y=26..29)
    c.hline(24, 25, 26, st[5])
    c.rect(24, 27, 26, 29, kr[1])
    c.p(25, 28, st[4])
    c.p(26, 29, kr[0])

    c.save("cp-ogv2-in-chrome-operating-cart.png")


def draw_portable_generator(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """4. cp-ogv2-prop-portable-generator.png (32x32)
    Heavy-duty cyberpunk street portable diesel/cell generator in 3/4 view — tubular steel
    roll-cage frame seen from above enclosing hazard-amber engine housing, cooling louver
    grille, coiled heavy power cable & exhaust muffler + shadow.
    """
    c = Canvas(32, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kr = R["kuro"]
    asph = R["asphalt"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    gr = R["green"]
    tl = R["teal"]
    gl = R["glass"]
    cha = R["cha"]

    # Ground shadow (heavy street footprint + under coiled cable)
    c.rect(4, 26, 30, 30, asph[0])
    c.rect(3, 27, 29, 29, asph[0])
    c.rect(24, 23, 30, 28, asph[1])
    c.rect(25, 25, 29, 29, asph[0])
    c.p(30, 23, (0, 0, 0, 0))
    c.p(30, 30, (0, 0, 0, 0))

    # Back roll-cage top bar (x=6..25, y=4..5)
    c.hline(6, 25, 4, st[4])
    c.hline(6, 25, 5, kr[1])
    c.p(5, 5, st[3])
    # Back-right vertical cage post (x=25..26, y=5..25)
    c.vline(25, 5, 25, st[3])
    c.vline(26, 5, 25, kr[0])

    # ENCLOSED ENGINE / CELL TOP SURFACE (x=6..24, y=6..11 -> 36% top plane!)
    # Left/Center: Sunlit Hazard-Amber Fuel Tank / Cell Hood (x=6..15, y=6..11)
    for y in range(6, 12):
        for x in range(6, 16):
            if y <= 7:
                col = yl[4] if x < 12 else og[4]
            elif y <= 9:
                col = og[4] if (x + y) % 4 != 0 else yl[3]
            else:
                col = og[3]
            c.p(x, y, col)
    # Fuel filler cap on top-left (x=8..11, y=6..8)
    c.rect(8, 6, 11, 8, kr[1])
    c.hline(9, 10, 6, st[5])
    c.hline(9, 10, 7, st[3])

    # Right Top: Heavy Cylindrical Exhaust Muffler & Heat Shield (x=16..24, y=5..10)
    c.rect(16, 6, 23, 10, kr[2])
    c.hline(16, 23, 5, st[3])
    c.hline(17, 22, 6, st[5])  # sunlit cylinder highlight
    c.hline(16, 23, 7, st[3])
    c.hline(16, 23, 9, kr[1])
    # Perforated muffler holes + heat-bronzed exhaust spout
    for mx in (17, 19, 21):
        c.p(mx, 8, kr[0])
    c.p(23, 7, cha[4])
    c.p(24, 5, st[4])  # angled tailpipe spout
    c.p(25, 4, st[5])
    c.p(25, 5, kr[0])

    # FRONT FACE OF GENERATOR HOUSING (x=5..23, y=13..25)
    # Left half: Hazard-amber armored engine cowling (x=5..14, y=13..24)
    for y in range(13, 25):
        for x in range(5, 15):
            c.p(x, y, og[3] if x < 9 else og[2])
    c.hline(6, 14, 13, yl[4])  # top bevel under bar

    # Recessed Cooling Louver Grille (x=7..13, y=15..22)
    c.rect(7, 15, 13, 22, kr[1])
    for ly in (16, 18, 20, 22):
        c.hline(7, 13, ly, st[2])
    # Subtle cyberpunk fuel-cell cyan glow peeking between louver slats
    c.hline(9, 11, 17, gl[4])
    c.p(10, 17, tl[5])
    c.hline(9, 11, 19, tl[3])

    # Right half: Industrial Breaker, Gauges & Power Panel (x=15..23, y=13..24)
    c.rect(15, 13, 22, 24, kr[2])
    c.vline(15, 13, 24, kr[0])
    # Analog voltmeter dial (x=16..18, y=14..16)
    c.rect(16, 14, 18, 16, wh[5])
    c.p(17, 15, gr[3])
    c.p(18, 14, cw[3])
    # Red E-Stop button & green power rocker
    c.p(20, 14, rd[4])
    c.p(21, 14, rd[2])
    c.p(20, 16, gr[4])
    # Twin heavy weatherproof power outlets (x=16..21, y=18..21)
    c.rect(16, 18, 18, 20, st[3])
    c.p(17, 19, kr[0])
    c.rect(20, 18, 21, 20, st[3])
    c.p(20, 19, kr[0])
    # Diagonal yellow/dark hazard stripe skirt along bottom (x=6..22, y=23..24)
    for x in range(6, 23):
        is_yel = ((x + 0) // 2) % 2 == 0
        c.p(x, 23, yl[3] if is_yel else kr[1])
        is_yel2 = ((x + 1) // 2) % 2 == 0
        c.p(x, 24, yl[2] if is_yel2 else kr[0])

    # TUBULAR STEEL ROLL-CAGE FOREGROUND BARS (drawn over housing for authentic cage depth!)
    # Left top bar (x=4..5, y=5..11) & Right top bar (x=23..24, y=6..11)
    for y in range(5, 12):
        c.p(4, y, st[5])
        c.p(5, y, kr[1])
        c.p(23, y, st[4])
        c.p(24, y, kr[1])
    # Front horizontal top roll-bar (x=4..24, y=11..12)
    c.hline(4, 23, 11, cw[4])
    c.p(4, 11, st[4])
    c.hline(4, 24, 12, st[2])
    # Front-left vertical cage post (x=3..4, y=12..26)
    c.vline(3, 12, 26, st[4])
    c.vline(4, 12, 26, kr[1])
    c.vline(3, 13, 20, st[5])
    # Front-right vertical cage post (x=22..23, y=12..26)
    c.vline(22, 12, 26, st[4])
    c.vline(23, 12, 26, kr[0])
    # Bottom heavy skid rail + rubber vibration feet
    c.hline(3, 24, 25, st[3])
    c.hline(3, 25, 26, kr[1])
    c.rect(4, 27, 6, 28, kr[0])
    c.p(5, 27, asph[3])
    c.rect(21, 27, 23, 28, kr[0])
    c.p(22, 27, asph[3])

    # COILED HEAVY POWER CABLE hanging on right cage & resting on street (x=24..29, y=14..28)
    # Cable emerging from outlet at x=21, y=20 -> looping onto right hook
    c.p(21, 20, kr[0])
    c.p(22, 21, asph[2])
    # 3 thick rubber cable loops on right side
    for cy in range(15, 26):
        c.p(24, cy, kr[0])
        c.p(27, cy, asph[2] if cy < 22 else kr[0])
        c.p(28, cy, kr[0] if 16 <= cy <= 25 else (0, 0, 0, 0))
    c.hline(25, 27, 14, asph[3])
    c.hline(25, 26, 15, asph[4])  # top specular of rubber coil
    c.vline(25, 16, 24, kr[0])
    c.vline(26, 16, 24, asph[2])
    c.p(26, 17, asph[4])
    c.p(27, 18, asph[4])
    c.hline(25, 28, 25, asph[2])
    c.hline(25, 28, 26, kr[0])
    # Heavy yellow/amber industrial twist-lock plug resting on ground at (x=27..29, y=26..28)
    c.rect(27, 26, 29, 27, yl[3])
    c.p(27, 26, yl[4])
    c.p(28, 27, og[3])
    c.p(29, 27, kr[1])  # metal prongs

    c.save("cp-ogv2-prop-portable-generator.png")


def draw_ice_freezer_chest(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """5. cp-ogv2-prop-ice-freezer-chest.png (32x32)
    Commercial back-alley horizontal ice freezer chest in 3/4 view — broad slanted
    white-and-ice-blue lid top (40% height) with chrome handle, frosted vent louver on
    side, condensation puddle shadow.
    """
    c = Canvas(32, 32)
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    ti = R["tile"]
    st = R["steel"]
    kr = R["kuro"]
    asph = R["asphalt"]
    tl = R["teal"]

    # Ground Shadow + Back-Alley Icy Condensation Puddle (opaque binary alpha!)
    c.rect(4, 26, 28, 29, asph[0])
    c.rect(3, 27, 24, 29, ti[0])
    # Condensation water puddle spreading front-right & side (x=17..30, y=25..30)
    for y in range(25, 31):
        for x in range(16, 31):
            dx = (x - 24.0) / 6.8
            dy = (y - 27.8) / 2.6
            if dx * dx + dy * dy <= 1.0:
                if dx * dx + dy * dy > 0.72:
                    col = ti[0]
                elif y >= 29 or x >= 28:
                    col = gl[1]
                else:
                    col = gl[2]
                c.p(x, y, col)
    # Small front drip puddle on left-center (x=7..12, y=28..30)
    c.hline(7, 12, 28, gl[1])
    c.hline(8, 11, 29, gl[2])
    c.p(9, 29, gl[4])   # water specular glint
    c.p(26, 28, gl[4])  # right puddle specular glint
    c.p(27, 28, gl[5])

    # CHEST BODY:
    # Broad Slanted White & Ice-Blue Lid Top (y=6..15 -> 10px of 22px = 45% height!)
    # Rear flat hinge collar (y=6..8, x=4..27) + slanted main twin lids (y=9..15, x=2..26)
    c.hline(5, 26, 6, ti[2])
    for y in range(7, 15):
        # Slight 3/4 slant shift from rear (x=4..27) to front (x=2..25)
        shift = 2 if y >= 11 else (1 if y >= 9 else 0)
        x0 = 4 - shift
        x1 = 27 - shift
        c.p(x0, y, ti[2])
        for x in range(x0 + 1, x1):
            # Split seam down middle of twin flip lids
            seam_x = 15 - shift
            if x == seam_x:
                col = ti[3] if y < 12 else gl[4]
            elif y <= 8:
                col = wh[6] if x < seam_x else cw[5]
            elif y <= 11:
                col = cw[5] if (x + y) % 5 != 0 else gl[6]
            else:
                # Slanted forward ice-blue/white lid plane
                col = gl[6] if x < seam_x else cw[4]
                if y == 14:
                    col = wh[6] if x < seam_x + 4 else cw[5]
            c.p(x, y, col)
        c.p(x1, y, ti[1])

    # Heavy rear hinges on top edge
    for hx in (7, 12, 19, 23):
        c.p(hx, 6, st[4])
        c.p(hx, 7, st[5])

    # Frost crystal rime buildup along center seam & corner of lid
    for fx, fy in [(14, 9), (15, 10), (13, 11), (4, 12), (5, 13), (22, 12)]:
        c.p(fx, fy, gl[5])

    # Lid lip + ice-blue rubber gasket seal (y=15, x=2..23)
    c.hline(2, 23, 15, ti[3])
    c.hline(3, 22, 15, gl[4])
    c.p(2, 15, ti[1])

    # Chrome Grab Handle + Keylock on Front-Center Lid Edge (x=9..16, y=13..15)
    c.hline(9, 16, 13, wh[6])
    c.hline(9, 16, 14, st[5])
    c.p(9, 14, st[2])
    c.p(16, 14, st[2])
    c.hline(10, 15, 15, ti[1])  # handle shadow on gasket
    c.p(13, 12, st[3])          # cylinder lock keyhole

    # FRONT WALL (x=2..23, y=16..26)
    for y in range(16, 27):
        c.p(2, y, ti[1])
        c.p(3, y, cw[4] if y < 22 else cw[3])
        for x in range(4, 23):
            if y == 16:
                col = cw[2]  # shadow directly under lid overhang
            elif y <= 21:
                col = cw[3] if x < 18 else cw[2]
            elif y <= 24:
                col = cw[2] if (x + y) % 6 != 0 else ti[5]
            else:
                col = ti[4]  # damp chilled lower rim
            c.p(x, y, col)
        c.p(23, y, ti[3])  # front-right corner bevel
    c.hline(3, 23, 26, ti[1])

    # Iconic Back-Alley "ICE" Blue Graphic Panel on Front (x=6..19, y=18..22)
    c.rect(6, 18, 19, 22, gl[3])
    c.hline(6, 19, 18, gl[4])
    c.hline(6, 19, 22, ti[2])
    # Crisp 3px-tall pixel lettering "ICE" + ice crystal icon
    # 'I' (x=8, y=19..21)
    c.vline(8, 19, 21, wh[6])
    # 'C' (x=10..12, y=19..21)
    c.hline(10, 12, 19, wh[6])
    c.p(10, 20, wh[6])
    c.hline(10, 12, 21, gl[6])
    # 'E' (x=14..16, y=19..21)
    c.vline(14, 19, 21, wh[6])
    c.hline(14, 16, 19, wh[6])
    c.p(15, 20, gl[6])
    c.hline(14, 16, 21, gl[6])
    # Frost diamond icon at x=18, y=20
    c.p(18, 19, gl[6])
    c.p(17, 20, gl[6])
    c.p(18, 20, wh[6])

    # Lower-left compressor temp readout bezel (x=4..7, y=24..25)
    c.rect(4, 24, 7, 25, kr[1])
    c.p(5, 24, tl[5])  # -18C cold cyan LED
    c.p(6, 24, gl[5])

    # RIGHT SIDE 3/4 SHADED WALL (x=24..27, y=9..25) with Frosted Vent Louver!
    for y in range(9, 26):
        top_y_at_x = 9 + (27 - 24)  # slant reference
        for x in range(24, 28):
            # Slanted upper edge matching lid slope
            min_y = 15 - (x - 23) * 2
            if y < min_y:
                continue
            if x == 27:
                c.p(x, y, ti[0])
            elif y == 25 - (x - 24) // 2:
                c.p(x, y, ti[0])
            else:
                c.p(x, y, ti[3] if y < 20 else ti[2])

    # Clean diagonal bottom edge of right side wall (y=26 at x=23 -> y=24 at x=27)
    c.p(24, 26, ti[0])
    c.p(25, 25, ti[0])
    c.p(26, 25, ti[0])
    c.p(27, 24, ti[0])

    # Frosted Compressor Vent Louver Grille on Right Side Wall (x=24..26, y=16..23)
    for vy in (17, 19, 21, 23):
        c.p(25, vy, ti[0])
        c.p(26, vy - 1, ti[0])
    # White/ice-blue frost crust clinging to the side vent louvers!
    c.p(24, 16, wh[6])
    c.p(25, 16, gl[6])
    c.p(26, 15, gl[5])
    c.p(24, 18, gl[6])
    c.p(25, 18, gl[5])

    c.save("cp-ogv2-prop-ice-freezer-chest.png")


def draw_plastic_stool_table(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """6. cp-ogv2-in-plastic-stool-table.png (32x32)
    Night-market folding plastic street table with 2 weathered molded stools (muted warm
    crimson & slate-blue, NOT garish neon!) in 3/4 view — clear tabletop holding ramen bowl,
    beer bottle & chopsticks cup, staggered legs + shadow.
    """
    c = Canvas(32, 32)
    cn = R["concrete"]
    st = R["steel"]
    kr = R["kuro"]
    asph = R["asphalt"]
    ti = R["tile"]      # Muted weathered slate-blue stool
    br = R["brick"]     # Muted weathered warm crimson stool (zero neon!)
    ak = R["aka"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    cd = R["cedar"]
    fl = R["foliage"]
    gr = R["green"]
    pk = R["pink"]

    # Ground shadows under left stool, center table, and foreground right stool
    c.rect(2, 22, 9, 25, asph[0])
    c.rect(8, 23, 25, 27, asph[1])
    c.rect(9, 24, 24, 26, asph[0])
    c.rect(22, 27, 30, 30, asph[0])
    c.p(1, 23, asph[1])
    c.p(30, 27, (0, 0, 0, 0))
    c.p(30, 30, (0, 0, 0, 0))

    # --- STOOL 1 (Upper-Left, tucked beside table): Muted Slate-Blue Molded Plastic (x=1..8, y=12..24) ---
    # Molded seat top (x=1..8, y=12..16)
    c.hline(2, 7, 12, ti[1])
    c.hline(2, 7, 13, ti[5])  # sunlit top rim
    c.rect(2, 14, 7, 15, ti[4])
    c.p(1, 13, ti[2])
    c.vline(1, 14, 16, ti[1])
    c.vline(8, 13, 16, ti[1])
    c.hline(2, 7, 16, ti[3])  # front seat apron
    c.p(4, 14, ti[1])         # classic molded plastic center carry-hole!
    c.p(5, 14, ti[2])
    # Splayed 4 molded plastic legs + cross brace (y=17..23)
    c.vline(1, 17, 23, ti[3])
    c.vline(2, 17, 23, ti[1])
    c.vline(4, 17, 21, ti[1])  # back inner leg
    c.vline(6, 17, 23, ti[2])
    c.vline(7, 17, 23, ti[0])
    c.hline(2, 6, 19, ti[2])   # molded leg stretcher rib

    # --- CENTER FOLDING STREET TABLE (x=7..25, y=5..26) ---
    # Staggered folding tubular metal legs (drawn under tabletop, y=17..26)
    # Back-left leg (x=11, y=17..23) & Back-right leg (x=21, y=17..23)
    c.vline(11, 17, 23, st[2])
    c.vline(21, 17, 23, st[2])
    # Scissor cross-brace rods
    for i in range(6):
        c.p(9 + i, 18 + i, st[3])
        c.p(23 - i, 18 + i, st[2])
    # Front-left leg (x=8..9, y=17..25) & Front-right leg (x=23..24, y=17..25)
    c.vline(8, 17, 25, st[4])
    c.vline(9, 17, 25, kr[1])
    c.p(8, 25, kr[0])  # rubber foot cap
    c.vline(23, 17, 25, st[4])
    c.vline(24, 17, 25, kr[1])
    c.p(23, 25, kr[0])

    # Clear 3/4 Folding Molded Plastic Tabletop (x=7..25, y=6..17 -> 12px deep top!)
    c.hline(8, 24, 6, cn[1])
    for y in range(7, 16):
        c.p(7, y, cn[1])
        for x in range(8, 25):
            # Sunlit weathered off-white/warm melamine plastic top with plenty of clear space
            if y == 7 or x == 8:
                col = cn[6]
            elif (x + y) < 26:
                col = cn[5]
            else:
                col = cn[4]
            c.p(x, y, col)
        c.p(25, y, cn[0])
    # Thick molded plastic front apron edge (y=16..17)
    c.p(7, 16, cn[1])
    c.hline(8, 24, 16, cn[6])  # bright front edge bevel
    c.p(25, 16, cn[1])
    c.hline(8, 24, 17, cn[2])  # underside shadow of tabletop lip
    c.p(7, 17, cn[0])
    c.p(25, 17, cn[0])
    c.p(16, 17, cn[1])         # folding hinge seam at center of apron

    # TABLETOP ITEM 1: Ramen Bowl on left-front of table (x=9..14, y=10..14)
    c.hline(10, 13, 14, cn[2])  # subtle contact shadow on tabletop
    c.hline(10, 13, 10, wh[6])  # ceramic rim back
    c.hline(9, 14, 11, wh[6])
    c.hline(9, 14, 12, ak[3])   # classic muted red ramen-bowl outer stripe
    c.hline(10, 13, 13, wh[5])
    # Ramen broth, noodles, naruto & scallion inside bowl
    c.hline(10, 13, 11, og[3])
    c.p(11, 11, cr[5])          # noodles
    c.p(12, 11, pk[4])          # narutomaki swirl
    c.p(10, 11, gr[4])          # chopped scallion

    # TABLETOP ITEM 2: Chopsticks Cup at back-center (x=15..17, y=5..10)
    # Bamboo chopsticks sticking out top
    c.p(15, 5, cd[5])
    c.p(16, 6, cd[5])
    c.p(17, 5, cd[4])
    c.p(16, 7, cd[3])
    # Brushed metal/plastic cup
    c.rect(15, 7, 17, 10, st[3])
    c.vline(15, 7, 10, st[5])
    c.vline(17, 7, 10, st[1])
    c.p(16, 7, kr[1])

    # TABLETOP ITEM 3: Green Glass Beer Bottle + Small Tumbler on right (x=19..23, y=6..13)
    # Beer bottle (x=20..22, y=6..12)
    c.p(21, 6, yl[4])           # gold crown cap
    c.p(21, 7, fl[3])           # bottle neck
    c.p(21, 8, gr[4])
    c.rect(20, 9, 22, 12, fl[2])
    c.vline(20, 9, 12, gr[4])   # sunlit green glass edge
    c.p(20, 9, gr[5])           # glass glint
    c.vline(22, 9, 12, fl[0])   # dark emerald shadow side
    c.hline(20, 21, 10, cr[5])  # paper beer label
    c.p(21, 13, cn[2])          # tabletop shadow
    # Small glass beer tumbler beside bottle (x=18..19, y=11..13)
    c.hline(18, 19, 11, wh[6])  # foam head
    c.hline(18, 19, 12, yl[3])  # golden lager
    c.p(19, 13, cn[2])

    # --- STOOL 2 (Foreground Bottom-Right, angled): Muted Warm Crimson Molded Stool (x=22..29, y=18..29) ---
    # Molded square-rounded plastic seat top (x=22..29, y=18..22)
    c.hline(23, 28, 18, br[1])
    c.hline(23, 28, 19, br[5])  # sunlit weathered warm crimson top rim
    c.rect(23, 20, 28, 21, br[4])
    c.p(23, 20, br[5])
    c.vline(22, 19, 22, br[1])
    c.vline(29, 19, 22, br[0])
    c.hline(23, 28, 22, br[3])  # molded seat lip
    # Center finger-slot hole in stool top
    c.p(25, 20, br[0])
    c.p(26, 20, br[1])
    # Splayed 4 molded crimson legs + structural under-ribs (y=23..29)
    c.vline(22, 23, 28, br[3])  # front-left leg sunlit edge
    c.vline(23, 23, 29, br[1])
    c.vline(25, 23, 27, br[1])  # rear inner leg
    c.vline(28, 23, 29, br[2])  # front-right leg
    c.vline(29, 23, 28, br[0])
    c.hline(23, 28, 24, br[2])  # molded plastic leg brace ring
    c.hline(24, 27, 23, br[1])  # under-seat shadow

    c.save("cp-ogv2-in-plastic-stool-table.png")


def main() -> None:
    ramps = load_ramps()
    draw_autodoc_sterilizer(ramps)
    draw_noodle_broth_boiler(ramps)
    draw_chrome_operating_cart(ramps)
    draw_portable_generator(ramps)
    draw_ice_freezer_chest(ramps)
    draw_plastic_stool_table(ramps)
    print(f"Generated 6 pieces in {OUT_DIR}")


if __name__ == "__main__":
    main()
