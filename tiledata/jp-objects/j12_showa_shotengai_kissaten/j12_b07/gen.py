#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J12 Showa Shotengai, Dagashiya, Kissaten & Nostalgic Town — Batch j12_b07
(쇼와 가정집 거실·부엌·레트로 생활가전 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned dining table, study desk, living-room appliances)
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
# 1. jp-j12-showa-tv-console (48x32, 3x2, Class B)
# Classic 1970s Japanese wooden-cabinet CRT television standing on four tapered
# legs with rotary channel dials, rabbit-ears antenna and lace doily on top.
# ==============================================================================
def gen_showa_tv_console() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    bl = P["blue"]
    tl = P["teal"]
    sw = P["straw"]
    pv = P["pavement"]

    # 1. Ground contact shadow around four legs
    c.shadow_rect(7, 26, 41, 30, pv[0], pv[1])

    # 2. Four Tapered Wooden Legs (3/4 depth offset: rear legs higher/darker, front legs lower/brighter)
    # Rear legs (y=24..27)
    for rx in (12, 34):
        c.fill_rect(rx, 24, rx + 1, 26, dw[1])
        c.hline(rx, rx + 1, 27, yl[2])
    # Front tapered legs (y=24..30) with gleaming brass ferrules
    for fx in (8, 37):
        c.fill_rect(fx, 24, fx + 2, 28, dw[0])
        c.vline(fx + 1, 25, 28, cd[3])
        c.set(fx + 1, 25, cd[4])
        c.hline(fx, fx + 2, 29, dw[0])
        c.set(fx + 1, 29, yl[5])
        c.set(fx + 1, 30, yl[3])

    # 3. Walnut Wooden CRT Cabinet Body (x=6..41, y=6..25) — straight vertical walls, zero trapezoid!
    c.fill_rect(6, 12, 41, 25, dw[0])

    # 3/4 Top Plane (x=6..41, y=6..12: 7px deep!)
    _draw_top_plane(c, 6, 6, 41, 12, dw[0], wd[3], wd[4], cd[4], cd[5], dw[1], grain=True)

    # Crochet White Lace Doily Draped Across Top Center & Front Lip (x=13..34, y=7..14)
    for y in range(7, 11):
        for x in range(14, 34):
            if (x in (14, 33)) and (y == 7):
                continue
            col = wh[6] if (x + y) % 2 == 0 else cr[5]
            if y == 10:
                col = wh[6]
            c.set(x, y, col)
    # Scalloped lace doily fringe hanging 2px over front cabinet edge (y=11..13)
    c.hline(14, 33, 11, wh[6])
    for lx in range(14, 34):
        if lx % 2 == 0:
            c.set(lx, 12, wh[5])
            if lx % 4 == 0:
                c.set(lx, 13, wh[4])
        else:
            c.set(lx, 12, cr[4])

    # Rabbit-Ears V-Dipole Antenna on Top Center (x=14..33, y=1..8)
    # Telescopic silver rods first so base sits cleanly in front
    c.line(23, 6, 15, 1, st[5])
    c.line(23, 5, 16, 1, wh[6])
    c.set(14, 1, rd[4])  # classic red plastic antenna tip
    c.line(25, 6, 33, 1, st[4])
    c.line(25, 5, 32, 1, st[6])
    c.set(34, 1, rd[4])
    # Bakelite round dipole base sitting on lace doily (x=21..26, y=6..8)
    c.fill_rect(21, 7, 26, 8, kr[0])
    c.hline(22, 25, 6, kr[2])
    c.set(23, 7, st[6])
    c.set(24, 7, wh[6])

    # Tiny Showa Red Daruma Figurine on Right Top Corner (x=36..38, y=5..8)
    c.fill_rect(36, 6, 38, 8, rd[3])
    c.hline(36, 38, 5, rd[4])
    c.set(37, 6, cr[6])  # daruma face
    c.set(37, 8, yl[5])  # gold belly stripe

    # 4. Cabinet Front Face (x=6..41, y=13..25)
    # Walnut outer side pillars & bottom rail
    c.fill_rect(7, 13, 8, 24, wd[3])
    c.vline(7, 13, 24, cd[4])
    c.fill_rect(39, 13, 40, 24, wd[2])
    c.hline(7, 40, 24, wd[3])

    # Left: Recessed Curved CRT Glass Screen (x=9..27, y=13..23)
    c.fill_rect(9, 13, 27, 23, st[2])   # metallic CRT mask bezel
    c.stroke_rect(9, 13, 27, 23, kr[0])
    c.hline(10, 26, 23, st[4])
    # Rounded CRT phosphor glass tube (x=10..26, y=14..22)
    c.fill_rect(10, 14, 26, 22, gl[3])
    # Corner rounding of CRT mask
    for cx, cy in ((10, 14), (26, 14), (10, 22), (26, 22)):
        c.set(cx, cy, kr[1])
    # Nostalgic Showa broadcast picture on CRT: Mt. Fuji sky & warm horizon!
    c.fill_rect(11, 15, 25, 18, bl[4])
    c.fill_rect(11, 19, 25, 21, tl[3])
    # Snow-capped Mt. Fuji silhouette in center of broadcast
    c.hline(17, 19, 16, wh[6])
    c.hline(16, 20, 17, wh[5])
    c.hline(15, 21, 18, bl[3])
    c.hline(14, 22, 19, bl[2])
    c.hline(11, 25, 21, gr[3])
    # Curved CRT glass specular reflection glint (top-left)
    c.hline(12, 14, 15, wh[6])
    c.set(11, 16, wh[6])
    c.set(12, 16, gl[6])

    # Wooden vertical divider strip at x=28
    c.vline(28, 13, 24, wd[3])

    # Right: Rotary Dial Panel & Woven Speaker Grille (x=29..39, y=13..23)
    # Upper brushed silver control panel (x=29..39, y=13..18)
    c.fill_rect(29, 13, 39, 18, st[3])
    c.hline(29, 39, 13, st[1])
    # Twin VHF / UHF "Gacha-Gacha" Rotary Channel Dials
    # Dial 1 (VHF, x=30..33, y=14..16)
    c.fill_rect(30, 14, 33, 16, kr[1])
    c.fill_rect(31, 14, 32, 15, st[6])
    c.set(31, 14, wh[6])
    # Dial 2 (UHF, x=35..38, y=14..16)
    c.fill_rect(35, 14, 38, 16, kr[1])
    c.fill_rect(36, 14, 37, 15, st[5])
    c.set(36, 14, wh[6])
    # Tiny red power lamp & volume thumbwheels (y=17..18)
    c.set(30, 17, rd[4])
    c.set(33, 17, st[6])
    c.set(35, 17, st[6])
    c.set(37, 17, yl[4])

    # Lower woven speaker cloth grille (x=29..39, y=19..23)
    c.hline(29, 39, 19, dw[0])
    for sy in range(20, 24):
        for sx in range(29, 40):
            c.set(sx, sy, sw[3] if (sx + sy) % 2 == 0 else dw[2])
    # Tiny gold Showa maker badge on grille
    c.hline(36, 38, 22, yl[5])

    c.save("jp-j12-showa-tv-console")


# ==============================================================================
# 2. jp-j12-showa-dining-tbl (48x32, 3x2, Class B)
# Cozy Showa family kitchen wooden dining table covered with cheerful
# floral-gingham vinyl cloth, soy-sauce cruet, mugicha pitcher and two chairs.
# NO people!
# ==============================================================================
def gen_showa_dining_tbl() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    pk = P["pink"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    tl = P["teal"]
    ch = P["cha"]
    pv = P["pavement"]

    # 1. Ground contact shadows under both chairs and central table
    c.shadow_rect(3, 25, 13, 28, pv[0], pv[1])
    c.shadow_rect(34, 25, 44, 28, pv[0], pv[1])
    c.shadow_rect(11, 26, 36, 30, pv[0], pv[1])

    # 2. Left & Right Showa Wooden Dining Chairs (True 3/4 Orthographic View:
    # slatted wooden backrest at rear + 5px-deep 3/4 padded vinyl seat + 4 offset legs!)
    for cx1, cx2, is_left in ((3, 12, True), (35, 44, False)):
        # Slatted Wooden Chair Backrest (rear plane y=7..15)
        c.fill_rect(cx1, 7, cx2, 9, dw[0])
        c.hline(cx1 + 1, cx2 - 1, 7, cd[5])  # 2px 3/4 top wood rail thickness
        c.hline(cx1 + 1, cx2 - 1, 8, cd[4])
        # Vertical side stiles & center spindle slats (y=9..15)
        c.fill_rect(cx1, 9, cx1 + 1, 15, wd[3])
        c.vline(cx1, 9, 15, dw[0])
        c.fill_rect(cx2 - 1, 9, cx2, 15, wd[2])
        c.vline(cx2, 9, 15, dw[0])
        for sx in (cx1 + 3, cx1 + 6):
            c.vline(sx, 10, 14, cd[3])
            c.vline(sx + 1, 10, 14, dw[1])

        # 5px-Deep 3/4 Green Retro Vinyl Padded Seat Cushion (y=15..20)
        _draw_top_plane(c, cx1, 15, cx2, 20, dw[0], tl[2], tl[3], gr[4], gr[5], dw[1], grain=False)
        # Wooden seat apron at y=21
        c.hline(cx1, cx2, 21, wd[3])
        c.set(cx1, 21, dw[0])
        c.set(cx2, 21, dw[0])

        # 4 Offset Chair Legs (rear inner legs shorter/darker, front legs down to y=27)
        rear_lx = cx1 + 2 if is_left else cx1 + 1
        rear_rx = cx2 - 1 if is_left else cx2 - 2
        c.vline(rear_lx, 22, 25, dw[2])
        c.vline(rear_rx, 22, 25, dw[2])
        # Front outer legs
        c.fill_rect(cx1, 22, cx1 + 1, 27, dw[0])
        c.vline(cx1 + 1, 22, 26, cd[4])
        c.fill_rect(cx2 - 1, 22, cx2, 27, dw[0])
        c.vline(cx2 - 1, 22, 26, wd[4])

    # 3. Central Showa Wooden Dining Table Legs & Apron (x=11..36, y=18..29)
    # Rear table legs (y=21..26)
    c.fill_rect(16, 21, 17, 26, dw[2])
    c.fill_rect(30, 21, 31, 26, dw[2])
    # Wooden under-table apron (x=13..34, y=20..22)
    c.fill_rect(13, 20, 34, 22, wd[2])
    # Front tapered wooden table legs (x=13..15 and x=32..34, y=21..29)
    for lx in (13, 32):
        c.fill_rect(lx, 21, lx + 2, 29, dw[0])
        c.vline(lx + 1, 22, 28, cd[4])
        c.set(lx + 1, 29, cd[3])

    # 4. Tabletop Draped in Cheerful Floral-Gingham Vinyl Cloth (x=11..36, y=8..21)
    # 3/4 Top Plane (x=11..36, y=8..17: 10px deep!)
    c.stroke_rect(11, 8, 36, 17, pk[2])
    for y in range(9, 17):
        for x in range(12, 36):
            gx = (x - 12) // 2
            gy = (y - 9) // 2
            if (gx + gy) % 2 == 0:
                col = wh[6] if (x + y < 44) else cr[6]
            else:
                col = pk[5] if ((gx % 2 == 0) ^ (gy % 2 == 0)) else pk[4]
            c.set(x, y, col)

    # Cheerful tiny retro Showa 4-petal flowers printed on the vinyl cloth
    for fx, fy, fc in ((14, 11, rd[4]), (22, 10, or_[4]), (32, 11, rd[4]), (18, 15, or_[4]), (27, 15, rd[4])):
        c.set(fx, fy, yl[5])
        c.set(fx - 1, fy, fc)
        c.set(fx + 1, fy, fc)
        c.set(fx, fy - 1, fc)
        c.set(fx + 1, fy + 1, gr[4])

    # Crisp 1px front bevel highlight of tabletop edge (y=17)
    c.hline(12, 35, 17, wh[6])
    c.set(11, 17, pk[2])
    c.set(36, 17, pk[2])

    # Draped Pleated Vinyl Tablecloth Overhang Skirt (x=11..36, y=18..21)
    for x in range(11, 37):
        if x in (11, 36):
            c.vline(x, 18, 20, pk[2])
            continue
        gx = (x - 12) // 2
        top_c = cr[6] if gx % 2 == 0 else pk[4]
        mid_c = cr[5] if gx % 2 == 0 else pk[3]
        c.set(x, 18, top_c)
        c.set(x, 19, mid_c)
        # Scalloped wavy vinyl hem at y=20..21
        if (x % 4) in (1, 2):
            c.set(x, 20, mid_c)
            c.set(x, 21, pk[2])
        else:
            c.set(x, 20, pk[2])

    # 5. Tabletop Props: Mugicha Pitcher, Soy-Sauce Cruet & Mikan Bowl (NO people!)
    # (a) Ribbed Glass Mugicha (Barley Tea) Pitcher with Red Top (x=15..20, y=4..14)
    c.shadow_oval(18.0, 14.0, 3.0, 1.2, pk[3])
    c.fill_rect(16, 6, 19, 13, ch[3])      # rich roasted amber mugicha tea
    c.stroke_rect(15, 6, 20, 13, dw[1])
    c.vline(16, 7, 12, or_[3])             # warm amber tea glow
    c.vline(17, 7, 12, or_[4])
    c.hline(16, 19, 6, gl[6])              # clear glass upper rim above tea
    c.set(16, 8, wh[6])                    # glass ice highlight
    # Bright red plastic pitcher lid & white side handle
    c.hline(15, 20, 5, rd[3])
    c.hline(16, 19, 4, rd[4])
    c.set(17, 4, rd[5])
    c.vline(21, 7, 11, wh[5])              # side handle
    c.set(20, 7, wh[6])
    c.set(20, 11, cw_c := P["coolwhite"][3])

    # (b) Small Glass Tumbler of Cold Mugicha (x=22..24, y=10..14)
    c.fill_rect(22, 11, 24, 14, ch[3])
    c.hline(22, 24, 10, gl[6])
    c.set(22, 11, wh[6])
    c.set(23, 12, or_[4])

    # (c) Iconic Red-Cap Showa Glass Soy-Sauce Cruet (x=26..28, y=8..14)
    c.fill_rect(26, 11, 28, 14, dw[0])     # flared dark soy base
    c.set(27, 12, ch[2])
    c.set(27, 10, gl[6])                   # clear glass waist
    c.hline(26, 28, 9, rd[3])              # iconic red dispenser cap
    c.set(27, 8, rd[4])

    # (d) Small White Bowl with Bright Orange Mikan Tangerines (x=30..34, y=9..13)
    c.fill_rect(30, 11, 34, 13, wh[5])
    c.hline(30, 34, 13, cw_c)
    c.hline(30, 34, 11, wh[6])
    # Plump orange mikans inside bowl
    c.fill_rect(31, 9, 32, 11, or_[4])
    c.set(31, 9, yl[5])
    c.fill_rect(33, 10, 34, 11, or_[3])
    c.set(33, 10, or_[4])
    c.set(32, 9, gr[4])  # tiny green stem dot

    c.save("jp-j12-showa-dining-tbl")


# ==============================================================================
# 3. jp-j12-showa-fridge-grn (32x48, 2x3, Class A)
# Nostalgic rounded-corner pastel-mint-green Showa single-door family
# refrigerator with chrome pull handle and fruit magnets.
# ==============================================================================
def gen_showa_fridge_grn() -> None:
    c = Canvas(32, 48)
    tl = P["teal"]
    gr = P["green"]
    md = P["midori"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    dw = P["darkwood"]
    sw = P["straw"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 42, 27, 46, pv[0], pv[1])

    # 2. Adjustable Leveling Feet at Bottom (y=44)
    c.fill_rect(7, 43, 9, 44, kr[1])
    c.set(8, 44, st[4])
    c.fill_rect(22, 43, 24, 44, kr[1])
    c.set(23, 44, st[4])

    # 3. Rounded-Corner Pastel-Mint-Green Single-Door Body (x=5..26, y=4..43)
    c.fill_rect(5, 5, 26, 43, tl[0])
    # Rounded top-left & top-right 1970s corners (cut outer corner pixels!)
    c.set(5, 5, TRANSPARENT)
    c.set(26, 5, TRANSPARENT)
    c.hline(6, 25, 4, tl[0])
    c.set(6, 5, tl[0])
    c.set(25, 5, tl[0])

    # Class A 3/4 Rounded Mint Top Cap (x=6..25, y=5..11: 7px deep!)
    for y in range(5, 10):
        for x in range(6, 26):
            if y == 5 and x in (6, 25):
                continue
            col = gr[5] if (x + (y - 5) * 2 < 21) else tl[5]
            if x >= 23:
                col = tl[4]
            c.set(x, y, col)
    # Curved top-left enamel sheen
    c.hline(7, 18, 5, wh[6])
    c.vline(6, 6, 9, wh[6])
    # Front crown highlight (y=10) + 1px door-top shadow seam (y=11)
    c.hline(6, 25, 10, wh[6])
    c.set(25, 10, tl[5])
    c.hline(6, 25, 11, tl[2])

    # Small Woven Rattan Cookie/Snack Basket on Top-Right of Fridge (x=15..22, y=2..7)
    # Leaves left & front of 7px mint top plane completely open and readable!
    c.fill_rect(15, 4, 22, 7, dw[1])
    c.fill_rect(16, 4, 21, 6, sw[3])
    c.hline(16, 21, 4, sw[4])
    c.hline(16, 18, 3, rd[4])  # red cookie tin lid peeking from basket
    c.hline(19, 21, 3, yl[5])  # yellow snack pack

    # 4. Single Rounded Pastel-Mint Door Front (x=6..25, y=12..39)
    for y in range(12, 40):
        for x in range(6, 26):
            if x <= 7:
                col = gr[5]
            elif x <= 21:
                col = tl[5]
            elif x <= 23:
                col = tl[4]
            else:
                col = tl[3]
            c.set(x, y, col)
    # Crisp vertical specular highlight down rounded left door curve
    c.vline(6, 13, 38, wh[6])
    c.hline(7, 23, 12, wh[6])
    # Subtle inner door gasket shadow on right & bottom of door
    c.vline(25, 12, 39, tl[2])
    c.hline(6, 25, 39, tl[2])

    # Retro Winged Chrome Manufacturer Crest near Upper Center (x=12..19, y=15..16)
    c.hline(12, 19, 15, st[6])
    c.set(13, 15, wh[6])
    c.hline(14, 17, 16, st[4])
    c.set(15, 15, rd[4])
    c.set(16, 15, rd[3])

    # Chunky Chrome Pull Handle on Left Side (x=7..10, y=22..29)
    # Handle drop shadow on mint enamel
    c.vline(10, 23, 29, tl[3])
    c.set(9, 29, tl[3])
    # Chrome handle assembly
    c.fill_rect(8, 22, 9, 28, st[2])
    c.vline(8, 22, 28, wh[6])
    c.vline(9, 23, 27, st[5])
    c.set(9, 22, st[6])
    c.set(9, 28, st[6])

    # Cheerful Fruit Magnets & Pinned Shopping Memo (x=13..23, y=19..33)
    # 1) Red Apple Magnet (x=14..16, y=19..21)
    c.fill_rect(14, 20, 16, 21, rd[4])
    c.set(14, 20, rd[5])
    c.set(15, 19, gr[4])  # apple leaf
    c.set(16, 21, rd[3])

    # 2) Bright Yellow Lemon/Banana Magnet (x=20..22, y=20..21)
    c.hline(20, 22, 20, yl[5])
    c.hline(20, 21, 21, yl[4])

    # 3) White Paper Shopping Memo Pinned by Orange Mikan Magnet (x=14..20, y=24..30)
    c.fill_rect(15, 25, 21, 31, tl[3])  # 1px memo shadow
    c.fill_rect(14, 24, 20, 30, wh[6])
    c.set(20, 30, cr[4])                # curled paper corner
    # Tiny handwritten memo lines
    c.hline(15, 19, 26, cw[2])
    c.hline(15, 18, 28, cw[2])
    # Orange mikan magnet holding memo top!
    c.fill_rect(16, 23, 17, 24, or_[4])
    c.set(16, 23, yl[5])

    # 4) Cute Red Strawberry Magnet below right (x=21..22, y=32..34)
    c.set(21, 32, gr[4])
    c.set(22, 32, gr[3])
    c.set(21, 33, rd[4])
    c.set(22, 33, rd[3])
    c.set(21, 34, rd[4])

    # 5. Chrome Waist Trim & Lower Kickplate Louver Grille (x=6..25, y=40..42)
    c.hline(6, 25, 40, st[6])
    c.set(6, 40, wh[6])
    c.fill_rect(6, 41, 25, 42, md[1])
    for lx in range(8, 24, 3):
        c.hline(lx, lx + 1, 41, tl[3])
        c.hline(lx, lx + 1, 42, md[2])

    c.save("jp-j12-showa-fridge-grn")


# ==============================================================================
# 4. jp-j12-showa-kitchen-sk (64x32, 4x2, Class B)
# Authentic 1970s Japanese apartment kitchen unit combining stainless-steel
# sink, two-burner gas stove, yellow enamel kettle and tiled backsplash.
# ==============================================================================
def gen_showa_kitchen_sk() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    gl = P["glass"]
    kr = P["kuro"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    gr = P["green"]
    pk = P["pink"]
    tl = P["teal"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(2, 27, 61, 30, pv[0], pv[1])

    # 2. Tiled Showa Kitchen Backsplash Wall Strip (x=3..60, y=2..9)
    # Class B slim 2px 3/4 top ledge cap (y=2..3)
    c.fill_rect(3, 2, 60, 9, st[1])
    c.hline(4, 59, 2, cd[5])
    c.hline(4, 59, 3, cd[3])
    # Aqua-blue square 1970s ceramic backsplash tiles (x=4..59, y=4..8)
    for y in range(4, 9):
        for x in range(4, 60):
            if (x - 4) % 4 == 0 or y == 6:
                c.set(x, y, gl[4])  # tile grout grid
            else:
                c.set(x, y, gl[6] if ((x // 4 + y // 3) % 2 == 0) else cw[5])

    # Wall-Mounted Chrome Swivel Faucet Over Sink (x=13..19, y=4..10)
    c.fill_rect(13, 5, 18, 6, st[5])
    c.set(13, 5, rd[4])   # hot tap red index
    c.set(18, 5, bl[4])   # cold tap blue index
    c.hline(14, 17, 6, wh[6])
    # Swivel spout neck curving forward into sink
    c.line(15, 6, 17, 9, st[6])
    c.set(17, 10, wh[6])
    c.set(17, 11, gl[5])  # tiny water droplet!

    # Hanging Stainless Ladle & Spatula Rack on Backsplash (x=28..35, y=4..8)
    c.hline(28, 35, 4, st[4])
    c.vline(30, 5, 7, st[6])
    c.set(30, 8, wh[6])   # silver ladle bowl
    c.vline(33, 5, 8, kr[2])

    # 3. Left & Center: Stainless-Steel Sink & Drainboard Unit (x=3..39, y=9..29)
    c.fill_rect(3, 9, 39, 28, dw[0])

    # 3/4 Brushed Stainless-Steel Countertop (x=3..39, y=9..16: 8px deep!)
    _draw_top_plane(c, 3, 9, 39, 16, st[1], st[4], st[5], cw[5], wh[6], st[2], grain=False)

    # Pink Dish-Soap Bottle & Green Sponge on Left Rim (x=5..7, y=7..12)
    c.fill_rect(5, 9, 6, 12, pk[4])
    c.set(5, 8, wh[6])
    c.set(6, 10, pk[5])

    # Recessed Deep Stainless Sink Basin (x=8..23, y=10..14)
    c.stroke_rect(8, 10, 23, 14, st[2])
    c.hline(9, 22, 10, st[1])  # 3/4 north interior step of sink bowl!
    c.hline(9, 22, 11, st[3])  # upper inner stainless wall
    for sy in range(12, 14):
        for sx in range(9, 23):
            c.set(sx, sy, st[4] if sx > 16 else st[5])
    # Wet water sheen & dark round drain strainer in basin center
    c.hline(10, 13, 12, gl[6])
    c.fill_rect(15, 12, 16, 13, st[1])
    c.fill_rect(20, 11, 21, 12, yl[5])  # yellow/green sponge in corner rack
    c.set(21, 12, gr[4])

    # Ribbed Stainless Prep Drainboard & Cutting Board (x=25..37, y=10..14)
    for ry in (11, 13):
        c.hline(25, 37, ry, st[4])
    for ry in (10, 12, 14):
        c.hline(25, 37, ry, cw[5])
    # Small wooden hinoki chopping board + stacked white ceramic rice bowl (x=29..36, y=9..13)
    c.fill_rect(29, 10, 35, 13, cd[4])
    c.hline(29, 35, 10, cd[5])
    c.hline(29, 35, 13, wd[3])
    c.fill_rect(31, 8, 33, 10, wh[6])  # stacked white chawan bowl
    c.hline(31, 33, 9, bl[4])          # classic blue sometsuke stripe!

    # Lower 1970s Danchi Cream-Yellow & Mint Cabinet Doors (x=3..39, y=17..28)
    c.fill_rect(4, 17, 38, 26, cr[5])
    # Door & drawer panel divisions
    c.vline(15, 17, 26, cd[2])
    c.vline(27, 17, 26, cd[2])
    c.hline(28, 38, 20, cd[2])  # top cutlery drawer on right
    # Gleaming retro chrome strip pulls + pastel mint trim band
    c.hline(4, 38, 17, wh[6])
    c.hline(4, 38, 25, tl[4])
    c.vline(13, 19, 22, st[5])
    c.vline(17, 19, 22, st[5])
    c.hline(31, 35, 18, st[5])  # drawer pull
    c.vline(29, 22, 24, st[5])
    # Dark recessed toe-kick plinth (y=27..28)
    c.fill_rect(4, 27, 38, 28, kr[1])

    # 4. Right Section: Drop-Down Gas-Table Cabinet & Two-Burner Showa Gas Stove (x=40..60, y=5..28)
    # Lower gas-table cabinet base (x=40..60, y=18..28 — sits slightly lower per authentic Japanese danchi design!)
    c.fill_rect(40, 18, 60, 28, dw[0])
    c.fill_rect(41, 19, 59, 26, cr[5])
    c.vline(50, 19, 26, cd[2])
    c.hline(41, 59, 25, tl[4])
    c.vline(48, 21, 23, st[5])
    c.vline(52, 21, 23, st[5])
    c.fill_rect(41, 27, 59, 28, kr[1])

    # Tabletop White-and-Charcoal Two-Burner Showa Gas Range (x=40..60, y=10..18)
    # 3/4 Dark Enameled Stove Top Deck (x=40..60, y=10..15: 6px deep!)
    _draw_top_plane(c, 40, 10, 60, 15, kr[0], kr[1], kr[2], st[2], st[5], kr[1], grain=False)
    # White enamel stove front control apron (x=40..60, y=15..18)
    c.fill_rect(40, 15, 60, 18, st[1])
    c.fill_rect(41, 15, 59, 17, wh[6])
    c.hline(41, 59, 17, cw[4])
    # Two rotary click-ignition gas knobs + center fish-grill window!
    c.fill_rect(43, 16, 44, 17, kr[1])
    c.set(43, 16, rd[4])
    c.fill_rect(48, 15, 52, 17, kr[1])  # center fish-broiler window (魚焼きグリル)
    c.hline(49, 51, 16, or_[3])
    c.fill_rect(56, 16, 57, 17, kr[1])
    c.set(56, 16, rd[4])

    # Right Gas Burner Cast-Iron Trivet (五徳, x=52..58, y=11..13)
    c.fill_ellipse(55.0, 12.0, 2.6, 1.3, kr[0])
    c.set(55, 12, yl[4])  # brass burner cap
    c.set(53, 12, st[4])
    c.set(57, 12, st[4])
    c.set(55, 11, st[4])

    # Left Gas Burner with Plump Bright-Yellow Enamel Kettle (黄色いホーローやかん, x=42..49, y=5..13)
    # Blue gas flame dots under kettle!
    for fx in (43, 45, 47):
        c.set(fx, 13, gl[5])
    # Plump glossy yellow enamel kettle body (x=43..49, y=7..12)
    c.fill_ellipse(46.0, 10.0, 3.3, 2.5, yl[2])
    c.fill_ellipse(46.0, 9.8, 2.7, 2.0, yl[4])
    c.fill_rect(44, 8, 47, 10, yl[5])
    c.set(45, 8, wh[6])   # glossy enamel glint
    # Kettle lid & black arched handle + yellow spout
    c.hline(45, 47, 7, yl[3])
    c.set(46, 6, kr[1])   # black lid knob
    c.hline(44, 48, 5, kr[1])  # arched handle top
    c.vline(44, 5, 7, kr[2])
    c.vline(48, 5, 7, kr[1])
    c.set(42, 9, yl[4])   # spout pointing left
    c.set(41, 8, yl[5])

    c.save("jp-j12-showa-kitchen-sk")


# ==============================================================================
# 5. jp-j12-showa-rice-cooker (48x32, 3x2, Class B)
# Showa white-and-orange floral-patterned electric rice cooker and matching
# push-pump thermos pot arranged atop a small wooden kitchen side cabinet.
# ==============================================================================
def gen_showa_rice_cooker() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    gl = P["glass"]
    or_ = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]
    tl = P["teal"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 27, 43, 30, pv[0], pv[1])

    # 2. Small Wooden Kitchen Side Cabinet (茶箪笥・レンジ台, x=5..42, y=12..29)
    c.fill_rect(5, 18, 42, 28, dw[0])
    # Short corner wooden feet (y=28..29)
    c.fill_rect(6, 28, 8, 29, dw[0])
    c.set(7, 28, wd[3])
    c.fill_rect(39, 28, 41, 29, dw[0])
    c.set(40, 28, wd[2])

    # 3/4 Warm Cedar Cabinet Top (x=5..42, y=12..18: 7px deep!)
    _draw_top_plane(c, 5, 12, 42, 18, dw[0], wd[3], cd[3], cd[4], cd[5], dw[1], grain=True)
    # Clean cream heat-resistant vinyl top mat inset (x=8..39, y=13..16)
    c.fill_rect(8, 13, 39, 16, cr[5])
    c.hline(8, 39, 13, cr[6])

    # Cabinet Front Face (x=6..41, y=19..27)
    c.fill_rect(6, 19, 41, 27, wd[3])
    # Left half: Frosted Ribbed-Glass Sliding Cupboard Doors (すりガラス引き戸, x=7..24, y=19..26)
    c.stroke_rect(7, 19, 24, 26, dw[0])
    for gx in range(8, 24):
        col = cw[5] if gx % 2 == 0 else gl[5]
        c.vline(gx, 20, 25, col)
    # Faint silhouettes of stacked white & blue rice bowls behind frosted glass
    c.fill_rect(10, 23, 13, 25, wh[6])
    c.hline(10, 13, 24, bl_c := P["blue"][4])
    c.fill_rect(18, 22, 21, 25, cr[5])
    c.vline(15, 19, 26, dw[1])  # sliding glass overlap frame

    # Right half: Two Stacked Cedar Cutlery/Towel Drawers (x=26..40, y=19..26)
    c.fill_rect(26, 19, 40, 22, cd[4])
    c.stroke_rect(26, 19, 40, 22, dw[0])
    c.hline(32, 34, 20, st[5])
    c.fill_rect(26, 23, 40, 26, cd[3])
    c.stroke_rect(26, 23, 40, 26, dw[0])
    c.hline(32, 34, 24, st[5])

    # 3. Left-Center Appliance: Iconic Showa Floral Electric Rice Cooker (花柄炊飯器, x=8..23, y=4..15)
    c.shadow_oval(16.0, 15.0, 6.5, 1.5, cr[3])
    # Plump cylindrical white enamel body (x=10..22, y=7..15)
    c.fill_rect(10, 7, 22, 14, cw[1])
    for y in range(7, 15):
        for x in range(11, 22):
            col = wh[6] if x <= 14 else (wh[5] if x <= 19 else cw[4])
            c.set(x, y, col)
    c.hline(11, 21, 15, cw[1])
    c.hline(12, 20, 14, cw[3])

    # Black Bakelite side handles (x=8..9 and x=23..24, y=8..10)
    c.fill_rect(8, 8, 9, 10, kr[1])
    c.set(8, 8, kr[3])
    c.fill_rect(23, 8, 24, 10, kr[0])
    c.set(23, 8, kr[2])

    # 3/4 Domed Metallic & White Lid (x=10..22, y=5..7) + Black Steam Knob (y=4)
    c.fill_ellipse(16.0, 6.2, 5.8, 1.8, st[3])
    c.fill_ellipse(16.0, 6.0, 5.0, 1.4, st[6])
    c.hline(13, 17, 5, wh[6])
    c.fill_rect(15, 4, 17, 5, kr[1])
    c.set(15, 4, kr[3])

    # Cheerful 1970s Orange & Red Poppy Floral Pattern Across White Belly (y=9..12)
    # Left blossom
    c.set(12, 10, or_[4])
    c.set(13, 10, yl[5])
    c.set(13, 9, or_[3])
    c.set(14, 11, gr[4])
    # Right blossom
    c.set(19, 10, rd[4])
    c.set(20, 10, yl[5])
    c.set(20, 11, or_[4])
    c.set(18, 11, gr[4])

    # Front Cook/Keep-Warm Switch Box (x=15..17, y=11..14)
    c.fill_rect(15, 11, 17, 14, cw[3])
    c.set(16, 12, or_[4])  # glowing warm indicator lamp
    c.set(16, 13, kr[1])   # push switch lever

    # White Rice Paddle (しゃもじ) in Side Clip (x=23, y=6..11)
    c.fill_rect(23, 6, 24, 8, wh[6])
    c.vline(23, 9, 11, cr[5])

    # 4. Right Appliance: Matching Floral Push-Pump Air-Pot Thermos (花柄エアーポット魔法瓶, x=27..37, y=2..15)
    c.shadow_oval(33.0, 15.0, 4.5, 1.4, cr[3])
    # Tall cylindrical white enamel body (x=29..37, y=4..15)
    c.fill_rect(29, 4, 37, 15, cw[1])
    for y in range(5, 14):
        for x in range(30, 37):
            col = wh[6] if x <= 32 else (wh[5] if x <= 34 else cw[4])
            c.set(x, y, col)
    # Chrome base band (y=14)
    c.hline(30, 36, 14, st[5])

    # Matching Orange & Red Retro Floral Garland on Thermos Body (y=8..12)
    c.set(31, 9, or_[4])
    c.set(32, 9, yl[5])
    c.set(31, 10, rd[4])
    c.set(33, 10, gr[4])
    c.set(34, 11, or_[4])
    c.set(35, 11, rd[3])
    c.set(33, 12, gr[3])

    # 3/4 Elliptical Push-Pump Head & Dispenser Spout Beak (x=27..37, y=2..6)
    c.fill_ellipse(33.0, 4.2, 4.0, 1.8, cw[3])
    c.fill_ellipse(33.0, 3.8, 3.3, 1.4, wh[6])
    # Big round silver push-pump button in center of top cap
    c.fill_rect(32, 2, 34, 3, st[5])
    c.hline(32, 33, 2, wh[6])
    # Protruding left dispenser spout beak (x=27..29, y=4..6)
    c.hline(27, 29, 4, wh[5])
    c.hline(27, 29, 5, cw[3])
    c.set(27, 6, st[4])  # chrome spout nozzle

    # Small Green Metal Tea Canister (茶筒) Beside Thermos (x=38..40, y=10..15)
    c.fill_rect(38, 10, 40, 15, tl[1])
    c.vline(39, 11, 14, gr[3])
    c.set(38, 11, gr[4])
    c.hline(38, 40, 10, yl[4])  # gold lid cap

    c.save("jp-j12-showa-rice-cooker")


# ==============================================================================
# 6. jp-j12-showa-sewing-mch (48x32, 3x2, Class B)
# Antique glossy black-and-gold Japanese cast-iron treadle foot-pedal sewing
# machine set in a walnut fold-out cabinet with colorful thread spools.
# ==============================================================================
def gen_showa_sewing_mch() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    yl = P["yellow"]
    rd = P["red"]
    bl = P["blue"]
    gr = P["green"]
    pk = P["pink"]
    or_ = P["orange"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(7, 26, 41, 30, pv[0], pv[1])

    # 2. Black Cast-Iron Treadle Base Frame, Drive Wheel & Foot Pedal (x=9..39, y=16..29)
    # Left & Right Ornate Cast-Iron A-Frame Side Stands (x=10..13 and x=35..38)
    for lx in (10, 35):
        c.fill_rect(lx, 16, lx + 3, 28, kr[0])
        c.vline(lx + 1, 17, 27, kr[2])
        c.set(lx + 2, 20, kr[3])  # cast-iron scrollwork highlight
        c.set(lx + 1, 24, kr[3])
        # Brass caster wheels at bottom (y=29)
        c.set(lx, 29, yl[4])
        c.set(lx + 3, 29, yl[3])

    # Horizontal cast-iron rear stretcher bar (y=22) & lower pedal axle (y=26)
    c.hline(14, 34, 22, kr[1])
    c.hline(14, 34, 26, kr[2])

    # Large Cast-Iron Spoked Flywheel & Leather Drive Belt under Right Side (x=30..34, y=16..24)
    c.fill_ellipse(32.0, 20.5, 2.3, 3.5, kr[1])
    c.stroke_rect(31, 18, 33, 23, kr[3])
    c.set(32, 20, st[5])   # wheel axle hub
    c.vline(32, 16, 18, cd[3])  # tan leather belt rising into cabinet

    # Latticed Cast-Iron Treadle Foot Pedal in Center Bottom (x=16..29, y=24..28)
    c.fill_rect(16, 24, 29, 28, kr[0])
    for py in range(25, 28):
        for px in range(17, 29):
            c.set(px, py, kr[3] if (px + py) % 2 == 0 else kr[1])
    c.hline(17, 28, 24, st[4])  # gleaming front iron rim of foot pedal
    c.hline(21, 24, 26, yl[4])  # brass center maker crest on pedal!

    # 3. Walnut Fold-Out Sewing Cabinet & Side Drawers (x=5..42, y=10..21)
    # Left Folded-Out Hinged Leaf Support Bracket (x=8..11, y=16..18)
    c.line(7, 16, 10, 18, dw[2])
    c.line(8, 16, 10, 17, wd[3])

    # Main 3/4 Walnut Tabletop + Hinged Left Extension Leaf (x=5..42, y=10..16: 7px deep!)
    _draw_top_plane(c, 5, 10, 42, 16, dw[0], dw[3], wd[3], wd[4], cd[4], dw[1], grain=True)
    # Subtle brass hinge seam where left leaf folds out (x=11)
    c.vline(11, 11, 15, dw[2])
    c.set(11, 11, yl[5])
    c.set(11, 14, yl[5])

    # Left & Right Small Walnut Notion Drawers Flanking Open Kneehole (y=16..21)
    for dx1, dx2 in ((11, 17), (31, 37)):
        c.fill_rect(dx1, 16, dx2, 21, dw[0])
        c.fill_rect(dx1 + 1, 17, dx2 - 1, 18, wd[3])
        c.fill_rect(dx1 + 1, 19, dx2 - 1, 20, wd[2])
        c.set((dx1 + dx2) // 2, 17, yl[5])  # tiny brass drawer knob
        c.set((dx1 + dx2) // 2, 20, yl[4])

    # Pastel Sky-Blue & Pink Cotton Fabric Being Stitched Across Left Leaf (x=7..21, y=11..17)
    for y in range(11, 15):
        for x in range(8, 21):
            c.set(x, y, bl[5] if (x + y) % 3 != 0 else wh[6])
    # Draped cloth tail hanging slightly over front left edge (x=8..13, y=15..17)
    c.fill_rect(8, 15, 12, 16, bl[4])
    c.hline(8, 12, 15, pk[4])  # pink stitched hem!
    c.hline(9, 11, 17, bl[3])

    # 4. Antique Glossy Black-and-Gold Cast-Iron Sewing Machine Head (x=18..33, y=2..13)
    # Recessed cast-iron bed plate in tabletop (x=18..31, y=11..13)
    c.fill_rect(18, 11, 31, 13, kr[0])
    c.hline(19, 30, 12, kr[2])
    c.set(20, 12, st[6])  # chrome throat plate under needle!
    c.set(21, 12, wh[6])
    c.set(25, 12, yl[5])  # gold bed decal filigree
    c.set(28, 12, yl[4])

    # Right vertical pillar (x=28..31, y=4..11)
    c.fill_rect(28, 4, 31, 11, kr[0])
    c.vline(29, 5, 10, kr[1])
    c.set(29, 7, yl[5])   # gold crest emblem on pillar!
    c.set(29, 9, yl[4])

    # Curved overhead cast-iron arm & needle head (x=19..30, y=3..7)
    c.fill_rect(20, 3, 30, 5, kr[0])
    c.hline(21, 29, 3, kr[4])  # glossy japanned lacquer top highlight
    c.hline(22, 28, 4, kr[1])
    # Ornate gold decal scroll along top arm
    c.set(23, 4, yl[5])
    c.set(25, 4, yl[4])
    c.set(27, 4, yl[5])

    # Left needle head & gleaming chrome presser foot / needle bar (x=19..21, y=4..11)
    c.fill_rect(19, 4, 21, 8, kr[1])
    c.vline(19, 4, 8, kr[3])
    c.set(18, 6, st[6])   # thread tension dial
    c.vline(20, 9, 11, st[6])  # chrome needle & presser foot down on fabric!

    # Chrome spoked handwheel on right side of head (x=32..33, y=4..9)
    c.vline(32, 4, 9, st[5])
    c.vline(33, 5, 8, wh[6])

    # Top thread spool pin on arm (x=28, y=1..2)
    c.set(28, 2, rd[4])
    c.set(28, 1, cd[5])

    # 5. Colorful Thread Spools & Pincushion on Walnut Tabletop
    # Three colorful thread spools on right (x=35..40, y=9..13)
    for sx, sy, sc in ((35, 10, rd[4]), (37, 11, yl[5]), (39, 10, gr[4])):
        c.set(sx, sy, cd[5])      # wooden spool top rim
        c.set(sx, sy + 1, sc)     # wound colorful thread
        c.set(sx, sy + 2, cd[4])  # wooden spool bottom
    # Cute red tomato pincushion on far-left extension leaf (x=6..7, y=10..11)
    c.fill_rect(6, 10, 7, 11, rd[4])
    c.set(6, 9, wh[6])  # silver pin head

    c.save("jp-j12-showa-sewing-mch")


# ==============================================================================
# 7. jp-j12-showa-study-desk (48x32, 3x2, Class B)
# Nostalgic 1980s Japanese kid's wooden study desk with overhead book hutch,
# glowing fluorescent desk lamp, world globe and red randoseru beside it.
# NO people!
# ==============================================================================
def gen_showa_study_desk() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    pv = P["pavement"]

    # 1. Ground contact shadows under study desk and red randoseru
    c.shadow_rect(3, 27, 36, 30, pv[0], pv[1])
    c.shadow_rect(36, 26, 45, 30, pv[0], pv[1])

    # 2. Overhead Wooden Book Hutch (学習机の上棚, x=4..35, y=3..12)
    c.fill_rect(4, 3, 35, 12, dw[0])
    # 4px 3/4 Top Shelf Cap (x=4..35, y=3..6)
    _draw_top_plane(c, 4, 3, 35, 6, dw[0], wd[3], cd[4], cd[5], cd[6], dw[1], grain=False)

    # World Globe (地球儀) Standing on Right Side of Hutch Top (x=28..34, y=1..6)
    c.fill_ellipse(30.5, 3.0, 2.2, 2.1, bl[4])
    c.set(30, 2, gr[4])   # Eurasian continent green
    c.set(31, 3, gr[4])
    c.set(29, 3, gr[3])
    c.set(31, 2, bl[5])   # Pacific ocean highlight
    c.set(29, 2, wh[6])
    # Curved C-shaped golden brass meridian arc & darkwood stand base
    c.hline(30, 32, 1, yl[5])
    c.vline(33, 2, 4, yl[5])
    c.hline(30, 32, 5, yl[4])
    c.hline(29, 32, 6, dw[1])

    # Hutch Bookshelf Recess Packed with Colorful Manga, Dictionary & Pencil Cup (x=5..27, y=7..11)
    c.fill_rect(5, 7, 34, 11, dw[2])
    book_cols = [rd[4], wh[6], bl[4], yl[5], gr[4], or_[4], pk[4], wh[5], tl[4], rd[3], bl[5]]
    for idx, bx in enumerate(range(6, 17)):
        bc = book_cols[idx % len(book_cols)]
        top_y = 7 if idx % 4 != 3 else 8
        c.vline(bx, top_y, 11, bc)
        c.set(bx, top_y, cr[6])
    # Small blue pencil cup with colorful pencils on right of books (x=29..32, y=8..11)
    c.fill_rect(30, 9, 32, 11, bl[4])
    c.set(30, 8, rd[4])
    c.set(31, 7, yl[5])
    c.set(32, 8, gr[4])

    # Iconic 1980s Green Fluorescent Study Lamp Mounted on Hutch (緑の蛍光灯スタンド, x=17..28, y=5..11)
    # Articulated grey metal arm on right (x=27, y=7..11)
    c.vline(27, 7, 11, st[4])
    # Retro emerald-green hood shade (x=17..26, y=6..8)
    c.fill_rect(17, 6, 26, 8, gr[1])
    c.hline(18, 25, 6, gr[4])
    c.hline(18, 25, 7, gr[3])
    c.set(18, 6, gr[5])
    # Bright glowing white fluorescent tube light underneath (y=9) + warm desk light pool!
    c.hline(18, 25, 9, wh[6])
    c.hline(18, 25, 10, yl[5])

    # 3. Main Honey-Oak Study Desk (x=3..36, y=12..29)
    # 3/4 Desktop Plane (x=3..36, y=12..18: 7px deep!)
    _draw_top_plane(c, 3, 12, 36, 18, dw[0], wd[3], cd[4], cd[5], cd[6], dw[1], grain=True)

    # Green Vinyl Character Desk Mat (デスクマット, x=8..27, y=13..16)
    c.fill_rect(8, 13, 27, 16, gr[3])
    c.hline(8, 27, 13, tl[5])  # clear vinyl cover reflection
    # Open white Campus notebook & yellow pencil on desk mat (NO person!)
    c.fill_rect(14, 13, 22, 16, wh[6])
    c.vline(18, 13, 16, cw[3])  # center notebook spine crease
    c.hline(15, 17, 14, cw[3])
    c.hline(19, 21, 15, cw[3])
    c.hline(24, 25, 15, yl[5])  # yellow pencil

    # Desk Lower Body: Left Leg Panel + Kneehole + Right 3-Drawer Pedestal (x=3..36, y=19..29)
    c.fill_rect(3, 19, 36, 29, dw[0])
    # Left wooden leg panel (x=4..5, y=19..28)
    c.fill_rect(4, 19, 5, 28, cd[4])
    # Shallow top center pencil drawer (x=7..23, y=19..20)
    c.fill_rect(7, 19, 23, 20, cd[4])
    c.set(15, 19, st[6])  # silver lock keyhole!
    # Open dark kneehole recess (x=7..23, y=21..29) — transparent floor below modesty panel!
    c.fill_rect(7, 21, 23, 25, dw[2])  # recessed modesty back panel
    c.hline(7, 23, 25, dw[0])          # footrest stretcher bar
    for ky in range(26, 30):
        for kx in range(7, 24):
            c.set(kx, ky, pv[0] if ky >= 27 else TRANSPARENT)

    # Right 3-Drawer Pedestal (袖机, x=25..35, y=19..28)
    for dy1, dy2 in ((19, 21), (22, 24), (25, 28)):
        c.fill_rect(25, dy1, 35, dy2, cd[4])
        c.hline(25, 35, dy1, cd[5])
        if dy2 < 28:
            c.hline(25, 35, dy2, dw[1])
        c.hline(29, 31, dy1 + 1, st[4])  # recessed drawer pull

    # 4. Iconic Crimson Leather Randoseru School Backpack Beside Desk (赤いランドセル, x=37..45, y=18..29)
    # Cream padded leather back cushion & shoulder straps on left side (x=37..38, y=19..27)
    c.fill_rect(37, 19, 38, 28, dw[1])
    c.vline(38, 20, 27, cr[5])
    c.set(37, 20, rd[3])  # top leather strap arch
    # Glossy rounded crimson leather main body & front flap (x=38..44, y=18..29)
    c.fill_rect(39, 18, 44, 29, rd[1])
    c.set(39, 18, TRANSPARENT)
    c.set(44, 18, TRANSPARENT)
    c.hline(40, 43, 18, rd[1])
    # 3/4 rounded red leather top crown (y=19..21) + glossy vertical front flap (y=22..28)
    c.fill_rect(39, 19, 43, 28, rd[3])
    c.fill_rect(40, 19, 43, 21, rd[4])
    c.set(40, 19, rd[5])  # glossy leather top-left sheen!
    c.set(41, 19, wh[6])
    c.vline(40, 22, 27, rd[4])
    # Silver bottom clasp plate & two decorative rivets (y=27..28)
    c.hline(40, 43, 28, st[5])
    c.set(41, 27, wh[6])
    c.set(42, 27, yl[5])
    # Cute yellow Japanese traffic-safety charm tag (交通安全お守り) dangling on right side!
    c.vline(45, 22, 24, yl[5])
    c.set(45, 21, st[5])

    c.save("jp-j12-showa-study-desk")


# ==============================================================================
# 8. jp-j12-showa-stereo-rec (48x32, 3x2, Class B)
# Classic walnut-wood Showa living-room console stereo turntable with open
# clear dust cover, spinning LP record and woven cloth side speakers.
# ==============================================================================
def gen_showa_stereo_rec() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    tl = P["teal"]
    bl = P["blue"]
    pk = P["pink"]
    sw = P["straw"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 27, 44, 30, pv[0], pv[1])

    # 2. Four Short Tapered Mid-Century Walnut Console Legs (y=26..29)
    for rx in (10, 36):
        c.fill_rect(rx, 26, rx + 1, 28, dw[1])
    for fx in (6, 39):
        c.fill_rect(fx, 26, fx + 2, 29, dw[0])
        c.vline(fx + 1, 26, 28, wd[4])
        c.set(fx + 1, 29, yl[4])  # brass ferrule foot

    # 3. Open Clear Smoked-Acrylic Turntable Dust Cover Hinged Behind Center (x=15..32, y=2..9)
    c.fill_rect(15, 2, 32, 9, gl[2])
    c.stroke_rect(15, 2, 32, 9, gl[4])
    c.hline(16, 31, 2, gl[6])
    c.vline(15, 2, 8, gl[6])
    # Crisp diagonal acrylic reflection streaks
    c.line(18, 3, 21, 6, gl[5])
    c.line(19, 3, 21, 5, wh[6])
    c.line(26, 4, 29, 7, gl[5])
    # Chrome dust-cover hinges at bottom (y=8..9)
    c.set(17, 8, st[6])
    c.set(30, 8, st[6])

    # 4. Wide Walnut Console Stereo Cabinet Body (x=3..44, y=9..26)
    c.fill_rect(3, 15, 44, 26, dw[0])

    # 3/4 Polished Walnut Top Plane (x=3..44, y=9..15: 7px deep!)
    _draw_top_plane(c, 3, 9, 44, 15, dw[0], dw[3], wd[3], wd[4], cd[4], dw[1], grain=True)

    # Colorful Vinyl LP Record Jacket Resting Flat on Left Speaker Top (x=5..12, y=10..13)
    c.fill_rect(5, 10, 12, 13, wh[6])
    c.fill_rect(6, 10, 11, 12, bl[4])
    c.hline(7, 10, 11, pk[4])
    c.set(8, 10, yl[5])

    # Center Recessed Brushed-Aluminum Turntable Platter Well (x=15..32, y=9..14)
    c.fill_rect(15, 9, 32, 14, dw[0])
    c.fill_rect(16, 10, 31, 13, st[4])
    c.hline(16, 31, 10, st[2])  # 3/4 recessed well shadow

    # Spinning 12" Black Vinyl LP Record on Platter (cx=22.0, cy=11.8, rx=4.8, ry=1.9)
    c.fill_ellipse(22.0, 11.8, 4.8, 1.9, kr[0])
    c.fill_ellipse(22.0, 11.8, 3.8, 1.5, kr[1])
    # Diagonal vinyl groove light sheen
    c.set(19, 11, kr[5])
    c.set(20, 11, st[5])
    c.set(24, 12, st[5])
    c.set(25, 12, kr[5])
    # Bright crimson-orange center LP label & silver spindle
    c.fill_rect(21, 11, 23, 12, rd[4])
    c.set(22, 11, wh[6])

    # Gleaming Chrome Tonearm & Headshell Tracking the LP Groove (x=27..30, y=10..13)
    c.set(29, 10, st[6])  # tonearm gimbal base
    c.set(30, 10, kr[2])
    c.line(29, 11, 27, 12, wh[6])  # S-arm & headshell on outer record edge
    c.set(26, 12, st[6])

    # 5. Front Console Face: Twin Woven Speaker Grilles & Illuminated AM/FM Tuner (y=16..25)
    # Walnut framing stiles
    c.vline(4, 16, 25, wd[3])
    c.vline(15, 16, 25, wd[3])
    c.vline(32, 16, 25, wd[3])
    c.vline(43, 16, 25, wd[2])
    c.hline(4, 43, 25, wd[3])

    # Left (x=5..14) & Right (x=33..42) Woven Boucle Acoustic Speaker Grilles (y=16..24)
    for gx1, gx2 in ((5, 14), (33, 42)):
        c.stroke_rect(gx1, 16, gx2, 24, cd[3])  # thin warm wood/brass inner trim
        for gy in range(17, 24):
            for gx in range(gx1 + 1, gx2):
                col = sw[3] if (gx + gy) % 2 == 0 else (dw[2] if gx % 2 == 0 else sw[2])
                c.set(gx, gy, col)
        # Tiny gold stereo crest at bottom corner of grille
        c.hline(gx2 - 3, gx2 - 2, 23, yl[5])

    # Center Upper: Warm Illuminated AM/FM Stereo Tuner Dial Glass (x=16..31, y=16..20)
    c.fill_rect(16, 16, 31, 20, kr[0])
    c.fill_rect(17, 17, 30, 19, kr[1])
    # Glowing aqua-green & gold retro frequency scale + bright red tuning pointer!
    for fx in range(18, 30, 2):
        c.set(fx, 18, tl[5])
        c.set(fx + 1, 18, gl[5])
    c.set(18, 17, yl[5])  # stereo indicator lamp
    c.vline(23, 17, 19, rd[4])  # red tuning needle!

    # Center Lower: Brushed Silver Amplifier Control Panel & Rotary Knobs (x=16..31, y=21..24)
    c.fill_rect(16, 21, 31, 24, st[4])
    c.hline(16, 31, 21, st[6])
    for kx in (18, 21, 26, 29):
        c.fill_rect(kx, 22, kx + 1, 23, st[2])
        c.set(kx, 22, wh[6])
        c.set(kx + 1, 23, st[5])
    c.set(24, 22, rd[4])  # glowing red power jewel

    c.save("jp-j12-showa-stereo-rec")


# ==============================================================================
# 9. jp-j12-showa-laundry-tub (48x32, 3x2, Class B)
# Iconic white-and-blue Showa Japanese twin-tub wringer washing machine with
# drainage hose beside a bright blue plastic laundry basket.
# ==============================================================================
def gen_showa_laundry_tub() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    pk = P["pink"]
    yl = P["yellow"]
    rd = P["red"]
    tl = P["teal"]
    pv = P["pavement"]

    # 1. Ground contact shadows under twin-tub washer, hose, and laundry basket
    c.shadow_rect(3, 27, 32, 30, pv[0], pv[1])
    c.shadow_rect(31, 28, 36, 30, pv[1])
    c.shadow_oval(39.5, 28.0, 6.0, 2.0, pv[0], pv[1])

    # 2. Corrugated Rubber Drainage Hose Coiling Out onto Floor (排水ホース, x=30..35, y=24..29)
    hose_pts = [(30, 25), (31, 26), (32, 27), (33, 28), (34, 28), (35, 27)]
    for idx, (hx, hy) in enumerate(hose_pts):
        c.set(hx, hy, cw[4] if idx % 2 == 0 else bl[4])
        c.set(hx, hy + 1, cw[1])
    c.set(35, 26, st[4])  # hose nozzle rim

    # 3. Iconic White-and-Blue Showa Twin-Tub Washing Machine (二槽式洗濯機, x=4..30, y=5..29)
    # Small rubber feet (y=29)
    c.fill_rect(6, 28, 8, 29, kr[1])
    c.fill_rect(26, 28, 28, 29, kr[1])

    # Main Enamel Body Box (x=4..30, y=10..28)
    c.fill_rect(4, 10, 30, 28, cw[0])

    # Elevated Back Timer & Control Backsplash Console (x=4..30, y=5..9)
    c.fill_rect(4, 5, 30, 9, nv[1])
    # 3px 3/4 Sky-Blue Top Hood Cap (y=5..7)
    c.hline(5, 29, 5, bl[5])
    c.hline(5, 29, 6, bl[4])
    c.hline(5, 29, 7, wh[6])
    # Slanted Timer Dial Strip (y=8..9) with 3 Rotary Timer Knobs & Hose Inlet!
    c.fill_rect(5, 8, 29, 9, bl[3])
    for kx in (8, 16, 25):
        c.fill_rect(kx, 7, kx + 1, 8, wh[6])
        c.set(kx + 1, 8, st[4])
    c.set(12, 6, tl[5])   # water supply hose inlet port
    c.set(21, 8, rd[4])   # red spin-brake switch!

    # 3/4 Twin-Tub Top Deck (x=4..30, y=10..16: 7px deep!)
    _draw_top_plane(c, 4, 10, 30, 16, cw[0], cw[4], wh[5], wh[6], wh[6], cw[2], grain=False)

    # Left Tub (x=6..17, y=10..14): Open Wash Tub Filled with Soapy Blue Water & Suds!
    c.stroke_rect(6, 10, 17, 14, cw[2])
    c.hline(7, 16, 10, bl[2])  # 3/4 inner north tub wall step
    c.fill_rect(7, 11, 16, 13, gl[5])
    # Swirling white soap suds & peek of pink washcloth inside tub
    for sx, sy in ((8, 11), (9, 12), (12, 11), (14, 12), (15, 13), (10, 13)):
        c.set(sx, sy, wh[6])
    c.hline(11, 12, 12, pk[4])

    # Center tub divider bridge (x=18..19)
    c.vline(18, 10, 14, wh[6])
    c.vline(19, 10, 14, cw[4])

    # Right Tub (x=20..28, y=10..14): Spin-Dryer Tub with Hinged Sky-Blue Plastic Lid!
    c.fill_rect(20, 10, 28, 14, bl[3])
    c.fill_rect(21, 11, 27, 13, bl[4])
    c.hline(21, 26, 11, bl[5])
    c.hline(23, 25, 12, wh[6])  # recessed finger handle on blue spin lid

    # Front Enamel Panel (x=5..29, y=17..27)
    for y in range(17, 28):
        for x in range(5, 30):
            col = wh[6] if x <= 10 else (wh[5] if x <= 25 else cw[4])
            c.set(x, y, col)
    # Iconic Cobalt/Sky-Blue Showa Accent Band Across Upper Front (y=17..19)
    c.fill_rect(5, 17, 29, 19, bl[3])
    c.hline(5, 24, 17, bl[4])
    # Retro white & silver model badge on blue stripe ("渦潮" / twin-tub emblem)
    c.hline(7, 12, 18, wh[6])
    c.set(14, 18, rd[4])
    # Subtle stamped vertical ribs on lower white enamel steel front (y=21..25)
    for rx in (9, 14, 19, 24):
        c.vline(rx, 21, 25, cw[3])
        c.vline(rx + 1, 21, 25, wh[6])
    # Sky-blue lower kickplate band (y=26..27)
    c.fill_rect(5, 26, 29, 27, bl[3])
    c.hline(24, 29, 27, bl[2])

    # 4. Bright Blue Perforated Plastic Laundry Basket Overflowing with Towels (x=34..45, y=15..28)
    # Fluffy folded laundry rising out of basket top (x=36..43, y=15..18)
    c.fill_rect(36, 16, 40, 18, wh[6])  # crisp white cotton shirt
    c.hline(37, 39, 15, wh[6])
    c.set(40, 17, cw[4])
    c.fill_rect(40, 16, 43, 18, yl[5])  # cheerful yellow bath towel
    c.hline(41, 42, 17, yl[4])
    c.hline(36, 38, 18, pk[5])          # pastel pink towel fold

    # 3/4 Elliptical Bright-Blue Rolled Plastic Basket Rim & Side Handles (x=34..45, y=18..20)
    c.fill_rect(34, 18, 45, 20, nv[1])
    c.hline(35, 44, 18, bl[5])
    c.hline(35, 44, 19, bl[4])
    c.set(34, 18, wh[6])   # left moulded plastic carry handle
    c.set(45, 18, bl[5])   # right carry handle

    # Slightly Tapered Perforated Mesh Basket Body (x=35..44, y=21..28)
    c.fill_rect(35, 21, 44, 28, nv[1])
    for y in range(21, 28):
        for x in range(36, 44):
            col = bl[4] if x <= 39 else (bl[3] if x <= 41 else bl[2])
            # Perforated ventilation mesh holes!
            if y in (22, 24, 26) and (x + y) % 2 == 0 and 37 <= x <= 42:
                col = nv[0]
            c.set(x, y, col)
    c.hline(36, 43, 28, nv[1])

    c.save("jp-j12-showa-laundry-tub")


# ==============================================================================
# 10. jp-j12-showa-calendar-wl (48x32, 3x2, Class A)
# Warm Showa home wood-panel wall arrangement featuring a tear-off daily block
# calendar, round wall clock, hanging yellow flyswatter and key hooks.
# ==============================================================================
def gen_showa_calendar_wl() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    gr = P["green"]
    nv = P["navy"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 27, 43, 30, pv[0], pv[1])

    # 2. Sturdy Showa Home Wood-Panel Partition Wall Section (Class A: 6px 3/4 Top Ledge!)
    # Main vertical box (x=4..43, y=3..29) — straight vertical outer posts, zero trapezoid!
    c.fill_rect(4, 9, 43, 29, dw[0])

    # Class A 6px-Deep 3/4 Wooden Kamoi Top Header Beam / Shelf Cap (x=4..43, y=3..9)
    _draw_top_plane(c, 4, 3, 43, 9, dw[0], wd[3], cd[3], cd[4], cd[5], dw[1], grain=True)

    # Tiny Potted Green Pothos / Ceramic Maneki-Koban Jar on Far-Left Corner of Top Ledge (x=7..10, y=1..6)
    # Leaves 85%+ of the 6px 3/4 top wood ledge completely unobstructed!
    c.fill_rect(7, 3, 10, 6, cr[5])
    c.stroke_rect(7, 3, 10, 6, dw[1])
    c.set(8, 4, rd[4])
    c.hline(8, 9, 2, gr[4])
    c.set(7, 2, gr[5])
    c.set(10, 2, gr[3])

    # Left & Right Exposed Dark-Cedar Pillar Posts (柱, x=4..6 and x=41..43, y=9..28)
    c.fill_rect(5, 10, 6, 27, wd[3])
    c.vline(5, 10, 27, cd[4])
    c.fill_rect(41, 10, 42, 27, wd[2])

    # Warm Grooved Showa Wood-Grain Plywood Paneling (プリント合板壁, x=7..40, y=10..26)
    for y in range(10, 27):
        for x in range(7, 41):
            if (x - 7) % 5 == 0:
                col = wd[2]  # vertical plank groove seam
            elif (x - 7) % 5 == 1:
                col = cd[4]
            else:
                col = cd[3] if (x + y * 3) % 7 != 0 else fw[3]
            c.set(x, y, col)
    # 1px under-beam eave shadow across top of wood wall (y=10)
    c.hline(7, 40, 10, dw[2])
    # Wooden baseboard skirting rail at bottom (巾木, x=5..42, y=27..28)
    c.hline(5, 42, 27, wd[4])
    c.hline(5, 42, 28, dw[2])

    # 3. Left Wall Prop: Tear-Off Daily Block Calendar (日めくりカレンダー, x=9..18, y=11..24)
    # Drop shadow on wood wall
    c.fill_rect(10, 13, 19, 25, wd[1])
    # Hanging string triangle to brass nail at (13, 10)
    c.set(13, 10, yl[5])
    c.set(12, 11, cr[4])
    c.set(14, 11, cr[4])
    # Decorative crimson-and-gold cardboard mount backing (台紙, x=9..18, y=12..24)
    c.fill_rect(9, 12, 18, 24, rd[1])
    c.fill_rect(10, 12, 17, 15, rd[3])
    c.hline(10, 17, 12, yl[5])  # festive gold top trim
    c.hline(11, 16, 13, yl[4])  # gold auspicious crest bar

    # Thick Protruding 365-Sheet Tear-Off Paper Pad Block (x=10..17, y=15..23)
    c.hline(10, 17, 15, st[5])  # silver metal binding clamp
    c.hline(10, 17, 16, cr[4])  # 3/4 top edge of thick paper stack!
    c.fill_rect(10, 17, 17, 23, wh[6])
    c.vline(17, 17, 23, cw[3])  # thick right page-stack shadow
    # Bold red top month bar + crisp navy/red big daily date number ("12" / "25")!
    c.hline(11, 15, 17, rd[4])
    # Digit '2' on left (x=11..12, y=19..22)
    c.hline(11, 12, 19, nv[1])
    c.set(12, 20, nv[1])
    c.set(11, 21, nv[1])
    c.hline(11, 12, 22, nv[1])
    # Digit '5' on right in festive Sunday red (x=14..15, y=19..22)
    c.hline(14, 15, 19, rd[3])
    c.set(14, 20, rd[3])
    c.set(15, 21, rd[3])
    c.hline(14, 15, 22, rd[3])

    # 4. Center Wall Prop: Round Showa Mint-Rimmed Wall Clock (丸型掛け時計, cx=25.5, cy=15.5)
    c.fill_ellipse(26.2, 16.2, 4.6, 4.6, wd[1])  # clock wall shadow
    c.fill_ellipse(25.5, 15.5, 4.6, 4.6, tl[1])  # dark teal outer rim
    c.fill_ellipse(25.5, 15.5, 3.9, 3.9, tl[4])  # retro pastel-green clock bezel
    c.fill_ellipse(25.5, 15.5, 3.2, 3.2, wh[6])  # crisp white clock dial face
    # Crisp dark clock hands pointing to 3:00 + red second accent!
    c.vline(25, 13, 15, kr[0])  # minute hand pointing to 12
    c.hline(25, 27, 15, kr[0])  # hour hand pointing to 3
    c.set(24, 17, rd[4])        # red second hand

    # 5. Below Clock: Wooden Key-Hook Rail with Hanging House & Bike Keys (鍵掛け, x=21..31, y=22..26)
    c.fill_rect(21, 22, 31, 23, dw[0])
    c.hline(22, 30, 22, cd[5])
    # Hook 1 (x=23): Silver house key pair
    c.set(23, 23, yl[5])
    c.vline(23, 24, 26, st[6])
    c.set(24, 25, st[4])
    # Hook 2 (x=26): Red charm keychain + brass key
    c.set(26, 23, yl[5])
    c.set(26, 24, rd[4])
    c.vline(26, 25, 26, yl[4])
    # Hook 3 (x=29): Silver bicycle key with blue fob
    c.set(29, 23, yl[5])
    c.set(29, 24, bl_k := P["blue"][4])
    c.set(29, 25, st[6])

    # 6. Right Wall Prop: Hanging Bright-Yellow Plastic Flyswatter (黄色いハエたたき, x=34..39, y=11..25)
    # Hanging hook at (36, 11) + 1px wall shadow shifted right
    c.set(36, 11, st[6])
    c.vline(37, 12, 19, wd[1])  # slender handle shadow
    c.fill_rect(35, 21, 40, 26, wd[1])  # mesh paddle shadow
    # Slender yellow plastic handle hanging vertically (x=36, y=12..19)
    c.vline(36, 12, 19, yl[5])
    c.set(36, 19, or_[4])  # flared neck join
    # Square perforated bright-yellow mesh swatter paddle at bottom (x=34..39, y=20..25)
    c.stroke_rect(34, 20, 39, 25, yl[4])
    c.hline(34, 38, 20, yl[5])
    c.vline(34, 20, 24, yl[5])
    for my in range(21, 25):
        for mx in range(35, 39):
            c.set(mx, my, yl[5] if (mx + my) % 2 == 0 else cd[3])

    c.save("jp-j12-showa-calendar-wl")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j12-showa-tv-console", 3, 2, "B"),
    ("jp-j12-showa-dining-tbl", 3, 2, "B"),
    ("jp-j12-showa-fridge-grn", 2, 3, "A"),
    ("jp-j12-showa-kitchen-sk", 4, 2, "B"),
    ("jp-j12-showa-rice-cooker", 3, 2, "B"),
    ("jp-j12-showa-sewing-mch", 3, 2, "B"),
    ("jp-j12-showa-study-desk", 3, 2, "B"),
    ("jp-j12-showa-stereo-rec", 3, 2, "B"),
    ("jp-j12-showa-laundry-tub", 3, 2, "B"),
    ("jp-j12-showa-calendar-wl", 3, 2, "A"),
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
        "J12 Showa Home Living Room, Kitchen & Retro Appliances - Batch j12_b07 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j12-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_showa_tv_console()
    gen_showa_dining_tbl()
    gen_showa_fridge_grn()
    gen_showa_kitchen_sk()
    gen_showa_rice_cooker()
    gen_showa_sewing_mch()
    gen_showa_study_desk()
    gen_showa_stereo_rec()
    gen_showa_laundry_tub()
    gen_showa_calendar_wl()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
