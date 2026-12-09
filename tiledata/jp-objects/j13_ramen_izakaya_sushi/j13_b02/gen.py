#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J13 Ramen, Izakaya, Sushi, Yakitori & Okonomiyaki — Batch j13_b02
(회전초밥·에도마에 스시 카운터·수조 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned Edomae hinoki counter, kaiten-zushi conveyor, booths, noren & private room!)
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
# 1. jp-j13-sushi-hinoki-cnt (64x32, 4x2, Class B)
# Unmanned pale hinoki cypress traditional Edomae sushi bar counter with glass
# refrigerated neta case displaying red tuna, salmon, shrimp and wooden stools.
# NO people!
# ==============================================================================
def gen_sushi_hinoki_cnt() -> None:
    c = Canvas(64, 32)
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    rd = P["red"]
    or_ = P["orange"]
    pk = P["pink"]
    yl = P["yellow"]
    gr = P["green"]
    pv = P["pavement"]
    kr = P["kuro"]

    # 1. Ground contact shadow under counter & 3 hinoki stools
    c.shadow_rect(3, 22, 61, 26, pv[0], pv[1])
    for sx in (13, 31, 49):
        c.shadow_rect(sx - 4, 27, sx + 5, 30, pv[0], pv[1])

    # 2. Main Hinoki Cypress Counter Body (x=2..61, y=6..25)
    # Deep 3/4 Pale Hinoki Slab Countertop (x=2..61, y=6..14: 9px deep!)
    _draw_top_plane(c, 2, 6, 61, 14, dw[1], cd[5], cr[4], cr[5], cr[6], cd[2], grain=True)

    # Vertical slatted Hinoki front apron & recessed dark cedar toe-kick (y=15..25)
    c.fill_rect(3, 15, 60, 23, cd[5])
    c.stroke_rect(3, 15, 60, 25, dw[0])
    # Warm Hinoki vertical kumiko lattice slats
    for vx in range(5, 59, 3):
        c.vline(vx, 15, 22, cr[5])
        c.vline(vx + 1, 15, 22, cd[4])
        c.vline(vx + 2, 15, 22, wd[3])
    # Horizontal mid trim & recessed dark toe-kick
    c.hline(4, 59, 15, cd[3])
    c.hline(4, 59, 22, dw[1])
    c.fill_rect(4, 23, 59, 24, dw[1])

    # 3. Refrigerated Glass Neta Showcase mounted along back-left of counter (x=5..43, y=2..10)
    c.fill_rect(5, 2, 43, 10, st[1])
    # 3/4 Glass Top Roof of Neta Case (y=2..5)
    c.hline(5, 43, 2, st[0])
    c.hline(6, 42, 3, gl[6])
    c.hline(6, 42, 4, gl[5])
    c.hline(5, 43, 5, st[5])  # front top chrome mullion
    # Diagonal glass specular glints on top
    c.hline(9, 14, 3, wh[6])
    c.hline(27, 32, 3, wh[6])

    # Interior wooden hinoki neta tray & chilled fish fillets visible inside glass (x=6..42, y=6..9)
    c.fill_rect(6, 6, 42, 9, gl[2])
    c.vline(5, 2, 10, st[0])
    c.vline(43, 2, 10, st[0])
    c.vline(6, 5, 9, st[5])
    c.vline(42, 5, 9, st[4])
    c.hline(5, 43, 10, st[3])  # stainless lower base rail resting on hinoki counter

    # Five distinct chilled sushi neta compartments on green sasa bamboo leaves!
    # 1) Akami & Toro Maguro Tuna (x=7..13)
    c.hline(7, 13, 9, gr[3])
    c.fill_rect(8, 6, 10, 8, rd[2])
    c.fill_rect(11, 6, 13, 8, rd[3])
    c.set(9, 6, rd[4])
    c.set(12, 7, pk[4])

    # 2) Marbled Orange Salmon (x=15..21)
    c.vline(14, 6, 9, cd[4])
    c.hline(15, 21, 9, gr[3])
    c.fill_rect(15, 6, 20, 8, or_[4])
    c.set(16, 7, wh[6])
    c.set(18, 6, wh[6])
    c.set(19, 8, or_[5])

    # 3) Pearly White Ika Squid & Tai Sea Bream (x=23..28)
    c.vline(22, 6, 9, cd[4])
    c.hline(23, 28, 9, gr[3])
    c.fill_rect(23, 6, 25, 8, wh[6])
    c.set(24, 8, cw := P["coolwhite"][4])
    c.fill_rect(26, 6, 28, 8, pk[4])
    c.set(27, 6, wh[6])

    # 4) Boiled Ebi Shrimp (x=30..35)
    c.vline(29, 6, 9, cd[4])
    c.hline(30, 35, 9, gr[3])
    for ex in (30, 32, 34):
        c.vline(ex, 6, 8, or_[4])
        c.set(ex, 7, wh[6])
        c.set(ex + 1, 8, rd[3])

    # 5) Golden Tamagoyaki Omelet Block (x=37..41)
    c.vline(36, 6, 9, cd[4])
    c.fill_rect(37, 6, 41, 8, yl[4])
    c.hline(37, 41, 6, yl[5])
    c.vline(39, 6, 8, dw[1])  # nori band

    # 4. Edomae Place Settings & Geta Serving Board on Right Counter (x=45..59, y=5..12)
    # Hinoki wooden sushi geta board (x=46..53, y=8..11) with 2 fresh nigiri
    c.fill_rect(46, 8, 53, 11, cd[5])
    c.hline(46, 53, 8, cr[6])
    c.hline(46, 53, 11, dw[1])
    # Tuna & Shrimp nigiri on geta
    c.fill_rect(47, 7, 49, 8, rd[3])
    c.set(48, 7, rd[4])
    c.set(48, 9, wh[6])
    c.fill_rect(50, 7, 52, 8, or_[4])
    c.set(51, 7, wh[6])
    c.set(51, 9, wh[6])

    # Ceramic green yunomi tea cup & dark soy sauce bottle + gari pot (x=55..59)
    c.fill_rect(55, 5, 57, 8, kr[1])  # ceramic shoyu dispenser
    c.hline(55, 57, 5, rd[3])         # red soy cap
    c.set(56, 6, kr[3])
    c.fill_rect(55, 10, 57, 12, gr[4])  # hot agari green tea cup
    c.set(56, 10, gr[5])
    # Three unmanned guest place settings (black lacquer soy dishes + chopsticks) aligned with the 3 stools
    for gx in (11, 29, 47):
        c.fill_rect(gx, 11, gx + 2, 12, kr[1])
        c.set(gx + 1, 11, dw[2])
        c.hline(gx + 3, gx + 5, 12, cd[3])  # wooden chopsticks on rest

    # 5. Three Unmanned Hinoki Cypress Stools tucked in front (cx=13, 31, 49)
    for sx in (13, 31, 49):
        # 3/4 Square Hinoki Stool Seat Top (5px deep: y=18..22) + 1px front bevel + legs
        _draw_top_plane(c, sx - 4, 18, sx + 4, 23, dw[0], cd[4], cr[4], cr[5], cr[6], wd[2], grain=False)
        # Left & right front stool legs + back leg depth offset + stretcher bar
        c.fill_rect(sx - 3, 24, sx - 2, 29, cd[4])
        c.vline(sx - 4, 24, 29, dw[0])
        c.fill_rect(sx + 2, 24, sx + 3, 29, cd[3])
        c.vline(sx + 4, 24, 29, dw[0])
        # Back legs slightly higher & darker
        c.vline(sx - 1, 24, 27, wd[2])
        c.vline(sx + 1, 24, 27, wd[2])
        # Front horizontal foot stretcher
        c.hline(sx - 2, sx + 2, 26, cd[5])
        c.hline(sx - 2, sx + 2, 27, dw[0])

    c.save("jp-j13-sushi-hinoki-cnt")


# ==============================================================================
# 2. jp-j13-sushi-conveyor-ln (64x32, 4x2, Class B)
# Japanese kaiten-zushi conveyor-belt sushi counter carrying colorful red, blue
# and gold plates of nigiri sushi and maki rolls along a chrome track. NO people!
# ==============================================================================
def gen_sushi_conveyor_ln() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    gr = P["green"]
    nv = P["navy"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(2, 26, 62, 30, pv[0], pv[1])

    # 2. Kaiten-Zushi Conveyor Housing & Front Dining Ledge (x=1..62, y=4..28)
    # Upper Stainless-Steel Conveyor Track Deck (x=1..62, y=4..14: 11px deep 3/4 track!)
    c.fill_rect(1, 4, 62, 14, st[0])
    # Back stainless guard rail
    c.hline(2, 61, 4, st[0])
    c.hline(2, 61, 5, st[6])
    c.hline(2, 61, 6, st[4])

    # Crescent-link stainless conveyor belt slats (x=2..61, y=7..13)
    c.fill_rect(2, 7, 61, 13, st[3])
    for bx in range(2, 62):
        if bx % 3 == 0:
            c.vline(bx, 7, 13, st[2])
        elif bx % 3 == 1:
            c.vline(bx, 7, 12, st[4])
            c.set(bx, 8, st[5])
        else:
            c.set(bx, 10, st[4])
    # Chrome front lip of conveyor track (y=13..14)
    c.hline(2, 61, 13, st[6])
    c.hline(1, 62, 14, st[1])

    # 3. Five Colorful Price-Coded Sushi Plates Riding on the Conveyor Belt!
    # Helper to draw a crisp 3/4 elliptical sushi plate at (cx, cy=9.5)
    def draw_kaiten_plate(cx: int, rim_dk: RGBA, rim_md: RGBA, rim_hi: RGBA) -> None:
        c.fill_ellipse(cx, 10.2, 4.6, 2.7, rim_dk)
        c.fill_ellipse(cx, 9.4, 4.5, 2.5, rim_md)
        c.fill_ellipse(cx - 0.3, 9.2, 3.8, 1.9, rim_hi)
        c.fill_ellipse(cx, 9.3, 2.8, 1.4, wh[6])  # clean white porcelain center well

    # Plate 1 (cx=8): Crimson Red Plate — Two Red Maguro Tuna Nigiri
    draw_kaiten_plate(8, rd[1], rd[3], rd[4])
    for nx in (6, 9):
        c.hline(nx, nx + 1, 9, wh[6])   # shari rice base
        c.hline(nx, nx + 2, 8, rd[3])   # tuna slice
        c.set(nx + 1, 7, rd[4])

    # Plate 2 (cx=20): Cobalt Blue Plate — Two Marbled Orange Salmon Nigiri
    draw_kaiten_plate(20, bl[1], bl[3], bl[5])
    for nx in (18, 21):
        c.hline(nx, nx + 1, 9, wh[6])
        c.hline(nx, nx + 2, 8, or_[4])
        c.set(nx + 1, 7, or_[5])
        c.set(nx, 8, wh[6])             # white salmon fat stripe

    # Plate 3 (cx=32): Luxury Gold Plate — Two Ikura Salmon-Roe Gunkan Maki + Clear Dome Cloche!
    draw_kaiten_plate(32, yl[1], yl[3], yl[5])
    for gx in (30, 33):
        c.fill_rect(gx, 8, gx + 1, 9, kr[1])   # dark nori seaweed collar
        c.set(gx, 7, or_[4])                   # glistening orange ikura roe
        c.set(gx + 1, 7, rd[4])
    # Clear protective plastic kaiten dome rim arc over gold plate
    c.hline(30, 34, 5, wh[6])
    c.set(29, 6, gl := P["glass"][6])
    c.set(35, 6, gl)
    c.set(32, 4, cw[5])  # dome handle knob

    # Plate 4 (cx=44): Silver Plate — Four Kappa & Tekka Maki Rolls
    draw_kaiten_plate(44, st[2], cw[3], cw[5])
    for mx, my, fill_c in ((42, 8, rd[3]), (45, 8, gr[4]), (43, 9, gr[4]), (46, 9, rd[4])):
        c.fill_rect(mx, my, mx + 1, my + 1, kr[1])
        c.set(mx, my, wh[6])
        c.set(mx + 1, my, fill_c)

    # Plate 5 (cx=56): Coral-Red Plate — Plump Ebi Shrimp & Golden Tamago Nigiri
    draw_kaiten_plate(56, rd[2], pk[3], pk[4])
    # Shrimp nigiri left
    c.hline(54, 56, 8, or_[4])
    c.set(55, 8, wh[6])
    c.set(54, 9, rd[4])  # shrimp tail
    # Tamago nigiri right
    c.hline(57, 58, 8, yl[4])
    c.set(57, 7, yl[5])
    c.set(58, 8, kr[1])  # nori belt

    # 4. Lower Guest Wood Counter Shelf in front of Track (x=1..62, y=15..20: 6px 3/4 shelf!)
    _draw_top_plane(c, 1, 15, 62, 20, dw[1], cd[4], cr[4], cr[5], cr[6], wd[2], grain=True)

    # Built-in guest hot-water matcha taps, soy sauce & ginger boxes spaced along counter shelf!
    for tx in (15, 45):
        # Chrome push-button hot water tap
        c.fill_rect(tx, 14, tx + 1, 17, st[5])
        c.set(tx, 14, wh[6])
        c.set(tx + 1, 16, kr[1])  # black push lever
        # Small red-cap soy bottle & green tea powder tin beside tap
        c.fill_rect(tx + 4, 15, tx + 5, 17, kr[1])
        c.hline(tx + 4, tx + 5, 15, rd[3])
        c.fill_rect(tx + 7, 15, tx + 8, 17, gr[3])
        c.hline(tx + 7, tx + 8, 15, st[5])
    # Central chopstick dispenser box
    c.fill_rect(29, 16, 34, 18, dw[2])
    c.hline(30, 33, 16, cr[5])

    # 5. Front Vertical Counter Paneling (x=2..61, y=21..28)
    c.fill_rect(2, 21, 61, 26, wd[4])
    c.stroke_rect(2, 21, 61, 28, dw[0])
    # Clean modern Japanese slatted wood panels + deep navy baseboard
    for px in range(5, 59, 6):
        c.vline(px, 21, 25, cd[5])
        c.vline(px + 3, 21, 25, wd[2])
    c.fill_rect(3, 26, 60, 27, nv[1])
    # Chrome footrest rail across bottom front
    c.hline(6, 57, 26, st[5])
    for fx in (8, 24, 39, 55):
        c.vline(fx, 26, 28, st[3])

    c.save("jp-j13-sushi-conveyor-ln")


# ==============================================================================
# 3. jp-j13-sushi-conveyor-tb (64x32, 4x2, Class B)
# Modern conveyor-sushi booth table with touch ordering tablet, hot-water matcha
# tap, green tea tin, pickled ginger jar and cushioned benches. NO people!
# ==============================================================================
def gen_sushi_conveyor_tb() -> None:
    c = Canvas(64, 32)
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    nv = P["navy"]
    bl = P["blue"]
    st = P["steel"]
    wh = P["white"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    pk = P["pink"]
    kr = P["kuro"]
    gl = P["glass"]
    pv = P["pavement"]

    # 1. Ground contact shadows under booth benches & central table pedestal
    c.shadow_rect(2, 26, 18, 30, pv[0], pv[1])
    c.shadow_rect(45, 26, 61, 30, pv[0], pv[1])
    c.shadow_rect(23, 27, 40, 30, pv[0], pv[1])

    # 2. Left & Right Modern Kaiten-Zushi Booth Benches (facing inward!)
    # Left Booth Bench (x=2..17, y=4..29): Backrest on outer left (x=2..8), 3/4 seat extending right (x=8..17)
    # Wooden outer shell & 5px 3/4 backrest top cap
    _draw_top_plane(c, 2, 4, 8, 9, dw[0], cd[4], cd[5], cr[5], cr[6], wd[2], grain=False)
    c.fill_rect(2, 10, 8, 28, wd[3])
    c.stroke_rect(2, 10, 8, 28, dw[0])
    c.fill_rect(3, 10, 5, 27, cd[4])
    # Tufted Navy-Blue Vinyl Backrest Cushion facing right (x=6..10, y=7..20)
    c.fill_rect(6, 7, 10, 20, nv[2])
    c.stroke_rect(6, 7, 10, 20, nv[0])
    c.vline(9, 8, 19, bl[4])
    c.vline(8, 8, 19, nv[3])
    for ty in (11, 15):
        c.hline(7, 9, ty, nv[1])
    # Plush 3/4 Navy Bench Seat Cushion (x=7..17, y=17..23: 6px deep!) + Wood base (y=24..28)
    _draw_top_plane(c, 7, 17, 17, 23, nv[0], nv[2], nv[3], bl[3], bl[4], nv[1], grain=False)
    c.fill_rect(6, 24, 17, 28, wd[3])
    c.stroke_rect(6, 24, 17, 28, dw[0])
    c.hline(7, 16, 25, cd[4])
    c.hline(7, 16, 27, dw[1])

    # Right Booth Bench (x=46..61, y=4..29): Seat on left (x=46..56), Backrest on outer right (x=55..61)
    _draw_top_plane(c, 55, 4, 61, 9, dw[0], cd[4], cd[5], cr[5], cr[6], wd[2], grain=False)
    c.fill_rect(55, 10, 61, 28, wd[3])
    c.stroke_rect(55, 10, 61, 28, dw[0])
    c.fill_rect(58, 10, 60, 27, cd[3])
    # Tufted Navy-Blue Backrest Cushion facing left (x=53..57, y=7..20)
    c.fill_rect(53, 7, 57, 20, nv[2])
    c.stroke_rect(53, 7, 57, 20, nv[0])
    c.vline(54, 8, 19, bl[4])
    c.vline(55, 8, 19, nv[3])
    for ty in (11, 15):
        c.hline(54, 56, ty, nv[1])
    # Plush 3/4 Navy Bench Seat Cushion (x=46..56, y=17..23: 6px deep!) + Wood base
    _draw_top_plane(c, 46, 17, 56, 23, nv[0], nv[2], nv[3], bl[3], bl[4], nv[1], grain=False)
    c.fill_rect(46, 24, 57, 28, wd[3])
    c.stroke_rect(46, 24, 57, 28, dw[0])
    c.hline(47, 56, 25, cd[4])
    c.hline(47, 56, 27, dw[1])

    # 3. Center Steel Table Pedestal & Foot Base (x=25..38, y=21..29)
    c.fill_rect(29, 21, 34, 27, st[2])
    c.vline(30, 21, 27, st[4])
    c.vline(29, 21, 27, st[0])
    c.vline(34, 21, 27, st[0])
    c.fill_rect(25, 27, 38, 29, st[3])
    c.stroke_rect(25, 27, 38, 29, st[0])
    c.hline(26, 37, 27, st[5])

    # 4. Bright Natural Hinoki/Beech Booth Tabletop (x=16..47, y=9..21: 13px deep 3/4 plane!)
    _draw_top_plane(c, 16, 9, 47, 21, dw[1], cd[5], cr[4], cr[5], cr[6], wd[3], grain=True)

    # 5. Back Utility Rail & Touch Ordering Tablet Stand (y=2..12)
    # Slim Class-B Angled Touch Ordering Tablet on silver bracket (x=19..29, y=2..10)
    c.fill_rect(23, 9, 25, 11, st[3])  # tablet stand post
    c.fill_rect(19, 2, 29, 9, kr[0])   # slim dark bezel (NO thick CRT box!)
    c.hline(20, 28, 2, kr[3])          # 1px slim top bezel highlight
    # Bright illuminated sushi touch-menu UI screen (x=20..28, y=3..8)
    c.fill_rect(20, 3, 28, 8, wh[6])
    c.hline(20, 28, 3, rd[3])          # red Japanese app header bar
    # Colorful sushi menu photo tiles on screen
    c.fill_rect(21, 5, 22, 6, rd[4])   # tuna icon
    c.fill_rect(24, 5, 25, 6, or_[4])  # salmon icon
    c.fill_rect(21, 7, 22, 7, yl[4])   # tamago icon
    c.fill_rect(24, 7, 25, 7, bl[4])   # fish icon
    c.fill_rect(27, 5, 28, 7, yl[4])   # yellow 'Order' button sidebar

    # Hot-Water Matcha Tap Dispenser + Green Tea Tin + Pickled Ginger Jar (x=31..45)
    # Chrome hot-water tap block (x=31..34, y=6..12)
    c.fill_rect(31, 6, 34, 11, st[4])
    c.stroke_rect(31, 6, 34, 11, st[0])
    c.hline(32, 33, 6, wh[6])
    c.set(32, 9, kr[1])   # black push spout lever
    c.hline(31, 34, 12, st[2])  # mini drip grate

    # Green Matcha Powder Tin (x=36..39, y=8..13)
    c.fill_rect(36, 8, 39, 13, gr[3])
    c.stroke_rect(36, 8, 39, 13, gr[0])
    c.hline(36, 39, 8, st[5])   # silver tin lid
    c.vline(37, 9, 12, gr[5])   # highlight

    # Pickled Pink Gari Ginger Box with clear lid & silver tongs (x=41..45, y=9..13)
    c.fill_rect(41, 9, 45, 13, kr[1])
    c.fill_rect(42, 10, 44, 12, pk[4])  # pale pink pickled ginger visible inside!
    c.set(42, 10, pk[5])
    c.set(44, 9, st[6])                 # tiny metal tongs handle

    # Tabletop Dining Details in foreground (y=14..18):
    # Two steaming green tea cups (yunomi) + soy sauce bottle + chopstick box
    c.fill_rect(20, 14, 22, 17, cr[6])  # ceramic tea cup left
    c.set(21, 14, gr[4])                # green matcha liquid
    c.vline(20, 15, 17, cd[4])

    c.fill_rect(40, 15, 42, 18, cr[6])  # ceramic tea cup right
    c.set(41, 15, gr[4])
    c.vline(42, 16, 18, cd[4])

    # Small red-cap soy bottle & stacked empty red/blue sushi plates at center-front
    c.fill_rect(26, 14, 28, 17, kr[1])
    c.hline(26, 28, 14, rd[3])
    # Mini 2-plate stack on table (x=32..37, y=15..18)
    c.fill_ellipse(34.5, 17.0, 2.8, 1.5, bl[3])
    c.fill_ellipse(34.5, 16.0, 2.8, 1.5, rd[3])
    c.fill_ellipse(34.5, 15.8, 1.8, 0.9, wh[6])

    c.save("jp-j13-sushi-conveyor-tb")


# ==============================================================================
# 4. jp-j13-sushi-fish-wall (48x32, 3x2, Class A)
# Traditional Japanese sushi-shop wall decorated with vertical cypress fish-name
# kanji plaques and a framed blue ukiyo-e sea-bream print.
# ==============================================================================
def gen_sushi_fish_wall() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    rd = P["red"]
    pk = P["pink"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 27, 45, 30, pv[0], pv[1])

    # 2. Class A 3/4 Top Hinoki/Cedar Timber Wall Beam Cap (x=2..45, y=2..8: 7px deep!)
    _draw_top_plane(c, 2, 2, 45, 8, dw[0], cd[3], cd[4], cd[5], cd[6], dw[1], grain=True)

    # 3. Main Sushi-Shop Wall Body (x=2..45, y=9..28)
    c.fill_rect(2, 9, 45, 28, dw[0])
    # Left & right vertical cedar structural pillars (x=2..4 & x=43..45)
    c.fill_rect(3, 9, 4, 27, cd[4])
    c.vline(3, 9, 27, cd[5])
    c.fill_rect(43, 9, 44, 27, cd[3])

    # Upper Shikkui Cream Plaster Wall (x=5..42, y=9..22)
    for wy in range(9, 23):
        for wx in range(5, 43):
            col = cr[5] if (wx + wy * 2) < 58 else cr[4]
            if (wx * 5 + wy * 7) % 19 == 0:
                col = kn[3]
            c.set(wx, wy, col)
    c.hline(5, 42, 9, kn[2])  # soft shadow beneath upper lintel beam

    # Lower Cedar Wainscot Dado Paneling (x=5..42, y=23..28)
    c.hline(5, 42, 23, dw[1])
    c.hline(5, 42, 24, cd[5])
    for wx in range(5, 43):
        col = cd[4] if wx % 3 != 0 else wd[2]
        c.vline(wx, 25, 27, col)
    c.hline(3, 44, 28, dw[0])

    # 4. Left Half (x=6..26, y=10..21): Five Vertical Hinoki Fish-Name Kanji Plaques (Kifuda)!
    # Dark-wood horizontal hanging rail across top of plaques
    c.hline(6, 26, 10, dw[1])
    plaques = [
        (6, True),   # 鮪 (Maguro) + red special stamp
        (10, False), # 鯛 (Tai)
        (14, False), # 鮭 (Sake)
        (18, False), # 蛸 (Tako)
        (22, True),  # 雲丹 (Uni) + red market-price stamp
    ]
    for idx, (px, has_red) in enumerate(plaques):
        # Vertical 3x11 cypress wooden tag with 1px plaster gap (px+3) between adjacent plaques
        c.fill_rect(px, 11, px + 2, 21, cr[6] if idx % 2 == 0 else cd[6])
        c.vline(px + 2, 11, 21, cd[4])
        c.hline(px, px + 2, 21, dw[1])
        c.set(px + 1, 10, kr[0])  # hanging nail/hook
        # Crisp dark sumi-ink vertical kanji strokes centered on each tag
        c.set(px + 1, 12, kr[0])
        c.set(px + (idx % 2), 13, kr[0])
        c.set(px + 1, 14, kr[0])
        c.set(px + 1, 16, kr[0])
        c.set(px + ((idx + 1) % 2), 17, kr[0])
        if has_red:
            c.set(px + 1, 19, rd[3])  # red price/recommendation seal
        else:
            c.set(px + 1, 19, kr[1])

    # 5. Right Half (x=28..41, y=10..21): Framed Blue Ukiyo-e Sea-Bream (Tai) Woodblock Print!
    # Dark cedar wood frame + crisp white washi mat border
    c.fill_rect(28, 10, 41, 21, dw[1])
    c.stroke_rect(28, 10, 41, 21, dw[0])
    c.hline(29, 40, 10, wd[4])
    c.vline(28, 10, 20, wd[3])
    c.fill_rect(29, 11, 40, 20, wh[6])  # white paper mat

    # Inner Ukiyo-e art canvas (x=30..39, y=12..19)
    # Prussian blue sky/sea gradient + frothy white wave crests
    c.fill_rect(30, 12, 39, 15, gl[5])
    c.fill_rect(30, 16, 39, 19, bl[2])
    c.hline(30, 39, 16, bl[4])
    # Dynamic white Hokusai-style wave foam curls
    for fx, fy in ((30, 17), (31, 16), (32, 16), (36, 18), (37, 17), (38, 17), (34, 19)):
        c.set(fx, fy, wh[6])
    # Leaping Crimson-Pink Tai (Sea Bream) centered in print (x=32..38, y=13..17)
    c.fill_rect(33, 14, 36, 16, rd[3])
    c.hline(33, 35, 15, pk[4])
    c.set(34, 13, rd[4])  # dorsal fin
    c.set(32, 15, wh[6])  # eye ring
    c.set(33, 15, nv[0])  # pupil
    c.set(37, 14, rd[4])  # forked tail upper
    c.set(37, 16, rd[3])  # forked tail lower
    # Tiny red artist hanko stamp in top-right of print
    c.set(39, 12, rd[3])
    c.set(39, 13, rd[4])

    c.save("jp-j13-sushi-fish-wall")


# ==============================================================================
# 5. jp-j13-sushi-hangiri-tb (48x32, 3x2, Class B)
# Sushi chef wooden prep station holding a wide copper-banded cedar hangiri rice
# tub, bamboo uchiwa fan, gleaming yanagiba knife and bamboo rolling mat.
# ==============================================================================
def gen_sushi_hangiri_tb() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    sw = P["straw"]
    st = P["steel"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 45, 30, pv[0], pv[1])

    # 2. Lower Prep Station Frame, Legs & Storage Shelf (x=2..45, y=17..29)
    # Open lower storage shelf (x=5..42, y=21..26)
    c.fill_rect(5, 18, 42, 26, dw[1])
    c.fill_rect(5, 23, 42, 26, wd[3])
    c.hline(5, 42, 23, cd[4])
    c.hline(5, 42, 26, dw[0])

    # Items stored neatly on lower shelf:
    # Left: Dark brown glass rice-vinegar (komesu) bottles with cream labels (x=8..15, y=19..25)
    for vx in (8, 12):
        c.fill_rect(vx, 19, vx + 2, 24, dw[2])
        c.set(vx + 1, 18, yl := P["yellow"][4])  # gold bottle cap
        c.fill_rect(vx, 21, vx + 2, 22, cr[5])   # white/cream vinegar label
        c.set(vx + 1, 21, rd[3])
    # Center: Folded crisp white cotton chef towels (fukin, x=18..27, y=21..24)
    c.fill_rect(18, 21, 27, 24, wh[5])
    c.hline(18, 27, 21, wh[6])
    c.hline(18, 27, 23, cw[3])
    # Right: Stacked hinoki sushi boxes / neta trays (x=30..39, y=20..24)
    c.fill_rect(30, 20, 39, 24, cd[5])
    c.stroke_rect(30, 20, 39, 24, dw[0])
    c.hline(31, 38, 22, wd[2])

    # Four sturdy wooden corner legs (left & right front + back depth)
    for lx in (2, 42):
        c.fill_rect(lx, 17, lx + 3, 29, wd[4])
        c.stroke_rect(lx, 17, lx + 3, 29, dw[0])
        c.vline(lx + 1, 18, 28, cd[5])

    # 3. Thick Artisan Butcher-Block Hinoki Prep Tabletop (x=2..45, y=6..18: 13px deep 3/4 top!)
    _draw_top_plane(c, 2, 6, 45, 18, dw[0], cd[4], cd[5], cr[4], cr[5], wd[2], grain=True)

    # 4. Left-Center Atop Table (cx=14, cy=9): Wide Copper-Banded Cedar Hangiri Rice Tub!
    # Shadow of tub on tabletop
    c.fill_ellipse(14.5, 12.2, 8.8, 4.2, cd[3])
    # Outer cedar tub wall (y=5..13) with TWO gleaming copper bands!
    c.fill_ellipse(14.0, 11.2, 8.5, 4.0, dw[0])
    c.fill_ellipse(14.0, 10.6, 8.2, 3.7, or_[3])   # lower copper hoop
    c.fill_ellipse(14.0, 9.8, 8.2, 3.6, cd[5])     # sawara cedar staves
    c.fill_ellipse(14.0, 8.8, 8.3, 3.6, or_[4])    # upper bright copper hoop!
    # Vertical stave lines & bright copper specular glints
    for sx in (8, 11, 14, 17, 20):
        c.set(sx, 10, wd[3])
    c.hline(10, 14, 11, or_[5])
    c.hline(9, 13, 9, or_[5])

    # 3/4 Elliptical Cedar Rim & Fluffy Seasoned White Shari Sushi Rice Inside!
    c.fill_ellipse(14.0, 7.5, 8.6, 3.7, dw[1])
    c.fill_ellipse(14.0, 7.6, 8.1, 3.3, cd[6])
    c.fill_ellipse(14.0, 7.7, 6.9, 2.5, wh[5])
    c.fill_ellipse(13.6, 7.5, 5.6, 1.9, wh[6])
    # Subtle rice grain sparkle texture
    for rx, ry in ((11, 7), (14, 8), (16, 7), (18, 8), (12, 8)):
        c.set(rx, ry, cw[4])
    # Wooden Shamoji rice paddle resting diagonally across right rim of hangiri (x=17..23, y=4..8)
    c.line(17, 7, 22, 4, cr[6])
    c.fill_rect(16, 6, 18, 8, cr[5])
    c.set(17, 7, wh[6])

    # 5. Bamboo Uchiwa Fan resting beside Hangiri (x=21..28, y=11..15)
    c.fill_ellipse(24.5, 13.0, 3.0, 1.9, dw[1])
    c.fill_ellipse(24.5, 12.8, 2.5, 1.5, wh[6])
    c.set(24, 12, rd[3])            # tiny red calligraphy emblem on fan
    c.set(25, 13, rd[4])
    c.hline(27, 29, 13, sw[4])      # bamboo fan handle

    # 6. Right Side Atop Table (x=28..43, y=7..15): Bamboo Makisu Rolling Mat & Yanagiba Knife!
    # Unrolled woven bamboo makisu mat (x=28..42, y=7..12) with half-rolled nori maki
    c.fill_rect(28, 7, 42, 12, sw[4])
    c.stroke_rect(28, 7, 42, 12, wd[2])
    for my in range(8, 12):
        col = sw[5] if my % 2 == 0 else sw[3]
        c.hline(29, 41, my, col)
    # Twin vertical white cotton binding threads across bamboo slats
    c.vline(31, 8, 11, cr[6])
    c.vline(39, 8, 11, cr[6])
    # Nori seaweed sheet with white rice, red tuna & green cucumber core ready to roll!
    c.fill_rect(32, 8, 38, 11, kr[1])
    c.fill_rect(33, 9, 37, 10, wh[6])
    c.hline(33, 37, 9, rd[3])
    c.set(35, 10, gr[4])

    # Gleaming long Yanagiba sashimi knife in front of mat (x=29..43, y=14..15)
    # Pale magnolia wood handle + dark horn bolster (x=29..33)
    c.hline(29, 32, 14, cr[6])
    c.hline(29, 32, 15, cd[4])
    c.vline(33, 14, 15, kr[0])
    # Long tapered mirror-polished steel blade (x=34..43)
    c.hline(34, 42, 14, wh[6])
    c.hline(34, 41, 15, st[4])
    c.set(43, 14, st[5])  # sharp yanagiba tip

    c.save("jp-j13-sushi-hangiri-tb")


# ==============================================================================
# 6. jp-j13-sushi-aquarium-lv (48x48, 3x3, Class A)
# Illuminated cyan-blue glass Japanese sushi-restaurant live seafood aquarium
# tank housing swimming sea bream, flounder and bubbling air stone.
# ==============================================================================
def gen_sushi_aquarium_lv() -> None:
    c = Canvas(48, 48)
    st = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    sn = P["stone"]
    sw = P["straw"]
    rd = P["red"]
    pk = P["pink"]
    or_ = P["orange"]
    ch = P["cha"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 42, 45, 46, pv[0], pv[1])

    # 2. Class A 3/4 Top Canopy & Shimmering Open Water Rim (x=3..44, y=2..10: 9px deep!)
    _draw_top_plane(c, 3, 2, 44, 10, st[0], st[3], st[4], st[5], st[6], st[1], grain=False)
    # Recessed illuminated cyan water top plane visible inside top stainless rim (x=5..42, y=4..8)
    c.fill_rect(5, 4, 42, 8, gl[3])
    c.hline(5, 42, 4, st[2])
    c.hline(5, 42, 5, tl[3])
    for wx in range(7, 40, 5):
        c.hline(wx, wx + 2, 6 + (wx % 2), gl[6])
    # Sleek LED light bar & chiller return pipe mounted across back of top rim (x=7..40, y=2..4)
    c.fill_rect(7, 2, 40, 4, kr[1])
    c.hline(8, 39, 2, st[5])
    c.hline(9, 38, 4, wh[6])  # bright downward LED strip glow

    # 3. Main Illuminated Cyan-Blue Glass Aquarium Showcase (x=3..44, y=10..31)
    c.fill_rect(3, 10, 44, 31, st[0])
    # Brushed stainless corner vertical pillars
    c.vline(4, 10, 31, st[5])
    c.vline(43, 10, 31, st[4])

    # Illuminated cyan-blue water body (x=5..42, y=10..30)
    for wy in range(10, 29):
        for wx in range(5, 43):
            if wy == 10:
                col = gl[6]
            elif wy <= 13:
                col = gl[5] if (wx + wy) % 5 != 0 else tl[4]
            elif wy <= 21:
                col = gl[4] if (wx * 3 + wy) % 7 != 0 else tl[3]
            else:
                col = gl[3]
            c.set(wx, wy, col)
    # Sparkling meniscus ripples along top front water line (y=11)
    for rx in range(7, 41, 4):
        c.hline(rx, rx + 1, 11, wh[6])

    # Natural rocky reef & sandy gravel floor inside tank (x=5..42, y=27..30)
    for gx in range(5, 43):
        c.set(gx, 29, sw[4] if gx % 2 == 0 else sn[4])
        c.set(gx, 30, cd[3] if gx % 3 == 0 else sn[2])
    # Dark coastal reef rocks on center-right bed (x=22..33, y=25..29)
    c.fill_ellipse(27, 27.5, 5.2, 2.2, sn[1])
    c.fill_ellipse(26.5, 27.0, 4.2, 1.6, sn[2])

    # Blue porous Air-Stone & Vigorous Rising White/Cyan Bubble Column (x=35..40, y=11..29)
    c.fill_rect(35, 28, 39, 29, bl[4])
    c.hline(36, 38, 28, bl[5])
    bubbles = [
        (37, 27), (36, 25), (38, 24), (37, 22), (35, 20), (38, 19),
        (36, 17), (39, 16), (37, 14), (35, 13), (38, 12), (36, 11),
    ]
    for idx, (bx, by) in enumerate(bubbles):
        c.set(bx, by, wh[6] if idx % 2 == 0 else gl[6])

    # Swimming Fish 1 (Upper-Left, x=8..19, y=14..19): Prized Pink-Red Madai (Sea Bream) facing left!
    c.fill_ellipse(13.0, 16.5, 4.2, 2.3, rd[3])
    c.fill_ellipse(12.6, 16.7, 3.2, 1.6, pk[4])
    c.hline(11, 14, 17, pk[5])     # pearly pink-silver belly
    c.hline(11, 15, 14, rd[4])     # spiky dorsal fin crest
    c.set(10, 16, wh[6])           # eye ring
    c.set(9, 16, kr[0])            # crisp pupil
    # Forked crimson tail fin on right (x=17..19)
    c.vline(17, 15, 18, rd[3])
    c.set(18, 14, rd[4])
    c.set(18, 18, rd[4])
    c.set(13, 16, wh[6])           # iridescent scale sparkle

    # Swimming Fish 2 (Upper-Right, x=22..32, y=13..18): Silver-Blue Shimano-Aji / Young Bream facing right!
    c.fill_ellipse(27.5, 15.5, 3.8, 2.0, bl[4])
    c.fill_ellipse(27.8, 15.7, 2.8, 1.3, cw[5])
    c.set(30, 15, kr[0])           # eye facing right
    c.set(29, 15, wh[6])
    c.hline(26, 29, 13, bl[3])     # dorsal fin
    c.set(23, 14, bl[4])           # forked tail left-top
    c.set(23, 17, bl[4])           # forked tail left-bottom
    c.set(24, 15, bl[3])

    # Bottom-Left Fish (x=7..19, y=24..28): Mottled Olive-Brown Hirame (Flounder) on gravel!
    c.fill_ellipse(13.0, 26.8, 5.2, 1.8, ch[3])
    c.fill_ellipse(12.8, 26.5, 4.0, 1.2, ch[4])
    for sx, sy, sc in ((11, 26, sw[5]), (14, 27, dw[2]), (15, 26, wh[5]), (10, 26, kr[0]), (10, 27, kr[0])):
        c.set(sx, sy, sc)
    c.set(18, 26, ch[5])           # flounder tail tip

    # Two Live Awabi (Abalone) clinging to the center-right reef rocks (x=23..31, y=25..28)
    for ax, ay in ((24, 26), (29, 27)):
        c.fill_rect(ax, ay, ax + 2, ay + 1, tl[1])
        c.hline(ax, ax + 1, ay, tl[3])
        c.set(ax + 1, ay, gl[6])   # pearlescent shell pore highlight

    # Crisp diagonal glass reflection streaks on front aquarium pane
    c.line(6, 13, 9, 16, wh[6])
    c.line(7, 16, 9, 18, gl[6])
    c.line(39, 13, 41, 15, wh[6])

    # 4. Refined Lower Slatted Cedar Chiller/Sump Cabinet Base (x=3..44, y=32..44)
    c.hline(3, 44, 31, st[5])      # stainless drip sill
    c.fill_rect(3, 32, 44, 44, dw[0])
    c.fill_rect(4, 33, 43, 42, wd[3])
    c.hline(4, 43, 33, cd[5])

    # Left chiller control panel with digital blue '12°C' readout & louver vents (x=6..16, y=35..41)
    c.fill_rect(6, 35, 16, 41, st[2])
    c.stroke_rect(6, 35, 16, 41, dw[0])
    c.fill_rect(7, 36, 12, 38, kr[0])
    c.set(8, 37, gl[6])            # glowing cyan digits
    c.set(10, 37, gl[6])
    c.set(11, 37, wh[6])
    c.set(14, 37, P["green"][4])   # green power LED
    c.hline(7, 15, 40, st[0])      # chiller intake vent

    # Right double slatted hinoki/cedar cabinet doors (x=18..41, y=35..41)
    for dx1, dx2 in ((18, 29), (30, 41)):
        c.fill_rect(dx1, 35, dx2, 41, cd[4])
        c.stroke_rect(dx1, 35, dx2, 41, dw[0])
        for vx in range(dx1 + 2, dx2, 2):
            c.vline(vx, 36, 40, wd[2])
    c.set(28, 38, st[5])           # door pulls
    c.set(31, 38, st[5])
    # Dark recessed kickplate at bottom
    c.fill_rect(4, 43, 43, 43, dw[1])

    c.save("jp-j13-sushi-aquarium-lv")


# ==============================================================================
# 7. jp-j13-sushi-noren-navy (48x32, 3x2, Class A)
# Crisp deep-indigo Japanese sushi-bar split fabric noren curtain printed with
# clean white crest and sushi calligraphy. Open walkthrough, NO people!
# ==============================================================================
def gen_sushi_noren_navy() -> None:
    c = Canvas(48, 32)
    kw = P["kawara"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    nv = P["navy"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    sw = P["straw"]
    sn = P["stone"]
    pv = P["pavement"]
    yl = P["yellow"]

    # 1. Ground contact shadows under left & right doorposts (center open walkthrough!)
    c.shadow_rect(2, 27, 12, 30, pv[0], pv[1])
    c.shadow_rect(35, 27, 45, 30, pv[0], pv[1])

    # 2. Class A 3/4 Traditional Tiled Eave Canopy & Hinoki Lintel (x=2..45, y=2..9: 8px deep!)
    # Slanted dark-slate kawara roof tile top plane (y=2..6) + hinoki fascia beam (y=7..8) + eave shadow (y=9)
    c.fill_rect(2, 2, 45, 9, dw[0])
    for ry in range(3, 7):
        base_col = kw[4] if ry == 3 else (kw[3] if ry in (4, 5) else kw[2])
        c.hline(3, 44, ry, base_col)
    # Vertical kawara tile ribs across 3/4 eave slope
    for rx in range(5, 43, 4):
        c.vline(rx, 3, 6, kw[5])
        c.vline(rx + 1, 3, 6, kw[1])
        c.set(rx, 6, kw[6])  # round eave-end tile highlight (nokimaru)
    # Pale Hinoki cypress front lintel beam under eaves (y=7..8)
    c.hline(3, 44, 7, cr[5])
    c.hline(3, 44, 8, cd[5])
    c.hline(3, 44, 9, dw[1])

    # 3. Left & Right Hinoki Timber Jambs & Shoji Lattice Sidelights (x=3..10 & x=37..44, y=10..29)
    for sx1, sx2 in ((3, 10), (37, 44)):
        c.fill_rect(sx1, 10, sx2, 29, dw[0])
        # Outer & inner vertical hinoki posts
        c.vline(sx1 + 1, 10, 28, cd[5])
        c.vline(sx2 - 1, 10, 28, cd[4])
        # Warm backlit shoji lattice window panel (y=11..23)
        c.fill_rect(sx1 + 2, 11, sx2 - 2, 23, cr[5])
        c.hline(sx1 + 2, sx2 - 2, 15, cd[3])
        c.hline(sx1 + 2, sx2 - 2, 19, cd[3])
        c.vline((sx1 + sx2) // 2, 11, 23, cd[3])
        # Lower solid cedar kick panel (y=24..28)
        c.fill_rect(sx1 + 2, 24, sx2 - 2, 28, cd[3])
        c.hline(sx1 + 2, sx2 - 2, 24, dw[1])

    # 4. Open Unmanned Walkthrough Doorway Threshold (x=11..36, y=10..29) — NO PEOPLE!
    # Warm darkened sushi-shop interior depth above & behind noren, stone threshold below
    c.fill_rect(11, 10, 36, 25, dw[1])
    # Warm subtle interior lantern glow peeking below noren on far wall (y=22..24)
    c.hline(14, 33, 22, wd[2])
    c.hline(18, 29, 23, wd[3])
    c.set(23, 22, yl[3])
    c.set(24, 22, yl[3])
    # Clean granite stone entrance threshold step at floor (x=11..36, y=26..29)
    c.fill_rect(11, 26, 36, 28, sn[3])
    c.hline(11, 36, 26, sn[4])
    c.hline(11, 36, 29, sn[1])
    for gx in (19, 28):
        c.vline(gx, 26, 28, sn[2])

    # 5. Bamboo Noren Rod & 3-Panel Deep-Indigo 'すし' Noren Curtain (x=11..36, y=10..21)
    # Horizontal bamboo pole at y=10
    c.hline(11, 36, 10, sw[4])
    for lx in range(12, 36, 3):
        c.set(lx, 10, nv[2])  # indigo cloth hanging loops

    # Three split indigo fabric panels: [Crest: x=11..18], [す: x=20..27], [し: x=29..36]
    # 1px open vertical slits at x=19 and x=28!
    panels = [(11, 18), (20, 27), (29, 36)]
    for px1, px2 in panels:
        for ny in range(11, 22):
            for nx in range(px1, px2 + 1):
                if ny == 21:
                    col = nv[0]  # bottom hem shadow
                elif nx == px1:
                    col = nv[3]  # left top-left lit fold
                elif nx == px2:
                    col = nv[1]  # right fold shadow
                else:
                    col = nv[2] if (nx + ny) % 7 != 0 else bl[2]
                c.set(nx, ny, col)
        # Subtle white bottom stitch/border accent
        c.hline(px1 + 1, px2 - 1, 20, nv[3])

    # Panel 1 (x=11..18, y=13..18): Crisp White Circular Sushi-Shop Crest (Maru-ni-Nami / Crest)
    crest_pts = [
        (14, 13), (15, 13),
        (13, 14), (16, 14),
        (13, 15), (14, 15), (15, 15), (16, 15),
        (13, 16), (16, 16),
        (14, 17), (15, 17),
    ]
    for cx, cy in crest_pts:
        c.set(cx, cy, wh[6])
    c.set(14, 16, cw[4])

    # Panel 2 (x=20..27, y=12..19): Crisp Readable White Hiragana 'す'
    su_pts = [
        (21, 14), (22, 14), (23, 14), (24, 14), (25, 14), (26, 14),  # horizontal stroke
        (24, 12), (24, 13), (24, 15), (24, 16), (24, 17),            # vertical stem
        (23, 16), (22, 16), (22, 17), (23, 17),                      # inner loop of す
        (24, 18), (23, 19),                                          # sweeping tail
    ]
    for cx, cy in su_pts:
        c.set(cx, cy, wh[6])

    # Panel 3 (x=29..36, y=12..19): Crisp Readable White Hiragana 'し'
    shi_pts = [
        (31, 13), (31, 14), (31, 15), (31, 16), (31, 17),
        (32, 18), (33, 18), (34, 18), (35, 17), (35, 16),
    ]
    for cx, cy in shi_pts:
        c.set(cx, cy, wh[6])
    c.set(32, 17, cw[4])  # smooth inner brush curve

    c.save("jp-j13-sushi-noren-navy")


# ==============================================================================
# 8. jp-j13-sushi-sign-lantern (32x48, 2x3, Class A)
# Traditional Japanese sushi restaurant illuminated rectangular white standing
# box-lantern sign framed in dark cedar.
# ==============================================================================
def gen_sushi_sign_lantern() -> None:
    c = Canvas(32, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kw = P["kawara"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    yl = P["yellow"]
    sn = P["stone"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 42, 27, 46, pv[0], pv[1])

    # 2. Class A 3/4 Pitched Dark-Cedar & Slate Mini Roof Cap (x=4..27, y=3..10: 8px deep!)
    c.fill_rect(4, 4, 27, 10, dw[0])
    # Top ridge beam (x=7..24, y=3..4)
    c.fill_rect(7, 3, 24, 4, dw[0])
    c.hline(8, 23, 3, cd[5])
    c.hline(8, 23, 4, wd[3])
    # 3/4 Sloped dark slate/cedar shingle top plane (y=5..8)
    for ry in range(5, 9):
        col = kw[3] if ry <= 6 else kw[2]
        c.hline(5, 26, ry, col)
    for rx in range(6, 26, 3):
        c.vline(rx, 5, 8, kw[4])
        c.set(rx, 8, kw[5])
    # Front dark-cedar eave trim & shadow (y=9..10)
    c.hline(5, 26, 9, cd[4])
    c.hline(4, 27, 10, dw[0])

    # 3. Rectangular Dark-Cedar Framed White Standing Box-Lantern (x=6..25, y=11..37)
    c.fill_rect(6, 11, 25, 37, dw[0])
    # Left & right dark-cedar vertical corner posts (x=6..7 & x=24..25)
    c.vline(7, 11, 37, wd[3])
    c.vline(24, 11, 37, dw[2])
    c.hline(7, 24, 11, wd[2])
    c.hline(7, 24, 37, dw[1])

    # Illuminated White Washi-Paper Front Lantern Face (x=8..23, y=12..36)
    c.fill_rect(8, 12, 23, 36, cr[5])
    c.fill_rect(9, 13, 22, 35, cr[6])
    c.fill_rect(10, 14, 21, 34, wh[6])  # bright warm-white core glow!
    # Subtle warm lantern glow core in middle
    c.fill_rect(12, 18, 19, 30, wh[6])
    c.set(11, 14, yl[5])
    c.set(20, 14, yl[5])

    # Traditional thin cedar kumiko lattice trim bands at top (y=14) & bottom (y=34)
    c.hline(8, 23, 15, cd[4])
    c.hline(8, 23, 33, cd[4])
    for kx in (11, 15, 16, 20):
        c.vline(kx, 12, 14, cd[4])
        c.vline(kx, 34, 36, cd[4])

    # Bold Sumi-Ink Sushi Calligraphy ('す' over 'し') & Red Shop Seal inside Lantern (y=17..31)!
    # Upper character: 'す' (x=12..19, y=17..23)
    su_lantern = [
        (12, 18), (13, 18), (14, 18), (15, 18), (16, 18), (17, 18), (18, 18),
        (16, 17), (16, 19), (16, 20), (16, 21),
        (14, 20), (15, 20), (14, 21), (15, 21),
        (16, 22), (15, 23),
    ]
    for lx, ly in su_lantern:
        c.set(lx, ly, kr[0])

    # Lower character: 'し' (x=13..19, y=25..31)
    shi_lantern = [
        (14, 25), (14, 26), (14, 27), (14, 28), (14, 29),
        (15, 25), (15, 26), (15, 27), (15, 28),
        (15, 30), (16, 30), (17, 30), (18, 29), (18, 28),
    ]
    for lx, ly in shi_lantern:
        c.set(lx, ly, kr[0])

    # Crisp red square shop hanko seal in bottom-left corner of lantern panel (x=10..11, y=30..31)
    c.fill_rect(10, 30, 11, 31, rd[3])
    c.set(10, 30, rd[4])

    # 4. Sturdy Dark-Cedar Trestle Stand Feet & Granite Weight Stone (x=4..27, y=38..44)
    # Left & right vertical leg posts + flared horizontal trestle feet
    for lx in (6, 24):
        c.fill_rect(lx, 38, lx + 1, 43, wd[2])
        c.vline(lx, 38, 43, dw[0])
    # Flared dark-cedar foot skids on ground (x=4..9 and x=22..27, y=42..44)
    for fx1, fx2 in ((4, 9), (22, 27)):
        c.fill_rect(fx1, 42, fx2, 44, wd[3])
        c.stroke_rect(fx1, 42, fx2, 44, dw[0])
        c.hline(fx1 + 1, fx2 - 1, 42, cd[4])

    # Lower wooden cross-stretcher shelf (x=8..23, y=41..42) holding a grey granite weight stone!
    c.hline(8, 23, 41, wd[3])
    c.hline(8, 23, 42, dw[0])
    # 3/4 Grey Granite Weight Block (x=11..20, y=38..41)
    c.fill_rect(11, 38, 20, 41, sn[2])
    c.stroke_rect(11, 38, 20, 41, sn[0])
    c.hline(12, 19, 38, sn[5])
    c.hline(12, 19, 39, sn[4])
    c.hline(14, 17, 39, dw[1])  # dark hemp rope tying weight stone down
    c.vline(15, 38, 41, dw[1])

    c.save("jp-j13-sushi-sign-lantern")


# ==============================================================================
# 9. jp-j13-sushi-plate-stack (32x32, 2x2, Class B)
# Neat tabletop stacks of colorful price-coded kaiten-zushi plates (red, blue,
# silver, gold) beside a capsule-prize return slot.
# ==============================================================================
def gen_sushi_plate_stack() -> None:
    c = Canvas(32, 32)
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 29, 30, pv[0], pv[1])

    # 2. Kaiten-Zushi Table/Counter Station Base (x=2..29, y=9..28)
    # 3/4 Light Hinoki/Beech Tabletop (x=2..29, y=9..21: 13px deep!)
    _draw_top_plane(c, 2, 9, 29, 21, dw[1], cd[5], cr[4], cr[5], cr[6], wd[2], grain=True)
    # Front wooden apron & recessed dark base (y=22..28)
    c.fill_rect(3, 22, 28, 26, wd[4])
    c.stroke_rect(3, 22, 28, 28, dw[0])
    c.hline(4, 27, 22, cd[5])
    c.fill_rect(4, 26, 27, 27, dw[1])

    # 3. Back-Right Built-In Plate-Return Slot & Capsule-Prize Dome ('Bikkura-Pon', x=19..28, y=2..17)!
    # Metallic plate-return chute housing (x=19..28, y=9..17)
    c.fill_rect(19, 9, 28, 17, st[3])
    c.stroke_rect(19, 9, 28, 17, st[0])
    c.hline(20, 27, 9, st[6])
    c.vline(20, 9, 16, st[5])
    # Dark horizontal plate-insertion slot mouth + glowing green '5' counter LED!
    c.fill_rect(20, 14, 27, 15, kr[0])
    c.hline(20, 27, 13, st[5])   # beveled chrome slot guide lip
    c.fill_rect(21, 11, 24, 12, kr[1])
    c.set(22, 11, gr[4])         # green plate-count LED
    c.set(23, 11, gr[5])
    c.set(26, 11, rd[4])         # red prize indicator dot

    # Clear Spherical/Domed Gachapon Capsule-Prize Pod atop Chute (x=20..27, y=2..9)
    c.fill_rect(20, 3, 27, 8, gl[3])
    c.hline(21, 26, 2, st[1])
    c.vline(20, 3, 8, st[1])
    c.vline(27, 3, 8, st[1])
    c.hline(20, 27, 8, rd[3])    # cheerful red gacha collar ring!
    # Tiny colorful prize capsules visible inside clear dome
    c.fill_rect(21, 6, 22, 7, rd[4])
    c.fill_rect(23, 5, 24, 6, yl[5])
    c.fill_rect(25, 6, 26, 7, bl[4])
    c.set(22, 4, or_[4])
    c.set(21, 3, wh[6])          # glass dome highlight
    c.set(22, 3, wh[6])

    # 4. Four Neat Price-Coded Stacks of Round Kaiten-Zushi Plates on Tabletop!
    def draw_plate_tower(cx: int, y_bot: int, count: int, dk: RGBA, md: RGBA, hi: RGBA, rim_wh: RGBA) -> None:
        """Draws a vertical stack of `count` round 3/4 ceramic plates with ≥4px elliptical top cap."""
        # Contact shadow on tabletop
        c.fill_ellipse(cx + 0.5, y_bot + 0.6, 3.8, 1.8, cd[3])
        for i in range(count):
            py = y_bot - i * 2
            # Colored ceramic plate rim band + white underside ring
            c.fill_ellipse(cx, py, 3.6, 1.8, dk)
            c.fill_ellipse(cx, py - 0.5, 3.5, 1.6, md)
            c.hline(cx - 2, cx + 1, int(py), hi)
            if i < count - 1:
                c.hline(cx - 2, cx + 2, int(py - 1), rim_wh)
        # Topmost plate 3/4 elliptical top face (≥4px tall ellipse cap!)
        top_y = y_bot - (count - 1) * 2 - 0.7
        c.fill_ellipse(cx, top_y, 3.6, 2.0, md)
        c.fill_ellipse(cx - 0.2, top_y - 0.1, 3.1, 1.6, hi)
        c.fill_ellipse(cx, top_y, 2.1, 1.0, wh[6])
        c.set(cx - 1, int(top_y), cw[4])

    # Back-Left Tall Stack: 6 Crimson Red Plates (cx=7, y_bot=15 -> reaches y=3)
    draw_plate_tower(7, 15, 6, rd[1], rd[3], rd[4], wh[5])

    # Back-Center Medium Stack: 5 Cobalt Blue Plates (cx=14, y_bot=15 -> reaches y=5)
    draw_plate_tower(14, 15, 5, bl[1], bl[3], bl[5], wh[5])

    # Front-Left Stack: 4 Luxury Gold Plates (cx=8, y_bot=19 -> reaches y=11)
    draw_plate_tower(8, 19, 4, yl[1], yl[3], yl[5], or_[5])

    # Front-Center Stack: 3 Brushed Silver Plates (cx=16, y_bot=19 -> reaches y=13)
    draw_plate_tower(16, 19, 3, st[1], st[3], st[5], cw[5])

    c.save("jp-j13-sushi-plate-stack")


# ==============================================================================
# 10. jp-j13-sushi-private-rm (64x32, 4x2, Class B)
# Lacquered low Japanese tatami dining table centered with an extravagant wooden
# boat platter (funamori) piled with sashimi and nigiri, flanked by zabuton
# cushions. NO people!
# ==============================================================================
def gen_sushi_private_rm() -> None:
    c = Canvas(64, 32)
    kr = P["kuro"]
    ak = P["aka"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    pk = P["pink"]
    gr = P["green"]
    nv = P["navy"]
    bl = P["blue"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    gl = P["glass"]
    pv = P["pavement"]

    # 1. Ground contact shadows under 4 zabuton cushions & low lacquered zataku table
    for zx1, zx2, zy1, zy2 in ((2, 13, 12, 17), (1, 13, 22, 28), (50, 61, 12, 17), (50, 62, 22, 28)):
        c.shadow_rect(zx1, zy1, zx2, zy2, pv[0], pv[1])
    c.shadow_rect(14, 24, 49, 29, pv[0], pv[1])

    # 2. Four Unmanned Indigo Silk Zabuton Floor Cushions Flanking the Table (2 left, 2 right)
    def draw_zabuton(x1: int, y1: int, x2: int, y2: int) -> None:
        # Plump 3/4 indigo brocade square floor cushion with gold center tuft & corner tassels
        _draw_top_plane(c, x1, y1, x2, y2, nv[0], nv[2], nv[3], bl[3], bl[4], nv[1], grain=False)
        cx = (x1 + x2) // 2
        cy = (y1 + y2 - 2) // 2
        c.set(cx, cy, yl[5])          # gold silk center stitch knot
        c.set(cx + 1, cy, yl[3])
        c.set(x1 + 1, y1 + 1, yl[4])  # corner tassels
        c.set(x2 - 1, y1 + 1, yl[4])

    # Back-left & Front-left zabuton cushions (depth-staggered!)
    draw_zabuton(3, 9, 13, 15)
    draw_zabuton(2, 19, 13, 26)
    # Back-right & Front-right zabuton cushions
    draw_zabuton(50, 9, 60, 15)
    draw_zabuton(50, 19, 61, 26)

    # 3. Low Glossy Black-and-Vermilion Urushi Lacquered Zataku Dining Table (x=14..49, y=7..28)
    # Carved low urushi table legs & decorative front apron (y=22..28)
    c.fill_rect(16, 22, 19, 28, kr[1])
    c.stroke_rect(16, 22, 19, 28, kr[0])
    c.vline(17, 22, 27, kr[3])
    c.fill_rect(44, 22, 47, 28, kr[1])
    c.stroke_rect(44, 22, 47, 28, kr[0])
    c.vline(45, 22, 27, kr[3])
    # Recessed vermilion-and-black under-apron bar between legs (x=20..43, y=22..24)
    c.fill_rect(20, 22, 43, 24, kr[0])
    c.hline(20, 43, 23, ak[2])

    # Deep 3/4 Lacquered Tabletop (x=14..49, y=7..21: 15px deep!)
    # Vermilion-red urushi outer border frame + glossy dark-black mirror lacquer inner field!
    _draw_top_plane(c, 14, 7, 49, 21, kr[0], ak[2], ak[3], rd[3], rd[4], ak[1], grain=False)
    # Inner mirror-black urushi lacquer panel (x=16..47, y=9..18)
    c.fill_rect(16, 9, 47, 18, kr[1])
    c.stroke_rect(16, 9, 47, 18, yl[3])  # fine gold maki-e pinstripe border!
    # Subtle diagonal lacquer sheen across black surface
    c.line(18, 10, 23, 15, kr[2])
    c.line(19, 10, 24, 15, kr[2])
    c.line(40, 12, 44, 16, kr[2])

    # 4. Extravagant Hinoki Wooden Sashimi & Sushi Boat Platter — FUNAMORI (舟盛り, x=20..43, y=2..16)!
    # Boat shadow on black lacquer
    c.fill_ellipse(32.0, 14.5, 10.5, 3.0, kr[0])

    # Sculpted Hinoki Cypress Boat Hull (x=22..42, y=8..15)
    c.fill_ellipse(32.0, 12.2, 9.8, 3.2, dw[1])
    c.fill_ellipse(32.0, 11.4, 9.6, 3.0, cd[5])
    c.hline(24, 40, 13, cd[4])
    c.hline(25, 39, 14, wd[3])
    c.hline(23, 41, 11, cr[6])  # bright cypress gunwale rim!

    # High Swept Wooden Prow (Bow) rising proudly on left (x=19..24, y=4..12) + Gold Ornament!
    c.line(23, 12, 20, 5, cd[5])
    c.line(24, 11, 21, 5, cr[6])
    c.line(22, 12, 19, 6, wd[3])
    c.set(20, 4, yl[5])         # gleaming gold prow finial!
    c.set(19, 5, yl[4])

    # Raised Wooden Stern Transom on right (x=40..43, y=7..12)
    c.fill_rect(41, 8, 43, 11, cd[5])
    c.vline(42, 7, 11, cr[6])
    c.vline(43, 8, 12, wd[2])

    # Miniature Bamboo Mast & Festive White-Red Flag behind deck (x=25..29, y=2..8)
    c.vline(26, 2, 9, cd[6])
    c.fill_rect(27, 2, 30, 4, wh[6])
    c.set(28, 3, rd[3])         # red sun/tairyo emblem on mini boat flag
    c.set(29, 3, rd[4])

    # Bed of Sparkling Crushed Ice & Green Shiso Leaves inside Boat Deck (x=23..40, y=8..12)
    for ix in range(24, 41):
        c.set(ix, 10, wh[6] if ix % 2 == 0 else gl[6])
        c.set(ix, 11, gr[4] if ix % 3 == 0 else wh[5])

    # Abundant Pile of Luxury Sashimi & Nigiri on the Boat:
    # 1) Ruby-Red Maguro Toro Sashimi Fan (left-center, x=24..28, y=7..10)
    for sx in (24, 26, 28):
        c.vline(sx, 7, 9, rd[3])
        c.set(sx, 7, rd[4])
        c.set(sx + 1, 8, rd[2])
    # 2) Marbled Orange Salmon & Ikura Gunkan (center, x=30..34, y=6..10)
    c.fill_rect(30, 7, 33, 9, or_[4])
    c.set(31, 7, wh[6])
    c.set(33, 8, wh[6])
    c.set(32, 6, or_[5])
    # 3) Pearly Pink Tai Sea Bream, Sweet Amaebi Shrimp & Golden Tamago (right, x=35..40, y=7..10)
    c.fill_rect(35, 7, 37, 9, pk[4])
    c.set(36, 7, wh[6])
    c.fill_rect(38, 8, 40, 9, yl[4])
    c.set(39, 7, yl[5])
    c.set(40, 7, rd[4])         # curved red shrimp tail tip!

    # 5. Individual Place Settings & Sake Service on Lacquer Table Corners (NO people!)
    # Four tiny white porcelain soy dishes on table corners
    for dx, dy in ((18, 11), (18, 16), (44, 10), (38, 16)):
        c.fill_rect(dx, dy, dx + 1, dy + 1, wh[6])
        c.set(dx + 1, dy, dw[1])  # dark soy sauce drop
    # Wooden chopsticks resting beside front settings
    c.hline(21, 24, 16, cr[5])
    c.hline(34, 37, 16, cr[5])

    # White-and-Blue Porcelain Sake Tokkuri Flask & Ochoko Cup on open right corner (x=42..46, y=13..17)
    c.fill_rect(44, 14, 45, 17, wh[6])
    c.hline(44, 45, 16, bl[4])   # blue ceramic stripe on sake flask
    c.set(44, 13, wh[5])         # narrow tokkuri neck
    c.set(42, 16, wh[6])         # tiny ochoko sake cup

    c.save("jp-j13-sushi-private-rm")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j13-sushi-hinoki-cnt", 4, 2, "B"),
    ("jp-j13-sushi-conveyor-ln", 4, 2, "B"),
    ("jp-j13-sushi-conveyor-tb", 4, 2, "B"),
    ("jp-j13-sushi-fish-wall", 3, 2, "A"),
    ("jp-j13-sushi-hangiri-tb", 3, 2, "B"),
    ("jp-j13-sushi-aquarium-lv", 3, 3, "A"),
    ("jp-j13-sushi-noren-navy", 3, 2, "A"),
    ("jp-j13-sushi-sign-lantern", 2, 3, "A"),
    ("jp-j13-sushi-plate-stack", 2, 2, "B"),
    ("jp-j13-sushi-private-rm", 4, 2, "B"),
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
        "J13 Japanese Sushi Bar, Kaiten-Zushi, Edomae Counter & Live Tank - Batch j13_b02 (4x QA + 1x | fable-city.json)",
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
    gen_sushi_hinoki_cnt()
    gen_sushi_conveyor_ln()
    gen_sushi_conveyor_tb()
    gen_sushi_fish_wall()
    gen_sushi_hangiri_tb()
    gen_sushi_aquarium_lv()
    gen_sushi_noren_navy()
    gen_sushi_sign_lantern()
    gen_sushi_plate_stack()
    gen_sushi_private_rm()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
