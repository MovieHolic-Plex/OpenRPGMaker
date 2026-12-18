#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J13 Ramen, Izakaya, Sushi, Yakitori & Okonomiyaki — Batch j13_b07
(패밀리레스토랑·말차카페·도시락가게 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned famires booths, drink/salad bars, registers, cafes, bento & melonpan windows!)
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B physical depth rules)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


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
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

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

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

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
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                is_corner = (x in (x1, x2)) and (y in (y1, y2))
                if is_corner:
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque 1- or 2-tier stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = False,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


# ==============================================================================
# 1. jp-j13-famires-booth-rd (64x32, 4x2, Class B)
# Classic Japanese family-restaurant (famires) bright red-vinyl diner booth
# facing a light-wood table with hamburg steak plates, water glasses and
# push-button call bell. NO people!
# ==============================================================================
def gen_famires_booth_rd() -> None:
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    ch = P["cha"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    pv = P["pavement"]

    # 1. Ground contact shadows under left booth, central table, and right booth
    c.shadow_rect(2, 27, 14, 30, pv[0], pv[1])
    c.shadow_rect(49, 27, 61, 30, pv[0], pv[1])
    c.shadow_rect(17, 27, 46, 30, pv[0], pv[1])

    # 2. Left Unmanned Bright Red-Vinyl Famires Booth Bench (facing right, x=2..14, y=6..28)
    c.fill_rect(2, 6, 7, 28, dw[0])
    # 3/4 Top wooden & red-vinyl backrest cap (y=6..9)
    c.fill_rect(3, 7, 5, 8, rd[4])
    c.hline(3, 5, 6, cd[5])                  # warm wooden trim along top back edge
    c.vline(3, 7, 27, wd[3])                 # wooden outer backrest frame
    # Tufted bright crimson-red vinyl inner backrest facing table (x=5..7, y=9..18)
    c.fill_rect(5, 9, 6, 18, rd[3])
    c.vline(5, 9, 17, rd[4])
    c.set(5, 9, rd[5])
    for ty in (12, 15):
        c.hline(5, 6, ty, mp[2])             # horizontal vinyl tuft seam
    # Deep 3/4 Padded Red-Vinyl Seat Cushion (x=5..14, y=17..22)
    c.fill_rect(5, 17, 14, 28, dw[0])
    c.fill_rect(6, 18, 13, 20, rd[3])
    c.hline(6, 12, 17, rd[4])                # 3/4 seat top front-left highlight
    c.set(6, 18, rd[5])
    c.vline(9, 18, 20, rd[2])                # seat cushion pleat
    c.hline(6, 13, 21, rd[4])                # plump vinyl front roll bevel
    c.hline(6, 13, 22, mp[2])                # seat underside crease
    # Dark wood booth base plinth (x=3..13, y=23..27)
    c.fill_rect(3, 23, 13, 27, wd[2])
    c.hline(4, 12, 23, wd[4])
    c.fill_rect(4, 25, 12, 27, dw[2])

    # 3. Right Unmanned Bright Red-Vinyl Famires Booth Bench (facing left, x=49..61, y=6..28)
    c.fill_rect(56, 6, 61, 28, dw[0])
    c.fill_rect(58, 7, 60, 8, rd[4])
    c.hline(58, 60, 6, cd[5])
    c.vline(60, 7, 27, dw[2])
    c.vline(59, 7, 27, wd[3])
    # Tufted red vinyl backrest facing left (x=57..58, y=9..18)
    c.fill_rect(57, 9, 58, 18, rd[3])
    c.vline(57, 9, 17, rd[4])
    c.set(57, 9, rd[5])
    for ty in (12, 15):
        c.hline(57, 58, ty, mp[2])
    # Deep 3/4 Padded Red-Vinyl Seat Cushion (x=49..58, y=17..22)
    c.fill_rect(49, 17, 58, 28, dw[0])
    c.fill_rect(50, 18, 57, 20, rd[3])
    c.hline(50, 56, 17, rd[4])
    c.set(50, 18, rd[5])
    c.vline(54, 18, 20, rd[2])
    c.hline(50, 57, 21, rd[4])
    c.hline(50, 57, 22, mp[2])
    # Dark wood booth base plinth (x=50..60, y=23..27)
    c.fill_rect(50, 23, 60, 27, wd[2])
    c.hline(51, 59, 23, wd[4])
    c.fill_rect(51, 25, 59, 27, dw[2])

    # 4. Central Light-Wood Laminate Famires Dining Table (x=15..48, y=8..29)
    # Twin heavy black-steel pedestal legs & chrome floor T-feet (y=21..29)
    for lx in (22, 39):
        c.fill_rect(lx, 21, lx + 2, 27, kr[1])
        c.vline(lx + 1, 21, 27, st[3])
        c.fill_rect(lx - 2, 27, lx + 4, 29, kr[0])
        c.hline(lx - 1, lx + 3, 28, st[4])

    # Bright birch / light-maple laminate 3/4 tabletop (x=15..48, y=8..20) + chrome/wood edge trim (y=21)
    _draw_top_plane(c, 15, 8, 48, 20, wd[2], cr[3], cr[4], cr[5], cr[6], cd[3], grain=True)
    c.fill_rect(15, 20, 48, 21, dw[1])
    c.hline(16, 47, 20, cd[4])

    # 5. Back-Center Upright Laminated Dessert/Menu Stand & Black Cutlery Box (x=28..36, y=5..11)
    # Black wooden cutlery & napkin box (x=27..31, y=7..10)
    c.fill_rect(27, 7, 31, 10, kr[1])
    c.hline(28, 30, 7, kr[3])
    c.hline(28, 30, 8, cd[5])                # wooden chopstick/fork ends peeking
    # Upright colorful plastic dessert menu card stand (x=32..36, y=5..10)
    c.fill_rect(32, 5, 36, 10, dw[1])
    c.fill_rect(33, 5, 35, 9, wh[6])
    c.set(33, 6, rd[4])                      # strawberry parfait photo dot
    c.set(34, 6, gr[4])                      # melon dessert dot
    c.hline(33, 35, 8, yl[4])

    # 6. Two Sizzling Cast-Iron Teppan Hamburg Steak Skillets + White Rice Plates!
    # Left Diner Setting (facing right: skillet at x=18..25, y=12..17; rice plate at x=18..21, y=9..11)
    c.fill_ellipse(21.5, 15.0, 4.0, 2.3, cd[3])   # wooden skillet under-liner
    c.fill_ellipse(21.5, 14.6, 3.4, 1.9, kr[1])   # black iron oval teppan
    c.fill_rect(19, 14, 22, 15, ch[2])            # juicy demi-glace hamburg steak patty
    c.set(20, 14, ch[4])                          # glossy sauce highlight
    c.set(21, 14, yl[5])                          # sunny-side egg yolk / melted cheese dot!
    c.set(20, 15, wh[6])                          # egg white rim
    c.set(23, 14, gr[4])                          # broccoli garnish
    c.set(23, 15, or_[4])                         # glazed carrot garnish
    # White rice plate & clear water tumbler for left seat
    c.fill_rect(18, 10, 21, 11, wh[5])
    c.hline(19, 20, 10, wh[6])
    c.fill_rect(24, 10, 25, 12, gl[5])            # chilled ice-water glass
    c.set(24, 10, wh[6])

    # Right Diner Setting (facing left: skillet at x=37..44, y=11..16; rice plate at x=41..44, y=17..18)
    c.fill_ellipse(40.5, 13.6, 4.0, 2.3, cd[3])
    c.fill_ellipse(40.5, 13.2, 3.4, 1.9, kr[1])
    c.fill_rect(39, 12, 42, 14, ch[2])            # hamburg patty
    c.set(40, 12, ch[4])
    c.set(41, 13, yl[5])                          # golden corn / butter pat
    c.set(38, 13, gr[4])                          # broccoli
    c.set(38, 14, rd[4])                          # tomato / carrot glacé
    # White rice plate & clear water tumbler for right seat
    c.fill_rect(41, 16, 44, 17, wh[5])
    c.hline(42, 43, 16, wh[6])
    c.fill_rect(35, 15, 36, 17, gl[5])            # chilled ice-water glass
    c.set(35, 15, wh[6])

    # 7. Iconic Japanese Famires Wireless Push-Button Call Bell ("ピンポン", x=29..32, y=16..18)
    c.fill_rect(29, 16, 32, 18, st[2])
    c.fill_rect(30, 16, 31, 17, cw[5])
    c.set(30, 16, rd[4])                          # red central call button!

    c.save("jp-j13-famires-booth-rd")


# ==============================================================================
# 2. jp-j13-famires-drink-bar (64x48, 4x3, Class A)
# Self-serve Japanese famires unlimited drink-bar station with soda fountain,
# espresso machine, colorful tea-bag boxes, ice bin and mug racks.
# ==============================================================================
def gen_famires_drink_bar() -> None:
    c = Canvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    gr = P["green"]
    fl = P["foliage"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    pk = P["pink"]
    gl = P["glass"]
    ch = P["cha"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # 2. Main Drink-Bar Station Outer Shell & Class A 3/4 Top Canopy (x=3..60, y=2..45)
    c.fill_rect(3, 2, 60, 45, dw[0])

    # Class A Top Canopy Roof Plane (x=3..60, y=2..8 — 5px flat top + 1px bevel + 1px overhang)
    _draw_top_plane(c, 3, 2, 60, 8, dw[0], cd[3], cd[4], cd[5], cr[5], wd[2], grain=True)

    # Illuminated Forest-Green Famires "DRINK BAR" Fascia Header Band (x=4..59, y=9..13)
    c.fill_rect(4, 9, 59, 13, gr[1])
    c.fill_rect(5, 10, 58, 12, gr[2])
    c.hline(5, 58, 9, gr[3])
    # Cute mug icon on left + crisp pixel lettering motif "DRINK BAR" across fascia
    c.fill_rect(8, 10, 10, 12, wh[6])        # white coffee cup emblem
    c.set(11, 11, wh[6])                     # cup handle
    c.hline(14, 16, 10, yl[5])               # golden accent bar
    for gx in (19, 23, 27, 31, 35, 41, 45, 49):
        c.vline(gx, 10, 12, cr[6])
        c.set(gx + 1, 10, wh[6])
        if gx in (19, 23, 35, 41, 45, 49):
            c.set(gx + 1, 12, cr[5])
    # Right soda-glass + straw icon on fascia
    c.fill_rect(53, 10, 55, 12, gl[6])
    c.set(55, 9, rd[4])                      # red straw tip

    # Side wooden cabinet walls framing the drink alcove (x=4..5 and x=58..59, y=14..26)
    c.fill_rect(4, 14, 5, 26, cd[4])
    c.fill_rect(58, 14, 59, 26, cd[3])
    # Warm tiled/stainless back splash inside alcove (x=6..57, y=14..25)
    c.fill_rect(6, 14, 57, 25, cr[3])
    for ty in (16, 19, 22):
        c.hline(6, 57, ty, cr[2])
    # Under-canopy warm LED strip glow at y=14
    c.hline(6, 57, 14, yl[5])

    # 3. Deep 3/4 Stainless-Steel & Wood Trim Service Counter Plane (x=3..60, y=25..32)
    _draw_top_plane(c, 3, 25, 60, 32, st[0], st[2], st[4], st[5], cw[5], st[1])
    # Warm cedar front bumper rail along counter lip (y=31)
    c.hline(4, 59, 31, cd[5])

    # 4. Left Zone: Japanese Multi-Flavor Soda & Melon-Soda Fountain (x=7..23, y=13..28)
    # 3/4 Upper Soda Dispenser Head (x=7..23, y=13..22)
    c.fill_rect(7, 13, 23, 22, kr[0])
    # 3px 3/4 top lid of soda machine (y=13..15)
    c.fill_rect(8, 13, 22, 15, st[5])
    c.hline(8, 22, 13, cw[5])
    # Front colorful backlit beverage push-buttons (Melon Soda, Orange, Cola, Calpis, Oolong!)
    c.fill_rect(8, 16, 22, 21, kr[2])
    flavor_cols = [fl[5], or_[4], rd[3], gl[6], ch[3], yl[4]]
    for idx, fcol in enumerate(flavor_cols):
        bx = 9 + idx * 2
        c.fill_rect(bx, 17, bx + 1, 19, fcol)
        c.set(bx, 17, wh[6])                 # backlit button sheen
    # Dispenser nozzles (y=22..23) + recessed dark steel drip grate on counter (x=8..22, y=26..29)
    for nx in range(9, 22, 2):
        c.set(nx, 22, st[5])
        c.set(nx, 23, kr[1])
    c.fill_rect(8, 26, 22, 29, kr[1])
    for gx in range(9, 22, 2):
        c.vline(gx, 26, 29, st[3])           # stainless drip grate bars
    # One clear cup under melon-soda tap catching green fizz? Better empty unmanned or clean cup stack on side!

    # 5. Center Zone: Commercial Bean-to-Cup Espresso & Cafe Latte Machine (x=25..39, y=12..29)
    # Twin clear roasted coffee-bean hoppers on top (x=27..31 and x=33..37, y=11..14)
    for hx in (27, 33):
        c.fill_rect(hx, 11, hx + 4, 14, gl[3])
        c.hline(hx, hx + 4, 11, kr[1])       # hopper lid
        c.fill_rect(hx + 1, 12, hx + 3, 14, dw[2])  # dark roasted espresso beans inside glass!
        c.set(hx + 1, 12, gl[6])             # glass reflection dot
    # Espresso machine body (x=25..39, y=15..25)
    c.fill_rect(25, 15, 39, 25, kr[0])
    c.fill_rect(26, 15, 38, 16, st[4])       # 3/4 brushed steel machine top shoulder
    c.fill_rect(26, 17, 38, 24, kr[2])
    c.vline(26, 17, 24, st[3])
    c.vline(38, 17, 24, st[2])
    # Glowing cyan/white touch menu panel & drink buttons (x=28..36, y=17..20)
    c.fill_rect(28, 17, 36, 20, gl[2])
    c.fill_rect(29, 18, 32, 19, gl[5])
    c.set(34, 18, or_[4])                    # hot coffee button
    c.set(35, 18, cr[6])                     # cafe latte button
    c.set(34, 19, gr[4])                     # matcha latte button
    c.set(35, 19, yl[4])                     # corn soup button! (classic Japanese famires!)
    # Chrome dual coffee spouts & stainless drip grate (y=21..29)
    c.fill_rect(30, 21, 34, 22, st[5])
    c.set(31, 23, st[4])
    c.set(33, 23, st[4])
    c.fill_rect(27, 26, 37, 29, kr[1])
    for gx in range(28, 37, 2):
        c.vline(gx, 26, 29, st[4])

    # 6. Right Zone: Colorful Wooden Tea-Bag Caddy, Sunken Ice Bin & Stacked Mugs (x=41..58)
    # 2-tier Cedar Tea-Bag Display Box on back counter (x=41..51, y=16..24)
    c.fill_rect(41, 16, 51, 24, dw[1])
    c.hline(42, 50, 16, cd[5])               # 3/4 wooden caddy top rim
    tea_colors = [
        (rd[4], pk[4], yl[4]),               # top row: Rosehip, Peach Tea, Chamomile
        (gr[4], or_[4], bl[4]),              # bottom row: Uji Sencha, Darjeeling, Earl Grey
    ]
    for r_i, row_cols in enumerate(tea_colors):
        ry = 18 + r_i * 3
        for c_i, tcol in enumerate(row_cols):
            tx = 42 + c_i * 3
            c.fill_rect(tx, ry, tx + 1, ry + 1, tcol)
            c.set(tx, ry, wh[6])             # foil packet glint
    # Chrome Hot-Water Boiler Dispenser beside tea box (x=52..57, y=15..24)
    c.fill_rect(52, 15, 57, 24, st[1])
    c.fill_rect(53, 15, 56, 16, cw[5])       # 3/4 top lid
    c.fill_rect(53, 17, 56, 23, st[4])
    c.vline(54, 17, 23, st[6])               # vertical cylindrical highlight
    c.set(54, 21, rd[4])                     # red hot-water safety tap

    # Sunken Stainless Sliding-Lid Ice Bin built into right counter plane (x=42..52, y=26..29)
    c.fill_rect(42, 26, 52, 29, kr[1])
    c.fill_rect(43, 27, 47, 28, gl[6])       # sparkling ice cubes visible in half-open bin!
    c.set(44, 27, wh[6])
    c.set(46, 28, wh[6])
    c.fill_rect(48, 27, 51, 28, st[5])       # brushed stainless sliding lid + handle
    # Small stainless ice tongs resting on right edge (x=54..56, y=27..28)
    c.hline(54, 56, 27, cw[5])

    # 7. Lower Cabinet Front with Recessed Mug, Glass & Syrup/Straw Cubbies (x=4..59, y=32..44)
    c.fill_rect(4, 32, 59, 44, wd[2])
    c.hline(4, 59, 32, dw[0])                # counter overhang shadow

    # Left Cabinet Panel (closed warm oak service door for syrup tanks, x=5..22, y=33..43)
    c.fill_rect(5, 33, 22, 43, cd[4])
    c.stroke_rect(6, 34, 21, 42, wd[3])
    c.vline(13, 34, 42, wd[2])               # double cabinet door split
    c.set(12, 38, st[5])                     # silver door pull
    c.set(14, 38, st[5])

    # Center Open Cubby Rack with Stacked White Ceramic Coffee Mugs (x=24..40, y=33..43)
    c.fill_rect(24, 33, 40, 43, dw[1])
    c.hline(25, 39, 38, cd[3])               # middle shelf divider
    for sy in (35, 40):
        for mx in (26, 30, 34, 37):
            c.fill_rect(mx, sy, mx + 1, sy + 2, wh[5])
            c.set(mx, sy, wh[6])

    # Right Open Cubby Rack with Clear Cold-Drink Tumblers, Straws & Sugar/Creamer Basket (x=42..58, y=33..43)
    c.fill_rect(42, 33, 58, 43, dw[1])
    c.hline(43, 57, 38, cd[3])
    # Top shelf: inverted clear tumblers catching light
    for gx in (44, 47, 50, 53, 56):
        c.fill_rect(gx, 35, gx + 1, 37, gl[5])
        c.set(gx, 35, wh[6])
    # Bottom shelf: green/red straw canisters & creamer pods basket
    c.fill_rect(44, 40, 46, 42, gr[4])       # green straws
    c.hline(44, 46, 39, wh[6])
    c.fill_rect(48, 40, 51, 42, cd[4])       # sugar/gum-syrup basket
    c.hline(49, 50, 39, cr[6])
    c.fill_rect(53, 40, 56, 42, rd[3])       # waste chute bin

    # Dark recessed toe-kick base (y=44..45)
    c.fill_rect(3, 44, 60, 45, kr[1])

    c.save("jp-j13-famires-drink-bar")


# ==============================================================================
# 3. jp-j13-famires-salad-bar (64x32, 4x2, Class B)
# Chilled stainless-steel Japanese family-restaurant salad & dessert bar filled
# with fresh lettuce, cherry tomatoes, corn, pasta salad and fruit jelly bowls.
# ==============================================================================
def gen_famires_salad_bar() -> None:
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    gr = P["green"]
    fl = P["foliage"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    pk = P["pink"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(2, 27, 61, 30, pv[0], pv[1])

    # 2. Main Chilled Salad-Bar Counter Body (x=3..60, y=10..28)
    # Deep 3/4 Stainless-Steel Top Deck (x=4..59, y=10..19) + Front Wooden Tray-Slide Rail (x=2..61, y=19..21)
    _draw_top_plane(c, 4, 10, 59, 19, st[0], st[2], st[4], st[5], cw[5], st[1])

    # Front Customer Wooden Tray-Slide Rail (x=2..61, y=19..21)
    c.fill_rect(2, 19, 61, 21, dw[0])
    c.hline(3, 60, 19, cd[6])                # bright birch tray rail top
    c.hline(3, 60, 20, cd[4])                # rail front thickness
    for bx in (8, 23, 40, 55):
        c.set(bx, 20, st[5])                 # chrome rail brackets

    # 3. Sunken Sparkling Crushed-Ice Chilled Well (x=6..57, y=11..17)
    c.fill_rect(6, 11, 57, 17, st[1])
    for iy in range(11, 18):
        for ix in range(7, 57):
            c.set(ix, iy, gl[6] if (ix + iy) % 2 == 0 else cw[5])

    # 4. 2x5 Grid of Chilled Stainless Hotel Pans & Bowls Brimming with Salad & Desserts!
    # Columns:
    #   Col 1 (x=7..14): Crisp Green & Frilly Lettuce
    #   Col 2 (x=16..23): Ruby Cherry Tomatoes & Broccoli Florets
    #   Col 3 (x=25..32): Sweet Golden Hokkaido Corn & Edamame
    #   Col 4 (x=34..41): Creamy Macaroni / Potato Salad & Carrot Ribbons
    #   Col 5 (x=43..50): Strawberry & Mandarin Fruit-Jelly Dessert Bowls
    #   Right Strip (x=52..56): 3 Chilled Salad Dressing Cruets + Ladles!

    # Col 1: Lettuce & Spring Greens (x=7..14, y=11..17)
    c.stroke_rect(7, 11, 14, 17, st[3])
    for y in range(12, 17):
        for x in range(8, 14):
            h = (x * 3 + y * 5) % 5
            c.set(x, y, fl[6] if h == 0 else (fl[5] if h in (1, 2) else gr[4]))

    # Col 2: Top Cherry Tomatoes (y=11..13), Bottom Broccoli (y=14..17)
    c.stroke_rect(16, 11, 23, 17, st[3])
    c.hline(16, 23, 14, st[4])
    for x in range(17, 23):
        c.set(x, 12, rd[4] if x % 2 == 0 else rd[3])
        c.set(x, 13, rd[5] if x % 3 == 0 else rd[3])
        c.set(x, 15, gr[3] if x % 2 == 0 else fl[4])
        c.set(x, 16, fl[5] if x % 3 == 0 else gr[2])

    # Col 3: Top Sweet Golden Corn (y=11..14), Bottom Wakame / Seaweed & Beans (y=14..17)
    c.stroke_rect(25, 11, 32, 17, st[3])
    c.hline(25, 32, 14, st[4])
    for x in range(26, 32):
        c.set(x, 12, yl[5] if x % 2 == 0 else yl[4])
        c.set(x, 13, yl[4] if x % 2 == 0 else or_[4])
        c.set(x, 15, fl[5] if x % 2 == 0 else gr[2])
        c.set(x, 16, rd[3] if x % 3 == 1 else fl[4])

    # Col 4: Top Creamy Potato/Macaroni Salad (y=11..14), Bottom Shredded Red Cabbage & Carrots (y=14..17)
    c.stroke_rect(34, 11, 41, 17, st[3])
    c.hline(34, 41, 14, st[4])
    for x in range(35, 41):
        c.set(x, 12, cr[6] if x % 2 == 0 else cr[5])
        c.set(x, 13, or_[4] if x == 37 else (gr[4] if x == 39 else cr[5]))
        c.set(x, 15, or_[4] if x % 2 == 0 else or_[5])
        c.set(x, 16, pk[3] if x % 2 == 1 else or_[3])

    # Col 5: Chilled Glass Bowls of Ruby Strawberry Jelly & Coffee/Orange Jelly with Whipped Cream! (x=43..50)
    c.stroke_rect(43, 11, 50, 17, st[3])
    c.hline(43, 50, 14, st[4])
    # Top bowl: Ruby Strawberry Jelly + cream dot
    c.fill_rect(44, 12, 49, 13, rd[4])
    c.set(45, 12, wh[6])
    c.set(48, 12, wh[6])
    # Bottom bowl: Amber Mango/Orange Jelly + Aloe cubes
    c.fill_rect(44, 15, 49, 16, or_[4])
    c.set(45, 15, yl[5])
    c.set(47, 15, wh[6])
    c.set(48, 16, yl[5])

    # Right Dressing Bottle Rack sitting in ice (Caesar white, Carrot orange, Sesame brown, x=52..56, y=11..16)
    for dx, dcol in ((52, wh[6]), (54, or_[4]), (56, cd[3])):
        c.fill_rect(dx, 12, dx, 16, dcol)
        c.set(dx, 11, st[5])

    # Silver Serving Tongs resting across salad pan rims
    for tx in (13, 22, 31, 40):
        c.set(tx, 17, wh[6])
        c.set(tx + 1, 18, st[5])

    # 5. Class B Slim Clear Acrylic Sneeze-Guard Hood & Chrome Support Pillars (x=5..58, y=3..11)
    # Chrome vertical support posts (back/side framing)
    for px in (6, 31, 57):
        c.vline(px, 4, 11, st[4])
        c.set(px, 4, cw[5])
    # Slim transparent angled acrylic sneeze-guard canopy (y=3..7, Class B thin hood — crisp glass trim + diagonal sheen!)
    c.hline(5, 58, 3, st[4])                 # top chrome spine bar
    c.hline(5, 58, 7, gl[5])                 # front acrylic lip catching overhead light
    c.vline(5, 3, 7, st[3])
    c.vline(58, 3, 7, st[3])
    # Subtle glass panel body & diagonal white specular reflections (leaving crisp clarity!)
    for y in range(4, 7):
        for x in range(6, 58):
            if x in (6, 31, 57):
                continue
            if (x + y * 2) in (18, 19, 38, 39, 52, 53):
                c.set(x, y, wh[6])           # diagonal glass reflection streak
            elif (x + y) % 2 == 0:
                c.set(x, y, gl[5])
            else:
                c.set(x, y, gl[4])
    # Under-hood warm white LED salad spotlight bar at y=4
    for lx in range(9, 55, 6):
        c.hline(lx, lx + 2, 4, wh[6])

    # 6. Lower Famires Forest-Green & Oak Refrigerated Base with Bowl Niche (x=4..59, y=21..28)
    c.fill_rect(4, 21, 59, 28, dw[0])
    # Left & Right Forest-Green Wood-Framed Panels
    for px1, px2 in ((5, 22), (41, 58)):
        c.fill_rect(px1, 22, px2, 27, cd[4])
        c.fill_rect(px1 + 1, 23, px2 - 1, 26, gr[2])
        c.hline(px1 + 1, px2 - 1, 23, gr[3])
    # Digital blue chill thermometer badge on left panel ("4°C", x=8..11, y=24..25)
    c.fill_rect(8, 24, 11, 25, kr[0])
    c.set(9, 24, gl[6])
    c.set(10, 24, gl[5])

    # Center Open Plate & Salad-Bowl Dispenser Cubby (x=24..39, y=22..27)
    c.fill_rect(24, 22, 39, 27, dw[1])
    # Three neat stacks of chilled white ceramic salad bowls
    for bx in (26, 31, 36):
        c.fill_rect(bx, 24, bx + 2, 26, wh[4])
        c.hline(bx, bx + 2, 24, wh[6])
        c.hline(bx, bx + 2, 26, cw[3])

    c.hline(4, 59, 28, kr[1])                # dark kickplate base

    c.save("jp-j13-famires-salad-bar")


# ==============================================================================
# 4. jp-j13-famires-register (48x32, 3x2, Class B)
# Unmanned Japanese family restaurant front checkout counter with POS terminal,
# breath mints and colorful hanging kids' toy rack beside it. NO people!
# ==============================================================================
def gen_famires_register() -> None:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    gr = P["green"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    pk = P["pink"]
    gl = P["glass"]
    pv = P["pavement"]

    # 1. Ground contact shadows under checkout counter (left) and kids' toy rack (right)
    c.shadow_rect(2, 27, 31, 30, pv[0], pv[1])
    c.shadow_rect(33, 27, 45, 30, pv[0], pv[1])

    # 2. Left Unmanned Famires Front Checkout Counter (x=2..31, y=11..28)
    # Deep 3/4 Cream-and-Birch Checkout Counter Top Plane (x=2..31, y=11..18)
    _draw_top_plane(c, 2, 11, 31, 18, dw[0], cr[3], cr[5], cr[6], wh[6], cd[3])

    # POS Cash Register Terminal on Right Side of Counter (x=18..29, y=5..16)
    # Cash drawer steel base sitting on counter (x=18..29, y=12..16)
    c.fill_rect(18, 12, 29, 16, kr[0])
    c.fill_rect(19, 12, 28, 14, st[3])       # 3/4 cash drawer top
    c.hline(19, 28, 15, kr[2])               # drawer front slot
    c.set(23, 15, st[5])                     # keyhole glint
    # Customer-facing POS Screen & Receipt Printer (x=19..28, y=5..12)
    c.fill_rect(21, 5, 28, 11, kr[0])
    c.hline(22, 27, 5, st[4])                # slim Class B monitor top bezel
    c.fill_rect(22, 6, 27, 10, kr[2])        # dark LCD screen facing customer
    c.hline(23, 26, 7, gr[5])                # glowing emerald total digits "¥2,480"
    c.hline(24, 26, 9, yl[5])
    # White thermal receipt printer beside screen (x=18..20, y=9..13)
    c.fill_rect(18, 9, 20, 13, cw[4])
    c.hline(18, 19, 8, wh[6])                # white paper receipt tongue curling up!
    # Handheld QR/Barcode scanner on stand (x=16..17, y=9..13)
    c.vline(16, 10, 13, kr[1])
    c.hline(16, 17, 9, kr[2])
    c.set(17, 10, rd[4])                     # red laser window dot

    # Classic Japanese Blue Oval Coin/Bill Tray ("カルトン", x=11..15, y=13..15)
    c.fill_rect(11, 13, 15, 15, bl[2])
    c.fill_rect(12, 13, 14, 14, bl[4])
    c.set(12, 13, bl[5])

    # Impulse-Buy Breath Mints, Gum & Toothpick Box Display on Left Counter Edge (x=4..9, y=9..15)
    c.fill_rect(4, 10, 9, 15, dw[1])
    c.fill_rect(5, 10, 8, 14, wh[5])         # tiered acrylic mint rack
    c.set(5, 10, pk[4])                      # strawberry mint pack
    c.set(6, 10, gl[5])                      # cool peppermint pack
    c.set(7, 10, gr[4])                      # melon gum pack
    c.set(8, 10, yl[4])                      # lemon tablet pack
    c.hline(5, 8, 12, rd[4])                 # front display stripe

    # Checkout Counter Lower Wooden Slatted Front & Payment Card Sticker Badge (x=3..30, y=18..28)
    c.fill_rect(3, 18, 30, 28, dw[0])
    c.hline(4, 29, 18, wd[2])                # counter overhang shadow
    for x in range(4, 30):
        c.vline(x, 19, 27, cd[4] if (x % 3 != 0) else wd[3])
    # Accepted Credit Card / IC Payment Badge Plaque on Front (x=8..19, y=20..24)
    c.fill_rect(8, 20, 19, 24, dw[1])
    c.fill_rect(9, 21, 18, 23, wh[6])
    c.fill_rect(10, 21, 11, 22, bl[4])       # VISA blue square
    c.fill_rect(13, 21, 14, 22, rd[4])       # Mastercard red/orange square
    c.fill_rect(16, 21, 17, 22, gr[4])       # Suica/IC green square
    # Small bag-hook ledge on front right (x=23..26, y=21)
    c.hline(23, 26, 21, st[5])
    c.hline(3, 30, 28, kr[1])

    # 3. Right Side: Colorful Hanging Kids' Toy & Candy Pegboard Stand ("おもちゃ売場", x=33..45, y=3..28)
    c.fill_rect(33, 3, 45, 28, dw[0])
    # 3/4 Cheerful Red-and-Yellow Toy Stand Top Header Box (x=33..45, y=3..9)
    c.fill_rect(34, 4, 44, 6, rd[3])         # 3/4 top cap of toy rack
    c.hline(34, 43, 4, rd[4])
    c.hline(34, 44, 6, rd[5])                # front top edge bevel highlight
    c.fill_rect(34, 7, 44, 8, yl[5])         # bright yellow "KIDS TOY" header fascia
    c.set(35, 7, rd[4])                      # varied playful icon/letter dots
    c.hline(37, 38, 7, bl[4])
    c.set(40, 8, gr[3])
    c.hline(42, 43, 7, pk[3])

    # Cream Pegboard Backing Hung with 3x3 Colorful Blister-Pack Toys! (x=34..44, y=9..22)
    c.fill_rect(34, 9, 44, 22, cr[5])
    toy_grid = [
        (rd[4], bl[4], yl[4]),               # row 1: mini red fire-truck, blue robot, yellow duck
        (pk[4], gr[4], or_[4]),              # row 2: pink magic wand, green dinosaur, orange racecar
        (bl[5], yl[5], rd[3]),               # row 3: sticker pack, star medal, candy pouch
    ]
    for r_i, r_cols in enumerate(toy_grid):
        ty = 10 + r_i * 4
        for c_i, tcol in enumerate(r_cols):
            tx = 35 + c_i * 3
            c.set(tx + 1, ty, st[4])         # peg hook & white header card
            c.hline(tx, tx + 1, ty + 1, wh[6])
            c.fill_rect(tx, ty + 2, tx + 1, ty + 3, tcol)

    # Bottom Wire Gacha-Ball / Plush Bin at Base of Toy Rack (x=34..44, y=23..27)
    c.fill_rect(34, 23, 44, 27, st[1])
    c.hline(34, 44, 23, cw[5])               # front chrome bin rim
    # Colorful capsule balls inside the lower bin!
    for bx, bcol in ((35, rd[4]), (37, yl[5]), (39, bl[4]), (41, pk[4]), (43, gr[4])):
        c.fill_rect(bx, 24, bx + 1, 25, bcol)
    # Wire grille front bars
    for wx in range(35, 44, 2):
        c.vline(wx, 24, 27, st[4])
    c.hline(33, 45, 28, kr[1])

    c.save("jp-j13-famires-register")


# ==============================================================================
# 5. jp-j13-matcha-cafe-cnt (64x32, 4x2, Class B)
# Unmanned refined Kyoto-style dark-wood & bamboo matcha dessert cafe counter
# showcasing vibrant green matcha parfaits, warabi-mochi and ceramic whisks.
# NO people!
# ==============================================================================
def gen_matcha_cafe_cnt() -> None:
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    st_straw = P["straw"]
    ms = P["moss"]
    gr = P["green"]
    fl = P["foliage"]
    md_mid = P["midori"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    mp = P["maple"]
    pk = P["pink"]
    yl = P["yellow"]
    kr = P["kuro"]
    tl = P["teal"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(2, 27, 61, 30, pv[0], pv[1])

    # 2. Refined Kyoto Dark-Walnut Machiya Counter Body (x=2..61, y=11..28)
    # Right half open lacquered dark-wood serving & whisking top plane (x=31..61, y=11..19)
    _draw_top_plane(c, 31, 11, 61, 19, dw[0], dw[2], dw[3], dw[4], wd[5], dw[1], grain=True)
    # Left counter deck under glass showcase (x=2..31, y=17..19)
    c.fill_rect(2, 17, 31, 19, dw[0])
    c.hline(3, 30, 18, wd[4])

    # 3. Left Half: Kyoto Glass Matcha Parfait & Warabi-Mochi Showcase (x=3..31, y=5..18)
    c.fill_rect(3, 5, 31, 18, dw[0])
    # 3/4 Glass Top Lid framed in Dark Machiya Cedar (x=3..31, y=5..9)
    c.stroke_rect(3, 5, 31, 9, dw[1])
    for y in range(6, 9):
        for x in range(4, 31):
            if (x + y * 2) in (13, 14, 24, 25):
                c.set(x, y, wh[6])           # crisp diagonal glass gleam
            else:
                c.set(x, y, gl[5] if (x + y) % 2 == 0 else gl[4])
    c.hline(4, 30, 9, cw[5])                 # front glass top edge highlight

    # Warm Illuminated Kyoto Showcase Interior (x=4..30, y=10..17)
    c.fill_rect(4, 10, 30, 17, dw[2])
    c.hline(4, 30, 10, yl[5])                # warm display LED strip
    c.hline(4, 30, 17, st_straw[4])          # woven bamboo display deck

    # Three Tall Layered Uji Matcha Parfait Glasses inside Showcase (x=6..9, 12..15, 18..21, y=11..16)
    for px in (6, 12, 18):
        # Clear glass parfait goblet layers from bottom to top:
        c.hline(px + 1, px + 2, 16, gl[6])   # glass pedestal foot
        c.hline(px, px + 3, 15, gr[2])       # deep Uji matcha kanten jelly layer
        c.hline(px, px + 3, 14, wh[6])       # Hokkaido milk cream & shiratama mochi layer
        c.hline(px, px + 3, 13, fl[5])       # vibrant green matcha ice-cream scoop!
        c.set(px + 1, 12, wh[6])             # snowy whipped cream peak
        c.set(px + 2, 12, mp[3])             # sweet red azuki bean paste dollop
        c.set(px + 3, 11, st_straw[5])       # crispy diagonal wafer/cookie stick!

    # Right side of showcase: Kinako & Matcha Warabi-Mochi Plates ("わらび餅", x=23..29, y=12..16)
    # Top mini shelf plate: golden kinako-dusted warabi-mochi
    c.hline(23, 29, 13, kr[1])
    c.fill_rect(24, 12, 28, 12, st_straw[4])
    c.set(25, 12, st_straw[5])
    # Bottom plate: vibrant green matcha warabi-mochi cubes
    c.hline(23, 29, 16, kr[1])
    c.fill_rect(24, 15, 28, 15, fl[5])
    c.set(26, 15, gr[5])

    # 4. Right Half: Artisanal Uji Tea Whisking & Parfait Pickup Station (x=33..59, y=8..17)
    # Pale woven bamboo / tatami tea-ceremony mat inlaid on dark wood (x=34..47, y=12..16)
    c.fill_rect(34, 12, 47, 16, st_straw[2])
    c.fill_rect(35, 13, 46, 15, st_straw[4])
    c.hline(35, 46, 13, st_straw[5])

    # Black Raku Ceramic Matcha Chawan Bowl brimming with frothy jade matcha (x=36..40, y=12..15)
    c.fill_rect(36, 13, 40, 15, kr[1])
    c.hline(37, 39, 12, kr[2])
    c.fill_rect(37, 13, 39, 14, gr[4])       # whisked jade-green matcha foam!
    c.set(37, 13, gr[5])

    # Golden Bamboo Chasen Whisk standing on Celadon Ceramic Whisk-Holder ("茶筅立て", x=42..43, y=10..14)
    c.fill_rect(42, 13, 43, 14, tl[4])       # celadon ceramic holder base
    c.fill_rect(42, 10, 43, 12, st_straw[5]) # delicate bamboo whisk tines

    # Red-Lacquer Natsume Matcha Powder Caddy & Bamboo Chashaku Scoop (x=45..47, y=11..14)
    c.fill_rect(45, 12, 46, 14, rd[3])
    c.hline(45, 46, 11, rd[4])
    c.set(45, 11, yl[5])                     # gold maki-e accent dot

    # Black Cast-Iron Tetsubin Tea Kettle on Back-Right Trivet (x=49..53, y=9..14)
    c.fill_ellipse(51.0, 12.2, 2.3, 1.8, kr[1])
    c.fill_ellipse(51.0, 11.8, 1.8, 1.3, kr[3])
    c.hline(50, 52, 9, kr[2])                # arched iron handle over kettle
    c.set(51, 10, yl[4])                     # brass lid knob
    c.set(48, 11, wh[6])                     # tiny wisp of steam from spout

    # Ready-to-serve Wooden Tray with Matcha Soft-Serve Cup & 3-Color Hanami Dango! (x=53..59, y=12..17)
    c.fill_rect(53, 14, 59, 17, cd[3])
    c.fill_rect(54, 14, 58, 16, cd[5])
    # Matcha soft-serve swirl cup (x=54..55, y=11..15)
    c.fill_rect(54, 14, 55, 15, wh[5])
    c.fill_rect(54, 12, 55, 13, gr[4])
    c.set(54, 11, fl[6])
    # Three-color Kyoto dango skewer: pink sakura, snowy white, Uji green! (x=57, y=13..15)
    c.set(57, 13, pk[4])
    c.set(57, 14, wh[6])
    c.set(57, 15, fl[5])

    # 5. Front Facade: Dark Kyoto Timber Frames + Golden Bamboo Vertical Lattice + Uji Crest (y=19..28)
    c.fill_rect(3, 19, 60, 28, dw[0])
    c.hline(3, 60, 19, dw[1])

    # Left & Right Golden-Green Bamboo Vertical Lattice Bays ("竹格子", x=5..23 and x=40..58, y=20..27)
    for bx1, bx2 in ((5, 23), (40, 58)):
        c.fill_rect(bx1, 20, bx2, 27, dw[1])
        for x in range(bx1 + 1, bx2, 2):
            col = st_straw[4] if ((x // 2) % 2 == 0) else ms[4]
            c.vline(x, 20, 27, col)
            c.set(x, 20, st_straw[5])
        # Horizontal bamboo tie rod across middle at y=24
        c.hline(bx1, bx2, 24, dw[2])

    # Center Deep Uji-Green Noren/Crest Panel ("宇治茶", x=25..38, y=20..27)
    c.fill_rect(25, 20, 38, 27, md_mid[1])
    c.fill_rect(26, 21, 37, 26, gr[1])
    c.stroke_rect(26, 21, 37, 26, md_mid[4])
    # Crisp white circular Kyoto tea-jar crest ("茶" maru-mon) in center (x=30..33, y=22..25)
    c.stroke_rect(30, 22, 33, 25, wh[6])
    c.hline(31, 32, 23, gr[5])
    c.set(31, 24, wh[6])

    c.hline(3, 60, 28, kr[0])

    c.save("jp-j13-matcha-cafe-cnt")


# ==============================================================================
# 6. jp-j13-pancake-cafe-tbl (48x32, 3x2, Class B)
# Bright modern Tokyo cafe round wooden table set with tall fluffy golden
# souffle pancakes, strawberry cream fruit-sando and iced lattes. NO people!
# ==============================================================================
def gen_pancake_cafe_tbl() -> None:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    fl = P["foliage"]
    tl = P["teal"]
    gl = P["glass"]
    ch = P["cha"]
    pv = P["pavement"]

    # 1. Ground contact shadows under left chair, central round pedestal, and right chair
    c.shadow_oval(7.0, 28.0, 5.2, 2.0, pv[0], pv[1])
    c.shadow_oval(40.0, 28.0, 5.2, 2.0, pv[0], pv[1])
    c.shadow_oval(23.5, 28.5, 8.5, 2.4, pv[0], pv[1])

    # 2. Left & Right Unmanned Modern Tokyo Nordic-Oak Cafe Chairs (3/4 depth, NO side-elevation!)
    # Left Chair (x=2..11, y=9..28): curved ash-wood backrest + 5px deep mint-cream padded seat + 4 angled legs
    # Back legs (higher & shaded) + front legs (lower & lit)
    c.vline(3, 22, 27, wd[2])
    c.vline(9, 21, 26, wd[2])                # far-back inner leg
    c.vline(4, 22, 28, cd[4])                # front-left leg
    c.vline(10, 22, 28, cd[5])               # front-right leg
    # Curved Nordic oak backrest hoop (x=2..6, y=9..18)
    c.fill_rect(2, 9, 5, 18, wd[2])
    c.fill_rect(3, 9, 5, 11, cd[5])          # 3/4 top rail thickness
    c.hline(3, 4, 9, cr[6])
    c.vline(3, 11, 17, cd[4])
    # 5px Deep 3/4 Upholstered Sage-Mint Cafe Seat Cushion (x=3..11, y=17..22)
    c.fill_rect(3, 17, 11, 22, wd[2])
    c.fill_rect(4, 17, 10, 20, tl[4])
    c.hline(4, 9, 17, tl[5])                 # top-left seat surface highlight
    c.hline(4, 10, 21, cd[5])                # pale oak seat apron

    # Right Chair (x=36..45, y=9..28)
    c.vline(38, 21, 26, wd[2])               # far-back inner leg
    c.vline(44, 22, 27, wd[2])
    c.vline(37, 22, 28, cd[5])               # front-left leg
    c.vline(43, 22, 28, cd[4])               # front-right leg
    # Curved Nordic oak backrest hoop (x=42..45, y=9..18)
    c.fill_rect(42, 9, 45, 18, wd[2])
    c.fill_rect(42, 9, 44, 11, cd[5])
    c.hline(43, 44, 9, cr[6])
    c.vline(43, 11, 17, cd[4])
    # 5px Deep 3/4 Upholstered Sage-Mint Cafe Seat Cushion (x=36..44, y=17..22)
    c.fill_rect(36, 17, 44, 22, wd[2])
    c.fill_rect(37, 17, 43, 20, tl[4])
    c.hline(37, 42, 17, tl[5])
    c.hline(37, 43, 21, cd[5])

    # 3. Central Modern Tokyo Round Cafe Table Pedestal & Elliptical Pale-Oak Top
    # White & brass powder-coated pedestal column + round weighted base disc (cx=23.5, y=20..28)
    c.fill_ellipse(23.5, 27.2, 5.8, 1.8, st[2])
    c.fill_ellipse(23.5, 26.8, 5.2, 1.4, cw[5])
    c.fill_rect(22, 20, 25, 27, cw[3])
    c.vline(23, 20, 26, wh[6])               # clean white cylindrical column highlight
    c.hline(22, 25, 25, yl[4])               # chic brass collar ring at base!

    # 3/4 Round Honey-Oak Cafe Tabletop (cx=23.5, cy=14.0, rx=13.2, ry=6.5)
    # 2px front rim thickness first (cy=15.4)
    c.fill_ellipse(23.5, 15.6, 13.4, 6.5, wd[2])
    c.fill_ellipse(23.5, 15.0, 13.2, 6.4, wd[4])
    # Warm honey-oak 3/4 top surface so snowy plates, whipped cream & fruit-sando pop vividly!
    c.fill_ellipse(23.5, 13.8, 13.2, 6.2, dw[2])
    c.fill_ellipse(23.5, 13.8, 12.5, 5.6, cd[4])
    c.fill_ellipse(22.2, 13.0, 9.8, 4.2, cd[5])
    c.fill_ellipse(20.5, 12.2, 5.5, 2.2, cd[6])

    # 4. Left Dish: Tall Fluffy Golden Tokyo Soufflé Pancakes ("スフレパンケーキ", x=13..22, y=9..17)
    # Crisp white ceramic dessert plate with rim shadow
    c.fill_ellipse(18.0, 15.0, 4.7, 2.5, wd[2])
    c.fill_ellipse(18.0, 14.6, 4.3, 2.2, cw[4])
    c.fill_ellipse(18.0, 14.4, 3.8, 1.8, wh[6])
    # Bottom thick fluffy soufflé pancake cylinder (x=15..20, y=13..15)
    c.fill_rect(15, 13, 20, 15, yl[5])       # airy golden-cream soufflé side wall
    c.hline(16, 19, 13, or_[3])              # golden-brown griddled pancake surface
    # Upper stacked thick fluffy soufflé pancake (x=16..20, y=10..12)
    c.fill_rect(16, 11, 20, 12, cr[6])       # jiggly pale-cream soufflé side thickness!
    c.hline(16, 20, 10, or_[4])              # golden-brown toasted top cap
    c.hline(17, 19, 10, yl[4])
    # Melting yellow butter pat, snowy whipped cream rosette & ruby strawberries!
    c.set(18, 9, yl[5])                      # golden butter square on top
    c.fill_rect(14, 13, 15, 14, wh[6])       # fluffy whipped cream dollop beside stack
    c.set(15, 15, rd[4])                     # fresh red strawberry
    c.set(20, 14, rd[4])                     # second strawberry

    # 5. Right Dish: Tokyo Strawberry & Kiwi Whipped-Cream Fruit Sando ("フルーツサンド", x=25..34, y=11..17)
    # Crisp ceramic rectangular plate with contact rim (x=25..33, y=13..17)
    c.fill_rect(25, 13, 33, 17, wd[2])
    c.fill_rect(25, 13, 33, 16, cw[4])
    c.fill_rect(26, 13, 32, 15, wh[5])
    # Two plump diagonal crustless white-bread fruit sandwiches standing side-by-side!
    # Left triangle sando (strawberry cross-section in snowy cream, x=26..29, y=11..15)
    c.fill_rect(26, 11, 28, 15, wh[6])       # pillowy shokupan & cream
    c.set(27, 12, rd[4])                     # ruby strawberry heart
    c.set(27, 14, rd[3])                     # second strawberry slice
    c.set(28, 13, pk[4])
    # Right triangle sando (emerald kiwi & golden mango cross-section in cream, x=30..32, y=11..15)
    c.fill_rect(30, 11, 32, 15, wh[6])
    c.set(31, 12, gr[4])                     # green kiwi slice
    c.set(31, 14, yl[4])                     # golden mango cube

    # 6. Two Tall Layered Iced Lattes (Iced Espresso Latte & Iced Matcha Latte) + Tiny Maple Pitcher
    # Back-left Iced Cafe Latte glass with pink straw (x=19..21, y=6..11)
    c.fill_rect(19, 8, 21, 11, wh[6])        # cold milk bottom layer
    c.fill_rect(19, 7, 21, 8, ch[4])         # rich amber espresso top layer
    c.set(19, 7, gl[6])                      # ice glint
    c.set(20, 6, pk[4])                      # cute straw tip
    # Back-right Iced Uji Matcha Latte glass with green/white straw (x=26..28, y=6..10)
    c.fill_rect(26, 8, 28, 10, wh[6])        # cold milk bottom layer
    c.fill_rect(26, 7, 28, 8, gr[4])         # emerald matcha top layer
    c.set(26, 7, wh[6])
    c.set(27, 5, st_tip := cr[6])
    c.set(27, 6, st_tip)
    # Tiny amber maple-syrup pitcher in center (x=23..24, y=10..12)
    c.fill_rect(23, 11, 24, 12, ch[3])
    c.set(23, 10, cw[5])
    # Gold dessert forks at front rim (x=21..24, y=17)
    c.hline(21, 23, 17, yl[4])

    c.save("jp-j13-pancake-cafe-tbl")


# ==============================================================================
# 7. jp-j13-bento-shop-window (64x48, 4x3, Class A)
# Unmanned cheerful neighborhood Japanese takeout bento shop storefront window
# with colorful photo menu board, warm pickup shelf and stacked bento boxes.
# NO people!
# ==============================================================================
def gen_bento_shop_window() -> None:
    c = Canvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    fl = P["foliage"]
    pk = P["pink"]
    gl = P["glass"]
    sn = P["stone"]
    pv = P["pavement"]

    # 1. Street-front contact shadow
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # 2. Storefront Outer Shell & Curb Foundation (x=3..60, y=6..45)
    c.fill_rect(3, 6, 60, 45, dw[0])
    # Stone street curb plinth (y=43..45)
    c.fill_rect(3, 43, 60, 45, sn[1])
    c.hline(4, 59, 43, sn[4])
    c.hline(4, 59, 44, sn[2])

    # 3. Cheerful Orange-and-Cream Striped Neighborhood Bento-ya Awning & Signboard (y=1..13)
    # 3/4 Sloped Striped Canvas Awning (x=2..61, y=6..13)
    c.fill_rect(2, 6, 61, 13, dw[0])
    for x in range(3, 61):
        stripe = ((x - 3) // 4) % 2
        if stripe == 0:
            c.vline(x, 7, 11, or_[3])
            c.set(x, 7, or_[4])
            c.set(x, 12, or_[2])
        else:
            c.vline(x, 7, 11, cr[5])
            c.set(x, 7, cr[6])
            c.set(x, 12, cr[4])
        # Crisp scalloped valance at y=13
        if (x // 2) % 2 == 0:
            c.set(x, 13, or_[3] if stripe == 0 else cr[5])
        else:
            c.set(x, 13, dw[0])

    # Rooftop Cheerful Bento-ya Signboard ("ほかほか おべんとう", x=10..53, y=1..8)
    c.fill_rect(10, 1, 53, 8, dw[0])
    c.hline(11, 52, 1, or_[4])               # 3/4 signboard top edge highlight
    c.stroke_rect(11, 2, 52, 7, rd[3])
    c.fill_rect(12, 3, 51, 6, wh[6])
    # Cute steaming white onigiri / rice-bowl emblem on left of signboard (x=14..18, y=3..6)
    c.fill_rect(14, 4, 17, 6, rd[4])         # red rice bowl
    c.hline(15, 16, 3, yl[5])                # golden rice peak
    # Distinct Japanese brush calligraphy glyphs ("ほか弁 おべんとう") across white board
    # Glyph 1 "ほ" (x=21..24)
    c.vline(21, 3, 6, dw[0])
    c.hline(23, 24, 3, dw[0])
    c.vline(23, 4, 6, dw[0])
    # Glyph 2 "か" (x=26..29)
    c.hline(26, 28, 4, dw[0])
    c.vline(27, 3, 6, dw[0])
    c.set(29, 4, rd[3])
    # Glyph 3 "弁" (crimson accent kanji, x=32..35)
    c.hline(32, 35, 4, rd[3])
    c.set(33, 3, rd[3])
    c.vline(33, 4, 6, rd[3])
    c.vline(35, 4, 6, rd[3])
    # Glyph 4 "当" (x=38..41)
    c.hline(38, 41, 4, dw[0])
    c.set(39, 3, dw[0])
    c.hline(38, 41, 6, dw[0])
    c.vline(41, 4, 6, dw[0])
    # Cute warm heart/steam seal on right (x=45..48)
    c.fill_rect(45, 4, 48, 5, or_[4])
    c.hline(46, 47, 3, rd[4])

    # Side cream-tiled storefront pillars (x=4..6 and x=57..59, y=14..29)
    for px in (4, 57):
        c.fill_rect(px, 14, px + 2, 29, cr[4])
        c.vline(px, 14, 29, cr[5])

    # 4. Left Facade: Signature Bento-ya 3x3 Colorful Photo Menu Board! ("メニュー", x=7..24, y=14..28)
    c.fill_rect(7, 14, 24, 28, wd[2])
    c.stroke_rect(7, 14, 24, 28, cd[4])
    c.fill_rect(8, 15, 23, 27, cr[6])
    # 3x3 Grid of appetizing miniature bento photos + yellow price tags!
    bento_accents = [
        (or_[4], rd[4], yl[4]),              # Karaage Bento, Salmon Bento, Nori-Ben
        (cd[3], gr[4], pk[4]),               # Tonkatsu Bento, Veggie Stir-fry, Makunouchi
        (rd[3], yl[5], or_[3]),              # Curry Bento, Omurice Bento, Hamburg Bento
    ]
    for r_i, r_cols in enumerate(bento_accents):
        my = 16 + r_i * 4
        for c_i, bcol in enumerate(r_cols):
            mx = 9 + c_i * 5
            c.fill_rect(mx, my, mx + 3, my + 2, kr[1])   # miniature black bento box frame
            c.set(mx, my, wh[6])                         # white rice compartment
            c.set(mx + 1, my, wh[6])
            c.set(mx + 2, my, bcol)                      # main dish compartment!
            c.set(mx + 3, my + 1, gr[4])                 # green garnish
            c.hline(mx, mx + 3, my + 2, yl[5])           # yellow price tag strip underneath!

    # 5. Center-Right Unmanned Warm Takeout Pickup Window (x=26..56, y=14..28)
    c.fill_rect(26, 14, 56, 28, dw[1])       # warm lit kitchen interior (NO people!)
    # Short festive red-and-white half-noren valance along window top (y=14..17)
    for nx in range(27, 56):
        panel_sep = (nx - 27) in (7, 14, 21)
        if panel_sep:
            c.vline(nx, 14, 17, dw[0])
        else:
            col = rd[3] if (((nx - 27) // 7) % 2 == 0) else wh[5]
            c.vline(nx, 14, 16, col)
            c.set(nx, 15, wh[6] if col == rd[3] else rd[3])

    # Kitchen background appliances visible inside (commercial stainless rice warmer & stacked trays)
    # Stainless back counter shelf (x=27..55, y=23..28)
    c.hline(27, 55, 23, st[4])
    c.fill_rect(28, 24, 55, 28, st[2])
    # Big commercial round wood-grain/steel electric rice warmer jar ("業務用炊飯ジャー", x=29..35, y=18..23)
    c.fill_rect(29, 19, 35, 23, cd[4])
    c.hline(30, 34, 18, st[5])               # domed stainless rice-cooker lid
    c.set(32, 18, kr[1])                     # lid latch
    c.set(31, 17, wh[6])                     # gentle rice steam wisp!
    # Neat stacks of spare black-and-red bento containers on back shelf (x=38..45, y=19..23)
    for sy in (19, 21):
        c.hline(38, 44, sy, rd[3])
        c.hline(38, 44, sy + 1, kr[1])
    # Right-side sliding glass window pane & aluminum mullion (x=47..55, y=17..28)
    c.vline(47, 17, 28, st[5])
    for gy in range(18, 28):
        for gx in range(48, 56):
            if (gx + gy) in (68, 69, 74):
                c.set(gx, gy, wh[6])         # diagonal window glass gleam
            elif (gx + gy) % 2 == 0:
                c.set(gx, gy, gl[3])

    # 6. Deep 3/4 Warm Cedar Takeout Pickup Counter Shelf (x=4..59, y=28..33)
    _draw_top_plane(c, 4, 28, 59, 33, dw[0], cd[3], cd[4], cd[5], cd[6], wd[2], grain=True)

    # Freshly Packed Makunouchi Bento Boxes & Waribashi Chopstick Stand on Pickup Counter!
    # Open display / freshly packed compartmentalized Makunouchi Bento (x=27..34, y=26..30)
    c.fill_rect(27, 26, 34, 30, kr[0])
    c.stroke_rect(27, 26, 34, 30, rd[3])     # red-lacquer bento rim
    c.fill_rect(28, 27, 30, 29, wh[6])       # fluffy white rice half
    c.set(29, 28, rd[4])                     # classic red umeboshi plum center!
    c.fill_rect(31, 27, 33, 28, or_[4])      # golden fried karaage / salmon
    c.set(31, 29, yl[5])                     # tamagoyaki omelet
    c.set(33, 29, gr[4])                     # broccoli / pickles

    # Stacked Wrapped Takeout Bento Boxes with Yellow Paper Obi Sleeves ready for pickup (x=37..44, y=25..30)
    for by in (28, 25):
        c.fill_rect(37, by, 44, by + 2, kr[1])
        c.hline(38, 43, by, cw[5])           # clear plastic dome lid reflection
        c.fill_rect(39, by, 41, by + 2, yl[5])  # cheerful yellow paper obi wrapper band!

    # Wooden Waribashi Chopstick Holder & Green Tea Bottles on Counter Right (x=48..55, y=25..30)
    c.fill_rect(48, 27, 50, 30, wd[3])
    c.hline(48, 50, 26, cr[6])               # pale wooden chopsticks sticking up
    for tx in (52, 54):
        c.fill_rect(tx, 27, tx + 1, 30, gr[3])   # chilled green tea PET bottles
        c.set(tx, 26, gr[5])

    # 7. Lower Cream Brick-Tile Storefront Apron & "Daily Special Bento" Poster (x=4..59, y=33..42)
    c.fill_rect(4, 33, 59, 42, cr[4])
    c.hline(4, 59, 33, kn[1])                # counter overhang shadow
    for ty in (36, 39):
        c.hline(4, 59, ty, kn[2])
    for tx in range(8, 58, 6):
        c.vline(tx, 34, 35, kn[2])
        c.vline(tx + 3, 37, 38, kn[2])
        c.vline(tx, 40, 42, kn[2])

    # Cheerful Framed "日替り弁当 ¥550" Poster Plaque in Lower Center (x=22..41, y=35..41)
    c.fill_rect(22, 35, 41, 41, rd[3])
    c.fill_rect(23, 36, 40, 40, yl[5])
    c.fill_rect(25, 37, 29, 39, or_[4])      # bento illustration block
    c.set(26, 38, wh[6])
    c.hline(31, 38, 37, dw[0])               # bold price text strokes
    c.hline(32, 38, 39, rd[3])

    c.save("jp-j13-bento-shop-window")


# ==============================================================================
# 8. jp-j13-onigiri-showcase (48x32, 3x2, Class B)
# Warm cedar Japanese specialty onigiri shop glass display lined with plump
# nori-wrapped rice balls topped with salmon, tuna-mayo and umeboshi.
# ==============================================================================
def gen_onigiri_showcase() -> None:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    st_straw = P["straw"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    kr = P["kuro"]
    fl = P["foliage"]
    gr = P["green"]
    rd = P["red"]
    or_ = P["orange"]
    pk = P["pink"]
    yl = P["yellow"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 27, 44, 30, pv[0], pv[1])

    # 2. Warm Natural Hinoki / Cedar Specialty Onigiri Counter Base (x=3..44, y=17..28)
    # Right side small open cedar pickup ledge (x=36..44, y=13..19)
    _draw_top_plane(c, 3, 14, 44, 19, dw[0], cd[4], cd[5], cd[6], cr[6], cd[3], grain=True)

    # 3. Upper 3/4 Cedar-Framed Glass Onigiri Display Case (x=4..36, y=5..17)
    c.fill_rect(4, 5, 36, 17, dw[1])
    # 5px Deep 3/4 Glass Top Roof of Showcase framed in pale cedar (x=4..36, y=5..9)
    c.stroke_rect(4, 5, 36, 9, cd[4])
    c.hline(5, 35, 5, cd[6])
    for y in range(6, 9):
        for x in range(5, 36):
            if (x + y * 2) in (14, 15, 26, 27):
                c.set(x, y, wh[6])           # diagonal glass reflection streak
            else:
                c.set(x, y, gl[5] if (x + y) % 2 == 0 else gl[4])
    c.hline(5, 35, 9, cr[6])                 # front cedar-and-glass top edge highlight

    # Warm Illuminated Interior with Two Stepped Woven-Bamboo Trays (x=5..35, y=10..16)
    c.fill_rect(5, 10, 35, 16, dw[2])
    c.hline(5, 35, 13, st_straw[4])          # upper bamboo tray shelf
    c.hline(5, 35, 16, st_straw[5])          # lower bamboo tray shelf

    # Helper to draw a crisp 5x3 triangular hand-formed Onigiri rice ball with dark nori band & crown topping!
    def draw_onigiri(cx: int, base_y: int, top_col: RGBA) -> None:
        # Plump triangular white rice silhouette:
        #   peak row (base_y - 2): 3px white rice + colorful filling crown dot at cx!
        #   mid row  (base_y - 1): 5px white rice
        #   base row (base_y):     5px white corners + 3px crisp dark roasted nori seaweed wrap!
        c.hline(cx - 1, cx + 1, base_y - 2, wh[6])
        c.set(cx, base_y - 2, top_col)       # signature specialty topping peeking on peak!
        c.hline(cx - 2, cx + 2, base_y - 1, wh[6])
        c.set(cx + 2, base_y - 1, wh[5])     # subtle 3D rice shading on right slope
        c.hline(cx - 2, cx + 2, base_y, wh[5])
        c.hline(cx - 1, cx + 1, base_y, kr[1])   # crisp dark nori seaweed belly band
        c.set(cx, base_y - 1, fl[0])             # nori wrap rising slightly up center front!

    # Upper Row of 5 Specialty Onigiri (Salmon, Umeboshi, Tuna-Mayo, Mentaiko, Takana; base_y=12)
    upper_flavors = [
        (8, or_[4]),     # 鮭 Grilled Salmon
        (14, rd[3]),     # 梅紀州 Umeboshi Pickled Plum
        (20, cr[5]),     # ツナマヨ Tuna-Mayo
        (26, pk[3]),     # 明太子 Spicy Mentaiko Roe
        (32, gr[3]),     # 高菜 Takana Greens
    ]
    for ox, fcol in upper_flavors:
        draw_onigiri(ox, 12, fcol)

    # Lower Front Row of 5 Specialty Onigiri (Ikura, Tenmusu Shrimp, Konbu, Egg-Yolk, Salmon; base_y=15)
    lower_flavors = [
        (8, rd[4]),      # いくら Ikura Roe
        (14, yl[4]),     # 天むす Golden Shrimp Tempura Tenmusu
        (20, dw[3]),     # 昆布 Tsukudani Kombu
        (26, or_[5]),    # 卵黄 Soy-Cured Egg Yolk
        (32, pk[4]),     # 紅鮭 Red Sockeye Salmon
    ]
    for ox, fcol in lower_flavors:
        draw_onigiri(ox, 15, fcol)

    # Tiny vertical wooden flavor name tags ("札") along front glass base at y=16
    for tx in (8, 14, 20, 26, 32):
        c.set(tx + 2, 16, cr[6])

    # 4. Right Cedar Pickup Ledge: Bamboo-Husk Takeout Pack & Hot Green Tea Cup (x=37..43, y=10..17)
    # Folded natural bamboo-sheath ("経木 kyogi") takeout packet tied with twine (x=38..42, y=13..16)
    c.fill_rect(38, 13, 42, 16, st_straw[4])
    c.hline(38, 42, 13, st_straw[5])
    c.vline(40, 13, 16, wd[3])               # rustic hemp string tie
    # Ceramic yunomi green-tea cup behind wrapper (x=39..41, y=10..12)
    c.fill_rect(39, 10, 41, 12, gr[3])
    c.hline(39, 41, 10, gr[5])

    # 5. Lower Slatted Hinoki-Cedar Front Paneling & Traditional Onigiri Crest Sign (x=4..43, y=19..28)
    c.fill_rect(4, 19, 43, 28, dw[0])
    c.hline(4, 43, 19, wd[2])                # overhang shadow
    for x in range(5, 43):
        c.vline(x, 20, 27, cd[5] if (x % 2 == 0) else cd[4])

    # Crisp White Wooden Shop Plaque with Onigiri Triangle Icon ("おにぎり", x=16..31, y=21..26)
    c.fill_rect(16, 21, 31, 26, dw[1])
    c.fill_rect(17, 22, 30, 25, wh[6])
    # Cute pixel onigiri emblem inside plaque (x=18..20, y=22..24)
    c.set(19, 22, dw[1])
    c.hline(18, 20, 23, wh[5])
    c.hline(18, 20, 24, kr[1])
    # Calligraphy strokes ("おにぎり") on plaque right (x=22..29, y=23..24)
    for gx in (22, 25, 28):
        c.vline(gx, 23, 24, dw[0])
        c.set(gx + 1, 23, rd[3] if gx == 22 else dw[0])

    c.hline(4, 43, 28, kr[1])

    c.save("jp-j13-onigiri-showcase")


# ==============================================================================
# 9. jp-j13-melonpan-truck-s (64x48, 4x3, Class A)
# Unmanned cute cream-and-yellow Japanese street food-cart kiosk window
# displaying golden crusty melonpan buns, mini oven and pastel awning. NO people!
# ==============================================================================
def gen_melonpan_truck_s() -> None:
    c = Canvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    fl = P["foliage"]
    tl = P["teal"]
    gl = P["glass"]
    pv = P["pavement"]

    # 1. Street contact shadow under wheeled food-cart kiosk
    c.shadow_rect(3, 43, 60, 46, pv[0], pv[1])

    # 2. Class A Rounded Vanilla-Cream Kiosk Roof Cap & Cute Melonpan/Crepe Signboard (y=1..8)
    # 5px visible 3/4 vanilla-cream cart roof plane (x=5..58, y=3..8)
    c.fill_rect(5, 3, 58, 8, wd[2])
    c.set(5, 3, TRANSPARENT)
    c.set(58, 3, TRANSPARENT)
    c.fill_rect(6, 4, 57, 7, cr[5])
    c.hline(7, 56, 4, wh[6])                 # bright top-left roof highlight

    # Cute Rooftop Bakery Signboard mounted at front of roof ("焼きたて メロンパン", x=13..50, y=1..7)
    c.fill_rect(13, 1, 50, 7, wd[2])
    c.stroke_rect(14, 2, 49, 6, yl[4])
    c.fill_rect(15, 3, 48, 5, cr[6])
    # Round cross-hatched golden Melonpan icon on left of sign (x=16..19, y=2..5)
    c.fill_rect(16, 3, 19, 5, yl[4])
    c.hline(17, 18, 2, yl[5])
    c.set(17, 3, wh[6])
    c.set(18, 4, or_[3])
    # Cute pink strawberry Crepe-cone icon on right of sign (x=44..47, y=2..5)
    c.hline(45, 46, 2, wh[6])
    c.set(45, 2, rd[4])                      # strawberry dot on crepe
    c.hline(45, 46, 3, pk[4])
    c.set(45, 4, yl[4])                      # paper cone tip
    # Distinct cute bakery katakana glyphs ("メロンパン") in center (x=22..41, y=3..5)
    # "メ" (x=22..24)
    c.set(24, 3, wd[3])
    c.set(23, 4, wd[3])
    c.set(22, 5, wd[3])
    c.set(22, 3, or_[3])
    # "ロ" (x=26..28)
    c.stroke_rect(26, 3, 28, 5, wd[3])
    # "ン" (x=30..32)
    c.set(30, 3, wd[3])
    c.set(32, 4, wd[3])
    c.hline(30, 31, 5, wd[3])
    # "パ" (x=34..37)
    c.vline(34, 4, 5, wd[3])
    c.vline(36, 3, 5, wd[3])
    c.set(37, 3, rd[4])
    # "ン" (x=39..41)
    c.set(39, 3, wd[3])
    c.set(41, 4, wd[3])
    c.hline(39, 40, 5, wd[3])

    # 3. Projecting 3/4 Pastel Butter-Yellow, Vanilla-Cream & Mint Striped Awning (x=2..61, y=8..14)
    c.fill_rect(2, 8, 61, 14, wd[2])
    for x in range(3, 61):
        band = ((x - 3) // 4) % 3
        if band == 0:
            top_c, mid_c, sh_c = yl[5], yl[4], yl[3]      # butter yellow stripe
        elif band == 1:
            top_c, mid_c, sh_c = wh[6], cr[6], cr[4]      # vanilla cream stripe
        else:
            top_c, mid_c, sh_c = tl[5], tl[4], tl[3]      # pastel mint-teal stripe!
        c.vline(x, 9, 12, mid_c)
        c.set(x, 9, top_c)
        c.set(x, 13, sh_c)
        # Cute rounded scalloped awning valance at y=14
        if (x // 2) % 2 == 0:
            c.set(x, 14, mid_c)
        else:
            c.set(x, 14, TRANSPARENT if x in (3, 60) else dw[1])

    # Kiosk Side Frame Posts in Warm Vanilla Cream (x=5..7 and x=56..58, y=15..42)
    c.fill_rect(5, 14, 58, 42, wd[2])
    for px in (6, 56):
        c.fill_rect(px, 15, px + 1, 29, cr[5])
        c.vline(px, 15, 29, wh[6])

    # 4. Unmanned Cozy Bakery Kiosk Interior Window (x=8..55, y=15..28 — NO people!)
    c.fill_rect(8, 15, 55, 28, dw[2])
    # Warm pastel tiled back wall & warm bulb string lights along top (y=15..16)
    c.fill_rect(9, 16, 54, 23, kn[1])
    for lx in range(11, 54, 6):
        c.set(lx, 15, wh[6])
        c.set(lx, 16, yl[5])

    # Left Interior: Glowing Mini Stainless Convection Baking Oven! ("焼きたてオーブン", x=9..23, y=18..28)
    c.fill_rect(9, 18, 23, 28, st[1])
    c.hline(10, 22, 18, cw[5])               # 3/4 brushed steel oven top
    c.fill_rect(10, 19, 22, 27, st[4])
    # Glowing amber oven glass window showing baking tray of golden melonpan buns inside! (x=11..19, y=20..25)
    c.fill_rect(11, 20, 19, 25, dw[1])
    c.fill_rect(12, 21, 18, 24, or_[3])
    c.hline(12, 18, 21, yl[5])               # warm oven baking light
    for mx in (13, 16):
        c.fill_rect(mx, 22, mx + 1, 23, yl[4])   # golden melonpan domes baking inside!
        c.set(mx, 22, yl[5])
    c.hline(12, 18, 24, kr[1])               # dark baking sheet tray
    # Oven control dials & red heating indicator on right side (x=20..21, y=20..25)
    c.set(21, 20, rd[4])
    c.set(21, 22, kr[1])
    c.set(21, 24, kr[1])

    # Center Interior: Illuminated 2-Tier Glass Melonpan Showcase! (x=25..44, y=18..28)
    c.fill_rect(25, 18, 44, 28, wd[2])
    c.hline(26, 43, 18, gl[6])               # 3/4 glass showcase top edge
    c.fill_rect(26, 19, 43, 27, dw[1])
    c.hline(26, 43, 23, cd[5])               # upper wooden bakery tray
    c.hline(26, 43, 27, cd[5])               # lower wooden bakery tray

    # Top shelf: 4 Plump Cross-Hatched Golden Butter Melonpan Buns (x=27, 31, 35, 39; y=20..22)
    for bx in (27, 31, 35, 39):
        c.fill_rect(bx, 21, bx + 2, 22, yl[4])
        c.hline(bx, bx + 2, 20, yl[5])
        c.set(bx, 20, wh[6])                 # sugary cookie-crust lattice sparkle!
        c.set(bx + 1, 21, or_[3])            # diamond lattice score shadow
        c.set(bx + 2, 22, or_[3])

    # Bottom shelf: Specialty Uji-Matcha Green Melonpan (x=27, 31) & Strawberry Pink Melonpan (x=35, 39)!
    for bx in (27, 31):
        c.fill_rect(bx, 25, bx + 2, 26, fl[5])
        c.hline(bx, bx + 2, 24, gr[5])
        c.set(bx + 1, 25, gr[3])
    for bx in (35, 39):
        c.fill_rect(bx, 25, bx + 2, 26, pk[4])
        c.hline(bx, bx + 2, 24, pk[5])
        c.set(bx + 1, 25, pk[3])
    # Diagonal white glass reflection across melonpan case
    c.set(30, 19, wh[6])
    c.set(29, 20, wh[6])
    c.set(41, 19, wh[6])

    # Right Interior: Crepe Iron Griddle & Colorful Wrapped Crepe Cone Display Stand! (x=45..54, y=19..28)
    # Round black cast-iron crepe plate (x=46..51, y=25..27) with golden crepe circle
    c.fill_rect(46, 25, 51, 27, kr[1])
    c.fill_rect(47, 25, 50, 26, cr[5])
    # Acrylic stand holding 3 pastel paper-cone Crepes topped with whipped cream, strawberries & banana! (x=46..54, y=19..24)
    for cx_cr, accent in ((47, rd[4]), (50, yl[4]), (53, fl[5])):
        c.set(cx_cr, 19, accent)             # strawberry / banana / matcha topping
        c.set(cx_cr, 20, wh[6])              # whipped cream crown
        c.vline(cx_cr, 21, 23, pk[5] if cx_cr != 50 else cr[6])  # pastel paper cone!

    # 5. Deep 3/4 Honey-Wood & Cream Kiosk Serving Counter Ledge (x=4..59, y=28..32)
    _draw_top_plane(c, 4, 28, 59, 32, wd[2], cr[4], cr[5], cr[6], wh[6], cd[3])
    # Cute pink/white paper melonpan takeout bags stack on left counter edge (x=8..12, y=26..29)
    c.fill_rect(8, 27, 11, 29, pk[5])
    c.hline(8, 11, 27, wh[6])

    # 6. Cute Butter-Yellow & Cream Vertical-Ribbed Food-Cart Lower Skirt + Wheels! (x=5..58, y=32..45)
    c.fill_rect(6, 33, 57, 41, yl[4])
    c.hline(6, 57, 32, cd[3])                # counter overhang shadow
    for x in range(6, 58):
        if x % 3 == 0:
            c.vline(x, 33, 41, yl[3])        # vertical beadboard groove
        elif x % 3 == 1:
            c.vline(x, 33, 41, yl[5])        # butter-yellow rib highlight
    # Pastel cream trim molding along bottom skirt at y=41
    c.hline(6, 57, 41, cr[6])

    # Framed Cute Menu Placard on Center Skirt ("MELONPAN & CREPE", x=21..42, y=34..40)
    c.fill_rect(21, 34, 42, 40, wd[3])
    c.fill_rect(22, 35, 41, 39, wh[6])
    c.fill_rect(24, 36, 26, 38, yl[4])       # mini melonpan illustration
    c.set(25, 36, or_[4])
    c.hline(29, 38, 36, wd[3])               # menu text lines
    c.hline(29, 36, 38, pk[3])

    # Cute Vintage Food-Cart Wheels with Vanilla-Cream Hubcaps on Bottom Left & Right! (y=39..45)
    for wx in (10, 48):
        # Dark wheel-arch recess
        c.fill_rect(wx - 1, 39, wx + 5, 42, dw[0])
        c.hline(wx - 1, wx + 5, 39, cr[6])   # cream fender trim arch
        # Rubber tire & pastel cream hubcap (x=wx..wx+4, y=40..45)
        c.fill_rect(wx, 40, wx + 4, 45, kr[0])
        c.fill_rect(wx + 1, 41, wx + 3, 44, kr[2])
        c.fill_rect(wx + 1, 42, wx + 2, 43, cr[6])   # cream vintage hubcap!

    c.save("jp-j13-melonpan-truck-s")


# ==============================================================================
# 10. jp-j13-wait-list-stand (32x48, 2x3, Class A)
# Japanese restaurant entrance wooden podium holding a clipboard waiting-list
# sheet and pen beside a neat folding waiting stool.
# ==============================================================================
def gen_wait_list_stand() -> None:
    c = Canvas(32, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    pv = P["pavement"]

    # 1. Ground contact shadows under wooden waiting-list podium (left) and folding waiting stool (right)
    c.shadow_rect(2, 42, 17, 46, pv[0], pv[1])
    c.shadow_rect(18, 42, 30, 46, pv[0], pv[1])

    # 2. Left: Traditional Japanese Restaurant Wooden Waiting-List Podium ("順番待ち記帳台", x=2..17, y=10..44)
    # 3/4 Weighted Rectangular Wooden Podium Base Box first (x=3..16, y=38..44)
    # 4px visible 3/4 top surface (y=38..41) + 1px front bevel (y=42) + 2px base plinth (y=43..44)
    _draw_top_plane(c, 3, 38, 16, 43, dw[0], wd[3], cd[3], cd[4], cd[5], wd[2])
    c.fill_rect(3, 43, 16, 44, dw[0])
    c.hline(4, 15, 43, wd[2])

    # Sturdy Square Cedar Pedestal Column rising from the base (x=7..12, y=22..40)
    c.fill_rect(7, 22, 12, 40, dw[0])
    c.fill_rect(8, 23, 10, 39, cd[4])        # lit left/front face of cedar post
    c.vline(8, 23, 39, cd[5])                # left edge highlight
    c.vline(11, 23, 39, wd[2])               # shaded right face edge

    # Crisp Wooden "順番待ち" ("Waiting List") Plaque mounted on upper column front (x=5..14, y=24..29)
    c.fill_rect(5, 24, 14, 29, dw[0])
    c.fill_rect(6, 25, 13, 28, cr[5])
    c.hline(6, 13, 25, cr[6])
    c.hline(7, 12, 26, dw[1])                # kanji stroke line 1
    c.hline(8, 11, 27, rd[3])                # crimson accent line 2

    # Deep 3/4 Slanted Rectangular Wooden Lectern Reading Board Top! (x=2..17, y=10..22 — 10px visible top surface!)
    _draw_top_plane(c, 2, 10, 17, 21, dw[0], fw[2], cd[4], cd[5], cd[6], wd[2], grain=True)
    # Raised wooden bottom book-stop lip along front of slanted lectern (y=20..22)
    c.fill_rect(2, 21, 17, 22, dw[0])
    c.hline(3, 16, 21, wd[3])

    # Crisp White Waiting-List Clipboard Sheet resting on the 3/4 Podium Top (x=4..13, y=12..19)
    c.fill_rect(4, 12, 13, 19, wh[6])
    c.vline(13, 12, 19, cw[4])               # paper right edge shade
    # Silver spring metal clipboard clip at top center of paper (x=7..10, y=11..12)
    c.fill_rect(7, 11, 10, 12, st[5])
    c.hline(8, 9, 11, cw[5])
    # Red header bar & ruled customer name lines on the waiting sheet!
    c.hline(5, 12, 13, rd[4])                # red table header strip
    # 2 written customer entries + 2 blank ruled lines below:
    c.hline(5, 9, 15, dw[1])                 # customer name 1 ("田中 2名")
    c.set(11, 15, dw[2])
    c.hline(5, 8, 17, dw[1])                 # customer name 2 ("佐藤 4名")
    c.set(11, 17, dw[2])
    c.hline(5, 12, 18, cw[3])                # blank ruled grid line

    # Red-Capped Ballpoint Pen in Tiny Brass Pen-Cup on Right Edge of Board (x=15, y=13..18)
    c.fill_rect(14, 17, 15, 18, yl[4])       # small brass pen holder socket
    c.vline(15, 14, 16, wh[6])               # white pen barrel angled upright
    c.set(15, 13, rd[4])                     # bright red pen clicker cap!

    # 3. Right: Neat Front-Facing 3/4 Folding Wooden & Crimson-Cushion Waiting Stool/Chair (x=19..29, y=25..44)
    # Strictly follows view34-guide.png: 5px deep 3/4 seat top plane + front/back offset legs (NEVER side-elevation!)
    # Back legs (further back & shaded, ending at y=42)
    c.vline(20, 37, 42, dw[1])
    c.vline(28, 37, 42, dw[1])
    c.hline(21, 27, 40, wd[2])               # rear stretcher bar

    # Compact Slatted Cedar Low Backrest (front-facing 3/4: x=19..29, y=25..31)
    c.fill_rect(19, 25, 29, 27, dw[0])
    c.hline(20, 28, 25, cd[6])               # 2px 3/4 top backrest rail highlight
    c.hline(20, 28, 26, cd[4])
    # Vertical side posts + open gap + middle slat (x=20, 28)
    c.vline(20, 27, 32, cd[4])
    c.vline(28, 27, 32, wd[3])
    c.hline(21, 27, 29, cd[4])               # middle horizontal cedar slat
    c.hline(21, 27, 30, wd[2])

    # 5px Deep 3/4 Padded Crimson-Red Vinyl/Canvas Waiting Seat Cushion! (x=19..29, y=32..38)
    c.fill_rect(19, 32, 29, 38, dw[0])
    c.fill_rect(20, 33, 28, 36, rd[3])       # 5px visible 3/4 seat top plane (y=32..36)
    c.hline(20, 27, 32, rd[4])               # top-left lit cushion edge
    c.set(20, 33, rd[5])
    c.hline(20, 28, 36, rd[4])               # front cushion bevel highlight
    c.hline(20, 28, 37, cd[4])               # warm wooden seat frame apron

    # Front folding wooden legs (closer & brighter, ending at y=44) + front footrest bar
    c.vline(19, 38, 44, dw[0])
    c.vline(20, 38, 44, cd[5])               # lit front-left cedar leg
    c.vline(28, 38, 44, cd[4])               # lit front-right cedar leg
    c.vline(29, 38, 44, dw[0])
    c.hline(21, 27, 42, cd[4])               # front wooden footrest rung

    c.save("jp-j13-wait-list-stand")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j13-famires-booth-rd", 4, 2, "B"),
    ("jp-j13-famires-drink-bar", 4, 3, "A"),
    ("jp-j13-famires-salad-bar", 4, 2, "B"),
    ("jp-j13-famires-register", 3, 2, "B"),
    ("jp-j13-matcha-cafe-cnt", 4, 2, "B"),
    ("jp-j13-pancake-cafe-tbl", 3, 2, "B"),
    ("jp-j13-bento-shop-window", 4, 3, "A"),
    ("jp-j13-onigiri-showcase", 3, 2, "B"),
    ("jp-j13-melonpan-truck-s", 4, 3, "A"),
    ("jp-j13-wait-list-stand", 2, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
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
        "J13 Ramen, Izakaya, Sushi & Dining - Batch j13_b07 Famires, Matcha Cafe & Bento Shop (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (280 - up.height) // 2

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

        short_label = name.replace("jp-j13-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_famires_booth_rd()
    gen_famires_drink_bar()
    gen_famires_salad_bar()
    gen_famires_register()
    gen_matcha_cafe_cnt()
    gen_pancake_cafe_tbl()
    gen_bento_shop_window()
    gen_onigiri_showcase()
    gen_melonpan_truck_s()
    gen_wait_list_stand()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
