#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for pirate_isles-b06 (10 items).

All colors are strictly locked to harness/object-gen-v2/palettes/pirate-isles.json
with binary alpha (0 or 255) and zero pure black (#000000).
Every item is individually crafted with bespoke 3/4 top-down orthographic geometry,
material-colored dark contours for light/dark floor readability, and rich maritime detail.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/pirate-isles.json"
OUT_DIR = Path(__file__).resolve().parent / "pirate_isles-b06_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in palette {name}"
            ramp.append(rgb)
        pal[name] = ramp
    return pal


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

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

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. pi-globe (16x32) — World globe with golden meridian ring on round table
# ---------------------------------------------------------------------------
def draw_pi_globe() -> None:
    c = Canvas(16, 32)
    sh = P["kuro"][0]
    w0, w1, w2, w3, w4, w5, w6, w7 = P["cha"]
    dw0, dw1 = P["darkwood"][0], P["darkwood"][1]
    gd0, gd1, gd2, gd3, gd4, gd5 = (
        P["orange"][0],
        P["orange"][1],
        P["orange"][2],
        P["orange"][4],
        P["orange"][5],
        P["yellow"][5],
    )
    sea0, sea1, sea2, sea3, sea4, sea5 = (
        P["glass"][0],
        P["glass"][1],
        P["glass"][2],
        P["glass"][3],
        P["glass"][4],
        P["glass"][6],
    )
    land1, land2, land3 = P["foliage"][3], P["foliage"][5], P["straw"][4]

    # Ground contact shadow beneath tripod legs
    c.hline(3, 13, 29, sh)
    c.hline(4, 13, 30, sh)
    c.set(14, 29, sh)

    # Tripod cabriole legs & central turned pedestal (y=22..29)
    c.vline(6, 22, 25, w1)
    c.vline(7, 22, 26, w4)
    c.vline(8, 22, 26, w2)
    c.vline(9, 22, 25, w0)
    c.hline(6, 9, 25, w1)
    c.set(7, 24, w5)

    # Left cabriole leg
    c.set(5, 25, w2)
    c.set(4, 26, w4)
    c.set(5, 26, w2)
    c.set(3, 27, w4)
    c.set(4, 27, w1)
    c.set(2, 28, gd3)  # brass claw foot
    c.set(3, 28, w0)

    # Right cabriole leg
    c.set(10, 25, w1)
    c.set(10, 26, w2)
    c.set(11, 26, w0)
    c.set(11, 27, w2)
    c.set(12, 27, w0)
    c.set(12, 28, w1)
    c.set(13, 28, gd2)  # brass claw foot

    # Front center leg extending lower for 3/4 tripod depth
    c.set(6, 27, w1)
    c.set(7, 27, w5)
    c.set(8, 27, w2)
    c.set(6, 28, w0)
    c.set(7, 28, w4)
    c.set(8, 28, w1)
    c.set(7, 29, gd3)
    c.set(8, 29, gd1)

    # Round wooden tabletop (3/4 ellipse, y=15..22, 6px top surface + 2px rim/apron)
    top_spans = {
        15: (4, 11),
        16: (2, 13),
        17: (1, 14),
        18: (1, 14),
        19: (2, 13),
        20: (4, 11),
    }
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or y == 15:
                c.set(x, y, w1)
            elif x == x1:
                c.set(x, y, w0)
            else:
                tone = w5 if (x + y * 2) % 5 != 0 else w4
                if x <= 5 and y <= 18:
                    tone = w6
                if x >= 11:
                    tone = w4
                c.set(x, y, tone)

    # Front tabletop bevel highlight & curved apron skirt (y=20..22)
    c.hline(2, 3, 20, w2)
    c.hline(4, 9, 20, w7)
    c.hline(10, 11, 20, w5)
    c.hline(12, 13, 20, w1)
    c.set(2, 21, w0)
    c.hline(3, 4, 21, w2)
    c.hline(5, 9, 21, w3)
    c.hline(10, 12, 21, w1)
    c.set(13, 21, w0)
    c.hline(4, 11, 22, dw0)

    # Cast shadow of globe stand on tabletop
    c.hline(7, 11, 18, w2)
    c.hline(8, 11, 17, w3)

    # Turned brass/wood globe base on center of table (y=15..18)
    c.hline(6, 9, 18, dw1)
    c.set(5, 17, w1)
    c.set(6, 17, gd4)
    c.set(7, 17, gd5)
    c.set(8, 17, gd3)
    c.set(9, 17, gd1)
    c.set(7, 16, gd4)
    c.set(8, 16, gd2)

    # Spherical nautical world globe with crisp dark contour on outer left/top
    globe_rows = {
        4: (6, 9),
        5: (5, 10),
        6: (4, 11),
        7: (3, 11),
        8: (3, 11),
        9: (3, 11),
        10: (4, 11),
        11: (5, 10),
        12: (6, 9),
    }
    for y, (x0, x1) in globe_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or y == 4 or y == 12 or x == x1:
                c.set(x, y, sea0)
            else:
                dx = x - 6.0
                dy = y - 7.0
                d2 = dx * dx + dy * dy
                if d2 < 2.5:
                    col = sea4
                elif d2 < 8.0:
                    col = sea3
                elif d2 < 14.0:
                    col = sea2
                else:
                    col = sea1
                c.set(x, y, col)

    # Distinct continents painted onto the ocean sphere
    for gx, gy, gc in [
        (5, 6, land3), (6, 6, land2),
        (5, 7, land3), (6, 7, land2), (6, 8, land1),
        (8, 6, land2), (9, 7, land3), (9, 8, land1),
        (6, 10, land2), (7, 10, land1), (7, 11, land1),
    ]:
        c.set(gx, gy, gc)

    # Specular glint & golden equator line
    c.set(5, 5, sea5)
    c.set(4, 9, gd2)
    c.set(5, 9, gd4)
    c.set(7, 9, gd3)
    c.set(8, 9, gd3)
    c.set(10, 9, gd1)

    # Tilted C-shaped golden brass meridian ring with dark outer contour pixels
    c.set(7, 1, gd0)
    c.set(6, 2, gd0)
    c.set(7, 2, gd5)
    c.set(8, 2, gd2)
    c.set(6, 3, gd4)
    c.set(7, 3, gd5)
    c.set(8, 3, gd4)
    c.set(9, 3, gd2)
    c.set(10, 4, gd4)
    c.set(11, 4, gd1)
    # Right meridian arc sweeping outside the globe (x=11..13, y=5..13)
    c.set(11, 5, gd4)
    c.set(12, 5, gd1)
    c.set(12, 6, gd4)
    c.set(13, 6, gd0)
    c.set(12, 7, gd5)
    c.set(13, 7, gd2)
    c.set(12, 8, gd4)
    c.set(13, 8, gd2)
    c.set(12, 9, gd4)
    c.set(13, 9, gd1)
    c.set(12, 10, gd3)
    c.set(13, 10, gd0)
    c.set(11, 11, gd3)
    c.set(12, 11, gd1)
    c.set(10, 12, gd4)
    c.set(11, 12, gd1)
    # Bottom cradle arc meeting stand pivot (y=13..15)
    c.set(6, 13, gd2)
    c.set(7, 13, gd4)
    c.set(8, 13, gd4)
    c.set(9, 13, gd3)
    c.set(10, 13, gd1)
    c.set(7, 14, gd3)
    c.set(8, 14, gd2)
    c.set(7, 15, gd4)
    c.set(8, 15, gd1)

    c.save("pi-globe")


# ---------------------------------------------------------------------------
# 2. pi-gold-pile (16x16) — Scattered doubloon mound with jeweled golden goblet
# ---------------------------------------------------------------------------
def draw_pi_gold_pile() -> None:
    c = Canvas(16, 16)
    sh = P["kuro"][0]
    g0, g1, g2, g3, g4, g5 = P["orange"]
    hi = P["yellow"][5]
    rt5, rt6 = P["rooftile"][5], P["rooftile"][6]
    rub0, rub1, rub2, rub3 = P["red"][0], P["red"][1], P["red"][3], P["red"][5]
    em1, em2 = P["foliage"][3], P["foliage"][6]

    # Ground contact shadow under irregular treasure heap
    c.hline(2, 14, 13, sh)
    c.hline(5, 11, 14, sh)
    c.set(14, 12, sh)

    # Material-colored dark contour silhouette of coin mound (pops on bright sand & wood!)
    mound_spans = {
        6: (4, 8),
        7: (3, 12),
        8: (2, 13),
        9: (2, 13),
        10: (1, 14),
        11: (1, 14),
        12: (2, 13),
    }
    for y, (x0, x1) in mound_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or y == 6:
                c.set(x, y, g1)
            elif x == x1 or y == 12:
                c.set(x, y, g0)
            elif (x + y) % 3 == 0:
                c.set(x, y, g4)
            elif (x * 2 + y) % 4 == 0:
                c.set(x, y, g2)
            else:
                c.set(x, y, g3)

    # Crisp 3/4 stacked coin disks & sparkling doubloon rims on mound
    # Left coin stack (x=3..5, y=7..11)
    c.hline(5, 7, 7, rt6)
    c.hline(3, 4, 8, hi)
    c.hline(3, 4, 9, g2)
    c.hline(2, 3, 10, rt5)
    c.hline(2, 3, 11, g2)

    # Center-front coin stack (x=5..8, y=9..12)
    c.hline(5, 6, 9, hi)
    c.hline(5, 6, 10, g3)
    c.hline(6, 8, 11, hi)
    c.set(8, 11, rt5)
    c.hline(6, 8, 12, g1)

    # Loose emerald & ruby gems gleaming in the coins
    c.set(4, 7, em1)
    c.set(5, 8, em2)
    c.set(9, 10, rub3)
    c.set(10, 10, rub2)
    c.set(10, 11, rub0)

    # Ornate Golden Goblet / Chalice tipped on upper-right of mound (x=8..14, y=2..8)
    # Dark gold outline around chalice bowl so it separates cleanly from background & coins
    c.hline(9, 12, 2, g1)
    c.set(8, 3, g1)
    c.set(9, 3, hi)
    c.set(10, 3, rub1)  # dark wine/ruby interior of 3/4 elliptical cup mouth!
    c.set(11, 3, rub2)
    c.set(12, 3, g4)
    c.set(13, 3, g0)

    c.set(8, 4, g2)
    c.hline(9, 11, 4, hi)  # bright front lip of goblet rim
    c.set(12, 4, g4)
    c.set(13, 4, g0)

    # Chalice bowl with ruby gem & stem tapering down-left into pile
    c.set(8, 5, g1)
    c.set(9, 5, g5)
    c.set(10, 5, rub2)  # ruby cabochon set in goblet
    c.set(11, 5, g3)
    c.set(12, 5, g0)

    c.set(8, 6, g4)
    c.set(9, 6, g3)
    c.set(10, 6, g1)
    # Stem & flared goblet base foot at (6..8, 7..8)
    c.set(7, 7, hi)
    c.set(8, 7, g2)
    c.set(6, 8, rt6)
    c.set(7, 8, g3)
    c.set(8, 8, g0)

    # Rounded bottom contour & stray doubloons scattered naturally on floor
    c.hline(5, 10, 13, g1)
    c.hline(6, 9, 13, g3)
    c.set(7, 13, rt5)
    # Loose stray coin to bottom-right & left
    c.set(12, 13, hi)
    c.set(13, 13, g2)
    c.set(12, 14, sh)
    c.set(13, 14, sh)
    c.set(0, 11, g3)
    c.set(0, 12, sh)

    c.save("pi-gold-pile")


# ---------------------------------------------------------------------------
# 3. pi-hammock (32x16) — Woven rope beach hammock slung between two posts
# ---------------------------------------------------------------------------
def draw_pi_hammock() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w0, w1, w2, w3, w4, w5, w6, w7 = P["cha"]
    rp0, rp1, rp2, rp3, rp4, rp5 = P["straw"]
    yl1, yl2, yl3, yl4, yl5 = (
        P["yellow"][1],
        P["yellow"][2],
        P["yellow"][3],
        P["yellow"][4],
        P["yellow"][5],
    )

    # Ground shadows under posts and detached floating shadow under hammock belly
    c.hline(1, 5, 14, sh)
    c.hline(2, 5, 15, sh)
    c.hline(27, 31, 14, sh)
    c.hline(28, 31, 15, sh)
    c.hline(9, 22, 14, sh)
    c.hline(11, 20, 15, sh)

    # Left & Right weathered driftwood posts (x=1..4 and x=27..30, y=1..14)
    for px0 in (1, 27):
        # 3/4 elliptical wooden top cap (y=1..3)
        c.hline(px0 + 1, px0 + 2, 1, w1)
        c.set(px0, 2, w1)
        c.set(px0 + 1, 2, w7)
        c.set(px0 + 2, 2, w6)
        c.set(px0 + 3, 2, w1)
        c.set(px0, 3, w1)
        c.set(px0 + 1, 3, w6)
        c.set(px0 + 2, 3, w5)
        c.set(px0 + 3, 3, w0)
        # Cylindrical post body (y=4..13)
        for y in range(4, 14):
            c.set(px0, y, w1)
            c.set(px0 + 1, y, w5 if y % 4 != 0 else w4)
            c.set(px0 + 2, y, w3 if y % 3 != 0 else w2)
            c.set(px0 + 3, y, w0)
        # Coiled hemp lashing around post (y=4..6)
        c.hline(px0, px0 + 3, 4, yl1)
        c.set(px0 + 1, 4, yl4)
        c.set(px0 + 2, 4, yl3)
        c.hline(px0, px0 + 3, 5, yl2)
        c.set(px0 + 1, 5, yl5)
        c.set(px0 + 3, 5, yl1)
        c.hline(px0, px0 + 3, 6, w0)
        c.set(px0 + 1, 6, yl3)

    # Fanning clew ropes connecting posts to woven bed (outlined above & below for sand readability!)
    for x, y_top, y_mid, y_bot in [(5, 4, 5, 6), (6, 4, 5, 7), (7, 4, 6, 8)]:
        c.set(x, y_top, rp0)
        c.set(x, y_mid, rp4)
        c.set(x, y_bot, rp1)
        rx = 31 - x
        c.set(rx, y_top, rp0)
        c.set(rx, y_mid, rp3)
        c.set(rx, y_bot, rp0)

    # Deep concave 3/4 woven rope hammock bed (x=8..23, y=4..12)
    for x in range(8, 24):
        # Smooth catenary sag from ends toward center
        if x <= 9 or x >= 22:
            top_y, bot_y = 4, 9
        elif x <= 11 or x >= 20:
            top_y, bot_y = 5, 10
        else:
            top_y, bot_y = 5, 11

        # Material-outlined back rim cord
        c.set(x, top_y, rp0 if x % 2 == 1 else rp1)
        c.set(x, top_y + 1, rp3 if (x + top_y) % 2 == 0 else rp0)

        # Sunken diamond-mesh interior hollow
        for y in range(top_y + 2, bot_y - 1):
            is_cord = ((x + y) % 2 == 0)
            c.set(x, y, rp4 if is_cord else rp1)

        # Sunlit front braided rim + dark material bottom contour
        c.set(x, bot_y - 1, yl5 if x % 2 == 0 else rp4)
        c.set(x, bot_y, rp0)

    # Short knotted fringe tassels along center belly
    for tx in (11, 13, 15, 17, 19):
        c.set(tx, 12, rp2)
        c.set(tx + 1, 12, rp0)

    c.save("pi-hammock")


# ---------------------------------------------------------------------------
# 4. pi-hammock-int (32x16) — Ship-hold canvas hammock with wood spreaders & red blanket
# ---------------------------------------------------------------------------
def draw_pi_hammock_int() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    dw0, dw1, dw2, dw3, dw4, _ = P["darkwood"]
    w0, w1, w2, w3, w4, w5, w6, _ = P["cha"]
    cv0, cv1, cv2, cv3, cv4, cv5, cv6 = P["cream"]
    rd0, rd1, rd2, rd3, rd4, rd5 = P["red"]
    st2, st3, st4, st5 = P["steel"][2], P["steel"][3], P["steel"][4], P["steel"][5]
    rp1, rp3, rp4 = P["yellow"][1], P["yellow"][3], P["yellow"][4]

    # Ship deck contact shadows & suspended under-shadow
    c.hline(1, 5, 14, sh)
    c.hline(1, 5, 15, sh)
    c.hline(27, 31, 14, sh)
    c.hline(27, 31, 15, sh)
    c.hline(8, 23, 14, sh)
    c.hline(10, 21, 15, sh)

    # Left & Right square-chamfered dark oak ship deck stanchions (x=1..4 and x=27..30)
    for px0 in (1, 27):
        # 4px deep 3/4 square post top (y=1..4)
        c.hline(px0, px0 + 3, 1, dw0)
        c.set(px0, 2, dw1)
        c.hline(px0 + 1, px0 + 2, 2, w5)
        c.set(px0 + 3, 2, dw0)
        c.set(px0, 3, dw1)
        c.hline(px0 + 1, px0 + 2, 3, w6)
        c.set(px0 + 3, 3, dw0)
        c.hline(px0, px0 + 3, 4, dw0)
        # Front vertical timber face (y=5..13)
        for y in range(5, 13):
            c.set(px0, y, dw1)
            c.set(px0 + 1, y, dw4)
            c.set(px0 + 2, y, dw3)
            c.set(px0 + 3, y, dw0)
        # Iron deck collar at base
        c.hline(px0, px0 + 3, 13, st2)
        c.set(px0 + 1, 13, st4)
        c.set(px0 + 3, 13, sh)

    # Forged iron ring-bolts & clew cords fanning to wooden spreader bars
    c.set(4, 5, st5)
    c.set(27, 5, st4)
    for cx_l, cx_r in [(5, 26), (6, 25)]:
        c.set(cx_l, 3, rp1)
        c.set(cx_l, 4, rp4)
        c.set(cx_l, 6, rp3)
        c.set(cx_l, 8, rp1)
        c.set(cx_r, 3, rp1)
        c.set(cx_r, 4, rp3)
        c.set(cx_r, 6, rp3)
        c.set(cx_r, 8, rp1)

    # Wooden spreader bars holding canvas wide open in 3/4 view (x=7 and x=24, y=3..9)
    for y in range(3, 10):
        lx = 7 if y <= 6 else 8
        rx = 24 if y <= 6 else 23
        c.set(lx - 1, y, w1)
        c.set(lx, y, w6 if y in (4, 5) else w5)
        c.set(rx, y, w5 if y in (4, 5) else w4)
        c.set(rx + 1, y, w0)
    c.set(7, 2, w1)
    c.set(24, 2, w0)
    c.set(8, 10, w0)
    c.set(23, 10, w0)

    # Broad heavy sailcloth canvas berth with crisp dark contour top & bottom (x=8..23)
    for x in range(8, 24):
        if x <= 9 or x >= 22:
            top_y, bot_y = 3, 10
        elif x <= 11 or x >= 20:
            top_y, bot_y = 4, 11
        else:
            top_y, bot_y = 4, 12

        c.set(x, top_y, cv0)          # crisp outer back hem contour
        c.set(x, top_y + 1, cv2)      # shaded inner back wall of cradle
        for y in range(top_y + 2, bot_y - 2):
            c.set(x, y, cv4 if (x + y) % 4 != 0 else cv3)
        c.set(x, bot_y - 2, cv6 if x < 19 else cv5)  # sunlit rolled front canvas lip
        c.set(x, bot_y - 1, cv3 if x < 18 else cv2)  # front belly curvature
        c.set(x, bot_y, cv0)          # crisp outer bottom contour

    # Rolled crimson wool sailor's bolster pillow on left (x=9..12, y=4..8)
    c.hline(9, 11, 4, rd0)
    c.set(9, 5, rd2)
    c.set(10, 5, rd4)
    c.set(11, 5, rd5)
    c.set(12, 5, rd1)
    c.set(9, 6, rd1)
    c.set(10, 6, rd3)
    c.set(11, 6, rd4)
    c.set(12, 6, rd0)
    c.hline(9, 11, 7, rd1)
    c.set(12, 7, cv2)

    # Folded red naval blanket draped inside center-right of berth (x=13..20, y=5..9)
    c.hline(14, 19, 5, rd1)
    for x in range(13, 21):
        c.set(x, 6, rd4 if x < 18 else rd3)
        c.set(x, 7, rp4 if x % 2 == 0 else rd3)  # gold stripe
        c.set(x, 8, rd3 if x < 18 else rd2)
    c.hline(13, 19, 9, rd0)

    c.save("pi-hammock-int")


# ---------------------------------------------------------------------------
# 5. pi-hanging-herbs (16x16) — Wall peg rail with drying herbs, garlic braid & chilies
# ---------------------------------------------------------------------------
def draw_pi_hanging_herbs() -> None:
    c = Canvas(16, 16)
    sh = P["kuro"][0]
    w0, w1, w3, w4, w6 = P["cha"][0], P["cha"][1], P["cha"][3], P["cha"][4], P["cha"][6]
    hb0, hb1, hb2, hb3, hb4, hb5, _ = P["foliage"]
    ms2, ms3, ms4 = P["moss"][2], P["moss"][3], P["moss"][4]
    cr0, cr1, cr2, cr3, cr4, cr5, cr6 = P["cream"]
    st0, st2, st3, st4 = P["straw"][0], P["straw"][2], P["straw"][3], P["straw"][4]
    rd0, rd1, rd2, rd3, rd4, _ = P["red"]
    or3, or4 = P["orange"][3], P["orange"][4]
    yl3, yl4 = P["yellow"][3], P["yellow"][4]

    # Wooden wall peg rail (x=1..14, y=1..4) with 3/4 top ledge + front face
    c.hline(1, 14, 1, w0)
    c.set(1, 2, w1)
    c.hline(2, 13, 2, w6)  # 3/4 top edge of rail catching upper light
    c.set(14, 2, w0)
    c.set(1, 3, w1)
    c.hline(2, 11, 3, w4)  # front plank face
    c.hline(12, 13, 3, w3)
    c.set(14, 3, w0)
    c.hline(1, 14, 4, w0)
    c.hline(2, 14, 5, sh)  # cast shadow on wall below rail

    # Three wooden pegs & twine ties at x=3, x=8, x=12
    for px in (3, 8, 12):
        c.set(px, 3, yl4)
        c.set(px, 4, yl3)
        c.set(px, 5, st3)

    # 1) Left bundle (x=1..5, y=5..13): Upside-down drying green herbs with dark outer contour
    c.set(3, 5, yl4)
    c.set(2, 6, hb0)
    c.set(3, 6, yl3)
    c.set(4, 6, hb0)
    herb_pixels = [
        (1, 7, hb0), (2, 7, hb4), (3, 7, hb5), (4, 7, hb2), (5, 7, hb0),
        (1, 8, hb1), (2, 8, hb5), (3, 8, ms4), (4, 8, hb3), (5, 8, hb0),
        (1, 9, hb0), (2, 9, hb4), (3, 9, hb3), (4, 9, ms3), (5, 9, hb0),
        (1, 10, hb0), (2, 10, ms4), (3, 10, hb4), (4, 10, hb2), (5, 10, sh),
        (1, 11, hb0), (2, 11, hb3), (3, 11, ms2), (4, 11, hb1),
        (2, 12, hb1), (3, 12, hb3), (4, 12, hb0),
        (2, 13, hb0), (3, 13, sh),
    ]
    for hx, hy, hc in herb_pixels:
        c.set(hx, hy, hc)

    # 2) Center strand (x=6..10, y=5..14): Plump braided white garlic bulbs with crisp cr0 contour
    c.set(8, 5, st4)
    c.set(7, 6, st0)
    c.set(8, 6, st4)
    c.set(9, 6, st2)
    # Outline back/sides of garlic braid first so bright white bulbs pop on light walls
    for gy in range(7, 14):
        c.set(6, gy, cr0)
        c.set(10, gy, sh if gy >= 8 else cr0)
    c.hline(7, 9, 14, cr0)
    c.set(8, 15, sh)

    garlic_bulbs = [
        (7, 7, cr6, cr5, cr4, cr2),
        (8, 8, cr6, cr4, cr3, cr1),
        (7, 9, cr6, cr5, cr4, cr2),
        (8, 10, cr6, cr5, cr4, cr1),
        (7, 12, cr5, cr4, cr3, cr1),
    ]
    for gx, gy, c_tl, c_tr, c_bl, c_br in garlic_bulbs:
        c.set(gx, gy, c_tl)
        c.set(gx + 1, gy, c_tr)
        c.set(gx, gy + 1, c_bl)
        c.set(gx + 1, gy + 1, c_br)

    # 3) Right bundle (x=11..15, y=5..13): Dried crimson chili peppers with dark rd0 contour
    c.set(12, 5, yl4)
    c.set(11, 6, hb0)
    c.set(12, 6, hb3)
    c.set(13, 6, hb1)
    chili_pixels = [
        (11, 7, rd1), (12, 7, rd4), (13, 7, or4), (14, 7, rd0),
        (11, 8, rd0), (12, 8, or4), (13, 8, rd3), (14, 8, rd0),
        (11, 9, rd1), (12, 9, rd4), (13, 9, or3), (14, 9, rd0),
        (11, 10, rd0), (12, 10, rd3), (13, 10, rd4), (14, 10, rd0),
        (11, 11, rd0), (12, 11, or4), (13, 11, rd2), (14, 11, sh),
        (12, 12, rd2), (13, 12, rd0),
        (12, 13, rd0), (13, 13, sh),
    ]
    for cx, cy, cc in chili_pixels:
        c.set(cx, cy, cc)

    c.save("pi-hanging-herbs")


# ---------------------------------------------------------------------------
# 6. pi-idol-pedestal (16x32) — Sculpted golden tiki idol with glowing ruby eyes on stone pedestal
# ---------------------------------------------------------------------------
def draw_pi_idol_pedestal() -> None:
    c = Canvas(16, 32)
    sh = P["kuro"][0]
    st0, st1, st2, st3, st4, st5, _ = P["stone"]
    ms1, ms2, ms3 = P["moss"][1], P["moss"][2], P["moss"][3]
    g0, g1, g2, g3, g4, g5 = P["orange"]
    hi = P["yellow"][5]
    rt5, rt6 = P["rooftile"][5], P["rooftile"][6]
    dw0 = P["darkwood"][0]
    rb0, rb2, rb4 = P["red"][0], P["red"][3], P["red"][5]
    pk5 = P["pink"][5]

    # Ground contact shadow beneath stone pedestal
    c.hline(2, 14, 30, sh)
    c.hline(3, 14, 29, sh)
    c.set(14, 28, sh)

    # --- Carved Temple Stone Pedestal (y=15..29) ---
    # 5px deep 3/4 stone platform top (x=2..13, y=15..19)
    c.hline(3, 12, 15, st0)
    for y in range(16, 19):
        c.set(2, y, st1)
        for x in range(3, 13):
            col = st4 if x < 10 else st3
            if y == 16 and x < 8:
                col = st5
            c.set(x, y, col)
        c.set(13, y, st0)
    # Front bevel edge & cornice overhang (y=19..21)
    c.set(2, 19, st1)
    c.hline(3, 10, 19, st5)
    c.hline(11, 12, 19, st4)
    c.set(13, 19, st0)
    c.set(2, 20, st0)
    c.hline(3, 12, 20, st2)
    c.set(13, 20, st0)
    c.hline(3, 12, 21, st0)

    # Recessed carved stone shaft (x=3..12, y=22..26) with glyph & moss
    for y in range(22, 27):
        c.set(3, y, st1)
        c.set(4, y, st4)
        for x in range(5, 11):
            c.set(x, y, st2 if x >= 8 else st3)
        c.set(11, y, st2)
        c.set(12, y, st0)
    c.hline(5, 10, 22, st1)
    c.set(6, 23, st1)
    c.set(9, 23, st1)
    c.set(7, 24, st5)
    c.set(8, 24, st1)
    c.set(6, 25, st4)
    c.set(9, 25, st1)

    # Cave moss accents
    c.set(3, 18, ms2)
    c.set(4, 19, ms3)
    c.set(4, 20, ms2)
    c.set(11, 25, ms2)
    c.set(10, 26, ms1)
    c.set(11, 26, ms2)

    # Wider stepped stone base plinth (x=2..13, y=27..29)
    c.set(2, 27, st1)
    c.hline(3, 10, 27, st5)
    c.hline(11, 12, 27, st3)
    c.set(13, 27, st0)
    c.set(2, 28, st0)
    c.hline(3, 9, 28, st3)
    c.hline(10, 11, 28, ms2)
    c.set(12, 28, st1)
    c.set(13, 28, st0)
    c.hline(2, 13, 29, st0)

    # Cast shadow of golden idol on stone pedestal top
    c.hline(4, 12, 17, st2)
    c.hline(5, 12, 18, st2)

    # --- Sculpted Solid-Gold Tiki Idol (non-boxy silhouette: flared crown, waist indent, squat arms!) ---
    # 3/4 Flared Sun/Feather Headdress Top (y=1..5)
    c.hline(5, 10, 1, g1)
    c.set(3, 2, g1)
    c.set(4, 2, g4)
    c.hline(5, 8, 2, rt6)  # 3/4 top plane of crown
    c.hline(9, 10, 2, g4)
    c.set(11, 2, g2)
    c.set(12, 2, g0)

    # Flared side plumes at x=2..13 on y=3..4!
    c.set(2, 3, g1)
    c.set(3, 3, hi)
    c.set(4, 3, g4)
    c.set(5, 3, hi)
    c.set(6, 3, g5)
    c.set(7, 3, hi)
    c.set(8, 3, g5)
    c.set(9, 3, g4)
    c.set(10, 3, g3)
    c.set(11, 3, g4)
    c.set(12, 3, g2)
    c.set(13, 3, g0)

    c.set(2, 4, g0)
    c.set(3, 4, g4)
    c.hline(4, 9, 4, hi)  # bright front brow ridge of crown
    c.hline(10, 11, 4, g4)
    c.set(12, 4, g1)
    c.set(13, 4, g0)

    # Deep carved brow shadow overhang (y=5, x=4..11) — frames the glowing ruby eyes!
    c.set(3, 5, g1)
    c.set(4, 5, g3)
    c.hline(5, 10, 5, dw0)
    c.set(11, 5, g2)
    c.set(12, 5, g0)

    # Fierce Tiki Face with High-Contrast Crimson Ruby Eyes in Dark Sockets (y=6..8)
    # Big carved ear spools sticking out at x=2 and x=13 (y=6..7)
    c.set(2, 6, g2)
    c.set(3, 6, hi)
    c.set(4, 6, rb0)
    c.set(5, 6, pk5)  # Left Ruby pinpoint gleam!
    c.set(6, 6, rb2)
    c.set(7, 6, g5)   # Golden nose bridge
    c.set(8, 6, g3)
    c.set(9, 6, pk5)  # Right Ruby pinpoint gleam!
    c.set(10, 6, rb2)
    c.set(11, 6, rb0)
    c.set(12, 6, g3)
    c.set(13, 6, g0)

    c.set(2, 7, g0)
    c.set(3, 7, g3)
    c.set(4, 7, rb0)
    c.set(5, 7, rb4)  # Left Ruby lower facet
    c.set(6, 7, rb0)
    c.set(7, 7, hi)   # Broad tiki nose tip
    c.set(8, 7, g4)
    c.set(9, 7, rb4)  # Right Ruby lower facet
    c.set(10, 7, rb0)
    c.set(11, 7, g2)
    c.set(12, 7, g1)
    c.set(13, 7, g0)

    # Cheekbones & wide snarling tiki mouth (y=8..10, x=4..11)
    c.set(4, 8, g2)
    c.set(5, 8, hi)
    c.set(6, 8, g4)
    c.set(7, 8, g5)
    c.set(8, 8, g3)
    c.set(9, 8, g4)
    c.set(10, 8, g2)
    c.set(11, 8, g0)

    c.set(4, 9, g1)
    c.set(5, 9, dw0)
    c.set(6, 9, hi)   # left golden fang
    c.set(7, 9, dw0)
    c.set(8, 9, dw0)
    c.set(9, 9, rt5)  # right golden fang
    c.set(10, 9, dw0)
    c.set(11, 9, g0)

    # Narrowed chin / neck indent at y=10..11 (x=5..10 — breaks vertical boxiness!)
    c.set(5, 10, g2)
    c.hline(6, 8, 10, g4)
    c.set(9, 10, g3)
    c.set(10, 10, g0)

    c.set(5, 11, g1)
    c.hline(6, 9, 11, g2)
    c.set(10, 11, g0)

    # Wider Squat Shoulders, Folded Arms & Knees (x=3..12, y=12..16)
    c.set(3, 12, g1)
    c.set(4, 12, hi)
    c.set(5, 12, g5)
    c.set(6, 12, g4)
    c.set(7, 12, rb0)
    c.set(8, 12, rb0)
    c.set(9, 12, g4)
    c.set(10, 12, g3)
    c.set(11, 12, g2)
    c.set(12, 12, g0)

    for y in (13, 14):
        c.set(3, y, g1)
        c.set(4, y, g5 if y == 13 else g4)
        c.set(5, y, g4)
        c.set(6, y, g2)
        c.set(7, y, rb4 if y == 13 else g4)  # ruby chest talisman
        c.set(8, y, rb2 if y == 13 else g3)
        c.set(9, y, g2)
        c.set(10, y, g3)
        c.set(11, y, g1)
        c.set(12, y, g0)

    # Squat feet resting on stone slab (y=15..16)
    c.set(3, 15, g0)
    c.set(4, 15, g4)
    c.set(5, 15, hi)
    c.set(6, 15, g3)
    c.set(7, 15, g1)
    c.set(8, 15, g1)
    c.set(9, 15, g4)
    c.set(10, 15, g3)
    c.set(11, 15, g1)
    c.set(12, 15, g0)

    c.hline(4, 6, 16, g1)
    c.hline(9, 11, 16, g0)

    c.save("pi-idol-pedestal")


# ---------------------------------------------------------------------------
# 7. pi-keg-powder (16x16) — Black powder keg with 3/4 elliptical lid, fuse & red band
# ---------------------------------------------------------------------------
def draw_pi_keg_powder() -> None:
    c = Canvas(16, 16)
    sh = P["kuro"][0]
    dw0, dw1, dw2, dw3, dw4, dw5 = P["darkwood"]
    k1, k2, k3 = P["kuro"][1], P["kuro"][2], P["kuro"][3]
    st1, st2, st3, st4, st5 = (
        P["steel"][1],
        P["steel"][2],
        P["steel"][3],
        P["steel"][4],
        P["steel"][5],
    )
    rd0, rd1, rd2, rd3, rd4, _ = P["red"]
    rp0, rp3, rp4, rp5 = (
        P["straw"][0],
        P["yellow"][3],
        P["yellow"][4],
        P["yellow"][5],
    )
    sp0, sp1, sp2 = P["orange"][1], P["orange"][4], P["orange"][5]

    # Ground contact shadow
    c.hline(4, 13, 14, sh)
    c.hline(5, 12, 15, sh)
    c.set(14, 13, sh)

    # 3/4 Elliptical Keg Top Lid (y=2..6, 5px tall ellipse)
    c.hline(5, 10, 2, dw0)
    c.set(4, 3, dw0)
    c.hline(5, 10, 3, dw3)
    c.set(6, 3, dw4)
    c.set(11, 3, dw0)

    c.set(3, 4, dw0)
    c.set(4, 4, dw4)
    c.set(5, 4, dw5)
    c.set(6, 4, dw4)
    c.set(7, 4, dw4)
    c.set(8, 4, dw3)
    c.set(9, 4, P["cha"][5])  # Wooden fuse bung plug
    c.set(10, 4, dw2)
    c.set(11, 4, dw3)
    c.set(12, 4, dw0)

    c.set(3, 5, dw0)
    c.hline(4, 8, 5, dw4)
    c.hline(9, 10, 5, dw3)
    c.set(11, 5, dw2)
    c.set(12, 5, dw0)

    c.set(4, 6, dw1)
    c.hline(5, 8, 6, dw5)
    c.hline(9, 10, 6, dw4)
    c.set(11, 6, dw1)

    # Squat Pitch-Charred Keg Belly (y=7..13)
    for y in range(7, 14):
        wide = 8 <= y <= 11
        x0, x1 = (2, 13) if wide else (3, 12)
        for x in range(x0, x1 + 1):
            if x == x0:
                col = dw0
            elif x == x1:
                col = sh
            elif x <= 5:
                col = k3 if x == 4 else k2
            elif x == 6:
                col = dw1
            elif x <= 9:
                col = k2 if x == 7 else k1
            elif x == 10:
                col = dw0
            else:
                col = k1
            c.set(x, y, col)

    # Upper & Lower riveted iron hoops (y=7 and y=12)
    for hy in (7, 12):
        c.set(3, hy, st1)
        c.set(4, hy, st4)
        c.set(5, hy, st5)
        c.set(6, hy, st3)
        c.set(7, hy, st4)
        c.set(8, hy, st3)
        c.set(9, hy, st2)
        c.set(10, hy, st2)
        c.set(11, hy, st1)
        c.set(12, hy, sh)

    # Iconic Painted Crimson Danger Band around belly (y=9..10)
    for hy in (9, 10):
        c.set(2, hy, rd0)
        c.set(3, hy, rd2)
        c.set(4, hy, rd4 if hy == 9 else rd3)
        c.set(5, hy, rd4)
        c.set(6, hy, rd2)
        c.set(7, hy, rd3)
        c.set(8, hy, rd3 if hy == 9 else rd2)
        c.set(9, hy, rd2)
        c.set(10, hy, rd1)
        c.set(11, hy, rd1)
        c.set(12, hy, rd0)
        c.set(13, hy, sh)

    # Pale hazard diamond mark on front center of red band
    c.set(7, 9, P["cream"][5])
    c.set(8, 9, P["cream"][4])
    c.set(7, 10, P["cream"][3])

    c.set(3, 13, sh)
    c.hline(4, 10, 13, dw0)
    c.hline(11, 12, 13, sh)

    # Material-outlined braided hemp fuse curling from bung (9,4) with live spark!
    c.hline(11, 12, 1, rp0)
    c.set(10, 2, rp0)
    c.set(13, 2, rp0)
    c.set(10, 3, rp4)
    c.set(11, 2, rp5)
    c.set(12, 2, rp4)
    c.set(13, 3, rp3)
    c.set(12, 3, rp0)
    # Glowing ember spark at fuse tip (x=13..14, y=4..5)
    c.set(14, 3, sp0)
    c.set(14, 4, rp5)
    c.set(13, 4, sp2)
    c.set(14, 5, sp1)
    c.set(15, 4, rd3)

    c.save("pi-keg-powder")


# ---------------------------------------------------------------------------
# 8. pi-keg-stand (32x32) — Tavern keg rack with mugs/bottle on top, 2 horizontal kegs & drip pans
# ---------------------------------------------------------------------------
def draw_pi_keg_stand() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][0]
    w0, w1, w2, w3, w4, w5, w6, w7 = P["cha"]
    dw0, dw2 = P["darkwood"][0], P["darkwood"][2]
    st1, st2, st3, st4, st5 = (
        P["steel"][1],
        P["steel"][2],
        P["steel"][3],
        P["steel"][4],
        P["steel"][5],
    )
    gd1, gd2, gd3, gd4, gd5 = (
        P["orange"][1],
        P["orange"][2],
        P["orange"][4],
        P["orange"][5],
        P["yellow"][5],
    )
    fm1, fm4, fm5, fm6 = P["cream"][1], P["cream"][4], P["cream"][5], P["cream"][6]
    bt0, bt1, bt2, bt3, bt4, bt5 = (
        P["foliage"][0],
        P["foliage"][1],
        P["foliage"][2],
        P["foliage"][3],
        P["foliage"][4],
        P["foliage"][6],
    )

    # Ground contact shadow under rack legs & drip pans
    c.hline(2, 30, 29, sh)
    c.hline(3, 30, 30, sh)
    c.hline(6, 28, 28, sh)

    # Dark back recessed shadow inside rack cavity (x=4..27, y=13..27)
    c.fill(4, 13, 27, 27, dw0)

    # Heavy timber vertical frame uprights (left x=2..4, center divider x=15..16, right x=27..29)
    for lx in (2, 27):
        for y in range(13, 30):
            c.set(lx, y, w0 if lx == 27 else w1)
            c.set(lx + 1, y, w4 if lx == 2 else w3)
            c.set(lx + 2, y, w2 if lx == 2 else w0)
    for y in range(14, 27):
        c.set(15, y, w3)
        c.set(16, y, w1)

    # Lower horizontal cradle stretcher beam (y=23..25)
    c.hline(4, 27, 23, w4)
    c.hline(4, 27, 24, w2)
    c.hline(4, 27, 25, w0)

    # --- Deep 3/4 Wooden Top Shelf (x=2..29, y=6..13) ---
    c.hline(2, 29, 6, w1)
    for y in range(7, 11):
        c.set(2, y, w1)
        for x in range(3, 29):
            col = w5 if y != 9 else w4
            if x < 10 and y < 9:
                col = w6
            if x > 23:
                col = w4 if y != 9 else w3
            c.set(x, y, col)
        c.set(29, y, w0)
    c.set(2, 11, w1)
    c.hline(3, 24, 11, w7)
    c.hline(25, 28, 11, w6)
    c.set(29, 11, w0)
    c.set(2, 12, w0)
    c.hline(3, 25, 12, w3)
    c.hline(26, 28, 12, w2)
    c.set(29, 12, w0)
    c.hline(3, 28, 13, dw0)

    # --- Props on Top Shelf (2 Frothy Ale Mugs + Green Rum Bottle + Brass Cup) ---
    c.hline(6, 16, 10, w3)
    c.hline(21, 28, 9, w3)

    # Mug 1 (wooden/iron tankard with outlined frothy foam cap, x=4..9, y=2..9)
    c.hline(6, 8, 2, fm1)
    c.set(5, 3, fm1)
    c.hline(6, 8, 3, fm6)
    c.set(9, 3, fm1)
    c.set(5, 4, fm4)
    c.hline(6, 7, 4, fm6)
    c.set(8, 4, fm5)
    c.set(9, 4, w1)
    for y in range(5, 10):
        c.set(5, y, w1)
        c.set(6, y, w5 if y != 7 else st4)
        c.set(7, y, w4 if y != 7 else st3)
        c.set(8, y, w2 if y != 7 else st2)
        c.set(9, y, w0)
    c.set(4, 6, w2)  # handle
    c.set(4, 7, w3)
    c.set(4, 8, w1)

    # Mug 2 (pewter tankard slightly forward-right, x=11..16, y=3..10)
    c.hline(12, 14, 3, fm1)
    c.set(11, 4, fm1)
    c.hline(12, 14, 4, fm6)
    c.set(15, 4, st1)
    c.set(11, 5, fm4)
    c.hline(12, 13, 5, fm5)
    c.set(14, 5, fm4)
    c.set(15, 5, st1)
    for y in range(6, 10):
        c.set(11, y, st1)
        c.set(12, y, st5)
        c.set(13, y, st4)
        c.set(14, y, st3)
        c.set(15, y, st1)
    c.set(16, 7, st3)  # handle
    c.set(16, 8, st1)

    # Tall green glass rum bottle (x=21..24, y=1..9) with dark glass/wood contour
    c.hline(22, 23, 0, w1)
    c.set(22, 1, w6)  # cork
    c.set(23, 1, w3)
    c.set(22, 2, bt4)
    c.set(23, 2, bt1)
    c.set(21, 3, bt0)
    c.set(22, 3, bt3)
    c.set(23, 3, bt2)
    c.set(24, 3, bt0)
    for y in range(4, 10):
        c.set(21, y, bt1)
        c.set(22, y, bt5 if y == 5 else bt4)
        c.set(23, y, bt3)
        c.set(24, y, bt0)
    c.set(22, 6, fm5)
    c.set(23, 6, fm4)
    c.set(22, 7, P["red"][3])
    c.set(23, 7, fm4)

    # Small brass shot cup on right (x=26..27, y=7..9)
    c.set(26, 6, gd1)
    c.set(27, 6, gd1)
    c.set(26, 7, gd5)
    c.set(27, 7, gd3)
    c.set(26, 8, gd4)
    c.set(27, 8, gd1)

    # --- Two Horizontal Ale Kegs Lying in 3/4 Rack (left kx0=5, right kx0=17) ---
    for kx0 in (5, 17):
        # Clear 3/4 receding cylindrical barrel top behind the circular front head (y=13..16)
        c.hline(kx0 + 2, kx0 + 7, 13, st2)   # rear iron hoop deep under shelf
        c.hline(kx0 + 1, kx0 + 8, 14, w4)    # lit wooden stave top receding back
        c.hline(kx0 + 2, kx0 + 6, 14, w5)
        c.hline(kx0 + 1, kx0 + 8, 15, w5)    # mid stave top
        c.hline(kx0 + 2, kx0 + 5, 15, w6)
        c.hline(kx0 + 1, kx0 + 8, 16, st4)   # front iron hoop crowning the barrel!
        c.hline(kx0 + 6, kx0 + 8, 16, st2)

        # Circular front barrel head (10px wide x 7px tall: x=kx0..kx0+9, y=17..23)
        head_spans = {
            17: (kx0 + 2, kx0 + 7),
            18: (kx0 + 1, kx0 + 8),
            19: (kx0, kx0 + 9),
            20: (kx0, kx0 + 9),
            21: (kx0, kx0 + 9),
            22: (kx0 + 1, kx0 + 8),
            23: (kx0 + 2, kx0 + 7),
        }
        for y, (hx0, hx1) in head_spans.items():
            for x in range(hx0, hx1 + 1):
                is_rim = (
                    x == hx0
                    or x == hx1
                    or y == 17
                    or y == 23
                    or (y in (18, 22) and (x == hx0 + 1 or x == hx1 - 1))
                )
                if is_rim:
                    if y <= 18 and x <= kx0 + 6:
                        c.set(x, y, w6)
                    elif x >= kx0 + 7 or y == 23:
                        c.set(x, y, w1)
                    else:
                        c.set(x, y, w4)
                else:
                    if y == 18 or x == hx0 + 1:
                        c.set(x, y, w2)
                    elif y == 20:
                        c.set(x, y, w2)
                    elif x <= kx0 + 5:
                        c.set(x, y, w4)
                    else:
                        c.set(x, y, w3)

        # Gleaming brass spigot tap protruding from lower center of barrel head
        tx = kx0 + 4
        c.set(tx, 20, gd2)
        c.set(tx + 1, 20, gd3)
        c.set(tx, 21, gd5)
        c.set(tx + 1, 21, gd4)
        c.set(tx, 22, gd4)
        c.set(tx, 23, gd3)
        c.set(tx, 25, P["rooftile"][5])  # amber ale droplet

        # Shallow 3/4 wooden/copper drip pan on floor underneath each spigot (y=25..29)
        px0 = kx0 + 1
        c.hline(px0 + 1, px0 + 6, 25, w3)
        c.set(px0, 26, w2)
        c.hline(px0 + 1, px0 + 6, 26, dw2)
        c.set(px0 + 3, 26, gd3)
        c.set(px0 + 7, 26, w1)
        c.set(px0, 27, w1)
        c.hline(px0 + 1, px0 + 5, 27, w5)
        c.set(px0 + 6, 27, w4)
        c.set(px0 + 7, 27, w0)
        c.set(px0 + 1, 28, gd2)
        c.hline(px0 + 2, px0 + 5, 28, gd3)
        c.set(px0 + 6, 28, w1)

    c.save("pi-keg-stand")


# ---------------------------------------------------------------------------
# 9. pi-ladder-hatch (16x16) — Open raised ship-deck hatch with protruding ladder rails & rope ring
# ---------------------------------------------------------------------------
def draw_pi_ladder_hatch() -> None:
    c = Canvas(16, 16)
    sh = P["kuro"][0]
    ab0 = P["darkwood"][0]
    ab1 = P["ink"][0]
    w0, w1, w2, w3, w4, w5, w6, w7 = P["cha"]
    dw1, dw2 = P["darkwood"][1], P["darkwood"][2]
    st1, st3, st4, st5 = P["steel"][1], P["steel"][3], P["steel"][4], P["steel"][5]
    rp2, rp4 = P["yellow"][2], P["yellow"][4]

    # Ground contact shadow around raised deck coaming & iron cleats
    c.hline(2, 14, 15, sh)
    c.vline(15, 4, 14, sh)

    # Outer raised timber coaming border (x=2..13, y=2..14) + protruding iron hinge straps at x=1 & x=14!
    c.hline(2, 13, 2, w1)
    c.set(2, 3, w1)
    c.hline(3, 12, 3, w6)  # back top rail
    c.set(13, 3, w1)

    # Protruding forged-iron deck mounting cleats / hinges on left & right (breaks plain square!)
    for hy in (4, 11):
        c.set(1, hy, st4)
        c.set(1, hy + 1, st1)
        c.set(14, hy, st3)
        c.set(14, hy + 1, sh)

    # Inner vertical back wall of coaming descending into hold (y=4..5)
    c.hline(4, 11, 4, w3)
    c.hline(4, 11, 5, w1)

    # Left & right coaming top rails (y=4..11)
    for y in range(4, 12):
        c.set(2, y, w1)
        c.set(3, y, w5 if y < 9 else w6)
        c.set(4, y, w2)
        c.set(11, y, dw1)
        c.set(12, y, w4 if y < 9 else w5)
        c.set(13, y, w0)

    # Pitch-dark cargo hold abyss inside opening (x=4..11, y=5..10)
    for y in range(5, 11):
        for x in range(4, 12):
            c.set(x, y, sh if y >= 8 or x >= 9 else ab0)
    c.set(4, 5, ab1)
    c.set(4, 6, ab1)

    # Companionway wooden ladder whose curved handhold rails poke UP out of the hatch (y=0..10)!
    # Top protruding ladder handhold tips (x=5 and x=10, y=0..2)
    c.set(5, 0, w1)
    c.set(10, 0, w1)
    c.set(4, 1, w1)
    c.set(5, 1, w7)
    c.set(6, 1, w1)
    c.set(9, 1, w1)
    c.set(10, 1, w6)
    c.set(11, 1, w0)
    c.set(5, 2, w7)
    c.set(6, 2, w2)
    c.set(10, 2, w6)
    c.set(11, 2, w0)

    # Ladder rails descending steeply into the dark hold (y=3..10)
    ladder_rails = [
        (3, w7, w6),
        (4, w6, w5),
        (5, w6, w4),
        (6, w5, w4),
        (7, w4, w3),
        (8, w3, w2),
        (9, w2, dw2),
        (10, dw2, dw1),
    ]
    for ly, lc_left, lc_right in ladder_rails:
        c.set(5, ly, lc_left)
        c.set(10, ly, lc_right)

    # Horizontal ladder rungs stepping deeper into darkness (y=3, y=5, y=7, y=9)
    c.hline(6, 9, 3, w7)
    c.hline(6, 9, 5, w5)
    c.set(9, 5, w4)
    c.hline(6, 9, 7, w4)
    c.set(9, 7, w3)
    c.hline(6, 9, 9, w2)
    c.set(9, 9, dw2)

    # Front raised coaming beam (3/4 top surface y=11..12 + front vertical face y=13..14)
    c.set(2, 11, w1)
    c.hline(3, 12, 11, w7)
    c.set(13, 11, w0)

    c.set(2, 12, w1)
    c.hline(3, 10, 12, w5)
    c.hline(11, 12, 12, w4)
    c.set(13, 12, w0)

    c.set(2, 13, w0)
    c.hline(3, 10, 13, w3)
    c.hline(11, 12, 13, w2)
    c.set(13, 13, w0)
    c.hline(2, 13, 14, w0)

    # Iron corner brackets + mooring ring/rope tail at front-left corner
    for bx, by in [(3, 3), (12, 3), (3, 12), (12, 12)]:
        c.set(bx, by, st5 if bx == 3 else st3)
    c.set(4, 13, rp4)
    c.set(4, 14, rp2)
    c.set(5, 14, rp2)

    c.save("pi-ladder-hatch")


# ---------------------------------------------------------------------------
# 10. pi-lantern-post (16x32) — Harbor wrought-iron brazier post with blazing fire bowl
# ---------------------------------------------------------------------------
def draw_pi_lantern_post() -> None:
    c = Canvas(16, 32)
    sh = P["kuro"][0]
    ir0, ir1, ir2, ir3, ir4, ir5, ir6 = P["steel"]
    rs1, rs2 = P["brick"][2], P["brick"][3]
    rd0, rd2, rd3 = P["red"][0], P["red"][2], P["red"][3]
    or2, or3, or4, or5 = (
        P["orange"][2],
        P["orange"][3],
        P["orange"][4],
        P["orange"][5],
    )
    fl_hi = P["yellow"][5]
    rt6 = P["rooftile"][6]

    # Ground contact shadow beneath iron pedestal
    c.hline(3, 13, 29, sh)
    c.hline(4, 14, 30, sh)
    c.set(14, 29, sh)

    # --- Heavy Cast-Iron Harbor Base (y=24..29) ---
    c.hline(6, 9, 24, ir4)
    c.set(5, 25, ir1)
    c.set(6, 25, ir5)
    c.set(7, 25, ir4)
    c.set(8, 25, ir3)
    c.set(9, 25, ir2)
    c.set(10, 25, ir0)

    c.set(4, 26, ir1)
    c.hline(5, 7, 26, ir4)
    c.set(8, 26, rs2)
    c.set(9, 26, ir2)
    c.set(10, 26, ir1)
    c.set(11, 26, ir0)

    c.set(3, 27, ir2)
    c.hline(4, 7, 27, ir5)
    c.hline(8, 10, 27, ir3)
    c.set(11, 27, ir1)
    c.set(12, 27, ir0)

    c.set(2, 28, ir1)
    c.set(3, 28, ir4)
    c.hline(4, 6, 28, ir2)
    c.set(7, 28, ir4)
    c.set(8, 28, ir2)
    c.hline(9, 11, 28, ir1)
    c.set(12, 28, ir2)
    c.set(13, 28, ir0)
    c.hline(3, 12, 29, ir0)

    # --- Cylindrical Forged Iron Post (x=6..9, y=14..23) ---
    for y in range(14, 24):
        c.set(6, y, ir1)
        c.set(7, y, ir5 if y >= 16 else or4)  # top of shaft glows with warm firelight!
        c.set(8, y, ir3 if y != 21 else rs1)
        c.set(9, y, ir0)
    # Decorative forged collar ring at y=19
    c.set(5, 19, ir1)
    c.set(6, 19, ir5)
    c.set(7, 19, ir6)
    c.set(8, 19, ir4)
    c.set(9, 19, ir2)
    c.set(10, 19, ir0)

    # Curved wrought-iron scroll brackets cradling the fire basket (y=12..15)
    c.set(4, 12, ir4)
    c.set(4, 13, ir4)
    c.set(5, 14, or3)  # warm under-glow
    c.set(5, 15, ir2)
    c.set(11, 12, ir2)
    c.set(11, 13, ir1)
    c.set(10, 14, ir2)
    c.set(10, 15, ir0)

    # --- Wide Open 3/4 Wrought-Iron Fire Brazier Basket (x=2..13, y=6..13) ---
    c.hline(5, 10, 13, ir0)
    c.set(6, 13, ir2)
    c.set(7, 13, or2)

    c.set(4, 12, ir1)
    c.set(5, 12, ir4)
    c.set(6, 12, or3)
    c.set(7, 12, ir3)
    c.set(8, 12, or2)
    c.set(9, 12, ir2)
    c.set(10, 12, ir1)
    c.set(11, 12, ir0)

    c.set(3, 11, ir1)
    c.set(4, 11, ir4)
    c.set(5, 11, or4)
    c.set(6, 11, ir4)
    c.set(7, 11, or4)
    c.set(8, 11, ir3)
    c.set(9, 11, or3)
    c.set(10, 11, ir2)
    c.set(11, 11, rd2)
    c.set(12, 11, ir0)

    # 3/4 Elliptical Open Brazier Rim & Bed of Glowing Coals (y=6..10)
    c.hline(4, 11, 6, ir1)
    c.set(2, 7, ir1)
    c.set(3, 7, ir4)
    c.hline(4, 11, 7, rd2)
    c.set(12, 7, ir2)
    c.set(13, 7, ir0)

    c.set(1, 8, ir1)  # forged iron side handle/horn left
    c.set(2, 8, ir4)
    c.set(3, 8, or3)
    c.set(4, 8, or4)
    c.set(5, 8, or5)
    c.set(6, 8, fl_hi)
    c.set(7, 8, or5)
    c.set(8, 8, or4)
    c.set(9, 8, or5)
    c.set(10, 8, or3)
    c.set(11, 8, rd3)
    c.set(12, 8, ir3)
    c.set(13, 8, ir1)
    c.set(14, 8, ir0)  # forged iron side handle/horn right

    # Crisp front iron lip & rivets at y=9..10 framing the open coal bed from 3/4 above!
    c.set(2, 9, ir1)
    c.set(3, 9, ir5)
    c.set(4, 9, rd3)
    c.set(5, 9, or4)
    c.set(6, 9, or5)
    c.set(7, 9, ir2)  # front iron prong tooth!
    c.set(8, 9, or4)
    c.set(9, 9, rd3)
    c.set(10, 9, rd2)
    c.set(11, 9, ir4)
    c.set(12, 9, ir2)
    c.set(13, 9, ir0)

    c.set(3, 10, ir1)
    c.set(4, 10, ir5)
    c.set(5, 10, ir6)
    c.set(6, 10, ir4)
    c.set(7, 10, ir5)
    c.set(8, 10, ir4)
    c.set(9, 10, ir3)
    c.set(10, 10, ir3)
    c.set(11, 10, ir2)
    c.set(12, 10, ir0)

    # --- Dancing Harbor Beacon Flames Rising Above the Bowl (outlined in dark crimson/amber for light sky/floor readability) ---
    flame_pixels = [
        (4, 7, or3), (5, 7, or5), (6, 7, fl_hi), (7, 7, fl_hi),
        (8, 7, or5), (9, 7, rt6), (10, 7, or4), (11, 7, rd2),
        (4, 6, rd2), (5, 6, or4), (6, 6, rt6), (7, 6, fl_hi),
        (8, 6, fl_hi), (9, 6, or5), (10, 6, or3), (11, 6, rd0),
        (4, 5, rd0), (5, 5, or3), (6, 5, or5), (7, 5, fl_hi),
        (8, 5, rt6), (9, 5, or4), (10, 5, rd2),
        (5, 4, rd2), (6, 4, or4), (7, 4, rt6), (8, 4, or5), (9, 4, rd3), (10, 4, rd0),
        (5, 3, rd0), (6, 3, or3), (7, 3, or5), (8, 3, or4), (9, 3, rd0), (10, 3, or3),
        (6, 2, rd2), (7, 2, or4), (8, 2, rd2), (10, 2, rd2),
        (7, 1, rd3), (5, 1, or4),
    ]
    for fx, fy, fc in flame_pixels:
        c.set(fx, fy, fc)

    c.save("pi-lantern-post")


def main() -> None:
    draw_pi_globe()
    draw_pi_gold_pile()
    draw_pi_hammock()
    draw_pi_hammock_int()
    draw_pi_hanging_herbs()
    draw_pi_idol_pedestal()
    draw_pi_keg_powder()
    draw_pi_keg_stand()
    draw_pi_ladder_hatch()
    draw_pi_lantern_post()
    print(f"Generated 10 bespoke sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
