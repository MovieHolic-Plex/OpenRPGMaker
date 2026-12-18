#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J13 Ramen, Izakaya, Sushi, Yakitori & Okonomiyaki — Batch j13_b06
(규동·우동·소바·카레·정식집(쇼쿠도) 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned gyudon counter, udon self-serve line,
    curry bar counter, tonkatsu fryer counter, shokudo 4p table, and soba noren entrance!)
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


def _draw_round_stool(
    c: Canvas,
    cx: int,
    y_seat: int,
    y_bot: int,
    seat_out: RGBA,
    seat_dk: RGBA,
    seat_md: RGBA,
    seat_hi: RGBA,
    leg_mode: str = "chrome",
) -> None:
    """
    Draws a 3/4 round fast-food or bar stool with a >=5px tall elliptical seat cap
    (y_seat..y_seat+4) and pedestal or 4-legged support down to y_bot.
    """
    st = P["steel"]
    cw = P["coolwhite"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]

    # Pedestal or wooden legs drawn first under seat
    if leg_mode == "chrome":
        # Floor disk flange
        c.hline(cx - 3, cx + 3, y_bot, st[1])
        c.hline(cx - 2, cx + 2, y_bot - 1, st[4])
        c.set(cx - 1, y_bot - 1, cw[5])
        # Center chrome cylinder post
        for ly in range(y_seat + 5, y_bot):
            c.set(cx - 1, ly, cw[5])
            c.set(cx, ly, st[4])
            c.set(cx + 1, ly, st[1])
        # Footrest ring
        c.hline(cx - 2, cx + 2, y_seat + 7, st[3])
        c.set(cx - 2, y_seat + 7, cw[5])
    else:
        # 4 depth-staggered wooden bar stool legs
        c.vline(cx - 1, y_seat + 5, y_bot - 2, wd[2])
        c.vline(cx + 1, y_seat + 5, y_bot - 2, wd[2])
        c.fill_rect(cx - 3, y_seat + 5, cx - 2, y_bot, cd[4])
        c.vline(cx - 4, y_seat + 5, y_bot, dw[0])
        c.fill_rect(cx + 2, y_seat + 5, cx + 3, y_bot, wd[4])
        c.vline(cx + 4, y_seat + 5, y_bot, dw[0])
        c.hline(cx - 2, cx + 2, y_bot - 2, cd[5])

    # 5px tall 3/4 round cushion seat cap (y_seat .. y_seat+4)
    c.hline(cx - 2, cx + 2, y_seat, seat_out)
    c.hline(cx - 3, cx + 3, y_seat + 1, seat_md)
    c.set(cx - 4, y_seat + 1, seat_out)
    c.set(cx + 4, y_seat + 1, seat_out)
    c.hline(cx - 2, cx + 1, y_seat + 1, seat_hi)

    c.hline(cx - 3, cx + 3, y_seat + 2, seat_md)
    c.set(cx - 4, y_seat + 2, seat_out)
    c.set(cx + 4, y_seat + 2, seat_out)
    c.hline(cx - 3, cx, y_seat + 2, seat_hi)
    c.set(cx + 3, y_seat + 2, seat_dk)

    # Cushion front rim & underside bevel
    c.hline(cx - 3, cx + 3, y_seat + 3, seat_dk)
    c.set(cx - 4, y_seat + 3, seat_out)
    c.set(cx + 4, y_seat + 3, seat_out)
    c.hline(cx - 2, cx + 1, y_seat + 3, seat_md)
    c.hline(cx - 3, cx + 3, y_seat + 4, seat_out)


# ==============================================================================
# 1. jp-j13-gyudon-u-counter (64x32, 4x2, Class B)
# Unmanned bright orange-and-wood Japanese gyudon beef-bowl fast-food counter
# with round stools, red pickled ginger jars, shichimi spice and beef bowls.
# NO people!
# ==============================================================================
def gen_gyudon_u_counter() -> None:
    c = Canvas(64, 32)
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    pk = P["pink"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    ch = P["cha"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    gr = P["green"]
    nv = P["navy"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow under counter & 3 round fast-food stools
    c.shadow_rect(3, 22, 61, 26, pv[0], pv[1])
    for sx in (13, 32, 51):
        c.shadow_oval(float(sx), 29.0, 4.4, 1.8, pv[0], pv[1])

    # 2. Bright Orange-and-Wood Gyudon Chain U-Front Counter Body (x=2..61, y=4..25)
    # Iconic Yoshinoya/Matsuya style: vibrant orange rear service riser + warm wood & orange-trimmed 10px 3/4 countertop!
    _draw_top_plane(c, 2, 5, 61, 14, dw[0], cd[4], cd[5], cr[5], cr[6], dw[1], grain=True)
    # Signature bright orange inner service border & side U-wing returns!
    c.hline(3, 60, 5, or_[2])
    c.hline(3, 60, 6, or_[4])
    c.hline(4, 59, 7, or_[5])
    # Left & right subtle U-counter side return trims in bright chain-orange
    c.fill_rect(3, 6, 5, 12, or_[4])
    c.vline(5, 7, 12, or_[5])
    c.fill_rect(58, 6, 60, 12, or_[3])
    c.vline(58, 7, 12, or_[4])
    # Bright orange front bullnose trim along y=13
    c.hline(3, 60, 13, or_[4])
    c.hline(5, 50, 13, or_[5])

    # Front vertical apron: alternating warm birch/cedar wood panels & bright orange brand stripe (y=15..25)
    c.fill_rect(3, 15, 60, 24, cd[4])
    c.stroke_rect(3, 15, 60, 25, dw[0])
    # Vibrant orange upper brand band across the counter front (y=15..17)
    c.hline(4, 59, 15, or_[3])
    c.hline(4, 59, 16, or_[4])
    c.hline(4, 59, 17, or_[2])
    # Clean wood vertical panel seams & recessed dark stainless kickplate
    for vx in range(10, 58, 8):
        c.vline(vx, 18, 22, wd[3])
        c.vline(vx + 1, 18, 22, cd[6])
    c.fill_rect(4, 23, 59, 24, st[1])
    c.hline(5, 58, 22, st[4])  # chrome foot bar

    # 3. Signature Gyudon Counter Condiments (y=2..9) — Red Pickled Ginger Jars & Shichimi!
    # Two clear-lidded containers packed with ruby-red Beni-Shoga (pickled ginger) + silver mini tongs!
    for gx in (15, 41):
        c.fill_rect(gx, 4, gx + 4, 8, st[1])
        c.hline(gx, gx + 4, 4, cw[5])  # hinged silver/clear lid top
        # Vivid red pickled ginger visible inside transparent box!
        c.fill_rect(gx + 1, 5, gx + 3, 7, rd[3])
        c.set(gx + 1, 5, rd[4])
        c.set(gx + 2, 6, pk[3])
        c.set(gx + 3, 5, rd[5])
        # Tiny silver ginger tongs resting on rim
        c.set(gx + 4, 3, wh[6])
        c.set(gx + 4, 4, st[5])

    # Shichimi Togarashi red spice shakers + soy bottles beside each ginger box
    for spx in (21, 47):
        # Red shichimi spice bottle
        c.fill_rect(spx, 4, spx + 1, 7, rd[4])
        c.hline(spx, spx + 1, 3, kr[0])  # dark shaker cap
        c.set(spx, 5, wh[6])             # tiny white label
        # Dark soy/dressing bottle
        c.fill_rect(spx + 3, 4, spx + 4, 7, dw[1])
        c.set(spx + 3, 3, or_[4])

    # Center back: Black chopstick & napkin dispenser box + chilled water pitcher (x=27..38, y=2..8)
    c.fill_rect(27, 4, 32, 8, kr[1])
    c.stroke_rect(27, 4, 32, 8, kr[0])
    c.hline(28, 31, 5, cr[6])  # pale wooden waribashi chopsticks
    c.hline(28, 31, 6, cd[5])
    c.fill_rect(28, 3, 30, 4, wh[6])  # white paper napkins sticking up

    # Frosted chilled water pitcher with ice cubes (x=34..37, y=2..8)
    c.fill_rect(34, 3, 37, 7, gl[5])
    c.vline(34, 3, 7, wh[6])
    c.hline(34, 37, 2, kr[1])  # dark pouring lid
    c.set(35, 5, wh[6])        # ice cube glint
    c.set(38, 4, st[4])        # pitcher handle
    c.set(38, 5, st[4])

    # 4. Three Appetizing Steaming Gyudon Beef Bowls on Trays Aligned with Stools (NO people!)
    bowl_specs = [
        (7, False),   # Left seat: classic nami-mori gyudon + miso soup
        (26, True),   # Center seat: tama-gyudon topped with glossy raw orange egg yolk!
        (48, False),  # Right seat: negi-gyudon with green scallions & red beni-shoga!
    ]
    for bx, has_egg in bowl_specs:
        # Black non-slip fast-food serving tray (8x5px, y=8..12)
        c.fill_rect(bx, 8, bx + 8, 12, kr[1])
        c.hline(bx, bx + 8, 12, kr[0])
        # Patterned ceramic gyudon donburi bowl (x=bx+1..bx+5, y=7..11)
        c.fill_rect(bx + 1, 7, bx + 5, 11, wh[6])
        c.hline(bx + 1, bx + 5, 10, nv[3])  # traditional blue/orange rim pattern
        c.set(bx + 3, 10, or_[4])
        c.hline(bx + 2, bx + 4, 11, cw[3])  # bowl foot
        # Simmered marbled gyudon beef & onion pile on top (y=7..9)
        c.hline(bx + 1, bx + 5, 8, ch[5])
        c.hline(bx + 2, bx + 4, 7, cd[5])
        c.set(bx + 1, 8, ch[3])
        c.set(bx + 4, 8, fw[5])  # translucent simmered onion
        c.set(bx + 2, 9, wh[6])  # peek of fluffy white rice
        c.set(bx + 4, 9, ch[4])
        if has_egg:
            # Glossy golden-orange raw egg yolk center!
            c.set(bx + 3, 8, or_[4])
            c.set(bx + 3, 7, yl[5])
        else:
            # Pinch of bright red beni-shoga ginger & green onion
            c.set(bx + 3, 8, rd[4])
            c.set(bx + 2, 8, gr[4])
        # Small black-red miso soup bowl beside donburi on tray (bx+6..bx+7, y=9..11)
        c.fill_rect(bx + 6, 9, bx + 7, 11, kr[0])
        c.hline(bx + 6, bx + 7, 9, fw[4])  # warm miso soup surface
        c.set(bx + 7, 9, gr[4])            # tiny green wakame/scallion

    # 5. Three Round Bright-Orange Cushioned Chrome Fast-Food Stools (cx=13, 32, 51)
    for sx in (13, 32, 51):
        _draw_round_stool(
            c,
            sx,
            y_seat=18,
            y_bot=29,
            seat_out=or_[0],
            seat_dk=or_[2],
            seat_md=or_[4],
            seat_hi=or_[5],
            leg_mode="chrome",
        )

    c.save("jp-j13-gyudon-u-counter")


# ==============================================================================
# 2. jp-j13-soba-noodle-stone (48x32, 3x2, Class B)
# Artisan Japanese soba noodle-making showcase table featuring a turning grey
# stone buckwheat mill, flour-dusted wooden kneading board and long rolling pin.
# ==============================================================================
def gen_soba_noodle_stone() -> None:
    c = Canvas(48, 32)
    sn = P["stone"]
    cn = P["concrete"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    rd = P["red"]
    st = P["steel"]
    cw = P["coolwhite"]
    sw = P["straw"]
    pv = P["pavement"]

    # 1. Ground contact shadow under artisan sobauchi workbench
    c.shadow_rect(3, 25, 45, 29, pv[0], pv[1])

    # 2. Heavy Hinoki/Cedar Soba-Making Workbench Base & Lower Storage Shelf (x=2..45, y=7..28)
    # Deep 3/4 artisan timber tabletop (x=2..45, y=7..17 -> 11px deep!)
    _draw_top_plane(c, 2, 7, 45, 17, dw[0], cd[3], cd[4], cd[5], cd[6], dw[1], grain=True)

    # Front timber apron & 4 sturdy square timber legs (y=18..28)
    c.fill_rect(3, 18, 44, 20, wd[3])
    c.stroke_rect(3, 18, 44, 20, dw[0])
    c.hline(4, 43, 18, cd[4])

    # Back legs (darker, y=21..26)
    for blx in (7, 39):
        c.fill_rect(blx, 21, blx + 1, 26, dw[2])

    # Lower slatted wooden storage shelf (x=5..42, y=23..25)
    c.fill_rect(5, 23, 42, 24, wd[3])
    c.hline(5, 42, 23, cd[4])
    c.hline(5, 42, 25, dw[0])
    # Items on lower shelf: tied white/craft buckwheat flour sack (left) & stacked cedar kiban soba boxes (right)
    c.fill_rect(9, 20, 16, 23, cr[5])
    c.hline(10, 15, 20, wh[6])
    c.hline(11, 14, 21, rd[3])  # red soba-ko stamp on flour sack
    # Stacked shallow cedar noodle resting boxes (namabako / kiban)
    c.fill_rect(25, 20, 38, 23, cd[5])
    c.hline(25, 38, 21, dw[1])
    c.hline(25, 38, 22, cd[6])

    # Front thick hinoki legs (x=3..5 & x=42..44, y=20..28)
    for flx in (3, 42):
        c.fill_rect(flx, 20, flx + 2, 28, dw[0])
        c.vline(flx + 1, 20, 27, cd[5])
        c.vline(flx + 2, 20, 27, wd[4])

    # 3. LEFT SIDE: Traditional Turning Grey Granite Stone Buckwheat Mill (Ishiusu) (x=4..19, y=2..15)
    # Wide round carved stone flour-catching tray basin (x=4..19, y=9..15)
    c.fill_ellipse(11.5, 12.2, 7.4, 3.0, sn[0])
    c.fill_ellipse(11.5, 11.8, 6.8, 2.5, sn[2])
    # Freshly ground pale buckwheat soba-ko flour ring collected in the stone trough!
    c.fill_ellipse(11.5, 11.8, 6.0, 2.0, cr[5])
    c.hline(7, 16, 12, wh[6])
    c.set(11, 14, wh[6])  # front spout spilling a pinch of white buckwheat flour

    # Lower stationary granite millstone drum (x=6..17, y=8..12)
    c.fill_rect(6, 8, 17, 11, sn[3])
    c.vline(6, 8, 11, sn[0])
    c.vline(17, 8, 11, sn[0])
    c.vline(7, 8, 11, sn[4])
    c.vline(16, 8, 11, sn[1])
    c.hline(7, 16, 12, sn[0])
    # Dark grinding seam between upper & lower millstones (y=9) with fine white flour dust!
    c.hline(7, 16, 9, sn[0])
    c.set(8, 9, wh[5])
    c.set(11, 9, cr[6])
    c.set(14, 9, wh[5])

    # Upper rotating grey granite millstone cylinder with >=6px 3/4 elliptical top cap (x=6..17, y=3..8)
    c.fill_ellipse(11.5, 5.5, 5.6, 2.6, sn[0])
    c.fill_ellipse(11.5, 5.4, 4.9, 2.0, cn[4])
    # Radial carved stone dressing grooves & top-left highlight on upper stone cap
    c.hline(8, 13, 4, cn[5])
    c.set(9, 6, sn[3])
    c.set(14, 5, sn[3])
    c.hline(7, 16, 8, sn[2])  # upper drum front face above grinding seam
    c.hline(8, 12, 8, cn[4])
    # Dark buckwheat grain feed hopper hole on top cap
    c.fill_rect(11, 5, 12, 5, dw[0])
    c.set(10, 5, sw[3])  # buckwheat hull grain beside hole

    # Vertical wooden turning peg handle mounted on outer rim of upper millstone (x=15..16, y=1..6)
    c.fill_rect(15, 2, 16, 5, wd[4])
    c.vline(15, 2, 5, fw[5])
    c.hline(15, 16, 1, cd[6])
    c.set(16, 5, dw[0])

    # 4. RIGHT SIDE: Flour-Dusted Hinoki Kneading Board (Noshi-ita), Buckwheat Dough & Long Rolling Pin (x=21..43, y=5..15)
    # Raised pale-hinoki noshi-ita board (x=21..43, y=6..15)
    c.fill_rect(21, 6, 43, 15, cr[5])
    c.stroke_rect(21, 6, 43, 15, cd[2])
    c.hline(22, 42, 7, cr[6])   # wood board top-left light
    c.hline(22, 42, 14, cd[4])  # front edge thickness of kneading board

    # White uchiko dusting flour scattered on corners of board + tiny ceramic flour shaker cup (x=22..24, y=5..7)
    c.fill_rect(22, 5, 24, 7, wh[5])
    c.hline(22, 24, 5, wh[6])
    c.set(25, 8, wh[6])
    c.set(26, 13, wh[6])
    c.set(41, 8, wh[6])

    # Rolled thin square/oval sheet of speckled grey-tan buckwheat soba dough (x=25..37, y=8..13)
    c.fill_rect(26, 8, 36, 13, sn[5])
    c.fill_rect(25, 9, 37, 12, kn[4])
    # Subtle buckwheat hoshi flecks & white flour dusting across dough sheet
    c.hline(27, 34, 9, sn[6])
    c.set(28, 10, wh[6])
    c.set(31, 11, sn[3])
    c.set(34, 10, wh[6])
    c.set(29, 12, sn[4])

    # Long slender wooden soba rolling pin (Menbou) resting diagonally/horizontally across the dough (x=23..39, y=10..11)
    c.hline(23, 39, 10, fw[5])
    c.hline(23, 39, 11, wd[4])
    c.set(23, 10, cd[6])  # left rounded endcap
    c.set(39, 11, dw[1])  # right shaded tip
    # Flour dust on center of rolling pin
    c.hline(29, 33, 10, cr[6])

    # Far-right of board (x=38..42, y=8..13): Rectangular steel Soba-kiri Cleaver Knife & Red Lacquer Komaita Guide!
    c.fill_rect(38, 9, 40, 12, rd[2])   # red-lacquered komaita noodle guide block
    c.hline(38, 40, 9, rd[4])
    c.fill_rect(40, 9, 42, 12, cw[5])   # wide rectangular soba-bocho steel blade
    c.vline(42, 9, 12, st[3])
    c.hline(40, 41, 13, cd[5])          # wooden bolster handle extending south

    c.save("jp-j13-soba-noodle-stone")


# ==============================================================================
# 3. jp-j13-udon-self-line (64x32, 4x2, Class B)
# Unmanned self-serve Sanuki udon cafeteria stainless tray slide lined with
# golden shrimp/vegetable tempura baskets, tongs and green onion bowl. NO people!
# ==============================================================================
def gen_udon_self_line() -> None:
    c = Canvas(64, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    fl = P["foliage"]
    sw = P["straw"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow under counter & front tray-slide brackets
    c.shadow_rect(3, 24, 61, 28, pv[0], pv[1])

    # 2. Main Sanuki Udon Self-Serve Wooden & Stainless Counter Body (x=2..61, y=5..26)
    # Deep 3/4 Brushed Stainless & Hinoki Wood Top Deck (x=2..61, y=5..14: 10px deep)
    _draw_top_plane(c, 2, 5, 61, 14, st[0], st[3], st[4], st[5], cw[5], st[1], grain=False)
    # Warm cedar wood top framing along back & left/right ends
    c.hline(3, 60, 5, dw[0])
    c.hline(3, 60, 6, cd[5])

    # Front vertical Japanese cedar slat paneling beneath tray slide (x=3..60, y=18..26)
    c.fill_rect(3, 18, 60, 25, cd[4])
    c.stroke_rect(3, 18, 60, 26, dw[0])
    for vx in range(5, 59, 3):
        c.vline(vx, 19, 24, cd[5])
        c.vline(vx + 2, 19, 24, wd[3])
    # Dark recessed stainless toe-kick at y=25
    c.hline(4, 59, 25, st[1])

    # 3. Iconic 3-Rail Stainless-Steel Cafeteria Tray Slide Mounted Across Front! (x=2..61, y=14..18)
    c.fill_rect(2, 14, 61, 18, st[2])
    c.hline(2, 61, 14, cw[5])  # gleaming front rail #1
    c.hline(2, 61, 16, st[6])  # gleaming middle rail #2
    c.hline(2, 61, 18, cw[4])  # gleaming outer rail #3
    c.hline(2, 61, 19, dw[1])  # cast shadow of tray slide onto cedar slats below
    # Support brackets spaced along tray slide
    for bx in (8, 24, 40, 55):
        c.vline(bx, 14, 18, st[0])
        c.vline(bx + 1, 14, 18, cw[5])

    # Two Unmanned Cafeteria Trays Resting on the Stainless Tray Slide! (NO people!)
    # Left tray (x=9..17, y=13..17): black tray with small white tempura dish ready for picking
    c.fill_rect(9, 13, 17, 17, kr[1])
    c.stroke_rect(9, 13, 17, 17, kr[0])
    c.fill_rect(11, 14, 15, 16, wh[6])
    c.set(13, 15, or_[4])  # one picked golden shrimp tempura already on plate!
    c.set(14, 15, rd[4])

    # Right tray (x=45..55, y=13..17): red-black lacquer tray holding a hot bowl of Sanuki Kake-Udon!
    c.fill_rect(45, 13, 55, 17, rd[1])
    c.stroke_rect(45, 13, 55, 17, kr[0])
    # Thick white ceramic udon bowl (x=47..52, y=12..16)
    c.fill_rect(47, 12, 52, 16, wh[6])
    c.hline(48, 51, 16, cw[3])
    # Thick white udon noodles swimming in golden dashi broth + green negi & pink kamaboko!
    c.hline(48, 51, 13, yl[4])
    c.set(48, 13, wh[6])
    c.set(49, 14, wh[6])
    c.set(50, 13, gr[4])
    c.set(51, 14, pk[4])

    # 4. Tiered Tempura Display Baskets & Silver Tongs on Main Counter (x=5..43, y=3..12)
    # Angled dark stainless warming riser platform (x=4..43, y=4..12)
    c.fill_rect(4, 5, 43, 12, st[2])
    c.stroke_rect(4, 5, 43, 12, st[0])

    # 4 Woven Bamboo Tempura Baskets lined with crinkled cream-white oil-absorbing washi paper:
    def draw_tempura_basket(bx1: int, bx2: int) -> None:
        c.fill_rect(bx1, 4, bx2, 11, sw[3])
        c.stroke_rect(bx1, 4, bx2, 11, wd[2])
        c.hline(bx1 + 1, bx2 - 1, 4, sw[4])
        # Crinkled oil-absorbing paper liner (soft cream base + crisp white top corners so golden tempura pops!)
        c.fill_rect(bx1 + 1, 5, bx2 - 1, 10, cr[5])
        c.set(bx1 + 1, 5, wh[6])
        c.set(bx2 - 1, 5, wh[6])
        c.hline(bx1 + 1, bx2 - 1, 10, cr[4])

    # Basket 1 (x=5..13, y=4..11): Golden Ebi (Shrimp) Tempura with bright red tails!
    draw_tempura_basket(5, 13)
    for tx in (7, 9, 11):
        c.vline(tx, 6, 9, or_[4])
        c.set(tx, 6, yl[5])
        c.set(tx, 9, or_[3])
        c.set(tx, 5, rd[3])  # crispy red shrimp tail!

    # Basket 2 (x=15..23, y=4..11): Tall Crispy Vegetable Kakiage Fritters!
    draw_tempura_basket(15, 23)
    for kx, ky in ((17, 6), (20, 6), (17, 8), (20, 8)):
        c.fill_rect(kx, ky, kx + 1, ky + 1, or_[4])
        c.set(kx, ky, yl[5])
        c.set(kx + 1, ky + 1, or_[3])
        c.set(kx, ky + 1, fl[4])  # green mitsuba/onion shreds in kakiage!

    # Basket 3 (x=25..33, y=4..11): Chikuwa Isobe (seaweed-flecked fishcake) & Sweet Potato Tempura!
    draw_tempura_basket(25, 33)
    c.fill_rect(27, 6, 28, 9, or_[4])
    c.set(27, 6, yl[5])
    c.set(27, 7, fl[2])  # aonori seaweed fleck on chikuwa tempura
    c.set(28, 8, fl[2])
    c.fill_rect(30, 6, 31, 9, yl[4])
    c.set(30, 6, rd[2])  # purple-red sweet potato skin edge
    c.set(31, 9, or_[3])

    # Basket 4 (x=35..42, y=4..11): Tori-ten (fried chicken) & Green Shiso/Pepper Tempura!
    draw_tempura_basket(35, 42)
    c.fill_rect(37, 6, 38, 9, or_[3])
    c.set(37, 6, yl[5])
    c.set(38, 7, or_[4])
    c.fill_rect(39, 6, 40, 9, fl[4])
    c.set(40, 7, yl[4])  # light batter coat on green shiso leaf

    # Two gleaming stainless-steel self-serve tempura tongs in front of baskets (y=11..12)
    for tgx in (13, 33):
        c.hline(tgx, tgx + 3, 12, cw[5])
        c.set(tgx, 11, wh[6])
        c.set(tgx + 3, 11, st[4])

    # Tiny white plastic stand-up tempura price tags behind baskets (y=2..4)
    for ptx in (8, 18, 28, 38):
        c.fill_rect(ptx, 2, ptx + 2, 4, wh[6])
        c.set(ptx + 1, 3, rd[3])

    # 5. Right End: Free Self-Serve Topping Bowls (Chopped Green Negi, Golden Tenkasu & Hot Dashi Tap!) (x=45..59)
    # Big chilled stainless bowl of freshly chopped bright-green scallions (Negi) (x=45..50, y=6..11)
    c.fill_ellipse(47.5, 8.8, 2.8, 2.0, st[1])
    c.fill_ellipse(47.5, 8.5, 2.2, 1.5, gr[4])
    c.set(47, 8, gr[5])
    c.set(48, 8, fl[6])
    c.set(49, 9, fl[4])
    c.set(50, 7, cw[5])  # small silver spoon handle sticking out

    # Bowl of golden crispy Tenkasu (agedama tempura crumbs) (x=51..55, y=6..11)
    c.fill_ellipse(53.0, 8.8, 2.4, 1.9, st[1])
    c.fill_ellipse(53.0, 8.5, 1.9, 1.4, yl[5])
    c.set(53, 8, cr[6])
    c.set(54, 9, or_[4])

    # Tall insulated stainless hot-dashi soup server dispenser on far right (x=56..60, y=2..11)
    c.fill_rect(56, 3, 60, 11, st[4])
    c.stroke_rect(56, 3, 60, 11, st[0])
    c.vline(57, 3, 10, cw[5])
    c.hline(56, 60, 2, kr[1])  # dark insulated top lid
    c.set(56, 9, rd[4])        # red hot-dashi lever tap!

    c.save("jp-j13-udon-self-line")


# ==============================================================================
# 4. jp-j13-curry-shop-countr (64x32, 4x2, Class B)
# Unmanned cozy Japanese katsu-curry bar counter displaying silver gravy boats,
# steaming curry rice plates, red fukujinzuke pickles and brass water pitchers.
# NO people!
# ==============================================================================
def gen_curry_shop_countr() -> None:
    c = Canvas(64, 32)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    ch = P["cha"]
    sl = P["soil"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    gr = P["green"]
    pv = P["pavement"]

    # 1. Ground contact shadow under cozy curry bar & 3 retro cushioned stools
    c.shadow_rect(3, 22, 61, 26, pv[0], pv[1])
    for sx in (13, 32, 51):
        c.shadow_oval(float(sx), 29.0, 4.4, 1.8, pv[0], pv[1])

    # 2. Cozy Retro Kissaten / Curry-Specialty Mahogany & Amber-Trimmed Bar Counter (x=2..61, y=5..25)
    # Deep 10px 3/4 rich polished mahogany countertop (y=5..14)
    _draw_top_plane(c, 2, 5, 61, 14, dw[0], dw[4], wd[4], wd[5], cd[5], dw[1], grain=True)
    # Warm golden curry-yellow & brass inlay trim along front bevel
    c.hline(3, 60, 13, yl[4])
    c.hline(5, 48, 13, yl[5])

    # Front vertical apron: rich dark-walnut wainscot framing warm curry-amber panels (y=15..25)
    c.fill_rect(3, 15, 60, 24, dw[2])
    c.stroke_rect(3, 15, 60, 25, dw[0])
    for px1, px2 in ((6, 21), (24, 39), (42, 57)):
        c.fill_rect(px1, 16, px2, 21, wd[3])
        c.stroke_rect(px1, 16, px2, 21, dw[1])
        c.hline(px1 + 1, px2 - 1, 17, yl[3])  # warm retro curry-gold accent stripe
    # Brass foot rail across dark toe-kick (y=22..24)
    c.fill_rect(4, 23, 59, 24, dw[1])
    c.hline(5, 58, 22, yl[4])

    # 3. Back-Edge Signature Curry-House Condiments & Gleaming Brass Water Pitchers (y=1..8)
    # Two Gleaming Golden-Brass Chilled Water Pitchers (x=6..9 & x=40..43, y=2..8)
    for bpx in (6, 40):
        c.fill_rect(bpx, 3, bpx + 2, 7, yl[4])
        c.vline(bpx, 3, 7, yl[5])          # bright brass specular edge
        c.set(bpx, 4, cr[6])               # gleaming brass highlight
        c.vline(bpx + 2, 3, 7, or_[2])     # shaded brass side
        c.hline(bpx, bpx + 2, 2, yl[5])    # flared pouring lip
        c.set(bpx + 3, 4, yl[3])           # brass loop handle
        c.set(bpx + 3, 5, yl[3])
        # Chilled water glass beside pitcher
        c.fill_rect(bpx + 5, 5, bpx + 6, 7, gl[6])
        c.set(bpx + 5, 5, wh[6])

    # Signature Glass Pickle Jars: Ruby-Red Fukujinzuke & Ivory Rakkyo Pickled Scallions! (x=22..29, y=3..7)
    # Jar 1: Crimson Fukujinzuke relish jar
    c.fill_rect(22, 4, 25, 7, rd[3])
    c.hline(22, 25, 3, st[5])  # silver lid
    c.set(23, 5, rd[5])
    c.set(24, 6, rd[4])
    # Jar 2: Pale pickled rakkyo & spoon caddy
    c.fill_rect(27, 4, 29, 7, cr[5])
    c.hline(27, 29, 3, st[5])
    c.set(28, 5, wh[6])

    # Second Fukujinzuke jar & silver spoon holder on right (x=54..59, y=3..7)
    c.fill_rect(54, 4, 56, 7, rd[3])
    c.hline(54, 56, 3, st[5])
    c.set(55, 5, rd[5])
    c.fill_rect(58, 3, 59, 7, st[3])
    c.hline(58, 59, 2, cw[5])  # upright curry spoons gleaming

    # 4. Unmanned Steaming Katsu-Curry Rice Plates & Silver Aladdin Gravy Boats! (y=6..12)
    # Three Curry Place Settings aligned with the 3 stools (cx=13, 32, 51):
    for idx, cx in enumerate((13, 32, 51)):
        # Oval White/Silver-Rimmed Curry Rice Plate (x=cx-4..cx+3, y=8..12)
        c.fill_ellipse(float(cx - 0.5), 10.2, 4.3, 2.1, st[3])
        c.fill_ellipse(float(cx - 0.5), 10.0, 3.7, 1.7, wh[6])
        # Left half: Fluffy snowy white Japanese rice; Right half: Rich glossy dark-brown curry roux!
        c.fill_rect(cx - 3, 9, cx - 1, 11, wh[6])
        c.set(cx - 2, 9, cr[6])
        c.fill_rect(cx, 9, cx + 2, 11, ch[2])
        c.set(cx + 1, 10, dw[3])
        c.set(cx, 9, ch[4])  # glossy curry gravy sheen
        # Golden crispy sliced Pork Katsu resting across the rice-curry border!
        c.hline(cx - 1, cx + 1, 9, or_[4])
        c.set(cx, 9, yl[5])
        # Bright crimson fukujinzuke pickle garnish on plate edge + green parsley fleck
        c.set(cx - 3, 10, rd[4])
        c.set(cx - 1, 10, gr[4])
        # Delicate white steam pixel rising above hot curry!
        if idx in (0, 1):
            c.set(cx + 1, 6, wh[6])
            c.set(cx, 4, cw[4])

        # Classic Silver Aladdin-Lamp Curry Gravy Boat (`sosupotto`) beside plate! (x=cx+4..cx+7, y=7..10)
        if cx < 50:
            gx = cx + 5
            c.hline(gx, gx + 3, 8, cw[5])      # gleaming silver boat rim
            c.hline(gx - 1, gx + 4, 9, st[5])  # flared spout (left) & loop handle (right)
            c.set(gx - 1, 8, wh[6])            # pouring spout tip glint
            c.hline(gx + 1, gx + 2, 8, ch[2])  # rich dark curry visible inside boat!
            c.hline(gx + 1, gx + 2, 10, st[3]) # silver pedestal foot

    # 5. Three Cozy Crimson-Velvet Round Curry-Bar Stools in Front (cx=13, 32, 51)
    for sx in (13, 32, 51):
        _draw_round_stool(
            c,
            sx,
            y_seat=18,
            y_bot=29,
            seat_out=mp[0],
            seat_dk=mp[2],
            seat_md=rd[2],
            seat_hi=rd[4],
            leg_mode="wood",
        )

    c.save("jp-j13-curry-shop-countr")


# ==============================================================================
# 5. jp-j13-teishoku-deli-cs (64x32, 4x2, Class B)
# Retro Showa taishu-shokudo diner glass self-pick side-dish cabinet holding
# small ceramic plates of grilled mackerel, potato salad, rolled omelet and spinach.
# ==============================================================================
def gen_teishoku_deli_cs() -> None:
    c = Canvas(64, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["tile"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    fl = P["foliage"]
    md = P["midori"]
    bl = P["blue"]
    ch = P["cha"]
    pv = P["pavement"]

    # 1. Ground contact shadow under Showa deli display cabinet
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # 2. Lower Retro Showa Wood & Mint-Tile Base Cabinet (x=2..61, y=20..29)
    c.fill_rect(2, 20, 61, 29, dw[0])
    # Warm cedar lower counter lip (y=20..21)
    c.hline(3, 60, 20, cd[6])
    c.hline(3, 60, 21, wd[4])
    # Nostalgic Showa retro seafoam/mint ceramic tile & wood sliding storage doors (y=22..28)
    for dx1, dx2 in ((4, 21), (23, 40), (42, 59)):
        c.fill_rect(dx1, 22, dx2, 27, md[3])
        c.stroke_rect(dx1, 22, dx2, 27, dw[1])
        c.hline(dx1 + 1, dx2 - 1, 22, md[5])
        # Sliding door recessed pull handle
        c.vline(dx1 + 3, 24, 25, dw[0])
    c.hline(3, 60, 28, dw[1])

    # 3. Upper Illuminated Glass Okazu Showcase Body (x=3..60, y=2..19)
    # 6px deep 3/4 Brushed-Steel & Wood Top Canopy Plane (x=3..60, y=2..7)
    _draw_top_plane(c, 3, 2, 60, 7, st[0], st[3], st[4], st[5], cw[5], st[1], grain=False)
    # Wood trim along front lip of showcase roof
    c.hline(4, 59, 6, cd[5])

    # Interior dark-warm backlit cabinet cavity (x=4..59, y=8..19)
    c.fill_rect(4, 8, 59, 19, dw[1])
    # Warm Showa fluorescent tube light glow under top soffit (y=8)
    c.hline(5, 58, 8, cr[6])
    # Outer vertical stainless & glass mullions + center support post (x=3..4, x=31..32, x=59..60)
    for mx in (3, 31, 59):
        c.vline(mx, 7, 19, st[0])
        c.vline(mx + 1, 7, 19, cw[4])

    # Middle glass/wire shelf dividing upper & lower okazu tiers (y=13..14)
    c.hline(5, 58, 13, gl[6])
    c.hline(5, 58, 14, st[2])
    # Bottom showcase deck (y=19)
    c.hline(4, 59, 19, st[4])

    # 4. UPPER SHELF SIDE DISHES (y=9..12): Grilled Mackerel, Tamagoyaki, Spinach Ohitashi, Chilled Tofu!
    # Dish U1 (x=6..16): Saba-shioyaki (Grilled Mackerel fillet with crispy skin & lemon wedge on white rectangular dish)
    c.fill_rect(6, 10, 16, 12, wh[6])
    c.hline(6, 16, 12, cw[3])
    c.hline(7, 13, 10, tl[5])   # silver-blue mackerel skin
    c.hline(8, 13, 11, cr[5])   # flaky grilled fish flesh
    c.set(9, 10, dw[1])         # grill char stripe
    c.set(11, 10, or_[4])       # golden grilled oil blister
    c.set(14, 11, yl[5])        # bright yellow lemon wedge!

    # Dish U2 (x=18..29): Dashimaki Tamagoyaki (Plump golden rolled omelet slices + grated daikon!)
    c.fill_rect(18, 10, 29, 12, kr_or_dark := dw[0])
    c.hline(19, 28, 12, rd[2])  # dark lacquer rectangular plate
    for ox in (19, 22, 25):
        c.fill_rect(ox, 9, ox + 1, 11, yl[5])
        c.set(ox + 1, 10, or_[4])  # spiral omelet roll center
    c.set(28, 11, wh[6])  # snowy grated daikon oroshi mound

    # Dish U3 (x=34..44): Horenso Ohitashi (Vibrant green boiled spinach topped with bonito flakes in blue bowl!)
    c.fill_rect(35, 10, 43, 12, bl[3])
    c.hline(36, 42, 12, bl[1])
    c.fill_rect(36, 9, 42, 10, fl[4])
    c.set(37, 9, gr[5])
    c.set(40, 9, gr[4])
    c.set(38, 8, cd[5])  # tan katsuobushi bonito shavings on top!
    c.set(39, 8, cr[5])

    # Dish U4 (x=46..57): Hiyayakko (Snowy chilled white tofu block with chopped green negi & ginger!)
    c.fill_rect(47, 10, 56, 12, tl[1])
    c.fill_rect(49, 9, 54, 11, wh[6])
    c.set(51, 9, gr[4])   # green scallion topping
    c.set(52, 9, yl[4])   # grated ginger dot

    # 5. LOWER SHELF SIDE DISHES (y=15..18): Potato Salad, Nimono/Korokke, Grilled Salmon, Tsukemono Pickles!
    # Dish L1 (x=6..16): Creamy Showa Potato Salad with red tomato wedge & cucumber!
    c.fill_rect(6, 16, 16, 18, wh[5])
    c.hline(7, 15, 18, cw[3])
    c.fill_rect(8, 15, 13, 17, cr[6])
    c.set(9, 15, wh[6])
    c.set(10, 16, or_[4])  # tiny carrot fleck
    c.set(12, 16, gr[5])   # cucumber fleck
    c.fill_rect(14, 16, 15, 17, rd[4])  # bright red cherry tomato wedge!

    # Dish L2 (x=18..29): Two Crispy Golden Beef Korokke Croquettes + Shredded Green Cabbage!
    c.fill_rect(18, 16, 29, 18, cr[5])
    c.fill_rect(19, 15, 22, 17, or_[4])
    c.set(20, 15, yl[5])
    c.fill_rect(23, 15, 25, 17, or_[3])
    c.set(24, 15, yl[4])
    c.fill_rect(26, 15, 28, 17, fl[6])  # fresh green cabbage mound

    # Dish L3 (x=34..44): Shake Shioyaki (Vibrant pink-orange grilled salmon kirimi slice on white plate!)
    c.fill_rect(34, 16, 44, 18, wh[6])
    c.hline(35, 43, 18, cw[3])
    c.hline(36, 42, 15, or_[4])
    c.hline(36, 42, 16, or_[5])
    c.set(37, 15, rd[4])
    c.set(42, 16, st[4])  # silver salmon skin tip

    # Dish L4 (x=46..57): Colorful Japanese Tsukemono Pickles (Yellow takuan, green kyuri & Kobachi nimono)
    c.fill_rect(46, 16, 57, 18, wh[6])
    c.fill_rect(47, 15, 50, 17, yl[5])  # bright yellow takuan radish slices
    c.fill_rect(51, 15, 54, 17, gr[5])  # emerald pickled cucumber
    c.fill_rect(55, 16, 56, 17, rd[4])  # red umeboshi plum!

    # 6. Sliding Glass Door Tracks, Yellow Price Tags & Crisp Diagonal Glass Reflections!
    for tx in (11, 23, 39, 51):
        c.hline(tx, tx + 2, 13, yl[5])  # tiny Showa yellow price tags on mid shelf
        c.hline(tx, tx + 2, 19, yl[5])  # tiny yellow price tags on bottom lip
    # Subtle glass glare streaks across front sliding panes
    for gx, gy in ((9, 9), (10, 10), (11, 11), (42, 9), (43, 10), (44, 11), (20, 15), (21, 16)):
        c.set(gx, gy, gl[6])

    c.save("jp-j13-teishoku-deli-cs")


# ==============================================================================
# 6. jp-j13-tonkatsu-fry-cnt (64x32, 4x2, Class B)
# Unmanned warm cypress tonkatsu shop counter featuring a gleaming copper
# tempura/katsu frying vat, golden crispy pork cutlets and shredded cabbage bowls.
# NO people!
# ==============================================================================
def gen_tonkatsu_fry_cnt() -> None:
    c = Canvas(64, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    or_ = P["orange"]
    br = P["brick"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    fl = P["foliage"]
    ch = P["cha"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow under hinoki cypress counter & 2 guest stools on right
    c.shadow_rect(3, 23, 61, 27, pv[0], pv[1])
    for sx in (41, 54):
        c.shadow_rect(sx - 4, 27, sx + 4, 30, pv[0], pv[1])

    # 2. Upscale Pale Hinoki Cypress Tonkatsu Counter Body (x=2..61, y=5..26)
    # Left zone (x=2..21): Recessed Stainless & Copper Frying Hearth Unit!
    # Right/center zone (x=21..61): Luminous Pale Hinoki Cypress Dining & Prep Countertop (y=5..15: 11px deep!)
    _draw_top_plane(c, 2, 5, 61, 15, dw[1], cd[5], cr[4], cr[5], cr[6], wd[3], grain=True)

    # Front vertical Pale Hinoki Cypress Lattice-Slat Apron (x=3..60, y=16..26)
    c.fill_rect(3, 16, 60, 25, cd[5])
    c.stroke_rect(3, 16, 60, 26, dw[0])
    c.hline(4, 59, 16, cr[5])
    for vx in range(5, 59, 3):
        c.vline(vx, 17, 23, cr[4])
        c.vline(vx + 2, 17, 23, cd[3])
    c.fill_rect(4, 24, 59, 25, dw[2])

    # 3. LEFT ZONE: Gleaming Burnished Copper Frying Vat (x=4..20, y=3..14)
    # Recessed brushed-stainless stove surround plate (x=4..21, y=6..14)
    c.fill_rect(4, 6, 21, 14, st[3])
    c.stroke_rect(4, 6, 21, 14, st[1])

    # Heavy Hammered-Copper Round/Octagonal Frying Pot (x=5..19, y=3..13)
    # Copper outer barrel wall (y=7..13)
    c.fill_ellipse(12.0, 10.2, 7.0, 3.2, dw[0])
    c.fill_ellipse(12.0, 9.6, 6.5, 2.9, br[4])
    # Metallic copper highlight band on front-left & rich copper-amber midtone on front
    c.hline(7, 11, 11, or_[5])
    c.hline(8, 12, 12, or_[4])
    c.hline(13, 17, 11, br[3])
    c.set(9, 11, cr[6])  # bright specular copper glint!
    # Brass side loop handles on copper vat (x=4 & x=20, y=8..9)
    c.fill_rect(4, 8, 5, 9, yl[5])
    c.fill_rect(19, 8, 20, 9, yl[3])

    # Thick burnished copper top rim ellipse (y=3..9) + bubbling golden frying oil pool!
    c.fill_ellipse(12.0, 6.5, 6.6, 2.9, br[2])
    c.fill_ellipse(12.0, 6.4, 6.0, 2.4, or_[5])  # bright copper lip
    c.fill_ellipse(12.0, 6.6, 5.0, 1.9, yl[4])   # hot golden sesame-blend frying oil!
    # Two sizzling golden panko pork cutlets submerged & bubbling in the oil!
    c.fill_rect(9, 6, 11, 7, or_[4])
    c.fill_rect(13, 6, 15, 7, or_[3])
    # Crispy white panko frying bubbles around the cutlets!
    for bx, by in ((8, 6), (11, 5), (12, 7), (15, 6), (10, 8)):
        c.set(bx, by, wh[6] if (bx + by) % 2 == 0 else yl[5])

    # Low clear tempered-glass oil splash guard between copper vat & guest counter (x=21..22, y=4..13)
    c.vline(21, 4, 12, gl[5])
    c.vline(22, 4, 12, gl[4])
    c.hline(21, 22, 4, gl[6])
    c.set(21, 6, wh[6])
    c.hline(21, 22, 13, st[2])  # stainless channel clamp base

    # 4. CENTER PREP ZONE: Stainless Wire Oil-Draining Rack Loaded with Crispy Golden Tonkatsu! (x=23..33, y=6..12)
    c.fill_rect(23, 7, 33, 12, st[4])
    c.stroke_rect(23, 7, 33, 12, st[1])
    c.hline(24, 32, 8, cw[5])  # fine wire mesh highlight
    # Two plump freshly fried golden-brown Rosu-Katsu loins resting on wire rack!
    for kx in (24, 29):
        c.fill_rect(kx, 8, kx + 3, 11, or_[4])
        c.hline(kx, kx + 3, 8, yl[5])   # crispy panko top crust
        c.hline(kx, kx + 3, 11, or_[2])  # rich golden-brown bottom crust
        c.set(kx + 1, 10, kn[4])         # peek of juicy tender pork cross-section!

    # 5. RIGHT GUEST DINING ZONE: Plated Golden Tonkatsu, Fluffy Shredded Cabbage Bowls & Sauce Crock! (x=35..59)
    # Back-edge Tonkatsu Sauce Earthenware Crock with ladle + Sesame Suribachi mortar (x=45..52, y=3..7)
    c.fill_rect(46, 3, 49, 7, ch[1])
    c.hline(46, 49, 3, ch[3])
    c.set(48, 2, cd[5])  # wooden sauce ladle handle sticking out
    c.fill_rect(50, 5, 52, 7, cd[3])  # grooved sesame suribachi bowl
    c.set(51, 4, cr[6])               # tiny wooden surikogi pestle

    # Two Complete Guest Tonkatsu Settings aligned with stools (cx=41 & cx=54, NO people!)
    for gx in (36, 49):
        # Ceramic tonkatsu plate (x=gx..gx+7, y=8..12)
        c.fill_rect(gx, 8, gx + 7, 12, wh[6])
        c.hline(gx, gx + 7, 12, cw[3])
        # Sliced golden crispy pork cutlet on tiny wire trivet (left of plate)
        c.fill_rect(gx + 1, 9, gx + 4, 11, or_[4])
        c.set(gx + 1, 9, yl[5])
        c.set(gx + 3, 9, yl[5])
        c.set(gx + 2, 10, or_[3])
        c.set(gx + 1, 11, yl[5])  # dab of bright karashi yellow mustard on rim!
        # Tall fluffy green mountain of finely shredded cabbage beside cutlet / in cabbage bowl!
        c.fill_rect(gx + 5, 8, gx + 6, 11, fl[6])
        c.set(gx + 5, 8, wh[6])
        c.set(gx + 6, 9, gr[5])
        # Separate deep wooden/ceramic bowl overflowing with extra shredded green cabbage! (gx+8..gx+10)
        if gx == 36:
            c.fill_rect(44, 9, 47, 12, dw[2])
            c.fill_rect(44, 8, 47, 10, gr[5])
            c.hline(45, 46, 8, fl[6])
            c.set(45, 9, wh[6])

    # White rice bowl & red-black tonjiru pork-miso soup bowl at right corner (x=57..60, y=6..11)
    c.fill_rect(57, 6, 59, 8, wh[6])
    c.fill_rect(57, 9, 59, 11, rd[1])
    c.set(58, 9, fw[4])

    # 6. Two Clean Hinoki Cypress Square Guest Stools on Right Side (cx=41, 54 — left fryer side kept clear!)
    for sx in (41, 54):
        _draw_top_plane(c, sx - 4, 19, sx + 4, 24, dw[0], cd[4], cd[5], cr[5], cr[6], wd[3], grain=False)
        c.vline(sx - 1, 25, 28, wd[2])
        c.vline(sx + 1, 25, 28, wd[2])
        c.fill_rect(sx - 3, 25, sx - 2, 29, cr[4])
        c.vline(sx - 4, 25, 29, dw[0])
        c.fill_rect(sx + 2, 25, sx + 3, 29, cd[4])
        c.vline(sx + 4, 25, 29, dw[0])
        c.hline(sx - 2, sx + 2, 27, cd[5])

    c.save("jp-j13-tonkatsu-fry-cnt")


# ==============================================================================
# 7. jp-j13-shokudo-table-4p (48x32, 3x2, Class B)
# Clean homey Japanese neighborhood diner wooden table set with two lacquer
# teishoku trays with rice, miso soup, grilled fish, pickles and chairs.
# NO people!
# ==============================================================================
def gen_shokudo_table_4p() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    fl = P["foliage"]
    tl = P["tile"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadows under 4 chairs & central 4-person wooden table
    c.shadow_rect(10, 24, 37, 29, pv[0], pv[1])
    c.shadow_rect(2, 18, 10, 27, pv[0], pv[1])
    c.shadow_rect(37, 18, 45, 27, pv[0], pv[1])

    # 2. Four Unmanned Wooden Diner Chairs Flanking Left (x=2..9) & Right (x=38..45)
    # Helper to draw a left-facing or right-facing 3/4 wooden diner chair (back pair & front pair)
    def draw_side_chair(x1: int, y_back: int, facing_right: bool, is_front: bool) -> None:
        x2 = x1 + 7
        seat_y1 = y_back + 4
        seat_y2 = seat_y1 + 5
        leg_bot = seat_y2 + (4 if is_front else 3)

        top_lt = cd[5] if is_front else cd[4]
        top_hi = cr[5] if is_front else cd[5]
        leg_col = cd[4] if is_front else wd[3]

        # 3/4 Wooden Seat Pad (6px deep: seat_y1..seat_y2)
        _draw_top_plane(c, x1, seat_y1, x2, seat_y2, dw[0], wd[3], leg_col, top_lt, top_hi, dw[1], grain=False)
        # Chair legs with depth offset
        c.fill_rect(x1 + 1, seat_y2 + 1, x1 + 2, leg_bot, leg_col)
        c.vline(x1, seat_y2 + 1, leg_bot, dw[0])
        c.fill_rect(x2 - 2, seat_y2 + 1, x2 - 1, leg_bot, wd[3])
        c.vline(x2, seat_y2 + 1, leg_bot, dw[0])

        # Vertical outer wooden backrest (2px thick in 3/4 view)
        bx1 = x1 if facing_right else x2 - 2
        bx2 = bx1 + 2
        c.fill_rect(bx1, y_back, bx2, seat_y1 + 2, leg_col)
        c.stroke_rect(bx1, y_back, bx2, seat_y1 + 2, dw[0])
        c.hline(bx1 + 1, bx2 - 1, y_back + 1, top_hi)

    # Back row chairs (drawn BEFORE table for natural 3/4 overlap!)
    draw_side_chair(3, 5, facing_right=True, is_front=False)
    draw_side_chair(37, 5, facing_right=False, is_front=False)

    # Front row chairs (tucked beside lower half of table)
    draw_side_chair(2, 13, facing_right=True, is_front=True)
    draw_side_chair(38, 13, facing_right=False, is_front=True)

    # 3. Clean Homey Natural-Oak Shokudo 4-Person Dining Table (x=10..37, y=7..28)
    # Deep 12px 3/4 warm wood tabletop (x=10..37, y=7..18)
    _draw_top_plane(c, 10, 7, 37, 18, dw[0], cd[4], cd[5], cr[4], cr[5], wd[3], grain=True)

    # Front table apron (y=19..20) & 4 depth-staggered wooden table legs
    c.fill_rect(11, 19, 36, 20, wd[4])
    c.stroke_rect(11, 19, 36, 20, dw[0])
    # Back inner legs (darker, shorter y=21..25)
    c.fill_rect(14, 21, 15, 25, dw[2])
    c.fill_rect(32, 21, 33, 25, dw[2])
    # Front corner legs (lit warm cedar, y=20..28)
    for tlx in (11, 34):
        c.fill_rect(tlx, 20, tlx + 2, 28, dw[0])
        c.vline(tlx + 1, 20, 27, cd[5])
        c.vline(tlx + 2, 20, 27, wd[4])

    # 4. Two Complete Lacquer Teishoku Set-Meal Trays & Diner Condiment Caddy on Tabletop! (NO people!)
    # Tray 1 (Left-upper guest setting: x=12..22, y=8..13)
    c.fill_rect(12, 8, 22, 13, kr[1])
    c.stroke_rect(12, 8, 22, 13, rd[2])  # red-rimmed black Showa lacquer teishoku tray
    # Main grilled fish dish (top-left of tray: x=13..17, y=9..10)
    c.fill_rect(13, 9, 17, 10, wh[6])
    c.hline(14, 16, 9, tl[5])            # grilled saba fish fillet
    c.set(15, 9, or_[4])                 # golden char mark
    c.set(17, 10, gr[5])                 # green garnish
    # Yellow takuan pickle saucer (x=19..21, y=9..10)
    c.fill_rect(19, 9, 20, 10, wh[5])
    c.set(19, 9, yl[5])
    c.set(20, 9, yl[4])
    # Snowy white rice bowl (bottom-left: x=13..15, y=11..12)
    c.fill_rect(13, 11, 15, 12, wh[6])
    c.set(14, 11, cr[6])
    # Warm miso soup bowl (bottom-right: x=17..19, y=11..12)
    c.fill_rect(17, 11, 19, 12, rd[1])
    c.set(18, 11, fw[4])
    c.set(19, 11, gr[4])

    # Tray 2 (Right-lower guest setting: x=25..35, y=11..16)
    c.fill_rect(25, 11, 35, 16, kr[1])
    c.stroke_rect(25, 11, 35, 16, rd[2])
    # Main golden tonkatsu / ginger-pork plate with green cabbage (x=26..30, y=12..13)
    c.fill_rect(26, 12, 30, 13, wh[6])
    c.hline(27, 29, 12, or_[4])
    c.set(28, 12, yl[5])
    c.set(30, 12, fl[6])  # shredded cabbage
    # Yellow takuan pickles (x=32..33, y=12..13)
    c.fill_rect(32, 12, 33, 13, wh[5])
    c.set(32, 12, yl[5])
    # White rice bowl (x=26..28, y=14..15) & Miso soup bowl (x=30..32, y=14..15)
    c.fill_rect(26, 14, 28, 15, wh[6])
    c.fill_rect(30, 14, 32, 15, rd[1])
    c.set(31, 14, fw[4])

    # Tabletop Shokudo Condiment Cluster & Green Tea Cups! (top-right x=28..35, y=8..10 & bottom-left x=13..18, y=14..16)
    # Red-cap soy bottle + shichimi + chopstick stand (x=30..35, y=7..10)
    c.fill_rect(31, 8, 35, 10, dw[2])
    c.fill_rect(32, 7, 33, 9, kr[1])
    c.hline(32, 33, 7, rd[4])  # red-cap Kikkoman soy dispenser!
    c.set(34, 8, cr[6])        # toothpick / chopsticks
    # Two ceramic yunomi cups of hot green tea (x=23..24, y=9..10 & x=22..23, y=14..15)
    c.fill_rect(23, 9, 24, 10, cr[5])
    c.set(23, 9, gr[4])
    c.fill_rect(22, 14, 23, 15, cr[5])
    c.set(22, 14, gr[4])

    c.save("jp-j13-shokudo-table-4p")


# ==============================================================================
# 8. jp-j13-soba-noren-indigo (48x32, 3x2, Class A)
# Refined traditional Japanese soba shop entrance with deep indigo cloth noren
# and rolled reed sudare sunblind. Open walkthrough, NO people!
# ==============================================================================
def gen_soba_noren_indigo() -> None:
    c = Canvas(48, 32)
    kw = P["kawara"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    sw = P["straw"]
    sn = P["stone"]
    nv = P["navy"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    fl = P["foliage"]
    pv = P["pavement"]

    # 1. Ground contact shadow under soba shopfront posts & stone threshold
    c.shadow_rect(3, 27, 44, 30, pv[0], pv[1])

    # 2. Class A 3/4 Sloped Clay Kawara Tile Shopfront Eave Roof (x=2..45, y=2..9: 8px deep!)
    c.fill_rect(2, 2, 45, 9, kw[0])
    # Top wooden ridge flashing beam (y=2..3)
    c.hline(3, 44, 2, cd[5])
    c.hline(3, 44, 3, wd[3])
    # Ribbed dark-slate Japanese kawara roof tiles sloping forward (y=4..7)
    for tx in range(3, 45):
        mod = (tx - 3) % 4
        if mod == 0:
            c.vline(tx, 4, 7, kw[5])
            c.set(tx, 4, kw[6])
        elif mod == 1:
            c.vline(tx, 4, 7, kw[4])
        elif mod == 2:
            c.vline(tx, 4, 7, kw[2])
        else:
            c.vline(tx, 4, 7, kw[1])
    # Crisp round tile drip tips (nokigawara) at y=8 + deep eave shadow at y=9
    for tx in range(3, 45):
        c.set(tx, 8, kw[6] if (tx - 3) % 4 in (0, 1) else kw[2])
    c.hline(3, 44, 9, dw[0])

    # 3. Refined Hinoki Cypress Outer Pillars & Architecture (x=3..44, y=10..29)
    # Left Bay (x=3..11): Cypress frame + Traditional Hanging & Rolled Reed Sudare Sunblind!
    c.fill_rect(3, 10, 11, 29, dw[0])
    c.vline(4, 10, 27, cd[5])   # outer left hinoki post
    c.vline(11, 10, 27, cd[4])  # inner doorway post
    # Lower plaster/cedar waist panel & granite plinth (y=23..29)
    c.fill_rect(5, 24, 10, 27, wd[3])
    c.hline(5, 10, 24, cd[4])
    c.fill_rect(3, 28, 11, 29, sn[3])
    c.hline(3, 11, 28, sn[5])

    # Left Window Bay (x=5..10, y=10..23): Woven Reed Sudare Sunblind with Tightly Rolled Bottom Bundle!
    for sy in range(11, 20):
        # Fine horizontal split-bamboo/reed slats
        col = sw[4] if sy % 2 == 0 else sw[2]
        c.hline(5, 10, sy, col)
        # Two vertical woven dark-hemp binding twine lines at x=6 and x=9
        c.set(6, sy, wd[2] if sy % 2 == 0 else sw[3])
        c.set(9, sy, wd[2] if sy % 2 == 0 else sw[3])
    # Cylindrical rolled-up reed bundle tied at bottom of sudare (x=4..10, y=20..22)!
    c.hline(5, 10, 20, sw[5])
    c.hline(5, 10, 21, sw[3])
    c.hline(5, 10, 22, dw[1])
    c.set(4, 21, sw[4])   # round spiral reed roll endcap peeking on left!
    c.set(6, 20, dw[0])   # black cord tie loop
    c.set(9, 20, dw[0])

    # Right Bay (x=36..44): Matching Cypress Pillar, Vertical Koshi Lattice & Rolled Upper Sudare Blind!
    c.fill_rect(36, 10, 44, 29, dw[0])
    c.vline(36, 10, 27, cd[5])  # inner right doorway post
    c.vline(43, 10, 27, cd[4])  # outer right hinoki post
    # Upper rolled-up reed sudare blind under right eave (x=37..42, y=10..13)
    c.hline(37, 42, 11, sw[5])
    c.hline(37, 42, 12, sw[3])
    c.hline(37, 42, 13, dw[1])
    # Fine vertical hinoki koshi lattice window below rolled blind (x=37..42, y=14..23)
    for lx in range(37, 43):
        c.vline(lx, 14, 23, cd[5] if lx % 2 == 1 else dw[1])
    # Lower cedar waist panel, granite plinth & tiny white wooden '新そば' (Shin-Soba) plaque!
    c.fill_rect(37, 24, 42, 27, wd[3])
    c.fill_rect(36, 28, 44, 29, sn[3])
    c.hline(36, 44, 28, sn[5])
    # Tiny cypress vertical soba-ya plaque mounted on right pillar (x=38..40, y=15..21)
    c.fill_rect(38, 15, 40, 21, cr[5])
    c.stroke_rect(38, 15, 40, 21, dw[1])
    c.set(39, 17, dw[0])
    c.set(39, 19, dw[0])

    # 4. Open Walkthrough Center Doorway & Wet Flagstone Threshold (x=12..35, y=10..29 — NO people!)
    # Recessed calm darkened soba-shop interior behind indigo noren
    c.fill_rect(12, 10, 35, 25, dw[0])
    c.fill_rect(13, 20, 34, 25, dw[1])
    # Warm golden interior lantern reflection on polished wood floor inside (y=21..23)
    c.hline(17, 30, 22, wd[3])
    c.set(23, 21, yl[4])
    c.set(24, 21, cr[5])

    # Wet grey granite stepping threshold + tiny green moss/bamboo accent & white morijio salt cone! (y=26..29)
    c.fill_rect(12, 26, 35, 28, sn[3])
    c.hline(12, 35, 26, sn[5])
    c.hline(12, 35, 29, sn[1])
    c.vline(20, 26, 28, sn[2])
    c.vline(28, 26, 28, sn[2])
    # Tiny white purifying morijio salt cone by left inner post (x=13..14, y=26..27)
    c.set(13, 26, wh[6])
    c.hline(13, 14, 27, cw[4])

    # 5. Bamboo Noren Pole & 3-Panel Deep-Indigo ('Ai-zome') Cloth Noren Curtain (x=12..35, y=10..20)
    c.hline(12, 35, 10, sw[4])
    for lx in range(13, 35, 3):
        c.set(lx, 10, nv[2])

    # Three split deep-indigo panels with crisp 1px open vertical slits at x=19 and x=28!
    panels = [(12, 18), (20, 27), (29, 35)]
    for px1, px2 in panels:
        for ny in range(11, 21):
            for nx in range(px1, px2 + 1):
                if ny == 20:
                    col = nv[0]  # bottom hem shadow
                elif nx == px1:
                    col = nv[3]  # top-left lit fabric edge
                elif nx == px2:
                    col = nv[1]  # right shaded fold
                else:
                    col = nv[2] if (nx + ny * 2) % 7 != 0 else bl[2]
                c.set(nx, ny, col)
        # Subtle white/sky indigo kasuri double-thread border along bottom hem (y=19)
        c.hline(px1 + 1, px2 - 1, 19, bl[4])

    # Panel 1 (x=12..18): Traditional White Soba-Mill / Diamond Crest Mon
    for gx, gy in ((15, 13), (14, 14), (16, 14), (13, 15), (17, 15), (14, 16), (16, 16), (15, 17), (15, 15)):
        c.set(gx, gy, wh[6])

    # Panel 2 (x=20..27): Crisp White Hiragana 'そ' (So)
    so_px = [
        (22, 12), (23, 12), (24, 12), (25, 12),
        (24, 13), (23, 14),
        (21, 14), (22, 14), (24, 14), (25, 14), (26, 14),
        (23, 15), (22, 16), (23, 17), (24, 17), (25, 17),
    ]
    for kx, ky in so_px:
        c.set(kx, ky, wh[6])

    # Panel 3 (x=29..35): Crisp White Hiragana 'ば' (Ba — with dakuten!)
    ba_px = [
        (30, 13), (30, 14), (30, 15), (30, 16), (30, 17),  # left vertical stroke of は
        (32, 14), (33, 14),                                # horizontal cross bar
        (33, 13), (33, 15), (33, 16),                      # right vertical stem
        (32, 16), (32, 17), (34, 17),                      # bottom loop knot
        (34, 12), (35, 12),                                # dakuten '' marks!
    ]
    for kx, ky in ba_px:
        c.set(kx, ky, wh[6])

    c.save("jp-j13-soba-noren-indigo")


# ==============================================================================
# 9. jp-j13-unagi-grill-win (48x48, 3x3, Class A)
# Traditional Japanese unagi eel restaurant street-facing glass grill window
# showing lacquered amber grilled eel skewers over glowing charcoal and rising steam.
# ==============================================================================
def gen_unagi_grill_win() -> None:
    c = Canvas(48, 48)
    kw = P["kawara"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    ch = P["cha"]
    sn = P["stone"]
    ap = P["asphalt"]
    st = P["steel"]
    cw = P["coolwhite"]
    gl = P["glass"]
    cr = P["cream"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    br = P["brick"]
    pv = P["pavement"]

    # 1. Ground contact shadow under unagi storefront bay
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # 2. Class A 3/4 Traditional Clay-Tile & Dark-Cedar Roof Eave (x=2..45, y=2..10: 9px deep!)
    c.fill_rect(2, 2, 45, 10, kw[0])
    c.hline(3, 44, 2, cd[5])
    c.hline(3, 44, 3, wd[3])
    # Ribbed dark slate kawara roof tiles (y=4..8)
    for tx in range(3, 45):
        mod = (tx - 3) % 4
        if mod == 0:
            c.vline(tx, 4, 8, kw[5])
            c.set(tx, 4, kw[6])
        elif mod == 1:
            c.vline(tx, 4, 8, kw[4])
        elif mod == 2:
            c.vline(tx, 4, 8, kw[2])
        else:
            c.vline(tx, 4, 8, kw[1])
    # Round tile eave drip tips at y=9 + dark overhang shadow at y=10
    for tx in range(3, 45):
        c.set(tx, 9, kw[6] if (tx - 3) % 4 in (0, 1) else kw[2])
    c.hline(3, 44, 10, dw[0])

    # 3. Traditional Aged-Cedar Facade Frame, Wooden 'うなぎ' Sign Plaque & Koshita Waist Wall (x=3..44, y=11..44)
    c.fill_rect(3, 11, 44, 44, dw[0])
    # Outer vertical dark-cedar timber columns (x=3..5 and x=42..44)
    for px, lit in ((3, wd[4]), (42, wd[3])):
        c.fill_rect(px, 11, px + 2, 41, dw[2])
        c.vline(px + 1, 11, 41, lit)
    # Upper timber lintel above grill window (y=11..13)
    c.fill_rect(6, 11, 41, 13, wd[2])
    c.hline(6, 41, 12, cd[4])

    # Hanging wooden 'うなぎ' (Unagi) shop plaque mounted on left pillar (x=3..7, y=14..25)
    c.fill_rect(3, 15, 7, 25, cr[5])
    c.stroke_rect(3, 15, 7, 25, dw[0])
    c.vline(4, 16, 24, cr[6])
    # Crisp dark brush calligraphy strokes for vertical 'う・な・ぎ'
    for ux, uy in ((5, 16), (5, 17), (6, 18), (5, 20), (6, 20), (5, 21), (5, 23), (6, 23), (5, 24)):
        c.set(ux, uy, dw[0])
    c.set(6, 24, rd[3])  # tiny red Hanko shop seal!

    # Lower traditional dark-cedar vertical plank koshita wall (x=6..41, y=34..41) & granite base (y=42..44)
    c.hline(5, 42, 33, cd[5])  # wooden exterior window sill top highlight!
    c.hline(5, 42, 34, wd[3])
    c.fill_rect(6, 35, 41, 41, dw[2])
    for vx in range(7, 41, 3):
        c.vline(vx, 35, 41, wd[3])
        c.vline(vx + 2, 35, 41, dw[0])
    # Cut grey granite foundation plinth at y=42..44
    c.fill_rect(3, 42, 44, 44, sn[3])
    c.hline(3, 44, 42, sn[5])
    c.hline(3, 44, 44, sn[0])
    c.vline(17, 42, 43, sn[2])
    c.vline(31, 42, 43, sn[2])

    # 4. Street-Facing Panoramic Glass Grill Showcase Window! (x=8..41, y=13..32)
    c.stroke_rect(8, 13, 41, 32, dw[1])
    # Darkened smoky charcoal-kitchen interior backdrop
    c.fill_rect(9, 14, 40, 31, dw[1])

    # Interior Copper/Steel Exhaust Hood Canopy at Top of Window (x=9..40, y=14..17)
    c.fill_rect(9, 14, 40, 16, st[2])
    c.hline(9, 40, 16, st[4])
    c.hline(9, 40, 17, st[1])
    # Warm amber work-lamp glow inside grill bay
    c.hline(12, 37, 17, or_[2])

    # Brick & Iron Rectangular Charcoal Unagi Grill Trough (x=10..33, y=24..31)
    c.fill_rect(10, 26, 33, 31, br[2])
    c.hline(10, 33, 26, st[3])  # front iron grill bar lip
    c.hline(10, 33, 31, dw[0])

    # Intensely Glowing Red-Orange Binchotan Charcoal Bed (x=11..32, y=25..29)!
    c.fill_rect(11, 25, 32, 29, rd[2])
    for ex in range(11, 33):
        if ex % 3 == 0:
            c.set(ex, 27, or_[4])
            c.set(ex, 28, yl[5])  # white-hot binchotan ember core!
        elif ex % 3 == 1:
            c.set(ex, 27, rd[4])
            c.set(ex, 28, or_[3])
        else:
            c.set(ex, 27, ap[1])  # dark charcoal lump silhouette
            c.set(ex, 28, rd[3])
    # Horizontal stainless grill rods spanning the charcoal bed (y=23 & y=26)
    c.hline(10, 33, 23, st[5])
    c.hline(10, 33, 26, st[4])

    # 4 Skewered Lacquered-Amber Unagi Kabayaki Fillets Sizzling Over the Coals! (x=12..31, y=20..27)
    for sx in (12, 17, 22, 27):
        # Twin thin steel/bamboo skewers extending front & back (y=20..27)
        c.vline(sx + 1, 20, 27, cr[5])
        c.vline(sx + 2, 20, 27, cd[5])
        # Plump butterfly-filleted eel body (4px wide x 5px deep: x=sx..sx+3, y=21..25)
        # Rich glossy tare caramel-amber glaze + golden sizzling fat & savory char marks!
        c.fill_rect(sx, 21, sx + 3, 25, or_[3])
        c.vline(sx, 21, 25, or_[4])       # top-left lit amber glaze
        c.vline(sx + 3, 21, 25, ch[3])    # rich dark-brown tare edge
        c.set(sx + 1, 22, yl[5])          # glistening golden tare highlight!
        c.set(sx + 2, 24, or_[5])
        c.set(sx + 1, 23, dw[1])          # savory binchotan char stripe!
        c.set(sx + 2, 21, ch[2])

    # Right Counter Ledge Inside Window (x=34..40, y=21..31): Glossy Dark Tare Sauce Pot & Round Uchiwa Fan!
    # Secret multi-decade dark glazed ceramic tare dipping pot (x=35..39, y=24..30)
    c.fill_ellipse(37.0, 27.5, 2.3, 2.8, ch[0])
    c.fill_rect(35, 25, 39, 30, ch[1])
    c.hline(35, 39, 24, ch[3])  # pot rim
    c.set(36, 26, rd[3])        # glossy lacquered tare ceramic highlight
    c.set(36, 27, or_[3])
    # White bamboo fanning Uchiwa resting beside tare jar (x=35..38, y=19..23)
    c.fill_ellipse(36.8, 21.0, 2.0, 1.8, cr[6])
    c.set(37, 21, rd[4])  # red sun dot on uchiwa fan
    c.set(37, 23, cd[5])  # bamboo handle

    # Rising Savory White-Cream Steam & Charcoal Smoke Wisps Curling Up into the Hood! (y=15..20)
    steam_pts = [
        (14, 19, wh[6]), (13, 18, cr[6]), (14, 17, cw[4]), (15, 16, cw[3]),
        (20, 20, wh[6]), (19, 18, wh[5]), (20, 17, cr[5]),
        (25, 19, wh[6]), (26, 18, cr[6]), (25, 16, cw[4]),
        (30, 19, wh[5]), (29, 17, cw[4]),
    ]
    for wx, wy, wcol in steam_pts:
        c.set(wx, wy, wcol)

    # 5. Street-Facing Window Glass Specular Reflections & Mullion Frame (NO people!)
    # Crisp diagonal glass pane highlight streaks in upper-left & lower-right corners
    for gx, gy in ((10, 15), (11, 16), (12, 17), (10, 18), (11, 19), (37, 28), (38, 29), (39, 30)):
        c.set(gx, gy, gl[6])
    c.set(10, 15, wh[6])
    c.set(11, 16, wh[6])
    # Fine vertical brass/wood window mullion at x=33 separating grill pit & sauce ledge
    c.vline(33, 14, 31, wd[3])

    c.save("jp-j13-unagi-grill-win")


# ==============================================================================
# 10. jp-j13-food-sample-shkd (48x48, 3x3, Class A)
# Illuminated Japanese diner entrance glass display cabinet displaying appetizing
# plastic food replicas of katsudon, curry rice, omurice and ramen with price tags.
# ==============================================================================
def gen_food_sample_shkd() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    ch = P["cha"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    gr = P["green"]
    fl = P["foliage"]
    pk = P["pink"]
    nv = P["navy"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow under standing entrance display cabinet
    c.shadow_rect(4, 43, 44, 46, pv[0], pv[1])

    # 2. Class A 3/4 Deep Wooden & Bronze Canopy Roof (x=3..44, y=2..8: 7px deep!)
    _draw_top_plane(c, 3, 2, 44, 8, dw[0], dw[3], wd[3], wd[4], cd[5], dw[1], grain=True)

    # Illuminated Showa Header Sign Strip ('お食事処' / Diner Menu Showcase Header: x=4..43, y=9..12)
    c.fill_rect(4, 9, 43, 12, dw[0])
    c.fill_rect(6, 9, 41, 11, cr[6])
    c.hline(6, 41, 9, yl[5])  # warm backlit glow
    # Crisp dark miniature calligraphy motifs + red corner seal
    c.fill_rect(8, 10, 10, 10, rd[3])
    for tx in (14, 16, 19, 21, 24, 26, 29, 31, 34):
        c.set(tx, 10, dw[0])
    c.fill_rect(37, 10, 39, 10, rd[4])

    # 3. Main Illuminated 3-Shelf Glass Display Cabinet (x=4..43, y=13..36)
    c.fill_rect(4, 13, 43, 36, dw[0])
    # Warm velvet-crimson & cream backlit interior showcase backdrop (x=6..41, y=13..35)
    c.fill_rect(6, 13, 41, 35, mp[1])
    # Warm golden overhead showcase illumination strip at y=13
    c.hline(6, 41, 13, yl[5])

    # Left & right brass/wood vertical showcase corner pillars (x=4..5 & x=42..43)
    c.vline(5, 13, 36, cd[5])
    c.vline(42, 13, 36, wd[4])

    # Glass horizontal shelves at y=20, y=28, and crimson velvet bottom deck at y=35
    c.hline(6, 41, 20, gl[6])
    c.hline(6, 41, 21, mp[0])
    c.hline(6, 41, 28, gl[6])
    c.hline(6, 41, 29, mp[0])
    c.hline(6, 41, 35, rd[2])
    c.hline(5, 42, 36, cd[5])

    def draw_price_tag(tx: int, ty: int) -> None:
        """Crisp 3x2px white plastic menu price card with red yen accent."""
        c.fill_rect(tx, ty, tx + 2, ty + 1, wh[6])
        c.set(tx, ty, rd[4])
        c.set(tx + 2, ty + 1, kr[2])

    # 4. TOP SHELF REPLICAS (y=14..19): Hearty Katsudon Bowl & Classic Floating-Chopstick Ramen!
    # Left (x=8..18): Katsudon (Golden egg-bound pork cutlet donburi bowl on wooden stand!)
    c.fill_rect(9, 16, 15, 19, nv[2])   # blue-patterned ceramic donburi bowl
    c.hline(10, 14, 19, wh[5])          # bowl foot
    c.hline(9, 15, 16, wh[6])           # white bowl rim
    c.fill_rect(9, 15, 15, 16, yl[5])   # fluffy yellow simmered egg
    c.hline(10, 14, 15, or_[4])         # golden fried pork cutlet strips
    c.set(12, 15, gr[5])                # bright green mitsuba garnish!
    draw_price_tag(16, 18)

    # Right (x=24..39): Classic Shoyu Ramen with Floating Chopsticks Lifting Wavy Noodles in Mid-Air!
    # Red-and-white ramen bowl (x=25..33, y=16..19)
    c.fill_rect(25, 17, 33, 19, rd[3])
    c.hline(25, 33, 16, wh[6])
    c.hline(27, 31, 19, wh[5])
    # Golden broth, pink-white naruto swirl, chashu & green nori sheet!
    c.hline(26, 32, 16, or_[4])
    c.set(26, 16, wh[6])                # naruto white
    c.set(27, 16, pk[3])                # naruto pink center
    c.set(31, 16, fl[2])                # dark nori square at back rim
    c.set(32, 15, fl[1])
    # Iconic wax-sample floating chopsticks at y=14 lifting golden noodles (y=14..16)!
    c.hline(29, 34, 14, cd[6])          # suspended wooden chopsticks!
    c.vline(29, 14, 16, yl[5])          # vertical lifted golden noodle strand 1
    c.vline(30, 14, 16, yl[4])          # vertical lifted golden noodle strand 2
    draw_price_tag(35, 18)

    # 5. MIDDLE SHELF REPLICAS (y=22..27): Bright Yellow Ketchup Omurice & Katsu-Curry Rice!
    # Left (x=7..21): Classic Shokudo Omurice on White Oval Plate!
    c.fill_rect(8, 25, 16, 27, wh[6])
    c.hline(9, 15, 27, cw[3])
    # Plump spindle-shaped bright yellow wrapped omelet (x=9..15, y=23..26)
    c.fill_rect(9, 24, 15, 26, yl[5])
    c.hline(10, 14, 23, yl[5])
    c.set(14, 25, yl[4])
    # Vivid crimson tomato-ketchup squiggle drizzled across top of omurice!
    c.set(11, 24, rd[4])
    c.set(12, 25, rd[4])
    c.set(13, 24, rd[4])
    c.set(9, 25, gr[5])  # green parsley garnish
    draw_price_tag(17, 26)

    # Right (x=24..39): Katsu-Curry Rice Replica on Oval Plate!
    c.fill_rect(25, 25, 34, 27, wh[6])
    c.hline(26, 33, 27, cw[3])
    c.fill_rect(26, 24, 28, 26, wh[6])  # snowy white rice mound
    c.fill_rect(29, 24, 33, 26, ch[2])  # rich dark-brown curry sauce
    c.set(30, 25, dw[3])
    c.hline(28, 30, 23, or_[4])         # golden crispy pork katsu on top!
    c.set(29, 23, yl[5])
    c.set(26, 25, rd[4])                # red fukujinzuke dot
    draw_price_tag(36, 26)

    # 6. BOTTOM SHELF REPLICAS (y=30..34): Teishoku Set Tray & Emerald Melon-Soda Cream Float!
    # Left (x=7..22): Miniature Tonkatsu Teishoku Set on Black Lacquer Tray
    c.fill_rect(8, 31, 18, 34, kr[1])
    c.fill_rect(9, 31, 13, 32, wh[6])
    c.hline(10, 11, 31, or_[4])         # golden cutlet
    c.set(12, 31, fl[6])                # green cabbage mound
    c.fill_rect(9, 33, 11, 34, wh[6])   # mini white rice bowl
    c.fill_rect(14, 33, 16, 34, rd[2])  # mini red miso bowl
    c.set(15, 33, fw[4])
    draw_price_tag(19, 33)

    # Right (x=25..39): Nostalgic Emerald-Green Cream Melon Soda Float & Amber Beer Bottle!
    # Tall soda glass (x=27..29, y=30..34)
    c.fill_rect(27, 31, 29, 34, gr[4])  # vivid emerald melon soda
    c.set(27, 32, gr[5])
    c.hline(27, 29, 34, cw[5])          # glass pedestal foot
    c.hline(27, 29, 30, wh[6])          # scoop of vanilla ice cream!
    c.set(28, 29, rd[4])                # bright red maraschino cherry on top!
    c.set(29, 29, rd[3])                # red soda straw
    # Brown glass beer bottle & frothy mini glass replica (x=32..35, y=30..34)
    c.fill_rect(32, 31, 33, 34, fw[3])
    c.set(32, 30, yl[5])                # gold bottle cap
    c.set(32, 32, wh[6])                # white beer label
    draw_price_tag(36, 33)

    # 7. Center Slim Glass Door Seam & Crisp Diagonal Glass Glint Highlights + Paneled Wood Pedestal Base!
    c.vline(23, 14, 35, gl[5])
    for gx, gy in ((7, 15), (8, 16), (9, 17), (38, 22), (39, 23), (40, 24), (7, 29), (8, 30)):
        c.set(gx, gy, gl[6])
    c.set(7, 15, wh[6])

    # Lower Paneled Dark-Cedar & Brass Base Plinth (x=4..43, y=37..44)
    c.fill_rect(4, 37, 43, 44, dw[0])
    for bx1, bx2 in ((6, 22), (25, 41)):
        c.fill_rect(bx1, 38, bx2, 42, wd[3])
        c.stroke_rect(bx1, 38, bx2, 42, dw[2])
        c.hline(bx1 + 1, bx2 - 1, 38, cd[4])
    # Dark stone/bronze bottom kick molding (y=43..44)
    c.fill_rect(5, 43, 42, 44, st[1])
    c.hline(5, 42, 43, st[3])

    c.save("jp-j13-food-sample-shkd")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j13-gyudon-u-counter", 4, 2, "B"),
    ("jp-j13-soba-noodle-stone", 3, 2, "B"),
    ("jp-j13-udon-self-line", 4, 2, "B"),
    ("jp-j13-curry-shop-countr", 4, 2, "B"),
    ("jp-j13-teishoku-deli-cs", 4, 2, "B"),
    ("jp-j13-tonkatsu-fry-cnt", 4, 2, "B"),
    ("jp-j13-shokudo-table-4p", 3, 2, "B"),
    ("jp-j13-soba-noren-indigo", 3, 2, "A"),
    ("jp-j13-unagi-grill-win", 3, 3, "A"),
    ("jp-j13-food-sample-shkd", 3, 3, "A"),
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
        "J13 Gyudon, Udon, Soba, Curry & Shokudo Diner - Batch j13_b06 (4x QA + 1x | fable-city.json)",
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
    gen_gyudon_u_counter()
    gen_soba_noodle_stone()
    gen_udon_self_line()
    gen_curry_shop_countr()
    gen_teishoku_deli_cs()
    gen_tonkatsu_fry_cnt()
    gen_shokudo_table_4p()
    gen_soba_noren_indigo()
    gen_unagi_grill_win()
    gen_food_sample_shkd()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
